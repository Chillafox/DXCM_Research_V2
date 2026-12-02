import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from research import crossplatform_evidence_v1 as x
import sqlite3
import pandas as pd

def fixture(root):
    b=root/'data'/'market_intel';b.mkdir(parents=True)
    sha='a'*64
    entities=[('DEXCOM_G7','Dexcom G7','DEXCOM','CGM_SENSOR','SUBJECT'),
              ('DEXCOM_G6','Dexcom G6','DEXCOM','CGM_SENSOR','SUBJECT'),
              ('ABBOTT_LIBRE3','FreeStyle Libre 3','ABBOTT','CGM_SENSOR','DIRECT_CGM_RIVAL'),
              ('OMNIPOD','Omnipod 5','INSULET','AID_SYSTEM','COMPLEMENT_AID')]
    with sqlite3.connect(b/'cgm_competitive_intelligence_v5.sqlite') as c:
        pd.DataFrame([{'analysis_id':'v5sample','source_sha256':sha}]).to_sql('v5_runs',c,index=False)
        pd.DataFrame([{'analysis_id':'v5sample','entity_id':i,'entity_name':n,'parent_company_id':p,
                       'product_category':cat,'entity_type':'PRODUCT','role_vs_dxcm':role} for i,n,p,cat,role in entities]).to_sql('v5_entities',c,index=False)
    months=pd.period_range('2025-11',periods=12,freq='M')
    records=[]
    for j,m in enumerate(months):
        for seed,bval in [('cgm',100),('cgm sensor',120)]:
            records.append({'analysis_id':'v6sample','group_id':'INDUSTRY_CGM_ANCHORS',
              'query_norm':seed,'period':str(m),'indexed_interest':100*(bval+j)/bval})
    with sqlite3.connect(b/'cgm_demand_timeseries_v6.sqlite') as c:
        pd.DataFrame([{'analysis_id':'v6sample','v5_analysis_id':'v5sample','v4_source_sha256':sha,
                       'created_at_utc':'2026-11-16T00:00:00Z'}]).to_sql('v6_runs',c,index=False)
        pd.DataFrame([{'analysis_id':'v6sample','gate':'fixture_lineage','pass':1}]).to_sql('v6_quality_gates',c,index=False)
        pd.DataFrame([{'analysis_id':'v6sample','group_id':'PRODUCT_'+i,'observed_queries':count} for i,count in [('DEXCOM_G7',79),('DEXCOM_G6',201),('ABBOTT_LIBRE3',71)]]).to_sql('v6_group_coverage',c,index=False)
        pd.DataFrame([{'analysis_id':'v6sample','group_id':'INDUSTRY_CGM_ANCHORS','query_norm':q} for q in ['cgm','cgm sensor']]).to_sql('v6_selected_queries',c,index=False)
        pd.DataFrame(records).to_sql('v6_query_months',c,index=False)


class TestCrossplatform(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        fixture(self.root)
    def tearDown(self):self.temp.cleanup()
    def test_source_lineage_and_discovery_no_manual_brand_rank(self):
        inp=x.load_verified_targets(self.root,5)
        self.assertIn('Dexcom G7',set(inp['targets'].query_seed))
        self.assertIn('FreeStyle Libre 3',set(inp['targets'].query_seed))
        self.assertNotIn('Omnipod 5',set(inp['targets'].query_seed))
    def test_no_network_default_no_data_fabrication(self):
        def fail(*args,**kwargs):raise RuntimeError('unexpected network request')
        r=x.run(self.root,x.Settings(),transport=fail)
        self.assertTrue(r['observations'].empty)
        self.assertEqual(r['manifest']['evidence_rows'],0)
        self.assertEqual(r['manifest']['data_status'],'NO_EXTERNAL_EVIDENCE_CAPTURED')
        self.assertEqual(r['manifest']['point_in_time_forecast'],'BLOCKED')
        self.assertTrue(r['gates']['pass'].all())
        self.assertEqual(r['manifest']['actual_provider_cost_usd_this_run'],0.0)
    def test_repeat_offline_idempotent(self):
        self.assertFalse(x.run(self.root)['already_existing'])
        self.assertTrue(x.run(self.root)['already_existing'])
    def test_apple_live_parsing_does_not_claim_downloads(self):
        def fake(method,url,params=None,payload=None,auth=None,timeout=None):
            self.assertEqual(method,'GET');self.assertEqual(url,x.APPLE)
            return {'resultCount':2,'results':[{'wrapperType':'track','kind':'software','trackId':123,
               'trackName':params['term']+' App','artistName':'Unverified Publisher','averageUserRating':4.0,'userRatingCount':45},
              {'trackId':124,'trackName':'Unrelated Title','artistName':'Random Publisher','kind':'software'}]}
        r=x.run(self.root,x.Settings(run_apple=True,max_products=2),transport=fake)
        self.assertEqual(len(r['observations']),4)
        self.assertTrue(r['observations'].installs_reported.isna().all())
        self.assertTrue(r['observations'].identity_status.eq('UNVERIFIED_PUBLISHER_OR_CHANNEL').all())
        self.assertEqual(r['observations'].keyword_match.sum(),2)
        self.assertEqual(r['manifest']['data_status'],'EVIDENCE_CAPTURED_REVIEW_REQUIRED')
    def test_cache_avoids_duplicate_live_fetch(self):
        calls=[]
        def fake(method,url,params=None,payload=None,auth=None,timeout=None):
            calls.append(1);return {'results':[]}
        x.run(self.root,x.Settings(run_apple=True,max_products=1),transport=fake)
        x.run(self.root,x.Settings(run_apple=True,max_products=1),transport=fake)
        self.assertEqual(len(calls),1)
    def test_paid_api_must_be_explicitly_authorized(self):
        with self.assertRaises(PermissionError):
            x.run(self.root,x.Settings(run_google_play_paid=True))
    def test_paid_authorized_only_one_request(self):
        def fake(method,url,params=None,payload=None,auth=None,timeout=None):
            if url!=x.GOOGLE_PLAY:raise RuntimeError('unexpected provider')
            return {'status_code':20000,'cost':0.0006,'tasks':[{'status_code':20000,'result':[{'items':[{'app_id':'com.example','item':{'app_id':'com.example','title':'Dexcom G7','developer':'Review only','rating':{'value':3.0},'installs':'1,000+'}}]}]}]}
        # In memory only; never write fake credentials to user-facing project artifacts.
        old=x._load_secret
        x._load_secret=lambda r,name:'test_not_a_real_secret'
        try:
            r=x.run(self.root,x.Settings(run_google_play_paid=True,paid_confirmation='AUTHORIZE_ONE_GOOGLE_PLAY_PAID_REQUEST',max_products=1),transport=fake)
        finally:
            x._load_secret=old
        self.assertEqual(r['manifest']['actual_provider_cost_usd_this_run'],0.0006)
        self.assertEqual(r['observations'].iloc[0].installs_reported,'1,000+')
        self.assertEqual(r['observations'].iloc[0].marketing_status,'PAID_OR_ORGANIC_UNKNOWN')
    def test_leave_one_out_anchor_exists(self):
        inp=x.load_verified_targets(self.root)
        loo=x.industry_leave_one_out(inp['query_months'],inp['selected_queries'])
        self.assertFalse(loo.empty)
        self.assertTrue(loo.removed_query.eq('[FULL_COHORT]').any())
        self.assertEqual(loo.anchor_count.max(),len(loo)-1)
    def test_youtube_parsing_no_ad_impressions(self):
        record={'seed':'Dexcom G7','request_params':{'entity_id':'DXCM_G7'},
                'retrieved_at_utc':'2026-11-16T00:00:00+00:00','response_sha256':'abc',
                'response':{'items':[{'id':'y123','snippet':{'title':'Dexcom G7 review','channelTitle':'Reviewer','publishedAt':'2026-10-01T00:00:00Z'},'statistics':{'viewCount':'2500','likeCount':'12'}}]}}
        rows=x.parse_youtube(record)
        out=x.screen_observations(rows)
        self.assertEqual(len(out),1)
        self.assertEqual(out.views.iloc[0],'2500')
        self.assertEqual(out.demand_proxy_status.iloc[0],'CATALOG_OR_ENGAGEMENT_ONLY_NOT_DEVICE_ADOPTION')
    def test_tampered_cache_detected(self):
        conf=x.Settings(run_apple=True,max_products=1)
        x.run(self.root,conf,transport=lambda *a,**kw:{'results':[]})
        files=list((self.root/'data'/'raw'/'market_intel'/'module03e').rglob('APPLE_*.json'))
        self.assertTrue(files)
        import json
        d=json.loads(files[0].read_text());d['response']['results'].append({'trackId':123})
        files[0].write_text(json.dumps(d))
        with self.assertRaisesRegex(ValueError,'hash mismatch'):
            x.run(self.root,conf,transport=lambda *a,**kw: {'results':[]})

if __name__=='__main__':unittest.main()
