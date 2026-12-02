"""Run the existing source-data checks with the standard unittest runner.

Some original checks use unittest classes and others use plain test functions.
This entry point collects both styles. It adds no new test cases.
"""

from __future__ import annotations

import importlib.util
import inspect
from pathlib import Path
import unittest


TEST_MODULES = (
    "test_verified_competitive_intelligence.py",
    "test_demand_timeseries_v1.py",
    "test_crossplatform_evidence_v1.py",
)


def build_suite() -> unittest.TestSuite:
    suite = unittest.TestSuite()
    loader = unittest.TestLoader()
    directory = Path(__file__).resolve().parent
    for filename in TEST_MODULES:
        source = directory / filename
        spec = importlib.util.spec_from_file_location(source.stem, source)
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load {source}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        suite.addTests(loader.loadTestsFromModule(module))
        for name, check in inspect.getmembers(module, inspect.isfunction):
            if name.startswith("test_") and check.__module__ == module.__name__:
                suite.addTest(unittest.FunctionTestCase(check, description=f"{source.stem}.{name}"))
    return suite


if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(build_suite())
    raise SystemExit(0 if result.wasSuccessful() else 1)
