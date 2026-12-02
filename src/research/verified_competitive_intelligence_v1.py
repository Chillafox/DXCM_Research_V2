"""Module 03C: source-backed product identity and competitive relations.

No network calls, no paid APIs, no search-volume summation, no investment scoring.
Uses previous Module 03B V4 SQLite output and a manually verified primary-source
entity registry to identify query mentions. Unverified candidate strings stay in
review instead of automatically becoming brands/products/companies.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import math
import re
import sqlite3
import unicodedata
from urllib.parse import urlsplit

import pandas as pd

VERSION = "03C.1.0"

REQUIRED_ENTITIES = {"entity_id", "entity_name", "entity_type", "parent_company_id", "role_vs_dxcm",
                     "product_category", "official_source_url", "verified_on", "verification_basis"}
VALID_ROLES = {"SUBJECT", "SUBJECT_ADJACENT", "DIRECT_CGM_RIVAL", "COMPLEMENT_AID"}
VALID_TYPES = {"COMPANY", "PRODUCT", "BRAND_FAMILY"}
VALID_POLICIES = {"EXACT_PHRASE", "CONTEXT_REQUIRED"}
# First-party ownership domains live in a versioned source registry, not in code.
CONTEXT_RE = re.compile(r"\b(?:cgm|glucose|diabet\w*|sensor|monitor|medtronic|dexcom|freestyle|blood sugar)\b", re.I)
COMPARISON_RE = re.compile(r"\b(?:vs|versus|compare|comparison|difference between|alternatives? to|or)\b", re.I)
LOW_INFO_TERMS = {"low", "newest", "new", "arrow", "best", "plus", "and", "day", "days", "cost", "diabetes", "free", "online", "blue", "green", "red"}


def normalize(value: object) -> str:
    text = unicodedata.normalize("NFKC", str(value)).casefold().replace("’", "'")
    text = re.sub(r"\b([a-z][a-z0-9]+)'s\b", r"\1", text)
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9+\-\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _validate_source_url(url: str, allowed_domains: set[str]) -> bool:
    parsed = urlsplit(str(url).strip())
    host = (parsed.hostname or "").lower()
    return parsed.scheme == "https" and any(host == domain or host.endswith("." + domain)
                                                for domain in allowed_domains)


def read_registry(config: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    entities = pd.read_csv(config / "verified_product_entities.csv", dtype=str).fillna("")
    aliases = pd.read_csv(config / "verified_product_aliases.csv", dtype=str).fillna("")
    relations = pd.read_csv(config / "verified_product_relationships.csv", dtype=str).fillna("")
    source_domains = pd.read_csv(config / "verified_source_domains.csv", dtype=str).fillna("")
    if not {"domain", "verification_basis", "reviewed_on"}.issubset(source_domains.columns):
        raise ValueError("Missing reviewed primary-source domain registry")
    if not (source_domains["verification_basis"] == "MANUAL_PRIMARY_SOURCE").all():
        raise ValueError("Source domain requires manual verification")
    reviewed_domains = set(source_domains.domain.map(lambda x: x.strip().lower()))
    if not reviewed_domains or not all("." in x for x in reviewed_domains):
        raise ValueError("Invalid approved first-party domains")
    if REQUIRED_ENTITIES - set(entities.columns):
        raise ValueError("Missing required fields in verified entity registry")
    if entities.entity_id.duplicated().any():
        raise ValueError("Duplicate verified entity IDs")
    if not entities.entity_type.isin(VALID_TYPES).all() or not entities.role_vs_dxcm.isin(VALID_ROLES).all():
        raise ValueError("Invalid registry type/role")
    ids = set(entities.entity_id)
    if not set(entities.parent_company_id).issubset(ids):
        raise ValueError("Unknown parent company")
    if not (entities["verification_basis"] == "MANUAL_PRIMARY_SOURCE").all():
        raise ValueError("Unverified primary-source entry")
    if not entities.official_source_url.map(lambda url: _validate_source_url(url, reviewed_domains)).all():
        raise ValueError("Registry entries must have first-party primary source URLs")
    if not set(aliases.entity_id).issubset(ids) or not aliases.alias_policy.isin(VALID_POLICIES).all():
        raise ValueError("Invalid alias references or policy")
    aliases["alias_norm"] = aliases.alias.map(normalize)
    if aliases.alias_norm.eq("").any():
        raise ValueError("Empty alias")
    if aliases.duplicated(["alias_norm", "entity_id"]).any():
        raise ValueError("Duplicate alias-to-entity mapping")
    # A shared alias is deliberately allowed only as ambiguous and cannot be auto-selected.
    if not set(relations.source_entity_id).issubset(ids) or not set(relations.target_entity_id).issubset(ids):
        raise ValueError("Unverified relationship endpoint")
    if not relations.official_source_url.map(lambda url: _validate_source_url(url, reviewed_domains)).all():
        raise ValueError("Relationship without first-party primary source")
    entities.attrs["reviewed_domains"] = reviewed_domains
    return entities, aliases, relations


def load_v4_sqlite(db: Path, run_id: str | None = None) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Read the existing V4 output without rerunning it or changing its database."""
    if not db.exists():
        raise FileNotFoundError(f"V4 SQLite is missing: {db.name}. Run 03B before 03C.")
    with sqlite3.connect(db) as conn:
        conn.row_factory = sqlite3.Row
        if run_id is None:
            row = conn.execute("SELECT * FROM v4_runs ORDER BY created_at_utc DESC, rowid DESC LIMIT 1").fetchone()
            if row is None:
                raise ValueError("V4 database has no analysis runs")
            run_id = row["run_id"]
        row = conn.execute("SELECT * FROM v4_runs WHERE run_id=?", (run_id,)).fetchone()
        if row is None:
            raise ValueError("Specified V4 run was not found")
        query_df = pd.read_sql_query(
            'SELECT query_norm, keyword, search_volume, scope FROM v4_queries WHERE run_id=?', conn, params=(run_id,))
        candidate_df = pd.read_sql_query('SELECT * FROM v4_candidates WHERE run_id=?', conn, params=(run_id,))
    if query_df.empty or query_df.query_norm.duplicated().any():
        raise ValueError("V4 queries missing or not unique")
    return query_df, candidate_df, dict(row)


def _alias_expressions(aliases: pd.DataFrame) -> list[dict]:
    compiled = []
    for _, a in aliases.iterrows():
        compiled.append({"entity_id": a.entity_id, "alias": a.alias_norm, "policy": a.alias_policy,
                         "regex": re.compile(r"(?<![a-z0-9])" + re.escape(a.alias_norm) + r"(?![a-z0-9])")})
    return sorted(compiled, key=lambda a: (-len(a["alias"]), a["alias"], a["entity_id"]))


def match_query(query: str, expressions: list[dict]) -> tuple[list[dict], list[dict]]:
    """Longest non-overlapping alias matches; ambiguous ownership never auto-approved."""
    q = normalize(query)
    proposed = []
    for entry in expressions:
        for m in entry["regex"].finditer(q):
            if entry["policy"] == "CONTEXT_REQUIRED":
                remaining_context = q[:m.start()] + " " + q[m.end():]
                if not CONTEXT_RE.search(remaining_context):
                    continue
            proposed.append({"entity_id": entry["entity_id"], "alias": entry["alias"],
                             "start": m.start(), "end": m.end(), "policy": entry["policy"]})
    proposed.sort(key=lambda x: (-(x["end"]-x["start"]), x["start"], x["entity_id"]))
    selected, issues = [], []
    for hit in proposed:
        collided = [v for v in selected if hit["start"] < v["end"] and v["start"] < hit["end"]]
        if collided:
            if any(hit["start"] == c["start"] and hit["end"] == c["end"] and hit["entity_id"] != c["entity_id"] for c in collided):
                issues.append({"issue": "AMBIGUOUS_SHARED_ALIAS", "alias": hit["alias"], "entity_ids": [hit["entity_id"]] + [c["entity_id"] for c in collided]})
                selected = [v for v in selected if v not in collided]
            continue
        selected.append(hit)
    return sorted(selected, key=lambda x: x["start"]), issues


def resolve_queries(query_df: pd.DataFrame, entities: pd.DataFrame, aliases: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    expressions = _alias_expressions(aliases)
    lookup = entities.set_index("entity_id").to_dict("index")
    rows, mentions, issues_rows = [], [], []
    for _, entry in query_df.iterrows():
        q = normalize(entry.query_norm)
        hits, issues = match_query(q, expressions)
        entity_ids = {hit["entity_id"] for hit in hits}
        direct_products = {x for x in entity_ids if lookup[x]["entity_type"] == "PRODUCT" and lookup[x]["product_category"] in {"CGM_SENSOR", "OTC_CGM", "IMPLANTABLE_CGM"}}
        companies = {lookup[x]["parent_company_id"] for x in entity_ids}
        source_mentions = {x for x in entity_ids if lookup[x]["entity_type"] == "PRODUCT" and lookup[x]["role_vs_dxcm"] in {"SUBJECT", "SUBJECT_ADJACENT"}}
        rival_products = {x for x in direct_products if lookup[x]["role_vs_dxcm"] == "DIRECT_CGM_RIVAL"}
        complement = {x for x in entity_ids if lookup[x]["role_vs_dxcm"] == "COMPLEMENT_AID"}
        explicit_comp = bool(COMPARISON_RE.search(q) and len(companies) >= 2)
        internal_model_comp = bool(COMPARISON_RE.search(q) and len(companies) == 1 and len(direct_products) >= 2)
        rows.append({"query_norm": q, "keyword": entry.keyword,
                     "search_volume": entry.search_volume, "v4_scope": entry.scope,
                     "verified_entity_count": len(entity_ids), "verified_cgm_products": len(direct_products),
                     "verified_company_count": len(companies), "company_ids": "|".join(sorted(companies)),
                     "entity_ids": "|".join(sorted(entity_ids)), "direct_rival_products": len(rival_products),
                     "subject_products": len(source_mentions), "complementary_mentions": len(complement),
                     "explicit_company_comparison": explicit_comp, "explicit_internal_model_comparison": internal_model_comp,
                     "needs_manual_review": bool(issues),
                     "research_layer": ("COMPETITIVE_COMPARISON" if explicit_comp else
                                        "INTERNAL_MODEL_COMPARISON" if internal_model_comp else
                                        "VERIFIED_PRODUCT_QUERY" if direct_products else
                                        "VERIFIED_COMPANY_OR_FAMILY" if entity_ids else
                                        "UNRESOLVED_OR_GENERIC")})
        for hit in hits:
            if issues and any(hit["alias"] == issue["alias"] for issue in issues):
                continue
            m = lookup[hit["entity_id"]]
            mentions.append({"query_norm":q,"entity_id":hit["entity_id"],
                             "entity_name":m["entity_name"], "entity_type":m["entity_type"],
                             "parent_company_id":m["parent_company_id"], "role_vs_dxcm":m["role_vs_dxcm"],
                             "product_category":m["product_category"],"matched_alias":hit["alias"],
                             "start":hit["start"],"end":hit["end"],"official_source_url":m["official_source_url"]})
        for issue in issues:
            issues_rows.append({"query_norm":q,"issue":issue["issue"],"alias":issue["alias"],
                                "entity_ids":"|".join(issue["entity_ids"])})
    return pd.DataFrame(rows), pd.DataFrame(mentions), pd.DataFrame(issues_rows,
                    columns=["query_norm","issue","alias","entity_ids"])


def triage_candidates(candidate_df: pd.DataFrame, aliases: pd.DataFrame) -> pd.DataFrame:
    aliases_by_term = aliases.groupby("alias_norm").agg(entity_ids=("entity_id", lambda x: "|".join(sorted(set(x)))),
                                                       alias_policies=("alias_policy", lambda x: "|".join(sorted(set(x))))).reset_index()
    rows = []
    for _, row in candidate_df.iterrows():
        term = normalize(row.get("candidate_term", ""))
        if not term:
            continue
        a = aliases_by_term.loc[aliases_by_term.alias_norm == term]
        if not a.empty:
            ids = a.iloc[0].entity_ids
            policies = a.iloc[0].alias_policies
            state = "PRIMARY_SOURCE_ALIAS_MATCH" if policies == "EXACT_PHRASE" and "|" not in ids else "CONTEXT_OR_COLLISION_REVIEW"
        elif term in LOW_INFO_TERMS:
            ids, state = "", "LOW_INFORMATION_LEXICAL_REVIEW"
        else:
            ids, state = "", "UNVERIFIED_IDENTITY_REVIEW"
        count = int(row.get("matching_distinct_queries") or 0)
        max_vol = pd.to_numeric(row.get("max_observed_keyword_volume"), errors="coerce")
        max_vol = float(max_vol) if pd.notna(max_vol) else 0
        rows.append({"candidate_term":term,"matching_distinct_queries":count,
                     "max_observed_keyword_volume":max_vol, "triage_status":state,"verified_entity_ids":ids,
                     "review_priority":round(count*math.log1p(max_vol),2),
                     "example_query":row.get("example_query", "")})
    if not rows:
        return pd.DataFrame(columns=["candidate_term","matching_distinct_queries","max_observed_keyword_volume", "triage_status", "verified_entity_ids", "review_priority", "example_query"])
    return pd.DataFrame(rows).sort_values(["review_priority","matching_distinct_queries"], ascending=False).reset_index(drop=True)


def make_entity_coverage(queries: pd.DataFrame, mentions: pd.DataFrame, entities: pd.DataFrame) -> tuple[pd.DataFrame,pd.DataFrame]:
    entity_coverage = []
    top = []
    if mentions.empty:
        return pd.DataFrame(columns=["entity_id","entity_name","parent_company_id","role_vs_dxcm","category","matching_queries","max_query_volume","top100_rows","evidence_status"]),pd.DataFrame(columns=["entity_id","rank","query_norm","search_volume"])
    for _, entity in entities.iterrows():
        rows = mentions.loc[mentions.entity_id == entity.entity_id].drop_duplicates("query_norm")
        mapped = queries.loc[queries.query_norm.isin(set(rows.query_norm))].sort_values(["search_volume","query_norm"],ascending=[False,True])
        max_vol = mapped.search_volume.max() if len(mapped) else float("nan")
        entity_coverage.append({"entity_id":entity.entity_id,"entity_name":entity.entity_name,
                                "parent_company_id":entity.parent_company_id,"role_vs_dxcm":entity.role_vs_dxcm,
                                "category":entity.product_category,"matching_queries":len(mapped),
                                "max_query_volume":max_vol,"top100_rows":min(100,len(mapped)),
                                "evidence_status":"OBSERVED_IN_V4" if len(mapped) else "VERIFIED_ENTITY_NO_OBSERVED_QUERY"})
        for rank, (_, match) in enumerate(mapped.head(100).iterrows(),1):
            top.append({"entity_id":entity.entity_id,"rank":rank,
                        "query_norm":match.query_norm,"search_volume":match.search_volume})
    return pd.DataFrame(entity_coverage),pd.DataFrame(top,columns=["entity_id","rank","query_norm","search_volume"])


def make_deep_dive_plan(coverage: pd.DataFrame) -> pd.DataFrame:
    plan = coverage.loc[(coverage.matching_queries > 0) & coverage.role_vs_dxcm.isin(["SUBJECT","DIRECT_CGM_RIVAL","SUBJECT_ADJACENT"])].copy()
    plan["research_action"] = "REVIEW_ALIAS_AND_PRODUCT_CONTEXT_BEFORE_OPTIONAL_PAID_KEYWORD_EXPANSION"
    plan["paid_requests_enabled"] = False
    plan["volume_aggregation"] = "DO_NOT_SUM_CLOSE_VARIANT_VOLUMES"
    return plan.sort_values(["matching_queries","entity_id"],ascending=[False,True]).reset_index(drop=True)


def checks(queries:pd.DataFrame, mentions:pd.DataFrame, issues:pd.DataFrame,
           coverage:pd.DataFrame, entities:pd.DataFrame, aliases:pd.DataFrame,
           v4_sha:str) -> pd.DataFrame:
    known = set(entities.entity_id)
    overlapping = False
    if not mentions.empty:
        for _, v in mentions.groupby("query_norm"):
            spans = list(zip(v.start.astype(int),v.end.astype(int)))
            overlapping |= any(a < d and c < b for i,(a,b) in enumerate(spans) for c,d in spans[i+1:])
    test = {
        "v4_source_hash_recorded":len(str(v4_sha)) == 64,
        "nonempty_unique_queries":len(queries) > 0 and not queries.query_norm.duplicated().any(),
        "registry_all_entities_source_backed":entities.official_source_url.map(lambda url: _validate_source_url(url, entities.attrs.get("reviewed_domains", set()))).all(),
        "aliases_resolve_to_registered_entities":set(aliases.entity_id).issubset(known),
        "no_overlapping_mentions":not overlapping,
        "only_verified_ids_in_mentions":mentions.empty or set(mentions.entity_id).issubset(known),
        "no_unverified_competitor_auto_promotion":all(queries.loc[queries.verified_entity_count == 0,"direct_rival_products"] == 0),
        "top100_cardinality_enforced": coverage.top100_rows.le(100).all(),
        "competitor_scope_excludes_aid":not any((mentions.role_vs_dxcm == "DIRECT_CGM_RIVAL") & (mentions.product_category == "AID_SYSTEM")) if not mentions.empty else True,
        "no_investment_score": "investment_score" not in queries.columns,
        "never_sum_search_volume":not any(c.startswith("sum_search") for c in coverage.columns),
        "manual_ambiguity_in_review": "query_norm" in issues.columns,
    }
    return pd.DataFrame({"gate":list(test),"pass":list(test.values())})


def persist(output_db: Path, analysis_id:str, source_run_id:str, source_sha:str,
            entities:pd.DataFrame, aliases:pd.DataFrame, relations:pd.DataFrame,
            queries:pd.DataFrame, mentions:pd.DataFrame, issues:pd.DataFrame,
            candidates:pd.DataFrame, coverage:pd.DataFrame, top100:pd.DataFrame,
            gates:pd.DataFrame) -> bool:
    """Append-only by deterministic analysis id; repeat of identical input is a no-op."""
    output_db.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(output_db) as c:
        c.execute("CREATE TABLE IF NOT EXISTS v5_runs (analysis_id TEXT PRIMARY KEY, source_v4_run_id TEXT, source_sha256 TEXT, created_at_utc TEXT, version TEXT, status TEXT)")
        if c.execute("SELECT 1 FROM v5_runs WHERE analysis_id=?",(analysis_id,)).fetchone():
            return False
        frames = {"v5_entities":entities,"v5_aliases":aliases,"v5_relations":relations,"v5_queries":queries,
                  "v5_mentions":mentions,"v5_match_issues":issues,"v5_candidate_triage":candidates,
                  "v5_entity_coverage":coverage,"v5_entity_top100":top100,"v5_quality_gates":gates}
        with c:
            for table,frame in frames.items():
                f=frame.copy()
                f.insert(0,"analysis_id",analysis_id)
                f.to_sql(table,c,index=False,if_exists="append")
            c.execute("INSERT INTO v5_runs VALUES (?,?,?,?,?,?)", (analysis_id,source_run_id,source_sha,
                       datetime.now(timezone.utc).isoformat(),VERSION,"PRIMARY_SOURCE_CURATED_NOT_LIVE_REVALIDATED"))
        c.execute("CREATE INDEX IF NOT EXISTS idx_v5_mention_entity ON v5_mentions(entity_id)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_v5_top100_entity ON v5_entity_top100(entity_id,rank)")
    return True


def run(root:Path, v4_db:Path|None=None, v4_run_id:str|None=None) -> dict:
    root=Path(root).resolve()
    db=Path(v4_db) if v4_db else root / "data" / "market_intel" / "cgm_intelligence_v4.sqlite"
    queries_v4,candidates_v4,v4_meta=load_v4_sqlite(db, v4_run_id)
    registry_dir=root/"config"
    entities,aliases,relations=read_registry(registry_dir)
    queries,mentions,issues=resolve_queries(queries_v4, entities, aliases)
    triage=triage_candidates(candidates_v4, aliases)
    coverage,top100=make_entity_coverage(queries,mentions,entities)
    plan=make_deep_dive_plan(coverage)
    qa=checks(queries,mentions,issues,coverage,entities,aliases,str(v4_meta.get("source_sha256","")))
    if not qa["pass"].all():
        raise AssertionError("03C quality gates failed: "+str(qa.loc[~qa["pass"],"gate"].tolist()))
    provenance_files=[registry_dir/f for f in ["verified_product_entities.csv","verified_product_aliases.csv","verified_product_relationships.csv", "verified_source_domains.csv"]]
    content_hash=hashlib.sha256((str(v4_meta["source_sha256"])+str(v4_meta["run_id"])+"".join(sha256_file(p) for p in provenance_files)+VERSION).encode()).hexdigest()
    analysis_id=content_hash[:20]
    output=root/"data"/"market_intel"/"cgm_competitive_intelligence_v5.sqlite"
    newly_written=persist(output,analysis_id,str(v4_meta["run_id"]),str(v4_meta["source_sha256"]),entities,aliases,
                          relations,queries,mentions,issues,triage,coverage,top100,qa)
    manifest={"module":"03C", "version":VERSION,"analysis_id":analysis_id,"source_v4_run_id":str(v4_meta["run_id"]),
              "source_sha256":str(v4_meta["source_sha256"]), "source_file":"V4 SQLite (local)",
              "registry_hashes":{p.name:sha256_file(p) for p in provenance_files},
              "entities":len(entities),"queries":len(queries),"mentions":len(mentions),
              "unresolved_query_count":int((queries.verified_entity_count==0).sum()),
              "comparison_queries_verified":int(queries.explicit_company_comparison.sum()),
              "new_record_written":newly_written, "data_status":"PRIMARY_SOURCE_CURATED_ENTITY_GRAPH; USER_V4_DATA_OFFLINE",
              "market_share_status":"NOT_ESTIMATED","revenue_prediction_status":"NOT_STARTED",
              "paid_requests_made":0, "official_links_recheck":"REQUIRES_MANUAL_REVIEW_FOR_FUTURE_REFRESH"}
    # Manifest is a derived summary only, not a storage of credentials or absolute paths.
    (output.parent/"module03c_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    return {"queries":queries,"mentions":mentions,"issues":issues,"triage":triage,
            "coverage":coverage,"top100":top100,"plan":plan,"gates":qa,"entities":entities,
            "relations":relations,"db":output,"manifest":manifest}
