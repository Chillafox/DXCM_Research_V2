import json
from pathlib import Path
import sys

import pandas as pd
import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from research.market_intelligence_v4 import (
    normalize, read_keyword_cache, extract_candidate_terms, read_verified_entities,
    tag_queries, assemble_top100_views, quality_checks, run_analysis)
from research.deep_dive_v4 import planned_seeds, execute_approved_deep_dive


def create_sample(root):
    target=root/"data"/"raw"/"dataforseo"; target.mkdir(parents=True)
    entries=[
     ("CGMS device", 60500),
     ("CGM", 110000),
     ("Dexcom's",165000),
     ("dexcom g7",135000),
     ("Dexcom G7 Sensor",22200),
     ("libre 3 sensor",8100),
     ("libre 3 plus price",1600),
     ("simplera",3600),
     ("simplera cgm",3500),
     ("dexcom vs libre 3",1000),
     ("non invasive glucose monitors",12100),
     ("glucose monitoring system",60500),
     ("glucose monitoring system",60500),
    ]
    content={"retrieved_at_utc":"2026-11-15T15:00:00+00:00","response":{
      "status_code":20000,"tasks":[{"status_code":20000,"result":[
        {"keyword":k,"search_volume":v,"competition":"HIGH",
          "monthly_searches":[{"year":2026,"month":9,"search_volume":v}]} for k,v in entries
      ]}]}}
    file=target/"keyword_discovery_test.json";file.write_text(json.dumps(content))
    return file


def test_normalize_possessive():
    assert normalize("DexCom's ")=="dexcom"


def test_generic_not_competitor(tmp_path):
    file=create_sample(tmp_path)
    df,meta=read_keyword_cache(file)
    q=tag_queries(df,"dexcom",read_verified_entities(tmp_path/"missing.csv"))
    assert q.loc[q.query_norm.eq("cgms device"),"scope"].item()=="INDUSTRY_GENERIC"
    assert q.loc[q.query_norm.eq("dexcom g7"),"scope"].item()=="SUBJECT_BRANDED"
    assert q.loc[q.query_norm.eq("libre 3 sensor"),"scope"].item()=="UNVERIFIED_ENTITY_CANDIDATE"


def test_no_fabricated_competitor_verification(tmp_path):
    file=create_sample(tmp_path)
    df,meta=read_keyword_cache(file)
    q=tag_queries(df,"dexcom",read_verified_entities(tmp_path/"missing.csv"))
    cand=extract_candidate_terms(q)
    assert not cand.empty
    assert (cand.entity_status=="UNVERIFIED_REVIEW_REQUIRED").all()


def test_collision_not_dedup(tmp_path):
    df,meta=read_keyword_cache(create_sample(tmp_path))
    assert len(df)==12
    assert df.query_norm.eq("cgm").sum()==1
    assert df.query_norm.eq("glucose monitoring system").sum()==1
    assert df.loc[df.query_norm.eq("cgms device"),"search_volume"].item()==60500
    assert df.loc[df.query_norm.eq("glucose monitoring system"),"search_volume"].item()==60500


def test_product_variant_separated(tmp_path):
    df,_=read_keyword_cache(create_sample(tmp_path))
    q=tag_queries(df,"dexcom",pd.DataFrame())
    assert q.loc[q.query_norm.eq("libre 3 sensor"),"query_norm"].item()!=q.loc[q.query_norm.eq("libre 3 plus price"),"query_norm"].item()


def test_100_limit_and_insufficient_label(tmp_path):
    result=run_analysis(tmp_path,cache=create_sample(tmp_path))
    assert all(len(v)<=100 for v in result["views"].values())
    assert result["coverage"].sampling_status.eq("LESS_THAN_100_IN_CURRENT_SEED_SAMPLE").all()
    assert result["gates"]["pass"].all()


def test_sqlite_outputs_preserve_history(tmp_path):
    file=create_sample(tmp_path)
    a=run_analysis(tmp_path,cache=file)
    b=run_analysis(tmp_path,cache=file)
    import sqlite3
    with sqlite3.connect(a["db"]) as c:
        assert c.execute("select count(*) from v4_runs").fetchone()[0]==2
        assert c.execute("select count(*) from v4_monthly_searches").fetchone()[0]>=24


def test_live_paid_disabled(tmp_path):
    assert execute_approved_deep_dive(tmp_path, execute=False)["new_calls"]==0
    with pytest.raises(ValueError):execute_approved_deep_dive(tmp_path, execute=True)


def test_verified_requires_source(tmp_path):
    p=tmp_path/"verified.csv"
    p.write_text("alias,entity_id,entity_type,parent_company,relation_to_focus,official_source_url,verified_at_utc,review_status\nlibre,abc,product,unknown,competitor,,2026-11-15,VERIFIED\n")
    with pytest.raises(ValueError):read_verified_entities(p)


def test_verified_entity_has_own_top100(tmp_path):
    file=create_sample(tmp_path)
    p=tmp_path/"config"/"verified_cgm_entities.csv";p.parent.mkdir()
    p.write_text("alias,entity_id,entity_type,parent_company,relation_to_focus,official_source_url,verified_at_utc,review_status\nlibre,entity_libre,brand,example,under_review,https://example.org/evidence,2026-11-15,VERIFIED\n")
    result=run_analysis(tmp_path,cache=file)
    assert "entity_entity_libre" in result["views"]
    assert result["views"]["entity_entity_libre"].query_norm.str.contains("libre").all()


def test_exact_top100_per_independent_scope():
    rows=[]
    for n in range(150):
        rows.append({"keyword":f"cgm device {n}", "query_norm":f"cgm device {n}",
                     "search_volume":10000-n, "competition":"HIGH"})
        rows.append({"keyword":f"dexcom g7 {n}","query_norm":f"dexcom g7 {n}",
                     "search_volume":30000-n,"competition":"HIGH"})
    data=tag_queries(pd.DataFrame(rows),"dexcom",pd.DataFrame())
    groups=assemble_top100_views(data,pd.DataFrame())
    assert len(groups["industry_generic"])==100
    assert len(groups["subject_branded"])==100
    assert not groups["industry_generic"].query_norm.str.contains("dexcom").any()
    assert groups["subject_branded"].query_norm.str.contains("dexcom").all()


def test_company_complement_vs_competitor_is_distinct(tmp_path):
    file=create_sample(tmp_path)
    p=tmp_path/"config"/"verified_cgm_entities.csv";p.parent.mkdir()
    p.write_text("alias,entity_id,entity_type,parent_company,relation_to_focus,official_source_url,verified_at_utc,review_status\nlibre,libre_verified,brand,example,DIRECT_COMPETITOR,https://example.org/one,2026-11-15,VERIFIED\nsimplera,simplera_verified,product,example,COMPLEMENT,https://example.org/two,2026-11-15,VERIFIED\n")
    result=run_analysis(tmp_path,cache=file)
    assert result["views"]["verified_direct_competitors"].query_norm.str.contains("libre").all()
    assert result["views"]["verified_complements"].query_norm.str.contains("simplera").all()


def test_product_model_overlap_separation():
    verified=pd.DataFrame([
        {"alias":"libre 3", "entity_id":"product_3", "entity_type":"product", "relation_to_focus":"DIRECT_COMPETITOR"},
        {"alias":"libre 3 plus", "entity_id":"product_3plus", "entity_type":"product", "relation_to_focus":"DIRECT_COMPETITOR"},
    ])
    d=pd.DataFrame([
        {"keyword":"Libre 3 Plus sensor", "query_norm":"libre 3 plus sensor", "search_volume":10},
        {"keyword":"Libre 3 vs Libre 3 Plus", "query_norm":"libre 3 vs libre 3 plus", "search_volume":5},
    ])
    tagged=tag_queries(d,"dexcom",verified)
    assert tagged.loc[0,"matched_verified_entity_ids"]=="product_3plus"
    assert set(tagged.loc[1,"matched_verified_entity_ids"].split("|"))=={"product_3","product_3plus"}
