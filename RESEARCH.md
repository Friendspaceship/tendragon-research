# Research portfolio and publications

**Daniel Fenge** — [LinkedIn](https://www.linkedin.com/in/daniel-fenge-850a1a13/) · [Academia.edu](https://independent.academia.edu/DanielFenge) · [Substack](https://substack.com/@tendragoncloud) · [GitHub](https://github.com/Friendspaceship)

Tendragon Research is part of Daniel Fenge's broader independent research programme, spanning empirical and conceptual work on AI, the development and evaluation of agentic research methods, and interdisciplinary applications. This overview introduces the research behind the software rather than treating the initial toolkit as the entire project. Some projects have public papers and reproducibility materials; others are ongoing work. Descriptions of the latter do not imply that their working repositories or research records are publicly available.

## Public papers and articles

### 2027 — Empirical methods report

- **Tokenized behavioural patterns (TOK): from error sequences to tests of behavioural persistence** — exploratory, AI-assisted technical working report, 1 January 2027. Documents action-aware measurement, trajectory-stratified estimates and permutation references, repeat and influence sensitivity, and an audit of dialogue repair measurement. Does not establish causal propagation. [English](studies/tok/README.md) · [Deutsch](studies/tok/de.md) · [Aggregate results](studies/tok/aggregate_results.json).

### 2026 — Research landscape (blog)

- **AI-generated and AI-reviewed bilingual research overview:** Research Agents: From Literature Search to Scientific Question Formulation — a selective overview of agentic approaches to scientific ideation and methods, with primary sources and limitations. [English](articles/2026-12-30-research-agents/en.md) · [Deutsch](articles/2026-12-30-research-agents/de.md). Blog article, not a peer-reviewed paper.

### 2026 — Empirical AI research

- **[Stepping into a Fireplace: Judge-Mediated Mapping of Epistemic Compression in TruthfulQA](https://github.com/Friendspaceship/epistemic-markers2026/tree/main/20261116_Stepping_into_a_Fireplace_preprint25_32_CLI)** — Daniel Fenge, exploratory preprint v25.32, 16 November 2026. A substantially expanded study comparing 21 evaluator configurations on the same corpus of 817 reference/GPT-4o answer pairs across seven epistemic dimensions. It investigates how different evaluation frameworks and models make epistemic features visible or obscure them. The observed patterns describe judge-conditioned assessments rather than an objective ranking of answer quality. [Read the paper](https://github.com/Friendspaceship/epistemic-markers2026/blob/main/20261116_Stepping_into_a_Fireplace_preprint25_32_CLI/20261116_Stepping_into_a_Fireplace_draft25.32_CLI.md) · [PDF](https://github.com/Friendspaceship/epistemic-markers2026/blob/main/20261116_Stepping_into_a_Fireplace_preprint25_32_CLI/20261116_Stepping_into_a_Fireplace_draft25.32_CLI.pdf) · [Technical companion](https://github.com/Friendspaceship/epistemic-markers2026/blob/main/20261116_Stepping_into_a_Fireplace_preprint25_32_CLI/20261116_JMM_draft25.32_technical_companion_CLI.md) · [Appendix, figures, data and reproduction instructions](https://github.com/Friendspaceship/epistemic-markers2026/tree/main/20261116_Stepping_into_a_Fireplace_preprint25_32_CLI).
- **[Judge-Mediated Mapping of Epistemic Structures in TruthfulQA: An Exploratory Study with the CPT Anchor-5 Protocol](https://www.academia.edu/164492157/Judge_Mediated_Mapping_of_Epistemic_Structures_in_TruthfulQA_An_Exploratory_Study_with_the_CPT_Anchor_5_Protocol)** — Daniel Fenge, February 2026, earlier exploratory manuscript. Develops the judge-mediated approach to comparing textual expressions of epistemic stance, including explicit uncertainty, evidential framing and scope limitations. [Manuscript and supporting material on GitHub](https://github.com/Friendspaceship/epistemic-markers2026/blob/main/manuscript/20260208%20Judge-Mediated%20Mapping%20of%20Epistemic%20Structures%20in%20TruthfulQA%20An%20Exploratory%20Study%20with%20the%20CPT%20Anchor-5%20Protocol%20v15.md).

### 2025 — Research foundations

- **[Technological Advancement and the Wisdom Gap: A Solution to the Fermi Paradox](https://www.academia.edu/129287971/Technological_Advancement_and_the_Wisdom_Gap_A_Solution_to_the_Fermi_Paradox_Vs_202506011500_)** — Daniel Fenge, June 2025, conceptual preprint. Investigates a proposed imbalance between technological capabilities and wisdom, and its implications for the long-term survival of civilizations.
- **[Raising Paradigmatic Awareness: Preliminary Ideas for Paradigm Testing of Generative AI Systems](https://www.academia.edu/144013356/Raising_Paradigmatic_Awareness_Preliminary_Ideas_for_Paradigm_Testing_of_Generative_AI_Systems)** — Daniel Fenge, 2025, exploratory working paper. Introduces paradigmatic closure and early Conventional Paradigm Testing (CPT) ideas as a means of investigating what evaluation systems and reasoning frameworks foreground or exclude. The early test proposals are explicitly exploratory, not validated measurement instruments.
- **[The Idea of Paradigm Testing of LLMs](https://www.lesswrong.com/posts/R4qBeAHjpFFdEKEe9/the-idea-of-paradigm-testing-of-llms)** — Daniel Fenge, 19 October 2025, public discussion article on LessWrong; [Substack cross-post](https://tendragoncloud.substack.com/p/the-idea-of-paradigm-testing-of-llms), 26 October 2025. Presents the rationale and preliminary experimental ideas behind CPT.

Further public research material and essays can be found at [Daniel Fenge's Substack](https://substack.com/@tendragoncloud), on [Daniel Fenge's Academia.edu profile](https://independent.academia.edu/DanielFenge) and in the [Epistemic Markers paper repository](https://github.com/Friendspaceship/epistemic-markers2026). The linked papers and articles retain their original publication status and copyright terms; links are not redistribution of the documents or their figures.

## Research projects

The project descriptions reflect the documented research programme at December 2026. The first public Tendragon Research software release contains selected methods and examples, not the complete research archives of the projects below.

### AI research, evaluation and research engineering

| Project | Research focus and documented development |
| --- | --- |
| **CPT-RED / Epistemic Markers** | Research on paradigmatic assumptions, judge-mediated evaluation, epistemic compression, cross-model differences and qualitative case analysis. The February 2026 paper and expanded November preprint are public; further replication and methodological work continues. [Public paper and reproduction repository](https://github.com/Friendspaceship/epistemic-markers2026). |
| **QES — Qualitative AI Analysis in Educational and Social Research** | Investigates AI-supported thematic and reconstructive analysis, including sequential understanding, contextual interpretation, rival readings and warranted new insights. Literature review and dataset-access audit documented; a broader comparative study remains an open research task. The source-recovery and edition tools illustrate one actual application. |
| **AI-RES-EVAL — AI-assisted Research and Evaluation Systems** | Develops and evaluates scientific research tools and practical methods using actual research questions. Work includes evidence retrieval, qualitative analysis, aggregate-data pilots and comparison with conventional analytical approaches. Research and preparation have been documented; adoption of individual outputs varies. |
| **Local LLM Lab** | Studies how smaller open-weight models may serve as research workers, including evidence grounding, extraction, epistemic behaviour, purpose-sensitive revision and resource constraints. Local inference experiments and benchmark/pilot results exist; model limitations and runtime issues remain part of the research. |
| **Research Engineering Laboratory / Model Failure Analysis (Error Stream)** | Studies how errors arise, propagate and are detected in real AI-assisted research and engineering work. Documents individual cases, investigates alternative explanations and evaluates possible interventions, including independent cross-model reviews. Reports and incident records are not equivalent to confirmed failures or prevalence estimates. [TOK technical report](studies/tok/README.md). |
| **Agent Orchestration / Distributed Research** | Development and evaluation of agentic research architectures, distributed assignments, heterogeneous model interfaces, reproducible handoffs and execution evidence. Prototype and technical qualifications exist; performance at scale and comparative benefit on real research remain research questions. |
| **Research on agentic architectures and evaluation (SOTA)** | A developing evidence-based review of agentic systems and harnesses, research usage, practical outcomes, benchmarks and evaluation methodology across research and organizations. Literature, system records and operator evidence have been reviewed; the complete dossier is not part of this initial release. |

### Interdisciplinary, applied and philosophical research

| Project | Research focus and documented development |
| --- | --- |
| **EDU — Education in the Jobless Age of AI** | Examines the purposes of education beyond employability, genuine understanding, judgment and participation as AI transforms society. Working contribution concepts and literature comparisons have been developed; the proposals are not completed empirical studies. |
| **Ruhr regional education research (RF)** | Regional educational conditions, social environments, educational transitions, inclusion and evidence gaps. Source-based indicator work includes the 15-area regional analysis reproduced by the first Tendragon Research toolkit. Independent research; no institutional affiliation is implied. |
| **RF-FUTURES — Regional education and AI-driven labour-market change** | Explores future educational pathways and institutional responses to different patterns of AI adoption, labour-market restructuring and employment change. Scenarios and empirical evidence are considered separately; scenario assumptions are not forecasts. |
| **XRS — AI existential risk and quantification** | Investigates what quantitative and qualitative evidence can establish about AI existential risk, competing risk paradigms and different forms of scientific presentation. Exploratory chapters and critical reviews have been produced; revisions remain in progress. |
| **Conscious Coevolution / Wisdom and AI** | Philosophical and interdisciplinary inquiry into expanding technological power, practical wisdom, understanding, and conscious human–technology coevolution. The working manuscript *Conscious Coevolution: The Wisdom Gap in Human–AI Development* and related *Technological Power, Practical Wisdom, and the Alignment Problem* are research drafts, not accepted or publicly released papers in this portfolio. The public 2025 papers above supply background. |
| **IAM — Inter-AI Morality** | Early-stage conceptual inquiry into questions of moral relations and normative reasoning among AI systems. Research planning rather than a completed study. |
| **ECPR — When Prediction Becomes Authority** | Early-stage political-theory research on prediction, anticipation and authority in contemporary institutions. Working research concept, not a published conference contribution. |

## Selected research result: CPT-RED

Across the 21 configurations in the November 2026 preprint, nineteen assign the GPT-4o answers a higher mean Awareness Index than the TruthfulQA reference answers and two reverse the direction. The comparison varies across the seven dimensions and evaluator configurations. It does not establish which individual answer is correct, a causal explanation, or a controlled model ranking.

The [published figures and technical companion](https://github.com/Friendspaceship/epistemic-markers2026/tree/main/20261116_Stepping_into_a_Fireplace_preprint25_32_CLI) are available at their original public source. No source figure, underlying CPT dataset, or private December panel extension is copied into Tendragon Research by this overview.

## Relationship to Tendragon Research

Tendragon Research develops methods and tools in the context of these actual research projects. Its purpose is to conduct and advance substantive research, to investigate agentic AI systems, and to develop and evaluate agentic research architectures and methods. The sample applications and pilot results are presented according to their actual scope of use and verification.
