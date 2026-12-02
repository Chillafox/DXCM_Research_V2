"""Small-sample financial plus measured-search specifications for M05B.

These models condition on financial and explicitly named measured-search
inputs. They do not estimate a multi-platform adoption state or causal return
on marketing. The GAM has no active MIDAS block. The caller constructs one
direct-target data set per calendar horizon and applies all availability rules.
Quarter ordinals are supplied when target quarters have gaps.

The response is a log-YoY residual relative to the declared financial anchor.
Conditional on a finite parameter grid the predictive distributions are
Gaussian, including future observation error.  Their finite mixture therefore
has finite exponential moments; exponentiating it is not the problematic
log-Student-t / unbounded inverse-gamma variance construction.

Methods references (the particular priors/grid/bases below are project choices):
  Kalman (1960), https://doi.org/10.1115/1.3662552
  https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.SplineTransformer.html
  https://stat.ethz.ch/R-manual/R-devel/library/mgcv/html/te.html
The GAM interaction is a project-specific rank-one spline tensor projected off
the training main-effect span, not an implementation of the full mgcv ti basis.
"""

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.special import logsumexp
from sklearn.preprocessing import SplineTransformer


M05_STATE_GAM_VERSION = "m05b-financial-search-state-gam-1.0.0"


def _m05_sg_inputs(X, y, X_new, draws, forecast_steps, feature_names, prior_scale):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    X_new = np.asarray(X_new, dtype=float)
    if X.ndim != 2 or not 1 <= X.shape[1] <= 6:
        raise ValueError("X must have one to six explicitly named financial/search columns.")
    if X_new.ndim == 1:
        X_new = X_new.reshape(1, -1)
    if X_new.ndim != 2 or X_new.shape[1] != X.shape[1] or len(X_new) == 0:
        raise ValueError("X_new must be a nonempty matrix with the same columns as X.")
    if y.ndim != 1 or len(y) != len(X) or len(X) < 2:
        raise ValueError("Supply at least two chronological training outcomes as a 1-D y.")
    if not all(np.isfinite(a).all() for a in (X, y, X_new)):
        raise ValueError("Model inputs/outcomes must be finite; do not replace missing blocks with zero.")
    if isinstance(draws, (bool, np.bool_)) or int(draws) != draws or int(draws) < 1:
        raise ValueError("draws must be a positive integer.")
    if not np.isfinite(prior_scale) or not (0 < float(prior_scale) <= 10):
        raise ValueError("prior_scale must lie in (0, 10]; the declared sensitivity uses 0.5, 1, and 2.")
    h_raw = np.asarray(forecast_steps)
    if h_raw.ndim == 0:
        h_raw = np.repeat(h_raw, len(X_new))
    if h_raw.ndim != 1 or len(h_raw) != len(X_new):
        raise ValueError("forecast_steps must be an integer or one integer per prediction row.")
    try:
        h_float = h_raw.astype(float)
    except (ValueError, TypeError) as exc:
        raise ValueError("forecast_steps must contain positive integers.") from exc
    if (not np.isfinite(h_float).all() or (h_float < 1).any()
            or (h_float != np.floor(h_float)).any()):
        raise ValueError("forecast_steps must contain positive integers from the last training target.")
    names = list(feature_names) if feature_names is not None else [f"x{j}" for j in range(X.shape[1])]
    if len(names) != X.shape[1] or len(set(map(str, names))) != len(names):
        raise ValueError("feature_names must uniquely name each input column.")
    return X, y, X_new, int(draws), h_float.astype(int), list(map(str, names)), float(prior_scale)


def _m05_sg_training_time_index(training_time_index, n):
    """Validate actual quarter ordinals; no missing-quarter interpolation."""
    if training_time_index is None:
        return np.arange(n, dtype=int)
    t = np.asarray(training_time_index, dtype=float)
    if (t.ndim != 1 or len(t) != n or not np.isfinite(t).all()
            or (t != np.floor(t)).any() or (np.diff(t) <= 0).any()):
        raise ValueError("training_time_index must be strictly increasing integer quarter ordinals.")
    return t.astype(int)


def _m05_sg_interaction_pairs(names, interaction, interaction_pairs):
    """At most one prespecified pair, preserved by name through ablations.

    The two-input legacy default is preserved. For >2 inputs no cross-pair is
    invented: the caller must explicitly name the intended interaction.
    """
    if not interaction:
        return []
    raw = ([(0, 1)] if len(names) == 2 else []) if interaction_pairs is None else list(interaction_pairs)
    if len(raw) > 1:
        raise ValueError("05B permits at most one predeclared interaction pair.")
    pairs = []
    for pair in raw:
        if len(pair) != 2:
            raise ValueError("An interaction pair must name exactly two different inputs.")
        resolved = []
        for item in pair:
            if isinstance(item, str):
                if item not in names:
                    raise ValueError(f"Interaction input {item!r} is absent; omit its pair for that ablation.")
                resolved.append(names.index(item))
            elif isinstance(item, (int, np.integer)) and not isinstance(item, (bool, np.bool_)):
                resolved.append(int(item))
            else:
                raise ValueError("Interaction inputs must be names or integer column indices.")
        a, b = resolved
        if a == b or min(a, b) < 0 or max(a, b) >= len(names):
            raise ValueError("Interaction pair must refer to two different existing columns.")
        pairs.append(tuple(sorted((a, b))))
    return pairs


def _m05_sg_standardize(X, X_new):
    """Fit only to training X; a constant training feature stays inactive."""
    center = X.mean(axis=0)
    observed_scale = X.std(axis=0, ddof=0)
    active = observed_scale > 1e-10
    scale = np.where(active, observed_scale, 1.0)
    Z = (X - center) / scale
    Z_new = (X_new - center) / scale
    Z[:, ~active] = 0.0
    Z_new[:, ~active] = 0.0
    outside = (X_new < X.min(axis=0)) | (X_new > X.max(axis=0))
    info = {
        "fit_scope": "TRAINING_X_ONLY",
        "center": center.tolist(),
        "scale": scale.tolist(),
        "observed_scale": observed_scale.tolist(),
        "active_features": active.tolist(),
        "training_min": X.min(axis=0).tolist(),
        "training_max": X.max(axis=0).tolist(),
        "new_outside_training_range": outside.tolist(),
    }
    return Z, Z_new, active, info


def _m05_sg_psd(matrix):
    """Remove only floating-point negative eigenvalues; reject material errors."""
    matrix = (matrix + matrix.T) * 0.5
    ev, vec = np.linalg.eigh(matrix)
    if ev.min(initial=0.0) < -1e-8 * max(1.0, float(np.max(np.abs(ev)))):
        raise ArithmeticError("Predictive covariance is not positive semidefinite.")
    return (vec * np.maximum(ev, 0.0)) @ vec.T


def _m05_sg_mixture(components, log_weights, draws, rng):
    """Joint predictive draws; observation noise is already in each covariance."""
    log_weights = np.asarray(log_weights, dtype=float)
    normalized_log_weights = log_weights - logsumexp(log_weights)
    weights = np.exp(normalized_log_weights)
    weights /= weights.sum()
    membership = rng.choice(len(components), size=draws, p=weights)
    n_new = len(components[0]["mean"])
    samples = np.empty((draws, n_new), dtype=float)
    for j in np.unique(membership):
        take = np.flatnonzero(membership == j)
        covariance = _m05_sg_psd(components[j]["covariance"])
        ev, vec = np.linalg.eigh(covariance)
        factor = vec * np.sqrt(np.maximum(ev, 0.0))
        samples[take] = (components[j]["mean"]
                         + rng.standard_normal((len(take), n_new)) @ factor.T)
    means = np.asarray([c["mean"] for c in components])
    mean = weights @ means
    covariance = sum(
        float(w) * (c["covariance"] + np.outer(c["mean"] - mean, c["mean"] - mean))
        for w, c in zip(weights, components)
    )
    # Exact E[exp(residual)] under the finite Gaussian mixture, useful for
    # verifying that a later revenue mean is not exp(E[residual]).
    log_exp_mean = logsumexp(
        normalized_log_weights[:, None] + means
        + 0.5 * np.asarray([np.diag(c["covariance"]) for c in components]), axis=0
    )
    return samples, weights, mean, covariance, log_exp_mean


def _m05_sg_kalman(B, y, coefficient_variance, phi, process_sd, observation_sd,
                   training_time_index=None):
    """Exact augmented filter: static coefficients plus one stationary AR(1)."""
    k = B.shape[1]
    mean = np.zeros(k + 1, dtype=float)
    covariance = np.diag(np.r_[coefficient_variance, process_sd ** 2 / (1 - phi ** 2)])
    times = _m05_sg_training_time_index(training_time_index, len(y))
    transition = np.ones(k + 1, dtype=float)
    identity = np.eye(k + 1)
    observation_variance = observation_sd ** 2
    log_likelihood = 0.0
    for t in range(len(y)):
        if t:
            gap = int(times[t] - times[t - 1])
            transition[-1] = phi ** gap
            mean *= transition
            covariance *= np.outer(transition, transition)
            covariance[-1, -1] += process_sd ** 2 * (1 - phi ** (2 * gap)) / (1 - phi ** 2)
        h = np.r_[B[t], 1.0]
        innovation = float(y[t] - h @ mean)
        ph = covariance @ h
        innovation_variance = float(h @ ph + observation_variance)
        if not np.isfinite(innovation_variance) or innovation_variance <= 0:
            raise ArithmeticError("Nonpositive Kalman innovation variance.")
        log_likelihood += -0.5 * (np.log(2 * np.pi * innovation_variance)
                                  + innovation ** 2 / innovation_variance)
        gain = ph / innovation_variance
        mean += gain * innovation
        update = identity - np.outer(gain, h)
        covariance = (update @ covariance @ update.T
                      + observation_variance * np.outer(gain, gain))
        covariance = (covariance + covariance.T) * 0.5
    return mean, covariance, float(log_likelihood)


def _m05_sg_state_forecast(mean, covariance, B_new, steps, phi, process_sd, observation_sd):
    """Propagate every missing quarter from the last observed training target."""
    steps = np.asarray(steps, dtype=int)
    future_design = np.column_stack([B_new, np.power(phi, steps)])
    predictive_mean = future_design @ mean
    predictive_covariance = future_design @ covariance @ future_design.T
    # Common future innovations give coherent covariance across supplied target
    # steps/scenarios.  Distinct observations also receive observation noise.
    maximum_step = int(steps.max())
    innovation_loadings = np.zeros((len(steps), maximum_step), dtype=float)
    for row, h in enumerate(steps):
        innovation_loadings[row, :h] = np.power(phi, h - np.arange(1, h + 1))
    predictive_covariance += process_sd ** 2 * (innovation_loadings @ innovation_loadings.T)
    predictive_covariance += observation_sd ** 2 * np.eye(len(steps))
    return predictive_mean, _m05_sg_psd(predictive_covariance)


def m05_state_predict(X, y, X_new, *, draws=600, seed=20261124,
                      forecast_steps=2, feature_names=None, interaction=True,
                      prior_scale=1.0, interaction_pairs=None,
                      training_time_index=None):
    """M1: exact bounded-grid Bayesian financial/search dynamic regression.

    X columns are disclosed financial and qualified measured-search features.
    y contains direct-target log-anchor residuals. forecast_steps counts quarters from
    the LAST TRAINING TARGET, not from the feature quarter or origin quarter.
    The stationary AR(1) residual is not a multi-platform adoption/demand state.
    """
    X, y, X_new, draws, steps, names, prior_scale = _m05_sg_inputs(
        X, y, X_new, draws, forecast_steps, feature_names, prior_scale
    )
    times = _m05_sg_training_time_index(training_time_index, len(y))
    pairs = _m05_sg_interaction_pairs(names, interaction, interaction_pairs)
    Z, Z_new, active, transform = _m05_sg_standardize(X, X_new)
    bounded, bounded_new = np.tanh(Z), np.tanh(Z_new)
    B = np.column_stack([np.ones(len(X)), bounded])
    B_new = np.column_stack([np.ones(len(X_new)), bounded_new])
    coefficient_names = ["intercept"] + ["tanh(" + name + ")" for name in names]
    prior_sd = [0.06] + [0.04] * X.shape[1]
    interaction_active = bool(pairs and all(active[list(pairs[0])]))
    interaction_center = None
    if interaction_active:
        ia, ib = pairs[0]
        interaction_center = float(np.mean(bounded[:, ia] * bounded[:, ib]))
        B = np.column_stack([B, bounded[:, ia] * bounded[:, ib] - interaction_center])
        B_new = np.column_stack([B_new, bounded_new[:, ia] * bounded_new[:, ib] - interaction_center])
        coefficient_names.append("centered_tanh_product(" + names[ia] + "," + names[ib] + ")")
        prior_sd.append(0.025)
    coefficient_variance = (prior_scale * np.asarray(prior_sd)) ** 2

    # Finite, predeclared priors in residual log units, independent of future
    # values/outcomes. The zero-process case explicitly permits no AR state.
    phi_grid = np.array([-0.35, 0.0, 0.4, 0.75, 0.9])
    phi_prior = np.array([0.10, 0.20, 0.30, 0.30, 0.10])
    process_grid = np.array([0.0, 0.025, 0.06])
    process_prior = np.array([0.35, 0.40, 0.25])
    noise_grid = np.array([0.03, 0.06, 0.10, 0.16])
    noise_prior = np.array([0.20, 0.35, 0.30, 0.15])
    components, log_weights, parameters = [], [], []
    coefficient_means, effective_dfs = [], []
    row_distance = np.abs(times[:, None] - times[None, :])
    coefficient_kernel = (B * coefficient_variance) @ B.T
    for i, phi in enumerate(phi_grid):
        for j, process_sd in enumerate(process_grid):
            for k, observation_sd in enumerate(noise_grid):
                mean, covariance, ll = _m05_sg_kalman(
                    B, y, coefficient_variance, float(phi), float(process_sd), float(observation_sd), times
                )
                pred_mean, pred_covariance = _m05_sg_state_forecast(
                    mean, covariance, B_new, steps, float(phi), float(process_sd), float(observation_sd)
                )
                components.append({"mean": pred_mean, "covariance": pred_covariance})
                log_weights.append(ll + np.log(phi_prior[i] * process_prior[j] * noise_prior[k]))
                parameters.append({"phi": float(phi), "process_sd": float(process_sd),
                                   "observation_sd": float(observation_sd)})
                coefficient_means.append(mean[:-1])
                latent_kernel = (coefficient_kernel + process_sd ** 2 / (1 - phi ** 2)
                                 * np.power(phi, row_distance))
                factor = cho_factor(latent_kernel + observation_sd ** 2 * np.eye(len(y)),
                                    lower=True, check_finite=False)
                effective_dfs.append(float(np.trace(cho_solve(factor, latent_kernel, check_finite=False))))
    samples, weights, pred_mean, pred_covariance, log_exp_mean = _m05_sg_mixture(
        components, log_weights, draws, np.random.default_rng(seed)
    )
    for record, weight in zip(parameters, weights):
        record["posterior_probability"] = float(weight)
    diagnostics = {
        "engine": "M1_BAYESIAN_AUGMENTED_KALMAN_FINITE_GRID",
        "version": M05_STATE_GAM_VERSION,
        "active_specification": "SEARCH_CONDITIONED_DYNAMIC_MAPPING" if any(n.startswith("search_") for n in names) else "FINANCIAL_CONDITIONED_DYNAMIC_MAPPING",
        "state_interpretation": "One residual persistence state after financial/search mapping; NOT a learned demand/adoption count.",
        "monthly_multisource_measurement_active": False,
        "n_train": int(len(y)), "feature_names": names,
        "training_targets_required_consecutive": False,
        "training_time_index": times.tolist(),
        "training_quarter_gaps": np.diff(times).tolist(),
        "training_time_policy": "Actual quarter ordinals; AR process propagates across missing quarters without imputed labels.",
        "forecast_steps_from_last_training_target": steps.tolist(),
        "train_only_transform": transform,
        "interaction_requested": bool(interaction), "interaction_active": interaction_active,
        "interaction_pairs": [[names[a], names[b]] for a, b in pairs],
        "interaction_training_center": interaction_center,
        "coefficient_names": coefficient_names,
        "coefficient_prior_sd": np.sqrt(coefficient_variance).tolist(),
        "main_prior_policy": "Fixed 0.04 per named input, 0.06 intercept, 0.025 declared interaction; unchanged across block ablations, multiplied by prior_scale.",
        "regression_prior_sd_at_prediction": np.sqrt(np.sum(B_new ** 2 * coefficient_variance, axis=1)).tolist(),
        "regression_prior_sd_training_rms": float(np.sqrt(np.mean(np.sum(B ** 2 * coefficient_variance, axis=1)))),
        "basis_columns": int(B.shape[1]), "basis_rank_training": int(np.linalg.matrix_rank(B)),
        "coefficient_posterior_mean": (weights @ np.asarray(coefficient_means)).tolist(),
        "prior_scale": prior_scale,
        "variance_grid_fixed_across_prior_scale_sensitivity": True,
        "posterior_grid": parameters,
        "grid_components": len(parameters),
        "grid_effective_components": float(1.0 / np.sum(weights ** 2)),
        "posterior_zero_process_probability": float(sum(w for w, p in zip(weights, parameters) if p["process_sd"] == 0)),
        "posterior_max_noise_probability": float(sum(w for w, p in zip(weights, parameters) if p["observation_sd"] == float(noise_grid[-1]))),
        "posterior_mean_smoother_df": float(weights @ np.asarray(effective_dfs)),
        "predictive_mean_residual_log": pred_mean.tolist(),
        "predictive_covariance_residual_log": pred_covariance.tolist(),
        "log_expected_exp_residual": log_exp_mean.tolist(),
        "includes_future_observation_noise": True,
        "includes_parameter_and_state_uncertainty": True,
        "measurement_error_propagated": False,
        "uncertainty_not_included": ["raw search measurement and selection error", "unfitted social/App effects", "financial-anchor uncertainty", "unmodeled structural breaks"],
        "empirically_calibrated": False,
        "interval_kind": "MODEL_CONDITIONAL_FULL_PREDICTIVE",
        "distribution": "Finite Gaussian mixture on residual log scale; finite exponential moments.",
        "basis_outside_range_policy": "Training standardization then bounded tanh; inspect extrapolation flag.",
    }
    interaction_formula = ("+ beta_pair*(tanh(z_" + names[pairs[0][0]] + ")*tanh(z_" + names[pairs[0][1]] + ")-c_train) ") if interaction_active else ""
    return {
        "draws": samples, "diagnostics": diagnostics,
        "expected_exp_residual": np.exp(log_exp_mean),
        "predictive_mixture": {
            "weights": weights,
            "component_means": np.asarray([c["mean"] for c in components]),
            "component_variances": np.asarray([np.diag(c["covariance"]) for c in components]),
        },
        "formula": ("r_t = beta0 + sum_j beta_j*tanh(z_j,t) " + interaction_formula
                    + "+ a_t + eps_t; a_t=phi*a_(t-1)+eta_t; "
                    "eps~N(0,sigma^2), eta~N(0,tau^2); static Gaussian beta prior, "
                    "stationary initial AR1, bounded discrete prior over (phi,tau,sigma)."),
    }


def _m05_sg_gam_basis(X, X_new, names, interaction, interaction_pairs=None):
    """One fixed spline direction per input and one declared tensor direction.

    The rank-one marginal cap applies to every05B financial/joint/ablation
    specification. It is not increased/decreased according to model results.
    """
    pairs = _m05_sg_interaction_pairs(names, interaction, interaction_pairs)
    Z, Z_new, active, transform = _m05_sg_standardize(X, X_new)
    columns, new_columns = [np.ones(len(X))], [np.ones(len(X_new))]
    coefficient_names = ["intercept"]
    marginal_first, marginal_first_new, marginal_details = [], [], []
    for j, name in enumerate(names):
        if not active[j] or np.unique(Z[:, j]).size < 3:
            # With only two distinct values the curve cannot be learned: retain
            # a single bounded linear direction if it varies, else no term.
            if active[j]:
                lo, hi = float(Z[:, j].min()), float(Z[:, j].max())
                main = Z[:, j] / max(1.0, float(np.max(np.abs(Z[:, j]))))
                new = np.clip(Z_new[:, j], lo, hi) / max(1.0, float(np.max(np.abs(Z[:, j]))))
                columns.append(main); new_columns.append(new)
                coefficient_names.append(name + ":bounded_linear")
                marginal_first.append(main); marginal_first_new.append(new)
                marginal_details.append({"feature": name, "rank": 1, "kind": "TWO_VALUE_LINEAR"})
            else:
                marginal_first.append(None); marginal_first_new.append(None)
                marginal_details.append({"feature": name, "rank": 0, "kind": "CONSTANT_INACTIVE"})
            continue
        transformer = SplineTransformer(n_knots=3, degree=2, knots="uniform",
                                        extrapolation="constant", include_bias=False)
        raw = transformer.fit_transform(Z[:, [j]])
        raw_new = transformer.transform(Z_new[:, [j]])
        center = raw.mean(axis=0)
        centered = raw - center
        _, singular, right = np.linalg.svd(centered, full_matrices=False)
        rank = min(1, int(np.sum(singular > max(1e-9, 1e-5 * singular[0]))))
        if not rank:
            marginal_first.append(None); marginal_first_new.append(None)
            marginal_details.append({"feature": name, "rank": 0, "kind": "NO_NUMERIC_SPLINE_DIRECTION"})
            continue
        projection = right[:rank].T
        # Deterministic sign resolves arbitrary SVD sign without using y.
        for col in range(rank):
            pivot = int(np.argmax(np.abs(projection[:, col])))
            if projection[pivot, col] < 0:
                projection[:, col] *= -1
        main = centered @ projection
        new = (raw_new - center) @ projection
        for col in range(rank):
            columns.append(main[:, col]); new_columns.append(new[:, col])
            coefficient_names.append(name + ":spline_direction_" + str(col + 1))
        marginal_first.append(main[:, 0] / max(0.1, float(np.max(np.abs(main[:, 0])))))
        marginal_first_new.append(new[:, 0] / max(0.1, float(np.max(np.abs(main[:, 0])))))
        marginal_details.append({
            "feature": name, "rank": rank, "kind": "QUADRATIC_B_SPLINE_LOW_RANK",
            "n_knots": 3, "knot_policy": "UNIFORM_TRAINING_RANGE", "degree": 2,
            "raw_basis_center": center.tolist(), "right_projection": projection.tolist(),
            "singular_values": singular.tolist(), "extrapolation": "CONSTANT",
        })
    B, B_new = np.column_stack(columns), np.column_stack(new_columns)
    main_dimension = B.shape[1]
    interaction_active = False
    projection_coefficients = None
    projection_scale = None
    max_main_inner_product = None
    if pairs and all(marginal_first[j] is not None for j in pairs[0]):
        ia, ib = pairs[0]
        raw = marginal_first[ia] * marginal_first[ib]
        raw_new = marginal_first_new[ia] * marginal_first_new[ib]
        projection_coefficients = np.linalg.lstsq(B, raw, rcond=1e-10)[0]
        residual = raw - B @ projection_coefficients
        residual_new = raw_new - B_new @ projection_coefficients
        rms = float(np.sqrt(np.mean(residual ** 2)))
        if rms > 1e-7:
            # The floor prevents a nearly unidentified interaction being blown
            # up simply by standardizing its tiny residual variance to one.
            projection_scale = max(0.25, float(np.max(np.abs(residual))))
            residual /= projection_scale
            residual_new = np.clip(residual_new / projection_scale, -1.0, 1.0)
            max_main_inner_product = float(np.max(np.abs(B.T @ residual)))
            B = np.column_stack([B, residual]); B_new = np.column_stack([B_new, residual_new])
            coefficient_names.append("rank1_spline_tensor_orthogonal_to_main(" + names[ia] + "," + names[ib] + ")")
            interaction_active = True
    details = {
        "train_only_transform": transform, "marginals": marginal_details,
        "main_basis_columns": int(main_dimension),
        "main_basis_rank_training": int(np.linalg.matrix_rank(B[:, :main_dimension])),
        "basis_columns": int(B.shape[1]), "basis_rank_training": int(np.linalg.matrix_rank(B)),
        "marginal_rank_cap_fixed_all_specifications": 1,
        "interaction_requested": bool(interaction), "interaction_active": interaction_active,
        "interaction_pairs": [[names[a], names[b]] for a, b in pairs],
        "interaction_projection_coefficients": (projection_coefficients.tolist()
                                                  if projection_coefficients is not None else None),
        "interaction_residual_scale": projection_scale,
        "interaction_max_training_inner_product_with_main": max_main_inner_product,
        "interaction_definition": "One predeclared product of marginal spline directions, projected off ALL training main-effect columns; normalize by max(0.25,training max absolute residual).",
        "interaction_outside_range_policy": "Projected tensor clipped to [-1,1] at new points; training values already in range.",
        "basis_outside_range_policy": "Constant marginal spline extrapolation and bounded projected tensor; no held-out fit/knots.",
    }
    return B, B_new, coefficient_names, details


def m05_gam_predict(X, y, X_new, *, draws=600, seed=20261124,
                    forecast_steps=2, feature_names=None, interaction=True,
                    prior_scale=1.0, interaction_pairs=None,
                    training_time_index=None):
    """M2: strongly shrunk financial/search Gaussian GAM; MIDAS is inactive.

    This is a direct-target regression: the caller fits the appropriate target
    horizon. forecast_steps is recorded, not used to relabel it as a recursive
    state model or manufacture a horizon-dependent variance multiplier.
    """
    X, y, X_new, draws, steps, names, prior_scale = _m05_sg_inputs(
        X, y, X_new, draws, forecast_steps, feature_names, prior_scale
    )
    times = _m05_sg_training_time_index(training_time_index, len(y))
    B, B_new, coefficient_names, basis_details = _m05_sg_gam_basis(X, X_new, names, interaction, interaction_pairs)
    prior_sd = np.full(B.shape[1], 0.08, dtype=float)
    prior_sd[0] = 0.06
    if basis_details["interaction_active"]:
        prior_sd[-1] = 0.025
    coefficient_variance = (prior_scale * prior_sd) ** 2
    coefficient_kernel = (B * coefficient_variance) @ B.T
    prior_cross = coefficient_variance[:, None] * B.T
    noise_grid = np.array([0.025, 0.05, 0.085, 0.14, 0.22])
    noise_prior = np.array([0.15, 0.30, 0.30, 0.20, 0.05])
    components, log_weights, parameters, posterior_means, effective_dfs = [], [], [], [], []
    for observation_sd, prior_weight in zip(noise_grid, noise_prior):
        observation_covariance = coefficient_kernel + observation_sd ** 2 * np.eye(len(y))
        factor = cho_factor(observation_covariance, lower=True, check_finite=False)
        alpha = cho_solve(factor, y, check_finite=False)
        posterior_mean = prior_cross @ alpha
        posterior_covariance = _m05_sg_psd(
            np.diag(coefficient_variance)
            - prior_cross @ cho_solve(factor, prior_cross.T, check_finite=False)
        )
        predictive_mean = B_new @ posterior_mean
        predictive_covariance = _m05_sg_psd(
            B_new @ posterior_covariance @ B_new.T
            + observation_sd ** 2 * np.eye(len(X_new))
        )
        log_determinant = 2 * np.log(np.diag(factor[0])).sum()
        ll = -0.5 * (len(y) * np.log(2 * np.pi) + log_determinant + y @ alpha)
        components.append({"mean": predictive_mean, "covariance": predictive_covariance})
        log_weights.append(float(ll + np.log(prior_weight)))
        parameters.append({"observation_sd": float(observation_sd)})
        posterior_means.append(posterior_mean)
        effective_dfs.append(float(np.trace(cho_solve(factor, coefficient_kernel, check_finite=False))))
    samples, weights, pred_mean, pred_covariance, log_exp_mean = _m05_sg_mixture(
        components, log_weights, draws, np.random.default_rng(seed)
    )
    for record, weight in zip(parameters, weights):
        record["posterior_probability"] = float(weight)
    diagnostics = {
        "engine": "M2_BAYESIAN_PENALIZED_LOW_RANK_GAM_FINITE_NOISE_GRID",
        "version": M05_STATE_GAM_VERSION,
        "active_specification": "SEARCH_CONDITIONED_GAM_WITH_MIDAS_INACTIVE" if any(n.startswith("search_") for n in names) else "FINANCIAL_CONDITIONED_GAM_WITH_MIDAS_INACTIVE",
        "monthly_multisource_measurement_active": False, "midas_active": False,
        "n_train": int(len(y)), "feature_names": names,
        "training_time_index": times.tolist(), "training_quarter_gaps": np.diff(times).tolist(),
        "forecast_steps_from_last_training_target": steps.tolist(),
        "horizon_handling": "Direct target-specific training; no recursive state variance multiplier.",
        "coefficient_names": coefficient_names,
        "coefficient_prior_sd": np.sqrt(coefficient_variance).tolist(),
        "main_prior_policy": "Fixed 0.08 per retained marginal direction, 0.06 intercept, 0.025 declared interaction; unchanged across block ablations, multiplied by prior_scale.",
        "regression_prior_sd_at_prediction": np.sqrt(np.sum(B_new ** 2 * coefficient_variance, axis=1)).tolist(),
        "regression_prior_sd_training_rms": float(np.sqrt(np.mean(np.sum(B ** 2 * coefficient_variance, axis=1)))),
        "coefficient_posterior_mean": (weights @ np.asarray(posterior_means)).tolist(),
        "prior_scale": prior_scale,
        "variance_grid_fixed_across_prior_scale_sensitivity": True,
        "posterior_grid": parameters,
        "grid_components": len(parameters),
        "grid_effective_components": float(1.0 / np.sum(weights ** 2)),
        "posterior_max_noise_probability": float(weights[-1]),
        "posterior_mean_smoother_df": float(weights @ np.asarray(effective_dfs)),
        "predictive_mean_residual_log": pred_mean.tolist(),
        "predictive_covariance_residual_log": pred_covariance.tolist(),
        "log_expected_exp_residual": log_exp_mean.tolist(),
        "includes_future_observation_noise": True,
        "includes_parameter_uncertainty": True,
        "measurement_error_propagated": False,
        "uncertainty_not_included": ["raw search measurement and selection error", "unfitted social/App effects", "financial-anchor uncertainty", "unmodeled structural breaks"],
        "empirically_calibrated": False,
        "interval_kind": "MODEL_CONDITIONAL_FULL_PREDICTIVE",
        "distribution": "Finite Gaussian mixture on residual log scale; finite exponential moments.",
        **basis_details,
    }
    interaction_formula = " + beta_pair*bounded_tensor_perp_all_main(x_declared_a,x_declared_b)" if basis_details["interaction_active"] else ""
    return {
        "draws": samples, "diagnostics": diagnostics,
        "expected_exp_residual": np.exp(log_exp_mean),
        "predictive_mixture": {
            "weights": weights,
            "component_means": np.asarray([c["mean"] for c in components]),
            "component_variances": np.asarray([np.diag(c["covariance"]) for c in components]),
        },
        "formula": ("r_t = beta0 + sum_j s_j(x_j,t)" + interaction_formula
                    + " + eps_t; one centered spline direction per financial/search input in every05B specification; "
                    "Gaussian coefficient shrinkage and bounded discrete noise prior; "
                    "full predictive Gaussian mixture. MIDAS block inactive."),
    }
