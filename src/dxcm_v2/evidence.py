"""Offline, point-in-time normalization of licensed or user-supplied observations.

Eligibility here means a measurement is structurally suitable for the named
proxy panel. It is not source-use permission, independent semantic validation,
or adoption of a fitted digital-to-revenue model. No network calls occur.
"""
from __future__ import annotations

import calendar
import csv
from collections import defaultdict
from datetime import date, datetime, timezone
import math
from pathlib import Path

APP_HISTORY_FIELDS = (
    'provider', 'app_id', 'platform', 'country', 'period_start', 'period_end',
    'metric', 'value', 'metric_definition', 'available_at', 'retrieved_at',
    'source_url', 'vintage_id', 'coverage_status',
)
ACCESSORY_PRODUCT_FIELDS = (
    'asin', 'country', 'company_id', 'compatibility_family', 'pack_count',
    'parent_asin', 'scope', 'compatibility_status', 'verification_status',
    'verified_at', 'source_url',
)
ACCESSORY_OBSERVATION_FIELDS = (
    'provider', 'asin', 'country', 'metric', 'value', 'metric_definition',
    'observed_at', 'available_at', 'retrieved_at', 'source_url', 'vintage_id',
    'coverage_status', 'scope', 'measurement_kind', 'window_days',
    'native_field', 'native_history_semantics',
)
PATIENT_ROLES = {'PATIENT', 'PATIENT_OTC', 'PATIENT_LEGACY'}
DOWNLOAD_METRICS = {
    'estimated_downloads', 'first_time_downloads', 'total_downloads',
    'redownloads', 'installs',
}
ACTIVE_METRICS = {'monthly_active_users', 'monthly_active_devices'}
ACCESSORY_METRICS = {
    'monthly_sold_lower_bound': 'ROLLING_WINDOW_LOWER_BOUND',
    'review_count': 'CUMULATIVE_NATIVE_COUNT',
    'sales_rank': 'ORDINAL_RANK',
}


def _instant(value, field='timestamp'):
    if not value or not str(value).strip():
        raise ValueError(f'{field} is required')
    result = datetime.fromisoformat(str(value).strip().replace('Z', '+00:00'))
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError(f'{field} must include an explicit timezone')
    return result.astimezone(timezone.utc)


def _iso(value):
    return value.isoformat()


def _num(raw):
    if raw is None or str(raw).strip() == '':
        return None
    if isinstance(raw, bool):
        raise ValueError('Boolean is not a measurement')
    value = float(raw)
    if not math.isfinite(value):
        raise ValueError('Non-finite measurement')
    if value < 0:
        raise ValueError('Negative or sentinel measurement; never replace with zero')
    return int(value) if value.is_integer() else value


def _store(raw):
    value = str(raw or '').strip().upper().replace(' ', '_')
    return {
        'IOS': 'APPLE_APP_STORE', 'APPLE': 'APPLE_APP_STORE',
        'APP_STORE': 'APPLE_APP_STORE', 'APPLE_APP_STORE': 'APPLE_APP_STORE',
        'ANDROID': 'GOOGLE_PLAY', 'GOOGLE_PLAY': 'GOOGLE_PLAY',
        'PLAY_STORE': 'GOOGLE_PLAY',
    }.get(value, value)


def _country(raw):
    return str(raw or '').strip().upper()


def _issue(issues, source, code, detail, row=None, severity='WARNING'):
    result = {'source': source, 'code': code, 'detail': detail, 'severity': severity}
    if row is not None:
        result['row'] = row
    issues.append(result)


def _load_csv(path, fields, issues, statuses):
    if not path.exists():
        statuses[path.name] = {'status': 'MISSING_FILE', 'stored_rows': 0,
                               'meaning': 'No supplied observations; demand is unknown.'}
        return []
    try:
        with path.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)
            missing = sorted(set(fields) - set(reader.fieldnames or []))
            if missing:
                _issue(issues, path.name, 'MISSING_COLUMNS', ', '.join(missing), severity='ERROR')
                statuses[path.name] = {'status': 'INVALID_SCHEMA', 'stored_rows': 0}
                return []
            records = []
            for number, row in enumerate(reader, start=2):
                if not any(str(v or '').strip() for v in row.values()):
                    continue
                row['_row'] = number
                records.append(row)
    except (OSError, UnicodeError, csv.Error) as exc:
        _issue(issues, path.name, 'READ_ERROR', str(exc), severity='ERROR')
        statuses[path.name] = {'status': 'READ_ERROR', 'stored_rows': 0}
        return []
    statuses[path.name] = {
        'status': 'LOADED' if records else 'HEADER_ONLY',
        'stored_rows': len(records),
        'meaning': 'Supplied rows require qualification.' if records else 'No observations; demand is unknown.',
    }
    return records


def _registry(app_registry, issues):
    grouped = defaultdict(list)
    for i, row in enumerate(app_registry or [], start=1):
        app = str(row.get('store_app_id') or row.get('app_id') or '').strip()
        if not app:
            _issue(issues, 'app_registry', 'REGISTRY_IDENTIFIER_UNRESOLVED',
                   str(row.get('app_key', 'Unspecified app')), i)
            continue
        key = (app, _store(row.get('store') or row.get('platform')), _country(row.get('country')))
        grouped[key].append(row)
    output = {}
    for key, rows in grouped.items():
        identities = {(str(r.get('company') or r.get('company_id') or ''),
                       str(r.get('role') or '').upper()) for r in rows}
        if len(identities) != 1:
            _issue(issues, 'app_registry', 'REGISTRY_IDENTITY_CONFLICT',
                   f'{key}: inconsistent company or role; observations excluded from adoption panel.')
            continue
        families = set()
        for row in rows:
            value = row.get('product_families') or []
            if isinstance(value, str):
                value = value.split('|')
            families.update(str(x).strip() for x in value if str(x).strip())
        canonical = dict(rows[0])
        company, role = next(iter(identities))
        unresolved = any('UNVERIFIED' in str(r.get('current_availability', '')).upper()
                         or str(r.get('priority', '')).upper().startswith('VERIFY_')
                         or str(r.get('verification_status', '')).upper() in {'UNVERIFIED', 'UNKNOWN', 'PENDING'}
                         for r in rows)
        canonical.update(company=company, role=role, product_families=sorted(families),
                         mapping_verified=not unresolved)
        if len(rows) > 1:
            _issue(issues, 'app_registry', 'DUPLICATE_APP_MAPPING_COLLAPSED',
                   f'{key}: one app is counted once; product-family labels are metadata, not multipliers.')
        output[key] = canonical
    return output


def _timing(row, origin):
    retrieved = _instant(row.get('retrieved_at'), 'retrieved_at')
    supplied = bool(str(row.get('available_at') or '').strip())
    available = _instant(row['available_at'], 'available_at') if supplied else retrieved
    if available > retrieved:
        raise ValueError('available_at cannot follow retrieved_at for an already acquired source vintage')
    if available > origin:
        return retrieved, available, supplied, False
    return retrieved, available, supplied, True


def _select_vintages(records, measurement_key, issues, source):
    """Keep source vintages, resolve repeats, and select only a defensible latest vintage."""
    by_vintage = defaultdict(list)
    for row in records:
        by_vintage[(measurement_key(row), row['vintage_id'])].append(row)
    retained = []
    for (_, vintage), group in sorted(by_vintage.items(), key=lambda x: str(x[0])):
        signatures = {(r['value'], r['coverage_status']) for r in group}
        conflict = len(signatures) > 1
        # Earliest documented availability establishes when the same unchanged vintage was known.
        chosen = dict(min(group, key=lambda r: (r['available_at'], r['retrieved_at'], r['source_url'], r['_row'])))
        chosen['duplicate_rows_collapsed'] = len(group) - 1
        chosen['vintage_conflict'] = conflict
        chosen['selected_vintage'] = False
        if conflict:
            chosen['value'] = None
            chosen['qualified_measurement'] = False
            chosen['qualification_reason'] = 'SAME_VINTAGE_CONFLICT'
            _issue(issues, source, 'SAME_VINTAGE_CONFLICT',
                   f'Conflicting values or coverage for one measurement/vintage ({vintage}); excluded.')
        elif len(group) > 1:
            _issue(issues, source, 'DUPLICATE_ROWS_COLLAPSED', f'{len(group)} identical observations of one vintage.')
        retained.append(chosen)
    by_measurement = defaultdict(list)
    for row in retained:
        by_measurement[measurement_key(row)].append(row)
    for group in by_measurement.values():
        latest = max(r['available_at'] for r in group)
        current = [r for r in group if r['available_at'] == latest]
        signatures = {(r['value'], r['coverage_status'], r['vintage_conflict']) for r in current}
        if len(signatures) > 1:
            _issue(issues, source, 'LATEST_VINTAGE_TIE_CONFLICT',
                   'Different latest vintages have the same availability timestamp and disagree; no arbitrary average or winner.')
            for row in current:
                row['qualified_measurement'] = False
                row['qualification_reason'] = 'LATEST_VINTAGE_TIE_CONFLICT'
            continue
        winner = min(current, key=lambda r: (r['vintage_id'], r['retrieved_at'], r['source_url']))
        winner['selected_vintage'] = True
    return sorted(retained, key=lambda r: str(measurement_key(r)) + r['available_at'] + r['vintage_id'])


def _app_history(raw_rows, registry, origin, issues):
    records = []
    for row in raw_rows:
        n = row['_row']
        try:
            retrieved, available, explicit, at_origin = _timing(row, origin)
            start = date.fromisoformat(row['period_start'])
            end = date.fromisoformat(row['period_end'])
            expected_end = date(start.year, start.month, calendar.monthrange(start.year, start.month)[1])
            if start.day != 1 or end != expected_end:
                raise ValueError('Only exact, nonoverlapping calendar months are supported; period_start must be day 1 and period_end month end.')
            if not at_origin or end >= origin.date():
                _issue(issues, 'app_history.csv', 'FUTURE_OR_UNFINISHED_PERIOD_EXCLUDED',
                       'This vintage is unavailable at the forecast origin or the calendar month is not finished.', n)
                continue
            provider = str(row['provider']).strip()
            app = str(row['app_id']).strip()
            platform = _store(row['platform'])
            country = _country(row['country'])
            metric = str(row['metric']).strip().lower()
            definition = str(row['metric_definition']).strip()
            if not all((provider, app, platform, country, metric, definition, str(row['source_url']).strip())):
                raise ValueError('Provider, entity, geography, metric definition and source_url are required.')
            value = _num(row['value'])
            coverage = str(row['coverage_status']).strip().upper()
            if coverage == 'COMPLETE' and available.date() < end:
                raise ValueError('Complete-month availability cannot precede the month end')
            entry = registry.get((app, platform, country))
            reasons = []
            if entry is None:
                reasons.append('UNREGISTERED_APP')
                _issue(issues, 'app_history.csv', 'UNREGISTERED_APP', f'{platform}/{country}/{app}: no exact registry mapping.', n)
            elif not entry['mapping_verified']:
                reasons.append('APP_MAPPING_UNVERIFIED')
            if country != 'US':
                reasons.append('NON_US_CONTEXT')
            if entry is not None and entry['role'] not in PATIENT_ROLES:
                reasons.append('COMPANION_OR_NONPATIENT_CONTEXT')
            if metric not in DOWNLOAD_METRICS | ACTIVE_METRICS:
                reasons.append('UNSUPPORTED_METRIC')
                _issue(issues, 'app_history.csv', 'UNSUPPORTED_METRIC',
                       f'{metric}: not an accepted download or monthly active-use definition.', n)
            if coverage != 'COMPLETE':
                reasons.append('INCOMPLETE_MONTH')
            if value is None:
                reasons.append('MISSING_VALUE')
            record = {
                'provider': provider, 'app_id': app, 'platform': platform, 'country': country,
                'period_start': start.isoformat(), 'period_end': end.isoformat(),
                'month': f'{start.year:04d}-{start.month:02d}',
                'quarter': f'{start.year}Q{(start.month-1)//3+1}',
                'metric': metric, 'value': value, 'metric_definition': definition,
                'available_at': _iso(available), 'retrieved_at': _iso(retrieved),
                'availability_basis': 'EXPLICIT_VINTAGE_AVAILABILITY' if explicit else 'RETRIEVAL_ONLY',
                'source_url': row['source_url'].strip(),
                'vintage_id': str(row['vintage_id']).strip() or 'RETRIEVAL:' + _iso(retrieved),
                'coverage_status': coverage, 'company_id': entry['company'] if entry else 'UNKNOWN',
                'app_role': entry['role'] if entry else 'UNKNOWN',
                'product_families': entry['product_families'] if entry else [],
                'qualified_measurement': not reasons,
                'qualification_reason': '|'.join(reasons) if reasons else 'DEFINED_US_PATIENT_APP_MEASUREMENT',
                'model_adoption': 'NOT_ASSESSED', '_row': n,
            }
            records.append(record)
        except (ValueError, TypeError, OverflowError) as exc:
            _issue(issues, 'app_history.csv', 'INVALID_APP_ROW', str(exc), n, 'ERROR')
    key = lambda r: (r['provider'], r['app_id'], r['platform'], r['country'], r['metric'],
                     r['metric_definition'], r['period_start'], r['period_end'])
    output = _select_vintages(records, key, issues, 'app_history.csv')
    for row in output:
        row['eligible_for_adoption_panel'] = bool(row['selected_vintage'] and row['qualified_measurement'] and row['metric'] in DOWNLOAD_METRICS)
        row['eligible_for_active_use_panel'] = bool(row['selected_vintage'] and row['qualified_measurement'] and row['metric'] in ACTIVE_METRICS)
    return output


def _app_quarters(history):
    grouped = defaultdict(list)
    for row in history:
        if row['selected_vintage']:
            key = (row['provider'], row['app_id'], row['platform'], row['country'],
                   row['metric'], row['metric_definition'], row['quarter'])
            grouped[key].append(row)
    quarters = []
    for key, rows in sorted(grouped.items()):
        provider, app, store, country, metric, definition, quarter = key
        year, q = int(quarter[:4]), int(quarter[-1])
        expected = {f'{year:04d}-{m:02d}' for m in range(3*q-2, 3*q+1)}
        observed = {r['month'] for r in rows}
        complete = observed == expected and len(rows) == 3 and all(r['qualified_measurement'] for r in rows)
        aggregation = 'SUM_OF_THREE_MONTHLY_COUNTS' if metric in DOWNLOAD_METRICS else 'MEAN_OF_THREE_MONTHLY_ACTIVE_COUNTS' if metric in ACTIVE_METRICS else 'UNSUPPORTED'
        total = None
        if complete:
            total = sum(r['value'] for r in rows)
            if metric in ACTIVE_METRICS:
                total /= 3
        quarters.append({
            'provider': provider, 'app_id': app, 'platform': store, 'country': country,
            'company_id': rows[0]['company_id'], 'app_role': rows[0]['app_role'],
            'product_families': rows[0]['product_families'],
            'quarter': quarter, 'metric': metric, 'metric_definition': definition,
            'months_present': len(observed), 'months_required': 3,
            'missing_months': sorted(expected - observed), 'complete': complete,
            'qualification_reasons': sorted({r['qualification_reason'] for r in rows if not r['qualified_measurement']}),
            'value': total, 'aggregation': aggregation,
            'eligible_adoption_proxy': complete and metric in DOWNLOAD_METRICS,
            'eligible_active_use_proxy': complete and metric in ACTIVE_METRICS,
            'available_at': max(r['available_at'] for r in rows),
            'vintage_ids': sorted({r['vintage_id'] for r in rows}),
            'yoy_pct': None, 'yoy_status': 'NO_COMPLETE_COMPARABLE_PRIOR_YEAR_QUARTER',
            'model_adoption': 'NOT_ASSESSED',
            'interpretation': 'App activity proxy; not distinct patients. Monthly active counts are averaged, never summed into quarterly unique users.',
        })
    lookup = {(r['provider'], r['app_id'], r['platform'], r['country'], r['metric'], r['metric_definition'], r['quarter']):r for r in quarters}
    for row in quarters:
        prior_q = f"{int(row['quarter'][:4])-1}Q{row['quarter'][-1]}"
        prior = lookup.get((row['provider'],row['app_id'],row['platform'],row['country'],row['metric'],row['metric_definition'],prior_q))
        if row['complete'] and prior and prior['complete']:
            if prior['value'] > 0:
                row['yoy_pct'] = (row['value']/prior['value']-1)*100
                row['yoy_status'] = 'MATCHED_COMPLETE_QUARTERS_SAME_DEFINITION'
            else:
                row['yoy_status'] = 'PRIOR_VALUE_ZERO_RATIO_UNDEFINED'
    return quarters


def _accessory_registry(raw_rows, origin, issues):
    grouped = defaultdict(list)
    for row in raw_rows:
        asin = str(row['asin']).strip().upper()
        country = _country(row['country'])
        if len(asin) != 10 or not asin.isalnum():
            _issue(issues, 'accessory_products.csv', 'INVALID_ASIN', 'ASIN must be ten alphanumeric characters.', row['_row'], 'ERROR')
            continue
        grouped[(asin,country)].append(row)
    result = {}
    for key, rows in grouped.items():
        signatures = {tuple(str(r.get(c,'')).strip() for c in ACCESSORY_PRODUCT_FIELDS) for r in rows}
        if len(signatures) != 1:
            _issue(issues, 'accessory_products.csv', 'REGISTRY_CONFLICT', f'{key}: conflicting product mappings; brand use excluded.', severity='ERROR')
            continue
        raw = rows[0]
        reasons = []
        try:
            pack = _num(raw['pack_count'])
            if pack is None or pack <= 0 or int(pack) != pack:
                raise ValueError('pack_count must be a positive integer')
            verified_at = _instant(raw['verified_at'], 'verified_at')
            if verified_at > origin:
                reasons.append('PRODUCT_MAPPING_NOT_AVAILABLE_AT_ORIGIN')
        except ValueError as exc:
            pack = None
            verified_at = None
            reasons.append('INCOMPLETE_PRODUCT_VERIFICATION')
            _issue(issues, 'accessory_products.csv', 'INCOMPLETE_PRODUCT_VERIFICATION', str(exc), raw['_row'])
        status = raw['verification_status'].strip().upper()
        compatibility = raw['compatibility_status'].strip().upper()
        family = raw['compatibility_family'].strip()
        scope = raw['scope'].strip().upper()
        company = raw['company_id'].strip().upper()
        if status != 'VERIFIED' or not raw['source_url'].strip():
            reasons.append('UNVERIFIED_PRODUCT_MAPPING')
        if compatibility != 'SINGLE_FAMILY' or not family or any(x in family for x in ('|',';',',')):
            reasons.append('MULTI_COMPATIBLE_OR_UNKNOWN_ATTRIBUTION')
        if company in {'','UNKNOWN','MULTIPLE','MIXED'}:
            reasons.append('UNKNOWN_OR_MIXED_COMPANY')
        if scope not in {'CHILD_ASIN','PARENT_FAMILY'}:
            reasons.append('UNKNOWN_PRODUCT_SCOPE')
        if key[1] != 'US':
            reasons.append('NON_US_CONTEXT')
        result[key] = {
            'asin':key[0], 'country':key[1], 'company_id':company or 'UNKNOWN',
            'compatibility_family':family, 'compatibility_status':compatibility,
            'pack_count':pack, 'parent_asin':raw['parent_asin'].strip().upper(), 'scope':scope,
            'verification_status':status, 'verified_at':_iso(verified_at) if verified_at else None,
            'qualified_brand_mapping':not reasons, 'mapping_reason':'|'.join(reasons) if reasons else 'VERIFIED_SINGLE_FAMILY',
        }
    return result


def _accessories(raw_rows, registry, origin, issues):
    records = []
    for row in raw_rows:
        try:
            retrieved, available, explicit, at_origin = _timing(row, origin)
            observed = _instant(row['observed_at'], 'observed_at')
            if not at_origin or observed > origin:
                _issue(issues, 'accessory_observations.csv', 'FUTURE_OBSERVATION_EXCLUDED',
                       'Observation or its availability is later than forecast origin.', row['_row'])
                continue
            if available < observed:
                raise ValueError('available_at cannot precede observed_at for this snapshot')
            asin = row['asin'].strip().upper()
            country = _country(row['country'])
            provider = row['provider'].strip()
            metric = row['metric'].strip().lower()
            definition = row['metric_definition'].strip()
            scope = row['scope'].strip().upper()
            kind = row['measurement_kind'].strip().upper()
            if len(asin)!=10 or not asin.isalnum() or not all((country,provider,definition,row['source_url'].strip())):
                raise ValueError('Valid ASIN, provider, country, definition and source URL are required')
            value = _num(row['value'])
            reasons = []
            if metric not in ACCESSORY_METRICS:
                reasons.append('UNSUPPORTED_METRIC')
            elif kind != ACCESSORY_METRICS[metric]:
                reasons.append('METRIC_KIND_MISMATCH')
            coverage = row['coverage_status'].strip().upper()
            if coverage not in {'OBSERVED','COMPLETE'} or value is None:
                reasons.append('MISSING_OR_INCOMPLETE_NATIVE_VALUE')
            window = _num(row['window_days'])
            if metric == 'monthly_sold_lower_bound' and window is not None and window <= 0:
                reasons.append('INVALID_EXPLICIT_WINDOW_LENGTH')
            item = registry.get((asin,country))
            if item is None:
                brand_reason = 'UNREGISTERED_ASIN'
                _issue(issues, 'accessory_observations.csv', 'UNREGISTERED_ASIN',
                       f'{asin}/{country}: native observations retained; brand-use inference excluded.', row['_row'])
            elif item['scope'] != scope:
                brand_reason = 'PARENT_CHILD_SCOPE_MISMATCH'
            else:
                brand_reason = item['mapping_reason']
            brand_ok = item is not None and item['qualified_brand_mapping'] and item['scope']==scope
            records.append({
                'provider':provider,'asin':asin,'country':country,'metric':metric,'value':value,
                'metric_definition':definition,'observed_at':_iso(observed),
                'available_at':_iso(available),'retrieved_at':_iso(retrieved),
                'availability_basis':'EXPLICIT_VINTAGE_AVAILABILITY' if explicit else 'RETRIEVAL_ONLY',
                'source_url':row['source_url'].strip(),
                'vintage_id':row['vintage_id'].strip() or 'RETRIEVAL:'+_iso(retrieved),
                'coverage_status':coverage,'scope':scope,'measurement_kind':kind,'window_days':window,
                'window_definition':('EXPLICIT_DAYS' if window is not None else 'PLATFORM_DEFINED_PAST_MONTH') if metric=='monthly_sold_lower_bound' else 'NOT_APPLICABLE',
                'native_field':row['native_field'].strip(), 'native_history_semantics':row['native_history_semantics'].strip(),
                'company_id':item['company_id'] if item else 'UNKNOWN',
                'compatibility_family':item['compatibility_family'] if item else 'UNKNOWN',
                'pack_count':item['pack_count'] if item else None,
                'parent_asin':item['parent_asin'] if item else '',
                'qualified_measurement':not reasons,
                'qualification_reason':'|'.join(reasons) if reasons else 'DEFINED_NATIVE_OBSERVATION',
                'qualified_brand_mapping':bool(brand_ok),'brand_mapping_reason':brand_reason,
                'model_adoption':'NOT_ASSESSED','_row':row['_row'],
            })
        except (ValueError,TypeError,OverflowError) as exc:
            _issue(issues,'accessory_observations.csv','INVALID_ACCESSORY_ROW',str(exc),row['_row'],'ERROR')
    key = lambda r: (r['provider'],r['asin'],r['country'],r['metric'],r['metric_definition'],r['scope'],r['observed_at'])
    output = _select_vintages(records,key,issues,'accessory_observations.csv')
    for row in output:
        row['eligible_brand_use_proxy'] = bool(row['selected_vintage'] and row['qualified_measurement'] and row['qualified_brand_mapping'])
    return output


def _accessory_changes(observations):
    grouped = defaultdict(list)
    for row in observations:
        if row['selected_vintage'] and row['qualified_measurement']:
            key = (row['provider'],row['asin'],row['country'],row['metric'],row['metric_definition'],row['scope'])
            grouped[key].append(row)
    changes = []
    for _, rows in sorted(grouped.items()):
        ordered = sorted(rows,key=lambda r:r['observed_at'])
        for before, after in zip(ordered,ordered[1:]):
            days = (_instant(after['observed_at'])-_instant(before['observed_at'])).total_seconds()/86400
            if days<=0:
                continue
            is_badge = after['metric']=='monthly_sold_lower_bound'
            previous_window, current_window = before['window_days'], after['window_days']
            exact_window = is_badge and previous_window is not None and previous_window == current_window
            overlap = days < current_window if exact_window else None
            overlap_status = ('OVERLAPPING_EXPLICIT_WINDOW' if overlap else 'NONOVERLAPPING_EXPLICIT_WINDOW') if exact_window else ('UNKNOWN_PLATFORM_DEFINED_PAST_MONTH' if is_badge and previous_window is None and current_window is None else 'UNKNOWN_OR_CHANGED_WINDOW_DEFINITION' if is_badge else 'NOT_APPLICABLE')
            changes.append({
                'provider':after['provider'],'asin':after['asin'],'country':after['country'],
                'metric':after['metric'],'metric_definition':after['metric_definition'],'scope':after['scope'],
                'company_id':after['company_id'],'compatibility_family':after['compatibility_family'],
                'previous_observed_at':before['observed_at'],'observed_at':after['observed_at'],
                'previous_value':before['value'],'value':after['value'],
                'native_value_change':after['value']-before['value'],
                'native_value_change_pct':(after['value']/before['value']-1)*100 if before['value']>0 else None,
                'interval_days':days,'rolling_windows_overlap':overlap,'window_overlap_status':overlap_status,
                'previous_window_days':previous_window,'window_days':current_window,
                'eligible_brand_use_proxy':bool(before['eligible_brand_use_proxy'] and after['eligible_brand_use_proxy']),
                'brand_mapping_reason':after['brand_mapping_reason'],
                'quarterly_sales_total':None,'implied_users':None,
                'interpretation':('Change in a rounded rolling purchase-badge lower bound; neither interval unit sales nor customer growth.'
                                  if is_badge else 'Change in the same native metric for one listing; not patient or download growth.'),
                'available_at':max(before['available_at'],after['available_at']),
                'model_adoption':'NOT_ASSESSED',
            })
    return changes


def read_evidence_inputs(private_dir, app_registry, forecast_origin):
    """Read optional local inputs and return normalized, origin-filtered proxy panels.

    Monthly app observations are supported; daily files are rejected rather than
    blended with monthly totals. Missing files and incomplete quarters never
    become zero demand. The supplied app registry is authoritative: no matching
    by title, search phrase, ticker, or fuzzy product name occurs.
    """
    origin = _instant(forecast_origin,'forecast_origin')
    directory = Path(private_dir)
    issues, source_status = [], {}
    app_raw = _load_csv(directory/'app_history.csv',APP_HISTORY_FIELDS,issues,source_status)
    product_raw = _load_csv(directory/'accessory_products.csv',ACCESSORY_PRODUCT_FIELDS,issues,source_status)
    accessory_raw = _load_csv(directory/'accessory_observations.csv',ACCESSORY_OBSERVATION_FIELDS,issues,source_status)
    registry = _registry(app_registry,issues)
    history = _app_history(app_raw,registry,origin,issues)
    quarterly = _app_quarters(history)
    products = _accessory_registry(product_raw,origin,issues)
    accessories = _accessories(accessory_raw,products,origin,issues)
    matched = _accessory_changes(accessories)
    for rows in (history,accessories):
        for row in rows:
            row.pop('_row',None)
    coverage = [
        {'source':'app_history','stored_rows':len(app_raw),'normalized_vintage_rows':len(history),
         'selected_rows':sum(r['selected_vintage'] for r in history),
         'qualified_proxy_rows':sum(r['eligible_for_adoption_panel'] or r['eligible_for_active_use_panel'] for r in history),
         'complete_download_quarters':sum(r['eligible_adoption_proxy'] for r in quarterly),
         'status':'OBSERVATIONS_IMPORTED' if history else 'NO_USABLE_OBSERVATIONS',
         'missing_does_not_mean_zero':True},
        {'source':'accessories','stored_rows':len(accessory_raw),'normalized_vintage_rows':len(accessories),
         'selected_rows':sum(r['selected_vintage'] for r in accessories),
         'qualified_proxy_rows':sum(r['eligible_brand_use_proxy'] for r in accessories),
         'matched_snapshot_pairs':len(matched),
         'status':'OBSERVATIONS_IMPORTED' if accessories else 'NO_USABLE_OBSERVATIONS',
         'missing_does_not_mean_zero':True},
    ]
    return {
        'forecast_origin':_iso(origin),'app_history':history,'app_quarterly':quarterly,
        'accessory_products':list(products.values()),'accessory_observations':accessories,
        'accessory_matched_changes':matched,'coverage':coverage,'issues':issues,
        'source_status':source_status,'network_requests':0,'paid_requests':0,
        'model_adoption':'NOT_ASSESSED',
    }
