"""M05 v3 model adapter; four preserved engines plus an Elastic Net challenger.

The caller owns target/availability/source eligibility and matched task rows.
This adapter owns fold-local source reduction and conditional prediction only.
It does not download data, fit a model automatically, or choose an investment.
"""
import hashlib
import json
import math
from copy import deepcopy

import numpy as np
import pandas as pd
from sklearn.linear_model import ElasticNet

# A self-contained notebook executes the unmodified legacy cells before this
# cell. A local Python workflow can instead import these sibling modules.
if 'm05_state_predict' not in globals():
    from m05b_legacy_state_gam import m05_state_predict, m05_gam_predict
if 'm05_bart_predict' not in globals():
    from m05b_legacy_trees import m05_bart_predict, m05_rf_predict

M05V3_MODEL_VERSION = 'm05_v3_preserved_models_fold_blocks_1.0'
M05V3_MODEL_IDS = ('M1_STATE', 'M2_GAM', 'M3_BART', 'RF', 'ELASTIC_NET')
M05V3_DEFAULTS = {
    'PREDICTIVE_DRAWS': 600,
    'SEED': 20261129,
    'PRIOR_SCALE': 1.0,
    'BLOCK_REDUCTION': 'PCA1',
    'MAX_MODEL_INPUTS': 6,
    'MIN_TRAIN_ROWS': 8,
    'INTERACTION': True,
    'INTERACTION_PAIRS': [('search_factor', 'youtube_factor')],
    'ENET_ALPHAS': (0.005, 0.02, 0.08),
    'ENET_L1_RATIO': 0.25,
    'ENET_MIN_INNER_TRAIN': 8,
    'ENET_MAX_INNER_VALIDATION_ROWS': 6,
    'ENET_FALLBACK_ALPHA': 0.02,
    'ENET_NOISE_FLOOR_LOG': 0.05,
}


def _v3_json(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      default=lambda x: x.item() if isinstance(x, np.generic) else str(x))


def _v3_hash(value):
    return hashlib.sha256(_v3_json(value).encode()).hexdigest()


def _v3_frame(value, name):
    if not isinstance(value, pd.DataFrame):
        raise TypeError(name + ' must be a DataFrame with named predictor columns.')
    if value.empty or value.columns.duplicated().any() or not all(isinstance(c, str) for c in value):
        raise ValueError(name + ' must have nonempty rows and unique string column names.')
    result = value.astype(float).copy()
    if not np.isfinite(result.to_numpy()).all():
        raise ValueError(name + ': missing/nonfinite required predictors cannot be zero-filled or silently imputed. Resolve eligible common rows upstream.')
    return result


def _v3_quarters(values, n):
    if len(values) != n:
        raise ValueError('Training target-quarter count differs from training rows.')
    if all(isinstance(v, (int, np.integer)) and not isinstance(v, (bool, np.bool_)) for v in values):
        result = np.asarray(values, dtype=int)
    else:
        result = np.array([pd.Period(v, freq='Q').ordinal for v in values], dtype=int)
    if np.any(np.diff(result) <= 0):
        raise ValueError('Training target quarters must be unique and strictly increasing; comments are not independent revenue labels.')
    return result


class M05V3BlockTransform:
    """One training-only direction per source block; financial inputs stay native.

    PCA is a dimension constraint, not an investment score or a causal latent
    user state. No y or prediction row enters the learned reduction.
    """
    def __init__(self, feature_groups=None, reduction='PCA1', max_inputs=6):
        self.feature_groups = deepcopy(feature_groups)
        self.reduction = str(reduction).upper()
        self.max_inputs = int(max_inputs)
        if not 1 <= self.max_inputs <= 6:
            raise ValueError('The preserved numerical engine allows at most six model inputs.')
        if self.reduction not in {'PCA1', 'NONE'}:
            raise ValueError('BLOCK_REDUCTION must be PCA1 or NONE.')
        self.fitted = False

    def fit(self, X):
        X = _v3_frame(X, 'X_train')
        self.input_names = list(X.columns)
        groups = self.feature_groups or {'financial': self.input_names}
        grouped = [c for columns in groups.values() for c in columns]
        if len(grouped) != len(set(grouped)) or set(grouped) != set(self.input_names):
            raise ValueError('Every predictor must belong to exactly one declared feature group; empty or absent blocks are not fabricated.')
        self.groups = {str(k): list(v) for k, v in groups.items()}
        self.blocks, self.output_names, self.ledger = [], [], []
        for group, names in self.groups.items():
            if not names:
                raise ValueError('A requested source group has no predictor columns: ' + group)
            data = X[names].to_numpy()
            if self.reduction == 'NONE' or group in {'financial', 'marketing'}:
                self.blocks.append({'group': group, 'names': names, 'kind': 'PASSTHROUGH'})
                self.output_names.extend(names)
                for column in names:
                    self.ledger.append({'source_group': group, 'input_feature': column,
                        'output_feature': column, 'reduction': 'PASSTHROUGH', 'loading': 1.0,
                        'center': 0.0, 'scale': 1.0, 'active': bool(X[column].std(ddof=0) > 1e-12),
                        'fit_scope': 'OUTER_TRAINING_ROWS_ONLY', 'y_used_for_reduction': False})
                continue
            center = data.mean(axis=0)
            observed_scale = data.std(axis=0, ddof=0)
            active = observed_scale > 1e-12
            scale = np.where(active, observed_scale, 1.0)
            z = (data - center) / scale
            z[:, ~active] = 0.0
            loading = np.zeros(len(names))
            explained = 0.0
            if active.any():
                _, singular, vt = np.linalg.svd(z, full_matrices=False)
                loading = vt[0].copy()
                # Deterministic sign from largest absolute training loading.
                pivot = int(np.argmax(np.abs(loading)))
                if loading[pivot] < 0:
                    loading *= -1
                explained = float(singular[0] ** 2 / np.sum(singular ** 2))
            factor = z @ loading
            factor_scale = float(factor.std(ddof=0))
            if factor_scale <= 1e-12:
                factor_scale = 1.0
            output = group + '_factor'
            block = {'group': group, 'names': names, 'kind': 'PCA1',
                     'center': center, 'scale': scale, 'active': active,
                     'loading': loading, 'factor_scale': factor_scale,
                     'explained_variance_ratio': explained}
            self.blocks.append(block)
            self.output_names.append(output)
            for i, column in enumerate(names):
                self.ledger.append({'source_group': group, 'input_feature': column,
                    'output_feature': output, 'reduction': 'TRAINING_STANDARDIZED_PC1',
                    'loading': float(loading[i]), 'center': float(center[i]), 'scale': float(scale[i]),
                    'factor_scale': factor_scale, 'active': bool(active[i]),
                    'explained_variance_ratio': explained, 'fit_scope': 'OUTER_TRAINING_ROWS_ONLY',
                    'y_used_for_reduction': False})
        if len(self.output_names) != len(set(self.output_names)):
            raise ValueError('Reduced factor names collide with supplied financial column names.')
        if not 1 <= len(self.output_names) <= self.max_inputs:
            raise ValueError(f'The preserved model contract permits 1–{self.max_inputs} inputs; this plan creates {len(self.output_names)}. Declare a different model specification before increasing complexity.')
        self.training_min = X.min().to_dict()
        self.training_max = X.max().to_dict()
        self.fitted = True
        self.training_identity = _v3_hash({'columns': self.input_names, 'groups': self.groups,
            'values': X.to_numpy().tolist(), 'ledger': self.ledger})
        return self

    def transform(self, X):
        if not self.fitted:
            raise RuntimeError('Fit the block transform on training rows first.')
        X = _v3_frame(X, 'X_to_transform')
        if list(X.columns) != self.input_names:
            raise ValueError('Prediction columns and order must match training predictors.')
        outputs = []
        for block in self.blocks:
            data = X[block['names']].to_numpy()
            if block['kind'] == 'PASSTHROUGH':
                outputs.append(data)
            else:
                z = (data - block['center']) / block['scale']
                z[:, ~block['active']] = 0.0
                outputs.append((z @ block['loading'] / block['factor_scale'])[:, None])
        return pd.DataFrame(np.column_stack(outputs), columns=self.output_names, index=X.index)

    def report(self):
        return {'version': M05V3_MODEL_VERSION, 'fit_scope': 'TRAINING_X_ONLY',
            'source_groups': deepcopy(self.groups), 'input_feature_names': self.input_names,
            'model_feature_names': self.output_names, 'training_transform_sha256': self.training_identity,
            'constant_training_columns_are_inactive': True,
            'factor_is_investment_score': False, 'factor_is_user_count': False,
            'ledger': deepcopy(self.ledger)}


def _v3_enet_design(reducer, X_train, X_new, pair):
    train = reducer.transform(X_train)
    new = reducer.transform(X_new)
    interaction = None
    if pair and all(name in train for name in pair):
        interaction = 'interaction(' + ','.join(pair) + ')'
        train[interaction] = train[pair[0]] * train[pair[1]]
        new[interaction] = new[pair[0]] * new[pair[1]]
    center = train.mean().to_numpy()
    observed_scale = train.std(ddof=0).to_numpy()
    active = observed_scale > 1e-12
    scale = np.where(active, observed_scale, 1.0)
    z = (train.to_numpy() - center) / scale
    zn = (new.to_numpy() - center) / scale
    z[:, ~active] = 0.0
    zn[:, ~active] = 0.0
    return z, zn, {'feature_names': list(train), 'center': center.tolist(), 'scale': scale.tolist(),
        'active': active.tolist(), 'interaction': interaction, 'fit_scope': 'TRAINING_X_ONLY'}


def _v3_enet_predict(X, y, X_new, times, forecast_steps, groups, cfg, pair,
                     training_origins=None, training_label_available_at=None):
    minimum = int(cfg['ENET_MIN_INNER_TRAIN'])
    alphas = tuple(float(v) for v in cfg['ENET_ALPHAS'])
    l1_ratio = float(cfg['ENET_L1_RATIO'])
    if not alphas or any(v <= 0 or not np.isfinite(v) for v in alphas) or not 0 < l1_ratio < 1:
        raise ValueError('Elastic Net needs positive finite alphas and 0<l1_ratio<1.')
    if (training_origins is None) != (training_label_available_at is None):
        raise ValueError('Supply both inner origins and label availability dates, or neither.')
    origin = available = None
    if training_origins is not None:
        origin = pd.to_datetime(training_origins, utc=True, errors='raise')
        available = pd.to_datetime(training_label_available_at, utc=True, errors='raise')
        if len(origin) != len(y) or len(available) != len(y) or origin.isna().any() or available.isna().any():
            raise ValueError('Inner chronology requires one valid origin and release time per training row.')
    folds = []
    for j in range(len(y)):
        if origin is not None:
            eligible = (times < times[j]) & np.asarray(available <= origin[j])
        else:
            # Quarter gaps use actual target ordinals, not adjacency of rows.
            eligible = times <= times[j] - int(forecast_steps)
        indices = np.flatnonzero(eligible)
        if len(indices) >= minimum:
            folds.append((j, indices))
    folds = folds[-int(cfg['ENET_MAX_INNER_VALIDATION_ROWS']):]
    evaluations = []
    for j, indices in folds:
        inner_train, inner_new = X.iloc[indices], X.iloc[[j]]
        reducer = M05V3BlockTransform(groups, cfg['BLOCK_REDUCTION'], cfg['MAX_MODEL_INPUTS']).fit(inner_train)
        z, zn, transformation = _v3_enet_design(reducer, inner_train, inner_new, pair)
        for alpha in alphas:
            model = ElasticNet(alpha=alpha, l1_ratio=l1_ratio, max_iter=20000, tol=1e-9,
                               selection='cyclic', fit_intercept=True)
            model.fit(z, y[indices])
            estimate = float(model.predict(zn)[0])
            evaluations.append({'validation_position': int(j), 'validation_target_ordinal': int(times[j]),
                'training_target_ordinals': times[indices].tolist(), 'train_n': len(indices),
                'alpha': alpha, 'actual_residual_log': float(y[j]), 'prediction_residual_log': estimate,
                'squared_error': float((estimate - y[j]) ** 2),
                'training_transform_sha256': reducer.training_identity,
                'inner_origin': str(origin[j]) if origin is not None else None,
                'timing_policy': 'ACTUAL_LABEL_RELEASE_BEFORE_INNER_ORIGIN' if origin is not None else 'CONSERVATIVE_TARGET_QUARTER_GAP_APPROXIMATION'})
    if evaluations:
        scores = {alpha: float(np.mean([r['squared_error'] for r in evaluations if r['alpha'] == alpha])) for alpha in alphas}
        selected = min(alphas, key=lambda alpha: (scores[alpha], -alpha))
        selection = 'TRAINING_ONLY_CHRONOLOGICAL_INNER_VALIDATION'
    else:
        selected = float(cfg['ENET_FALLBACK_ALPHA'])
        scores = {}
        selection = 'PREDECLARED_ALPHA_INSUFFICIENT_INNER_ROWS'
    reducer = M05V3BlockTransform(groups, cfg['BLOCK_REDUCTION'], cfg['MAX_MODEL_INPUTS']).fit(X)
    z, zn, transformation = _v3_enet_design(reducer, X, X_new, pair)
    model = ElasticNet(alpha=selected, l1_ratio=l1_ratio, max_iter=20000, tol=1e-9,
                       selection='cyclic', fit_intercept=True).fit(z, y)
    mu = np.asarray(model.predict(zn))
    oof = [r for r in evaluations if r['alpha'] == selected]
    if oof:
        residual_rmse = math.sqrt(float(np.mean([r['squared_error'] for r in oof])))
        noise_basis = 'SELECTED_ALPHA_INNER_PREQUENTIAL_RESIDUAL_RMSE_WITH_FLOOR'
    else:
        active_coefficients = int(np.count_nonzero(np.abs(model.coef_) > 1e-12))
        residual_rmse = math.sqrt(float(np.sum((y-model.predict(z))**2))/max(1, len(y)-active_coefficients-1))
        noise_basis = 'ADJUSTED_TRAINING_RESIDUAL_RMSE_WITH_FLOOR'
    sigma = max(float(cfg['ENET_NOISE_FLOOR_LOG']), residual_rmse) * float(cfg['PRIOR_SCALE'])
    rng = np.random.default_rng(int(cfg['SEED']) + 99001)
    samples = mu[None, :] + rng.normal(size=(int(cfg['PREDICTIVE_DRAWS']), len(X_new))) * sigma
    return {'draws': samples, 'mean': mu, 'expected_exp_residual': np.exp(mu + .5*sigma**2),
        'formula': 'r_t = beta0 + beta^T z_t + beta_pair*z_a,t*z_b,t + eps_t; L1/L2 penalized coefficients; conditional Gaussian residual noise.',
        'diagnostics': {'model': 'ELASTIC_NET_SHRINKAGE_CHALLENGER', 'n_train': len(y),
            'selected_alpha': selected, 'l1_ratio': l1_ratio, 'alpha_candidates': list(alphas),
            'selection': selection, 'inner_validation_rows': len(folds), 'inner_validation_scores': scores,
            'inner_validation_ledger': evaluations, 'inner_preprocessing_refit_each_fold': True,
            'preprocessing': reducer.report(), 'regression_transform': transformation,
            'coefficient_names': transformation['feature_names'], 'coefficients': model.coef_.tolist(),
            'intercept': float(model.intercept_), 'noise_sd': sigma, 'noise_basis': noise_basis,
            'future_observation_noise_included': True, 'parameter_sampling_uncertainty_included': False,
            'noise_calibration_limit': 'Selected-alpha inner residuals and the floor define conditional noise; not untouched empirical coverage calibration.',
            'interval_status': 'MODEL_CONDITIONAL_NOT_EMPIRICALLY_CALIBRATED', 'empirically_calibrated': False}}


def fit_predict_model(model_id, X_train, y_train, X_new, *, training_quarters,
                      forecast_steps, feature_groups=None, config=None,
                      training_origins=None, training_label_available_at=None):
    """Return residual-log-YoY predictive draws under a declared financial anchor.

    The outcome and financial anchor are unchanged from prior M05/M05B. This
    function must receive only rows passed by the source/chronology contract.
    It does not count text records as financial outcomes or pool peer revenue.
    """
    cfg = dict(M05V3_DEFAULTS)
    cfg.update(config or {})
    count = cfg['PREDICTIVE_DRAWS']
    if isinstance(count, (bool, np.bool_)) or int(count) != count or count < 20:
        raise ValueError('PREDICTIVE_DRAWS must be an integer at least 20.')
    if not np.isfinite(cfg['PRIOR_SCALE']) or not 0 < float(cfg['PRIOR_SCALE']) <= 4:
        raise ValueError('PRIOR_SCALE must be finite and in (0,4].')
    if model_id not in M05V3_MODEL_IDS:
        raise ValueError('Unknown model_id: ' + str(model_id))
    X = _v3_frame(X_train, 'X_train')
    future = _v3_frame(X_new, 'X_new')
    if list(X) != list(future):
        raise ValueError('Training and prediction columns/order differ.')
    y = np.asarray(y_train, dtype=float)
    if y.ndim != 1 or len(y) != len(X) or not np.isfinite(y).all() or len(y) < int(cfg['MIN_TRAIN_ROWS']):
        raise ValueError('Insufficient or invalid independent chronological quarterly training outcomes.')
    times = _v3_quarters(list(training_quarters), len(y))
    if isinstance(forecast_steps, (bool, np.bool_)) or int(forecast_steps) != forecast_steps or forecast_steps < 1:
        raise ValueError('forecast_steps must count positive integer quarters from the last training target.')
    reducer = M05V3BlockTransform(feature_groups, cfg['BLOCK_REDUCTION'], cfg['MAX_MODEL_INPUTS']).fit(X)
    Z, Znew = reducer.transform(X), reducer.transform(future)
    raw_pairs = cfg.get('INTERACTION_PAIRS', []) if cfg.get('INTERACTION', True) else []
    if len(raw_pairs) > 1:
        raise ValueError('The preserved primary model contract allows at most one declared interaction pair.')
    pairs = [tuple(pair) for pair in raw_pairs if all(str(name) in Z for name in pair)]
    if any(len(pair) != 2 or pair[0] == pair[1] for pair in pairs):
        raise ValueError('Interaction pair must contain two different reduced predictor names.')
    if model_id == 'ELASTIC_NET':
        result = _v3_enet_predict(X, y, future, times, int(forecast_steps), feature_groups, cfg,
            pairs[0] if pairs else None, training_origins, training_label_available_at)
    else:
        engines = {'M1_STATE': m05_state_predict, 'M2_GAM': m05_gam_predict,
                   'M3_BART': m05_bart_predict, 'RF': m05_rf_predict}
        result = engines[model_id](Z.to_numpy(), y, Znew.to_numpy(),
            draws=int(cfg['PREDICTIVE_DRAWS']), seed=int(cfg['SEED']),
            forecast_steps=int(forecast_steps), feature_names=list(Z),
            interaction=bool(cfg.get('INTERACTION', True)), interaction_pairs=pairs,
            prior_scale=float(cfg['PRIOR_SCALE']), training_time_index=times)
    diagnostic = result['diagnostics']
    diagnostic['legacy_active_specification'] = diagnostic.get('active_specification')
    diagnostic['active_specification'] = 'DECLARED_GROUPS_' + '_'.join(reducer.groups)
    diagnostic['adapter_version'] = M05V3_MODEL_VERSION
    diagnostic['declared_source_groups'] = list(reducer.groups)
    diagnostic['training_target_sha256'] = _v3_hash(times.tolist())
    diagnostic['common_training_y_sha256'] = _v3_hash({'quarters': times.tolist(), 'y': y.tolist()})
    diagnostic['block_transform'] = reducer.report()
    diagnostic['source_feature_count'] = len(X.columns)
    diagnostic['reduced_feature_count'] = len(Z.columns)
    diagnostic['measurement_error_propagated'] = False
    diagnostic['model_adoption'] = 'EXPERIMENTAL_NOT_AUTOMATICALLY_ADOPTED'
    diagnostic['feature_importance_is_causal'] = False
    diagnostic['source_eligibility_owner'] = 'UPSTREAM_MATCHED_TASK_BUILDER'
    diagnostic['uncertainty_not_included'] = ['raw digital-source selection and measurement error',
        'financial-anchor uncertainty', 'unmodeled structural breaks',
        'unvalidated semantic label error unless separately supplied by an approved measurement model']
    result['transform_ledger'] = pd.DataFrame(reducer.ledger)
    result['model_feature_names'] = list(Z)
    result['model_id'] = model_id
    result['predictive_mean_residual_log'] = np.asarray(diagnostic.get('predictive_mean_residual_log', result.get('mean', result['draws'].mean(axis=0))))
    if not np.isfinite(result['draws']).all() or not np.isfinite(result['expected_exp_residual']).all():
        raise ArithmeticError('Nonfinite conditional predictive result.')
    return result


def m05v3_model_registry():
    return pd.DataFrame([
        {'model_id': 'M1_STATE', 'family': 'Bayesian dynamic regression',
         'implementation': 'Preserved augmented Kalman filter with finite persistence/variance grid',
         'role': 'Residual persistence after the joint mapping; not a measured active-user state',
         'continuity': 'M05B numerical engine unchanged'},
        {'model_id': 'M2_GAM', 'family': 'Constrained low-rank GAM',
         'implementation': 'Preserved one spline direction per input plus at most one orthogonalized interaction',
         'role': 'Smooth nonlinear conditional effects with shrinkage; no presumed monotonic direction',
         'continuity': 'M05B numerical engine unchanged'},
        {'model_id': 'M3_BART', 'family': 'CUSTOM_RESTRICTED_BART',
         'implementation': 'Preserved 12-tree Bayesian sum; depth 2; minimum leaf 3; finite normalized tree prior; two Gibbs chains',
         'role': 'Restricted nonlinear interactions with posterior and chain diagnostics',
         'continuity': 'M05B numerical engine unchanged; not unrestricted package BART'},
        {'model_id': 'RF', 'family': 'Shallow Random Forest',
         'implementation': 'Preserved 200 trees, depth 2, minimum leaf 3; separate conditional residual-noise model',
         'role': 'Frequentist nonlinear comparator; tree spread is not a prediction interval',
         'continuity': 'M05B numerical engine unchanged'},
        {'model_id': 'ELASTIC_NET', 'family': 'Elastic Net shrinkage challenger',
         'implementation': 'L1/L2 regularization; fold-local transforms; chronological inner alpha selection or fixed fallback',
         'role': 'Tests whether regularization and stable low-dimensional structure explain any gain',
         'continuity': 'New challenger; never represented as an earlier completed result'},
    ])
