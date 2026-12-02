"""Load the recorded notebook definitions and actual aggregate inputs only."""
from pathlib import Path
import hashlib
import json
import os

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(variable, "1")
os.environ.setdefault("MPLBACKEND", "Agg")

EXPECTED_NOTEBOOK_SHA256 = "ebba2d8d7730271c5f07d690f55e8d72093419dd4f9fce0f9e5a3c19e63c8c20"


def load_runtime(artifact_root, float_precision="round_trip"):
    artifact_root = Path(artifact_root)
    notebook_path = artifact_root / "replay/method_review/source/05D_dxcm_joint_feature_model.ipynb"
    data_root = artifact_root / "results"
    notebook_bytes = notebook_path.read_bytes()
    if hashlib.sha256(notebook_bytes).hexdigest() != EXPECTED_NOTEBOOK_SHA256:
        raise ValueError("The preserved numerical source notebook does not match its recorded hash.")
    notebook = json.loads(notebook_bytes)
    namespace = {"__name__": "dxcm_closure_runtime"}
    source = "".join(notebook["cells"][2]["source"]).split("ROOT = discover_project_root()")[0]
    exec(compile(source, "05D_setup_definitions", "exec"), namespace)
    namespace["display"] = lambda *args, **kwargs: None
    for index in (3, 4, 6, 7, 8, 9, 10):
        source = "".join(notebook["cells"][index]["source"])
        exec(compile(source, f"05D_preserved_cell_{index}", "exec"), namespace)
    pd = namespace["pd"]
    tables = {name: pd.read_csv(data_root / f"05D_input_{name}.csv", float_precision=float_precision)
              for name in ("quarterly", "financial", "dictionary")}
    specs = [{**spec, "reason": "Declared retrospective candidate; 05D applies its existing pretest eligibility and selection."}
             for spec in namespace["DEFAULT_AMAZON_FEATURE_SPECS"]]
    inputs, short, history, extension = namespace["jd_prepare_long_history"](
        namespace, tables, specs, namespace["CFG"], namespace["TRAIN_TARGET_END"], namespace["FROZEN_ORIGIN"])
    for index in (13, 14):
        source = "".join(notebook["cells"][index]["source"])
        exec(compile(source, f"05D_preserved_cell_{index}", "exec"), namespace)
    namespace.update(TABLES=tables, INPUTS=inputs, SHORT_INPUTS=short,
                     NOTEBOOK_PATH=notebook_path, DATA_ROOT=data_root,
                     NOTEBOOK_SHA256=EXPECTED_NOTEBOOK_SHA256)
    return namespace
