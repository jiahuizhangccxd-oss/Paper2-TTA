# DSDA-TMech-2026 · Dual-Stage Dynamic Adaptation for Fault Diagnosis With Time-Varying Operating Conditions

确认独立作品计数：作为定向补充阅读单独登记，不回填或改写既有“近期100篇”筛选快照。阅读状态：full_text_checked（基于用户提供的9页 accepted manuscript）。

入选理由：与 Paper2-TTA 的在线故障诊断、工况时序变化和连续动态速度实验设计直接相关；重点辨析论文实际采用的速度变化形式，以及其在线适应机制与本项目 Tent-BN1d 协议的差异。

题录：Han, Pengyu; Liu, Zeyi; Liu, Jiaming; He, Xiao. “Dual-Stage Dynamic Adaptation for Fault Diagnosis With Time-Varying Operating Conditions.” IEEE/ASME Transactions on Mechatronics, 2026. DOI: [10.1109/TMECH.2026.3698965](https://doi.org/10.1109/TMECH.2026.3698965)。官方代码：[THUFDD/DSDA](https://github.com/THUFDD/DSDA)。

版本边界：本轮检查用户提供的 accepted-manuscript PDF，共9页。该版本说明文章已被接收、待刊入未来期次；所见版本未提供最终卷期和页码，不补造。IEEE PDF 不复制到仓库；此处保留题录、DOI、官方代码和阅读笔记。

以下是完整深读笔记、原文证据、方法机制、实验结果、局限，以及对 Paper2-TTA 的启发。所有 Paper2-TTA 实验内容均标为研究方案，不是 DSDA 已执行结果。

---

# DSDA 文献深读：时变工况下的双阶段动态适应

> 文献状态：已阅读用户提供的 IEEE accepted-manuscript PDF（9页）。本笔记区分原文事实、对 Paper2-TTA 的研究启发与尚待验证的实验提案。不要把本文的离散稳定工况切换误写成连续变速实验。

## 1. 书目信息与获取

- **Title:** Dual-Stage Dynamic Adaptation for Fault Diagnosis With Time-Varying Operating Conditions
- **Authors:** Pengyu Han, Zeyi Liu, Jiaming Liu, Xiao He
- **Venue:** IEEE/ASME Transactions on Mechatronics
- **Year:** 2026
- **DOI:** [10.1109/TMECH.2026.3698965](https://doi.org/10.1109/TMECH.2026.3698965)
- **Code:** [THUFDD/DSDA](https://github.com/THUFDD/DSDA)
- **Author affiliation in paper:** Department of Automation, Tsinghua University; Jiaming Liu is affiliated with Beihang University.
- **Source inspected:** User-provided accepted-manuscript PDF, 9 pages. The paper states that it has been accepted for a future issue; volume, issue and final pagination are not supplied in the inspected copy. Do not invent them.

**PDF handling:** IEEE notice on the supplied manuscript permits personal use but requires IEEE permission for republication/redistribution. Therefore this repository records the DOI, code URL and reading notes, but does not commit or redistribute the publisher PDF. Keep the downloaded personal-use copy in the researcher's local literature library and retrieve it through the DOI/authorized IEEE access.

## 2. Research question and motivation (paper-derived)

The paper studies online fault diagnosis under time-varying operating conditions. It argues that offline transfer approaches often rely on relatively complete source/target datasets and do not fully address online adaptation. It further questions online fault-diagnosis protocols that assume healthy and faulty samples alternate in a mixed stream: after a fault occurs, samples may continue to correspond to that fault until repair or shutdown.

The paper's target is a diagnostic model that can adapt to evolving fault distributions from unlabeled online data without additional expert annotations.

### Important scope distinction

The paper's time-varying-speed experiment is **sequential switching among known stable speed conditions**, not a measured continuous acceleration/deceleration trajectory. The paper uses four stable speeds (2000, 1500, 1000 and 500 r/min) at fixed torque (20 Nm), in the order C1→C2→C3→C4. The conclusion explicitly identifies previously unseen and continuously evolving operating conditions as future work.

Do not cite this paper as having experimentally validated linear ramps, sinusoidal speed profiles, triangular profiles, or out-of-range continuous-speed extrapolation.

## 3. Method: Dual-Stage Dynamic Adaptation (DSDA)

The model is decomposed as a feature extractor (FE) and a diagnostic model (DM):

\[
\hat y=G(F(x)).
\]

The design decouples representation refinement from diagnostic-model updates:

1. **Online DM update:** for each incoming unlabeled batch, use the current FE and DM to obtain a pseudo-label and maximum softmax confidence, then incrementally update DM.
2. **Online memory maintenance:** admit a new sample to the online memory bank when its pseudo-label confidence exceeds a threshold; replace a randomly selected existing entry.
3. **Buffered FE update:** accumulate online samples in a buffer. When the buffer is full, update FE through contrastive learning using online-memory anchors and offline-memory references.
4. **DM retraining after FE update:** because FE changes the feature space, re-extract features from the union of offline and online memories and retrain DM in the updated feature space.

### Memory banks

| Component | Source and content | Purpose |
|---|---|---|
| Offline memory bank \(M_{off}\) | Randomly sampled labeled offline examples, sampled per fault class and operating condition | Stable class references; preserve prior knowledge |
| Online memory bank \(M_{on}\) | High-confidence pseudo-labeled online examples, maintained by random replacement | Capture the evolving online distribution |
| Buffer \(B\) | Newly arriving online data accumulated until the FE-update trigger | Decouple frequent DM updates from periodic FE updates |

The online contrastive objective uses an online-memory sample as anchor and offline-memory samples as references. Offline samples with the same class label as the anchor's pseudo-label are positives; the remaining offline samples form the comparison set. The paper uses cosine similarity.

### Dynamic Temperature Adjustment (DTA)

For an online anchor \(i\) and offline reference \(j\), the feature-confidence term is:

\[
\phi_{ij}=\begin{cases}
s_{ij},&\hat y_i=y_j,\\
1-s_{ij},&\hat y_i\ne y_j.
\end{cases}
\]

It is combined with pseudo-label confidence:

\[
w_{ij}=\alpha\phi_{ij}+(1-\alpha)\hat\rho_i,
\qquad
\tilde w_{ij}=\eta+(1-\eta)\sigma(2w_{ij}),
\qquad
\tau_{ij}=\frac{\tau_0}{\tilde w_{ij}}.
\]

Thus pairwise temperature depends on both the online pseudo-label confidence and whether the online/offline feature similarity agrees with their class relationship. This is not simply confidence-threshold filtering.

### Reported implementation settings

| Setting | Paper value |
|---|---:|
| Offline training epochs | 50 |
| Window length / stride | 1024 / 16 |
| Sampling rate | 12.8 kHz |
| Online DM update interval | 128 samples |
| FE buffer size | 1024 samples |
| Offline memory size \(k_{off}\) | 128 |
| Online memory size \(k_{on}\) | 2048 |
| Base contrastive temperature \(\tau_0\) | 0.07 |
| DTA trade-off \(\alpha\) | 0.5 |
| DTA scaling \(\eta\) | 0.3 |
| Pseudo-label threshold \(\epsilon_p\) | 0.7 (varying torque), 0.5 (varying speed) |
| Independent random trials | 10 |
| Optimizer | Adam, learning rate \(10^{-4}\) |

These are the paper's settings, not defaults for HUSTmotor. Do not transplant them without a separate design and budget justification.

## 4. Experimental design and results (paper-derived)

### Platform and stream

- Self-collected gearbox rig: 2.2-kW three-phase induction motor, torque sensor, two-stage parallel gearbox, magnetic powder brake and control system.
- Two tri-axial accelerometers capture six vibration channels at 12.8 kHz.
- The paper describes a healthy initial state and fault introduction at sample 20,776.
- Offline data include healthy data and three fault types across four stable conditions; 397 samples are selected for each fault type under each condition.
- Time-varying torque: speed fixed at 1000 r/min; torque conditions 20, 15, 10 and 5 Nm.
- Time-varying speed: torque fixed at 20 Nm; speed conditions 2000, 1500, 1000 and 500 r/min.
- Condition order: C1→C2→C3→C4.

### Comparisons and reported results

The comparison covers Tri-training, VREx, MLDG, CoTTA, DPLOT, SURGEON and DSDA. The paper reports average accuracy of 0.879 for DSDA in the time-varying-speed scenario, a 24.6 percentage-point lead over DPLOT (0.633). This is the paper's stable-condition sequential-switching experiment; it is not evidence for continuous ramp adaptation.

### Ablation

The paper compares Baseline, DM-only, FE-only, FE+DM, and FE+DM+DTA. It reports that updating either FE or DM alone is insufficient; FE+DM reaches final accuracy 0.834, reported as a 9.9% improvement over baseline; adding DTA yields a further reported 5.9% overall-accuracy improvement. The ablation is conducted on teeth-crack faults under time-varying speed, so it does not establish that the same component effects hold for every fault class or every dynamic profile.

### Hyperparameter analysis

The paper studies pseudo-label threshold, DTA parameters \(\alpha,\eta\), and memory-bank sizes. It reports less than 1% fluctuation over the tested DTA coefficient ranges. The authors note that too small an offline memory lacks references, while too large a memory can make updates overly conservative.

## 5. Limitations and careful interpretation

### Explicit author-stated limitation

The conclusion states that the current study handles switching among known stable operating conditions and does not consider previously unseen conditions. Unknown or continuously evolving operating conditions are identified as future work.

### Additional scope observations from the inspected experiments

1. The speed profile is discrete stable-condition switching; no continuous acceleration/deceleration trajectory is tested.
2. The study uses vibration measurements; it does not examine vibration-versus-acoustic class-wise modality heterogeneity.
3. Although accuracy is reported for individual fault types, the paper does not provide the class-wise recall, fault-miss versus inter-fault-confusion decomposition required by Paper2-TTA RQ1–RQ3.
4. The paper's online stream assumptions and fault persistence scenario differ from Paper2-TTA's controlled mixed-class stream. These are complementary protocols, not interchangeable ones.
5. Results are from one self-collected gearbox platform. They do not establish cross-device generality.

## 6. Relevance to Paper2-TTA

### What is directly reusable

| DSDA element | Relevance | Use in Paper2-TTA |
|---|---|---|
| Time-ordered online stream | High | Preserve temporal order in dynamic-speed target streams |
| Fault event and condition timeline | High | Record actual speed, speed direction/rate, profile phase and fault label for offline evaluation |
| Separate overall and fault-type results | High | Extend to per-class Recall and error consequences |
| Cumulative and real-time performance curves | High | Plot speed trajectory alongside local/window-level and cumulative performance |
| Independent repeated trials | High | Distinguish training Seeds from independent physical acquisitions |
| Offline/online memory and DTA | Conceptual reference only | Do not add to current Tent-BN1d protocol without a separately justified method study |

### What should not be transplanted now

- Do not replace Tent-BN1d with DSDA.
- Do not add memory banks, pseudo-label filtering, DTA or FE periodic updates to the current core experiment.
- Do not change the current predict-before-update protocol.
- Do not promote BN-stat-only to a core method; it remains an auxiliary mechanism control.
- Do not redefine the main scientific line as generic dynamic domain adaptation.

## 7. Agreed dynamic-speed extension E5 (Paper2-TTA proposal, not DSDA result)

The user has selected the following design. Keep the two protocols separate in training, evaluation and reporting.

### E5-A — In-range continuous dynamics (main experiment)

Retain the existing HUSTmotor 3S/1T four-fold protocol. For each fold, construct continuous acceleration and deceleration trajectories within that fold's source-speed minimum and maximum:

| Fold | Source speeds | Acceleration | Deceleration |
|---|---|---|---|
| F1 | 5, 10, 15 Hz | 5→15 Hz | 15→5 Hz |
| F2 | 5, 10, 20 Hz | 5→20 Hz | 20→5 Hz |
| F3 | 5, 15, 20 Hz | 5→20 Hz | 20→5 Hz |
| F4 | 10, 15, 20 Hz | 10→20 Hz | 20→10 Hz |

This is in-range continuous dynamic interpolation relative to the fold's source-speed coverage. Intermediate speeds are not directly present as fixed-speed source records. The target trajectories must be newly and physically acquired; do not synthesize them by concatenating fixed-speed windows.

### E5-B — Out-of-range continuous dynamics (independent supplementary experiment)

- Source: fixed 5, 10 and 15 Hz records.
- Target trajectories: 15→20 Hz and 20→15 Hz.
- 15 Hz is the known boundary; 15–20 Hz is the unseen speed interval.
- Train/select only with source-domain data; target labels are reserved for offline evaluation.
- Report independently; never merge its results into E5-A four-fold averages.

### E5-C/E5-D — Later extensions only

Periodic profiles (sinusoidal/triangular) and complex piecewise or irregular smooth profiles are future extensions. Do not treat them as approved core experiments or create an immediate run obligation.

### Shared E5 protocol constraints

- Two modalities: VIB = three-axis X/Y/Z combined; ACO = acoustic. VA fusion can be retained as a separate comparison if specified by the existing protocol.
- Core methods: Frozen and Tent-BN1d. BN-stat-only remains auxiliary.
- Mixed-class stream remains the main Paper2-TTA evaluation setting; a persistent single-fault stream may be an auxiliary robustness comparison, not a replacement.
- Preserve causal order and the existing predict-before-update rule.
- No target labels for training, adaptation, checkpoint selection, hyperparameter tuning or stopping.
- Record commanded frequency and measured actual speed separately; actual mechanical speed is not interchangeable with inverter command frequency.
- Synchronize timestamps across actual speed, VIB and ACO.
- Existing 2048-sample windows at 25.6 kHz span 0.08 s. Record window start/end/mean actual speed and estimated speed rate; inspect within-window speed variation before assigning a single speed-bin label.
- Determine feasible ramp rates, durations, independent acquisition repeats and batch schedule only after equipment-capability checks and a normal-state pilot. Do not treat illustrative 5/15/30 s values as approved settings.
- Training Seeds 0–4 are not substitutes for independent physical acquisitions.
- Mixed-class streams assembled from separate fault-condition recordings must be described as controlled constructed streams, not natural continuous fault evolution on one machine.

## 8. Proposed result presentation for E5

These are planned table/figure designs, not results.

1. **E5-A main table:** Fold × direction × modality/configuration × Frozen/Tent-BN1d, with paired differences and uncertainty at the appropriate independent unit.
2. **E5-B separate table:** acceleration/deceleration × modality/configuration × method; no pooled mean with E5-A.
3. **Speed-performance figure:** measured speed trajectory aligned with local/window-level performance and cumulative accuracy.
4. **Class-wise modality figure:** class × speed bin × direction, showing VIB and ACO Recall and their relative difference.
5. **Error-consequence figure/table:** class-wise fault misses and inter-fault confusions before/after adaptation.
6. **Adaptation-lag analysis:** predefine a recovery criterion; report time/batches to recovery or mark not recovered. Do not infer recovery from cumulative accuracy alone.

## 9. Reading conclusions

The most useful lesson from DSDA for Paper2-TTA is its disciplined organization of condition changes, fault events, causal online updates and time-resolved evaluation. Its memory bank and DTA are method-specific mechanisms, not automatically suitable additions to the current study.

The key research opportunity for Paper2-TTA is to test whether class-wise modality heterogeneity and adaptation harms change during physically acquired continuous speed trajectories, including the transition from known speed boundaries into an unseen speed interval.

## 10. Source map within the paper

| Topic | Location in DSDA |
|---|---|
| Motivation and online-stream critique | pp. 1–2 |
| Problem formulation and offline stage | p. 3 |
| Online pseudo-labeling and memory banks | pp. 3–4 |
| DTA and complete algorithm | p. 4 |
| Rig, data, speed/torque profiles, baselines and implementation settings | p. 5 |
| Comparison and ablation discussion | pp. 5–6 |
| Main result table and result figures | pp. 6–7 |
| Hyperparameter analysis and limitations | pp. 7–8 |

