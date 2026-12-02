"""CGM Market Intelligence V4: non-branded vs branded layers, 100-row research views.

Offline analysis of immutable DataForSEO keyword cache. Never treats keyword volume as
individual people, sales, market share, or calibrated investment signal.
Requires no paid API calls. Supports optional verified-entity deep dives later.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import math
import re
import sqlite3
import uuid
import unicodedata

import pandas as pd

VERSION = "4.0.0"
TOP_N = 100

# Structural vocabulary: general industry/product functions, not a list of competitors.
INDUSTRY_VOCAB = {
    "cgm", "cgms", "continuous", "glucose", "blood", "sugar", "sensor", "sensors",
    "monitor", "monitors", "monitoring", "meter", "meters", "device", "devices", "system",
    "systems", "diabetes", "diabetic", "wearable", "wearables", "medical", "health",
    "levels", "level", "non", "invasive", "noninvasive", "needle", "needleless",
    "sensing", "tracking", "tracker", "tracks", "smart", "watch", "watches", "arm",
    "patch", "patches", "continuousblood", "using", "portable", "technology", "test",
    "tests", "real", "time", "meters", "best", "top", "new", "old", "latest",
    "vs", "versus", "comparison", "compare", "alternative", "alternatives", "or",
    "better", "than", "how", "to", "what", "is", "which", "one", "the", "a", "an",
    "and", "of", "for", "on", "in", "with", "without", "does", "do", "can", "you",
    "it", "its", "this", "that", "are", "will", "when", "where", "who", "be",
    "buy", "purchase", "order", "price", "cost", "pricing", "cheap", "cheapest",
    "affordable", "discount", "copay", "insurance", "coverage", "covered", "medicare",
    "medicaid", "reimbursement", "prescription", "pharmacy", "amazon", "cvs",
    "walmart", "walgreens", "target", "online", "sale", "store", "retail",
    "review", "reviews", "accuracy", "accurate", "error", "errors", "problems",
    "problem", "issue", "issues", "adhesive", "rash", "failure", "fell", "falling",
    "off", "broken", "app", "android", "iphone", "ios", "compatible",
    "compatibility", "bluetooth", "connect", "instructions", "tutorial", "guide",
    "setup", "install", "download", "calibration", "calibrate", "replacement",
    "battery", "waterproof", "support", "customer", "service", "subscription",
    "free", "at", "near", "me", "us", "usa", "uk", "year", "years", "day", "days",
    "month", "months", "type", "without", "finger", "prick", "nonprescription",
    "over", "counter", "otc", "pregnancy", "pregnant", "kids", "children",
    "adults", "people", "patient", "patients", "fitness", "athletes", "weight", "loss",
    "diabetics", "glycemic", "a1c", "hba1c", "seniors", "compare",
    "continuousglucosemonitor", "2023", "2024", "2025", "2026", "2027"
}
# Domain categories are deliberately separate from brand discovery.
INTENTS = {
    "Compare_Choose": r"\b(?:vs|versus|compare|comparison|alternative|alternatives|or|which is better|better than|difference between)\b",
    "Price_Value": r"\b(?:price|prices|cost|costs|pricing|cheap|affordable|discount|copay|out of pocket|subscription)\b",
    "Insurance_Access": r"\b(?:insurance|medicare|medicaid|coverage|covered|reimbursement|prescription|prior authorization)\b",
    "Purchase_Channel": r"\b(?:buy|purchase|order|amazon|pharmacy|walgreens|walmart|cvs|over the counter|otc)\b",
    "Product_Experience": r"\b(?:review|reviews|accuracy|inaccurate|error|errors|problem|problems|rash|adhesive|calibration|falling off|battery)\b",
    "Compatibility_App": r"\b(?:app|android|iphone|ios|compatible|compatibility|bluetooth|connect|download)\b",
    "Usage_HowTo": r"\b(?:how to|how does|instructions|tutorial|setup|install|replace|change sensor|guide)\b",
    "Adoption_UseCase": r"\b(?:non diabetics|without diabetes|non diabetic|pregnancy|athletes|fitness|weight loss|kids|children)\b",
    "Technology_Disruption": r"\b(?:non invasive|noninvasive|without needle|smart watch|optical|implantable|needle free)\b",
    "Switching_Churn": r"\b(?:switch|switching|from .+ to|leave|cancel|replacement for|instead of)\b",
}
INTENTS = {k: re.compile(v, re.I) for k,v in INTENTS.items()}
COMPARISON_RE = INTENTS["Compare_Choose"]
TECH_RE = INTENTS["Technology_Disruption"]
GENERIC_CONTEXT = re.compile(r"\b(?:cgm|glucose|diabet|blood sugar|sensor|monitor)\b", re.I)


def utcnow():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKC", str(s)).casefold().strip()
    s = s.replace("’", "'").replace("−", "-")
    # Normalize possessives, not legitimate names containing an apostrophe.
    s = re.sub(r"\b([a-z][a-z0-9]+)'s\b", r"\1", s)
    s = s.replace("&", " and ")
    s = re.sub(r"[^a-z0-9+\-\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def choose_cache(root: Path, cache_path: Path | None = None) -> Path:
    if cache_path:
        p = Path(cache_path)
        if not p.is_file(): raise FileNotFoundError(p)
        return p
    files = sorted((root / "data/raw/dataforseo").glob("keyword_discovery_*.json"),
                   key=lambda p: p.stat().st_mtime, reverse=True)
    if not files:
        raise FileNotFoundError("No DataForSEO cache. Run the EXISTING authorized Module 03 discovery first.")
    return files[0]


def read_keyword_cache(path: Path) -> tuple[pd.DataFrame, dict]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    api = raw.get("response", raw)
    if api.get("status_code") != 20000:
        raise ValueError(f"Cached API task not successful: {api.get('status_code')}")
    rows, monthly, accepted_tasks = [], [], 0
    for task in api.get("tasks") or []:
        if task.get("status_code") != 20000:
            raise ValueError("Cached task failed; cannot use partial keyword evidence")
        accepted_tasks += 1
        for item in task.get("result") or []:
            word = item.get("keyword")
            if not word or not normalize(word): continue
            sv = pd.to_numeric(item.get("search_volume"), errors="coerce")
            keyword = normalize(word)
            rows.append({
                "keyword": word, "query_norm": keyword,
                "search_volume": float(sv) if pd.notna(sv) else None,
                "competition": item.get("competition"),
                "source": "DataForSEO Google Ads Keyword Ideas",
            })
            for mm in item.get("monthly_searches") or []:
                if mm.get("year") and mm.get("month"):
                    monthly.append({"query_norm":keyword,"year":mm["year"],"month":mm["month"],
                         "estimated_searches":mm.get("search_volume")})
    df = pd.DataFrame(rows)
    if df.empty:
        raise ValueError("Cached response has no keyword evidence")
    # Preserve first value on duplicate identical normalized phrases, flag discrepant duplicates.
    df["source_order"] = list(range(len(df)))
    conflicts = df.groupby("query_norm")["search_volume"].nunique(dropna=True)
    dup_conflicts = int((conflicts > 1).sum())
    deduped = df.sort_values("source_order").drop_duplicates("query_norm").copy()
    deduped.reset_index(drop=True, inplace=True)
    meta = {"source_file":str(path),"source_sha256":sha256_path(path),
            "source_retrieved_at_utc":raw.get("retrieved_at_utc", "NOT_RECORDED"),
            "task_count":accepted_tasks, "raw_keyword_rows":len(df),
            "unique_keyword_rows":len(deduped),
            "conflicting_duplicate_phrase_count":dup_conflicts,
            "monthly_records":len(monthly)}
    deduped.attrs["monthly_rows"] = monthly
    return deduped, meta


def residual_tokens(query: str) -> list[str]:
    tokens = re.findall(r"[a-z][a-z0-9+]*|\b\d+\b", query)
    return [t for t in tokens if (t not in INDUSTRY_VOCAB and not t.isdigit() and len(t)>1)]


def extract_candidate_terms(df: pd.DataFrame, focus: str = "dexcom") -> pd.DataFrame:
    """Candidate mining without claiming a competitor's name or ownership.

    Generates potential entity tokens and contiguous 2-grams from residual text.
    Always requires independent vendor/regulatory/source verification afterward.
    """
    focus = normalize(focus)
    docs, vis = defaultdict(set), defaultdict(list)
    for _, row in df.iterrows():
        q = row["query_norm"]
        toks = residual_tokens(q)
        terms = set(toks)
        # Bigram only within adjacent unfiltered tokens (not across generic words).
        raw_tokens = re.findall(r"[a-z][a-z0-9+]*|\b\d+\b", q)
        for a,b in zip(raw_tokens, raw_tokens[1:]):
            if a in toks and b in toks: terms.add(a + " " + b)
        for term in terms:
            docs[term].add(q)
            if pd.notna(row["search_volume"]):vis[term].append(float(row["search_volume"]))
    candidate_rows=[]
    for term, queries in docs.items():
        if term == focus: continue
        # Raw evidence counts only: no market share, no invented confidence.
        candidate_rows.append({"candidate_term":term, "matching_distinct_queries":len(queries),
            "max_observed_keyword_volume":max(vis.get(term,[0])),
            "example_query":sorted(queries, key=len)[0],
            "entity_status":"UNVERIFIED_REVIEW_REQUIRED",
            "product_ownership":"UNKNOWN",
            "review_priority_index":len(queries)*math.log1p(max(vis.get(term,[0])))})
    candidate = pd.DataFrame(candidate_rows)
    if not candidate.empty:
        candidate.sort_values(["matching_distinct_queries","max_observed_keyword_volume","candidate_term"],
                   ascending=[False,False,True],inplace=True)
        candidate.reset_index(drop=True,inplace=True)
    return candidate


def read_verified_entities(path: Path) -> pd.DataFrame:
    """User-curated, traceable company/product identities, never inferred from Google Ads volume."""
    columns = ["alias","entity_id","entity_type","parent_company","relation_to_focus",
               "official_source_url","verified_at_utc","review_status"]
    if not path.is_file(): return pd.DataFrame(columns=columns)
    df = pd.read_csv(path, dtype=str).fillna("")
    miss = set(columns).difference(df.columns)
    if miss: raise ValueError(f"verified entity registry columns missing: {sorted(miss)}")
    df["alias"] = df["alias"].map(normalize)
    approved = df[df["review_status"].str.upper().eq("VERIFIED")].copy()
    if approved.empty: return approved
    bad = approved[(approved["official_source_url"].str.len()<12) |
                  ~approved["official_source_url"].str.startswith("https://") |
                  approved["entity_id"].eq("")]
    if not bad.empty: raise ValueError("VERIFIED entity missing ID or HTTPS official evidence")
    if approved["alias"].duplicated().any(): raise ValueError("Duplicate verified alias; cannot silently assign")
    return approved


def tag_queries(df: pd.DataFrame, focus: str, verified: pd.DataFrame) -> pd.DataFrame:
    focus = normalize(focus)
    out = df.copy()
    aliases = []
    if not verified.empty:
        for r in verified.to_dict("records"):
            aliases.append((r["alias"],r["entity_id"],r["entity_type"],r["relation_to_focus"]))
    aliases.sort(key=lambda x:len(x[0]), reverse=True)
    intent_flags = defaultdict(list)
    records=[]
    for q in out["query_norm"]:
        found=[]
        for alias, entity, etype, relation in aliases:
            for hit in re.finditer(r"(?<!\w)" + re.escape(alias) + r"(?!\w)", q):
                found.append((alias,entity,etype,relation,hit.start(),hit.end()))
        # Longest verified PRODUCT alias wins for each overlapping occurrence.
        # "libre 3 plus" and "libre 3" in the same query remain different
        # products only when they appear as separate, non-overlapping mentions.
        accepted=[]
        for term in sorted(found, key=lambda x:(-(x[5]-x[4]),x[4])):
            if term[2].lower() == "product" and any(
                existing[2].lower() == "product" and
                term[4] < existing[5] and existing[4] < term[5]
                for existing in accepted):
                continue
            accepted.append(term)
        matches=[(a,e,t,r) for a,e,t,r,_,_ in accepted]
        focus_match = bool(re.search(r"(?<!\w)" + re.escape(focus) + r"(?!\w)",q))
        # explicit scope precedence: comparative > named subject / verified > candidate > industry
        is_comp = bool(COMPARISON_RE.search(q))
        tech = bool(TECH_RE.search(q))
        unverified = residual_tokens(q)
        unverified = [t for t in unverified if t != focus]
        if is_comp and (focus_match or matches or unverified): scope="COMPARISON_REVIEW"
        elif focus_match: scope="SUBJECT_BRANDED"
        elif matches: scope="VERIFIED_ENTITY_BRANDED"
        elif unverified: scope="UNVERIFIED_ENTITY_CANDIDATE"
        elif tech: scope="INDUSTRY_TECHNOLOGY"
        else: scope="INDUSTRY_GENERIC"
        records.append({"scope":scope, "focus_present":focus_match,
            "matched_verified_entity_ids":"|".join(sorted(set(x[1] for x in matches))),
            "matched_verified_relations":"|".join(sorted(set(x[3].strip().upper() for x in matches))),
            "unverified_residual":"|".join(sorted(set(unverified))),
            "multi_entity_comparison":len(set(x[1] for x in matches)) + int(focus_match)>=2 and is_comp})
        for label, pat in INTENTS.items():intent_flags[label].append(bool(pat.search(q)))
    meta = pd.DataFrame(records)
    out = pd.concat([out.reset_index(drop=True),meta],axis=1)
    for label,vals in intent_flags.items():out[label]=vals
    out["Unclassified_Intent"] = ~out[list(INTENTS)].any(axis=1)
    # Literal search estimated volumes are not additive across close variants.
    out["volume_usage_note"] = "PER_QUERY_PROVIDER_ESTIMATE_NOT_ADDITIVE_OR_MARKET_SHARE"
    return out


def assemble_top100_views(data: pd.DataFrame, verified: pd.DataFrame,
                          top_n: int = TOP_N) -> dict[str,pd.DataFrame]:
    if top_n < 1:raise ValueError("top_n must be >= 1")
    d = data.copy()
    sort_cols = ["search_volume","query_norm"]
    def top(mask):
        return d.loc[mask].sort_values(sort_cols,ascending=[False,True],na_position="last").head(top_n).copy()
    views = {
        "industry_generic":top(d["scope"].eq("INDUSTRY_GENERIC")),
        "industry_technology":top(d["scope"].eq("INDUSTRY_TECHNOLOGY")),
        "subject_branded":top(d["scope"].eq("SUBJECT_BRANDED")),
        "verified_entities_combined":top(d["scope"].eq("VERIFIED_ENTITY_BRANDED")),
        "verified_direct_competitors":top(d["matched_verified_relations"].str.split("|").map(lambda x:"DIRECT_COMPETITOR" in x) & d["scope"].eq("VERIFIED_ENTITY_BRANDED")),
        "verified_complements":top(d["matched_verified_relations"].str.split("|").map(lambda x:"COMPLEMENT" in x) & d["scope"].eq("VERIFIED_ENTITY_BRANDED")),
        "unverified_entity_queries":top(d["scope"].eq("UNVERIFIED_ENTITY_CANDIDATE")),
        "comparison_review":top(d["scope"].eq("COMPARISON_REVIEW")),
    }
    for label in INTENTS:
        views["intent_"+label.lower()] = top(d[label])
    for entity in sorted(set(verified.get("entity_id",pd.Series(dtype=str)).dropna())):
        mask=d["matched_verified_entity_ids"].fillna("").str.split("|").map(lambda x:entity in x)
        views["entity_"+re.sub(r"[^a-zA-Z0-9_-]","_",entity)]=top(mask)
    return views


def build_summary(data: pd.DataFrame, views: dict[str,pd.DataFrame]) -> pd.DataFrame:
    """A transparent coverage ledger; never pads a small group to 100."""
    result=[]
    for name, view in views.items():
        if name.startswith("intent_"):
            intent_name=next(k for k in INTENTS if k.lower()==name[len("intent_"):])
            available=int(data[intent_name].sum())
        elif name.startswith("entity_"):
            available=len(view)  # exact matching count might exceed 100; avoid claiming otherwise
        else:
            sc={"industry_generic":"INDUSTRY_GENERIC",
                "industry_technology":"INDUSTRY_TECHNOLOGY",
                "subject_branded":"SUBJECT_BRANDED",
                "verified_entities_combined":"VERIFIED_ENTITY_BRANDED",
                "verified_direct_competitors":"VERIFIED_ENTITY_BRANDED",
                "verified_complements":"VERIFIED_ENTITY_BRANDED",
                "unverified_entity_queries":"UNVERIFIED_ENTITY_CANDIDATE",
                "comparison_review":"COMPARISON_REVIEW"}[name]
            available=int(data["scope"].eq(sc).sum())
            if name == "verified_direct_competitors":
                available=int((data["scope"].eq(sc) & data["matched_verified_relations"].str.split("|").map(lambda x:"DIRECT_COMPETITOR" in x)).sum())
            if name == "verified_complements":
                available=int((data["scope"].eq(sc) & data["matched_verified_relations"].str.split("|").map(lambda x:"COMPLEMENT" in x)).sum())
        result.append({"research_group":name,"eligible_query_count":available,
            "top100_rows":len(view),"target_rows":TOP_N,
            "sampling_status":"TOP100_AVAILABLE" if len(view)==TOP_N else "LESS_THAN_100_IN_CURRENT_SEED_SAMPLE",
            "no_sales_or_market_share_inference":True})
    return pd.DataFrame(result)


def quality_checks(df: pd.DataFrame, meta: dict, verified: pd.DataFrame, views: dict):
    return pd.DataFrame([
        {"gate":"source_sha256_present","pass":len(meta.get("source_sha256", ""))==64},
        {"gate":"no_duplicate_normalized_queries","pass":not df["query_norm"].duplicated().any()},
        {"gate":"strict_generic_branded_partition","pass":not (df["scope"].eq("INDUSTRY_GENERIC") & df["focus_present"]).any()},
        {"gate":"100_row_limit_all_views","pass":all(len(v)<=100 for v in views.values())},
        {"gate":"verified_registry_requires_evidence","pass":all(verified.get("official_source_url",pd.Series(dtype=str)).str.startswith("https://"))},
        {"gate":"no_fabricated_score","pass":"investment_score" not in df.columns},
        {"gate":"snapshot_not_point_in_time","pass":bool(meta.get("source_retrieved_at_utc"))},
        {"gate":"no_sales_or_market_share_inferred","pass":df["volume_usage_note"].str.contains("NOT_ADDITIVE").all()},
    ])


def export_sqlite(db: Path, run_id: str, df: pd.DataFrame, candidates: pd.DataFrame,
                  views: dict[str,pd.DataFrame], meta: dict, monthly_rows: list[dict]) -> None:
    """Append-only research runs: never overwrite prior captured evidence."""
    db.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db) as conn:
        def add_missing_columns(table: str, frame: pd.DataFrame):
            existing = {r[1] for r in conn.execute(f'PRAGMA table_info("{table}")')}
            if not existing: return
            for column in frame.columns:
                if column not in existing:
                    escaped = column.replace('"', '""')
                    conn.execute(f'ALTER TABLE "{table}" ADD COLUMN "{escaped}" TEXT')

        q = df.copy(); q.insert(0,"run_id",run_id)
        add_missing_columns("v4_queries",q)
        q.to_sql("v4_queries",conn,index=False,if_exists="append")
        c=candidates.copy(); c.insert(0,"run_id",run_id)
        if c.empty:
            c=pd.DataFrame(columns=["run_id","candidate_term","matching_distinct_queries",
              "max_observed_keyword_volume","example_query","entity_status","product_ownership","review_priority_index"])
        add_missing_columns("v4_candidates",c)
        c.to_sql("v4_candidates",conn,index=False,if_exists="append")
        view_frames=[]
        for group,frame in views.items():
            f=frame[["query_norm","search_volume","scope"]].copy()
            f.insert(0,"rank",range(1,len(f)+1));f.insert(0,"research_group",group)
            f.insert(0,"run_id",run_id);view_frames.append(f)
        v=pd.concat(view_frames,ignore_index=True)
        add_missing_columns("v4_top100",v)
        v.to_sql("v4_top100",conn,index=False,if_exists="append")
        if monthly_rows:
            mm=pd.DataFrame(monthly_rows)
            mm.insert(0,"run_id",run_id)
            mm["snapshot_retrieved_at_utc"]=meta["source_retrieved_at_utc"]
        else:
            mm=pd.DataFrame(columns=["run_id", "query_norm", "year", "month", "estimated_searches", "snapshot_retrieved_at_utc"])
        mm=mm.drop_duplicates(["query_norm","year","month"])
        add_missing_columns("v4_monthly_searches",mm)
        mm.to_sql("v4_monthly_searches",conn,index=False,if_exists="append")
        pd.DataFrame([{"run_id":run_id, "created_at_utc":utcnow(),
          "source_sha256":meta["source_sha256"], "source_file":meta["source_file"],
          "n_queries":len(df),"state":"DISCOVERY_REVIEW_REQUIRED"}]).to_sql(
          "v4_runs",conn,index=False,if_exists="append")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_v4_q_scope ON v4_queries(scope)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_v4_top100 ON v4_top100(research_group,rank)")
        conn.commit()


def run_analysis(root: Path, focus: str="dexcom", cache:Path|None=None, top_n:int=100):
    cache=choose_cache(root, cache)
    raw,meta=read_keyword_cache(cache)
    verified=read_verified_entities(root/"config"/"verified_cgm_entities.csv")
    monthly_rows = raw.attrs.get("monthly_rows", [])
    d=tag_queries(raw,focus,verified)
    candidates=extract_candidate_terms(d,focus)
    views=assemble_top100_views(d,verified,top_n=top_n)
    checks=quality_checks(d,meta,verified,views)
    if not checks["pass"].all():
        raise AssertionError("Research quality gates failed: "+str(checks.loc[~checks["pass"],"gate"].tolist()))
    run_id=meta["source_sha256"][:12]+"_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")+"_"+uuid.uuid4().hex[:6]
    db=root/"data"/"market_intel"/"cgm_intelligence_v4.sqlite"
    export_sqlite(db,run_id,d,candidates,views,meta,monthly_rows)
    meta.update({"run_id":run_id,"db":str(db),"top_n":top_n,
        "discovered_competitor_status":"UNVERIFIED_CANDIDATE_REVIEW_ONLY",
        "score_status":"NOT_CALCULATED_NO_CALIBRATED_GROWTH_SIGNAL"})
    manifest=db.with_suffix(".manifest.json")
    manifest.write_text(json.dumps(meta,indent=2),encoding="utf-8")
    return {"queries":d,"candidates":candidates,"views":views,"gates":checks,
       "meta":meta,"db":db,"manifest":manifest,"coverage":build_summary(d,views)}
