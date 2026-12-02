"""Add only the missing Q3 one-quarter confirmation and bounded RF diagnostics.

The feature plans stay frozen before Q2. No feature selection, collector, or
historical model grid is executed here. Existing Q2 predictions are reused.
"""
from pathlib import Path
from importlib.metadata import version
import argparse
import hashlib
import json
import sys
import time

from closure_runtime import load_runtime


def fit_one(namespace, model, train, row, columns, reference=False):
    return namespace["_jd_fit"](model, train, row, columns, namespace["CFG"], {},
                                {"fits": 0, "cache_hits": 0}, reference=reference)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact-root", type=Path,
                        default=Path(__file__).resolve().parent.parent / "recovered/long_history")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "outputs")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    receipt_path = args.output / "05D_Q3_one_quarter_receipt.json"
    if receipt_path.exists() and not args.overwrite:
        print("Completed receipt already exists; reuse the saved confirmation:", receipt_path)
        return

    started = time.perf_counter()
    ns = load_runtime(args.artifact_root)
    pd, np = ns["pd"], ns["np"]
    executed = pd.Timestamp.now(tz="UTC").isoformat()
    inputs, data_root = ns["INPUTS"], ns["DATA_ROOT"]
    plans = pd.read_csv(data_root / "05D_frozen_feature_plans.csv", float_precision="round_trip")
    plans = plans[plans.lead.eq(1)].copy()
    if len(plans) != 77 or plans.duplicated(["model_id", "lead", "variant"]).any():
        raise ValueError("Expected exactly the 77 saved lead-one feature plans.")
    if not plans.selection_target_cutoff.eq("2026Q1").all():
        raise ValueError("Feature plans must have been frozen before Q2.")
    examples = inputs["examples"]
    matched = examples[examples.lead.eq(1) & examples.feature_quarter.eq("2026Q2")
                       & examples.target_quarter.eq("2026Q3")]
    if len(matched) != 1:
        raise ValueError("The actual input does not contain one complete Q2-to-Q3 example.")
    row = matched.iloc[0].copy()
    # This is the original notebook's fixed quarterly schedule, not a new
    # forecast date chosen after looking at errors or an invented release date.
    origin = pd.Timestamp(row.forecast_origin)
    common = list(inputs["common_columns_by_lead"][1])
    history = examples[examples.lead.eq(1) & examples.target_quarter.le("2026Q2")].copy()
    train = ns["full_available_training_rows"](history, row, common).sort_values("target_ordinal")
    if row[common].isna().any() or len(train) != 17:
        raise ValueError("Expected a complete forecast row and 17 known-label training quarters.")
    if not pd.to_datetime(train.label_available, utc=True).le(origin).all():
        raise ValueError("A training label was not yet available at the recorded origin.")
    if pd.Timestamp(row.label_available) <= origin:
        raise ValueError("The target must not be a known label at the forecast origin.")
    print("Q3 lead-one confirmation:", origin.isoformat(), "training rows:", len(train), flush=True)

    families = inputs["family_pools_by_lead"][1]
    cache, counters, predictions = {}, {"fits": 0, "cache_hits": 0}, []
    for model, group in plans.groupby("model_id", sort=False):
        for _, plan in group.iterrows():
            columns = str(plan.features).split("|")
            spec = dict(variant=str(plan.variant), columns=columns,
                        reference=str(plan.variant) == "V1_SEARCH_REBASED",
                        selection_status=str(plan.selection_status),
                        removed_source=plan.get("removed_source", ""),
                        ablation_definition=plan.get("ablation_definition", ""))
            fitted = ns["_jd_fit"](str(model), train, row, columns, ns["CFG"], cache,
                                   counters, reference=spec["reference"])
            tagged = ns["_jd_tag_prediction"](
                fitted, spec, families, "CONFIRMATION",
                selection_label_cutoff=str(plan.selection_target_cutoff),
                selection_origin=str(plan.selection_origin), inner_MAE=float(plan.inner_MAE),
                test_used_for_selection=False,
                confirmation_status="PREVIOUSLY_SEEN_ROLLING_ORIGIN_ONE_QUARTER_CONFIRMATION",
                feature_set_frozen_pre_Q2=True)
            tagged["confirmation_design"] = "Q2_FEATURES_Q3_TARGET_INHERITED_AUG24_ORIGIN"
            tagged["computed_at_utc"] = executed
            predictions.append(tagged)
        pd.DataFrame(predictions).to_csv(args.output / "05D_Q3_one_quarter_confirmation.csv", index=False)
        print("Completed", model, "rows:", len(group), "elapsed:", round(time.perf_counter()-started, 1), flush=True)
    q3 = pd.DataFrame(predictions)
    q2 = pd.read_csv(data_root / "05D_Q2_Q3_confirmation.csv", float_precision="round_trip")
    q2 = q2[q2.target_quarter.eq("2026Q2") & q2.lead.eq(1)].copy()
    q2["confirmation_design"] = "Q1_FEATURES_Q2_TARGET_SAVED_MAY24_ORIGIN"
    q2["computed_at_utc"] = "REUSED_COMPLETED_LONG_HISTORY_RUN"
    combined = pd.concat([q2, q3], ignore_index=True)
    combined.to_csv(args.output / "05D_Q2_Q3_one_quarter_confirmation.csv", index=False)
    score = ns["jd_summarize"](combined)
    score.to_csv(args.output / "05D_Q2_Q3_one_quarter_scores.csv", index=False)

    # Repeat only two RF fits, on identical matrices with independent caches.
    repeat_rows = []
    for variant in ("F", "F_SEARCH_YOUTUBE_APPLE_AMAZON"):
        base = q3[q3.model_id.eq("RF") & q3.variant.eq(variant)].iloc[0]
        again = fit_one(ns, "RF", train, row, str(base.features).split("|"))
        fields = ["point_usd_m", "p10", "p90", "p025", "p975"]
        differences = [abs(float(base[field]) - float(again[field])) for field in fields]
        repeat_rows.append({"target_quarter": "2026Q3", "variant": variant,
                            "maximum_point_or_interval_difference_usd_m": max(differences),
                            "same_training_identity": base.training_identity == again["training_identity"],
                            "same_features": base.features == again["features"],
                            "independent_fit_caches": True,
                            "scope": "CURRENT_RUNTIME_IDENTICAL_INPUTS_ORIGIN_AND_SEED_ONLY"})
    repeats = pd.DataFrame(repeat_rows)
    repeats.to_csv(args.output / "05D_RF_identical_input_repeatability.csv", index=False)

    # Diagnose one existing cross-environment fixed-arm discrepancy. This
    # measures parser sensitivity; it cannot establish the user's old runtime.
    old_root = args.artifact_root / "replay/review_150731/source/20261202T150731Z_05d_joint_youtube_keepa"
    old = pd.read_csv(old_root / "05D_outer_predictions.csv", float_precision="round_trip")
    saved = pd.read_csv(data_root / "05D_outer_predictions.csv", float_precision="round_trip")
    keys = ["model_id", "lead", "variant", "target_quarter"]
    pair = saved[saved.model_id.eq("RF") & saved.lead.isin([2, 3])
                 & saved.variant.str.startswith("F")].merge(
        old[old.model_id.eq("RF") & old.lead.isin([2, 3]) & old.variant.str.startswith("F")],
        on=keys, suffixes=("_saved", "_submitted"), validate="one_to_one")
    pair["absolute_delta"] = (pair.point_usd_m_saved-pair.point_usd_m_submitted).abs()
    chosen = pair.loc[pair.absolute_delta.idxmax()]
    round_row = examples[examples.lead.eq(int(chosen.lead))
                         & examples.target_quarter.eq(chosen.target_quarter)].iloc[0].copy()
    round_row["forecast_origin"] = pd.Timestamp(chosen.forecast_origin_saved)
    round_common = inputs["common_columns_by_lead"][int(chosen.lead)]
    round_history = inputs["common_development_by_lead"][int(chosen.lead)]
    round_train = ns["full_available_training_rows"](round_history, round_row, round_common)
    columns = str(chosen.features_saved).split("|")
    round_fit = fit_one(ns, "RF", round_train, round_row, columns)
    default_ns = load_runtime(args.artifact_root, float_precision=None)
    default_examples = default_ns["INPUTS"]["examples"]
    default_row = default_examples[default_examples.lead.eq(int(chosen.lead))
                                   & default_examples.target_quarter.eq(chosen.target_quarter)].iloc[0].copy()
    default_row["forecast_origin"] = pd.Timestamp(chosen.forecast_origin_saved)
    default_history = default_ns["INPUTS"]["common_development_by_lead"][int(chosen.lead)]
    default_train = default_ns["full_available_training_rows"](default_history, default_row, round_common)
    default_fit = fit_one(default_ns, "RF", default_train, default_row, columns)
    round_train = round_train.sort_values("target_ordinal")
    default_train = default_train.sort_values("target_ordinal")
    parse_check = {"model_id": "RF", "lead": int(chosen.lead), "variant": str(chosen.variant),
                   "target_quarter": str(chosen.target_quarter),
                   "submitted_point_usd_m": float(chosen.point_usd_m_submitted),
                   "saved_replay_point_usd_m": float(chosen.point_usd_m_saved),
                   "current_round_trip_point_usd_m": round_fit["point_usd_m"],
                   "current_default_parser_point_usd_m": default_fit["point_usd_m"],
                   "parser_change_absolute_point_difference_usd_m": abs(round_fit["point_usd_m"]-default_fit["point_usd_m"]),
                   "max_training_feature_difference": float(np.max(np.abs(round_train[columns].to_numpy()-default_train[columns].to_numpy()))),
                   "max_training_target_difference": float(np.max(np.abs(round_train.y.to_numpy()-default_train.y.to_numpy()))),
                   "max_forecast_feature_difference": float(np.max(np.abs(round_row[columns].to_numpy(dtype=float)-default_row[columns].to_numpy(dtype=float)))),
                   "scope": "ONE_PREVIOUSLY_DIFFERING_FIXED_ARM_PARSER_DIAGNOSTIC_NOT_A_GLOBAL_CAUSE_PROOF"}
    pd.DataFrame([parse_check]).to_csv(args.output / "05D_RF_parser_sensitivity.csv", index=False)

    receipt = {
        "status": "COMPLETED", "computed_at_utc": executed,
        "confirmation_target": "2026Q3", "feature_quarter": "2026Q2", "lead": 1,
        "forecast_origin": origin.isoformat(),
        "origin_basis": "ORIGINAL_MAKE_EXAMPLES_FIXED_QUARTERLY_SCHEDULE_VALIDATED_AGAINST_RELEASE_AVAILABILITY",
        "training_n": len(train), "training_first_target": str(train.target_quarter.min()),
        "training_last_target": str(train.target_quarter.max()),
        "latest_training_label_available": pd.Timestamp(train.label_available.max()).isoformat(),
        "target_label_available": pd.Timestamp(row.label_available).isoformat(),
        "feature_selection_cutoff": "2026Q1", "feature_reselection_performed": False,
        "target_used_for_fit_seed_or_selection": False, "previously_seen_confirmation_not_blind": True,
        "q3_prediction_rows": len(q3), "reused_q2_prediction_rows": len(q2),
        "confirmation_fit_calls": counters["fits"], "confirmation_cache_hits": counters["cache_hits"],
        "additional_rf_diagnostic_fit_calls": 4, "source_api_calls": 0,
        "preserved_notebook_sha256": ns["NOTEBOOK_SHA256"],
        "input_sha256": {f"05D_input_{name}.csv": hashlib.sha256((data_root / f"05D_input_{name}.csv").read_bytes()).hexdigest()
                         for name in ("quarterly", "financial", "dictionary")},
        "frozen_plans_sha256": hashlib.sha256((data_root / "05D_frozen_feature_plans.csv").read_bytes()).hexdigest(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "runtime_loader_sha256": hashlib.sha256(Path(__file__).with_name("closure_runtime.py").read_bytes()).hexdigest(),
        "runtime": {name: version(name) for name in ("numpy", "pandas", "scipy", "scikit-learn", "joblib")},
        "python_version": sys.version,
        "rf_current_runtime_repeatability": repeat_rows,
        "rf_parser_sensitivity": parse_check,
        "cross_environment_rf_cause": "NOT_UNIQUELY_ESTABLISHED",
        "historical_source_point_in_time_established": False,
        "elapsed_seconds": time.perf_counter()-started,
    }
    receipt_path.write_text(json.dumps(receipt, indent=2, default=str), encoding="utf-8")
    print(json.dumps(receipt, indent=2, default=str), flush=True)
    print("Q3 narrow closure complete:", args.output, flush=True)


if __name__ == "__main__":
    main()
