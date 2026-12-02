# Historical tests and example-data scripts

These files preserve earlier project stages. They are excluded from the current test command and from default pytest collection. Their source bytes are unchanged.

| File | Original role |
| --- | --- |
| `test_dynamic_discovery.py` | Early general product and keyword discovery |
| `test_app_screening.py` | Early app-candidate screening rules |
| `test_google_ads_adapter.py` | Mocked Google Ads adapter and discovery integration |
| `test_module03_full_mock.py` | Mocked end-to-end run of the early Module 03 pipeline |
| `test_market_intelligence_v4.py` | Earlier market-intelligence and top-100 views |
| `test_dxcm_pipeline.py` | Full financial-preparation notebook checks, called through `main()` |
| `test_dxcm_financial_analysis.py` | Full financial-analysis notebook checks, called through `main()` |
| `generate_demo_inputs.py` | Synthetic demonstration inputs for those earlier financial notebooks |

The two financial files are script-style notebook checks, not ordinary collected pytest cases. The generator produces synthetic examples, not the real research inputs.

Archived scripts retain their original project-layout assumptions. Treat them as historical source. Use an original-layout copy for a separate historical replay; do not run them as part of the current V2 review.

For the maintained offline checks and their actual scope, read [`tests/README.md`](../../tests/README.md).
