"""M05: verified M04 handoff, publication-aware financial examples and tasks.

This module is deliberately self-contained for embedding in a notebook. It never
downloads data, calls an API, changes source qualification, or imputes a missing
quarter. Current digital snapshots remain a separately described input freeze.
"""
from pathlib import Path
import hashlib
import json
import math
import re

import numpy as np
import pandas as pd


M05_DATA_VERSION = "m05_asof_financial_v1"
M05_FEATURE_NAMES = ["us_log_yoy", "international_log_yoy"]
M05_ORIGIN_POLICY = "Quarter second month, day 24 at 12:00 America/New_York"


class M05DataError(ValueError):
    """An input or timing problem which would invalidate the requested task."""


def _m05_bool(value):
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    return str(value).strip().lower() in {"true", "1", "yes"}


def _m05_stamp(value, *, disclosure=False):
    """Date-only disclosures are usable next New York midnight, with DST.

    Exact timestamps retain their stated time. Naive exact timestamps are
    rejected for disclosures because guessing a timezone can leak information.
    """
    if value is None or (not isinstance(value, (str, pd.Timestamp)) and pd.isna(value)):
        return pd.NaT
    raw = str(value).strip()
    if raw in {"", "nan", "NaT", "None", "<NA>"}:
        return pd.NaT
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        stamp = pd.Timestamp(raw).tz_localize("America/New_York")
        if disclosure:
            stamp = stamp + pd.DateOffset(days=1)
        return stamp.tz_convert("UTC")
    stamp = pd.Timestamp(raw)
    if stamp.tzinfo is None:
        if disclosure:
            raise M05DataError("A financial disclosure timestamp has no timezone: " + raw)
        raise M05DataError("FORECAST_ORIGIN requires an explicit timezone or date: " + raw)
    return stamp.tz_convert("UTC")


def _m05_iso(stamp):
    return "" if pd.isna(stamp) else pd.Timestamp(stamp).isoformat()


def _m05_period(value):
    raw = str(value).strip()
    if not re.fullmatch(r"\d{4}Q[1-4]", raw):
        raise M05DataError("Expected a calendar quarter such as 2026Q3, received " + raw)
    return pd.Period(raw, freq="Q-DEC")


def _m05_origin_quarter(origin):
    return pd.Period(origin.tz_convert("America/New_York").tz_localize(None), freq="Q-DEC")


def _m05_policy_origin(quarter):
    month = (quarter.quarter - 1) * 3 + 2
    return pd.Timestamp(year=quarter.year, month=month, day=24, hour=12,
                        tz="America/New_York").tz_convert("UTC")


def _m05_sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def m05_load_bundle(bundle_dir):
    """Verify every manifest-listed file, then load only modeling handoff tables.

    All 26 files in the actual 04 export are verified, including text files, but
    comment/review bodies are not parsed or sent anywhere. The manifest itself
    has no self-hash; its digest is recorded for reproducibility.
    """
    directory = Path(bundle_dir).expanduser().resolve()
    manifest_path = directory / "M04_Run_Manifest.json"
    if not manifest_path.is_file():
        raise M05DataError("Select the extracted 04 output folder containing M04_Run_Manifest.json: " + str(directory))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    if manifest.get("schema_version") != "M04_JOINT_INPUT_V3":
        raise M05DataError("This notebook expects the M04_JOINT_INPUT_V3 handoff schema.")
    entries = manifest.get("files")
    if not isinstance(entries, list) or not entries:
        raise M05DataError("The 04 manifest does not contain its exported-file hash list.")
    checks, seen = [], set()
    for entry in entries:
        name = str(entry.get("name", ""))
        if not name or Path(name).name != name or "/" in name or "\\" in name or name in seen:
            raise M05DataError("Unsafe or duplicate filename in 04 manifest.")
        seen.add(name)
        path = directory / name
        if path.is_symlink() or not path.is_file() or path.resolve().parent != directory:
            raise M05DataError("Missing or linked 04 export file: " + name)
        expected_size = int(entry.get("bytes", -1))
        expected_sha = str(entry.get("sha256", "")).lower()
        actual_size, actual_sha = path.stat().st_size, _m05_sha(path)
        passed = actual_size == expected_size and actual_sha == expected_sha
        checks.append({"file": name, "bytes": actual_size, "expected_bytes": expected_size,
                       "sha256": actual_sha, "expected_sha256": expected_sha, "verified": passed})
        if not passed:
            raise M05DataError("04 export integrity check failed: " + name)
    required = {"M04_Source_Feature_Panel.csv", "M04_Target_Labels.csv",
                "M04_Current_Input_Inventory.csv", "M04_Financial_Metric_Coverage.csv"}
    if not required.issubset(seen):
        raise M05DataError("The 04 export is missing required modeling tables: " + str(sorted(required - seen)))
    mapping = {"source_panel": "M04_Source_Feature_Panel.csv", "targets": "M04_Target_Labels.csv",
               "current_inventory": "M04_Current_Input_Inventory.csv",
               "financial_coverage": "M04_Financial_Metric_Coverage.csv"}
    result = {"manifest": manifest, "verification": pd.DataFrame(checks), "files": entries,
              "bundle_dir": str(directory), "manifest_sha256": _m05_sha(manifest_path)}
    declared = {entry["name"]: entry for entry in entries}
    for key, name in mapping.items():
        table = pd.read_csv(directory / name, encoding="utf-8-sig", low_memory=False)
        if declared[name].get("rows") is not None and len(table) != int(declared[name]["rows"]):
            raise M05DataError("04 table row count differs from manifest: " + name)
        result[key] = table
    return result


def _m05_prepare_financial(bundle):
    source = bundle["source_panel"]
    required = {"feature_family", "feature_name", "observation_period", "value", "company_id", "unit", "geography",
                "source_available_at", "eligible_for_model", "source_use_status"}
    if not required.issubset(source.columns):
        raise M05DataError("04 source panel is missing financial timing/qualification columns.")
    history = source.loc[source.feature_family.eq("financial") &
                         source.company_id.eq("DEXCOM") & source.unit.eq("USD_M")].copy()
    if history.empty:
        raise M05DataError("No financial history is present in the 04 export.")
    history["quarter"] = history.observation_period.map(_m05_period)
    history["quarter_ordinal"] = history.quarter.map(lambda q: q.ordinal)
    history["available_at_utc"] = history.source_available_at.map(lambda v: _m05_stamp(v, disclosure=True))
    history["numeric_value"] = pd.to_numeric(history.value, errors="coerce")
    history["qualified"] = history.eligible_for_model.map(_m05_bool)
    history["usable_financial_record"] = (
        history.qualified & history.source_use_status.eq("PUBLIC_FINANCIAL_FACT") &
        history.available_at_utc.notna() & np.isfinite(history.numeric_value)
    )
    for name in ["us_revenue_usd_m", "international_revenue_usd_m"]:
        selected = history.loc[history.feature_name.eq(name) & history.usable_financial_record]
        if selected.empty or (selected.numeric_value <= 0).any():
            raise M05DataError("A strictly positive, disclosed revenue history is required for " + name)
        expected_geography = "US" if name == "us_revenue_usd_m" else "INTERNATIONAL"
        if not selected.geography.eq(expected_geography).all():
            raise M05DataError("Revenue geography does not match its metric definition: " + name)
    # Conflicting values at an indistinguishable vintage must not be selected
    # according to arbitrary CSV row order. Later dated revisions are permitted.
    usable = history.loc[history.usable_financial_record]
    counts = usable.groupby(["feature_name", "quarter_ordinal", "available_at_utc"])["numeric_value"].nunique()
    if (counts > 1).any():
        raise M05DataError("Conflicting financial values share the same metric, quarter and disclosure time.")
    return history.sort_values(["feature_name", "quarter_ordinal", "available_at_utc"], kind="stable").reset_index(drop=True)


def _m05_asof_financial(history, origin):
    chosen = history.loc[history.usable_financial_record & (history.available_at_utc <= origin)].copy()
    chosen = chosen.sort_values(["feature_name", "quarter_ordinal", "available_at_utc"], kind="stable")
    return chosen.drop_duplicates(["feature_name", "quarter_ordinal"], keep="last")


def _m05_metric_lookup(asof, metric):
    return {int(row["quarter_ordinal"]): row for row in asof.loc[asof.feature_name.eq(metric)].to_dict("records")}


def _m05_make_example(history, origin, horizon):
    """Construct predictors using this example's own origin, never outer vintage."""
    known = _m05_asof_financial(history, origin)
    us = _m05_metric_lookup(known, "us_revenue_usd_m")
    intl = _m05_metric_lookup(known, "international_revenue_usd_m")
    if not us:
        return None, "NO_DISCLOSED_US_REVENUE"
    latest = max(us)
    if not all(q in table for table in [us, intl] for q in [latest, latest - 4]):
        return None, "FOUR_QUARTER_YOY_WARMUP_OR_UNMATCHED_REVENUE"
    target = _m05_origin_quarter(origin) + int(horizon)
    prior_year_q = target.ordinal - 4
    if prior_year_q not in us:
        return None, "TARGET_YEAR_AGO_REVENUE_NOT_DISCLOSED_AT_ORIGIN"
    used = [us[latest], us[latest - 4], intl[latest], intl[latest - 4], us[prior_year_q]]
    growths, anchor_quarters = [], []
    for q in sorted(us, reverse=True):
        if q - 4 in us:
            growths.append(math.log(us[q]["numeric_value"] / us[q - 4]["numeric_value"]))
            anchor_quarters.append(str(us[q]["quarter"]))
            used.extend([us[q], us[q - 4]])
            if len(growths) == 4:
                break
    if not growths:
        return None, "ANCHOR_YOY_HISTORY_UNAVAILABLE"
    x = [math.log(us[latest]["numeric_value"] / us[latest - 4]["numeric_value"]),
         math.log(intl[latest]["numeric_value"] / intl[latest - 4]["numeric_value"])]
    anchor = float(np.median(growths))
    prior = float(us[prior_year_q]["numeric_value"])
    available = max(row["available_at_utc"] for row in used)
    if available > origin:
        raise M05DataError("Internal error: a predictor uses a later disclosure.")
    sources = [{"metric": row["feature_name"], "quarter": str(row["quarter"]),
                "value": float(row["numeric_value"]),
                "available_at": _m05_iso(row["available_at_utc"])} for row in used]
    result = {
        "forecast_origin": _m05_iso(origin), "origin_quarter": str(_m05_origin_quarter(origin)),
        "horizon": int(horizon), "target_quarter": str(target), "target_ordinal": int(target.ordinal),
        "last_known_quarter": str(us[latest]["quarter"]), "last_known_ordinal": int(latest),
        "gap_steps": int(target.ordinal - latest), "us_log_yoy": x[0], "international_log_yoy": x[1],
        "anchor_log_yoy": anchor, "anchor_observations": len(growths),
        "anchor_quarters": "|".join(anchor_quarters), "target_prev_year_revenue": prior,
        "target_prev_year_quarter": str(us[prior_year_q]["quarter"]),
        "revenue_scale": float(prior * math.exp(anchor)),
        "latest_input_disclosed_at": _m05_iso(available), "inputs_available_at_own_origin": True,
        "input_sources_json": json.dumps(sources, ensure_ascii=False, separators=(",", ":")),
    }
    return result, ""


def _m05_label_at(history, target_ordinal, origin):
    data = _m05_asof_financial(history, origin)
    label = data.loc[data.feature_name.eq("us_revenue_usd_m") & data.quarter_ordinal.eq(target_ordinal)]
    return None if label.empty else label.iloc[-1].to_dict()


def _m05_build_one_task(history, example, all_examples, scoring_origin, evaluation_track):
    origin = _m05_stamp(example["forecast_origin"])
    horizon = example["horizon"]
    train_rows = []
    for past in all_examples:
        if past["horizon"] != horizon or _m05_stamp(past["forecast_origin"]) >= origin:
            continue
        label = _m05_label_at(history, past["target_ordinal"], origin)
        if label is None:
            continue
        row = dict(past)
        row.update({"training_outer_origin": _m05_iso(origin),
                    "label_disclosed_at": _m05_iso(label["available_at_utc"]),
                    "target_us_revenue": float(label["numeric_value"]),
                    "y_residual": math.log(float(label["numeric_value"]) / past["target_prev_year_revenue"]) - past["anchor_log_yoy"],
                    "label_available_at_training_origin": True})
        train_rows.append(row)
    train_rows.sort(key=lambda r: (r["target_ordinal"], r["forecast_origin"]))
    # A fixed quarterly origin policy produces exactly one example per target
    # and horizon. Reject accidental sample inflation by repeated origins.
    targets = [row["target_ordinal"] for row in train_rows]
    if len(targets) != len(set(targets)):
        raise M05DataError("Repeated target quarters would duplicate supervised training samples.")
    if len(targets) > 1 and not np.all(np.diff(targets) == 1):
        raise M05DataError("Training target quarters are not contiguous; no missing-quarter imputation is allowed.")
    score = _m05_label_at(history, example["target_ordinal"], scoring_origin)
    actual = float(score["numeric_value"]) if score is not None else float("nan")
    xtrain = np.array([[r[name] for name in M05_FEATURE_NAMES] for r in train_rows], dtype=float).reshape(-1, 2)
    ytrain = np.array([r["y_residual"] for r in train_rows], dtype=float)
    stamp = hashlib.sha256((example["forecast_origin"] + "|" + example["target_quarter"]).encode()).hexdigest()[:12]
    result = dict(example)
    result.update({
        "task_id": "m05_" + stamp, "evaluation_track": evaluation_track,
        "feature_names": list(M05_FEATURE_NAMES), "X_train": xtrain, "y_train": ytrain,
        "x_pred": np.array([example[name] for name in M05_FEATURE_NAMES], dtype=float),
        "n_train": len(train_rows), "forecast_steps": int(example["target_ordinal"] - max(targets)) if targets else None,
        "train_target_quarters": [r["target_quarter"] for r in train_rows],
        "train_target_ordinals": np.array(targets, dtype=int),
        "train_origins": [r["forecast_origin"] for r in train_rows],
        "train_disclosed_at": [r["label_disclosed_at"] for r in train_rows],
        "train_revenue_scales": np.array([r["revenue_scale"] for r in train_rows], dtype=float),
        "train_actual_us_revenue": np.array([r["target_us_revenue"] for r in train_rows], dtype=float),
        "train_ledger": pd.DataFrame(train_rows), "actual_us_revenue": actual,
        "actual_y_residual": math.log(actual / example["revenue_scale"]) if np.isfinite(actual) else float("nan"),
        "score_label_disclosed_at": _m05_iso(score["available_at_utc"]) if score is not None else "",
        "training_labels_available_at_outer_origin": all(_m05_stamp(r["label_disclosed_at"]) <= origin for r in train_rows),
        "previously_seen_target": example["target_quarter"] in {"2026Q2", "2026Q3"},
    })
    if len(ytrain) and (not np.isfinite(xtrain).all() or not np.isfinite(ytrain).all()):
        raise M05DataError("A training example contains non-finite values; no zero imputation is allowed.")
    return result


def _m05_source_status(bundle):
    source = bundle["source_panel"]
    inventory = bundle["current_inventory"].copy()
    rows = []
    for family, frame in source.groupby("feature_family", sort=True):
        available = pd.to_datetime(frame.source_available_at, format="mixed", errors="coerce", utc=True)
        current = inventory.loc[inventory.feature_family.eq(family)]
        inv = current.iloc[0].to_dict() if len(current) else {}
        rows.append({
            "source_family": family, "source_observations": len(frame),
            "feature_definitions": int(frame.feature_id.nunique()),
            "finite_at_04_origin": int(inv.get("nonmissing_value", 0)),
            "qualified_at_04_origin": int(inv.get("qualified_for_model", 0)),
            "observation_periods": int(frame.observation_period.nunique()),
            "first_source_available_at": _m05_iso(available.min()),
            "last_source_available_at": _m05_iso(available.max()),
            "source_use_status": "|".join(sorted(frame.source_use_status.fillna("UNKNOWN").astype(str).unique())),
            "semantic_status": "|".join(sorted(frame.semantic_status.fillna("UNKNOWN").astype(str).unique())),
            "m05_role": "US_AND_INTERNATIONAL_YOY_PLUS_US_ANCHOR_ONLY" if family == "financial" else "CURRENT_INPUT_FREEZE_EXCLUDED_FROM_REVENUE_FIT",
            "m05_reason": ("US + international = global; sparse costs/channel histories not estimated as revenue effects."
                           if family == "financial" else
                           "Preserve source qualification. Retrospective search vintage/current snapshots do not supply historical as-of multichannel training examples."),
        })
    return pd.DataFrame(rows)


def m05_build_tasks(bundle, cfg=None):
    """Create publication-aware, fixed-origin financial forecast tasks.

    Task response is residual log YoY: log(target_US / known_year_ago_US)
    minus the median of up to four most recently disclosed US log YoY values.
    `revenue_scale * exp(predicted_residual)` converts each task back to USD M.
    All transformations involving learned model parameters remain the engines'
    responsibility and must be fitted inside each task's training data.
    """
    cfg = dict(cfg or {})
    recorded = _m05_stamp(bundle["manifest"]["config"]["FORECAST_ORIGIN"])
    raw_override = cfg.get("FORECAST_ORIGIN")
    origin = recorded if raw_override is None or str(raw_override).strip() == "" else _m05_stamp(raw_override)
    if origin < recorded:
        raise M05DataError("A current-origin override cannot predate the 04 freeze. Use the reconstructed historical tasks for earlier origins.")
    if _m05_origin_quarter(origin) != _m05_origin_quarter(recorded):
        raise M05DataError("A different current calendar quarter needs a new 04 input freeze. Replay this bundle at its recorded origin instead.")
    horizons = [int(h) for h in cfg.get("HORIZONS", [1, 2])]
    if not horizons or len(horizons) != len(set(horizons)) or any(h not in {1, 2} for h in horizons):
        raise M05DataError("HORIZONS must contain unique values from [1, 2], measured from the origin calendar quarter.")
    min_train = int(cfg.get("MIN_TRAIN_PAIRS", 10))
    if min_train < 4:
        raise M05DataError("MIN_TRAIN_PAIRS cannot be below four.")
    history = _m05_prepare_financial(bundle)
    known_now = _m05_asof_financial(history, origin)
    us_now = _m05_metric_lookup(known_now, "us_revenue_usd_m")
    quarter_ids = sorted(us_now)
    if len(quarter_ids) < 5 or not np.all(np.diff(quarter_ids) == 1):
        raise M05DataError("US revenue labels require at least five contiguous quarters. Missing quarters remain missing.")
    latest = max(quarter_ids)
    if _m05_origin_quarter(origin).ordinal - latest != 1:
        raise M05DataError("Financial history is stale for the fixed second-month origin policy: refresh 04 or replay its appropriate original origin.")
    # Verify accounting identity when both independent revenue components and
    # their total exist; do not add the total as a third independent predictor.
    pivot = known_now.pivot(index="quarter_ordinal", columns="feature_name", values="numeric_value")
    required_identity = {"us_revenue_usd_m", "international_revenue_usd_m", "global_revenue_usd_m"}
    if required_identity.issubset(pivot.columns):
        identity = pivot[list(required_identity)].dropna()
        residual = identity.global_revenue_usd_m - identity.us_revenue_usd_m - identity.international_revenue_usd_m
        if (residual.abs() > 0.11).any():
            raise M05DataError("US + international revenue does not reconcile to global revenue within reporting precision.")
    examples, exclusions = [], []
    first_origin_q = pd.Period(ordinal=min(quarter_ids) + 1, freq="Q-DEC")
    last_origin_q = _m05_origin_quarter(origin)
    for q in pd.period_range(first_origin_q, last_origin_q, freq="Q-DEC"):
        past_origin = _m05_policy_origin(q)
        if past_origin >= origin:
            continue
        for horizon in horizons:
            example, reason = _m05_make_example(history, past_origin, horizon)
            if example is not None:
                examples.append(example)
            else:
                exclusions.append({"forecast_origin": _m05_iso(past_origin), "horizon": horizon, "reason": reason})
    current_tasks, backtest_tasks, current_examples = [], [], []
    for horizon in horizons:
        example, reason = _m05_make_example(history, origin, horizon)
        if example is None:
            raise M05DataError("Current forecast inputs unavailable: " + reason)
        current_examples.append(example)
        task = _m05_build_one_task(history, example, examples, origin, "CURRENT_FROZEN_FORECAST_UNSCORED")
        if task["n_train"] < min_train:
            raise M05DataError("Current horizon " + str(horizon) + " has only " + str(task["n_train"]) + " disclosed training pairs; minimum is " + str(min_train) + ".")
        current_tasks.append(task)
    for example in examples:
        if _m05_label_at(history, example["target_ordinal"], origin) is None:
            continue
        task = _m05_build_one_task(history, example, examples, origin, "RETROSPECTIVE_FIXED_ORIGIN_RECONSTRUCTION")
        if task["n_train"] >= min_train:
            backtest_tasks.append(task)
    ledger = []
    for example in examples + current_examples:
        row = dict(example)
        label = _m05_label_at(history, example["target_ordinal"], origin)
        row.update({"label_known_at_run_origin": label is not None,
                    "label_disclosed_at_asof_run": _m05_iso(label["available_at_utc"]) if label else "",
                    "actual_us_revenue_asof_run": float(label["numeric_value"]) if label else float("nan"),
                    "example_role": "CURRENT_FORECAST" if example["forecast_origin"] == _m05_iso(origin) else "HISTORICAL_RECONSTRUCTION"})
        ledger.append(row)
    horizon_rows = [{"forecast_origin": t["forecast_origin"], "origin_quarter": t["origin_quarter"],
                     "horizon_from_origin_quarter": t["horizon"], "target_quarter": t["target_quarter"],
                     "last_known_quarter": t["last_known_quarter"], "steps_from_last_known_label": t["gap_steps"],
                     "steps_from_last_training_target": t["forecast_steps"], "training_pairs": t["n_train"],
                     "historical_evaluations": sum(x["horizon"] == t["horizon"] for x in backtest_tasks),
                     "current_actual_known": bool(np.isfinite(t["actual_us_revenue"]))} for t in current_tasks]
    issues = [
        {"severity": "SCOPE", "code": "FINANCIAL_CONDITIONED_PROTOTYPE", "detail": "Estimated inputs are disclosed US/international revenue dynamics. This is not yet an empirically estimated digital multichannel revenue function."},
        {"severity": "SCOPE", "code": "DIGITAL_SOURCE_STATUS_PRESERVED", "detail": "Search semantics/use remain pending; November current snapshots do not create historical as-of training observations. No source is promoted to approved by05."},
        {"severity": "COVERAGE", "code": "SPARSE_MARKETING", "detail": "Seven quarterly marketing observations yield only five/four complete direct examples for current horizon1/2. No estimated marketing ROI or free response curve is reported."},
        {"severity": "EVALUATION", "code": "RETROSPECTIVE_ALREADY_SEEN", "detail": "All historical comparisons are retrospective reconstruction. 2026Q2/Q3 were already inspected and cannot become new blind tests."},
        {"severity": "EVALUATION", "code": "OVERLAPPING_SMALL_SAMPLE", "detail": "Forecast targets overlap across horizons and model errors are not independent. Small-sample scores do not establish calibrated high confidence."},
    ]
    if origin > recorded:
        issues.append({"severity": "FRESHNESS", "code": "LATER_ORIGIN_SAME_FROZEN_INPUTS",
                       "detail": "Explicit origin is later than04 by " + str(round((origin-recorded).total_seconds()/86400, 4)) + " days. No new data was acquired; source vintage remains the same."})
    export_history = history.copy()
    export_history["quarter"] = export_history.quarter.astype(str)
    export_history["available_at_utc"] = export_history.available_at_utc.map(_m05_iso)
    return {
        "data_version": M05_DATA_VERSION, "forecast_origin": _m05_iso(origin),
        "recorded_04_origin": _m05_iso(recorded), "origin_policy": M05_ORIGIN_POLICY,
        "feature_names": list(M05_FEATURE_NAMES), "current_tasks": current_tasks,
        "backtest_tasks": backtest_tasks, "example_ledger": pd.DataFrame(ledger),
        "example_exclusions": pd.DataFrame(exclusions), "source_status": _m05_source_status(bundle),
        "financial_history": export_history, "horizon_audit": pd.DataFrame(horizon_rows),
        "issues": pd.DataFrame(issues), "minimum_training_pairs": min_train,
        "independent_revenue_quarters": len(quarter_ids),
        "included_financial_metrics": ["us_revenue_usd_m", "international_revenue_usd_m"],
        "raw_financial_model_features": 2, "digital_model_features": 0,
    }
