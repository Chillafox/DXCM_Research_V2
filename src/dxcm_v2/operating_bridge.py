"""Joint operating scenarios linked to the frozen V1 financial model.

The paid-use state is an index, not a count of patients or app downloads. The
continuation and acquisition parameters are explicit scenario assumptions. No
coefficient in this module is estimated from digital observations. Baseline
calibration is an accounting reconciliation, not model training or validation.
"""
from __future__ import annotations

from copy import deepcopy
import math

from dxcm_case.model_core import dcf, forecast


SCENARIO_STATUS = "ILLUSTRATIVE_JOINT_OPERATING_SCENARIO_NOT_ADOPTED"
SHOCK_KEYS = (
    "gross_addition_multiplier",
    "continuation_delta_pp",
    "net_revenue_per_paid_use_multiplier",
    "acquisition_unit_cost_multiplier",
    "incremental_us_service_cost_ratio",
    "incremental_us_capex_ratio",
)
DEFAULT_SHOCKS = {
    "gross_addition_multiplier": 1.0,
    "continuation_delta_pp": 0.0,
    "net_revenue_per_paid_use_multiplier": 1.0,
    "acquisition_unit_cost_multiplier": 1.0,
    "incremental_us_service_cost_ratio": 0.0,
    "incremental_us_capex_ratio": 0.0,
}


def _number(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite number")
    if not math.isfinite(value):
        raise ValueError(f"{label} must be finite")
    return float(value)


def _bounded(value, label, lower, upper, lower_closed=True):
    value = _number(value, label)
    allowed = lower <= value <= upper if lower_closed else lower < value <= upper
    if not allowed:
        bracket = "[" if lower_closed else "("
        raise ValueError(f"{label} must be in {bracket}{lower}, {upper}]")
    return value


def _schedule(value, years, label):
    values = value if isinstance(value, list) else [value] * len(years)
    if len(values) != len(years):
        raise ValueError(f"{label} must contain exactly {len(years)} annual values")
    return [_number(v, f"{label}[{i}]") for i, v in enumerate(values)]


def _prepare_scenario(specification, years, continuation):
    if not isinstance(specification, dict):
        raise ValueError("Each scenario must be an object")
    allowed = set(SHOCK_KEYS) | {"id", "label", "rationale", "internal_migration_fraction"}
    unexpected = set(specification) - allowed
    if unexpected:
        raise ValueError(f"Unknown scenario fields: {sorted(unexpected)}")
    scenario_id = specification.get("id")
    if not isinstance(scenario_id, str) or not scenario_id.strip():
        raise ValueError("Each scenario needs a nonempty id")
    output = {
        "id": scenario_id,
        "label": specification.get("label", scenario_id),
        "rationale": specification.get("rationale", ""),
        "internal_migration_fraction": _bounded(
            specification.get("internal_migration_fraction", 0.0),
            f"{scenario_id}.internal_migration_fraction", 0.0, 1.0,
        ),
    }
    for key in SHOCK_KEYS:
        output[key] = _schedule(specification.get(key, DEFAULT_SHOCKS[key]), years, key)
    bounds = {
        "gross_addition_multiplier": (0.0, 3.0, True),
        "net_revenue_per_paid_use_multiplier": (0.0, 3.0, False),
        "acquisition_unit_cost_multiplier": (0.0, 5.0, True),
        "incremental_us_service_cost_ratio": (0.0, 0.25, True),
        "incremental_us_capex_ratio": (0.0, 0.50, True),
    }
    for key, (lower, upper, closed) in bounds.items():
        for i, value in enumerate(output[key]):
            _bounded(value, f"{scenario_id}.{key}[{i}]", lower, upper, closed)
    for i, delta_pp in enumerate(output["continuation_delta_pp"]):
        _bounded(continuation + delta_pp / 100.0,
                 f"{scenario_id}.monthly_continuation[{i}]", 0.0, 1.0)
    return output


def _month_path(start_index, continuation, addition_rate, year, scenario_id):
    """Additions join gradually: each month's paid use is a trapezoidal mean."""
    if not 0 <= continuation <= 1 or addition_rate < 0:
        raise ValueError("Continuation must be in [0,1] and gross additions nonnegative")
    current = start_index
    rows = []
    for month in range(1, 13):
        continued = current * continuation
        additions = current * addition_rate
        end = continued + additions
        paid_use = (current + end) / 2.0
        if not all(math.isfinite(v) and v >= 0 for v in [current, continued, additions, end]):
            raise ValueError("The monthly state became non-finite or negative")
        rows.append({
            "scenario_id": scenario_id, "year": year,
            "month": f"{year}-{month:02d}", "quarter": f"{year}Q{(month-1)//3+1}",
            "start_paid_use_index": current,
            "continued_paid_use_index": continued,
            "gross_addition_index": additions,
            "end_paid_use_index": end,
            "average_paid_use_index": paid_use,
            "monthly_continuation_assumption": continuation,
            "gross_addition_rate_per_start_index": addition_rate,
            "state_unit": "normalized paid-use index; not observed patient counts",
        })
        current = end
    return rows


def _mean_paid_use(rows):
    return sum(r["average_paid_use_index"] for r in rows) / len(rows)


def _solve_addition_rate(start_index, continuation, target_mean, year):
    """Reconcile one annual target with a fixed continuation assumption."""
    def mean_for(rate):
        return _mean_paid_use(_month_path(start_index, continuation, rate, year, "CALIBRATION"))
    lower = 0.0
    upper = 0.25
    minimum = mean_for(lower)
    if target_mean < minimum - 1e-9:
        raise ValueError(
            f"The {year} revenue path cannot be reconciled with nonnegative gross "
            "additions under the selected continuation assumption"
        )
    while mean_for(upper) < target_mean and upper < 2.0:
        upper *= 2.0
    if mean_for(upper) < target_mean:
        raise ValueError("Annual reconciliation exceeded the declared addition-rate bracket")
    for _ in range(80):
        middle = (lower + upper) / 2.0
        if mean_for(middle) < target_mean:
            lower = middle
        else:
            upper = middle
    return (lower + upper) / 2.0


def _calibrate_reference(contract, financial, continuation, annual_index=100.0):
    base = forecast(contract, financial, "Base")
    base_by_year = {r["year"]: r for r in base}
    fy26 = base[0]
    previous_us = financial["annual"]["2025"]["us_revenue_usd_m"]
    if previous_us <= 0:
        raise ValueError("FY2025 US revenue is required for the opening index convention")
    # A smooth FY2026 monthly growth convention relates annual average use to the
    # opening end-December state. Neither index is an observed patient count.
    growth_factor_2026 = (fy26["us_revenue"] / previous_us) ** (1.0 / 12.0)
    mean_factor = sum(
        (growth_factor_2026 ** (m - 1) + growth_factor_2026 ** m) / 2.0
        for m in range(1, 13)
    ) / 12.0
    opening_end_index = annual_index * growth_factor_2026 ** 12 / mean_factor
    revenue_per_average_index = fy26["us_revenue"] / annual_index
    start = opening_end_index
    monthly = []
    annual = {}
    for year in contract["years"]:
        target = base_by_year[year]["us_revenue"] / revenue_per_average_index
        addition_rate = _solve_addition_rate(start, continuation, target, year)
        rows = _month_path(start, continuation, addition_rate, year, "V1_RECONCILIATION")
        annual[year] = {
            "gross_addition_rate": addition_rate,
            "gross_addition_index": sum(r["gross_addition_index"] for r in rows),
            "mean_paid_use_index": _mean_paid_use(rows),
            "end_paid_use_index": rows[-1]["end_paid_use_index"],
            "monthly": rows,
        }
        monthly.extend(rows)
        start = rows[-1]["end_paid_use_index"]
    return {
        "base_forecast": base, "base_by_year": base_by_year,
        "base_valuation": dcf(contract, base), "annual": annual, "monthly": monthly,
        "opening_end_index": opening_end_index,
        "revenue_per_average_index_usd_m": revenue_per_average_index,
        "continuation": continuation, "annual_index": annual_index,
    }


def _simulate(contract, reference, scenario, acquisition_share):
    years = contract["years"]
    base_assumptions = contract["cases"]["Base"]
    rows = [deepcopy(reference["base_forecast"][0])]
    monthly = []
    start = reference["opening_end_index"]
    for i, year in enumerate(years):
        baseline = reference["base_by_year"][year]
        baseline_state = reference["annual"][year]
        continuation = reference["continuation"] + scenario["continuation_delta_pp"][i] / 100.0
        addition_rate = baseline_state["gross_addition_rate"] * scenario["gross_addition_multiplier"][i]
        state = _month_path(start, continuation, addition_rate, year, scenario["id"])
        use = _mean_paid_use(state)
        additions = sum(r["gross_addition_index"] for r in state)
        net_revenue_factor = scenario["net_revenue_per_paid_use_multiplier"][i]
        us = use * reference["revenue_per_average_index_usd_m"] * net_revenue_factor
        international = baseline["international_revenue"]
        revenue = us + international
        revenue_ratio = revenue / baseline["revenue"]
        baseline_additions = baseline_state["gross_addition_index"]
        if baseline_additions <= 0:
            raise ValueError("Positive baseline additions are required for cost-intensity scaling")
        addition_ratio = additions / baseline_additions
        acquisition_cost = (
            baseline["marketing"] * acquisition_share * addition_ratio
            * scenario["acquisition_unit_cost_multiplier"][i]
        )
        other_marketing = baseline["marketing"] * (1.0 - acquisition_share) * revenue_ratio
        marketing = acquisition_cost + other_marketing
        us_service = us * scenario["incremental_us_service_cost_ratio"][i]
        baseline_service = revenue * base_assumptions["incremental_service_cost_ratio"][i]
        service = baseline_service + us_service
        gross_profit = revenue * base_assumptions["gross_margin_before_service_stress"][i] - service
        research = revenue * base_assumptions["rd_ratio"][i]
        other_sga = revenue * base_assumptions["other_sga_ratio"][i]
        ebit = gross_profit - marketing - research - other_sga
        nopat = ebit * (1.0 - contract["tax_rate"])
        depreciation = revenue * base_assumptions["da_ratio"][i]
        us_growth_capex = us * scenario["incremental_us_capex_ratio"][i]
        capex = revenue * base_assumptions["capex_ratio"][i] + us_growth_capex
        previous = rows[-1]
        working_capital = (revenue - previous["revenue"]) * base_assumptions["incremental_nwc_ratio"][i]
        reinvestment = capex - depreciation + working_capital
        row = {
            "year": year, "case": scenario["id"], "scenario_id": scenario["id"],
            "status": "V1_FINANCIAL_BASELINE_RECONCILED" if scenario["id"] == "V1_RECONCILIATION" else SCENARIO_STATUS,
            "revenue": revenue, "us_revenue": us, "international_revenue": international,
            "revenue_growth": revenue / previous["revenue"] - 1.0,
            "gross_profit": gross_profit, "gross_margin": gross_profit / revenue,
            "incremental_service_cost": service, "incremental_us_service_cost": us_service,
            "marketing": marketing, "us_acquisition_sensitive_marketing": acquisition_cost,
            "other_marketing": other_marketing,
            "rd": research, "other_sga": other_sga, "sga": marketing + other_sga,
            "ebit": ebit, "ebit_margin": ebit / revenue, "nopat": nopat,
            "da": depreciation, "capex": capex, "incremental_us_capex": us_growth_capex,
            "delta_nwc": working_capital, "net_reinvestment": reinvestment,
            "fcff": nopat - reinvestment, "fcff_margin": (nopat - reinvestment) / revenue,
            "average_paid_use_index": use, "gross_addition_index": additions,
            "end_paid_use_index": state[-1]["end_paid_use_index"],
            "gross_addition_index_vs_baseline": addition_ratio,
            "us_revenue_vs_baseline": us / baseline["us_revenue"] - 1.0,
            "monthly_continuation_assumption": continuation,
            "net_revenue_per_paid_use_multiplier": net_revenue_factor,
            "acquisition_unit_cost_multiplier": scenario["acquisition_unit_cost_multiplier"][i],
            "internal_migration_fraction_context_only": scenario["internal_migration_fraction"],
        }
        rows.append(row)
        monthly.extend(state)
        start = state[-1]["end_paid_use_index"]
    value = dcf(contract, rows)
    return {"scenario": scenario, "annual": rows, "monthly": monthly, "valuation": value}


def _quarterly_outlook(contract, financial, reference, scenario_result):
    """Preserve V1 seasonality; relative state timing reallocates annual US sales."""
    year = contract["years"][0]
    if year != 2027:
        raise ValueError("This V1 handoff supports a first forecast year of 2027")
    seed = reference["base_forecast"][0]
    annual = scenario_result["annual"][1]
    baseline_states = reference["annual"][year]["monthly"]
    states = [r for r in scenario_result["monthly"] if r["year"] == year]
    raw_weights = []
    international_weights = []
    for q in range(1, 5):
        if q < 4:
            actual = financial["quarterly"][f"2026Q{q}"]
            us_share = actual["us_revenue_usd_m"] / seed["us_revenue"]
            international_share = actual["international_revenue_usd_m"] / seed["international_revenue"]
        else:
            us_share = seed["q4_us_revenue"] / seed["us_revenue"]
            international_share = seed["q4_international_revenue"] / seed["international_revenue"]
        label = f"{year}Q{q}"
        base_use = sum(r["average_paid_use_index"] for r in baseline_states if r["quarter"] == label)
        scenario_use = sum(r["average_paid_use_index"] for r in states if r["quarter"] == label)
        raw_weights.append(us_share * scenario_use / base_use)
        international_weights.append(international_share)
    normalizer = sum(raw_weights)
    if normalizer <= 0:
        raise ValueError("Quarterly allocation requires positive paid use")
    output = []
    for q in range(1, 5):
        us = annual["us_revenue"] * raw_weights[q - 1] / normalizer
        international = annual["international_revenue"] * international_weights[q - 1]
        output.append({
            "scenario_id": scenario_result["scenario"]["id"], "quarter": f"{year}Q{q}",
            "us_revenue_usd_m": us, "international_revenue_usd_m": international,
            "global_revenue_usd_m": us + international,
            "status": "V1_FINANCIAL_BASELINE_RECONCILED" if scenario_result["scenario"]["id"] == "V1_RECONCILIATION" else SCENARIO_STATUS,
            "method": "V1 FY2026 regional seasonal shares; US shares adjusted by relative monthly paid-use timing and renormalized to the annual scenario",
        })
    return output


def _price_requirements(contract, reference, config, acquisition_share, targets=None):
    years = contract["years"]
    grid_config = config.get("price_requirements", {})
    bracket = grid_config.get("gross_addition_multiplier_bracket", [0.5, 2.0])
    if not isinstance(bracket, list) or len(bracket) != 2:
        raise ValueError("Price requirement bracket must have two numbers")
    lower, upper = [_bounded(v, "gross-addition bracket", 0.0, 3.0) for v in bracket]
    if lower >= upper:
        raise ValueError("Price requirement bracket must be increasing")
    settings = grid_config.get("settings", [{"id": "BASE_COST_AND_CONTINUATION"}])
    target_values = targets if targets is not None else [
        ("CONDITIONAL_VALUE_EQUALS_REFERENCE_PRICE", contract["price"]),
        ("REFERENCE_PRICE_MEETS_ENTRY_DISCOUNT", contract["price"] / (1.0 - contract["margin_of_safety"])),
    ]
    output = []
    for setting in settings:
        specification = _prepare_scenario(setting, years, reference["continuation"])
        def value_at(multiplier):
            scenario = deepcopy(specification)
            scenario["gross_addition_multiplier"] = [multiplier] * len(years)
            return _simulate(contract, reference, scenario, acquisition_share)["valuation"]["fair_value"]
        grid = [lower + (upper - lower) * i / 40.0 for i in range(41)]
        values = [value_at(multiplier) for multiplier in grid]
        nondecreasing = all(a <= b + 1e-9 for a, b in zip(values, values[1:]))
        for target_name, target in target_values:
            roots = []
            for i in range(len(grid) - 1):
                lo, hi = grid[i], grid[i + 1]
                left, right = values[i] - target, values[i + 1] - target
                if abs(left) <= 1e-10:
                    roots.append(lo)
                if left * right < 0:
                    for _ in range(55):
                        mid = (lo + hi) / 2.0
                        middle = value_at(mid) - target
                        if left * middle <= 0:
                            hi = mid
                        else:
                            lo, left = mid, middle
                    roots.append((lo + hi) / 2.0)
            if abs(values[-1] - target) <= 1e-10:
                roots.append(grid[-1])
            distinct_roots = []
            for root in sorted(roots):
                if not distinct_roots or abs(root - distinct_roots[-1]) > 1e-7:
                    distinct_roots.append(root)
            root = distinct_roots[0] if distinct_roots else None
            scenario = deepcopy(specification)
            scenario["gross_addition_multiplier"] = [root] * len(years) if root is not None else [1.0] * len(years)
            matched = _simulate(contract, reference, scenario, acquisition_share) if root is not None else None
            output.append({
                "setting_id": specification["id"], "target": target_name,
                "reference_price_usd": contract["price"], "required_conditional_value_usd": target,
                "gross_addition_multiplier_required": root,
                "increase_in_monthly_gross_addition_rate_pct": None if root is None else 100.0 * (root - 1.0),
                "matched_conditional_value_usd": None if matched is None else matched["valuation"]["fair_value"],
                "fy2031_us_revenue_usd_m": None if matched is None else matched["annual"][-1]["us_revenue"],
                "status": "NO_CROSSING_IN_SEARCH_BRACKET" if not distinct_roots else ("SINGLE_CROSSING" if len(distinct_roots) == 1 else "MULTIPLE_CROSSINGS_LOWEST_REPORTED"),
                "root_count": len(distinct_roots), "all_crossings": distinct_roots,
                "search_multiplier_lower": lower, "search_multiplier_upper": upper,
                "minimum_grid_value_usd": min(values), "maximum_grid_value_usd": max(values),
                "sampled_values_nondecreasing": nondecreasing,
                "monthly_continuation_delta_pp": specification["continuation_delta_pp"][0],
                "acquisition_unit_cost_multiplier": specification["acquisition_unit_cost_multiplier"][0],
                "incremental_us_service_cost_ratio": specification["incremental_us_service_cost_ratio"][0],
                "incremental_us_capex_ratio": specification["incremental_us_capex_ratio"][0],
                "interpretation": "Conditional scenario requirement, not a forecast, app-download target, patient-growth estimate, or market consensus",
            })
    return output


def _structural_sensitivity(contract, financial, config, annual_index):
    """Expose how unidentified continuation and cost allocation change thresholds."""
    sensitivity = config.get("structural_sensitivity", {})
    continuation_grid = sensitivity.get("monthly_continuation_grid", [0.970, 0.985, 0.995])
    acquisition_grid = sensitivity.get("us_acquisition_marketing_share_grid", [0.20, 0.35, 0.50])
    root_config = {
        "price_requirements": {
            "gross_addition_multiplier_bracket": config.get("price_requirements", {}).get(
                "gross_addition_multiplier_bracket", [0.5, 2.0]
            ),
            "settings": [{"id": "STRUCTURAL_SENSITIVITY_BASE_COST"}],
        },
    }
    output = []
    for r_value in continuation_grid:
        continuation = _bounded(r_value, "structural sensitivity continuation", 0.0, 1.0, False)
        reference = _calibrate_reference(contract, financial, continuation, annual_index)
        neutral = _prepare_scenario({"id": "STRUCTURAL_SENSITIVITY_NEUTRAL"}, contract["years"], continuation)
        for share_value in acquisition_grid:
            share = _bounded(share_value, "structural sensitivity acquisition share", 0.0, 1.0)
            baseline_value = _simulate(contract, reference, neutral, share)["valuation"]["fair_value"]
            solved = _price_requirements(
                contract, reference, root_config, share,
                targets=[("CONDITIONAL_VALUE_EQUALS_REFERENCE_PRICE", contract["price"])],
            )[0]
            output.append({
                "monthly_continuation_assumption": continuation,
                "twelve_month_survival_assumption": continuation ** 12,
                "us_acquisition_sensitive_share_of_global_marketing": share,
                "reconciled_baseline_value_per_share_usd": baseline_value,
                "baseline_value_difference_usd": baseline_value - reference["base_valuation"]["fair_value"],
                "reference_price_usd": contract["price"],
                "gross_addition_multiplier_required": solved["gross_addition_multiplier_required"],
                "increase_in_monthly_gross_addition_rate_pct": solved["increase_in_monthly_gross_addition_rate_pct"],
                "matched_conditional_value_usd": solved["matched_conditional_value_usd"],
                "fy2031_us_revenue_usd_m": solved["fy2031_us_revenue_usd_m"],
                "root_status": solved["status"], "root_count": solved["root_count"],
                "search_multiplier_lower": solved["search_multiplier_lower"],
                "search_multiplier_upper": solved["search_multiplier_upper"],
                "minimum_grid_value_usd": solved["minimum_grid_value_usd"],
                "maximum_grid_value_usd": solved["maximum_grid_value_usd"],
                "interpretation": "Conditional sensitivity to unobserved continuation and acquisition-cost allocation; these parameters are not jointly identified by the financial or digital evidence",
            })
    return output


def run_operating_bridge(contract, financial, scenario_config):
    """Return joint operating scenarios and their reconciled cash-flow values.

    All inputs are read-only. Baseline V1 remains the adopted financial scenario;
    alternatives are unweighted conditional what-ifs. Numeric values use the
    V1 USD-million conventions, except per-share amounts and unitless indices.
    """
    if contract["years"] != [2027, 2028, 2029, 2030, 2031]:
        raise ValueError("The bridge requires the frozen FY2027-FY2031 V1 horizon")
    _bounded(contract["margin_of_safety"], "margin_of_safety", 0.0, 0.99)
    continuation = _bounded(scenario_config["baseline_monthly_continuation"],
                            "baseline_monthly_continuation", 0.0, 1.0, False)
    initial = _bounded(scenario_config.get("fy2026_average_paid_use_index", 100.0),
                       "fy2026_average_paid_use_index", 0.0, 1e6, False)
    acquisition_share = _bounded(scenario_config["us_acquisition_sensitive_share_of_global_marketing"],
                                 "us_acquisition_sensitive_share_of_global_marketing", 0.0, 1.0)
    reference = _calibrate_reference(contract, financial, continuation, initial)
    specifications = scenario_config.get("scenarios", [])
    if not specifications:
        raise ValueError("At least one operating scenario is required")
    scenarios = [_prepare_scenario(row, contract["years"], continuation) for row in specifications]
    ids = [row["id"] for row in scenarios]
    if len(ids) != len(set(ids)):
        raise ValueError("Scenario identifiers must be unique")
    if "V1_RECONCILIATION" not in ids:
        raise ValueError("Include the neutral V1_RECONCILIATION scenario")
    neutral = next(s for s in scenarios if s["id"] == "V1_RECONCILIATION")
    for key, value in DEFAULT_SHOCKS.items():
        if any(x != value for x in neutral[key]):
            raise ValueError("V1_RECONCILIATION must use zero intervention / unit multipliers")
    outputs = [_simulate(contract, reference, scenario, acquisition_share) for scenario in scenarios]
    reconciled = next(x for x in outputs if x["scenario"]["id"] == "V1_RECONCILIATION")
    keys = ["us_revenue", "international_revenue", "revenue", "gross_profit", "marketing",
            "rd", "other_sga", "ebit", "nopat", "da", "capex", "delta_nwc", "fcff"]
    differences = [abs(actual[key] - expected[key])
                   for actual, expected in zip(reconciled["annual"], reference["base_forecast"])
                   for key in keys]
    maximum_error = max(differences)
    valuation_error = abs(reconciled["valuation"]["fair_value"] - reference["base_valuation"]["fair_value"])
    if maximum_error > 1e-7 or valuation_error > 1e-8:
        raise ArithmeticError("Neutral monthly bridge failed exact V1 reconciliation")
    summaries = []
    annual_paths = []
    monthly_paths = []
    quarters = []
    for item in outputs:
        scenario = item["scenario"]
        value = item["valuation"]
        last = item["annual"][-1]
        summaries.append({
            "scenario_id": scenario["id"], "label": scenario["label"],
            "conditional_value_per_share_usd": value["fair_value"],
            "change_from_v1_base_usd": value["fair_value"] - reference["base_valuation"]["fair_value"],
            "gap_vs_reference_price_pct": 100.0 * value["upside_downside"],
            "reference_price_entry_condition_met": contract["price"] <= value["entry_value_at_mos"],
            "research_entry_price_usd": value["entry_value_at_mos"],
            "fy2031_us_revenue_usd_m": last["us_revenue"],
            "fy2031_global_revenue_usd_m": last["revenue"],
            "fy2031_ebit_margin_pct": 100.0 * last["ebit_margin"],
            "cumulative_2027_2031_marketing_usd_m": value["cumulative_marketing_2027_2031"],
            "cumulative_2027_2031_capex_usd_m": value["cumulative_capex_2027_2031"],
            "cumulative_2027_2031_fcff_usd_m": value["cumulative_fcff_2027_2031"],
            "terminal_share_of_enterprise_value_pct": 100.0 * value["terminal_share_of_ev"],
            "status": "V1_FINANCIAL_BASELINE_RECONCILED" if scenario["id"] == "V1_RECONCILIATION" else SCENARIO_STATUS,
            "rationale": scenario["rationale"],
        })
        for row in item["annual"]:
            annual_paths.append({**row, "scenario_id": scenario["id"]})
        monthly_paths.extend(item["monthly"])
        quarters.extend(_quarterly_outlook(contract, financial, reference, item))
    identification = []
    identification_values = scenario_config.get("continuation_identification_grid", [0.970, 0.985, 0.995])
    for value in identification_values:
        alternative_r = _bounded(value, "continuation identification grid", 0.0, 1.0, False)
        alternative = _calibrate_reference(contract, financial, alternative_r, initial)
        reference_spec = _prepare_scenario({"id": "IDENTIFICATION_BASE"}, contract["years"], alternative_r)
        same_revenue = _simulate(contract, alternative, reference_spec, acquisition_share)
        addition_test = _prepare_scenario(
            {"id": "IDENTIFICATION_ADDITION_TEST", "gross_addition_multiplier": 1.10},
            contract["years"], alternative_r,
        )
        addition_value = _simulate(contract, alternative, addition_test, acquisition_share)["valuation"]["fair_value"]
        identification.append({
            "monthly_continuation_assumption": alternative_r,
            "twelve_month_survival_assumption": alternative_r ** 12,
            "fy2027_gross_addition_index": alternative["annual"][2027]["gross_addition_index"],
            "fy2031_gross_addition_index": alternative["annual"][2031]["gross_addition_index"],
            "fy2027_us_revenue_usd_m": same_revenue["annual"][1]["us_revenue"],
            "fy2031_us_revenue_usd_m": same_revenue["annual"][-1]["us_revenue"],
            "conditional_value_per_share_usd": same_revenue["valuation"]["fair_value"],
            "illustrative_10pct_addition_rate_uplift_value_usd": addition_value,
            "illustrative_uplift_change_from_v1_usd": addition_value - reference["base_valuation"]["fair_value"],
            "interpretation": "Different unobserved continuation/addition combinations reproduce the same revenue and value; the financial history does not identify these user parameters",
        })
    assumptions = {
        "version": scenario_config.get("schema_version", "DXCM_V2_OPERATING_SCENARIOS_1.0"),
        "research_as_of": contract["as_of"], "reference_price_date": contract["quote_date"],
        "reference_price_usd": contract["price"],
        "baseline_monthly_continuation": continuation,
        "continuation_status": "UNOBSERVED_ANALYST_ASSUMPTION_NOT_ESTIMATED",
        "fy2026_average_paid_use_index": initial,
        "opening_end_2026_paid_use_index": reference["opening_end_index"],
        "opening_index_convention": "A smooth geometric FY2026 US-revenue growth path relates annual mean 100 to end-December use, assuming flat revenue per paid-use index; no patient count is observed",
        "revenue_per_average_index_usd_m": reference["revenue_per_average_index_usd_m"],
        "state_equation": "A_end[m] = continuation[m] * A_start[m] + gross_addition_rate[m] * A_start[m]",
        "revenue_equation": "US revenue[y] = annual mean of monthly (start + end)/2 paid-use index * FY2026 US revenue per index * relative net-revenue-per-use multiplier[y]",
        "gross_addition_multiplier_definition": "Multiplier of the baseline monthly gross-addition RATE; realized gross additions also change as the starting state evolves. Additions can include reactivation and are not identified as new-to-Dexcom patients.",
        "continuation_delta_unit": "Percentage points per MONTH; 0.1 means +0.001 to the monthly continuation rate",
        "monetization_multiplier_definition": "Annual LEVEL relative to the V1 constant-price index bridge, not an annual growth rate or app-to-revenue conversion coefficient",
        "us_acquisition_sensitive_share_of_global_marketing": acquisition_share,
        "marketing_equation": "V1 marketing * assumed US-acquisition share * gross-additions ratio * unit-cost multiplier + V1 marketing * remaining share * consolidated revenue ratio",
        "marketing_share_status": "UNOBSERVED_ANALYST_ASSUMPTION; marketing expense is not disclosed CAC and normalized additions are not customer counts",
        "geography": "US adoption, continuation, monetization, service and incremental capex affect US operating exposure; international revenue stays on the V1 Base path",
        "migration": "Internal migration fraction is context only and creates no new paid use or revenue in this module",
        "service_cost_basis": "Incremental service ratio applies to US revenue only, in addition to the selected V1 gross-margin/service convention",
        "capital_basis": "Incremental US capex ratio applies to US revenue; V1 base capex, depreciation and incremental working-capital conventions remain in the cash bridge",
        "terminal": "V1 normalized terminal growth/reinvestment formula supersedes explicit monthly states after 2031; no separately fitted infinite-horizon user model",
        "quarterly_allocation": "V1 FY2026 regional seasonality; relative monthly paid-use timing adjusts US quarterly shares, then shares are normalized to the annual result",
        "parameter_provenance": "All alternative shock values are analyst illustrations. No App, accessory, YouTube or text coefficient has been learned or automatically adopted.",
        "adopted_financial_case": "FROZEN_V1_BASELINE; V2 alternatives do not overwrite it",
        "probabilities_assigned": False, "models_trained": 0, "network_requests": 0,
        "paid_requests": 0,
    }
    return {
        "baseline_reconciliation": {
            "status": "PASS", "annual_values_compared": len(differences),
            "maximum_absolute_difference_usd_m": maximum_error,
            "value_per_share_difference_usd": valuation_error,
            "v1_base_value_per_share_usd": reference["base_valuation"]["fair_value"],
        },
        "scenario_summary": summaries, "annual_paths": annual_paths,
        "monthly_paths": monthly_paths, "quarterly_outlook": quarters,
        "parameter_identification": identification,
        "price_requirements": _price_requirements(contract, reference, scenario_config, acquisition_share),
        "structural_sensitivity": _structural_sensitivity(contract, financial, scenario_config, initial),
        "assumptions": assumptions, "scenario_specifications": scenarios,
    }
