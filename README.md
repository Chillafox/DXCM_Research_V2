> **Data source notice:** This project uses YouTube API Services (YouTube Data API v3).
> [Privacy Policy](PRIVACY.md) · [Terms of Use](TERMS.md) · [YouTube Terms of Service](https://www.youtube.com/t/terms) · [Google Privacy Policy](https://policies.google.com/privacy)


# Can Product Signals Improve a Revenue Forecast?

## Dexcom Research — V2

**A company research project that joins financial history with search, YouTube comments, Apple app reviews, and Amazon accessory data.**

Release: **December 2, 2026** · Current target: **2026 Q4 U.S. revenue** · Unit: **USD millions**

**Main finding:** Some added signals lowered average historical error. The selected joint model did not keep that advantage in the later Q3 confirmation. V2 gives us a complete research workflow, a visible record of both gains and failures, and saved Q4 estimates. It does not establish a model that reliably beats financial information alone.

### Start here

- **Read the project:** open [README.html](README.html). The charts are built into that file, so it can be read offline.
- **Explore the results in Jupyter:** open [01_research_walkthrough.ipynb](notebooks/01_research_walkthrough.ipynb). It reads the saved tables and figures, and includes readable outputs. It does not train models or call source APIs.
- **Inspect the current numbers:** open the [Q4 forecast review](reports/q4/DXCM_2026Q4_Forecast_Review.html).
- **Understand the method:** read [Methods and Results](docs/METHODS_AND_RESULTS.md).
- **Review or reproduce the work:** use the [Run Guide](docs/RUN_GUIDE.md) and [Notebook Index](docs/NOTEBOOK_INDEX.md).
- **Explain the project in an interview:** use the [two-minute explanation](docs/TWO_MINUTE_PROJECT_EXPLANATION.md).
- **Continue the project later:** read the current checkpoint and Section 37 of the [master context](DXCM_RESEARCH_MASTER_CONTEXT.md). Older sections preserve the decisions and results from earlier stages.

The results are already included. You do not need to run every notebook or pay for new API calls to read this release.

## 1. The question and why it matters

Financial reports tell us how a business performed. This project asks whether activity around its products can add useful information before the next reported result.

The main question is:

> **Can signals outside financial statements improve an estimate of Dexcom's U.S. quarterly revenue?**

We start with a financial model. We then add product-related signals and compare errors on the same quarters. This makes the question testable. More data is useful only when it adds reliable information.

Revenue is one part of the larger investment case. A stronger revenue estimate can help us discuss growth, costs, cash flow, and value. It cannot tell us on its own whether the stock is cheap or whether a trade will make money.

![Research workflow from the business question to the Q4 estimate and future research](assets/figures/research_workflow.png)

## 2. What V2 includes

The package brings the project stages together: financial preparation, business analysis, product discovery, source collection, feature building, model comparison, saved predictions, and English explanations.

| Part | What is available in this release |
| --- | --- |
| Financial foundation | Earlier financial analysis, source code, and the English V1 investment report and workbook |
| Product and source research | Registries, collectors, preparation code, and notebooks for the available sources |
| Model-ready evidence | The actual saved quarterly inputs, feature definitions, coverage records, and model outputs |
| Model comparison | Four algorithms across all 16 financial-plus-source combinations, plus RF feature-selection and diagnostic runs |
| Current result | Historical comparisons, the completed Q2/Q3 one-quarter confirmation, and saved 2026 Q4 forecasts |
| Explanation | This README, seven figures, a method guide, a notebook guide, and an interview explanation |
| Software checks | Three focused test modules with 33 existing checks of product identities, time-series handling, and source meanings |

The investment report and valuation workbook are clearly marked **V1 reference**. The new Q4 forecast has not yet been carried through a fresh, fully updated V2 valuation. The earlier operating bridge is also kept with its original status. The [V1 reference report](reports/reference_v1/DXCM_Investment_Report_v1_EN.html) explains that earlier financial case.

## 3. Step one: understand each source

We use four added source groups alongside the financial information. Each measures something different.

| Source | What we can observe | What it may help explain | Main limit |
| --- | --- | --- | --- |
| Financial history | Reported revenue and existing financial controls | The company's recent business path | It does not reveal the next result |
| Search | Search series related to purchase, use, and competition | Changes in interest or questions | A search is not a sale |
| YouTube | Dated comments and activity across videos | Product discussion, use, and problems | Continued comments are not patient retention |
| Apple app reviews | Written reviews, ratings, and low-rating shares | Changes in the reported app experience | Reviews are not downloads or active users |
| Amazon accessories | Eligible Keepa history for ratings, reviews, rank, price, and purchase bands | Indirect signs of product use | Accessory activity is not Dexcom device revenue |

Appkittie returned only limited history with unresolved metric meaning. Its records stay in the source audit. We do not invent a long download series or insert it into the main model.

The current Apple input is **review data**. Current YouTube views and likes are not treated as if we had observed their values in every past quarter. The current Amazon model uses eligible features; the short purchase-badge series has a separate experiment.

Evidence: [source status](data/model_results/05D_current_source_status.csv), [raw metric audit](data/model_results/05D_raw_metric_audit.csv), and [feature dictionary](data/model_results/05D_feature_dictionary.csv).

## 4. Step two: make the data comparable

We match product and app identities, remove repeated records under the source rules, preserve dates, and group usable observations into quarters. We keep missing history visible. A failed request does not mean zero customer activity.

The supplied financial history has **24 quarterly revenue labels**, from 2020 Q4 through 2026 Q3. The saved feature panel has **20 quarterly rows**. These are the scale of the company-level model sample. A large number of comments does not create a large number of independent revenue outcomes.

The study uses release dates to control which financial labels can enter training. However, parts of the source history were collected or mapped later. We cannot prove that every past feature was available exactly as recorded at each historical forecast date. The results therefore remain a **retrospective study**, with this timing limit stated openly.

Evidence: [financial input](data/model_inputs/05D_input_financial.csv), [quarterly feature input](data/model_inputs/05D_input_quarterly.csv), and [sample ledger](data/model_results/05D_common_sample_ledger.csv).

## 5. Step three: turn observations into small features

A **feature** is a number the model can use. We create different views of each source:

- **Level:** how much activity was observed?
- **Change:** did activity rise or fall from the previous quarter?
- **Share:** what fraction of reviews had low ratings?
- **Spread and concentration:** was activity broad, or did a few videos account for most of it?
- **Persistence and variation:** did comment activity continue, and was it steady across the quarter?

For example, YouTube comment count and its quarterly change are different features. They enter the joint model together when the selection procedure retains them. We also examine coverage, variation, and correlations. Correlation helps describe overlap; later forecast errors tell us whether the added information helped prediction.

Some features use `log(1 + count)` to reduce the gap between very large and small counts. One saved feature smooths comment activity with alpha equal to 0.5. That alpha is a smoothing setting. It is not a claim that YouTube contributes 50% of the prediction.

Evidence: [feature statistics](data/model_results/05D_pretest_feature_statistics.csv) and [correlation table](data/model_results/05D_pretest_feature_correlations.csv).

## 6. Step four: compare models fairly

Financial information is included in every fixed source combination. Each of the four added sources can be on or off. That gives **16 combinations**, including financial information alone.

We use four existing algorithms:

| Algorithm | Simple explanation |
| --- | --- |
| State model | Follows changes in the business over time |
| GAM | Combines controlled, smooth relationships |
| Restricted BART | Uses the project's small, constrained Bayesian tree model |
| Random forest, or RF | Combines many decision trees |

This gives **64 fixed comparisons**. Extra reference and diagnostic rows are also kept. Only RF performs the small-feature selection experiment in this version.

For each historical test, training uses earlier rows. Feature selection happens in earlier comparisons inside that training history. The model is then checked on the next target quarter. This is a rolling time-based evaluation. See the [method references](docs/REFERENCES.md) for the reasoning behind this design.

The main historical table uses the same **eight target quarters: 2024 Q2 through 2026 Q1**. A short Amazon purchase-badge series is tested separately, so it does not cut the main study down to only two quarters.

We use **MAE**, the average absolute forecast error, as the main point score. An MAE of 20 means the forecasts missed by USD 20 million on average. It does not mean 20% error. We also report large misses, percentage errors, bias, and prediction ranges.

There is no preset split such as “35% YouTube,” no 5% preference for a smaller model, and no new blended score created after seeing the results.

## 7. What the historical comparison found

![MAE for all sixteen source combinations and all four algorithms](assets/figures/all_source_combinations.png)

Lower numbers are better. All 64 cells use the same eight quarters. These are fixed source combinations; selected RF is a separate experiment.

| Candidate | Eight-quarter MAE, USD millions |
| --- | ---: |
| RF with financial information | 85.98 |
| RF with all four added sources | 80.45 |
| RF after joint small-feature selection | 79.38 |
| Matched RF V1-method reference | 88.05 |
| State with financial information | 78.41 |
| GAM with financial information | 79.61 |
| GAM with financial information, YouTube, and Amazon | **75.68** |

Selected RF lowered average error by **7.68% against financial-only RF**. It won four quarters and lost four. It did not beat every financial-only algorithm.

GAM with YouTube and Amazon had the lowest observed fixed-combination MAE. Looking across many rows can produce an attractive winner by chance, especially with only eight test quarters. This row is a useful finding to examine, not a proven best model for the future.

![Quarter by quarter RF gains and losses compared with its financial reference](assets/figures/quarter_by_quarter_gains.png)

Evidence: [all outer scores](data/model_results/05D_outer_scores.csv), [quarter-level predictions](data/model_results/05D_outer_predictions.csv), and [paired summary](data/model_results/05D_review_paired_summary.csv).

## 8. Which small features stayed together?

The final one-quarter RF plan keeps **18 of 23 eligible added features**. Financial controls and the Apple coverage control are separate from these counts.

![Eligible and retained feature counts by source](assets/figures/retained_features.png)

| Source | Retained / eligible | Examples retained together |
| --- | ---: | --- |
| Search | 1 / 3 | Use-related searches |
| YouTube | 8 / 9 | Comment level and change, active videos, concentration, persistence, spread, monthly variation, smoothed activity |
| Apple reviews | 5 / 5 | Review counts, low-rating shares, mean rating, and reporting-app review measures |
| Amazon | 4 / 6 | Rating count, review count, review-count change, and star rating |

The selection procedure starts with the eligible pool. It removes a feature only when an earlier validation score becomes strictly better, then repeats. This searches for a useful joint set. It does not try every possible subset or prove a global optimum.

These counts are **not percentage contributions**. Eight retained YouTube features do not mean YouTube has eight times the importance of one search feature.

Source-removal checks also give a mixed result. In this RF procedure, removing Apple worsened MAE by 4.68, while removing YouTube improved it by 0.98. Features can overlap, and their value can change with the algorithm and the other inputs. Retention alone is not enough to claim a source helps.

The [Methods and Results guide](docs/METHODS_AND_RESULTS.md) lists every retained feature and all source-removal effects. The [saved feature plans](data/model_results/05D_frozen_feature_plans.csv) show the exact joint sets.

## 9. Did the improvement hold in Q2 and Q3?

**It did not hold reliably.** The Q3 one-quarter confirmation is now complete.

Both cases below use a one-quarter target: Q1 features for Q2, then Q2 features for Q3. The feature plans were frozen using development targets through 2026 Q1. Later fitting uses financial labels available at each forecast date, without selecting the feature list again from the Q2 or Q3 answer.

![Q2 and Q3 one-quarter confirmation errors for three RF candidates](assets/figures/q2_q3_confirmation.png)

| Candidate | Q2 absolute error | Q3 absolute error | Two-quarter MAE |
| --- | ---: | ---: | ---: |
| RF financial | 25.99 | 27.75 | 26.87 |
| RF jointly selected | 21.67 | **74.83** | **48.25** |
| Matched RF V1 method | 8.85 | 24.66 | 16.75 |

All values are USD millions. The actual outcomes had already been viewed during the project, so these are **confirmation cases, not a new blind test**. The new Q3 calculation has 77 candidate and diagnostic rows. The earlier Q2 rows were reused. The old May-origin Q3 two-quarter record remains in the historical files under its original meaning.

We keep this two-quarter confirmation separate from the earlier eight-quarter scores. The result weakens the case for replacing the financial baseline with selected RF. The model pipeline works; a stable predictive advantage is still unproven.

Evidence: [comparable Q2/Q3 predictions](data/model_results/confirmation_one_quarter/05D_Q2_Q3_one_quarter_confirmation.csv), [scores](data/model_results/confirmation_one_quarter/05D_Q2_Q3_one_quarter_scores.csv), and [completed Q3 receipt](data/model_results/confirmation_one_quarter/05D_Q3_one_quarter_receipt.json).

## 10. How much confidence should we place in the ranges?

We show model-generated 80% and 95% prediction intervals. The label “80%” is a model setting, not proof of an 80% success rate.

Over the eight historical quarters, selected RF's 80% range contained seven actual outcomes. Financial RF contained two. However, selected RF's ranges were much wider: about **367.39**, compared with **150.65** million dollars on average.

We therefore also report **weighted interval score, or WIS**. It penalizes ranges that are too wide and ranges that miss the actual value. Lower is better. Selected RF scored **44.56**, worse than financial RF's **39.93**. WIS was added from saved predictions after fitting; it did not choose the features or the winner.

This is why V2 does not turn feature counts, a small test sample, or a wide range into a single “confidence score.” The current RF interval formula also has known small-sample limits. Details and sources are in [Methods and Results](docs/METHODS_AND_RESULTS.md) and the [interval score table](data/model_results/05D_review_interval_scores.csv).

## 11. The saved 2026 Q4 estimates

![Q4 model estimates with native eighty-percent prediction intervals](assets/figures/q4_forecasts.png)

| Candidate | Q4 median | Native 80% interval |
| --- | ---: | ---: |
| State financial | 966.53 | 869.49–1,075.40 |
| GAM financial | 965.00 | 860.60–1,082.34 |
| Restricted BART financial | 933.58 | 837.67–1,044.20 |
| RF financial | 945.26 | 866.64–1,031.03 |
| GAM with financial information, YouTube, and Amazon | 907.40 | 823.13–1,008.36 |
| RF jointly selected | 924.90 | 712.75–1,200.18 |

All values are **USD millions of U.S. revenue**. These rows show useful reference and challenger estimates; they are not a newly weighted ensemble or a declared winning forecast.

The saved forecast snapshot is **December 2, 2026 at 15:07:31 UTC**, using **2026 Q3 features**. Q4 was already in progress. This is a current-quarter estimate built from the previous quarter's features. It does not yet update the estimate with partial Q4 monthly signals.

Q4 actual revenue is not scored in these forward records. The Q3 confirmation did not change the saved Q4 estimates. Earlier 2027 forecasts stay in the historical archive; the current published target is Q4 only.

Evidence: [current Q4 comparison table](reports/q4/05D_Q4_forecasts_with_history.csv) and [Q4 review](reports/q4/DXCM_2026Q4_Forecast_Review.html).

## 12. What the work achieved—and what remains open

V2 turns a broad idea into a testable research process. We can see the source coverage, reproduce the feature definitions, compare every declared source combination, inspect a joint feature set, and connect each reported result to saved outputs.

The useful conclusion is specific: **some signals improved parts of the historical comparison, but the advantage was uneven and failed in the Q3 confirmation.** That tells us where further work is needed.

The main limits are a small quarterly sample, incomplete source history, retrospective data timing, overlapping features, weakly calibrated intervals, and a remaining RF replay difference across earlier environments. Two identical-input RF repeats matched exactly in the recorded current runtime; that does not resolve every earlier cross-environment difference. See the [model closure note](docs/MODEL_CLOSURE.md).

The financial baseline remains an essential reference. A future release should earn any claim of better prediction on new, locked evaluation periods. A new valuation should then carry the revenue scenarios through costs, cash flow, and explicit assumptions.

## 13. How to use this package

| Folder | What it contains |
| --- | --- |
| `notebooks/` | Two main notebooks: the result walkthrough and the unchanged 05D model reference |
| `notebooks/workflows/` | Supporting financial, collection, and preparation workflows; optional for readers of the saved results |
| `src/`, `config/`, `tools/` | Research code, registries, configuration, and report tools |
| `data/model_inputs/` | Actual saved inputs used in the model study |
| `data/model_results/` | Saved scores, predictions, feature plans, coverage, and confirmation outputs |
| `reports/` | Current Q4 review, historical model review, earlier financial and operating reports |
| `assets/` | PNG and SVG figures, with editable diagram sources |
| `docs/` | Methods, run instructions, notebook map, references, and the V3 plan |
| `tests/` | Focused offline software checks and one command to run them |
| `archive/` | Earlier notebook experiments and legacy test scripts, kept outside the current entry path |
| `reproduction/` | Frozen original model inputs and evidence kept for replay |

The full raw provider caches from the original computer are not bundled. The actual quarterly model inputs and saved outputs are included. Original evidence retains its source values and dates; English presentation does not change them.

To rebuild figures from the included results:

```bash
python -m pip install -r requirements-model-closure.txt
python scripts/build_figures.py
```

The saved figures are already included. The five numerical charts use Matplotlib. If Graphviz is installed, the script also rebuilds the two diagrams; otherwise it keeps the included diagram files.

To run the model again from the saved inputs, without source API calls:

```bash
python scripts/run_v2_model_snapshot.py
```

The full offline runner was prepared and statically checked during packaging. It was not run as another full model calculation. The earlier long-history run and the new narrow Q3 confirmation have their own completed execution receipts. Follow the [Run Guide](docs/RUN_GUIDE.md) for the recorded runtime and exact scope.

### Focused software checks

The active checks cover product identities, missing and repeated time-series records, date handling, source meanings, and cache behavior. They use local temporary data and fake provider responses. They do not fit the forecasting models or spend API credits.

```bash
python -m pip install -r requirements-tests.txt
python tests/run_offline_checks.py
```

All 33 existing active checks passed during this cleanup. Their scope is described in the [test guide](tests/README.md). Passing these checks supports correct data handling. The model's predictive usefulness is assessed separately through the historical and Q2/Q3 comparisons above.

The [notebook index](docs/NOTEBOOK_INDEX.md) explains every supporting and archived notebook. Earlier experiments keep their original meaning and remain available for inspection. The current 05D model and the saved prediction results were not changed by this reorganization.

## 14. V3: connect prediction to the larger investment question

The next direction follows five connected research areas. Equity research remains the main purpose. Alternative data supplies evidence. Quantitative research tests that evidence. Company selection and trading-strategy research require further work.

![V3 research map connecting equity research, alternative data, quantitative research, stock selection, and strategy research](assets/figures/v3_research_map.png)

The [V3 roadmap](docs/V3_RESEARCH_ROADMAP.md) turns this map into concrete future questions: improve data timing, test simpler challengers, set evaluation rules before new outcomes, connect revenue scenarios to valuation, and later compare more companies. A trading strategy would also need explicit rules, risk measures, and trading costs.

V2 provides the evidence and tools for that next stage. Its strongest work-sample claim is an end-to-end research process that makes its failures as visible as its successes.
