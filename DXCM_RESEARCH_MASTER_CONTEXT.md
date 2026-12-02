# DXCM Research Master Context

**Project:** RAD Practice — Dexcom Equity Research, V2  
**Document version:** MC-2026-12-02-V2-REPOSITORY-CLEANUP  
**Effective date:** December 2, 2026, America/New_York  
**Status:** The complete English V2 package now has a professional notebook and test layout: two main notebook entry points, fourteen supporting workflows, nine archived notebooks, and three active offline test modules. Section 37 is the latest governing checkpoint. The forecast target, methods, and saved predictions remain unchanged.  
**Latest verified checkpoint:** The result walkthrough executed only seven read/display cells. All 33 existing active software checks passed. Four moved source-workflow setup cells received root-discovery repairs and were compiled. The maintained 05D path/bytes, model input/output tables, and frozen reproduction evidence remain unchanged. No model fitting or source calls were performed in this cleanup. Section 36 retains the completed Q3 confirmation and bounded RF findings.  
**Working project:** `C:\Users\franklinpeng\Desktop\DXCM_Equity_Research`

## Current checkpoint — December 2, 2026

Read this summary and the latest applicable dated section first. Earlier execution instructions and results remain a historical audit trail; do not use them to override the current status or a newer explicit user instruction.

| Item | Governing current state |
| --- | --- |
| Research aim | Explain whether jointly selected small features from available alternative data improve DXCM U.S. quarterly revenue forecasts and inform the broader equity-research case. |
| Immediate execution | Open README.html, then notebooks/01_research_walkthrough.ipynb for the clean Jupyter presentation. The existing 05D remains the model reference. Saved results are included; no collector or full model rerun is required. |
| Source coverage | Financial, Search, YouTube comments, Apple written reviews and Amazon accessory history are available under the recorded restrictions. Appkittie is descriptive-only; missing long app history is not fabricated. |
| Comparison | All 16 financial-plus-source subsets across the four existing engines; only RF performs small-feature selection in this release. |
| Primary sample | Current publication uses lead one's eight matched outer quarters, 2024Q2–2026Q1. Earlier lead-two/three results remain historical audits. Badge remains a separate short-window experiment. |
| Main criterion | MAE of the predictive median, separately by lead, with identical observations for baseline comparisons. No 5% simplicity rule, preset source shares or unapproved composite score. |
| Existing diagnostics | RMSE, MAPE, signed bias, interval hit rates/widths, paired gains, retention and source-removal evidence already exist. |
| Supplementary reporting | WIS/interval scores were calculated after fitting from saved medians and 80%/95% intervals. They did not change selection or appoint a winner. Seasonal benchmarks and regularized challengers remain proposals. |
| Historical tests | Comparable Q2/Q3 one-quarter confirmation is complete and stored separately: Q1 features for Q2, Q2 features for Q3, frozen pre-Q2 feature plans. Selected RF failed to retain its advantage in Q3. These are previously seen cases, not blind tests. Original Q3 lead-two evidence remains historical. Source PIT is not established. |
| Forward targets | 2026Q4 only for the current release, using 2026Q3 features and a dated origin. Old Q1/Q2 2027 forecasts are archived; they are not relabelled or pooled as Q4 predictions. |
| Completion priority | The English work sample and narrow model closure are delivered. Carry the Q3 failure and bounded RF reproducibility findings forward. A refreshed Q4-linked company valuation and prospective validation remain future work. Included V1 valuation files retain their original vintage. No public posting has occurred. |

## 1. Read this first

This is the current source of truth for research scope, acquisition objectives, identities, notebook responsibilities, and cross-module interpretation. Read it before changing a notebook, collecting data, interpreting a new export, or proposing another model.

The current user-authorized priorities are:

1. **Complete the available-data joint-feature model and interpret its actual results.** Missing vendor history does not block this midpoint. Continue source collection only when it addresses a concrete need under existing access and spending limits.
2. **Preserve the full registered source and competitive scope.** Retain all eligible retrieved records within the source frame, with actual exclusions and unresolved identities visible. A display limit must not become a hidden modeling limit.
3. **Use consistent identities, geography, metric meanings and information dates.** Apple reviews are not downloads; video-comment activity is not patient retention; accessory proxies are not DXCM device sales.
4. **Show every declared model/source comparison and retained feature combination.** Keep MAE aligned with the current predictive-median target. Do not introduce a 5% preference, fixed source percentages, new alpha search or overall composite rule without a disclosed, user-aligned protocol decision.
5. **Use dated handoffs and actual execution evidence.** Distinguish a prepared notebook, a user-reported running job, a received completed result and a verified improvement. Reuse saved predictions for reporting additions where possible.
6. **Keep authored Markdown, notebook explanations, code comments and reports in English.** Discuss findings with the user in clear Chinese. Research relevant primary literature and existing products, record the implications, and keep proposed changes separate from adopted ones.

Current user instructions take precedence over this file. This file supersedes conflicting current-scope, collection-cap, project-location, and current-status statements in older project documents. Detailed methods that remain compatible continue to apply.

## 2. Investment objective and final deliverable

> Do these data support DXCM's ability to add users, retain them, and generate enough cash after acquisition, service, and reinvestment costs to support its share price?

DXCM remains the primary equity-research subject. The project combines business and financial analysis, competitive research, operating evidence, forecasting, cash-flow valuation, and an investment thesis. Its career purpose is an intelligible, reproducible equity-research work sample.

The finished work should explain the operating path, what the reference price requires, the evidence that supports or weakens that path, the costs of sustaining growth, and the conditions that change the investment assessment. It should distinguish current-quarter estimates from next-quarter forecasts and conditional valuation scenarios from empirically calibrated predictions.

Google search, app activity, reviews, YouTube, and accessories provide different observations of an operating environment. They do not become independent votes in an arbitrary weighted score. The model must consider migration, recurring use, product usefulness, access and compatibility, unresolved problems, successful resolution, competition, acquisition spending, service costs, and reinvestment together.

Technical checks, individual anecdotes, and one-variable comparisons support the analysis. They do not by themselves complete the investment research. Conversely, the financial case remains usable when a particular digital source is unavailable.

## 3. What caused the present inconsistency

The following findings describe the pre-expansion notebooks, registries, and uploaded outputs inspected for the original contract revision. They explain why the scope correction was needed. Section 13 records subsequent implementation and actual acquisition progress.

| Finding | Evidence | Required correction |
| --- | --- | --- |
| 08 requested only Dexcom apps | Configuration contains `APPLE_TARGET_COMPANIES = ["DXCM"]` and `MAX_REVIEW_PAGES = 3` | Treat this as a dated Dexcom-specific pilot. Generate the next collection plan from the complete master universe. |
| Some omitted companies were invisible in the collection receipt | The workflow filters companies before the collector builds `skipped_apps` | Build the intended-universe ledger before filtering, and account for every registered entity/app. |
| A second project page cap exists | Embedded Apple collector uses `PROJECT_PAGE_LIMIT = 10` | Replacing three pages with ten does not implement exhaustive history. Revise the pagination/completion logic. |
| 03f differs from the reviewed product registry | The reviewed registry includes Eversense E3 and G6 Pro; the uploaded 03f catalog has twelve products and omits both | Reconcile the upstream 03C snapshot and propagate the registry before constructing the next product-quarter plan. |
| 03f reads a pinned upstream database | It reads `data/market_intel/cgm_competitive_intelligence_v5.sqlite` using the selected 03C manifest, not today's CSV alone | Save registry/snapshot lineage and report differences. Do not silently change an old run to a new universe. |
| Search and App identity strings differ | Examples include `DEXCOM` versus `DXCM`, `DEXCOM_STELO` versus `STELO`, and `DEXCOM_G7_15D` versus `DEXCOM_G7_15_DAY` | Use an explicit versioned crosswalk, preserving original source IDs. |
| Some 08 evidence counts are frozen starting inventory | Later 03f or App runs do not automatically replace all embedded evidence figures | Identify every actual downstream import. Label historical starting inventories by their original date/run. |

The exact content of the user's pinned 03C/V5 database was not available during this review. A stale or narrower upstream snapshot is a plausible explanation for the 03f difference, not a proven account of the user's database contents. Synthetic validation databases must never be cited as the user's real acquisition state.

02 supplies the historical business and financial baseline; its handoff directs competitive-demand work to 03. The user's recollection of a broader competitor universe is correct.

## 4. Master company and product scope

### 4.1 Preserve the existing canonical entity namespace

Use the existing search-registry entity IDs as stable research identities. Store tickers, app-provider company labels, brand names, developers, distributors, and time-valid reporting entities as separate mapped attributes.

| Canonical company identity | Financial/App alias where already present | Economic role | Products/families retained in the master scope |
| --- | --- | --- | --- |
| `DEXCOM` | `DXCM` | Research subject | G6, G6 Pro, G7, G7 15 Day, Stelo |
| `ABBOTT` | `ABT` | Direct CGM competitor; separate OTC comparison | FreeStyle Libre family; Libre 2, 2 Plus, 3, 3 Plus; Lingo as the OTC comparison |
| `SENSEONICS` | `SENS` | Direct implantable-CGM competitor | Eversense family, Eversense E3, Eversense 365 |
| `MEDTRONIC` | Resolve the time-valid reporting entity when using financial data | Direct CGM competition under the historical research namespace | Guardian 4, Simplera CGM, Simplera Sync |
| `INSULET` | Map financial identifiers explicitly when used | Complementary automated-insulin-delivery ecosystem | Omnipod family, Omnipod 5 |

Stelo stays in the Dexcom own-product/OTC cohort. Libre remains a direct competitive cohort. Eversense E3 remains a distinct historical product; the existence of Eversense 365 does not erase it. Omnipod is not relabeled as a direct CGM revenue competitor merely to force matching rows across sources.

The original reviewed entity registry contained 23 entities: five companies, three brand families, and fifteen products. Fourteen products were CGM-related; Omnipod 5 is an AID system. Lingo appeared in the later App registry and an official Abbott app listing, but not in that entity-registry snapshot. This master includes Lingo in the OTC research scope as `ABBOTT_LINGO`. The full-scope runtime overlay now registers Lingo alongside the other fifteen products; the latest 03f receipt confirms all sixteen are requested. Registration does not establish acquired Lingo evidence, and the original pinned upstream snapshot is not retroactively rewritten. See Section 13. [W6]

Historical LibreLink mappings include 10-day/14-day families that are not represented by exact-model rows in the reviewed search registry. Preserve those legacy observations and resolve their product mappings explicitly. Do not silently assign them to Libre 2.

Company ownership, distribution arrangements, reporting boundaries, launch dates, and withdrawal dates must be dated and sourced when they affect an analysis. A historical namespace such as `MEDTRONIC` is not an assertion of present corporate ownership. A legacy product or delisted app remains in the historical registry with its status.

### 4.2 Required identity crosswalk

| Existing search identity | Existing App label | Canonical treatment |
| --- | --- | --- |
| `DEXCOM` | `DXCM` | Map to `DEXCOM`; preserve ticker/provider alias |
| `ABBOTT` | `ABT` | Map to `ABBOTT`; preserve ticker/provider alias |
| `SENSEONICS` | `SENS` | Map to `SENSEONICS`; preserve ticker/provider alias |
| `DEXCOM_G6` | `DEXCOM_G6` | Exact product identity where the text supports it |
| `DEXCOM_G7` | `DEXCOM_G7` | Exact product identity where supported |
| `DEXCOM_G7_15D` | `DEXCOM_G7_15_DAY` | Map alias to the existing canonical product |
| `DEXCOM_STELO` | `STELO` | Map to `DEXCOM_STELO` |
| `ABBOTT_LIBRE_2`, `ABBOTT_LIBRE_2_PLUS` | `LIBRE_2`, `LIBRE_2_PLUS` | Preserve distinct model identities |
| `ABBOTT_LIBRE_3`, `ABBOTT_LIBRE_3_PLUS` | `LIBRE_3`, `LIBRE_3_PLUS` | Preserve distinct model identities |
| `SENSEONICS_EVERSENSE365` | `EVERSENSE_365` | Map to `SENSEONICS_EVERSENSE365` |
| `SENSEONICS_EVERSENSE_E3` | No verified exact mapping | Retain E3; resolve App support separately |
| No current exact E3 mapping | `EVERSENSE_LEGACY` | Do not automatically equate this label with E3 |
| `ABBOTT_LINGO` | `LINGO` | Registered OTC comparison; latest verified 03f has 19 exhausted query groups and 107 candidate memberships; this does not validate exact text attribution |

Keep product identity and app identity in separate tables with dated many-to-many relationships. G7 and G7 15 Day share the same phone app; the app series is counted once. [W7] Shared/unified Libre apps likewise do not create an independent download series for every supported sensor. Professional, patient, OTC, caregiver, and retrospective-reporting roles remain separate.

### 4.3 App registry starting inventory

These are existing registry identifiers, not a claim that all feeds have been fetched or verified live in this revision.

| App / context | Existing Apple ID or package | Current evidence / next action |
| --- | --- | --- |
| Dexcom G6, US iOS | `1209262925` | November 27 pilot succeeded; expand accessible review pages |
| Dexcom G7, US iOS | `1569432518` | Pilot succeeded; shared G7/G7 15 Day app |
| Stelo, US iOS | `6475610406` | Pilot succeeded; Dexcom OTC cohort |
| Libre by Abbott, US iOS | `6670330506` | In registry; omitted by Dexcom-only pilot; verify/fetch |
| FreeStyle Libre 3 US | `1524572429` | Retain legacy app and migration relationship; verify/fetch |
| FreeStyle LibreLink US | `1325992472` | Retain legacy 10-/14-day scope; verify/fetch |
| Lingo by Abbott, US iOS | `1670445335` | Official listing checked for identity; register consistently and collect |
| Libre 2 legacy US app | Unresolved | Resolve historical US identifier; do not substitute another territory |
| Eversense 365, US iOS | `6502610344` | In registry; omitted by Dexcom-only pilot; verify/fetch |
| Eversense legacy candidate | `1019665667` | Earlier direct fetch was unavailable; preserve candidate and verify history/E3 relationship |
| Medtronic-related patient apps | Not yet registered here | Resolve official US app/product mappings; retain visible coverage gap |
| Omnipod-related apps | Not yet registered here | Resolve ecosystem app roles where relevant; separate from CGM adoption |
| Dexcom Follow | `6746294350` | Caregiver context; separate collection/analysis role |
| Dexcom Clarity | `1019225730` | Retrospective-reporting context; separate role |
| Stelo, Google Play | `com.dexcom.stelo` | Different platform; Apple collector exclusion must remain visible |
| Other registered products' Android apps | Not yet reconciled | Resolve official packages and source coverage; do not assume iOS represents Android |

Patient-app collection includes every resolved current and legacy app for the subject and registered direct/OTC competitors. Companion and complementary-ecosystem apps have separately named context frames. Unknown mappings remain explicit tasks, not silently removed companies.

## 5. Acquisition contract: all retrievable records

### 5.1 Collection target

**Collect every record exposed by the selected source under the registered app, platform, storefront, language, date, and access scope. Follow pagination until an observed source endpoint or documented source boundary is reached.**

`ALL_RETRIEVABLE` is the required collection objective, not an existing setting that can be pasted into the old notebook. The old collector must be revised to implement it.

The following rules supersede the pilot:

- No research-completion cap of 150 reviews, three pages, or equal review counts per company.
- Preserve every accessible eligible review, including mixed, positive, negative, and non-English records. Record language and processing status rather than dropping difficult text to improve apparent coverage.
- Capture available history through the actual collection date. Retain records outside the fixed historical analysis window with an explicit archive/forward-monitoring role.
- Reuse successful cached responses under the source's applicable refresh conditions. Retain prior observation times and review versions. Resume the unfinished queue after a temporary stop.
- Define rate, time, request and cost limits as execution controls. Hitting one pauses collection; it does not establish source exhaustion.
- Keep raw text faithfully in the appropriate exact-text cache/export. Spreadsheet formula escaping in display CSVs must not silently change the NLP input.
- Deduplicate by provider/native app/review identity and storefront/platform context; retain edited versions as versions. Preserve provenance when the same review appears through overlapping feeds or providers. Counts of written reviews, star-only ratings, devices and users are different measures.
- A failed request, unavailable app, unresolved identity, deleted review, disabled comments, or missing history is not zero demand.

### 5.2 Completion and coverage must be separate

Every run must separately describe request-batch completion, source coverage, historical completeness, and master-universe coverage. Avoid an unqualified `COMPLETE` headline.

| Stop / state | Required interpretation |
| --- | --- |
| `SOURCE_EXHAUSTED` | The registered feed/query returned a valid terminal condition; this alone does not prove complete lifetime history |
| `SOURCE_HISTORY_BOUNDARY` | Upstream depth/archive boundary reached; record the observed or documented limit and missing period |
| `TEMPORARY_QUOTA_STOP` | Incomplete; preserve the queue and resume when permitted |
| `TEMPORARY_RUN_STOP` | Incomplete; execution/time safety limit reached |
| `NO_PROGRESS_REPEATED_PAGE` | Stop repeated retrieval, preserve evidence and investigate; do not label history complete |
| `SOURCE_UNAVAILABLE` | Retain registry row and source response; investigate an appropriate historical/alternate source |
| `ACCESS_REQUIRED` | Source needs access not currently available; retain gap and continue other eligible sources |
| `IDENTITY_UNRESOLVED` | Keep entity in master scope and resolve app/product mapping |
| `PARSE_OR_NETWORK_ERROR` | Technical failure; retain resumable state and error details |

For each app/source, report requested period, accessible period, earliest/latest source date, date semantics, first/current observation times, attempted/successful pages, returned/unique/versioned records, stop reason, and unresolved gaps. Mark historical completeness as unknown, censored, or verified for a specific period according to actual evidence.

**Do not calculate written-review coverage by dividing collected reviews by the App Store's metadata rating count.** The denominators differ. When the true accessible review total is unknown, report it as unknown.

### 5.3 What the available routes actually establish

Primary documentation checked for this revision supports the following distinctions:

| Route | Supported capability | Consequence for this project |
| --- | --- | --- |
| Public Apple review feed used by 08 | Publicly reachable review pages; no verified complete-history promise in the materials reviewed | Request accessible pages and record the actual boundary. Neither the current ten-page project limit nor a commonly repeated 500-review figure proves lifetime completeness. |
| Apple App Store Connect reviews | Owner/organization-authorized reviews with pagination; up to 200 resources per response | The page size is not a total-history ceiling. The organization-authorized API is not automatically available for competitors. [W1][W2] |
| DataForSEO Apple App Reviews | Location/language-specific reviews; documented maximum depth of 500 | Changing to this endpoint does not itself solve a truncated history. Retain provider/date/filter provenance. [W3] |
| AppFollow | Its documentation describes retrospective review collection | Candidate for a historical-coverage check; require target-app sample/export dates, counts, gaps and access terms before assuming full history. [W4] |
| AppTweak | Reviews gathered for tracked apps; documented accumulation after tracking | Do not assume it backfills all pre-tracking history. Android review geography can follow device language rather than user country. [W5] |

If the public route is insufficient, prepare a concrete coverage comparison for the exact registered apps: accessible date span, review counts, missing apps, exports/API access, update history, definitions and price. Do not purchase a subscription merely because it advertises “all reviews.” The earlier $30 authorization applied to the Google-search collection round; it is not a standing authorization for unrelated subscriptions.

### 5.4 Geography and other source families

The US is the primary operating-evidence geography. Keep all available languages within the US storefront. Do not enlarge a US sample by silently mixing other storefronts. International observations may be collected in separately labeled cohorts for international or global questions. Android country/language definitions must follow the provider's actual measurement. Storefront selection does not establish residence.

For YouTube, retain all fetched candidates and native observations within the registered query/product/publication frame. The expanded measurement corpus includes all eligible retrieved records within that frame. The user's earlier Top 50 per product-quarter remains a separately identified presentation or sensitivity view; it must not silently determine the primary text corpus or training sample. Any deliberate modeling subset must retain its selection rule, excluded-record accounting, and comparison with the broader eligible corpus. The next expansion plan must explicitly address the current 100-candidate, four-search-page, 240-comment-video, and 50-top-level-comment/one-page limits. Extend accessible comment pagination within the registered frame, distinguishing top-level comments and replies. Preserve quotas and resume points. Search results cannot establish an exhaustive census of all YouTube videos. Source-specific access and retention conditions still apply.

For search, retain the 60-month measurement objective and v2.2 definitions. App reviews are not downloads; public YouTube counters are not historical quarterly exposure; accessory rankings/badges/reviews are not verified sensor sales. Each source retains its own acquisition method and native unit.

## 6. Time and financial scope

| Dimension | Governing definition |
| --- | --- |
| Fixed historical research window | October 2021–September 2026, 60 months |
| Forward-monitoring observations | October 2026 onward, separated by real collection/availability vintage |
| Main near-term target | DXCM US revenue for the next complete quarter, USD million |
| Current-quarter task | Separately labeled nowcast |
| Global financial model | US and international revenue, margins, expenses, reinvestment and cash flow reconciled explicitly |
| Existing financial reference | November 25, 2026 research snapshot; November 24 frozen reference price of $84.64 |

Keep the economic period, original publication date, update date, first observation date, current retrieval date, source vintage, and forecast availability separate. A November 27 review collection does not become information known in Q2/Q3. The existing November 25 forecast origin also cannot consume it without an explicitly later research origin. A later research origin need not pretend the frozen financial inputs or market quote were refreshed.

2026 Q2 and Q3 have already been inspected. Preserve them as disclosed historical evaluation periods, not a new untouched holdout. Use chronological evaluation and record which information was genuinely available or reconstructed at each origin.

All-source acquisition and same-period comparison are different operations. Keep all acquired observations, then form comparable cohorts/feature windows with clear missing states. Do not discard broader data merely to force identical counts, and do not compare mismatched periods as if they were the same.

## 7. Notebook responsibilities and handoffs

| Module | Responsibility | Required handoff |
| --- | --- | --- |
| 01 | Financial/disclosure data QA and source ledger | Dated financial observations, definitions and issues |
| 02 | Business, historical financial, marketing-expense and cash-flow analysis | Financial baseline, economic questions, comparable reporting scopes |
| 03 / 03C and related acquisition modules | Competitive identities, relationships, search measurements and source acquisition | Versioned master registry, source records, scope/coverage manifests |
| 03f | YouTube acquisition using that registry | Native video/comment observations, product-query membership, publication/observation times and collection status |
| 04 | Whole-corpus processing and measurement | Actual discussed products, behavior targets/stages/directions, resolution states, comparable dated feature panels |
| 05 / 05B | Forecast experiments and incremental-value comparisons | Same-origin model results, chronological evaluation, feature/interaction assessment and uncertainty |
| 06/07 | Investment case, operating scenarios, cash flow, reverse valuation and valuation | Native financial contract/inputs, reconciled results and completed export |
| 08 | Apply digital evidence and documented operating changes through the financial bridge | Source-linked operating assumptions/scenarios, value implications, evidence gaps and actual model status |

08 may contain acquisition entry points for convenience, but it consumes the same identities and returns the same source/coverage contract. It must not establish a separate research universe or bypass 04's product/action attribution. Existing 05 experiments are preserved even when a revised specification is tested.

The original-project 06/07→08 chain is the active V2 implementation. The separately published English V1 repository is a frozen presentation/reproducibility release. Do not require V1-only root markers such as `data/inputs/model_contract.json` or `src/dxcm_case/model_core.py` in the original standalone working project. Do not modify or publish the GitHub release as a side effect of V2 work.

## 8. Mandatory continuity check for each task and run

Before implementation or interpretation, reconcile:

1. **Purpose:** Which DXCM investment question and operating/financial target does the task advance?
2. **Scope:** Which master companies, products, app roles and source frames are intended? Which are requested, unresolved, unavailable or deliberately excluded, and why?
3. **Identity:** Which canonical registry/crosswalk version is used? Are shared apps, legacy apps, actual text objects and company relationships preserved?
4. **Time and geography:** Are target periods, source dates, availability, country/platform and fiscal/calendar periods compatible?
5. **Lineage:** Which actual upstream files/runs are consumed? Do their registry versions, hashes and counts reconcile? Is any embedded starting inventory stale?
6. **Measurement:** Do unit, metric definition, numerator/denominator, deduplication and missing-value treatment agree across modules?
7. **Financial linkage:** Which acquisition, migration, paid-use, monetization, service-cost, margin or reinvestment assumption could change?
8. **Completion claim:** Is this a batch, source retrieval, text assessment, model fit, validation, financial scenario, or investment conclusion?

An unexplained missing competitor or incompatible ID is a scope defect to fix. An unavailable source is a named coverage gap. Continue unaffected collection and financial work while resolving gaps; restrict only the affected comparison, feature or completeness claim.

A narrower task is permitted when its parent universe and purpose are explicit. It must not silently become the universe of the next notebook.

### Required run manifest fields

The implementation must carry these concepts, even if physical table/field names differ:

```text
run_id, parent_run_ids, master_context_version
registry_version, registry_hash, crosswalk_version
intended_entities, requested_entities, resolved_entities
excluded_or_unavailable_entities_with_reasons
source, endpoint, query_scope, collection_objective
platform, storefront_country, language_basis
target_period, actual_source_date_range, source_date_semantics
first_observed_at, retrieved_at, available_at, source_vintage
pages_or_cursors_attempted, pages_succeeded, cache_reuse
records_returned, unique_records, review_versions
batch_status, source_coverage_status, historical_completeness
universe_coverage_status, stop_reason, resume_position
metric_definition_version, text_label_version, transform_version
forecast_origin, target_quarter, models_fitted, costs_recorded
```

The intended-universe ledger is constructed before company/app filtering. The full-scope runtime registry and coverage receipts have now been implemented. Section 13 identifies the actual observed scope and remaining collection gaps; a complete requested-universe receipt is not proof of complete acquisition or verified product identity.

## 9. From broader evidence to the joint model

The immediate priority is broader accessible collection and a consistent coverage inventory. Existing 450-review labels remain pilot annotations for codebook and interpretation work. They are not the final research sample or validated training labels.

The later joint model should preserve these interactions:

| Joint information | Operating question |
| --- | --- |
| Attention/intent × access/compatibility × adoption | Does attention accompany feasible new paid use? |
| App activity × internal migration × paid-use intensity | Is activity company growth, product migration, reinstalls, or a change in use frequency? |
| Friction × resolution × continuation | Does service spending preserve use, or do unresolved problems precede exits? |
| Competitive alternatives × integration/access constraints | Are switches considered, ordered, completed, or delayed? |
| Acquisition × marketing/service/reinvestment cost | Does revenue growth generate sufficient incremental cash? |
| Accessory activity × wear persistence × adhesion problems | Does accessory demand reflect scale, sustained use, or additional friction? |

For every feature family, record its source/entity scope, native unit, transformation, aggregation/lag, coverage, date eligibility, economic mechanism, target operating parameter, calibration status, and financial handoff. Do not assign arbitrary platform percentages or convert review ratings directly into revenue.

Larger accessible coverage removes the project's arbitrary truncation and can improve measurement. It does not remove reviewer self-selection, platform differences, correlated comments, product mixing, or time leakage. Keep text-record count, independent source groups, company-quarter target labels and test quarters separate. Do not manufacture quarterly observations by interpolating revenue or duplicating shared apps.

Competitor data can inform relative conditions and, where justified, a partially pooled model. Abbott consolidated revenue is not another observation of Dexcom CGM revenue. Business segment, geography, fiscal period, revenue recognition, channel and price/volume definitions must be comparable before adding peer financial targets. Do not assume a common conversion rate across CGM sensors, implantable systems, OTC products and complementary pumps.

Retain the established chronological benchmarks and Random Forest comparison. Consider joint dynamic/mixed-frequency, constrained additive/nonlinear and regularized tree models under the previously documented complexity budget. Model choice follows same-information evaluation and practical incremental value; expanding the corpus is not permission to select a more complex model solely because it fits better in-sample.

## 10. Historical baseline before full-scope implementation

| Component | Observed state | What remains |
| --- | --- | --- |
| Historical search | Target 60 months; 9,167 units; 3,521 with all 60 valid months; prior recorded round cost $2.216040 | Preserve existing definitions, missingness and provenance; no new search purchase in this revision |
| Latest 03f | 149/240 groups completed under the old twelve-product bounded plan; 2,749 selected unique videos; 6,313 comments | Finish/reconcile scope and then expand under the revised frame; 149/240 is not full-master-universe completion |
| New Apple pilot | G6/G7/Stelo, 150 reviews each; 450 unique records; 12 public requests; $0 paid cost | Expand pages and subject/peer app coverage; resolve missing mappings and historical boundaries |
| Earlier peer App evidence | Prior reports describe 50 Libre 3 and 19 Eversense 365 reviews | Preserve and reconcile their actual source records/IDs/vintages; do not add 69 to 450 without deduplication and lineage |
| Text review | First-pass AI annotations exist for all 450 new App records | Retain provisional status and apply a consistent codebook to the expanded corpus |
| App downloads/active-use history | Not imported into the latest 08 | Remains missing; ratings/reviews cannot fill this field |
| Amazon/accessory history | Not imported into the latest 08 | Remains a defined evidence block with no measured series yet |
| Native 06/07→08 | Reconciliation passed for 120 annual values; neutral valuation matched | Preserve this working financial chain |
| Latest 08 models | Zero models trained; operating scenarios are conditional | No claim of a fitted joint App/YouTube/search revenue function or new forecast improvement |

These figures describe the original pre-expansion files and are preserved as a historical baseline. Section 13 supersedes this table for current inventory and execution status. Every subsequent task must load the latest actual manifests instead of copying either checkpoint as a timeless inventory.

## 11. Implementation sequence and remaining priorities

1. **Reconcile the canonical registry and crosswalk.** Include E3 and G6 Pro, propagate the Lingo scope decision, resolve legacy Libre/Eversense and missing Medtronic/ecosystem app mappings. Compare the real 03C/V5 snapshot with the reviewed entity registry.
2. **Revise acquisition and completion logic.** Replace the three-app/three-page pilot default with the registered all-retrievable objective. Preserve cache, ledger, source boundaries and resumable queues. Publish the complete expected-versus-requested scope before any collection.
3. **Collect the expanded accessible corpus.** Exhaust available source pages, record inaccessible history, and prepare a concrete alternate-history route where needed. Apply appropriate source/rate controls without calling a paused batch complete.
4. **Reconcile coverage before renewed augmented modeling.** Every master entity must be represented by acquired evidence or an explicit coverage/role/mapping state. Separate source-accessible completeness from complete requested history.
5. **Process the complete eligible inventory in 04.** Replace hard-coded old text totals with the inventory selected by the manifest. Retain unknown/mixed objects and task-specific eligibility.
6. **Compare models and apply the evidence through 08.** Use a declared forecast origin, common target/information set, validated measurements or explicit measurement uncertainty, and the established financial accounting. Report the actual effect on forecasts, scenarios or decision boundaries.

The full-scope notebook revisions implement the registry and collector changes in steps 1 and 2. Acquisition in step 3 has expanded, but 03f remains resumably partial as recorded in Section 13. Continue acquisition and reconcile actual coverage before the next new App/text-augmented model fit. An interim 04 measurement pass may process the currently available eligible inventory while preserving its partial-coverage status.

## 12. Document precedence, sources and change log

### Precedence for project documents

| Earlier document | What remains useful | What this master supersedes |
| --- | --- | --- |
| `RAD_Practice_Equity_Research_Charter_v2.md` | DXCM investment objective, joint analysis and honest completion definitions | Any conflicting current acquisition priority or current inventory |
| `DXCM_Multi_Source_Research_Design_v4.md` | Joint mechanisms, time-aware modeling, model comparison and financial transmission | Missing 08 role, old current-data counts and inconsistent source scope |
| `DXCM_Measurement_Design_v3.md` | Identity, text semantics, information timing and v2.2 search calculations | Fixed 716/3,280/69 inventory totals and old-count completion criteria |
| V2.01 `DATA_ACQUISITION.md` | Source definitions, app roles, exact-text/cache concepts and import requirements | Dexcom-only three-page pilot as the default research collection policy |
| V2.01 `RESEARCH_SPECIFICATION.md` | Operating accounting and conditional-scenario interpretation | V1-repository location requirement, outdated starting inventory and any implication of whole-study completion |

Preserve historical artifacts and measured results. This master does not rewrite old experiment outcomes or imply that the expanded acquisition has already occurred.

### Project evidence reviewed

- Reviewed `config/verified_product_entities.csv` and `verified_product_relationships.csv` payloads from the integrated V1.3 offline revision; 23 registered entities, including E3 and G6 Pro.
- `app_registry_seed.csv` and the matching embedded definitions in the original-project 08 notebook; thirteen original app registry records.
- `02_business_and_financial_analysis.ipynb`, `03f_youtube_quarterly_top50_v3.ipynb`, and `08_dxcm_digital_operating_bridge_v2_original_project.ipynb`.
- [November 27 03f catalog](https://chatgpt.com/library?file_id=libfile_7f5aa34a1d848191b29cbe8b0862f24b&account_id=personal).
- [November 27 native V2 export](https://chatgpt.com/library?file_id=libfile_f9467706db5081919ab334d3148d05ca&account_id=personal).
- [November 27 Apple source archive](https://chatgpt.com/library?file_id=libfile_4dd6962975648191bdc2061757bd4448&account_id=personal).

### Primary external sources checked for this revision

- [W1] Apple, [Customer Reviews](https://developer.apple.com/documentation/appstoreconnectapi/customer-reviews?changes=_5) and [App Store Connect API](https://developer.apple.com/documentation/AppStoreConnectAPI?changes=_9): app-owner/organization authorization and review API scope.
- [W2] Apple, [List all customer reviews for an app](https://developer.apple.com/documentation/appstoreconnectapi/get-v1-apps-_id_-customerreviews): pagination, filters and maximum per-response limit.
- [W3] DataForSEO, [Apple App Reviews task](https://docs.dataforseo.com/v3/app_data/apple/app_reviews/task_post/): depth ceiling and source parameters.
- [W4] AppFollow, [How Reviews and Ratings Are Collected](https://support.appfollow.io/hc/en-us/articles/33049108336657-How-Reviews-and-Ratings-Are-Collected): retrospective review collection and distinct rating-history coverage.
- [W5] AppTweak, [App Reviews](https://developers.apptweak.com/reference/app-reviews): tracking/history behavior and platform geography definitions.
- [W6] Apple App Store, [Lingo by Abbott](https://apps.apple.com/us/app/lingo-by-abbott/id1670445335): existing app identity and developer.
- [W7] Dexcom, [G7 and G7 15 Day shared phone app](https://www.dexcom.com/en-us/faqs/does-dexcom-g7-15-day-cgm-use-same-phone-app-as-g7).

### MC-2026-11-27-01 changes

- Consolidated scope, collection, timing, notebook responsibilities and handoffs in one current master.
- Replaced the small Dexcom-only pilot with the all-retrievable, multi-company acquisition objective.
- Restored explicit Eversense E3, G6 Pro, Abbott and other registered roles; added the Lingo propagation requirement.
- Recorded the actual ID differences, omitted-company receipt problem and 03f upstream-snapshot mismatch.
- Required actual source boundaries, expected-universe coverage and dated downstream imports.
- Preserved the original-project V2 location and the separate frozen English V1 release.
- Prioritized broader acquisition and reconciliation before the next new App/text-augmented model run.

**Original contract-revision outcome:** Markdown instructions updated. Expanded records acquired in that original revision: zero. Notebooks changed in that original revision: zero. New models trained: zero. No subscription or paid data request was initiated. Subsequent implementation and acquisition are recorded below.

## 13. Execution checkpoint: successful 03f recovery, acquisition still partial

**Checkpoint:** `EXEC-03F-0aad632456604540ab22`  
**Export timestamp:** November 27, 2026, 11:18:59 p.m. America/New_York (`2026-11-28T04:18:59.390034+00:00`)  
**Governing contract remains:** `MC-2026-11-27-01`  
**Runtime registry:** `DXCM_SCOPE_2026_11_27_02`  
**Registry SHA-256:** `dd19bb0900ed3c69b3bbfc385c30b52d8683d639de6e10cdf52e1fc6363ea8db`

This is an execution-status update, not a new research scope or a new measurement contract. The working project remains the original `DXCM_Equity_Research` folder. The separately published English V1 snapshot is unchanged.

### 13.1 Evidence inspected and review boundary

- [Completed 03f notebook export](https://chatgpt.com/library?file_id=libfile_737bbc2906288191afb3453ee1a29bb7&account_id=personal): successful recovery and final export paths, maintenance version, request/cache counters, and completion status.
- [Full 03f YouTube catalog](https://chatgpt.com/library?file_id=libfile_105b925414fc8191ab7b913fea6ef8cf&account_id=personal): embedded manifest and all search, video, comment, and reply coverage rows.
- [Previously accepted full-scope 08 execution](https://chatgpt.com/library?file_id=libfile_43d26160b3a4819188334f1ae1e8e5e9&account_id=personal): expanded Apple review inventory and native financial reconciliation.

The two new HTML files support the execution and coverage findings below. The current SQLite/JSON payloads were not supplied with this checkpoint, so their contents and hashes were not independently rechecked. In particular, the HTML contains rejection counts but not the underlying rejected comment records or their reasons.

### 13.2 Actual 03f execution and counts

The export records module version `03F.4.0` with maintenance version `03F.4.0.1`. The timestamp/NaN crash is resolved in the supplied execution. The plan and measurement identifiers were preserved so existing cached work remained reusable.

| Measure | Actual observed value | Interpretation |
| --- | ---: | --- |
| Run ID | `0aad632456604540ab22` | Latest reviewed recovery export |
| Plan ID | `df2a2a4b6280f00bfeb0d76a` | Original plan identity retained |
| Pinned 03C analysis ID | `b092cb02211a6cb6db1e` | Source lineage retained |
| Registered product-quarter groups | 320 | 16 products × 20 quarters |
| Search groups source-exhausted | 135 | Registered page streams exhausted; not a census of YouTube |
| Search groups unfinished | 185 | 171 unstarted; 14 partly paginated |
| Unique video candidates | 4,449 | Distinct video IDs |
| Videos with native metadata returned | 4,440 | Nine additional candidates retained as unavailable-detail status rows |
| Product-quarter-video memberships | 6,298 | A video may belong to more than one product search |
| Unique comments and replies | 48,906 | 43,420 top-level comments plus 5,486 replies |
| Comment versions | 55,219 | Versions are not additional unique comments |
| Rejected comment records | 98 | Across 28 videos; reasons require the rejection table |
| Presentation Top 50 memberships | 4,050 | 2,749 unique displayed videos; does not cap the full corpus |
| New requests in this recovery execution | 0 | Accumulated corpus reconstructed from valid cached work |
| Cache hits in this recovery execution | 6,995 | Cache hits are not unique records |
| Models fitted / paid requests | 0 / 0 | No new predictive result or paid data acquisition |

The actual receipt is `TEMPORARY_QUOTA_STOP` / `RESUMABLE_PARTIAL`, with research status `PARTIAL_COLLECTION_REVIEW_REQUIRED` and source coverage `PARTIAL`. The top-level stop reason is `LOCAL_DAILY_SEARCH_CAP`; detailed comment and reply coverage also records `LOCAL_DAILY_OTHER_CAP`. These are local collector controls, not evidence of a Google server quota rejection.

The 48,906 comments and 4,440 metadata observations are the accumulated exported corpus, not new records fetched during this zero-request recovery execution. Original observation and expiry times remain intact. The earliest retained expiry is `2026-12-22T23:55:02.392818+00:00`; rerunning did not restart the retention clock.

### 13.3 Requested scope versus acquired evidence

The receipt `ALL_INTENDED_ENTITIES_ACCOUNTED_FOR` confirms that all intended entities have an explicit registry/coverage state. It does not mean every entity has acquired data.

| Product | Source-exhausted quarters / 20 | Candidate memberships across quarters |
| --- | ---: | ---: |
| Dexcom G7 | 2 | 1,610 |
| Dexcom G7 15 Day | 12 | 348 |
| Dexcom G6 | 12 | 1,192 |
| Dexcom G6 Pro | 0 | 0 |
| Dexcom Stelo | 11 | 724 |
| Abbott FreeStyle Libre 2 | 13 | 179 |
| Abbott FreeStyle Libre 2 Plus | 12 | 698 |
| Abbott FreeStyle Libre 3 | 13 | 273 |
| Abbott FreeStyle Libre 3 Plus | 11 | 922 |
| Abbott Lingo | 0 | 0 |
| Medtronic Simplera | 12 | 80 |
| Medtronic Simplera Sync | 12 | 57 |
| Medtronic Guardian 4 | 13 | 27 |
| Senseonics Eversense E3 | 0 | 0 |
| Senseonics Eversense 365 | 12 | 188 |
| Insulet Omnipod 5 | 0 | 0 |
| Total | 135 / 320 | 6,298 |

G6 Pro, Eversense E3, Lingo, and Omnipod 5 are included through the master registry overlay, but each has zero pages read in all twenty quarters. Their current zeros mean uncollected coverage, not absence of relevant videos or users. Omnipod retains its complementary ecosystem role; Stelo remains a Dexcom product.

The historical search frame is also unfinished: all seven quarters from 2021Q4 through 2023Q2 have zero search pages and zero candidate memberships (112 product-quarter groups). Populated coverage currently begins in 2023Q3. The intended October 2021–September 2026 window remains unchanged; it is not yet completed YouTube history.

Top-level comment coverage comprises 3,398 videos marked `SOURCE_EXHAUSTED`, 22 marked `SOURCE_EXHAUSTED_WITH_REJECTED_ITEMS`, and 1,020 stopped at the local other-request cap. Among the unfinished videos, 887 have not begun and 133 are partly paginated. The 98 rejected records comprise 60 from the 22 exhausted-with-rejections videos and 38 from six quota-stopped videos; their reasons have not been inferred.

Reply coverage comprises 33,336 exhausted parent threads and 10,084 unstarted threads stopped at the same local cap. Of the exhausted threads, 30,176 were closed because the thread API reported zero replies; this is not 30,176 independently fetched reply pages.

### 13.4 Cross-module status and next actions

The previously accepted full-scope 08 run contains 5,641 exact Apple review records, 15 eligible Apple apps among 18 registered entries, 11 observed history boundaries, and four source-exhausted feeds. Its reviewed recovery execution recorded zero new requests and 135 cache hits. Native 06/07 reconciliation passed for 120 annual values, and the neutral valuation difference was zero. These are separate observed App-feed and financial checks; they do not establish complete App history, historical downloads, active users, or a fitted joint revenue model.

1. **Resume the same 03f acquisition plan.** Keep `RUN_MODE="ACQUIRE"`, the existing cache and ledger, and the current settings. The local limits are 90 search attempts and 8,000 other attempts per Pacific calendar day. For this export's request day, the next local allowance begins November 28, 2026, at 3:00 a.m. America/New_York (midnight Pacific). Actual source access remains subject to the service's response. No notebook change is required merely to resume this batch; do not erase accounting or force-refresh valid work.
2. **Reconcile the next actual coverage receipt.** Check the four previously uncollected products, the 2021Q4–2023Q2 gap, unfinished search pages, comments, and replies. Source exhaustion applies to the registered accessible page stream and cannot prove every relevant YouTube video was found.
3. **Use 04 for the complete eligible inventory available at each checkpoint.** An interim run may process the current partial corpus while collection continues, reusing unchanged text cache. Preserve source-run lineage, unknown/mixed identities, and partial-coverage labels. Reconcile any comment rejection reasons using `comment_rejections` in the current SQLite export. Whole-corpus semantic review remains a distinct task.
4. **Complete accessible acquisition and coverage reconciliation before another new App/text-augmented model fit.** Additional comments improve the measurement corpus; they do not create additional independent quarterly revenue targets. Retain the existing financial case and prior model results without claiming new forecast improvement from this collection run.
5. **Keep remaining source families explicit.** Historical App downloads/active-use series and Amazon/accessory history remain unimported evidence blocks. Reviews and current video counters do not fill those fields, and November observations cannot be backdated into earlier forecast origins.

**Checkpoint outcome:** Successful crash recovery and export; substantial accumulated text inventory; requested universe restored in the runtime plan; YouTube acquisition still partial. No new model result, complete-history claim, or change to the frozen English V1 investment case is established by this checkpoint.


## 14. Execution checkpoint: 04 expanded input construction and provenance repair

**Reviewed run:** `20261128T054138Z_m04_joint_v3_1_8efda746`  
**Export timestamp:** November 28, 2026, 00:41:38 America/New_York (`2026-11-28T05:41:38.340455+00:00`)  
**Executed notebook maintenance version:** `3.1.1`  
**Subsequent delivered repair:** `3.1.2`  
**Governing research contract and registry:** unchanged

This checkpoint supersedes earlier current-status statements about whether the expanded inventory has entered 04. Section 13 remains the source-acquisition checkpoint: 03f is still partial. The 04 export does not make the upstream acquisition complete.

### 14.1 Actual evidence and integrity

The review used the [executed 04 notebook HTML](https://chatgpt.com/library?file_id=libfile_c45cd9a185a4819186bf446afc14b7f0&account_id=personal) and the [complete 04 export archive](https://chatgpt.com/library?file_id=libfile_4f7c5ab373c08191a3d5db68c6a7b5a6&account_id=personal). All 36 declared output files matched their recorded byte sizes and SHA-256 hashes; all declared tabular/JSONL record counts matched. The manifest reports `export_status=COMPLETE`, and the HTML has no unhandled exception.

The source lineage matches YouTube run `0aad632456604540ab22` and Apple snapshot `20261128T030522930927Z_apple_full_scope`. All 42 source/company/product coverage rows preserve the shared registry hash. YouTube remains `PARTIAL` / `UNKNOWN_PUBLIC_SEARCH_FRAME`; Apple remains `ACCESSIBLE_REGISTERED_FEEDS_ENDED` / `UNKNOWN_PUBLIC_FEED_HISTORY`.

| Measure | Verified actual value | Interpretation |
| --- | ---: | --- |
| Video candidates imported | 4,449 | Includes nine candidates without returned native metadata |
| YouTube comments/replies imported | 48,906 | 43,420 top-level comments and 5,486 replies |
| Current Apple reviews retained | 5,641 | Unique native review identities after legacy reconciliation |
| Combined normalized text inventory | 54,547 | No duplicate record IDs, text IDs, or platform/native-ID pairs |
| Nonempty complete source bodies | 54,540 | Seven empty YouTube bodies remain explicit records |
| `PROPOSED_FULL_TEXT` | 31,845 | Complete text and an English-language candidate; not validated meaning |
| `PROPOSED_LANGUAGE_UNVERIFIED` | 22,695 | Includes short English, unverified languages, and non-language content |
| `EMPTY_TEXT` | 7 | Retained with status; not silently dropped |
| Proposed label events | 156,747 | Distinct provisional events, not independent users or revenue targets |
| Independently reviewed records | 0 | Review templates exist, but completed reviews were not supplied |
| Source feature observations | 29,324 | Source/product/period observations, not independent training targets |
| Distinct feature IDs | 3,391 | Prepared definitions across source and entity contexts |
| Revenue model fits / platform requests / paid requests | 0 / 0 / 0 | Offline input construction only |

The Apple company-context counts are Dexcom 2,498; Abbott 2,000; Medtronic 624; Senseonics 19; and Insulet 500. Shared-app product mappings overlap in context tables without duplicating native review records. The 69 `COMMENT_UNKNOWN_VINTAGE` warnings protect current dated reviews from undated legacy duplicates; they do not represent 69 lost unique current reviews.

### 14.2 Actual text engine and qualification

The requested engine was `AUTO_LOCAL`; the effective engine was `RULES`. The manifest records `ModuleNotFoundError: No module named 'torch'`. It also records `transformers`, `safetensors`, and `sentencepiece` as not installed, with model downloads disabled. No optional neural text model loaded or scored this run.

The rules engine generated proposals for the nonempty corpus. Its scores are not calibrated probabilities. The semantic status remains `PENDING_INDEPENDENT_REVIEW`, `whole_corpus_training_approved=false`, and all text records remain unapproved for semantic training. `PROPOSED_LANGUAGE_UNVERIFIED` is a language-identification status, not proof that every such record is non-English. Complete source text is distinct from correct semantic interpretation.

Missing neural dependencies explain the rules fallback. They do not explain the zero revenue-model count: 04 constructs inputs and does not fit revenue models. Installing only `torch` would also not complete the local model setup or automatically validate any digital feature.

The actual forecast-origin panel uses `2026-11-28T05:12:12.176877+00:00` with target quarters **2027Q1 and 2027Q2**. Its 6,782 rows are 3,391 feature IDs repeated for two horizons, not 6,782 independent quarterly training observations. This run did not produce predictions or re-test 2026Q2/Q3.

Only 20 financial origin/target rows, corresponding to ten financial feature IDs, qualify for projection. Digital features remain unqualified for different reasons: search semantic/source-use checks; text label/schema/source validation; current YouTube counter timing and product identity; and App snapshots lacking a defined activity/download history. Coverage measures remain diagnostic. No App download or active-use history was imported. The optional text model alone cannot remove these separate requirements.

### 14.3 Provenance defect found and repaired

The executed 3.1.1 adapter recognized only `ALL_RETRIEVABLE`, while the actual 03f manifest declares `ALL_RETRIEVABLE_WITHIN_REGISTERED_SOURCE_FRAME`. This exact-string mismatch mislabeled all 48,906 YouTube text records as `LEGACY_BOUNDED_TOP_LEVEL_COMMENTS`, including the 5,486 replies. Video lineage was likewise labeled as legacy, and a legacy membership filter was activated.

No truncation occurred in this actual export: all 4,449 video candidates and all 48,906 comments/replies entered 04. However, the provenance labels were wrong and posed a risk for future source inventories. Per-record YouTube objective/coverage/history fields were also not carried through, although the separate coverage tables were correct.

The delivered 3.1.2 adapter recognizes both explicit supported objectives, preserves legacy and unknown-objective handling, assigns the correct full-scope lineage, and propagates the actual objective, coverage, and historical-completeness fields to normalized videos, comments, and memberships. Partial coverage remains partial. No source data, research scope, text codebook, or source-use qualification was promoted by the repair.

Seven focused offline regression cases passed using the actual source manifest with small synthetic records. An independent cache test confirmed that a changed source-lineage value reuses the existing semantic proposal while rebuilding the output with corrected provenance. All 54,547 exact JSONL body/context/cache keys were checked against their definitions and matched. The 54,540 nonempty records remain eligible for existing cache reuse when inputs, engine, packages, and cache are unchanged; the user's full local cache was not replayed here.

### 14.4 Next action

Replace the original project's 04 notebook with maintenance version 3.1.2. Preserve source data and text caches. On the next 04 run, use **Restart Kernel → Run All** so the corrected adapter is loaded. The repair reads saved inputs and does not require a new 03f/08 acquisition. It can be combined with the next 03f expansion update to avoid repeating unchanged work.

Continue the unfinished 03f acquisition under the existing scope and request controls. Before a new App/text-augmented model fit, separately complete accessible coverage reconciliation, the intended local semantic-model setup if used, and appropriate measurement validation. Keep the financial case available throughout. Do not describe this processing run as forecast improvement, verified user growth, or a new investment recommendation.

**Checkpoint outcome:** Expanded input construction and export succeeded; a narrow provenance defect was identified and repaired; semantic proposals remain provisional; no new revenue prediction was produced.

## 15. Execution checkpoint: 04 V3.1.2 consumed a newly published legacy 03f source

**Reviewed 04 run:** `20261128T190819Z_m04_joint_v3_1_edc70ef7`  
**04 export timestamp:** November 28, 2026, 14:08:19 America/New_York (`2026-11-28T19:08:19.853973+00:00`)  
**Actual 04 maintenance version:** `3.1.2`  
**Actual upstream YouTube producer:** `03F.3.0`, run `0ccc23f5d70d4d6586ec`  
**Governing research contract, registry, and intended scope:** unchanged

This checkpoint supersedes earlier descriptions of the active source snapshot. It does not replace the agreed full-scope collection objective with the old bounded design. Retain both reviewed exports and their original lineage; do not silently merge or overwrite historical results.

### 15.1 Evidence and finding

The review used the [newly supplied 03f catalog](https://chatgpt.com/library?file_id=libfile_8655e64827ac8191976a7b46f4002cda&account_id=personal) and [new 04 export archive](https://chatgpt.com/library?file_id=libfile_511e6e2c39dc81919ad2d99c962225d0&account_id=personal). All 36 declared 04 output files matched recorded byte sizes and SHA-256 hashes; all declared CSV/JSONL row counts matched. The export status is `COMPLETE`.

However, both files identify the same newly generated **03F.3.0** source, published at `2026-11-28T18:52:24.700351+00:00`. Therefore this is not merely an incorrectly attached HTML file: 04 actually imported the older producer's snapshot. The evidence does not establish whether an old notebook was opened, an old tab was used, or stale kernel definitions remained active.

The new source uses plan `c960a10d266ae368d028`; the prior full-scope source used `df2a2a4b6280f00bfeb0d76a`. Both refer to pinned 03C analysis `b092cb02211a6cb6db1e`, so the source-plan change is not explained by a newly selected 03C analysis.

### 15.2 Comparison with the prior full-scope inventory

| Measure | Prior reviewed full-scope source / 04 | Latest bounded source / 04 |
| --- | ---: | ---: |
| 03f producer | 03F.4.0 with maintenance 03F.4.0.1 | 03F.3.0 |
| Registered product-quarter groups | 320: 16 products × 20 quarters | 240: 12 products × 20 quarters |
| Source video candidates | 4,449 | 5,171 |
| Source videos with returned metadata | 4,440 | 5,162 |
| Videos retained in normalized 04 inventory | 4,449 | 3,521 selected videos |
| YouTube comments/replies exported | 48,906 | 6,600 top-level comments |
| Reply comments in the imported corpus | 5,486 | 0 |
| Apple reviews retained | 5,641 | 5,641 |
| Combined text inventory | 54,547 | 12,241 |
| 04 text cache hits | 0 | 10,386 |
| 04 text cache misses | 54,540 nonempty records | 1,855 |

The larger candidate count is not a comparable full-corpus expansion: the source scope and selection rules changed. Do not call the difference of 722 candidates a verified set of 722 newly discovered video IDs without an identity-set comparison.

The latest bounded collector explicitly applies Top 50 selection per product-quarter, a 100-candidate target, at most four search pages per group, at most 240 comment videos, at most 50 comments per video, and one comment page. It has no reply-collection stream. G6 Pro, Eversense E3, Lingo, and Omnipod 5 are absent from this source plan, whereas the prior full-scope source registered them with explicit pending coverage.

The 240 search groups comprise 189 terminal-page groups, 29 groups stopped at their candidate target, one stopped by the per-run search cap, and 21 unattempted after that stop. The reported 218 groups completed to the sampling rule must not be interpreted as 218 source-exhausted groups. The older twelve-product frame advanced into earlier history, but 2021Q4 still has no pages and 2022Q1 has pages only for G6 and Libre 2.

### 15.3 Exact record and cache reconciliation

The exact JSONL comparison establishes:

- 4,901 of the 6,600 current YouTube native comment IDs overlap the prior corpus; their text bodies are unchanged.
- 1,699 native comment IDs are newly present in this export.
- 44,005 prior YouTube IDs are absent from the new snapshot, including all 5,486 prior replies. This does not establish deletion from disk or cache.
- The prior 48,906-record text corpus remains present in the previously reviewed 04 export. The new 6,600 records must not simply be added to it without native-ID and source-vintage reconciliation.
- All 5,641 Apple IDs, text bodies, semantic contexts, and cache keys are unchanged.

04 reused 4,745 YouTube proposals and all 5,641 Apple proposals, totaling **10,386 cache hits**. Its 1,855 misses comprise the 1,699 newly present YouTube IDs plus 156 shared IDs whose source context/cache keys changed. There is no evidence of a wholesale cache reset.

The input warnings comprise one `LEGACY_SOURCE_SCOPE_UNDECLARED` warning plus the same 69 legacy Apple duplicate-vintage warnings. All 21 YouTube master-coverage rows report the undeclared legacy scope; all 21 Apple rows remain `SOURCE_SCOPE_MATCH`. Current legacy selection labels are correct for the actual 03F.3.0 producer. This execution therefore exercises 3.1.2's legacy branch; it does not provide a new production verification of the repaired full-scope branch.

No new 04 processing bug was found. Financial targets, financial metric coverage, and the event registry are byte-identical to the prior export. Financial, search, search-coverage, and App-snapshot feature rows are unchanged. The text engine remains RULES because `torch` is unavailable; semantic validation remains pending. No revenue model was fitted. The forecast input targets remain 2027Q1 and 2027Q2, with only the existing twenty financial origin-target rows qualified.

### 15.4 Why the active source became smaller

Code inspection confirms that V3 and V4 both publish these files into `data/youtube_working/module03f/current/`:

```text
youtube_catalog.sqlite
youtube_observations.json
03F_YouTube_Catalog.html
manifest.json
```

The latest V3 publication can therefore replace the active V4 snapshot, and 04 then reads that newer active source. Both versions share `cache/` and `request_budget.sqlite` under the same working directory. V3 does not write V4's separate `full_scope_generation.json` checkpoint. The latest receipt reports zero cleanup-deleted files.

These facts support a source-publication regression. They do not guarantee that every previous raw response remains available: the user's actual cache was not supplied for this review. Compatible unexpired requests can be reused; genuinely missing or differently batched metadata requests can still require new calls.

### 15.5 Concrete recovery and next verification

Use the existing **03f V4.0.1** notebook in the original project; another notebook-code revision is not required to recover the intended workflow:

```text
notebooks/03f_youtube_full_scope_v4.ipynb
```

Its opening heading must identify `03F v4.0.1 — Full Registered-Scope YouTube Acquisition`, and its startup output must print `Notebook maintenance version: 03F.4.0.1`. Retain:

```python
RUN_MODE = "ACQUIRE"
COLLECT_COMMENTS = True
COLLECT_REPLIES = True
INCLUDE_COMPLEMENTARY_ECOSYSTEM = True
```

Use **Restart Kernel → Run All**. Preserve both exports, source files, request caches, the shared quota ledger, and the full-scope checkpoint. Keep the established compatible settings; do not clear accounting or force-refresh successful work. ACQUIRE can reuse valid cached pages, preserve a matching incomplete acquisition generation, and fetch genuinely missing requests within the remaining limits.

The latest V3 run used **90 search attempts and 123 other attempts**, with 469 cache hits. Both clients account for requests in the same Pacific-day ledger. Those ninety search attempts therefore count against V4's local daily allowance. For this November 28 request day, the next search allowance begins **November 29 at 03:00 America/New_York**. Before then, cached discovery remains available and other endpoints may continue if their separate allowance permits. The old run's explicit stop was a per-run search cap; do not misreport it as a Google quota rejection.

Before passing the next source to 04, verify the receipt contains:

```text
version: 03F.4.0
maintenance_version: 03F.4.0.1
schema_version: 03F.full_scope.v4
groups_requested: 320
collection_objective: ALL_RETRIEVABLE_WITHIN_REGISTERED_SOURCE_FRAME
```

Then run the existing **04 V3.1.2** against that source and check the restored full-scope lineage, actual corpus totals, cache reuse, and explicit remaining gaps. Continue preserving all registered competitors and complementary roles. The neural text environment and source/semantic qualifications remain separate later tasks.

**Checkpoint outcome:** 04 V3.1.2 execution and cache reuse passed, but the latest upstream source regressed to the bounded V3 collector. New records remain useful, prior exports remain reference evidence, and the next action is to resume the correct V4 producer before treating another 04 output as a full-scope continuation.

## 16. Execution checkpoint: full-scope 03f restored and ready for 04

**Source:** [Recovered 03f catalog](https://chatgpt.com/library?file_id=libfile_d8221f02e73081918f71c0405f832931&account_id=personal)  
**Run ID:** `ebd2da6ad8c6410a8982`  
**Generated:** November 28, 2026, 15:13:49 America/New_York (`2026-11-28T20:13:49.121849+00:00`)  
**Producer:** `03F.4.0`, maintenance `03F.4.0.1`, schema `03F.full_scope.v4`

The new catalog confirms that the correct producer is active again. It retains the original full-scope plan `df2a2a4b6280f00bfeb0d76a`, acquisition generation `80487c019f2e4d36951c`, registry hash, and October 2021–September 2026 target. The collection objective is `ALL_RETRIEVABLE_WITHIN_REGISTERED_SOURCE_FRAME`. Top 50 is a presentation view only.

### 16.1 Verified source state

The embedded manifest and complete HTML coverage tables reconcile:

| Measure | Actual value |
| --- | ---: |
| Registered products / product-quarter groups | 16 / 320 |
| Source-exhausted search groups | 203 |
| Search groups stopped by local daily cap | 117: 102 unstarted and 15 partly paginated |
| Unique video candidates | 5,654 |
| Videos with returned metadata | 5,645 |
| Explicit unavailable-detail rows | 9 |
| Top-level comments | 68,226 |
| Reply comments | 15,219 |
| Combined unique-comment count | 83,445 |
| Recorded comment versions | 90,045 |
| Cache hits this execution | 7,072 |
| New search / other requests this execution | 0 / 7,877 |
| Models fitted / paid requests | 0 / 0 |

The comment count is 34,539 greater than the earlier full-scope export of 48,906. Counts alone do not prove recovery of every individual earlier native ID; the next exact 04 export can support that identity comparison. The current source also records reuse of 5,162 prior video observations from the intervening V3 snapshot. Original source expiry remains `2026-12-22T23:55:02.392818+00:00`; zero cleanup-deleted files are reported.

### 16.2 Explicit remaining gaps

The batch remains `TEMPORARY_QUOTA_STOP` / `RESUMABLE_PARTIAL`, with source coverage `PARTIAL_WITH_UNAVAILABLE_SOURCES` and historical completeness `UNKNOWN_PUBLIC_SEARCH_FRAME`. These states do not block an interim 04 measurement pass.

G6 Pro, Eversense E3, Lingo, and Omnipod 5 are registered again but still have zero search pages in their dedicated quarterly groups. 2021Q4 remains unsearched; 2022Q1 has pages only for G6 and Libre 2. Registration must not be interpreted as acquired evidence for these gaps.

Main-comment coverage comprises 4,247 exhausted streams, 74 exhausted with rejected items, 1,123 comments-disabled streams, and 201 quota-stopped streams. Reply coverage comprises 55,855 exhausted and 12,371 quota-stopped parent threads. The 230 rejected-item count reconciles with the coverage table, but the underlying rejection reasons were not independently inspected in this HTML.

The 7,877 new other-endpoint attempts plus the earlier V3 run's 123 account for the configured 8,000 daily allowance. Earlier V3 search attempts had already used the ninety-request local search allowance. The next local request day begins November 29 at 03:00 America/New_York; source-disabled comments remain a separate availability condition.

### 16.3 Immediate 04 handoff

Proceed with the existing **04 V3.1.2** in the original project, using **Restart Kernel → Run All** and preserving the existing text cache and engine settings. No new notebook code is required for this source recovery.

The next 04 manifest should identify upstream YouTube run `ebd2da6ad8c6410a8982`, the full-scope objective, the shared registry, and the actual 83,445-comment input count. If the Apple source remains unchanged at 5,641 unique reviews, the expected combined text inventory is **89,086 records**. This is a handoff expectation, not a claim that the new 04 execution has already completed.

Retain all source-coverage limitations in downstream output. Reuse unchanged semantic proposals where compatible; classify genuinely new or changed records. Neural text-model configuration, semantic validation, and a future revenue-model comparison remain separate tasks. The current collection does not establish a new forecast or investment conclusion.

**Checkpoint outcome:** The intended full-scope producer and resumable acquisition state are restored; comment/reply coverage has expanded; the existing 04 V3.1.2 can process this source now.

## 17. Execution checkpoint: recovered full-scope 03f-to-04 handoff verified

**Reviewed archive:** [04 recovered full-scope export](https://chatgpt.com/library?file_id=libfile_ecc9b8c554d88191a778bb98b6dd6b71&account_id=personal)  
**04 run:** `20261128T210318Z_m04_joint_v3_1_3ffc73ee`  
**Exported:** November 28, 2026, 16:03:18 America/New_York (`2026-11-28T21:03:18.753729+00:00`)  
**04 maintenance version:** `3.1.2`  
**YouTube source:** `ebd2da6ad8c6410a8982`, producer `03F.4.0` / maintenance `03F.4.0.1`

This is the actual successful execution of the handoff anticipated in Section 16. The export is `COMPLETE`; all 36 declared output files match their recorded sizes and SHA-256 hashes, and all declared CSV/JSONL record counts match. No new 04 processing defect was found, and no notebook repair is indicated by this run.

### 17.1 Complete current inventory and exact recovery

| Check | Verified result |
| --- | ---: |
| YouTube comments/replies imported | 83,445 |
| Apple reviews imported | 5,641 |
| Combined text records | 89,086 |
| Duplicate record/native/text identities | 0 |
| Declared source-table count reconciliations | All seven MATCH |
| Master source/company/product coverage reconciliation | All 42 rows SOURCE_SCOPE_MATCH |
| Earlier 48,906 full-scope YouTube IDs recovered | All 48,906 |
| Changed text bodies among those recovered IDs | 0 |
| Additional YouTube IDs versus that earlier full-scope export | 34,539 |
| Intervening 6,600 legacy-run YouTube IDs retained | All 6,600, with unchanged bodies |

Exact JSONL input and label identities/body hashes match, and recomputed body hashes match the exported values. All 5,641 Apple native IDs, bodies, semantic contexts, and cache keys remain unchanged. The recovery conclusion is now supported by native-ID and body comparisons, rather than only by aggregate count growth.

### 17.2 Provenance repair confirmed in actual output

All 83,445 YouTube input and label rows now use `ebd2da6ad8c6410a8982:ALL_ELIGIBLE_COMMENTS_AND_REPLIES`. They preserve the exact upstream collection objective `ALL_RETRIEVABLE_WITHIN_REGISTERED_SOURCE_FRAME`, coverage `PARTIAL_WITH_UNAVAILABLE_SOURCES`, and historical completeness `UNKNOWN_PUBLIC_SEARCH_FRAME`.

All 872 source video-feature rows use `ebd2da6ad8c6410a8982:ALL_ELIGIBLE_REGISTERED_FRAME`; none retain the incorrect legacy video lineage. The previous `LEGACY_SOURCE_SCOPE_UNDECLARED` warning is absent. The remaining 69 input warnings are the already explained protection against undated legacy Apple duplicates superseding current dated records.

### 17.3 Cache and text-engine state

The cache counters reconcile exactly:

```text
54,939 cache hits + 34,137 new/changed nonempty records + 10 empty records = 89,086
```

YouTube contributes 49,298 hits; all 5,641 Apple records are cache hits. The ten empty YouTube records remain explicit and bypass proposal caching. Do not count those ten as cache misses, or equate new/changed processing with the number of newly collected native IDs.

The effective text engine is still `RULES`, with the same engine/codebook fingerprint and the recorded reason `ModuleNotFoundError: No module named 'torch'`. Processing statuses are 50,655 `PROPOSED_FULL_TEXT`, 38,421 `PROPOSED_LANGUAGE_UNVERIFIED`, and ten `EMPTY_TEXT`. Language-unverified is not equivalent to non-English. Human-reviewed records remain zero; semantic validation remains `PENDING_INDEPENDENT_REVIEW`, and whole-corpus training approval remains false.

The successful technical handoff does not promote provisional labels into independently validated meanings. Neural text-model setup and semantic validation remain separate work.

### 17.4 Features, timing, and financial continuity

The run built 29,643 source-feature observations, 3,710 distinct feature IDs, and 7,420 origin/target rows. Only the existing twenty financial rows qualify, representing ten financial feature IDs across two horizons; digital-feature qualification remains pending.

The forecast origin is `2026-11-28T20:33:51.340431+00:00`; targets remain 2027Q1 and 2027Q2. These are prepared inputs, not predictions. Revenue-model fits, platform requests, and paid requests are all zero.

Financial targets, financial metric coverage, and the event registry are byte-identical to the earlier full-scope export. The 103 financial, 13,600 search, 13,600 search-coverage, and thirty App-snapshot source-feature rows are unchanged.

The forecast panel has no observation or source-availability timestamp after the origin, no missing source-availability value, and no expired observation at the origin. A specific calendar-label distinction remains: 4,680 digital snapshot rows carry the nominal November 30 month endpoint even though the origin is November 28. Their actual observation/availability dates are earlier, and all remain unqualified for modeling. Do not interpret those calendar labels as future observations or a complete November flow.

### 17.5 Remaining work and current disposition

Preserve this run as the current reviewed input-construction baseline. Retain the existing 03f V4.0.1 and 04 V3.1.2 notebooks and their caches; no repeat run over unchanged inputs is required for this review.

Acquisition remains partial as documented in Section 16: 203 of 320 registered search groups have exhausted accessible pages; 117 remain quota-stopped. G6 Pro, Eversense E3, Lingo, and Omnipod 5 retain explicit unstarted dedicated search frames. Continue permitted acquisition when the daily allowance renews and update 04 when source inputs change.

The next separate text-analysis task is to configure and verify the intended local semantic engine, then process and validate its outputs without silently approving digital features. Historical App downloads/active use and accessory history remain missing source families. Complete accessible acquisition and measurement qualification before a new App/text-augmented revenue-model comparison.

**Checkpoint outcome:** The correct V4-to-04 source chain, exact record recovery, full-scope provenance repair, and cache reuse are verified on the actual user export. The data-construction milestone passed; collection completeness, validated semantics, and predictive conclusions remain distinct unfinished stages.


## 18. Local NLI revision compatibility repair — November 28, 2026

### 18.1 Actual new evidence

After installing the local inference dependencies, the user attempted the one-model preflight in the original project. The reported error was `ValueError: Resolved model revision unavailable; cannot create reproducible cache`, wrapped by `RuntimeError: Local NLI unavailable`. In the inspected loader, this check follows tokenizer/model loading, CPU/evaluation setup, and identification of the entailment output. The new failure is therefore the loader's provenance check, not the earlier missing-Torch import. The user's current package versions and a successful neural forward pass have not yet been supplied.

The implementation had required the private Transformers attribute `model.config._commit_hash` for Hub model IDs. Its absence does not establish that model files are missing. Do not bypass the check by recording `main`, an empty value, `unknown`, or a made-up commit; do not present a RULES fallback as neural execution.

The latest **completed** corpus result is still Section 17: 89,086 registered texts processed with RULES, with semantic validation pending. This failed preflight does not replace that receipt and does not establish that any source record has completed neural inference.

### 18.2 Maintenance release 3.1.3

Updated file: `notebooks/04_dxcm_joint_feature_pipeline_v3_1_full_scope.ipynb`, for `C:\Users\franklinpeng\Desktop\DXCM_Equity_Research`. The frozen English V1 GitHub release is unchanged.

- Resolve the requested model configuration through public `huggingface_hub.hf_hub_download`, preserving the configured cache directory and download permission.
- Read the complete Hub commit from the returned versioned cache snapshot path without dereferencing the config-file symlink into the blob store. Reject an unrecognized snapshot path or a mismatch with an explicitly requested full commit.
- Pin both tokenizer and model loads to that same resolved commit. Record it directly, independently of the private configuration attribute.
- Preserve the existing content-digest fallback for explicit local directories containing the selected model's root-level configuration, tokenizer, and safetensors files. A `local_weights_...` identity is a content SHA-256 digest, not a Hub Git commit. This root-level digest is not a claim of universal support for arbitrary nested/sharded model repositories.
- Add `model_loader_version=hub_snapshot_v3.1.3` and `model_revision_source` to successful LOCAL_NLI manifests. Rule/codebook versions and RULES cache identities are retained.
- Default to the user's requested `TEXT_ENGINE="LOCAL_NLI"`, `ALLOW_MODEL_DOWNLOAD=True`, and `NLI_ALLOW_RULE_FALLBACK=False`. Model-host metadata or missing model assets may be fetched; no source-platform acquisition or paid inference is added.
- Run one synthetic-sentence inference preflight before corpus processing. Pin the resolved Hub revision in the live CFG for the subsequent corpus pass, and print the configuration line to preserve for later sessions. Clear the temporary model and tensors even after an inference failure.

The separate `m04_cached_snapshot_repair_cell.py` is an immediate alternative for the user's currently open 3.1.2 notebook. It reads the existing cached configuration offline, uses the same local snapshot directory for tokenizer and weights, and exercises the existing file-content fingerprint branch. It is rerunnable and must remain before `TEXT_RESULT` in that older notebook. Its output is an explicitly labeled local content identity. Choose this temporary cell or the maintained 3.1.3 notebook; the maintained notebook already contains its own preflight.

### 18.3 Validation and next receipt

All 13 notebook code cells compile, and 21 independent offline fixture tests pass. Validation uses syntax checks and mocked dependencies to exercise the reported missing-private-attribute failure, immutable revision pinning, cache/download policy, malformed/mismatched revisions, and the existing local-content identity mechanism. These checks do not download the actual pretrained weights, execute the user's CPU/GPU, process the user's corpus with NLI, or validate semantic accuracy.

The next actual run must show `effective_engine=LOCAL_NLI`, a nonempty verified model identity, and the one-sentence inference PASS. Its full-corpus receipt must also be checked for `PROPOSED_RULES_NLI_ERROR` / `NLI_RECORD_FAILED`, exact source-count reconciliation, and language coverage. Initialization fallback is disabled; the existing per-record failure reporting remains in force.

Under the current language assignments, only English-eligible records enter the neural path. Language-unverified records remain visible and do not become validated labels after a successful installation. Switching from RULES to LOCAL_NLI legitimately changes the semantic cache identity; existing raw YouTube/App evidence is reused. Keep ALLOW_MODEL_DOWNLOAD stable after a completed neural pass because the existing fingerprint includes that setting.

Upstream scope, collection gaps, source availability dates, review obligations, financial targets, and revenue/valuation conclusions remain as recorded in Sections 13–17. No new revenue model has been fitted and no prediction improvement or investment conclusion is established by this loader repair.

Implementation references: [Hugging Face download guide](https://huggingface.co/docs/huggingface_hub/guides/download), [cache layout and revision identities](https://huggingface.co/docs/huggingface_hub/en/guides/manage-cache), and [Transformers model loading](https://huggingface.co/docs/transformers/main_classes/model).


## 19. Local NLI execution verified; CUDA maintenance release — November 28, 2026

### 19.1 Actual CPU evidence superseding the pending preflight in Section 18

The user's new screenshot reports:

```text
Effective text engine: LOCAL_NLI
Model revision: bddf8c5411c34ac3565e16e04384fd68b2618dda
Revision source: HF_CACHE_SNAPSHOT
MODEL LOADING AND INFERENCE: PASS
```

This establishes that the repaired loader and one finite forward pass succeeded on the actual computer. The V3.1.3 implementation selects CPU. A second screenshot shows the full-corpus invocation still busy with:

```text
TEXT 1000/89086 | engine=LOCAL_NLI | cache reused=541 | new/changed=459
```

The last visible counter establishes at least 1,000 records visited. It is not a completed corpus export, and `new/changed` is not a count of successful neural inferences: language eligibility and record-level failures must be checked separately. There is no timestamped benchmark from which to infer a reliable remaining duration. The widget-display warning did not prevent the successful model forward pass.

The latest independently inspected **completed** text export remains Section 17's RULES run. No full-corpus neural completion, GPU execution, semantic validation, new revenue forecast, or improved predictive performance is claimed from these screenshots.

### 19.2 User request and maintained implementation

The user requested local GPU execution on an NVIDIA RTX 3070 Ti. Updated notebook: `notebooks/04_dxcm_joint_feature_pipeline_v3_1_full_scope.ipynb`, maintenance **3.1.4**, in the original `C:\Users\franklinpeng\Desktop\DXCM_Equity_Research` project. The accompanying English instructions are `M04_GPU_SETUP_3070Ti.md`.

- Default to `NLI_DEVICE="cuda"`, `TEXT_ENGINE="LOCAL_NLI"`, and a maximum `NLI_BATCH_SIZE=8`. CPU remains an explicit alternative. A requested GPU that cannot initialize stops without RULES fallback.
- Retain the actual successful model snapshot `bddf8c5411c34ac3565e16e04384fd68b2618dda`, public snapshot resolution, all-source chunking, hypotheses, threshold, language eligibility, product identities, and source-scope rules.
- Move both model parameters and every tokenizer input tensor to the same selected device. Use FP32 parameters/inference, autocast off, and TF32 off for the initial CUDA implementation. This is an execution policy, not a guarantee of bitwise CPU/GPU equality.
- Execute a real synthetic-pair forward pass on the selected device before corpus processing. Print the actual Python/Torch/CUDA build, model device and dtype, GPU identity/memory, immutable model identity, and PASS only after finite inference. Release the temporary model before the full corpus pass.
- On a CUDA memory failure, retry the same pending hypotheses with successively smaller batches, preserving order and retaining all records. Failure at one pair and other CUDA runtime failures stop the workflow. They bypass the ordinary record-specific `PROPOSED_RULES_NLI_ERROR` handler.
- Keep the configured batch maximum immutable. Record GPU/build/numerical policy in CUDA semantic identities; record mutable batch usage, completed inference counts, and memory retries separately in runtime metadata. Cache payloads record their execution batch sizes.
- Print progress every 25 completed records or after 30 seconds at the next record boundary, with device, elapsed time, neural-record count, and current batch limit. This is not a background heartbeat during a blocked forward pass.
- Preserve all individually committed cache entries on a normal interrupt. Release local model ownership after corpus completion or interruption. Completed input/financial/feature/export logic is unchanged.

### 19.3 Installation, cache continuity, and next receipt

The earlier installation instructions selected a CPU Torch wheel. Use the **same existing notebook environment**, verify its `sys.executable` and `sys.prefix`, normally interrupt the current job, and shut down its kernel before replacing Windows Torch binaries. The verified official Windows CPython 3.14 package path is:

```bat
python -m pip install --upgrade "torch==2.14.1+cu126" --index-url https://download.pytorch.org/whl/cu126
```

The actual currently installed Torch version has not been supplied. This command pins an available CUDA build; it does not claim to preserve an unknown existing base Torch version. Use a compatible NVIDIA driver, run a real CUDA tensor calculation, then require the notebook's actual-model CUDA preflight to pass. For this prebuilt inference package a separate CUDA Toolkit/cuDNN installation is unnecessary.

Changing the Torch build and device legitimately changes semantic cache identities. Keep the existing SQLite database and raw source files. Do not rename CPU cache keys to masquerade as GPU computation or promise that the first GPU pass will reuse CPU neural proposals. Later unchanged CUDA runs can reuse matching unexpired CUDA cache entries. This switch does not repeat YouTube/App source acquisition or authorize paid requests.

The next actual receipt should confirm CUDA device/dtype and finite inference first, followed by full text-count reconciliation, cache/new-processing counts, GPU runtime metadata, and record-level error/language coverage. Human review and semantic validation remain required. The GPU maintenance work does not change the registered 16-product competitive universe, original research window, source availability/expiry rules, financial targets, or frozen English V1 GitHub release.

### 19.4 Verification boundary

All 13 notebook code cells compile. Eight targeted offline tests pass using mocked Torch/devices: complete input-device transfer and FP32/inference context; ordered OOM retries; fatal single-pair/device failures; strict unavailable-CUDA behavior; immutable configured fingerprint; unchanged CPU manifest; preservation of prior SQLite commits; preflight cleanup; and cleanup when cache initialization fails. A separate real-pandas RULES fixture retains all three input records and reuses both nonempty cache entries on its second pass. Source adapters, scope contract, feature/financial construction, and export-cell source text are byte-identical to V3.1.3. These are implementation checks, not actual GPU execution or semantic validation.

Actual throughput, available VRAM, driver compatibility, and full-corpus behavior must be observed on the user's computer. No RTX 3070 Ti hardware benchmark or completed GPU corpus run was executed in the development workspace.

Implementation and installation references: [NVIDIA supported GPU capabilities](https://developer.nvidia.com/cuda/gpus), [official CUDA 12.6 Torch wheel index](https://download.pytorch.org/whl/cu126/torch/), [PyTorch CUDA and precision semantics](https://docs.pytorch.org/docs/2.14/notes/cuda.html), [NVIDIA corresponding driver table](https://docs.nvidia.com/cuda/archive/13.0.0/cuda-toolkit-release-notes/), and [PyTorch maintainer explanation of bundled CUDA runtime dependencies](https://discuss.pytorch.org/t/should-i-install-the-extra-cudatoolkit-and-cudnn/194528/2).


### 19.5 Actual CUDA installation and corpus execution — November 28, 2026

The user supplied an actual installation screenshot showing replacement of `torch 2.15.0+cpu` with `torch 2.14.1+cu126`, followed by a successful matrix calculation on `cuda:0`. The screenshot identifies the NVIDIA GeForce RTX 3070 Ti; the prior driver screenshot reports KMD 610.88, CUDA UMD 13.3 and 8,192 MiB total GPU memory. The retained temporary-directory cleanup warning did not prevent installation or the demonstrated CUDA calculation.

The original-project notebook reports maintenance 3.1.4, Python 3.14.6, pandas 3.0.3, explicit CUDA, and a maximum batch of eight. Its forecast origin is `2026-11-29T04:03:04.998276+00:00`, equivalent to November 28 at 23:03:04 America/New_York. The user ran all cells in order and supplied this actual corpus progress:

```text
TEXT START | records=89086 | engine=LOCAL_NLI | device=cuda:0 | batch_max=8
TEXT 25/89086 | engine=LOCAL_NLI | device=cuda:0 | cache reused=0 | new/changed=25 | new NLI completed=17 | elapsed=0.3 min | batch_limit=8
TEXT 50/89086 | engine=LOCAL_NLI | device=cuda:0 | cache reused=0 | new/changed=50 | new NLI completed=36 | elapsed=0.3 min | batch_limit=8
TEXT 75/89086 | engine=LOCAL_NLI | device=cuda:0 | cache reused=0 | new/changed=75 | new NLI completed=57 | elapsed=0.5 min | batch_limit=8
```

These counters establish actual CUDA corpus inference in progress, including at least 57 newly completed neural records. They do not establish completion of the remaining corpus, a precise completion-time forecast, independent semantic accuracy, or any new revenue-model result. The other processed records are not classified as failures merely because their count exceeds completed NLI records; language/task eligibility and the final issues table must be inspected. The previous completed RULES export remains the reviewed full-corpus receipt until a complete new export is supplied.

## 20. Project reset: investment purpose, current stage, and completion path

This section consolidates the existing objective and verified state. It does not introduce a new research universe, automatically adopt a forecast, or alter the notebook currently running on the user's computer.

### 20.1 The investment question and the two research stages

**Investment question:** Do the evidence support DXCM continuing to add users, retain them, and generate enough cash after acquisition, service and reinvestment costs to support its share price?

V1 establishes a reproducible financial and valuation baseline. V2 asks which operating assumptions the broader evidence supports, weakens or leaves unresolved, and whether eligible digital measurements improve a fair forward-revenue comparison. The intended result is an equity-research work sample with an explicit thesis, operating forecasts/scenarios, cash-flow consequences, valuation requirements, risks, and observable conditions that would change the view.

The actual delivered V1 includes separate US/international revenue paths, Bear/Base/Bull operating cases, gross margin and expense assumptions, service stress, capital expenditure, working capital, normalized economic FCFF, DCF, reverse DCF and sensitivities. It is not a fully linked three-statement forecast or an empirically calibrated investment-success probability. Its November 25 research snapshot and November 24 reference quote remain frozen; a new data-processing origin does not refresh them.

### 20.2 Verified status by workstream

| Workstream | Current verified state | Financial purpose / next handoff |
| --- | --- | --- |
| Business and financial baseline; 06/07 | Delivered English V1 and working native original-project financial chain | Define revenue, cost, reinvestment, cash-flow and valuation assumptions |
| Search measurement | 60-month target, 9,167 units, 3,521 with all 60 valid months | Attention, purchase/access/use and relative competitive indicators with their existing measurement limits |
| YouTube acquisition; 03f | Native database verified: 106,785 comments/replies, 23,340 added IDs, no removed old IDs or changed old bodies; 289/320 query groups exhausted | Use the verified incremental handoff; preserve actual timestamps and remaining acquisition gaps |
| Apple public reviews/metadata | 5,641 imported reviews in that same handoff | Product experience and reported actions; these are not download or active-user observations |
| Current 04 | Original CUDA export preserved; 3.1.5 maintenance delivered. Actual full 112,426-record REUSE_ONLY derivation verified; 20,140 records / 19,204 distinct neural tasks remain for the user GPU run | Complete incremental inference, review measurement, and assemble joint operating evidence; see Section 23 |
| Earlier 05 | Completed financial forecast experiment | Preserve financial-only comparisons and chronological evaluation |
| Earlier 05B | Completed curated-search incremental-value experiment, still experimental | Preserve same-row financial versus financial-plus-search comparisons |
| Historical app downloads/active use | Missing eligible historical panel | Evaluate exact provider coverage before any new acquisition; do not substitute review or rating counts |
| Amazon/accessory history | Not imported as a measured historical series | A separate potential persistence/adhesion/accessory-demand evidence family, with native units and source coverage |
| Renewed joint forecast and 08 financial adoption | Not yet completed for the expanded App/YouTube/NLI corpus | Translate qualified measurements into tested forecasts or explicitly conditional operating scenarios |

The 89,086 texts are evidence records, not 89,086 independent quarterly revenue targets. The earlier actual models contain 24 independent financial quarters. The registered competitive universe continues to include Abbott Libre/Lingo, Eversense E3/365 and Medtronic-related products; Stelo remains a Dexcom product and Omnipod retains its complementary ecosystem role. Company-wide peer revenue is not pooled as if each observation were comparable DXCM CGM revenue.

### 20.3 Two different uses of machine learning

The current local NLI step uses a pretrained text model to propose what a passage discusses: the product, first-person use, consideration versus completed switching, continued use versus stopping, access/compatibility, and unresolved versus resolved problems. The workflow combines rule proposals with eligible neural proposals. It does not train the language model on the company revenue labels and does not fit a new revenue model during 04.

The later forecasting task estimates a mapping from eligible dated operating/financial measurements to future US quarterly revenue. Existing comparisons already include a dynamic/state model, constrained spline GAM, restricted Bayesian shallow-tree model and Random Forest. Their coefficients, interactions and uncertainty must be assessed on matched information sets and chronological evaluation. A text-model score is not a forecast confidence level or an investment-success probability.

Full-corpus processing and review sampling serve different purposes. All eligible retrieved records remain in the processing inventory; a separately designed review sample checks product/action attribution and measurement errors. A model label such as STOPPED is a proposed text interpretation, not directly measured population churn. Feature denominators, duplicate authors/threads, platform selection and source timing remain material.

### 20.4 Correct statement of the earlier model result

The actual completed source runs reviewed again for this reset are `20261125T041659Z_m05_v2_e0196061_6d88` and `20261125T055405Z_m05b_v1_e6d2c5d9_1642`. Validation-project and synthetic runs are excluded from this statement.

In the primary 05B search experiment, adding search worsened MAE for all four models at the next-complete-quarter horizon over six common evaluation quarters. At the following-quarter horizon, Random Forest improved MAE from USD 15.299 million to USD 10.681 million over four common quarters, a 30.185% reduction, while its CRPS worsened by USD 3.573 million. None of the primary models improved both MAE and CRPS at either horizon. This is exploratory evidence from a small evaluation set, not a significance test or a stable all-purpose improvement claim.

Therefore, do not summarize the history as either "nothing ever improved" or "the multi-platform model succeeded." A precise statement is: **some model/horizon-specific point-error gains were observed, but stable incremental predictive value has not been established or adopted.**

05B's fitted digital block was curated search only. Its actual handoff explicitly records `social_app_download_effects_estimated=false`, `marketing_roi_estimated=false`, and `causal_search_revenue_effect_estimated=false`. App snapshots, YouTube snapshots and text proposals were not included in that fitted revenue experiment. The new expanded NLI corpus has not yet been tested in a renewed joint forecast. Q2/Q3 2026 were included in historical evaluations and have already been inspected; they cannot be relabeled as untouched tests. The retrieved search vintage remains exploratory retrospective evidence.

### 20.5 Joint operating interpretation and financial adoption

The intended unit of explanation is a joint operating mechanism. Attention and reported adoption must be interpreted with access, compatibility, internal migration, competitor alternatives, continued paid use and service burden. For example, growth in an upgraded product's app activity may coexist with migration from the company's older product; successful replacements may support continued use while also increasing service expense. These are possible mechanisms to evaluate, not findings already established by the current run.

US-qualified evidence first informs US assumptions. Global revenue then requires an explicit international path; profits and value additionally require net monetization, cost, tax and reinvestment assumptions. Marketing expense is a business input, not a sufficient revenue equation or an observed acquisition cost per incremental customer. Feature importance may describe dependence in a validated predictive model; it does not identify causal marketing return or a percentage contribution to revenue.

Evidence with valid historical availability can enter a prospective-style forecasting comparison. Current snapshots and retrospective text cohorts can support a separately labeled present operating assessment or sensitivity scenario, while retaining their date limits. An observation collected in November does not become a historical view-count snapshot in Q2 because the video was published then. Missing historical app or accessory series remain named gaps and must not be invented to complete a feature matrix.

### 20.6 Concrete next handoffs and completion criteria

1. **Completed 04 execution review.** Section 21 verifies the actual export, source reconciliation, CUDA receipt, failed-record accounting, language coverage and cache accounting. Preserve that parent run and the upstream partial-coverage status; proceed to the targeted semantic repair and review handoff.
2. **Check semantic measurement and construct the operating evidence pack.** Review high-impact product/action/negation/conditional cases; report measurement uncertainty; aggregate comparable product/platform/time groups with explicit denominators and actual availability. Continue unfinished permitted collection under the same registered frame.
3. **Declare the renewed experiment before scoring it.** Use the financial baseline, the existing search block, and only additional source blocks that satisfy the stated timing/measurement purpose. Preserve matched target periods and training information. Compare point-error and predictive-distribution behavior, block removal, stability and practically useful forecast revisions. Keep current-quarter nowcasts separate from next-complete-quarter forecasts.
4. **Complete the financial bridge in 08 with 06/07.** Document which evidence changes user-growth/use/migration assumptions, service or marketing burden, net monetization, margin or reinvestment. Distinguish fitted forecast revisions from analyst scenario sensitivities; carry their effects consistently into global profit, cash flow and conditional value.
5. **Deliver the V2 research case.** Present an investment thesis and decision conditions, a coherent financial model, a concise evidence/coverage appendix, an honest model comparison, and a reproducible English report. Specify what would change the assessment and what future observations would resolve the remaining uncertainty. Preserve the frozen V1 release until a separately reviewable V2 publication is ready.

The project can produce an actionable research assessment even when a particular digital family does not improve forecasting. Its contribution must be stated as evidence, a scenario constraint, a tested predictive gain, or an unresolved gap as appropriate. No arbitrary platform-weighted score, automated buying probability, new paid subscription, or immediate publication is authorized by this reset.

Sources for this checkpoint: the delivered [English V1 research report](https://chatgpt.com/library?file_id=libfile_4fd18b7b98748191a14fa9fb795601a2&account_id=personal); the actual 05/05B run manifests, model registries, financial handoffs and `M05B_Increment_Summary.csv` in the runs named above; Sections 16–19 of this master; and the user's newly supplied CUDA installation and corpus logs.


## 21. Completed CUDA corpus: actual export review — November 29, 2026

### 21.1 Actual receipt and completion decision

The user supplied `20261129T092346Z_m04_joint_v3_1_9e9be10f.rar`. Its actual run manifest reports `export_status=COMPLETE`, maintenance 3.1.4 and `LOCAL_NLI` on `cuda:0`, NVIDIA GeForce RTX 3070 Ti, FP32, Torch `2.14.1+cu126`, CUDA runtime 12.6. Model revision remains `bddf8c5411c34ac3565e16e04384fd68b2618dda`.

The run was exported at `2026-11-29T09:23:46.361257+00:00` (November 29, 04:23:46 America/New_York). Its frozen forecast origin is `2026-11-29T04:03:04.998276+00:00` (November 28, 23:03:04 America/New_York). These are distinct timestamps. The target quarters remain **2027Q1 and 2027Q2**.

Independent artifact checks establish:

- 37 extracted files, including the manifest; all 36 declared files match SHA256 and byte length; all 35 declared table/JSONL record counts match parsed logical rows.
- Exactly 89,086 input and label records, equal ID sets, no duplicated record IDs and no input/output text or content-hash mismatch.
- 298,099 events, no duplicated event IDs and no evidence-span/source-hash mismatch against the original text.
- Zero text-processing issue rows, zero recorded NLI error statuses and zero CUDA OOM retries.
- 18,234.844 seconds of text processing (5 hours, 3 minutes, 55 seconds), 356,212 completed batches and 2,770,576 completed hypothesis pairs.
- Zero platform requests, paid requests and revenue-model fits during 04.

**Decision:** accept the completed export and recorded GPU execution. Preserve this run. Technical acceptance does not approve the semantic labels or establish a new financial prediction.

### 21.2 Exact corpus, language and event accounting

| Outcome | YouTube | Apple App Store | Total |
| --- | ---: | ---: | ---: |
| NLI completed under English heuristic | 45,432 | 5,223 | 50,655 |
| Language-unverified/unsupported processing status | 38,003 | 418 | 38,421 |
| Empty text | 10 | 0 | 10 |
| **Total** | **83,445** | **5,641** | **89,086** |

Cache accounting is 0 hits + 89,076 nonempty misses + 10 empty records. The 38,421 processing-status group consists of 36,652 language-unverified texts and 1,769 nonempty no-language-content records. Ten further empty records produce 1,779 total `NO_LANGUAGE_CONTENT` language classifications. Actual inspection finds English texts omitted by the heuristic and a Polish text admitted by it. Do not call the 38,421 texts all foreign-language, or the 50,655 NLI admissions all verified-English.

Events comprise 241,637 RULES and 56,462 LOCAL_NLI proposals. Both engines intentionally contribute to the hybrid workflow. 24,238 records have at least one accepted neural event; inference can complete without an event exceeding the threshold. A record-level `engine=LOCAL_NLI` value identifies the workflow and does not establish NLI completion for every record. Use `processing_status` and the execution receipt.

The acceptance threshold remains 0.85 and the score is explicitly uncalibrated. Human-reviewed records, reviewed events and validation metrics remain zero/empty. This review is `AI_ASSISTED_AUDIT`, not a fabricated independent human validation result.

### 21.3 Actual semantic defects and their impact

The actual exported probability sample, challenge sample and targeted records identify these defects:

| Issue | Actual example | Consequence |
| --- | --- | --- |
| Broad completed-switch rule | “I moved to the thigh”; “I went to endo” | Placement changes and ordinary movement become product-switch proposals |
| Broad resolution rule | “This needs to be fixed” | An unresolved repair request becomes a resolution proposal |
| Incomplete negation normalization | “I don’t like the other one” | Curly-apostrophe negation can become asserted positive stance |
| Weak language eligibility | English Medicare question excluded; Polish text admitted | Missing relevant English inference and unsupported non-English inference |
| Incomplete product-generation aliases | “Libre 3+” attributed to Libre 3 | Rules and product-specific neural targets can use the wrong generation |
| Unsupported neural outcome | “replaced 10 sensors in 10 days” proposed as RESOLVED at 0.9696 | A high score does not verify resolution or an economic outcome |

The audit's candidate populations are 644 asserted RULES completed-switch events across 616 records; 235 asserted RULES resolution events across 232 records; and 228 asserted-positive rule events across 217 records selected by a curly-negation lexical-risk screen. Of 272 records matching explicit Libre 3+ text, 264 lack the corresponding Plus product ID; the equivalent Libre 2+ counts are 55 and 53. These are overlapping review/correction populations, **not error counts or corpus accuracy estimates**.

The product-attributed YouTube/G7 feature `f_f92cce0a665511a7750b`, `behavior_stage:COMPLETED_SWITCH|ASSERTED_EXPRESSION`, contains 54 proposed records with a denominator of 5,612 attributed records. Two confirmed false-switch cases (going to an endocrinologist and going out of town) contribute to the numerator. The feature remains `SEMANTIC_PROPOSAL` and `eligible_for_model=False`; it has not entered a fitted revenue model or valuation in this run. It is not an observed customer-switching rate.

The separate direction aggregation correctly requires completed AND asserted AND not negated AND not conditional for a completed-direction count. Preserve that safeguard. Maintain unknown product attribution where the text cannot identify an object; a video context is not automatic evidence that every statement refers to its focal product.

### 21.4 Feature, source and financial handoff

The actual export contains 29,767 source feature observations, 3,834 distinct feature definitions and 7,668 forecast-origin/target feature rows. There are **20 model-qualified forecast rows: ten financial features across two target horizons. All digital features remain unqualified.** This is a qualification state, not a fitted finding of no digital-revenue relationship.

| Family | Source rows | Distinct features |
| --- | ---: | ---: |
| Financial | 103 | 10 |
| Search | 13,600 | 680 |
| Search coverage | 13,600 | 680 |
| Video snapshots | 872 | 872 |
| Text semantics | 1,516 | 1,516 |
| Text coverage | 46 | 46 |
| App snapshots | 30 | 30 |

There are 24 US revenue-label quarters (2020Q4–2026Q3), 20 quarters overlapping the search window before lag/training restrictions, and seven global marketing-expense quarters. Five joint interaction specifications are registered but unfitted. The current app snapshots are ratings/rating counts for 15 apps. Historical downloads/active use and Amazon/accessory historical measurements remain absent.

The recorded prior RULES checkpoint had 29,643 observations and 3,710 features; the current difference is 124 additional semantic definitions. This comparison is based on that previously reviewed checkpoint, not a fresh file-level reread of the immediately preceding archive. It does not establish better accuracy. The source-text count and qualified financial-feature count are unchanged.

Source lineage remains YouTube `ebd2da6ad8c6410a8982` and Apple `20261128T030522930927Z_apple_full_scope`. All 42 master-scope rows match the governing scope. Seven source-table count checks match exactly; the additional Apple normalization row accounts for 5,779 input versions through selection into 5,641 unique native reviews.

The 04 export is complete while YouTube acquisition remains `PARTIAL_WITH_UNAVAILABLE_SOURCES`: 203/320 groups exhausted, stopped at the local daily search cap. Dedicated acquired query context remains absent for G6 Pro, Eversense E3, Omnipod 5 and Lingo; incidental mentions are not proof those dedicated groups were searched. Apple accessible registered feeds ended with remaining identity/history gaps. All 69 input warnings concern unknown vintage on duplicate App review versions, distinct from zero text-processing issues.

No duplicate feature keys, infinite values, invalid text numerator/denominator relations, future availability timestamps or expired retained feature rows were found. November 30 nominal monthly period ends denote current-month snapshot buckets, not complete November flows. Seven marketing observations omit `observed_at` but have explicit disclosure dates. YouTube audience geography remains unknown; US search-region or storefront status does not identify US users. Current counters and edited review text cannot be backdated into historical forecast information sets.

### 21.5 Preserve the five-hour computation during repair

The current cache combines RULES and accepted NLI events under a shared fingerprint. Changing a hashed rule dictionary or properly versioning the shared codebook can trigger a cache miss and repeat NLI. Changing hardcoded rule logic without changing identity risks reusing stale rule events. The ordinary modified Run All path therefore does not guarantee efficient rule-only repair.

The completed export contains enough information for a separate, versioned offline derivation: original source text and hashes, accepted neural events and scores, evidence spans, model revision and inference fingerprint. **No additional user cache upload is needed for this rule-only repair path.** Preserve the parent export, retain unchanged NLI events with original provenance, replace or qualify affected rule proposals, rebuild summaries/features and write explicit parent-event links plus the new rule/code identity. Record zero new neural calls when none were made. Do not overwrite the original CUDA result or relabel it as newly computed inference.

Only accepted neural scores were retained. Lowering the threshold cannot recover discarded scores. Newly eligible records, changed product-specific hypotheses, a new model/tokenizer, or changed source text require an explicit targeted inference queue. Product-alias repair may affect neural task construction; do not blindly relabel product-specific predictions. Rule correction alone does not justify a full five-hour rerun.

At this checkpoint, the offline repair is specified but **not yet executed**. No notebook, source export, cache, human-review label, financial forecast or valuation was changed by this review.

### 21.6 Next concrete research deliverable

Proceed with the semantic repair and reviewed operating-evidence pack using the completed corpus. Evaluate adoption/migration together with competitor alternatives, sustained use together with friction and resolution, and growth together with access and service burden. Carry those combined findings into the financial assumptions with explicit measurement limits; do not publish individual anecdotes or unvalidated proposal counts as investment conclusions.

Preserve the independent review sample and its grouping/sampling information. Diagnostic examples can guide repair but cannot serve as a newly untouched validation holdout after tuning. Do not mark AI-assisted labels HUMAN_REVIEWED or report a corpus accuracy score from targeted examples. Continue the unaffected 06/07 financial analysis and retain prior 05/05B results while missing historical inputs and upstream acquisition gaps are addressed.

The next revenue experiment must declare its information set, target horizons and matched comparison before evaluation. No new App/YouTube/text predictive gain, calibrated investment probability, marketing ROI or revised valuation has been established by this 04 export.

Review artifacts: `M04_GPU_Run_Review_20261129.md` and `M04_Semantic_Audit_Cases_20261129.json`. Primary evidence: the actual supplied archive's run manifest, source reconciliation, JSONL source/label/event records, review samples, feature panels, financial coverage and source coverage tables. Original archive: [completed M04 GPU export](https://chatgpt.com/library?file_id=libfile_1d85fe79dbd08191af399851a427c303&account_id=personal).


## 22. Subsequent 03f acquisition update — November 29, 2026

**Historical checkpoint:** This section records the review before the native database arrived. The user subsequently supplied it; Section 23 supersedes the missing-file and unverified-delta statements below. Other source-coverage qualifications remain applicable.

### 22.1 Actual supplied evidence and verification boundary

The user supplied the new `manifest.json`, `youtube_observations(2).json` and `03F_YouTube_Catalog(8).html`, following the completed 04 review. The current source run is `fdcc1edc22af48b5864e`, generated at `2026-11-29T18:39:10.181183+00:00` (November 29 at 13:39:10 America/New_York), maintenance 03F.4.0.1.

The manifest explicitly parents the preceding source run `ebd2da6ad8c6410a8982`. The master contract, registry/crosswalk/hash, intended companies/products/apps, 60-month publication window, source V5/V4 identities, acquisition generation and plan are unchanged. This is a continuation of the same registered source frame.

Both supplied payload hashes match the external manifest: video observations SHA256 `dcbf4ae7d9e5695a9777e8ec2ca2e73c17c624cd29fd17b08a9874d06f81e53f`; HTML SHA256 `549ae62c903138ccf3f8b0cae90fd8f83db66ecf8ae1ef32dba41effedb5fdeb`. The HTML's embedded manifest agrees on all fields present in it. These are consistency checks, not an independent signature of the manifest.

Direct inspection of the video JSON verifies 6,208 distinct returned video IDs and nine distinct unavailable IDs, with no overlap or duplicates. Their total reconciles to 6,217 candidates. Counter and timestamp checks found no invalid/nonfinite/negative/nonintegral numeric counts or timestamp-order violations. Missing counters remain missing: 673 videos have no like count and 986 have no comment count. Do not replace those values with zero.

All 6,208 returned observations retain `video_product_relationship=NOT_VERIFIED`. A source measurement-eligibility flag does not validate product relevance or forecasting suitability.

**The new `youtube_catalog.sqlite` was not supplied.** Comment counts below are the source receipt's declared counts, cross-referenced to report coverage. Native comment identities, complete bodies, edits/deletions, rejection details, table integrity and the precise new/unchanged inference queue cannot yet be verified. The JSON contains video-level observations; the HTML has coverage and presentation tables, not the complete comment-body/version inventory.

### 22.2 Net expansion relative to the source already imported by 04

| Metric | Prior reviewed source | New source receipt | Net change |
| --- | ---: | ---: | ---: |
| Registered product-quarter groups | 320 | 320 | 0 |
| Source-exhausted query groups | 203 | 289 | +86 |
| Unique video candidates | 5,654 | 6,217 | +563 |
| Videos with metadata | 5,645 | 6,208 | +563 |
| Candidate memberships | 8,082 | 8,890 | +808 |
| Comments and replies | 83,445 | 106,785 | +23,340 |
| Top-level comments | 68,226 | 81,514 | +13,288 |
| Replies | 15,219 | 25,271 | +10,052 |
| Recorded comment versions | 90,045 | 113,394 | +23,349 |
| Rejected comment rows | 230 | 540 | +310 |

The declared arithmetic reconciles: 81,514 top-level comments + 25,271 replies = 106,785 texts. The 23,340 difference is a **net inventory-count increase**, not a verified list of exactly 23,340 new native IDs. The migration receipt also records 29 expired legacy rows omitted, without this review assigning those rows to comments. Exact retained, changed, added and removed native records require the database.

The receipt records 13,801 cache hits, reuse of 5,645 prior video observations and 1,886 prior channel observations. These show reuse in the source workflow; they do not establish that every retained comment body is unchanged. No paid requests, DataForSEO requests or model fits are recorded in this 03f run.

### 22.3 Remaining acquisition work and repaired scope gaps

Search coverage consists of 289 source-exhausted groups and 31 paused at `LOCAL_RUN_SEARCH_CAP`. Of the paused groups, 19 have started and 12 are unstarted 2021Q4 groups. The 308 dated coverage rows therefore reconcile as 289 exhausted + 19 started/paused; the 12 undated rows are status placeholders, not dated observations.

Comment and reply acquisition must be assessed separately:

| Coverage layer | Source-exhausted | Unavailable | Temporarily paused |
| --- | ---: | ---: | ---: |
| Top-level comments, 6,208 video frames | 4,798 | 1,229 with comments disabled | 181 at other-request cap |
| Replies, 81,514 parent-comment frames | 71,342 | 0 reported in this table | 10,172 at other-request cap |

The exhausted top-level count includes 98 frames with rejected items; the exhausted reply count includes 146 frames with rejected items. Of the exhausted reply frames, 56,279 report zero replies from the API. The 10,172 paused parent frames are **not a count of 10,172 missing replies**. Rejection and unavailable-source states must remain distinct from ordinary exhaustion and temporary stops.

Both configured request maxima were reached: 90 search requests and 8,000 other requests. The top-level stop reason names the search limit, while comment/reply coverage also shows the other-request limit. The run remains `RESUMABLE_PARTIAL`, `TEMPORARY_RUN_STOP` and `PARTIAL_WITH_UNAVAILABLE_SOURCES`. An immediate rerun is not guaranteed to progress because local daily caps also apply. No automatic cap increase, quota reset or new paid acquisition is implied by this review.

The previous lack of dedicated acquired context for four registered products is no longer the current status:

| Product | Dated query groups | Source-exhausted groups | Candidate memberships |
| --- | ---: | ---: | ---: |
| Dexcom G6 Pro | 20/20 | 20/20 | 3 |
| Eversense E3 | 19/20 | 19/20 | 46 |
| Omnipod 5 | 19/20 | 16/20 | 479 |
| Abbott Lingo | 19/20 | 19/20 | 107 |

These are actual query-frame observations. They do not establish distinct users, verified product relevance, market demand, or exhaustive public history. Remaining group counts are uneven: G7 has 9/20 exhausted groups, so aggregate 289/320 progress should not be read as uniform coverage of every product. Top 50 remains a presentation-only view; it does not cap the primary corpus.

### 22.4 Preserve timing and the completed 04 snapshot

The preceding 04 forecast origin was `2026-11-29T04:03:04.998276+00:00`. In the new video JSON, 5,645 observations are available at or before that origin and 563 become available afterwards, between `2026-11-29T18:02:19.476747+00:00` and `2026-11-29T18:02:25.759054+00:00`. All precede the current 03f export time.

The retained 5,645 observation timestamps fall on November 27–28. They are not newly remeasured counters. Incorporating the 563 later observations requires a new explicit forward as-of; do not backdate them into the frozen 04 snapshot. No new 04 forecast origin, model fit or revenue result has been created by this source review.

The completed 04 remains the 89,086-record run in Section 21, including 83,445 YouTube records and 5,641 Apple reviews. The larger 03f receipt does not automatically replace its input inventory or indicate that new comments already received NLI. Current App download/active-use history and Amazon accessory history remain the separately recorded gaps.

### 22.5 Handoff requested at that checkpoint — now fulfilled

Only the following new file is needed to complete source-level reconciliation:

```text
C:\Users\franklinpeng\Desktop\DXCM_Equity_Research\data\youtube_working\module03f\current\youtube_catalog.sqlite
```

The manifest already supplied declares database SHA256 `e8650adf811d5b91c9a124d9991573741b1bb488f8ff756895e531fdc18e5fb9`. The user can compress this database alone. The prior full GPU 04 export is already available; a repeat upload of that export or the API cache is unnecessary.

After the database arrives, verify it against this manifest, compare native IDs and content/context hashes against the completed 04 inventory, and derive the exact reused, rule-only-repaired and incremental-inference sets. Preserve the Section 21 offline-repair design and original neural provenance. Continue building the combined operating-evidence pack while respecting acquisition and semantic limits; do not start a new text-augmented revenue fit solely because the source count increased.

Sources: [new 03f manifest](https://chatgpt.com/library?file_id=libfile_f116418f5a208191890b7e5c1dbd70f0&account_id=personal), [native video observations](https://chatgpt.com/library?file_id=libfile_9a8e650a7c4c81919dbcb1fd13b5afe3&account_id=personal), [coverage report](https://chatgpt.com/library?file_id=libfile_409abce7cdb4819193f02f8d898aeaea&account_id=personal), and the preceding source manifest embedded in the accepted Section 21 M04 export. HTML was parsed as data without executing page content. This review did not call acquisition APIs or modify notebooks, source files, caches or model outputs.

## 23. Native reconciliation and incremental 04 maintenance — November 29, 2026

### 23.1 Source-level verification is complete

The user supplied the native `youtube_catalog.sqlite` for source run `fdcc1edc22af48b5864e`. Its SHA-256 is `e8650adf811d5b91c9a124d9991573741b1bb488f8ff756895e531fdc18e5fb9` and size is 164,761,600 bytes. It matches the external manifest, returns `ok` for SQLite integrity checks, and matches all 16 declared table counts. Checked key uniqueness and native referential joins have no violations. The Section 22 native-file request is fulfilled.

The comparison against accepted 04 run `20261129T092346Z_m04_joint_v3_1_9e9be10f` now verifies exactly 23,340 added native YouTube IDs, zero removed IDs, and zero changed retained bodies. Of the 83,445 prior records, 76,397 have unchanged body and cache context; 7,048 have unchanged body and changed `product_context` only. Query memberships do not enter the old body-only neural task.

The current source remains 106,785 YouTube texts: 81,514 top-level comments and 25,271 replies. Combined with the preserved 5,641 prior Apple inputs, the offline reconciliation inventory contains 112,426 records. This comparison does not claim that Apple acquisition was rerun or that new YouTube rows already received neural inference.

### 23.2 Exact incremental task plan

| Action on the actual 112,426-record inventory | Records |
| --- | ---: |
| Reuse a completed parent neural task | 49,571 |
| Needs new neural inference | 20,140 |
| Rules-only, language not currently NLI eligible | 42,704 |
| Empty body | 11 |

The queue represents 19,204 distinct neural tasks. The 49,571 reusable current records include 49,348 existing inventory IDs and 223 new IDs with exactly matching parent body/task. Pending records comprise 13,958 new IDs and 6,182 old IDs: 5,894 newly language-eligible old records plus 288 changed old product-target tasks. Across old and new records, 312 product-sensitive records require inference. There are 4,980 context-only changed records whose neural inference remains reusable after applying the revised eligibility/task rules.

The displayed user-machine plan remains authoritative if sources, cache contents or eligibility dates have changed. No guarantee of a fixed runtime follows from a record count.

### 23.3 Implemented maintenance and preservation rules

The maintained notebook remains named `04_dxcm_joint_feature_pipeline_v3_1_full_scope.ipynb` and now identifies itself as 3.1.5. It runs in the original Windows project. It verifies the exact completed 3.1.4 parent and retains an isolated original task definition. Missing or inconsistent parents stop before GPU processing; they do not trigger an unannounced full recomputation.

The rule repair addresses product-transition direction/completion, requested versus achieved resolution, typographic-apostrophe negation, Libre 2+/3+ aliases and observed language-screening errors. Unsupported or ambiguous languages remain explicit. Raw neural entailment scores are preserved separately from derived resolution qualifications. Hypothesis sentences and segmentation remain frozen; changed product tasks are requeued. The current threshold remains an uncalibrated acceptance threshold, not an 85% accuracy statement.

The separate incremental cache `m04_neural_tasks_v315.sqlite` stores raw completed neural tasks before postprocessing, commits per task and retains source expiry. A completed task with zero accepted events is reusable. Source eligibility, strict expiry and actual availability checks precede reuse. New neural execution has a unique session identity. Unknown parent per-record computation times remain unknown, with the parent export timestamp recorded separately.

`INCREMENTAL` is the default. `REUSE_ONLY` is diagnostic and does not load a model. Pending or failed neural records result in `PARTIAL_INFERENCE` and preserve `latest_completed.json`. Only a completed requested queue can advance that pointer; acquisition completeness and semantic validation are still separate. Previously inspected source groups are assigned to development rather than a newly claimed untouched holdout. No artificial human labels were created.

### 23.4 Actual execution and validation boundary

The entire actual 112,426-record inventory completed an offline REUSE_ONLY derivation. It produced 112,426 record-state rows and 350,968 proposal events, reused 49,571 neural record results, and retained 20,140 pending neural records with 0 neural errors. It loaded no model, computed no new neural tasks, fitted no revenue model and created no human reviews. The resolution guard qualified 1 retained neural proposals without changing their original scores.

The 350,968 derived events consist of 296,205 rule proposals and 54,763 retained neural events. Every retained neural event reconciles to its original source ID, score, body hash and source-record provenance with zero mismatches. The review-history guard demoted 26 previously inspected holdout assignments, leaving five unreviewed holdout groups. These counts are actual offline outputs, not GPU work performed on new records.

Implementation verification includes 16 rule regression tests, eight full-source diagnostic records behind nine events, focused cache/expiry/availability/resumption tests, 11 assembled-notebook integration checks, and six export acceptance cases. The export fixtures verified all 39 declared output hashes/byte counts and exact evidence/score preservation. The implementation also fixes inconsistent same-second export identities. All 17 executable notebook cells compile. Downstream feature checks show that derived/pending/error text proposals remain unapproved for revenue-model training.

These are implementation and actual-data integration checks. They do not establish corpus semantic accuracy, complete acquisition, future forecast improvement or a completed new Windows GPU pass. The user's new incremental NLI execution remains the next action.

### 23.5 Timing, remaining gaps and next substantive deliverable

The native audit finds 23,349 current comments available after the old 04 origin: 23,340 new IDs and nine refreshed retained rows. A new actual-run origin is therefore required. The maintained default remains `FORECAST_ORIGIN=None`; the financial target convention remains the next complete quarter and the following quarter. Do not backdate current evidence into the already seen 2026Q2/Q3 outcomes.

Timestamp lineage has a documented qualification: 109 retained rows changed observation/availability/expiry metadata; 105 committed current rows carry older observation timestamps than a saved native version, with unchanged text and like counts. The notebook preserves the committed source, rather than silently repairing the acquisition database. The aggregate 29-row legacy-omission counter is not a count of removed comments.

The source remains partial at 289/320 exhausted query groups, with separate comment/reply pauses, unavailable comments and rejected rows. Exact product relevance still requires measurement review. Historical app downloads/active use and measured Amazon accessory history remain named gaps. Stelo remains in the Dexcom cohort; Abbott Libre/Lingo, Eversense E3/365, Medtronic-related CGM and complementary Omnipod remain in the master universe.

Run the maintained notebook once on the current source snapshot with the existing CUDA environment. Return `M04_Run_Manifest.json`, `M04_Joint_Input_Report.html`, `M04_NLI_Reuse_Summary.csv`, `M04_Text_Issues.csv` and `M04_Neural_Qualification_Audit.csv` from the new directory. No repeat upload of the prior database or completed parent export is required for that receipt check. Keep the generated probability/challenge review frames and human-review template for the independent review step.

The next research handoff combines adoption/continuation, migration, unresolved friction/resolution and competition into explicit operating implications for revenue durability, service cost and reinvestment. Any new 05 comparison and 08 financial assumption adoption must use the verified dated handoff and preserve the baseline. There is no new financial forecast result, model-improvement claim or updated share-price estimate in this maintenance checkpoint.

### 23.6 Sources and delivered identities

- [Current 03f native database](https://chatgpt.com/library?file_id=libfile_fb1e1cdcec2881918fac92f4f654db53&account_id=personal).
- [Current 03f source manifest](https://chatgpt.com/library?file_id=libfile_f116418f5a208191890b7e5c1dbd70f0&account_id=personal).
- [Accepted original 04 CUDA export](https://chatgpt.com/library?file_id=libfile_1d85fe79dbd08191af399851a427c303&account_id=personal).
- [Maintained 04 notebook](https://chatgpt.com/library?file_id=libfile_2df5c59330d881918000700acebe83ee&account_id=personal).

The English `M04_INCREMENTAL_RUN_GUIDE.md` records the native audit, exact plan, validation boundary, configuration, paths and next receipt files. Notebook SHA-256: `815837f8dd54bb073e90c91459103f8aa39cc4e89394f08333e8b53ea2250521`. The original source files, completed 3.1.4 export, prior caches and frozen V1 remain unchanged.

## 24. Parallel historical-data and joint-model preparation — November 29, 2026

### 24.1 Current task and execution boundary

While the user runs 04 on CUDA, the user requested two parallel preparation tracks: historical App downloads/active use and Amazon/accessory history; and a new 05 combining search, YouTube and Apple evidence while retaining the four previous model families. The new Windows incremental GPU completion receipt has not yet been supplied. Do not replace that missing receipt with an older actual run or synthetic fixture.

The preparation is now implemented in two self-contained English notebooks for the original project:

- `notebooks/03g_app_accessory_history_prep_v1.ipynb`.
- `notebooks/05_dxcm_multisource_forecast_v3.ipynb`.

Default mode is PREPARE. Both execute without GPU/model-host requests or source acquisition. 03g additionally imports actual locally supplied provider responses with receipt/hash checks. This release does not execute vendor acquisitions, contact suppliers, purchase subscriptions or change the running 04. The GitHub English V1 release, original 05/05B results and financial valuation case remain preserved.

### 24.2 App and accessory acquisition preparation

The historical target remains US-primary October 2021–September 2026. App preparation preserves all 18 registered entries and creates 36 app/metric requests and 2,160 requested app × metric × month cells for download estimates and MAU. These counts describe requested coverage, not acquired observations or independent training outcomes. Appfigures provider IDs must be mapped from actual source metadata, not substituted with Apple IDs. Shared apps remain one series. OTC, legacy, caregiver/reporting and complementary roles remain distinct.

Appfigures is the first concrete download-estimate adapter. Sensor Tower is the preferred combined download/active-use and point-in-time coverage inquiry. Similarweb's documented 37-month active-user route is a possible shorter-period supplement, not a complete 60-month solution. Exact CGM-app coverage, current account prices, device definitions and applicable research/publication rights remain unverified. No history was purchased or acquired in this turn. App-store reviews are still not downloads or active users.

Accessory preparation preserves the exact 16-product registry hash and creates 32 alias discovery contexts, including family contexts that have no invented exact-product assignment. Keepa is the first historical-coverage candidate. The prepared stored-history request uses `update=-1`, `history=1`, `rating=1` and `historical-variations=1`. The documented conditional product cost is at most three tokens per requested ASIN before discovery, not a verified dollar quote. No actual ASIN discovery or history retrieval occurred.

The accessory importer retains price, category rank, rating count, written-review count and rounded rolling purchase badges as different units. It preserves variation identity, retrieval time, raw-file hashes and the February 23, 2026 NEW-price definition change. It does not convert rank/badges to exact units or patients, sum overlapping rolling badges, backdate current compatibility, or treat shared listings as exclusive product sales. Initial 5,760 product × metric-family × month gap cells are a coverage scaffold, not acquired data.

All 03g imports remain model-ineligible at preparation stage. Missing, suppressed and omitted values remain different from returned numeric zero. Daily download aggregation needs complete consistent dates; MAU is not summed into unique quarterly users. Exact provider schemas, quote requests and source references are in the English acquisition specifications.

### 24.3 Model continuity and deliberate changes

The actual prior four numerical engines were inspected and preserved byte-for-byte:

1. Bayesian shrinkage regression with an AR1 residual state and augmented Kalman filtering.
2. A low-rank spline GAM with shrinkage and at most one orthogonalized interaction.
3. The custom restricted BART implementation: Bayesian sum of 12 weak trees, depth at most two, finite normalized tree prior and two posterior chains.
4. The existing shallow Random Forest, with separately modeled future residual noise.

Elastic Net is the fifth challenger. Its penalty selection uses chronological validation inside training only; preprocessing is fitted again in each inner fold. It is a regularization comparator, not a replacement for the nonlinear models.

The financial target and anchor are unchanged. For origin `o` and target `t`, `r_t = log(R_US_t / R_US_t_minus4) - a_o`; `a_o` is the median of up to four recent disclosed US log-YoY observations. Revenue is `R_US_t_minus4 * exp(a_o) * exp(r_t)`, using the model's expected exponentiated residual for the dollar mean. Each example uses its own-origin financial disclosures.

The expanded source recipe uses two disclosed financial growth inputs and one training-derived component per search/YouTube/Apple family. The declared primary interaction is search × Apple. The RF retains its shallow permitted interactions; its additive no-interaction comparator changes depth and is labeled accordingly. The source factors are not hand-weighted investment scores, patients or latent measured users.

The v3 search representation is deliberately changed to asinh-transformed measurements plus fold-local PCA without prior 05B seasonal centering. Preserve the previous measurements and financial target, but do not describe this as an exact rerun of the previous search specification or directly compare old/new headline scores as a controlled source-only change. Within v3, source additions/removals use identical outcomes, financial anchors, origins and matched training rows.

The primary native candidate recipe is explicit: search purchase/use/competitive changes; YouTube retrieved-comment publication counts, reply share and distinct commented-video counts; and Apple patient/OTC/legacy patient review-version counts and ratings. It does not call these quarterly video views, downloads, users or churn. Current cumulative video statistics and 04 unvalidated semantic proposals remain in their dated context inventory; unvalidated proposals are excluded from the default fitted recipe. Qualified experience/history additions require a separately declared specification.

### 24.4 Evaluation, scope and source-purpose conditions

The experiment implements financial-only, each source added separately, all three sources together, each source removed, and no-interaction comparisons for all five models. It retains the original anchor. Metrics include MAE, RMSE, WAPE, bias, CRPS and 80% interval coverage/width, with same-quarter paired differences and leave-one-evaluation-quarter sensitivity. Feature removal measures conditional predictive dependence, not causal marketing effectiveness. There is no automatic winner, ensemble, buy probability or valuation adoption.

The 2026Q2/Q3 outcomes remain previously seen. At the November 2026 freeze, next complete quarter/following quarter targets are 2027Q1/2027Q2. The historical API window does not create additional independent revenue quarters. Full acquired corpus size does not turn individual comments into revenue labels.

Three distinct conditions remain separate: source-purpose eligibility, information availability and semantic qualification. FIT_RETROSPECTIVE preserves the later actual availability of current selected cohorts; it is exploratory and cannot establish historical deployability. FIT_POINT_IN_TIME requires evidence of actual own-origin availability. An assumed 45-day alignment is not proof of historical release times.

Current official YouTube API developer policy III.E.4.h restricts derived metrics, and the additional derived-metrics policy requires an applicable accepted analytics use. Examples include sentiment and channel financial projections; they do not themselves establish authorization for this account's issuer-revenue forecasting use. No applicable permission or independently licensed alternative evidence was supplied in this turn. Preserve the existing source-use pending status. PREPARE can audit source metadata, but it does not create a fitted YouTube block merely because 04 completes. A local status flag is not a grant of platform rights. Apple purpose status is also preserved pending a supported task-specific basis. This is a specific source condition, not an inferred prohibition on all financial research or a request for generic user reconfirmation.

The adapter requires a complete 3.1.5+ LOCAL_NLI export, matching registry hash and file integrity. It fixes the patient-role mismatch (`PATIENT_OTC`, `PATIENT_LEGACY`), assigns current Apple review versions to their update dates, checks source expiry against actual processing time, rejects denied retrospective imports, and retains a single consistent matched training ledger. It cannot revive expired material by replaying an old forecast origin. Older RULES/partial exports cannot silently replace the requested neural handoff.

### 24.5 Verification and next actions

Seven focused automated suites passed 67 checks in total: App adapter 10, accessory adapter 12, 03g notebook integration 8, model adapter 8, experiment runner 9, input pipeline 15 and 05 notebook integration 5. These are implementation checks using synthetic data and isolated temporary project roots, not evidence of semantic accuracy or improved real forecasts. Both notebook PREPARE flows executed with network access disabled. The five model families also ran on synthetic data; no actual-company model was fitted.

A separate read-only compatibility check verified the dated older 04 run `20261128T054138Z_m04_joint_v3_1_8efda746` (36 declared files) and the actual completed 05B handoff. It read metadata for source audit and derived zero native model metrics because source-purpose status was not promoted. This check is not the new GPU run. It confirms parser compatibility only.

Immediate sequence: run 03g PREPARE in the original project; allow 04 to complete; then run 05 v3 PREPARE to obtain its exact source and task readiness report. Review the actual completed 04 receipt and resolve the named source/history conditions before an enabled joint fit. Acquire App/accessory history only after exact coverage and current cash quotes are concrete. No repeat 03f acquisition is required merely to run either preparation notebook.

The complete English rationale is `docs/DXCM_V2_DATA_AND_MODEL_PREPARATION.md`; the package also contains provider specifications, model continuity, empty templates and verification receipts. There is still no new app-download/MAU history, measured accessory history, empirically improved revenue forecast or updated share-price result at this checkpoint.

### 24.6 Official references for this decision

- [Appfigures estimates](https://docs.appfigures.com/reference/estimates/) and [public API credits/use conditions](https://help.appfigures.com/en/article/appfigures-api-cli-and-mcp-access-limits-and-public-data-1seiibo/).
- [Sensor Tower investor data and point-in-time delivery](https://sensortower.com/solutions/finance).
- [Similarweb iOS active-user history](https://developers.similarweb.com/reference/apps-active-users-ios).
- [Keepa product request](https://keepa.com/api-docs/product.html) and [historical product fields](https://keepa.com/api-docs/product-object.html).
- [Scikit-learn training-only preprocessing](https://scikit-learn.org/stable/common_pitfalls.html) and [Elastic Net objective](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.ElasticNet.html).
- [YouTube developer policies](https://developers.google.com/youtube/terms/developer-policies) and [conditional derived-metrics policy](https://developers.google.com/youtube/terms/derived-metrics-policy).


## 25. Completed 04 audit and corrected 05 preparation — November 29, 2026

### 25.1 Actual new completion supersedes the pending-run statement

The user supplied `20261129T222523Z_m04_joint_v3_1_85e123f8.rar`, together with executed HTML outputs from 03g and 05. The 04 archive contains a completed export whose actual maintenance is **3.1.4**, recorded in `config.IO_HOTFIX_VERSION`; no top-level maintenance version is present. Its exact-byte manifest SHA-256 is `6bc4da2b2692263cad3808c84525e1ddf50cf89c146e8b919c775f3e7843c1f4`.

All 36 declared files passed byte-count and SHA-256 verification. A separate streamed audit reconciled 112,426 unique input IDs to 112,426 unique label IDs, with no missing/orphan/duplicate IDs, source/body-hash discrepancies, length/platform/run mismatches, or pending/error processing states. All 363,732 event IDs are unique, reference valid source records, and have exact in-bounds evidence spans. These are technical integrity findings, not human semantic validation.

The source inventory contains 106,785 YouTube texts and 5,641 Apple reviews. Cache accounting is 82,029 reused plus 30,386 new/changed nonempty records plus 11 empty records. The run records 18,002 new completed NLI records, 999,024 hypothesis pairs, CUDA device 0 on an RTX 3070 Ti, runtime CUDA 12.6, and zero OOM retries. Recorded text-processing time is 4,576.582 seconds; it is not an inferred total notebook wall time.

Processing states are 63,547 `PROPOSED_FULL_TEXT`, 48,868 `PROPOSED_LANGUAGE_UNVERIFIED`, and 11 `EMPTY_TEXT`. Existing events include 296,703 rule proposals and 67,029 retained NLI proposals. All retained neural scores meet 0.85 and are finite; they remain uncalibrated scores. Every text remains an unreviewed proposal, and no new independent review or semantic approval occurred.

This completion replaces the earlier statement that no new Windows CUDA receipt had been supplied. It does **not** establish that the separately delivered 3.1.5 rule repair or incremental task definition was used. Preserve both histories; do not relabel this archive as 3.1.5 or discard its completed inference merely because a later repair exists.

### 25.2 Scope, coverage and outcome history

The source run remains YouTube `fdcc1edc22af48b5864e` and Apple `20261128T030522930927Z_apple_full_scope`. The scope hash matches the same five companies, sixteen product entities and eighteen registered App entries. It does not replace Eversense/Libre/Medtronic with Stelo or restrict the corpus to Top 50 videos.

YouTube collection remains partial: 289 of 320 search groups exhausted, 31 paused at the search execution cap; 181 video-comment frames and 10,172 reply-parent frames paused at the other-request cap. The 1,229 disabled-comment sources remain unavailable. Paused parent-frame counts are not missing-comment counts. Public-feed/search exhaustion does not prove lifetime completeness. No automatic cap change or blanket rerun is justified by a completed 04 pass.

There are 24 unique US revenue quarters, 2020Q4–2026Q3; the 24 global and international revenue quarters reconcile separately. Marketing-expense coverage remains seven quarters. This audit reconciles the supplied financial ledger and does not freshly verify the underlying public disclosures. More texts do not add independent quarterly outcomes.

At the actual November 29 origin, the next-complete-quarter targets remain 2027Q1 and 2027Q2. The supplied 04 forecast-origin panel has 8,220 rows: 20 financial rows eligible and 8,200 nonfinancial rows retaining `SOURCE_USE_PENDING`. Human-reviewed records, reviewed label events and validation-metric rows remain zero. The 120-row probability frame and 50-row challenge frame are review preparation only. Prior reviewed-group/holdout history must remain in any subsequent repair or review.

### 25.3 Supplied 03g and 05 executions

03g completed all eight code cells in PREPARE, with 18 apps, 16 products, 60 target months and 2,160 requested app/metric/month cells. It resolved zero provider IDs and zero accessory ASINs, imported zero App history records and zero accessory events, and made zero source/paid requests. This is the expected planning result, not new historical data. Do not ask the user to repeat empty PREPARE runs as a substitute for obtaining actual provider coverage or resolving identities.

The original 05 completed twelve code cells but selected no 04 run, because our adapter required 3.1.5+. Its exported status was `WAITING_FOR_COMPLETED_M04_3_1_5` with zero tasks and fits. The actual 04 was generated at 22:25:23 UTC and the 05 export at 22:46:04 UTC; 05 did not simply run before 04 finished. This was our compatibility/diagnostic defect, not a user execution error or evidence that models found no predictive signal.

The supplied HTML establishes displayed execution receipts. The complete 03g/05 output directories were not uploaded, so their individual file hashes were not independently verified.

### 25.4 Delivered 05 v3.0.1 correction and actual verification

The self-contained `05_dxcm_multisource_forecast_v3.ipynb` now accepts a complete, hash/schema/scope-verified 3.1.4 LOCAL_NLI export for **PREPARE metadata and financial readiness only**. It streams the actual label execution states before accepting legacy completion. The real version is recorded as `LEGACY_3_1_4_RULE_REPAIR_PENDING`; semantic/source statuses remain unchanged. Older RULES, partial, corrupt, mismatched-scope, pending or failed handoffs are not silently accepted.

The discovery table names every discovered folder, recorded version, engine, export state, selection decision and exact rejection reason. Verification errors display the attached discovery table. Native Apple/YouTube feature derivation and external history promotion stay disabled for this legacy bridge, even if a purpose file is supplied. FIT requires the maintained handoff and the existing independent source/time conditions. Changing CFG to FIT after legacy PREPARE is also blocked in the runner. No numerical model engine or financial anchor changed.

The final assembled notebook was executed against this actual 04 archive and the verified prior 05B search export, with network and actual-company fitting disabled. All twelve code cells completed. It verified 112,426 label records, read 24 independent revenue quarters, and reused 60 search-feature observations (three features over twenty quarters). It derived zero new native Apple/YouTube model features, formed zero eligible full-joint/PIT tasks, fitted zero company models, and exported 32 files whose declared hashes/bytes all passed. The final run records `PREPARED_NO_NEW_REVENUE_FIT`, with specific pending source and legacy-repair conditions.

Twenty focused offline handoff checks and six assembled-notebook checks passed. This validation used Linux Python 3.12.14 and pandas 2.2.3. It is actual-data integration plus implementation testing, not a claim that the updated notebook has already executed in the user's Windows Jupyter session. The completed input export was not modified.

### 25.5 Next action and preserved limits

Deliver the corrected 05, the combined completed-run review, the actual readiness export and this updated master. To reproduce locally, replace only the 05 notebook in the original project's `notebooks` folder and run PREPARE. No 03f or GPU rerun is needed for the compatibility correction, and no duplicate upload of the supplied 04 is needed.

The substantive next work remains: carry the completed neural work forward through the documented rule repair and targeted independent semantic review; resolve the existing source-purpose conditions using applicable evidence; and obtain concrete provider IDs, usable US App download/active-use history, real accessory ASINs, coverage and cash quotes. Actual acquisition should resume saved outstanding queues where useful, rather than repeatedly restarting the entire workflow. Preserve the named history gaps and unknowns.

No empirical improvement, absence of predictive association, new price target or investment-confidence score can be inferred from a PREPARE-only result. Q2/Q3 2026 remain previously inspected outcomes, and the financial investment case remains separate from this no-fit readiness checkpoint.

Final corrected 05 SHA-256: `6d52bc34314a42807b54ccdc7df34a51eb145be08bbdd55fefb9e1ff30df8cfd`. The accompanying report is `DXCM_Completed_Run_Review_20261129.md`.


## 26. Successful local 05 and the next incremental maintenance pass — November 29, 2026

### 26.1 Latest user execution

The supplied `05_dxcm_multisource_forecast_v3(1).html` contains twelve executed code cells matching delivered v3.0.1 exactly, with no traceback output. It selected the latest completed 04 `20261129T222523Z_m04_joint_v3_1_85e123f8`, audited 112,426 label execution rows with zero pending/failed states, and wrote 32 files to `20261129T234653Z_m05v3_e98c3116b4`. Its actual status is `PREPARED_NO_NEW_REVENUE_FIT`, with zero eligible joint/PIT tasks and zero model fits. Both source-purpose rows remain pending. This is successful local preparation, not a failed model experiment. The HTML is displayed-receipt evidence; the complete new output directory was not supplied for independent file-hash verification.

### 26.2 Corrected next executable step

The previous maintained 04 v3.1.5 still selected the earlier `20261129T092346Z_m04_joint_v3_1_9e9be10f` parent. The delivered 04 v3.1.6 now selects the latest completed 3.1.4 parent and pins exact manifest SHA `6bc4da2b2692263cad3808c84525e1ddf50cf89c146e8b919c775f3e7843c1f4`. The prior export remains a required review-history input with SHA `b598f5af2c8fc188cce3e6c1cf3fd39e240a5f85d686b78dcf3307327ba2eeee`; it is not substituted for the latest neural parent.

The old parent archive was recovered from the existing project files without asking for a duplicate upload. All 36 declared archive files passed their recorded hashes, and the relevant review frames were materialized. Four actual review-frame files across both parents were verified. Their union retains 202 source record IDs, including the three earlier targeted cases, and 174 source groups. Previously inspected groups remain development evidence; the union does not invent reviewed labels or independent semantic validation.

The raw inference task definition, pinned model/revision and v315 incremental cache namespace remain unchanged. The 3.1.6 version records parent pinning, review-history preservation and plan-progress output. It applies the already documented v3.1.5 semantic/rule repair while retaining reusable neural evidence. Missing/mismatched parent or required review history stops before GPU work. It does not silently recompute the corpus or reset the cache.

### 26.3 Actual full-inventory plan

The plan ran on the exact uploaded 112,426-row inventory against the latest completed parent, with no access to the user's incremental SQLite cache. Results are 61,933 `REUSE_PARENT_NLI`, 7,778 `NEEDS_NLI`, 42,704 `RULES_ONLY_LANGUAGE`, and 11 `SKIP_EMPTY`. The pending rows contain 7,000 distinct tasks: 7,466 records are newly eligible under the corrected language screen and 312 have changed product targets. All source records remain accounted for.

Planning loaded no Torch model, performed no neural inference, made no source/paid requests and fitted no company models. It took 202.397 seconds in the review environment. The updated plan emits progress every 5,000 records or about 30 seconds at completed-row boundaries. These are CPU planning timings, not a GPU runtime forecast. The user's own printed plan governs if sources, expiry or existing incremental-cache contents differ; matching cached tasks can reduce the remaining work.

The next user action is to run supplied 04 v3.1.6 once with `NLI_PROCESS_MODE="INCREMENTAL"`, CUDA batch eight, the existing pinned model revision and `FORECAST_ORIGIN=None`. A complete 3.1.4 execution does not eliminate new tasks created by the rule/language/product repair. `REUSE_ONLY` is a no-model diagnostic and would leave these tasks pending; it is not a substitute for completing the incremental queue.

### 26.4 Downstream compatibility repair

Maintained 04 honestly emits `LOCAL_NLI_DERIVED`, whereas 05 v3.0.1 admitted only `LOCAL_NLI`. This would have caused another downstream rejection. Supplied 05 v3.0.2 now recognizes the maintained engine only after verifying explicit completion counters, actual label states/actions/provenance, inference/rule fingerprints and the exact original completed CUDA parent. The real engine string is retained. Legacy 3.1.4 remains PREPARE-only; RULES/partial/pending/error/corrupt handoffs remain ineligible. The optional `M04_PARENT_RUN_DIR` is only needed if the original parent was relocated.

Seven maintenance checks, forty reader handoff checks and six assembled-notebook checks passed. A separate three-real-record integration used the assembled 3.1.6 processor and exporter, then the final v3.0.2 reader. It reused all three neural tasks, preserved six neural events exactly, verified all forty subset-export files, and verified the complete original parent's 112,426 execution records. This is a small actual-code interoperability check; it is not completion of the full maintenance queue. No new neural inference or company fitting occurred.

### 26.5 After the next run

Return the new `M04_Run_Manifest.json`, `M04_NLI_Reuse_Summary.csv`, `M04_Text_Issues.csv` and `M04_Neural_Qualification_Audit.csv`. The expected complete receipt records maintenance 3.1.6, `LOCAL_NLI_DERIVED`, zero pending and zero failed neural records. Independent semantic validation and source-purpose statuses remain separate. Preserve caches and genuine partial states when a queue is unfinished.

The compatible 05 may then import the maintained result in PREPARE. Enabling FIT still requires the documented source/time and research conditions; no local flag or completed GPU pass grants those conditions. No new download/MAU or accessory history was acquired. Do not repeat empty 03g preparation or blanket 03f acquisition merely to fix this handoff. Continue the investment objective, complete competitive scope, fixed historical window and prior financial case without claiming a new model result or share-price forecast.

Delivered notebook hashes: 04 `f361bff9b7bc70ebc1eb8b57b022562a47e8bf2794633abe7373450581733e1d`; 05 `900b07598934f095cd3a4542c4a2b691fe5873e93a87c4d1ceef491cbb88c366`. Full execution instructions are in `DXCM_NEXT_INCREMENTAL_RUN.md`.


## 27. Jupyter frozen-task correction — November 29, 2026

### 27.1 Actual failure supersedes the previous next-run assumption

The user reported `Frozen neural task implementation changed: segments.` while executing the 3.1.6 incremental plan. This was before any model loading or new neural inference. Reproduction in real IPython with the exact completed parent establishes that identical source compiled as a whole module and as individual notebook statements receives different valid bytecode. The prior plain-`exec` verification missed this execution-context difference. It is a notebook guard defect; it is not evidence of a user source edit, damaged completed parent or failed CUDA environment.

### 27.2 Delivered maintenance 3.1.7

The replacement retains the pinned original source and checks all six live task helpers against trusted whole-module and statement-level compilation profiles created with the active Python interpreter. Reference functions, defaults, closures and nested code are also verified. Genuine algorithm/model/hypothesis changes remain rejected; no guard is removed and no live helper is replaced.

A related hash-seed instability in the representation of one frozen set is corrected. Task identifiers are stable across fresh same-interpreter processes. Six precisely equivalent historical contract variants receive full descriptor/provenance/evidence/expiry checks. PLAN remains read-only; cache-enabled processing can add a canonical entry while keeping the old row. Different Python bytecode versions or changed model contracts are not aliased. The original completed export and v315 cache schema remain intact.

### 27.3 Actual verification and limits

Thirty-three strict-guard checks and sixteen cache checks in each of four fresh hash-seed processes passed. The guard includes recursively typed slice constants for Python 3.14, with separate tests for changed slice components and nested code constants. The final assembled 3.1.7 full input plan ran through real IPython: 112,426 records, 61,933 parent reuses, 7,778 pending records representing 7,000 tasks, 42,704 language-unverified records and 11 empty texts. This matches the prior actual inventory plan and does not enlarge the queue. No user incremental cache was supplied; the user's local plan governs if source/expiry/cache state differs.

Three actual reusable records were then processed and exported by the assembled notebook, preserving six original neural scores, evidence spans/text and source provenance. All forty fixture files were verified. The unchanged 05 v3.0.2 loader accepted the maintained lineage and checked the complete original parent while retaining pending source/semantic states. This three-record fixture is an integration test, not a completed full maintenance run. No model was loaded; no new neural inference, source/paid request or revenue-model fit occurred.

Validation used Linux CPython 3.12.14/IPython 9.18.1; Windows/Python 3.14 was not directly executed. Compiler profiles are generated on the active interpreter rather than hardcoded to the validation environment.

### 27.4 Concrete next action

Replace `notebooks/04_dxcm_joint_feature_pipeline_v3_1_full_scope.ipynb` in the original Windows project with maintenance **3.1.7**, restart its kernel and Run All with `INCREMENTAL`, CUDA batch eight, the existing pinned model/revision and both existing parent/history exports. Keep caches. The preflight should print `NLI TASK CONTRACT: PASS`; genuine pending tasks then enter the GPU queue. Do not reinstall CUDA, delete cached results or repeat 03f/03g to resolve this exception.

After a complete maintained export, use existing **05 v3.0.2** in PREPARE. Return `M04_Run_Manifest.json`, `M04_NLI_Reuse_Summary.csv`, `M04_Text_Issues.csv` and `M04_Neural_Qualification_Audit.csv` for review. Source-purpose and independent semantic conditions remain separate from technical completion. The frozen English V1 repository, competitive scope, App/accessory history gaps and financial investment question remain unchanged.

Final 04 SHA-256: `8b8a1d87e355a46996cad5e85378e470af53d3d086466c4b1e03504341c88450`. The English notes are `DXCM_NEXT_INCREMENTAL_RUN.md` and `DXCM_M04_317_Jupyter_Fix.md`. Historical Sections 25–26 remain retained; this section controls the current replacement version and executable next step.


## 28. Completed local maintenance and verified 05 preparation — November 29, 2026

### 28.1 Evidence and integrity scope

The user supplied `20261130T030756Z_m05v3_19261c7964.rar` and `05_dxcm_multisource_forecast_v3 (1).html`. The archive contains 32 regular files, with no missing or undeclared payloads. Every one of the 31 files listed in `M05V3_Run_Manifest.json` matches its recorded byte count and SHA-256; all declared CSV row counts also reconcile. Manifest SHA-256 is `8c806fb409c6efca8e848116cc23ccb7c452d39ec0f9e1a69541a3db0cd7e90e`. The HTML contains twelve executed code cells and no traceback output; its displayed run and results agree with the archive.

05 selected maintained 04 run `20261130T030222Z_m04_joint_v3_1_59486804_7263c4f1`, recorded version 3.1.7, manifest SHA `0729abec79b5a9ddea62864403f731ec3498686dce8d4d88a44efde64c83b8b8`, status COMPLETE and engine LOCAL_NLI_DERIVED. The recorded original parent remains the completed 3.1.4 run `20261129T222523Z_m04_joint_v3_1_85e123f8`, with its previously verified manifest hash and preserved review history.

The new full 04 output directory was not attached in this submission. Its label/action audit, parent-file checks and neural execution details are the actual receipts preserved by 05, internally reconciled with each other. Do not describe this review as independently rehashing all files in the new 04 directory. The 05 archive itself was independently verified.

### 28.2 Actual completed GPU work

The imported 04 receipt records successful Python 3.14 task-profile verification and execution on the RTX 3070 Ti, CUDA device 0, with the same pinned model revision and FP32 numerical policy. All six frozen helpers passed; the compatible legacy cache-variant count remains six.

| Recorded action | Records |
| --- | ---: |
| Direct reuse from completed parent | 60,819 |
| Reuse of a completed task within this session | 1,892 |
| New distinct neural tasks completed | 7,000 |
| Explicit language-unverified/rules-only records retained | 42,704 |
| Empty text | 11 |
| Total | 112,426 |

The three neural action classes sum to 69,711 neural-completed proposal records. There are zero pending neural records, zero pending distinct tasks and zero failed neural records. The new inference completed 186,614 hypothesis pairs in 23,910 batches, with zero OOM retries. Recorded text-processing elapsed time is 2,506.078 seconds, approximately 41.8 minutes; it is not a measured total notebook wall time.

The earlier plan and actual accounting reconcile: 61,933 planned parent reuses minus 60,819 direct parent reuses equals 1,114 session duplicates; 7,778 pending records minus 7,000 distinct tasks equals another 778. Together these produce the recorded 1,892 session reuses. The changed action labels do not indicate loss of source records or a smaller acquisition scope.

This actual user completion supersedes Section 27's pending-GPU statement. The current input batch does not need another full 04 run merely to complete this maintenance. Semantic qualification remains independent: human-reviewed records and reviewed holdout records are both zero. The review-history guard retained prior exposure and demoted previously inspected holdout material; no independent semantic-validation success is claimed.

### 28.3 Actual 05 result

05 version is `3.0.2-maintained-neural-handoff`. Its export is COMPLETE, while analysis is `PREPARATION_ONLY_NO_MODEL_FIT` and input status is `PREPARED_NO_NEW_REVENUE_FIT`. There are 24 independent US revenue quarters, zero joint historical tasks, zero joint current tasks, zero point-in-time tasks and zero company-model fits. No platform or paid requests occurred. Prediction, score, ablation, paired-difference, training-matrix and transform-ledger outputs contain no fitted rows.

The model registry still contains Bayesian dynamic/state regression, the constrained low-rank GAM, custom restricted BART, shallow Random Forest and the Elastic Net challenger. None was fitted in this run. No new forecast-accuracy result, improvement/failure conclusion, feature-importance result, investment confidence score or valuation change follows from this PREPARE output.

`fit_handoff_eligible=True` refers to the technically complete, verified maintained 04 handoff. It does not grant source-purpose eligibility, create missing historical observations or certify semantic accuracy.

### 28.4 Exact source and feature state

Both Apple and YouTube remain `PENDING_SPECIFIC_SOURCE_USE_BASIS`; `SOURCE_PURPOSE_ASSESSMENT_PATH` and `QUALIFIED_HISTORY_PATH` are unset. The executed preparation code audits metadata but does not create native model metrics for source families without the required task-specific basis. This is the immediate reason the candidate table contains 60 rows, all search features: three features over twenty quarters, with nineteen valid quarters per feature. No Apple/YouTube fitting-candidate rows were created in this execution.

The 193 source-coverage rows and 29,931 current-context rows remain research inventory. The latter include 1,543 text-semantic rows. Presence in that inventory is not entry into a training matrix.

The default recipe contains two financial growth inputs, three search measures, three YouTube comment/reply/video-count measures, and three Apple written-review/rating measures. It explicitly excludes unvalidated NLI proposals. The completed GPU work therefore finishes the measurement/derivation layer but has not yet changed a revenue forecast. Semantic review is required before adding the appropriate NLI-derived experience/behavior variables; semantic review alone will not resolve the source-purpose and time-coverage conditions for the existing metadata recipe.

App download/active-use history and accessory history are still not imported. Written reviews are not downloads, active users, patients or churn observations. Current cumulative views/likes are not historical quarterly viewing flows.

### 28.5 Independent historical-coverage limit

The actual default Dexcom patient/OTC/legacy-patient App cohorts cover 2024Q2–2026Q3, ten quarters. Clarity's RETROSPECTIVE_REPORTING series covers more quarters, but its economic role differs and it is not part of the default patient-App recipe. Caregiver/reporting apps must not be relabeled as patient adoption to fill the gap.

A separate read-only date-coverage calculation used the actual current-task TRAIN rows, source-coverage table and executed horizon/alignment rules. It changed no source flags, created no new model feature rows and fitted no model. Even if a suitable source-use basis were established and otherwise valid retrospective features became available, the current recorded date coverage gives the following upper bounds:

| Current target | Horizon | Financial training targets | Maximum jointly covered training quarters | Declared minimum |
| --- | ---: | ---: | ---: | ---: |
| 2027Q1 | 1 | 18 | 8 | 10 |
| 2027Q2 | 2 | 17 | 7 | 10 |

Under the existing policy, horizon-one training targets use digital cohorts two quarters earlier; horizon two uses cohorts three quarters earlier. Disclosed revenue labels stop at 2026Q3. Thus ten observed App cohorts do not produce ten completed same-horizon training pairs. These eight/seven counts are conditional date-coverage upper bounds, not actual fitted sample counts, granted permission or proof of valid measurement.

Native reconstructed cohorts also remain `qualified_for_pit=False`. Establishing source-use eligibility does not make information observed in November available at historical forecast origins. Q2/Q3 2026 remain previously seen outcomes; no new blind test is claimed.

### 28.6 Next substantive work

The technical maintenance and preparation handoff for this batch are complete. Do not ask the user to repeat unchanged 03f acquisition, 04 GPU processing or empty 05 PREPARE to resolve these substantive gaps. Switching RUN_MODE alone cannot supply missing candidate rows or additional matched quarters.

The next work is to establish the documented source-use basis for the intended features, obtain longer comparable patient-App or appropriately licensed download/activity history, and assess its actual common-quarter coverage before enabling another joint experiment. For the existing 03g preparation, this means resolving provider-specific App IDs, exact metric/geography/date coverage, raw response/availability fields and a concrete quote or accessible authorized dataset. Do not repeat an empty preparation as though it acquires history. The earlier search budget remains specific to that acquisition, not a new subscription authorization.

Independently assess the 04 semantic measurements before adding switching, continuation, unresolved-friction or replacement/support signals to a declared feature specification. Preserve original source evidence and prior-review exposure; do not equate the NLI threshold with classification accuracy. Keep the completed financial case and earlier search experiments while this evidence is developed. Do not lower the ten-quarter requirement, substitute app roles, manufacture history, change source flags or declare PIT validity merely to force a result.

This review changed no notebook, source-use status, financial assumptions or model result. It updates project continuity from the actual supplied export. The complete audit and coverage calculation are recorded in `M05_20261129_Review_Receipt.json`.

## 29. Joint-model readiness and the latest offline Keepa handoff

### Current user decision and preserved protocol

The user approved continuing the joint small-feature model with available evidence. Do not delay it until every acquisition queue is exhausted. Do not purchase Appfigures or another subscription without separate authorization. Preserve the four existing model families and comparison protocol, no preset source percentages and no 5%-MAE sparsity preference. The existing 05D implementation performs joint backward selection for RF; do not claim that all four algorithms already perform their own feature selection. 2026Q2/Q3 remain disclosed, previously inspected evaluation quarters; subsequent forecasts are 2026Q4, 2027Q1 and 2027Q2. Preserve uncertainty intervals and matched financial baselines.

### Latest source evidence

- **Keepa acquisition:** `20261201T064200791283Z_03g_acquire_ffea8907`, from the actual uploaded `03g_app_accessory_history_prep_v1 (4).html`. There are 2,294 discovered ASINs, 2,120 with returned history records, 2,092 with nonmissing history, 4,149,441 events and 4,134,960 nonmissing events. All 32 query groups were reached; 25 are exhausted and 7 have further pages. The 174 discovered ASINs without history are not the final total remaining because further discovery may add candidates. The stop was `RUN_BUDGET_EXHAUSTED` at 1,985/2,000 reserved tokens, not a failed credential or proof that history is exhausted.
- **Existing Keepa monthly artifact:** `DXCM_03G_monthly_ready_20261201.zip` contains PREPARE `20261201T054801721097Z_03g_prepare_60f1b477`, based on the earlier acquisition `20261201T051141092439Z_03g_acquire_101809d1`. Its 60-month panel has 145,391 valid month-end values and 136,451 adjacent-month changes. It is not a preparation of the later 06:42 acquisition. No uploaded evidence of a newer PREPARE was found.
- **YouTube:** actual December 1 report `03F_YouTube_Catalog(10).html`, run `8f6dc9719f08432b97db`, generated 23:13:26 UTC. It reports 320/320 exhausted registered search groups, 6,756 candidate videos, 6,747 metadata records, and 148,007 unique comments (100,023 top level plus 47,984 replies). There remain 91 top-level video tasks and 2,838 reply-thread tasks after `LOCAL_RUN_OTHER_CAP`. These queues do not block the midpoint. The latest full source is the user-local `data/youtube_working/module03f/current/youtube_catalog.sqlite`; read its `run_manifest` to pin the actual generation. The uploaded HTML has only Top-50 presentation memberships and no individual comment timestamps, so it cannot replace the full database. Current cumulative views/likes must not be used as past-quarter view/like flows.
- **Appkittie:** run `20261201T233229763622Z_03g_acquire_1d221721`, 32/34 resolved apps, 124 credits. All 32 historical requests and responses use `period=all`; raw records begin no earlier than 2025-11-17 (Android no earlier than 2026-04-20). All 52,132 target-window observations match the raw responses; the full raw total is 64,713 including later observations. Download semantics remain unresolved because historical documentation says lifetime while detail documentation says monthly and 30/32 latest values match. Keep neutral provider-estimate interpretation. DAU/MAU are highly redundant and are not retention. No missing earlier training history may be fabricated.

### Existing 05D and immediate next run

The saved `05D_dxcm_joint_feature_model.ipynb` version 1 retains financial inputs through 2026Q3 (24 quarters, 2020Q4–2026Q3), three search series with 19 nonmissing quarters (2022Q1–2026Q3), and the Apple written-review snapshot `20261128T030522930927Z_apple_full_scope`. The default is an embedded older YouTube run `4dc767e4e22b42d4b2b8`; `source_03g_accessory_rows` and `source_03g_app_rows` are zero. Running that unchanged notebook will not ingest the new sources.

The immediate runnable handoff is the existing `03g_appkittie_v2_3.ipynb`, now preset to `RUN_MODE='PREPARE'` and the exact latest Keepa acquisition directory. This is configuration/documentation only; acquisition, normalization and preparation functions are unchanged. PREPARE makes zero API requests, requires no key and fits no models. It must execute locally because only the latest acquisition HTML summary is available here, not its complete 4,149,441-row CSV.

After that handoff, update the existing 05D input adapter. Its `AGGREGATE_INPUT_DIR` hook accepts `quarterly.csv`, `financial.csv`, `dictionary.csv` and `provenance.json`. The existing `tools/refresh_05d_youtube_inputs.py` can reuse the established numerical aggregation formulas against the current local SQLite, with no 04 GPU/NLI rerun. Keepa additionally needs explicit product attribution, quarterly candidate definitions, and expansion of the currently hardcoded SEARCH/YOUTUBE/APPLE families and report sections to include Amazon. Appkittie remains a visible short-history candidate source under existing chronological eligibility. Do not claim that new Keepa/App data have already been fitted, that all sources have proven incremental value, or that old source-use/PIT flags have changed merely because data were refreshed.

## 30. Completed Keepa preparation and executable 05D local-source handoff — December 1, 2026

### 30.1 The user's new PREPARE succeeded

The attached `03g_appkittie_v2_3(1).html` contains the completed offline preparation report for `20261202T020502091081Z_03g_prepare_f6d2e5e8`, based on the latest Keepa acquisition `20261201T064200791283Z_03g_acquire_ffea8907`. The run ID is UTC; the execution was December 1 in the user's New York timezone. This supersedes Section 29's statement that only the older PREPARE had been observed.

The report records 932,100 ASIN/metric/month facts, including missing states; 259,609 valid month-end measurements; and 244,339 valid adjacent-month changes over October 2021–September 2026. It retains 2,294 discovered ASINs and 2,092 ASINs with nonmissing source history. It excludes 219,342 source events after the declared September 2026 window. Status is `MONTHLY_FACTS_PREPARED_CURRENT_MAPPING_REVIEW_REQUIRED`; there were zero API calls and zero model fits. Successful normalization does not certify historical product mapping or establish a predictive improvement.

The latest full monthly CSV remains in the user's Windows project. Only the HTML report was uploaded for this run. Do not claim to have fitted the latest monthly data in the assistant workspace. Do not send the user back to 03G PREPARE again: its immediate handoff is complete.

### 30.2 Delivered update to the existing 05D

The replacement remains `notebooks/05D_dxcm_joint_feature_model.ipynb`, with release `05D_CURRENT_LOCAL_YOUTUBE_KEEPA_16_ARMS`. It is a standalone notebook: input adapters and the original model engines are included, and all displayed old execution outputs are cleared. The next user action is to replace the existing same-name notebook, restart the kernel and Run All. No new 05E, 04 GPU rerun, paid collection or additional subscription is required.

The notebook now:

- Reads the current local `data/youtube_working/module03f/current/youtube_catalog.sqlite` in one read-only transaction, records its actual `run_manifest`, uses complete registered Dexcom query membership, and preserves all 17 existing raw numerical aggregation formulas. Missing current SQLite raises a useful path error rather than silently using old embedded values. Current views/likes and repeated comment versions do not become historical quarterly flows.
- Pins the completed Keepa PREPARE `20261202T020502091081Z_03g_prepare_f6d2e5e8` by default. The user can provide a deliberate local-directory override. No older preparation is silently substituted.
- Adds nine declared retrospective Amazon candidates: rating-count log level and change; written-review log level and change; star-rating level; within-ASIN/category rank improvement; same-basis price change; and purchase-badge log level and change. Existing pre-Q2 history, variation and chronological-fold rules decide which qualify for each lead. Nine declared candidates does not mean nine retained model features.
- Requires explicit current title/detail product support for the pooled Dexcom-compatible accessory scope. Query-only mappings are excluded. Each current parent/self group receives one median; child counts are not added. Quarterly values average available monthly aggregates, while observed-month counts, partial quarters, dispersion, mapping exclusions and all 16 intended products remain visible. Current grouping is not verified historical deduplication, accessory compatibility is not exclusive Dexcom demand, rank is not sales, and overlapping purchase badges are not exact monthly units sold.
- Discovers the latest actual Appkittie ACQUIRE export separately from Keepa PREPARE. It preserves all 34 intended apps and their per-metric coverage audit, with unresolved IDs visible. Appkittie remains descriptive-only: download semantics are unresolved, iOS has at most two observed pretest quarter ends in the supplied data, and Android has none. No missing historical values or retention outcomes are manufactured. The older Apple written-review candidates remain separate and available under their existing rules.
- Retains financial, search and Apple written-review inputs from the dated base panel unless the explicit aggregate override is used. The financial history reaches 2026Q3, and the Apple review snapshot is `20261128T030522930927Z_apple_full_scope`.

No original source eligibility, license status, compatibility-review flag or historical-PIT flag is promoted by the adapter. The newly declared research features are explicitly retrospective, consistent with the user's instruction to proceed with available data.

### 30.3 Comparison, explanations and uncertainty

The registry now contains all 16 subsets of SEARCH, YOUTUBE, APPLE and AMAZON with the financial controls, including the pure financial baseline. All four existing engines remain: State, constrained GAM, restricted BART and RF. Numerical engine and model-protocol source are unchanged. RF alone performs the existing full-start joint backward-deletion selection by strict inner MAE improvement. No 5% sparsity preference, correlation threshold, new alpha search, preset source percentages or cross-horizon composite score is introduced.

The notebook exposes feature variance, differences, rolling descriptive variation, Pearson/Spearman target associations and feature-to-feature redundancy. These are descriptive diagnostics, not causal importance or a separate feature-ranking filter. The substantive model explanations remain retained feature combinations, selection stability, matched financial-baseline improvements and source-removal changes. All combinations and exclusions remain visible. An unavailable source is labeled rather than presented as a successful source contribution.

Training-label chronology, six-row minimum, three inner quarters with at least two usable inner folds, common samples and the pre-Q2 frozen plan are preserved. The notebook displays the actual common-row and outer-validation-quarter counts before fitting. Sparse common history is a limitation to report; do not turn a small number of successful quarters into a universal superiority claim or lower requirements silently.

2026Q2 and Q3 are both evaluated from the existing May 24 origin, using released labels through Q1. These outcomes were previously inspected and are not a new blind test. The source data were collected later, so chronology of training labels does not make the evaluation historical PIT. Forward targets remain 2026Q4, 2027Q1 and 2027Q2. Native conditional 80%/95% intervals are retained with widths and realized historical hits; they are not calibrated probability guarantees or an investment confidence score.

The dated previous 05D reference is the actual completed `20261130T152502Z_05d_joint` included in the maintained bundle; original frozen V1 records and matched V1-method refits are preserved. New Amazon arms have no previous-run counterpart. Previous/current error comparisons require matching targets, origins, actuals and training identities. Candidate-pool expansion and source refresh both affect the selected model; changes must not be attributed solely to new data. Forward point changes are not measured accuracy improvements.

### 30.4 Limited verification and exact next step

Verification was limited to the changed interfaces. The YouTube adapter matched the existing aggregator on a small controlled database, including deduplication and a New York quarter boundary. The Appkittie adapter read the real supplied export and retained 34 intended apps, 32 observed histories and 340 app/metric series. The Keepa adapter used the **older actual** monthly ZIP solely for schema/integration checks; its 145,391 valid states must not be confused with the newly reported 259,609.

The assembled notebook's original engine and model-protocol cells were unchanged. A focused old-fixture integration prepared all 16 arms for three leads, passed one actual full-feature RF fit, and generated the complete report using explicitly identified older recorded prediction tables. A separate actual-IPython/loky check preserved the financial-only prediction and all quantiles exactly while accepting the new feature interface. No full four-model experiment was rerun here, no latest-user-data scores were produced, and no paid or source API calls were made. The latest source CSV and SQLite will be read when the user runs the supplied notebook locally.

Final notebook SHA-256: `360c0dee770a02a7cf1eb5194e78be981ce6400a6f0429da2c7354e62270548b`. Integration SHA-256: `dc81df3e26dbf7986f11a2288d3b804e68b164cc2027ca650c2d361f77a26fad`.

Next: run this 05D once and review `DXCM_05D_Joint_Feature_Review.html`, written under the new `data/processed/dxcm_joint_feature/<run_id>/` directory. Read retained combinations, all-source comparisons, Q2/Q3 confirmation and the three forward quarters together. Continue methodological research using primary papers on temporal evaluation, grouped/correlated predictors, small-sample regularization and uncertainty calibration, but disclose any resulting experimental changes before adopting a new selection criterion or score. The long-term deliverable remains a credible, explainable joint-source investment-research project; no universal best model has yet been established from this new data handoff.

## 31. Actual completed 05D and reviewed results — December 2, 2026

### 31.1 The local model run is complete

The user supplied `20261202T053718Z_05d_joint_youtube_keepa.rar` and `05D_dxcm_joint_feature_model.html`. The archive contains 49 result files, including scores, predictions, frozen plans, source audits and the completed HTML review. The executed notebook reaches its final report output without a traceback. Twelve model/lead jobs completed: the four existing engines over three leads. There are 16 declared source combinations, 693 historical outer predictions, 154 Q2/Q3 confirmation predictions and 231 forward predictions. The main fitting cell elapsed 574.8 seconds. The timing rows record 4,328 fitting-job calls and 1,100 cache hits; do not call this an inclusive count of subsequent confirmation/forward fits. No source API calls occurred.

Current data were actually used: YouTube `8f6dc9719f08432b97db`, Keepa PREPARE `20261202T020502091081Z_03g_prepare_f6d2e5e8`, and the separate Appkittie audit `20261201T233229763622Z_03g_acquire_1d221721`. Keepa read 932,100 monthly fact rows, including 259,609 valid states. Current title/detail-supported Dexcom-compatible scope contains 1,349 ASINs and 468 current groups; 1,254 ASINs have included valid facts. YouTube contributes 94,626 historical comment records in the declared Dexcom-context/window, not the entire 148,007-comment acquisition inventory. Appkittie remains audit-only; existing Apple written reviews remain model candidates. Historical PIT remains false.

The executable handoff in Section 30 is now completed. Do not send the user back to unchanged 03F, 03G, 04 or 05D merely to establish that these results exist.

### 31.2 The joint model is genuinely multi-feature, but not a proven overall winner

RF final selected alternative-signal counts, excluding the two financial controls and Apple collection coverage:

| Lead | Eligible pool | Search retained | YouTube retained | Apple reviews retained | Amazon retained | Total retained |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 24 | 3 | 7 | 5 | 6 | 21 |
| 2 | 23 | 3 | 4 | 3 | 4 | 14 |
| 3 | 23 | 3 | 6 | 3 | 3 | 15 |

These are jointly retained feature counts, not allocated source percentages or causal importance. RF-only selection remains the disclosed scope; other algorithms compare all eligible features within each source combination. The greedy single-deletion path is a local search. Final inner validation still favors pure financial RF over selected RF at leads two and three. No global optimal subset, cross-horizon composite winner or 5% sparsity rule was established.

Actual outer-validation MAE in USD millions:

| Lead | Outer quarters | RF financial | RF full four-source | RF selected | Matched RF V1-method |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 2 | 16.6076 | 20.4794 | 22.9204 | 29.5534 |
| 2 | 5 | 43.4821 | 56.7496 | 59.6758 | 51.3245 |
| 3 | 2 | 3.9472 | 32.6472 | 33.1072 | 4.4978 |

Lead-one/three outer targets are only 2025Q4 and 2026Q1. Lead two covers 2025Q1–2026Q1. Common development samples contain 10, 15 and 14 quarters. The selected RF model therefore loses to its financial baseline across all three earlier evaluation horizons; it must not be promoted using only its favorable Q2/Q3 outcomes.

Q2/Q3 confirmation, target US revenue in USD millions:

| Target | Actual | RF financial point / APE | RF selected point / APE | Matched RF V1-method point / APE |
| --- | ---: | --- | --- | --- |
| 2026Q2 | 933.4 | 945.1640 / 1.2603% | 923.4526 / 1.0657% | 929.5852 / 0.4087% |
| 2026Q3 | 969.8 | 977.8083 / 0.8258% | 965.8682 / 0.4054% | 961.8022 / 0.8247% |

Thus RF selection improves these two previously inspected quarters against same-sample pure financial RF. It loses to the V1-method refit on Q2 and wins on Q3. Do not average the two different leads into an unagreed composite score or call them blind tests.

Among the 16 declared source combinations across the four algorithms, the observed lowest outer MAE is RF financial at lead one (16.6076), BART financial+Search+Apple reviews at lead two (42.4844 across five quarters, versus that BART financial baseline 45.6058), and RF financial+Search at lead three (3.1877 across two quarters, versus RF financial 3.9472). The separate F_COVERAGE diagnostic has lead-one MAE 16.2170 and must not be concealed when ranking the broader diagnostic inventory. All-four-source models lose to same-family financial controls in 11 of 12 model/lead cases; State lead three is the exception. Specific alternative-source combinations can help, but the full-source joint model is not consistently superior.

### 31.3 Source-removal evidence and redundancy

Selected-pipeline outer-MAE changes after removing YouTube are -4.305, -3.306 and -13.959 million dollars across the three leads: removal improved the current selected RF procedure on these small historical samples. Amazon removal changes are +0.187, -2.088 and +6.494; its incremental evidence is mixed. Positive values mean removal hurts, negative values mean it helps. Retained features are not automatically useful out of sample, and these changes do not sum to 100%.

The measured pretest features contain closely related information: Apple low-rating share versus average rating has Pearson approximately -0.9805, and YouTube commented-video count versus smoothed top-comment count approximately +0.9740. These are descriptive redundancy measures; do not adopt an arbitrary correlation cutoff or causal claim. App reporting metrics are comments/ratings, not downloads. Video continued-comment activity is not patient retention.

### 31.4 A specific sample-design problem, without an unapproved model change

The short-history `amazon_badge_log_level` feature alone causes lead one's global complete-case comparison to shrink from 16 to 10 development quarters and from 8 to 2 eligible outer quarters. A no-fit count using the actual inputs confirms that removing only this column from the common completeness requirement restores all 16 rows and eight outer targets (2024Q2–2026Q1), while retaining the other current candidate features. Leads two and three already exclude the badge for their existing chronological-coverage reasons and remain 15/5 and 14/2 rows/outer quarters.

This is not a shortage of all Keepa history. It is a consequence of letting one later-starting feature constrain every model's common sample. A sensible next experiment is a long-history joint core plus a separate matched-window test of the short-history badge. Joint group removals and additions from the financial baseline should also be discussed as extensions to the existing single-deletion search. Neither proposed experimental change was silently implemented in this review; no new selection or model fitting occurred. Discuss these concrete changes with the user before changing the research protocol. No new data purchase is needed to investigate them.

### 31.5 Previous-run comparison defect corrected without model fitting

The original exported previous/current comparison reported zero matches across all 385 score rows. The exact cause is datetime precision in `training_identity`: the old run hashed nanosecond label-date arrays and the new run hashed microsecond arrays for the same instants. Digital-feature columns are not part of this training identity.

A focused reconstruction using the embedded previous panel, this actual input panel and the executed preparation definitions recreated all 11 historical training contexts. All old recorded hashes are reproduced with nanosecond date precision, and all current recorded hashes with microsecond precision. Eight lead-two/three contexts have exactly identical ordered membership, dates and financial values. Three lead-one contexts genuinely use different samples and remain incomparable; row counts were not used as a substitute for membership verification.

Corrected presentation restores 352 matched historical prediction pairs over 132 score rows: 220 lead-two outer pairs, 88 lead-three outer pairs and 44 Q3 confirmation pairs. New Amazon arms without an old counterpart and all future realized-accuracy comparisons remain excluded. Pure financial and V1-method predictions are unchanged on the matched lead-two/three comparisons.

RF selected old-to-new MAE: lead-two outer 48.9467 to 59.6758 (worse); lead-three outer 39.3803 to 33.1072 (better); Q3 confirmation 26.1576 to 3.9318 (better). Lead one, including Q2, remains a genuinely different-sample comparison. Source refresh and candidate-pool expansion both affect selection; do not attribute these changes to Amazon alone.

The reviewed HTML preserves all original predictions and within-run scores, replaces the defective comparison presentation and adds a plain-English interpretation. The maintained 05D now converts date columns to UTC nanosecond precision only inside identity/cache hashing. No model formula, hyperparameter, random seed, feature inclusion or selection rule changed. A focused check confirms equal ns/us instants hash equally while a genuinely changed date remains different. The already completed model run does not need to be repeated for this reporting correction.

### 31.6 Forward snapshot and current handoff

RF selected US revenue forecasts, USD millions:

| Target | Median | Native 80% interval | Native 95% interval | RF financial median |
| --- | ---: | --- | --- | ---: |
| 2026Q4 | 980.437 | 757.879–1268.351 | 661.312–1453.560 | 954.502 |
| 2027Q1 | 868.396 | 683.603–1103.143 | 602.275–1252.105 | 935.415 |
| 2027Q2 | 956.121 | 781.230–1170.164 | 701.997–1302.237 | 1047.019 |

Forward origin is 2026-12-02 05:37:18 UTC (December 2, 00:37 New York); the feature snapshot and latest financial targets are 2026Q3. These are US revenue estimates, not consolidated revenue or share-price forecasts. Intervals remain conditional and uncalibrated, and the inherited RF variance heuristic widens ranges as predictor count increases. More features have not established greater certainty.

Current user-facing artifact: `DXCM_05D_Joint_Feature_Review_Reviewed.html`. Maintained notebook: `05D_dxcm_joint_feature_model.ipynb`, reporting maintenance `UTC_NS_TRAINING_IDENTITY_20261202`, SHA-256 `3c7ddcddb808cf4444cbfb2ea856473007db9091d869cde756702d6eb9a245d0`. Original supplied results remain unchanged. All review work made zero model fits and zero acquisition calls. The next conversation should explain the actual mixed results and the measured badge/sample problem, then agree the next joint-selection experiment; do not ask for another blanket source or notebook rerun.

## 32. Old-code rerun identified and long-history 05D prepared — December 2, 2026

### 32.1 The new uploaded HTML did not execute the prior date fix

The user supplied `05D_dxcm_joint_feature_model (1).html` and asked whether the problem was fixed and what to do next. Its actual run is `20261202T083331Z_05d_joint_youtube_keepa`. Execution completed with the same source IDs and a final report; there is no traceback. The main fitting cell reports 4.0 seconds, consistent with reuse, but the HTML does not directly expose individual checkpoint reuse logs.

The displayed implementation still hashes `frame[columns]` directly. It lacks `identity_frame`, UTC datetime-unit normalization and the reporting-maintenance marker. Integration SHA remains `dc81df3e26dbf7986f11a2288d3b804e68b164cc2027ca650c2d361f77a26fad`, rather than the maintained date-fix revision. All 385 old/current comparison rows still have zero matched observations. Do not tell the user this specific local execution is fixed. The HTML establishes the old implementation but does not establish whether a stale download, an un-replaced file or another open notebook caused it.

The original all-candidate history design also remains: primary development/outer counts are 10/2, 15/5 and 14/2 across leads. The previous maintenance revision only fixed date identities; it did not implement the proposed long/short-history split. These two issues must be explained separately.

### 32.2 Concrete next handoff: the same 05D, with a visible version

Delivered `05D_dxcm_joint_feature_model.ipynb` now opens with `DXCM 05D · LONG-HISTORY V1 · 2026-12-02`. The first setup output is `05D LONG-HISTORY V1 | DATE FIX INCLUDED | 2026-12-02`; the pre-fit stage also prints `DATE IDENTITY FIX: PASS`. A distinct delivery-directory path avoids reusing the previous indistinguishable download path. The canonical project notebook filename remains unchanged; no 05E is added.

The next user execution is this notebook in the original project's `notebooks` folder, with a restarted kernel and Run All. This is a substantive new long-history experiment, not another request to rerun unchanged data collection or repeat the old comparison. 03F, 03G and 04 do not need to be rerun for this handoff. Existing completed outputs remain intact, and the new run suffix is `_05d_joint_long_history_v1` with its own code/input/provenance cache signature.

### 32.3 Explicit experiment definition

The primary comparison reserves only `amazon_badge_log_level` for a separate matched short-history increment. This is the declared coverage-design change explained to the user; it is not an exclusion selected from a favorable MAE or Q2/Q3 outcome. The remaining Amazon candidates stay available under the existing per-lead history/variation rules. Financial, Search, YouTube, Apple reviews and Amazon still generate all 16 primary source combinations across the four original algorithms.

RF retains the existing full-start single-deletion search and strict inner-MAE improvement rule. No grouped deletion, forward search, alpha tuning, correlation cutoff, source weighting, 5% preference or composite-score adoption has been added. The existing minimum rows, inner/outer chronology, pre-Q2 frozen plans, matched financial/V1-method controls, Q2/Q3 confirmation and three forward targets remain.

The supplementary badge experiment is limited to lead one, where the badge passes the existing individual eligibility rule. It compares three fixed variants on identical short-window rows: `BADGE_FINANCIAL`, `BADGE_CORE_ALL`, and `BADGE_CORE_PLUS_BADGE`. The last differs from the middle only by `amazon_badge_log_level`. It uses the original fitting, inner-fold, confirmation and forecast functions, keeps native intervals and diagnostics, and performs no feature reselection or winner adoption. It separately reports historical scores, Q2 confirmation and Q4 forward points; future actuals remain unscored. It checks that primary common columns equal short common columns minus that one badge feature. Short-window and long-window MAEs are not pooled or treated as matching-quarter comparisons.

The HTML report begins with the actual sample-design counts and the supplementary badge comparison. Both all-candidate and primary eligibility/coverage tables remain exported, and the primary audit labels the badge `RESERVED_FOR_SHORT_HISTORY_INCREMENT`. Raw values are not deleted or imputed. Appkittie remains descriptive-only; Apple reporting metrics remain written-review evidence. Historical PIT and conditional-interval limitations are preserved.

### 32.4 Limited actual-data verification

Only the changed handoff was checked. Four actual input tables were recovered from the user's earlier completed `20261202T053718Z_05d_joint_youtube_keepa.rar`; its source generation IDs match the new HTML. Actual preparation confirms:

| Lead | Primary development / outer quarters | Original all-candidate development / outer quarters |
| --- | --- | --- |
| 1 | 16 / 8 | 10 / 2 |
| 2 | 15 / 5 | 15 / 5 |
| 3 | 14 / 2 | 14 / 2 |

One focused RF fixed-variant supplementary integration reproduced the original full-plus-badge outer MAE exactly at 20.479360190. On that same two-quarter short window, financial MAE is 16.607640873 and core-without-badge MAE is 20.896091153. Q2 core absolute error is 13.1036064, falling to 10.2876056 with the badge. These are supplementary fixed-feature checks, not new long-history selection results. Forward actuals remained missing and no future accuracy was calculated. The check made 21 fit-helper calls, including six development-cache hits, for 15 actual RF engine fits. No other algorithm's full experiment, primary feature selection, API call or new acquisition was run here.

The maintained numerical engine cell is inherited. UTC-nanosecond normalization is present in identity hashing, and the assembled code cells compile. Main long-history model results must come from the user's next local execution; do not claim improved forecasts before it runs.

Final notebook SHA-256: `ebba2d8d7730271c5f07d690f55e8d72093419dd4f9fce0f9e5a3c19e63c8c20`. Integration SHA-256: `77bed172e1e6910c36089bea27aff1b209d124f306b120d6bb094064d7d7ac7d`. The next requested return is the newly executed HTML. Assess the longer historical comparison before proposing further selection-method changes; source collection and paid subscriptions are not the immediate next step.

## 33. Protocol review, forecast evaluation and external precedents — December 2, 2026

### 33.1 User request, actual status and review boundary

The user reports that the delivered **05D LONG-HISTORY V1** is now running. The request is to reconcile the project Markdown, investigate whether MAE is an appropriate criterion, check primary research and existing commercial products, and identify what remains before a credible public research presentation.

**The long-history result has not been received.** Section 31 contains results from the preceding short-history implementation; Section 32 records the delivered long-history design and limited preparation checks. Neither the user's statement that execution is underway nor this literature review establishes successful completion or improved forecasts.

This review read the maintained master, the canonical AGENTS instructions and the relevant scoring/reporting definitions in the maintained 05D notebook. It researched primary academic sources and official product documentation. It made **no model fits, source API calls, paid purchases or notebook changes**. This section separates the current protocol from proposed additions. A paper or a vendor feature does not authorize an unannounced scoring or model-selection change.

Two continuity defects were corrected: the master header still described the pre-fit Section 29 state, and the opening instructions still required acquisition completion before another joint fit. The user has explicitly authorized an available-data joint model. Collection gaps continue to be recorded, but they do not block the current midpoint. AGENTS now follows the current master summary rather than a hard-coded November version.

### 33.2 Project question and evidence claims

The present modeling question is:

> Do product-related Search, YouTube, Apple written-review and Amazon accessory measurements add predictive information to a financial baseline for DXCM U.S. quarterly revenue, under a disclosed chronological evaluation?

The project remains part of a broader equity-research case linking operating evidence to growth, margins, cash generation and valuation. The current numerical experiment answers the revenue question. It does not establish patient retention, causal channel effectiveness, consolidated revenue, a share-price forecast or an investable trading edge.

The intended explanation is a genuinely joint small-feature model: name the eligible and retained features from each source, explain the transformations and business hypotheses, and measure whether they improve forecasts together. No source is assigned an equal share or a preset percentage. Feature counts and source-removal effects are different quantities and do not sum to 100%.

There are three separate evidence questions:

| Question | Required comparison | Current disposition |
| --- | --- | --- |
| Do the added measurements help forecast revenue? | Joint model versus financial controls on identical target quarters, forecast origins, target definitions and training identities | Main 05D research question; new long-history results pending |
| Does the model add information beyond market expectations? | Same-date, same-geography, same-metric analyst consensus or disclosed guidance, where available | Not established; no new data subscription required for this release |
| Can the information support a trading strategy after risk and costs? | A separately specified prospective signal, timing and return evaluation | Not established and outside the current midpoint completion requirement |

The first claim cannot be used as proof of the second or third. A published precedent demonstrates that the broad idea has been studied; it does not validate the DXCM feature definitions or this implementation.

### 33.3 Current protocol retained during the running experiment

The target is DXCM **U.S. revenue in USD millions**. The point forecast is the predictive median from the fitted Gaussian mixture. The main comparison contains all 16 financial-plus-source subsets across State, constrained GAM, the custom restricted BART implementation and shallow RF. Only RF performs joint small-feature selection in this release.

RF starts from the full eligible set and uses single-feature backward deletion, accepting a deletion only if inner chronological MAE strictly improves. Exact ties retain the current set. This is a local greedy search; it is not exhaustive optimization over all possible small-feature subsets. The older five-model/Elastic Net proposal elsewhere in this document is not the running four-engine 05D specification.

The following remain unchanged: financial anchors and controls, fixed current hyperparameters, minimum history, inner/outer chronology, the pre-Q2 feature-selection plan, matched financial and V1-method references, and explicit source-coverage restrictions. There is no 5% simplicity preference, compulsory one-feature selection, correlation cutoff, source-percentage allocation, new alpha search or cross-horizon composite score.

Only the short-history Amazon badge level is reserved for the supplementary experiment. Main preparation produced:

| Lead relative to the feature quarter | Development quarters | Outer evaluation quarters | Status |
| --- | ---: | ---: | --- |
| 1 | 16 | 8 | Actual preparation count; full long-history fit result pending |
| 2 | 15 | 5 | Actual preparation count; full long-history fit result pending |
| 3 | 14 | 2 | Actual preparation count; full long-history fit result pending |

The supplementary badge comparison remains a separate lead-one, matched short-window experiment. Its two outer quarters cannot be pooled with the main eight-quarter sample or used to rank long- and short-window models without matching observations.

Both 2026Q2 and Q3 confirmation predictions use the existing May 24 origin and labels available through Q1. The outcomes have already been inspected. They remain **previously seen historical confirmation**, not a fresh untouched test.

The forward targets remain 2026Q4, 2027Q1 and 2027Q2, using the declared Q3 feature snapshot and released financial history at the actual run origin. On December 2, Q4 is already underway: describe it as a current-quarter revenue estimate, and Q1/Q2 as future-quarter forecasts. Keep the numeric lead convention tied to the feature quarter; do not confuse it with three full quarters of advance notice.

### 33.4 MAE is appropriate for the current point target

Gneiting (2011) shows why a point target and its scoring rule must be aligned: expected absolute error is minimized by a predictive median, whereas expected squared error is minimized by a predictive mean. This supports retaining MAE for the current median protocol. It does not prove that any particular feature combination is accurate. [M1]

For forecast origin o and lead h, define:

$$
e_{o,h}=\widehat R_{o,h}-R_{o+h}, \qquad
MAE_h=\frac{1}{n_h}\sum_o |e_{o,h}|.
$$

MAE states the average dollar magnitude of error. For example, an MAE of USD 20 million means the historical point forecasts differed from actual revenue by USD 20 million on average; it is not a 20% error or a probability of being correct.

MAE alone does not reveal whether mistakes are concentrated in one quarter, whether estimates tend to be high or low, whether intervals are useful, or whether added data beat the financial reference. These are complementary questions, not reasons to change the current main metric after viewing results.

RMSE emphasizes large misses and remains a useful diagnostic on the reported median. If a later experiment uses squared loss as its primary objective, it should explicitly evaluate an appropriate predictive mean and disclose the objective change. The current RF mean depends on the inherited variance construction, which has not been repaired or calibrated by this review.

MAPE may communicate scale but divides by realized revenue and therefore reweights quarters. Optimizing it does not generally target the ordinary predictive median or mean. Positive DXCM revenue reduces the zero-denominator issue, but does not remove this change in objective. [M1, M2]

### 33.5 Scorecard: existing outputs and proposed additions

The current main function jd_summarize already reports MAE, RMSE, MAPE, signed mean error, median absolute error, 80%/95% interval hit rates and widths, plus separate mean-based diagnostics. The report also provides same-model financial-baseline improvements, matched per-quarter gains, source-removal comparisons and RF retention stability. These are implemented outputs; their newly completed values remain pending.

| Evaluation question | Measure and interpretation | Implementation / decision status |
| --- | --- | --- |
| How far off are the typical forecasts in dollars? | MAE of the predictive median, by lead | Existing primary criterion; retained |
| Do new features add information? | Financial MAE minus joint MAE, and percentage error reduction on identical observations | Existing reporting; retain both dollars and percentages |
| Are there large failures? | RMSE and the complete per-quarter error sequence | RMSE and predictions already exist; a worst-miss summary can be derived without refitting |
| Is there a tendency to overshoot or undershoot? | Mean of forecast minus actual; positive means average overprediction | Existing diagnostic; a correct median need not have zero mean error for a skewed outcome distribution |
| Is improvement repeated across quarters? | Per-quarter paired losses, wins/ties and leave-one-quarter sensitivity | Paired predictions exist; any additional summary is descriptive and must show n |
| Are uncertainty ranges useful? | 80%/95% hits and widths; proposed interval scores or WIS | Hits/widths exist; WIS is a reporting proposal, not implemented or adopted as a selector here |
| How does error compare with a simple seasonal benchmark? | Matched seasonal-naive forecasts; optional seasonal MASE | Proposed supplementary benchmark, not claimed as a current main-table output |
| Did the model capture business growth? | Optional YoY growth error in percentage points, using the same released prior-year denominator | Proposed business-language supplement |
| Does the model add to consensus? | Same-date, same-target forecast error and consensus-surprise diagnostics | Future work only if comparable data are available |

For the same lead and matched evaluation observations:

$$
\Delta MAE_h=MAE_{F,h}-MAE_{J,h},
\qquad
Skill_h=100\left(1-\frac{MAE_{J,h}}{MAE_{F,h}}\right)\%.
$$

F denotes the financial reference and J the joint candidate. Positive values indicate improvement. Report the absolute dollar change too: a small financial-baseline denominator can make a modest dollar change look large in percentage terms. If the denominator is zero, the percentage is undefined.

Per-quarter differences are:

$$
d_{o,h}=|e_{o,h}^{F}|-|e_{o,h}^{J}|.
$$

A positive value means the joint candidate improved that quarter. This permits a direct check of whether aggregate improvement is driven by one observation. Source-removal tables use a different sign convention: MAE after removal minus MAE before removal; there, a positive value means removing the source hurts.

Report two reference comparisons: the same algorithm with and without added sources, which isolates the data increment more closely, and the other existing financial/V1-method models, which show whether the candidate is practically competitive. Preserve every declared source combination. Frozen original V1 outputs and matched V1-method refits must remain separately labeled.

**Do not average the three leads into a new overall score without an agreed purpose and rule.** Eight, five and two observations do not become fifteen independent company-quarter labels; horizons may refer to overlapping targets. A complete scorecard can support a reasoned conclusion without arbitrary weights.

### 33.6 Prediction intervals and confidence

For a central interval [l,u] with nominal coverage 1-alpha, the interval score is:

$$
IS_\alpha(l,u;y)=(u-l)
 +\frac{2}{\alpha}(l-y)\mathbf{1}(y<l)
 +\frac{2}{\alpha}(y-u)\mathbf{1}(y>u).
$$

It penalizes both width and misses. With median m and K central intervals, the standard weighted interval score is:

$$
WIS=\frac{
\tfrac12 |y-m|+\sum_{k=1}^{K}\tfrac{\alpha_k}{2}
IS_{\alpha_k}(l_k,u_k;y)}
{K+\tfrac12}.
$$

For the current 80% and 95% intervals, K=2 and alpha values are 0.20 and 0.05. Lower is better. This is a literature-defined probability score, not an invented weighted mixture of MAE, RMSE and investment opinions. It can be computed from saved medians, interval endpoints and actuals, provided all refer to the same forecast rows. It does not require refitting the four models. [M3]

Two interval levels assess the reported quantiles; they do not fully characterize the forecast distribution or equal CRPS. A later CRPS calculation would need the predictive distribution or suitable saved samples. Neither WIS nor a lower CRPS automatically calibrates a misspecified distribution.

Historical coverage is especially imprecise here. One additional hit changes the displayed rate by 12.5, 20 or 50 percentage points when n is 8, 5 or 2. Report counts such as "7 of 8" alongside the nominal interval level. Do not translate a nominal 95% interval into "95% model accuracy", a 95% probability of investment success, or a proven 95% empirical guarantee.

The inherited RF variance heuristic depends on the number of predictors. Wider ranges from a larger feature set therefore do not establish that the added sources improved uncertainty estimates. Keep this specific limitation visible; the current literature review has not altered it.

### 33.7 Seasonal benchmarks, small samples and repeated selection

If seasonal MASE is added, use a training-only scale for each forecast origin:

$$
s_o=\frac{1}{T_o-4}\sum_{t=5}^{T_o}|R_t-R_{t-4}|,
\qquad
MASE_h=\frac{1}{n_h}\sum_o\frac{|e_{o,h}|}{s_o}.
$$

The denominator must use comparable revenue observations available at that origin and the same definition across models. Report the metric as undefined if there is insufficient training history or zero scale. MASE below one compares errors with that training-period seasonal scale; it is not proof that the model beat actual seasonal-naive forecasts over the same test quarters. Different origin-specific scales can change the aggregate ranking. For one company's dollar revenue, MASE is optional; a matched simple benchmark and dollar MAE are easier to interpret. [M2, M4]

There are only 24 quarterly U.S. revenue labels in the supplied financial history, and fewer usable training/evaluation rows after lag and availability restrictions. Thousands of comments or product observations do not create thousands of independent revenue outcomes. Correlation and variance diagnostics describe the available feature sample, not repeated experimental replications.

Cawley and Talbot (2010) explain that finite-sample model selection can itself overfit an evaluation criterion. Our inference is that repeatedly reading outer results, changing candidates and choosing a new winner gradually makes those outer periods part of development too. Chronological splits and inner selection are necessary protections, but do not restore an already viewed period to an untouched status. [M5]

Accordingly:

1. Finish and preserve the current run under its declared protocol.
2. Show all matched results and their quarters, including unfavorable outcomes.
3. Describe Q2/Q3 as previously inspected confirmation.
4. Freeze a dated candidate specification and its next forecasts before subsequent actuals are released.
5. Keep future revisions as separate forecast vintages; do not overwrite the original forecast.
6. Accumulate later outcomes without claiming that a single next quarter validates universal superiority.

This review does not impose a new minimum-quarter threshold, p-value gate, automatic bootstrap exercise or blanket notebook-validation task. The present sample supports transparent exploratory comparison and limited claims.

### 33.8 What feature importance should establish

The explanatory output should distinguish:

| Layer | Concrete question | Appropriate current evidence |
| --- | --- | --- |
| Measurement | What was observed, over which dates and entities? | Feature dictionary, coverage, level/change/variance and missingness |
| Redundancy | Are several features conveying nearly the same historical variation? | Pearson/Spearman feature-to-feature diagnostics with paired counts |
| Model use | Which features did the joint procedure keep? | RF final combinations and rolling selection frequencies |
| Predictive value | Did a source improve results after accounting for the rest? | Matched refitted source-removal and financial-baseline comparisons |
| Business interpretation | Why could this measurement precede revenue, and what else could cause it? | Stated operating hypotheses and source limitations |

Retention frequency is not a confidence probability. Importance is not the same as improvement. A feature can survive a greedy deletion path and still fail to help on outer quarters. A source can overlap with another source, so removal effects are not additive shares of total performance.

The present models are not a linear formula with fixed YouTube/Apple/Amazon percentage weights. If a later display uses normalized attribution percentages, it must name the attribution method, reference data, grouping and treatment of correlated features. Such a display would explain a fitted model; it would not demonstrate causal effects or guarantee better predictions.

Keep the source definitions precise:

- Apple features in the main model are **written reviews and ratings**, including reporting-app review features. They are not Appkittie download counts.
- Historical YouTube features use the declared comment publications and activity measures. Current cumulative views and likes are not historical quarter flows. Continued video-comment activity is not patient retention.
- Amazon rank changes, review/rating histories and purchase badges are accessory-market proxies. They are not Dexcom device unit sales or exclusive DXCM customer counts.
- Appkittie remains an explicitly documented short-history descriptive input with unresolved download semantics. The present run does not manufacture 2021–2025 app history.
- Historical source discovery, current product mapping and later retrieval prevent an automatic point-in-time claim.

### 33.9 Academic precedents and what they actually support

| Primary research | Relevant finding or method | Implication and boundary for this project |
| --- | --- | --- |
| Goel, Hofman, Lahaie, Pennock and Watts (2010), PNAS | Search data are evaluated against existing public-information baselines; the incremental improvement varies greatly, and the movie result changes very little after adding search. [A1] | High correlation need not imply useful incremental prediction. Our joint model must beat its matched financial reference on its own evidence. |
| Froot, Kang, Ozik and Sadka (2017), JFE | Real-time consumer-activity indexes are studied separately against revenue growth, earnings surprises, analyst errors and announcement-related returns. [A2] | Corporate fundamentals and market incorporation are distinct questions. Their retail activity data do not validate our accessory/comment proxies. |
| Bartov, Faurel and Mohanram (2018), The Accounting Review | Aggregated company-related Twitter opinions before earnings announcements are examined for earnings and announcement-return information. [A3] | Social text has a direct fundamental-research precedent, but text opinions are not interchangeable with YouTube comment counts or likes. |
| Chen, Liu and Wu, working paper dated December 31, 2024, AEA 2025 conference version | App downloads are combined with financial controls; future earnings, analyst errors and returns are separately investigated, with firm disclosure affecting information incorporation. [A4] | An especially relevant app-data precedent. It is a working paper using download estimates, not evidence that our Apple reviews measure downloads or that our DXCM model has an edge. |

These are related precedents, not replications of the exact Search/YouTube/Apple-review/Keepa DXCM pipeline. This review neither establishes that an identical system is deployed elsewhere nor supports a claim of being first.

### 33.10 Existing commercial products

Official pages were checked on December 2, 2026. The descriptions below establish advertised capabilities, not independently verified accuracy, universal ticker coverage or access under the user's current subscriptions.

| Product | Officially described capability | Relationship to the project |
| --- | --- | --- |
| Similarweb Stock Intelligence / Stock Signals | Digital signals, company KPI and consensus comparisons, backtested models, MAE/R-squared/Beat-Miss displays, and index construction showing domains, metrics, weights and lags. [P1] | A close commercial precedent for the user's desired explanatory forecasting interface. The public page does not establish DXCM coverage or identical source/model choices. |
| YipitData | Proprietary receipt, transaction/business and web datasets supporting analyst-built company estimates; methods and comparison with reported results are described. [P2] | Direct overlap with alternative-data fundamental research, beyond merely supplying raw records. |
| Sensor Tower | Investor-oriented app downloads, revenue, active users and usage; panel-based retention/churn analysis and point-in-time delivery options. [P3] | An input and investment-research platform. App usage is distinct from device revenue, and product-level historical coverage still needs checking. |
| Appfigures | iOS/Android model-estimated downloads and app revenue through date/country/product APIs. Revenue means paid app downloads, in-app purchases and subscriptions. [P4] | An app-data provider. Its app revenue is not Dexcom sensor revenue; API existence does not guarantee the specific app histories or entitlements we need. |
| AlphaSense | AI retrieval and synthesis across filings, earnings calls, broker research, expert interviews and structured financial data. [P5] | Research workflow and evidence synthesis; these functions alone do not establish a validated joint numerical DXCM forecast. |
| Visible Alpha / S&P Global | Granular broker-model consensus, underlying financial line items and earnings-surprise tools. [P6] | A possible future market-expectation comparator, conditional on matching date, target and scope. No purchase is proposed for the current release. |

Existing products demonstrate commercial demand for these tasks. The project's defensible contribution is the work actually performed: the CGM product/entity mapping, measurement choices, reproducible pipeline, transparent joint comparisons, limitations and operating interpretation. Neither model complexity nor a feature-percentage chart is by itself a novelty claim.

Suggested positioning:

> A reproducible, company-specific study of whether product-level alternative data adds incremental information to DXCM U.S. revenue forecasts, with explicit limits on historical data availability and small-sample evaluation.

This is a proposed public description, not a published claim or a statement that incremental improvement has already been demonstrated.

### 33.11 Remaining work and practical completion criteria

The immediate objective is a coherent research release using the current data. Finishing does not require purchasing another vendor, recovering impossible app history or creating another notebook for each diagnostic.

| Priority | Deliverable | Present state and completion condition |
| --- | --- | --- |
| 1 | Interpret the LONG-HISTORY V1 result | Await the actual completed HTML/results. Confirm the reported input identities and 8/5/2 evaluation design, then explain all source combinations and matched reference comparisons. Review the actual output once; no blanket rerun. |
| 2 | A complete results presentation | Use existing MAE/RMSE/MAPE/bias, paired errors and interval outputs. If adopted, calculate interval scores/WIS from saved predictions, with the equations and status disclosed. |
| 3 | Feature-retention and contribution explanation | Show eligible count, retained names/transforms, fold retention, redundancy and source-removal changes by lead. State when retention fails to translate into improvement. |
| 4 | A dated forward-forecast record | Preserve actual forecast origin, input vintages, code identity, target definition, median, intervals and the original financial reference for Q4/Q1/Q2. Keep later updates as new records. |
| 5 | Connect revenue to the equity-research thesis | Reconcile U.S. revenue estimates with the existing business analysis, international assumptions, margins, acquisition/service costs, cash flow and valuation scenarios. Keep causal/economic assumptions distinct from fitted relationships. |
| 6 | A clear public work sample | One readable main report and a reproducible route to its outputs, with the full comparison appendix and data limitations. Public sharing remains a later user-directed action. |

A useful final report should answer, in order: what was predicted; what each source actually measured; what was retained; whether it helped on the same quarters; where it failed; what the next dated forecast is; and how the result changes or fails to change the research thesis.

The immediate next receipt is the generated **DXCM_05D_Joint_Feature_Review.html** from the running long-history experiment, with the saved prediction tables/archive when available. It is not another 03F, 03G, 04 or unchanged 05D run.

### 33.12 Research backlog — proposals, not current rules

Continue primary-source research when it resolves a concrete next experiment. Each proposed change should record the supporting source, the specific project limitation, the testable hypothesis, the required data, and whether it is proposed, adopted, executed or rejected. Do not treat ongoing research as an instruction to start an automation or an open-ended detour.

The following are worth considering after the current result:

1. **One controlled alternative to greedy single deletion**, if the result shows instability or redundant blocks. Candidates include a modest regularized challenger or a declared grouped-removal procedure. The comparison must use the same samples and inner chronology. No global optimum is promised.
2. **A small, declared regularization/prior-scale search**, only if there is a specific reason and adequate inner evidence. A smoothing alpha in feature construction and a model penalty/prior scale are different parameters. They must not be conflated or tuned against Q2/Q3 confirmation outcomes.
3. **Prospective source snapshots and discovery/mapping vintages.** Preserve retrieved/observed/publication/financial-release timestamps and the actual selection universe from now onward. This addresses a limitation that another historical regression cannot remove.
4. **Uncertainty calibration**, once genuinely held-out errors accumulate. Start by measuring existing interval performance; do not relabel native ranges as calibrated.
5. **Comparable consensus or guidance**, only where the historical date and U.S.-revenue scope can be established. Do not compare a U.S.-revenue forecast directly with consolidated-revenue consensus.
6. **A broader company panel**, only if financial definitions and feature mappings are genuinely comparable. Peer names and repeated product rows must not be used to manufacture independent observations.
7. **Additional semantic or retention features**, only after their measurement is supported. Previously generated NLI labels are not automatically validated; video engagement and estimated app activity do not become patient retention.

These are possible next studies, not seven prerequisites for completing the present work sample.

### 33.13 Primary source register

References were accessed on December 2, 2026. Conclusions about the current code come from the maintained notebook and the dated local project evidence, not these external publications.

**Evaluation theory**

- **[M1]** Gneiting, T. (2011). *Making and Evaluating Point Forecasts*. Journal of the American Statistical Association, 106(494), 746–762. [Published-paper PDF](https://www.bundesbank.de/resource/blob/635562/7d3de0f3fc003e5b4864828143f268cf/mL/2012-06-01-eltville-11-gneiting-paper-data.pdf). [Author preprint](https://arxiv.org/abs/0912.0902). Supports target/loss alignment; it does not select the project's winning model.
- **[M2]** Hyndman, R. J., and Koehler, A. B. (2006). *Another Look at Measures of Forecast Accuracy*. International Journal of Forecasting, 22(4), 679–688. [Author manuscript](https://robjhyndman.com/papers/mase.pdf), dated November 2005; [published DOI](https://doi.org/10.1016/j.ijforecast.2006.03.001). Supports scale-sensitive/percentage/scaled-error distinctions.
- **[M3]** Bracher, J., Ray, E. L., Gneiting, T., and Reich, N. G. (2021). *Evaluating Epidemic Forecasts in an Interval Format*. PLOS Computational Biology, 17(2), e1008618. [Article and equations](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618). Its general interval-scoring theory is relevant; its application does not validate revenue forecasts.
- **[M4]** Hyndman, R. J., and Athanasopoulos, G. *Forecasting: Principles and Practice*, 3rd ed., Chapter 5. [Author-maintained textbook](https://otexts.com/fpp3/toolbox.html). Supports seasonal benchmarks, training-only scales and chronological evaluation.
- **[M5]** Cawley, G. C., and Talbot, N. L. C. (2010). *On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation*. JMLR, 11, 2079–2107. [Paper](https://www.jmlr.org/papers/v11/cawley10a.html). Supports caution about optimizing selection on finite validation samples.

**Alternative-data research**

- **[A1]** Goel, S., Hofman, J. M., Lahaie, S., Pennock, D. M., and Watts, D. J. (2010). *Predicting Consumer Behavior with Web Search*. PNAS, 107(41), 17486–17490. [Author PDF](https://5harad.com/papers/searchpreds.pdf).
- **[A2]** Froot, K. A., Kang, N., Ozik, G., and Sadka, R. (2017). *What Do Measures of Real-Time Corporate Sales Say about Earnings Surprises and Post-announcement Returns?* Journal of Financial Economics, 125(1), 143–162. [Coauthor's first-person research explanation](https://corpgov.law.harvard.edu/2017/07/12/what-do-measures-of-real-time-corporate-sales-tell-us-about-earnings-surprises-and-post-announcement-returns/). The review relied on this author account and the publication metadata, not an independent replication.
- **[A3]** Bartov, E., Faurel, L., and Mohanram, P. S. (2018). *Can Twitter Help Predict Firm-Level Earnings and Stock Returns?* The Accounting Review, 93(3), 25–57. [Author-institution abstract and final publication record](https://asu.elsevierpure.com/en/publications/can-twitter-help-predict-firm-level-earnings-and-stock-returns/). [Earlier author manuscript, December 2015](https://abfer.org/media/abfer-events-2016/annual-conference/accounting/137-can-twitter-help-predict-firm-level-earnings-and-stock-returns.pdf).
- **[A4]** Chen, S., Liu, Y., and Wu, X. *Do Investors Understand the Digital Economy? Mobile Apps, Firm Disclosure, and Stock Returns*. Working paper dated December 31, 2024. [AEA 2025 conference PDF](https://www.aeaweb.org/conference/2025/program/paper/tsKtGb3z). Do not describe this version as an established peer-reviewed publication.

**Official product documentation**

- **[P1]** Similarweb: [Stock Signals documentation](https://support.similarweb.com/hc/en-us/articles/24484616736797-Stock-Signals) and [Stock forecasting product](https://www.similarweb.com/corp/stocks/forecasting/).
- **[P2]** YipitData: [Public-investor product and methodology description](https://www.yipitdata.com/public-investors) and [official product overview](https://www.yipitdata.com/).
- **[P3]** Sensor Tower: [Investor solutions](https://sensortower.com/solutions/finance).
- **[P4]** Appfigures: [App Intelligence estimates API](https://docs.appfigures.com/reference/estimates/).
- **[P5]** AlphaSense: [Generative Search capabilities](https://help.alpha-sense.com/hc/en-us/articles/41665816407699-Accessing-Configuring-Generative-Search).
- **[P6]** S&P Global: [Visible Alpha Insights](https://www.spglobal.com/market-intelligence/en/solutions/products/visible-alpha-insights).

### 33.14 Changes made in this review

Updated the master header and current instructions; reconciled AGENTS with the available-data model authorization; recorded the user-reported running status; distinguished already implemented scores from proposed WIS/benchmark additions; documented academic/commercial precedents and remaining deliverables; preserved dated historical results and method decisions. The current notebook, feature selection, numeric hyperparameters and running MAE criterion were not changed.

## 34. Completed long-history replay and actual result — December 2, 2026

This section supersedes pending-result instructions in Sections 32–33. Those sections remain the dated design and research record. This is an actual completed calculation, not a prepared notebook or a claim about an unobserved user job.

### 34.1 What was received and what was executed

The user uploaded `20261202T150731Z_05d_joint_youtube_keepa.rar`. Its date-matching fix works: 132 prior/current score rows match, representing 352 matched prediction pairs. Its primary design is nevertheless the earlier short design, with 10/15/14 development quarters and 2/5/2 outer quarters. Do not call the date fix unsuccessful, and do not call this upload the completed long-history run.

The actual exported quarterly/financial/dictionary inputs are sufficient to execute the previously delivered LONG-HISTORY V1. The replay uses the maintained notebook's numerical engines, chronological protocol, RF single-deletion selection, 16 source combinations, and separate badge experiment. Only the input/output wrapper bypasses source acquisition and reads the actual exported tables. No new collection, paid API request, notebook edit, minimum-history relaxation, alpha search, source-percentage rule, 5% simplicity rule or composite criterion was introduced.

- Submitted source run: `20261202T150731Z_05d_joint_youtube_keepa`.
- Completed replay: `20261202T155522Z_05d_joint_long_history_v1_archive_replay`.
- Actual execution start: `2026-12-02T15:55:22.531771+00:00` (10:55:22 a.m. New York).
- Forecast as-of retained from the upload: `2026-12-02T15:07:31.595444+00:00` (10:07:31 a.m. New York).
- Notebook SHA-256: `ebba2d8d7730271c5f07d690f55e8d72093419dd4f9fce0f9e5a3c19e63c8c20`.
- Original numerical-engine SHA-256: `0771a16a53c0ad1f8946b2abe030e12ea93003bd69476f7e6968f343a0978715`.
- Runtime: NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0 and joblib 1.5.3; Python version and input/runner hashes are in `05D_run_receipt.json`.
- Computed development rows: 16/15/14. Outer quarters: 8/5/2. Primary inventory: 1,155 predictions and 231 score rows.

Lead-one outer targets are 2024Q2–2026Q1; lead two uses 2025Q1–2026Q1; lead three uses 2025Q4–2026Q1. All comparisons within a lead use matched observations. The new eight-quarter MAE must not be compared directly against the prior two-quarter MAE as an improvement or deterioration measure.

The maintained notebook and original upload are preserved in the evidence ZIP. The replay wrapper records exact source files and the execution/as-of distinction. Q2/Q3 outcomes did not enter feature selection; their broader history as previously inspected outcomes remains unchanged.

### 34.2 Primary RF comparison

All revenue errors and predictions below are in USD millions and refer to the U.S. revenue target represented in the supplied financial input. V1 means the existing V1 method refitted on matched rows; it does not mean its original published historical forecast.

| lead | Financial | Full four-source core | Joint selected | Matched V1-method | Outer quarters |
| --- | --- | --- | --- | --- | --- |
| 1 | 85.982880 | 80.445659 | 79.379481 | 88.054874 | 8 |
| 2 | 43.482079 | 57.216731 | 59.102798 | 51.324472 | 5 |
| 3 | 3.947202 | 32.675677 | 33.462978 | 4.497826 | 2 |

Selected RF reduces lead-one MAE from 85.982880 to 79.379481: a reduction of 6.603399 million, or 7.679899%. It wins four of the eight quarters and loses four. It wins one of five quarters at lead two and none of two at lead three. Thus the lead-one average improvement is an observed sample result, not stable dominance across quarters or horizons.

Selected RF is not the overall lowest observed lead-one model: State financial alone has MAE 78.412577, and the best fixed source combination below is lower still. Do not present a selected feature set as proof that every retained source contributes positive incremental accuracy.

### 34.3 All declared combinations remain visible

The complete HTML and `05D_outer_scores.csv` preserve all 16 fixed source subsets for each of the four engines, as well as coverage, V1 and selected-pipeline diagnostics. The lowest observed fixed combination by lead is:

| lead | model_id | variant | n_quarters | MAE | financial_MAE | improvement_pct |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | M2_GAM | F_YOUTUBE_AMAZON | 8 | 75.679089 | 79.607036 | 4.934171 |
| 2 | M3_BART | F_SEARCH_APPLE | 5 | 42.484358 | 45.605800 | 6.844398 |
| 3 | RF | F_SEARCH | 2 | 3.187665 | 3.947202 | 19.242407 |

These minima were identified after looking across the declared candidates. They are descriptive rankings, not independently validated universal winners. The lead-three 19.24% relative reduction rests on only two quarters. No automatic cross-horizon winner, source-share allocation or complexity preference has been adopted.

### 34.4 Features jointly retained

The following are the final pre-Q2 frozen RF feature plans. Counts exclude the two financial controls and the Apple coverage control.

| lead | source | eligible | retained | retained_features |
| --- | --- | --- | --- | --- |
| 1 | SEARCH | 3 | 1 | search_use |
| 1 | YOUTUBE | 9 | 8 | yt_top_log ; yt_video_log ; yt_hhi ; yt_persistence ; yt_iqr_log ; yt_monthly_cv ; yt_top_dlog ; yt_top_ewma05 |
| 1 | APPLE | 5 | 5 | app_all_log ; app_all_low_rating ; app_all_mean_rating ; app_reporting_log ; app_reporting_low_rating |
| 1 | AMAZON | 6 | 4 | amazon_rating_log_level ; amazon_review_log_level ; amazon_review_dlog ; amazon_star_rating |
| 2 | SEARCH | 3 | 3 | search_purchase ; search_use ; search_competition |
| 2 | YOUTUBE | 9 | 5 | yt_top_log ; yt_persistence ; yt_iqr_log ; yt_monthly_cv ; yt_top_dlog |
| 2 | APPLE | 5 | 2 | app_reporting_log ; app_reporting_low_rating |
| 2 | AMAZON | 6 | 4 | amazon_rating_dlog ; amazon_review_log_level ; amazon_star_rating ; amazon_rank_improvement |
| 3 | SEARCH | 3 | 3 | search_purchase ; search_use ; search_competition |
| 3 | YOUTUBE | 9 | 6 | yt_top_log ; yt_reply_share ; yt_hhi ; yt_persistence ; yt_iqr_log ; yt_monthly_cv |
| 3 | APPLE | 5 | 3 | app_all_log ; app_reporting_log ; app_reporting_low_rating |
| 3 | AMAZON | 6 | 3 | amazon_rating_dlog ; amazon_review_log_level ; amazon_star_rating |

Total alternative-data features retained are 18/23, 14/23 and 15/23. The feature plans are genuinely joint multi-feature models. Their retained counts are not economic weights, and their large size relative to the short quarterly history remains a selection-stability limitation. The current greedy single-deletion method is not an exhaustive search of all small-feature subsets and does not establish a global optimum.

Lead-one Search retains only `search_use`; YouTube retains eight measures including comment change and continued video-comment activity; Apple retains five written-review/rating measures; Amazon retains four rating/review/score measures. Apple does not contain verified download history. YouTube persistence does not measure patient retention. Amazon remains an accessory-market proxy.

### 34.5 Conditional source-removal evidence

Positive `MAE_change_after_removal` means removing that source hurts the selected procedure. Negative means removal improves it. These conditional results are not additive percentages or causal effects.

| lead | source_removed | full_MAE | removed_MAE | MAE_change_after_removal |
| --- | --- | --- | --- | --- |
| 1 | SEARCH | 79.379481 | 80.330533 | 0.951052 |
| 1 | YOUTUBE | 79.379481 | 78.402461 | -0.977020 |
| 1 | APPLE | 79.379481 | 84.061332 | 4.681851 |
| 1 | AMAZON | 79.379481 | 77.806975 | -1.572506 |
| 2 | SEARCH | 59.102798 | 59.104181 | 0.001383 |
| 2 | YOUTUBE | 59.102798 | 55.145696 | -3.957101 |
| 2 | APPLE | 59.102798 | 65.187075 | 6.084277 |
| 2 | AMAZON | 59.102798 | 50.158960 | -8.943838 |
| 3 | SEARCH | 33.462978 | 33.678655 | 0.215677 |
| 3 | YOUTUBE | 33.462978 | 19.148316 | -14.314662 |
| 3 | APPLE | 33.462978 | 41.350076 | 7.887098 |
| 3 | AMAZON | 33.462978 | 39.600965 | 6.137987 |

Apple removal worsens the selected procedure in all three leads. YouTube removal improves it in all three, despite many YouTube features surviving inner selection. Amazon has mixed evidence, and Search changes are small. This is direct evidence that selection and demonstrated out-of-sample usefulness are different questions; it is not an instruction to delete these sources retrospectively and claim a freshly validated winner.

### 34.6 Previously seen Q2/Q3 confirmation

Both targets retain the existing May 24, 2026 forecast origin. They are historical confirmation cases already inspected in the project, not new blind tests. New long-history RF results are:

| target_quarter | variant | actual_usd_m | point_usd_m | absolute_error_usd_m | absolute_pct_error |
| --- | --- | --- | --- | --- | --- |
| 2026Q2 | Financial | 933.400000 | 959.386239 | 25.986239 | 2.784041 |
| 2026Q2 | Matched V1-method | 933.400000 | 942.245007 | 8.845007 | 0.947612 |
| 2026Q2 | Joint selected | 933.400000 | 911.726349 | 21.673651 | 2.322011 |
| 2026Q3 | Financial | 969.800000 | 977.808335 | 8.008335 | 0.825772 |
| 2026Q3 | Matched V1-method | 969.800000 | 961.802184 | 7.997816 | 0.824687 |
| 2026Q3 | Joint selected | 969.800000 | 992.285965 | 22.485965 | 2.318619 |

For Q2, selected RF beats its own financial baseline but loses to matched V1. For Q3, selected RF loses to both financial and V1. Do not reuse the uploaded short-run Q3 selected APE of 0.4054% as the replay result: this replay reports 2.3186%. Lead-one changes include the longer training history; the unexplained RF replay differences described below also mean unchanged-horizon changes cannot be treated as new-data improvements.

### 34.7 Forward snapshot

All forward results retain the source forecast as-of timestamp recorded above. Q4 2026 is a current-quarter estimate; Q1/Q2 2027 are future-quarter forecasts. Their actuals are unknown, so no realized accuracy is scored. Forward training counts are 18/17/16 quarters.

| target_quarter | variant | point_usd_m | p10 | p90 | p025 | p975 |
| --- | --- | --- | --- | --- | --- | --- |
| 2026Q4 | Financial | 945.263704 | 866.635374 | 1031.025845 | 827.695255 | 1079.531945 |
| 2026Q4 | Matched V1-method | 971.713576 | 884.378461 | 1067.673305 | 841.369849 | 1122.249954 |
| 2026Q4 | Joint selected | 924.896072 | 712.752960 | 1200.181258 | 620.924748 | 1377.675388 |
| 2027Q1 | Financial | 946.727571 | 860.550969 | 1041.533999 | 818.154129 | 1095.506410 |
| 2027Q1 | Matched V1-method | 961.903995 | 874.628502 | 1057.888341 | 831.680344 | 1112.517930 |
| 2027Q1 | Joint selected | 878.762890 | 687.756337 | 1122.816577 | 604.074078 | 1278.360130 |
| 2027Q2 | Financial | 1044.843386 | 961.868555 | 1134.975975 | 920.645931 | 1185.795390 |
| 2027Q2 | Matched V1-method | 1049.581869 | 957.275518 | 1150.788962 | 911.744503 | 1208.257463 |
| 2027Q2 | Joint selected | 961.392525 | 786.213255 | 1175.604177 | 706.796793 | 1307.696351 |

The 80% and 95% ranges are native model-conditional prediction intervals, not empirically calibrated confidence guarantees.

### 34.8 Separate short-window badge increment

The badge experiment uses only lead one, 10 development quarters and the same two outer targets 2025Q4/2026Q1 for financial, fixed core and fixed core-plus-badge variants. No small-feature reselection occurs, and it does not shorten the primary sample.

| model_id | scored_quarters | core_MAE | core_plus_badge_MAE | MAE_improvement_from_badge |
| --- | --- | --- | --- | --- |
| M1_STATE | 2 | 81.751553 | 81.851498 | -0.099945 |
| M2_GAM | 2 | 70.352008 | 70.346466 | 0.005543 |
| M3_BART | 2 | 28.277795 | 29.525110 | -1.247315 |
| RF | 2 | 20.896091 | 20.479360 | 0.416731 |

Badge addition lowers RF MAE by only 0.416731 million in this short window; it barely changes GAM and worsens State/BART. All four core-plus-badge variants remain worse than their matched financial baseline. The isolated Q2 RF confirmation improves, but it is one previously seen quarter. This is insufficient support for making badge a required primary feature. Badge values are overlapping purchase-band lower bounds, not measured calendar-month sales.

### 34.9 MAE and supplementary interval scoring

MAE of the predictive median remains the original selection criterion. As a reporting-only addition, weighted interval score (WIS) was calculated from the saved median and two central intervals, following Section 33 reference [M3]. Nothing was refitted or selected using WIS.

For interval level 1-alpha, `IS_alpha = (upper-lower) + (2/alpha)*max(lower-actual,0) + (2/alpha)*max(actual-upper,0)`. With the saved 80% and 95% intervals, `WIS = (0.5*absolute_median_error + 0.1*IS_0.20 + 0.025*IS_0.05) / 2.5`. Lower is better. This is a proper weighted interval score at two levels, not an evaluated full-distribution CRPS.

| lead | Model | n_quarters | WIS_two_intervals | Coverage 80 | width80 | Coverage 95 | width95 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Financial | 8 | 39.929840 | 2/8 | 150.652573 | 7/8 | 230.879464 |
| 1 | Joint selected | 8 | 44.561800 | 7/8 | 367.393241 | 7/8 | 569.633716 |
| 2 | Financial | 5 | 20.075081 | 4/5 | 189.537162 | 5/5 | 290.766315 |
| 2 | Joint selected | 5 | 32.842358 | 5/5 | 378.703524 | 5/5 | 587.365773 |
| 3 | Financial | 2 | 11.260970 | 2/2 | 189.240635 | 2/2 | 290.190410 |
| 3 | Joint selected | 2 | 27.672456 | 2/2 | 378.208014 | 2/2 | 585.153960 |

At lead one, selected RF covers 7/8 actuals in its nominal 80% interval, compared with 2/8 for financial RF, but its average interval is 367.393 million wide versus 150.653 million. Its WIS is worse (44.561800 versus 39.929840). Selected RF also has worse WIS at leads two/three. Better coverage alone does not show better uncertainty estimates. The inherited RF variance heuristic and exclusion of feature-selection/source-measurement uncertainty remain disclosed.

### 34.10 Reproducibility findings and limits

Two distinct issues must remain separate:

1. **Forecast-time random seeds:** the original `_jd_fit` includes the complete `forecast_origin` timestamp in RF/BART seeds. Simply rerunning at a new wall-clock time can change future model fits even with the same source data. The replay keeps the original submitted as-of timestamp to prevent that specific change; it does not silently alter the numerical protocol.
2. **Observed cross-environment RF replay differences:** the exported quarterly and financial table values are identical. The same-sample lead-two/three training identities match. State/GAM/BART agree to roundoff, but some RF results do not. Fixed-feature/reference RF point differences reach 1.670080 million; divergent selected-procedure paths produce a maximum point difference of 37.144159 million in a source-removal arm. The lead-two final retained set also changes. Exact cause is not established. Library/runtime behavior, floating-point reconstruction and tie handling are possible explanations, not confirmed findings.

| model_id | comparison_group | matched_predictions | differences_above_1e_8 | maximum_absolute_difference_usd_m | same_feature_order | same_training_identity |
| --- | --- | --- | --- | --- | --- | --- |
| M1_STATE | Fixed-feature/reference | 126 | 0 | 0.000000 | True | True |
| M2_GAM | Fixed-feature/reference | 126 | 0 | 0.000000 | True | True |
| M3_BART | Fixed-feature/reference | 126 | 0 | 0.000000 | True | True |
| RF | Fixed-feature/reference | 126 | 24 | 1.670080 | True | True |
| RF | Selected procedure | 35 | 14 | 37.144159 | False | True |

The 1e-8 difference threshold in the table is only a reporting tolerance, not a model-selection rule. `05D_review_replay_differences.csv` preserves all 539 same-sample paired forecasts. Do not credit lead-two/three numerical differences to longer lead-one history, badge separation or a data refresh. Do not claim exact cross-environment RF reproduction. Original uploaded results and replay results remain separate artifacts.

Historical source discovery/mapping is still retrospective rather than certified point-in-time. Appkittie still has no eligible long-history model series. Present evidence cannot establish a stable percentage contribution for each source, an empirically calibrated 80% success probability, or a universal model optimum.

### 34.11 Deliverables and immediate next action

- `DXCM_05D_Long_History_Review.html`: complete readable result, all primary comparisons, retained features, source-removal evidence, Q2/Q3 confirmation, dated forward forecasts, separate badge experiment and added WIS/replay-difference review.
- `DXCM_05D_Long_History_Results_20261202.zip`: actual result tables/receipt, source export, exact maintained notebook, replay and reporting scripts, and concise execution instructions. Opening the HTML requires no model rerun.
- Updated canonical `DXCM_RESEARCH_MASTER_CONTEXT.md`: this completed checkpoint, preserving earlier decisions and source research.

The available-data midpoint model is now computed and reviewable. Do not send the user back to unchanged 03F/03G/05D runs. Next project work is to connect the dated U.S. revenue estimates to the existing business/financial research and produce a candid work-sample narrative. Before making a public exact-reproducibility claim, resolve or explicitly preserve the RF cross-environment limitation. A regularized challenger or different selection method remains a proposed controlled experiment, not a silently adopted redesign or a requirement to discard the completed result. No public posting has occurred.


## 35. Current release narrowed to 2026 Q4 — December 2, 2026

### 35.1 User decision and exact interpretation

The user requested that every current model forecast the same quarter, 2026Q4, and asked what remains to complete the project. The current publication target is therefore **2026Q4 only**, across State, GAM, restricted BART, RF, all 16 fixed financial-plus-source subsets, and the existing RF joint-selection/diagnostic variants.

This is a scope decision. The prior Q1/Q2 2027 forecasts are retained in the archived long-history evidence package; they are neither relabelled as Q4 forecasts nor counted as extra Q4 observations. The scope does not remove unfavorable historical results or reinstate a simplicity rule, fixed source percentages or an overall composite score.

The project uses known quarterly predictors to estimate a later revenue quarter. Absence of future predictor observations does not make longer direct forecasts mathematically impossible: a model can relate observed X at quarter q to revenue at q+h. This is the existing `make_examples` design. The textbook's section 7.6, “Building a predictive regression model”, describes this lagged-predictor construction: [Hyndman and Athanasopoulos, Forecasting: Principles and Practice](https://otexts.com/fpp3/regression.html). The Q4 focus is a choice of the current usable research scope, not a claim that longer horizons cannot be calculated.

Current Q4 features are from 2026Q3. At the December 2 publication date, Q4 is already underway: describe the output as a **Q4 current-quarter revenue estimate based on the preceding complete quarter's features**, or a one-quarter-ahead target relative to the feature quarter. Do not claim an already-implemented live nowcast using partial Q4 monthly signals.

### 35.2 What was actually changed and delivered

`DXCM_2026Q4_Forecast_Review.html` was generated directly from the completed Section 34 replay. It contains all 77 saved Q4 rows, including 64 fixed algorithm/source combinations, with their same-sample lead-one historical scores, feature retention, intervals and limitations. All rows have feature quarter 2026Q3, target 2026Q4, 18 training quarters and the retained source forecast origin `2026-12-02T15:07:31.595444+00:00`. There were **zero new model fits and zero acquisition calls** in this scope update.

The maintained notebook now displays `05D Q4-FOCUS V1 | LONG HISTORY + DATE FIX | 2026-12-02`. In `jd_confirm_or_forecast`, only the FORWARD target map changes to `{1: "2026Q4"}`. Historical confirmation maps and numerical engines remain unchanged. Scope metadata is included before the provenance/signature hashes so future outputs identify the new publication policy. Authored explanation and report headings now state Q4-only and identify the old Q3 confirmation's different horizon.

New notebook SHA-256: `5cf77dd212ff028b88ca7c0b041190d32feba27c4a8d32740ad25f4df939b0ed`.

Only changed code cells were compiled and the precise source diff was inspected. No full notebook rerun or blanket notebook validation was performed. The source notebook and prior reproducibility ZIP remain intact. Downloading the maintained notebook is for future executions; **the Q4 report is already available and does not require Run All**.

### 35.3 Q4 output and fair historical comparison

The main historical comparison now uses the existing eight lead-one quarters, 2024Q2–2026Q1. Keep MAE of the predictive median as the primary criterion and existing uncertainty/paired/source-removal diagnostics alongside it. Do not calculate Q4 forecast accuracy before the actual revenue is available.

Useful parallel candidates, in USD millions:

| Candidate | Q4 median | Q4 native 80% interval | Same-window historical MAE |
| --- | --- | --- | --- |
| State financial reference | 966.534060 | 869.489676–1075.402766 | 78.412577 |
| GAM financial + YouTube + Amazon | 907.400899 | 823.128418–1008.359095 | 75.679089 |
| RF jointly selected features | 924.896072 | 712.752960–1200.181258 | 79.379481 |

State is the lowest observed financial-only reference in this window. The GAM combination is the lowest observed fixed source combination. RF selection remains the explicit multi-feature selection experiment. These are useful comparisons, not an adopted ensemble or a newly independent winner test. Full tables remain visible rather than choosing only favorable examples.

### 35.4 Q2/Q3 must not silently mix horizons

The original confirmation protocol used Q1 features and a May 24 origin for both targets. Q2 is one quarter ahead of the feature quarter; Q3 is two. The old Q3 result is therefore not another one-quarter confirmation of the Q4-focused task.

To complete comparable confirmation, reuse the existing Q2 lead-one result and perform only the missing Q3 lead-one calculation using Q2 features, a recorded origin after the required Q2 financial release, and labels known at that origin. Preserve the pre-Q2 feature plans; do not reselect on Q2/Q3 actual outcomes. Both outcomes remain previously seen historical confirmation, never a new blind test. This narrow Q3 calculation is **pending**, not performed or implied by the scope-only report.

### 35.5 Bounded completion work

1. **Close the one-quarter model evidence.** Reuse the completed eight-quarter comparison and Q2 confirmation, add the matching Q3 lead-one confirmation, and resolve or bound the existing RF cross-environment discrepancy. Establish repeatability for the same data snapshot and forecast origin. Preserve current source/point-in-time limitations. No blanket notebook rerun is a prerequisite.
2. **Make feature value intelligible.** Present retained joint features, the reason for exclusions, correlations/redundancy, and conditional source-removal effects alongside actual predictive gains and failures. Do not invent causal retention metrics or source percentages. A different regularized selection method is a separate proposed experiment, not silently adopted here.
3. **Complete the financial and investment case.** Use the Q4 U.S. estimate with independently supported international assumptions, margins, expenses, cash flow and valuation. State assumptions for bull/base/bear financial scenarios. Multi-year valuation needs explicit financial scenarios; it does not require claiming that the current alternative-data model predicts distant quarters reliably. Compare with expectations only when target geography, metric and observation date match.
4. **Deliver the work sample.** A coherent English research report, a financial/valuation Excel workbook, an intelligible GitHub reproduction route, and concise LinkedIn/interview material explaining the hypothesis, pipeline, evidence, limitations and decision relevance. Continue the existing project/report structure; avoid another notebook for every minor check. Public posting and messaging remain separate user-directed actions.

The immediate next modeling task is the small Q3 one-quarter confirmation and RF repeatability issue, after which the main work is financial interpretation and presentation. Buying another source or refreshing unchanged collectors is not required to review the current Q4 result. Preserve the distinction between prepared code, executed predictions and work still pending.


## 36. Complete English V2 release and comparable confirmation — December 2, 2026

### 36.1 User request and release scope

The user requested a complete English V2, including a clear README with graphs, written in simple high-school English. The story must explain the research question, its purpose, each execution stage, the actual results, and the limits. The attached five-area research diagram is a V3 reference: equity research is the main purpose; alternative data provides evidence; quantitative research tests it; stock selection and quantitative strategy research are future applications.

The package is `DXCM_Research_V2_English_20261202.zip`. Start with `README.html` or `README.md`. The README has seven figures: the research workflow, all 16 source combinations across four algorithms, quarterly RF gains and losses, retained-feature counts, comparable Q2/Q3 errors, Q4 medians and native intervals, and the V3 research map. Current documentation, working notebook explanations, and authored UI text are English. Historical raw values and original frozen evidence are preserved.

The release integrates the available financial, product, collection, preparation, feature, modeling, and reporting stages. It includes actual aggregate inputs and completed model outputs, not the complete original raw vendor caches. The English V1 investment report/workbook and earlier operating bridge are retained with their original vintage. A new Q4-linked V2 valuation has not been claimed or fabricated.

### 36.2 Comparable Q3 one-quarter confirmation actually completed

The narrow calculation reuses the original notebook's date schedule: August 24, 2026 at 16:00 UTC, Q2 features, 17 training quarters through Q2, and Q3 as the one-quarter target. The latest required Q2 training label was available July 31 at 04:00 UTC under the existing release rule. Q3's label was unavailable at that origin. The final pre-Q2 feature plans remain frozen; no feature reselection used the Q2/Q3 answers.

The calculation produced 77 new Q3 candidate/diagnostic predictions. It reused 77 saved Q2 predictions, yielding 154 comparable rows. The original May-origin Q3 lead-two record remains separate. Both actual outcomes had already been seen during the wider project, so neither is described as a new blind test.

All errors are USD millions:

| Candidate | Q2 absolute error | Q3 one-quarter absolute error | Two-quarter MAE |
| --- | ---: | ---: | ---: |
| RF financial | 25.986239 | 27.754099 | 26.870169 |
| RF jointly selected | 21.673651 | 74.828056 | 48.250854 |
| Matched RF V1 method | 8.845007 | 24.659077 | 16.752042 |
| GAM financial + YouTube + Amazon | 14.877163 | 57.966729 | 36.421946 |
| State financial | 16.725839 | 46.016319 | 31.371079 |

Selected RF's Q3 median was 894.971944 against an actual 969.8, giving 7.7158% absolute percentage error. Financial RF's median was 942.045901. The earlier eight-quarter RF MAE improvement does not establish stable predictive superiority. This failure is displayed in the README and current Q4 review, not hidden in an appendix.

Keep the two-quarter confirmation scores separate from the earlier eight-quarter outer scores. Do not silently combine them into a new selection objective, choose a new winner from the confirmation, or change the existing Q4 values. The current release retains all 77 Q4 rows with the original forecast snapshot and Q3 feature quarter.

### 36.3 RF reproducibility bounded, not universally resolved

Two same-input, same-origin, same-seed RF repeat checks were performed in the recorded current runtime: financial and full-core Q3 cases. Their medians and 80%/95% endpoints repeated exactly. This is a limited positive result, not a blanket cross-platform reproducibility claim.

The previously largest fixed-arm discrepancy was also checked with round-trip and default CSV parsing. For RF lead three, 2025Q4, F_YOUTUBE_AMAZON, the user-submitted point was 851.251832 while both current parsing routes reproduced the saved replay point of 849.581752. Tiny parsed-value differences did not explain that original discrepancy. The earlier cross-environment cause remains unresolved.

No broad notebook verification was run. The closure used 77 necessary Q3 fits plus four bounded RF diagnostics. Current-runtime evidence and unresolved earlier differences remain separately documented in `MODEL_CLOSURE.md` and the saved CSV receipts.

### 36.4 Reproduction and presentation boundaries

The current 05D Q4 notebook remains byte-identical to Section 35, SHA-256 `5cf77dd212ff028b88ca7c0b041190d32feba27c4a8d32740ad25f4df939b0ed`. English presentation overlays for older notebooks change authored text, comments, or UI strings; their numerical structures are preserved and stale outputs are cleared in the presentation copies. Frozen original evidence stays intact.

`python scripts/run_v2_model_snapshot.py` is the portable current-snapshot route. It uses the saved exported inputs, no vendor API calls, and the original forecast timestamp. The wrapper was compiled and compared with the previously executed replay route; it was not executed as another full model run during packaging. The earlier full run and new narrow Q3 closure have actual completed receipts. Reading the saved report requires neither replay.

The complete English package, standalone README HTML, current Q4 report, and updated master context are the deliverables. The README explains the financial V1 reference status, data availability, time-order limits, small sample, feature meaning, and interval limits. No preset source weights, simplicity rule, new alpha search, composite score, or unapproved winning model was introduced. No public publication, posting, or messaging occurred.

### 36.5 Next research direction

The next substantive company step is a refreshed financial case: link U.S. revenue scenarios to supported international assumptions, margins, costs, working capital, reinvestment, cash flow, value, and risk. V3 also proposes prospective snapshots, clearer operating measures, one controlled model challenger at a time, and a same-date comparison with market expectations. Broader stock selection and trading-strategy research require their own company coverage, decision rules, risk measures, and costs.

Continue researching relevant primary papers and existing applications, but turn each idea into a named proposed experiment with a clear target and evaluation rule before changing the completed V2. Do not respond to an unfavorable result by changing the scoring rule or adding data indiscriminately. The user needs clear explanations and concrete deliverables, not unnecessary notebook reruns or more fragmented handoffs.


## 37. Professional notebook and test cleanup — December 2, 2026

### 37.1 User intent and scope

The user asked to clean up the tests and notebooks so the project looks more professional. This is a repository organization and presentation change. It does not introduce a new modeling experiment, scoring rule, selected feature set, or forecast.

The main notebook folder now has two clear entry points:

- `notebooks/01_research_walkthrough.ipynb`: the readable project story and results, in simple English.
- `notebooks/05D_dxcm_joint_feature_model.ipynb`: the current implementation, at its original path and exact SHA-256 `5cf77dd212ff028b88ca7c0b041190d32feba27c4a8d32740ad25f4df939b0ed`.

Fourteen supporting financial, source, collection, and preparation notebooks are grouped under `notebooks/workflows/`. Nine historical notebooks are under `archive/notebooks/`, including three setup references in its `reference/` subfolder. The notebook index records every filename and role. Archival notebooks retain their original bytes and historical meaning.

This reorganization applies to the English release package. It does not move the user's original local collection project or raw vendor caches. Extract the reorganized release into a fresh directory when reviewing it, so files from the older flat layout do not remain as duplicates.

### 37.2 Clean presentation notebook

The walkthrough has 16 cells, seven read/display code cells, 14 saved table/text outputs, and links to the seven existing figures. It reads actual saved CSV results, including joint feature retention, all fixed comparisons, eight-quarter scores, the Q3 confirmation failure, native intervals, and Q4 estimates. It contains no new model engine or embedded raw-data snapshot.

Only its seven read/display cells were executed. There were no model fits or source API calls. The outputs make the notebook understandable without asking a reviewer to start a full research run. The full evidence and model source remain linked from the README and guides.

### 37.3 Useful existing tests and the path fix

The old `tests/legacy/` location broke the existing `parents[1]` root assumption, which pointed to `tests/src` and `tests/config`. Three existing offline modules now sit directly under `tests/`, restoring the expected root:

| Module | Existing checks | Coverage |
| --- | ---: | --- |
| test_verified_competitive_intelligence.py | 12 | Product identities, aliases, roles, provenance, and source history |
| test_demand_timeseries_v1.py | 11 | Missing months, duplicate profiles, dates, and lineage |
| test_crossplatform_evidence_v1.py | 10 | Source meaning, fake-provider parsing, cache behavior, and disabled network defaults |

All 33 checks passed in the focused post-move run. No assertions or existing test source bytes were changed. Twelve checks are plain functions and the others use unittest classes, so `tests/run_offline_checks.py` collects both styles using the standard library. It adds no new test cases. `pytest.ini` limits optional pytest collection to the active tests.

The command is `python tests/run_offline_checks.py`, after installing `requirements-tests.txt` when needed. That file keeps the original source dependency constraint `requests>=2.31,<3`. During verification, the runtime used an existing genuine requests 2.32.3 installation from the system package directory, appended after the current runtime dependencies. Nothing was installed, mocked as a missing dependency, or fetched from a source API.

Seven older test modules and the demo-input generator are preserved unchanged in `archive/tests/`. Two of those financial scripts execute notebook cells through their main functions, so they are not ordinary unit-test cases and are not part of default collection. Passing the active software checks does not establish model accuracy or stable superiority over the financial baseline; those questions remain governed by the saved research comparisons.

### 37.4 Minimal source-workflow repairs and verification

Moving supporting workflows required four root-discovery repairs: financial preparation, verified competitive intelligence, comparative demand time series, and cross-platform evidence. Those setup cells now find the existing project markers in ancestor folders. Only those four changed code cells were compiled; no supporting notebook was executed. Existing financial QA and 03G input/project guards were preserved. Supporting notebooks received short English purpose notes and the two financial save-location instructions were updated.

The original 05D, model input/output files, and frozen reproduction directory stay unchanged. This preserves the numerical evidence, including unfavorable comparisons. The prior original release archive is retained as the cleanup baseline. Move maps, source hashes, and the focused test receipt document what changed.

### 37.5 Handoff

The current English V2 ZIP and standalone README HTML are updated in place. Start with the README, then the result walkthrough. Use the optional model replay only for an intentional recalculation. Keep research questions, source semantics, Q4-only publication, MAE selection, and the honest Q3 failure conclusion as recorded in Sections 35–36. A new valuation or prospective model experiment remains separate future work.
