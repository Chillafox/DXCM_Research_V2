"""Offline synthetic smoke test of the public DXCM Jupyter pipeline.

The fixture is generated in a temporary directory and is NOT an export or real SEC data.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import sys
import tempfile
from pathlib import Path


RUNTIME_PACKAGES = "/usr/lib/python3/dist-packages"
if RUNTIME_PACKAGES not in sys.path:
    sys.path.append(RUNTIME_PACKAGES)

PROJECT = Path(__file__).resolve().parents[1]
NOTEBOOK = PROJECT / "notebooks" / "01_dxcm_financial_data_preparation.ipynb"
CELLS = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]

ANNUAL_INCOME = {
    2021: [2500, 936.6, 1563.4, 400, 810.5, 265.8, 216.9],
    2022: [2900, 1051.1, 1848.9, 450, 1007.7, 391.2, 341.2],
    2023: [3622.3, 1333.4, 2288.9, 505.8, 1185.4, 597.7, 541.5],
    2024: [4033, 1594.8, 2438.2, 552.4, 1285.8, 600, 576.2],
    2025: [4662, 1860.1, 2801.9, 599.1, 1291, 911.8, 836.3],
}
ANNUAL_BALANCE = {
    2021: (4933.3, 2891.2, 2042.1), 2022: (5391.7, 3259.9, 2131.8),
    2023: (6264.5, 4195.9, 2068.6), 2024: (6484.5, 4381.9, 2102.6),
    2025: (6339.9, 3593.9, 2746),
}
ANNUAL_CF = {
    2021: (442.5, 389.2, 102), 2022: (669.5, 364.8, 155.9),
    2023: (748.5, 236.6, 186), 2024: (989.5, 358.8, 217.7),
    2025: (1440.7, 363.5, 251.8),
}
QUARTER_INCOME = {
    "Q1": [1191.9, 441.6, 750.3, 145.3, 349.7, 255.3, 199.5],
    "Q2": [1308.4, 478.4, 830, 153, 358.7, 318.3, 249.1],
    "Q3": [1344.5, 480.1, 864.4, 161.6, 375.6, 327.2, 275.1],
}
QUARTER_BALANCE = {
    "Q1": (6633.3, 3676.4, 2956.9),
    "Q2": (6455.3, 3833.9, 2621.4),
    "Q3": (6238.8, 3703.4, 2535.4),
}
YTD_CF = {"Q1": (525.6, 76.6, 67.1), "Q2": (794.8, 161.3, 135.3), "Q3": (1120.4, 214.2, 209.8)}
NINE_MONTH = {
    2025: [3402.4, 1393.2, 2009.2, 450.9, 969.5, 588.8, 569, 1146.7, 261.6, 186.6],
    2026: [3844.8, 1400.1, 2444.7, 459.9, 1084, 900.8, 723.7, 1120.4, 214.2, 209.8],
}
QUARTER_2025_INCOME = {
    "Q1": [1063.6, 450.0, 613.6, 144.0, 315.0, 154.6, 150.0],
    "Q2": [1157.0, 465.0, 692.0, 148.0, 325.0, 219.0, 190.0],
    "Q3": [1181.8, 478.2, 703.6, 158.9, 329.5, 215.2, 229.0],
}
YTD_2025_CF = {"Q1": (340, 90, 58), "Q2": (730, 170, 120),
               "Q3": (1146.7, 261.6, 186.6)}
INCOME_TAGS = [
    "RevenueFromContractWithCustomerExcludingAssessedTax", "CostOfRevenue", "GrossProfit",
    "ResearchAndDevelopmentExpense", "SellingGeneralAndAdministrativeExpense",
    "OperatingIncomeLoss", "NetIncomeLoss",
]
BALANCE_TAGS = {
    "Assets": 0, "Liabilities": 1, "StockholdersEquity": 2,
    "CashAndCashEquivalentsAtCarryingValue": None,
    "AccountsReceivableNetCurrent": None, "InventoryNet": None,
    "AssetsCurrent": None, "LiabilitiesCurrent": None,
}
CF_TAGS = [
    "NetCashProvidedByUsedInOperatingActivities", "PaymentsToAcquirePropertyPlantAndEquipment",
    "DepreciationDepletionAndAmortization",
]
NONCURRENT_NOTES = {
    "2021": 1981.8, "2022": 1197.7, "2023": 2434.2,
    "2024": 1237.0, "2025": 1240.9,
    "2026Q1": 1241.8, "2026Q2": 1242.8, "2026Q3": 1243.7,
}


def build_fixture():
    data = {"cik": 1093557, "entityName": "DEXCOM, INC.", "facts": {"us-gaap": {}}}

    def add(tag, amount, start, end, form, *, unit="USD", scale=1_000_000,
            filed_override=None):
        entry = data["facts"]["us-gaap"].setdefault(tag, {"units": {}})
        entry["units"].setdefault(unit, [])
        item = {
            "val": amount * scale, "end": end, "form": form,
            "filed": filed_override or ("2026-02-12" if form == "10-K" else "2026-11-01"),
            "accn": "0001093557-26-000027" if form == "10-K" else "0001093557-26-000195",
        }
        if start is not None:
            item["start"] = start
        entry["units"][unit].append(item)

    def add_balance(end, form, total):
        for tag, idx in BALANCE_TAGS.items():
            if idx is None:
                value = 200.0
            else:
                value = total[idx]
            add(tag, value, None, end, form)

    for year in range(2021, 2026):
        start, end = f"{year}-01-01", f"{year}-12-31"
        for tag, amount in zip(INCOME_TAGS, ANNUAL_INCOME[year]):
            add(tag, amount, start, end, "10-K")
        for tag, amount in zip(CF_TAGS, ANNUAL_CF[year]):
            add(tag, amount, start, end, "10-K")
        add_balance(end, "10-K", ANNUAL_BALANCE[year])
        add("EarningsPerShareDiluted", 0.25 + (year - 2021) * 0.15,
            start, end, "10-K", unit="USD/shares", scale=1)
        add("EarningsPerShareBasic", 0.28 + (year - 2021) * 0.15,
            start, end, "10-K", unit="USD/shares", scale=1)
        add("WeightedAverageNumberOfDilutedSharesOutstanding", 400 + (year - 2021),
            start, end, "10-K", unit="shares")
        add("WeightedAverageNumberOfSharesOutstandingBasic", 398 + (year - 2021),
            start, end, "10-K", unit="shares")
        add("ShareBasedCompensation", 130 + (year - 2021) * 20,
            start, end, "10-K")
        add("LongTermDebtNoncurrent", NONCURRENT_NOTES[str(year)], None, end, "10-K")
        add("LongTermDebtCurrent", 100, None, end, "10-K")

    for q, start, end in (
        ("Q1", "2025-01-01", "2025-03-31"),
        ("Q2", "2025-04-01", "2025-06-30"),
        ("Q3", "2025-07-01", "2025-09-30"),
    ):
        for tag, amount in zip(INCOME_TAGS, QUARTER_2025_INCOME[q]):
            add(tag, amount, start, end, "10-Q")
        for tag, amount in zip(CF_TAGS, YTD_2025_CF[q]):
            add(tag, amount, "2025-01-01", end, "10-Q")
        add_balance(end, "10-Q", (6000, 4000, 2000))

    periods = {
        "Q1": ("2026-01-01", "2026-03-31"),
        "Q2": ("2026-04-01", "2026-06-30"),
        "Q3": ("2026-07-01", "2026-09-30"),
    }
    for q, (start, end) in periods.items():
        for tag, amount in zip(INCOME_TAGS, QUARTER_INCOME[q]):
            add(tag, amount, start, end, "10-Q")
        for tag, amount in zip(CF_TAGS, YTD_CF[q]):
            add(tag, amount, "2026-01-01", end, "10-Q")
        add_balance(end, "10-Q", QUARTER_BALANCE[q])
        add("EarningsPerShareDiluted", 0.50, start, end, "10-Q",
            unit="USD/shares", scale=1)
        add("WeightedAverageNumberOfDilutedSharesOutstanding", 410,
            start, end, "10-Q", unit="shares")
        add("ShareBasedCompensation", {"Q1": 60, "Q2": 125, "Q3": 195}[q],
            "2026-01-01", end, "10-Q")
        add("LongTermDebtNoncurrent", NONCURRENT_NOTES[f"2026{q}"], None, end, "10-Q")
        add("LongTermDebtCurrent", 100, None, end, "10-Q")

    for year, amounts in NINE_MONTH.items():
        for tag, amount in zip(INCOME_TAGS + CF_TAGS, amounts):
            if year == 2026 and tag in CF_TAGS:
                continue  # Reuse 2026 Q3 YTD values.
            if year == 2025 and tag in CF_TAGS:
                continue  # Reuse 2025 Q3 YTD values.
            add(tag, amount, f"{year}-01-01", f"{year}-09-30", "10-Q")

    # A future filing in the locally saved JSON must not enter this research cutoff.
    add("EarningsPerShareDiluted", 999.0, "2025-01-01", "2025-12-31", "10-K",
        unit="USD/shares", scale=1, filed_override="2027-01-01")
    return data


def execute_notebook(root):
    old_cwd = Path.cwd()
    try:
        os.chdir(root / "notebooks")
        scope = {"__name__": "__main__"}
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            for i, cell in enumerate(CELLS):
                if cell["cell_type"] != "code":
                    continue
                source = "".join(cell["source"])
                try:
                    exec(compile(source, f"Notebook cell {i}", "exec"), scope)
                except Exception as exc:
                    raise RuntimeError(f"Notebook cell {i} failed: {exc}") from exc
        return scope
    finally:
        os.chdir(old_cwd)


def main():
    for i, cell in enumerate(CELLS):
        if cell["cell_type"] == "code":
            compile("".join(cell["source"]), f"Notebook cell {i}", "exec")
    text = NOTEBOOK.read_text(encoding="utf-8")
    assert "zkp5024" not in text.lower(), "Original personal email leaked"
    assert "C:\\\\Users" not in text, "Absolute private Windows path leaked"
    # Literal currency $ must not be interpreted as cross-paragraph LaTeX.
    for i, cell in enumerate(CELLS):
        if cell["cell_type"] != "markdown":
            continue
        chunks = re.split(r"(```[\s\S]*?```|`[^`\n]*`|\$\$[\s\S]*?\$\$)",
                          "".join(cell["source"]))
        for chunk in chunks[::2]:
            assert not re.search(r"(?<!\\)\$(?=\d)", chunk), (
                f"Markdown cell {i} contains an unescaped currency dollar sign"
            )
    assert "&#36;4,662.0M" in text, "Markdown currency sanitization not applied"

    with tempfile.TemporaryDirectory(prefix="dxcm_pipeline_qa_") as td:
        root = Path(td)
        (root / "notebooks").mkdir()
        cache = root / "data" / "raw" / "sec"
        cache.mkdir(parents=True)
        (cache / "DXCM_companyfacts_2026-11-10.json").write_text(
            json.dumps(build_fixture()), encoding="utf-8"
        )
        scope = execute_notebook(root)
        report = scope["validation_report"]
        assert report["Status"].eq("PASS").all(), "Unexpected failed validation"
        assert len(report) >= 60
        assert abs(scope["ttm_idx"].loc["Free Cash Flow", "TTM_Sep2026"] - 1098.3) < 0.001
        manifest = json.loads((root / "data" / "processed" / "DXCM_Run_Manifest.json").read_text())
        assert manifest["validation_checks"] == len(report)
        assert manifest["validation_failed"] == 0
        supplemental = scope["supplemental_financials"]
        def supplemental_value(metric, period):
            return supplemental.set_index(["Metric", "Period"]).loc[(metric, period), "Value"]
        assert abs(supplemental_value("Diluted EPS", "2025") - 0.85) < 1e-9
        assert abs(supplemental_value("Diluted Weighted Shares", "2025") - 404.0) < 1e-9
        assert abs(supplemental_value("Share-Based Compensation", "2026Q2") - 65.0) < 1e-9
        assert abs(supplemental_value("Noncurrent Debt", "2025") - 1240.9) < 1e-9
        assert abs(supplemental_value("Noncurrent Debt", "2025Q3") - 1239.9) < 1e-9
        assert abs(supplemental_value("Noncurrent Debt", "2026Q3") - 1243.7) < 1e-9
        assert abs(supplemental_value("Short-Term Marketable Securities", "2025") - 1081.0) < 1e-9
        assert abs(supplemental_value("Short-Term Marketable Securities", "2026Q3") - 856.5) < 1e-9
        assert supplemental.set_index(["Metric", "Period"]).loc[
            ("Short-Term Marketable Securities", "2026Q3"), "Source_Type"
        ] == "Manual / issuer balance sheet"
        assert len(scope["issuer_balance_checks"]) == 22
        assert not scope["issuer_balance_checks"]["Result"].eq("MISMATCH").any()
        assert (scope["manual_source_audit"]["Metric"] == "Short-Term Marketable Securities").any()
        assert (root / "data" / "processed" / "DXCM_Issuer_Balance_Reference_Checks.csv").exists()

        history = scope["historical_quarterly"].set_index(["Metric", "Period"])
        assert abs(history.loc[("Revenue", "2025Q4"), "Value_USD_M"] - 1259.6) < 1e-9
        assert abs(history.loc[("Operating Cash Flow", "2026Q2"), "Value_USD_M"] - 269.2) < 1e-9
        assert history.loc[("Revenue", "2021Q4"), "Status"] == "NOT_AVAILABLE", (
            "Missing 9M must NOT be treated as zero when deriving Q4"
        )
        assert len(scope["historical_quarterly"]) >= 400
        vintages = scope["fact_vintages"]
        assert vintages["Filed"].le("2026-11-10").all()
        assert 999.0 not in vintages["Value_Raw"].values
        assert manifest["supplemental_available"] > 0

        # Assert that bad financial data never reaches the export step.
        bad = build_fixture()
        bad["facts"]["us-gaap"]["Assets"]["units"]["USD"][-1]["val"] += 10_000_000
        (cache / "DXCM_companyfacts_2026-11-10.json").write_text(json.dumps(bad))
        (root / "data" / "processed" / "DXCM_Annual_Income_2021_2025.csv").unlink()
        try:
            execute_notebook(root)
        except RuntimeError as exc:
            assert "validation failed" in str(exc).lower()
        else:
            raise AssertionError("Corrupted balance-sheet test did not fail")
        assert not (root / "data" / "processed" / "DXCM_Annual_Income_2021_2025.csv").exists()

    print(f"Offline end-to-end smoke test PASSED ({len(report)} validation checks).")
    print("Corrupted source correctly blocked fresh exports. Public file scan passed.")


if __name__ == "__main__":
    main()
