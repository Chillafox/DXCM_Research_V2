# Notebook index

**Start with the research walkthrough. You do not need to run every notebook.** The files show how the research developed, from reported financial data to the current joint-feature model. Earlier steps remain available so a reader can understand the work and inspect its assumptions.

The main `notebooks/` folder has two entry points: a small result walkthrough and the unchanged 05D model reference. Fourteen supporting workflows are grouped under `notebooks/workflows/`; nine earlier notebooks are under `archive/notebooks/`.

## Current V2 route

| What you want to do | Open or run |
|---|---|
| Explore the research in Jupyter | [01_research_walkthrough.ipynb](../notebooks/01_research_walkthrough.ipynb) |
| Read the published forecast | [2026Q4 forecast review](../reports/q4/DXCM_2026Q4_Forecast_Review.html) |
| Understand the current joint-feature model | [05D_dxcm_joint_feature_model.ipynb](../notebooks/05D_dxcm_joint_feature_model.ipynb) |
| Run the model from the included input snapshot | [scripts/run_v2_model_snapshot.py](../scripts/run_v2_model_snapshot.py) |
| Check setup and run instructions | [RUN_GUIDE.md](RUN_GUIDE.md) |

The walkthrough has 16 cells, including seven read/display cells with saved table and text outputs. It reads the included results and links to the existing figures. Running it does not fit models or call source APIs.

The 05D notebook keeps its original path and exact bytes, so the saved model evidence and replay contract remain intact.

For an optional model refit, the command from the project root is:

```bash
python scripts/run_v2_model_snapshot.py
```

The published forecast target is **2026Q4**. The model compares financial-only baselines with combinations of search, YouTube, Apple app-review and Amazon accessory features. See the current result tables for retained features and performance; source percentages are not assigned in advance.

The release includes [aggregated model inputs](../data/model_inputs/), saved model results and source records describing how those inputs were prepared. It does **not** include the full raw vendor caches. The offline model route uses the included snapshot. Rebuilding collection from the beginning needs the original raw exports, source access and relevant provider setup.

## Supporting workflows: financial foundation

| Notebook | What it does | Place in V2 |
|---|---|---|
| [01_dxcm_financial_data_preparation.ipynb](../notebooks/workflows/01_dxcm_financial_data_preparation.ipynb) | Prepares reported financial data. | Earlier input-building step. |
| [01_financial_data_qa.ipynb](../notebooks/workflows/01_financial_data_qa.ipynb) | Checks the financial data and highlights gaps. | Financial review history. |
| [02_business_and_financial_analysis.ipynb](../notebooks/workflows/02_business_and_financial_analysis.ipynb) | Explains revenue, costs, cash flow and business trends. | Business and financial context. |
| [02b_dxcm_excel_report.ipynb](../notebooks/workflows/02b_dxcm_excel_report.ipynb) | Builds the earlier Excel report through the project reporting tool. | Optional earlier reporting step. |

## Supporting workflows: source discovery and preparation

| Notebook | What it does | Place in V2 |
|---|---|---|
| [03_competitive_demand_v31_offline_60m.ipynb](../notebooks/workflows/03_competitive_demand_v31_offline_60m.ipynb) | Replays and corrects 60 months of saved search evidence. | Historical search preparation. |
| [03b_us_revenue_bridge_v1.ipynb](../notebooks/workflows/03b_us_revenue_bridge_v1.ipynb) | Compares search measures with US revenue and dated operating events. | Descriptive bridge; it does not fit a forecast. |
| [03c_verified_competitive_intelligence.ipynb](../notebooks/workflows/03c_verified_competitive_intelligence.ipynb) | Organizes verified product and competitor evidence. | Earlier source discovery. |
| [03d_comparative_demand_timeseries.ipynb](../notebooks/workflows/03d_comparative_demand_timeseries.ipynb) | Builds comparable demand-related time series. | Earlier evidence development. |
| [03e_crossplatform_evidence.ipynb](../notebooks/workflows/03e_crossplatform_evidence.ipynb) | Brings together evidence from several platforms. | Earlier source review. |
| [03e_review_apple_evidence.ipynb](../notebooks/workflows/03e_review_apple_evidence.ipynb) | Reviews the meaning and limits of Apple evidence. | Supporting review. |
| [03e_verified_app_registry.ipynb](../notebooks/workflows/03e_verified_app_registry.ipynb) | Records verified app identities and product links. | Supporting source registry. |
| [03f_youtube_full_scope_v4.ipynb](../notebooks/workflows/03f_youtube_full_scope_v4.ipynb) | Collects YouTube evidence within the registered source scope. | Source collection, needed only for a deliberate update or rebuild. |
| [03g_appkittie_v2_3.ipynb](../notebooks/workflows/03g_appkittie_v2_3.ipynb) | Retains app/accessory acquisition and prepares dated monthly Keepa facts. | Latest recovered 03G **PREPARE** snapshot. |
| [04_dxcm_joint_feature_pipeline_v3_1_full_scope.ipynb](../notebooks/workflows/04_dxcm_joint_feature_pipeline_v3_1_full_scope.ipynb) | Normalizes source records and builds candidate features. | Earlier input handoff to the model. |

**03G clarification:** despite its filename, the included 2.3 copy is the latest saved Keepa offline `PREPARE` preset. That preparation has already been processed for the current model inputs. There is no need to rerun it to review V2. Its original local acquisition path requires the corresponding local export if you choose to rebuild this step.

## Archived model development and investment context

| Notebook | What it does | Place in V2 |
|---|---|---|
| [04B_dxcm_feature_evidence_alpha_lab.ipynb](../archive/notebooks/04B_dxcm_feature_evidence_alpha_lab.ipynb) | Explores feature evidence, selection and tuning choices. | Historical experiment. |
| [05_dxcm_multisource_forecast_v3.ipynb](../archive/notebooks/05_dxcm_multisource_forecast_v3.ipynb) | Develops the earlier multisource modeling workflow. | Historical model stage. |
| [05B_dxcm_search_increment_v1.ipynb](../archive/notebooks/05B_dxcm_search_increment_v1.ipynb) | Tests what search adds to financial forecasts. | Historical search experiment. |
| [05C_dxcm_midpoint_existing_data_vs_v1.ipynb](../archive/notebooks/05C_dxcm_midpoint_existing_data_vs_v1.ipynb) | Uses the data available at that stage for an early comparison with V1. | Historical midpoint. |
| [06_07_dxcm_investment_case_v1_original_project.ipynb](../archive/notebooks/06_07_dxcm_investment_case_v1_original_project.ipynb) | Connects financial assumptions, cash generation and valuation. | **V1 investment-case reference**, not a newly executed V2 valuation. |
| [08_dxcm_digital_operating_bridge_v2_1_full_scope.ipynb](../archive/notebooks/08_dxcm_digital_operating_bridge_v2_1_full_scope.ipynb) | Studies how digital evidence could inform operating scenarios. | Earlier operating-scenario work. |

Old targets, feature-selection rules, metrics and run statuses describe their original research stage. They do not override the current 05D protocol or change the published **2026Q4-only** target. A saved historical result is not a new validation run.

## Earlier setup references

These notebooks are preserved under `archive/notebooks/reference/` for completeness. They are not the current model run path.

- [03_dynamic_market_discovery.ipynb](../archive/notebooks/reference/03_dynamic_market_discovery.ipynb): original market-discovery workflow.
- [03a_google_ads_oauth_setup.ipynb](../archive/notebooks/reference/03a_google_ads_oauth_setup.ipynb): earlier Google Ads authorization setup.
- [03b_cgm_market_intelligence.ipynb](../archive/notebooks/reference/03b_cgm_market_intelligence.ipynb): earlier CGM market-intelligence workflow.

Files under `reproduction/frozen_long_history/` preserve the earlier model snapshot and replay materials. Use the current notebook and runner linked at the top for the V2 route.


## Source-workflow setup and archive boundaries

Supporting workflows may require the original local exports, source credentials, or upstream files. A directory move does not supply those inputs. Four shallow root finders were adjusted to find the project from the nested workflow folder. Existing raw-input and project-identity guards remain in place.

Financial QA retains its `DXCM_PROJECT_ROOT` option. 03G retains `PROJECT_ROOT_OVERRIDE` and its original cache requirement. The 03b descriptive bridge retains its original export behavior, including `cwd/outputs` when its expected processed-search folder is absent.

Archived notebooks retain their original source bytes and may require their original layout or environment. Their presence records the research history; it does not mean each old stage was rerun during cleanup. The [archive note](../archive/README.md) explains this boundary.

The focused software checks are described in the [test guide](../tests/README.md). They are separate from the model's historical and Q2/Q3 accuracy comparisons.
