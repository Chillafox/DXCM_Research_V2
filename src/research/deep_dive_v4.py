"""Opt-in (paid) deep dive for VERIFIED candidates only.

No calls by default. Costs are reported AFTER API response; account caps and
request quotas must be managed separately. Paid requests need explicit user action.
"""
from pathlib import Path
import hashlib
import json
import os
import time
from datetime import datetime, timezone

import requests

from .market_intelligence_v4 import normalize, read_verified_entities

ENDPOINT = "https://api.dataforseo.com/v3/dataforseo_labs/google/keyword_suggestions/live"


def planned_seeds(root: Path, max_entities: int = 5) -> list[dict]:
    verified = read_verified_entities(root/"config"/"verified_cgm_entities.csv")
    if verified.empty: return []
    selected = verified.loc[verified["entity_type"].str.lower().isin(["company","brand","product"])]
    seen=set(); plan=[]
    for record in selected.to_dict("records"):
        ent=record["entity_id"]
        if ent in seen: continue
        seen.add(ent)
        plan.append({"entity_id":ent,"seed_keyword":record["alias"],
           "evidence_url":record["official_source_url"],"relation":record["relation_to_focus"]})
        if len(plan)>=max_entities: break
    return plan


def execute_approved_deep_dive(root: Path, *, execute: bool=False,
                               max_new_calls: int=1,
                               max_spend_usd: float=0.20,
                               minimum_seconds_between_calls: int=6) -> dict:
    """Never calls any paid endpoint unless execute=True; never auto-approves candidates.

    max_spend_usd is a post-charge stopping threshold, NOT a transaction-level hard cap.
    """
    plan=planned_seeds(root)
    summary={"mode":"DRY_RUN" if not execute else "LIVE_OPT_IN",
       "planned":plan,"new_calls":0,"reported_cost_usd":0.0,"cached_calls":0,
       "notes":"Each call may incur cost before its price is returned; a true pre-charge hard cap is unavailable."}
    if not execute: return summary
    if not plan: raise ValueError("No verified product/company IDs with independent official evidence; paid calls blocked")
    if not (1<=max_new_calls<=5): raise ValueError("max_new_calls must be 1..5")
    if not 0 < max_spend_usd <= 5: raise ValueError("review requested max_spend_usd")
    try:
        from dotenv import dotenv_values
    except ImportError as exc:
        raise RuntimeError("Install python-dotenv to use paid deep dive") from exc
    env=dotenv_values(root/".env")
    login=env.get("DATAFORSEO_LOGIN") or os.getenv("DATAFORSEO_LOGIN")
    pw=env.get("DATAFORSEO_PASSWORD") or os.getenv("DATAFORSEO_PASSWORD")
    if not login or not pw:raise ValueError("Missing local DataForSEO credentials; do not share them")
    target=root/"data"/"raw"/"dataforseo_deep_dive"
    target.mkdir(parents=True,exist_ok=True)
    for plan_item in plan:
        req=[{"keyword":plan_item["seed_keyword"], "location_code":2840,
              "language_code":"en", "limit":100, "ignore_synonyms":False,
              "order_by":["keyword_info.search_volume,desc"]}]
        request_id=hashlib.sha256(json.dumps({"url":ENDPOINT,"payload":req},sort_keys=True).encode()).hexdigest()[:20]
        path=target/f"deep_dive_{request_id}.json"
        if path.exists():summary["cached_calls"]+=1;continue
        if summary["new_calls"]>=max_new_calls or summary["reported_cost_usd"]>=max_spend_usd:break
        response=requests.post(ENDPOINT,json=req,auth=(login,pw),timeout=90)
        # Preserve non-secret response with status and cost even if task fails.
        api=response.json()
        payload={"retrieved_at_utc":datetime.now(timezone.utc).isoformat(),
                 "source_url":ENDPOINT,"request":req,"response":api,
                 "entity_id":plan_item["entity_id"],"official_identity_evidence":plan_item["evidence_url"]}
        path.write_text(json.dumps(payload,indent=2),encoding="utf-8")
        summary["new_calls"]+=1
        summary["reported_cost_usd"]+=sum(float(t.get("cost") or 0) for t in api.get("tasks") or [])
        if response.status_code != 200 or api.get("status_code") != 20000:
            raise RuntimeError(f"Deep dive response failed HTTP {response.status_code} API {api.get('status_code')}")
        if any(t.get("status_code") != 20000 for t in api.get("tasks") or []):
            raise RuntimeError("Deep dive task failed; response saved for audit")
        if summary["new_calls"]<max_new_calls:
            time.sleep(max(0,minimum_seconds_between_calls))
    return summary
