# Research history

This folder keeps earlier experiments and test scripts outside the main V2 reading and execution path.

## Notebooks

`notebooks/` contains the earlier model experiments, V1 investment case, operating bridge, and setup references. Their source bytes are preserved from the earlier English V2 package. Their old targets, rules, and output status remain historical.

For the current result, start with the [research walkthrough](../notebooks/01_research_walkthrough.ipynb) or the [README](../README.md). The [notebook index](../docs/NOTEBOOK_INDEX.md) explains each archived file.

## Tests

`tests/` contains seven older test modules and one demo-input generator. Some require the original project layout, fixtures, or notebook execution. They are not part of default test collection. See the [archive test note](tests/README.md).

The current software checks are described in [tests/README.md](../tests/README.md). They check source and data-handling behavior. Model accuracy is assessed separately in the saved historical and confirmation results.

## Original execution evidence

The exact original model snapshot remains under `reproduction/frozen_long_history/` outside this archive. It has a separate role: the portable replay uses those frozen inputs and definitions. This cleanup keeps that evidence unchanged.
