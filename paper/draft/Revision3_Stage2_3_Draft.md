# CPER-TTA Revision 3: Stage 2 & Stage 3 Consolidated Manuscript Modules

> **Revision Basis:** 2026-12-27 group meeting decisions (two-stage decision framework positioning; frozen results closed-loop; explicit scoping note separating Fig. 1(b)–(c) Tent vs. Frozen phenomenon analysis from Section VIII CPER-TTA vs. GPB multi-order evaluation; no internal experimental identifiers).

---

## Stage 2: Abstract, Introduction, Contributions & Unified Notation

### Abstract (EN)
Multimodal industrial fault diagnosis combines complementary sensing modalities, such as vibration, acoustic, and electrical signals, to improve diagnostic performance across complex mechanical systems. However, when deployed under varying operating conditions, models trained on a labeled source condition suffer from distribution shifts during online testing. Existing test-time adaptation (TTA) methods typically optimize a unified objective over the entire model or adjust global modality contributions, overlooking that modality dominance varies across fault classes and shifts with operating conditions. Consequently, overall adaptation gains can mask class-specific performance degradation and inter-fault confusion. To address this challenge, we propose **CPER-TTA**, a multimodal online TTA framework built on a two-stage decision architecture that couples **competition-guided gating** with **selective class-pair evidence review**. During online inference, CPER-TTA adapts only Batch Normalization affine parameters via information maximization while maintaining two sets of frozen auxiliary heads sharing a single encoder forward pass: source-statistics heads for modality competition and gating, and state-matched heads calibrated to online batch statistics for class-pair review. First, an entropy-guided routing and history-guided gating stage handles explicit disagreements between modality proposals and fusion predictions. Second, within the raw agreement region where gating cannot intervene, a class-pair review stage compares the relative state-matched modality evidence against the fusion advantage over the top-two competing classes, weighted by unlabeled historical prediction agreement, to perform selective correction before post-prediction state updates. Extensive evaluations across three multimodal benchmarks and four stream settings demonstrate that CPER-TTA improves average Macro Recall over Tent by **+4.88 pp** (reaching **84.28%**), while the selective class-pair review stage yields an additional **+0.37 pp** gain over the gated baseline and reduces net fault confusion events by **1,923**.

### 摘要（ZH）
多模态工业故障诊断通过融合振动、声学和电气等互补传感信息，能够提升复杂机械系统的识别能力。然而，在源工况上训练的模型部署到变工况环境后，测试阶段面临显著的分布偏移。现有测试时适应（TTA）方法通常对整个模型优化单一适应目标，或仅在全局层面调节模态贡献，忽视了不同故障类别的优势模态存在差异且会随工况发生改变。因此，整体适应收益往往掩盖了特定故障类别的退化及故障间混淆。为此，本文提出一种融合**竞争门控**与**选择性类别对复核**的两阶段多模态在线测试时适应框架 **CPER-TTA**。在在线推理阶段，方法仅通过信息最大化损失更新批归一化（BN）仿射参数，并在单次编码器前向中共享两组冻结的辅助分类头：用于模态竞争与门控的源端统计量分类头，以及与在线批次统计量匹配的状态匹配分类头。第一阶段通过熵引导路由与历史引导门控处理模态提议与融合预测之间的显式分歧；第二阶段仅针对门控无法介入的原始一致区域，利用状态匹配辅助头计算融合前两名竞争类别的相对判别证据，并结合无标签历史预测一致性进行加权复核，在参数与历史状态更新前完成选择性纠错。在三个多模态基准数据集、四种目标流设置上的实验表明，CPER-TTA 相比 Tent 将平均宏召回率（Macro Recall）提升了 **+4.88 pp**（达到 **84.28%**），其中选择性类别对复核在门控基线基础上进一步提升 **+0.37 pp**，并将故障类型混淆（FC）净减少 **1,923** 次。

### Scoping Note for Fig. 1 vs. Section VIII
- **Fig. 1(b)–(c)** presents an empirical phenomenon analysis comparing **Tent vs. Frozen** on the fixed mixed-class SCARA stream (3 kg → 0 kg) to illustrate that overall recall gains can coexist with class-specific degradation and inter-fault confusion.
- **Section VIII** evaluates the finalized **CPER-TTA** two-stage framework against the gated proposal baseline (**GPB**) and reference baselines across the multi-order experimental suite.

### Unified Notation Table

| Symbol | Type | Definition |
| :--- | :--- | :--- |
| $\mathcal{B}_k$ | Set | $k$-th arriving unlabeled mixed-class target batch |
| $N_b$ | Scalar | Number of windows per batch (batch size) |
| $i$ | Index | Sample/window index within a batch, $i \in \{1, \dots, N_b\}$ |
| $M, m$ | Scalar/Index | Number of physical modalities ($M \in \{2,3\}$; triaxial vibration and three-phase current each form one physical modality) |
| $K, c$ | Scalar/Index | Total number of classes (including healthy/normal) and class index |
| $E_m(\cdot)$ | Network | Independent 1D CNN encoder for modality $m$ (convolutions frozen; only BN affine $\gamma, \beta$ adaptable) |
| $\mathbf{h}_i^{(m)}$ | Vector | 512-dimensional modality feature vector, $\mathbf{h}_i^{(m)} \in \mathbb{R}^{512}$ |
| $f_{\text{fus}}, g_m^F, g_m^S$ | Heads | Frozen fusion classifier, source-statistics auxiliary head, and state-matched auxiliary head |
| $\mathbf{p}_i^{\text{fus}}$ | Prob. vector | Fusion prediction probability distribution |
| $\mathbf{p}_i^{(m)}, \mathbf{q}_i^{(m)}$ | Prob. vector | Outputs of source-statistics head $g_m^F$ and state-matched head $g_m^S$ |
| $a_i, t_i$ | Class index | Fusion Top-1 and Top-2 candidate classes |
| $j_i, b_i$ | Class index | Routed non-fusion challenger $j_i$ and raw modality-guided proposal $b_i$ |
| $\mathbf{Q}_i$ | Prob. vector | Routed modality probability distribution |
| $w_{k,m}, g_{k,m}, \rho_{k,m}$ | Weights | Routing weight, historical support weight, and historical agreement weight |
| $s_i, c_i, J_i$ | Scalars | Historical modality support, fusion confidence gap, and gating acceptance score |
| $L_{i,m}, A_i, z_i$ | Scalars | Signed class-pair relative evidence, fusion relative advantage, and final review score |
| $\Omega_0$ | Set | Raw agreement region, $\Omega_0 = \{i \mid b_i = a_i\}$ |
| $\gamma, \beta$ | Parameters | Adaptable BN affine parameters in the encoders |
| $\boldsymbol{\theta}$ | Parameters | Independent routing weight optimization variable (detached, CPU Adam) |
| $\mathcal{L}_{\text{adapt}}, \mathcal{L}_{\text{route}}$ | Loss | Online BN information maximization loss and independent routing optimization loss |
| $\hat{y}_i^{\text{gate}}, \hat{y}_i$ | Label | Stage-1 gated prediction and final CPER-TTA prediction |

---

## Stage 3: Related Work, Problem Formulation, Methodology & Conclusion

### II. Related Work
1. **Test-Time Adaptation Without Target Labels:** Reviews entropy- and reliability-based parameter adaptation (Tent, ETA/EATA, SAR, COME), classifier/prediction adjustment (T3A, LAME), and continual/streaming adaptation (CoTTA, NOTE, RoTTA, EcoTTA). Positions CPER-TTA as strictly separating final decision correction from parameter optimization trajectories.
2. **Multimodal Adaptation Under Operating-Condition Shift:** Reviews READ, TSA, and DASP, clarifying that prior work primarily focuses on global modality reweighting or single-modality corruption. Avoids undefined umbrella terms such as standalone "multimodal reliability" by explicitly specifying *per-modality predictive agreement*, *conditional head accuracy*, and *task-level probability calibration (ECE)*.
3. **Class-Level Adaptation and Candidate Verification:** Reviews AdaPGC, confusing-pair correction, and Test-Time Correction (TTC), distinguishing how CPER-TTA constructs the candidate pair $(a_i, t_i)$ per window exclusively from fusion predictions and evaluates relative state-matched modality evidence within the raw agreement region $\Omega_0$.

### III. Problem Formulation
- **Task & Modality Space:** Source-trained multimodal diagnostic model deployed on an unlabeled target stream under operating-condition shift. Input for window $i$ in batch $\mathcal{B}_k$ consists of $M$ physical modalities $\{\mathbf{x}_i^{(m)}\}_{m=1}^M$, mapped into a shared discrete label space $\{1, \dots, K\}$.
- **Online Causal Protocol:** For each arriving batch $\mathcal{B}_k$, predictions are computed and sealed strictly before updating adaptable parameters or historical state:
  $$\hat{\mathbf{y}}_k = f(\mathcal{B}_k; \Xi_k), \qquad \Xi_{k+1} = U(\mathcal{B}_k, \Xi_k).$$
- **Strict Boundaries:** No access to source training data, no target-domain labels, and no future batches $\mathcal{B}_{k+1}$. Engineering artifacts (e.g., repository state, random seeds) and evaluation metrics (Macro Recall, Macro F1, $H_{\max}$, FN/FC/FA) are strictly placed in the Experimental Setup section rather than Problem Formulation.

### IV. Methodology (CPER-TTA)
1. **Stage 1A — Multimodal Feature Extraction and Online BN Adaptation:** Each physical modality passes through an independent 1D CNN encoder $E_m(\cdot)$ producing $\mathbf{h}_i^{(m)} \in \mathbb{R}^{512}$ in a single forward pass. Convolutions and all classifiers remain frozen. Only BN affine parameters $(\gamma, \beta)$ are updated via $\mathcal{L}_{\text{adapt}}$ (information maximization: $\frac{0.5}{N_b}\sum_i H(\mathbf{p}_i^{\text{fus}}) - H(\frac{1}{N_b}\sum_i \mathbf{p}_i^{\text{fus}})$). Both source-statistics heads $g_m^F$ and state-matched heads $g_m^S$ branch from $\mathbf{h}_i^{(m)}$ prior to concatenation.
2. **Stage 1B — Entropy-Guided Modality Routing and History-Guided Gating (GPB):** Computes normalized entropy gap $\delta_k$ between fusion and vibration to form $\mathbf{Q}_i$ (vibration-only if $\delta_k > 0$, weighted mixture $\sum_m w_{k,m}\mathbf{p}_i^{(m)}$ otherwise). Identifies challenger $j_i = \arg\max_{c \neq a_i} Q_i(c)$ and raw proposal $b_i = j_i$ if $E_i > D_i$ else $a_i$. Disagreements ($b_i \neq a_i$) are adjudicated via $J_i = q_k + (1 - q_k)s_i \ge c_i$ using historical disagreement EMA and support weight $g_{k,m}$. Rejected proposals do not enter Stage 2.
3. **Stage 2 — Selective Class-Pair Evidence Review:** Applied exclusively to the raw agreement region $\Omega_0 = \{i \mid b_i = a_i\}$. Extracts fusion Top-1 ($a_i$) and Top-2 ($t_i$) candidates. Computes signed relative evidence from state-matched heads:
   $$L_{i,m} = \frac{q_i^{(m)}(t_i) - q_i^{(m)}(a_i)}{q_i^{(m)}(t_i) + q_i^{(m)}(a_i) + \varepsilon}, \quad \varepsilon = 10^{-8}.$$
   Aggregates using unlabeled global historical agreement weights $\rho_{k,m}$ from batches $1,\dots,k-1$, minus the fusion relative advantage $A_i$:
   $$z_i = \sum_{m=1}^M \rho_{k,m} L_{i,m} - A_i.$$
   Selects $t_i$ if $i \in \Omega_0$ and $z_i > 0.1$; otherwise retains $\hat{y}_i^{\text{gate}}$.
   - **Equivalence Note:** Neglecting $\varepsilon$, the rule $z_i > 0.1$ is algebraically equivalent to constrained class-pair conditional soft voting: $\frac{1}{2}(u_i^{\text{fus}} + \sum_m \rho_{k,m} u_i^{(m)}) > 0.525$, where $u$ denotes the renormalized Top-2 probability within $\{a_i, t_i\}$. Its practical role is to isolate the competing class pair from irrelevant class probability mass, outperforming generic small-margin selection by **+0.4567 pp** under matched edit budgets.
4. **Post-Prediction Online State Update:** Strictly after sealing $\hat{\mathbf{y}}_k$: (i) Adam (lr = 0.001) updates BN affine $(\gamma,\beta)$ via $\mathcal{L}_{\text{adapt}}$; (ii) independent CPU Adam (lr = 0.05) updates detached routing variable $\boldsymbol{\theta}$ via $\mathcal{L}_{\text{route}}$; (iii) historical support, disagreement EMA, and S-head/fusion agreement counts advance every batch without gradients. Optimizer steps are skipped every fifth batch.

### V. Conclusion & Limitations
- **Summary of Findings:** CPER-TTA unifies competition-guided gating and selective class-pair evidence review under a single-pass, prediction-before-update multimodal online TTA protocol. Across HUSTmotor, SCARA, MCC5-R, and MCC5-A (1,920 tasks), CPER-TTA achieves **84.28%** average Macro Recall (**+4.88 pp** over Tent; **+0.37 pp** over GPB), with the review stage reducing net fault confusion (FC) by **1,923** events.
- **Limitations & Future Work:** (1) Controlled, fair same-protocol comparisons against recent multimodal TTA baselines (**AdaPGC, DASP, READ**) remain to be completed under identical mixed-class stream budgets; (2) while net FC decreases substantially, the net FN reduction (−76 events) has a confidence interval crossing zero and false alarms (FA) increase by 218 events; (3) historical agreement weighting measures consistency with fusion rather than ground-truth accuracy, meaning co-occurring errors between fusion and a modality may still receive high weight; (4) offline oracle diagnostics on MCC5 reveal a gap between actual performance (**84.11%**) and auxiliary-head candidate coverage (**90.64%**), motivating improved unlabeled reliability estimation.
