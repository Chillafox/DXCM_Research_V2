"""Read-only, point-in-time-conscious annotations for an existing 03E catalog.

No networking, no credentials, and no changes to the original catalog or raw files.
Source URLs document analyst-reviewed facts, not a new API collection.
"""
from __future__ import annotations
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path
import sqlite3
import pandas as pd

VERSION = '03E-app-registry-overlay-1.0'
REQUIRED = {'observed_id', 'storefront', 'title', 'publisher', 'publisher_id',
            'bundle_id', 'raw_evidence_status'}

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def norm(value) -> str:
    if value is None or pd.isna(value):
        return ''
    return ' '.join(str(value).strip().casefold().split())

def load_registry(path: Path) -> dict:
    reg = json.loads(path.read_text(encoding='utf-8'))
    sources = {x['source_id']: x for x in reg['sources']}
    seen = set()
    for x in reg['apps']:
        key = (x['app_id'], x['storefront'])
        if key in seen:
            raise ValueError(f'Duplicate registry key: {key}')
        seen.add(key)
        if set(x['source_ids']) - sources.keys():
            raise ValueError(f'Missing evidence source for app {x["app_id"]}')
        if x['review_basis'] == 'PRIMARY_SOURCE_REVIEWED' and not x['source_ids']:
            raise ValueError('Source-reviewed decisions require a source reference')
        if x['effective_from'] is not None:
            raise ValueError('This initial registry must not invent historical effective dates')
    return reg

def annotate_catalog(catalog: pd.DataFrame, registry: dict) -> dict:
    missing = REQUIRED - set(catalog.columns)
    if missing:
        raise ValueError(f'Missing catalog columns: {sorted(missing)}')
    original = catalog.copy(deep=True)
    keys = pd.DataFrame({'app': catalog.observed_id.map(norm),
                         'country': catalog.storefront.map(norm)})
    if keys.duplicated().any():
        raise ValueError('Catalog must contain unique app/storefront keys')
    reg_by_key = {(norm(x['app_id']), norm(x['storefront'])): x for x in registry['apps']}
    notes, rels = [], []
    for row in catalog.to_dict('records'):
        key = (norm(row['observed_id']), norm(row['storefront']))
        r = reg_by_key.get(key)
        base = {'registry_status': 'PENDING_SOURCE_REVIEW', 'registry_ecosystem': 'UNRESOLVED',
                'registry_role': 'UNRESOLVED', 'registry_decision': 'HOLD_FOR_SOURCE_REVIEW',
                'registry_supported_targets': '[]', 'registry_source_ids': '[]',
                'registry_reviewed_on': None, 'registry_effective_from': None,
                'registry_historical_pit_status': 'NOT_ESTABLISHED',
                'registry_model_allocation_permitted': False,
                'registry_forecast_eligible': False, 'registry_monitoring_candidate': False,
                'registry_identity_mismatch_fields': '', 'registry_note': 'Outside this selected registry; not classified as irrelevant.'}
        if r is not None:
            pairs = [('publisher', 'expected_publisher_name'),
                     ('publisher_id', 'expected_publisher_id_from_snapshot'),
                     ('bundle_id', 'expected_bundle_id_from_snapshot')]
            mismatch = [left for left, right in pairs if not norm(row[left]) or norm(row[left]) != norm(r[right])]
            base.update(registry_reviewed_on=r['reviewed_on'], registry_source_ids=json.dumps(r['source_ids']),
                        registry_note=r['note'], registry_identity_mismatch_fields=' | '.join(mismatch))
            if mismatch:
                base['registry_status'] = 'BLOCKED_IDENTITY_MISMATCH'
            elif norm(row['raw_evidence_status']) != 'hash_verified':
                base['registry_status'] = 'BLOCKED_RAW_EVIDENCE_REVIEW'
            elif r['review_basis'] != 'PRIMARY_SOURCE_REVIEWED':
                base['registry_status'] = 'HOLD_SOURCE_NOT_INDEPENDENTLY_REVIEWED'
                base['registry_role'] = r['role']
            else:
                base.update(registry_status='SOURCE_REVIEW_APPLIED', registry_ecosystem=r['ecosystem'],
                    registry_role=r['role'], registry_decision=r['decision'],
                    registry_supported_targets=json.dumps(r['supported_targets']),
                    registry_monitoring_candidate=r['decision'] == 'TRACK_IN_SEPARATE_ROLE_PANEL')
                for target in r['supported_targets']:
                    # This is a relationship table, deliberately containing NO rating metrics.
                    rels.append({'app_id': str(row['observed_id']), 'storefront': norm(row['storefront']),
                        'target_description': target, 'app_role': r['role'],
                        'reviewed_on': r['reviewed_on'], 'effective_from': None,
                        'source_ids': json.dumps(r['source_ids']),
                        'model_level_metric_allocation_permitted': False})
        notes.append(base)
    out = pd.concat([original.reset_index(drop=True), pd.DataFrame(notes)], axis=1)
    pd.testing.assert_frame_equal(out[original.columns], original.reset_index(drop=True))
    relationships = pd.DataFrame(rels, columns=['app_id','storefront','target_description','app_role',
        'reviewed_on','effective_from','source_ids','model_level_metric_allocation_permitted'])
    included = out.registry_monitoring_candidate
    reviewed_cgm = out.registry_status.eq('SOURCE_REVIEW_APPLIED') & ~out.registry_role.eq('NON_CGM_NAME_COLLISION')
    summary = {'catalog_rows_retained': len(out), 'source_reviewed_cgm_ecosystem_apps': int(reviewed_cgm.sum()),
        'primary_cgm_app_metadata_candidates': int((included & out.registry_role.eq('PRIMARY_CGM_APP')).sum()),
        'all_role_panel_metadata_candidates': int(included.sum()),
        'simulators_excluded_from_patient_panel': int(out.registry_decision.eq('EXCLUDE_SIMULATOR_FROM_PATIENT_PANEL').sum()),
        'source_reviewed_name_collisions_excluded': int(out.registry_decision.eq('EXCLUDE_NAME_COLLISION').sum()),
        'catalog_only_name_collisions_held': int(out.registry_status.eq('HOLD_SOURCE_NOT_INDEPENDENTLY_REVIEWED').sum()),
        'other_apps_pending': int(out.registry_status.eq('PENDING_SOURCE_REVIEW').sum()),
        'identity_conflicts_blocked': int(out.registry_status.eq('BLOCKED_IDENTITY_MISMATCH').sum()),
        'raw_evidence_issues_blocked': int(out.registry_status.eq('BLOCKED_RAW_EVIDENCE_REVIEW').sum()),
        'forecast_eligible_apps': 0, 'network_requests': 0}
    return {'catalog': out, 'app_relationships': relationships,
            'monitoring_candidates': out.loc[included].copy(), 'summary': summary}

def make_report(result: dict, registry: dict) -> str:
    def table(df):
        return df.to_html(index=False, escape=True, max_rows=None, max_cols=None, na_rep='NOT_ESTABLISHED')
    c = result['catalog']
    cols = ['observed_id','storefront','title','publisher','registry_role','registry_status',
            'registry_decision','registry_supported_targets','registry_note']
    sources = pd.DataFrame(registry['sources'])[['source_id','url','access_method','supported_claim']]
    return ''.join([
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>03E App Registry Overlay</title>',
        '<style>body{font:15px system-ui;margin:36px auto;max-width:1500px;padding:20px}table{border-collapse:collapse;font-size:12px;width:100%}th,td{padding:8px;border-bottom:1px solid #ccc;text-align:left;vertical-align:top;overflow-wrap:anywhere}section{overflow:auto;margin-bottom:28px}</style>',
        '<h1>03E — Source-reviewed app registry overlay</h1>',
        '<p>Selected US Apple catalog identities and purposes reviewed on 2026-11-16. ',
        'This is NOT a demand score, a downloads measure, an exhaustive app census, or historical point-in-time verification. ',
        'Original observations remain unchanged. The original raw-evidence status is inherited from the prior local review, not re-tested by this overlay.</p>',
        '<h2>Summary</h2><section>',table(pd.DataFrame(result['summary'].items(),columns=['metric','value'])),'</section>',
        '<h2>Selected role panels — all entries</h2><section>',table(result['monitoring_candidates'][cols]),'</section>',
        '<h2>Reviewed exclusions and identity/source holds</h2><section>',
        table(c.loc[~c.registry_status.eq('PENDING_SOURCE_REVIEW') & ~c.registry_monitoring_candidate,cols]),'</section>',
        '<h2>App-to-target relationships (no duplicated metric values)</h2><section>',table(result['app_relationships']),'</section>',
        '<h2>Primary-source review ledger</h2><section>',table(sources),'</section>',
        '<details><summary>Complete catalog: all original rows plus annotations</summary><section>',table(c[cols]),'</section></details>',
        '<p>Numeric publisher IDs and bundle IDs are pinned from the supplied catalog. Primary sources corroborate listed publisher names and roles; ultimate parent-company ownership is outside this review. ',
        'All unreviewed apps stay pending. No app scores, counts or ratings are summed across products. No historical observation is rewritten with current web ratings.</p></html>'])

def run_overlay(root: Path, review_id: str | None = None) -> dict:
    root = Path(root).resolve()
    reg_path = root / 'config' / 'cgm_apple_app_registry_20261116.json'
    registry = load_registry(reg_path)
    review_id = review_id or registry['source_review_id']
    if not review_id.isalnum():
        raise ValueError('Use the alphanumeric review ID printed by the preceding 03E review')
    folder = root / 'reports' / 'market_intel' / 'module03e_review' / review_id
    source_db = folder / 'evidence_review.sqlite'
    manifest_path = folder / 'review_manifest.json'
    if not source_db.is_file() or not manifest_path.is_file():
        raise FileNotFoundError('Pinned 03E review database/manifest missing. Run the existing review notebook; do not re-fetch provider data.')
    old_manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    before = sha256(source_db)
    if old_manifest.get('files_sha256', {}).get(source_db.name) != before:
        raise ValueError('Review SQLite integrity hash mismatch; no source was modified')
    if old_manifest.get('source_v7_run_id') != registry['source_v7_run_id']:
        raise ValueError('This starter registry is pinned to a different V7 batch. Review identities explicitly before repinning.')
    with closing(sqlite3.connect(source_db.as_uri() + '?mode=ro', uri=True)) as con:
        catalog = pd.read_sql_query('SELECT * FROM catalog', con)
    result = annotate_catalog(catalog, registry)
    reg_hash = sha256(reg_path)
    run_id = hashlib.sha256((VERSION + before + reg_hash).encode()).hexdigest()[:20]
    output = root / 'reports' / 'market_intel' / 'module03e_registry' / run_id
    output.mkdir(parents=True, exist_ok=True)
    db = output / 'app_registry_overlay.sqlite'
    report = output / '03E_App_Registry.html'
    with closing(sqlite3.connect(db)) as con:
        for name in ['catalog','app_relationships','monitoring_candidates']:
            result[name].to_sql(name, con, if_exists='replace', index=False)
        pd.DataFrame(registry['sources']).to_sql('evidence_sources', con, if_exists='replace', index=False)
        con.commit()
    report.write_text(make_report(result, registry), encoding='utf-8')
    if sha256(source_db) != before:
        raise RuntimeError('Source database changed during run; stop and investigate external modification')
    new_manifest = {'module': VERSION,'registry_version': registry['registry_version'],
        'source_review_id': review_id, 'source_v7_run_id': old_manifest['source_v7_run_id'],
        'source_db_sha256': before,'registry_sha256':reg_hash,
        'executed_at_utc':datetime.now(timezone.utc).isoformat(),
        'source_review_date':registry['reviewed_on'], 'raw_provider_hashes_rechecked_this_step':False,
        'registry_contains_current_primary_source_reviews':True,'historic_pit_eligibility':'NOT_ESTABLISHED',
        'demand_forecast_status':'NOT_COMPUTED', **result['summary'],
        'outputs_sha256':{p.name:sha256(p) for p in [db,report]}}
    (output/'registry_overlay_manifest.json').write_text(json.dumps(new_manifest,indent=2),encoding='utf-8')
    return {**result,'report':report,'folder':output,'manifest':new_manifest}
