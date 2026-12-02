# Methods and Results

## The question

**Can public signals about Dexcom products improve a forecast of Dexcom's U.S. revenue?**

The starting point is a model that uses financial information. The study then adds search activity, YouTube comments, Apple app reviews, and Amazon accessory history. It asks whether these added signals reduce forecast errors on the same historical quarters.

This is one part of a broader equity research project. Equity research studies a company's business, growth, profits, cash flow, value, and risks. A more accurate revenue estimate can help that work. It does not, by itself, show that a stock is cheap or that a trade will make money.

The current V2 forecast target is **2026 Q4 U.S. revenue**, in **USD millions**. The main comparison uses one-quarter-ahead targets relative to the feature quarter. The saved Q4 forecast uses Q3 features and a December 2, 2026 data snapshot. Q4 was already in progress on that date, so the output is also a current-quarter estimate. It does not yet use partial Q4 monthly data to update the estimate in real time.

Start with the [Q4 report](../reports/q4/DXCM_2026Q4_Forecast_Review.html) for the tables and ranges. Read the root [README](../README.md) for the full project path.

## 1. What the sources actually measure

Each source gives a different view of the business. Each also has limits.

| Source | What enters the current study | Why it may help | What it does not establish |
| --- | --- | --- | --- |
| Financial information | The existing financial controls and released revenue history | Past company results provide a clear starting point | Future revenue is not already known |
| Search | Purchase, use, and competition search series | Changes in interest may appear before a revenue change | A search is not a sale or a unique patient |
| YouTube | Dated comments and measures of activity across videos | Comments may show product interest, use, questions, or problems | Continued comments are not patient retention; current views and likes are not past quarterly flows |
| Apple app reviews | Written review counts, ratings, low-rating shares, and app-role coverage | Reviews may show changes in product experience or app use | These are not download counts or active-user counts |
| Amazon through Keepa | Accessory rating, review, rank, price, and purchase-band history, subject to feature eligibility | Accessories may provide indirect evidence of product use | Accessories are not Dexcom device sales; purchase bands are not exact calendar-month unit sales |
| Appkittie | A separate record of available app estimates and their gaps | It shows what the provider supplied | The short history and unresolved metric meaning are not treated as a verified long download series |

These are **proxies**: indirect measurements that may help answer a business question. The target is U.S. revenue. Source geography and coverage still need their own labels; a U.S. target does not make every online observation a U.S. customer record.

The wider project also collects and studies text. The current 05D comparison does not treat unvalidated text labels as proven measures of adoption, retention, or revenue.

**Evidence:** [source status](../data/model_results/05D_current_source_status.csv), [feature dictionary](../data/model_results/05D_feature_dictionary.csv), and [raw metric audit](../data/model_results/05D_raw_metric_audit.csv).

## 2. How raw observations become features

A **feature** is a number that a model can use. The workflow groups observations into quarters and makes several views of each source.

| View | Simple meaning | Example in the current model |
| --- | --- | --- |
| Level | How much activity was observed? | Number of top-level YouTube comments |
| Change | Did activity rise or fall? | Change in comment count from one quarter to the next |
| Share | How much of the total belongs to one part? | Share of low-rated Apple reviews |
| Spread | Was activity similar across items or uneven? | Difference between the middle ranges of comments per video |
| Concentration | Did a few videos account for most comments? | Video comment concentration |
| Persistence | Did activity continue across quarters? | Continued comment activity on videos |
| Variation over time | Was activity steady or uneven during the quarter? | Month-to-month variation in comments |
| Smoothed trend | What does the recent direction look like after reducing some short-term noise? | A smoothed comment-count series |

Some counts use `log(1 + count)`. This reduces the gap between very large and small counts while keeping zero counts usable. A change in this transformed value measures movement in the count. It should not be read as an exact percentage growth rate.

The existing smoothing feature uses a fixed alpha of 0.5. Here, alpha controls how much weight the recent observation receives in the smoothed series. It is different from a model penalty or a source's percentage contribution. V2 did not run a new alpha search.

Missing history remains missing. The workflow does not create old download data or turn missing values into zero activity. A candidate must pass the existing history and variation rules before it enters a comparison.

The feature dictionary records names and transformations. The feature statistics and correlation tables help show coverage, variation, and overlap. A high correlation is a description of the sample; it is not proof that a feature improves a forecast.

**Evidence:** [feature definitions](../data/model_results/05D_feature_dictionary.csv), [eligibility](../data/model_results/05D_candidate_eligibility.csv), [feature statistics](../data/model_results/05D_pretest_feature_statistics.csv), and [feature correlations](../data/model_results/05D_pretest_feature_correlations.csv).

## 3. How the comparison is kept fair

### Start with the same target and quarters

The study compares models on the same revenue definition and the same target quarters within each forecast distance. This matters because an easy two-quarter period cannot fairly be compared with a more difficult eight-quarter period.

One Amazon feature, the purchase-badge level, had a shorter history. Requiring it in every model reduced the main one-quarter study to two validation quarters. V2 moved that one feature into a separate matched short-window experiment. The other eligible Amazon features stayed in the main study.

The resulting one-quarter study has:

- **16 development quarters** available for the final pre-Q2 feature plan.
- **8 outer validation quarters**, from 2024 Q2 through 2026 Q1.
- **18 training quarters** for the saved Q4 forward forecast, when later released financial labels are available.

These numbers refer to different tasks. They are not competing counts of one sample.

There are only 24 quarterly U.S. revenue labels in the supplied financial history. Thousands of comments do not create thousands of separate company revenue outcomes. After date and feature restrictions, the effective model sample is smaller.

**Evidence:** [history design](../data/model_results/05D_history_design_preflight.csv), [common sample ledger](../data/model_results/05D_common_sample_ledger.csv), and [forward forecasts](../data/model_results/05D_forward_forecasts.csv).

### Compare every source combination

Financial information is present in every fixed comparison. Each of the four added sources can be included or excluded. That gives `2 × 2 × 2 × 2 = 16` combinations, including financial information alone.

The study applies all 16 combinations to four existing algorithms:

| Algorithm | Plain-English description | Role in V2 |
| --- | --- | --- |
| State model | A statistical model that follows changes over time | Tests the fixed source combinations |
| Constrained GAM | A model that combines controlled, smooth relationships | Tests the fixed source combinations |
| Restricted BART | A small, constrained Bayesian tree model | Tests the fixed source combinations; it is the project's existing restricted implementation |
| Random forest, or RF | A model that combines many decision trees | Tests fixed combinations and also selects small features jointly |

This gives **64 fixed algorithm/source combinations**. Extra financial-coverage, V1-reference, selected-feature, and source-removal rows are also retained. The current Q4 export has 77 rows in total. Extra diagnostic rows are not new independent test observations.

### Select features inside the past, then score the next quarter

The time order is important. A **rolling comparison** repeatedly trains on earlier information and checks a later quarter.

Within each historical outer evaluation, the RF selection procedure uses earlier inner comparisons. It starts with all eligible small features. It tries removing one feature at a time. A removal is accepted only when the earlier average MAE becomes strictly lower. When no single removal helps, it stops. An exact tie keeps the current set.

The final feature plans used for confirmation and forward forecasts are selected using development targets through **2026 Q1**. Those feature lists are then frozen. Later model fitting may use newly released labels at the forecast date, but the frozen list is not selected again using the Q2 or Q3 answer.

This method can keep many features together. It does not test every possible subset of all small features, so it cannot claim a global optimum. The other three algorithms do not perform this small-feature selection in the current release.

There is no 5% preference for simpler models, fixed source-weight split, or new overall score across horizons. The time-order method follows the general idea of [rolling-origin evaluation](https://otexts.com/fpp3/tscv.html). The project's historical source limits are discussed below.

**Evidence:** [frozen feature plans](../data/model_results/05D_frozen_feature_plans.csv), [selection path](../data/model_results/05D_selection_path.csv), and [outer predictions](../data/model_results/05D_outer_predictions.csv).

## 4. How accuracy and uncertainty are measured

### MAE measures the size of the point error

**MAE** means mean absolute error: the average distance between a forecast and the actual result. If MAE is 20, the forecasts were off by USD 20 million on average. It does not mean 20% accuracy or a 20% chance of success.

The current point forecast is the predictive median. Absolute-error scoring fits this choice. A predictive mean would be a different point target. [Gneiting (2011)](https://arxiv.org/abs/0912.0902) explains why the point target and scoring rule should match.

The report also includes RMSE, which gives more weight to large misses; percentage errors; average signed error; and the error in every quarter. These help explain where a model succeeds or fails. They do not silently replace the main criterion after results are known.

### A wider interval can look safer without being more useful

The models produce 80% and 95% prediction intervals. A nominal 80% interval is a range from the model. It is not proof that the model has achieved an 80% success rate.

The report therefore shows both the number of actual results inside each range and the range's width. It also adds **weighted interval score**, or **WIS**. WIS penalizes a range that is too wide and a range that misses the actual result. Lower is better. The score was calculated from saved predictions after fitting; it did not choose features or a winning model. The method follows [Bracher and coauthors (2021)](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618).

This implementation scores the saved median and two interval levels. It does not evaluate every part of the forecast distribution or make the intervals calibrated. The inherited RF interval formula also depends on the number of predictors. That limit remains visible.

**Evidence:** [outer scores](../data/model_results/05D_outer_scores.csv) and [interval scores](../data/model_results/05D_review_interval_scores.csv).

## 5. What the completed one-quarter study found

All errors below are in USD millions, over the same eight historical quarters.

| Candidate | MAE | What this comparison says |
| --- | ---: | --- |
| RF with financial information | 85.98 | Same-algorithm reference for RF |
| RF with all four added sources | 80.45 | Adding the eligible joint feature pool reduced this average error |
| RF after joint small-feature selection | 79.38 | Selection lowered RF error further in this sample |
| Matched RF V1-method reference | 88.05 | The earlier method was refitted on the matched rows |
| State with financial information | 78.41 | A different financial-only algorithm did slightly better than selected RF |
| GAM with financial information | 79.61 | Same-algorithm reference for the GAM combination below |
| GAM with financial information, YouTube, and Amazon | **75.68** | Lowest observed fixed combination in the current one-quarter comparison |

Selected RF improved MAE by **7.68%** against its own financial-only reference. It won four quarters and lost four. It did not become the best model across all algorithms.

The GAM combination improved by **4.93%** against financial-only GAM. It is the lowest observed fixed candidate after examining the table. It is not an independently proven winner for all future quarters. Choosing the best row after seeing many results can itself overfit a small evaluation sample. This concern is explained by [Cawley and Talbot (2010)](https://www.jmlr.org/papers/v11/cawley10a.html).

The longer-horizon experiments remain in the historical records. Selected RF lost to its financial reference at those distances. They have not been converted into extra Q4 tests or hidden to improve the story.

**Evidence:** [all model scores](../data/model_results/05D_outer_scores.csv), [paired-quarter summary](../data/model_results/05D_review_paired_summary.csv), and [historical predictions](../data/model_results/05D_outer_predictions.csv).

## 6. Which small features stayed together?

The final one-quarter RF plan keeps **18 of 23 eligible alternative-data features**. The counts below exclude the financial controls and Apple coverage control.

| Source | Eligible | Retained | Retained feature names |
| --- | ---: | ---: | --- |
| Search | 3 | 1 | `search_use` |
| YouTube | 9 | 8 | `yt_top_log`, `yt_video_log`, `yt_hhi`, `yt_persistence`, `yt_iqr_log`, `yt_monthly_cv`, `yt_top_dlog`, `yt_top_ewma05` |
| Apple reviews | 5 | 5 | `app_all_log`, `app_all_low_rating`, `app_all_mean_rating`, `app_reporting_log`, `app_reporting_low_rating` |
| Amazon | 6 | 4 | `amazon_rating_log_level`, `amazon_review_log_level`, `amazon_review_dlog`, `amazon_star_rating` |

These features enter together. Their counts are not source percentages, and retention is not proof that every feature helps on later data.

The source-removal experiment makes this clear. It removes one source and applies the selected procedure again. For the one-quarter task:

| Source removed | Change in MAE after removal | Reading |
| --- | ---: | --- |
| Search | +0.95 | Removing it made the error slightly larger |
| YouTube | −0.98 | Removing it made the error smaller |
| Apple reviews | +4.68 | Removing it made the error larger |
| Amazon | −1.57 | Removing it made the error smaller |

This is a conditional result for this procedure and sample. It does not say that YouTube or Amazon is always useless. The best fixed GAM combination includes both. It shows that usefulness can depend on the algorithm, the other features, and the quarter being predicted.

The removal effects do not add up to 100%. They are not causal effects on customer growth. A high retained-feature count is also not a confidence score.

**Evidence:** [retained features](../data/model_results/05D_retained_by_source.csv), [retention stability](../data/model_results/05D_retention_stability.csv), and [source removal](../data/model_results/05D_source_removal.csv).

## 7. What the intervals add to the conclusion

| One-quarter RF candidate | 80% interval hits | Average interval width, USD millions | WIS |
| --- | ---: | ---: | ---: |
| Financial-only | 2 of 8 | 150.65 | **39.93** |
| Jointly selected | 7 of 8 | 367.39 | 44.56 |

The selected model covered more actual outcomes, but its ranges were much wider. Its WIS was worse. The point forecast improved against the same RF baseline, while its overall interval score did not.

This is why the project reports both accuracy and uncertainty. A single attractive percentage would miss that difference.

**Evidence:** [interval scores](../data/model_results/05D_review_interval_scores.csv).

## 8. Q2/Q3 confirmation and the saved Q4 estimate

The original Q2 and Q3 confirmation records used the same May 24 forecast date and Q1 features. Therefore Q2 was a one-quarter target and Q3 was a two-quarter target. Both actual outcomes had already been seen during the project. They are historical confirmation cases, not fresh blind tests.

A comparable Q3 one-quarter confirmation has now been completed. It uses Q2 features, 17 training quarters through Q2, and the original notebook's August 24, 2026 forecast date. That date comes from the existing quarterly schedule; it is not a newly selected date or a claimed earnings-release date. The required training labels were available by that date under the existing release-date rule. The feature plans remain frozen before Q2. The new record is separate from the original May-origin Q3 two-quarter forecast.

| Candidate | Q2 absolute error | Q3 one-quarter absolute error | Two-quarter confirmation MAE |
| --- | ---: | ---: | ---: |
| RF financial | 25.99 | 27.75 | 26.87 |
| RF jointly selected | 21.67 | **74.83** | **48.25** |
| Matched RF V1 method | 8.85 | 24.66 | 16.75 |
| GAM with financial information, YouTube, and Amazon | 14.88 | 57.97 | 36.42 |
| State financial | 16.73 | 46.02 | 31.37 |

The joint RF model did worse than its financial reference in this comparable Q3 check. The GAM combination that had the lowest earlier eight-quarter MAE also had a larger Q3 error than the financial references shown here. This is an important failure case: the earlier average improvement did not carry over reliably to the confirmation quarters.

Keep this two-quarter table separate from the eight-quarter historical comparison. Combining them into a new score after seeing the outcomes would change the evaluation question. All 77 candidate and diagnostic variants are retained in the new Q3 records. The saved Q4 forecasts are unchanged.

The following saved Q4 estimates use the same December 2, 2026 origin. They are examples of useful candidates to compare, not a newly weighted ensemble.

| Candidate | Q4 median, USD millions | Native 80% interval |
| --- | ---: | --- |
| State financial reference | 966.53 | 869.49–1,075.40 |
| GAM with financial information, YouTube, and Amazon | 907.40 | 823.13–1,008.36 |
| RF with jointly selected features | 924.90 | 712.75–1,200.18 |

Q4 actual revenue is not scored in these forward records. A change in a forecast number is not evidence that the forecast became more accurate.

**Evidence:** [original confirmation records](../data/model_results/05D_Q2_Q3_confirmation.csv), [comparable one-quarter records](../data/model_results/confirmation_one_quarter/05D_Q2_Q3_one_quarter_confirmation.csv), [one-quarter confirmation scores](../data/model_results/confirmation_one_quarter/05D_Q2_Q3_one_quarter_scores.csv), [Q3 execution receipt](../data/model_results/confirmation_one_quarter/05D_Q3_one_quarter_receipt.json), [forward records](../data/model_results/05D_forward_forecasts.csv), and the [Q4 report](../reports/q4/DXCM_2026Q4_Forecast_Review.html).

## 9. Limits that affect how the result should be used

**Historical availability is incomplete.** A comment can carry an old publication date even when it was discovered much later. Product mappings and source coverage can also reflect later knowledge. The project records these limits. It does not claim that every reconstructed historical input was available to an investor at that time. This is the meaning of the unresolved point-in-time limitation.

**The revenue sample is small.** More raw records improve measurement detail, but they do not increase the number of independent revenue quarters. The final RF plan also has many features relative to the short quarterly history.

**Selection can be unstable.** The one-feature-at-a-time method may keep a combination that is not the best possible subset. Looking at the same evaluation quarters repeatedly also weakens claims about a newly chosen winner.

**App history remains limited.** The study does not create 2021–2025 download history from short provider series. Apple review features remain separate from app download estimates.

**Some RF replay differences remain unexplained.** The earlier submitted run and the long-history replay agree on exported inputs and matched training identities, but some RF predictions and selection paths differ. Fixed-feature/reference predictions differed by up to USD 1.67 million in the same-sample comparison. A changed selection path produced a larger difference in a source-removal case. These changes were not counted as benefits from new data. A repeated result within one environment would not, by itself, explain a difference across environments.

**The original seeds depend on the forecast timestamp.** Changing the run's as-of time can change RF/BART random seeds. The saved replay held that timestamp fixed. Repeatability requires the same input snapshot, code, settings, runtime, and forecast origin; any remaining limits must stay visible.

**A narrow repeat check now has a clear result.** Financial RF and full-source RF were each fitted again with the same Q3 matrices, origin, and seed, using fresh caches. Both returned exactly the same point forecast and interval endpoints in the recorded runtime. A bounded CSV-parser check also reproduced the saved replay in one historical case. These checks establish repeatability for the checked cases; they do not explain the earlier cross-environment difference or prove every historical fit will match on another computer.

**Revenue prediction is not a trading strategy.** The current experiment has not shown excess investment returns, market timing skill, or superiority to same-date analyst expectations. Connecting the Q4 estimate to an updated financial and valuation case is separate work.

**Evidence:** [run receipt](../data/model_results/05D_run_receipt.json), [replay differences](../data/model_results/05D_review_replay_differences.csv), [identical-input repeat checks](../data/model_results/confirmation_one_quarter/05D_RF_identical_input_repeatability.csv), [parser check](../data/model_results/confirmation_one_quarter/05D_RF_parser_sensitivity.csv), and the source/coverage files linked above.

## What this release contributes

V2 provides a traceable company research experiment. It joins several product-related sources, keeps their meanings separate, compares all declared source combinations, selects multiple small features together, and shows both gains and failures on matched quarters. It also preserves a dated Q4 forecast for later comparison with actual revenue.

The result is a useful research workflow and a limited empirical finding: **some combinations improved the earlier historical average, but the comparable Q3 confirmation did not show a stable advantage for the highlighted joint models.** More sources did not always produce a better model. The full comparison and its failures are part of the result.

For the broader research direction, read the [V3 roadmap](V3_RESEARCH_ROADMAP.md). For a short spoken explanation, read the [two-minute project explanation](TWO_MINUTE_PROJECT_EXPLANATION.md).
