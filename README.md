# DragonCloud Research

DragonCloud Research is an offline-first toolkit and collection of examples for human–AI research. It brings together evidence checking, independent readings, structured review, and reproducible analysis.

## Quick start

The examples use the Python standard library. The test suite was run with Python 3.14.4.

```sh
python3 -m unittest discover -s tests
python3 followup.py ruhr
python3 lab.py start .runs/schools-first studies/schools/opening.json --team human human --reviewer human
python3 lab.py packet .runs/schools-first
```

The Ruhr command prints the calculation and its review brief. The Schools commands open a local manual round and print the material a reader can use. Run the Schools example in a fresh directory for each round. The walkthrough uses files on your machine and needs no model account.

## Workstreams and examples

| Area | Scope |
| --- | --- |
| [Research workflow](docs/workflow.md) | Prepare source packets, gather independent readings, submit a review, and record a human decision. |
| [Evidence and source recovery](docs/workflow.md#evidence-and-source-recovery) | Verify proposed quotations against source text and distinguish exact editions from related works when auditing searches. |
| [Ruhr school departures](studies/ruhr/README.md) | Recalculate regional rates and test whether the increase persists when any one locality is removed. |
| [Coding time with AI assistance](studies/coding_time/README.md) | Reproduce an estimate from the early-2025 METR study and examine its sensitivity to analysis choices. |
| [AI tools in schools](studies/schools/README.md) | Practice revising an interpretation when a longer excerpt from a public parliamentary exchange becomes available. |

The tools began in Agentic Research Lab. The [source and rights notes](docs/provenance.md) identify the earlier work, the external inputs and the terms that apply to them.
