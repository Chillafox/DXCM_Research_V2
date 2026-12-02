import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from research.dynamic_discovery import app_relevance, generic_app_seeds

class TestAppScreening(unittest.TestCase):
    def test_unrelated_apps_excluded(self):
        for name in ["Genuine Honda Accessories", "Parlay Plug : Slip analysis", "City Chat Match"]:
            r=app_relevance({"app_title":name,"description":"Entertainment","genres":["Entertainment"]},"dexcom")
            self.assertEqual(r["relevance"],"EXCLUDE_FROM_CGM_CANDIDATES")
    def test_dexcom_title_is_high_candidate_not_owner_verified(self):
        r=app_relevance({"app_title":"Dexcom G7", "genres":["Medical"]},"dexcom")
        self.assertEqual(r["relevance"],"HIGH_RELEVANCE_CANDIDATE")
        self.assertNotIn("verified_owner",r)
    def test_glucose_logging_remains_review(self):
        r=app_relevance({"app_title":"Blood Sugar Tracker"},"dexcom")
        self.assertEqual(r["relevance"],"REVIEW_RELEVANCE")
    def test_description_only_needs_medical_context(self):
        r=app_relevance({"app_title":"Device Companion", "description":"Works with continuous glucose monitoring", "genres":["Medical"]},"dexcom")
        self.assertEqual(r["relevance"],"REVIEW_RELEVANCE")
    def test_no_competitor_names_in_seeds(self):
        self.assertEqual(generic_app_seeds("dexcom", "continuous glucose monitor"),
                         ["continuous glucose monitor","cgm","dexcom"])
if __name__=='__main__': unittest.main()
