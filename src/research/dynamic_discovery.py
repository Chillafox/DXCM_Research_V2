"""Dynamic CGM search-intent discovery (no screenshot seeds or hand-curated rivals).

Research constraints:
- Search suggestions do not measure demand; monthly keyword volumes are estimates.
- Similar search variants may be aggregated by the volume provider: do not sum them blindly.
- App ratings are public store metadata, NOT app downloads or sensor sales.
- Brand/product/company ownership remains UNVERIFIED until cited evidence is reviewed.
- All observations have retrieved_at, provenance, and raw-payload SHA-256.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import uuid
import unicodedata
from dataclasses import asdict, dataclass
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

import requests

DATAFORSEO_KEYWORDS_URL = "https://api.dataforseo.com/v3/keywords_data/google_ads/keywords_for_keywords/live"
DATAFORSEO_AUTOCOMPLETE_URL = "https://api.dataforseo.com/v3/serp/google/autocomplete/live/advanced"
APPLE_SEARCH_URL = "https://itunes.apple.com/search"

APP_SCREENING_VERSION = "cgmscreen-v1.1"


def app_relevance(app: dict[str, Any], focus: str) -> dict[str, str]:
    """Conservative candidate screening, NOT a brand/product ownership assertion.

    Strong matches come from the app title; description-only evidence must also be
    consistent with a health/medical listing. Generic glucose logging is ambiguous.
    Store search relevance and app ownership are never taken as verified facts.
    """
    title = normalized_text(str(app.get("app_title") or ""))
    desc = normalized_text(str(app.get("description") or ""))[:15000]
    genres = normalized_text(" ".join(app.get("genres") or []))
    focus = normalized_text(focus)
    cgm_pattern = re.compile(r"\b(cgm|continuous glucose|glucose sensor|glucose monitoring)\b")
    glucose_pattern = re.compile(r"\b(glucose|blood sugar|diabetes|glycemic)\b")
    if focus and re.search(r"\b" + re.escape(focus) + r"\b", title):
        return {"relevance": "HIGH_RELEVANCE_CANDIDATE", "reason": "focus_name_in_app_title", "screening_version": APP_SCREENING_VERSION}
    if cgm_pattern.search(title):
        return {"relevance": "HIGH_RELEVANCE_CANDIDATE", "reason": "cgm_terms_in_app_title", "screening_version": APP_SCREENING_VERSION}
    if glucose_pattern.search(title):
        return {"relevance": "REVIEW_RELEVANCE", "reason": "glucose_related_title_not_proof_of_cgm_device", "screening_version": APP_SCREENING_VERSION}
    if cgm_pattern.search(desc) and ("medical" in genres or "health" in genres):
        return {"relevance": "REVIEW_RELEVANCE", "reason": "cgm_in_description_and_health_genre", "screening_version": APP_SCREENING_VERSION}
    return {"relevance": "EXCLUDE_FROM_CGM_CANDIDATES", "reason": "no_specific_cgm_evidence", "screening_version": APP_SCREENING_VERSION}


def generic_app_seeds(focus: str, topic: str) -> list[str]:
    """Category-based seeds; never hard-code an issuer's supposed rivals."""
    seeds = [topic.strip(), "cgm", focus.strip()]
    return list(dict.fromkeys(x for x in seeds if x))

INTENT_SUFFIX = re.compile(r"\s+(which is better|which one is better|pros and cons|comparison|reviews?|vs|price|cost|coverage)$", re.I)
GENERIC_SUFFIXES = (" continuous glucose monitoring", " continuous glucose monitor", " glucose monitor", " cgm sensor", " cgm app", " cgm", " sensor", " app")
BRAND_STOPWORDS = {"cgm", "continuous glucose monitor", "glucose monitor", "diabetes", "blood glucose", "monitor", "best", "reviews"}


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def normalized_text(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold()
    value = value.replace("®", " ").replace("™", " ")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", value)).strip()


def entity_key(value: str) -> str:
    """Conservative canonicalization: strip *generic* descriptors, NEVER version labels.
    'Simplera' == 'Simplera CGM'; 'Libre 3' != 'Libre 3 Plus'.
    """
    value = normalized_text(value)
    value = INTENT_SUFFIX.sub("", value).strip()
    for suffix in sorted(GENERIC_SUFFIXES, key=len, reverse=True):
        if value.endswith(suffix) and len(value) > len(suffix) + 2:
            return value[:-len(suffix)].strip()
    return value


def intent_class(query: str) -> str:
    s = normalized_text(query)
    if re.search(r"\b(vs|versus|compare|comparison)\b", s):
        return "comparison"
    if re.search(r"\b(switch|switching|replace|alternative|alternatives)\b", s):
        return "switching"
    if re.search(r"\b(buy|price|cost|insurance|covered|where to get|pharmacy)\b", s):
        return "purchase_access"
    if re.search(r"\b(problems?|accuracy|recall|fail|error|review|reviews)\b", s):
        return "experience_quality"
    return "informational_or_unknown"


def counterpart_from_comparison(query: str, focus: str) -> str | None:
    """Infer an *unknown candidate phrase*, not a verified product or company."""
    q, focus = normalized_text(query), normalized_text(focus)
    match = re.search(r"\b(?:vs|versus)\b", q)
    if not match:
        return None
    left, right = q[:match.start()].strip(), q[match.end():].strip()
    if focus in left:
        candidate = right
    elif focus in right:
        candidate = left
    else:
        return None
    candidate = re.sub(r"\s+(which is better|which one is better|for diabetes|reviews?|comparison)$", "", candidate).strip()
    candidate = entity_key(candidate)
    return candidate if candidate and candidate != focus and candidate not in BRAND_STOPWORDS else None


def candidate_from_generic_query(query: str, focus: str) -> str | None:
    c = counterpart_from_comparison(query, focus)
    if c: return c
    s = normalized_text(query)
    # A generic category query is not evidence for a product entity.
    if not re.search(r"\b(cgm|continuous glucose|blood glucose|sensor)\b", s):
        # Some source-generated, short product queries are standalone (e.g. 'Simplera').
        # Keep them as unverified candidate phrases, NEVER as confirmed companies.
        if s != focus and s not in BRAND_STOPWORDS and 1 <= len(s.split()) <= 3 \
           and not re.search(r"\b(how|why|what|should|best|can|does|app|glucose|diabetes|monitor)\b",s):
            return entity_key(s)
        return None
    # Remove generic topic and intent words only, do not remove brand model/version suffixes.
    s = re.sub(r"\b(continuous glucose monitoring|continuous glucose monitor|blood glucose monitor|cgm|sensor|device|reviews?|price|cost|best|buy|vs)\b", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    if not s or s in BRAND_STOPWORDS or s == focus: return None
    return entity_key(s)


def group_candidates(observations: list[dict[str, Any]], focus: str) -> list[dict[str, Any]]:
    groups: dict[str, dict[str, Any]] = {}
    for row in observations:
        query = row["query"]
        candidate = candidate_from_generic_query(query, focus)
        if not candidate: continue
        item = groups.setdefault(candidate, {"candidate_key": candidate, "observed_queries": set(),
                                             "sources": set(), "intent_types": set(),
                                             "status": "PENDING_PRODUCT_AND_OWNER_VERIFICATION"})
        item["observed_queries"].add(normalized_text(query))
        item["sources"].add(row["source"])
        item["intent_types"].add(intent_class(query))
    return [{**v, "observed_queries": sorted(v["observed_queries"]),
             "sources": sorted(v["sources"]), "intent_types": sorted(v["intent_types"]),
             "query_variants": len(v["observed_queries"])} for v in sorted(groups.values(), key=lambda x: x["candidate_key"])]


@dataclass(frozen=True)
class Config:
    focus: str = "dexcom"
    topic: str = "continuous glucose monitor"
    geo_code: int = 2840
    geo_country: str = "us"
    language: str = "en"
    # Respect explicitly bounded paid API calls.
    max_autocomplete_calls: int = 2
    max_app_queries: int = 15
    max_keyword_rows: int = 300
    allow_paid_search: bool = False
    api_cache_hours: int = 24
    allow_apple_search: bool = True
    allow_unofficial_play_metadata: bool = False
    # Opt-in to the official Google Ads API (requires Basic or Standard access).
    search_provider: str = "disabled"  # disabled / google_ads / dataforseo
    google_ads_max_pages: int = 3
    google_ads_page_size: int = 100
    google_ads_cache_hours: int = 168


class ProviderError(RuntimeError): pass


def dataforseo_request(url: str, tasks: list[dict[str, Any]], session=None) -> dict[str, Any]:
    login, password = os.environ.get("DATAFORSEO_LOGIN"), os.environ.get("DATAFORSEO_PASSWORD")
    if not login or not password:
        raise ProviderError("Set DATAFORSEO_LOGIN and DATAFORSEO_PASSWORD in your local environment; never commit credentials")
    session = session or requests.Session()
    res = session.post(url, json=tasks, auth=(login, password), timeout=40)
    res.raise_for_status()
    payload = res.json()
    if payload.get("status_code") != 20000 or any(t.get("status_code") != 20000 for t in payload.get("tasks", [])):
        raise ProviderError("Provider error: " + str(payload.get("status_message", "Unknown"))[:160])
    return payload


def cached_dataforseo(url: str, tasks: list[dict[str, Any]], root: Path, hours: int, session=None):
    """Cache billable raw responses with original fetch time; never make free-looking reruns."""
    key=hashlib.sha256(json.dumps({"url":url,"tasks":tasks}, sort_keys=True).encode()).hexdigest()
    path=root/"data"/"raw"/"market_intel"/"_paid_api_cache"/f"{key}.json"
    if path.is_file():
        try:
            cache=json.loads(path.read_text(encoding="utf-8"))
            stamp=datetime.fromisoformat(cache["fetched_at"].replace("Z", "+00:00"))
            if datetime.now(timezone.utc)-stamp <= timedelta(hours=max(0,hours)):
                return cache["payload"],cache["fetched_at"],True
        except (ValueError, KeyError, json.JSONDecodeError):
            pass
    p=dataforseo_request(url,tasks,session)
    fetched=utcnow()
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps({"fetched_at":fetched,"payload":p},ensure_ascii=False),encoding="utf-8")
    return p,fetched,False


def parse_keyword_ideas(payload: dict[str, Any], retrieved_at: str) -> list[dict[str, Any]]:
    out=[]
    for task in payload.get("tasks", []):
        for r in task.get("result") or []:
            q = str(r.get("keyword", "")).strip()
            if not q: continue
            out.append({"query": q, "source": "dataforseo_google_ads_keyword_ideas", "retrieved_at": retrieved_at,
                        "search_volume_estimate": r.get("search_volume"),
                        "monthly_searches": r.get("monthly_searches") or [],
                        "provider_method": "keyword_ideas", "unit": "estimated_monthly_searches"})
    return out


def parse_autocomplete(payload: dict[str, Any], retrieved_at: str) -> list[dict[str, Any]]:
    out=[]
    for task in payload.get("tasks", []):
        for r in task.get("result") or []:
            for item in r.get("items") or []:
                if item.get("type") == "autocomplete" and item.get("suggestion"):
                    out.append({"query": item["suggestion"], "source": "dataforseo_google_autocomplete",
                                "retrieved_at": retrieved_at, "search_volume_estimate": None,
                                "monthly_searches": [], "provider_method": "autocomplete", "unit": "suggestion_presence_only"})
    return out


def apple_search(query: str, country: str="us", session=None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Public app discovery and ratings, NO competitor download counts."""
    session = session or requests.Session()
    res=session.get(APPLE_SEARCH_URL, params={"term": query, "country": country, "media": "software", "entity": "software", "limit": 30}, timeout=25)
    res.raise_for_status()
    payload=res.json()
    obs=[]
    for a in payload.get("results", []):
        if a.get("wrapperType") not in ("software", None): continue
        obs.append({"store": "apple_app_store", "query": query, "app_id": str(a.get("trackId", "")),
                    "app_title": a.get("trackName", ""), "seller": a.get("sellerName", ""),
                    "developer": a.get("artistName", ""), "rating": a.get("averageUserRating"),
                    "rating_count": a.get("userRatingCount"), "listed_release_date": a.get("releaseDate"),
                    "url": a.get("trackViewUrl"), "description": a.get("description", ""),
                    "genres": a.get("genres") or [], "install_count": None,
                    "install_bucket": None, "downloads_available": False,
                    "ownership_verified": False, "source": "itunes_public_search_api"})
    return obs, payload


def google_play_listing_optional(query: str, country="us", lang="en", max_results=5) -> list[dict[str, Any]]:
    """Opt-in unofficial public-listing adapter. Do not represent metadata as verified installs."""
    try:
        from google_play_scraper import search as search_apps, app as get_app
    except ImportError:
        raise ProviderError("Install optional google-play-scraper and review its terms/limitations before enabling")
    results=[]
    for hit in search_apps(query, lang=lang, country=country, n_hits=max_results):
        appid=hit.get("appId")
        if not appid: continue
        detail=get_app(appid, lang=lang, country=country)
        results.append({"store":"google_play_public_listing", "query": query, "app_id":appid,
                        "app_title":detail.get("title"), "developer":detail.get("developer"),
                        "rating":detail.get("score"), "rating_count":detail.get("ratings"),
                        "install_count":None, "install_bucket":detail.get("installs"),
                        "downloads_available":False, "ownership_verified":False,
                        "source":"unofficial_public_listing_parser", "url":detail.get("url")})
    return results


DDL = """
CREATE TABLE IF NOT EXISTS runs(run_id TEXT PRIMARY KEY, started_at TEXT, completed_at TEXT, status TEXT, focus TEXT, config_json TEXT, diagnostics_json TEXT);
CREATE TABLE IF NOT EXISTS snapshots(snapshot_id TEXT PRIMARY KEY, run_id TEXT, source TEXT, retrieved_at TEXT, sha256 TEXT, raw_path TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS keywords(run_id TEXT, source TEXT, query TEXT, query_normalized TEXT, retrieved_at TEXT, intent TEXT, volume_estimate REAL, unit TEXT, monthly_json TEXT, PRIMARY KEY(run_id,source,query_normalized));
CREATE TABLE IF NOT EXISTS candidates(run_id TEXT, candidate_key TEXT, variants_json TEXT, intent_json TEXT, sources_json TEXT, status TEXT, PRIMARY KEY(run_id,candidate_key));
CREATE TABLE IF NOT EXISTS apps(run_id TEXT, store TEXT, app_id TEXT, query TEXT, app_title TEXT, developer TEXT, rating REAL, rating_count INTEGER, install_bucket TEXT, ownership_verified INTEGER, retrieved_at TEXT, source TEXT, PRIMARY KEY(run_id,store,app_id,query));
CREATE TABLE IF NOT EXISTS review_queue(run_id TEXT, candidate_key TEXT, review_type TEXT, review_status TEXT, evidence_url TEXT, verified_company TEXT, notes TEXT, PRIMARY KEY(run_id,candidate_key,review_type));
CREATE TABLE IF NOT EXISTS app_screening(run_id TEXT, store TEXT, app_id TEXT, query TEXT, relevance TEXT, reason TEXT, screening_version TEXT, PRIMARY KEY(run_id,store,app_id,query));
CREATE TABLE IF NOT EXISTS keyword_close_variants(run_id TEXT, canonical_query TEXT, variant_query TEXT, retrieved_at TEXT, source TEXT, PRIMARY KEY(run_id,canonical_query,variant_query));
CREATE TABLE IF NOT EXISTS keyword_monthly_estimates(run_id TEXT, canonical_query TEXT, year INTEGER, month INTEGER, estimated_searches INTEGER, retrieved_at TEXT, source TEXT, geo_code INTEGER, language_code TEXT, PRIMARY KEY(run_id,canonical_query,year,month));
"""


def init_db(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path)
    db.executescript(DDL)
    return db


def snapshot(db, run_id: str, source: str, payload: dict, raw_dir: Path, fetched_at: str):
    body=json.dumps(payload,sort_keys=True,ensure_ascii=False).encode("utf-8")
    digest=hashlib.sha256(body).hexdigest()
    path=raw_dir/source/f"{run_id}_{digest[:12]}.json"
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(body)
    db.execute("INSERT OR REPLACE INTO snapshots VALUES (?,?,?,?,?,?,?)", (f"{run_id}:{source}:{digest[:12]}",run_id,source,fetched_at,digest,str(path),"OK"))


def record(db: sqlite3.Connection, run_id: str, keyword_rows: list[dict], candidates: list[dict], apps: list[dict], when: str, cfg_focus: str="dexcom"):
    for r in keyword_rows:
        db.execute("INSERT OR REPLACE INTO keywords VALUES(?,?,?,?,?,?,?,?,?)", (run_id,r["source"],r["query"],normalized_text(r["query"]),r["retrieved_at"],intent_class(r["query"]),r.get("search_volume_estimate"),r["unit"],json.dumps(r.get("monthly_searches") or [])))
    for r in candidates:
        db.execute("INSERT OR REPLACE INTO candidates VALUES(?,?,?,?,?,?)",(run_id,r["candidate_key"],json.dumps(r["observed_queries"]),json.dumps(r["intent_types"]),json.dumps(r["sources"]),r["status"]))
        db.execute("INSERT OR REPLACE INTO review_queue VALUES(?,?,?,?,?,?,?)",(run_id,r["candidate_key"],"PRODUCT_IDENTITY_AND_PARENT_COMPANY","PENDING",None,None,"Verify via manufacturer/regulator/official app listing; do not infer from a search phrase"))
    for r in apps:
        db.execute("INSERT OR REPLACE INTO apps VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",(run_id,r.get("store"),str(r.get("app_id")),r.get("query"),r.get("app_title"),r.get("developer"),r.get("rating"),r.get("rating_count"),r.get("install_bucket"),0,r.get("retrieved_at",when),r.get("source")))
        screen = app_relevance(r, focus=str(cfg_focus))
        db.execute("INSERT OR REPLACE INTO app_screening VALUES (?,?,?,?,?,?,?)", (
            run_id,r.get("store"),str(r.get("app_id")),r.get("query"),
            screen["relevance"],screen["reason"],screen["screening_version"]))
    db.commit()


def run_pipeline(root: Path, cfg:Config=Config(), session=None, google_ads_adapter=None) -> dict[str, Any]:
    """Discover using live authenticated search provider, cross-check via store catalogs.
    No credential: report a BLOCKED SEARCH gate, NOT a pretend ranked research result.
    This function makes bounded public or paid API calls when explicitly enabled.
    """
    now=utcnow(); run_id=now.replace(":", "").replace("+", "p") + "_" + uuid.uuid4().hex[:8]
    db=init_db(root/"data"/"market_intel"/"cgm_intelligence.sqlite")
    diagnostics=[]; kw=[]; apps=[]; raw_dir=root/"data"/"raw"/"market_intel"
    close_variant_rows=[]; monthly_estimate_rows=[]
    db.execute("INSERT INTO runs VALUES (?,?,?,?,?,?,?)",(run_id,now,None,"RUNNING",cfg.focus,json.dumps(asdict(cfg)),"[]"))
    try:
        if cfg.search_provider == "google_ads":
            try:
                from research.google_ads_keyword_adapter import (
                    GoogleAdsKeywordAdapter, GoogleAdsAPIError, GoogleAdsConfigError,
                    parse_google_ads_ideas,
                )
                adapter = google_ads_adapter or GoogleAdsKeywordAdapter(root)
                fetched = adapter.fetch(
                    focus=cfg.focus, topic=cfg.topic, geo=cfg.geo_code,
                    max_rows=cfg.max_keyword_rows,
                    page_size=cfg.google_ads_page_size,
                    max_pages=cfg.google_ads_max_pages,
                    cache_hours=cfg.google_ads_cache_hours,
                )
                ts=fetched["retrieved_at"]
                seen_canonical=set()
                for i, page in enumerate(fetched["payloads"]):
                    snapshot(db,run_id,f"google_ads_keyword_ideas_page{i+1}",page,raw_dir,ts)
                    rows,links,monthly = parse_google_ads_ideas(page,ts)
                    for row in rows:
                        if row["source"] == "google_ads_keyword_ideas":
                            k=normalized_text(row["query"])
                            if k in seen_canonical: continue
                            seen_canonical.add(k)
                        kw.append(row)
                    close_variant_rows.extend(links)
                    monthly_estimate_rows.extend(monthly)
                # Variant volume is null; canonical metrics already aggregate close variants.
                diagnostics.append({"source":"google_ads_keyword_ideas", "status":"CACHE_HIT" if fetched["cache_hit"] else "FETCHED",
                                    "pages":fetched["pages"], "seed_terms":fetched["seed_terms"],
                                    "canonical_keywords":len(seen_canonical),
                                    "note":"Google Ads search estimates, not organic Trends or actual device demand"})
            except (GoogleAdsConfigError,GoogleAdsAPIError) as exc:
                diagnostics.append({"source":"google_ads_keyword_ideas","status":"BLOCKED","detail":str(exc)[:250]})
        elif cfg.search_provider == "dataforseo" or (cfg.search_provider=="disabled" and cfg.allow_paid_search):
            try:
                seeds=[cfg.focus, cfg.topic]
                payload,stamp,hit=cached_dataforseo(DATAFORSEO_KEYWORDS_URL,[{"keywords":seeds,"location_code":cfg.geo_code,"language_code":cfg.language,"sort_by":"relevance"}],root,cfg.api_cache_hours,session)
                if hit: diagnostics.append({"source":"keyword_ideas","status":"CACHE_HIT","fetched_at":stamp})
                snapshot(db,run_id,"keyword_ideas",payload,raw_dir,stamp)
                kw.extend(parse_keyword_ideas(payload,stamp)[:cfg.max_keyword_rows])
                for seed in [f"{cfg.focus} vs", f"{cfg.topic} vs"][:cfg.max_autocomplete_calls]:
                    p,stamp,hit=cached_dataforseo(DATAFORSEO_AUTOCOMPLETE_URL,[{"keyword":seed,"location_code":cfg.geo_code,"language_code":cfg.language}],root,cfg.api_cache_hours,session)
                    if hit: diagnostics.append({"source":"autocomplete","status":"CACHE_HIT","seed":seed,"fetched_at":stamp})
                    snapshot(db,run_id,"autocomplete",p,raw_dir,stamp)
                    kw.extend(parse_autocomplete(p,stamp))
            except (ProviderError, requests.RequestException) as exc:
                diagnostics.append({"source":"search","status":"ERROR","detail":str(exc)[:250]})
        else:
            diagnostics.append({"source":"search","status":"DISABLED","detail":"Google Ads / DataForSEO search provider not enabled; no volume inference"})

        candidates=group_candidates(kw,cfg.focus)
        # Store lookups run on DISCOVERED candidates, NOT on hard-coded competitor brand names.
        if cfg.allow_apple_search:
            # Begin with neutral category terms, not a fixed competitor list.
            # Search candidates, when available, expand subsequent queries.
            queries=(generic_app_seeds(cfg.focus,cfg.topic) +
                     [r["candidate_key"] for r in candidates])[:cfg.max_app_queries]
            queries=list(dict.fromkeys(queries))
            for query in queries:
                try:
                    stamp=utcnow()
                    observations,payload=apple_search(query,cfg.geo_country,session)
                    apps.extend([{**r,"retrieved_at":stamp} for r in observations])
                    snapshot(db,run_id,"apple_app_search",{"query":query,"payload":payload},raw_dir,stamp)
                except (requests.RequestException,ValueError) as exc:
                    diagnostics.append({"source":"apple_app_store","status":"ERROR","query":query,"detail":str(exc)[:180]})
        if cfg.allow_unofficial_play_metadata:
            for query in [cfg.focus]+[c["candidate_key"] for c in candidates[:min(cfg.max_app_queries-1,5)]]:
                try: apps.extend([{**r,"retrieved_at":utcnow()} for r in google_play_listing_optional(query,cfg.geo_country,cfg.language)])
                except (ProviderError,Exception) as exc:
                    diagnostics.append({"source":"unofficial_google_play","status":"ERROR","detail":str(exc)[:180]})
        record(db,run_id,kw,candidates,apps,now,cfg.focus)
        for v in close_variant_rows:
            db.execute("INSERT OR IGNORE INTO keyword_close_variants VALUES(?,?,?,?,?)",
                       (run_id,v["canonical_query"],v["variant_query"],v["retrieved_at"],v["source"]))
        for m in monthly_estimate_rows:
            db.execute("INSERT OR REPLACE INTO keyword_monthly_estimates VALUES(?,?,?,?,?,?,?,?,?)",
                       (run_id,m["canonical_query"],m["year"],m["month"],m["estimated_searches"],
                        m["retrieved_at"],m["source"],cfg.geo_code,cfg.language))
        db.commit()
        screened = db.execute("SELECT relevance,COUNT(*) FROM app_screening WHERE run_id=? GROUP BY relevance", (run_id,)).fetchall()
        screened_counts = dict(screened)
        # No unverified brand ownership or search 'popularity' scores.
        canonical_rows=[r for r in kw if r["source"] in ("google_ads_keyword_ideas", "dataforseo_google_ads_keyword_ideas")]
        search_ready=bool(canonical_rows)
        volume_ready=any(r.get("search_volume_estimate") is not None for r in canonical_rows)
        status=("DISCOVERY_READY_REVIEW_REQUIRED" if volume_ready else
                "DISCOVERY_ONLY_VOLUME_UNAVAILABLE" if search_ready else "SEARCH_EVIDENCE_BLOCKED")
        summary={"run_id":run_id,"status":status,"data_status":"LIVE_FETCHED_OR_EMPTY_NOT_SYNTHETIC",
                 "keyword_observations":len(kw),"canonical_keyword_rows":len(canonical_rows),
                 "volume_observations":sum(r.get("search_volume_estimate") is not None for r in canonical_rows),
                 "close_variant_links":len(close_variant_rows), "monthly_estimate_rows":len(monthly_estimate_rows),
                 "candidate_groups":len(candidates),
                 "app_records":len(apps),
                 "app_screening":screened_counts,
                 "app_candidate_status":"APP_CATALOG_CANDIDATES_ONLY_NOT_DEMAND" if apps else "NO_APP_RECORDS",
                 "unverified_entities":len(candidates),
                 "score_status":"NOT_COMPUTED_ENTITY_AND_VOLUME_VALIDATION_REQUIRED",
                 "note":"App listing screening is a discovery aid only; no app downloads, device adoption, or sales inferred",
                 "diagnostics":diagnostics,"db_path":str(root/"data"/"market_intel"/"cgm_intelligence.sqlite")}
        db.execute("UPDATE runs SET completed_at=?,status=?,diagnostics_json=? WHERE run_id=?",(utcnow(),status,json.dumps(diagnostics),run_id))
        db.commit()
        output=root/"reports"/"market_intel"
        output.mkdir(parents=True,exist_ok=True)
        (output/"module03_v2_last_run.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
        return summary
    finally:
        db.close()
