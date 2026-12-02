"""M05 v3 matched-source experiment orchestration; no acquisition or adoption.

The caller supplies a fully eligible joint cohort and its financial targets.
Every model/source comparison uses the exact same task rows and anchors.
"""
import hashlib
import json
import math
import time

import numpy as np
import pandas as pd

if 'fit_predict_model' not in globals():
    from models_core import fit_predict_model, M05V3_MODEL_IDS

M05V3_EXPERIMENT_VERSION = 'm05_v3_matched_joint_experiment_1.0'
M05V3_VARIANTS = {
    'FINANCIAL': ('financial',),
    'SEARCH_ONLY': ('financial', 'search'),
    'YOUTUBE_ONLY': ('financial', 'youtube'),
    'APPLE_ONLY': ('financial', 'apple'),
    'ALL_SOURCES': ('financial', 'search', 'youtube', 'apple'),
    'NO_SEARCH': ('financial', 'youtube', 'apple'),
    'NO_YOUTUBE': ('financial', 'search', 'apple'),
    'NO_APPLE': ('financial', 'search', 'youtube'),
    'NO_INTERACTION': ('financial', 'search', 'youtube', 'apple'),
}
M05V3_CONTRASTS = (
    ('FINANCIAL', 'SEARCH_ONLY', 'SEARCH_ON_MATCHED_FINANCIAL'),
    ('FINANCIAL', 'YOUTUBE_ONLY', 'YOUTUBE_ON_MATCHED_FINANCIAL'),
    ('FINANCIAL', 'APPLE_ONLY', 'APPLE_ON_MATCHED_FINANCIAL'),
    ('FINANCIAL', 'ALL_SOURCES', 'ALL_SOURCES_ON_MATCHED_FINANCIAL'),
    ('NO_SEARCH', 'ALL_SOURCES', 'SEARCH_CONDITIONAL_ON_OTHER_SOURCES'),
    ('NO_YOUTUBE', 'ALL_SOURCES', 'YOUTUBE_CONDITIONAL_ON_OTHER_SOURCES'),
    ('NO_APPLE', 'ALL_SOURCES', 'APPLE_CONDITIONAL_ON_OTHER_SOURCES'),
    ('NO_INTERACTION', 'ALL_SOURCES', 'DECLARED_INTERACTION_CONTRAST'),
)
_M05V3_PREDICTION_COLUMNS = ['task_id', 'forecast_origin', 'target_quarter', 'horizon',
    'calendar_horizon', 'evaluation_track', 'model_id', 'variant', 'mean_usd_m',
    'median_usd_m', 'actual_usd_m', 'error_usd_m', 'absolute_error_usd_m', 'crps_usd_m',
    'p10_usd_m', 'p90_usd_m', 'width80_usd_m', 'hit80', 'common_training_sha256']


def _ev_json(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      default=lambda v: v.item() if isinstance(v, np.generic) else str(v))


def _ev_seed(seed, *keys):
    value = '|'.join(map(str, [seed, *keys])).encode()
    return int.from_bytes(hashlib.sha256(value).digest()[:4], 'little') % (2**31 - 1)


def m05v3_crps(samples, actual):
    values = np.sort(np.asarray(samples, dtype=float).reshape(-1))
    if not len(values) or not np.isfinite(values).all() or not math.isfinite(float(actual)):
        raise ValueError('CRPS requires finite samples and a realized outcome.')
    n = len(values)
    half_pair_distance = np.dot(2*np.arange(1, n+1)-n-1, values)/(n*n)
    return float(np.mean(np.abs(values-actual)) - half_pair_distance)


def _ev_anchor(task, draws, seed):
    # Preserve the exact M05B anchor distribution and mean, using only the
    # same disclosed training residuals supplied to every other comparison.
    y = np.asarray(task['y_train'], dtype=float)
    sd = max(0.05, float(np.sqrt(np.mean(y**2))))
    rng = np.random.default_rng(seed)
    return {'draws': rng.normal(-.5*sd*sd, sd, size=(draws, 1)),
        'expected_exp_residual': np.ones(1), 'model_feature_names': [],
        'formula': 'E[R_target]=disclosed R_target_minus4*exp(median(recent disclosed US logYoY))',
        'diagnostics': {'engine': 'PRESERVED_MEAN_ANCHOR', 'noise_sd': sd,
            'mean_preserving_lognormal': True,
            'noise_rule': 'max(0.05,RMS of matched already-disclosed training anchor residuals)',
            'empirically_calibrated': False}, 'transform_ledger': pd.DataFrame()}


def _ev_empty(reason, prepared=None):
    return {'status': reason, 'history': pd.DataFrame(columns=_M05V3_PREDICTION_COLUMNS),
        'current': pd.DataFrame(columns=_M05V3_PREDICTION_COLUMNS), 'scores': pd.DataFrame(),
        'paired_differences': pd.DataFrame(), 'ablation_summary': pd.DataFrame(),
        'draws': pd.DataFrame(), 'diagnostics': {'reason': reason,
            'upstream_status': (prepared or {}).get('status'), 'models_fitted': 0},
        'transform_ledger': pd.DataFrame(), 'fits_count': 0, 'models_fitted': 0,
        'anchor_predictions': 0, 'winner_selected': False,
        'experiment_version': M05V3_EXPERIMENT_VERSION}


def _ev_validate_tasks(tasks, groups):
    required_groups = {'financial', 'search', 'youtube', 'apple'}
    if set(groups) != required_groups:
        raise ValueError('Primary full-joint experiment requires exactly financial/search/youtube/apple groups; absent groups are not silently dropped.')
    all_names = [name for group in ('financial', 'search', 'youtube', 'apple') for name in groups[group]]
    if any(not groups[group] for group in required_groups) or len(set(all_names)) != len(all_names):
        raise ValueError('Every source group requires distinct named predictors.')
    seen = set()
    required = ['task_id', 'forecast_origin', 'target_quarter', 'horizon', 'evaluation_track',
        'X_train', 'y_train', 'X_new', 'train_target_quarters', 'train_origins',
        'train_disclosed_at', 'revenue_scale', 'target_prev_year_revenue',
        'actual_us_revenue', 'forecast_steps', 'common_training_sha256', 'n_train']
    for task in tasks:
        missing = [key for key in required if key not in task]
        if missing:
            raise ValueError('Incomplete prepared task: ' + ','.join(missing))
        identity = tuple(str(task[key]) for key in ('forecast_origin', 'target_quarter', 'horizon', 'evaluation_track'))
        if identity in seen:
            raise ValueError('Duplicate forecast-origin/target/horizon/track task.')
        seen.add(identity)
        X, new = task['X_train'], task['X_new']
        if not isinstance(X, pd.DataFrame) or not isinstance(new, pd.DataFrame) or len(new) != 1:
            raise ValueError('Every task requires named training X and exactly one prediction row.')
        if list(X) != list(new) or set(X) != set(all_names):
            raise ValueError('A task does not contain the full declared joint feature set.')
        y = np.asarray(task['y_train'], dtype=float)
        if (len(X) != int(task['n_train']) or len(y) != len(X) or y.ndim != 1
                or not np.isfinite(y).all() or not np.isfinite(X.to_numpy(float)).all()
                or not np.isfinite(new.to_numpy(float)).all()):
            raise ValueError('Prepared common cohort has invalid/missing outcomes or predictors.')
        for key in ('train_target_quarters', 'train_origins', 'train_disclosed_at'):
            if len(task[key]) != len(y):
                raise ValueError('Training chronology length mismatch: ' + key)
        if not str(task['common_training_sha256']):
            raise ValueError('The caller must identify the shared training cohort.')
        for key in ('revenue_scale', 'target_prev_year_revenue'):
            if not math.isfinite(float(task[key])) or float(task[key]) <= 0:
                raise ValueError('Financial anchor and prior-year revenue must be known positive values.')
        actual = float(task['actual_us_revenue'])
        track = task['evaluation_track']
        if track == 'CURRENT_FROZEN_FORECAST_UNSCORED':
            if math.isfinite(actual):
                raise ValueError('An observed outcome cannot be presented as an unscored current forecast.')
        elif track in {'H_REVISED_VINTAGE_COHORT_EXPLORATORY', 'H_POINT_IN_TIME_RECONSTRUCTION'}:
            if not math.isfinite(actual) or actual <= 0:
                raise ValueError('Historical scoring requires a positive realized revenue label.')
        else:
            raise ValueError('Unknown evaluation track: ' + str(track))


def _ev_prediction_record(task, model_id, variant, prediction, seconds):
    residual = np.asarray(prediction['draws'], dtype=float).reshape(-1)
    money = float(task['revenue_scale'])*np.exp(residual)
    mean = float(task['revenue_scale'])*float(np.asarray(prediction['expected_exp_residual']).reshape(-1)[0])
    if not np.isfinite(money).all() or not math.isfinite(mean) or mean <= 0:
        raise ArithmeticError('Nonfinite original-currency predictive distribution.')
    q = np.quantile(money, [.025, .10, .50, .90, .975])
    actual = float(task['actual_us_revenue'])
    scored = math.isfinite(actual)
    diag = prediction['diagnostics']
    row = {key: task[key] for key in ('task_id', 'forecast_origin', 'target_quarter', 'horizon',
                                    'evaluation_track', 'common_training_sha256')}
    row.update(calendar_horizon=int(task['horizon']), model_id=model_id, variant=variant,
        training_pairs=int(task['n_train']), training_target_first=str(task['train_target_quarters'][0]),
        training_target_last=str(task['train_target_quarters'][-1]),
        steps_from_last_training_target=int(task['forecast_steps']),
        model_feature_names='|'.join(prediction.get('model_feature_names', [])),
        mean_usd_m=mean, p025_usd_m=float(q[0]), p10_usd_m=float(q[1]),
        median_usd_m=float(q[2]), p90_usd_m=float(q[3]), p975_usd_m=float(q[4]),
        anchor_usd_m=float(task['revenue_scale']),
        expected_yoy_pct=100*(mean/float(task['target_prev_year_revenue'])-1),
        actual_usd_m=actual, error_usd_m=mean-actual if scored else np.nan,
        absolute_error_usd_m=abs(mean-actual) if scored else np.nan,
        crps_usd_m=m05v3_crps(money, actual) if scored else np.nan,
        hit80=bool(q[1] <= actual <= q[3]) if scored else None,
        width80_usd_m=float(q[3]-q[1]), fit_seconds=float(seconds),
        mcmc_status=diag.get('mcmc_status', 'NOT_APPLICABLE'),
        interval_status='MODEL_CONDITIONAL_NOT_EMPIRICALLY_CALIBRATED',
        evaluation_is_new_blind_test=False,
        already_seen_2026q2_q3=str(task['target_quarter']) in {'2026Q2', '2026Q3'},
        model_adoption='EXPERIMENTAL_NOT_AUTOMATICALLY_ADOPTED',
        formula=prediction.get('formula', ''),
        mean_method='EXPECTED_EXP_RESIDUAL_WITH_FINANCIAL_ANCHOR',
        score_unit='USD_MILLION')
    return row, money, residual


def m05v3_score_table(history):
    if history.empty:
        return pd.DataFrame()
    keys = ['evaluation_track', 'horizon', 'model_id', 'variant']
    result = []
    for identity, group in history.groupby(keys, dropna=False, sort=False):
        if group.target_quarter.duplicated().any():
            raise ValueError('Repeated evaluation target within a scoring series; predeclare one origin per target before claiming independent quarters.')
        error = group.error_usd_m.to_numpy(float)
        actual = group.actual_usd_m.to_numpy(float)
        if not np.isfinite(error).all() or not np.isfinite(actual).all():
            raise ValueError('Unscored forecasts cannot enter historical model scores.')
        result.append(dict(zip(keys, identity)) | {'calendar_horizon': int(identity[1]),
            'evaluation_quarters': len(group), 'evaluation_targets': '|'.join(sorted(group.target_quarter.astype(str))),
            'mae_usd_m': float(np.mean(np.abs(error))), 'rmse_usd_m': float(np.sqrt(np.mean(error**2))),
            'wape_pct': 100*float(np.abs(error).sum()/np.abs(actual).sum()),
            'bias_usd_m': float(np.mean(error)), 'crps_usd_m': float(group.crps_usd_m.mean()),
            'coverage80_pct': 100*float(group.hit80.eq(True).mean()),
            'hit80_n': int(group.hit80.eq(True).sum()), 'mean_width80_usd_m': float(group.width80_usd_m.mean()),
            'mcmc_flags': int(group.mcmc_status.eq('CHECK_CHAIN_DISAGREEMENT').sum()),
            'scoring_scope': 'MATCHED_FULL_JOINT_COHORT_ONLY', 'winner_selected': False})
    return pd.DataFrame(result)


def m05v3_paired_differences(history):
    if history.empty:
        return pd.DataFrame()
    keys = ['task_id', 'forecast_origin', 'target_quarter', 'horizon', 'evaluation_track', 'model_id']
    records = []
    for reference, alternative, contrast in M05V3_CONTRASTS:
        a = history.loc[history.variant.eq(reference)]
        b = history.loc[history.variant.eq(alternative)]
        if a.empty or b.empty:
            continue
        joined = a.merge(b, on=keys, suffixes=('_reference', '_alternative'), validate='one_to_one')
        if len(joined) != len(a) or len(joined) != len(b):
            raise ValueError('A paired contrast is missing a model/origin/target on one side.')
        if not joined.common_training_sha256_reference.eq(joined.common_training_sha256_alternative).all():
            raise ValueError('Paired source variants have different training cohort hashes.')
        if not np.array_equal(joined.actual_usd_m_reference.to_numpy(), joined.actual_usd_m_alternative.to_numpy()):
            raise ValueError('Paired variants have different realized outcomes.')
        for item in joined.to_dict('records'):
            records.append({key: item[key] for key in keys} | {'reference': reference,
                'alternative': alternative, 'contrast': contrast,
                'common_training_sha256': item['common_training_sha256_reference'],
                'training_pairs': item['training_pairs_reference'],
                'actual_usd_m': item['actual_usd_m_reference'],
                'reference_mean_usd_m': item['mean_usd_m_reference'],
                'alternative_mean_usd_m': item['mean_usd_m_alternative'],
                'reference_abs_error_usd_m': item['absolute_error_usd_m_reference'],
                'alternative_abs_error_usd_m': item['absolute_error_usd_m_alternative'],
                'mae_gain_usd_m': item['absolute_error_usd_m_reference']-item['absolute_error_usd_m_alternative'],
                'crps_gain_usd_m': item['crps_usd_m_reference']-item['crps_usd_m_alternative'],
                'reference_mcmc_status': item['mcmc_status_reference'],
                'alternative_mcmc_status': item['mcmc_status_alternative'],
                'gain_direction': 'POSITIVE_FAVORS_ALTERNATIVE',
                'interpretation': 'CONDITIONAL_PREDICTIVE_DEPENDENCE_NOT_CAUSAL_ATTRIBUTION',
                'contrast_limit': 'RF additive contrast also changes tree depth from 1 to 2.' if contrast=='DECLARED_INTERACTION_CONTRAST' and item['model_id']=='RF' else 'Source removal also removes any declared interaction involving that source.'})
    return pd.DataFrame(records)


def m05v3_ablation_summary(paired):
    if paired.empty:
        return pd.DataFrame()
    keys = ['evaluation_track', 'horizon', 'model_id', 'reference', 'alternative', 'contrast']
    rows = []
    for identity, group in paired.groupby(keys, dropna=False, sort=False):
        gains = group.mae_gain_usd_m.to_numpy(float)
        count = len(group)
        omit_one = (gains.sum()-gains)/(count-1) if count > 1 else np.array([np.nan])
        reference_mae = float(group.reference_abs_error_usd_m.mean())
        alternative_mae = float(group.alternative_abs_error_usd_m.mean())
        rows.append(dict(zip(keys, identity)) | {'evaluation_quarters': count,
            'evaluation_targets': '|'.join(sorted(group.target_quarter.astype(str))),
            'reference_mae_usd_m': reference_mae, 'alternative_mae_usd_m': alternative_mae,
            'mae_gain_usd_m': float(gains.mean()),
            'mae_gain_pct': 100*(reference_mae-alternative_mae)/reference_mae if reference_mae else np.nan,
            'crps_gain_usd_m': float(group.crps_gain_usd_m.mean()),
            'better_absolute_error_quarters': int((gains>0).sum()),
            'worse_absolute_error_quarters': int((gains<0).sum()),
            'leave_one_target_out_gain_min': float(omit_one.min()),
            'leave_one_target_out_gain_max': float(omit_one.max()),
            'leave_one_out_note': 'Omit one scored target from mean losses; no refit and no independent statistical validation.',
            'inference': 'DESCRIPTIVE_PAIRED_EXPLORATORY_DIFFERENCE',
            'automatic_model_adoption': False})
    return pd.DataFrame(rows)


def run_m05v3_experiment(prepared, cfg=None):
    """Run eligible common tasks; return a declared no-fit result when absent."""
    cfg = dict(cfg or {})
    mode = str(cfg.get('RUN_MODE', 'PREPARE')).strip().upper()
    if mode not in {'PREPARE', 'FIT_RETROSPECTIVE', 'FIT_POINT_IN_TIME'}:
        raise ValueError('RUN_MODE must be PREPARE, FIT_RETROSPECTIVE, or FIT_POINT_IN_TIME; an unknown mode cannot start a fit.')
    if mode == 'PREPARE':
        return _ev_empty('PREPARATION_ONLY_NO_MODEL_FIT', prepared)
    tasks = list(prepared.get('tasks', []))
    if not tasks:
        return _ev_empty('NO_ELIGIBLE_FULL_JOINT_TASKS', prepared)
    groups = cfg.get('FEATURE_GROUPS') or prepared.get('feature_groups')
    if not groups:
        raise ValueError('Declare financial/search/youtube/apple feature groups before fitting.')
    _ev_validate_tasks(tasks, groups)
    models = list(cfg.get('MODELS', M05V3_MODEL_IDS))
    variants = list(cfg.get('VARIANTS', M05V3_VARIANTS))
    if not models or len(set(models)) != len(models) or any(model not in M05V3_MODEL_IDS for model in models):
        raise ValueError('MODELS must be a nonempty unique subset of the five declared families.')
    if not variants or len(set(variants)) != len(variants) or any(variant not in M05V3_VARIANTS for variant in variants):
        raise ValueError('Unknown or duplicate source variant.')
    if 'FINANCIAL' not in variants or 'ALL_SOURCES' not in variants:
        raise ValueError('A prepared primary joint experiment requires FINANCIAL and ALL_SOURCES on the same tasks.')
    count = cfg.get('PREDICTIVE_DRAWS', 600)
    if isinstance(count, (bool, np.bool_)) or int(count) != count or count < 20:
        raise ValueError('PREDICTIVE_DRAWS must be an integer at least 20.')
    count = int(count)
    records, draws, transformations = [], [], []
    diagnostics = {}
    fits, anchors = 0, 0
    progress = cfg.get('PROGRESS')
    for task in tasks:
        combinations = [('B1_ANCHOR', 'ANCHOR')] + [(model, variant) for model in models for variant in variants]
        for model_id, variant in combinations:
            started = time.monotonic()
            seed = _ev_seed(cfg.get('SEED', 20261129), task['target_quarter'], task['horizon'], model_id)
            if model_id == 'B1_ANCHOR':
                prediction = _ev_anchor(task, count, seed)
                anchors += 1
            else:
                selected = {group: groups[group] for group in M05V3_VARIANTS[variant]}
                columns = [name for names in selected.values() for name in names]
                model_cfg = dict(cfg)
                model_cfg.update(SEED=seed, PREDICTIVE_DRAWS=count,
                    INTERACTION=variant != 'NO_INTERACTION',
                    INTERACTION_PAIRS=[('search_factor', 'apple_factor')])
                prediction = fit_predict_model(model_id, task['X_train'][columns], task['y_train'],
                    task['X_new'][columns], training_quarters=task['train_target_quarters'],
                    forecast_steps=task['forecast_steps'], feature_groups=selected, config=model_cfg,
                    training_origins=task['train_origins'], training_label_available_at=task['train_disclosed_at'])
                fits += 1
            row, money, residual = _ev_prediction_record(task, model_id, variant, prediction, time.monotonic()-started)
            records.append(row)
            key = '|'.join(str(row[name]) for name in ('task_id', 'model_id', 'variant'))
            diagnostics[key] = prediction['diagnostics']
            draw_frame = pd.DataFrame({'draw_id': np.arange(len(money)), 'revenue_usd_m': money, 'residual_log': residual})
            for field in ('task_id', 'forecast_origin', 'target_quarter', 'horizon', 'evaluation_track', 'model_id', 'variant'):
                draw_frame[field] = row[field]
            draws.append(draw_frame)
            ledger = prediction.get('transform_ledger', pd.DataFrame()).copy()
            if not ledger.empty:
                for field in ('task_id', 'forecast_origin', 'target_quarter', 'horizon', 'model_id', 'variant', 'common_training_sha256'):
                    ledger[field] = row[field]
                transformations.append(ledger)
        if callable(progress):
            progress(f"M05 task complete | target={task['target_quarter']} | horizon={task['horizon']} | fitted={fits} | same joint cohort")
    frame = pd.DataFrame(records)
    current = frame.loc[frame.evaluation_track.eq('CURRENT_FROZEN_FORECAST_UNSCORED')].reset_index(drop=True)
    history = frame.loc[~frame.evaluation_track.eq('CURRENT_FROZEN_FORECAST_UNSCORED')].reset_index(drop=True)
    paired = m05v3_paired_differences(history)
    return {'status': 'EXPERIMENT_COMPUTED_NOT_ADOPTED', 'history': history, 'current': current,
        'scores': m05v3_score_table(history), 'paired_differences': paired,
        'ablation_summary': m05v3_ablation_summary(paired),
        'draws': pd.concat(draws, ignore_index=True) if draws else pd.DataFrame(),
        'diagnostics': diagnostics,
        'transform_ledger': pd.concat(transformations, ignore_index=True) if transformations else pd.DataFrame(),
        'fits_count': fits, 'models_fitted': fits, 'anchor_predictions': anchors,
        'winner_selected': False, 'experiment_version': M05V3_EXPERIMENT_VERSION,
        'primary_interaction_pair': ['search_factor', 'apple_factor'],
        'model_intervals_empirically_calibrated': False,
        'feature_importance_interpretation': 'Matched-source removal measures predictive dependence, not causal marketing effectiveness.'}
