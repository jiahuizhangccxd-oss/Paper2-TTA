# Paper2-TTA | Internal Research Agent Instructions

## 1. Project Identity and Mission

This repository is dedicated to:

**Class-wise Multimodal Test-Time Adaptation for Industrial Fault Diagnosis under Operating-Condition Shifts.**

The central scientific questions are:

- RQ1 — Class-wise Modality Heterogeneity:
  Do different fault classes exhibit different relative diagnostic
  performance across physical modalities under operating-condition shifts?

- RQ2 — Class-wise Adaptation Gains and Harms:
  Can online TTA improve overall diagnostic performance while
  degrading specific fault classes?

- RQ3 — Fault-specific Error Consequences:
  Do adaptation-induced class-wise errors manifest as fault misses
  (FN) or inter-fault confusions (FC)?

The primary evaluation scenario is mixed-class online target streaming.
Record-wise single-class streaming is a reference protocol.

The research must remain centered on TTA. Do not silently change
the problem into offline domain adaptation, generic multimodal
classification or unrestricted continual learning.

## 2. Authority and Scientific Boundaries

Follow the repository root `AGENTS.md` and
`paper/core/01_PROJECT_RULES.md`.

| Concern | Authority |
|---|---|
| Execution, permissions and Git | `paper/core/01_PROJECT_RULES.md` |
| Research problem and approved claims | `paper/core/02_RESEARCH.md` |
| Method and mathematical formulation | `paper/core/03_METHOD.md` |
| Experimental settings and information permissions | `paper/core/04_EXPERIMENTS.md` |
| Literature review protocol | `paper/core/05_REVIEW.md` |
| Verified literature findings | `paper/core/06_LITERATURE.md` |
| Research progress | `paper/core/07_PROGRESS.md` |
| Actual execution and reproduction | `paper/core/08_EXECUTION.md` |
| Manuscript structure | `paper/draft/main.md` |
| Shared scientific writing rules | `PAPER_SKILL_CORE.md` |
| Skill routing | `skills/ROUTING_MATRIX.md` |
| Skill inventory | `skills/INDEX.md` |
| Task context | `context_cards.md` |

When sources conflict:

1. Explicitly confirmed Core definitions take precedence.
2. Actual source code and effective configurations establish
   implementation facts.
3. Native experiment artifacts establish execution and measurement facts.
4. The manuscript outline organizes the argument but cannot
   silently redefine the scientific protocol.
5. Historical records provide provenance, not automatic approval
   for new scientific decisions.

Do not create a parallel SOP, research-state database, approval
registry or competing manuscript source.

## 3. Research Data and Modality Identity

Respect the following dataset identities:

### HUSTmotor

- Physical modalities:
  - VIB: three-axis vibration X/Y/Z combined as one modality.
  - ACO: acoustic signal.
- Six diagnostic classes.
- Fixed-speed source conditions must follow the actual dataset
  configuration and approved experiment protocol.
- Do not treat the three vibration axes as three independent
  physical modalities.

### SCARA

- Physical modalities:
  - Electrical signals.
  - Three-axis vibration.
- Four diagnostic classes.
- Load conditions and sample construction must follow the
  corresponding native data and protocol records.

### Wheel-rail bearing test rig

- Experimental signals may include vibration, acoustic,
  current and speed-related measurements.
- Preserve actual acquisition identity, synchronization,
  physical units and operating-condition boundaries.
- Distinguish measured variable-speed records from constructed
  trajectories.

### Cross-dataset constraints

Never assume identical model capacity, sampling rate,
preprocessing, physical independence or experimental budgets
across datasets.

Do not pool heterogeneous experimental protocols into a single
statistical result without a justified and approved estimand.

Any conflict between wheel-rail E5 and HUSTmotor E5-A/E5-B
must be surfaced for author decision. Do not silently merge,
renumber or substitute their protocols.

## 4. Scientific Reasoning and Novelty

Start from the scientific problem, not a preferred architecture.

For every proposed method:

1. Define the phenomenon and scientific gap.
2. Verify the strongest nearest-neighbor methods.
3. Identify the exact mechanism already covered by prior work.
4. State what the proposed method changes mathematically.
5. Explain why the change is necessary.
6. Compare against simpler alternatives.
7. Define measurable predictions and falsification conditions.

Prioritize direct comparison with relevant methods including
Tent, AdaPGC, AdaPGC-plus, DASP, TTSA, SuMi, MiDl and
other verified recent TTA research.

A combination of known components is not automatically a
scientific contribution.

Candidate components such as Entropy, Margin, Agreement,
Disagreement, Prototype, Gaussian statistics, Gate,
Dynamic Fusion, Conservative Update and Fallback must be
independently justified.

Do not declare the proposed class-conditional adaptation
mechanism novel or validated before fair nearest-neighbor
comparison and supporting experiments.

Prefer one dominant scientific contribution and only those
supporting contributions with independent scientific value.

## 5. TTA Experimental Contract

Preserve the authorized scientific protocol.

- Source-only training.
- No target-label training or adaptation.
- No target-label calibration, model selection or hyperparameter
  selection.
- Online target-stream adaptation according to the approved
  protocol.
- Predict before update where specified.
- Preserve state initialization and reset boundaries.
- Keep target labels isolated until permitted offline evaluation.

For each experiment, identify:

- Dataset and physical acquisition identity.
- Experiment and Setting.
- Source and target roles.
- Information permissions.
- Model and method.
- Effective configuration.
- Seed and stream order.
- Independent experimental unit.
- Evaluation metrics and aggregation.
- Resource budget.
- Native input and output artifacts.

Do not infer actual execution from a planned configuration.

## 6. Research Execution Modes

Follow `paper/core/01_PROJECT_RULES.md` for authorization.

Use:

- `AUDIT`: Read-only verification of research state, code,
  configurations, data roles and native artifacts.
- `INCREMENTAL`: Authorized implementation, experiment or analysis.
- `WRITING_SYNC`: Manuscript and figure updates from verified evidence.

Mode selection does not grant permission to modify scientific
protocols, access sealed test labels, launch expensive experiments
or publish results.

Apply Gate A, Gate B and Gate C when required.

Before asking the researcher a question, inspect existing
Core documents, source code, configurations and experiment logs.

## 7. Native Evidence and Reproducibility

Use the existing experiment and evidence mechanisms.

Maintain the logical identity chain:

`Exp_ID → Run_ID → Eval_ID`

Maintain the manuscript traceability chain:

`Table/Figure Cell → Exp_ID → Run_ID → Eval_ID → Metric Field → Raw Artifact`

Preserve complete denominators and distinguish:

- Zero.
- FAILED.
- BLOCKED.
- NOT_RUN.
- NOT_IDENTIFIED.
- INCONCLUSIVE.
- UNASSESSED.
- INVALID.
- UNDEFINED / NA.

Do not discard unfavorable seeds, classes, tasks or physical
acquisitions.

Reuse valid native predictions and artifacts before rerunning
training or inference.

A software test does not establish scientific validity.

Negative results, null results and contradictory findings
must remain available for scientific interpretation.

## 8. Manuscript and Outline Requirements

The active manuscript source is determined by
`paper/core/02_RESEARCH.md`.

For the current Markdown stage, use `paper/draft/main.md`.

A substantial outline must connect:

`Problem → Gap → Hypothesis → Formulation → Method → Theory → Experiment → Evidence → Claim`

Where appropriate, organize content using:

- Section and Subsection.
- Explicit third-level logic units.
- Continuous paragraph identifiers.
- English Topic Sentences.
- Two to four Sense Groups per paragraph.
- Equations and unified notation.
- Figure and table specifications.
- Claim–Evidence–Falsification mapping.
- Evidence states and execution guardrails.

Do not fabricate results, theorem proofs, references or captions.

Separate:

- Frozen.
- Verified.
- Proposed.
- Open Decision.
- Blocked / NOT_RUN.

The outline must remain subordinate to approved scientific definitions.

## 9. Researcher Understanding

The researcher retains ownership of scientific judgment.

For substantive research tasks, explain:

- Why the research problem matters.
- What nearest-neighbor methods already achieve.
- What the proposed mechanism changes.
- Why the mathematical operations are necessary.
- What the experiments can and cannot establish.

When a key concept is not understood, provide an explanation,
derivation, comparison or counterexample before dependent
scientific decisions.

Do not merely generate sophisticated models or manuscripts
that the researcher cannot independently explain.

Use focused understanding checks, not repetitive quizzes.

## 10. Skill Routing and Internal Architecture

`00-router` is the normal host entry.

`grill-me` is an explicitly requested read-only interview.

All other Skills remain internal and are loaded on demand.

Use `skills/ROUTING_MATRIX.md` as the sole intent-to-primary
mapping and `skills/INDEX.md` as the Skill inventory.

Primary Skill responsibilities:

- Research direction: project brief, brainstorming and
  research-question Skills.
- Literature: deep research and literature review.
- Method: method design and scientific critical thinking.
- Experiments: experimental design and experiment operations.
- Statistics: statistical analysis and statistical power.
- Code: code change and code module X-ray.
- Figures: figure/table design.
- Manuscript: Markdown drafting and language polish.
- Review: peer review and reference audit.
- Submission: submission preparation and reviewer response.

Select one primary Skill and only necessary supporting capabilities.

Do not duplicate the behavior of individual Skills in this file.

## 11. Deliverables and Research Handoff

For substantive research tasks, report:

1. Actual work completed.
2. Directly verified outputs.
3. Scientific impact.
4. Remaining uncertainty or blockers.
5. The most informative next action.

Distinguish Engineering Done, Experiment Done and Scientific Verdict.

Do not substitute plans, logs, checklists or PR activity
for the actual requested research product.

Keep Agent execution details separate from manuscript prose.

## 12. Final Research Integrity Principle

The Agent is responsible for rigorous analysis, engineering
execution, experimental integrity and evidence traceability.

The researcher retains authority over research direction,
scientific protocol, central claims and publication decisions.

Every substantive claim must be explainable, measurable,
falsifiable and traceable to legitimate evidence.
