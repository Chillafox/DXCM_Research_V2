# A Two-Minute Project Explanation

## Spoken version

I built a research project around Dexcom, a company in the glucose-monitoring market. My main question was whether information outside financial reports could improve a forecast of its U.S. revenue.

I brought together financial history, search activity, YouTube comments, Apple app reviews, and Amazon accessory data. I kept their meanings separate. An app review is not a download, and an accessory purchase is not the same as a Dexcom device sale.

I turned the records into quarterly features. These included activity levels, changes, ratings, concentration, and continued activity. I then compared every combination of the four added sources across four algorithms. For the random forest, I also tested which small features worked together.

The key comparison used the same eight historical quarters. The selected random forest reduced average error by about 7.7% against financial-only random forest. It won four quarters and lost four. Another combination, using GAM with financial information, YouTube, and Amazon, had the lowest observed error. However, the selected joint model did much worse in the later Q3 confirmation. I kept that failure in the report.

I also checked uncertainty. A wider prediction range covered more actual results, but its overall interval score was worse. That showed why a good-looking coverage percentage was not enough.

The current release focuses on 2026 Q4. It includes the forecast, the features, the historical comparisons, and the code and records behind them. The small quarterly sample, historical data availability, and RF replay differences limit the strength of the claims.

The next step is to connect the revenue estimate to margins, cash flow, valuation, and risk. The project shows how I turn a business question into a data workflow, test whether added information helps, and explain both useful results and failures clearly.

## A shorter version

I built a Dexcom research workflow that combines financial data with search, comments, app reviews, and accessory history. I tested whether those signals improved U.S. revenue forecasts on matched historical quarters. Some combinations improved the earlier average, but that advantage did not hold reliably in the later confirmation. The release includes a dated Q4 forecast, feature explanations, error and uncertainty analysis, and a clear record of the limitations.

## If someone asks about the result

**“Did your model beat the financial baseline?”**

Selected random forest reduced its one-quarter MAE from USD 85.98 million to USD 79.38 million over eight historical quarters. That is a 7.68% reduction against the same algorithm's financial-only reference. It was not better in every quarter or better than every other financial model. In the later Q3 one-quarter confirmation, its absolute error was USD 74.83 million versus USD 27.75 million for financial RF. I therefore do not claim a stable overall advantage.

**“What was the best observed combination?”**

GAM with financial information, YouTube, and Amazon had an MAE of USD 75.68 million in that comparison. This is the lowest result after examining the declared candidates. I do not describe it as a proven winner for all future quarters.

**“What did you learn about feature importance?”**

The selected RF model kept several features together, but retention alone did not prove that each source improved future predictions. I checked source-removal results as well as the selected feature list. These effects depended on the model and did not add up to fixed source percentages.

**“Is this a trading strategy?”**

It is currently a company research and revenue-forecasting study. It has not established excess investment returns. A trading strategy would also need dated decision rules, market expectations, position sizing, risk limits, and costs.

## Keep the wording accurate

Use **“lower error in this historical sample”** rather than “proven investment edge.” Use **“written app reviews”** rather than “downloads.” Use **“continued video-comment activity”** rather than “patient retention.” Explain the same-algorithm comparison when quoting the 7.68% result.

The current evidence is in [Methods and Results](METHODS_AND_RESULTS.md) and the [Q4 report](../reports/q4/DXCM_2026Q4_Forecast_Review.html).
