# Offline source-data checks

Install the optional test dependencies, then run the current checks from the project folder:

```bash
python -m pip install -r requirements-tests.txt
python tests/run_offline_checks.py
```

This command uses Python's built-in `unittest` runner and runs **33 existing checks**. It collects both original styles: test classes and plain test functions. It does not require pytest. The source modules use pandas, NumPy, and requests; the last package is imported by the collector but all provider responses in these tests are fake or disabled.

| Module | Checks | What it covers |
| --- | ---: | --- |
| `test_verified_competitive_intelligence.py` | 12 | Product aliases, distinct product models, competitor versus complement roles, missing source evidence, and preserved source history |
| `test_demand_timeseries_v1.py` | 11 | Missing months, duplicate monthly profiles, future-date rejection, source lineage, and fixed search groups |
| `test_crossplatform_evidence_v1.py` | 10 | Source meanings, disabled network defaults, fake provider parsing, cache reuse, and changed-cache detection |

The checks use small synthetic records in temporary folders. They do not change the saved research inputs or model results. They do not use real credentials, call source APIs, train forecasting models, or execute notebooks.

## What a pass means

A pass supports the tested behavior of these source-processing components. It does not establish that the forecasts are accurate, that the historical data was available at each past date, or that the project has a profitable investment strategy. Model evidence is reported separately in the README and the saved result tables.

## Other ways to run the checks

If pytest is installed, the project configuration limits default collection to this directory:

```bash
python -m pytest
```

Ordinary unittest discovery also works for the two modules that use test classes:

```bash
python -m unittest discover -s tests -p "test_*.py"
```

That discovery command runs **21 checks**. It does not collect the 12 plain functions in the entity module. Use `run_offline_checks.py` or pytest for all 33.

## Historical tests

Earlier discovery prototypes, adapter experiments, and full-notebook financial scripts are retained under [`archive/tests/`](../archive/tests/). They are excluded from the default test command. The two old financial scripts run notebook cells from `main()`; they are not ordinary pytest test cases. The old demo-input generator also stays in that archive so synthetic examples are not confused with the real research inputs.

The current checks were moved without changing their assertions or numerical expectations. Their earlier location under `tests/legacy/` broke their existing project-root lookup. Placing the active modules directly under `tests/` restores their expected `src/` and `config/` paths.

During this cleanup, all 33 active checks passed in 0.71 seconds using the recorded model runtime and requests 2.32.3. This was one run of the moved active suite, with no model or notebook execution.
