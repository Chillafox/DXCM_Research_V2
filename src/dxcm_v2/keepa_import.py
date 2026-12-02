"""Normalize a licensed, locally saved Keepa product response without network calls.

Histories are native change-point records. Their dates do not prove the values
were available to this research at those dates: imported history availability
is the caller-supplied acquisition timestamp. Keepa monthlySold is treated as a
rounded, rolling purchase-badge lower bound, never as exact monthly unit sales.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path

from .evidence import ACCESSORY_OBSERVATION_FIELDS, _instant, _iso

KEEPA_EPOCH = datetime(2011, 1, 1, tzinfo=timezone.utc)


def keepa_minutes_to_iso(minutes):
    """Convert a nonnegative native Keepa minute timestamp to a UTC ISO string."""
    if isinstance(minutes, bool):
        raise ValueError('Boolean is not a Keepa timestamp')
    value = float(minutes)
    if not math.isfinite(value) or value < 0 or int(value) != value:
        raise ValueError('Keepa timestamps must be nonnegative integer minutes since 2011-01-01 UTC')
    return _iso(KEEPA_EPOCH + timedelta(minutes=int(value)))


def _native_number(raw):
    if raw is None:
        return None
    if isinstance(raw, bool):
        raise ValueError('Boolean is not a native count')
    value = float(raw)
    if not math.isfinite(value):
        raise ValueError('Non-finite native count')
    if value == -1:
        return None
    if value < 0:
        raise ValueError('Unsupported negative native sentinel')
    return int(value) if value.is_integer() else value


def _pairs(history, name, asin, issues):
    if history is None:
        return []
    if not isinstance(history, list):
        issues.append({'asin':asin,'code':'INVALID_HISTORY_SHAPE','field':name,
                       'detail':'Expected [Keepa minute, value, ...] array.'})
        return []
    if not history:
        return []
    if all(isinstance(item,(list,tuple)) and len(item)==2 for item in history):
        return [tuple(item) for item in history]
    if len(history)%2:
        issues.append({'asin':asin,'code':'ODD_HISTORY_ARRAY','field':name,
                       'detail':'Odd-length history rejected rather than dropping a trailing value.'})
        return []
    return list(zip(history[::2],history[1::2]))


def parse_keepa_products(payload, *, retrieved_at, current_observed_at=None, country='US', source_fingerprint=None):
    """Return canonical rows, issues and source status from local Keepa JSON.

    retrieved_at is the actual API acquisition timestamp, not the date this
    parser happens to run. It is intentionally required. Current monthlySold
    uses its native lastSoldUpdate; only an explicit caller-supplied observation
    timestamp can substitute when that field is absent. Generic lastUpdate is
    never used for a field-specific observation.
    """
    retrieved = _instant(retrieved_at,'retrieved_at')
    explicit_current = _instant(current_observed_at,'current_observed_at') if current_observed_at else None
    if explicit_current and explicit_current > retrieved:
        raise ValueError('current_observed_at cannot follow retrieved_at')
    country = str(country).upper()
    if country != 'US':
        raise ValueError('This importer is scoped to US Amazon data; country must be US')
    if isinstance(payload,dict):
        products = payload.get('products')
        if products is None and 'asin' in payload:
            products = [payload]
    elif isinstance(payload,list):
        products = payload
    else:
        products = None
    if not isinstance(products,list):
        raise ValueError('Expected a Keepa product response with a products array, or a product object/list')
    fingerprint = source_fingerprint or hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    vintage = 'KEEPA_LOCAL:'+fingerprint[:20]
    rows, issues = [], []

    def emit(product, field, raw_value, raw_time, metric, *, current=False, scope='CHILD_ASIN'):
        asin = product['asin'].strip().upper()
        try:
            if raw_time is None:
                observed = explicit_current if current else None
            elif isinstance(raw_time,str) and ('T' in raw_time):
                observed = _instant(raw_time,field+' observation time')
            else:
                observed = _instant(keepa_minutes_to_iso(raw_time))
            if observed is None:
                issues.append({'asin':asin,'code':'CURRENT_FIELD_TIME_UNKNOWN','field':field,
                               'detail':'Current value omitted: no native field timestamp or explicit observed timestamp.'})
                return
            if observed > retrieved:
                raise ValueError('Native observation follows the acquisition timestamp')
            value = _native_number(raw_value)
            badge = metric=='monthly_sold_lower_bound'
            definition = ('KEEPA_MONTHLYSOLD_PLATFORM_PAST_MONTH_ROUNDED_PURCHASE_BADGE_LOWER_BOUND_V1' if badge
                          else 'KEEPA_REVIEWS_REVIEWCOUNT_CHILD_ASIN_NATIVE_COUNT_V1')
            rows.append({
                'provider':'Keepa','asin':asin,'country':'US','metric':metric,'value':value,
                'metric_definition':definition,'observed_at':_iso(observed),
                'available_at':_iso(retrieved),'retrieved_at':_iso(retrieved),
                'source_url':'https://www.amazon.com/dp/'+asin,'vintage_id':vintage,
                'coverage_status':'OBSERVED' if value is not None else 'MISSING',
                'scope':scope,
                'measurement_kind':'ROLLING_WINDOW_LOWER_BOUND' if badge else 'CUMULATIVE_NATIVE_COUNT',
                'window_days':None,'native_field':field,
                'native_history_semantics':'CURRENT_FIELD_SNAPSHOT' if current else 'CHANGEPOINT_HISTORY',
            })
        except (ValueError,TypeError,OverflowError) as exc:
            issues.append({'asin':asin,'code':'INVALID_NATIVE_OBSERVATION','field':field,'detail':str(exc)})

    for index, product in enumerate(products):
        if not isinstance(product,dict):
            issues.append({'product_index':index,'code':'INVALID_PRODUCT','detail':'Product must be a JSON object.'})
            continue
        asin = str(product.get('asin') or '').strip().upper()
        if len(asin)!=10 or not asin.isalnum():
            issues.append({'product_index':index,'code':'INVALID_ASIN','detail':'ASIN must contain ten alphanumeric characters.'})
            continue
        if 'productType' not in product:
            issues.append({'asin':asin,'code':'PRODUCT_TYPE_NOT_SUPPLIED',
                           'detail':'Subset export omits productType; standard-child scope is unverified and requires registry qualification.'})
        elif isinstance(product['productType'],bool) or product['productType'] not in (0,'0'):
            issues.append({'asin':asin,'code':'UNSUPPORTED_PRODUCT_TYPE','field':'productType',
                           'detail':'This importer supports standard child products (type 0) only; variation parents and other explicit or invalid types are excluded.'})
            continue
        domain = product.get('domainId')
        if domain is not None and str(domain)!='1':
            issues.append({'asin':asin,'code':'NON_US_MARKETPLACE_EXCLUDED','detail':'domainId is not the US Amazon domain (1).'})
            continue
        if domain is None:
            issues.append({'asin':asin,'code':'COUNTRY_CALLER_DECLARED','detail':'No domainId; US scope comes from the explicit importer country contract.'})
        normalized = dict(product,asin=asin)
        for when, value in _pairs(product.get('monthlySoldHistory'),'monthlySoldHistory',asin,issues):
            emit(normalized,'monthlySoldHistory',value,when,'monthly_sold_lower_bound')
        if 'monthlySold' in product:
            native_time = product.get('lastSoldUpdate')
            if native_time is not None:
                try:
                    if float(native_time)<0:
                        native_time = None
                except (ValueError,TypeError):
                    pass
            emit(normalized,'monthlySold',product['monthlySold'],native_time,'monthly_sold_lower_bound',current=True)
        reviews = product.get('reviews') or {}
        if not isinstance(reviews,dict):
            issues.append({'asin':asin,'code':'INVALID_REVIEWS_OBJECT','detail':'reviews must be a JSON object.'})
            reviews = {}
        review_count = reviews.get('reviewCount')
        if isinstance(review_count,list):
            for when,value in _pairs(review_count,'reviews.reviewCount',asin,issues):
                emit(normalized,'reviews.reviewCount',value,when,'review_count')
        elif review_count is not None:
            native_time = reviews.get('lastUpdate',product.get('lastRatingUpdate'))
            if native_time is not None:
                try:
                    if float(native_time)<0:
                        native_time = None
                except (ValueError,TypeError):
                    pass
            emit(normalized,'reviews.reviewCount',review_count,native_time,'review_count',current=True)
        if product.get('csv') is not None:
            issues.append({'asin':asin,'code':'SHARED_CSV_REVIEW_SERIES_NOT_IMPORTED',
                           'detail':'csv COUNT_REVIEWS can include shared parent/variation data; only reviews.reviewCount is imported here.'})
        if reviews.get('ratingCount') is not None:
            issues.append({'asin':asin,'code':'RATINGCOUNT_SERIES_NOT_IMPORTED',
                           'detail':'reviews.ratingCount is not treated as current reviews or downloads.'})
    # Identical endpoint/history values at an identical native time represent one observation.
    unique = {}
    for row in rows:
        key = tuple(str(row.get(k)) for k in ('asin','country','metric','metric_definition','observed_at','value','coverage_status','scope'))
        if key not in unique or row['native_history_semantics']=='CURRENT_FIELD_SNAPSHOT':
            unique[key] = row
    output = sorted(unique.values(),key=lambda r:(r['asin'],r['metric'],r['observed_at'],str(r['value'])))
    return {
        'observations':output,'issues':issues,
        'source_status':{'provider':'Keepa','source_fingerprint':fingerprint,
                         'products_supplied':len(products),'normalized_rows':len(output),
                         'retrieved_at':_iso(retrieved),'country':'US'},
        'network_requests':0,'paid_requests':0,
        'interpretation':'Native badge lower bounds and review counts; no sales estimates, quarterly sales totals, or implied patient counts.',
    }


def import_keepa_json(path, *, retrieved_at, output_csv=None, current_observed_at=None, country='US'):
    """Read local JSON; optionally create a new canonical CSV without overwriting."""
    source = Path(path)
    raw = source.read_bytes()
    payload = json.loads(raw.decode('utf-8-sig'))
    result = parse_keepa_products(payload,retrieved_at=retrieved_at,
        current_observed_at=current_observed_at,country=country,
        source_fingerprint=hashlib.sha256(raw).hexdigest())
    if output_csv is not None:
        destination = Path(output_csv)
        destination.parent.mkdir(parents=True,exist_ok=True)
        with destination.open('x',encoding='utf-8',newline='') as f:
            writer = csv.DictWriter(f,fieldnames=ACCESSORY_OBSERVATION_FIELDS)
            writer.writeheader()
            writer.writerows(result['observations'])
        result['output_filename'] = destination.name
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description='Import locally licensed Keepa product JSON; no API calls.')
    parser.add_argument('input_json',type=Path)
    parser.add_argument('--retrieved-at',required=True,help='Actual timezone-aware acquisition timestamp of the saved response')
    parser.add_argument('--current-observed-at',help='Actual current-field observation timestamp, used only if native field date is absent')
    parser.add_argument('--output-csv',required=True,type=Path,help='New canonical CSV path; existing files are never overwritten')
    args = parser.parse_args(argv)
    result = import_keepa_json(args.input_json,retrieved_at=args.retrieved_at,
                              current_observed_at=args.current_observed_at,output_csv=args.output_csv)
    print(json.dumps({'status':'IMPORTED','rows':len(result['observations']),
                      'issues':result['issues'],'network_requests':0,'paid_requests':0,
                      'output_filename':result['output_filename']},indent=2))
    return 0


if __name__=='__main__':
    raise SystemExit(main())
