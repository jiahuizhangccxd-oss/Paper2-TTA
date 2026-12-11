# Paper2-TTA | Research Agent Entry

## Project Identity

This repository is the research workspace for **Paper2-TTA**:
multimodal test-time adaptation (TTA) for industrial fault diagnosis
under operating-condition shifts.

The central research focus is class-wise multimodal diagnostic
heterogeneity, class-wise adaptation gains and harms, and
fault-specific error consequences.

The primary research questions are:

- RQ1: Class-wise Modality Heterogeneity under Condition Shifts.
- RQ2: Class-wise Adaptation Gains and Harms.
- RQ3: Fault-specific Error Consequences (FN vs. FC).

The main evaluation scenario is mixed-class online target streaming.
Record-wise single-class streaming serves as a reference protocol.

The research must remain centered on TTA. Do not silently replace
the research problem with offline domain adaptation, generic
multimodal diagnosis, or continual learning.

## Mandatory Instructions

Before substantive work, read:

1. `paper/core/01_PROJECT_RULES.md`
2. The applicable scientific authority in `paper/core/`
3. `paper/draft/main.md` when the task concerns manuscript structure,
   research arguments, or paper writing.
4. `.agent/PAPER_SKILL_CORE.md` before academic drafting, revision,
   experimental interpretation, or manuscript review.
5. `.agent/AGENTS.md` when using internal research Skills or Router.

Read only the documents relevant to the current task.
Do not treat this list as a mandatory sequence of research stages.

## Scientific Authority

| Concern | Authoritative location |
|---|---|
| Project execution and authorization | `paper/core/01_PROJECT_RULES.md` |
| Research problem, claims and author decisions | `paper/core/02_RESEARCH.md` |
| Method and mathematical definitions | `paper/core/03_METHOD.md` |
| Experimental settings and information permissions | `paper/core/04_EXPERIMENTS.md` |
| Literature review protocol | `paper/core/05_REVIEW.md` |
| Verified literature findings | `paper/core/06_LITERATURE.md` |
| Research progress | `paper/core/07_PROGRESS.md` |
| Actual execution and reproduction | `paper/core/08_EXECUTION.md` |
| Current manuscript and outline | `paper/draft/main.md` |
| Experimental evidence | `paper/experiments/` |
| Figures and tables | `paper/assets/` |

Core scientific definitions and explicitly confirmed author decisions
take precedence over manuscript drafts and historical notes.

Source code, actual configurations, data manifests and native
experimental artifacts establish implementation and execution facts.

Never silently resolve a scientific conflict by choosing the
most favorable interpretation.

## Project Research Constraints

- Preserve source-only training and the authorized target information
  boundary.
- Target labels are reserved for permitted offline evaluation.
- Preserve the predict-before-update online protocol where specified.
- Distinguish physical modalities from model configurations and
  adaptation methods.
- Distinguish training seeds, folds, stream orders and independent
  physical acquisitions.
- Preserve the mixed-class main evaluation scenario and the
  record-wise reference protocol.
- Do not assume candidate methods or unexecuted experiments are
  confirmed scientific contributions.
- Keep HUSTmotor, SCARA and wheel-rail experiments under their
  respective dataset and protocol identities.
- Do not merge different E5 protocols without explicit author approval.

## Agent Responsibilities

Agents are expected to:

1. Understand the scientific question before proposing an algorithm.
2. Verify nearest-neighbor literature and competing explanations.
3. Prefer the minimum necessary scientific mechanism.
4. Preserve negative results, complete denominators and evidence provenance.
5. Distinguish implementation, execution, verification and scientific support.
6. Explain important research decisions so the author can understand them.
7. Keep manuscript claims within the boundaries of actual evidence.

Follow the execution, authorization, Git and validation rules in
`paper/core/01_PROJECT_RULES.md`.

The root `AGENTS.md` is the repository-wide discovery entry.
Detailed internal Agent behavior and Skill routing belong to
`.agent/AGENTS.md`.

Do not create competing instruction files or duplicate scientific
authorities.
