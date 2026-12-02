"""English investment report generated from frozen model inputs and results.

Both public renderers are pure functions with standard-library dependencies only.
They perform no network calls and do not read or write files. Markdown and HTML
share the same content model so their numerical tables remain consistent.
"""

import html
import math
import re


def _number(value, digits=1):
    return "Not available" if value is None else f"{float(value):,.{digits}f}"


def _percent(value, digits=1):
    return "Not available" if value is None else f"{100 * float(value):.{digits}f}%"


def _signed(value, digits=1):
    return f"{float(value):+,.{digits}f}"


def _content(contract, financial, results, extra, digital, sources):
    """Build language-only presentation objects without changing model values."""
    c, f = contract, financial
    base = results["cases"]["Base"]
    valuation, forecast = base["valuation"], base["forecast"]
    first, last = forecast[0], forecast[-1]
    price = float(c["price"])
    value = float(valuation["fair_value"])
    entry = value * (1 - c["margin_of_safety"])
    market = sources.get("market_reference", {})
    observed_price = market.get("price_usd")
    observed_date = market.get("asof_date", c["quote_date"])
    override = observed_price is None or not math.isclose(price, float(observed_price), abs_tol=1e-8) or c["quote_date"] != observed_date
    stance = "REVIEW" if price <= entry else "WATCH"
    if price <= entry:
        decision = "The reference price meets this model's stated margin-of-safety screen. Review operating evidence, valuation assumptions, and capital actions before forming an investment decision. This screen is not an automatic trade instruction."
    elif price < value:
        decision = "The reference price is below the Base conditional value but does not meet the selected margin-of-safety screen. The research case requires either a greater price discount or stronger evidence for growth, profitability, and cash conversion."
    else:
        decision = "The reference price does not meet the Base valuation entry screen. Supporting this price requires a more favorable combination of growth, growth duration, profitability, or capital cost. This conditional result does not establish a short thesis."
    n, p = _number, _percent
    sections = []

    def section(title):
        blocks = []
        sections.append((title, blocks))
        return blocks

    def paragraph(blocks, text):
        blocks.append(("paragraph", text))

    def callout(blocks, title, text):
        blocks.append(("callout", (title, text)))

    def table(blocks, headers, rows):
        blocks.append(("table", (headers, rows)))

    blocks = section("1. Investment conclusion")
    callout(blocks, f"{stance}: growth quality and price requirements", decision)
    paragraph(blocks, "**Research question:** Does the evidence support Dexcom's ability to keep adding users, retain them, and generate enough cash after acquisition, service, and reinvestment costs to support its share price?")
    paragraph(blocks, "This report connects operating assumptions to economic cash generation and per-share value. It preserves the distinction between reported financial facts, management targets, analyst scenarios, and experimental digital evidence. V1 is a completed operating-scenario and valuation baseline; the multi-platform revenue-prediction study is not complete.")
    price_label = "Scenario reference price (not a newly observed quote)" if override else f"Frozen closing reference price ({observed_date})"
    table(blocks, ["Measure", "Value"], [
        [price_label, f"${n(price, 2)}"],
        ["Base conditional fair value", f"${n(value, 2)}"],
        ["Base value relative to reference price", f"{_signed(100 * (value / price - 1))}%"],
        ["Base FY2026E-FY2031 revenue CAGR", p(valuation["revenue_cagr_2026_2031"], 2)],
        ["Base FY2031 GAAP operating margin", p(last["ebit_margin"])],
        ["Terminal value / Base enterprise value", p(valuation["terminal_share_of_ev"])],
    ])
    paragraph(blocks, f"The observed source quote is {observed_date}, ${n(observed_price, 2)}. " + (f"The current model instead uses the explicitly selected scenario price of ${n(price, 2)}. " if override else "") + "Re-running this repository does not refresh the market quote. The valuation is not a calibrated stock-price forecast, an expected one-year return, or a statistically estimated probability of investment success. [4]")
    table(blocks, ["Operating case", "Value / share", "Gap vs. reference price", "FY26E-FY31 revenue CAGR", "FY31 GAAP EBIT margin"], [
        [name, f"${n(case['valuation']['fair_value'], 2)}", f"{_signed(100 * (case['valuation']['fair_value'] / price - 1))}%", p(case["valuation"]["revenue_cagr_2026_2031"], 2), p(case["forecast"][-1]["ebit_margin"])]
        for name, case in results["cases"].items()
    ])
    paragraph(blocks, f"All operating cases use WACC {p(c['wacc'])}, perpetual growth {p(c['terminal_growth'])}, terminal reinvestment return {p(c['terminal_roic'])}, and a normalized tax rate of {p(c['tax_rate'])}. They have no assigned occurrence probabilities. The Bull case is an optimistic operating path within this shared valuation framework, not a universal upper bound on value.")

    blocks = section("2. Operating thesis and evidence")
    table(blocks, ["Joint operating condition", "Evidence to assess", "Financial consequence"], [
        ["Access, paid use, and net price", "Coverage must convert into actual use. Channel rebates, product mix, competition, and reimbursement eligibility also affect revenue per user.", "User growth, realized revenue, and growth duration."],
        ["Product experience, retention, and service", "Product transitions can improve use but may also require replacements and support. Verified experience evidence must be assessed together with operating disclosures.", "Continued use, service burden, marketing needs, and margin."],
        ["Manufacturing, scale, and reinvestment", "Efficiency and capacity absorption can support margin while marketing, research, equipment, and working capital continue to consume resources.", "Gross margin, operating leverage, CapEx, and cash conversion."],
        ["Profit, cash conversion, and per-share value", "Inventory, receivables, rebates, taxes, and capital allocation can make cash generation differ from accounting profit.", "Normalized cash flow, equity bridge, and valuation."],
    ])
    y26, y25 = f["ytd"]["9M2026"], f["ytd"]["9M2025"]
    table(blocks, ["Reported measure (USD million)", "9M2025", "9M2026", "Change"], [
        [label, n(y25[key]), n(y26[key]), p(y26[key] / y25[key] - 1)]
        for label, key in [("Revenue", "revenue_usd_m"), ("Operating income", "operating_income_usd_m"), ("Operating cash flow", "operating_cash_flow_usd_m"), ("Marketing expense", "marketing_expense_usd_m"), ("Cash CapEx", "capex_usd_m")]
    ])
    paragraph(blocks, "These comparisons establish an operating context; they do not identify the causal return on marketing. Marketing expense covers existing and new business and is not a disclosed customer-acquisition cost. Reported operating cash flow and the model's normalized economic FCFF use different definitions. [2]")
    paragraph(blocks, "Management attributes margin improvement to volume, G7 15 Day, manufacturing efficiency, and fixed-cost absorption, with offsets from G6 inventory reserves and enhanced replacement costs. A longer sensor life does not by itself establish a revenue or margin effect; price, utilization, and unit costs still matter. [1, 2]")
    paragraph(blocks, "Broader access and product innovation offer growth opportunities, but timing and conversion remain material. Medicare coverage is conditional; this research does not assume blanket coverage of all non-insulin users or a guaranteed future policy date. Competitor segment totals are not interchangeable with Dexcom revenue or a clean market-share denominator. [3, 5, 6, 7]")

    blocks = section("3. Forecast and growth investment")
    paragraph(blocks, "Amounts are USD million unless stated otherwise. FY2026E combines nine reported months with a fourth-quarter estimate. FY2027-FY2031 are analyst scenarios, not company guidance or estimates fitted from social-media data.")
    table(blocks, ["Base year", "Revenue", "US", "International", "GAAP gross margin", "GAAP EBIT", "GAAP EBIT margin", "Economic FCFF"], [
        [str(row["year"]) + "E", n(row["revenue"], 0), n(row["us_revenue"], 0), n(row["international_revenue"], 0), p(row["gross_margin"]), n(row["ebit"], 0), p(row["ebit_margin"]), n(row["fcff"], 0)] for row in forecast
    ])
    paragraph(blocks, f"The FY2026 revenue anchor follows the selected operating case; the frozen management range is $5.20-$5.25 billion. The FY2026 non-GAAP margin bridge uses an annual operating-income adjustment of ${n(c['fy26']['operating_adjustment_m'])} million and a gross-profit adjustment of ${n(c['fy26']['cogs_adjustment_m'])} million, extending the Q3 adjustment run rate. These extensions are analyst assumptions. The company has not supplied a complete reconciliation of future long-range non-GAAP targets. [1, 3]")
    assumption_keys = [("US revenue growth", "us_growth"), ("International revenue growth", "international_growth"), ("Gross margin before service stress", "gross_margin_before_service_stress"), ("Incremental service cost / revenue", "incremental_service_cost_ratio"), ("Marketing / revenue", "marketing_ratio"), ("R&D / revenue", "rd_ratio"), ("Other SG&A / revenue", "other_sga_ratio"), ("D&A / revenue", "da_ratio"), ("CapEx / revenue", "capex_ratio"), ("Incremental NWC / incremental revenue", "incremental_nwc_ratio")]
    table(blocks, ["Driver: FY2027 to FY2031", "Bear", "Base", "Bull"], [
        [label] + [f"{p(c['cases'][name][key][0], 2 if key == 'incremental_service_cost_ratio' else 1)} to {p(c['cases'][name][key][-1], 2 if key == 'incremental_service_cost_ratio' else 1)}" for name in ["Bear", "Base", "Bull"]] for label, key in assumption_keys
    ])
    paragraph(blocks, "The Base case already grants operating improvement. Marketing, R&D, and other SG&A fall as a share of revenue while absolute spending grows. No incremental service-cost stress is imposed in Base; that does not mean service costs are zero. Other SG&A excludes separately modeled marketing, and service stress is incremental to the selected gross-margin path.")
    table(blocks, ["Base FY2027-FY2031 cumulative amount", "USD billion", "Treatment"], [
        [label, n(valuation[key] / 1000, 3), treatment] for label, key, treatment in [
            ("Marketing", "cumulative_marketing_2027_2031", "Already expensed in EBIT"),
            ("Research and development", "cumulative_rd_2027_2031", "Already expensed in EBIT"),
            ("Capital expenditure", "cumulative_capex_2027_2031", "Cash-flow deduction"),
            ("Incremental operating working capital", "cumulative_incremental_nwc_2027_2031", "Cash-flow deduction"),
            ("Normalized economic FCFF", "cumulative_fcff_2027_2031", "Cash remaining after modeled operating and capital requirements"),
        ]
    ])
    paragraph(blocks, "These amounts support the whole business, including existing users. They are not purely incremental acquisition costs, a causal marketing ROI estimate, or management spending commitments. The model does not deduct marketing or R&D a second time when calculating cash flow.")
    quarters = extra.get("quarterly_outlook", [])
    quarter_rows = []
    for quarter in ["2027Q1", "2027Q2", "2027Q3", "2027Q4"]:
        by_case = {row["case"]: row for row in quarters if row["quarter"] == quarter}
        if "Base" in by_case:
            row = by_case["Base"]
            quarter_rows.append([quarter, n(row["us_revenue"]), n(row["international_revenue"]), n(row["global_revenue"]), n(by_case.get("Bear", {}).get("global_revenue")), n(by_case.get("Bull", {}).get("global_revenue"))])
    table(blocks, ["Quarter", "Base US", "Base international", "Base total", "Bear total", "Bull total"], quarter_rows)
    paragraph(blocks, "The quarterly outlook allocates each FY2027 annual regional scenario using FY2026 actual/estimated regional seasonality. Quarterly values add back to the annual scenario. They are not independent machine-learning forecasts, and the experimental search adjustments are not adopted.")

    blocks = section("4. Cash-flow definitions and valuation mechanics")
    paragraph(blocks, "Reported free cash flow is operating cash flow less cash capital expenditure. The valuation instead uses normalized unlevered economic cash flow, retaining stock-based compensation as an economic cost. The following reconciliation makes this change of definition explicit; it is not a restatement of company-reported cash. [2]")
    bridge = extra["normalized_cash_bridge"]
    table(blocks, ["9M2026 cash bridge", "Adjustment", "Running total"], [[row["item"], n(row["delta"], 3), n(row["running_total"], 3)] for row in bridge["bridge"]])
    callout(blocks, "Economic cash-flow formula", "FCFF = EBIT x (1 - tax rate) + D&A - CapEx - incremental operating working capital.")
    paragraph(blocks, f"Normalized nine-month FCFF of ${n(bridge['normalized_fcff'], 3)} million plus the Base Q4 estimate of ${n(first['q4_fcff'], 3)} million gives FY2026E economic FCFF of ${n(first['fcff'], 3)} million. The annual figure must not be presented as nine months of reported cash plus a purely reported Q4 cash forecast.")
    dcf_rows = [
        ["FY2027-FY2031 explicit cash-flow present value", n(sum(row["pv"] for row in valuation["explicit_year_pvs"]))],
        ["Remaining Q4 FY2026 cash-flow present value", n(valuation["q4_stub_pv"])],
        ["Terminal value present value", n(valuation["terminal_pv"])],
        ["Enterprise value", n(valuation["enterprise_value"])],
        ["Reported September net cash, principal basis", n(valuation["reported_net_cash"])],
        ["Synthetic accrued Q4 economic-value bridge", n(valuation["q4_accrued_fcff_estimate"])],
        ["Editable interim capital-actions adjustment", n(c.get("interim_capital_actions_adjustment_m", 0))],
        ["Equity value", n(valuation["equity_value"])],
        ["Valuation shares, million", n(valuation["shares_m"], 3)],
        ["Conditional value per share, USD", n(value, 2)],
    ]
    table(blocks, ["Base DCF bridge", "USD million, except per-share value"], dcf_rows)
    paragraph(blocks, f"**Cash timing.** Reported net cash is measured at {c['cash_date']}. The accrued Q4 bridge assumes uniform generation of normalized unlevered economic cash flow through {c['as_of']}. It is not an observed bank balance or a complete forecast of interest, tax payment, financing, and distribution timing. The remaining Q4 stub is valued once; past nine-month cash generation is not added again.")
    paragraph(blocks, f"**Debt and dilution.** Convertible principal of ${n(c['debt_principal_m'], 0)} million is deducted without adding all if-converted note shares. The share estimate uses {n(c['basic_shares_m'], 3)} million actual ordinary shares plus {n(c['award_dilution_estimate_m'])} million of existing award dilution. Reassess settlement options and capped calls near the ${n(c['conversion_price'], 2)} conversion price. Operating lease costs remain operating expenses and are not also deducted as financial debt. An assumed buyback would require consistent changes to both cash and shares. [2]")
    paragraph(blocks, "**Stock-based compensation.** SBC remains an economic expense in EBIT and is not added back to FCFF. Existing award dilution is a disclosed approximation. Future compensation is represented through retained expense rather than an additional forecast dilution schedule. Neither treatment should be duplicated.")
    callout(blocks, "Terminal growth requires reinvestment", "Terminal FCFF = FY2031 EBIT x (1 - tax rate) x (1 + g) x (1 - g / terminal reinvestment return).")
    paragraph(blocks, f"At the selected {p(c['terminal_growth'])} perpetual growth and {p(c['terminal_roic'])} reinvestment return, {p(c['terminal_growth'] / c['terminal_roic'])} of terminal NOPAT is reinvested. Base net reinvestment rises from ${n(last['net_reinvestment'])} million in FY2031 to ${n(valuation['terminal_reinvestment'])} million in the first terminal year; FCFF moves from ${n(last['fcff'])} million to ${n(valuation['terminal_fcff'])} million. This is a material normalization of capital productivity, not a smooth continuation of explicit-period cost ratios or a demonstrated company ROIC.")

    blocks = section("5. Price requirements and valuation uncertainty")
    paragraph(blocks, "Reverse DCF holds the stated discount, reinvestment, and capital-structure conventions fixed. It solves for a constant FY2027-FY2031 revenue growth rate with a linear GAAP operating-margin path from FY2026E to a selected FY2031 margin. These are conditional combinations that match the reference price, not a uniquely observed market consensus.")
    table(blocks, ["FY2031 GAAP EBIT margin", "Required five-year revenue CAGR", "FY2031 revenue, USD billion"], [[p(row["fy31_gaap_ebit_margin"], 0), p(row["implied_revenue_cagr"], 2), n(row["fy31_revenue"] / 1000, 2)] for row in results.get("reverse", [])])
    sensitivity = results.get("wacc_g_sensitivity", [])
    waccs = sorted({row["wacc"] for row in sensitivity})
    rates = sorted({row["terminal_growth"] for row in sensitivity})
    table(blocks, ["WACC / perpetual growth"] + [p(rate, 0) for rate in rates], [[p(wacc, 0)] + [f"${n(next(row['fair_value'] for row in sensitivity if row['wacc'] == wacc and row['terminal_growth'] == rate), 2)}" for rate in rates] for wacc in waccs])
    paragraph(blocks, "The operating forecast is unchanged across this table. WACC and perpetual growth are analyst inputs, not parameters fitted to the traded price or independently calibrated from a current CAPM study. A higher value under a lower discount rate is a sensitivity result, not evidence that the lower rate is correct.")
    duration = extra.get("growth_duration_sensitivity", [])
    returns = sorted({row["extension_and_terminal_roic"] for row in duration})
    years = sorted({row["extra_fade_years"] for row in duration})
    table(blocks, ["Additional fade years / explicit end"] + [f"{p(rate, 0)} reinvestment return" for rate in returns], [[f"{year} / {2031 + year}"] + [f"${n(next(row['fair_value'] for row in duration if row['extra_fade_years'] == year and row['extension_and_terminal_roic'] == rate), 2)}" for rate in returns] for year in years])
    paragraph(blocks, f"The extension gradually reduces FY2031 growth of {p(last['revenue_growth'], 2)} toward {p(c['terminal_growth'])}, holds the FY2031 margin constant, and funds growth using the selected reinvestment return. Three or five fade years do not mean three or five additional years at the original growth rate. Longer growth adds revenue but also consumes capital.")
    table(blocks, ["One-at-a-time operating or capital stress", "Value / share", "Change / share"], [[row["stress"], f"${n(row['fair_value'], 2)}", f"${_signed(row['change_per_share'], 2)}"] for row in results.get("operating_stresses", [])])
    paragraph(blocks, "These are mechanical sensitivities to preselected changes, not elasticities estimated from digital data. Effects cannot simply be added because assumptions interact. Equal service and marketing stresses yield the same arithmetic profit effect; their economic mechanisms are different.")
    callout(blocks, "Research entry policy", f"The selected {p(c['margin_of_safety'], 0)} discount to Base conditional value corresponds to ${n(entry, 2)} per share. This is an explicit research policy, not an empirically optimized buy price. Recheck operating assumptions and capital events even if that price is reached.")

    blocks = section("6. Digital evidence: what is and is not in V1")
    counts = {row["source_family"]: row.get("rows", 0) for row in digital.get("m04_sources", [])}
    table(blocks, ["Existing evidence", "Records / status", "Current interpretation"], [
        ["YouTube video catalog", n(counts.get("youtube_catalog", 0), 0), "Publication dates and observation-time metadata; not independent financial-quarter observations."],
        ["YouTube comments", n(counts.get("youtube_comments", 0), 0), "Candidate experience evidence; not a representative user survey."],
        ["App reviews", n(counts.get("app_reviews", 0), 0), "Available review text, not download or active-user counts."],
        ["App metadata snapshots", n(counts.get("app_snapshots", 0), 0), "Current app information; not a historical download series."],
        ["App historical download panel", n(counts.get("app_history", 0), 0), "Missing history; absence is not interpreted as zero downloads."],
        ["Text engine / independently reviewed records", f"{digital.get('text_engine', 'Not available')} / {n(digital.get('human_reviewed_records', 0), 0)}", "Independent semantic validation is incomplete."],
    ])
    paragraph(blocks, "Lifetime views observed today cannot be assigned retrospectively to a video's publication quarter as historical quarterly viewing. Comments are selected rather than random samples of all users. Rule-based labels without independent review do not establish population issue rates, churn, downloads, or revenue effects.")
    increment_rows = []
    for horizon in [1, 2]:
        rows = [row for row in digital.get("m05b_increment_summary", []) if row.get("calendar_horizon") == horizon]
        increment_rows.append([str(horizon), str(max([row.get("evaluation_quarters", 0) for row in rows] or [0])), f"{sum(row.get('mae_gain_usd_m', 0) > 0 for row in rows)} / {len(rows)}", f"{sum(row.get('mae_gain_usd_m', 0) > 0 and row.get('crps_gain_usd_m', 0) > 0 for row in rows)} / {len(rows)}"])
    table(blocks, ["Forecast horizon, quarters", "Paired evaluation quarters", "Models improving MAE", "Models improving MAE and CRPS"], increment_rows)
    paragraph(blocks, "The earlier search experiments remain **EXPERIMENTAL_NOT_ADOPTED**. They compare financial-only models with selected search features; they do not constitute a completed joint test of App downloads, YouTube, user experience, and Amazon accessories. Historical search data use the retrieved vintage rather than a fully reconstructed historical information set. The paired comparisons are descriptive exploratory results, not significance tests.")
    table(blocks, ["US revenue, USD million", "V1 Base scenario", "Earlier financial anchor", "Experimental search-model range"], [[row["target_quarter"], n(row["adopted_analyst_us_revenue"]), n(row["prior_05b_financial_anchor"]), f"{n(row['experimental_joint_min'])} to {n(row['experimental_joint_max'])}"] for row in extra.get("prior_05b_comparison", [])])
    paragraph(blocks, "The V1 quarterly outlook is not validated by selecting whichever earlier model happens to be closest to it. No learned digital weights or automatic digital-to-revenue adjustment is adopted. Digital evidence may eventually improve prediction or support a change in scenario assumptions; both uses require explicit measurement and timing.")

    blocks = section("7. What would change the investment view?")
    table(blocks, ["Evidence or catalyst", "What must be observed together", "Model assumptions to revisit"], [
        ["FY2026 results and FY2027 guidance", "Revenue and margin delivery with explainable marketing, replacement, and expansion costs.", "Regional growth, expense ratios, and capital requirements."],
        ["Access expansion and product transition", "Coverage converts into paid use while realized pricing, user experience, and continuity of use remain supportable.", "Growth duration, revenue per user, service burden, and acquisition intensity."],
        ["Subsequent cash conversion", "Inventory, collection, rebates, and cash generation improve without relying on indefinitely expanding temporary funding.", "Working capital, CapEx, and long-run capital efficiency."],
        ["Independently reviewed digital usage evidence", "App, accessory, and experience signals distinguish new users from product migration, changing consumption, or channel shifts.", "US adoption and continued-use assumptions, then consolidated revenue and valuation."],
    ])
    paragraph(blocks, "Upcoming earnings dates and future policy implementation dates are not assumed to be confirmed in this report. Compare consistent annual, cumulative, or trailing-period definitions and account for seasonality. An authorization or coverage announcement is not automatically an executed capital action or realized sale.")
    paragraph(blocks, "The next evidence phase should first assess US patient-app download history and a consistent US accessory basket, then use existing video and experience text to interpret adoption, migration, continuity of use, and service burden. US evidence should inform US operating assumptions; international revenue requires a separate regional bridge. The final consolidated model combines the regional forecasts and their cost and reinvestment implications.")
    paragraph(blocks, "New evidence can raise, lower, or leave the valuation unchanged. A useful research update identifies the prior assumption, the new evidence, the justified revision, and the effect on cash value. It does not begin by choosing a desired target price or assigning arbitrary platform weights.")

    blocks = section("8. Scope, dates, and public sources")
    paragraph(blocks, f"Research and valuation date: **{c['as_of']}**. Financial actuals end **{c['cash_date']}**. Actual ordinary shares are dated **{c['shares_date']}**. The observed price is dated **{observed_date}**. The estimated interim economic-value bridge runs to the research date. Model units are USD million and shares million, except USD per share.")
    paragraph(blocks, "This package contains an operating-scenario model, normalized cash-flow analysis, DCF, reverse DCF, sensitivity analysis, and a documented digital-evidence handoff. It is not a fully linked forecast of all three accounting statements, a causal marketing-attribution model, a customer-cohort retention model, or a calibrated investment-success probability. No timestamped sell-side consensus panel is included. The report is an independent research work sample, not personalized investment advice.")
    paragraph(blocks, "The model and report run offline. Inputs and numerical references are frozen for reproducibility. Public-source citations below identify the original disclosures; a later live webpage may contain newer information. Company guidance and long-range targets remain forward-looking and are separate from analyst GAAP scenarios.")
    refs = [
        ("Dexcom Q3 2026 earnings, guidance, and reconciliations", "2026-10-29", "https://investors.dexcom.com/news/news-details/2026/Dexcom-Reports-Third-Quarter-2026-Financial-Results/default.aspx"),
        ("Dexcom Q3 2026 Form 10-Q", "2026-10-29", "https://www.sec.gov/Archives/edgar/data/1093557/000109355726000195/dxcm-20260930.htm"),
        ("Dexcom Investor Day long-range targets, Form 8-K", "2026-05-14", "https://www.sec.gov/Archives/edgar/data/1093557/000109355726000085/dxcm-20260514.htm"),
        ("Dexcom investor-relations stock information; frozen quote observation", observed_date, "https://investors.dexcom.com/stock-info/default.aspx"),
        ("CMS Medicare Coverage of Diabetes Supplies", "2026-02", "https://www.cms.gov/files/document/mln7674574-medicare-coverage-diabetes-supplies.pdf"),
        ("Dexcom G7 15 Day Canada launch and reimbursement announcement", "2026-10-28", "https://investors.dexcom.com/news/news-details/2026/Dexcom-G7-15-Day-Continuous-Glucose-Monitoring-System-to-Launch-in-Canada-in-November/default.aspx"),
        ("Abbott Q3 2026 results; competitive context", "2026-10-21", "https://www.sec.gov/Archives/edgar/data/1800/000162828026066601/abt-2026q3xexhibitx991.htm"),
        ("Dexcom FY2025 Form 10-K", "2026-02-12", "https://www.sec.gov/Archives/edgar/data/1093557/000109355726000027/dxcm-20251231.htm"),
    ]
    for index, (title, date, url) in enumerate(refs, 1):
        paragraph(blocks, f"[{index}] [{title}]({url}) - {date}.")
    paragraph(blocks, "Model-calculated figures are reproducible from the accompanying model contract, financial inputs, reference results, and analysis extensions. The source register preserves field-level provenance and source qualifications. The digital snapshot records prior experiment status without redistributing raw licensed search data or individual user comments.")
    return {"title": "Dexcom: Growth Quality, Cash Generation, and Price Requirements", "date": c["as_of"], "stance": stance, "sections": sections, "cases": results["cases"], "price": price}


def render_markdown(contract, financial, results, extra, digital, sources):
    """Return the complete English research report in GitHub-flavored Markdown."""
    content = _content(contract, financial, results, extra, digital, sources)
    out = [f"# {content['title']}", "", f"**Independent equity research | V1 English edition | {content['date']}**", ""]
    for title, blocks in content["sections"]:
        out.extend([f"## {title}", ""])
        for kind, value in blocks:
            if kind == "paragraph":
                out.extend([value, ""])
            elif kind == "callout":
                out.extend([f"### {value[0]}", "", value[1], ""])
            elif kind == "table":
                headers, rows = value
                clean = lambda cell: str(cell).replace("|", "\\|").replace("\n", " ")
                out.append("| " + " | ".join(map(clean, headers)) + " |")
                out.append("| " + " | ".join("---" for _ in headers) + " |")
                out.extend("| " + " | ".join(map(clean, row)) + " |" for row in rows)
                out.append("")
    return "\n".join(out)


def _inline(text):
    value = html.escape(str(text), quote=True)
    value = re.sub(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", r'<a href="\2">\1</a>', value)
    value = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", value)
    value = re.sub(r"`([^`]+)`", r"<code>\1</code>", value)
    return value


def _scenario_chart(cases, price):
    maximum = max(price, *(case["valuation"]["fair_value"] for case in cases.values())) * 1.15
    elements = []
    for index, name in enumerate(["Bear", "Base", "Bull"]):
        val = cases[name]["valuation"]["fair_value"]
        y, width = 26 + index * 39, val / maximum * 470
        color = {"Bear": "#b26b50", "Base": "#087b72", "Bull": "#3d617b"}[name]
        elements.append(f'<text x="0" y="{y + 5}" class="chart-label">{name}</text><rect x="66" y="{y - 11}" width="{width:.2f}" height="23" rx="3" fill="{color}"/><text x="{66 + width - 8:.2f}" y="{y + 5}" text-anchor="end" class="chart-value" style="fill:white">${val:.2f}</text>')
    x = 66 + price / maximum * 470
    elements.append(f'<line x1="{x:.2f}" y1="5" x2="{x:.2f}" y2="119" stroke="#996029" stroke-width="1.5" stroke-dasharray="4 3"/><text x="{x:.2f}" y="140" text-anchor="middle" class="chart-note">Reference ${price:.2f}</text>')
    return '<svg viewBox="0 0 640 151" role="img" aria-label="Conditional values compared with the reference price">' + "".join(elements) + "</svg>"


def render_report(contract, financial, results, extra, digital, sources):
    """Return complete offline HTML with an adaptive print layout."""
    content = _content(contract, financial, results, extra, digital, sources)
    sections = []
    for index, (title, blocks) in enumerate(content["sections"]):
        chapter_class = "chapter sources-chapter" if index == 7 else "chapter"
        parts = [f'<section class="{chapter_class}"><h2>{_inline(title)}</h2>']
        for kind, value in blocks:
            if kind == "paragraph":
                parts.append(f'<p>{_inline(value)}</p>')
            elif kind == "callout":
                parts.append(f'<aside class="callout"><h3>{_inline(value[0])}</h3><p>{_inline(value[1])}</p></aside>')
            elif kind == "table":
                headers, rows = value
                head = "".join(f'<th>{_inline(cell)}</th>' for cell in headers)
                body = "".join('<tr>' + "".join(f'<td>{_inline(cell)}</td>' for cell in row) + '</tr>' for row in rows)
                table_class = "table-wrap table-keep" if len(rows) <= 4 else "table-wrap"
                parts.append(f'<div class="{table_class}"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
        if index == 0:
            parts.append('<div class="chart">' + _scenario_chart(content["cases"], content["price"]) + '</div>')
        parts.append('</section>')
        sections.append("".join(parts))
    css = """
    :root{--ink:#183344;--muted:#5e7280;--teal:#087b72;--line:#d7e1e5;--light:#f2f6f7;--warm:#f7f1e9}
    *{box-sizing:border-box}body{margin:0;background:#e9eef0;color:var(--ink);font-family:Arial,Helvetica,sans-serif;font-size:10pt;line-height:1.55}
    main{max-width:940px;margin:30px auto;padding:48px 56px;background:white;box-shadow:0 3px 20px #18334415}
    .masthead{display:flex;justify-content:space-between;border-bottom:2px solid var(--ink);padding-bottom:14px;margin-bottom:22px;font-size:10px;letter-spacing:1.3px;text-transform:uppercase;color:var(--muted)}
    .brand{font-size:19px;font-weight:800;color:var(--ink);letter-spacing:.6px}.edition{text-align:right}.eyebrow{font-size:10px;letter-spacing:1.8px;color:var(--teal);font-weight:700;margin:0 0 12px}
    h1{font-size:31px;line-height:1.17;letter-spacing:-.7px;margin:0 0 15px;max-width:750px}h2{font-size:20px;line-height:1.25;margin:29px 0 14px;border-top:1px solid var(--line);padding-top:17px}h3{font-size:13px;line-height:1.3;margin:0 0 8px}
    p{margin:0 0 11px}a{color:#126f79;text-decoration:none;border-bottom:1px dotted #9bbfc4;overflow-wrap:anywhere}code{font-size:.9em;background:#eef3f5;padding:1px 3px}strong{font-weight:700}
    .subtitle{color:var(--muted);font-size:12px;max-width:700px}.callout{background:var(--warm);border-left:4px solid #a66b35;padding:15px 18px;margin:12px 0 17px;break-inside:avoid}.callout p:last-child{margin-bottom:0}
    table{border-collapse:collapse;width:100%;font-size:9pt;line-height:1.35;margin:13px 0 16px;table-layout:auto}thead{display:table-header-group}th{background:#eaf1f3;font-weight:700;text-align:left;color:var(--ink);border-bottom:1.3px solid var(--ink);padding:9px 8px;vertical-align:bottom}td{border-bottom:1px solid var(--line);padding:9px 8px;vertical-align:top}tbody tr:nth-child(even){background:#f7f9fa}tbody tr:last-child td{border-bottom:1px solid #99aeb8}tr{break-inside:avoid}th:first-child,td:first-child{font-weight:600}table th:not(:first-child),table td:not(:first-child){font-variant-numeric:tabular-nums}
    .chart{padding:12px 14px;border:1px solid var(--line);margin:16px 0;break-inside:avoid}.chart svg{width:100%;max-height:190px;display:block}.chart-label,.chart-value{font-family:Arial,Helvetica,sans-serif;font-size:13px;fill:#183344}.chart-value{font-weight:700}.chart-note{font-size:10px;fill:#996029}
    .document-end{margin-top:28px;border-top:1px solid var(--line);padding-top:12px;color:var(--muted);font-size:9px}.chapter{margin-bottom:8px}
    @page{size:A4;margin:17mm 16mm 18mm;@top-left{content:"DXCM / INDEPENDENT EQUITY RESEARCH";font-family:Arial,sans-serif;font-size:7pt;color:#5e7280}@top-right{content:"V1 ENGLISH EDITION";font-family:Arial,sans-serif;font-size:7pt;color:#5e7280}@bottom-left{content:"Frozen research snapshot: 2026-11-25";font-family:Arial,sans-serif;font-size:7pt;color:#5e7280}@bottom-right{content:counter(page) " / " counter(pages);font-family:Arial,sans-serif;font-size:7pt;color:#5e7280}}
    @media print{html,body{background:white}body{font-size:9pt;line-height:1.46}main{max-width:none;margin:0;padding:0;box-shadow:none}.masthead{margin-bottom:15px}h1{font-size:26pt}h2{font-size:15pt;margin-top:20px;break-after:avoid}h3{break-after:avoid}p{orphans:3;widows:3}table{font-size:7.8pt;margin:10px 0 12px}th,td{padding:6px 5px}.callout{padding:11px 13px}.table-wrap{overflow:visible}.table-keep{break-inside:avoid}.sources-chapter{break-before:page;break-inside:avoid}.chart{max-width:100%}a{color:inherit}.document-end{font-size:7pt}}
    @media screen and (max-width:800px){main{margin:0;padding:28px 20px}.table-wrap{overflow-x:auto}table{min-width:580px}h1{font-size:27px}.masthead{gap:12px}}
    """
    title = html.escape(content["title"])
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="Dexcom operating scenarios, economic cash flow, DCF, price requirements, and digital evidence limitations."><title>{title}</title><style>{css}</style></head><body><main><div class="masthead"><div class="brand">DXCM</div><div class="edition">Independent equity research<br>V1 English edition / {content["date"]}</div></div><p class="eyebrow">GROWTH / CASH GENERATION / VALUATION</p><h1>{title}</h1><p class="subtitle">A reproducible operating and valuation baseline, with an explicit handoff to digital operating evidence.</p>{"".join(sections)}<div class="document-end">Research snapshot only. All reported values, analyst assumptions, and experimental evidence retain their stated definitions and dates.</div></main></body></html>'
