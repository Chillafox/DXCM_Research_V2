"""Offline app-history plans and strict supplied-data imports; no HTTP execution."""
from __future__ import annotations

import calendar
from collections import Counter
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
from urllib.parse import urlencode

APPH_VERSION = 'APP_HISTORY_PREP_1.0'
APPH_ESTIMATES_URL = 'https://api.appfigures.com/v2/reports/estimates'
APPH_DOCS = {
    'estimates': 'https://docs.appfigures.com/reference/estimates/',
    'products': 'https://docs.appfigures.com/reference/products/',
    'credits': 'https://help.appfigures.com/en/article/appfigures-api-cli-and-mcp-access-limits-and-public-data-1seiibo/',
    'coverage': 'https://help.appfigures.com/en/article/how-to-compare-your-downloads-and-revenue-with-estimates-in-competitor-intelligence-ey4pid/',
}
APPH_METRICS = {'downloads_estimated': 'estimated_downloads', 'monthly_active_users_estimated': 'estimated_monthly_active_users'}
APPH_MISSING_STATES = {'NOT_RETURNED', 'MISSING_RETURNED_NULL', 'SUPPRESSED', 'NOT_AVAILABLE', 'PRE_LAUNCH', 'IDENTITY_UNRESOLVED', 'PROVIDER_ACCESS_UNVERIFIED'}


def apph_timestamp(value):
    parsed = datetime.fromisoformat(str(value).strip().replace('Z', '+00:00'))
    if parsed.tzinfo is None:
        raise ValueError('Timestamp requires an explicit timezone.')
    return parsed.astimezone(timezone.utc)


def apph_sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def apph_months(start_month='2021-10', end_month='2026-09'):
    start = date.fromisoformat(start_month + '-01')
    end = date.fromisoformat(end_month + '-01')
    if end < start:
        raise ValueError('End month precedes start month.')
    result = []
    while start <= end:
        last = date(start.year, start.month, calendar.monthrange(start.year, start.month)[1])
        result.append((start.isoformat()[:7], start.isoformat(), last.isoformat()))
        start = date(start.year + (start.month == 12), 1 if start.month == 12 else start.month + 1, 1)
    return result


def apph_registry(registry):
    if isinstance(registry, (str, Path)):
        registry = json.loads(Path(registry).read_text(encoding='utf-8-sig'))
    rows = registry.get('app_registry', []) if isinstance(registry, dict) else registry
    result, seen = [], set()
    for source in rows:
        row = dict(source)
        key = str(row.get('app_key', '')).strip()
        if not key or key in seen:
            raise ValueError('Every registry row needs a unique app_key.')
        seen.add(key)
        row['store_app_id'] = str(row.get('store_app_id') or '').strip()
        row['country'] = str(row.get('country') or '').upper()
        if row['country'] != 'US':
            raise ValueError('This preparation is the explicit US panel; do not merge other countries.')
        if row.get('store') not in {'APPLE_APP_STORE', 'GOOGLE_PLAY'}:
            raise ValueError('Unrecognized app store; keep it in a separate explicitly mapped route.')
        result.append(row)
    return result


def apph_resolve_product(app, payload, retrieved_at):
    """Validate supplied official product metadata, without querying the provider."""
    app = apph_registry([app])[0]
    if not app['store_app_id']:
        raise ValueError('Resolve the historical store ID before assigning a provider ID.')
    if not isinstance(payload, dict) or payload.get('type') != 'app':
        raise ValueError('Expected a completed product response for an app; HTTP 202 is not a resolved identity.')
    store = 'apple' if app['store'] == 'APPLE_APP_STORE' else 'google_play'
    if payload.get('store') != store:
        raise ValueError('Provider/store mismatch.')
    candidates = [str(payload[k]) for k in ('vendor_identifier', 'ref_no' if store == 'apple' else 'sku') if payload.get(k) not in (None, '')]
    if not candidates or any(v != app['store_app_id'] for v in candidates):
        raise ValueError('Provider metadata does not match the requested store identifier.')
    provider_id = str(payload.get('id', ''))
    if not provider_id.isdigit() or int(provider_id) <= 0:
        raise ValueError('Missing positive Appfigures product ID.')
    return {'provider': 'APPFIGURES', 'app_key': app['app_key'], 'store': app['store'],
            'country': 'US', 'store_app_id': app['store_app_id'], 'provider_app_id': provider_id,
            'mapping_status': 'VERIFIED_STORE_ID_MATCH',
            'verified_at_utc': apph_timestamp(retrieved_at).isoformat(),
            'provider_name': str(payload.get('name', '')), 'provider_developer': str(payload.get('developer', '')),
            'metadata_canonical_json_sha256': apph_sha(payload),
            'product_attribution_status': app.get('mapping_status', 'UNREVIEWED')}


def apph_prepare(registry, provider_crosswalk=None, start_month='2021-10', end_month='2026-09'):
    """Build complete coverage and bounded requests. This function never sends them."""
    apps = apph_registry(registry)
    mappings = {}
    for item in provider_crosswalk or []:
        row = dict(item)
        if row.get('provider') != 'APPFIGURES':
            continue
        if row.get('mapping_status') != 'VERIFIED_STORE_ID_MATCH':
            continue
        key = str(row.get('app_key', ''))
        if key in mappings:
            raise ValueError('Duplicate provider crosswalk for app_key.')
        apph_timestamp(row['verified_at_utc'])
        if not str(row.get('provider_app_id', '')).isdigit():
            raise ValueError('Invalid provider product ID.')
        if len(str(row.get('metadata_canonical_json_sha256', ''))) != 64:
            raise ValueError('Crosswalk requires the verified metadata hash.')
        mappings[key] = row
    if set(mappings) - {app['app_key'] for app in apps}:
        raise ValueError('Provider crosswalk contains an unregistered app_key.')
    windows = apph_months(start_month, end_month)
    coverage, requests, lookups = [], [], []
    coverage_requests = []
    for app in apps:
        mapping = mappings.get(app['app_key'])
        if mapping:
            for key in ('store', 'country', 'store_app_id'):
                if str(mapping.get(key)) != str(app.get(key)):
                    raise ValueError('Provider mapping differs from the registered ' + key)
        known_id = bool(app['store_app_id'])
        if known_id:
            store = 'apple' if app['store'] == 'APPLE_APP_STORE' else 'google_play'
            lookups.append({'app_key': app['app_key'], 'method': 'GET', 'url': f"https://api.appfigures.com/v2/products/{store}/{app['store_app_id']}",
                            'documented_credits_per_request': 2, 'execution_status': 'NOT_SENT', 'documentation_url': APPH_DOCS['products']})
        for metric in APPH_METRICS:
            state = 'PROVIDER_ACCESS_UNVERIFIED' if known_id else 'IDENTITY_UNRESOLVED'
            coverage_requests.append({'app_key': app['app_key'], 'store_app_id': app['store_app_id'], 'store': app['store'],
                'company_id': app.get('canonical_company_id', app.get('company', '')),
                'product_context_ids': app.get('canonical_product_ids', []), 'role': app.get('role', ''),
                'country': 'US', 'metric': metric, 'requested_start': start_month, 'requested_end': end_month,
                'target_months': len(windows), 'status': state, 'app_name': app.get('app_name', '')})
            for month, first, last in windows:
                coverage.append({'app_key': app['app_key'], 'metric': metric, 'month': month, 'country': 'US',
                                 'period_start': first, 'period_end': last, 'status': state, 'value': None})
        if mapping:
            for month, first, last in windows:
                params = {'products': mapping['provider_app_id'], 'countries': 'US', 'group_by': 'date,country',
                          'start_date': first, 'end_date': last, 'format': 'json'}
                request = {'provider': 'APPFIGURES', 'app_key': app['app_key'], 'store_app_id': app['store_app_id'],
                    'provider_app_id': mapping['provider_app_id'], 'store': app['store'], 'country': 'US',
                    'device_scope': mapping.get('device_scope') or ('UNCONFIRMED_APPFIGURES_IOS_SCOPE' if app['store'] == 'APPLE_APP_STORE' else 'UNCONFIRMED_ANDROID_SCOPE'),
                    'device_scope_evidence_reference': mapping.get('device_scope_evidence_reference', ''),
                    'metric': 'downloads_estimated', 'month': month, 'method': 'GET', 'endpoint': APPH_ESTIMATES_URL,
                    'params': params, 'url_without_credentials': APPH_ESTIMATES_URL + '?' + urlencode(params),
                    'identity_metadata_sha256': mapping['metadata_canonical_json_sha256'],
                    'documented_base_credits_per_request': 30, 'execution_status': 'NOT_SENT',
                    'cash_price_usd': None, 'purchase_or_access_approved': False,
                    'documentation_url': APPH_DOCS['estimates']}
                request['request_id'] = apph_sha(request)
                requests.append(request)
    return {'version': APPH_VERSION, 'registry': apps, 'coverage_requests': coverage_requests,
        'coverage_ledger': coverage, 'lookup_descriptors': lookups, 'request_descriptors': requests,
        'summary': {'registered_apps': len(apps), 'target_months': len(windows),
            'coverage_cells': len(coverage), 'resolved_provider_apps': len(mappings),
            'planned_estimate_requests': len(requests), 'network_requests': 0, 'paid_requests': 0,
            'status': 'PREPARED_NO_HISTORICAL_VALUES_ACQUIRED'},
        'credit_plan': {'currency_price_usd': None, 'cash_quote_status': 'UNKNOWN_ACCOUNT_QUOTE_REQUIRED',
            'documented_estimate_request_credits': 30, 'documented_metadata_request_credits': 2,
            'conditional_estimate_request_credits': 30 * len(requests),
            'conditional_metadata_request_credits': 2 * len(lookups),
            'basis': 'Single-app bounded requests; confirm account entitlement and metering before execution.',
            'maus_api_access': 'NOT_ESTABLISHED_BY_APPFIGURES_ESTIMATES_ENDPOINT',
            'documentation_url': APPH_DOCS['credits']}}


def apph_validate_rows(rows):
    """Validate normalized supplied estimates and prevent quiet PIT promotion."""
    seen = set()
    result = []
    for source in rows:
        row = dict(source)
        required = ('provider', 'app_key', 'store_app_id', 'provider_app_id', 'store', 'country', 'device_scope',
                    'metric', 'period_start', 'period_end', 'granularity', 'unit', 'value_status',
                    'observed_at_utc', 'available_at_utc', 'vintage_basis', 'measurement_type',
                    'source_sha256', 'source_revision', 'permission_status')
        missing = [k for k in required if row.get(k) in (None, '')]
        if missing:
            raise ValueError('Normalized row is missing fields: ' + ', '.join(missing))
        if row['country'] != 'US' or row['store'] not in {'APPLE_APP_STORE', 'GOOGLE_PLAY'}:
            raise ValueError('App estimate store/country is outside the prepared contract.')
        if row['metric'] not in APPH_METRICS or row['unit'] != APPH_METRICS[row['metric']]:
            raise ValueError('Metric/unit mismatch; downloads and active users are distinct.')
        if row['measurement_type'] != 'PROVIDER_ESTIMATE':
            raise ValueError('This importer must not relabel vendor estimates as observed users.')
        first, last = date.fromisoformat(row['period_start']), date.fromisoformat(row['period_end'])
        if last < first:
            raise ValueError('Invalid observation period.')
        if row['granularity'] not in {'DAILY', 'MONTHLY'}:
            raise ValueError('Unsupported granularity.')
        if row['metric'] == 'monthly_active_users_estimated' and row['granularity'] != 'MONTHLY':
            raise ValueError('MAU cannot be imported as daily downloads or summed daily counts.')
        if row['granularity'] == 'DAILY' and first != last:
            raise ValueError('A daily value must describe one day.')
        allowed_scopes = {'IPHONE_ONLY', 'IPHONE_AND_IPAD', 'UNCONFIRMED_APPFIGURES_IOS_SCOPE'} if row['store'] == 'APPLE_APP_STORE' else {'ANDROID_HANDHELD_AND_TABLET', 'ANDROID_HANDHELD_ONLY', 'UNCONFIRMED_ANDROID_SCOPE'}
        if row['device_scope'] not in allowed_scopes:
            raise ValueError('Device scope is incompatible with the app store.')
        if not row['device_scope'].startswith('UNCONFIRMED_') and not row.get('device_scope_evidence_reference'):
            raise ValueError('Confirmed device coverage needs endpoint-specific provider evidence.')
        value = row.get('value')
        if row['value_status'] == 'ESTIMATED':
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                raise ValueError('Estimated values must be finite nonnegative numbers; zero is valid.')
        elif row['value_status'] in APPH_MISSING_STATES:
            if value is not None:
                raise ValueError('Missing/suppressed values require null, not an invented zero.')
        else:
            raise ValueError('Unrecognized estimate status.')
        observed = apph_timestamp(row['observed_at_utc'])
        available = apph_timestamp(row['available_at_utc'])
        if available > observed:
            raise ValueError('Availability cannot be later than the supplied retrieval observation.')
        release = row.get('provider_release_at_utc')
        if row['vintage_basis'] == 'CURRENT_VINTAGE_RETRIEVAL':
            if available != observed or row.get('historical_point_in_time_eligible'):
                raise ValueError('A current-vintage pull must use retrieval availability and remain retrospective.')
        elif row['vintage_basis'] == 'VERIFIED_POINT_IN_TIME':
            if not release or not row.get('vintage_evidence_reference') or not row.get('vintage_evidence_sha256'):
                raise ValueError('Historical availability requires explicit timestamped vintage evidence.')
            if apph_timestamp(release) != available:
                raise ValueError('Verified vintage availability must equal the evidenced release time.')
        else:
            raise ValueError('Unknown vintage basis.')
        if len(str(row['source_sha256'])) != 64:
            raise ValueError('A source SHA-256 is required.')
        identity = tuple(row[k] for k in ('provider', 'provider_app_id', 'store', 'country', 'device_scope', 'metric',
                                          'period_start', 'period_end', 'granularity', 'source_revision', 'available_at_utc'))
        if identity in seen:
            raise ValueError('Duplicate normalized estimate identity; resolve the conflict instead of summing it.')
        seen.add(identity)
        row['historical_point_in_time_eligible'] = bool(row['vintage_basis'] == 'VERIFIED_POINT_IN_TIME')
        row['eligible_for_model'] = False
        row['model_use_status'] = 'PREPARATION_ONLY_REQUIRES_MEASUREMENT_AND_LICENSE_REVIEW'
        result.append(row)
    return result


def apph_import_appfigures(payload, request, retrieved_at, source_sha256=None,
                          permission_status='UNCONFIRMED', source_revision='CURRENT_VENDOR_MODEL_UNSPECIFIED'):
    """Parse a supplied single-product date/country response, including absent days."""
    if request.get('provider') != 'APPFIGURES' or request.get('metric') != 'downloads_estimated':
        raise ValueError('This parser accepts only the documented Appfigures download response.')
    params = request['params']
    if params.get('group_by') != 'date,country' or params.get('countries') != 'US':
        raise ValueError('Expected exact single-product US date/country request contract.')
    if str(params.get('products')) != str(request.get('provider_app_id')) or ',' in str(params['products']):
        raise ValueError('Response parser requires one resolved product ID.')
    if not isinstance(payload, dict) or any(k in payload for k in ('error', 'errors')):
        raise ValueError('Expected a successful date-indexed response, not an error or pending lookup.')
    observed = apph_timestamp(retrieved_at).isoformat()
    hash_basis = 'SUPPLIED_RAW_FILE_SHA256' if source_sha256 else 'CANONICAL_JSON_SHA256'
    source_sha256 = source_sha256 or apph_sha(payload)
    first = date.fromisoformat(params['start_date'])
    last = date.fromisoformat(params['end_date'])
    leaves = {}
    for day_text, country_map in payload.items():
        try:
            day = date.fromisoformat(day_text)
        except (ValueError, TypeError) as exc:
            raise ValueError('Unexpected response shape; confirm provider schema before import.') from exc
        if not first <= day <= last:
            raise ValueError('Response contains dates outside the requested window.')
        if not isinstance(country_map, dict) or set(country_map) - {'US'}:
            raise ValueError('Response contains an unexpected country or aggregate.')
        if 'US' not in country_map:
            continue
        leaf = country_map['US']
        if not isinstance(leaf, dict) or 'downloads' not in leaf:
            raise ValueError('Missing documented downloads field.')
        if leaf.get('iso', 'US') != 'US' or leaf.get('date', day_text) != day_text:
            raise ValueError('Country/date metadata conflicts with the requested leaf.')
        value = leaf['downloads']
        if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0):
            raise ValueError('Invalid provider download estimate.')
        leaves[day_text] = value
    rows = []
    day = first
    while day <= last:
        key = day.isoformat()
        present = key in leaves
        value = leaves.get(key)
        status = 'NOT_RETURNED' if not present else 'MISSING_RETURNED_NULL' if value is None else 'ESTIMATED'
        rows.append({k: request[k] for k in ('provider', 'app_key', 'store_app_id', 'provider_app_id', 'store', 'country', 'device_scope', 'metric')})
        rows[-1].update(period_start=key, period_end=key, granularity='DAILY', value=value,
            value_status=status, unit='estimated_downloads', measurement_type='PROVIDER_ESTIMATE',
            observed_at_utc=observed, available_at_utc=observed, provider_release_at_utc=None,
            vintage_basis='CURRENT_VINTAGE_RETRIEVAL', historical_point_in_time_eligible=False,
            source_sha256=source_sha256, source_hash_basis=hash_basis, source_revision=source_revision, permission_status=permission_status,
            raw_request_id=request.get('request_id', ''), device_scope_evidence_reference=request.get('device_scope_evidence_reference', ''),
            missingness_note='Provider did not establish whether omission/null reflects suppression, coverage or zero; it remains missing.' if value is None else '')
        day += timedelta(days=1)
    return apph_validate_rows(rows)


def apph_monthly_coverage(registry, rows, start_month='2021-10', end_month='2026-09'):
    """Retain all requested app/metric/month cells; never inflate MAU by summation."""
    apps = apph_registry(registry)
    allowed = {a['app_key']: a for a in apps}
    rows = apph_validate_rows(rows)
    requested_months = {month for month, _, _ in apph_months(start_month, end_month)}
    grouped = {}
    for row in rows:
        app = allowed.get(row['app_key'])
        if app is None or app['store_app_id'] != row['store_app_id'] or app['store'] != row['store']:
            raise ValueError('Imported estimate does not match the registered app identity.')
        month = row['period_start'][:7]
        if month not in requested_months:
            raise ValueError('Imported row falls outside the explicitly requested research window.')
        if row['period_end'][:7] != month:
            raise ValueError('Normalize cross-month aggregates before monthly coverage.')
        grouped.setdefault((row['app_key'], row['metric'], month), []).append(row)
    result = []
    for app in apps:
        for metric in APPH_METRICS:
            for month, first, last in apph_months(start_month, end_month):
                group = grouped.get((app['app_key'], metric, month), [])
                expected_days = date.fromisoformat(last).day
                out = {'app_key': app['app_key'], 'metric': metric, 'month': month, 'country': 'US',
                       'expected_days': expected_days, 'observed_days': 0, 'value': None,
                       'coverage_status': 'NOT_IMPORTED', 'available_at_utc': None, 'eligible_for_model': False}
                if group:
                    series = {(r['provider'], r['provider_app_id'], r['device_scope'], r['source_revision'], r['available_at_utc']) for r in group}
                    if len(series) != 1:
                        raise ValueError('Choose one provider/device/vintage per series before aggregation.')
                    granularities = {r['granularity'] for r in group}
                    out['available_at_utc'] = max(r['available_at_utc'] for r in group)
                    if granularities == {'MONTHLY'}:
                        if len(group) != 1 or group[0]['period_start'] != first or group[0]['period_end'] != last:
                            raise ValueError('A monthly aggregate must cover exactly one complete month.')
                        r = group[0]
                        out.update(value=r['value'], coverage_status='PROVIDER_MONTHLY_ESTIMATE' if r['value_status'] == 'ESTIMATED' else r['value_status'],
                                   observed_days=None, expected_days=None)
                    elif granularities == {'DAILY'} and metric == 'downloads_estimated':
                        days = [r['period_start'] for r in group]
                        if len(days) != len(set(days)):
                            raise ValueError('Duplicate daily estimates cannot be summed.')
                        valid = [r for r in group if r['value_status'] == 'ESTIMATED']
                        out['observed_days'] = len(valid)
                        out['partial_observed_sum'] = sum(r['value'] for r in valid) if valid else None
                        if len(valid) == expected_days:
                            out.update(value=out['partial_observed_sum'], coverage_status='ALL_DAYS_RETURNED_ESTIMATES')
                        else:
                            out['coverage_status'] = 'INCOMPLETE_DAILY_ESTIMATE_COVERAGE'
                    else:
                        raise ValueError('Mixed granularity or unsupported MAU aggregation.')
                result.append(out)
    return result
