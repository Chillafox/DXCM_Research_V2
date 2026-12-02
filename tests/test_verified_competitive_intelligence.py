"""Purely synthetic V4 SQLite fixture. Never used for real market conclusions."""
from pathlib import Path
import sqlite3
import sys
import tempfile
import shutil

import pandas as pd

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "src"))
from research.verified_competitive_intelligence_v1 import (
    read_registry, _alias_expressions, match_query, resolve_queries,
    triage_candidates, run, load_v4_sqlite
)


def setup_root(tmp):
    root = Path(tmp)
    (root / "config").mkdir(exist_ok=True)
    for p in (HERE / "config").glob("*.csv"):
        shutil.copy2(p, root / "config" / p.name)
    (root / "data/market_intel").mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(root / "data/market_intel/cgm_intelligence_v4.sqlite")
    q = [
        ("continuous glucose monitoring", "continuous glucose monitoring", 110000, "INDUSTRY_GENERIC"),
        ("cgm device", "cgm device", 20000, "INDUSTRY_GENERIC"),
        ("dexcom g7", "dexcom g7", 140000, "SUBJECT_BRANDED"),
        ("dexcom g7 15 day", "dexcom g7 15 day", 12000, "SUBJECT_BRANDED"),
        ("freestyle libre 3 plus sensor", "freestyle libre 3 plus sensor", 7000, "UNVERIFIED_ENTITY_CANDIDATE"),
        ("libre 3 vs libre 3 plus", "libre 3 vs libre 3 plus", 200, "COMPARISON_REVIEW"),
        ("dexcom g7 vs libre 3", "dexcom g7 vs libre 3", 140, "COMPARISON_REVIEW"),
        ("simplera cgm", "simplera cgm", 700, "UNVERIFIED_ENTITY_CANDIDATE"),
        ("simplera sync sensor", "simplera sync sensor", 200, "UNVERIFIED_ENTITY_CANDIDATE"),
        ("omnipod 5 dexcom g7 compatible", "omnipod 5 dexcom g7 compatible", 320, "COMPARISON_REVIEW"),
        ("eversense 365", "eversense 365", 100, "UNVERIFIED_ENTITY_CANDIDATE"),
        ("newest low arrow cgm", "newest low arrow cgm", 200, "UNVERIFIED_ENTITY_CANDIDATE"),
        ("g7 suv", "g7 suv", 300, "UNVERIFIED_ENTITY_CANDIDATE"),
        ("g7 sensor", "g7 sensor", 90, "SUBJECT_BRANDED"),
        ("stelo by dexcom cost", "stelo by dexcom cost", 590, "SUBJECT_BRANDED"),
    ]
    pd.DataFrame([{"run_id":"v4_test_run","query_norm":n,"keyword":k,"search_volume":v,"scope":s} for n,k,v,s in q]).to_sql("v4_queries",conn,index=False)
    pd.DataFrame([{"run_id":"v4_test_run","candidate_term":t,"matching_distinct_queries":c,
                  "max_observed_keyword_volume":vol,"example_query":example} for t,c,vol,example in [
        ("libre",6,7000,"libre 3 plus"),("newest",2,200,"newest low arrow cgm"),
        ("simplera",2,700,"simplera cgm"),("randombrand",3,90,"randombrand cgm")
    ]]).to_sql("v4_candidates",conn,index=False)
    pd.DataFrame([{"run_id":"v4_test_run", "created_at_utc":"2026-11-16T00:00:00Z",
                   "source_sha256":"a"*64,"source_file":"synthetic_fixture.json", "n_queries":len(q),
                   "state":"DISCOVERY_REVIEW_REQUIRED"}]).to_sql("v4_runs",conn,index=False)
    conn.close()
    return root


def test_registry_and_alias_structure():
    entities, aliases, relationships = read_registry(HERE/"config")
    assert len(entities) >= 15
    assert all(aliases.entity_id.isin(entities.entity_id))
    assert "freestyle.abbott" in entities.attrs["reviewed_domains"]
    assert relationships.relation_type.eq("INTEGRATES_WITH").all()


def test_exact_longest_alias():
    _,aliases,_ = read_registry(HERE/"config")
    expr = _alias_expressions(aliases)
    res,_=match_query("Freestyle Libre 3 Plus sensor",expr)
    assert [x["entity_id"] for x in res] == ["ABBOTT_LIBRE_3_PLUS"]


def test_same_brand_two_models_are_distinct():
    _, aliases, _ = read_registry(HERE/"config")
    res,_=match_query("libre 3 vs libre 3 plus",_alias_expressions(aliases))
    assert {x["entity_id"] for x in res}=={"ABBOTT_LIBRE_3", "ABBOTT_LIBRE_3_PLUS"}


def test_similar_medtronic_models_are_distinct():
    _,aliases,_ = read_registry(HERE/"config")
    expr = _alias_expressions(aliases)
    assert [x["entity_id"] for x in match_query("simplera sync sensor",expr)[0]] == ["MEDTRONIC_SIMPLERA_SYNC"]
    assert [x["entity_id"] for x in match_query("simplera cgm",expr)[0]] == ["MEDTRONIC_SIMPLERA"]


def test_short_alias_context_restriction():
    _,aliases,_ = read_registry(HERE/"config")
    expr=_alias_expressions(aliases)
    assert match_query("g7 suv",expr)[0]==[]
    assert "DEXCOM_G7" in [x["entity_id"] for x in match_query("g7 sensor",expr)[0]]


def test_complement_not_competitor():
    entities,aliases,_=read_registry(HERE/"config")
    q=pd.DataFrame([{"query_norm":"omnipod 5 dexcom g7 compatible","keyword":"omnipod 5 dexcom g7 compatible","search_volume":50,"scope":"COMPARISON_REVIEW"}])
    r,m,_=resolve_queries(q,entities,aliases)
    assert r.iloc[0].direct_rival_products==0
    assert r.iloc[0].complementary_mentions==1
    assert r.iloc[0].verified_company_count==2


def test_industry_generic_stays_generic():
    entities,aliases,_=read_registry(HERE/"config")
    q=pd.DataFrame([{"query_norm":"cgm device","keyword":"cgm device","search_volume":1000,"scope":"INDUSTRY_GENERIC"}])
    r,m,_=resolve_queries(q,entities,aliases)
    assert r.iloc[0].research_layer=="UNRESOLVED_OR_GENERIC"
    assert m.empty


def test_unknown_does_not_become_verified():
    _,aliases,_=read_registry(HERE/"config")
    c=pd.DataFrame([{"candidate_term":"randombrand","matching_distinct_queries":7,
                     "max_observed_keyword_volume":1000,"example_query":"randombrand cgm"}])
    t=triage_candidates(c,aliases)
    assert t.iloc[0].triage_status=="UNVERIFIED_IDENTITY_REVIEW"
    assert t.iloc[0].verified_entity_ids==""


def test_v4_runner_is_read_only_and_idempotent():
    with tempfile.TemporaryDirectory() as tmp:
        root=setup_root(tmp)
        db=root/"data/market_intel/cgm_intelligence_v4.sqlite"
        q0,c0,_=load_v4_sqlite(db)
        result=run(root)
        assert result["gates"]["pass"].all()
        assert result["manifest"]["paid_requests_made"]==0
        assert result["manifest"]["new_record_written"]
        assert "INSULET_OMNIPOD5" in set(result["mentions"].entity_id)
        assert "ABBOTT_LIBRE_3_PLUS" in set(result["mentions"].entity_id)
        assert result["queries"].query("query_norm == 'dexcom g7 vs libre 3'").iloc[0].explicit_company_comparison
        result2=run(root)
        assert not result2["manifest"]["new_record_written"]
        q1,c1,_=load_v4_sqlite(db)
        assert len(q0)==len(q1) and len(c0)==len(c1)
        with sqlite3.connect(result["db"]) as c:
            assert c.execute("SELECT count(*) FROM v5_runs").fetchone()[0] == 1


def test_coverage_no_sum_of_search_volume():
    with tempfile.TemporaryDirectory() as tmp:
        r=run(setup_root(tmp))
        assert "sum_search_volume" not in r["coverage"].columns
        assert r["coverage"].top100_rows.le(100).all()
        assert len(r["plan"])>0
        assert not r["plan"].paid_requests_enabled.any()


def test_qc_checks_block_missing_source():
    with tempfile.TemporaryDirectory() as tmp:
        root=setup_root(tmp)
        p=root/"config"/"verified_product_entities.csv"
        d=pd.read_csv(p)
        d.loc[0,"official_source_url"]="http://unverified.com"
        d.to_csv(p,index=False)
        try:
            run(root)
            assert False,"invalid registry should raise"
        except ValueError as exc:
            assert "primary source" in str(exc)


def test_internal_model_comparison_not_cross_company():
    entities, aliases, _=read_registry(HERE/"config")
    q=pd.DataFrame([{"query_norm":"libre 3 vs libre 3 plus","keyword":"libre 3 vs libre 3 plus","search_volume":50,"scope":"COMPARISON_REVIEW"}])
    r,_,_=resolve_queries(q,entities,aliases)
    assert r.iloc[0].explicit_internal_model_comparison
    assert not r.iloc[0].explicit_company_comparison
