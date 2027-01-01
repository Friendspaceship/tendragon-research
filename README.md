# Tendragon Research

**Agentic research and workflow engineering for quantitative and qualitative research.**

**Daniel Fenge** — [LinkedIn](https://www.linkedin.com/in/daniel-fenge-850a1a13/) · [Academia.edu](https://independent.academia.edu/DanielFenge) · [Substack](https://substack.com/@tendragoncloud) · [GitHub](https://github.com/Friendspaceship)

Tendragon Research is an independent research and development project focused on agentic AI systems, their use in substantive scientific research, and the development and evaluation of agentic research methods and infrastructure.

The initial release provides an offline-first research toolkit and worked examples from empirical and qualitative research, including evidence verification, independent interpretation, critical review and reproducible quantitative analysis. Some tools have been used in real research or exploratory model experiments; others have only been exercised in limited software tests. This is a developing research environment, not evidence that agentic workflows consistently improve research outcomes.

## Research foundations

The lab builds on Daniel Fenge's research into wisdom, paradigmatic awareness and artificial intelligence, dating back to 2025. [*Technological Advancement and the Wisdom Gap: A Solution to the Fermi Paradox*](https://www.academia.edu/129287971/Technological_Advancement_and_the_Wisdom_Gap_A_Solution_to_the_Fermi_Paradox_Vs_202506011500_) (June 2025) investigated the imbalance between technological capability and the wisdom required to direct it. [*Raising Paradigmatic Awareness: Preliminary Ideas for Paradigm Testing of Generative AI Systems*](https://www.academia.edu/144013356/Raising_paradigmatic_awareness_Preliminary_Ideas_for_Paradigm_Testing_of_Generative_AI_Systems) (2025) and [*The Idea of Paradigm Testing of LLMs*](https://www.lesswrong.com/posts/R4qBeAHjpFFdEKEe9/the-idea-of-paradigm-testing-of-llms) (October 2025) brought these concerns into AI research: how do the assumptions and evaluative frameworks of researchers and AI systems shape what they are able to recognize, question and investigate?

The empirical and methodological core of this work is the CPT-RED research programme, initiated in 2025 and continued in 2026. Its work on the Conventional Paradigm Test (CPT), cross-model evaluation, replication and qualitative case analysis led to the February 2026 study [*Judge-Mediated Mapping of Epistemic Structures in TruthfulQA: An Exploratory Study with the CPT Anchor-5 Protocol*](https://github.com/Friendspaceship/epistemic-markers2026/blob/main/manuscript/20260208%20Judge-Mediated%20Mapping%20of%20Epistemic%20Structures%20in%20TruthfulQA%20An%20Exploratory%20Study%20with%20the%20CPT%20Anchor-5%20Protocol%20v15.md) and its substantially expanded November 2026 preprint, [*Stepping into a Fireplace: Judge-Mediated Mapping of Epistemic Compression in TruthfulQA*](https://github.com/Friendspaceship/epistemic-markers2026/tree/main/20261116_Stepping_into_a_Fireplace_preprint25_32_CLI). The latter compares 21 evaluator configurations on the same corpus of 817 answer pairs using seven epistemic dimensions and qualitative case analysis. It treats the evaluators' differing judgments as part of the phenomenon being investigated, rather than assuming any one model provides a neutral standard.

In parallel, Daniel Fenge's philosophical and interdisciplinary research programme has developed these questions through work on wisdom, alignment and conscious coevolution. The ongoing, unpublished working manuscripts *Technological Power, Practical Wisdom, and the Alignment Problem* and *Conscious Coevolution: The Wisdom Gap in Human–AI Development* ask how humans can exercise and develop judgment as AI capabilities expand, including the capacity to reconsider the ends and assumptions that guide technical and scientific work.

Tendragon Research brings this history of empirical research, philosophical inquiry and agentic research practice into a shared engineering environment. Evaluation is one instrument within this broader programme, whose longer-term concern is how artificial intelligence can support human survival, wisdom and flourishing. The project develops practical research methods without reducing the diversity, rigor or capacity for self-correction of inquiry.

## Research portfolio and publications

[Explore the research portfolio and publications](RESEARCH.md) — an overview of the research projects, their documented status and public papers, including CPT-RED, qualitative inquiry, local language models, agentic architectures, model failure analysis, education, AI risk and philosophical research.

## Quick start

The examples use the Python standard library. The test suite was run with Python 3.14.4.

```sh
python3 -m unittest discover -s tests
python3 followup.py ruhr
python3 lab.py start .runs/schools-first studies/schools/opening.json --team human human --reviewer human
python3 lab.py packet .runs/schools-first
```

The Ruhr command prints the calculation and its review brief. The Schools commands open a local manual round and print the material a reader can use. Run the Schools example in a fresh directory for each round. The walkthrough uses files on your machine and needs no model account.

## Selected tools and research examples

These are selected tools and examples drawn from several research projects, not an inventory of the research workstreams. See the [research portfolio](RESEARCH.md) for the broader programme.

| Area | Scope |
| --- | --- |
| [Research workflow](docs/workflow.md) | Prepare source packets, gather independent readings, submit a review, and record a human decision. |
| [Evidence and source recovery](docs/workflow.md#evidence-and-source-recovery) | Verify proposed quotations against source text and distinguish exact editions from related works when auditing searches. |
| [Ruhr school departures](studies/ruhr/README.md) | Recalculate regional rates and test whether the increase persists when any one locality is removed. |
| [Coding time with AI assistance](studies/coding_time/README.md) | Reproduce an estimate from the early-2025 METR study and examine its sensitivity to analysis choices. |
| [Tokenized behavioural patterns (TOK)](studies/tok/README.md) | Technical working report: measurement audit, trajectory error persistence, dialogue repair and limitations. [Deutsch](studies/tok/de.md). |
| [AI tools in schools](studies/schools/README.md) | Practice revising an interpretation when a longer excerpt from a public parliamentary exchange becomes available. |

The tools began in Agentic Research Lab. The [source and rights notes](docs/provenance.md) identify the earlier work, the external inputs and the terms that apply to them.
