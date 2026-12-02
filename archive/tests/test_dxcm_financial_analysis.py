"""End-to-end offline regression test for the DexCom financial-analysis notebook.

Uses generated synthetic financial facts rather than a downloaded issuer filing.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import tempfile
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")

from test_dxcm_pipeline import build_fixture, execute_notebook  # noqa: E402


PROJECT = Path(__file__).resolve().parents[1]
NOTEBOOK = PROJECT / "notebooks" / "02_dxcm_financial_analysis.ipynb"
CELLS = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]


def execute_analysis(root):
    previous = Path.cwd()
    try:
        os.chdir(root / "notebooks")
        scope = {"__name__": "__main__"}
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            for i, cell in enumerate(CELLS):
                if cell["cell_type"] != "code":
                    continue
                try:
                    exec(compile("".join(cell["source"]), f"Analysis notebook cell {i}", "exec"), scope)
                except Exception as exc:
                    raise RuntimeError(f"Analysis notebook cell {i}: {exc}") from exc
        return scope
    finally:
        os.chdir(previous)


def main():
    text = NOTEBOOK.read_text(encoding="utf-8")
    assert "C:\\\\Users" not in text
    assert "zkp5024" not in text.lower()
    for i, cell in enumerate(CELLS):
        if cell["cell_type"] == "code":
            compile("".join(cell["source"]), f"Analysis notebook cell {i}", "exec")

    with tempfile.TemporaryDirectory(prefix="dxcm_analysis_qa_") as tmp:
        root = Path(tmp)
        (root / "notebooks").mkdir()
        raw = root / "data" / "raw" / "sec"
        raw.mkdir(parents=True)
        fixture = build_fixture()
        # Provide the missing FY2024 9M revenue comparative needed to derive
        # 2024Q4 and construct a matching September 2025 rolling revenue year.
        fixture["facts"]["us-gaap"]["RevenueFromContractWithCustomerExcludingAssessedTax"][
            "units"
        ]["USD"].append({
            "val": 2919.5 * 1_000_000, "start": "2024-01-01", "end": "2024-09-30",
            "form": "10-Q", "filed": "2025-10-30", "accn": "0001093557-25-000280",
        })
        # Verify that absent current debt stays missing (the actual 2026 case).
        debt = fixture["facts"]["us-gaap"]["LongTermDebtCurrent"]["units"]["USD"]
        fixture["facts"]["us-gaap"]["LongTermDebtCurrent"]["units"]["USD"] = [
            x for x in debt if x["end"] not in
            ("2026-03-31", "2026-06-30", "2026-09-30")
        ]
        snapshot = raw / "DXCM_companyfacts_2026-11-10.json"
        snapshot.write_text(json.dumps(fixture), encoding="utf-8")
        original_scope = execute_notebook(root)
        assert original_scope["validation_report"]["Status"].eq("PASS").all()
        scope = execute_analysis(root)
        assert len(scope["analysis_qa"]) >= 18
        assert scope["analysis_qa"]["Status"].eq("PASS").all()
        assert abs(scope["annual"].loc["2025", "FCF Margin %"] -
                   (1077.2 / 4662) * 100) < 1e-8
        assert abs(scope["bridge_total"] - 312.0) < 1e-9
        assert abs(scope["latest_ttm"] - 5104.4) < 1e-9
        assert abs(scope["prev_ttm"] - 4515.9) < 1e-9
        assert pd.isna(scope["liquidity"].loc[
            "2026Q3", "Selected Debt Total (if complete)"
        ]), "Missing debt should remain NaN, not an invented 0"
        assert (root / "data" / "processed" / "DXCM_Financial_Analysis_Manifest.json").exists()
        assert (root / "data" / "processed" / "figures" /
                "DXCM_Fundamental_Dashboard.png").exists()

        # Changed input JSON after Module 01 should stop Module 02.
        with snapshot.open("a", encoding="utf-8") as file:
            file.write(" ")
        try:
            execute_analysis(root)
        except RuntimeError as err:
            assert "SEC JSON has changed" in str(err)
        else:
            raise AssertionError("Module 02 accepted a changed source snapshot")

        # A CSV changed after the upstream validation should be rejected.
        snapshot.write_text(json.dumps(fixture), encoding="utf-8")
        gate = root / "data" / "processed" / "DXCM_Validation_Details.csv"
        gate_original = gate.read_bytes()
        with gate.open("a", encoding="utf-8") as file:
            file.write(" ")
        try:
            execute_analysis(root)
        except RuntimeError as err:
            assert "changed since Module 01" in str(err)
        else:
            raise AssertionError("Module 02 accepted an altered processed CSV")

        # The prior accounting QA status is an additional condition even if
        # the reported CSV checksum matches the modified QA document.
        gate.write_bytes(gate_original)
        df = pd.read_csv(gate)
        df.loc[0, "Status"] = "FAIL"
        df.to_csv(gate, index=False)
        manifest_path = root / "data" / "processed" / "DXCM_Run_Manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["export_sha256"][gate.name] = hashlib.sha256(gate.read_bytes()).hexdigest()
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        try:
            execute_analysis(root)
        except RuntimeError as err:
            assert "Module 01 detailed checks contain failures" in str(err)
        else:
            raise AssertionError("Module 02 ignored a failed upstream quality gate")

    print("Module 02 end-to-end offline test PASSED: analytical ratios, 9M bridge, "
          "TTM alignment, missing debt, SHA-256 and fail-closed controls.")


if __name__ == "__main__":
    main()
