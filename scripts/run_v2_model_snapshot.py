"""Reproduce the V2 Q4 model snapshot from the packaged aggregate inputs.

Run from the project directory:
    python scripts/run_v2_model_snapshot.py
    python scripts/run_v2_model_snapshot.py --output data/my_replay

This is an optional full offline numerical replay. It does not call collectors,
use API keys, or need the original Windows project caches. The saved release
reports can be read without running it. Historical audits remain multi-lead;
all new forward rows target 2026Q4. The model engines and selection protocol
are executed directly from the hash-verified maintained Q4 notebook.
"""
from pathlib import Path
import os
import sys
import json
import hashlib
import shutil
import argparse

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("MPLBACKEND", "Agg")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NOTEBOOK_PATH = PROJECT_ROOT / "notebooks/05D_dxcm_joint_feature_model.ipynb"
SOURCE_DIR = (PROJECT_ROOT / "reproduction/frozen_long_history/replay/review_150731/source"
              / "20261202T150731Z_05d_joint_youtube_keepa")
EXPECTED_NOTEBOOK_SHA = "5cf77dd212ff028b88ca7c0b041190d32feba27c4a8d32740ad25f4df939b0ed"
notebook_bytes = NOTEBOOK_PATH.read_bytes()
if hashlib.sha256(notebook_bytes).hexdigest() != EXPECTED_NOTEBOOK_SHA:
    raise ValueError("The packaged Q4 V2 notebook does not match its recorded hash.")
notebook = json.loads(notebook_bytes)


def execute_cell(index):
    source = "".join(notebook["cells"][index]["source"])
    exec(compile(source, f"{NOTEBOOK_PATH.name}:cell_{index}", "exec"), globals())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/replay_outputs"),
                        help="Output base; a relative path is resolved under the project root.")
    args = parser.parse_args()
    # Keep the notebook's imports, model configuration and declared dates.
    setup = "".join(notebook["cells"][2]["source"])
    exec(compile(setup.split("ROOT = discover_project_root()")[0],
                 "05D_original_setup", "exec"), globals())
    from importlib.metadata import version

    def display(*args, **kwargs):
        # The original report is written in full; suppress only notebook UI output.
        return None

    ROOT = PROJECT_ROOT
    requested_output = args.output.expanduser()
    OUTPUT_BASE = (requested_output if requested_output.is_absolute()
                   else PROJECT_ROOT / requested_output).resolve()
    RUN_ID = RUN_STARTED_UTC.strftime("%Y%m%dT%H%M%SZ") + "_05d_joint_q4_v2_snapshot"
    EXPORT_DIR = OUTPUT_BASE / RUN_ID
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    # Hold the recorded as-of time fixed for a controlled old/new comparison.
    source_forward = pd.read_csv(SOURCE_DIR / "05D_forward_forecasts.csv", nrows=1)
    FORWARD_ORIGIN = pd.Timestamp(source_forward.forecast_origin.iloc[0])
    print("05D Q4-FOCUS V2 | OFFLINE PACKAGED SNAPSHOT REPLAY", flush=True)
    print("Execution started:", RUN_STARTED_UTC.isoformat(), flush=True)
    print("Forecast as-of retained:", FORWARD_ORIGIN.isoformat(), flush=True)
    print("Result directory:", EXPORT_DIR, flush=True)
    (OUTPUT_BASE / "active_snapshot_result_path.txt").write_text(str(EXPORT_DIR), encoding="utf-8")

    # Definitions only: no local collection adapters are invoked.
    for index in (3, 4, 6, 7, 8, 9, 10):
        execute_cell(index)
    TABLES = {
        name: pd.read_csv(SOURCE_DIR / ("05D_input_" + name + ".csv"),
                          float_precision="round_trip")
        for name in ("quarterly", "financial", "dictionary")
    }
    PROVENANCE = json.loads((SOURCE_DIR / "05D_input_provenance.json").read_text())
    input_files = ["05D_input_quarterly.csv", "05D_input_financial.csv",
                   "05D_input_dictionary.csv", "05D_input_provenance.json"]
    PROVENANCE["input_mode"] = "ACTUAL_EXPORTED_AGGREGATES_NO_REACQUISITION"
    PROVENANCE["archive_replay"] = {
        "wrapper_mode": "PORTABLE_V2_Q4_OFFLINE_SNAPSHOT",
        "source_run_id": SOURCE_DIR.name,
        "source_archive": "20261202T150731Z_05d_joint_youtube_keepa.rar",
        "source_input_sha256": {
            name: hashlib.sha256((SOURCE_DIR / name).read_bytes()).hexdigest()
            for name in input_files
        },
        "maintained_notebook_sha256": EXPECTED_NOTEBOOK_SHA,
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "executed_at_utc": RUN_STARTED_UTC.isoformat(),
        "forecast_as_of_utc": FORWARD_ORIGIN.isoformat(),
        "forecast_origin_policy": "SAME_AS_SUBMITTED_RUN_FOR_CONTROLLED_COMPARISON",
        "source_aggregation_recomputed": False,
        "paid_or_source_api_calls": 0,
        "runtime": {name: version(name) for name in
                    ("numpy", "pandas", "scipy", "scikit-learn", "joblib")},
        "python_version": sys.version,
    }
    specs = [
        {**spec, "reason": "Declared retrospective candidate; 05D applies its existing pretest eligibility and selection."}
        for spec in DEFAULT_AMAZON_FEATURE_SPECS
    ]
    INPUTS, SHORT_INPUTS, HISTORY_DESIGN, EXTENSION = jd_prepare_long_history(
        globals(), TABLES, specs, CFG, TRAIN_TARGET_END, FROZEN_ORIGIN)
    PROVENANCE["experiment_design"] = "LONG_HISTORY_PRIMARY_PLUS_MATCHED_SHORT_HISTORY_BADGE_INCREMENT"
    PROVENANCE["reserved_short_history_feature"] = "amazon_badge_log_level"
    PROVENANCE["reservation_basis"] = "DECLARED_COVERAGE_DESIGN_NOT_ERROR_BASED_FEATURE_RANKING"
    PROVENANCE["history_design"] = json.loads(HISTORY_DESIGN.to_json(orient="records"))
    PROVENANCE["reporting_maintenance"] = "UTC_NS_TRAINING_IDENTITY_20261202"
    # Same scope metadata as the current notebook, included in the signature.
    PROVENANCE["forward_publication_scope"] = {
        "release": "Q4_FOCUS_V1_20261202", "targets": ["2026Q4"],
        "feature_quarter": "2026Q3", "lead": 1,
        "historical_multi_lead_audits_retained": True,
        "legacy_confirmation_leads": {"2026Q2": 1, "2026Q3": 2},
        "legacy_Q3_is_one_quarter_confirmation": False,
    }
    PROVENANCE["v2_additional_confirmation"] = {
        "separate_saved_evidence": "data/model_results/confirmation_one_quarter",
        "q3_one_quarter_confirmation_recomputed_by_this_runner": False,
        "note": "The separate narrow confirmation script reproduces the later Q3 lead-one addition.",
    }

    # Preserve original measurement audits; derive only the changed model audits.
    audit_names = (
        "appkittie_intended_app_audit", "appkittie_metric_candidate_audit",
        "appkittie_monthly_candidate_values", "appkittie_quarterly_candidate_values",
        "keepa_feature_audit", "keepa_mapping_audit", "keepa_product_coverage",
        "keepa_coverage", "keepa_monthly_audit", "youtube_collection_status",
        "youtube_quarterly_refresh_changes",
    )
    SOURCE_AUDITS = {
        name: pd.read_csv(SOURCE_DIR / ("05D_" + name + ".csv"),
                          float_precision="round_trip")
        for name in audit_names
    }
    SOURCE_STATUS = pd.read_csv(SOURCE_DIR / "05D_current_source_status.csv")
    mask = SOURCE_STATUS.source.eq("AMAZON_KEEPA")
    SOURCE_STATUS.loc[mask, "model_use_status"] = "EIGHT_PRIMARY_CANDIDATES_PLUS_ONE_RESERVED_BADGE_INCREMENT"
    SOURCE_AUDITS.update({
        "current_source_status": SOURCE_STATUS,
        "current_feature_definitions": TABLES["dictionary"],
        "history_design": HISTORY_DESIGN,
        "short_window_candidate_eligibility": SHORT_INPUTS["candidate_eligibility"],
        "short_window_common_sample_ledger": SHORT_INPUTS["common_row_ledger"],
    })
    SOURCE_AUDITS.update(jd_pretest_feature_evidence(INPUTS))
    ENGINE_CODE_HASH = CODE_HASH
    INTEGRATION_CODE_HASH = "77bed172e1e6910c36089bea27aff1b209d124f306b120d6bb094064d7d7ac7d"
    data_bytes = "".join(TABLES[k].to_csv(index=False) for k in
                         ("quarterly", "financial", "dictionary")).encode()
    DATA_HASH = hashlib.sha256(data_bytes).hexdigest()
    PROVENANCE_HASH = hashlib.sha256(json.dumps(
        PROVENANCE, sort_keys=True, default=str).encode()).hexdigest()
    CODE_HASH = hashlib.sha256((ENGINE_CODE_HASH + INTEGRATION_CODE_HASH).encode()).hexdigest()
    SIGNATURE = hashlib.sha256((CODE_HASH + DATA_HASH + PROVENANCE_HASH
                               + json.dumps(CFG, sort_keys=True)).encode()).hexdigest()
    CHECKPOINT_DIR = OUTPUT_BASE / "computation_cache" / SIGNATURE
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    PROVENANCE["numerical_engine_code_sha256"] = ENGINE_CODE_HASH
    PROVENANCE["input_integration_code_sha256"] = INTEGRATION_CODE_HASH
    PROVENANCE["input_provenance_sha256"] = PROVENANCE_HASH
    for name, frame in TABLES.items():
        frame.to_csv(EXPORT_DIR / ("05D_input_" + name + ".csv"), index=False)
    (EXPORT_DIR / "05D_input_provenance.json").write_text(
        json.dumps(PROVENANCE, indent=2, default=str), encoding="utf-8")

    RUN_SNAPSHOT = dict(EMBEDDED_SNAPSHOT)
    RUN_SNAPSHOT["provenance"] = PROVENANCE
    RUN_SNAPSHOT["source_refresh_status"] = json.loads(SOURCE_STATUS.to_json(orient="records"))
    RUN_SNAPSHOT["quarterly_metric_changes"] = json.loads(
        SOURCE_AUDITS["youtube_quarterly_refresh_changes"].to_json(orient="records"))
    for lead, families in INPUTS["family_pools_by_lead"].items():
        for arm, sources in FULL_ARM_SOURCES.items():
            mask = INPUTS["common_row_ledger"].lead.eq(lead) & INPUTS["common_row_ledger"].arm.eq(arm)
            absent = [source for source in sources if not families[source]]
            INPUTS["common_row_ledger"].loc[mask, "sources_without_eligible_features"] = "|".join(absent)
            INPUTS["common_row_ledger"].loc[mask, "source_use_status"] = (
                "SOME_DECLARED_SOURCES_HAVE_NO_ELIGIBLE_FEATURES" if absent
                else "DECLARED_SOURCE_FEATURES_AVAILABLE")

    for index in (13, 14):
        execute_cell(index)
    history = jd_history_design_preflight(INPUTS, SHORT_INPUTS, CFG)
    print(history.to_string(index=False), flush=True)
    if history["primary_training_quarters"].tolist() != [16, 15, 14]:
        raise ValueError("The exported inputs do not reproduce the declared long-history training rows.")
    if history["primary_outer_quarters"].tolist() != [8, 5, 2]:
        raise ValueError("The exported inputs do not reproduce the declared long-history evaluation.")
    # Exactly the original fitting/confirmation/report cells, with no loss change.
    for index in (15, 17, 18, 20, 21):
        print("Executing maintained notebook cell", index, flush=True)
        execute_cell(index)
        if index == 18:
            if (FORWARD.empty or set(FORWARD["target_quarter"]) != {"2026Q4"}
                    or set(FORWARD["lead"]) != {1}
                    or set(FORWARD["feature_quarter"]) != {"2026Q3"}):
                raise ValueError("The V2 publication scope requires Q3 features and Q4-only forward rows.")
            if not pd.to_datetime(FORWARD["forecast_origin"], utc=True).eq(FORWARD_ORIGIN).all():
                raise ValueError("The replay must preserve the submitted forecast as-of timestamp.")
    shutil.copy2(Path(__file__), EXPORT_DIR / Path(__file__).name)
    execution_receipt = {
        "status": "COMPLETED", "run_id": RUN_ID,
        "execution_started_at_utc": RUN_STARTED_UTC.isoformat(),
        "execution_completed_at_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "forecast_as_of_utc": FORWARD_ORIGIN.isoformat(),
        "forward_targets": sorted(FORWARD["target_quarter"].unique().tolist()),
        "forward_rows": len(FORWARD), "source_api_calls": 0,
        "maintained_notebook_sha256": EXPECTED_NOTEBOOK_SHA,
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "main_run_receipt": "05D_run_receipt.json",
        "q3_lead_one_confirmation": "SEPARATE_SAVED_EVIDENCE_AND_NARROW_REPLAY_SCRIPT",
    }
    (EXPORT_DIR / "05D_v2_snapshot_execution_receipt.json").write_text(
        json.dumps(execution_receipt, indent=2), encoding="utf-8")
    (OUTPUT_BASE / "latest_completed_snapshot.txt").write_text(str(EXPORT_DIR), encoding="utf-8")
    print("Q4 V2 SNAPSHOT REPLAY COMPLETE", REPORT_PATH, flush=True)
