"""03D: point-in-time-aware descriptive CGM search series (no API requests).

Does not add Google Ads keyword volumes. Deduplicates exact *historical vectors*
for equal-weight index construction only; retains every raw query and provenance.
Does not infer sales, market shares, earnings or stock returns.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import math
import re
import sqlite3
from contextlib import closing

import numpy as np
import pandas as pd

VERSION = "03D.1.0"
PARAMETERS = {
    "max_months": 12,
    "min_history_months": 9,
    "max_queries_per_group": 12,
    "min_typical_monthly_searches": 20,
    "industry_anchor_queries": [
        "cgm", "continuous glucose monitoring", "continuous glucose monitoring system",
        "cgm sensor", "continuous glucose monitor", "continuous glucose monitoring devices",
    ],
}
CORE_PRODUCT_CATEGORIES = {"CGM_SENSOR", "IMPLANTABLE_CGM"}
ALLOWED_COMPANY_ROLES = {"SUBJECT", "DIRECT_CGM_RIVAL"}
NOT_ADDITIVE_NOTE = "Equal-weight median of indexed distinct query profiles; NO volume summation"


def _load_table(conn, name, where=None, params=()):
    q = f'SELECT * FROM "{name}"'
    if where:
        q += ' WHERE ' + where
    return pd.read_sql_query(q, conn, params=params)


def load_inputs(root: Path):
    """Load exact V5/V4 parent run pair; never pick latest V4 independently."""
    base = Path(root) / "data" / "market_intel"
    p5, p4 = base / "cgm_competitive_intelligence_v5.sqlite", base / "cgm_intelligence_v4.sqlite"
    if not p5.is_file() or not p4.is_file():
        raise FileNotFoundError("Complete and save Module 03B and 03C SQLite outputs first")
    with closing(sqlite3.connect(p5)) as c5:
        run = pd.read_sql_query("SELECT * FROM v5_runs ORDER BY created_at_utc DESC, rowid DESC LIMIT 1", c5)
        if run.empty:
            raise ValueError("No 03C analysis available")
        meta5 = run.iloc[0].to_dict()
        a = meta5["analysis_id"]
        qa5 = _load_table(c5,"v5_quality_gates","analysis_id=?",(a,))
        if qa5.empty or not qa5['pass'].astype(bool).all():
            raise ValueError("Module 03C gates not all passing")
        q5 = _load_table(c5,"v5_queries","analysis_id=?",(a,))
        m5 = _load_table(c5,"v5_mentions","analysis_id=?",(a,))
        e5 = _load_table(c5,"v5_entities","analysis_id=?",(a,))
    v4id = meta5["source_v4_run_id"]
    with closing(sqlite3.connect(p4)) as c4:
        v4run = _load_table(c4,"v4_runs","run_id=?",(v4id,))
        if len(v4run) != 1:
            raise ValueError("Missing the exact V4 source run referenced by 03C")
        monthly = _load_table(c4,"v4_monthly_searches","run_id=?",(v4id,))
        v4q = _load_table(c4,"v4_queries","run_id=?",(v4id,))
    meta4 = v4run.iloc[0].to_dict()
    if meta4["source_sha256"] != meta5["source_sha256"]:
        raise ValueError("V4 source hash mismatch: reject cross-run mixing")
    if q5.empty or monthly.empty:
        raise ValueError("Missing query classification or historical search data")
    return {"v4meta":meta4,"v5meta":meta5,"q5":q5,"m5":m5,"e5":e5,"v4q":v4q,"monthly":monthly}


def preprocess_monthly(data: pd.DataFrame, snapshot_ts: str, params: dict):
    """Month-level filtering, no zero filling, no use of months on/after fetch month."""
    mm=data.copy()
    mm['year']=pd.to_numeric(mm['year'], errors='coerce')
    mm['month']=pd.to_numeric(mm['month'], errors='coerce')
    mm['estimated_searches']=pd.to_numeric(mm['estimated_searches'], errors='coerce')
    if mm[['year','month']].isna().any().any() or not mm.month.between(1,12).all():
        raise ValueError("Invalid year/month in provider monthly evidence")
    mm['period']=pd.PeriodIndex.from_fields(year=mm.year.astype(int),month=mm.month.astype(int),freq='M')
    if mm.duplicated(['query_norm','period']).any():
        raise ValueError("Duplicate query-month: refuse silent first/last selection")
    capture = pd.Timestamp(snapshot_ts)
    if pd.isna(capture) or capture.tzinfo is None:
        raise ValueError("Snapshot timestamp missing or timezone-naive")
    capture_period = pd.Period(capture.tz_convert('UTC').strftime('%Y-%m'), freq='M')
    mm=mm.loc[mm.period < capture_period].copy()
    if mm.empty:
        raise ValueError("No completed historic months before snapshot")
    valid=mm.loc[mm.estimated_searches.notna(), 'period']
    all_months=sorted(set(valid))[-params['max_months']:]
    mm=mm.loc[mm.period.isin(all_months)].copy()
    months=[str(p) for p in all_months]
    if len(months)<params['min_history_months']:
        raise ValueError(f"Only {len(months)} historical months; need >= {params['min_history_months']}")
    if any(all_months[i] + 1 != all_months[i+1] for i in range(len(all_months)-1)):
        raise ValueError("Historical months not contiguous")
    return mm, months


def make_groups(inputs: dict, params:dict):
    """Build semantic, NON-additive groups from verified 03C entity mentions."""
    q=inputs['q5'].copy()
    q['query_norm']=q['query_norm'].astype(str)
    m=inputs['m5'].copy()
    e=inputs['e5'].copy()
    qmap=q.set_index('query_norm')
    g={}
    # Nonbrand industry benchmark is defined by precise generic anchors, not all 'glucose monitor' queries.
    allowed=set(params['industry_anchor_queries'])
    industry=q.loc[(q['verified_entity_count'].astype(int)==0) & q['query_norm'].isin(allowed), 'query_norm']
    g['INDUSTRY_CGM_ANCHORS']={"label":"CGM industry (strict generic anchors)","role":"INDUSTRY", "queries":set(industry), "kind":"industry"}
    # Exclude mixed-company, explicitly comparative and unresolved alias queries from all brand/product indexes.
    clean=q.loc[(q['verified_company_count'].astype(int)==1) &
                (~q['explicit_company_comparison'].astype(bool)) &
                (~q['needs_manual_review'].astype(bool)) &
                (~q['explicit_internal_model_comparison'].astype(bool)), 'query_norm']
    clean_set=set(clean)
    if not m.empty:
        m=m.loc[m.query_norm.isin(clean_set)].copy()
        companies=e.loc[(e.entity_type=='COMPANY') & e.role_vs_dxcm.isin(ALLOWED_COMPANY_ROLES)]
        allowed_companies=set(companies.entity_id)
        for _,company in companies.iterrows():
            # Parent-company mentions are allowed only for clean *core CGM* contexts.
            # Adjacent OTC products, insulin-delivery ecosystem integrations and
            # mobile-app-only queries belong to separate studies, not core sensor demand.
            all_related=m.loc[m.parent_company_id==company.entity_id].copy()
            cm=all_related.loc[all_related.product_category.isin(['CGM_COMPANY','CGM_FAMILY'] + sorted(CORE_PRODUCT_CATEGORIES))]
            core_queries=set(cm.query_norm)
            adjacent=set(all_related.loc[all_related.product_category=='OTC_CGM','query_norm'])
            core_product=set(all_related.loc[all_related.product_category.isin(CORE_PRODUCT_CATEGORIES | {'CGM_FAMILY'}),'query_norm'])
            core_queries -= (adjacent-core_product)
            app_only=set(cm.loc[cm.query_norm.str.contains(r'\b(?:clarity|follow|mobile app|download app)\b',regex=True,na=False),'query_norm']) - core_product
            core_queries -= app_only
            g[f'COMPANY_{company.entity_id}']={"label":f"{company.entity_name} · core CGM query cohort",
                  "role":company.role_vs_dxcm, "kind":"company","queries":core_queries}
        products=e.loc[(e.entity_type=='PRODUCT') & e.role_vs_dxcm.isin(ALLOWED_COMPANY_ROLES) & e.product_category.isin(CORE_PRODUCT_CATEGORIES | {'OTC_CGM'})]
        for _,p in products.iterrows():
            ms=m.loc[m.entity_id==p.entity_id]
            kind='adjacent_product' if p.product_category=='OTC_CGM' else 'product'
            g[f'PRODUCT_{p.entity_id}']={"label":p.entity_name,"role":p.role_vs_dxcm,
                    "kind":kind,"queries":set(ms.query_norm)}
    return g


def _typical(series:pd.Series):
    a=pd.to_numeric(series,errors='coerce')
    return float(a.median()) if a.notna().any() else float('nan')


def choose_fixed_cohorts(groups:dict, mm:pd.DataFrame, months:list[str], params:dict):
    monthly=mm.assign(period_s=mm.period.astype(str))
    pivot=monthly.pivot(index='query_norm',columns='period_s',values='estimated_searches').reindex(columns=months)
    result_rows, ranks=[], []
    excluded=[]
    index_list=[]
    for group_id,info in groups.items():
        existing=sorted(set(info['queries']) & set(pivot.index))
        eligible=[]
        for query in existing:
            vec=pivot.loc[query]
            if vec.isna().any():
                excluded.append({'group_id':group_id,'query_norm':query,'reason':'MISSING_MONTHS'})
                continue
            if (vec < 0).any():
                excluded.append({'group_id':group_id,'query_norm':query,'reason':'NEGATIVE_MONTHLY_SEARCHES'})
                continue
            typical=_typical(vec)
            if typical < params['min_typical_monthly_searches']:
                excluded.append({'group_id':group_id,'query_norm':query,'reason':'LOW_MONTHLY_BUCKET'})
                continue
            baseline=float(vec.iloc[:3].median())
            if baseline <= 0:
                excluded.append({'group_id':group_id,'query_norm':query,'reason':'ZERO_BASELINE'})
                continue
            sig=hashlib.sha256(json.dumps([float(x) for x in vec],separators=(',',':')).encode()).hexdigest()
            # Descending typical volume prioritizes interpretable stable keyword evidence.
            eligible.append({'group_id':group_id,'query_norm':query,'typical_monthly':typical,
                'baseline':baseline,'series_fingerprint':sig,'vector':vec})
        eligible.sort(key=lambda x:(-x['typical_monthly'],len(x['query_norm']),x['query_norm']))
        used=set()
        kept=[]
        for hit in eligible:
            if hit['series_fingerprint'] in used:
                excluded.append({'group_id':group_id,'query_norm':hit['query_norm'],'reason':'EXACT_MONTHLY_VECTOR_COLLISION'})
                continue
            if len(kept)>=params['max_queries_per_group']:
                excluded.append({'group_id':group_id,'query_norm':hit['query_norm'],'reason':'COHORT_SIZE_CAP'})
                continue
            used.add(hit['series_fingerprint']); kept.append(hit)
        status='NOT_AVAILABLE' if not kept else ('SINGLE_QUERY_LOW_SUPPORT' if len(kept)==1 else 'DESCRIPTIVE_ONLY')
        result_rows.append({'group_id':group_id,'group_label':info['label'],'group_kind':info['kind'],
            'role_vs_dxcm':info['role'],'observed_queries':len(info['queries']),
            'queries_with_complete_eligible_history':len(eligible),'selected_query_count':len(kept),
            'status':status})
        for rank,hit in enumerate(kept,1):
            ranks.append({'group_id':group_id,'query_norm':hit['query_norm'],'rank':rank,
                        'typical_monthly':hit['typical_monthly'], 'baseline':hit['baseline'],
                        'series_fingerprint':hit['series_fingerprint']})
            for month,number in hit['vector'].items():
                index_list.append({'group_id':group_id,'query_norm':hit['query_norm'],'period':month,
                    'estimated_searches':float(number),'indexed_interest':100*float(number)/hit['baseline']})
    return pd.DataFrame(result_rows),pd.DataFrame(ranks,columns=['group_id','query_norm','rank','typical_monthly','baseline','series_fingerprint']),pd.DataFrame(index_list,columns=['group_id','query_norm','period','estimated_searches','indexed_interest']),pd.DataFrame(excluded,columns=['group_id','query_norm','reason'])


def summarize_index(coverage:pd.DataFrame, query_monthly:pd.DataFrame, months:list[str]):
    results=[]; trends=[]
    for _,row in coverage.iterrows():
        g=row.group_id
        q=query_monthly.loc[query_monthly.group_id==g]
        count=int(row.selected_query_count)
        if not count:
            results.append({'group_id':g,'status':row.status,'current_3m_index':np.nan,
                            'previous_3m_index':np.nan,'recent_3m_change_pct':np.nan,'sample_queries':0})
            continue
        # Per-month median of equal-weight normalized *query profiles*, never sum search volumes.
        group_index=q.groupby('period')['indexed_interest'].median().reindex(months)
        for period,val in group_index.items():
            trends.append({'group_id':g,'period':period,'relative_interest_index':float(val),
                           'query_profiles':count,'method':'EQUAL_WEIGHT_MEDIAN_OF_BASELINE_INDEXED_PROFILES'})
        p=float(group_index.iloc[-6:-3].mean()) if len(group_index)>=6 else float('nan')
        cur=float(group_index.iloc[-3:].mean())
        ch=(cur/p-1)*100 if np.isfinite(p) and p>0 else float('nan')
        results.append({'group_id':g,'status':row.status,'current_3m_index':round(cur,3),
                        'previous_3m_index':round(p,3) if np.isfinite(p) else np.nan,
                        'recent_3m_change_pct':round(ch,3) if np.isfinite(ch) else np.nan,
                        'sample_queries':count})
    trends_df=pd.DataFrame(trends,columns=['group_id','period','relative_interest_index','query_profiles','method'])
    summary=coverage.merge(pd.DataFrame(results),on=['group_id','status'],how='left')
    bench=summary.loc[summary.group_id=='INDUSTRY_CGM_ANCHORS','recent_3m_change_pct']
    if not bench.empty and np.isfinite(bench.iloc[0]):
        baseline=float(bench.iloc[0])
        summary['gap_vs_industry_change_pp']=summary.recent_3m_change_pct-baseline
    else:
        summary['gap_vs_industry_change_pp']=np.nan
    return summary, trends_df


def quality_gates(inputs:dict, mm:pd.DataFrame, months:list[str], coverage:pd.DataFrame,
                  selected:pd.DataFrame, monthly_idx:pd.DataFrame, trends:pd.DataFrame):
    expected=set(inputs['q5'].query_norm)
    snapshot=set(str(s) for s in inputs['monthly'].snapshot_retrieved_at_utc.dropna().unique())
    tests={
       'source_v4_v5_sha256_match': inputs['v4meta']['source_sha256']==inputs['v5meta']['source_sha256'],
       'only_one_capture_timestamp':len(snapshot)==1,
       'historical_calendar_months_contiguous':len(months)>=9 and all(pd.Period(months[i],freq='M')+1==pd.Period(months[i+1],freq='M') for i in range(len(months)-1)),
       'no_duplicate_query_month':not mm.duplicated(['query_norm','period']).any(),
       'all_selected_queries_existed_in_source':set(selected.query_norm).issubset(expected),
       'no_company_comparison_keyword_in_cohorts':not any(inputs['q5'].set_index('query_norm').loc[selected.query_norm,'explicit_company_comparison'].astype(bool)) if not selected.empty else True,
       'no_unreviewed_ambiguous_keyword_in_cohorts':not any(inputs['q5'].set_index('query_norm').loc[selected.query_norm,'needs_manual_review'].astype(bool)) if not selected.empty else True,
       'no_summation_of_search_volumes':trends.empty or trends.method.eq('EQUAL_WEIGHT_MEDIAN_OF_BASELINE_INDEXED_PROFILES').all(),
       'profile_signatures_unique_within_group':not selected.duplicated(['group_id','series_fingerprint']).any(),
       'selected_cohort_capped':coverage.selected_query_count.le(PARAMETERS['max_queries_per_group']).all(),
       'all_index_values_nonnegative':monthly_idx.empty or (monthly_idx.indexed_interest>=0).all(),
       'no_complement_as_direct_cgm_competitor':not ((coverage.group_kind=='company') & coverage.role_vs_dxcm.eq('COMPLEMENT_AID')).any(),
       'forecast_and_investment_scoring_explicitly_disabled':True,
    }
    return pd.DataFrame({'gate':list(tests),'pass':list(tests.values())})


def store(root:Path, inputs:dict, coverage:pd.DataFrame, selected:pd.DataFrame,
          query_monthly:pd.DataFrame,excluded:pd.DataFrame, summary:pd.DataFrame,
          trends:pd.DataFrame, gates:pd.DataFrame, months:list[str]):
    base=Path(root)/'data'/'market_intel'
    output=base/'cgm_demand_timeseries_v6.sqlite'
    v5id=str(inputs['v5meta']['analysis_id'])
    v4id=str(inputs['v5meta']['source_v4_run_id'])
    signature=hashlib.sha256(json.dumps({'v4sha':inputs['v4meta']['source_sha256'],
          'v5id':v5id,'params':PARAMETERS,'version':VERSION},sort_keys=True).encode()).hexdigest()
    analysis_id=signature[:20]
    now=datetime.now(timezone.utc).isoformat()
    with closing(sqlite3.connect(output)) as c:
        c.execute("CREATE TABLE IF NOT EXISTS v6_runs (analysis_id TEXT PRIMARY KEY, v5_analysis_id TEXT, v4_run_id TEXT, v4_source_sha256 TEXT, created_at_utc TEXT, version TEXT, data_status TEXT, forecast_status TEXT)")
        already=c.execute('SELECT 1 FROM v6_runs WHERE analysis_id=?',(analysis_id,)).fetchone() is not None
        if not already:
            with c:
                for name,frame in {'v6_group_coverage':coverage,'v6_selected_queries':selected,
                    'v6_query_months':query_monthly,'v6_exclusions':excluded,'v6_monthly_index':trends,
                    'v6_group_summary':summary,'v6_quality_gates':gates}.items():
                    f=frame.copy(); f.insert(0,'analysis_id',analysis_id)
                    f.to_sql(name,c,index=False,if_exists='append')
                c.execute('INSERT INTO v6_runs VALUES (?,?,?,?,?,?,?,?)',
                    (analysis_id,v5id,v4id,inputs['v4meta']['source_sha256'],now,VERSION,
                     'ONE_RETRIEVAL_SNAPSHOT; HISTORICAL_PROVIDER_ESTIMATES; DESCRIPTIVE_ONLY',
                     'BLOCKED_NO_POINT_IN_TIME_WALK_FORWARD_EVIDENCE'))
    report_dir=Path(root)/'reports'/'market_intel'/'module03d'
    report_dir.mkdir(parents=True,exist_ok=True)
    summary.to_csv(report_dir/'03D_company_and_product_trend_summary.csv',index=False)
    selected.to_csv(report_dir/'03D_selected_fixed_cohort_queries.csv',index=False)
    trends.to_csv(report_dir/'03D_monthly_nonadditive_interest_indices.csv',index=False)
    excluded.to_csv(report_dir/'03D_exclusion_audit.csv',index=False)
    gates.to_csv(report_dir/'03D_quality_gates.csv',index=False)
    manifest={'module':'03D','version':VERSION,'analysis_id':analysis_id,'source_v5_analysis_id':v5id,
              'source_v4_run_id':v4id,'source_v4_sha256':inputs['v4meta']['source_sha256'],
              'original_data_capture_utc':str(inputs['monthly'].snapshot_retrieved_at_utc.dropna().iloc[0]),
              'months':months,'month_count':len(months),'group_count':len(coverage),
              'available_group_count':int((coverage.selected_query_count>0).sum()),
              'data_status':'DESCRIPTIVE_ONLY_ONE_SNAPSHOT','paid_api_calls':0,
              'point_in_time_backtest':'BLOCKED','investment_rating':'NOT_COMPUTED',
              'revenue_forecast':'NOT_COMPUTED',
              'limitation':'Same-date historical estimates are not point-in-time information. No market share, volumes or sales.'}
    (report_dir/'03D_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    return output,report_dir,manifest,not already


def run(root:Path):
    root=Path(root).resolve()
    inputs=load_inputs(root)
    mm,months=preprocess_monthly(inputs['monthly'],inputs['monthly'].snapshot_retrieved_at_utc.dropna().iloc[0],PARAMETERS)
    groups=make_groups(inputs,PARAMETERS)
    coverage,selected,qm,exclusions=choose_fixed_cohorts(groups,mm,months,PARAMETERS)
    summary,trends=summarize_index(coverage,qm,months)
    qa=quality_gates(inputs,mm,months,coverage,selected,qm,trends)
    if not qa['pass'].all():
        raise AssertionError('03D quality gates failed: '+str(qa.loc[~qa['pass'],'gate'].tolist()))
    path,folder,manifest,new=store(root,inputs,coverage,selected,qm,exclusions,summary,trends,qa,months)
    return {'coverage':coverage,'summary':summary,'selected':selected,'query_monthly':qm,
            'exclusions':exclusions,'trends':trends,'gates':qa,'months':months,
            'manifest':manifest,'db':path,'report_dir':folder,'new_run_written':new,
            'raw_query_count':len(inputs['q5']),'source_monthly_count':len(inputs['monthly'])}
