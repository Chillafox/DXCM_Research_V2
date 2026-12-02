"""Mocked Google Ads official REST regression tests; no Google account required."""
import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))

from research.google_ads_keyword_adapter import (
    GoogleAdsKeywordAdapter, GoogleAdsAPIError, GoogleAdsConfigError,
    parse_google_ads_ideas, google_ads_env_ready,
)
from research.dynamic_discovery import Config, run_pipeline

P1={"results":[
    {"text":"simplera", "closeVariants":["Simplera CGM","Simplera sensor"],
     "keywordIdeaMetrics":{"avgMonthlySearches":"1400","monthlySearchVolumes":[
         {"year":2026,"month":"SEPTEMBER","monthlySearches":"1500"},
         {"year":2026,"month":"OCTOBER","monthlySearches":"1600"}]}},
    {"text":"dexcom vs libre 3 plus", "closeVariants":[],"keywordIdeaMetrics":{"avgMonthlySearches":"390"}},
    {"text":"libre 3", "keywordIdeaMetrics":{"avgMonthlySearches":"7200"}},
    {"text":"libre 3 plus", "keywordIdeaMetrics":{"avgMonthlySearches":"4300"}},
],"nextPageToken":"test_page_2"}
P2={"results":[{"text":"dexcom vs omnipod", "keywordIdeaMetrics":{"avgMonthlySearches":"700"}}],
    "totalSize":"5"}

class Response:
    def __init__(self, payload, status=200): self.payload=payload; self.status_code=status
    def json(self): return self.payload

class Session:
    def __init__(self, responses): self.responses=list(responses); self.calls=[]
    def post(self,url,headers=None,json=None,timeout=None):
        self.calls.append((url,headers,json))
        if not self.responses: raise AssertionError("Unexpected Google API call")
        return self.responses.pop(0)

class FakeAdapter:
    def fetch(self,**kwargs):
        return {"payloads":[P1,P2], "retrieved_at":"2026-11-11T20:00:00+00:00",
                "cache_hit":False,"seed_terms":["continuous glucose monitor","dexcom"],"pages":2}

class TestAdsAdapter(unittest.TestCase):
    def test_parse_canonical_and_monthly(self):
        rows, variants, monthly=parse_google_ads_ideas(P1,"2026-11-11T20:00:00+00:00")
        core=[x for x in rows if x['source']=='google_ads_keyword_ideas']
        assert len(core)==4 and len(variants)==2 and len(monthly)==2
        assert sum(x['search_volume_estimate'] or 0 for x in rows)==13290
        assert all(x['search_volume_estimate'] is None for x in rows if x['source']=='google_ads_close_variant')
        assert monthly[0]['month_label']=='2026-09'

    def test_seed_has_no_hardcoded_competitors(self):
        seeds=GoogleAdsKeywordAdapter.build_seeds('dexcom','continuous glucose monitor')
        assert 'abbott' not in str(seeds).lower() and 'medtronic' not in str(seeds).lower()
        assert any('dexcom' in s for s in seeds)

    def test_two_pages_and_cache(self):
        with tempfile.TemporaryDirectory() as d:
            session=Session([Response(P1),Response(P2)])
            adapter=GoogleAdsKeywordAdapter(Path(d),session=session,token_supplier=lambda:'dummy-test-token', customer_id='1234567890')
            first=adapter.fetch(focus='dexcom',topic='continuous glucose monitor',page_size=10,max_pages=2)
            assert first['pages']==2 and not first['cache_hit']
            assert 'pageToken' not in session.calls[0][2]
            assert session.calls[1][2]['pageToken']=='test_page_2'
            assert 'keywordSeed' in session.calls[0][2]
            assert '/v26/' in session.calls[0][0]
            second=adapter.fetch(focus='dexcom',topic='continuous glucose monitor',page_size=10,max_pages=2)
            assert second['cache_hit'] and second['retrieved_at']==first['retrieved_at']
            assert len(session.calls)==2
            assert 'dummy-test-token' not in str(second)

    def test_access_denied_no_bearer_leak(self):
        session=Session([Response({'error':{'status':'PERMISSION_DENIED'}},403)])
        with tempfile.TemporaryDirectory() as d:
            adapter=GoogleAdsKeywordAdapter(Path(d),session=session,token_supplier=lambda:'my-secret-token',customer_id='1234567890')
            with self.assertRaises(GoogleAdsAPIError) as cm:
                adapter.fetch(focus='dexcom',topic='cgm',max_pages=1)
            assert 'PERMISSION_DENIED' in str(cm.exception)
            assert 'my-secret-token' not in str(cm.exception)

    def test_missing_customer_id_is_not_silently_accepted(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(GoogleAdsConfigError):
                GoogleAdsKeywordAdapter(Path(d),customer_id='bad')

    def test_pipeline_uses_real_observations_only(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            cfg=Config(search_provider='google_ads',allow_apple_search=False)
            out=run_pipeline(root,cfg,google_ads_adapter=FakeAdapter())
            assert out['status']=='DISCOVERY_READY_REVIEW_REQUIRED', out
            assert out['canonical_keyword_rows']==5
            assert out['close_variant_links']==2
            assert out['monthly_estimate_rows']==2
            assert out['score_status']=='NOT_COMPUTED_ENTITY_AND_VOLUME_VALIDATION_REQUIRED'
            db=sqlite3.connect(root/'data/market_intel/cgm_intelligence.sqlite')
            assert db.execute('select count(*) from keyword_close_variants').fetchone()[0]==2
            assert db.execute('select count(*) from keyword_monthly_estimates').fetchone()[0]==2
            variants=db.execute("select volume_estimate from keywords where source='google_ads_close_variant'").fetchall()
            assert all(v[0] is None for v in variants)
            keys={x[0] for x in db.execute('select candidate_key from candidates')}
            assert 'libre 3' in keys and 'libre 3 plus' in keys
            assert 'simplera' in keys
            assert db.execute('select count(*) from snapshots').fetchone()[0]==2
            db.close()

    def test_disabled_never_contacts_google(self):
        with tempfile.TemporaryDirectory() as d:
            out=run_pipeline(Path(d),Config(search_provider='disabled',allow_apple_search=False))
            assert out['status']=='SEARCH_EVIDENCE_BLOCKED'
            assert out['keyword_observations']==0

if __name__=='__main__':
    unittest.main()

