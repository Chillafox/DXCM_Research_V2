"""Generate an OFFLINE SYNTHETIC research fixture for Excel layout QA.

These files are *not* live SEC disclosures. Never use them as an investment
research dataset; rerun Modules 01 and 02 locally for real issuer extracts.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
from pathlib import Path

from test_dxcm_pipeline import build_fixture, execute_notebook
from test_dxcm_financial_analysis import execute_analysis


def main() -> None:
    repository = Path(__file__).resolve().parents[1]
    destination = repository / "examples" / "synthetic_fixture"
    (destination / "notebooks").mkdir(parents=True, exist_ok=True)
    raw = destination / "data" / "raw" / "sec"
    raw.mkdir(parents=True, exist_ok=True)
    fixture = build_fixture()
    fixture["facts"]["us-gaap"]["RevenueFromContractWithCustomerExcludingAssessedTax"]["units"]["USD"].append({
        "val": 2919.5 * 1_000_000,
        "start": "2024-01-01", "end": "2024-09-30",
        "form": "10-Q", "filed": "2025-10-30", "accn": "0001093557-25-000280",
    })
    debt_units = fixture["facts"]["us-gaap"]["LongTermDebtCurrent"]["units"]["USD"]
    fixture["facts"]["us-gaap"]["LongTermDebtCurrent"]["units"]["USD"] = [
        item for item in debt_units
        if item["end"] not in ("2026-03-31", "2026-06-30", "2026-09-30")
    ]
    (raw / "DXCM_companyfacts_2026-11-10.json").write_text(json.dumps(fixture), encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        original = execute_notebook(destination)
        analysis = execute_analysis(destination)
    assert original["validation_report"]["Status"].eq("PASS").all()
    assert analysis["analysis_qa"]["Status"].eq("PASS").all()
    (destination / "SYNTHETIC_FIXTURE_DO_NOT_USE_FOR_INVESTING.txt").write_text(
        "OFFLINE SYNTHETIC TEST DATA; NOT ACTUAL SEC FILINGS. "
        "Use your own Module 01 and 02 outputs for investment research.\n",
        encoding="utf-8",
    )
    print(f"Created offline synthetic sample in {destination}")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
