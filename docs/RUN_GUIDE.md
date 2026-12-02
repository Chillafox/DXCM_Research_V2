# Read, check, or replay V2

The V2 reports and prediction tables are already included. You do not need to collect data or rerun models to read the results.

## Choose the right starting point

| Purpose | Entry point | What it does |
| --- | --- | --- |
| Read the story | [README.html](../README.html) | Shows the question, workflow, figures, results, and limits |
| Explore the results in Jupyter | [01_research_walkthrough.ipynb](../notebooks/01_research_walkthrough.ipynb) | Reads the saved CSVs and figures; no model training or source calls |
| Run focused software checks | `python tests/run_offline_checks.py` | Runs 33 existing checks of source and data-handling behavior |
| Refit the saved model snapshot | `python scripts/run_v2_model_snapshot.py` | Performs the optional full model calculation described below |

For the software checks, install the test dependencies with `python -m pip install -r requirements-tests.txt`. See the [test guide](../tests/README.md) for their exact scope. Software checks are separate from forecast-error evaluation.

The two main notebooks stay directly under `notebooks/`. Supporting input-building notebooks are under `notebooks/workflows/`; earlier experiments are under `archive/notebooks/`. Source workflows may require the original local data, provider access, and their documented project-root settings. They are not prerequisites for reading or replaying the included model snapshot.

## Reproduce the current Q4 snapshot

From the project folder, run:

```bash
python scripts/run_v2_model_snapshot.py
```

To choose another output directory:

```bash
python scripts/run_v2_model_snapshot.py --output data/my_replay
```

Relative output paths are resolved under the project folder. Absolute paths are also accepted. The default is `data/replay_outputs/`.

This runner reads:

- `notebooks/05D_dxcm_joint_feature_model.ipynb`, the maintained Q4 notebook.
- `reproduction/frozen_long_history/replay/review_150731/source/20261202T150731Z_05d_joint_youtube_keepa/`, the actual exported inputs and source audits.

It loads the recorded notebook definitions and runs the original model cells. It does not call source APIs, use API keys, or require the original Windows folders. The four algorithms, 16 source combinations, RF feature-selection rule and separate badge experiment remain the same.

All forward predictions must have Q3 features and a **2026Q4** target. Historical multi-lead audits remain available as earlier evidence; they are not renamed as Q4 forecasts.

The runner holds the original forecast as-of timestamp at `2026-12-02T15:07:31.595444+00:00`. It separately records when the replay is actually executed. This matters because the existing RF/BART seed includes the forecast timestamp.

After a successful run, the new dated output directory contains:

- `DXCM_05D_Joint_Feature_Review.html`
- The original CSV model outputs and `05D_run_receipt.json`
- `05D_v2_snapshot_execution_receipt.json`, written only after the run completes

`data/replay_outputs/latest_completed_snapshot.txt` points to the most recent completed run when using the default output base. The active-path file does not by itself mean a run has completed.

## Runtime

Use Python 3.12 with the versions recorded in `requirements-model-closure.txt`:

```bash
python -m pip install -r requirements-model-closure.txt
```

The recorded environment used Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, joblib 1.5.3, Matplotlib 3.10.8 and IPython 9.18.1.

The current-runtime RF repeat checks passed for two identical-input cases. The earlier cross-environment difference remains disclosed. Matching package versions and timestamps narrows the conditions for comparison; it does not establish that every platform will return identical floating-point results.

## Q3 one-quarter confirmation is a separate narrow replay

The current notebook preserves the original May-origin Q3 lead-two record. The later Q3 lead-one addition is stored separately so the two designs remain clear.

The narrow Q3 calculation was actually completed during V2 assembly: 77 new Q3 predictions were combined with 77 saved Q2 predictions. Its execution receipt is included at `data/model_results/confirmation_one_quarter/05D_Q3_one_quarter_receipt.json`. This completed calculation is separate from the newly assembled full Q4 runner, which was prepared and statically checked but not fully rerun during packaging.

Use the narrow confirmation script to reproduce that addition:

```bash
python scripts/run_q3_confirmation.py \
  --artifact-root reproduction/frozen_long_history \
  --output data/model_results/confirmation_one_quarter
```

Keep `closure_runtime.py` beside `run_q3_confirmation.py`. A completed receipt causes the narrow script to reuse the existing output unless `--overwrite` is supplied deliberately.

## What was checked during packaging

The portable Q4 runner was compiled, its exact changes were reviewed against the earlier successful replay wrapper, and its execution-cell sequence was checked. It was **not executed as a new full model run during packaging**.

The earlier full long-history calculation and the later narrow Q3 confirmation each have their own actual execution receipts. Preserve these distinctions when describing reproducibility.
