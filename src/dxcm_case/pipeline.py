"""Portable offline workflow shared by the notebook and command-line entry point.

All calculations use the frozen V1 financial inputs. This module does not collect
data, update market prices, fit models, or make network requests.
"""
from __future__ import annotations

from copy import deepcopy
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from .analysis_extensions import extra_analysis
from .model_core import all_results, meaningful_checks


INPUT_FILES = {
    "contract": "model_contract.json",
    "financial": "financial_inputs.json",
    "digital": "digital_evidence_snapshot.json",
    "sources": "source_snapshot.json",
}


def find_repository_root(start: str | Path | None = None) -> Path:
    """Find this release from the repository root or the notebooks directory."""
    current = Path.cwd() if start is None else Path(start).expanduser()
    current = current.resolve()
    for candidate in (current, *current.parents):
        if (candidate / "data/inputs/model_contract.json").is_file() and (
            candidate / "src/dxcm_case/model_core.py"
        ).is_file():
            return candidate
    raise FileNotFoundError(
        "Cannot find the release root. Keep the complete folder together and "
        "launch from its root or notebooks directory."
    )


def load_inputs(root: str | Path) -> dict:
    """Read the included data snapshots, without changing their research dates."""
    input_dir = Path(root) / "data" / "inputs"
    return {
        label: json.loads((input_dir / filename).read_text(encoding="utf-8"))
        for label, filename in INPUT_FILES.items()
    }


def apply_overrides(frozen_contract: dict, config: dict | None = None,
                    case_overrides: dict | None = None) -> dict:
    """Apply explicit scenario edits to a copy, preserving the frozen inputs."""
    contract = deepcopy(frozen_contract)
    allowed = {
        "price", "wacc", "terminal_growth", "terminal_roic", "tax_rate",
        "margin_of_safety", "interim_capital_actions_adjustment_m",
    }
    for key, value in (config or {}).items():
        if key not in allowed:
            raise ValueError(f"Unsupported configuration override: {key}")
        contract[key] = value
    for case_name, overrides in (case_overrides or {}).items():
        if case_name not in contract["cases"]:
            raise ValueError(f"Unknown case: {case_name}")
        for key, value in overrides.items():
            if key not in contract["cases"][case_name]:
                raise ValueError(f"Unknown operating driver: {case_name}.{key}")
            contract["cases"][case_name][key] = deepcopy(value)
    return contract


def research_decision(contract: dict, results: dict) -> str:
    """Apply the disclosed margin-of-safety research policy, not a trade rule."""
    boundary = results["cases"]["Base"]["valuation"]["fair_value"] * (
        1 - contract["margin_of_safety"]
    )
    if contract["price"] <= boundary:
        return "Research price condition met; key operating assumptions must still hold."
    return "WATCH: the reference price does not meet the research entry condition."


def result_tables(contract: dict, financial: dict, results: dict, extra: dict) -> dict:
    """Build the same substantive tables as the original V1 notebook."""
    forecasts = [row for case in results["cases"].values() for row in case["forecast"]]
    assumptions = []
    for case_name, specification in contract["cases"].items():
        for index, year in enumerate(contract["years"]):
            assumptions.append({
                "case": case_name, "year": year,
                **{key: values[index] for key, values in specification.items()
                   if isinstance(values, list)},
            })
    summaries = []
    for name, case in results["cases"].items():
        value = case["valuation"]
        last = case["forecast"][-1]
        summaries.append({
            "case": name, "value_per_share": value["fair_value"],
            "value_gap_pct": 100 * value["upside_downside"],
            "2026_31_revenue_CAGR_pct": 100 * value["revenue_cagr_2026_2031"],
            "2031_revenue_USDm": last["revenue"],
            "2031_GAAP_EBIT_margin_pct": 100 * last["ebit_margin"],
            "2031_FCFF_USDm": last["fcff"],
        })
    duration = [
        {key: value for key, value in row.items() if key != "extension_rows"}
        for row in extra["growth_duration_sensitivity"]
    ]
    return {
        "Operating_Forecasts": forecasts,
        "Quarterly_Outlook": extra["quarterly_outlook"],
        "Valuation_Scenarios": summaries,
        "Reverse_DCF": results["reverse"],
        "WACC_G_Sensitivity": results["wacc_g_sensitivity"],
        "Growth_Duration_Sensitivity": duration,
        "Operating_Stresses": results["operating_stresses"],
        "Prior_05B_Comparison": extra["prior_05b_comparison"],
        "Cash_Normalization": extra["normalized_cash_bridge"]["bridge"],
        "Source_Ledger": financial["records"],
        "Operating_Assumptions": assumptions,
    }


def run_analysis(inputs: dict, config: dict | None = None,
                 case_overrides: dict | None = None) -> dict:
    """Compute operating scenarios, valuation, and accounting checks offline."""
    contract = apply_overrides(inputs["contract"], config, case_overrides)
    results = all_results(contract, inputs["financial"])
    extra = extra_analysis(contract, inputs["financial"], results, inputs["digital"])
    checks = meaningful_checks(contract, inputs["financial"], results)
    return {
        "contract": contract, "results": results, "extra": extra, "checks": checks,
        "decision": research_decision(contract, results),
        "tables": result_tables(contract, inputs["financial"], results, extra),
    }


def render_analysis_report(inputs: dict, analysis: dict) -> str:
    """Render an English report from the same objects used for all tables."""
    from .report_renderer import render_report
    return render_report(
        analysis["contract"], inputs["financial"], analysis["results"],
        analysis["extra"], inputs["digital"], inputs["sources"],
    )


def render_analysis_markdown(inputs: dict, analysis: dict) -> str:
    """Render the same research narrative as GitHub-readable Markdown."""
    from .report_renderer import render_markdown
    return render_markdown(
        analysis["contract"], inputs["financial"], analysis["results"],
        analysis["extra"], inputs["digital"], inputs["sources"],
    )


def _write_json(path: Path, value: object) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def _write_csv(path: Path, rows: list[dict]) -> None:
    columns = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                key: json.dumps(value, ensure_ascii=False, sort_keys=True)
                if isinstance(value, (dict, list)) else value
                for key, value in row.items()
            })


def export_analysis(root: str | Path, inputs: dict, analysis: dict,
                    report_html: str | None = None,
                    output_dir: str | Path | None = None) -> Path:
    """Write a new reproducible run; raw or licensed collection files are absent."""
    contract = analysis["contract"]
    contract_digest = hashlib.sha256(
        json.dumps(contract, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()[:8]
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    run_id = f"{timestamp}_m06_07_en_{contract_digest}"
    destination = Path(output_dir) if output_dir is not None else Path(root) / "outputs" / run_id
    destination.mkdir(parents=True, exist_ok=False)
    if report_html is not None:
        (destination / "M06_07_Investment_Report.html").write_text(report_html, encoding="utf-8")
        (destination / "M06_07_Investment_Report.md").write_text(
            render_analysis_markdown(inputs, analysis), encoding="utf-8"
        )
    for name, rows in analysis["tables"].items():
        _write_csv(destination / f"M06_07_{name}.csv", rows)
    objects = {
        "Model_Contract": contract,
        "Results": {"central": analysis["results"], "extensions": analysis["extra"]},
        "Frozen_Financial_Inputs": inputs["financial"],
        "Digital_Status": inputs["digital"],
        "Public_Sources": inputs["sources"],
    }
    for name, value in objects.items():
        _write_json(destination / f"M06_07_{name}.json", value)
    files = [
        {"name": path.name, "bytes": path.stat().st_size,
         "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        for path in sorted(destination.iterdir()) if path.is_file()
    ]
    _write_json(destination / "M06_07_Run_Manifest.json", {
        "run_id": run_id,
        "research_as_of": contract["as_of"],
        "price_date": contract["quote_date"],
        "research_state": "INVESTMENT_CASE_SCENARIOS_COMPLETE",
        "digital_model_state": inputs["digital"]["adoption"],
        "model_type": "ANALYST_OPERATING_SCENARIOS_AND_DCF_NOT_CALIBRATED_ML",
        "decision": analysis["decision"],
        "paid_requests": 0, "network_requests": 0, "models_fitted": 0,
        "checks": analysis["checks"], "files": files,
    })
    return destination
