import sqlite3
from contextlib import closing
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from research import competitive_demand_timeseries_v1 as d


def fixture(root:Path):
    base=root/'data'/'market_intel';base.mkdir(parents=True)
    runid='v4run1'; v5id='v5run1'; sha='f'*64
    months=pd.period_range('2025-11',periods=12,freq='M')
    entries={
      'continuous glucose monitoring':('INDUSTRY_GENERIC',None,100),
      'cgm':('INDUSTRY_GENERIC',None,100),  # exactly duplicate industry vector, should dedup
      'cgm sensor':('INDUSTRY_GENERIC',None,130),
      'dexcom g7':('SUBJECT_BRANDED','DEXCOM',80),
      'dexcom g6':('SUBJECT_BRANDED','DEXCOM',60),
      'dexcom g7 sensor':('SUBJECT_BRANDED','DEXCOM',80), # duplicate vector with G7
      'freestyle libre 3':('UNVERIFIED_ENTITY_CANDIDATE','ABBOTT',110),
      'libre 3 sensor':('UNVERIFIED_ENTITY_CANDIDATE','ABBOTT',55),
      'dexcom vs libre':('COMPARISON_REVIEW','BOTH',90),
      'omnipod 5':('UNVERIFIED_ENTITY_CANDIDATE','INSULET',80),
      'dexcom wrong alias':('SUBJECT_BRANDED','AMBIGUOUS',40),
      'dexcom stelo':('SUBJECT_BRANDED','OTC',100),
      'dexcom clarity app':('SUBJECT_BRANDED','CLARITY',70),
      'dexcom g7 omnipod 5':('SUBJECT_BRANDED','CROSS_ECOSYSTEM',95),
    }
    q5=[]; m5=[]; v4q=[]; raw=[]
    entity_def={
      'DEXCOM':('DexCom','COMPANY','DEXCOM','SUBJECT','CGM_COMPANY'),
      'DEXCOM_G7':('Dexcom G7','PRODUCT','DEXCOM','SUBJECT','CGM_SENSOR'),
      'DEXCOM_G6':('Dexcom G6','PRODUCT','DEXCOM','SUBJECT','CGM_SENSOR'),
      'DEXCOM_STELO':('Stelo','PRODUCT','DEXCOM','SUBJECT_ADJACENT','OTC_CGM'),
      'ABBOTT':('Abbott','COMPANY','ABBOTT','DIRECT_CGM_RIVAL','CGM_COMPANY'),
      'ABBOTT_LIBRE3':('FreeStyle Libre 3','PRODUCT','ABBOTT','DIRECT_CGM_RIVAL','CGM_SENSOR'),
      'INSULET':('Insulet','COMPANY','INSULET','COMPLEMENT_AID','INSULIN_DELIVERY_COMPANY'),
      'INSULET_OMNIPOD5':('Omnipod 5','PRODUCT','INSULET','COMPLEMENT_AID','AID_SYSTEM'),
    }
    def addmention(query,eid):
        name,etype,parent,role,cat=entity_def[eid]
        m5.append({'analysis_id':v5id,'query_norm':query,'entity_id':eid,'entity_type':etype,
            'parent_company_id':parent,'role_vs_dxcm':role,'product_category':cat})
    for query,(scope,comp,basevol) in entries.items():
        iscomp=comp=='BOTH'; isambig=comp=='AMBIGUOUS'; iscross=comp=='CROSS_ECOSYSTEM'
        q5.append({'analysis_id':v5id,'query_norm':query,'keyword':query,'scope':scope,
            'verified_entity_count':int(comp is not None), 'verified_company_count':2 if iscomp or iscross else int(comp is not None),
            'explicit_company_comparison':int(iscomp),'needs_manual_review':int(isambig),
            'explicit_internal_model_comparison':0})
        v4q.append({'run_id':runid,'query_norm':query,'keyword':query,'scope':scope,'search_volume':basevol})
        if comp=='DEXCOM':
            addmention(query,'DEXCOM_G7' if 'g7' in query else 'DEXCOM_G6')
        elif comp=='ABBOTT':addmention(query,'ABBOTT_LIBRE3')
        elif comp=='INSULET':addmention(query,'INSULET_OMNIPOD5')
        elif comp=='OTC':
            addmention(query,'DEXCOM'); addmention(query,'DEXCOM_STELO')
        elif comp=='CLARITY':addmention(query,'DEXCOM')
        elif iscross:
            addmention(query,'DEXCOM_G7');addmention(query,'INSULET_OMNIPOD5')
        elif isambig:addmention(query,'DEXCOM')
        elif iscomp:
            addmention(query,'DEXCOM');addmention(query,'ABBOTT')
        for j,month in enumerate(months):
            # Query-specific smooth trend, cgm and full name intentionally identical.
            value=basevol+j*3
            raw.append({'run_id':runid,'query_norm':query,'year':month.year,'month':month.month,
                 'estimated_searches':value,'snapshot_retrieved_at_utc':'2026-11-16T04:00:00+00:00'})
    with closing(sqlite3.connect(base/'cgm_intelligence_v4.sqlite')) as c:
        pd.DataFrame([{'run_id':runid,'source_sha256':sha,'created_at_utc':'2026-11-16T04:00:00+00:00'}]).to_sql('v4_runs',c,index=False)
        pd.DataFrame(v4q).to_sql('v4_queries',c,index=False)
        pd.DataFrame(raw).to_sql('v4_monthly_searches',c,index=False)
    with closing(sqlite3.connect(base/'cgm_competitive_intelligence_v5.sqlite')) as c:
        pd.DataFrame([{'analysis_id':v5id,'source_v4_run_id':runid,'source_sha256':sha,'created_at_utc':'2026-11-16T04:00:00+00:00'}]).to_sql('v5_runs',c,index=False)
        pd.DataFrame([{'analysis_id':v5id,'gate':'test','pass':1}]).to_sql('v5_quality_gates',c,index=False)
        pd.DataFrame(q5).to_sql('v5_queries',c,index=False)
        pd.DataFrame(m5).to_sql('v5_mentions',c,index=False)
        pd.DataFrame([{'analysis_id':v5id,'entity_id':'DEXCOM_G7','rank':1,'query_norm':'dexcom g7','search_volume':80}]).to_sql('v5_entity_top100',c,index=False)
        pd.DataFrame([dict(analysis_id=v5id,entity_id=k,entity_name=x[0],entity_type=x[1],parent_company_id=x[2],role_vs_dxcm=x[3],product_category=x[4]) for k,x in entity_def.items()]).to_sql('v5_entities',c,index=False)
    return base

class TestModule03D(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        fixture(self.root)
    def tearDown(self):self.temp.cleanup()
    def test_full_offline_run_passes_and_writes(self):
        result=d.run(self.root)
        self.assertTrue(result['gates']['pass'].all())
        self.assertEqual(result['manifest']['paid_api_calls'],0)
        self.assertEqual(result['manifest']['revenue_forecast'],'NOT_COMPUTED')
        self.assertEqual(result['manifest']['month_count'],12)
        self.assertTrue(result['db'].is_file())
        self.assertTrue(result['new_run_written'])
        repeat=d.run(self.root)
        self.assertFalse(repeat['new_run_written'])
        with closing(sqlite3.connect(result['db'])) as conn:
            self.assertEqual(conn.execute('SELECT COUNT(*) FROM v6_runs').fetchone()[0],1)
    def test_cross_company_comparison_removed_from_cohorts(self):
        result=d.run(self.root)
        self.assertNotIn('dexcom vs libre',set(result['selected'].query_norm))
        self.assertNotIn('dexcom wrong alias',set(result['selected'].query_norm))
    def test_industry_vector_collision_is_only_one_profile(self):
        result=d.run(self.root)
        sub=result['selected'].loc[result['selected'].group_id=='INDUSTRY_CGM_ANCHORS']
        self.assertLess(len(sub),3)
        self.assertEqual(len(sub.series_fingerprint.unique()),len(sub))
        self.assertIn('EXACT_MONTHLY_VECTOR_COLLISION',set(result['exclusions'].reason))
    def test_company_baskets_do_not_include_insulin_delivery_complement(self):
        r=d.run(self.root)
        self.assertNotIn('COMPANY_INSULET',set(r['coverage'].group_id))
        self.assertIn('COMPANY_ABBOTT',set(r['coverage'].group_id))
    def test_missing_month_never_zero_imputed(self):
        result=d.load_inputs(self.root)
        raw=result['monthly'].copy()
        raw=raw[~((raw.query_norm=='dexcom g6') & (raw.month==3))]
        mm,months=d.preprocess_monthly(raw,raw.snapshot_retrieved_at_utc.iloc[0],d.PARAMETERS)
        groups=d.make_groups(result,d.PARAMETERS)
        cov,selected,qm,exc=d.choose_fixed_cohorts(groups,mm,months,d.PARAMETERS)
        self.assertIn('MISSING_MONTHS',set(exc.reason))
        self.assertNotIn('dexcom g6',set(selected.query_norm))
    def test_company_core_excludes_adjacent_otc_and_app_only(self):
        x=d.load_inputs(self.root)
        groups=d.make_groups(x,d.PARAMETERS)
        core=groups['COMPANY_DEXCOM']['queries']
        self.assertNotIn('dexcom stelo',core)
        self.assertNotIn('dexcom clarity app',core)
        self.assertNotIn('dexcom g7 omnipod 5',core)
        self.assertIn('dexcom g7',core)
    def test_raw_monthly_not_destroyed_by_vector_dedup(self):
        x=d.load_inputs(self.root)
        before=len(x['monthly'])
        d.run(self.root)
        after=len(d.load_inputs(self.root)['monthly'])
        self.assertEqual(before,after)
    def test_refuse_cross_run_sha_mismatch(self):
        with closing(sqlite3.connect(self.root/'data/market_intel/cgm_competitive_intelligence_v5.sqlite')) as c:
            c.execute("UPDATE v5_runs SET source_sha256=?",('e'*64,))
            c.commit()
        with self.assertRaisesRegex(ValueError,'hash mismatch'):
            d.load_inputs(self.root)
    def test_no_longitudinal_forecasting_claims(self):
        r=d.run(self.root)
        self.assertEqual(r['manifest']['point_in_time_backtest'],'BLOCKED')
        self.assertEqual(r['manifest']['investment_rating'],'NOT_COMPUTED')
    def test_trend_index_not_sum_of_search_volumes(self):
        r=d.run(self.root)
        grp=r['trends'].loc[r['trends'].group_id=='INDUSTRY_CGM_ANCHORS']
        self.assertTrue(grp.relative_interest_index.between(0,10000).all())
        self.assertTrue(grp.method.str.contains('MEDIAN').all())
    def test_capture_timestamp_future_month_rejected(self):
        x=d.load_inputs(self.root)
        raw=x['monthly'].copy()
        add=raw.iloc[0].copy()
        add['year']=2026;add['month']=12
        raw=pd.concat([raw,pd.DataFrame([add])],ignore_index=True)
        mm,months=d.preprocess_monthly(raw,raw.snapshot_retrieved_at_utc.iloc[0],d.PARAMETERS)
        self.assertNotIn('2026-12',months)

if __name__=='__main__':unittest.main()
