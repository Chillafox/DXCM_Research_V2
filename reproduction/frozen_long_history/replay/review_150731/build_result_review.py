"""Summarize the actual long-history outputs without fitting or selecting models."""
from pathlib import Path
from itertools import combinations
import html
import json
import re
import shutil
import numpy as np
import pandas as pd

TASK = Path(__file__).resolve().parent
ROOT = TASK.parent
RESULT = Path((TASK / "active_result_path.txt").read_text().strip())
UPLOADED = TASK / "source/20261202T150731Z_05d_joint_youtube_keepa"
DELIVERY = ROOT / "deliverables/DXCM_Long_History_Result_20261202"
DELIVERY.mkdir(parents=True, exist_ok=True)

def read(name, base=RESULT):
    return pd.read_csv(base / ("05D_" + name + ".csv"), float_precision="round_trip")

def shown(frame, digits=3):
    return '<div class="table-scroll">' + frame.round(digits).to_html(
        index=False, escape=True, border=0, na_rep="—") + "</div>"

scores = read("outer_scores")
outer = read("outer_predictions")
plans = read("frozen_feature_plans")
retained = read("retained_by_source")
confirmation = read("Q2_Q3_confirmation")
forward = read("forward_forecasts")
removal = read("source_removal")
history = read("history_design_preflight")
receipt = json.loads((RESULT / "05D_run_receipt.json").read_text())
core = "F_SEARCH_YOUTUBE_APPLE_AMAZON"
variants = ["F", core, "JOINT_SELECTED", "V1_SEARCH_REBASED"]
aliases = {
    "F": "Financial", core: "Full four-source core",
    "JOINT_SELECTED": "Joint selected", "V1_SEARCH_REBASED": "Matched V1-method",
}
rf = scores[(scores.model_id == "RF") & scores.variant.isin(variants)].copy()
rf_table = rf.pivot(index="lead", columns="variant", values="MAE")[variants]
rf_table.columns = [aliases[x] for x in rf_table.columns]
rf_table["Outer quarters"] = rf.groupby("lead").n_quarters.first()
rf_table = rf_table.reset_index()
source_order = ("SEARCH", "YOUTUBE", "APPLE", "AMAZON")
arms = ["F" + ("_" + "_".join(c) if c else "")
        for k in range(5) for c in combinations(source_order, k)]
fixed = scores[scores.variant.isin(arms)].copy()
best = fixed.loc[fixed.groupby("lead").MAE.idxmin()].copy()
base = fixed[fixed.variant.eq("F")][["model_id", "lead", "MAE"]].rename(columns={"MAE": "financial_MAE"})
best = best.merge(base, on=["model_id", "lead"], validate="one_to_one")
best["improvement_pct"] = 100 * (best.financial_MAE - best.MAE) / best.financial_MAE.replace(0, np.nan)
best = best[["lead", "model_id", "variant", "n_quarters", "MAE", "financial_MAE", "improvement_pct"]]

# Standard post-run interval diagnostics; no use in feature/model selection.
def interval_metrics(frame):
    rows = []
    for key, g in frame.groupby(["phase", "model_id", "lead", "variant"], dropna=False):
        cols = ["actual_usd_m", "point_usd_m", "p10", "p90", "p025", "p975"]
        g = g[np.isfinite(g[cols].to_numpy(dtype=float)).all(axis=1)]
        if not len(g):
            continue
        y = g.actual_usd_m.to_numpy()
        m = g.point_usd_m.to_numpy()
        l80, u80 = g.p10.to_numpy(), g.p90.to_numpy()
        l95, u95 = g.p025.to_numpy(), g.p975.to_numpy()
        if ((l95 > l80) | (l80 > m) | (m > u80) | (u80 > u95)).any():
            raise ValueError("Saved prediction quantiles are not ordered.")
        is80 = u80 - l80 + 10 * np.maximum(l80-y, 0) + 10 * np.maximum(y-u80, 0)
        is95 = u95 - l95 + 40 * np.maximum(l95-y, 0) + 40 * np.maximum(y-u95, 0)
        wis = (.5*np.abs(y-m) + .1*is80 + .025*is95) / 2.5
        rows.append(dict(zip(["phase", "model_id", "lead", "variant"], key),
            n_quarters=len(g), interval_score_80=float(is80.mean()),
            interval_score_95=float(is95.mean()), WIS_two_intervals=float(wis.mean()),
            hits80=int(((y >= l80) & (y <= u80)).sum()),
            hits95=int(((y >= l95) & (y <= u95)).sum()),
            width80=float((u80-l80).mean()), width95=float((u95-l95).mean()),
            metric_use="POST_RUN_DIAGNOSTIC_NOT_MODEL_SELECTION"))
    return pd.DataFrame(rows)

intervals = interval_metrics(pd.concat([outer, confirmation], ignore_index=True))
intervals.to_csv(RESULT / "05D_review_interval_scores.csv", index=False)
rf_intervals = intervals[(intervals.model_id == "RF") & intervals.variant.isin(variants)
                         & intervals.phase.eq("OUTER")].copy()
if rf_intervals.empty:
    phase = str(outer.phase.iloc[0])
    rf_intervals = intervals[(intervals.model_id == "RF") & intervals.variant.isin(variants)
                             & intervals.phase.eq(phase)].copy()
for level in (80, 95):
    rf_intervals["Coverage " + str(level)] = rf_intervals["hits" + str(level)].astype(str) + "/" + rf_intervals.n_quarters.astype(str)
rf_intervals["Model"] = rf_intervals.variant.map(aliases)

# Compare the same untouched horizons only, not unequal long/short windows.
old_outer = read("outer_predictions", UPLOADED)
keys = ["model_id", "lead", "variant", "target_quarter"]
pair = outer[outer.lead.isin([2, 3])].merge(
    old_outer[old_outer.lead.isin([2, 3])], on=keys, suffixes=("_replay", "_uploaded"),
    validate="one_to_one")
point_delta = float((pair.point_usd_m_replay - pair.point_usd_m_uploaded).abs().max())
pair["point_difference_usd_m"] = pair.point_usd_m_replay - pair.point_usd_m_uploaded
pair["absolute_point_difference_usd_m"] = pair.point_difference_usd_m.abs()
pair["same_feature_order"] = pair.features_replay.eq(pair.features_uploaded)
pair["same_training_identity"] = pair.training_identity_replay.eq(pair.training_identity_uploaded)
pair["comparison_group"] = np.where(
    pair.variant.str.startswith("SELECTED") | pair.variant.eq("JOINT_SELECTED"),
    "Selected procedure", "Fixed-feature/reference")
replay_comparison = pair.groupby(["model_id", "comparison_group"], as_index=False).agg(
    matched_predictions=("point_difference_usd_m", "size"),
    differences_above_1e_8=("absolute_point_difference_usd_m", lambda v: int((v>1e-8).sum())),
    maximum_absolute_difference_usd_m=("absolute_point_difference_usd_m", "max"),
    same_feature_order=("same_feature_order", "all"),
    same_training_identity=("same_training_identity", "all"),
)
pair[keys + ["point_usd_m_uploaded", "point_usd_m_replay", "point_difference_usd_m",
             "same_feature_order", "same_training_identity", "comparison_group"]].to_csv(
    RESULT / "05D_review_replay_differences.csv", index=False)
source_pairs = []
for lead, g in outer[outer.model_id.eq("RF")].groupby("lead"):
    baseline = g[g.variant.eq("F")][["target_quarter", "absolute_error_usd_m"]].rename(
        columns={"absolute_error_usd_m": "financial_absolute_error"})
    selected = g[g.variant.eq("JOINT_SELECTED")].merge(baseline, on="target_quarter", validate="one_to_one")
    gain = selected.financial_absolute_error - selected.absolute_error_usd_m
    source_pairs.append({
        "lead": int(lead), "n_quarters": len(gain), "improved_quarters": int((gain>1e-8).sum()),
        "worse_quarters": int((gain < -1e-8).sum()), "tied_quarters": int((gain.abs() <= 1e-8).sum()),
        "mean_paired_gain_usd_m": float(gain.mean()),
        "best_quarter_gain_usd_m": float(gain.max()), "worst_quarter_gain_usd_m": float(gain.min()),
    })
paired_summary = pd.DataFrame(source_pairs)
paired_summary.to_csv(RESULT / "05D_review_paired_summary.csv", index=False)

confirm_table = confirmation[
    confirmation.model_id.eq("RF") & confirmation.variant.isin(["F", "JOINT_SELECTED", "V1_SEARCH_REBASED"])
][["target_quarter", "variant", "actual_usd_m", "point_usd_m", "absolute_error_usd_m", "absolute_pct_error"]].copy()
confirm_table["variant"] = confirm_table.variant.map(aliases)
forecast_table = forward[
    forward.model_id.eq("RF") & forward.variant.isin(["F", "JOINT_SELECTED", "V1_SEARCH_REBASED"])
][["target_quarter", "variant", "point_usd_m", "p10", "p90", "p025", "p975"]].copy()
forecast_table["variant"] = forecast_table.variant.map(aliases)
rf_remove = removal[removal.model_id.eq("RF") & removal.comparison.eq("SELECTED_PIPELINE_SOURCE_REMOVAL")]

summary = {
    "uploaded_run": UPLOADED.name, "replay_run": RESULT.name,
    "execution_started_at": receipt["provenance"]["archive_replay"]["executed_at_utc"],
    "forecast_as_of": receipt["provenance"]["archive_replay"]["forecast_as_of_utc"],
    "unchanged_horizon_matched_rows": len(pair), "unchanged_horizon_max_point_difference_usd_m": point_delta,
    "same_sample_replay_comparison": replay_comparison.to_dict(orient="records"),
    "replay_difference_status": "RF_DIFFERENCES_OBSERVED_CAUSE_NOT_UNIQUELY_ESTABLISHED",
    "rf_mae": rf_table.to_dict(orient="records"),
    "best_observed_fixed_arms": best.to_dict(orient="records"),
    "rf_retained": retained[retained.model_id.eq("RF")].to_dict(orient="records"),
    "rf_paired_summary": paired_summary.to_dict(orient="records"),
    "rf_confirmation": confirm_table.to_dict(orient="records"),
    "rf_forward": forecast_table.to_dict(orient="records"),
    "rf_source_removal": rf_remove.to_dict(orient="records"),
    "rf_interval_diagnostics": rf_intervals.to_dict(orient="records"),
}
(TASK / "completed_review_summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")

section = '<section class="section"><h2>Read this first: completed long-history replay</h2>'
section += '<p>The uploaded run successfully repaired previous-result date matching, but retained the old 2/5/2-quarter evaluation. '
section += 'This report uses the actual exported quarterly inputs to execute the already-declared LONG-HISTORY V1, with 8/5/2 outer quarters. '
section += 'No source was reacquired. The four engines, 16 source combinations, RF deletion rule and primary median MAE criterion are unchanged.</p>'
section += '<p><b>Execution:</b> ' + html.escape(str(summary["execution_started_at"])) + '. <b>Forecast as-of:</b> ' + html.escape(str(summary["forecast_as_of"])) + '. '
section += 'The as-of time is held at the uploaded run for a controlled comparison; it is not the later replay execution timestamp.</p>'
section += '<h3>1. RF point-forecast comparison — MAE, USD millions</h3>' + shown(rf_table)
section += '<p>Compare candidates within a lead on identical quarters. The new eight-quarter lead-one MAE must not be directly compared with the old two-quarter MAE as a measure of improvement.</p>'
section += '<h3>2. Lowest observed fixed source combination in each lead</h3>' + shown(best)
section += '<p>These are retrospective observed minima among the declared 16 combinations and four algorithms, not independently validated universal winners. '
section += 'The complete original score tables below also retain F_COVERAGE and other diagnostics.</p>'
section += '<h3>3. Selected RF: how often did it beat its financial baseline?</h3>' + shown(paired_summary)
section += '<h3>4. Which features survived together?</h3>' + shown(retained[retained.model_id.eq("RF")])
section += '<p>Apple means written reviews and ratings. Video-comment persistence is not patient retention. Amazon histories are accessory proxies. '
section += 'Retained counts are not source percentage weights.</p>'
section += '<h3>5. Removing a source from the selected RF procedure</h3>' + shown(rf_remove)
section += '<p>Positive MAE change after removal means the removal hurts; negative means the removal improves results. '
section += 'These conditional differences do not add up to 100% and are not causal effects.</p>'
section += '<h3>6. Previously seen Q2/Q3 confirmation</h3>' + shown(confirm_table)
section += '<p>Both use the existing May 24 origin. These outcomes have already been inspected and are not new untouched tests.</p>'
section += '<h3>7. Dated forward snapshot — U.S. revenue, USD millions</h3>' + shown(forecast_table)
section += '<p>Q4 2026 is a current-quarter estimate at this as-of date. Q1/Q2 2027 are future-quarter forecasts. Actuals are unknown and forward accuracy is not scored.</p>'
section += '<h3>8. Supplementary uncertainty diagnostics</h3>' + shown(rf_intervals[
    ["lead", "Model", "n_quarters", "WIS_two_intervals", "Coverage 80", "width80", "Coverage 95", "width95"]])
section += '<p>WIS is calculated after the run from the saved median and 80%/95% central intervals; lower is better. '
section += 'It penalizes both interval width and misses, and was not used to select features or choose a model. '
section += 'With only two interval levels it is not a full-distribution CRPS. Native intervals remain uncalibrated, and the RF variance heuristic remains in place. '
section += 'The formula follows <a href="https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618">Bracher et al. (2021)</a>.</p>'
section += '<h3>Reproducibility and evidence boundary</h3>'
section += '<p>Lead-two/three retain their original training and validation quarters. The ' + str(len(pair)) + ' matched predictions do not all reproduce exactly. '
section += 'STATE, GAM and BART agree to numerical roundoff; some RF fixed-feature results differ, and RF selection paths can consequently diverge. '
section += 'The exported quarterly and financial inputs are identical, and matched training identities are identical. '
section += 'The cause of the remaining RF replay differences has not been uniquely established; library/runtime behavior or reconstruction of in-memory floating-point values are possible explanations, not verified causes. '
section += 'These differences must not be credited to longer history, new data, or model improvement. The original uploaded results are preserved alongside this replay.</p>'
section += shown(replay_comparison, digits=9)
section += '<p>The 1e-8 reporting tolerance above detects numerical differences; it is not a model-selection threshold. '
section += 'The original implementation includes the full forecast timestamp in RF/BART random seeds. Holding the forecast as-of time fixed prevents timestamp-only seed changes in this comparison, but does not guarantee identical results across environments. '
section += 'Historical source discovery/mapping is retrospective rather than certified point-in-time. No source data, target labels, scoring preference or minimum-history threshold was invented or relaxed.</p>'
section += '</section>'

raw = (RESULT / "DXCM_05D_Joint_Feature_Review.html").read_text(encoding="utf-8")
if raw.count("</header>") != 1:
    raise ValueError("Expected one report header.")
review_html = raw.replace("</header>", "</header>" + section, 1)
review_html = re.sub(r"<title>.*?</title>",
    "<title>DXCM 05D | Completed long-history results | December 2, 2026</title>",
    review_html, count=1, flags=re.S)
report = DELIVERY / "DXCM_05D_Long_History_Review.html"
report.write_text(review_html, encoding="utf-8")
shutil.copy2(report, RESULT / report.name)
print(json.dumps(summary, indent=2, default=str))
print("Review report:", report)
