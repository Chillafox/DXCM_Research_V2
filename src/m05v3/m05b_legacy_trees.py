"""Self-contained, strongly regularized financial/search comparators for05B.

The BART implementation is a deliberately restricted Bayesian sum of weak trees,
not a wrapper around a forest or an unrestricted off-the-shelf BART package.
Its finite training-X-dependent tree space permits exact collapsed Gibbs tree
updates. Model draws are conditional, not empirically calibrated intervals.

Method: Chipman, George & McCulloch (2010), doi:10.1214/09-AOAS285,
https://arxiv.org/abs/0806.3286 . The finite-depth/split/grid restrictions below
are this project's implementation choices, not defaults from that paper.
RF API: https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html
"""
import math
import numpy as np

M05_TREE_VERSION = "m05b-financial-search-trees-1.0.0"


def _m05_tree_inputs(X, y, X_new, draws, prior_scale, feature_names):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    X_new = np.asarray(X_new, dtype=float)
    if X.ndim == 1:
        X = X[:, None]
    if X_new.ndim == 1:
        X_new = X_new.reshape(-1, 1) if X.shape[1] == 1 else X_new.reshape(1, -1)
    if X.ndim != 2 or X_new.ndim != 2 or X.shape[1] != X_new.shape[1]:
        raise ValueError('Training/prediction X must have matching feature dimensions.')
    if y.ndim != 1 or len(X) != len(y) or len(y) < 4 or not 1 <= X.shape[1] <= 6 or not len(X_new):
        raise ValueError('Small tree comparator needs >=4 complete rows, 1–6 predictors, a1-D y and nonempty prediction rows.')
    if not all(np.isfinite(a).all() for a in (X, y, X_new)):
        raise ValueError('Tree inputs must be finite; imputation belongs inside the training fold.')
    if isinstance(draws, (bool, np.bool_)) or not isinstance(draws, (int, np.integer)) or draws < 20:
        raise ValueError('draws must be an integer >=20.')
    if not np.isfinite(prior_scale) or not 0 < prior_scale <= 4:
        raise ValueError('prior_scale must be in (0,4].')
    names = list(feature_names) if feature_names is not None else [f'x{j}' for j in range(X.shape[1])]
    names = list(map(str, names))
    if len(names) != X.shape[1] or len(set(names)) != len(names):
        raise ValueError('feature_names must uniquely name every predictor.')
    return X, y, X_new, names


def _m05_tree_times(training_time_index, n):
    if training_time_index is None:
        return np.arange(n, dtype=int)
    times = np.asarray(training_time_index, dtype=float)
    if (times.ndim != 1 or len(times) != n or not np.isfinite(times).all()
            or (times != np.floor(times)).any() or (np.diff(times) <= 0).any()):
        raise ValueError('training_time_index must contain strictly increasing integer quarter ordinals.')
    return times.astype(int)


def _m05_tree_pairs(names, interaction, interaction_pairs):
    if not interaction:
        return []
    raw = ([(0, 1)] if len(names) == 2 else []) if interaction_pairs is None else list(interaction_pairs)
    if len(raw) > 1:
        raise ValueError('05B BART allows at most one predeclared cross-feature pair.')
    pairs = []
    for pair in raw:
        if len(pair) != 2:
            raise ValueError('An interaction pair must name exactly two inputs.')
        resolved = []
        for item in pair:
            if isinstance(item, str):
                if item not in names:
                    raise ValueError(f'Interaction input {item!r} is absent; omit its pair for that ablation.')
                resolved.append(names.index(item))
            elif isinstance(item, (int, np.integer)) and not isinstance(item, (bool, np.bool_)):
                resolved.append(int(item))
            else:
                raise ValueError('Interaction entries must be input names or integer column indices.')
        a, b = resolved
        if a == b or min(a, b) < 0 or max(a, b) >= len(names):
            raise ValueError('Interaction pair must identify two different existing inputs.')
        pairs.append(tuple(sorted((a, b))))
    return pairs


def _m05_small_tree_space(X, X_new, interaction=True, min_leaf=3, interaction_pairs=None):
    """Enumerate the exact finite support of the depth-restricted tree prior.

    Candidate cutpoints use only training X: up to 3 adjacent-value midpoints
    per predictor, at predeclared evenly spaced valid positions. Within a node,
    choose an eligible variable uniformly and one of its eligible cutpoints
    uniformly. A node with no valid split is terminal with probability 1.
    """
    n, p = X.shape
    pairs = _m05_tree_pairs([f'x{j}' for j in range(p)], interaction, interaction_pairs)
    cuts = []
    for j in range(p):
        u = np.unique(X[:, j])
        mids = u[:-1] / 2.0 + u[1:] / 2.0
        mids = np.asarray([v for v in mids if min(np.sum(X[:, j] <= v), np.sum(X[:, j] > v)) >= min_leaf])
        if len(mids) > 3:
            mids = mids[np.unique(np.rint(np.linspace(0, len(mids) - 1, 3)).astype(int))]
        cuts.append(mids)
    alpha, beta, max_depth = 0.55, 2.0, 2

    def enumerate_node(idx, new_idx, depth=0, root_feature=None):
        eligible = {}
        if depth < max_depth:
            if root_feature is None:
                js = range(p)
            else:
                allowed = {root_feature}
                for a, b in pairs:
                    if root_feature == a:
                        allowed.add(b)
                    elif root_feature == b:
                        allowed.add(a)
                js = sorted(allowed)
            for j in js:
                valid = [float(c) for c in cuts[j]
                         if min(np.sum(X[idx, j] <= c), np.sum(X[idx, j] > c)) >= min_leaf]
                if valid:
                    eligible[j] = valid
        if not eligible:
            return [(None, 0.0, [idx], [new_idx])]
        split_p = alpha / (1.0 + depth) ** beta
        out = [(None, math.log1p(-split_p), [idx], [new_idx])]
        for j, jsplits in eligible.items():
            root_lp = math.log(split_p) - math.log(len(eligible)) - math.log(len(jsplits))
            for cut in jsplits:
                left = idx[X[idx, j] <= cut]
                right = idx[X[idx, j] > cut]
                new_left = new_idx[X_new[new_idx, j] <= cut]
                new_right = new_idx[X_new[new_idx, j] > cut]
                root_next = j if root_feature is None else root_feature
                left_trees = enumerate_node(left, new_left, depth + 1, root_next)
                right_trees = enumerate_node(right, new_right, depth + 1, root_next)
                for lt, lp, li, ln in left_trees:
                    for rt, rp, ri, rn in right_trees:
                        out.append(((j, cut, lt, rt), root_lp + lp + rp, li + ri, ln + rn))
        return out

    trees = enumerate_node(np.arange(n), np.arange(len(X_new)))
    s = len(trees)
    z = np.zeros((s, 4, n), dtype=float)
    znew = np.zeros((s, 4, len(X_new)), dtype=float)
    log_prior = np.empty(s)
    leaves = np.empty(s, dtype=int)
    structures = []
    for k, (tree, lp, idxs, new_idxs) in enumerate(trees):
        for leaf, (idx, new_idx) in enumerate(zip(idxs, new_idxs)):
            z[k, leaf, idx] = 1.0
            znew[k, leaf, new_idx] = 1.0
        log_prior[k] = lp
        leaves[k] = len(idxs)
        structures.append(tree)
    # This should already sum to 1 by recursive construction. The normalization
    # removes floating point drift, rather than making a uniform tree prior.
    prior_total = float(np.exp(log_prior).sum())
    if not np.isclose(prior_total, 1.0, atol=1e-10):
        raise RuntimeError('Finite tree prior failed normalization.')
    log_prior -= math.log(prior_total)
    if not np.all(z.sum(axis=1) == 1) or not np.all(znew.sum(axis=1) == 1):
        raise RuntimeError('A tree does not partition its training/prediction rows.')
    return {'z': z, 'znew': znew, 'counts': z.sum(axis=2), 'log_prior': log_prior,
            'leaves': leaves, 'structures': structures, 'cuts': cuts,
            'alpha': alpha, 'beta': beta, 'max_depth': max_depth, 'interaction_pairs': pairs}


def _m05_categorical_logp(logp, rng):
    p = np.exp(logp - np.max(logp))
    cdf = np.cumsum(p)
    return min(int(np.searchsorted(cdf, rng.random() * cdf[-1], side='right')), len(p) - 1)


def _m05_split_rhat(chains):
    """Classical split R-hat for prediction means/sigma, not rank-normalized."""
    a = np.asarray(chains, dtype=float)
    if a.ndim == 2:
        a = a[:, :, None]
    k = a.shape[1] // 2
    if k < 4:
        return [None] * a.shape[-1]
    halves = np.concatenate([a[:, :k, :], a[:, -k:, :]], axis=0)
    within = np.var(halves, axis=1, ddof=1).mean(axis=0)
    between = k * np.var(halves.mean(axis=1), axis=0, ddof=1)
    var_hat = (k - 1) / k * within + between / k
    out = []
    for w, v in zip(within, var_hat):
        out.append(float(np.sqrt(v / w)) if w > 1e-16 else None)
    return out


def m05_bart_predict(X, y, X_new, *, draws=600, seed=20261124,
                     forecast_steps=2, feature_names=None, interaction=True,
                     prior_scale=1.0, interaction_pairs=None,
                     training_time_index=None):
    """Restricted BART predictive draws for residual log revenue growth.

    y must already equal the target log YoY growth minus its disclosed financial
    anchor; this function adds neither the anchor nor the dollar revenue base.
    No chronology is inferred from array order and no future y is read.
    """
    X, y, X_new, names = _m05_tree_inputs(X, y, X_new, draws, prior_scale, feature_names)
    times = _m05_tree_times(training_time_index, len(y))
    pairs = _m05_tree_pairs(names, interaction, interaction_pairs)
    if int(forecast_steps) != forecast_steps or forecast_steps < 1:
        raise ValueError('forecast_steps must be a positive integer.')
    space = _m05_small_tree_space(X, X_new, interaction=interaction, min_leaf=3, interaction_pairs=pairs)
    z, znew, counts = space['z'], space['znew'], space['counts']
    active = counts > 0
    n, nnew, ntree = len(y), len(X_new), 12
    leaf_sd = 0.12 * float(prior_scale) / math.sqrt(ntree)
    tau2 = leaf_sd ** 2
    # Finite sigma support prevents claiming finite original-currency moments
    # from a Student-t law on log revenue. The chosen discrete prior is part
    # of this restricted model; boundary mass is reported, not hidden.
    sigma_grid = np.geomspace(0.025, 0.60, 41)
    edges = np.empty(len(sigma_grid) + 1)
    edges[1:-1] = (sigma_grid[:-1] + sigma_grid[1:]) / 2
    edges[0], edges[-1] = sigma_grid[0], sigma_grid[-1]
    sigma_prior_scale = 0.12
    cdf_edges = np.asarray([math.erf(v / (sigma_prior_scale * math.sqrt(2))) for v in edges])
    prior_mass = np.diff(cdf_edges)
    sigma_logprior = np.log(prior_mass / prior_mass.sum())
    variance = sigma_grid ** 2
    # Reuse sigma-dependent collapsed likelihood pieces for all Gibbs updates.
    denom = variance[:, None, None] + tau2 * counts[None, :, :]
    quad_weight = tau2 / (variance[:, None, None] * denom)
    logdet = np.log1p(tau2 * counts[None, :, :] / variance[:, None, None]).sum(axis=2)
    posterior_var = tau2 * variance[:, None, None] / denom
    posterior_var *= active[None, :, :]
    posterior_coef = tau2 / denom
    posterior_coef *= active[None, :, :]
    retained = max(100, int(math.ceil(draws / 2)))
    burn = 150
    chain_means, chain_sigmas, chain_leaves = [], [], []
    for chain in range(2):
        rng = np.random.default_rng(int(seed) + 1009 * chain)
        train_tree = np.zeros((ntree, n))
        new_tree = np.zeros((ntree, nnew))
        structure_idx = np.zeros(ntree, dtype=int)
        if chain:
            for t in range(ntree):
                k = _m05_categorical_logp(space['log_prior'], rng)
                leaf = rng.normal(0, leaf_sd, 4) * active[k]
                train_tree[t] = leaf @ z[k]
                new_tree[t] = leaf @ znew[k]
                structure_idx[t] = k
        fitted = train_tree.sum(axis=0)
        sigidx = int(np.argmin(abs(sigma_grid - (0.08 if not chain else 0.20))))
        means, sigmas, leaf_n = [], [], []
        for iteration in range(burn + retained):
            for t in range(ntree):
                residual = y - fitted + train_tree[t]
                sums = np.einsum('sln,n->sl', z, residual, optimize=False)
                log_weight = space['log_prior'] + .5 * (
                    (quad_weight[sigidx] * sums ** 2).sum(axis=1) - logdet[sigidx])
                k = _m05_categorical_logp(log_weight, rng)
                leaf_mean = posterior_coef[sigidx, k] * sums[k]
                leaf = leaf_mean + rng.normal(size=4) * np.sqrt(posterior_var[sigidx, k])
                old = train_tree[t].copy()
                train_tree[t] = leaf @ z[k]
                new_tree[t] = leaf @ znew[k]
                fitted += train_tree[t] - old
                structure_idx[t] = k
            sse = float(np.sum((y - fitted) ** 2))
            sigidx = _m05_categorical_logp(sigma_logprior - n * np.log(sigma_grid) - .5 * sse / variance, rng)
            if iteration >= burn:
                means.append(new_tree.sum(axis=0).copy())
                sigmas.append(float(sigma_grid[sigidx]))
                leaf_n.append(float(space['leaves'][structure_idx].mean()))
        chain_means.append(np.asarray(means))
        chain_sigmas.append(np.asarray(sigmas))
        chain_leaves.append(np.asarray(leaf_n))
    mu_all = np.concatenate(chain_means, axis=0)
    sigma_all = np.concatenate(chain_sigmas)
    # Randomly take the requested number WITHOUT replacement. Each selected
    # posterior state gets a fresh observation error; none is a tree spread.
    rng = np.random.default_rng(int(seed) + 99001)
    take = rng.choice(len(mu_all), size=int(draws), replace=False)
    mu_draws, noise_sd = mu_all[take], sigma_all[take]
    predictive = mu_draws + rng.normal(size=mu_draws.shape) * noise_sd[:, None]
    rhats = _m05_split_rhat(chain_means)
    sigma_rhat = _m05_split_rhat(chain_sigmas)[0]
    finite_rhats = [r for r in rhats + [sigma_rhat] if r is not None]
    lower_mass = float(np.mean(sigma_all == sigma_grid[0]))
    upper_mass = float(np.mean(sigma_all == sigma_grid[-1]))
    out_of_range = ((X_new < X.min(axis=0)) | (X_new > X.max(axis=0))).any(axis=1)
    diagnostics = {
        'model': 'FINITE_SHALLOW_BART', 'implementation': 'EXACT_COLLAPSED_GIBBS_FINITE_TREE_SPACE',
        'version': M05_TREE_VERSION,
        'n_train': int(n), 'n_predictors': int(X.shape[1]), 'feature_names': names,
        'training_time_index': times.tolist(), 'training_quarter_gaps': np.diff(times).tolist(),
        'trees': ntree, 'max_depth': 2, 'min_leaf': 3,
        'finite_structures': int(len(z)), 'global_training_cutpoints': [c.tolist() for c in space['cuts']],
        'interaction_enabled': bool(pairs), 'interaction_requested': bool(interaction),
        'interaction_pairs': [[names[a], names[b]] for a, b in pairs],
        'interaction_policy': 'Cross-variable tree paths restricted to the one declared pair; other trees remain univariate.',
        'tree_prior': {'split_alpha': space['alpha'], 'split_beta': space['beta'],
                       'variable': 'uniform over node-eligible variables within declared cross-pair restriction',
                       'cut': 'uniform over node-eligible training-only candidates',
                       'forced_terminal': 'depth 2 or no legal split'},
        'leaf_prior_sd': float(leaf_sd), 'sum_prior_sd_at_a_point': float(math.sqrt(ntree) * leaf_sd),
        'prior_scale': float(prior_scale),
        'sigma_prior': 'finite 41-point grid weighted by truncated HalfNormal(0.12) cell masses',
        'sigma_grid_bounds': [float(sigma_grid[0]), float(sigma_grid[-1])],
        'sigma_lower_boundary_mass': lower_mass, 'sigma_upper_boundary_mass': upper_mass,
        'posterior_noise_sd_median': float(np.median(sigma_all)),
        'chains': 2, 'burn_per_chain': burn, 'retained_per_chain': retained,
        'posterior_states_available': int(len(mu_all)), 'predictive_draws': int(draws),
        'monte_carlo_status': 'CORRELATED_MCMC_STATES_WITH_FRESH_OBSERVATION_NOISE',
        'classical_split_rhat_predictive_mean': rhats, 'classical_split_rhat_sigma': sigma_rhat,
        'mcmc_status': ('CHECK_CHAIN_DISAGREEMENT' if finite_rhats and max(finite_rhats) > 1.10 else 'NO_LARGE_CLASSICAL_SPLIT_RHAT_FLAG'),
        'rhat_limit': 'Classical split R-hat is a diagnostic, not convergence proof; no rank R-hat or ESS claim.',
        'mean_leaves_per_tree': float(np.mean(chain_leaves)),
        'new_row_outside_training_range': out_of_range.tolist(),
        'extrapolation': 'piecewise constant; no trend extrapolation beyond split range',
        'interval_status': 'MODEL_CONDITIONAL_NOT_EMPIRICALLY_CALIBRATED',
        'uncertainty_included': ['tree structure posterior', 'Gaussian leaf posterior', 'finite-grid residual sigma posterior', 'future observation noise'],
        'uncertainty_not_included': ['unfitted social/App effects', 'financial-anchor uncertainty', 'raw search measurement and selection error', 'structural break not in model'],
        'original_currency_moments': 'finite: finite tree/sigma support and Gaussian leaf/observation laws have exponential moments',
        'forecast_steps_from_last_training_target': int(forecast_steps),
        'horizon_noise_rule': 'direct-target residual variance; no extra sqrt(h) inflation',
        'sources': ['https://arxiv.org/abs/0806.3286']}
    formula = ('y_residual = sum_{t=1}^{12} leaf_t(x) + Normal(0,sigma^2); '
               'leaf_t ~ Normal(0,(0.12*prior_scale/sqrt(12))^2); '
               'tree depth<=2, train-only finite cutpoints, sigma in [0.025,0.60]. '
               'This is a restricted Bayesian additive regression-tree model.')
    return {'draws': predictive, 'mean': mu_all.mean(axis=0), 'mean_draws': mu_draws,
            'expected_exp_residual': np.mean(np.exp(mu_all + .5 * sigma_all[:, None] ** 2), axis=0),
            'noise_sd_draws': noise_sd, 'diagnostics': diagnostics, 'formula': formula}


def m05_rf_predict(X, y, X_new, *, draws=600, seed=20261124,
                   forecast_steps=2, feature_names=None, interaction=True,
                   prior_scale=1.0, interaction_pairs=None,
                   training_time_index=None):
    """Shallow RF comparator with separately declared conditional noise.

    The future-noise scale is max(0.05, adjusted training-residual RMSE), times
    prior_scale. This is a conservative floor, NOT out-of-time calibration and
    not a confidence interval derived from variation among forest trees.
    """
    from sklearn.ensemble import RandomForestRegressor
    X, y, X_new, names = _m05_tree_inputs(X, y, X_new, draws, prior_scale, feature_names)
    times = _m05_tree_times(training_time_index, len(y))
    requested_pairs = _m05_tree_pairs(names, interaction, interaction_pairs)
    if int(forecast_steps) != forecast_steps or forecast_steps < 1:
        raise ValueError('forecast_steps must be a positive integer.')
    model = RandomForestRegressor(n_estimators=200, max_depth=2 if interaction else 1,
                                  min_samples_leaf=3, max_features=1.0,
                                  bootstrap=True, random_state=int(seed), n_jobs=1)
    model.fit(X, y)
    mu = np.asarray(model.predict(X_new), dtype=float)
    train_error = y - model.predict(X)
    # This denominator is an explicit heuristic adjustment, not an estimated
    # effective degrees of freedom for a forest. Keep that distinction visible.
    denominator = max(1, len(y) - X.shape[1] - 1)
    residual_rmse = float(np.sqrt(np.sum(train_error ** 2) / denominator))
    sigma = max(0.05, residual_rmse) * float(prior_scale)
    rng = np.random.default_rng(int(seed) + 99001)
    predictive = mu[None, :] + rng.normal(size=(int(draws), len(X_new))) * sigma
    out_of_range = ((X_new < X.min(axis=0)) | (X_new > X.max(axis=0))).any(axis=1)
    diagnostics = {
        'model': 'RANDOM_FOREST_COMPARATOR', 'n_train': int(len(y)),
        'version': M05_TREE_VERSION,
        'n_predictors': int(X.shape[1]), 'feature_names': names,
        'training_time_index': times.tolist(), 'training_quarter_gaps': np.diff(times).tolist(),
        'trees': 200, 'max_depth': 2 if interaction else 1, 'min_leaf': 3,
        'interaction_enabled': bool(interaction),
        'interaction_pairs_requested': [[names[a], names[b]] for a, b in requested_pairs],
        'declared_pair_restriction_enforced': False if interaction else None,
        'interaction_policy': ('UNRESTRICTED_PAIRS_WITHIN_DEPTH2_COMPARATOR' if interaction else 'ADDITIVE_AVERAGE_OF_DEPTH1_STUMPS'),
        'no_interaction_contrast_limit': 'Depth1 forests are genuinely additive; this contrast also reduces each tree depth from2 to1, so it is not an isolated coefficient removal.',
        'hyperparameter_selection': 'PREDECLARED_FIXED_NO_TEST_TUNING',
        'predictive_draws': int(draws), 'noise_sd': float(sigma),
        'noise_rule': 'max(0.05, sqrt(training SSE / max(1,n-p-1))) * prior_scale',
        'training_residual_rmse_adjusted': residual_rmse,
        'noise_denominator_is_heuristic': True,
        'prior_scale_meaning': 'RF observation-noise sensitivity multiplier; not Bayesian RF prior',
        'interval_status': 'MODEL_CONDITIONAL_NOT_EMPIRICALLY_CALIBRATED',
        'uncertainty_included': ['separately specified future Gaussian observation noise'],
        'uncertainty_not_included': ['forest parameter sampling uncertainty', 'unfitted social/App effects', 'financial-anchor uncertainty', 'raw search measurement and selection error'],
        'tree_spread_used_as_prediction_interval': False,
        'new_row_outside_training_range': out_of_range.tolist(),
        'extrapolation': 'piecewise constant; no trend extrapolation beyond training split range',
        'original_currency_moments': 'finite conditional Gaussian log-residual noise',
        'forecast_steps_from_last_training_target': int(forecast_steps),
        'horizon_noise_rule': 'direct-target residual variance; no extra sqrt(h) inflation',
        'sources': ['https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html']}
    return {'draws': predictive, 'mean': mu,
            'expected_exp_residual': np.exp(mu + .5 * sigma ** 2),
            'mean_draws': np.repeat(mu[None, :], int(draws), axis=0),
            'noise_sd_draws': np.full(int(draws), sigma),
            'diagnostics': diagnostics,
            'formula': ('y_residual = mean_{b=1}^{200} depth<=' + str(2 if interaction else 1)
                        + ' regression_tree_b(x) + Normal(0,declared_sigma^2); '
                        + ('unrestricted pair comparator.' if interaction else 'additive stump forest.'))}
