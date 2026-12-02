import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from research.dynamic_discovery import (entity_key, normalized_text, counterpart_from_comparison,
    intent_class, group_candidates, parse_autocomplete, parse_keyword_ideas, Config, run_pipeline)


class TestDynamic(unittest.TestCase):
    def test_alias_same_product(self):
        for term in ["Simplera", "Simplera CGM", "Simplera sensor", "Simplera continuous glucose monitor"]:
            self.assertEqual(entity_key(term), "simplera")
    def test_distinct_model_variant(self):
        self.assertNotEqual(entity_key("Libre 3"), entity_key("Libre 3 Plus"))
        self.assertNotEqual(entity_key("Simplera"), entity_key("Simplera Sync"))
    def test_comparison(self):
        self.assertEqual(counterpart_from_comparison("Dexcom vs Simplera CGM", "dexcom"), "simplera")
        self.assertEqual(counterpart_from_comparison("Simplera versus dexcom", "dexcom"), "simplera")
        self.assertIsNone(counterpart_from_comparison("dexcom vs dexcom", "dexcom"))
    def test_query_intents(self):
        self.assertEqual(intent_class("dexcom vs simplera"),"comparison")
        self.assertEqual(intent_class("how much does a cgm cost"),"purchase_access")
    def test_group_no_arbitrary_rank(self):
        queries=[{"query":"dexcom vs simplera", "source":"paid_suggestions"},
                 {"query":"dexcom vs simplera cgm", "source":"paid_suggestions"},
                 {"query":"dexcom vs libre 3", "source":"paid_suggestions"},
                 {"query":"dexcom vs libre 3 plus", "source":"paid_suggestions"}]
        groups=group_candidates(queries,"dexcom")
        self.assertEqual({g["candidate_key"] for g in groups},{"simplera","libre 3","libre 3 plus"})
        self.assertEqual(next(g["query_variants"] for g in groups if g["candidate_key"]=="simplera"), 2)
        self.assertTrue(all(g["status"]=="PENDING_PRODUCT_AND_OWNER_VERIFICATION" for g in groups))
    def test_parse_keyword_volumes_source_not_sum(self):
        p={"tasks":[{"result":[{"keyword":"simplera cgm","search_volume":900,
             "monthly_searches":[{"year":2026,"month":10,"search_volume":1100}]}]}]}
        rows=parse_keyword_ideas(p,"2026-11-11T00:00:00Z")
        self.assertEqual(rows[0]["unit"], "estimated_monthly_searches")
        self.assertEqual(rows[0]["monthly_searches"][0]["search_volume"],1100)
    def test_parse_autocomplete_no_volume(self):
        p={"tasks":[{"result":[{"items":[{"type":"autocomplete","suggestion":"dexcom vs simplera"}]}]}]}
        rows=parse_autocomplete(p,"2026-11-11T00:00:00Z")
        self.assertIsNone(rows[0]["search_volume_estimate"])
    def test_default_no_search_does_not_claim_demand(self):
        class Stub:
            def get(self,*args,**kwargs):
                class Response:
                    def raise_for_status(self): return None
                    def json(self):return {"resultCount":1,"results":[{"trackId":42,"trackName":"CGM Sample", "artistName":"Example Company", "averageUserRating":4.5,"userRatingCount":100}]}
                return Response()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            summary=run_pipeline(root, Config(allow_paid_search=False, allow_apple_search=True), session=Stub())
            self.assertEqual(summary["status"],"SEARCH_EVIDENCE_BLOCKED")
            self.assertEqual(summary["candidate_groups"],0)
            db = sqlite3.connect(root / "data/market_intel/cgm_intelligence.sqlite")
            try:
                self.assertIsNone(db.execute("SELECT install_bucket FROM apps").fetchone()[0])
            finally:
                db.close()
    def test_source_derived_candidates_not_hardcoded_competitors(self):
        p={"tasks":[{"result":[{"keyword":"dexcom vs simplera cgm","search_volume":100},
                                   {"keyword":"dexcom vs omnipod","search_volume":200}]}]}
        obs=parse_keyword_ideas(p,"2026-11-11T00:00:00Z")
        groups=group_candidates(obs, "dexcom")
        self.assertEqual({g["candidate_key"] for g in groups},{"simplera","omnipod"})
        # Omnipod's product relationship must be verified, never assumed a direct CGM competitor.
        self.assertTrue(all(g["status"]=="PENDING_PRODUCT_AND_OWNER_VERIFICATION" for g in groups))

if __name__ == "__main__": unittest.main()
