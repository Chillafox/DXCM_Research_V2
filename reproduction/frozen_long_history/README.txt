DXCM 05D — completed long-history results, December 2, 2026

START HERE
Open DXCM_05D_Long_History_Review.html. The model has already been run.
No collector, API key, subscription or model rerun is needed to inspect the result.

CONTENTS
results/ contains the completed long-history predictions, scores, receipts,
feature-selection evidence, source audits, separate badge experiment and reporting
diagnostics. The original generated HTML is preserved there too.

replay/review_150731/source/ contains the actual source export submitted by the
user, including the original short-window results. These are separate from the
new long-history results; do not treat them as the same execution.

replay/method_review/source/ contains the exact maintained LONG-HISTORY V1
notebook. Its numerical code cells were executed unchanged. Its main input path
expects the larger local research project; the separate runner below instead
uses the included exported tables and never calls source APIs.

OPTIONAL REPLAY
With Python and the packages recorded in results/05D_run_receipt.json installed,
run from this extracted bundle:
    python replay/review_150731/run_long_history_from_export.py
The runner checks the notebook hash, creates a new result directory and retains
the submitted forecast as-of timestamp. It records its actual execution time.
To recreate the supplementary review after a successful replay:
    python replay/review_150731/build_result_review.py
No replay is required to use the already-computed report.

INTERPRETATION
Target: U.S. quarterly revenue in USD millions, as supplied in the project inputs.
Primary outer quarters: 8 / 5 / 2. Compare models on matched quarters within a lead.
Only RF performs small-feature selection. Four engines and all 16 source subsets
are retained. Lowest observed rows are not independently validated global winners.
Q2/Q3 2026 were previously viewed confirmation cases. Forward actuals are unknown.
WIS was added after the run for reporting and never used to select a winner.
Apple means written reviews/ratings, not downloads. Video-comment persistence is
not patient retention. Amazon accessories are proxies, not DXCM device unit sales.

REPRODUCIBILITY LIMITATION
State/GAM/BART same-sample lead-two/three predictions agree to roundoff. Some RF
predictions and selection paths differ between the supplied run and this replay
despite matching exported inputs and training identities. The exact cause is not
established. The report and 05D_review_replay_differences.csv preserve those
differences; they are not counted as gains from new data or the longer history.
The original engine also seeds RF/BART from the complete forecast timestamp.
This replay fixes that timestamp to the supplied snapshot; cross-environment
bit-for-bit reproduction is not guaranteed.

Historical source discovery/mapping is retrospective, not certified point-in-time.
Native intervals are conditional and have not been empirically calibrated.
