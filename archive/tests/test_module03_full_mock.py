import json
import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from research.dynamic_discovery import Config, run_pipeline

class MockSession:
    def post(self, url, json, auth, timeout):
        class R:
            def raise_for_status(self):pass
            def json(self):
                if "autocomplete" in url:
                    return {"status_code":20000,"tasks":[{"status_code":20000,"result":[{"items":[
                        {"type":"autocomplete","suggestion":"dexcom vs simplera"},
                        {"type":"autocomplete","suggestion":"dexcom vs simplera cgm"},
                        {"type":"autocomplete","suggestion":"dexcom vs libre 3 plus"}]}]}]}
                return {"status_code":20000,"tasks":[{"status_code":20000,"result":[
                    {"keyword":"simplera cgm","search_volume":1400,"monthly_searches":[]},
                    {"keyword":"dexcom vs libre 3","search_volume":300,"monthly_searches":[]},
                    {"keyword":"dexcom vs simplera","search_volume":200,"monthly_searches":[]}]}]}
        return R()
    def get(self,url,params,timeout):
        class R:
            def raise_for_status(self):pass
            def json(self):return {"results":[{"trackId":899,"trackName":"Medical App", "artistName":"Not Verified", "averageUserRating":4.2,"userRatingCount":140}]}
        return R()

class TestMockLive(unittest.TestCase):
    def test_end_to_end_provider_mock(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            with patch.dict(os.environ,{"DATAFORSEO_LOGIN":"sample","DATAFORSEO_PASSWORD":"not-real"}):
                result=run_pipeline(root,Config(allow_paid_search=True, max_autocomplete_calls=1),session=MockSession())
                self.assertEqual(result["status"],"DISCOVERY_READY_REVIEW_REQUIRED")
                self.assertGreater(result["keyword_observations"],0)
                db=sqlite3.connect(root/"data/market_intel/cgm_intelligence.sqlite")
                got=db.execute('select candidate_key,status from candidates').fetchall()
                self.assertIn(('simplera','PENDING_PRODUCT_AND_OWNER_VERIFICATION'),got)
                self.assertIn(('libre 3','PENDING_PRODUCT_AND_OWNER_VERIFICATION'),got)
                self.assertIn(('libre 3 plus','PENDING_PRODUCT_AND_OWNER_VERIFICATION'),got)
                self.assertEqual(db.execute('select sum(ownership_verified) from apps').fetchone()[0],0)
                self.assertGreater(db.execute('select count(*) from snapshots').fetchone()[0],0)
                db.close()

if __name__=='__main__':unittest.main()
