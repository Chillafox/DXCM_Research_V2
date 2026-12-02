# V3 Research Roadmap

## The direction

V2 asks whether product-related data can improve a company revenue forecast. V3 can connect that work more closely to business value and investment decisions.

This roadmap translates the five research areas in the supplied planning image into a project structure. These areas are connected, but they answer different questions. The roadmap is a proposal for future work. It does not claim that all five layers have already been completed.

| Research area | Simple meaning | Place in this project |
| --- | --- | --- |
| **Equity research** | Study how a company makes money, how it may grow, what it is worth, and what could go wrong | The main purpose: understand DXCM's growth, profit, cash flow, value, and risk |
| **Alternative data research** | Test whether information outside financial reports helps explain a business | The project's distinctive input work: search, comments, app reviews, and accessory history |
| **Quantitative research** | Turn a question into a measurable test and study it with data and models | The current forecasting, feature comparisons, and error analysis |
| **Stock selection** | Compare investment choices and decide which companies look more attractive | A later application; current work mainly concerns one company |
| **Quantitative strategy research** | Turn information into investment rules and test returns, risk, and costs | A future layer; the current revenue model is not a completed trading strategy |

Using machine learning is one part of quantitative research. A company forecasting project and a full portfolio strategy require different evidence.

![V3 research map: company facts and alternative data support quantitative testing, future stock selection, and later strategy research.](../assets/figures/v3_research_map.png)

## 1. Close the current company study

V2 now includes the comparable Q3 one-quarter confirmation and the focused RF repeat check. The Q3 confirmation showed a substantial failure of the selected joint RF model. The repeat check passed for two identical-input cases, while the old cross-environment difference remains unresolved. V3 should carry these facts forward and keep the dated Q4 estimates so that later actual revenue can be compared with the original numbers.

The next financial step is to connect U.S. revenue to a complete company case. International revenue needs a separate assumption or estimate. Costs, margins, working capital, investment spending, and cash flow need their own analysis. The updated valuation should show which assumptions drive its result.

**Useful output:** one company report that links the question, evidence, forecast, financial case, risks, and conditions that would change the conclusion.

This does not require the alternative-data model to forecast every distant quarter. A multi-year valuation can use explicit financial scenarios. Those scenarios should be labeled as assumptions rather than validated model predictions.

## 2. Preserve information as it arrives

V2 rebuilt parts of the history from later source retrievals and current mappings. V3 should preserve the data that actually existed at each new research date.

For each update, keep the source snapshot, its collection time, the available company labels, the product mapping, the selected feature plan, and the forecast made from them. Later updates should create new records instead of replacing the old forecast.

This helps answer a practical question: **What could the researcher have known when the decision was made?**

**Useful output:** a dated sequence of source snapshots, forecasts, and later actual results. The first prospective records matter more than making an old backtest look more precise than the source history allows.

## 3. Make the operating measures stronger

The project should keep testing what each feature means.

For example, rising comments could reflect growing interest, a product problem, a launch, or one popular video. A change in reviews could reflect an app update or a change in the group of apps being measured. Accessory activity could include replacement purchases, gifts, multiple purchases by one person, or use with more than one product.

V3 can study these possibilities using clearer product and app roles, stable source groups, dated releases, and well-defined text categories. Text labels should be checked against a small set of human-read examples before they become numerical claims in a model.

**Retention needs special care.** Repeated video activity is not repeated patient use. Rolling patient retention requires a way to observe the same eligible users over time, with a clear definition of activity and loss to follow-up. If that data is unavailable, the report should continue to describe the actual measure, such as sustained comment activity.

**Useful output:** fewer ambiguous measures and a clear explanation of the business process each measure may reflect. The goal is better evidence, not a larger feature count.

## 4. Test one focused model improvement at a time

The current RF selection process removes one feature at a time. It may be unstable when features overlap and the quarterly sample is small.

A next experiment could compare it with one modest alternative, such as a regularized model or a predeclared grouped-selection method. Regularization means limiting the model's flexibility so that it is less likely to fit noise. The experiment should state the question, candidate settings, past-only selection rule, and main score before inspecting its result.

Use the same target and matched quarters. Keep a financial reference. Show the full result even if the new method loses. Do not change the objective after seeing which setting looks best.

An attribution chart may later help explain a chosen model. It must state how the values were calculated and how correlated features were handled. A displayed source share would describe that fitted model; it would not prove that the source caused that share of revenue or guarantee better prediction.

**Useful output:** a small, controlled comparison that answers one model question. [Cawley and Talbot](https://www.jmlr.org/papers/v11/cawley10a.html) explain why repeated model selection on limited data can create an overly favorable result.

## 5. Ask whether the information is already expected

Predicting company revenue and finding information the market has missed are different tasks.

A model may predict revenue well while investors already expect the same result. It may also differ from consensus because the target definitions or dates do not match. For example, a U.S. revenue estimate is not directly comparable with a global revenue forecast.

V3 can compare its dated estimate with company guidance or analyst expectations when the same date, geography, period, and accounting measure are available. It can then ask whether an error in market expectations relates to a later earnings surprise. A separate study would be needed to test price effects.

**Useful output:** a same-date comparison of model estimates, available expectations, actual results, and the remaining uncertainty. No investment edge should be claimed from revenue accuracy alone.

Related research already studies these questions. [Froot and coauthors](https://corpgov.law.harvard.edu/2017/07/12/what-do-measures-of-real-time-corporate-sales-tell-us-about-earnings-surprises-and-post-announcement-returns/) discuss consumer activity, earnings surprises, and returns as separate outcomes. Their data and findings do not validate the DXCM proxies automatically.

## 6. Expand to stock selection only when companies are comparable

A company ranking requires more than adding peer names to the same notebook.

The study would need consistent financial targets, source coverage, product mappings, and information dates across companies. Companies that later fail or leave the sample should not disappear from the historical comparison. Missing data should remain visible.

Each company should first be compared with its own appropriate financial reference. The project can then study whether a common signal helps explain differences across firms. A large count of company-product rows should not be mistaken for a large count of independent company outcomes.

**Useful output:** a documented company comparison with comparable targets and a clear reason for each ranking. This would move the work toward stock selection; it would not yet establish a complete investment strategy.

## 7. Add strategy research as a separate final layer

A strategy study needs rules that can be followed before outcomes are known. It must define when a signal becomes available, which securities can be traded, how positions are sized, when positions change, and how risk is limited.

It must also account for realistic costs. A useful return test needs the relevant spread, fees, turnover, price availability, and, for short positions, borrowing assumptions. It needs an appropriate comparison and a period that was not used to keep changing the rules.

**Useful output:** a dated investment rule, a reproducible simulation, and a clear account of returns, drawdowns, costs, and failure cases. None of these results is claimed by the current V2 revenue model.

## What would count as progress?

| Step | Evidence of progress |
| --- | --- |
| Complete the company case | The revenue estimate is connected to financial assumptions, cash flow, value, and risks |
| Improve data timing | New forecasts can be traced to the information available on their issue dates |
| Improve measurement | Features have stable meanings and clear limits |
| Improve the model | A declared change helps on fair comparisons and its failures are visible |
| Test market information | Estimates are compared with matching expectations from the same date |
| Expand stock selection | Company comparisons use consistent definitions and coverage |
| Test a strategy | Investment rules are evaluated with timing, risk, and costs included |

## The contribution to aim for

Alternative data, search forecasting, and social-data research already have academic and commercial precedents. For example, [Goel and coauthors](https://5harad.com/papers/searchpreds.pdf) studied whether search data improved existing forecasts. The result depended on the task and the reference model.

The project's contribution can be specific and useful: a clear CGM company question, careful product-to-data mapping, measurable hypotheses, fair comparisons, a reproducible workflow, and an honest link to an investment decision. It does not need a claim that no one has used these ideas before.

The next version should remain understandable. A reader should be able to follow the chain from a business question to a measured signal, from that signal to a test, and from the test to a limited conclusion.
