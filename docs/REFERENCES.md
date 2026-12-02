# Method references

These sources explain the evaluation choices. They do not prove that this project's data or model is effective. The actual numerical evidence is in the saved project tables linked from the [README](../README.md).

## 1. Evaluate in time order

Hyndman, R. J., and Athanasopoulos, G. *Forecasting: Principles and Practice*, third edition, the forecaster's toolbox and time-series cross-validation.

Link: https://otexts.com/fpp3/toolbox.html#time-series-cross-validation

Why it matters here: a forecast should be evaluated using earlier training information and later outcomes. A rolling origin moves that boundary forward. This supports the ordering of the model comparison. It does not remove the project's separate limit that some historical source observations were gathered later.

## 2. Match the point forecast and the error measure

Gneiting, T. (2011). *Making and Evaluating Point Forecasts*. Journal of the American Statistical Association, 106(494), 746–762. Author preprint submitted in 2009 and revised in 2010.

Link: https://arxiv.org/abs/0912.0902

Why it matters here: the target of a point forecast and the scoring rule should agree. Absolute error is appropriate for a predictive median. Squared error targets a mean. V2 keeps the median and MAE pairing rather than changing the main rule after seeing the scores.

## 3. Score the prediction range as well as the point

Bracher, J., Ray, E. L., Gneiting, T., and Reich, N. G. (2021). *Evaluating epidemic forecasts in an interval format*. PLOS Computational Biology, 17(2), e1008618.

Link: https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618

Why it matters here: weighted interval score evaluates both range width and misses. The method is useful when medians and intervals are saved. V2 calculates it from the existing median, 80% interval, and 95% interval after fitting. It is a supplementary score, not a new model-selection rule or a calibration guarantee.

## 4. The best observed row can overstate future performance

Cawley, G. C., and Talbot, N. L. C. (2010). *On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation*. Journal of Machine Learning Research, 11, 2079–2107.

Link: https://www.jmlr.org/papers/v11/cawley10a.html

Why it matters here: trying many choices on a small evaluation sample can overfit the selection rule itself. V2 shows all 64 fixed comparisons, keeps RF selection inside earlier comparisons, and describes the lowest observed row without treating it as an independently established winner. The later Q3 failure is part of the evidence.

## 5. Judge search data against a useful reference

Goel, S., Hofman, J. M., Lahaie, S., Pennock, D. M., and Watts, D. J. (2010). *Predicting consumer behavior with Web search*. Proceedings of the National Academy of Sciences.

Author-hosted paper: https://5harad.com/papers/searchpreds.pdf

Why it matters for V3: search data helped the studied forecasts by different amounts across tasks. That supports asking whether a signal adds value beyond a useful existing reference, rather than treating correlation alone as success. These findings do not establish the usefulness of DXCM search features.

## 6. Revenue prediction and investment returns are different outcomes

Froot, K. A., Kang, N., Ozik, G., and Sadka, R. *What Do Measures of Real-Time Corporate Sales Tell Us About Earnings Surprises and Post-Announcement Returns?* Author discussion by Namho Kang, July 12, 2017, with a link to the working paper.

Link: https://corpgov.law.harvard.edu/2017/07/12/what-do-measures-of-real-time-corporate-sales-tell-us-about-earnings-surprises-and-post-announcement-returns/

Why it matters for V3: the authors study real-time consumer activity, company fundamentals, earnings surprises, and market returns as distinct questions. V3 would need its own dated expectations and return study before making an investment-edge claim. Their proprietary retail data does not validate this project's product proxies.

## How to use further research

Future papers and product examples should lead to a clear proposed change: what problem it solves, what extra data it needs, how it will be tested, and what result would count against it. Keep proposed improvements separate from completed V2 results. The current methods do not claim a new algorithm or priority over existing forecasting research.

Links checked for this release on December 2, 2026. No article text is reproduced in the package.
