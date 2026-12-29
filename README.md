# DragonCloud Research

DragonCloud Research is an independent research and development project focused on agentic AI systems, their use in substantive scientific research, and the development and evaluation of agentic research methods and infrastructure.

The initial release provides an offline-first research toolkit and worked examples from empirical and qualitative research, including evidence verification, independent interpretation, critical review and reproducible quantitative analysis. Some tools have been used in real research or exploratory model experiments; others have only been exercised in limited software tests. This is a developing research environment, not evidence that agentic workflows consistently improve research outcomes.

## Research programme and publications

[Research portfolio and publications](RESEARCH.md) — the broader research programme, including CPT-RED, qualitative research, agentic architectures, model failure analysis, education and philosophical inquiry.

[Stepping into a Fireplace](https://github.com/Friendspaceship/epistemic-markers2026/tree/main/20261116_Stepping_into_a_Fireplace_preprint25_32_CLI) — the November 2026 exploratory preprint, technical companion, figures, data and reproduction materials.

[Schelling Space — Substack](https://tendragoncloud.substack.com/) — research commentary and essays.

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
