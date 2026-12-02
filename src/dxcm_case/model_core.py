"""DXCM 06/07: transparent operating scenarios and unlevered DCF (USD million).

No paid APIs, optimization, fitted social coefficients, or online dependencies.
Forecast assumptions are research judgments; valuations are conditional scenarios.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import date
import math


def default_contract(financial):
    """Keep every editable driver in one contract; no observed data overwritten."""
    return {
        "schema_version": "DXCM_INVESTMENT_CASE_V1.0",
        "as_of": "2026-11-25", "quote_date": "2026-11-24",
        "cash_date": "2026-09-30", "shares_date": "2026-10-22",
        "units": "USD million, shares million; per-share values USD",
        "price": 84.64,
        "wacc": 0.09, "terminal_growth": 0.03, "terminal_roic": 0.20,
        "tax_rate": 0.22, "margin_of_safety": 0.20,
        "basic_shares_m": 372.950922, "award_dilution_estimate_m": 1.1,
        "cash_and_investments_m": 1817.9, "debt_principal_m": 1250.0,
        "interim_capital_actions_adjustment_m": 0.0,
        "conversion_price": 162.41,
        "years": [2027, 2028, 2029, 2030, 2031],
        "fy26": {
            "non_gaap_gross_margin": 0.64,
            "non_gaap_operating_margin": 0.24,
            "cogs_adjustment_m": 26.5 + 10.9,
            "operating_adjustment_m": 29.3 + 2.1 + 11.9 + 0.4,
            "q4_rd_m": 161.6, "q4_da_m": 74.5,
            "q4_capex_m": 101.9,
            "q4_us_mix": financial["quarterly"]["2025Q4"]["us_revenue_usd_m"] / financial["quarterly"]["2025Q4"]["revenue_usd_m"],
            "q4_marketing_seasonality": financial["quarterly"]["2025Q4"]["marketing_expense_usd_m"] / financial["quarterly"]["2025Q3"]["marketing_expense_usd_m"],
            "incremental_nwc_ratio": 0.05,
        },
        "cases": {
            "Bear": {
                "fy26_revenue_m": 5200.0,
                "us_growth": [.08, .06, .05, .04, .04],
                "international_growth": [.07, .06, .05, .04, .04],
                "gross_margin_before_service_stress": [.635, .640, .645, .650, .650],
                "incremental_service_cost_ratio": [.0075, .0075, .005, .005, .005],
                "marketing_ratio": [.083, .085, .085, .083, .081],
                "rd_ratio": [.125, .124, .122, .120, .118],
                "other_sga_ratio": [.210, .212, .212, .210, .208],
                "da_ratio": [.055, .055, .055, .055, .055],
                "capex_ratio": [.075, .075, .070, .070, .065],
                "incremental_nwc_ratio": [.08] * 5,
                "rationale": "Growth slows to the mid-single digits; replacement and service pressures, marketing competition, and capacity investment constrain margin expansion.",
            },
            "Base": {
                "fy26_revenue_m": 5225.0,
                "us_growth": [.13, .12, .11, .10, .09],
                "international_growth": [.10, .10, .10, .10, .08],
                "gross_margin_before_service_stress": [.640, .649, .657, .665, .668],
                "incremental_service_cost_ratio": [0.] * 5,
                "marketing_ratio": [.074, .073, .072, .071, .070],
                "rd_ratio": [.118, .116, .113, .110, .108],
                "other_sga_ratio": [.208, .207, .204, .200, .199],
                "da_ratio": [.054, .053, .052, .051, .050],
                "capex_ratio": [.065, .065, .060, .060, .060],
                "incremental_nwc_ratio": [.05] * 5,
                "rationale": "Approximately double-digit growth through 2030; product and manufacturing efficiency improve gross margin as expense ratios decline. GAAP margin approaches the lower end of management's long-term non-GAAP target after adjustment items.",
            },
            "Bull": {
                "fy26_revenue_m": 5250.0,
                "us_growth": [.18, .16, .14, .13, .11],
                "international_growth": [.13, .13, .12, .11, .09],
                "gross_margin_before_service_stress": [.650, .661, .670, .677, .680],
                "incremental_service_cost_ratio": [0.] * 5,
                "marketing_ratio": [.073, .072, .071, .070, .069],
                "rd_ratio": [.118, .116, .113, .110, .108],
                "other_sga_ratio": [.208, .207, .205, .204, .202],
                "da_ratio": [.054, .053, .052, .051, .050],
                "capex_ratio": [.070, .070, .065, .065, .060],
                "incremental_nwc_ratio": [.05] * 5,
                "rationale": "Faster adoption, product transition, and international expansion; higher capital investment supports growth. FY2030 GAAP operating margin reaches 29.3%, near the upper end of management's non-GAAP target after adjustment items.",
            },
        },
        "reverse": {
            "fy26_case": "Base", "driver_case": "Base",
            "cagr_grid": [.06, .08, .10, .12, .14, .16, .18, .20, .22],
            "terminal_ebit_margins": [.25, .28, .30, .32],
            "margin_path": "Linear from FY26E GAAP EBIT margin to chosen FY31 GAAP EBIT margin over five years.",
            "growth_path": "One constant revenue CAGR in FY27-31; not a unique market consensus forecast.",
        },
        "method": {
            "fy26_bridge": "9M2026 actual plus Q4 estimate. Guidance margins are non-GAAP; annual adjustments extend Q3 run-rate. Q4 US mix and marketing seasonality use Q4/Q3 2025. Q4 capex repeats Q4 2025. These are analyst assumptions, not additional company guidance.",
            "working_capital": "Incremental operating cash investment equals ratio times annual revenue increase. This is a normalized cash requirement, not a forecast balance sheet. Rebate-payable funding is not assumed to expand indefinitely.",
            "sbc": "SBC remains an economic cost in GAAP EBIT and is not added back to FCFF. Existing award dilution uses the Q3 weighted 1.1m increment as an estimate. Future equity compensation is represented by retained economic expense, without an additional forecast dilution schedule.",
            "cash_timing": "Full Q4 FCFF is split by days: 56/92 accrued by Nov25 enters estimated unlevered cash bridge; remaining36/92 is discounted to Dec31. Assumes uniform Q4 generation and no unobserved net financing/distributions. The editable capital-actions adjustment captures departures; this is not reported current cash.",
            "debt": "Principal1250m is deducted and convertible shares excluded (out-of-money at84.64). Settlement discretion and capped-call optionality are not separately priced. Reassess above conversion price162.41. Operating leases remain an operating expense and are not also deducted as financial debt.",
            "terminal": "Terminal FCFF = FY31 EBIT*(1-tax)*(1+g)*(1-g/ROIC). Thus perpetual growth requires reinvestment; terminal ROIC is an analyst assumption. WACC, g and ROIC are common across cases, not fitted parameters.",
            "status": "Conditional analyst operating scenarios; neither a calibrated return distribution nor a 12-month price target. No timestamped consensus panel loaded. No automated trade or paid data call.",
        },
    }


def validate_contract(c):
    assert math.isfinite(c["price"]) and c["price"] > 0, "Reference price must be positive"
    assert 0 <= c["terminal_growth"] < c["wacc"] < 1, "Need WACC > terminal growth >=0"
    assert c["terminal_roic"] > c["terminal_growth"], "Terminal reinvestment must be <100% of NOPAT"
    assert 0 <= c["tax_rate"] < 1
    assert c["basic_shares_m"] + c["award_dilution_estimate_m"] > 0
    assert date.fromisoformat(c["cash_date"]) <= date.fromisoformat(c["as_of"]) <= date(2026,12,31), "This bridge supports Q42026 valuation dates only"
    for case in c["cases"].values():
        for k,v in case.items():
            if isinstance(v,list):
                assert len(v)==len(c["years"]), (k, "incorrect horizon")
                assert all(math.isfinite(x) for x in v), k
        assert all(x > -1 for x in case["us_growth"] + case["international_growth"])
        assert all(x >= 0 for x in case["capex_ratio"])


def fy26_forecast(c, f, case_name):
    y=f["ytd"]["9M2026"]; prior=f["annual"]["2025"]; q3=f["quarterly"]["2026Q3"]
    a=c["fy26"]; case=c["cases"][case_name]
    rev=case["fy26_revenue_m"]; q4_rev=rev-y["revenue_usd_m"]
    assert q4_rev > 0
    us=y["us_revenue_usd_m"]+q4_rev*a["q4_us_mix"]
    gp=rev*a["non_gaap_gross_margin"]-a["cogs_adjustment_m"]
    ebit=rev*a["non_gaap_operating_margin"]-a["operating_adjustment_m"]
    rd=y["rd_expense_usd_m"]+a["q4_rd_m"]
    marketing=y["marketing_expense_usd_m"]+q3["marketing_expense_usd_m"]*a["q4_marketing_seasonality"]
    sga=gp-rd-ebit
    da=y["depreciation_amortization_usd_m"]+a["q4_da_m"]
    capex=y["capex_usd_m"]+a["q4_capex_m"]
    delta_nwc=a["incremental_nwc_ratio"]*(rev-prior["revenue_usd_m"])
    nopat=ebit*(1-c["tax_rate"])
    q4_ebit=ebit-y["operating_income_usd_m"]
    q4_dwc=a["incremental_nwc_ratio"]*(q4_rev-f["quarterly"]["2025Q4"]["revenue_usd_m"])
    q4_fcff=q4_ebit*(1-c["tax_rate"])+a["q4_da_m"]-a["q4_capex_m"]-q4_dwc
    return {
        "year":2026,"case":case_name,"status":"9M_ACTUAL_PLUS_Q4_ESTIMATE",
        "revenue":rev,"us_revenue":us,"international_revenue":rev-us,
        "revenue_growth":rev/prior["revenue_usd_m"]-1,
        "gross_profit":gp,"gross_margin":gp/rev,"incremental_service_cost":0.,
        "marketing":marketing,"rd":rd,"other_sga":sga-marketing,"sga":sga,
        "ebit":ebit,"ebit_margin":ebit/rev,"nopat":nopat,
        "da":da,"capex":capex,"delta_nwc":delta_nwc,"net_reinvestment":capex-da+delta_nwc,
        "fcff":nopat+da-capex-delta_nwc,"fcff_margin":(nopat+da-capex-delta_nwc)/rev,
        "q4_revenue":q4_rev,"q4_ebit":q4_ebit,"q4_fcff":q4_fcff,
        "q4_us_revenue":us-y["us_revenue_usd_m"],
        "q4_international_revenue":rev-us-y["international_revenue_usd_m"],
    }


def forecast(c, f, case_name):
    validate_contract(c)
    rows=[fy26_forecast(c,f,case_name)]; a=c["cases"][case_name]
    for i,year in enumerate(c["years"]):
        p=rows[-1]
        us=p["us_revenue"]*(1+a["us_growth"][i])
        intl=p["international_revenue"]*(1+a["international_growth"][i])
        rev=us+intl
        service=rev*a["incremental_service_cost_ratio"][i]
        gp=rev*a["gross_margin_before_service_stress"][i]-service
        marketing=rev*a["marketing_ratio"][i]; rd=rev*a["rd_ratio"][i]
        other=rev*a["other_sga_ratio"][i]; ebit=gp-marketing-rd-other
        nopat=ebit*(1-c["tax_rate"]); da=rev*a["da_ratio"][i]
        capex=rev*a["capex_ratio"][i]
        nwc=(rev-p["revenue"])*a["incremental_nwc_ratio"][i]
        reinvest=capex-da+nwc; fcff=nopat-reinvest
        rows.append({
            "year":year,"case":case_name,"status":"ANALYST_SCENARIO",
            "revenue":rev,"us_revenue":us,"international_revenue":intl,
            "revenue_growth":rev/p["revenue"]-1,
            "gross_profit":gp,"gross_margin":gp/rev,"incremental_service_cost":service,
            "marketing":marketing,"rd":rd,"other_sga":other,"sga":marketing+other,
            "ebit":ebit,"ebit_margin":ebit/rev,"nopat":nopat,
            "da":da,"capex":capex,"delta_nwc":nwc,"net_reinvestment":reinvest,
            "fcff":fcff,"fcff_margin":fcff/rev,
            "ebit_growth_effect":(rev-p["revenue"])*p["ebit_margin"],
            "ebit_margin_effect":rev*(ebit/rev-p["ebit_margin"]),
        })
    return rows


def dcf(c, rows):
    w=c["wacc"]; g=c["terminal_growth"]
    assert w > g and c["terminal_roic"] > g
    asof=date.fromisoformat(c["as_of"]); cash_date=date.fromisoformat(c["cash_date"])
    qend=date(2026,12,31); total_days=(qend-cash_date).days
    elapsed=(asof-cash_date).days; remaining=(qend-asof).days
    accrued=rows[0]["q4_fcff"]*elapsed/total_days
    remaining_fcff=rows[0]["q4_fcff"]*remaining/total_days
    stub_pv=remaining_fcff/(1+w)**(remaining/365.)
    cash_bridge=c["cash_and_investments_m"]-c["debt_principal_m"]+accrued+c["interim_capital_actions_adjustment_m"]
    pvs=[]
    for r in rows[1:]:
        t=(date(r["year"],12,31)-asof).days/365.
        pvs.append({"year":r["year"],"years_to_cash_flow":t,"fcff":r["fcff"],"pv":r["fcff"]/(1+w)**t})
    terminal_nopat=rows[-1]["nopat"]*(1+g)
    terminal_reinvestment=terminal_nopat*g/c["terminal_roic"]
    terminal_fcff=terminal_nopat-terminal_reinvestment
    terminal_value=terminal_fcff/(w-g)
    terminal_pv=terminal_value/(1+w)**pvs[-1]["years_to_cash_flow"]
    ev=stub_pv+sum(x["pv"] for x in pvs)+terminal_pv
    eq=ev+cash_bridge; shares=c["basic_shares_m"]+c["award_dilution_estimate_m"]
    per_share=eq/shares
    cagr=(rows[-1]["revenue"]/rows[0]["revenue"])**(1/5)-1
    return {
        "fair_value":per_share,"upside_downside":per_share/c["price"]-1,
        "enterprise_value":ev,"equity_value":eq,"shares_m":shares,
        "reported_net_cash":c["cash_and_investments_m"]-c["debt_principal_m"],
        "q4_accrued_fcff_estimate":accrued,"estimated_net_cash_bridge":cash_bridge,
        "q4_remaining_fcff":remaining_fcff,"q4_stub_pv":stub_pv,
        "explicit_year_pvs":pvs,"terminal_nopat":terminal_nopat,
        "terminal_reinvestment":terminal_reinvestment,"terminal_fcff":terminal_fcff,
        "terminal_value":terminal_value,"terminal_pv":terminal_pv,
        "terminal_share_of_ev":terminal_pv/ev,
        "revenue_cagr_2026_2031":cagr,
        "cumulative_marketing_2027_2031":sum(r["marketing"] for r in rows[1:]),
        "cumulative_capex_2027_2031":sum(r["capex"] for r in rows[1:]),
        "cumulative_rd_2027_2031":sum(r["rd"] for r in rows[1:]),
        "cumulative_incremental_nwc_2027_2031":sum(r["delta_nwc"] for r in rows[1:]),
        "cumulative_net_reinvestment_2027_2031":sum(r["net_reinvestment"] for r in rows[1:]),
        "cumulative_fcff_2027_2031":sum(r["fcff"] for r in rows[1:]),
        "entry_value_at_mos":per_share*(1-c["margin_of_safety"]),
    }


def reverse_rows(c,f,cagr,terminal_margin):
    """One purpose-specific reverse schedule, not a fitted investment forecast."""
    seed=fy26_forecast(c,f,c["reverse"]["fy26_case"])
    rows=[seed]; a=c["cases"][c["reverse"]["driver_case"]]
    for i,year in enumerate(c["years"]):
        rev=rows[-1]["revenue"]*(1+cagr)
        margin=seed["ebit_margin"]+(terminal_margin-seed["ebit_margin"])*(i+1)/5
        ebit=rev*margin; nopat=ebit*(1-c["tax_rate"])
        da=rev*a["da_ratio"][i]; capex=rev*a["capex_ratio"][i]
        nwc=(rev-rows[-1]["revenue"])*a["incremental_nwc_ratio"][i]
        rows.append({"year":year,"revenue":rev,"ebit":ebit,"ebit_margin":margin,
                     "nopat":nopat,"da":da,"capex":capex,"delta_nwc":nwc,
                     "net_reinvestment":capex-da+nwc,"fcff":nopat+da-capex-nwc,
                     "marketing":rev*a["marketing_ratio"][i],"rd":rev*a["rd_ratio"][i]})
    return rows


def implied_growth(c,f,terminal_margin,target=None):
    target=c["price"] if target is None else target
    lo,hi=-.10,.50
    left=dcf(c,reverse_rows(c,f,lo,terminal_margin))["fair_value"]
    right=dcf(c,reverse_rows(c,f,hi,terminal_margin))["fair_value"]
    if not left <= target <= right: return None
    for _ in range(80):
        mid=(lo+hi)/2
        value=dcf(c,reverse_rows(c,f,mid,terminal_margin))["fair_value"]
        if value < target:lo=mid
        else:hi=mid
    return (lo+hi)/2


def all_results(c,f):
    validate_contract(c)
    cases={}
    for name in c["cases"]:
        rows=forecast(c,f,name); cases[name]={"forecast":rows,"valuation":dcf(c,rows)}
    reverse=[]
    for m in c["reverse"]["terminal_ebit_margins"]:
        ig=implied_growth(c,f,m)
        reverse.append({"fy31_gaap_ebit_margin":m,"implied_revenue_cagr":ig,
                        "fy31_revenue":None if ig is None else c["cases"]["Base"]["fy26_revenue_m"]*(1+ig)**5,
                        "matching_price":None if ig is None else dcf(c,reverse_rows(c,f,ig,m))["fair_value"]})
    sensitivity=[]
    for w in [.08,.09,.10,.11]:
        for g in [.02,.03,.04]:
            cc=deepcopy(c);cc["wacc"]=w;cc["terminal_growth"]=g
            sensitivity.append({"wacc":w,"terminal_growth":g,"fair_value":dcf(cc,cases["Base"]["forecast"])["fair_value"]})
    stress=[]
    specs=[("US/Intl growth -2pp annually", "growth", -.02),
           ("US/Intl growth +2pp annually", "growth", .02),
           ("Incremental service cost +0.5% revenue", "service", .005),
           ("Marketing cost +0.5% revenue", "marketing", .005),
           ("Capex +1% revenue in FY27-31", "capex", .01),
           ("Unobserved net capital outflow 250m", "cash", -250.)]
    for title,kind,size in specs:
        cc=deepcopy(c);a=cc["cases"]["Base"]
        if kind=="growth":
            for k in ["us_growth","international_growth"]:a[k]=[x+size for x in a[k]]
        elif kind=="cash":cc["interim_capital_actions_adjustment_m"]+=size
        else:
            key={"service":"incremental_service_cost_ratio","marketing":"marketing_ratio","capex":"capex_ratio"}[kind]
            a[key]=[x+size for x in a[key]]
        value=dcf(cc,forecast(cc,f,"Base"))["fair_value"]
        stress.append({"stress":title,"fair_value":value,"change_per_share":value-cases["Base"]["valuation"]["fair_value"]})
    return {"schema_version":c["schema_version"],"as_of":c["as_of"],"price":c["price"],"cases":cases,"reverse":reverse,"wacc_g_sensitivity":sensitivity,"operating_stresses":stress}


def meaningful_checks(c,f,res):
    """Material accounting/valuation risks, not a large mirrored test suite."""
    checks=[]
    def add(name,passed,detail=""):
        checks.append({"check":name,"passed":bool(passed),"detail":detail})
    for name,out in res["cases"].items():
        rows=out["forecast"]
        add(name+": geography and EBIT identities",all(abs(r["revenue"]-r["us_revenue"]-r["international_revenue"])<1e-7 and abs(r["gross_profit"]-r["marketing"]-r["rd"]-r["other_sga"]-r["ebit"])<1e-7 for r in rows))
        add(name+": FCFF retains SBC cost",all(abs(r["fcff"]-(r["ebit"]*(1-c["tax_rate"])+r["da"]-r["capex"]-r["delta_nwc"]))<1e-7 for r in rows))
        v=out["valuation"]
        add(name+": full Q4 accounted once",abs(v["q4_accrued_fcff_estimate"]+v["q4_remaining_fcff"]-rows[0]["q4_fcff"])<1e-7)
        add(name+": terminal growth has consistent funding",v["terminal_reinvestment"]>=0 and v["terminal_fcff"]<=v["terminal_nopat"] and (c["terminal_growth"]==0 or v["terminal_reinvestment"]>0))
    add("reverse-DCF roots match price",all(r["matching_price"] is not None and abs(r["matching_price"]-c["price"])<1e-7 for r in res["reverse"]))
    add("larger required return lowers value",next(r["fair_value"] for r in res["wacc_g_sensitivity"] if r["wacc"]==.08 and r["terminal_growth"]==.03)>next(r["fair_value"] for r in res["wacc_g_sensitivity"] if r["wacc"]==.11 and r["terminal_growth"]==.03))
    add("cost stresses reduce equity value",all(r["change_per_share"]<0 for r in res["operating_stresses"] if not r["stress"].startswith("US/Intl growth +")))
    add("historical revenue and financing dates preserved",c["cash_date"]=="2026-09-30" and c["shares_date"]=="2026-10-22" and f["annual"]["2025"]["revenue_usd_m"]==4662.0)
    assert all(r["passed"] for r in checks), [r for r in checks if not r["passed"]]
    return checks
