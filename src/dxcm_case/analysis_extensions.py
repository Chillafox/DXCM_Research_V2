"""Decision-oriented analyses around the single central financial model."""
from copy import deepcopy
from datetime import date


def quarterly_outlook(c, f, results, digital_snapshot):
    """2027 allocations reconcile to annual scenarios; they are not new ML fits."""
    output=[]
    for name,result in results["cases"].items():
        y26=result["forecast"][0]; y27=result["forecast"][1]
        for q in range(1,5):
            if q<4:
                actual=f["quarterly"][f"2026Q{q}"]
                us=actual["us_revenue_usd_m"]
                intl=actual["international_revenue_usd_m"]
            else:
                us=y26["q4_us_revenue"];intl=y26["q4_international_revenue"]
            us27=us*y27["us_revenue"]/y26["us_revenue"]
            intl27=intl*y27["international_revenue"]/y26["international_revenue"]
            output.append({"case":name,"quarter":f"2027Q{q}","us_revenue":us27,
                           "international_revenue":intl27,"global_revenue":us27+intl27,
                           "method":"FY2026 actual/estimated regional quarterly mix allocated to FY2027 annual scenario; not independently validated ML forecast"})
        assert abs(sum(x["global_revenue"] for x in output if x["case"]==name)-y27["revenue"])<1e-6
    comparison=[]
    for quarter in ["2027Q1","2027Q2"]:
        record=next(x for x in output if x["case"]=="Base" and x["quarter"]==quarter)
        previous=[x for x in digital_snapshot.get("m05b_primary_current",[]) if x["target_quarter"]==quarter]
        anchors=sorted(set(x["anchor_usd_m"] for x in previous))
        joint=[x["mean_usd_m"] for x in previous if x["variant"]=="JOINT"]
        comparison.append({"target_quarter":quarter,"adopted_analyst_us_revenue":record["us_revenue"],
                           "prior_05b_financial_anchor":anchors[0] if len(anchors)==1 else None,
                           "experimental_joint_min":min(joint) if joint else None,
                           "experimental_joint_max":max(joint) if joint else None,
                           "adoption":"No 05B search revision adopted; current analyst scenario uses management/financial evidence and disclosed assumptions."})
    return output,comparison


def runway_sensitivity(c, results):
    """Extend growth gradually, funding it at explicit incremental ROIC.

    Main FY27-31 forecast is unchanged. During extension, hold FY31 EBIT margin;
    fade revenue growth linearly from FY31 rate to terminal g. Net reinvestment
    equals current NOPAT * growth / assumed incremental ROIC. No free growth.
    Returns conditional enterprise/equity values, not calibrated probabilities.
    """
    out=[]; asof=date.fromisoformat(c["as_of"])
    base=results["cases"]["Base"]; last=base["forecast"][-1]; w=c["wacc"];g=c["terminal_growth"]
    existing_pv=base["valuation"]["q4_stub_pv"]+sum(x["pv"] for x in base["valuation"]["explicit_year_pvs"])
    roic_grid=sorted(set([.15,.20,.30,float(c["terminal_roic"])]))
    for years in [0,3,5]:
        for roic in roic_grid:
            extra=[]; rev=last["revenue"]; margin=last["ebit_margin"]
            for k in range(1,years+1):
                growth=last["revenue_growth"]+(g-last["revenue_growth"])*k/years
                rev*=1+growth; nopat=rev*margin*(1-c["tax_rate"])
                reinvest=nopat*growth/roic;fcff=nopat-reinvest
                t=(date(2031+k,12,31)-asof).days/365
                extra.append({"year":2031+k,"revenue_growth":growth,"revenue":rev,"nopat":nopat,
                              "net_reinvestment":reinvest,"fcff":fcff,"pv":fcff/(1+w)**t})
            last_nopat=extra[-1]["nopat"] if extra else last["nopat"]
            terminal_fcff=last_nopat*(1+g)*(1-g/roic)
            t=(date(2031+years,12,31)-asof).days/365
            terminal_pv=terminal_fcff/(w-g)/(1+w)**t
            ev=existing_pv+sum(x["pv"] for x in extra)+terminal_pv
            value=(ev+base["valuation"]["estimated_net_cash_bridge"])/base["valuation"]["shares_m"]
            out.append({"extra_fade_years":years,"explicit_end_year":2031+years,"extension_and_terminal_roic":roic,
                        "fair_value":value,"terminal_share_of_ev":terminal_pv/ev,"extension_rows":extra})
    anchor=next(x for x in out if x["extra_fade_years"]==0 and x["extension_and_terminal_roic"]==c["terminal_roic"])
    assert abs(anchor["fair_value"]-base["valuation"]["fair_value"])<1e-7
    return out


def normalized_cash_bridge(c,f):
    y=f["ytd"]["9M2026"]
    noncash_keys=["noncash_interest_usd_m","deferred_income_taxes_cf_usd_m","investment_gains_losses_cf_usd_m","other_noncash_cf_usd_m"]
    wc_keys=["change_ar_cf_usd_m","change_inventory_cf_usd_m","change_prepaid_other_assets_cf_usd_m","change_lease_cf_usd_m","change_ap_accruals_cf_usd_m","change_payroll_cf_usd_m","change_deferred_revenue_other_liabilities_cf_usd_m"]
    rows=[
        {"item":"Reported 9M2026 operating cash flow less capex","delta":y["free_cash_flow_usd_m"]},
        {"item":"Retain SBC as economic cost; remove reported noncash addback","delta":-y["sbc_usd_m"]},
        {"item":"Remove other noncash CFO adjustments","delta":-sum(y[k] for k in noncash_keys)},
        {"item":"Remove reported working-capital/lease cash movements","delta":-sum(y[k] for k in wc_keys)},
        {"item":"Replace net income with operating profit after normalized tax","delta":y["operating_income_usd_m"]*(1-c["tax_rate"])-y["net_income_usd_m"]},
        {"item":"Apply normalized incremental operating cash requirement","delta":-(y["revenue_usd_m"]-f["ytd"]["9M2025"]["revenue_usd_m"])*c["fy26"]["incremental_nwc_ratio"]},
    ]
    total=0
    for row in rows:
        total+=row["delta"];row["running_total"]=total
    return {"period":"9M2026","reported_fcf":rows[0]["delta"],"normalized_fcff":total,"bridge":rows,
            "definition":"Reported CFO-capex is not equal to normalized FCFF. This is an explicit valuation normalization, not a restatement of reported historical cash."}


def extra_analysis(c,f,results,digital_snapshot):
    quarters,comparison=quarterly_outlook(c,f,results,digital_snapshot)
    cash=normalized_cash_bridge(c,f)
    assert abs(cash["normalized_fcff"]+results["cases"]["Base"]["forecast"][0]["q4_fcff"]-results["cases"]["Base"]["forecast"][0]["fcff"])<1e-7
    return {"quarterly_outlook":quarters,"prior_05b_comparison":comparison,
            "growth_duration_sensitivity":runway_sensitivity(c,results),"normalized_cash_bridge":cash}
