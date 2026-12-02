"""Optional Apple public metadata and review refresh, with offline planning first.

This module does not retrieve download history. Public review feeds are a
convenience sample and their ``updated`` field is not an original publication
date. Request caches contain normalized records only; author identities and
raw response bodies are never persisted.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
from pathlib import Path
import time
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


PROJECT_PAGE_LIMIT = 10
DEFAULT_REQUEST_INTERVAL_SECONDS = 3.1
REQUEST_TIMEOUT_SECONDS = 20
CACHE_SCHEMA_VERSION = 1

METADATA_FIELDS = (
    "app_key", "app_id", "company", "product_families", "app_role", "store",
    "country", "geography_basis", "app_name", "developer", "bundle_id",
    "version", "release_date", "current_version_release_date", "rating_count",
    "average_rating", "observed_at", "available_at", "measurement_type",
    "source_url",
)
REVIEW_FIELDS = (
    "app_key", "app_id", "company", "product_families", "app_role", "store",
    "country", "geography_basis", "review_id", "rating", "title", "body",
    "app_version", "review_updated_at", "original_published_at",
    "review_date_basis", "observed_at", "available_at", "source_url",
    "semantic_review_status",
)


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _registry_rows(registry):
    if isinstance(registry, dict):
        registry = registry.get("app_registry_seed", registry.get("apps", []))
    if hasattr(registry, "to_dict"):
        registry = registry.to_dict(orient="records")
    return list(registry)


def _eligible_apps(registry, include_companions=False):
    included, skipped, seen = [], [], set()
    for row in _registry_rows(registry):
        app = dict(row)
        app_id = str(app.get("store_app_id", app.get("app_id", "")) or "").strip()
        store = str(app.get("store", "")).upper()
        country = str(app.get("country", "")).upper()
        role = str(app.get("role", app.get("app_role", ""))).upper()
        key = str(app.get("app_key", app_id))
        reason = None
        if store not in {"APPLE_APP_STORE", "IOS", "APPLE"}:
            reason = "NOT_APPLE_STORE"
        elif country != "US":
            reason = "NOT_US_STOREFRONT"
        elif not app_id.isdigit() or int(app_id) <= 0:
            reason = "UNRESOLVED_APP_ID"
        elif str(app.get("priority", "")).startswith("VERIFY_") or "UNVERIFIED" in str(app.get("current_availability", "")):
            reason = "CURRENT_IDENTITY_NOT_VERIFIED"
        elif not role.startswith("PATIENT") and not (include_companions and role in {"CAREGIVER_REMOTE_MONITORING", "RETROSPECTIVE_REPORTING"}):
            reason = "COMPANION_OR_UNCLASSIFIED_APP"
        elif app_id in seen:
            reason = "DUPLICATE_APP_ID"
        if reason:
            skipped.append({"app_key": key, "app_id": app_id, "reason": reason})
            continue
        app.update(app_key=key, store_app_id=app_id, store="APPLE_APP_STORE", country="US", role=role)
        included.append(app)
        seen.add(app_id)
    return included, skipped


def _check_pages(max_review_pages):
    if isinstance(max_review_pages, bool) or not isinstance(max_review_pages, int) or not 0 <= max_review_pages <= PROJECT_PAGE_LIMIT:
        raise ValueError("max_review_pages must be an integer from 0 to 10 (the project request cap).")


def plan_apple_refresh(app_registry, max_review_pages=3, include_companions=False):
    """Return a maximum request plan without network access or file writes."""
    _check_pages(max_review_pages)
    apps, _ = _eligible_apps(app_registry, include_companions)
    plan = []
    for app in apps:
        app_id = app["store_app_id"]
        common = {"app_key": app["app_key"], "app_id": app_id, "country": "US"}
        plan.append({**common, "request_kind": "metadata", "page": None,
                     "url": "https://itunes.apple.com/lookup?" + urlencode({"id": app_id, "country": "us"})})
        for page in range(1, max_review_pages + 1):
            plan.append({**common, "request_kind": "reviews", "page": page,
                         "url": f"https://itunes.apple.com/us/rss/customerreviews/page={page}/id={app_id}/sortby=mostrecent/json"})
    return plan


def _label(value):
    if isinstance(value, dict):
        value = value.get("label")
    return "" if value is None else str(value)


def _number(value, integer=False):
    if value is None or value == "" or isinstance(value, bool):
        return None
    try:
        result = float(value)
        if result != result or result in {float("inf"), float("-inf")}:
            return None
        return int(result) if integer and result.is_integer() else (None if integer else result)
    except (TypeError, ValueError):
        return None


def _common(app, observed_at, url):
    families = app.get("product_families", [])
    if isinstance(families, list):
        families = "|".join(str(x) for x in families)
    return {
        "app_key": app["app_key"], "app_id": app["store_app_id"],
        "company": app.get("company", ""), "product_families": families,
        "app_role": app["role"], "store": "APPLE_APP_STORE", "country": "US",
        "geography_basis": "US_STOREFRONT_NOT_VERIFIED_USER_LOCATION",
        "observed_at": observed_at, "available_at": observed_at, "source_url": url,
    }


def _parse_metadata(payload, app, observed_at, url):
    if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
        raise ValueError("Metadata response does not contain a results list.")
    matches = [r for r in payload["results"] if isinstance(r, dict) and str(r.get("trackId", "")) == app["store_app_id"]]
    if not matches:
        return {"status": "APP_NOT_FOUND", "records": []}
    item = matches[0]
    record = {
        **_common(app, observed_at, url), "app_name": item.get("trackName", ""),
        "developer": item.get("sellerName", item.get("artistName", "")),
        "bundle_id": item.get("bundleId", ""), "version": item.get("version", ""),
        "release_date": item.get("releaseDate", ""),
        "current_version_release_date": item.get("currentVersionReleaseDate", ""),
        "rating_count": _number(item.get("userRatingCount"), integer=True),
        "average_rating": _number(item.get("averageUserRating")),
        "measurement_type": "CURRENT_METADATA_SNAPSHOT_NOT_DOWNLOADS",
    }
    return {"status": "SUCCESS", "records": [record]}


def _parse_reviews(payload, app, observed_at, url):
    if not isinstance(payload, dict) or not isinstance(payload.get("feed"), dict):
        raise ValueError("Review response does not contain a feed object.")
    feed = payload["feed"]
    entries = feed.get("entry", [])
    if isinstance(entries, dict):
        entries = [entries]
    if not isinstance(entries, list):
        raise ValueError("Review feed entry is not a list or object.")
    records, skipped_entries = [], 0
    for item in entries:
        if not isinstance(item, dict):
            skipped_entries += 1
            continue
        review_id = _label(item.get("id"))
        rating = _number(_label(item.get("im:rating")), integer=True)
        if not review_id or rating not in {1, 2, 3, 4, 5}:
            skipped_entries += 1
            continue
        updated = _label(item.get("updated"))
        records.append({
            **_common(app, observed_at, url), "review_id": review_id,
            "rating": rating, "title": _label(item.get("title")),
            "body": _label(item.get("content")),
            "app_version": _label(item.get("im:version")),
            "review_updated_at": updated, "original_published_at": None,
            "review_date_basis": "RSS_UPDATED_DATE" if updated else "MISSING",
            "semantic_review_status": "UNREVIEWED",
        })
    links = feed.get("link", [])
    if isinstance(links, dict):
        links = [links]
    relations = {str(link.get("attributes", {}).get("rel", "")) for link in links if isinstance(link, dict)}
    has_next = ("next" in relations) if relations.intersection({"next", "last", "first", "previous"}) else None
    return {"status": "SUCCESS" if records else "EMPTY_VISIBLE_FEED", "records": records,
            "has_next": has_next, "skipped_entries": skipped_entries,
            "feed_updated_at": _label(feed.get("updated"))}


def _atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def _read_jsonl(path):
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _history_key(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _append_history(path, records, history_rows, history_keys):
    new_rows = []
    for row in records:
        key = _history_key(row)
        if key not in history_keys:
            new_rows.append(row)
            history_rows.append(row)
            history_keys.add(key)
    if new_rows:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            for row in new_rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def _latest(rows, fields):
    result = {}
    for row in rows:
        key = tuple(str(row.get(field, "")) for field in fields)
        previous = result.get(key)
        if previous is None or str(row.get("observed_at", "")) >= str(previous.get("observed_at", "")):
            result[key] = row
    return sorted(result.values(), key=lambda x: tuple(str(x.get(field, "")) for field in fields))


def _write_csv(path, rows, fields):
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            displayed = dict(row)
            for field in ("title", "body"):
                value = displayed.get(field)
                if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
                    # Neutralize spreadsheet formulas only in the CSV display
                    # export. Private JSONL/cache retain exact text for NLP.
                    displayed[field] = "'" + value
            writer.writerow(displayed)
    os.replace(temporary, path)


def refresh_apple_public(app_registry, cache_dir, execute=False, max_review_pages=3,
                         force_refresh=False, include_companions=False):
    """Plan or execute a bounded, free public Apple refresh.

    With ``execute=False`` this function makes no network requests and writes
    no files. With execution enabled, a previous successful response is reused
    unless ``force_refresh=True``. Cached observation timestamps are preserved.
    This function never requests credentials, download estimates, or paid data.
    """
    plan = plan_apple_refresh(app_registry, max_review_pages, include_companions)
    apps, skipped = _eligible_apps(app_registry, include_companions)
    manifest = {
        "status": "PLAN_ONLY", "started_at": _now(), "network_requests": 0,
        "cache_hits": 0, "paid_requests": 0, "paid_cost_usd": 0.0,
        "max_planned_requests": len(plan), "eligible_apps": len(apps),
        "skipped_apps": skipped, "request_status": [], "app_status": [], "errors": [],
        "cache_warnings": [],
        "max_review_pages": max_review_pages,
        "page_limit_basis": "PROJECT_CAP_NOT_APPLE_COVERAGE_GUARANTEE",
        "review_date_basis": "RSS_UPDATED_DATE_NOT_ORIGINAL_PUBLICATION",
        "geography_basis": "US_STOREFRONT_NOT_VERIFIED_USER_LOCATION",
        "downloads_collected": False,
    }
    if not execute:
        return {"status": "PLAN_ONLY", "request_plan": plan, "metadata": [],
                "reviews": [], "manifest": manifest, "export_paths": {}}

    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    history_paths = {kind: cache_dir / "history" / f"{kind}.jsonl" for kind in ("metadata", "reviews")}
    histories = {kind: _read_jsonl(path) for kind, path in history_paths.items()}
    history_keys = {kind: {_history_key(row) for row in rows} for kind, rows in histories.items()}
    requests_by_app = {app["app_key"]: [r for r in plan if r["app_key"] == app["app_key"]] for app in apps}
    last_started = None
    stop_all = False

    for app in apps:
        seen_ids, page_fingerprints = set(), set()
        app_result = {"app_key": app["app_key"], "app_id": app["store_app_id"], "metadata_status": "NOT_REQUESTED", "review_records_seen": 0, "stop_reason": "PROJECT_PAGE_CAP"}
        for request_row in requests_by_app[app["app_key"]]:
            kind, url = request_row["request_kind"], request_row["url"]
            cache_key = hashlib.sha256(url.encode("utf-8")).hexdigest()
            cache_path = cache_dir / "requests" / f"{cache_key}.json"
            parsed = None
            from_cache = False
            if cache_path.exists() and not force_refresh:
                try:
                    cached = json.loads(cache_path.read_text(encoding="utf-8"))
                    candidate = cached.get("parsed", {})
                    if cached.get("schema_version") == CACHE_SCHEMA_VERSION and cached.get("url") == url and isinstance(candidate.get("records"), list) and "status" in candidate:
                        parsed = candidate
                        from_cache = True
                        manifest["cache_hits"] += 1
                    else:
                        manifest["cache_warnings"].append({"app_key": app["app_key"], "request_kind": kind, "page": request_row["page"], "reason": "CACHE_SCHEMA_MISMATCH"})
                except (OSError, ValueError, TypeError):
                    manifest["cache_warnings"].append({"app_key": app["app_key"], "request_kind": kind, "page": request_row["page"], "reason": "CACHE_UNREADABLE"})
            if parsed is None:
                if last_started is not None:
                    remaining = DEFAULT_REQUEST_INTERVAL_SECONDS - (time.monotonic() - last_started)
                    if remaining > 0:
                        time.sleep(remaining)
                last_started = time.monotonic()
                manifest["network_requests"] += 1
                try:
                    request = Request(url, headers={"Accept": "application/json", "User-Agent": "DXCM-Equity-Research/2.0 (public app metadata research)"})
                    with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
                        payload = json.loads(response.read().decode("utf-8-sig"))
                    observed_at = _now()
                    parsed = (_parse_metadata if kind == "metadata" else _parse_reviews)(payload, app, observed_at, url)
                    _atomic_json(cache_path, {"schema_version": CACHE_SCHEMA_VERSION, "url": url, "request_kind": kind, "observed_at": observed_at, "parsed": parsed})
                except (HTTPError, URLError, OSError, ValueError, TypeError) as exc:
                    error = {"app_key": app["app_key"], "request_kind": kind, "page": request_row["page"], "error_type": type(exc).__name__, "http_status": getattr(exc, "code", None)}
                    manifest["errors"].append(error)
                    missing_surface = isinstance(exc, HTTPError) and exc.code == 404
                    manifest["request_status"].append({**request_row, "status": "UNAVAILABLE_HTTP_404" if missing_surface else "ERROR", "cache_reused": False})
                    if missing_surface:
                        # A retired app/feed must not prevent other patient apps
                        # from being checked. This is unavailable data, not zero.
                        app_result["stop_reason"] = "APP_OR_REVIEW_FEED_UNAVAILABLE_HTTP_404"
                        if kind == "metadata":
                            app_result["metadata_status"] = "UNAVAILABLE_HTTP_404"
                    else:
                        app_result["stop_reason"] = "STOPPED_ON_REQUEST_ERROR"
                        stop_all = True
                    break
            manifest["request_status"].append({**request_row, "status": parsed["status"], "cache_reused": from_cache})
            records = parsed["records"]
            if kind == "metadata":
                app_result["metadata_status"] = parsed["status"]
                _append_history(history_paths[kind], records, histories[kind], history_keys[kind])
                if parsed["status"] != "SUCCESS":
                    app_result["stop_reason"] = "APP_NOT_FOUND_NOT_ZERO_DOWNLOADS"
                    break
                continue
            ids = {row["review_id"] for row in records}
            fingerprint = tuple(sorted(ids))
            if not records:
                app_result["stop_reason"] = "EMPTY_VISIBLE_FEED_NOT_ZERO_CUSTOMER_EXPERIENCE"
                break
            if fingerprint in page_fingerprints or ids.issubset(seen_ids):
                app_result["stop_reason"] = "REPEATED_PAGE_IDS"
                break
            page_fingerprints.add(fingerprint)
            app_result["review_records_seen"] += len(ids - seen_ids)
            seen_ids.update(ids)
            _append_history(history_paths[kind], records, histories[kind], history_keys[kind])
            if parsed.get("has_next") is False:
                app_result["stop_reason"] = "NO_NEXT_PAGE"
                break
        manifest["app_status"].append(app_result)
        if stop_all:
            break

    eligible_ids = {app["store_app_id"] for app in apps}
    metadata = _latest([row for row in histories["metadata"] if row.get("app_id") in eligible_ids], ("store", "country", "app_id"))
    reviews = _latest([row for row in histories["reviews"] if row.get("app_id") in eligible_ids], ("store", "country", "app_id", "review_id"))
    paths = {"metadata_csv": cache_dir / "app_metadata.csv", "reviews_csv": cache_dir / "app_reviews.csv", "manifest_json": cache_dir / "apple_refresh_manifest.json"}
    _write_csv(paths["metadata_csv"], metadata, METADATA_FIELDS)
    _write_csv(paths["reviews_csv"], reviews, REVIEW_FIELDS)
    status = "PARTIAL_STOPPED" if stop_all else ("PARTIAL" if manifest["errors"] else "COMPLETE")
    manifest.update(status=status, finished_at=_now(), metadata_rows=len(metadata), unique_review_rows=len(reviews), review_sample_scope="CUMULATIVE_VISIBLE_REVIEWS_OBSERVED_IN_THIS_PRIVATE_CACHE_NOT_FULL_HISTORY")
    _atomic_json(paths["manifest_json"], manifest)
    return {"status": manifest["status"], "request_plan": plan, "metadata": metadata,
            "reviews": reviews, "manifest": manifest,
            "export_paths": {key: str(path) for key, path in paths.items()}}
