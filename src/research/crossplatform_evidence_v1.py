"""03E: Cross-platform *evidence collection*, not an adoption or investment score.

Inputs: latest aligned V5/V6 real analyses. Sources are independent public catalog
APIs and separately authorized DataForSEO Google Play data. All network operations
are opt-in, small-batch, and cached by UTC day + request fingerprint.

Never asserts that app ratings = installs, video views = ad impressions, or
keyword searches = product units. No synthetic evidence enters output tables.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

import pandas as pd
import requests

VERSION = "03E.1.0"
APPLE = "https://itunes.apple.com/search"
YOUTUBE_SEARCH = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEOS = "https://www.googleapis.com/youtube/v3/videos"
GOOGLE_PLAY = "https://api.dataforseo.com/v3/app_data/google/app_listings/search/live"
ALLOW_CATEGORIES = {"CGM_SENSOR", "IMPLANTABLE_CGM", "OTC_CGM"}


@dataclass(frozen=True)
class Settings:
    run_apple: bool = False
    run_youtube: bool = False
    run_google_play_paid: bool = False
    paid_confirmation: str = ""
    max_products: int = 8     # stratified verified-product pilot, not universe coverage
    apple_limit: int = 100
    youtube_limit: int = 20
    google_play_limit: int = 20
    max_paid_tasks: int = 1
    request_timeout: int = 40


def _utc():
    return datetime.now(timezone.utc).isoformat()


def _sha_bytes(b: bytes):
    return hashlib.sha256(b).hexdigest()


def _hash_obj(obj):
    return _sha_bytes(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())


def _table(conn, name, where=None, params=()):
    q = 'SELECT * FROM "' + name + '"'
    if where:
        q += ' WHERE ' + where
    return pd.read_sql_query(q, conn, params=params)


def load_verified_targets(root: Path, max_products=8):
    """Load source-curated entity registry; do not silently choose a new V5 run.

    V6 latest selected run must reference exactly the V5 analysis and V4 hash.
    """
    base = Path(root) / "data" / "market_intel"
    p5, p6 = base / "cgm_competitive_intelligence_v5.sqlite", base / "cgm_demand_timeseries_v6.sqlite"
    if not p5.is_file() or not p6.is_file():
        raise FileNotFoundError("Run Module 03C and 03D before Module 03E")
    with closing(sqlite3.connect(p6)) as c:
        r6 = _table(c, "v6_runs").sort_values("created_at_utc").tail(1)
        if r6.empty:
            raise ValueError("No V6 analysis present")
        v6 = r6.iloc[0].to_dict()
        gates6 = _table(c, "v6_quality_gates", "analysis_id=?", (v6["analysis_id"],))
        if gates6.empty or not gates6["pass"].astype(bool).all():
            raise ValueError("V6 quality gates not all PASS")
        q6 = _table(c, "v6_query_months", "analysis_id=?", (v6["analysis_id"],))
        selected6 = _table(c, "v6_selected_queries", "analysis_id=?", (v6["analysis_id"],))
    with closing(sqlite3.connect(p5)) as c:
        r5 = _table(c, "v5_runs", "analysis_id=?", (v6["v5_analysis_id"],))
        if len(r5) != 1:
            raise ValueError("V5 parent ID missing")
        v5 = r5.iloc[0].to_dict()
        entities = _table(c, "v5_entities", "analysis_id=?", (v5["analysis_id"],))
        # V5 entities are source-curated; not measured consumer demand.
    if v5["source_sha256"] != v6["v4_source_sha256"]:
        raise ValueError("V4/V5/V6 source hash mismatch")
    allowed = entities.loc[
        (entities.entity_type == "PRODUCT") &
        (entities.product_category.isin(ALLOW_CATEGORIES)) &
        (entities.role_vs_dxcm.isin(["SUBJECT", "DIRECT_CGM_RIVAL", "SUBJECT_ADJACENT"]))
    ].copy()
    # Dynamic selection: prioritize V6 eligible product query coverage; never rank by pre-chosen brand.
    # No implicit treatment of absence as zero demand.
    if max_products < 1:
        raise ValueError("max_products must be positive")
    counts = {}
    with closing(sqlite3.connect(p6)) as c:
        cover = _table(c, "v6_group_coverage", "analysis_id=?", (v6["analysis_id"],))
    for _, row in cover.iterrows():
        if str(row.group_id).startswith("PRODUCT_"):
            counts[str(row.group_id)[8:]] = int(row.observed_queries)
    allowed["previous_sample_mentions"] = allowed.entity_id.map(counts).fillna(0).astype(int)
    allowed = allowed.sort_values(["previous_sample_mentions", "entity_name", "entity_id"], ascending=[False, True, True])
    # Stratified coverage: prevent a purely high-volume sample from making emerging,
    # zero-observation and implantable/OTC products permanently invisible.
    # Evidence coverage counts are *collection priority only*, never market ranks.
    if max_products >= 5 and len(allowed) > max_products:
        high_slots=max_products-3
        chosen_ids=list(allowed.head(high_slots).entity_id)
        def reserve(category=None, low_sample=False):
            remaining=allowed.loc[~allowed.entity_id.isin(chosen_ids)]
            if category is not None:
                remaining=remaining.loc[remaining.product_category==category]
            if low_sample:
                remaining=remaining.sort_values(["previous_sample_mentions", "entity_name"],ascending=[True,True])
            if not remaining.empty and len(chosen_ids)<max_products:
                chosen_ids.append(remaining.iloc[0].entity_id)
        reserve("IMPLANTABLE_CGM")
        reserve("OTC_CGM")
        reserve(low_sample=True)
        for eid in allowed.entity_id:
            if len(chosen_ids)>=max_products:break
            if eid not in chosen_ids: chosen_ids.append(eid)
        allowed=allowed.loc[allowed.entity_id.isin(chosen_ids)]
    else:
        allowed=allowed.head(max_products)
    targets = allowed[["entity_id", "entity_name", "parent_company_id", "product_category", "role_vs_dxcm", "previous_sample_mentions"]].rename(columns={"entity_name": "query_seed"}).reset_index(drop=True)
    return {"v5": v5, "v6": v6, "targets": targets, "query_months": q6, "selected_queries": selected6, "eligible_products_total": len(entities.loc[(entities.entity_type == "PRODUCT") & entities.product_category.isin(ALLOW_CATEGORIES) & entities.role_vs_dxcm.isin(["SUBJECT", "DIRECT_CGM_RIVAL", "SUBJECT_ADJACENT"])])}


def industry_leave_one_out(query_months: pd.DataFrame, selected: pd.DataFrame):
    """Diagnose leverage of each generic anchor in the 03D industry benchmark."""
    cols = ["removed_query", "anchor_count", "previous_3m_index", "current_3m_index", "recent_3m_change_pct"]
    s = selected.loc[selected.group_id == "INDUSTRY_CGM_ANCHORS", "query_norm"].drop_duplicates().tolist()
    if not s:
        return pd.DataFrame(columns=cols)
    q = query_months.loc[(query_months.group_id == "INDUSTRY_CGM_ANCHORS") & query_months.query_norm.isin(s)].copy()
    if q.empty:
        return pd.DataFrame(columns=cols)
    q["indexed_interest"] = pd.to_numeric(q.indexed_interest, errors="coerce")
    rows=[]
    for removed in [None]+s:
        remaining=[x for x in s if x!=removed]
        if not remaining:
            continue
        t=q.loc[q.query_norm.isin(remaining)].groupby("period").indexed_interest.median().sort_index()
        if len(t)<6:
            change=None; prev=None; cur=None
        else:
            prev=float(t.iloc[-6:-3].mean()); cur=float(t.iloc[-3:].mean())
            change=100*(cur/prev-1) if prev>0 else None
        rows.append({"removed_query":removed if removed is not None else "[FULL_COHORT]", "anchor_count":len(remaining),
                    "previous_3m_index":prev, "current_3m_index":cur, "recent_3m_change_pct":change})
    return pd.DataFrame(rows, columns=cols)


def _request_cache(root, provider, seed, method, endpoint, request_params, execute:Callable[[], dict], allow_network:bool):
    """Cached by day, explicit network toggle, SHA256 and timestamp evidence."""
    meta={"provider":provider,"seed":str(seed),"method":method,"endpoint":endpoint,"request_params":request_params}
    key=_hash_obj(meta)[:18]
    day=datetime.now(timezone.utc).strftime("%Y-%m-%d")
    folder=Path(root)/"data"/"raw"/"market_intel"/"module03e"/day
    file=folder/f"{provider}_{key}.json"
    if file.exists():
        recorded=json.loads(file.read_text(encoding="utf8"))
        if _hash_obj(recorded["response"]) != recorded["response_sha256"]:
            raise ValueError("Cached source evidence hash mismatch")
        return recorded, "CACHED"
    if not allow_network:
        return None,"DISABLED_NO_NETWORK"
    response=execute()  # Actual HTTP request; network must have been approved by caller.
    if not isinstance(response,dict):
        raise TypeError("Expected JSON response object")
    record={**meta,"retrieved_at_utc":_utc(),"response":response,"response_sha256":_hash_obj(response)}
    folder.mkdir(parents=True,exist_ok=True)
    file.write_text(json.dumps(record,indent=2,ensure_ascii=False),encoding="utf8")
    return record,"LIVE"


def _http_json(method, url, params=None, payload=None, auth=None, timeout=40):
    r=requests.request(method,url,params=params,json=payload,auth=auth,timeout=timeout)
    r.raise_for_status()
    return r.json()


def parse_apple(record):
    rows=[]
    for d in record["response"].get("results") or []:
        if d.get("wrapperType") not in (None,"software") and d.get("kind") != "software":
            continue
        if d.get("trackId") is None:continue
        rows.append({"source":"APPLE_APP_STORE", "entity_id":record["request_params"].get("entity_id"),
                     "seed":record["seed"], "observed_id":str(d.get("trackId")),
                     "title":d.get("trackName"),"publisher":d.get("artistName"),
                     "observed_at_utc":record["retrieved_at_utc"],"rating":d.get("averageUserRating"),
                     "rating_count":d.get("userRatingCount"),"installs_reported":None,
                     "views":None,"likes":None,"published_at":None,
                     "reference_url":d.get("trackViewUrl"),"evidence_hash":record["response_sha256"]})
    return rows


def parse_youtube(record):
    rows=[]
    for d in record["response"].get("items") or []:
        vid=str(d.get("id") or "")
        if not vid or not d.get("snippet"):continue
        sn=d["snippet"]; st=d.get("statistics") or {}
        rows.append({"source":"YOUTUBE_PUBLIC_VIDEO","entity_id":record["request_params"].get("entity_id"),
                     "seed":record["seed"],"observed_id":vid,"title":sn.get("title"),
                     "publisher":sn.get("channelTitle"),"observed_at_utc":record["retrieved_at_utc"],
                     "rating":None,"rating_count":None,"installs_reported":None,
                     "views":st.get("viewCount"),"likes":st.get("likeCount"),
                     "published_at":sn.get("publishedAt"),
                     "reference_url":"https://www.youtube.com/watch?v="+vid,"evidence_hash":record["response_sha256"]})
    return rows


def parse_google_play(record):
    rows=[]
    for task in record["response"].get("tasks") or []:
        for result in task.get("result") or []:
            for raw in result.get("items") or []:
                d=raw.get("item") or {}
                app_id=d.get("app_id") or raw.get("app_id")
                if not app_id:continue
                rating=d.get("rating") or {}
                rows.append({"source":"GOOGLE_PLAY_DATAFORSEO","entity_id":record["request_params"].get("entity_id"),
                    "seed":record["seed"],"observed_id":str(app_id),"title":d.get("title"),
                    "publisher":d.get("developer"),"observed_at_utc":record["retrieved_at_utc"],
                    "rating":rating.get("value") if isinstance(rating,dict) else None,
                    "rating_count":d.get("reviews_count"),"installs_reported":d.get("installs"),
                    "views":None,"likes":None,"published_at":None,
                    "reference_url":d.get("url"),"evidence_hash":record["response_sha256"]})
    return rows


def screen_observations(rows):
    """Search placement is NOT proof of product ownership or adoption."""
    cols=["source","entity_id","seed","observed_id","title","publisher","observed_at_utc","rating","rating_count","installs_reported","views","likes","published_at","reference_url","evidence_hash","keyword_match","identity_status","marketing_status","demand_proxy_status"]
    df=pd.DataFrame(rows,columns=cols[:-4]);
    if df.empty:
        for c in cols[len(df.columns):]:df[c]=pd.Series(dtype="object")
        return df[cols]
    match=[]
    for _,r in df.iterrows():
        seed=re.sub(r"\s+"," ",str(r.seed or "").casefold()).strip()
        title=re.sub(r"\s+"," ",str(r.title or "").casefold()).strip()
        match.append(bool(seed and re.search(r"(?<!\w)"+re.escape(seed)+r"(?!\w)",title)))
    df["keyword_match"]=match
    df["identity_status"]="UNVERIFIED_PUBLISHER_OR_CHANNEL"
    df["marketing_status"]="PAID_OR_ORGANIC_UNKNOWN"
    df["demand_proxy_status"]="CATALOG_OR_ENGAGEMENT_ONLY_NOT_DEVICE_ADOPTION"
    df=df.drop_duplicates(["source","entity_id","observed_id"],keep="first")
    return df[cols]


def _load_secret(root,name):
    # Use dotenv only if available, never print secrets. Environment variables override .env.
    v=os.environ.get(name)
    if v:return v.strip()
    try:
        from dotenv import dotenv_values
        return str(dotenv_values(Path(root)/".env").get(name) or "").strip()
    except ImportError:
        return ""


def collect(root:Path, settings:Settings, transport:Callable=_http_json):
    """Execute bounded optional public catalog lookups; no hidden paid requests."""
    root=Path(root)
    sources=load_verified_targets(root,settings.max_products)
    targets=sources["targets"]
    if settings.run_google_play_paid:
        if settings.paid_confirmation != "AUTHORIZE_ONE_GOOGLE_PLAY_PAID_REQUEST" or settings.max_paid_tasks != 1:
            raise PermissionError("Paid Google Play requires exact confirmation and max_paid_tasks=1")
    obs=[]; audit=[]; costs=0.0
    yt_key=_load_secret(root,"YOUTUBE_API_KEY") if settings.run_youtube else ""
    df_login=_load_secret(root,"DATAFORSEO_LOGIN") if settings.run_google_play_paid else ""
    df_password=_load_secret(root,"DATAFORSEO_PASSWORD") if settings.run_google_play_paid else ""
    if settings.run_youtube and not yt_key:raise ValueError("Missing YOUTUBE_API_KEY in local .env")
    if settings.run_google_play_paid and not (df_login and df_password):raise ValueError("Missing DataForSEO API credentials")
    if not 1 <= settings.apple_limit <= 200 or not 1 <= settings.youtube_limit <= 50 or not 1 <= settings.google_play_limit <= 1000:
        raise ValueError("API request limits invalid")
    for _,target in targets.iterrows():
        seed=str(target.query_seed)
        entity_id=str(target.entity_id)
        apple_params={"entity_id":entity_id,"term":seed,"media":"software","entity":"software","country":"us","limit":settings.apple_limit}
        rec,stat=_request_cache(root,"APPLE",seed,"GET",APPLE,apple_params,
            lambda p=apple_params:transport("GET",APPLE,params={k:v for k,v in p.items() if k!="entity_id"},timeout=settings.request_timeout),settings.run_apple)
        audit.append({"provider":"APPLE_APP_STORE","entity_id":entity_id,"seed":seed,"status":stat,"returned":len(rec["response"].get("results") or []) if rec else 0,"provider_cost_usd":0.0})
        if rec:obs+=parse_apple(rec)
        yt_params={"entity_id":entity_id,"q":seed+" continuous glucose monitor", "type":"video","part":"snippet","maxResults":settings.youtube_limit,"regionCode":"US","relevanceLanguage":"en"}
        def youtube_fetch(p=yt_params):
            search=transport("GET",YOUTUBE_SEARCH,params={k:v for k,v in p.items() if k!="entity_id"}|{"key":yt_key},timeout=settings.request_timeout)
            ids=[(i.get("id") or {}).get("videoId") for i in search.get("items") or []]
            ids=[x for x in ids if x]
            if not ids:return {"items":[]}
            details=transport("GET",YOUTUBE_VIDEOS,params={"part":"snippet,statistics","id":",".join(ids),"key":yt_key},timeout=settings.request_timeout)
            return {"items":details.get("items") or [],"search_total_estimate":(search.get("pageInfo") or {}).get("totalResults")}
        rec,stat=_request_cache(root,"YOUTUBE",seed,"GET",YOUTUBE_SEARCH+" + videos.list",yt_params,youtube_fetch,settings.run_youtube)
        audit.append({"provider":"YOUTUBE_PUBLIC_VIDEO","entity_id":entity_id,"seed":seed,"status":stat,"returned":len(rec["response"].get("items") or []) if rec else 0,"provider_cost_usd":0.0})
        if rec:obs+=parse_youtube(rec)
    # One paid request maximum, on highest-ranked discovered product only.
    if settings.run_google_play_paid:
        if targets.empty:
            raise ValueError("No verified products eligible for paid app search")
        t=targets.iloc[0]; seed=str(t.query_seed); ent=str(t.entity_id)
        body={"title":seed,"limit":settings.google_play_limit,"tag":"DXCM_03E_RESEARCH"}
        safe={"entity_id":ent,"title":seed,"limit":settings.google_play_limit}
        def play_fetch():
            data=transport("POST",GOOGLE_PLAY,payload=[body],auth=(df_login,df_password),timeout=settings.request_timeout)
            if data.get("status_code")!=20000 or any(x.get("status_code")!=20000 for x in data.get("tasks") or []):
                raise RuntimeError("Paid Google Play API returned unsuccessful status; inspect provider account separately")
            return data
        rec,stat=_request_cache(root,"GOOGLE_PLAY",seed,"POST",GOOGLE_PLAY,safe,play_fetch,True)
        costs=float((rec or {}).get("response",{}).get("cost") or 0)
        if rec:obs+=parse_google_play(rec)
        audit.append({"provider":"GOOGLE_PLAY_DATAFORSEO","entity_id":ent,"seed":seed,"status":stat,"returned":sum(len(z.get("items") or []) for tsk in rec["response"].get("tasks") or [] for z in tsk.get("result") or []) if rec else 0,"provider_cost_usd":costs if stat=="LIVE" else 0.0})
    else:
        audit.append({"provider":"GOOGLE_PLAY_DATAFORSEO","entity_id":None,"seed":None,"status":"DISABLED_PAID_PROVIDER","returned":0,"provider_cost_usd":0.0})
    return sources,screen_observations(obs),pd.DataFrame(audit),costs


def finalize(root:Path,sources:dict,observations:pd.DataFrame,audit:pd.DataFrame,provider_cost_usd:float):
    root=Path(root)
    d=root/"data"/"market_intel"
    d.mkdir(parents=True,exist_ok=True)
    out=d/"cgm_crossplatform_evidence_v7.sqlite"
    sensitivity=industry_leave_one_out(sources["query_months"],sources["selected_queries"])
    observed=not observations.empty
    statuses={
      "APPLE_EVIDENCE":"CAPTURED_REVIEW_REQUIRED" if (observations.source=="APPLE_APP_STORE").any() else "NOT_CAPTURED",
      "YOUTUBE_EVIDENCE":"CAPTURED_REVIEW_REQUIRED" if (observations.source=="YOUTUBE_PUBLIC_VIDEO").any() else "NOT_CAPTURED",
      "GOOGLE_PLAY_EVIDENCE":"CAPTURED_REVIEW_REQUIRED" if (observations.source=="GOOGLE_PLAY_DATAFORSEO").any() else "NOT_CAPTURED",
      "CROSS_PLATFORM_DOWNLOADS":"UNAVAILABLE_OR_NOT_OBSERVED",
      "ORGANIC_VS_PAID_CAUSALITY":"NOT_IDENTIFIED",
      "POINT_IN_TIME_FORECAST":"BLOCKED",
      "INVESTMENT_SCORE":"NOT_COMPUTED"
    }
    gates=pd.DataFrame([{"gate":"v5_v6_lineage_consistent","pass":sources["v5"]["source_sha256"]==sources["v6"]["v4_source_sha256"]},
                        {"gate":"no_invented_external_observations","pass":observations.empty or observations.evidence_hash.notna().all()},
                        {"gate":"unverified_publisher_never_claimed_verified","pass":observations.empty or observations.identity_status.eq("UNVERIFIED_PUBLISHER_OR_CHANNEL").all()},
                        {"gate":"no_sales_or_downloads_imputed","pass":True},
                        {"gate":"paid_vs_organic_marked_unknown","pass":observations.empty or observations.marketing_status.eq("PAID_OR_ORGANIC_UNKNOWN").all()},
                        {"gate":"no_forecast_or_investment_score","pass":True}])
    if not gates["pass"].all():raise AssertionError("03E structural quality checks failed")
    v5id=str(sources["v5"]["analysis_id"]);v6id=str(sources["v6"]["analysis_id"])
    input_hash=_hash_obj({"v5":v5id,"v6":v6id,"observations":observations.to_dict("records"),"audit":audit.to_dict("records")})
    run_id=input_hash[:20]
    with closing(sqlite3.connect(out)) as c:
        c.execute("CREATE TABLE IF NOT EXISTS v7_runs (run_id TEXT PRIMARY KEY, v5_analysis_id TEXT, v6_analysis_id TEXT, created_at_utc TEXT, version TEXT, state TEXT, input_sha256 TEXT, provider_cost_usd REAL)")
        already=c.execute("SELECT 1 FROM v7_runs WHERE run_id=?",(run_id,)).fetchone() is not None
        if not already:
            with c:
                for name, df in {"v7_targets":sources["targets"],"v7_observations":observations,
                                 "v7_provider_audit":audit,"v7_benchmark_sensitivity":sensitivity,"v7_quality_gates":gates}.items():
                    f=df.copy();f.insert(0,"run_id",run_id)
                    f.to_sql(name,c,index=False,if_exists="append")
                c.execute("INSERT INTO v7_runs VALUES (?,?,?,?,?,?,?,?)",(run_id,v5id,v6id,_utc(),VERSION,
                      "EVIDENCE_CAPTURED_REVIEW_REQUIRED" if observed else "NO_EXTERNAL_EVIDENCE_CAPTURED",input_hash,provider_cost_usd))
    folder=root/"reports"/"market_intel"/"module03e";folder.mkdir(parents=True,exist_ok=True)
    for nm,frame in {"03E_verified_discovery_targets":sources["targets"],"03E_crossplatform_observations":observations,
       "03E_provider_call_audit":audit,"03E_industry_benchmark_sensitivity":sensitivity,"03E_quality_gates":gates}.items():
        frame.to_csv(folder/(nm+".csv"),index=False)
    manifest={"module":"03E","version":VERSION,"run_id":run_id,"source_v5_analysis_id":v5id,"source_v6_analysis_id":v6id,
              "data_status":"EVIDENCE_CAPTURED_REVIEW_REQUIRED" if observed else "NO_EXTERNAL_EVIDENCE_CAPTURED",
              "evidence_rows":len(observations),"unique_target_products":len(sources["targets"]),
              "eligible_registry_products":sources["eligible_products_total"],"actual_provider_cost_usd_this_run":provider_cost_usd,
              "evidence_limitation":"Search hits are not verified product ownership; view/like/review/install figures are not CGM sales.",
              "point_in_time_forecast":"BLOCKED","revenue_forecast":"NOT_COMPUTED","investment_rating":"NOT_COMPUTED", "provider_status":statuses}
    (folder/"03E_manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf8")
    return {"manifest":manifest,"db":out,"folder":folder,"gates":gates,"sensitivity":sensitivity,"already_existing":already}


def run(root:Path,settings:Settings=Settings(),transport:Callable=_http_json):
    sources,observations,audit,cost=collect(root,settings,transport=transport)
    result=finalize(root,sources,observations,audit,cost)
    return {**result,"targets":sources["targets"],"observations":observations,"provider_audit":audit}
