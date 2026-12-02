"""Offline V2 research workflow and reproducible local export."""
from __future__ import annotations

import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil

from dxcm_case.pipeline import find_repository_root, load_inputs
from .apple_public import plan_apple_refresh
from .evidence import read_evidence_inputs
from .operating_bridge import run_operating_bridge


DEFAULT_FORECAST_ORIGIN = "2026-11-25T23:59:59-05:00"
TEMPLATE_FILES = ("app_history.csv", "accessory_products.csv", "accessory_observations.csv")


def initialize_private_inputs(root, private_dir=None):
    """Create missing header-only templates without replacing user data."""
    root = Path(root)
    destination = Path(private_dir) if private_dir is not None else root / "data/private/v2"
    destination.mkdir(parents=True, exist_ok=True)
    records = []
    for filename in TEMPLATE_FILES:
        target = destination / filename
        if target.exists():
            status = "EXISTING_FILE_PRESERVED"
        else:
            shutil.copyfile(root / "data/templates/v2" / filename, target)
            status = "EMPTY_TEMPLATE_CREATED"
        records.append({"file": filename, "status": status})
    return records


def run_v2(root=None, private_dir=None, forecast_origin=DEFAULT_FORECAST_ORIGIN,
           max_review_pages=3, apple_companies=("DXCM",)):
    """Run the frozen financial bridge and inspect eligible imported evidence."""
    root = find_repository_root(root)
    definitions = root / "data/v2"
    provider_methods = json.loads((definitions / "provider_methods.json").read_text(encoding="utf-8"))
    snapshot = json.loads((definitions / "available_evidence.json").read_text(encoding="utf-8"))
    scenarios = json.loads((definitions / "operating_scenarios.json").read_text(encoding="utf-8"))
    inputs = load_inputs(root)
    private_dir = Path(private_dir) if private_dir is not None else root / "data/private/v2"
    evidence = read_evidence_inputs(private_dir, provider_methods["app_registry_seed"], forecast_origin)
    bridge = run_operating_bridge(inputs["contract"], inputs["financial"], scenarios)
    selected_companies = set(apple_companies)
    collection_registry = [row for row in provider_methods["app_registry_seed"]
                           if row["company"] in selected_companies]
    if not collection_registry:
        raise ValueError("No registered Apps match the selected Apple collection companies")
    return {
        "release": "DXCM_V2.01",
        "status": "OPERATING_BRIDGE_AND_INPUT_WORKFLOW_COMPLETE_JOINT_PREDICTION_PENDING",
        "research_as_of": inputs["contract"]["as_of"],
        "reference_price_date": inputs["contract"]["quote_date"],
        "reference_price_usd": inputs["contract"]["price"],
        "evidence_forecast_origin": forecast_origin,
        "forecast_origin_note": "The evidence filter does not redate the frozen financial valuation.",
        "adopted_financial_case": "V1_BASE",
        "scenario_parameters_source": "EXPLICIT_ANALYST_WHAT_IF_ASSUMPTIONS",
        "digital_coefficients_fitted": False,
        "models_trained": 0,
        "network_requests": 0,
        "offline_model_network_requests": 0,
        "paid_requests": 0,
        "bridge": bridge,
        "evidence": evidence,
        "starting_inventory": snapshot,
        "provider_methods": provider_methods,
        "apple_collection_registry": collection_registry,
        "apple_request_plan": plan_apple_refresh(collection_registry, max_review_pages=max_review_pages),
    }


def attach_apple_refresh(analysis, refresh_result):
    """Attach collection totals without exposing review text or altering the model."""
    result = dict(analysis)
    manifest = refresh_result.get("manifest", {})
    fields = ("status", "started_at", "finished_at", "network_requests", "cache_hits",
              "paid_requests", "paid_cost_usd", "max_planned_requests", "eligible_apps",
              "max_review_pages", "downloads_collected", "review_date_basis",
              "geography_basis", "request_status", "app_status", "errors")
    receipt = {field: manifest[field] for field in fields if field in manifest}
    receipt.update(
        status=refresh_result["status"],
        metadata_rows=len(refresh_result.get("metadata", [])),
        review_rows=len(refresh_result.get("reviews", [])),
        source_manifest_filename="apple_refresh_manifest.json",
        financial_effect="No automatic parameter change; current review text requires separate validation.",
        temporal_effect="Observation dates are retained; later collections do not become earlier forecast information.",
    )
    result["apple_refresh"] = receipt
    result["network_requests"] = int(receipt.get("network_requests", 0))
    result["paid_requests"] = int(receipt.get("paid_requests", 0))
    return result


def _cell(value, decimals=None):
    if value is None:
        return "—"
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, (float, int)) and decimals is not None:
        return f"{value:,.{decimals}f}"
    return str(value).replace("|", "/").replace("\n", " ")


def markdown_table(rows, columns):
    """Columns are (label, key, decimals) tuples."""
    if not rows:
        return "No observations available. Missing input is not measured zero activity.\n"
    output = ["| " + " | ".join(c[0] for c in columns) + " |",
              "| " + " | ".join("---:" if c[2] is not None else "---" for c in columns) + " |"]
    output += ["| " + " | ".join(_cell(row.get(key), decimals) for _, key, decimals in columns) + " |" for row in rows]
    return "\n".join(output) + "\n"


def render_v2_markdown(analysis):
    """Render research consequences before supporting data diagnostics."""
    bridge = analysis["bridge"]
    a = bridge["assumptions"]
    base = next(r for r in bridge["scenario_summary"] if r["scenario_id"] == "V1_RECONCILIATION")
    scenarios = markdown_table(bridge["scenario_summary"], [
        ("Conditional operating case", "label", None),
        ("Value/share, USD", "conditional_value_per_share_usd", 2),
        ("Change from V1, USD", "change_from_v1_base_usd", 2),
        ("FY2031 US revenue, USDm", "fy2031_us_revenue_usd_m", 1),
        ("2027–31 FCFF, USDm", "cumulative_2027_2031_fcff_usd_m", 1),
    ])
    quarter_rows = [r for r in bridge["quarterly_outlook"] if r["quarter"] in {"2027Q1", "2027Q2"}]
    quarters = markdown_table(quarter_rows, [
        ("Scenario", "scenario_id", None), ("Quarter", "quarter", None),
        ("US revenue, USDm", "us_revenue_usd_m", 1),
        ("International revenue, USDm", "international_revenue_usd_m", 1),
        ("Consolidated revenue, USDm", "global_revenue_usd_m", 1),
    ])
    requirements = markdown_table(bridge["price_requirements"], [
        ("Cost/continuation setting", "setting_id", None),
        ("Value condition", "target", None),
        ("Required value/share", "required_conditional_value_usd", 2),
        ("Gross-addition rate multiplier", "gross_addition_multiplier_required", 3),
        ("FY2031 US revenue, USDm", "fy2031_us_revenue_usd_m", 1),
        ("Solution status", "status", None),
    ])
    identification = markdown_table(bridge["parameter_identification"], [
        ("Monthly continuation assumption", "monthly_continuation_assumption", 3),
        ("12-month continuation implication", "twelve_month_survival_assumption", 3),
        ("FY2027 gross-addition index", "fy2027_gross_addition_index", 2),
        ("FY2027 US revenue, USDm", "fy2027_us_revenue_usd_m", 1),
        ("Conditional value/share", "conditional_value_per_share_usd", 2),
    ])
    inventory = analysis["starting_inventory"]["inventory_counts"]
    inventory_rows = [{"source": k.replace("_", " "), "records": v} for k, v in inventory.items()]
    inventory_table = markdown_table(inventory_rows, [("Starting evidence", "source", None), ("Records", "records", 0)])
    parameter_rows = []
    for s in bridge["scenario_specifications"]:
        parameter_rows.append({
            "case": s["id"],
            "additions": ", ".join(f"{x:.2f}" for x in s["gross_addition_multiplier"]),
            "continuation": ", ".join(f"{x:+.2f}" for x in s["continuation_delta_pp"]),
            "monetization": ", ".join(f"{x:.2f}" for x in s["net_revenue_per_paid_use_multiplier"]),
            "unit_cost": ", ".join(f"{x:.2f}" for x in s["acquisition_unit_cost_multiplier"]),
            "service": ", ".join(f"{100*x:.2f}%" for x in s["incremental_us_service_cost_ratio"]),
            "capex": ", ".join(f"{100*x:.2f}%" for x in s["incremental_us_capex_ratio"]),
        })
    parameter_table = markdown_table(parameter_rows, [
        ("Case", "case", None), ("Gross-addition rate multipliers", "additions", None),
        ("Monthly continuation change, pp", "continuation", None),
        ("Net revenue/use multipliers", "monetization", None),
        ("Acquisition cost multipliers", "unit_cost", None),
        ("US service ratios", "service", None), ("US incremental capex ratios", "capex", None),
    ])
    structural_rows = bridge.get("structural_sensitivity", [])
    structural = ""
    if structural_rows:
        structural = "\n### Structural-assumption sensitivity\n\n" + markdown_table(structural_rows, [
            ("Monthly continuation", "monthly_continuation_assumption", 3),
            ("Acquisition marketing share", "us_acquisition_sensitive_share_of_global_marketing", 2),
            ("Required gross-addition multiplier", "gross_addition_multiplier_required", 3),
            ("FY2031 US revenue, USDm", "fy2031_us_revenue_usd_m", 1),
            ("Status", "root_status", None),
        ])
    app_rows = analysis["evidence"].get("app_quarterly", [])
    accessory_rows = analysis["evidence"].get("accessory_matched_changes", [])
    sources = analysis["provider_methods"].get("sources", [])
    references = "\n".join(f"- [{r['title']}]({r['url']})" for r in sources)
    receipt = analysis.get("apple_refresh", {})
    refresh_note = (
        f"The optional Apple refresh status is **{receipt.get('status', 'NOT_EXECUTED')}**: "
        f"{receipt.get('network_requests', 0)} public requests, {receipt.get('cache_hits', 0)} cache hits, "
        f"{receipt.get('metadata_rows', 0)} current metadata rows, and {receipt.get('review_rows', 0)} visible review rows. "
        "These are a separate current observation set, not downloaded historical adoption data or an adopted model adjustment."
    )
    return f"""# DXCM V2.01: Joint Operating Evidence and Value Requirements

**Research date:** {analysis['research_as_of']}. **Frozen reference:** ${analysis['reference_price_usd']:.2f}, dated {analysis['reference_price_date']}. **Status:** first executable V2 increment; digital revenue prediction remains in progress.

## 1. Investment interpretation

The adopted V1 Base conditional value remains **${base['conditional_value_per_share_usd']:.2f} per share**, with a research entry-price screen of **${base['research_entry_price_usd']:.2f}** under the existing margin-of-safety policy. This delivery makes the operating requirements testable: it links additions, continuation, monetization, marketing, service, and reinvestment to the same US revenue and cash-flow path.

The alternative values below are **explicit what-if scenarios, not new data-estimated price targets**. The dataset does not yet identify the patient-acquisition or continuation parameters. No probabilities are assigned, and no automatic digital adjustment is adopted.

{scenarios}

The joint economic question is whether stronger use can generate sufficient cash after the spending needed to acquire, serve, and support that use. More acquisition can raise revenue while also increasing marketing. Continuation changes compound. Migration can increase App activity with no company-level paid-use increase. These mechanisms should be assessed together when new evidence is introduced.

## 2. Scenario assumptions and accounting

The baseline monthly continuation assumption is **{100*a['baseline_monthly_continuation']:.1f}%**. The assumed portion of global marketing sensitive to US acquisition is **{100*a['us_acquisition_sensitive_share_of_global_marketing']:.0f}%**. Neither is an observed Dexcom statistic. FY2026 average paid use is normalized to an index of 100; there is no claimed patient count or measured cost per acquired customer.

In each month, continuing paid use plus gross additions produces the closing use index. Average monthly use determines annual US revenue under the selected relative monetization factor. Additions are calibrated to reproduce V1 for the neutral scenario. The implied use decomposition is not a fitted digital model.

The following schedules run from FY2027 through FY2031. Continuation changes are **percentage points per month**; monetization and acquisition multipliers are relative levels, not annual growth rates.

{parameter_table}

US incremental service and capital costs use US revenue as their basis. International revenue follows V1 separately. Marketing, R&D, and other SG&A are deducted once; normalized FCFF retains the existing economic treatment of stock-based compensation and terminal reinvestment. The price-date, net-cash bridge, discount rate, and terminal conventions remain explicit.

## 3. Next-quarter operating outlook

2027Q1 is the next complete quarter relative to this research date; 2026Q4 remains the current incomplete quarter. These quarterly values allocate the annual operating scenarios using V1 regional seasonality and relative within-year use timing. They are not independent machine-learning predictions.

{quarters}

## 4. What would be required to support the reference price?

The table solves for a constant multiplier of the baseline **monthly gross-addition rate**, holding each listed cost environment and the remaining assumptions fixed. Realized additions also change as the underlying use state changes. A multiplier is not an App-download growth target, a patient-count forecast, or an estimate of market consensus.

The valuation-equality condition targets the reference price. The separate entry-discount condition requires a larger conditional value under the existing research policy. A solution is a conditional numerical requirement; it does not show that the requirement is achievable.

{requirements}
{structural}

## 5. Why additional evidence matters

Different continuation assumptions and corresponding additions can reproduce the same revenue and valuation. Revenue alone therefore does not tell us how many users were acquired or retained. The identification comparison changes the decomposition while preserving the baseline financial path.

{identification}

Main patient-App history can inform adoption after separating reinstallation and migration. A stable accessory basket can provide a different observation of ongoing use, subject to pack size, purchase-window, channel, and friction effects. Reviewed experience text can help distinguish unresolved service burden from a temporary installation issue. Together, these sources can constrain competing operating explanations; their conversion into financial coefficients still requires measured, dated evidence.

## 6. Starting evidence and imported data

{inventory_table}

The 69 existing App reviews comprise 50 Libre 3 US reviews and 19 Eversense 365 reviews, with **zero Dexcom-source reviews**. The App download-history and Amazon observation counts denote missing inputs. All 5,405 texts remain unreviewed rule proposals. A public App refresh is provided to address the Dexcom review gap, but it does not provide historical downloads or independently validate the text labels.

The YouTube catalog contains current cumulative counters observed in November 2026. Publication-quarter grouping does not recover quarterly views. Earlier exports mostly reused cached records, so an expanded catalog is not a complete historical refresh panel.

This run contains **{len(app_rows)} imported App quarterly panel rows** and **{len(accessory_rows)} matched accessory observation comparisons**. Eligibility, completeness, and issue details are exported separately. Panel rows are measurements or context, not automatically adopted predictors. Missing values are not filled as zeros.

{refresh_note}

## 7. Concrete next data work

1. Use the optional free Apple refresh to obtain available current Dexcom patient-App metadata and reviews, preserving observation/update times and reporting missing feeds.
2. Check one licensed App-history sample against the US App registry before purchasing a subscription. Request country, OS, provider definition, dates, and vintage. G7 and G7 15 Day share an App; Libre migration must be tracked across app identities.
3. Populate a verified US accessory ASIN registry and import a small Keepa history sample. Retain rolling purchase-badge lower bounds, product variations, pack sizes, and observation dates. Do not sum overlapping trailing-month snapshots or treat them as exact sales.
4. Review text labels independently and align eligible measurements to financial disclosure and forecast dates. Resume the financial-only versus augmented model comparison on that panel.
5. Record any accepted parameter change with its evidence, alternative explanation, and combined revenue/cost/cash-flow consequence. Refresh the investment report only after that revision is justified.

## 8. Reproducibility and limits

Neutral financial reconciliation compared {bridge['baseline_reconciliation']['annual_values_compared']} annual amounts; the largest absolute discrepancy was {bridge['baseline_reconciliation']['maximum_absolute_difference_usd_m']:.3g} USD million. The offline model uses zero network requests and trains no model. This run records {analysis['network_requests']} optional collection requests and {analysis['paid_requests']} paid requests. Local private exports and raw reviews are ignored by Git.

The existing Q2/Q3 tests remain previously viewed exploratory results. Current-vintage history is not automatically a historical point-in-time panel. Unobserved customer parameters, conditional DCF values, scenario probabilities, and a fully calibrated joint revenue model are distinct objects. V2.01 delivers the operating bridge and input workflow, not a claim that the full predictive study has been completed.

## Sources and definitions

The frozen V1 financial files retain their source ledger. The starting inventory retains original file hashes. Current provider and product definitions are documented below; their availability and licensing should be checked when acquiring data.

{references}
"""


def _write_csv(path, rows):
    if not rows:
        return False
    names = list(dict.fromkeys(k for row in rows for k in row))
    with Path(path).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=names)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v for k, v in row.items()})
    return True


def export_v2(root, analysis, output_dir=None):
    """Export a new local run. Existing output directories are never overwritten."""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = Path(output_dir) if output_dir is not None else Path(root) / "outputs" / f"{stamp}_v2_01"
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "V2_Operating_Evidence_Report.md").write_text(render_v2_markdown(analysis), encoding="utf-8")
    tables = {
        "Scenario_Summary": analysis["bridge"]["scenario_summary"],
        "Annual_Paths": analysis["bridge"]["annual_paths"],
        "Monthly_Paths": analysis["bridge"]["monthly_paths"],
        "Quarterly_Outlook": analysis["bridge"]["quarterly_outlook"],
        "Price_Requirements": analysis["bridge"]["price_requirements"],
        "Identification": analysis["bridge"]["parameter_identification"],
        "Structural_Sensitivity": analysis["bridge"].get("structural_sensitivity", []),
        "App_Quarterly": analysis["evidence"].get("app_quarterly", []),
        "Accessory_Matched_Changes": analysis["evidence"].get("accessory_matched_changes", []),
        "Input_Issues": analysis["evidence"].get("issues", []),
        "Input_Coverage": analysis["evidence"].get("coverage", []),
        "Apple_Request_Plan": analysis["apple_request_plan"],
    }
    omitted_empty_tables = []
    for name, rows in tables.items():
        if not _write_csv(destination / f"V2_{name}.csv", rows):
            omitted_empty_tables.append(name)
    payload = {k: v for k, v in analysis.items() if k not in {"provider_methods", "starting_inventory", "apple_request_plan"}}
    (destination / "V2_Results.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    files = [{"name": p.name, "bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(destination.iterdir()) if p.is_file()]
    manifest = {
        "release": analysis["release"], "status": analysis["status"],
        "research_as_of": analysis["research_as_of"],
        "reference_price_date": analysis["reference_price_date"],
        "adopted_financial_case": analysis["adopted_financial_case"],
        "models_trained": 0, "network_requests_by_offline_workflow": 0,
        "network_requests_by_optional_collection": analysis["network_requests"],
        "paid_requests": analysis["paid_requests"],
        "apple_refresh_status": analysis.get("apple_refresh", {}).get("status", "NOT_EXECUTED"),
        "omitted_empty_tables": omitted_empty_tables, "files": files,
    }
    (destination / "V2_Run_Manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return destination
