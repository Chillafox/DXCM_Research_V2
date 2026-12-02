"""Notebook-only offline orchestration for supplied App and accessory histories."""

G3_VERSION = "03G_PREPARATION_1.0"
G3_APP_COLUMNS = [
    "provider", "app_key", "store_app_id", "provider_app_id", "store", "country", "device_scope",
    "metric", "period_start", "period_end", "granularity", "unit", "value", "value_status",
    "measurement_type", "observed_at_utc", "available_at_utc", "provider_release_at_utc",
    "vintage_basis", "historical_point_in_time_eligible", "source_sha256", "source_hash_basis",
    "source_revision", "permission_status", "raw_request_id", "device_scope_evidence_reference",
    "missingness_note", "eligible_for_model", "model_use_status",
]
G3_ACC_COLUMNS = [
    "source_provider", "receipt_id", "source_file_sha256", "marketplace", "country", "asin",
    "parent_asin_current", "parent_identity_time_basis", "product_type", "provider_field", "metric",
    "unit", "value_scope", "category_id", "provider_observed_at", "retrieved_at", "available_at",
    "historical_vintage_status", "license_status", "series_kind", "raw_value", "raw_shipping",
    "value", "lower_bound", "upper_bound", "measurement_status", "exact_sales_units", "distinct_users",
    "mapping_status", "eligible_for_model", "price_basis", "definition_break", "provider_series_warning",
]
G3_ACC_METRICS = ["price", "category_sales_rank", "bought_past_month_badge_lower_bound",
                  "rating_count", "text_review_count", "availability"]


def g3_project_root(override="", start=None):
    """Find only the original named research project, not the public V1 release."""
    expected = "DXCM_Equity_Research"
    def valid(candidate):
        return (candidate.is_dir() and candidate.name.casefold() == expected.casefold()
                and (candidate / "data").is_dir() and (candidate / "notebooks").is_dir())
    if str(override).strip():
        chosen = Path(override).expanduser().resolve()
        if not valid(chosen):
            raise FileNotFoundError("PROJECT_ROOT_OVERRIDE must be the original DXCM_Equity_Research folder containing data and notebooks. Do not select the GitHub V1 release.")
        return chosen
    current = Path(start or Path.cwd()).resolve()
    candidates = [current, *current.parents, Path(r"C:\Users\franklinpeng\Desktop\DXCM_Equity_Research")]
    for candidate in candidates:
        if valid(candidate):
            return candidate.resolve()
    raise FileNotFoundError("Open this notebook inside DXCM_Equity_Research/notebooks, or set PROJECT_ROOT_OVERRIDE to the original project folder. No files were written.")


def g3_path(value, relative_to):
    path = Path(str(value)).expanduser()
    return path.resolve() if path.is_absolute() else (Path(relative_to) / path).resolve()


def g3_json(path):
    # Refuse nonstandard NaN/Infinity in receipts and source JSON.
    def invalid_constant(value):
        raise ValueError("Non-finite JSON constant: " + value)
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), parse_constant=invalid_constant)


def g3_rows_file(path, root):
    if not str(path).strip():
        return []
    resolved = g3_path(path, root)
    if resolved.suffix.lower() == ".csv":
        with resolved.open(encoding="utf-8-sig", newline="") as stream:
            return list(csv.DictReader(stream))
    value = g3_json(resolved)
    if not isinstance(value, list) or not all(isinstance(r, dict) for r in value):
        raise ValueError("Expected a CSV or a JSON list of objects: " + resolved.name)
    return value


def g3_import_entries(path, root):
    if not str(path).strip():
        return [], root
    resolved = g3_path(path, root)
    value = g3_json(resolved)
    rows = value.get("imports") if isinstance(value, dict) else value
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise ValueError("An import list must contain imports: [objects].")
    return rows, resolved.parent


def g3_verified_source(entry, relative_to, provider):
    for key in ("raw_file", "receipt_file"):
        if not isinstance(entry.get(key), str) or not entry[key].strip():
            raise ValueError("Import entry requires " + key)
    raw_path = g3_path(entry["raw_file"], relative_to)
    receipt_path = g3_path(entry["receipt_file"], relative_to)
    receipt = g3_json(receipt_path)
    if not isinstance(receipt, dict) or receipt.get("provider") != provider:
        raise ValueError("Receipt provider does not match the import route.")
    if not str(receipt.get("receipt_id") or "").strip():
        raise ValueError("Receipt requires an actual nonblank receipt_id.")
    raw = raw_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != receipt.get("source_file_sha256"):
        raise ValueError("Raw source SHA-256 differs from receipt; source was not imported.")
    evidence = {"provider": provider, "raw_file": str(raw_path), "source_sha256": digest,
                "receipt_file": str(receipt_path), "receipt_sha256": hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
                "receipt_id": receipt["receipt_id"]}
    return g3_json(raw_path), receipt, raw_path, evidence


def g3_safe_issue(route, number, exc, entry=None):
    return {"route": route, "entry_number": number, "status": "REJECTED_OR_REVIEW_REQUIRED",
            "exception_type": type(exc).__name__, "reason": str(exc)[:1200],
            "raw_file": str((entry or {}).get("raw_file", ""))}


def g3_collect(scope, root, *, mode, crosswalk_path="", asin_registry_path="",
               app_identity_imports="", app_estimate_imports="", keepa_imports=""):
    """Read local files only, preserve failed imports, and keep model use disabled."""
    if mode not in {"PREPARE", "IMPORT_LOCAL"}:
        raise ValueError("RUN_MODE must be PREPARE or IMPORT_LOCAL. API acquisition is not implemented here.")
    issues, inputs, identity_reviews = [], [], []
    crosswalk = g3_rows_file(crosswalk_path, root)
    asin_registry = g3_rows_file(asin_registry_path, root)
    app_by_key = {a["app_key"]: a for a in apph_registry(scope)}
    if mode == "IMPORT_LOCAL":
        entries, base = g3_import_entries(app_identity_imports, root)
        for index, entry in enumerate(entries):
            try:
                payload, receipt, _, evidence = g3_verified_source(entry, base, "APPFIGURES")
                key = entry.get("app_key")
                if key not in app_by_key:
                    raise ValueError("Identity metadata references an unregistered app_key.")
                if receipt.get("app_key") != key:
                    raise ValueError("Identity receipt/app_key mismatch.")
                resolved = apph_resolve_product(app_by_key[key], payload, receipt["retrieved_at_utc"])
                if any(r.get("app_key") == key for r in crosswalk):
                    raise ValueError("Crosswalk already contains this app; resolve competing identity evidence explicitly.")
                crosswalk.append(resolved)
                identity_reviews.append(resolved)
                inputs.append({**evidence, "route": "APP_IDENTITY", "status": "IMPORTED_METADATA_ONLY"})
            except (ValueError, KeyError, TypeError, OSError) as exc:
                issues.append(g3_safe_issue("APP_IDENTITY", index, exc, entry))
    app_plan = apph_prepare(scope, crosswalk, start_month="2021-10", end_month="2026-09")
    accessory_plan = acc_prepare(scope, asin_registry, start="2021-10-01", end_exclusive="2026-10-01")
    requests = {r["request_id"]: r for r in app_plan["request_descriptors"]}
    app_rows, accessory_rows, accessory_coverage, accessory_identities = [], [], [], []
    if mode == "IMPORT_LOCAL":
        entries, base = g3_import_entries(app_estimate_imports, root)
        for index, entry in enumerate(entries):
            try:
                payload, receipt, _, evidence = g3_verified_source(entry, base, "APPFIGURES")
                request = g3_json(g3_path(entry["request_file"], base)) if entry.get("request_file") else receipt.get("request")
                if not isinstance(request, dict) or request.get("request_id") not in requests:
                    raise ValueError("Request does not match a descriptor generated from the verified current App crosswalk.")
                registered = requests[request["request_id"]]
                keys = ("provider", "app_key", "store_app_id", "provider_app_id", "store", "country", "device_scope", "metric", "endpoint", "params")
                if any(request.get(k) != registered.get(k) for k in keys):
                    raise ValueError("Supplied request differs from registered identity, geography, endpoint or date parameters.")
                if receipt.get("request_id") != request["request_id"]:
                    raise ValueError("Receipt does not identify the imported request.")
                if any(i["source_sha256"] == evidence["source_sha256"] and i.get("request_id") == request["request_id"] for i in inputs):
                    issues.append({"route": "APP_ESTIMATES", "entry_number": index, "status": "DUPLICATE_INPUT_NOT_ADDED", "reason": "Same raw content and request already imported."})
                    continue
                parsed = apph_import_appfigures(payload, registered, receipt["retrieved_at_utc"],
                    source_sha256=evidence["source_sha256"], permission_status=receipt.get("permission_status", "UNCONFIRMED"),
                    source_revision=receipt.get("source_revision", "CURRENT_VENDOR_MODEL_UNSPECIFIED"))
                app_rows.extend(parsed)
                inputs.append({**evidence, "route": "APP_ESTIMATES", "request_id": request["request_id"], "status": "IMPORTED_CURRENT_VINTAGE_REQUIRES_REVIEW"})
            except (ValueError, KeyError, TypeError, OSError) as exc:
                issues.append(g3_safe_issue("APP_ESTIMATES", index, exc, entry))
        entries, base = g3_import_entries(keepa_imports, root)
        for index, entry in enumerate(entries):
            try:
                _, receipt, raw_path, evidence = g3_verified_source(entry, base, "KEEPA")
                if any(i["source_sha256"] == evidence["source_sha256"] and i.get("route") == "KEEPA" for i in inputs):
                    issues.append({"route": "KEEPA", "entry_number": index, "status": "DUPLICATE_INPUT_NOT_ADDED", "reason": "Same raw source already imported."})
                    continue
                parsed = acc_import_keepa_file(raw_path, receipt)
                registered_asins = {r["asin"] for r in accessory_plan["registry"]}
                for row in parsed["observations"]:
                    if row["asin"] not in registered_asins:
                        row["mapping_status"] = "ASIN_NOT_IN_REVIEWED_REGISTRY"
                accessory_rows.extend(parsed["observations"])
                accessory_coverage.extend(parsed["coverage"])
                accessory_identities.extend(parsed["identity_review"])
                issues.extend({"route": "KEEPA_PROVIDER_FIELDS", "entry_number": index, **problem} for problem in parsed["issues"])
                unregistered = sorted({r["asin"] for r in parsed["identity_review"]} - registered_asins)
                if unregistered:
                    issues.append({"route": "KEEPA_IDENTITY", "entry_number": index, "status": "UNREGISTERED_ASINS_RETAINED_FOR_REVIEW", "asins": unregistered})
                inputs.append({**evidence, "route": "KEEPA", "status": "IMPORTED_HISTORY_REQUIRES_IDENTITY_AND_VINTAGE_REVIEW"})
            except (ValueError, KeyError, TypeError, OSError) as exc:
                issues.append(g3_safe_issue("KEEPA", index, exc, entry))
    try:
        app_monthly = apph_monthly_coverage(scope, app_rows, start_month="2021-10", end_month="2026-09")
    except ValueError as exc:
        # Preserve every imported row. Do not silently pick a competing vintage.
        app_monthly = apph_monthly_coverage(scope, [], start_month="2021-10", end_month="2026-09")
        affected = {(r["app_key"], r["metric"], r["period_start"][:7]) for r in app_rows}
        for row in app_monthly:
            if (row["app_key"], row["metric"], row["month"]) in affected:
                row["coverage_status"] = "AGGREGATION_REVIEW_REQUIRED"
        issues.append(g3_safe_issue("APP_MONTHLY_AGGREGATION", None, exc))
    for row in [*app_rows, *app_monthly, *accessory_rows]:
        if row.get("eligible_for_model") is not False:
            raise AssertionError("Preparation import must not enable model use.")
    scope_monthly = []
    for product in accessory_plan["all_master_products"]:
        for month, _, _ in apph_months("2021-10", "2026-09"):
            for metric in G3_ACC_METRICS:
                scope_monthly.append({"canonical_product_id": product["canonical_product_id"],
                    "month": month, "metric_family": metric, "country": "US", "value": None,
                    "coverage_status": "HISTORY_AND_COMPATIBILITY_NOT_CERTIFIED",
                    "eligible_for_model": False})
    return {"mode": mode, "app_plan": app_plan, "accessory_plan": accessory_plan,
            "app_crosswalk": crosswalk, "app_identity_reviews": identity_reviews,
            "app_rows": app_rows, "app_monthly_coverage": app_monthly,
            "accessory_rows": accessory_rows, "accessory_observation_coverage": accessory_coverage,
            "accessory_identity_reviews": accessory_identities, "accessory_monthly_gaps": scope_monthly,
            "issues": issues, "input_provenance": inputs, "network_requests": 0, "paid_requests": 0}


def g3_json_file(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")


def g3_csv_file(path, rows, columns):
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(dict.fromkeys([*columns, *(k for row in rows for k in row)]))
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, ensure_ascii=False, allow_nan=False) if isinstance(v, (list, dict)) else v for k, v in row.items()})


def g3_export(root, scope, result, module_hashes):
    """Create a new, explicit preparation run; never alter existing source runs."""
    import uuid
    started = datetime.now(timezone.utc)
    run_id = started.strftime("%Y%m%dT%H%M%S%fZ") + "_03g_" + uuid.uuid4().hex[:8]
    output = root / "data" / "processed" / "app_accessory_history_prep" / run_id
    output.mkdir(parents=True, exist_ok=False)
    g3_json_file(output / "source_scope.json", scope)
    g3_json_file(output / "plans" / "app_plan.json", result["app_plan"])
    g3_json_file(output / "plans" / "accessory_plan.json", result["accessory_plan"])
    g3_json_file(output / "plans" / "app_request_descriptors.json", result["app_plan"]["request_descriptors"])
    g3_json_file(output / "plans" / "app_metadata_lookup_descriptors.json", result["app_plan"]["lookup_descriptors"])
    g3_json_file(output / "plans" / "accessory_discovery_descriptors.json", result["accessory_plan"]["discovery_queries"])
    g3_json_file(output / "review" / "import_issues.json", result["issues"])
    g3_json_file(output / "review" / "input_provenance.json", result["input_provenance"])
    g3_json_file(output / "review" / "accessory_registry_exclusions.json", result["accessory_plan"]["registry_exclusions"])
    g3_json_file(output / "review" / "app_provider_crosswalk.json", result["app_crosswalk"])
    g3_json_file(output / "review" / "accessory_identity_reviews.json", result["accessory_identity_reviews"])
    g3_csv_file(output / "normalized" / "app_estimates.csv", result["app_rows"], G3_APP_COLUMNS)
    g3_csv_file(output / "normalized" / "accessory_observations.csv", result["accessory_rows"], G3_ACC_COLUMNS)
    g3_csv_file(output / "coverage" / "app_registry.csv", result["app_plan"]["registry"], ["app_key", "store_app_id", "store", "country"])
    g3_csv_file(output / "coverage" / "app_coverage_requests.csv", result["app_plan"]["coverage_requests"], ["app_key", "metric", "requested_start", "requested_end", "status"])
    g3_csv_file(output / "coverage" / "app_monthly_coverage.csv", result["app_monthly_coverage"], ["app_key", "metric", "month", "value", "coverage_status", "eligible_for_model"])
    complete_statuses = {"ALL_DAYS_RETURNED_ESTIMATES", "PROVIDER_MONTHLY_ESTIMATE"}
    gaps = [r for r in result["app_monthly_coverage"] if r["coverage_status"] not in complete_statuses]
    g3_csv_file(output / "coverage" / "app_monthly_gaps.csv", gaps, ["app_key", "metric", "month", "coverage_status"])
    g3_csv_file(output / "coverage" / "accessory_master_product_coverage.csv", result["accessory_plan"]["all_master_products"], ["canonical_product_id", "canonical_company_id", "product_name", "coverage_status"])
    g3_csv_file(output / "coverage" / "accessory_observation_coverage.csv", result["accessory_observation_coverage"], ["asin", "provider_field", "metric", "status", "change_points", "first_provider_observation", "last_provider_observation", "complete_60_months"])
    g3_csv_file(output / "coverage" / "accessory_monthly_gaps.csv", result["accessory_monthly_gaps"], ["canonical_product_id", "month", "metric_family", "value", "coverage_status", "eligible_for_model"])
    crosswalk_columns = ["provider", "app_key", "store", "country", "store_app_id", "provider_app_id", "mapping_status", "verified_at_utc", "metadata_canonical_json_sha256", "device_scope", "device_scope_evidence_reference"]
    g3_csv_file(output / "templates" / "app_provider_crosswalk.csv", [], crosswalk_columns)
    g3_csv_file(output / "templates" / "accessory_asin_registry.csv", [], ACC_REGISTRY_COLUMNS)
    g3_json_file(output / "templates" / "app_identity_imports.json", {"schema_version": G3_VERSION, "imports": [], "entry_template_not_an_import": {"app_key": None, "raw_file": None, "receipt_file": None}})
    g3_json_file(output / "templates" / "app_estimate_imports.json", {"schema_version": G3_VERSION, "imports": [], "entry_template_not_an_import": {"raw_file": None, "receipt_file": None, "request_file": None}})
    g3_json_file(output / "templates" / "keepa_imports.json", {"schema_version": G3_VERSION, "imports": [], "entry_template_not_an_import": {"raw_file": None, "receipt_file": None}})
    g3_json_file(output / "templates" / "app_identity_receipt.json", {"template_status": "TEMPLATE_NOT_REAL_EVIDENCE", "provider": "APPFIGURES", "receipt_id": None, "app_key": None, "retrieved_at_utc": None, "source_file_sha256": None})
    g3_json_file(output / "templates" / "app_estimate_receipt.json", {"template_status": "TEMPLATE_NOT_REAL_EVIDENCE", "provider": "APPFIGURES", "receipt_id": None, "request_id": None, "request": {}, "retrieved_at_utc": None, "source_file_sha256": None, "permission_status": "UNCONFIRMED", "source_revision": "CURRENT_VENDOR_MODEL_UNSPECIFIED"})
    g3_json_file(output / "templates" / "keepa_receipt.json", {"template_status": "TEMPLATE_NOT_REAL_EVIDENCE", "provider": "KEEPA", "marketplace": "amazon.com", "receipt_id": None, "retrieved_at": None, "source_file_sha256": None, "license_status": "UNVERIFIED", "request_parameters_without_credentials": {}, "charged_tokens": None})
    README = f"""# App and Accessory History Preparation

Run: `{run_id}`. Mode: `{result['mode']}`. Target: October 2021 through September 2026; United States.

This is an offline preparation/import run. It sent zero network requests, zero paid requests and fitted zero models. API execution is not implemented in notebook 03g. Existing source data and the frozen V1 release are unchanged.

## What this run contains

- {result['app_plan']['summary']['registered_apps']} registered apps, including unresolved and other-platform entries.
- {len(result['accessory_plan']['all_master_products'])} registered products, including competitors and complementary Omnipod 5.
- {len(result['app_rows'])} normalized App rows; missing days remain null and are counted separately.
- {len(result['accessory_rows'])} accessory change-event rows; these are not exact sales or CGM users.
- {len(result['issues'])} import/identity/measurement exceptions retained for review.
- Every normalized observation remains ineligible for model use pending measurement, historical availability and license review.

## Read in this order

1. `manifest.json` and `source_scope.json`: provenance, complete scope and execution status.
2. `coverage/`: requested histories, actual imported coverage and unresolved gaps.
3. `plans/`: unsent lookup/request/discovery descriptors and conditional provider-credit budgets.
4. `review/`: import exceptions, identity findings and input hashes.
5. `normalized/`: empty schemas in PREPARE, or verified supplied-response observations in IMPORT_LOCAL.
6. `templates/`: blank crosswalks and receipt/import-list templates for actual source evidence.

## Using supplied historical data

Work on copies of the templates. `imports` is a list of real entries; the `entry_template_not_an_import` object is instructional only. Paths inside an import list are relative to that list's folder. Never insert API keys or passwords. Obtain actual provider metadata before assigning a provider product ID, preserve request parameters and retrieval timestamps, and compute SHA-256 from the untouched raw response bytes. A hash identifies bytes; it does not authenticate a provider or certify historical availability.

App identity metadata can be imported with `APP_IDENTITY_IMPORTS`. This produces a provider crosswalk. Copy that exported crosswalk to `APP_PROVIDER_CROSSWALK` for a subsequent run when needed. App estimate receipts must include the exact request descriptor (or an entry's request_file) and request_id generated from the verified crosswalk. Device scope defaults to unconfirmed; do not claim iPhone-only or iPhone-plus-iPad coverage without source evidence. Downloads remain provider estimates; this endpoint does not establish active-user history.

Keepa receipts use `retrieved_at`; Appfigures receipts use `retrieved_at_utc`. Each raw file must match `source_file_sha256`. Unregistered ASINs may be preserved for review, but they are not allocated to a CGM product. An ASIN registry entry needs evidence for identity; compatibility, pack units and parent relationships need separate dated review.

## Interpretation

The 60-month window is a research target. A source may cover fewer months or suppress values. New downloads do not equal active patients. Ratings do not equal written reviews. Purchase badges are bracketed rolling-period proxies, and ranks are category-relative. Current-vintage history is retrospective until a dated historical vintage is verified. Accessory monthly gaps remain uncertified even after event import: translating change events into a valid monthly panel is a separate measurement decision.

Provider prices, account access and public redistribution rights are unverified. The plan expresses documented credits/tokens where possible and leaves cash prices null. Preparation does not authorize a subscription or paid call. Review provider coverage and the complete acquisition cost before requesting a paid collection workflow.

## Sources

- Appfigures estimates: https://docs.appfigures.com/reference/estimates/
- Appfigures products: https://docs.appfigures.com/reference/products/
- Keepa product request: https://keepa.com/api-docs/product.html
- Keepa history definitions: https://keepa.com/api-docs/product-object.html
- Keepa full-frame discovery limits: https://keepa.com/api-docs/product-finder.html

`artifact_hashes.csv` hashes the generated artifacts before the manifest and hash index. Those two index files are excluded to avoid a self-referential hash cycle.
"""
    (output / "README.md").write_text(README, encoding="utf-8")
    artifacts = [{"relative_path": p.relative_to(output).as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size}
                 for p in sorted(output.rglob("*")) if p.is_file()]
    g3_csv_file(output / "artifact_hashes.csv", artifacts, ["relative_path", "sha256", "bytes"])
    manifest = {"module": "03G", "version": G3_VERSION, "run_id": run_id, "created_at_utc": started.isoformat(),
        "mode": result["mode"], "status": "PREPARED_NO_PROVIDER_DATA_ACQUIRED" if result["mode"] == "PREPARE" else "LOCAL_IMPORT_REQUIRES_MEASUREMENT_REVIEW",
        "project_root": str(root), "scope": scope_manifest(), "embedded_module_sha256": module_hashes,
        "historical_target_start": "2021-10-01", "historical_target_end_exclusive": "2026-10-01", "target_months": 60,
        "network_requests": 0, "paid_requests": 0, "models_fitted": 0, "approved_new_spend_usd": 0,
        "api_execution_implemented": False, "all_normalized_rows_model_eligible": False,
        "registered_apps": len(result["app_plan"]["registry"]), "registered_products": len(result["accessory_plan"]["all_master_products"]),
        "normalized_app_rows": len(result["app_rows"]), "normalized_app_nonmissing_estimates": sum(r["value_status"] == "ESTIMATED" for r in result["app_rows"]),
        "normalized_accessory_change_events": len(result["accessory_rows"]), "import_issue_count": len(result["issues"]),
        "source_inputs": result["input_provenance"], "artifacts": artifacts,
        "hash_index_exclusions": ["manifest.json", "artifact_hashes.csv"]}
    g3_json_file(output / "manifest.json", manifest)
    return output, manifest
