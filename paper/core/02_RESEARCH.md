# 02｜科学问题、Research Gap 与当前判断

> 作者直接编辑本文件；AI 先展示路径、理由与最小 diff，经本次或既有明确确认后再写入。
> `TODO`/`unknown` 表示尚未确定，不是失败，也不要求先填满全文才能工作。

日常只改 **Value** 或下方科学条目；`Field` 是稳定字段名，`Type=text` 保留自然语言，
`Type=json` 仅用于布尔值、数字、列表和空对象。长说明可在表下补充并从字段引用。
机器校验只核对结构和引用，不认证作者同意、不证明研究结论。

## 基本信息

| Field | Value | Type |
|---|---|---|
| schema_version | 1 | json |
| project_name | Paper2-TTA | text |
| paper_title | TODO | text |
| short_title | TODO | text |
| language | English | text |
| paper_stage | outline | text |
| active_source | markdown | text |
| target_venue | {} | json |
| authors | [] | json |
| compliance | {} | json |

## draft_source · Markdown 正文入口

| Field | Value | Type |
|---|---|---|
| draft_source.path | paper/draft/main.md | text |

## formal_source · TeX 正文入口

| Field | Value | Type |
|---|---|---|
| formal_source.path | paper/tex/main.tex | text |

## freeze · 正式化状态

| Field | Value | Type |
|---|---|---|
| freeze.frozen | false | json |

## idea_selection · 作者方向决定

| Field | Value | Type |
|---|---|---|
| idea_selection.selected_idea_id | TODO | text |
| idea_selection.approved | false | json |
| idea_selection.approved_by | [] | json |
| idea_selection.approved_at | TODO | text |

## problem_definition · 研究对象与问题

| Field | Value | Type |
|---|---|---|
| problem_definition.object | Industrial rotating/robotic machinery fault diagnosis using multimodal sensor observations under operating-condition shifts. | text |
| problem_definition.environment | Cross-condition and online target-stream evaluation on HUSTmotor, SCARA and wheel-rail bearing test-rig datasets; dataset-specific protocols remain separate. | text |
| problem_definition.observation | HUSTmotor: three-axis vibration X/Y/Z combined as VIB and acoustic ACO; SCARA: electrical signals and three-axis vibration; wheel-rail: measured vibration/acoustic and available current/speed-related signals. | text |
| problem_definition.task_or_decision | Closed-set fault diagnosis with source-only training and online test-time adaptation on unlabeled target streams. | text |
| problem_definition.failure_or_contradiction | The current manuscript reports class-wise modality heterogeneity and cases where overall TTA gains coexist with class-wise degradation; reported FN/FC consequences and their native-artifact verification must remain separately tracked. | text |
| problem_definition.desired_understanding | Determine when and how multimodal TTA produces class-wise gains or harms under operating-condition shifts, and whether resulting errors are fault misses or inter-fault confusions. | text |

## research_state · 当前科学判断

| Field | Value | Type |
|---|---|---|
| research_state.central_question | Under operating-condition shifts and mixed-class online target streaming, how do class-wise multimodal diagnostic differences relate to TTA gains, harms and fault-specific error consequences? | text |
| research_state.current_claim_at_risk | No formal main claim has been approved; candidate C1/C2 in the manuscript remain provisional and must not be promoted automatically. | text |
| research_state.strongest_support | The current manuscript reports HUSTmotor and SCARA E1–E4 analyses and wheel-rail variable-speed results. These are manuscript-level evidence summaries; native-artifact availability and independent reproduction must be checked per result before confirmatory status is assigned. | text |
| research_state.favored_explanation | Candidate explanation: modality-relative diagnostic performance and TTA response vary by fault class and operating condition. This remains a hypothesis, not a confirmed causal mechanism. | text |
| research_state.strongest_competing_explanation | Differences may arise from stream composition, ordering, reset boundaries, model configuration, data construction or physical-acquisition dependence rather than class-conditional modality reliability alone. | text |
| research_state.largest_unresolved_uncertainty | Whether a genuinely non-equivalent, label-free class-conditional adaptation mechanism can outperform the strongest nearest-neighbor TTA methods under fair information and resource budgets. | text |
| research_state.current_novelty_risk | AdaPGC and AdaPGC-plus already cover class-conditional statistics and multimodal reliability-related mechanisms; novelty must be established through exact mechanism-level comparison, not terminology or module combination. | text |
| research_state.most_informative_next_action | Reconcile the manuscript, frozen experiment records and native artifacts; then conduct a mechanism-level nearest-neighbor audit before selecting or formalizing a new TTA mechanism. | text |
| research_state.possible_outcomes_and_decisions | If a non-equivalent mechanism and independent evidence are established, propose a formal claim for author approval; if nearest-neighbor overlap remains, narrow or redirect the method claim; if evidence cannot distinguish explanations, retain an inconclusive status. | text |
| research_state.stopping_condition | Do not freeze a method claim until its mathematical mechanism, information permissions, decisive comparison, falsification condition and evidence path are specified and author-approved. | text |

## artifacts · 现有产物位置

| Field | Value | Type |
|---|---|---|
| artifacts.method_spec | paper/core/03_METHOD.md | text |
| artifacts.figures | paper/assets/figures/ | text |
| artifacts.tables | paper/assets/tables/ | text |
| artifacts.bibliography | paper/refs/references.bib | text |
| artifacts.evidence_matrix | paper/experiments/evidence_matrix.md | text |
| artifacts.run_ledger | paper/experiments/run_ledger.md | text |
| artifacts.research_log | paper/logs/research_log.md | text |
| artifacts.paper_log | paper/logs/paper_log.md | text |

## human_gates · 不可代填的作者确认

| Field | Value | Type |
|---|---|---|
| human_gates.markdown_freeze_approved | false | json |
| human_gates.submission_approved_by_all_authors | false | json |

## main_claims · 正式主张

| claim_id | text | status | evidence_state | hypothesis_provenance | boundary |
| --- | --- | --- | --- | --- | --- |

空表表示尚无正式条目。不要为了模板完整创建假 claim、实验或组件。

## main_contributions · 贡献

| contribution_id | text | supporting_claims |
| --- | --- | --- |

空表表示尚无正式条目。不要为了模板完整创建假 claim、实验或组件。

## required_experiments · 必要比较

| experiment_id | supports_claims | description |
| --- | --- | --- |

空表表示尚无正式条目。不要为了模板完整创建假 claim、实验或组件。

## 当前研究问题（工作版本，不等同于正式 Claim）

研究主线围绕变工况下混合类别目标流的多模态在线 TTA。以下 RQ 沿用当前论文大纲中的研究框架；其存在不代表对应科学主张已获正式批准或所有证据已完成独立核验。

| RQ | 工作表述 | 当前职责 |
|---|---|---|
| RQ1 | Class-wise Modality Heterogeneity under Condition Shifts | 分析不同故障类别的相对模态诊断表现是否随工况变化。 |
| RQ2 | Class-wise Adaptation Gains and Harms | 分析在线 TTA 的整体收益与类别级损害是否并存。 |
| RQ3 | Fault-specific Error Consequences (FN vs. FC) | 区分适应引起的故障漏报与故障类型混淆。 |

**研究边界：** 主要评价场景为混合类别在线目标流；记录级单类别流作为参照。研究范式保持 TTA，不将本研究改写为离线 UDA、普通多模态分类或一般 CTTA。目标标签仅用于协议允许的离线评价，不得用于训练、适应、校准、模型选择或超参数选择。

**候选贡献状态：** 当前大纲中的 C1（类别条件多模态适应方法）和 C2（类别级适应评价）均为候选贡献，不在本文件的正式 main_claims 或 main_contributions 表中登记，直至作者完成科学裁决。

## 如何填写 Research Gap（不是流程缺口）

先核验：具体问题与条件、最近邻原作、其已解决范围、仍未解决的边界、能够区分解释的观察。
`current_novelty_risk` 写最近邻可能否定什么贡献；`largest_unresolved_uncertainty` 写当前证据缺口；
`most_informative_next_action` 写一个能改变判断的行动；`possible_outcomes_and_decisions` 写支持、反证或不可判定后怎么做。
缺代码、未下载 PDF、无 GPU 是任务/访问缺口，不自动构成 Research Gap。
不存在实测 failure 时保留 unknown；不能为了启动流程制造失败现象或选定方向。

综述将“竞争解释”用于已有综述或更简单综合框架；创新来自原文支持的新认识，不强套分类实验。
主张、方向批准和正文入口只在此处维护；07 仅是可读摘要。实验条件在 04，综述条件在 05。
这里记录批准不证明批准真实性；AI 只能抄录真实作者决定，不能自行把 false 改成 true。

## 固定字段的可用值

`paper_stage` 保留已有取值：idea、outline、markdown_draft、tex_formalization、submission_ready、submitted、revision、accepted。
这描述当前正文/投稿状态，不强迫依次执行全部流程。`active_source` 为 markdown 或 tex，路径均相对仓库根目录。
只有真实作者确认后的 Markdown → TeX 正式化才能把相应 freeze 与 human_gates 字段写为 true；
拟定投稿包不自动代表所有作者批准。作者名单、venue 和合规信息只在实际需要时填写。
