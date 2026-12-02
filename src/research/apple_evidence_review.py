"""Read-only Module 03E audit. No network, credentials, paid requests or forecasts.

This is a review layer, not an app-ownership verification engine.
Source search associations and observed app identities are stored separately.
"""
from __future__ import annotations

from contextlib import closing
from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path
import re
import sqlite3
import unicodedata

import pandas as pd

VERSION = "03E.REVIEW.1.0"
APPLE = "APPLE_APP_STORE"
REQUIRED = {"source", "entity_id", "seed", "observed_id", "title", "publisher",
            "observed_at_utc", "rating", "rating_count", "evidence_hash", "identity_status"}


def norm(value) -> str:
    if value is None or pd.isna(value):
        return ""
    text = str(value).replace("™", "").replace("®", "")
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text).casefold()).strip()


def object_hash(value) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def ro_connection(path: Path):
    if not path.is_file():
        raise FileNotFoundError(f"Required input is missing: {path.name}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.execute("PRAGMA query_only=ON")
    return conn


def read_inputs(root: Path, run_id: str | None = None) -> dict:
    """Pin one V7 run and its exact V6 parent. Never re-run any collector."""
    base = root / "data" / "market_intel"
    with closing(ro_connection(base / "cgm_crossplatform_evidence_v7.sqlite")) as conn:
        conn.execute("BEGIN")
        if run_id is None:
            run = pd.read_sql_query(
                "SELECT * FROM v7_runs ORDER BY created_at_utc DESC, run_id DESC LIMIT 1", conn)
        else:
            run = pd.read_sql_query("SELECT * FROM v7_runs WHERE run_id=?", conn, params=(run_id,))
        if len(run) != 1:
            raise ValueError("No unique V7 run found. Run the original 03E collection first, or correct RUN_ID.")
        rid = str(run.iloc[0]["run_id"])
        frames = {"run": run}
        for name, table in {"observations": "v7_observations", "targets": "v7_targets",
                            "provider_audit": "v7_provider_audit",
                            "sensitivity": "v7_benchmark_sensitivity"}.items():
            frames[name] = pd.read_sql_query(f"SELECT * FROM {table} WHERE run_id=?", conn, params=(rid,))
        conn.rollback()
    with closing(ro_connection(base / "cgm_demand_timeseries_v6.sqlite")) as conn:
        frames["company_summary"] = pd.read_sql_query(
            "SELECT * FROM v6_group_summary WHERE analysis_id=?", conn,
            params=(str(run.iloc[0]["v6_analysis_id"]),))
    # Content fingerprint covers the loaded tables, not an unsafe assumption about SQLite WAL files.
    frames["input_tables_sha256"] = object_hash({
        k: json.loads(v.to_json(orient="split", date_format="iso"))
        for k, v in frames.items() if isinstance(v, pd.DataFrame)})
    return frames


def raw_context(root: Path, observations: pd.DataFrame) -> dict:
    """Recover storefront and stable metadata only from hash-validated local responses."""
    needed = {(str(r.evidence_hash), str(r.observed_at_utc), str(r.seed), str(r.entity_id))
              for r in observations.itertuples()}
    found = {}
    folder = root / "data" / "raw" / "market_intel" / "module03e"
    for path in sorted(folder.rglob("APPLE_*.json")) if folder.exists() else []:
        record = json.loads(path.read_text(encoding="utf-8"))
        params = record.get("request_params") or {}
        key = (str(record.get("response_sha256")), str(record.get("retrieved_at_utc")),
               str(record.get("seed")), str(params.get("entity_id")))
        if key not in needed:
            continue
        if object_hash(record.get("response")) != record.get("response_sha256"):
            raise ValueError(f"Raw evidence hash mismatch: {path.name}. Original files were not changed.")
        apps = {str(x.get("trackId")): x for x in record["response"].get("results", [])
                if x.get("trackId") is not None}
        found[key] = {"storefront": norm(params.get("country")) or None, "apps": apps}
    return found


def candidate_products(title: str, targets: pd.DataFrame) -> list[str]:
    """Longest non-overlapping title phrases; candidates only, never ownership proof."""
    text = norm(title)
    phrases = sorted({(norm(r.query_seed), str(r.entity_id)) for r in targets.itertuples()},
                     key=lambda p: (-len(p[0]), p[0], p[1]))
    accepted, spans = [], []
    for phrase, eid in phrases:
        if not phrase:
            continue
        for match in re.finditer(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", text):
            if any(match.start() < b and match.end() > a for a, b in spans):
                continue
            spans.append(match.span())
            if eid not in accepted:
                accepted.append(eid)
    return accepted


def role_hint(title, has_product_phrase: bool) -> tuple[str, int]:
    """Heuristic triage. The integer is review order, not a demand/investment score."""
    text = norm(title)
    if re.search(r"\b(?:simulator|simulation|demo|training)\b", text):
        return "DEMO_OR_TRAINING_CANDIDATE", 3
    if re.search(r"\b(?:follow|follower|caregiver|linkup)\b", text):
        return "FOLLOWER_OR_CAREGIVER_CANDIDATE", 2
    if re.search(r"\b(?:clarity|reporting|reports|analytics)\b", text):
        return "REPORTING_OR_ANALYTICS_CANDIDATE", 2
    if has_product_phrase:
        return "PRODUCT_NAMED_APP_CANDIDATE", 0
    if re.search(r"\b(?:glucose|diabetes|diabetic|cgm|blood sugar|insulin)\b", text):
        return "HEALTH_APP_RELATIONSHIP_UNRESOLVED", 1
    if re.search(r"\b(?:racing|dirt bike|atv|casino|dating|wallpaper)\b", text):
        return "LIKELY_OUT_OF_SCOPE_REVIEW", 4
    return "UNCLASSIFIED_REVIEW_REQUIRED", 3


def review_apple(observations: pd.DataFrame, targets: pd.DataFrame, raw: dict | None = None) -> dict:
    missing = REQUIRED - set(observations.columns)
    if missing:
        raise ValueError(f"Missing source fields: {sorted(missing)}")
    if not {"entity_id", "query_seed"}.issubset(targets.columns):
        raise ValueError("Targets must contain entity_id and query_seed")
    a = observations.loc[observations.source.eq(APPLE)].copy().reset_index(drop=True)
    if a.empty:
        raise ValueError("This run contains no Apple observations. Select the populated V7 RUN_ID; no network was used.")
    if a.observed_id.isna().any() or a.observed_id.astype(str).str.strip().eq("").any():
        raise ValueError("An observed app ID is missing; deduplication would be unsafe")
    times = pd.to_datetime(a.observed_at_utc, utc=True, errors="coerce", format="ISO8601")
    if times.isna().any():
        raise ValueError("Invalid observation timestamps")
    a["observed_id"] = a.observed_id.astype(str)
    a["source_row"] = range(len(a))
    a["observed_time"] = times
    metadata = []
    for r in a.itertuples():
        key = (str(r.evidence_hash), str(r.observed_at_utc), str(r.seed), str(r.entity_id))
        rec = (raw or {}).get(key)
        if rec is not None and str(r.observed_id) not in rec["apps"]:
            raise ValueError("Observed app ID is absent from its referenced raw response")
        d = rec["apps"][str(r.observed_id)] if rec is not None else {}
        country = rec.get("storefront") if rec is not None else None
        metadata.append({"storefront": country or "UNKNOWN",
            # Unknown storefronts must not silently merge across separate responses.
            "storefront_key": country or "UNRESOLVED:" + str(r.evidence_hash),
            "raw_evidence_status": "HASH_VERIFIED" if rec is not None else "RAW_CACHE_NOT_FOUND",
            "bundle_id": d.get("bundleId"), "publisher_id": str(d["artistId"]) if d.get("artistId") is not None else None,
            "seller_name": d.get("sellerName"), "app_version": d.get("version"),
            "current_version_release_date": d.get("currentVersionReleaseDate")})
    a = pd.concat([a, pd.DataFrame(metadata)], axis=1)
    a["full_title_equals_discovery_seed"] = [norm(t) == norm(s) for t, s in zip(a.title, a.seed)]
    a["discovery_phrase_in_title"] = [bool(norm(s) and re.search(
        r"(?<!\w)" + re.escape(norm(s)) + r"(?!\w)", norm(t))) for t, s in zip(a.title, a.seed)]
    products = [candidate_products(t, targets) for t in a.title]
    a["candidate_product_ids"] = [" | ".join(ids) for ids in products]
    hints = [role_hint(t, bool(ids)) for t, ids in zip(a.title, products)]
    a["role_hint"] = [h[0] for h in hints]
    a["review_order"] = [h[1] for h in hints]
    a = a.rename(columns={"entity_id": "discovery_entity_id", "seed": "discovery_seed",
                           "identity_status": "source_identity_status"})
    a["review_identity_status"] = "NOT_VERIFIED_BY_THIS_REVIEW"
    key = ["source", "storefront_key", "observed_id"]
    # One display record per app/storefront; all sightings remain in the sightings table.
    catalog = a.sort_values(["observed_time", "source_row"]).drop_duplicates(key, keep="last").copy()
    counts = a.groupby(key, dropna=False).agg(
        sightings=("observed_id", "size"), discovery_seeds=("discovery_seed", "nunique"),
        first_observed=("observed_at_utc", "min"), last_observed=("observed_at_utc", "max")).reset_index()
    catalog = catalog.merge(counts, on=key, validate="one_to_one")
    catalog = catalog.drop(columns=["discovery_entity_id", "discovery_seed", "observed_time", "source_row",
                                     "full_title_equals_discovery_seed", "discovery_phrase_in_title", "keyword_match"], errors="ignore")
    catalog = catalog.sort_values(["review_order", "title", "observed_id"], na_position="last").reset_index(drop=True)
    linkkey = key + ["discovery_entity_id", "discovery_seed"]
    links = a.groupby(linkkey, dropna=False).agg(sightings=("observed_id", "size"),
        first_observed=("observed_at_utc", "min"), last_observed=("observed_at_utc", "max")).reset_index()
    per_seed = a.groupby(["discovery_entity_id", "discovery_seed"], dropna=False).agg(
        sightings=("observed_id", "size"), unique_app_ids=("observed_id", "nunique"),
        full_title_equal_hits=("full_title_equals_discovery_seed", "sum"),
        phrase_containment_hits=("discovery_phrase_in_title", "sum")).reset_index()
    summary = {"apple_sighting_rows": len(a), "unique_store_app_ids": a.observed_id.nunique(),
        "unique_app_storefront_records": len(catalog), "discovery_seed_count": a.discovery_seed.nunique(),
        "phrase_containment_hits": int(a.discovery_phrase_in_title.sum()),
        "full_title_equal_hits": int(a.full_title_equals_discovery_seed.sum()),
        "raw_verified_rows": int(a.raw_evidence_status.eq("HASH_VERIFIED").sum()),
        "unknown_storefront_rows": int(a.storefront.eq("UNKNOWN").sum()),
        "new_ownership_verifications_performed": 0}
    gates = pd.DataFrame([
        {"check": "App/storefront display keys are unique", "status": "PASS" if not catalog.duplicated(key).any() else "FAIL"},
        {"check": "All input Apple sightings retained", "status": "PASS" if len(a) == len(observations.loc[observations.source.eq(APPLE)]) else "FAIL"},
        {"check": "Discovery links account for all sightings", "status": "PASS" if int(links.sightings.sum()) == len(a) else "FAIL"},
        {"check": "Referenced raw response hashes rechecked", "status": "PASS" if summary["raw_verified_rows"] == len(a) else "REVIEW"},
        {"check": "Storefront known for all sightings", "status": "PASS" if summary["unknown_storefront_rows"] == 0 else "REVIEW"},
        {"check": "Official app ownership / product compatibility", "status": "REVIEW_REQUIRED"},
        {"check": "Download / adoption inference", "status": "NOT_SUPPORTED"},
    ])
    return {"sightings": a.drop(columns="observed_time"), "catalog": catalog,
            "discovery_links": links, "per_seed": per_seed, "summary": summary, "gates": gates}


def benchmark_audit(sensitivity: pd.DataFrame, summary: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows = []
    if sensitivity.empty or summary.empty:
        return pd.DataFrame(), pd.DataFrame()
    companies = summary.loc[summary.group_id.astype(str).str.startswith("COMPANY_")]
    for c in companies.itertuples():
        for b in sensitivity.itertuples():
            cv = pd.to_numeric(c.recent_3m_change_pct, errors="coerce")
            bv = pd.to_numeric(b.recent_3m_change_pct, errors="coerce")
            rows.append({"company": c.group_label, "removed_query": b.removed_query,
                         "company_change_pct": cv, "benchmark_change_pct": bv,
                         "relative_gap_pp": cv - bv})
    cases = pd.DataFrame(rows)
    if cases.empty:
        return cases, pd.DataFrame()
    rollup = cases.groupby("company").relative_gap_pp.agg(min_gap_pp="min", max_gap_pp="max", scenarios="count").reset_index()
    rollup["relative_direction_flips"] = (rollup.min_gap_pp < 0) & (rollup.max_gap_pp > 0)
    rollup["interpretation"] = rollup.relative_direction_flips.map({
        True: "BENCHMARK_DEPENDENT_DIRECTION_DO_NOT_CLAIM_OUTPERFORMANCE",
        False: "NO_SIGN_FLIP_IN_TESTED_SCENARIOS_NOT_PROOF_OF_VALIDITY"})
    return cases, rollup


def make_html(result: dict) -> str:
    def table(frame):
        return frame.to_html(index=False, escape=True, na_rep="NOT_OBSERVED", max_rows=None,
                             max_cols=None, border=0, float_format=lambda v: f"{v:,.3f}")
    parts = ["<!doctype html><html lang='en'><meta charset='utf-8'><title>03E Evidence Review</title>",
        "<style>body{font:15px system-ui;max-width:1500px;margin:40px auto;padding:0 22px;color:#172b40}"
        "h1,h2{color:#173957}table{border-collapse:collapse;width:100%;font-size:12px;margin:18px 0}"
        "td,th{border-bottom:1px solid #ddd;padding:8px;text-align:left;overflow-wrap:anywhere}"
        "th{background:#edf3f6}details{margin:20px 0}code{background:#eef2f4;padding:2px 5px}</style>",
        "<h1>Module 03E — Apple Evidence Review</h1>",
        "<p><strong>Research status: CAPTURED, NOT OWNERSHIP-VERIFIED.</strong> "
        "No network calls. No downloads, sales estimates or investment scores. "
        "Title-based roles and product matches are review candidates only.</p>",
        "<h2>1. Audit summary</h2>", table(pd.DataFrame(result["summary"].items(), columns=["metric", "value"])),
        "<h2>2. Quality and readiness</h2>", table(result["gates"]),
        "<h2>3. Benchmark sensitivity</h2><p>Relative gaps subtract the benchmark change from the company change. "
        "These are scenario diagnostics, not statistical confidence intervals.</p>", table(result["benchmark_rollup"]),
        table(result["benchmark_cases"]), "<h2>4. Seed coverage</h2>", table(result["per_seed"]),
        "<h2>5. Deduplicated app/storefront catalog — all rows</h2>"]
    columns = ["observed_id", "storefront", "title", "publisher", "publisher_id", "bundle_id",
               "rating", "rating_count", "role_hint", "candidate_product_ids", "discovery_seeds",
               "raw_evidence_status", "review_identity_status"]
    parts.append(table(result["catalog"][columns]))
    parts.append("<h2>6. Up to 100 candidates per discovery seed</h2><p>Ordered for review, not a popularity or demand ranking. "
                 "A search seed is not a confirmed product association. All rows remain in the review SQLite.</p>")
    for seed, group in result["sightings"].groupby("discovery_seed", sort=True, dropna=False):
        group = group.sort_values(["review_order", "title", "observed_at_utc"], na_position="last").drop_duplicates(["storefront_key", "observed_id"])
        cols = ["observed_id", "storefront", "title", "publisher", "role_hint", "candidate_product_ids",
                "full_title_equals_discovery_seed", "discovery_phrase_in_title", "review_identity_status"]
        parts += [f"<details><summary>{html.escape(str(seed))}: showing {min(100,len(group))} of {len(group)} app/storefront candidates</summary>",
                  table(group[cols].head(100)), "</details>"]
    parts.append("<h2>Limits</h2><p>This report audits only the pinned V7 batch. It does not measure new downloads, "
                 "patient retention, product sales, organic/paid causality, or forecast performance. "
                 "Use official product-to-store links and stable app/publisher IDs for the next verification step.</p></html>")
    return "\n".join(parts)


def run_review(root: Path, run_id: str | None = None) -> dict:
    root = Path(root).resolve()
    data = read_inputs(root, run_id)
    apple = data["observations"].loc[data["observations"].source.eq(APPLE)].copy()
    context = raw_context(root, apple)
    result = review_apple(data["observations"], data["targets"], context)
    result["benchmark_cases"], result["benchmark_rollup"] = benchmark_audit(data["sensitivity"], data["company_summary"])
    rollup = result["benchmark_rollup"]
    benchmark_status = ("NOT_EVALUATED" if rollup.empty or not rollup.scenarios.gt(0).all()
                        else "REVIEW" if rollup.relative_direction_flips.any()
                        else "NO_SIGN_FLIP_IN_TESTED_SCENARIOS")
    result["gates"] = pd.concat([result["gates"], pd.DataFrame([{
        "check": "Industry-relative direction stability (not forecast validation)",
        "status": benchmark_status}])], ignore_index=True)
    rid = str(data["run"].iloc[0]["run_id"])
    review_id = object_hash({"version": VERSION, "inputs": data["input_tables_sha256"],
                             "context": [{"key": list(k), **v} for k, v in sorted(context.items())]})[:20]
    folder = root / "reports" / "market_intel" / "module03e_review" / review_id
    folder.mkdir(parents=True, exist_ok=True)
    db = folder / "evidence_review.sqlite"
    with closing(sqlite3.connect(db)) as conn:
        for name in ["sightings", "catalog", "discovery_links", "per_seed", "gates", "benchmark_cases", "benchmark_rollup"]:
            frame = result[name]
            if len(frame.columns):
                frame.to_sql(name, conn, index=False, if_exists="replace")
        conn.commit()
    report = folder / "03E_Evidence_Review.html"
    report.write_text(make_html(result), encoding="utf-8")
    manifest = {"module": VERSION, "review_id": review_id, "source_v7_run_id": rid,
                "source_v6_analysis_id": str(data["run"].iloc[0]["v6_analysis_id"]),
                "source_tables_sha256": data["input_tables_sha256"],
                "created_at_utc": datetime.now(timezone.utc).isoformat(), "network_requests": 0,
                "data_status": "CAPTURED_REQUIRES_ENTITY_VERIFICATION", **result["summary"],
                "new_ownership_verifications_performed": 0,
                "files_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in [db, report]}}
    (folder / "review_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return {**result, "source_run_id": rid, "report": report, "folder": folder, "manifest": manifest}
