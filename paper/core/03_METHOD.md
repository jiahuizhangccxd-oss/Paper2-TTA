# 03｜方法机制、数学定义与可证伪预测

> 作者直接编辑本文件；AI 先展示路径、理由与最小 diff，经本次或既有明确确认后再写入。
> `TODO`/`unknown` 表示尚未确定，不是失败，也不要求先填满全文才能工作。

日常只改 **Value** 或下方科学条目；`Field` 是稳定字段名，`Type=text` 保留自然语言，
`Type=json` 仅用于布尔值、数字、列表和空对象。长说明可在表下补充并从字段引用。
机器校验只核对结构和引用，不认证作者同意、不证明研究结论。

## 基本信息

| Field | Value | Type |
|---|---|---|
| schema_version | 1 | json |
| method_id | METH-001 | text |
| status | draft | text |
| supports_claims | [] | json |

## origin · 方法来源

| Field | Value | Type |
|---|---|---|
| origin.type | direct_problem | text |
| origin.source_idea_id | TODO | text |

## failure · 真实问题与竞争解释

| Field | Value | Type |
|---|---|---|
| failure.observed_failure_or_contradiction | The current manuscript reports that overall TTA performance can improve while selected fault classes lose Recall, and that error changes may differ between fault misses (FN) and inter-fault confusions (FC). Treat these as reported observations until each source artifact is verified. | text |
| failure.why_it_matters | Aggregate metrics can conceal class-specific diagnostic harm, and the error type determines whether an adaptation failure corresponds to a missed fault or a wrong fault identity. | text |
| failure.favored_explanation | A candidate explanation is that class-conditional multimodal evidence varies with operating conditions and may require non-uniform adaptation decisions. | text |
| failure.strongest_competing_explanation | Observed differences may instead reflect stream composition/order, state-reset protocol, model/configuration differences, pseudo-class errors, common-mode failure or data/acquisition dependence. | text |

## scientific_job · 科学职责

| Field | Value | Type |
|---|---|---|
| scientific_job.research_question | RQ2, interpreted jointly with RQ1 and RQ3: determine whether label-free class-conditional evidence can guide online multimodal TTA while controlling class-wise gains and harms. | text |
| scientific_job.target_decision | TODO | text |
| scientific_job.unit_of_analysis | TODO | text |
| scientific_job.input_object | TODO | text |
| scientific_job.output_object | TODO | text |
| scientific_job.operating_regime | Source-only trained multimodal fault classifier; unlabeled online target stream; mixed-class stream as the primary scenario and record-wise stream as a reference; predict-before-update where specified by the dataset protocol. | text |

## mechanism · 最小机制与预测

| Field | Value | Type |
|---|---|---|
| mechanism.changed_object | TODO | text |
| mechanism.minimal_intervention | TODO | text |
| mechanism.theory_status | hypothesis | text |
| mechanism.assumptions | [] | json |
| mechanism.testable_implication | TODO | text |
| mechanism.expected_signature | TODO | text |
| mechanism.rejection_signature | TODO | text |
| mechanism.boundary_signature | TODO | text |

## evaluation_contract · 决定性比较

| Field | Value | Type |
|---|---|---|
| evaluation_contract.decisive_comparison | TODO | text |
| evaluation_contract.baseline_fairness | TODO | text |
| evaluation_contract.primary_metric | TODO | text |
| evaluation_contract.property_metric | TODO | text |
| evaluation_contract.boundary_test | TODO | text |

## implementation_notes · 实现位置

| Field | Value | Type |
|---|---|---|
| implementation_notes.source_modules | [] | json |
| implementation_notes.config_paths | [] | json |
| implementation_notes.reproducibility_notes | [] | json |

## components · 实际必要组件

| component_id | scientific_role | strongest_alternative | deletion_test |
| --- | --- | --- | --- |

空表表示尚无正式条目。不要为了模板完整创建假 claim、实验或组件。

## Paper2-TTA 当前方法研究边界（候选方向，未冻结）

### 研究目标

探索是否能够利用**合法的无标签类别条件多模态证据**，将类别级诊断风险映射为受约束的在线 TTA 更新动作。该方向旨在回应统一适应可能产生整体收益与局部类别损害并存的问题；目前仍是方法研究目标，不代表已形成可运行的新算法或已证明其有效性。

### 已知约束

- 训练阶段遵循 source-only 设定。
- 目标端适应不得使用真实类别标签。
- 目标标签只可用于协议允许的离线评价。
- 在线预测与更新顺序、参数更新范围及状态重置边界必须服从相应实验协议。
- 物理模态、模型配置和适应方法必须分开定义。

### 尚未决定的机制

| 设计项 | 当前状态 | 决定前必须回答的问题 |
|---|---|---|
| 类别条件证据估计器 | TODO / Open | 证据如何在无标签条件下获得，伪类别错误如何影响估计？ |
| 跨模态可靠性/冲突建模 | TODO / Open | 模态一致是否被错误地当成模态可靠？如何识别共同失准？ |
| 证据到适应动作的映射 | TODO / Open | 何种证据会触发何种更新，映射是否可解释且可证伪？ |
| 可更新参数集合 | TODO / Open | 哪些参数允许更新，如何与 Frozen/Tent-BN1d 等基线公平比较？ |
| 优化目标与约束 | TODO / Open | 优化目标是否使用合法信息，是否引入额外监督或预算？ |
| 置信/拒更/回退机制 | TODO / Open | 是否确有必要，是否优于更简单的固定策略？ |
| 相对最近邻的机制增量 | TODO / Open | 相对 AdaPGC、AdaPGC-plus 等方法究竟改变了哪个计算关系？ |

Entropy、Margin、Agreement、Disagreement、Prototype、Gaussian、Gate、Dynamic Fusion、Conservative Update 和 Threshold/Fallback 均为待审查候选，不是已选组件。不得仅因它们出现在文献或讨论中就加入正式组件表。

### 最近邻与方法准入

在方法定义前，必须对照 Tent、AdaPGC、AdaPGC-plus 及其他经原文核验的最近邻，逐项比较问题设定、信息权限、统计对象、适应动作、更新参数、资源预算和已验证边界。若无法证明机制非等价或独立增量，应收窄/调整方法主张，而不是增加模块或更换术语。

## 数学定义与设计理由（按实际需要填写）

明确 $x,y,d,u,\theta$ 等符号的对象、shape、单位与可见范围，定义最小改变和为何需要它。
写出实际映射、目标函数或命题；说明假设如何约束推导、何种反例会推翻结论。
复杂推导可以写在此处或引用既有正文，不要求额外建立一个推导框架。
`hypothesis`、`analysis`、`proposition` 分开；实现了计算路径不代表证明了机制。

每个组件说明 scientific_role、strongest_alternative 与 deletion_test；没有必要组件就保留空表。
纯理论用证明与反例承担责任；不适用的实验字段说明理由，不能编造实测结果。
综述一般不需要本页，保持 draft 不应阻止 05/06 与正文推进。

`status` 使用 draft 或 ready；ready 表示方法定义已足够明确供协议核对，不表示假设已被实验支持。
`origin.type` 使用 direct_problem 或 promoted_idea；后者引用真实 IDEA 条目。
未知假设保持未知，不把“非显著”写成等效或不存在效果。
