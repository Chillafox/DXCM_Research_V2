"""Offline Amazon accessory planning and Keepa response normalization.

No HTTP client, credentials, account subscription or paid execution is included.
Provider field definitions were checked against official Keepa documentation on
2026-11-29. Raw response bytes and a receipt remain required for actual imports.
"""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import csv
import hashlib
import json
import math
import re

ACC_VERSION = "accessory_history_prep_v1"
ACC_ASIN_RE = re.compile(r"^[A-Z0-9]{10}$")
ACC_KEEPA_EPOCH = datetime(2011, 1, 1, tzinfo=timezone.utc)
ACC_METRICS = {
    0: ("amazon_offer_price", "USD", 2, "ASIN_OFFER", 100),
    1: ("lowest_new_offer_price", "USD", 2, "ASIN_OFFER", 100),
    3: ("reference_category_rank", "rank", 2, "REFERENCE_CATEGORY_UNRESOLVED", 1),
    16: ("star_rating", "stars", 2, "NON_VARIATION_SPECIFIC", 10),
    17: ("rating_count", "ratings", 2, "NON_VARIATION_SPECIFIC", 1),
    18: ("buybox_price_including_shipping", "USD", 3, "ASIN_OFFER", 100),
}
ACC_REGISTRY_COLUMNS = [
    "marketplace", "asin", "asin_identity_status", "source_url", "verified_at",
    "brand", "title", "parent_asin_current", "canonical_product_ids",
    "compatibility_status", "compatibility_source_url", "accessory_type",
    "pack_units", "pack_unit_kind", "mapping_valid_from", "mapping_valid_to",
    "shared_count_group_id", "notes",
]


def acc_utc(value):
    parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("An explicit timezone is required.")
    return parsed.astimezone(timezone.utc)


def acc_keepa_time(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value != int(value) or value < 0:
        raise ValueError("Invalid Keepa minute value.")
    return ACC_KEEPA_EPOCH + timedelta(minutes=int(value))


def acc_scope_products(scope_registry):
    entities = scope_registry.get("entities", [])
    products = [dict(e) for e in entities if e.get("entity_type") == "PRODUCT"]
    ids = [p.get("entity_id") for p in products]
    if not products or any(not x for x in ids) or len(ids) != len(set(ids)):
        raise ValueError("A unique full master product registry is required.")
    return products


def acc_prepare(scope_registry, asin_registry=None, *, start="2021-10-01", end_exclusive="2026-10-01"):
    """Build the full intended frame, discovery descriptors and bounded token plan."""
    products = acc_scope_products(scope_registry)
    allowed = {p["entity_id"] for p in products}
    records = [] if asin_registry is None else list(asin_registry)
    grouped, exclusions = {}, []
    for number, row in enumerate(records):
        row = dict(row)
        asin = str(row.get("asin") or "").strip().upper()
        requested = row.get("canonical_product_ids") or []
        pids = [x.strip() for x in requested.split("|") if x.strip()] if isinstance(requested, str) else list(requested) if isinstance(requested, (list, tuple, set)) else []
        reason = None
        if row.get("marketplace") != "amazon.com":
            reason = "NON_US_MARKETPLACE_RETAINED_NOT_REQUESTED"
        elif not ACC_ASIN_RE.fullmatch(asin):
            reason = "ASIN_UNRESOLVED"
        elif row.get("asin_identity_status") != "VERIFIED" or not row.get("source_url"):
            reason = "ASIN_IDENTITY_REVIEW_REQUIRED"
        elif not pids or set(pids) - allowed:
            reason = "MASTER_PRODUCT_CONTEXT_REQUIRED"
        if reason:
            exclusions.append({"registry_row": number, "asin": asin, "reason": reason, "source_row": row})
            continue
        item = grouped.setdefault(asin, {"asin": asin, "canonical_product_ids": set(), "registry_rows": [], "compatibility_statuses": set()})
        item["canonical_product_ids"].update(pids)
        item["compatibility_statuses"].add(row.get("compatibility_status") or "UNVERIFIED")
        item["registry_rows"].append(number)
    assets = [{**r, "canonical_product_ids": sorted(r["canonical_product_ids"]),
               "compatibility_statuses": sorted(r["compatibility_statuses"])} for r in grouped.values()]
    assets.sort(key=lambda r: r["asin"])
    queries = []
    for product in products:
        aliases = {str(product["entity_name"]).lower()}
        aliases.update(str(a["alias"]).lower() for a in scope_registry.get("aliases", [])
                       if a.get("entity_id") == product["entity_id"] and a.get("alias"))
        for text in sorted(aliases):
            # Broad product terms avoid excluding plural/synonym accessory titles.
            # Search matches remain discovery contexts, never compatibility evidence.
            queries.append({"query_id": hashlib.sha256(text.encode()).hexdigest()[:20],
                "canonical_product_id": product["entity_id"], "query_context_only": True,
                "method": "POST", "endpoint": "https://api.keepa.com/query",
                "params_without_credentials": {"domain": 1},
                "body": {"title": text, "page": 0, "perPage": 100},
                "pagination": "ALL_SOURCE_PAGES_WITH_SAVED_CURSOR_AND_10000_QUERY_BOUND",
                "paid_execution": "NOT_AUTHORIZED_BY_PREPARATION"})
    for family in scope_registry.get("entities", []):
        if family.get("entity_type") != "BRAND_FAMILY":
            continue
        aliases = {str(family["entity_name"]).lower()}
        aliases.update(str(a["alias"]).lower() for a in scope_registry.get("aliases", [])
                       if a.get("entity_id") == family["entity_id"] and a.get("alias"))
        for text in sorted(aliases):
            queries.append({"query_id": hashlib.sha256(text.encode()).hexdigest()[:20],
                "canonical_product_id": None, "canonical_family_id": family["entity_id"],
                "query_context_only": True, "method": "POST", "endpoint": "https://api.keepa.com/query",
                "params_without_credentials": {"domain": 1},
                "body": {"title": text, "page": 0, "perPage": 100},
                "pagination": "ALL_SOURCE_PAGES_WITH_SAVED_CURSOR_AND_10000_QUERY_BOUND",
                "paid_execution": "NOT_AUTHORIZED_BY_PREPARATION"})
    requests = []
    asins = [x["asin"] for x in assets]
    for offset in range(0, len(asins), 100):
        batch = asins[offset:offset + 100]
        requests.append({"method": "GET", "endpoint": "https://api.keepa.com/product",
            "params_without_credentials": {"domain": 1, "asin": ",".join(batch),
                "history": 1, "rating": 1, "update": -1, "historical-variations": 1},
            "asin_count": len(batch), "planned_max_tokens": 3 * len(batch),
            "purpose": "EXISTING_HISTORY_COVERAGE_PROBE_NO_LIVE_REFRESH"})
    coverage = []
    for product in products:
        matches = [a for a in assets if product["entity_id"] in a["canonical_product_ids"]]
        coverage.append({"canonical_product_id": product["entity_id"],
            "canonical_company_id": product["parent_company_id"], "product_name": product["entity_name"],
            "economic_role": product.get("role_vs_dxcm"), "registered_asins": len(matches),
            "coverage_status": "ASIN_REGISTERED_HISTORY_NOT_ACQUIRED" if matches else "ASIN_DISCOVERY_REQUIRED",
            "compatibility_validated": False, "target_start": start, "target_end_exclusive": end_exclusive,
            "historical_downloaded": False})
    return {"version": ACC_VERSION, "mode": "PREPARE", "network_requests": 0, "paid_requests": 0,
        "all_master_products": coverage, "registry": assets, "registry_exclusions": exclusions,
        "discovery_queries": queries, "product_requests": requests,
        "discovery_frame_status": "MASTER_ALIASES_REGISTERED_ACCESSORY_RELEVANCE_REVIEW_REQUIRED",
        "cost_plan": {"currency_quote": None, "subscription_cost_usd": None,
            "subscription_status": "CURRENT_QUOTE_REQUIRED", "approved_new_spend_usd": 0,
            "product_request_max_tokens": 3 * len(asins), "discovery_cost_tokens": None,
            "discovery_cost_formula": "Sum over saved Finder pages of 10 + ceil(returned_ASINs/100); verify tokensConsumed.",
            "all_retrievable_final_cost": "UNKNOWN_UNTIL_DISCOVERY_AND_PROVIDER_COVERAGE_AUDIT"}}


def acc_import_keepa(payload, receipt):
    """Normalize existing JSON only; never infer exact units, users or historical PIT."""
    if not isinstance(payload, dict) or not isinstance(payload.get("products"), list):
        raise ValueError("Expected a Keepa response object containing products[].")
    if receipt.get("provider") != "KEEPA" or receipt.get("marketplace") != "amazon.com":
        raise ValueError("Receipt must identify KEEPA and amazon.com.")
    retrieved = acc_utc(receipt.get("retrieved_at"))
    receipt_id = str(receipt.get("receipt_id") or "").strip()
    if not receipt_id or not re.fullmatch(r"[a-fA-F0-9]{64}", str(receipt.get("source_file_sha256") or "")):
        raise ValueError("A receipt ID and source file SHA-256 are required.")
    rows, identities, issues, coverage = [], [], [], []

    def issue(asin, field, reason, raw=None):
        issues.append({"asin": asin, "field": field, "issue": reason, "raw": raw})

    def series(product, field, values, metric, unit, step=2, divisor=1, value_scope="ASIN", category_id=None):
        asin = product["asin"]
        if values is None:
            coverage.append({"asin": asin, "provider_field": field, "metric": metric, "status": "NOT_RETURNED", "change_points": 0})
            return
        if not isinstance(values, list) or len(values) % step:
            issue(asin, field, "MALFORMED_HISTORY_ARRAY", values)
            return
        valid_times = []
        for position in range(0, len(values), step):
            raw_time, value = values[position:position + 2]
            try:
                at = acc_keepa_time(raw_time)
            except (ValueError, OverflowError):
                issue(asin, field, "INVALID_PROVIDER_TIMESTAMP", raw_time)
                continue
            if at > retrieved:
                issue(asin, field, "FUTURE_PROVIDER_TIMESTAMP", raw_time)
                continue
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                issue(asin, field, "INVALID_NUMERIC_VALUE", value)
                continue
            status = "OBSERVED"
            normalized = value / divisor
            lower_bound = None
            if value < 0:
                normalized = None
                status = "NO_OFFER_OR_UNAVAILABLE" if unit == "USD" else "PROVIDER_MISSING_SENTINEL"
            elif metric == "bought_past_month_badge_lower_bound":
                if value == 0:
                    normalized = None
                    status = "BADGE_NOT_OBSERVED"
                else:
                    lower_bound = value
                    status = "BRACKETED_BADGE_NOT_EXACT_SALES"
            elif unit == "rank" and value == 0:
                normalized = None
                status = "INVALID_ZERO_RANK"
            elif unit == "stars" and value > 50:
                normalized = None
                status = "INVALID_RATING_RANGE"
            if step == 3:
                shipping = values[position + 2]
                if isinstance(shipping, bool) or not isinstance(shipping, (int, float)) or not math.isfinite(shipping):
                    issue(asin, field, "INVALID_SHIPPING_VALUE", shipping)
                    continue
                if value >= 0 and shipping >= 0:
                    normalized = (value + shipping) / divisor
                elif value >= 0:
                    normalized = None
                    status = "SHIPPING_MISSING"
            row = {"source_provider": "KEEPA", "receipt_id": receipt_id,
                "source_file_sha256": receipt["source_file_sha256"], "marketplace": "amazon.com",
                "country": "US", "asin": asin, "parent_asin_current": product.get("parentAsin"),
                "parent_identity_time_basis": "CURRENT_SNAPSHOT_NOT_BACKDATED",
                "product_type": product.get("productType"),
                "provider_field": field, "metric": metric, "unit": unit, "value_scope": value_scope,
                "category_id": category_id, "provider_observed_at": at.isoformat(),
                "retrieved_at": retrieved.isoformat(), "available_at": retrieved.isoformat(),
                "historical_vintage_status": "RETRIEVED_HISTORY_NOT_PIT_CERTIFIED",
                "license_status": receipt.get("license_status", "UNVERIFIED"),
                "series_kind": "CHANGE_EVENTS", "raw_value": value, "value": normalized,
                "lower_bound": lower_bound, "upper_bound": None,
                "measurement_status": status, "exact_sales_units": None, "distinct_users": None,
                "mapping_status": "COMPATIBILITY_REVIEW_REQUIRED", "eligible_for_model": False}
            if field == "csv[1]":
                row["price_basis"] = "LISTING_PRICE" if at < datetime(2026, 2, 23, tzinfo=timezone.utc) else "LANDING_PRICE_INCLUDING_SHIPPING"
                row["definition_break"] = "KEEPA_NEW_2026_02_23"
            if field == "reviews.ratingCount":
                row["provider_series_warning"] = "DOCUMENTED_NO_UPDATES_SINCE_2025_04_09"
            if step == 3:
                row["raw_shipping"] = values[position + 2]
            rows.append(row)
            valid_times.append(at)
        coverage.append({"asin": asin, "provider_field": field, "metric": metric,
            "status": "CHANGE_POINTS_RETURNED_COVERAGE_UNCERTIFIED" if valid_times else "NO_USABLE_CHANGE_POINTS",
            "change_points": len(valid_times), "first_provider_observation": min(valid_times).isoformat() if valid_times else None,
            "last_provider_observation": max(valid_times).isoformat() if valid_times else None,
            "complete_60_months": None})

    for product in payload["products"]:
        if not isinstance(product, dict):
            issue("", "products", "INVALID_PRODUCT_OBJECT", product)
            continue
        asin = str(product.get("asin") or "").upper()
        if not ACC_ASIN_RE.fullmatch(asin) or product.get("domainId") != 1:
            issue(asin, "identity", "INVALID_ASIN_OR_NON_US_PRODUCT")
            continue
        product = dict(product, asin=asin)
        identities.append({"asin": asin, "marketplace": "amazon.com", "title_current": product.get("title"),
            "product_type": product.get("productType"),
            "brand_current": product.get("brand"), "parent_asin_current": product.get("parentAsin"),
            "parent_asin_history_raw": product.get("parentAsinHistory"),
            "historical_variations_raw": product.get("historicalVariations"),
            "tracking_since_raw": product.get("trackingSince"), "listed_since_raw": product.get("listedSince"),
            "pack_units": None, "compatibility_status": "REVIEW_REQUIRED", "receipt_id": receipt_id})
        if product.get("productType") in (3, 4, 5):
            issue(asin, "productType", "INACCESSIBLE_INVALID_OR_PARENT_REQUIRES_IDENTITY_REVIEW", product.get("productType"))
        history = product.get("csv") or []
        if not isinstance(history, list):
            issue(asin, "csv", "INVALID_CSV_HISTORY_CONTAINER")
            history = []
        for index, (metric, unit, step, value_scope, divisor) in ACC_METRICS.items():
            if index == 3 and isinstance(product.get("salesRanks"), dict) and product["salesRanks"]:
                continue  # Named category series avoid a duplicated reference-rank series.
            series(product, f"csv[{index}]", history[index] if len(history) > index else None,
                   metric, unit, step, divisor, value_scope)
        ranks = product.get("salesRanks") or {}
        if isinstance(ranks, dict):
            for category, values in ranks.items():
                series(product, f"salesRanks.{category}", values, "category_sales_rank", "rank", value_scope="ASIN_CATEGORY", category_id=str(category))
        else:
            issue(asin, "salesRanks", "INVALID_CATEGORY_RANK_CONTAINER")
        series(product, "monthlySoldHistory", product.get("monthlySoldHistory"),
               "bought_past_month_badge_lower_bound", "Amazon_badge_bracket_lower_bound", value_scope="VARIATION_SPECIFIC")
        reviews = product.get("reviews") or {}
        if not isinstance(reviews, dict):
            issue(asin, "reviews", "INVALID_REVIEWS_CONTAINER")
            reviews = {}
        for key, metric, unit in [("reviewCount", "text_review_count", "text_reviews"), ("ratingCount", "variation_rating_count", "ratings")]:
            series(product, "reviews." + key, reviews.get(key), metric, unit, value_scope="VARIATION_SPECIFIC")
    unique = {}
    for row in rows:
        key = tuple(row[x] for x in ("asin", "provider_field", "provider_observed_at"))
        if key in unique and (unique[key]["measurement_status"] == "CONFLICT_REVIEW_REQUIRED" or
                              (unique[key]["raw_value"], unique[key].get("raw_shipping")) != (row["raw_value"], row.get("raw_shipping"))):
            issue(row["asin"], row["provider_field"], "CONFLICTING_SAME_TIME_OBSERVATION", row)
            unique[key]["measurement_status"] = "CONFLICT_REVIEW_REQUIRED"
            unique[key]["value"] = None
            unique[key]["lower_bound"] = None
        else:
            unique[key] = row
    return {"version": ACC_VERSION, "mode": "IMPORT", "observations": list(unique.values()),
            "identity_review": identities, "coverage": coverage, "issues": issues,
            "network_requests": 0, "paid_requests": 0, "source_is_historical": True,
            "historical_completeness": "UNVERIFIED_PER_ASIN_METRIC", "eligible_for_model": False}


def acc_import_keepa_file(path, receipt):
    path = Path(path)
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != receipt.get("source_file_sha256"):
        raise ValueError("Raw Keepa response does not match the supplied receipt hash.")
    return acc_import_keepa(json.loads(raw.decode("utf-8-sig")), receipt)


def acc_read_registry(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))
