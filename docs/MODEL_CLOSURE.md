# One-quarter confirmation and RF repeatability

This note records a small addition to the completed V2 study. It does not replace the earlier historical results or change the Q4 forecasts.

## Why this step was needed

The original Q2 and Q3 checks both used Q1 features and a May 24 forecast date. Q2 was one quarter after the feature quarter. Q3 was two quarters after it.

V2 now focuses on using the previous complete quarter to estimate the next revenue quarter. The Q2 check already fits that task. The missing check was **Q2 features → Q3 revenue**.

## What ran

- We reused the 77 saved Q2 one-quarter predictions.
- We calculated 77 Q3 one-quarter predictions using the same four model engines and the saved feature plans.
- The feature plans were frozen using targets through Q1. We did not select new features after seeing Q2 or Q3.
- Q3 used the forecast date already defined by the original notebook: **August 24, 2026, at 16:00 UTC**.
- The training set contained **17 quarters, from 2022Q2 through 2026Q2**.
- The latest training label was available on **July 31, 2026, at 04:00 UTC** under the existing conservative release-date rule.
- The Q3 target label was only available on **October 30, 2026, at 04:00 UTC**. It was not used to fit the model or set its random seed.
- The run made no API calls and did not repeat feature selection or the full historical model study.

The August 24 date comes from the project's existing fixed quarterly schedule. It is not a new date chosen to get a better result, and it is not claimed to be the earnings release date. The financial availability fields confirm that the required labels were available by that date.

These are reconstructed historical checks. The outcomes had already been viewed earlier in the project. They are **not new blind tests**, and the historical alternative-data universe is not certified as a true point-in-time snapshot.

## Q3 result

All amounts below are in USD millions. The actual Q3 U.S. revenue in the supplied input is **969.8**.

| Model | Prediction | Absolute error | Percentage error |
| --- | ---: | ---: | ---: |
| RF financial | 942.046 | 27.754 | 2.862% |
| RF joint selected | 894.972 | 74.828 | 7.716% |
| RF matched V1 method | 945.141 | 24.659 | 2.543% |
| GAM financial + YouTube + Amazon | 911.833 | 57.967 | 5.977% |
| State financial | 923.784 | 46.016 | 4.745% |

The RF joint model was worse than its financial reference in this comparable Q3 check. The GAM source combination that had the lowest earlier eight-quarter MAE also had a larger Q3 error than these financial references.

This does not erase the earlier result. It shows its practical limit: **a lower average error in the earlier study did not guarantee a better result in the next checked quarter**. The Q4 forecasts remain dated model estimates, not proven winners.

## Q2 and Q3 together, at the same one-quarter horizon

| Model | Q2 absolute error | Q3 absolute error | Two-quarter MAE |
| --- | ---: | ---: | ---: |
| RF financial | 25.986 | 27.754 | 26.870 |
| RF joint selected | 21.674 | 74.828 | 48.251 |
| RF matched V1 method | 8.845 | 24.659 | 16.752 |
| GAM financial + YouTube + Amazon | 14.877 | 57.967 | 36.422 |
| State financial | 16.726 | 46.016 | 31.371 |

Keep this small confirmation table separate from the eight-quarter historical comparison. Do not combine the two windows into a new preferred score after looking at the answers. All 77 variants remain in the saved tables, including unfavorable results.

## What the RF repeat check established

We fitted two RF cases a second time with fresh caches:

1. Financial features only.
2. All four eligible alternative-data sources plus the controls.

For the same Q3 matrices, forecast date and seed, both repeated fits returned exactly the same point forecast and 80%/95% interval endpoints. This verifies repeatability for these two cases in the recorded runtime.

It does **not** prove that every historical result will match across different computers or library versions.

We also revisited the fixed RF case with the largest earlier difference between the submitted run and the replay: lead three, 2025Q4, financial + YouTube + Amazon.

| Version of that calculation | Prediction, USD millions |
| --- | ---: |
| User-submitted run | 851.251832 |
| Saved long-history replay | 849.581752 |
| Current round-trip CSV parser | 849.581752 |
| Current default CSV parser | 849.581752 |

The two parsers made tiny feature-value differences, but returned the same forecast in this case. This check did not explain the old difference. The original cross-environment cause remains unresolved. The release must preserve that limit rather than call the issue fully fixed.

The original engine also uses the full forecast timestamp in its seed. Repeating a run with a different timestamp is a different model run under that rule. A repeatability claim therefore needs the same saved data, code, runtime **and forecast timestamp**.

## Files

- `outputs/05D_Q3_one_quarter_confirmation.csv`: all 77 new Q3 predictions.
- `outputs/05D_Q2_Q3_one_quarter_confirmation.csv`: 77 reused Q2 rows plus 77 new Q3 rows.
- `outputs/05D_Q2_Q3_one_quarter_scores.csv`: the separate two-quarter confirmation scores.
- `outputs/05D_RF_identical_input_repeatability.csv`: the two repeated-fit comparisons.
- `outputs/05D_RF_parser_sensitivity.csv`: the one bounded CSV-parser check.
- `outputs/05D_Q3_one_quarter_receipt.json`: exact dates, hashes, runtime, counts and execution evidence.
- `run_q3_confirmation.py` and `closure_runtime.py`: the narrow reproduction route.

## Reproduce this step

Use the preserved long-history evidence directory, which contains `results/` and `replay/`. Run with the recorded Python/runtime packages:

```bash
python run_q3_confirmation.py --artifact-root /path/to/long_history --output /path/to/confirmation_outputs
```

If a completed receipt already exists, the script reuses it by default. Use `--overwrite` only when deliberately repeating this narrow calculation.

The script checks the preserved notebook hash before loading its definitions. It does not run its collection cells, outer model grid, feature search or report-generation cells. Q4 predictions and the canonical notebooks were not changed by this task.

## Release status

The missing Q3 one-quarter confirmation is **complete**. Same-runtime RF repeatability is **verified for the two checked cases**. The old cross-environment RF difference is **still unresolved and disclosed**. There is no new universal winner, source-weight rule, alpha search or unreported model change.
