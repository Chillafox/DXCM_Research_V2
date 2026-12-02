"""M05 v3 dated source preparation. No network calls, model fits, or upstream writes.

Embed the preserved M05 data_pipeline and the shared scope contract before this
module. Native publication/version cohorts retain their actual later availability.
They are explicitly retrospective candidates, never historical counter flows.
"""
from pathlib import Path
import hashlib
import json
import math
import re
import numpy as np
import pandas as pd

M05V3_INPUT_VERSION = 'm05_three_source_contract_1.0'
M05V3_DEFAULT_FEATURE_GROUPS = {
    'financial': ['us_log_yoy', 'international_log_yoy'],
    'search': ['search_purchase', 'search_use', 'search_competition'],
    'youtube': ['youtube_dxcm_comment_log_count', 'youtube_dxcm_reply_share',
                'youtube_dxcm_commented_video_log_count'],
    'apple': ['apple_dxcm_review_log_count', 'apple_dxcm_low_rating_share',
              'apple_dxcm_mean_rating'],
}
M05V3_EXPERIMENT_CONTRACT = {
    'version': M05V3_INPUT_VERSION,
    'target': 'DEXCOM_US_REVENUE_USD_M',
    'target_transform': 'log(target_US / disclosed_year_ago_US) minus median recent disclosed US logYoY',
    'current_horizons': [1, 2],
    'fixed_window': ['2021-10-01', '2026-10-01'],
    'minimum_matched_training_quarters': 10,
    'default_mode': 'PREPARE',
    'modes': ['PREPARE', 'FIT_RETROSPECTIVE', 'FIT_POINT_IN_TIME'],
    'primary_source_recipe': M05V3_DEFAULT_FEATURE_GROUPS,
    'digital_delay_days': 45, 'digital_lag_quarters': 0,
    'interaction': ['search_factor', 'apple_factor'],
    'no_new_blind_test_claim_for_2026Q2_Q3': True,
    'primary_sample': 'same joint-complete origin and training rows for every source ablation',
    'not_used_as_historical_flows': ['current cumulative views', 'current cumulative likes', 'current star-rating totals'],
    'unvalidated_nli_features': 'exported candidate inventory; excluded from the default fitted recipe',
    'review_cohorts': 'latest collected review version date, not proven first-post date',
    'youtube_geography': 'audience unknown; never relabeled US audience',
    'historical_pit_claim_for_current_cohorts': False,
    'model_selection': 'no test-optimized winner, blend, source weights, or investment probability',
    'new_acquisition_requests': 0,
    'source_purpose_review': 'Required independently of retrospective/PIT timing; pending source status is never silently promoted.',
}


def v3_scalar(value):
    if value is None:
        return ''
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    if pd.isna(value):
        return ''
    return str(value).strip()


def v3_jsonable(value):
    if isinstance(value, dict):
        return {str(k): v3_jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [v3_jsonable(v) for v in value]
    if isinstance(value, (pd.Timestamp, pd.Period, Path)):
        return str(value)
    if isinstance(value, np.generic):
        return v3_jsonable(value.item())
    if value is pd.NA or value is pd.NaT or isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def v3_hash(value):
    return hashlib.sha256(json.dumps(v3_jsonable(value), sort_keys=True, ensure_ascii=False,
                                     allow_nan=False).encode()).hexdigest()


def v3_stamp(value):
    raw = v3_scalar(value)
    if not raw:
        return pd.NaT
    stamp = pd.Timestamp(raw)
    if stamp.tzinfo is None:
        raise ValueError('Source availability/expiry requires a timezone: ' + raw)
    return stamp.tz_convert('UTC')


def v3_source_allowed(row, now):
    for key in ('text_processing_eligibility', 'model_use_eligibility', 'source_use_status'):
        status = v3_scalar(row.get(key)).upper()
        if status in {'DENIED', 'PROHIBITED', 'EXCLUDED', 'NOT_PERMITTED', 'DO_NOT_PROCESS', 'CONFLICT_REVIEW_REQUIRED'}:
            return False, 'SOURCE_PROCESSING_NOT_PERMITTED'
    for key in ('expires_at', 'source_expires_at', 'refresh_or_expiry_at', 'valid_until'):
        raw = v3_scalar(row.get(key))
        if raw and v3_stamp(raw) <= now:
            return False, 'SOURCE_EXPIRED'
    return True, ''


def v3_load_m04(root, cfg):
    """Select the completed maintenance handoff without falling back to old rules."""
    root = Path(root)
    override = cfg.get('M04_RUN_DIR')
    if override:
        folder = Path(override)
        candidates = [folder if folder.is_absolute() else root / folder]
    else:
        base = root / 'data/processed/m04_joint_features'
        candidates = sorted((p.parent for p in base.glob('*/M04_Run_Manifest.json')
                             if not p.parent.name.startswith('.')), reverse=True) if base.is_dir() else []
    skipped = []
    for folder in candidates:
        manifest = json.loads((folder / 'M04_Run_Manifest.json').read_text(encoding='utf-8-sig'))
        version = manifest.get('maintenance_version', manifest.get('config', {}).get('IO_HOTFIX_VERSION', '0'))
        version_tuple = tuple(int(x) for x in re.findall(r'\d+', str(version))[:3])
        engine = manifest.get('engine_manifest', {})
        pending = engine.get('incremental_summary', {})
        inference = manifest.get('text_inference_status', {})
        if (manifest.get('export_status') != 'COMPLETE' or version_tuple < (3, 1, 5)
                or engine.get('effective_engine') != 'LOCAL_NLI'
                or pending.get('has_pending_or_failed_neural', False)
                or int(inference.get('pending_neural_records', 0))
                or int(inference.get('failed_neural_records', 0))):
            skipped.append({'run_id': folder.name, 'version': version, 'status': manifest.get('export_status'),
                            'reason': 'REQUIRES_COMPLETED_3_1_5_HANDOFF'})
            if override:
                raise ValueError('Selected 04 is not a completed 3.1.5 maintenance handoff.')
            continue
        bundle = m05_load_bundle(folder)
        if manifest.get('scope_contract', {}).get('registry_hash') != REGISTRY_HASH:
            raise ValueError('04 and 05 use different master scope identities. Reconcile the dated scope contract before modeling.')
        declared = {entry['name'] for entry in bundle['files']}
        for key, name in [('master_scope_coverage', 'M04_Master_Scope_Coverage.csv'),
                          ('validation_metrics', 'M04_Validation_Metrics.csv'),
                          ('text_issues', 'M04_Text_Issues.csv')]:
            try:
                bundle[key] = pd.read_csv(folder / name, encoding='utf-8-sig', low_memory=False) if name in declared else pd.DataFrame()
            except pd.errors.EmptyDataError:
                bundle[key] = pd.DataFrame()
        bundle['readiness'] = 'VERIFIED_COMPLETED_M04'
        bundle['skipped_runs'] = skipped
        return bundle
    return {'readiness': 'WAITING_FOR_COMPLETED_M04_3_1_5', 'skipped_runs': skipped,
            'manifest': {}, 'bundle_dir': '', 'source_panel': pd.DataFrame(), 'verification': pd.DataFrame()}


def v3_source_purpose_review(root, cfg, bundle):
    """Check the evidence for this use without changing any upstream flag.

    A reviewed statement is a traceable input, not a grant of platform rights.
    YouTube's additional analytics policy is conditional on an accepted use case;
    an API key, GPU completion or a generic analytics label is not that evidence.
    """
    defaults = [
        {'family': 'youtube', 'status': 'PENDING_SPECIFIC_SOURCE_USE_BASIS',
         'reason': 'YouTube API derived-metric policy and the specific issuer-revenue use need an applicable authority basis.',
         'official_reference': 'https://developers.google.com/youtube/terms/developer-policies'},
        {'family': 'apple', 'status': 'PENDING_SPECIFIC_SOURCE_USE_BASIS',
         'reason': 'Preserve the upstream source-use status until this private derived-research use is documented.',
         'official_reference': ''},
    ]
    raw_path = cfg.get('SOURCE_PURPOSE_ASSESSMENT_PATH')
    if not raw_path:
        return defaults
    path = Path(raw_path)
    path = path if path.is_absolute() else Path(root) / path
    review = json.loads(path.read_text(encoding='utf-8-sig'))
    if (review.get('schema_version') != 'M05V3_SOURCE_PURPOSE_REVIEW_V1'
            or review.get('m04_manifest_sha256') != bundle['manifest_sha256']):
        raise ValueError('Source-purpose review must identify this exact 04 manifest and review schema.')
    items = review.get('assessments', [])
    if len({r.get('family') for r in items}) != len(items):
        raise ValueError('Source-purpose review has duplicate source families.')
    for item in items:
        family = item.get('family')
        if family not in {'youtube', 'apple'}:
            raise ValueError('Unknown source-purpose family: ' + str(family))
        index = 0 if family == 'youtube' else 1
        if item.get('status') != 'ALLOWED_FOR_DECLARED_RESEARCH':
            defaults[index].update(status=item.get('status', 'PENDING_SPECIFIC_SOURCE_USE_BASIS'),
                                   reason=item.get('reason', defaults[index]['reason']))
            continue
        required = {'LOCAL_AGGREGATION', 'ISSUER_REVENUE_STATISTICAL_MODEL'}
        if (not required.issubset(set(item.get('permitted_operations', [])))
                or not item.get('specific_use_basis') or not item.get('reviewed_at')):
            raise ValueError('Source-purpose review must cover aggregation and issuer-revenue modeling, with dated supporting reasons.')
        v3_stamp(item['reviewed_at'])
        evidence = Path(str(item.get('evidence_file', '')))
        evidence = evidence if evidence.is_absolute() else path.parent / evidence
        if (not evidence.is_file() or evidence.is_symlink()
                or _m05_sha(evidence) != item.get('evidence_sha256')):
            raise ValueError('Source-use supporting evidence is missing or its hash differs.')
        if family == 'youtube' and item.get('authority_type') not in {'APPLICABLE_PLATFORM_PERMISSION', 'INDEPENDENTLY_LICENSED_SOURCE'}:
            raise ValueError('YouTube use needs applicable platform permission or a documented independently licensed source; a local approval toggle is not sufficient.')
        defaults[index].update(item)
        defaults[index]['assessment_sha256'] = _m05_sha(path)
        defaults[index]['upstream_status_modified'] = False
    return defaults


def v3_load_search(root, cfg):
    """Read the already measured 05B search block, with actual source lineage."""
    explicit = cfg.get('SEARCH_05B_RUN_DIR')
    if explicit:
        folder = Path(explicit)
        candidates = [folder if folder.is_absolute() else Path(root) / folder]
    else:
        base = Path(root) / 'data/processed/m05b_search_increment'
        candidates = sorted((p.parent for p in base.glob('*/M05B_Run_Manifest.json')), reverse=True) if base.is_dir() else []
    for directory in candidates:
        manifest = json.loads((directory / 'M05B_Run_Manifest.json').read_text(encoding='utf-8-sig'))
        if manifest.get('export_status') != 'COMPLETE':
            continue
        names = ['M05B_Search_Panel.csv', 'M05B_Search_Source_Manifest.json', 'M05B_Task_Source_Use_Assessment.json']
        entries = {r['name']: r for r in manifest.get('files', [])}
        if not set(names).issubset(entries):
            raise ValueError('05B source panel must retain its source manifest and task-use assessment.')
        for name in names:
            path = directory / name
            if not path.is_file() or path.is_symlink() or _m05_sha(path) != entries[name]['sha256']:
                raise ValueError('Prior 05B handoff hash mismatch: ' + name)
        assessment = json.loads((directory / names[2]).read_text(encoding='utf-8-sig'))
        if assessment.get('scope_assessment') != 'SUPPORTED_FOR_THIS_INTERNAL_DERIVED_ANALYTICS_EXPERIMENT':
            raise ValueError('Prior search source-use assessment does not support this internal derived analysis.')
        data = pd.read_csv(directory / names[0], encoding='utf-8-sig')
        data = data.loc[data.analysis_view.eq('CORRECTED_VINTAGE_SCREENED') & data.comparison_type.str.upper().eq('QOQ')].copy()
        if data.period.duplicated().any():
            raise ValueError('The preserved primary search series has duplicate quarterly keys.')
        rows = []
        for row in data.to_dict('records'):
            for name in M05V3_DEFAULT_FEATURE_GROUPS['search']:
                value = pd.to_numeric(row.get(name), errors='coerce')
                rows.append({'family': 'search', 'feature_name': name, 'period': row['period'],
                    'value': float(np.arcsinh(value / 100)) if pd.notna(value) else np.nan,
                    'source_available_at': row.get('source_available_at', ''), 'source_expires_at': '',
                    'qualified_for_pit': False, 'role': 'RETROSPECTIVE_REVISED_SEARCH_VINTAGE',
                    'definition': 'asinh paired-quarter percentage change /100; comparison gap uses percentage points',
                    'source_run_id': manifest.get('search_source_run_id'), 'parent_05b_run_id': manifest['run_id'],
                    'source_use_status': 'ALLOWED_FOR_DECLARED_RESEARCH',
                    'measurement_scope': 'PRESERVED_CURATED_05B_QUERY_BLOCK_NOT_ALL_9167_KEYWORDS',
                    'source_use_assessment_sha256': _m05_sha(directory / names[2])})
        return pd.DataFrame(rows), {'status': 'VERIFIED_PRIOR_05B_SEARCH', 'run_id': manifest['run_id'],
                                    'manifest_sha256': _m05_sha(directory / 'M05B_Run_Manifest.json')}
    return pd.DataFrame(), {'status': 'MISSING_PRIOR_05B_SEARCH_HANDOFF',
                            'action': 'Set SEARCH_05B_RUN_DIR to the existing complete 05B output folder.'}


def v3_read_text_metadata(bundle, now):
    """Stream metadata only; comment bodies are not needed by the native recipe."""
    path = Path(bundle['bundle_dir']) / 'M04_Input_Text_Inventory.jsonl'
    if path.name not in {r['name'] for r in bundle['files']}:
        raise ValueError('04 does not declare the exact input text inventory.')
    wanted = {'record_id', 'content_hash', 'platform', 'company_id', 'app_id', 'app_role', 'storefront',
        'published_at', 'original_published_at', 'review_updated_at', 'review_at', 'updated_at',
        'source_available_at', 'available_at', 'observed_at', 'expires_at', 'video_id', 'parent_video_id',
        'source_expires_at', 'refresh_or_expiry_at', 'valid_until', 'model_use_eligibility', 'source_use_status',
        'comment_level', 'rating', 'canonical_product_context_ids', 'product_context', 'text_processing_eligibility',
        'source_run_id', 'review_date_semantics', 'review_date_basis'}
    rows, excluded, seen = [], [], set()
    with path.open(encoding='utf-8-sig') as stream:
        for line in stream:
            if not line.strip():
                continue
            original = json.loads(line)
            row = {k: original.get(k) for k in wanted}
            rid = v3_scalar(row.get('record_id'))
            if not rid or rid in seen:
                raise ValueError('M04 inventory has a missing/duplicate native record ID.')
            seen.add(rid)
            ok, reason = v3_source_allowed(row, now)
            if not ok:
                excluded.append({'record_id': rid, 'reason': reason}); continue
            available = next((row.get(k) for k in ('source_available_at', 'available_at', 'observed_at') if v3_scalar(row.get(k))), '')
            stamp = v3_stamp(available)
            if pd.isna(stamp) or stamp > now:
                excluded.append({'record_id': rid, 'reason': 'UNKNOWN_OR_FUTURE_SOURCE_AVAILABILITY'}); continue
            row['source_available_at'] = stamp.isoformat()
            rows.append(row)
    return pd.DataFrame(rows), pd.DataFrame(excluded)


def v3_candidate_cohorts(metadata, scope, allowed_families=()):
    """Use native context/date cohorts; retain all companies and app roles separately."""
    product_company = {r['entity_id']: r['parent_company_id'] for r in scope['entities']}
    crosswalk = scope['product_crosswalk']
    expanded, exclusions = [], []
    for original in metadata.to_dict('records'):
        row = dict(original)
        platform = v3_scalar(row.get('platform'))
        if platform == 'YOUTUBE':
            date = next((row.get(k) for k in ('original_published_at', 'published_at') if v3_scalar(row.get(k))), '')
            basis = 'COMMENT_PUBLICATION_COHORT_CURRENT_SELECTED_CORPUS'
            pids = row.get('canonical_product_context_ids')
            if isinstance(pids, str):
                try: pids = json.loads(pids)
                except ValueError: pids = []
            if not isinstance(pids, (list, tuple)):
                pids = []
            companies = {product_company.get(crosswalk.get(pid, pid), '') for pid in pids}
            # Old source rows sometimes retain the canonical family only in text context.
            if not companies or companies == {''}:
                context = v3_scalar(row.get('product_context')).lower()
                companies = {c for c, terms in {'DEXCOM': ['dexcom', 'stelo'], 'ABBOTT': ['libre', 'lingo'],
                    'SENSEONICS': ['eversense'], 'MEDTRONIC': ['guardian', 'simplera'], 'INSULET': ['omnipod']}.items()
                    if any(term in context for term in terms)}
            companies.discard('')
            companies = companies or {'UNKNOWN_CONTEXT'}
            role = 'QUERY_SELECTED_CONTEXT_NOT_VERIFIED_PRODUCT'
        elif platform == 'APPLE_APP_STORE':
            # A current review body/rating belongs to the latest observed version,
            # never to an earlier first-post date when an update is known.
            date = next((row.get(k) for k in ('review_updated_at', 'updated_at', 'review_at') if v3_scalar(row.get(k))), '')
            if not date:
                exclusions.append({'record_id': row['record_id'], 'reason': 'UNKNOWN_REVIEW_VERSION_DATE'}); continue
            basis = 'LATEST_COLLECTED_REVIEW_VERSION_DATE_COHORT'
            company = v3_scalar(row.get('company_id'))
            companies = {scope['company_crosswalk'].get(company, company) or 'UNKNOWN_CONTEXT'}
            role = v3_scalar(row.get('app_role')) or 'UNKNOWN_APP_ROLE'
            if v3_scalar(row.get('storefront')).upper() != 'US':
                exclusions.append({'record_id': row['record_id'], 'reason': 'NON_US_OR_UNKNOWN_STOREFRONT'}); continue
        else:
            continue
        try:
            stamp = v3_stamp(date)
        except (ValueError, TypeError):
            stamp = pd.NaT
        if pd.isna(stamp):
            exclusions.append({'record_id': row['record_id'], 'reason': 'UNKNOWN_SOURCE_COHORT_DATE'}); continue
        quarter = str(stamp.tz_convert('America/New_York').tz_localize(None).to_period('Q'))
        if not '2021Q4' <= quarter <= '2026Q3':
            exclusions.append({'record_id': row['record_id'], 'reason': 'OUTSIDE_FIXED_RESEARCH_WINDOW'}); continue
        for company in companies:
            expanded.append({**row, 'period': quarter, 'company': company, 'role': role, 'cohort_date_basis': basis})
    data = pd.DataFrame(expanded)
    rows, coverage = [], []
    if data.empty:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(exclusions)
    # Primary Apple recipe keeps patient/OTC apps separate from caregiver/retrospective tools.
    patient_roles = {'PATIENT', 'PATIENT_OTC', 'PATIENT_LEGACY'}
    for (platform, company, role, quarter), group in data.groupby(['platform', 'company', 'role', 'period'], dropna=False):
        coverage.append({'platform': platform, 'company': company, 'app_role': role, 'period': quarter,
            'records': int(group.record_id.nunique()), 'apps': int(group.app_id.dropna().nunique()),
            'source_available_at': group.source_available_at.max(), 'qualified_for_pit': False,
            'coverage_basis': 'RETRIEVED_SELECTED_CORPUS_NOT_PLATFORM_POPULATION'})
    for (platform, company, quarter), group in data.groupby(['platform', 'company', 'period'], dropna=False):
        group = group.drop_duplicates('record_id')
        family = 'apple' if platform == 'APPLE_APP_STORE' else 'youtube'
        if family not in allowed_families:
            continue  # Metadata audit only; do not compute a model block without a purpose basis.
        if platform == 'APPLE_APP_STORE':
            group = group[group.role.isin(patient_roles)]
            if group.empty: continue
            rating = pd.to_numeric(group.rating, errors='coerce')
            valid = rating.between(1, 5)
            measurements = {'review_log_count': np.log1p(len(group)),
                            'low_rating_share': float((rating[valid] <= 2).mean()) if valid.any() else np.nan,
                            'mean_rating': float(rating[valid].mean()) if valid.any() else np.nan}
            family = 'apple'
            geography = 'US_STOREFRONT_NOT_VERIFIED_RESIDENCE'
        else:
            video = group.video_id.map(v3_scalar)
            measurements = {'comment_log_count': np.log1p(len(group)),
                            'reply_share': float(group.comment_level.map(v3_scalar).eq('REPLY').mean()),
                            'commented_video_log_count': np.log1p(video[video.ne('')].nunique())}
            family = 'youtube'
            geography = 'AUDIENCE_UNKNOWN'
        expiries = [v3_stamp(x) for key in ('expires_at', 'source_expires_at', 'refresh_or_expiry_at', 'valid_until')
                    if key in group for x in group[key] if v3_scalar(x)]
        for metric, value in measurements.items():
            rows.append({'family': family, 'feature_name': family + '_' + ('dxcm' if company == 'DEXCOM' else company.lower()) + '_' + metric,
                'period': quarter, 'value': value, 'company': company, 'geography': geography,
                'source_available_at': max(group.source_available_at),
                'source_expires_at': min(expiries).isoformat() if expiries else '',
                'qualified_for_pit': False, 'role': 'RETROSPECTIVE_NATIVE_COHORT_CANDIDATE',
                'source_use_status': 'ALLOWED_FOR_DECLARED_RESEARCH',
                'definition': ' | '.join(sorted(group.cohort_date_basis.unique())),
                'source_run_id': '|'.join(sorted(set(group.source_run_id.map(v3_scalar)))),
                'n_records': len(group), 'source_scope': 'WHOLE_RETRIEVED_ELIGIBLE_FRAME_NO_TOP50_FILTER',
                'measurement_limit': 'Selection/age/version bias remains; counts do not measure people, downloads, churn or quarterly view flow.'})
    return pd.DataFrame(rows), pd.DataFrame(coverage), pd.DataFrame(exclusions)


def v3_read_qualified_history(path):
    """Import only explicitly defined historical features, preserving upstream facts."""
    if not path:
        return pd.DataFrame()
    data = pd.read_csv(Path(path), encoding='utf-8-sig')
    needed = {'family', 'feature_name', 'period', 'value', 'source_available_at', 'source_expires_at',
              'qualified_for_pit', 'source_use_status', 'definition', 'source_run_id', 'qualification_evidence'}
    if not needed.issubset(data.columns):
        raise ValueError('Qualified-history import missing columns: ' + ','.join(sorted(needed - set(data))))
    data['qualified_for_pit'] = data.qualified_for_pit.map(_m05_bool)
    if not data.source_use_status.eq('ALLOWED_FOR_DECLARED_RESEARCH').all():
        raise ValueError('Every imported feature needs a documented source-use basis, including retrospective rows.')
    if (data.qualified_for_pit & (data.qualification_evidence.fillna('').eq('') |
                                  ~data.source_use_status.eq('ALLOWED_FOR_DECLARED_RESEARCH'))).any():
        raise ValueError('A PIT qualification needs source permission and its specific supporting evidence.')
    data['role'] = 'EXTERNAL_DEFINED_HISTORY_WITH_EXPLICIT_QUALIFICATION'
    return data


def v3_pick_quarter(origin, delay_days=45, lag_quarters=0):
    q = _m05_origin_quarter(_m05_stamp(origin)) - 1
    while ((q + 1).start_time.tz_localize('America/New_York') + pd.DateOffset(days=int(delay_days))).tz_convert('UTC') > _m05_stamp(origin):
        q -= 1
    return str(q - int(lag_quarters))


def v3_attach_candidate(example, candidates, groups, cfg, run_time, strict):
    row = dict(example)
    period = v3_pick_quarter(row['forecast_origin'], cfg.get('DIGITAL_DELAY_DAYS', 45), cfg.get('DIGITAL_LAG_QUARTERS', 0))
    used, errors = [], []
    for group, names in groups.items():
        if group == 'financial': continue
        for name in names:
            subset = candidates[(candidates.feature_name == name) & (candidates.period == period)].copy() if not candidates.empty else pd.DataFrame()
            if subset.empty:
                errors.append(name + ':NO_DEFINED_OBSERVATION'); continue
            if 'source_use_status' not in subset:
                errors.append(name + ':SOURCE_USE_UNASSESSED'); continue
            subset = subset[subset.source_use_status.eq('ALLOWED_FOR_DECLARED_RESEARCH')]
            subset['_available'] = subset.source_available_at.map(v3_stamp)
            # Actual availability always governs the run itself, even exploratory reconstruction.
            subset = subset[subset._available.notna() & (subset._available <= run_time)]
            if 'source_expires_at' in subset:
                retention_time = max(run_time, _m05_stamp(cfg.get('EXECUTED_AT_UTC') or pd.Timestamp.now(tz='UTC')))
                expired = subset.source_expires_at.map(lambda x: bool(v3_scalar(x)) and v3_stamp(x) <= retention_time)
                subset = subset[~expired]
            if strict:
                subset = subset[subset.qualified_for_pit.map(_m05_bool) & (subset._available <= _m05_stamp(row['forecast_origin']))]
            if subset.empty:
                errors.append(name + ':TIME_EXPIRY_OR_QUALIFICATION'); continue
            subset = subset.sort_values('_available')
            latest = subset[subset._available.eq(subset._available.max())]
            values = pd.to_numeric(latest.value, errors='coerce')
            definitions = latest['definition'].map(v3_scalar).nunique() if 'definition' in latest else 1
            if values.dropna().nunique() > 1 or not np.isfinite(values).all() or definitions > 1:
                errors.append(name + ':MISSING_OR_CONFLICTING_VALUE'); continue
            record = latest.iloc[-1]
            row[name] = float(record.value)
            used.append({'feature_name': name, 'period': period, 'source_available_at': record.source_available_at,
                         'qualified_for_pit': bool(_m05_bool(record.qualified_for_pit)), 'role': record.role})
    row['digital_period'] = period
    row['digital_lineage_json'] = json.dumps(used, sort_keys=True)
    row['all_digital_available_at_own_origin'] = bool(used) and all(v3_stamp(r['source_available_at']) <= _m05_stamp(row['forecast_origin']) for r in used)
    return (None if errors else row), errors


def v3_prepare_tasks(financial, candidates, cfg):
    groups = cfg.get('FEATURE_GROUPS', M05V3_DEFAULT_FEATURE_GROUPS)
    strict = cfg.get('RUN_MODE') == 'FIT_POINT_IN_TIME'
    now = _m05_stamp(financial['forecast_origin'])
    features = [name for names in groups.values() for name in names]
    tasks, exclusions, matrix = [], [], []
    current_task_ids = {t['task_id'] for t in financial['current_tasks']}
    for task in financial['backtest_tasks'] + financial['current_tasks']:
        prediction, reasons = v3_attach_candidate(task, candidates, groups, cfg, now, strict)
        kept = []
        for row in task['train_ledger'].to_dict('records'):
            item, why = v3_attach_candidate(row, candidates, groups, cfg, now, strict)
            if item is not None: kept.append(item)
            else: exclusions.append({'task_id': task['task_id'], 'role': 'TRAIN', 'target_quarter': row['target_quarter'], 'reason': '|'.join(why)})
        if prediction is None or len(kept) < int(cfg.get('MIN_TRAIN_PAIRS', 10)):
            exclusions.append({'task_id': task['task_id'], 'role': 'TASK', 'target_quarter': task['target_quarter'],
                'matched_training_quarters': len(kept), 'reason': '|'.join(reasons) if reasons else 'INSUFFICIENT_MATCHED_TRAINING_QUARTERS'})
            continue
        frame = pd.DataFrame(kept).sort_values('target_ordinal').reset_index(drop=True)
        if frame.target_quarter.duplicated().any():
            raise ValueError('A joint training target is duplicated.')
        training_hash = v3_hash(frame[['target_quarter', 'forecast_origin', 'y_residual', *features]].to_dict('records'))
        result = dict(task)
        result.update(X_train=frame[features], X_new=pd.DataFrame([prediction])[features],
            y_train=frame.y_residual.to_numpy(float), train_target_quarters=frame.target_quarter.tolist(),
            train_origins=frame.forecast_origin.tolist(), train_disclosed_at=frame.label_disclosed_at.tolist(),
            n_train=len(frame), forecast_steps=task['target_ordinal'] - int(frame.target_ordinal.max()),
            common_training_sha256=training_hash,
            evaluation_track=('CURRENT_FROZEN_FORECAST_UNSCORED' if task['task_id'] in current_task_ids else
                              'H_POINT_IN_TIME_RECONSTRUCTION' if strict else 'H_REVISED_VINTAGE_COHORT_EXPLORATORY'),
            digital_lineage_json=prediction['digital_lineage_json'], historical_pit_claim=strict,
            all_digital_available_at_own_origin=prediction['all_digital_available_at_own_origin'])
        result.update(train_ledger=frame, feature_names=features,
                      x_pred=np.asarray([prediction[n] for n in features], dtype=float),
                      train_target_ordinals=frame.target_ordinal.to_numpy(int),
                      train_revenue_scales=frame.revenue_scale.to_numpy(float),
                      train_actual_us_revenue=frame.target_us_revenue.to_numpy(float))
        tasks.append(result)
        matrix.extend({**row, 'outer_task_id': task['task_id'], 'common_training_sha256': training_hash} for row in frame.to_dict('records'))
    return {'tasks': tasks, 'feature_groups': groups, 'exclusions': pd.DataFrame(exclusions),
            'training_matrix': pd.DataFrame(matrix), 'contract': M05V3_EXPERIMENT_CONTRACT,
            'independent_financial_quarters': financial['independent_revenue_quarters'],
            'task_count': len(tasks), 'strict_point_in_time': strict}


def v3_prepare(root, cfg):
    cfg = dict(cfg)
    cfg['EXECUTED_AT_UTC'] = cfg.get('EXECUTED_AT_UTC') or pd.Timestamp.now(tz='UTC').isoformat()
    bundle = v3_load_m04(root, cfg)
    if bundle['readiness'] != 'VERIFIED_COMPLETED_M04':
        return {'status': bundle['readiness'], 'bundle': bundle, 'tasks': [], 'feature_groups': M05V3_DEFAULT_FEATURE_GROUPS,
                'contract': M05V3_EXPERIMENT_CONTRACT, 'models_fitted': 0,
                'message': '04 may continue running. This preparation notebook does not load the GPU or select an older incomplete handoff.'}
    origin = cfg.get('FORECAST_ORIGIN') or bundle['manifest']['config']['FORECAST_ORIGIN']
    now = _m05_stamp(origin)
    financial = m05_build_tasks(bundle, {**cfg, 'FORECAST_ORIGIN': origin})
    metadata, source_exclusions = v3_read_text_metadata(bundle, max(now, _m05_stamp(cfg['EXECUTED_AT_UTC'])))
    purposes = v3_source_purpose_review(root, cfg, bundle)
    allowed_families = [r['family'] for r in purposes if r['status'] == 'ALLOWED_FOR_DECLARED_RESEARCH']
    native, coverage, cohort_exclusions = v3_candidate_cohorts(metadata, get_research_scope(), allowed_families)
    search, search_receipt = v3_load_search(root, cfg)
    history_path = cfg.get('QUALIFIED_HISTORY_PATH')
    if history_path and not Path(history_path).is_absolute():
        history_path = Path(root) / history_path
    qualified = v3_read_qualified_history(history_path)
    imported_exclusions = pd.DataFrame()
    if not qualified.empty:
        blocked = qualified.family.isin({'youtube', 'apple'} - set(allowed_families))
        imported_exclusions = qualified.loc[blocked, ['family', 'feature_name', 'period', 'source_run_id']].copy()
        imported_exclusions['reason'] = 'SOURCE_PURPOSE_BASIS_NOT_ESTABLISHED_FOR_THIS_RUN'
        qualified = qualified.loc[~blocked].copy()
    candidates = pd.concat([native, search, qualified], ignore_index=True, sort=False)
    if candidates.empty:
        candidates = pd.DataFrame(columns=['family', 'feature_name', 'period', 'value', 'source_available_at',
                                            'source_expires_at', 'qualified_for_pit', 'role'])
    prepared = v3_prepare_tasks(financial, candidates, cfg)
    pit = v3_prepare_tasks(financial, candidates, {**cfg, 'RUN_MODE': 'FIT_POINT_IN_TIME'})
    # Keep all existing 04 measurements visible, including cumulative snapshots and NLI proposals.
    context = bundle['source_panel'][~bundle['source_panel'].feature_family.eq('financial')].copy()
    if 'expires_at' in context:
        retention_time = max(now, _m05_stamp(cfg['EXECUTED_AT_UTC']))
        expired = context.expires_at.map(lambda x: bool(v3_scalar(x)) and v3_stamp(x) <= retention_time)
        for column in ('value', 'numerator', 'denominator', 'n_records', 'n_videos', 'n_channels', 'unknown_count'):
            if column in context:
                context.loc[expired, column] = np.nan
        context.loc[expired, 'eligible_for_model'] = False
        context.loc[expired, 'eligibility_reason'] = 'EXPIRED_SOURCE_VALUE_WITHHELD_AT_PROCESSING_TIME'
    prepared.update(status='PREPARED_NO_NEW_REVENUE_FIT', bundle=bundle, financial=financial,
        candidates=candidates, source_coverage=coverage, source_exclusions=source_exclusions,
        master_scope_coverage=bundle.get('master_scope_coverage', pd.DataFrame()),
        source_purpose_review=pd.DataFrame(purposes), point_in_time_task_count=len(pit['tasks']),
        imported_history_exclusions=imported_exclusions,
        point_in_time_exclusions=pit['exclusions'], executed_at_utc=cfg['EXECUTED_AT_UTC'],
        cohort_exclusions=cohort_exclusions, current_context=context, search_receipt=search_receipt,
        models_fitted=0, cohort_input_records=len(metadata))
    return prepared
