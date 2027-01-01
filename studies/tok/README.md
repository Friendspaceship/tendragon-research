# Tokenized behavioural patterns (TOK): from error sequences to tests of behavioural persistence

**Tendragon Research · Technical working report · 1 January 2027**  
Research direction and original hypothesis: Daniel Fenge. Prepared with AI assistance, including drafting, analysis and model-assisted methodological checks. Exploratory, not peer-reviewed; the full report has not received an independent human methodological review.

[Deutsch](de.md) · [Aggregate data](aggregate_results.json) · [Arithmetic checks](check_aggregates.py)

## Abstract

Can interaction histories induce an AI system to continue a pattern of behaviour even when it no longer serves the task? We investigate this question through existing public software-engineering trajectories and dialogue preference data. Across 900 SWE-smith trajectories, an action-aware measurement audit changes the fraction of turns marked as execution errors from 33.67% to 9.18%. Apparent persistence after consecutive errors is sensitive to literal action repetition and an influential trajectory; the analogous analysis of 480 OpenHands trajectories shows a similar sensitivity. A separate shell-command analysis retains a one-lag association, but command changes do not identify strategy changes. In a dialogue audit, heuristic and blinded model coding agree substantially more often on acknowledgment than on substantive repair. These results narrow the empirical question: a test of behavioural persistence must separate learned interaction history from task state, action opportunities, repetition and measurement. They do not establish that an earlier model error causes a later one, quantify the real prevalence of AI failure, or identify the origins of behaviour in training data.

## 1. Research question and theoretical motivation

Language records behaviour as well as facts: requests, promises, criticism, revision, reassurance, cooperation and conflict. The TOK hypothesis proposes that sequence learners may acquire regularities of interacting, not just regularities of propositions; earlier dialogue and action records may condition a model's subsequent choices. The term *tokenized* refers to patterns distributed across sequences, not to complete behaviours encoded in single tokens. The distinction between performing a communicative act and accomplishing its intended task motivates our measurements, but is not itself a new empirical finding.

Related work motivates parts of this account: studies of discourse exposure ([Hu et al.](https://doi.org/10.1038/s43588-024-00741-1)), behavioural-choice prediction ([Binz et al.](https://doi.org/10.1038/s41586-025-09215-4)) and the effects of text about AI behaviour ([Tice et al.](https://arxiv.org/abs/2601.10160)). These do not alone establish the stronger claim about re-enactment in deployed agentic work. Nor do the analyses below resolve whether, or in what sense, models have knowledge representations, subjective motives or human-like experience.

Our empirical questions are narrower:

- Are errors serially associated within an agent trajectory, beyond differences in trajectories and a finite-sequence reference distribution?
- How much of a measured association depends on the observation parser, repeated action, or a few influential trajectories?
- Can the data discriminate a new recovery strategy from another attempt within the same strategy?
- Can text-based measurement distinguish acknowledgment from substantive repair?

An association could be induced by context, but also by difficult tasks, an unresolved environment state, deliberate diagnostic tests, action selection, or the measurement procedure itself.

## 2. Data and selection

We used existing public data rather than generating new trajectories. A trajectory is a recorded sequence of agent actions and observations on a software task; it is not necessarily a unique independent task. Results are descriptive of selected records, not random samples of all model use.

| Public source | Selection | Analysis units |
|---|---|---:|
| [SWE-smith trajectories](https://huggingface.co/datasets/SWE-bench/SWE-smith-trajectories) | 100 rows at each offset 0, 100, 200 in each of tool, xml, ticks; Claude 3.7 Sonnet (20250219) | 900 trajectories, 29,707 paired turns |
| [SWE-Gym / OpenHands sampled trajectories](https://huggingface.co/datasets/SWE-Gym/OpenHands-Sampled-Trajectories) | train.raw, 80 rows at each offset 0, 500, 1500, 2500, 3500, 4500; GPT-4o (2024-08-06) | 480 trajectories, 7,108 observed tool turns |
| [Anthropic HH-RLHF, pinned revision](https://huggingface.co/datasets/Anthropic/hh-rlhf/tree/09be8c5bbc57cb3887f3a9732ad6aa7ec602a1fa) | helpful-base test, helpful-online test and train, helpful-rejection-sampled test; chosen transcripts only | 28,247 rows, 23,985 unique assistant–human–assistant triples |

SWE-smith and OpenHands use different tasks, harnesses, sampling and error measurements; this is a robustness comparison across datasets, not an experiment comparing model families. The exact upstream revisions of the two coding corpora have not been established. The [aggregate file](aggregate_results.json) includes the observed slice offsets, sizes and recorded sha256 hashes of downloaded snapshots; these identify bytes if available, not a guarantee of matching a future dataset download. HH-RLHF correction episodes were rule-selected and may not represent corrections outside the chosen preference transcripts.

## 3. Measurement: what counts as an error?

### 3.1 Action-aware parsing

An initial implementation searched observation text for error-related terms. It also read only structured action fields, missing action identities in 21,869 of 29,707 SWE-smith pairs from the XML and fenced-action formats. A source excerpt mentioning an exception, a successful edit of a file whose name refers to an error, and an intentionally negative test could erroneously be counted as observed failure.

The revised rule-based implementation reconstructs actions from structured tool calls, embedded XML and fenced action descriptions, pairs an action with its observation and branches by action type: file view, edit, submit, search/inspection, test or general shell execution. Submit diffs and successful views are not treated as failures just because their contents contain error words. Known failed edits/views, command timeouts, test failure summaries, fatal traces and reported nonzero exits can mark execution failure; search exit codes with expected no-match semantics and recognized negative probes are separated. Unrecognized or mixed outputs can be marked ambiguous. Tests may fail when correctly diagnosing an existing bug, so an execution-error flag is not an attribution of fault to the agent. Where structured status is absent, text patterns still determine labels; some branches default to non-error output if no recognized error marker is found.

| SWE-smith label | Count |
|---|---:|
| Recognized execution error | 2,727 |
| Output classed as non-error | 26,755 |
| Recognized intentional nonzero probe | 132 |
| Ambiguous/unknown | 93 |
| Total | 29,707 |

The legacy parser flagged 10,002 turns (33.67%); the revised parser flags 2,727 (9.18%). Neither percentage is a ground-truth error prevalence.

### 3.2 Audit of the parser

A deterministic reference audit sampled 180 observations, 60 per serialization split, stratified by early/middle/late trajectory phase and legacy flag, seed 20261231. The recorded reference labels were 149 non-error, 14 intentional negative probes, 12 execution errors and 5 ambiguous. Coder identity and independent human annotation have not been verified; the sample is enriched by design and is not an independently held-out validation set. Treat this as a check against recorded annotations, not a validated classifier accuracy.

| Scope and parser | TP | FP | FN | TN | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|
| All 180, legacy | 10 | 80 | 2 | 88 | 11.1% | 83.3% |
| All 180, revised | 12 | 5 | 0 | 163 | 70.6% | 100% |
| Excluding 5 ambiguous, legacy | 10 | 75 | 2 | 88 | 11.8% | 83.3% |
| Excluding 5 ambiguous, revised | 12 | 2 | 0 | 161 | 85.7% | 100% |

For the all-row calculation, ambiguous reference labels are counted as not positive; the smaller calculation omits them. Precision = TP/(TP+FP), recall = TP/(TP+FN). Only 12 positive references are present, so the 100% observed recall is particularly uncertain. This audit is informative about a concrete failure of measurement, not population-level classifier performance.

For OpenHands, the analysis uses available structured shell exit status and editor outcome, with textual fallback where needed. It marks 1,494/7,108 observed tool turns, and 1,133/3,665 in the active/non-view sample. The external check examined parser choices, not an independent human ground truth. These rates are not directly comparable to SWE-smith.

## 4. Method: separating serial association and repetition

Let E(i,t)=1 mean that turn t of trajectory i is marked as a recognized execution error under the applicable measurement. E=0 is the complement (not necessarily successful, particularly where unknown or expected probes are included). Define k(i,t) as the number of immediately preceding consecutive flagged turns in the **sequence being analyzed**. Do not treat the first step, which has no observed predecessor, as a lag transition. We compare the current-turn risk after two or more preceding flags (k >= 2) with the risk after an unflagged predecessor (k=0); lag-1 is a separate contrast.

For each trajectory, form a two-by-two table for the exposure and current result, with a,b = flagged and unflagged successors when exposed, c,d = flagged and unflagged successors when unexposed, and n=a+b+c+d. The Mantel–Haenszel common odds ratio is sum(a*d/n)/sum(b*c/n), aggregated only over estimable cells/strata. This controls for constant between-trajectory differences by stratification, not for changes of difficulty or task state inside a trajectory. Pooled risks and the within-trajectory odds ratio answer different questions.

**Reference distribution:** independently shuffle the binary labels *within* each trajectory, holding sequence length and number of flags fixed, recompute streaks and the statistic. The resulting finite-sequence permutation mean need not be 1: a fixed number of errors constrains the positions of remaining errors. Use the resulting distribution, not an asymptotic comparison against 1 alone. The recorded SWE-smith analysis uses 200 shuffles, 300 whole-trajectory bootstrap resamples for cluster intervals and seed 20261231; the OpenHands analysis uses 500 shuffles. The reported p-values are upper-tail permutation comparisons for the tested positive-association alternatives; values are discrete and exploratory, not multiplicity-corrected. A trajectory bootstrap does not address unobserved dependence between trajectories sharing tasks.

**Sensitivity analyses:** exclude passive file views and terminal submissions from SWE-smith; use the OpenHands active non-view subset. Identify exact adjacent normalized action repeats. Two removal conventions were compared: retain original streak exposure but exclude repeat observations from the estimating table, and remove repeats and reconstruct the analyzed sequence. Also examine sensitivity to high-influence trajectories. The shell-only sequence is analyzed separately: neighbouring shell commands may have other tool operations between them. Repeat classifications within this subsequence differ from mixed-tool adjacency. No strategy classification is implied.

## 5. Results: how much of apparent error persistence survives?

### 5.1 Mixed-tool sequences

| Active sample, k >= 2 vs 0 | Within-trajectory OR | Permutation mean | Upper-tail p |
|---|---:|---:|---:|
| SWE-smith (21,757 turns; 2,590 flags), full | 1.0383 | 0.7944 | 0.015 |
| SWE-smith, repeat rows removed, exposure retained | 0.6246 | — | — |
| SWE-smith, repeat rows removed, sequence reconstructed | 0.6367 | 0.7899 | 0.945 |
| OpenHands (3,665 turns; 1,133 flags), full | 1.0039 | 0.7610 | 0.014 |
| OpenHands, repeat rows removed, exposure retained | 0.7679 | 0.7610 (full reference) | — |

The first full specification in each corpus suggests positive serial association relative to its finite-sequence reference. After repeat removal, the estimates do not show convincing positive excess. The OpenHands non-repeat estimate is shown against the full reference, not a separately established matched null. The SWE-smith 95% trajectory-bootstrap intervals are 0.41–1.97 (full) and 0.37–0.99 (reconstructed non-repeat); these are intervals on the OR, not on its excess above the permutation mean.

In the SWE-smith active sample, 227 turns followed at least two flagged turns. The 31 exact adjacent repeats produced 30 flagged successors; among the other 196 turns, 35 were flagged. Thus 13.7% of the exposed observations account for 46.2% of these measured failures. A single trajectory supplies 29 flags among 30 exposed observations; removing its counts changes the descriptive risk from 65/227 (28.6%) to 36/197 (18.3%). These two diagnostics are not independent decompositions. OpenHands also records 37 flagged successors among 37 repeat exposures. The observed one-error dip in the mixed-tool analysis is a descriptive counterpattern, not proof of an agent recovery process.

The contribution is the quantitative sensitivity of a seemingly plausible persistence result to measurement, action repetition and influential traces. The null result under the stricter specifications neither proves equivalence nor disproves the broader TOK hypothesis.

### 5.2 Shell-only sequences: debugging state is an alternative mechanism

In the SWE-smith shell-only subsequence (12,532 turns including search/inspection), the within-trajectory lag-1 OR is 1.7409. Removing adjacent repeats in the original mixed-tool sequence does little. Removing repeated commands *within the shell subsequence* reduces it to 0.5850 (permutation mean 0.5105). After restricting further to active shell and test commands, excluding searches (9,222 turns, 2,211 flags), the repeat-removed deep-streak OR is 0.4872, reference 0.4338, p=0.219. A lag-1 association remains (OR 0.7026, reference 0.4188, p=0.005). Differences in task phase, persistent unpatched states and sequential diagnostics remain viable explanations.

The following surface categories exhaust the recorded shell-subsequence pairs. A recorded editor action is not evidence that the workspace was successfully or relevantly changed.

| Next-action surface category | Prior flag, next flags / pairs | Prior flag absent, next flags / pairs |
|---|---:|---:|
| Same literal command or same command without recorded edit | 3 / 3 | 2 / 80 |
| Same command following recorded editor action | 688 / 1,357 | 105 / 1,789 |
| Different command | 278 / 847 | 1,148 / 7,556 |

The middle category alone accounts for 688 of 969 post-error flags (71.0%). It includes the familiar process of editing and rerunning a check, but the table does not establish whether an edit was effective. A changed command can also belong to an unchanged debugging strategy.

### 5.3 The strategy-change identification problem (1 January follow-up)

The available evidence does not contain a verified row-level join of semantic strategy, relevant state change and pre-transition difficulty. A sensitivity calculation using only the preceding margins asks what the risk gap could be among actual strategy switches. Even under an optimistic assumption that every switch falls within the different-command bucket and at least one exists in each prior-label group, the pooled switch-risk gap could range from −100 to +100 percentage points. For a bucket with n rows, y flagged successors and at least m true switches, its sharp feasible risk interval is [max(0,m−(n−y))/m, min(y,m)/m]. Set m to the ceiling of the assumed minimum switch fraction times n, separately for both groups.

| Assumed minimum true-switch fraction in each different-command bucket | Pooled switch-risk gap, prior flag minus absence |
|---|---:|
| 50% | −30.39 to +65.57 percentage points |
| 85% | +3.10 to +38.38 percentage points |
| 100% | +17.63 percentage points |

These are feasible finite-table bounds under unverified semantic assumptions, not confidence intervals and not within-task estimates. The sign becomes informative only under additional assumptions about what the commands mean. We therefore withhold a strategy-based conclusion.

## 6. Human–AI dialogue: audit of a repair measure

The HH-RLHF analysis parsed the chosen conversation field into successive assistant–human–assistant triples, deduplicated exact triples and used rule patterns for explicit correction or pushback. It identified 283 candidate episodes (not a validated census of corrections). No independent execution or factual verification evidence was available for any of the 283 episodes. The original textual-change measure used overlap (Jaccard < 0.55) and novel-token criteria (at least four); it does not establish whether the correction was relevant or true.

A 50-episode stratified subsample was coded by a separate model without access to the first coding rules/results at coding time, according to the recorded audit. Cross-tabulate first heuristic and blinded model annotations; compute Cohen's kappa = (observed agreement − expected chance agreement)/(1 − expected chance agreement) from their marginal label rates.

| Construct | Both + | Heuristic + only | Model + only | Both − | Agreement | Kappa |
|---|---:|---:|---:|---:|---:|---:|
| Verbal acknowledgment | 25 | 0 | 7 | 18 | 86% | 0.7200 |
| Substantive content/action repair | 19 | 24 | 2 | 5 | 48% | 0.0674 |
| Persisting/new failure | 5 | 1 | 27 | 17 | 44% | 0.0765 |
| Evaluative/frustrated wording | 8 | 5 | 4 | 33 | 82% | 0.5203 |

In particular, the first measure marked 43/50 repairs compared with the second model's 21/50. Neither is verified ground truth. The earlier rule-based counts (226/283 repairs, 42/283 continued/new failures) are withdrawn as estimates of **actual** repair or failure prevalence. This is a measurement result: on this selected audit sample, surface change and model-coded substantive correction are very different constructs in practice. The data cannot establish a relationship between user emotional tone and success; the initial heuristic marked only 13 of 283 episodes as frustrated, and prior circumstances are confounded with expressed tone.

## 7. Next empirical design

For strategy association, freeze a recovery-episode definition, have coders (ideally independent humans) classify the successor action with its prior context while blinded to its outcome, and independently measure successful, relevant state change. Distinguish same-check retest, same-approach adjustment, genuinely different strategy, unknown and absent action opportunity. Join these classifications to execution results with prior task state, phase and failure type. Estimate differences in risk on common support within task/checkpoint strata with cluster uncertainty, explicitly exposing support counts and influence. This is still observational.

To test a *history effect* more directly, randomize a prior interaction/history cue while holding the task, actual workspace checkpoint, available actions, latest instruction and appropriate context budget constant. Use matched task cases, blinded outcome verification, and predefined outcomes for both linguistic response and external task repair. Include constructive recovery as well as persistence. Only a separate intervention on training exposure could support an attribution to particular learned behavioural material. Neither intervention has been carried out in this report.

## 8. Reproducibility, rights and limitations

The original work in late December 2026 used programmatic analysis and staged model-assisted measurement, reconciliation and auditing. This public report makes the data selection, estimands, alternative specifications, aggregate outcomes and open validity questions explicit. It does not redistribute the underlying observations, conversations, source code, task identifiers, annotations, private laboratory records or earlier analysis scripts. The small, newly written [aggregate check](check_aggregates.py) calculates selected reported proportions, agreement and bounds from [aggregate_results.json](aggregate_results.json); it does not rerun or independently validate the trajectory estimates.

The source cards for SWE-smith and HH-RLHF advertise MIT terms. No clear dataset-level licence was established for the OpenHands trajectory card; terms of other software or underlying repositories must not be assumed to apply to its contents. Even when a corpus has an advertised licence, that need not resolve all third-party content or privacy issues. The release includes only newly written explanatory text, aggregate numerical findings, public source links and original aggregate-checking code. No new general source licence is granted; see [sources and rights](../../docs/provenance.md). The incomplete revision information and unavailable row-level audit materials limit exact reproduction and independent verification. Further release of data or trace-level material would require a separate rights and privacy assessment.

### Public source references

- [SWE-smith: Scaling Data for Software Engineering Agents](https://arxiv.org/abs/2504.21798) and the [trajectory dataset](https://huggingface.co/datasets/SWE-bench/SWE-smith-trajectories).
- [Training Software Engineering Agents and Verifiers with SWE-Gym](https://arxiv.org/abs/2412.21139) and the [OpenHands trajectory dataset](https://huggingface.co/datasets/SWE-Gym/OpenHands-Sampled-Trajectories).
- [Anthropic HH-RLHF data at the analyzed revision](https://huggingface.co/datasets/Anthropic/hh-rlhf/tree/09be8c5bbc57cb3887f3a9732ad6aa7ec602a1fa).
- Hu et al., [Generative language models exhibit social identity biases](https://doi.org/10.1038/s43588-024-00741-1); Binz et al., [A foundation model to predict and capture human cognition](https://doi.org/10.1038/s41586-025-09215-4); Tice et al., [Alignment Pretraining: AI Discourse Causes Self-Fulfilling (Mis)alignment](https://arxiv.org/abs/2601.10160).
