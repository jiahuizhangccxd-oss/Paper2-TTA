# Paper2-TTA：二级大纲与段落意群蓝图（V1.3.8）

* **Candidate Title:** Fault-Type-Specific Modality Heterogeneity and Adaptation Harm in Multimodal Test-Time Adaptation for Industrial Fault Diagnosis
* **中文对应题目：** 面向工业故障诊断的多模态测试时适应：故障类型相关的模态异质性与适应损害分析及应对
* **研究定位：** 工业故障诊断中的通用多模态测试时适应（TTA）。HUSTmotor 与 SCARA 分别提供固定目标工况下的跨转速与跨负载证据；轮轨轴承 E5 补充基于实测变速记录的混合类别流验证。
* **阅读方式：** 主体按Topic Sentence与意群推演组织科学论证；精确数值合同、图表登记、本地证据入口、写作引用规范和内部核验材料统一置于文末附录。

---

## 0. Scientific Mainline, Abstract Blueprint & Contributions

### 0.1 Single Scientific Mainline

$$
\boxed{\text{Modality Heterogeneity}\rightarrow\text{Adaptation Gains and Harms}\rightarrow\text{Error Consequences}}
$$

论文首先研究不同故障类别的相对模态诊断表现如何随工况变化，再比较多模态诊断器适应前后的整体与类别收益，最后分解故障损害的漏报和类型混淆后果。模态间表现差异提供适应问题的背景，类别级错误后果提供评价适应决策的依据。

HUSTmotor 与 SCARA 的现有证据均呈现协议相关的适应响应：记录级单类别协议下，已测 Tent-BN1d 整体 Recall 下降；固定工况随机混合流下，整体 Recall 提高，但仍存在方向或任务内部的类别损害。HUST E4 的全局漏报增加与 SCARA E2 的漏报减少、类型混淆及误报增加属于不同数据集与协议的结果，分别解释。后续候选方法以 **E4 混合类别目标流为主要评价场景，E2 为单记录对照**，研究如何将无标签类别条件多模态证据转化为适应动作。

### 0.2 Abstract Blueprint（四句式）

1. **背景：** 工况迁移可能改变工业多模态观测的类别条件诊断表现，使统一的无标签适应面临模态间表现分化与类别风险不一致的问题。
2. **问题与思路：** 本文以模态异质性、适应收益与损害、故障错误后果三个RQ组织分析，并研究类别条件多模态判别证据到适应决策的候选框架。
3. **实证发现：** HUSTmotor 中，记录级 Tent-BN1d 故障 Macro Recall 下降，E4 随机混合流则提高 34.4900 pp，同时伴随条件性类别损害和全局漏报增加；SCARA 融合四类 Macro Recall 在 Frozen、E2、E4 下分别为 52.77%、24.12%、84.61%。E1 支持 RQ1，E2/E4 支持 RQ2，逐窗配对错误后果支持 RQ3。轮轨轴承 E5 中，三个单源设置各 5/5 个训练 Seed 同时出现故障 Macro Recall 提升及至少一类 Recall 下降，补充 RQ2/RQ3 的变速证据；分支及融合 BN 诊断仍为辅助证据。
4. **价值与验证：** 后续通过最近邻公平比较、机制消融及独立采集验证，检验类别条件适应决策能否兼顾多模态诊断收益与故障类别风险。

### 0.3 Two Candidate Contributions

1. **C1 — Condition-Aware Class-Wise Modality Adaptation：** 方法候选。研究“无标签类别条件多模态判别证据→适应决策→受控更新”，须相对最近邻证明非等价机制与独立增量。
2. **C2 — Class-wise Adaptation Evaluation under Natural Operating-condition Changes：** 评价与有效性边界候选。研究类别收益、损害与故障错误后果的评价目标、决策价值和独立有效性。

**C1/C2均待验证。** 三个RQ组织科学论证，现有证据支持问题分析；新增逐类指标、标准条件概率分解或基线收益本身不确立创新贡献。

---

## 1. Introduction（引言）

### 1.1 Operating-Condition Shifts and Multimodal Diagnostic Heterogeneity

**[P1] 工况迁移下的多模态观测变化**

- **Topic Sentence：** 不同物理模态对设备状态的观测随运行工况变化，使源工况训练的融合诊断器面临跨工况部署风险。
- **意群推演：** 多模态观测可提供互补信息，但各模态的分布偏移和诊断表现未必同步。部署问题因此既涉及源目标差异，也涉及模态之间的相对表现变化。HUSTmotor的振动与声学是这一通用问题的当前实例。

**[P2] 类别条件的相对模态表现**

- **Topic Sentence：** 某一模态的总体优势不能代表其在所有故障类别上的相对诊断表现。
- **意群推演：** 不同故障类别可能呈现不同的模态排序，工况迁移还可能改变这一排序。独立单模态诊断器与融合模型的类别Recall应分别观察，以区分模态间表现分化与融合后的识别结果。E1提供当前记录范围内的描述性证据（Fig. 3、Table 3）。

**[P3] 整体适应收益与类别风险**

- **Topic Sentence：** 多模态TTA的整体诊断收益可以与特定故障类别损害并存。
- **意群推演：** 统一更新同时影响多个模态分支及融合判别，不同故障类别可能产生异向响应。整体指标因此需要与类别Recall及故障错误后果联合解释。当前记录级与混合流结果呈现不同整体效果，进一步引出目标流协议下的类别风险问题（Fig. 5、Fig. 9）。

### 1.2 Existing Mechanisms and Remaining Gap

**[P4] 已有多模态适应机制的覆盖**

- **Topic Sentence：** 可靠性感知、类别条件建模和模态选择性更新已经是多模态TTA的重要研究基础。
- **意群推演：** AdaPGC系列已有类别条件统计与非对称纠偏，DASP、TTSA和SuMi已有适配器、路由或样本选择机制。本文以这些机制为比较起点，研究新的证据到动作映射及其实际增量。

**[P5] 面向类别风险的多模态适应决策**

- **Topic Sentence：** 剩余问题在于无标签类别条件证据能否支持兼顾整体诊断收益与故障风险的多模态适应动作。
- **意群推演：** 源端或冻结状态下的相对模态优势，与适应后的分支、融合响应属于不同评价对象。需要检验合法无标签证据对类别风险的判别作用，以及据此选择更新对象或更新强度的价值。当前证据构成问题动机，方法差异仍需最近邻公平比较（Table 10）。

### 1.3 Three Research Questions

**[P6] 三层科学问题与两项候选贡献的关系**

- **Topic Sentence：** 三个RQ分别刻画多模态诊断的相对表现、适应收益及具体故障错误后果。
- **意群推演：**
  1. **RQ1 — Class-wise Modality Heterogeneity：** 不同故障类别的不同模态相对诊断表现，是否随运行工况变化？ *How does the relative diagnostic performance across modalities vary among fault classes under different operating conditions?*
  2. **RQ2 — Class-wise Adaptation Gains and Harms：** TTA能否改善整体诊断性能？是否存在整体改善但部分故障类别受到损害的情况？ *Can test-time adaptation improve overall diagnostic performance, and can such overall improvement coexist with adaptation-induced harms to particular fault classes?*
  3. **RQ3 — Fault-specific Error Consequences：** 适应造成的类别级损害究竟表现为故障漏报，还是故障类型混淆？ *Are class-wise adaptation harms manifested as fault misses or inter-fault confusions?*

三个问题为C1/C2的后续检验提供论证结构，方法设计不另立为第四个RQ。

---

## 2. Related Work（相关工作）

### 2.1 Entropy-Minimization Test-Time Adaptation

**[P7] 熵更新与真实风险之间的差异**

- **Topic Sentence：** Tent以目标预测熵驱动归一化参数更新，预测尖锐化与真实类别风险之间仍需经验评价。
- **意群推演：** 目标域初始预测可能有偏，熵更新可能强化已有判别，也可能强化错误预测。多模态网络中，分支与融合层共同参与这一过程，须观察不同故障类别的适应响应。当前Tent-BN1d的统计路径与更新对象在实验设置中实例化。[Cite: Tent/熵最小化与BN affine更新]。

### 2.2 Reliability-Aware and Asymmetric Multimodal TTA

**[P8] AdaPGC与AdaPGC-plus的类别条件机制**

- **Topic Sentence：** AdaPGC系列已将类别条件统计与跨模态可靠性比较用于适应纠偏。
- **意群推演：** AdaPGC维护单模态和融合表示的类别条件Gaussian软充分统计及软责任度，以单模态—融合预测的对称KL散度比较可靠性，并利用可靠侧stop-gradient作非对称纠偏。AdaPGC-plus扩展为单模态—融合类条件联合Gaussian，使用完整模态目标实例的在线配对统计，在模态缺失时条件推断融合表示。plus保留为扩展版/仓库区分名；本文的新增动作须与这些已有机制比较。[Cite: AdaPGC §4.2–4.3；AdaPGC-plus v1 §IV-B Eq.17、§IV-C]。

**[P9] DASP、TTSA与SuMi的选择性适应**

- **Topic Sentence：** 模态级选择性适应已有多种实现，新增价值应体现在类别条件证据与实际动作的联系。
- **意群推演：** DASP采用特征相关性冗余诊断及稳定/可塑性适配器；TTSA针对单模态分布偏移配置模态适配器与路由，不自动覆盖两模态同时退化；SuMi结合IQR smoothing、单模态辅助低熵样本选择及互信息共享。DASP论文公式与固定代码实现的差异须分别引用；已有保护、路由或筛选机制构成公平比较的基础。[Cite: DASP；TTSA；SuMi]。

### 2.3 Information Access in Missing-Modality and Continual Adaptation

**[P10] 缺失模态与连续多域适应的权限差异**

- **Topic Sentence：** 模态完整性、目标访问方式及状态边界决定多模态TTA比较的可比性。
- **意群推演：** MiDl（末字母为小写l，Mutual information with self-Distillation）结合互信息与自蒸馏，论文以完整模态实例提供更新机会。DiagConTA采用伪标签筛选、随机恢复和原型引导对齐，其域级访问及多epoch适应与逐批在线协议不同。PHMT固定代码涉及训练、目标标签模型选择和离线评分的不同权限，其与论文全部结果的对应关系尚未完全核实；这些差异应分别登记，再开展性能比较（Table 10A）。[Cite: MiDl；DiagConTA及对应固定代码]。

---

## 3. Problem Formulation（通用问题定义）

### 3.1 Multimodal Observations, Closed-Set Diagnosis and Condition Shifts

**[P11] 通用多模态工况迁移任务**

- **Topic Sentence：** 多模态TTA将单一源工况训练的诊断配置适应到一个固定目标工况，模态类型、输入维度及工况描述由任务确定。
- **意群推演：** 设物理模态集合$\mathcal M=\{m_1,\ldots,m_M\},M\ge2$，样本$X_i=\{X_i^{(m)}\}_{m\in\mathcal M}$，$X_i^{(m)}\in\mathcal X_m$。时间序列模态可有单样本维度$C_m\times L_m$与批输入维度$B\times C_m\times L_m$；其他模态保留通用输入空间。跨模态样本关联需要合法数据依据，通道数、长度和采样配置可不同。

工况$\mathbf d\in\mathcal D$可为标量、向量或预定义类别，$D_i$表示取值为$\mathbf d$的样本工况变量。源目标满足

$$
(X_i,Y_i)\sim P_{\mathbf d},\qquad
\mathbf d_s\ne\mathbf d_t,\qquad
P_{\mathbf d_s}\text{与}P_{\mathbf d_t}\text{允许不同}.
$$

源目标共享闭集$\mathcal C=\mathcal C_F\cup\mathcal C_N$，$\mathcal C_F\cap\mathcal C_N=\varnothing$，$K_F=|\mathcal C_F|$、$K_N=|\mathcal C_N|$、$K=K_F+K_N$。模型配置$q\in\mathcal Q$包括独立单模态诊断器和多模态融合诊断器；融合配置可写为

$$
h_m=F_m(X^{(m)})\in\mathbb R^{B\times D_m},\quad
h_F=\operatorname{Fuse}(\{h_m\}_{m\in\mathcal M})\in\mathbb R^{B\times D_F},\quad
Z\in\mathbb R^{B\times K}.
$$

独立单模态分类器与融合网络内部编码分支是不同模型对象。当前研究每个任务使用一个源工况和一个固定目标工况，任务间分别初始化；固定工况内的类别变化不构成连续工况切换。

### 3.2 Admissible Information and Online Prediction

**[P12] 无标签适应的信息边界**

- **Topic Sentence：** 在线适应只能使用获准的源模型、源参考及截至当前Batch的无标签多模态信息。
- **意群推演：** 以$\pi$表示预先声明的目标流与状态管理协议，$\mathcal U_t^\pi=(\mathcal B_1,\ldots,\mathcal B_T)$。模型状态包含参数、方法辅助状态及所需优化状态；$\hat P_k=\operatorname{Predict}(\mathcal B_k;S_{k-1})$在该批允许的持久更新$S_k=\operatorname{Adapt}(S_{k-1},\mathcal B_k)$之前形成。状态延续或重置由$\pi$规定，已发布的当前批预测不以更新后的预测替换。

目标真实标签、编码真实类别的身份线索、未来Batch和离线评分反馈不进入适应决策、参数选择或停止规则。目标标签仅用于与适应隔离的离线评价。公开工况元数据及源统计的使用权限须预先声明。

### 3.3 RQ1: Class-wise Modality Heterogeneity

**[P13] 固定诊断器下的相对模态表现变化**

- **Topic Sentence：** 类别条件Recall差值及其源目标变化刻画指定诊断器下的相对模态诊断表现。
- **意群推演：** 固定源训练身份，定义独立单模态诊断器$g_m:\mathcal X_m\rightarrow\mathcal C$及

$$
r_m(c,\mathbf d)=P(g_m(X_i^{(m)})=c\mid Y_i=c,D_i=\mathbf d),
$$
$$
\delta_{c,m,n}(\mathbf d)=r_m(c,\mathbf d)-r_n(c,\mathbf d),\qquad m\ne n,
$$
$$
\Gamma_{c,m,n}(\mathbf d_s,\mathbf d_t)
=\delta_{c,m,n}(\mathbf d_t)-\delta_{c,m,n}(\mathbf d_s).
$$

任意$m,n\in\mathcal M$均可比较。严格排序反转对应$\delta_{c,m,n}(\mathbf d_s)\delta_{c,m,n}(\mathbf d_t)<0$，零差不计反转。这些是模型与评价协议条件下的操作性表现；其解释边界与物理模态信息量、融合内部边际贡献分开。

### 3.4 RQ2: Class-wise Adaptation Gains and Harms

**[P14] 多模态适应的整体与类别效果**

- **Topic Sentence：** RQ2比较融合诊断器与独立单模态诊断器的适应响应，检验各配置的整体变化如何分布为故障类别的配对收益与损害。
- **意群推演：** 模态间相对表现随工况的变化，为考察多模态联合预测的适应响应提供比较背景。融合配置与独立单模态配置均以自身Frozen为参照，分别评价类别预测分布；融合内部编码分支的响应与独立诊断器表现分开解释。以$\Pi_{q,a}(c,j\mid\mathbf d_s,\mathbf d_t,\pi,f,s)$描述配置$q$与方法$a$在协议产生的在线状态轨迹下，真实类$c$被预测为$j$的行条件概率；$f,s$仅索引源划分与模型训练Seed，数量不预定。固定源身份、窗口及协议后省略条件索引，定义

$$
r_{q,a,c}=\Pi_{q,a}(c,c),\quad e_{q,a,c}=1-r_{q,a,c},
$$
$$
G_{q,a,c}=r_{q,a,c}-r_{q,\mathrm{Frozen},c},\qquad
\Delta e_{q,a,c}=e_{q,a,c}-e_{q,\mathrm{Frozen},c}=-G_{q,a,c}.
$$

$G_c>0$为Recall收益，$\Delta e_c>0$为损害。整体诊断量为

$$
MR_F=\frac1{K_F}\sum_{c\in\mathcal C_F}r_c,\qquad
MR_{\mathrm{All}}=\frac1K\sum_{c\in\mathcal C}r_c,\qquad
\Delta MR=MR^{\mathrm{TTA}}-MR^{\mathrm{Frozen}}.
$$

同一任务的整体增益与类别异向变化、方向内的类均值及全局类均值分别构成评价层次。在线状态依赖前序Batch，条件混淆量不要求各窗口由同一固定参数预测或独立同分布。

### 3.5 RQ3: Fault-specific Error Consequences

**[P15] 故障漏报与故障类型混淆**

- **Topic Sentence：** 融合与独立单模态配置的类别适应响应，还需按故障漏报与类型混淆区分其诊断后果。
- **意群推演：** 沿用各配置与自身Frozen的配对关系，进一步考察类别识别损失流向正常类别还是其他故障类别。这样可将多模态联合预测及独立模态预测中的类别收益与损害，进一步落实为故障检出与故障类型识别两个层面的变化。对$c\in\mathcal C_F$，定义

$$
FN_{q,a,c}=\sum_{j\in\mathcal C_N}\Pi_{q,a}(c,j),\qquad
FC_{q,a,c}=\sum_{j\in\mathcal C_F\setminus\{c\}}\Pi_{q,a}(c,j).
$$

二者以同一真实故障类为分母，因此

$$
1-r_{q,a,c}=FN_{q,a,c}+FC_{q,a,c},
$$
$$
\Delta FN_{q,a,c}=FN_{q,a,c}-FN_{q,\mathrm{Frozen},c},\qquad
\Delta FC_{q,a,c}=FC_{q,a,c}-FC_{q,\mathrm{Frozen},c},
$$
$$
\Delta e_{q,a,c}=\Delta FN_{q,a,c}+\Delta FC_{q,a,c}.
$$

CW/WC记录两方法间的正确性转移，与上述类条件率不同。两次均预测错误的WW还可能发生漏报与类型混淆之间、或同种错误内部的预测类别转换。

### 3.6 Offline Evaluation Criteria

**[P16] 整体收益、类别损害与错误后果的联合评价**

- **Topic Sentence：** 离线评价联合考察多模态配置的平均故障增益、最大类别损害及错误后果。
- **意群推演：** 定义$G_{\mathrm{macro}}=K_F^{-1}\sum_{c\in\mathcal C_F}G_{q,a,c}$、$H_{\max}=\max_{c\in\mathcal C_F}[\Delta e_{q,a,c}]_+$。令$N_c$为既定评价单元的真实类计数，漏报率和误报率为

$$
FMR=\frac{\sum_{c\in\mathcal C_F}N_cFN_c}{\sum_{c\in\mathcal C_F}N_c},\qquad
FAR=\frac{\sum_{c\in\mathcal C_N}N_c\sum_{j\in\mathcal C_F}\Pi(c,j)}{\sum_{c\in\mathcal C_N}N_c}.
$$

指标在对应集合和分母非空时定义；缺失类别结果保留未定义状态。多正常类别之间的错分不计为故障误报。$1-MR_F=K_F^{-1}\sum_c(FN_c+FC_c)$，故障漏报率只对应其中的FN部分。上述真实标签评价量仅供独立离线评价，不用于在线优化或目标域选参；具体分层和统计单位由评价合同确定。

---

## 4. Methodology（候选多模态方法框架）

后续方法的主要评价场景为 E4 混合类别目标流，E2 保留为单记录适应对照。E1 的冻结模态比较提供 RQ1 的动机，E2/E4 的适应响应及逐窗错误分解分别衔接 RQ2、RQ3；这一评价安排不预先确认 C1/C2 的有效性或独立创新性。

### 4.1 Class-Conditional Evidence for Multimodal Adaptation

**[P17] 类别条件证据到多模态适应动作**

- **Topic Sentence：** C1研究将无标签类别条件多模态证据转化为分支与融合层面的适应决策。
- **意群推演：** 不同类别的相对模态表现可能不同，证据应在候选类别假设下比较各模态及融合表示的判别状态。研究链条为“类别条件证据→适应动作→受控更新”；动作价值由类别收益和具体错误后果检验（Fig. 10）。

### 4.2 Label-Free Evidence and Condition Context

**[P18] 跨模态判别证据及工况辅助信息**

- **Topic Sentence：** 候选证据需同时反映各模态的判别状态及模态间的一致、冲突或互补关系。
- **意群推演：** Entropy、Margin、Stability、跨模态Agreement/Disagreement及Prototype相似度是候选来源。研究$\{E_m(c,X_i,\mathbf d)\}_{m\in\mathcal M}$对错误伪类别、多模态共同失准和不同目标流组成的判别作用；公开工况元数据可作为辅助信息，其条件化增量须独立评价。证据估计器、源参考权限和具体编码由后续方法定义确定。

### 4.3 Evidence-to-Action Mapping and Controlled Updates

**[P19] 分支、融合与状态控制的动作映射**

- **Topic Sentence：** 有效机制需要证明类别条件证据确实改变了多模态更新动作，并带来可测量的增量。
- **意群推演：** 以$u_k=\mathscr U_\psi(\{E_m\}_{m\in\mathcal M},\mathbf d_t,S_{k-1})$表示候选映射，$\pi$专指流与状态协议。动作可涉及编码分支、$\operatorname{Fuse}(\{h_m\})$、更新强度、跳过或回退。当前保留通用接口，不锁定Gaussian、Gate、特定融合结构或参数集合；最近邻比较及必要性消融据最终机制确定（Table 10–11）。

---

## 5. Experimental Setup（实验设置）

### 5.1 HUSTmotor and SCARA Data and Source Models

**[P20] 双模态数据与目标记录**

- **Topic Sentence：** HUSTmotor以XYZ振动和Sound声学实例化通用多模态诊断问题。
- **意群推演：** 输入通道为3和1，窗口长度2048；设定频率为5、10、20、30 Hz，对应12个有向迁移方向。六类为BF、BOW、BROKEN、H、MISAL、UNBAL，其中H为正常状态。24条类别×频率Recording各有80窗，共1920个唯一窗口；设定频率不等同于实测轴转速（Fig. 2、Table 1）。

**[P21] 源训练划分、配置与归一化**

- **Topic Sentence：** 独立单模态与融合配置各有固定源训练身份，为配对适应比较提供初始化。
- **意群推演：** HUST 的五 Fold 轮换训练 288 窗、开发 96 窗、留出 96 窗，每类 48/16/16 窗。VIB、ACOUSTIC、VA 三配置×四源×五 Fold×五 Seed 形成 300 个源模型，每配置 100 个，训练 Seed 为 0–4。源训练子集拟合逐通道均值与总体标准差（ddof=0），目标不重新拟合；源开发集用于模型选择。HUST 独立单模态隐藏宽 128、VA 隐藏宽 89，各编码输出 512 维；VA 拼接为 1024 维并输出六类。SCARA 三配置均沿用 hidden128，Fusion 拼接后输出四类，不能视为与 HUST VA 同容量配平（Fig. 2）。

**SCARA 跨负载设置。** 固定第 1 批、4000r，在 0、3、6、9 kg 间建立 12 个有向迁移任务。四类分别为花键螺母卡滞、螺旋螺母卡滞、正常丝杠和缺滚珠。每条记录 50 窗，每窗 1,024 点。比较六路电信号、三轴振动及双路融合。每类划为五个连续块，每折 30 窗训练、10 窗选模、10 窗留出。标准化仅拟合当折训练窗。四源×三模型×五折×五个训练 Seed（0～4）共 300 个源模型。每个 Seed 内先汇总五折，再等权平均方向，最后报告五个 Seed 的均值与样本标准差。Seed 42 仅用于回归核对。

HUST 与 SCARA 的源训练均使用 SGD（lr=0.001、momentum=0.9、weight_decay=0.0001）、Cross Entropy、batch size=16；按源域开发集 Macro Recall 严格改善选模，同分保留最早轮，max/min epochs=100/20、patience=20。SCARA 每折四类合计 120/40/40 窗，编号互斥；这不消除历史振动循环补齐导致的采样值复用，也不确认电振采样点的物理同步。

**Table 1A　数据与源模型划分。** 每行的训练、开发和留出窗数对应一个源工况、一个 Fold。开发集用于选模，标准化仅拟合当折训练集。

| 数据集 | 工况与迁移方向 | 输入与每窗长度 | 类别 × 工况 × 每记录窗数 | 每折训练 / 开发 / 留出 |
|---|---|---|---|---|
| HUSTmotor | 设定频率 5、10、20、30 Hz，12 方向 | XYZ 振动 + 声学，2048 点 | 6 × 4 × 80 | 288 / 96 / 96 |
| SCARA | B1、4000r，0、3、6、9 kg，12 方向 | 六路电信号 + XYZ 振动，1024 点 | 4 × 4 × 50 | 120 / 40 / 40 |

每个数据集有三种源模型配置，各覆盖四个源工况、五折和五个训练 Seed（0–4）。SCARA 的计数按窗口索引，振动预处理涉及采样值复用。

### 5.2 Target-Stream Protocols

**[P22] Protocol A: Record-wise Single-class TTA（E2/E3-4）**

- **Topic Sentence：** 记录级协议以单一真实状态类的记录为计算Episode，在记录内延续状态、记录间恢复源初始化。
- **意群推演：** HUST 每记录 80 窗分为五批、每批 16 窗；SCARA 每记录 50 窗分为五批、每批 10 窗。两者均先保存同次前向的更新前预测，前四批各更新一次，第五批只预测；适应器接收匿名身份而非真实类别。每条记录独立恢复源模型及源归一化并清空适应和优化器状态。HUST 每模型—目标含六记录，SCARA 含四记录；具体预算并列于下表（Fig. 4）。

**[P23] Protocol B: Mixed-class Streaming TTA（E4）**

- **Topic Sentence：** 随机混合流协议在同一固定目标工况内交错匿名记录，并保持整个流的适应状态连续，是后续方法的主要评价场景。
- **意群推演：** HUST 的 A–F 六队列各 80 窗，SCARA 的 A–D 四队列各 50 窗；各自队列标识的等量列表以 stream Seed 20261128 作一次 Python Random/MT19937 shuffle，再逐队列读取下一个窗口，保留队内顺序。同目标所有模型共享冻结流，每条完整流仅初始化一次。两数据集均每第 5 批只预测，其余批次各更新一次，预算区块之间不重置模型或 Adam。每数据集的主矩阵使用 100 个融合源模型×三个目标，共 300 任务（Fig. 9）。

| 数据集与协议 | 每记录窗数 | 每模型—目标的记录/窗口 | 批次 | 参数更新 | 源状态初始化 |
|---|---:|---:|---|---:|---:|
| HUST E2/E3-4 | 80 | 6 / 480 | 每记录 5×16；共 30 批 | 每记录 4；共 24 | 每记录一次，共 6 次 |
| HUST E4 | 80 | 6 / 480 | 整流 30×16 | 24 | 整流一次 |
| SCARA E2/E3-4 | 50 | 4 / 200 | 每记录 5×10；共 20 批 | 每记录 4；共 16 | 每记录一次，共 4 次 |
| SCARA E4 | 50 | 4 / 200 | 整流 20×10 | 16 | 整流一次 |

训练 Seed 0–4 与流顺序 Seed 分别索引源模型和目标排列，不混作统计重复。主随机流 Seed 为 20261128，五顺序敏感性另含 20261129、20261130、20261201、20261202；对应范围为 HUST 5→10 Hz、SCARA 0→3 kg 的 25 个融合模型。P1 同质连续和 P2-Balanced 仅为各自首方向、Fold 1、训练 Seed 0 的单模型试点，不扩成全方向证据。

在同一数据集内，E2/E4 使用相同窗口和总更新预算，同时改变 Batch 组成、窗口排列及记录间重置。HUST 的六类等量及 SCARA 的四类等量均为受控流组成，局部比例随机，不代表工业自然类别到达分布或跨记录时间连续性。现有对照支持完整协议差异，不分离这些因素的独立因果作用。

**Table 1B　单模型、单目标工况的评价预算。** Tent 在每个允许更新的批次先保存预测，再更新一次；目标标签仅用于评分。

| 数据集 | 协议 | 流的组织方式 | 批数 × 每批窗数 | 源初始化次数 | Tent 更新次数 |
|---|---|---|---:|---:|---:|
| HUSTmotor | E2 | 六条记录逐条评价 | 30 × 16 | 6 | 24 |
| HUSTmotor | E4 | 六条记录交错成一条流 | 30 × 16 | 1 | 24 |
| SCARA | E2 | 四条记录逐条评价 | 20 × 10 | 4 | 16 |
| SCARA | E4 | 四条记录交错成一条流 | 20 × 10 | 1 | 16 |

### 5.3 Baselines and Comparison Fairness

**[P24] Frozen、Tent-BN1d与统计路径辅助对照**

- **Topic Sentence：** 每个适应结果与同配置自身Frozen配对，Tent-BN1d采用固定更新对象与优化参数。
- **意群推演：** Frozen 使用源检查点的 BN running statistics；Tent 使用当前批 BN 统计且不累计 running statistics，保留原 eps，仅更新实际执行的 BN affine。HUST VA 为 36 个有效 BN、72 个 affine 张量、6656 标量；SCARA Fusion 为 36/72/8704。两数据集的独立单模态各为 18/36/4352。卷积、分类头和未用频率路径冻结；Adam lr=0.001、betas=(0.9,0.999)、weight_decay=0、eps=1e-8，BN eps=1e-5；适应时全局 eval、Dropout 关闭。HUST 记录为 CPU float32，SCARA 正式矩阵为 GPU float32。BN-stat-only 仅为已有 HUST 统计路径辅助对照，E4 和 SCARA 未增跑该条件；Frozen→Tent 同时改变 BN 统计与 affine 更新，不能称为纯参数 TTA（Table 4、Table 8）。

**算法 1　Frozen：冻结源模型的目标流预测**

两种算法使用同一个源检查点和当折源训练集拟合的逐通道标准化参数。输入为按 §5.2 排列的无标签目标批次，输出为带原始窗口索引的类别预测。标签仅在流结束后用于评分。

```text
输入：源检查点 C，源均值与标准差，按协议划分的目标流
对每条流：
    从 C 恢复模型，设为 eval，关闭 Dropout
    所有 BN 使用 C 中保存的均值和方差，冻结全部参数
    对流中每一批 (窗口索引 I, 输入 X)：
        X ← 使用源均值与标准差进行标准化(X)
        z ← 模型前向(X)                         # 关闭梯度
        按 I 保存每个窗口的 argmax(z)
输出：全部窗口的预测
```

**算法 2　Tent-BN1d：先预测，再用同一次前向的熵更新**

```text
输入：与 Frozen 相同的检查点、标准化参数和目标流
对每条流：
    从 C 恢复模型，设为 eval，关闭 Dropout
    有效 BN1d 改用当前批的均值和方差，不累计运行统计
    仅允许实际执行的 BN1d 缩放 γ 和偏置 β 求梯度
    为 γ、β 新建 Adam 优化器（超参数见 P24）
    对流中每一批 (窗口索引 I, 输入 X)，批号 b 从 1 开始：
        X ← 使用源均值与标准差进行标准化(X)
        z ← 模型前向(X)                         # 使用进入本批时的 γ、β
        按 I 保存每个窗口的 argmax(z)            # 本批最终预测
        若 b 是 5 的倍数：继续下一批
        p ← 对 z 按类别做 softmax
        L ← 批内各窗预测熵的均值，即 mean_i[-sum_c p[i,c] log p[i,c]]
        清空梯度，用 L 反向传播，执行一次 Adam 更新
输出：全部窗口的预测
```

E2 的一条流对应一条匿名记录，每条记录评价 5 批，前 4 批更新。E4 的一条流覆盖同一目标工况的全部混合窗口，仅在流开始时恢复源状态。HUSTmotor 的 30 批更新 24 次，SCARA 的 20 批更新 16 次。第 5、10 等只预测批次保留已有状态。Tent 的参数更新从下一批起生效；首批即使尚未更新参数，也可能因 BN 使用当前批统计而与 Frozen 给出不同预测。

**[P25] 最近邻的可比性合同**

- **Topic Sentence：** 多模态最近邻比较需要共同说明输入完整性、源参考权限、目标访问及时序与重置预算。
- **意群推演：** 对AdaPGC、AdaPGC-plus、DASP及候选方法，分别登记骨干、可访问源统计、当前/未来目标数据、预测时点、更新范围及状态边界。机制和权限比较与实际性能比较分列；最终方法比较的必要适配由各协议确定（Table 10）。

### 5.4 Metrics and Statistical Units

**[P26] 指标实例化与逐窗口配对**

- **Topic Sentence：** 多模态配置的评价同时保留整体性能、故障类别收益及漏报/混淆后果。
- **意群推演：** HUST 采用五故障 Macro Recall 和六类 Macro Recall，正常类 H 的 class_id=3；SCARA 对应三故障 Macro Recall 和四类 Macro Recall，正常类的 class_id=2，故障类为 0、1、3。均报告 FMR、FAR 及逐类 Recall；FMR 分母为真实故障评价数，FAR 分母为真实正常评价数。正确性转移以相同源模型、记录及窗口配对，报告 CC/CW/WC/WW 和 NetCorrect=WC−CW；WW 内部的错类改变和漏报↔混淆转换分别统计。SCARA 正文 52.77/24.12/84.61% 均为四类 Macro Recall-All，不能与 HUST 故障 Macro Recall 混列（Table 2）。

**[P27] 分层聚合与物理解释单位**

- **Topic Sentence：** Fold、训练Seed和目标流重排描述模型与协议敏感性，统计解释仍受原始多模态采集范围约束。
- **意群推演：** E1 源端五 Fold Holdout 汇成 OOF，每个 Seed 的每个源窗口仅计一次；目标先算各 Fold Recall 后平均。HUST 每完整类记录 80 窗，SCARA 为 50 窗，再在方向/训练 Seed 内平均五 Fold，每 Seed 等权平均 12 方向，最后汇总五 Seed 均值及样本 SD（ddof=1）；配对差遵循同样层次。HUST 每配置每方法 144000 次模型—窗口评价来自 24 记录/1920 唯一窗口，每类 24000 次；SCARA 对应 60000 次，来自 16 记录/800 窗口，每类 15000 次，故障分母 45000、正常分母 15000。HUST E3-2/E3-3 的 20 模型子集及单模型 pilot 单独解释，不并入完整矩阵（Table 2）。

---

### 5.5 Wheel–Rail Variable-Speed Protocol (E5)

**[P40] 用实测变速记录检验固定工况下观察到的适应现象**

- **对象与输入：** 苏大轮轨试验台，固定 1.6 kN，四类为正常（仅 `NORMAL缺温度`）、外圈 `0.4O`、内圈 `0.4I`、滚子 `0.4B`。振动 XYZ 为一个模态，麦克风声音为另一个模态。同次采集按相同起止样点配对，采样率 32,768 Hz，窗长和步长均为 2,048 点（62.5 ms）。编码器不输入诊断模型。
- **源训练：** 400-only、600-only、800-only 和 400+600+800 r/min 联合，共 4 设置 × 5 训练 Seed（0–4）。各档先按整条稳态记录分 Train/Dev 再切窗；400/600/800 档训练后缀分别为 25–28/31–34/37–40，开发后缀为 29–30/35–36/41–42。内圈 400 档 _27 保留实际 17 秒，不补齐。四设置 Train/Dev 窗数分别为 7,472/3,840、7,680/3,840、7,680/3,840、22,832/11,520。标准化仅拟合源 Train，检查点仅按源 Dev 选取，平局保留最早。
- **目标流：** 使用实测 `1.6_v.mat`，轨迹先升、再降、再升，不假设全程线性。排除存在编码器整秒重复的外圈 _46、滚子 _45。纳入 22 条记录、10,560 窗（正常/外圈/内圈/滚子为 2,880/2,400/2,880/2,400 窗）。按原记录窗口起点、类别、记录后缀确定性交错，保留每条记录内部顺序。速度变化是真实采集的，类别混合是实验构造的，不表示单台设备自然切换故障。
- **配对方法：** 每个源模型的 Frozen 与 Tent-BN1d 共用源检查点、窗口、顺序与 660×16 批次。Tent 先预测后更新，仅优化 BN1d affine；末批只预测，共 659 次更新，升降转换不重置。目标标签仅用于构建受控实验流和离线评分，不进入预测、适应、校准或选模。
- **评分：** 整流为主。首升/随后降段在共同编码器脉频 5890–6872 Hz 内分别评分（1,328/2,480 窗），再划分为三个整数脉频箱 5890–6217、6218–6544、6545–6872 Hz，各箱两段均有四类支持。筛选只作用于评分，不改变回放。脉频不是已标定的机械转速。五个 Seed 在同一物理目标流上重复评价，不是独立采集。

---

## 6. Experimental Results（实验结果）

### 6.1 Frozen Cross-Condition Modality Heterogeneity (E1)

**[P28] 独立模态排序与融合识别的工况依赖性**

- **Topic Sentence：** E1观察到HUST冻结诊断下降与类别相关的振动/声学排序变化，融合配置也呈现类别失效。
- **意群推演：** 900/900目标配对Macro Recall低于对应Source Holdout；72个类别×方向单元中11个发生五Seed均值层面的模态排序反转，VA在42/72单元零Recall。目标端V−A表现差值与目标减源的Gamma分别解释，具体方向及数值见附录A.3。该结果支撑RQ1的操作性异质性（Fig. 3、Table 3）。

**SCARA（RQ1）。** 12 个方向的冻结目标 Macro Recall-All 分别为电信号 42.36%、振动 64.04%、融合 52.77%。花键卡滞、螺旋卡滞和正常类的振动−电信号 Recall 差值均随方向反号。例如花键卡滞在 0→3 kg 时为 −55.68 pp，3→0 kg 时为 +100.00 pp；缺滚珠在全部方向上振动均达到或超过电信号。

**Table 3　冻结模型的目标端模态表现。** HUSTmotor 列出 12 方向等权的振动−声学 Recall 差值；SCARA 列出相同方向汇总下各模型自身的 Recall。逐方向的 Source–Target 配对口径见 A.3。

| HUSTmotor 类别 | BF | BOW | BROKEN | H | MISAL | UNBAL |
|---|---:|---:|---:|---:|---:|---:|
| 振动−声学（pp） | +17.317 | +8.350 | −0.154 | −6.650 | −19.150 | +35.671 |

| SCARA 配置 | 花键卡滞 | 螺旋卡滞 | 正常 | 缺滚珠 | Macro-All |
|---|---:|---:|---:|---:|---:|
| 电信号（%） | 42.03 | 24.69 | 69.75 | 32.97 | 42.36 |
| 振动（%） | 80.39 | 68.58 | 30.34 | 76.83 | 64.04 |
| 融合（%） | 62.78 | 26.54 | 65.72 | 56.05 | 52.77 |

### 6.2 Record-wise Adaptation Gains and Harms (E2, E3-1 & E3-4)

**[P29] VA融合模型的记录级适应结果**

- **Topic Sentence：** 记录级协议下，VA的Tent-BN1d整体故障Recall下降，并呈现新增错误与修复错误不对称。
- **意群推演：** 故障Macro Recall由30.215833%降至18.766667%，正式配对差为−11.449167 pp。E3-1中新增错误CW=30690、修复错误WC=17449；Tent−BN的五批增量用于观察额外affine更新轨迹，和Tent−Frozen总体转移分开（Fig. 5–6、Table 4–5）。

**[P30] 单模态与融合配置的类别响应分化**

- **Topic Sentence：** 同一记录级协议下，独立模态与融合模型表现出不同的故障类别适应响应。
- **意群推演：** VIB、ACOUSTIC和VA整体故障Macro Recall分别下降11.364167、8.334167和11.449167 pp。BF/BROKEN受到较大损害，MISAL在配置间出现改善与损害方向冲突，UNBAL三配置均下降但幅度不同，BOW三配置均提高，H作为正常参照。具体类别差值见附录A.3；VA复用E2结果（Table 8）。

**SCARA（RQ2、RQ3；E2 记录级对照）。** 每条目标记录由五批各 10 窗构成，恢复源检查点后先预测再更新，末批仅预测。融合 Macro Recall-All 从 52.77% 降至 24.12%。12 个方向整体均下降，其中 11 个仍有至少一类受益。E3-4 的 Fusion 项复用 E2；这里的故障漏报净减 6,091 次、类型混淆净增 16,525 次、正常误报净增 6,755 次均为 **E2−Frozen** 的逐窗配对计数，不是 E4 后果。单模态 E3-4 的后果亦有差异，振动模型漏报从 3,395 次升至 6,101 次。公开聚合计数及复核方式见附录 A.4。

### 6.3 Auxiliary Branch and Fusion Diagnostics (E3-2 & E3-3)

**[P31] 分支统计与融合输入的偏移**

- **Topic Sentence：** E3-2显示振动、声学分支及末端融合输入存在不同幅度的统计路径变化。
- **意群推演：** 分支级统计和末端Fusion输入统计采用不同聚合口径，分别报告均值偏移、方差比及pooled RMS。Full-BN还改变输出熵与Argmax；这些无标签输出变化为分支/融合响应提供辅助描述，不能直接计为新增错误（Fig. 7、Table 6）。

**[P32] 受控BN层级干预的类别代价**

- **Topic Sentence：** E3-3的层级干预敏感性表明局部统计路径改变也可伴随类别收益和损害。
- **意群推演：** 七条件在与E3-2相同的20模型和记录上比较，I1–I7对应冻结档案C1–C7。A-fusion-only的整体故障Macro Recall提高1.712500 pp，同时UNBAL改善而BROKEN/MISAL下降。该探索性受控诊断为状态路径敏感性提供证据，解释层次与核心类别条件机制检验分开（Fig. 8、Table 7）。

**Table 7 补充面板　SCARA 分支统计切换（探索性）。** 3 kg 源模型、Seed 0、Fold 1，主随机流。以下为已有本地逐窗核对结果；单支路两行为待测配置。

| 条件 | 振动 BN | 电气 BN | 更新 affine | 3→0 Macro-All（%） | 新增螺旋→花键（/47） | 保留正常纠错（/49） | 3→6 Macro-All（%） |
|---|---|---|---|---:|---:|---:|---:|
| Frozen | 源 | 源 | 否 | 62.5 | 0 | 0 | 87.0 |
| 仅切换振动 | 当前批 | 源 | 否 | 待测 | 待测 | 待测 | 待测 |
| 仅切换电气 | 源 | 当前批 | 否 | 待测 | 待测 | 待测 | 待测 |
| BN-stat-only | 当前批 | 当前批 | 否 | 89.0 | 18 | 49 | 100.0 |
| Tent-BN1d | 当前批 | 当前批 | 是 | 89.0 | 18 | 49 | 100.0 |

两个计数列来自 3→0 kg。前一列追踪 Frozen 正确的 47 个螺旋窗，后一列追踪 Frozen 判为螺旋且被 Tent 纠正的 49 个正常窗。两条支路均属于同一 Fusion 模型。

### 6.4 Mixed-class Streaming TTA and Class-wise Risk Analysis (E4)

**[P33] 混合流下VA整体诊断改善**

- **Topic Sentence：** 固定工况随机混合流下，保留振动与声学联合输入的VA融合诊断器经Tent-BN1d适应后，整体诊断表现高于自身Frozen。
- **意群推演：** 在相同VA源模型与物理窗口上，将Frozen与仅更新白名单BN affine的Tent配对比较：故障Macro Recall由30.2158%提高到64.7058%，Six-class Macro Recall由27.2174%提高到67.9056%。12/12方向的故障Macro Recall均值提高，290/300任务提高、10/300下降。该结果描述融合输出的整体适应响应；其他随机顺序和单模型Balanced试点独立于此主矩阵（Fig. 9、Table 9A）。

**[P34] 融合整体收益与条件性类别损害**

- **Topic Sentence：** VA融合输出的整体提高，与特定工况方向及同任务内部的类别损害并存。
- **意群推演：** 振动与声学共同输入时，五故障全局平均Recall均提高，同时11/60个方向×故障类别均值下降；221/300任务同时有故障类别改善和下降，其中211任务整体故障Macro Recall仍提高。BROKEN在源30 Hz三个目标均下降，UNBAL在20→5与30→5明显受损；BF和MISAL也存在方向性损害。结合前述独立模态与融合配置的响应差异，这些结果将类别风险的考察延伸到融合预测在不同故障类别间的收益分布。全局表现、方向条件风险与任务内类别收益冲突分别解释（Table 9B）。

**[P35] 混合流下的漏报与故障混淆后果**

- **Topic Sentence：** VA融合预测的类别收益与损害对应不同错误后果：全局故障间混淆减少，同时漏报风险升高。
- **意群推演：** 将上述类别Recall进一步按错误去向分解，全局五故障FN均增加、FC均减少；漏报615→2008，类型混淆83126→40345。FMR由0.5125%升至1.6733%，FAR由87.7750%降至16.0958%。局部Recall下降主要体现为FC增加，整体收益中的FN恶化则是另一风险维度，说明同一融合配置的类别识别收益与故障检出风险需要联合评价。漏报新增与修复、类型混淆新增与修复及WW错误种类转换分开统计（Table 9C）。

**SCARA 混合流（RQ2；后续主要评价场景）。** 将同一目标负载下四条记录交错成 200 窗的混合流，每条记录内部顺序保留。20 批各 10 窗，第 5、10、15、20 批仅预测，其余 16 批预测后更新，流内保留模型与优化器状态。固定主流 Seed 20261128，融合 Macro Recall-All 达 84.61±1.12%，相对 Frozen 提高 31.84±5.28 pp。12 个方向均整体改善，其中 11 个仍有至少一类 Recall 下降。0→3 kg 敏感性共检查五种流顺序（含主顺序），Macro Recall-All 为 79.02%～83.26%。这些 E4 结果与前述 E2 错误计数分开；两协议同时改变批次组成、窗口顺序及重置边界，不能将差异单独归因于混合类别、BN 统计或参数更新。

**Table 9A　混合流整体性能与类别损害。** 全方向沿用主流 Seed 20261128。分方向先在训练 Seed 内平均五折，再汇总方向与 Seed；± 表示五个训练 Seed 的样本标准差。按未舍入值相对自身 Frozen 判定方向增减。

| 数据集 / 指标 | Frozen（%） | Tent（%） | Tent−Frozen（pp） | 整体提升方向 | 至少一类下降方向 | 最大单类降幅（pp） |
|---|---:|---:|---:|---:|---:|---:|
| HUSTmotor / 五故障 Macro | 30.22 | 64.71 | +34.49 ± 0.76 | 12/12 | 待核 | 待核 |
| SCARA / 四类 Macro | 52.77 | 84.61 ± 1.12 | +31.84 ± 5.28 | 12/12 | 11/12 | 50.24 |

**Table 9B　各类目标 Recall（%）。** 前两列按 12 个方向等权汇总；具体方向的局部损害见面板 C。候选方法复用相同目标窗口，待正式评估后填入。

| 数据集 | 真实类别 | Frozen | Tent | 候选方法 | 候选−Tent（pp） |
|---|---|---:|---:|---:|---:|
| HUSTmotor | BF | 50.00 | 91.93 | 待测 | 待测 |
| HUSTmotor | BOW | 0.00 | 60.36 | 待测 | 待测 |
| HUSTmotor | BROKEN | 52.19 | 76.33 | 待测 | 待测 |
| HUSTmotor | H（正常） | 12.23 | 83.90 | 待测 | 待测 |
| HUSTmotor | MISAL | 30.82 | 66.86 | 待测 | 待测 |
| HUSTmotor | UNBAL | 18.08 | 28.06 | 待测 | 待测 |
| SCARA | 花键卡滞 | 62.78 | 85.15 | 待测 | 待测 |
| SCARA | 螺旋卡滞 | 26.54 | 56.16 | 待测 | 待测 |
| SCARA | 正常丝杠 | 65.72 | 97.13 | 待测 | 待测 |
| SCARA | 缺滚珠 | 56.05 | 100.00 | 待测 | 待测 |

**Table 9C　混合流错误后果。** 按相同模型与原始窗口配对。下表各格给出 Frozen → Tent 的预测次数，每种方法在 HUSTmotor 共评价 144,000 次，在 SCARA 共评价 60,000 次。

| 数据集 | 故障漏报（故障→正常） | 故障类型混淆（故障→其他故障） | 正常误报（正常→故障） |
|---|---:|---:|---:|
| HUSTmotor | 615 → 2,008 | 83,126 → 40,345 | 21,066 → 3,863 |
| SCARA | 15,092 → 1,595 | 8,103 → 7,208 | 5,142 → 431 |

| SCARA 方向 / 真实类别 | 正确→其他故障 | 其他故障→正确 | 类型混淆净变化 | 漏报净变化 |
|---|---:|---:|---:|---:|
| 3→0 kg / 螺旋卡滞 | 638 | 10 | +628 | 0 |
| 6→0 kg / 螺旋卡滞 | 424 | 0 | +424 | 0 |
| 6→0 kg / 花键卡滞 | 334 | 173 | +161 | 0 |
| 9→0 kg / 花键卡滞 | 168 | 0 | +168 | 0 |

局部案例每行含 50 个窗口 × 5 折 × 5 Seed，共 1,250 次预测。3→0 kg 的 638 次新增错判中，636 次转为花键，2 次转为缺滚珠。SCARA 面板 C 来自已有本地 SQLite 的 E4 逐窗配对复算；A.4 公开摘要中的配对转移对应 E2。

**Table 9D　记录级与混合流协议对照。** 同一行使用相同指标与目标窗口。E4−E2 同时包含批组成、窗口顺序和重置边界的变化。

| 数据集 / 指标 | Frozen（%） | E2 Tent（%） | E4 Tent（%） | E2−Frozen（pp） | E4−Frozen（pp） | E4−E2（pp） |
|---|---:|---:|---:|---:|---:|---:|
| HUSTmotor / 五故障 Macro | 30.22 | 18.77 | 64.71 | −11.45 | +34.49 | +45.94 |
| SCARA / 四类 Macro | 52.77 | 24.12 | 84.61 | −28.65 | +31.84 | +60.49 |

### 6.5 Planned Fair Comparisons and Candidate-Method Evaluation

**[P36] 最近邻比较、候选方法与必要性消融**

- **Topic Sentence：** 候选方法的有效性仍需统一权限与预算下的多模态最近邻比较、机制消融和独立验证。
- **意群推演：** Table 10A 登记已知机制与访问权限，Table 10B 性能结果尚未执行；候选机制确定后，Table 11 再检验类别条件证据及实际采用的辅助机制。后续以 E4 混合类别目标流为主要场景，以 E2 单记录协议为对照，评价同时覆盖整体/类别诊断、FN/FC、误报及开销。HUSTmotor 与 SCARA 已有结果用于回答三个研究问题，不能替代候选方法的独立有效性验证。

---

### 6.6 Variable-Speed Mixed-class Streaming Results (E5)

**[P41] RQ2：真实变速流上的整体适应收益可与类别损害并存**

**Table 12A　轮轨 E5 整流结果。** 三故障 Macro Recall 不含正常类；逐 Seed 做 Tent−Frozen 配对，分别报告五 Seed 的均值与样本标准差。类别损害按未舍入的逐类 Recall 差判断，可涉及正常类或故障类。

| 源设置（r/min） | Frozen 三故障 Macro Recall (%) | Tent 三故障 Macro Recall (%) | 配对差（pp） | 宏 Recall 提升且至少一类下降 |
|---|---:|---:|---:|---:|
| 400-only | 88.074 ± 6.118 | 99.906 ± 0.039 | +11.832 ± 6.099 | 5/5 |
| 600-only | 97.797 ± 2.072 | 99.558 ± 0.243 | +1.761 ± 2.016 | 5/5 |
| 800-only | 81.633 ± 7.913 | 99.502 ± 0.193 | +17.869 ± 7.837 | 5/5 |
| 400+600+800 | 100.000 ± 0.000 | 99.956 ± 0.070 | −0.044 ± 0.070 | 0/5 |

600-only 的滚子 Recall 在 5/5 Seed 上提高，外圈和内圈在 5/5 Seed 上下降，平均差分别为 +5.942、−0.367、−0.292 pp。800-only 的滚子 Recall 在 5/5 Seed 上下降（均值 −0.517 pp）。三源联合 Frozen 在 5/5 Seed 上四类 Recall 均为 100%，Tent 未带来整流故障宏 Recall 提升，正常类在 5/5 Seed 上下降。三源联合是天花板对照，不能把与单源的差异独立归因于源转速覆盖，因为训练量也不同。

**[P42] RQ3：类型混淆减少与漏报增加可同时出现**

**Table 12B　轮轨 E5 整流错误率（Frozen → Tent，五 Seed 均值，%）。** 漏报、类型混淆以每 Seed 的 7,680 个真实故障窗为分母；误报以 2,880 个正常窗为分母。

| 源设置 | 故障漏报 | 故障类型混淆 | 正常误报 |
|---|---:|---:|---:|
| 400-only | 6.617 → 0.078 | 5.203 → 0.013 | 0.000 → 0.049 |
| 600-only | 0.083 → 0.266 | 1.982 → 0.167 | 0.201 → 0.174 |
| 800-only | 0.000 → 0.253 | 19.438 → 0.227 | 20.201 → 0.611 |
| 400+600+800 | 0.000 → 0.034 | 0.000 → 0.008 | 0.000 → 0.146 |

800-only 的受损滚子类在五个模型上累计有 24 次正确→漏报、38 次正确→其他故障、1 次其他故障→漏报。该设置全故障合计新增漏报 97 次（38 个不同物理窗口），其中 70 次从正确故障类型转为正常、27 次从其他故障类型转为正常。后者仍是错误，不能计为纠正。400-only 漏报下降，说明错误后果依源设置而异，不能将新增漏报说成 Tent 的普遍效果。

**[P43] 轨迹分层是 RQ2/RQ3 的细化，不是新增研究问题**

- 600-only 整流 5/5 Seed 提升，但在共同脉频区间内首升段 0/5 提升、随后降段 1/5 提升。按低箱到高箱，400-only 的平均宏 Recall 收益在两段均增大（首升 +6.104→+25.030 pp、降段 +11.012→+27.879 pp），800-only 则在两段均减小（首升 +12.542→+3.352 pp、降段 +6.518→+2.030 pp）。
- 800-only 的 97 次新增漏报中，仅 21 次落在共同脉频区间的首升与随后降段。整流是主证据，分段是解释。降段继承前序适应，且各段窗口和记录分布不同，不能据此识别升降方向的独立效应或证明连续变速导致类别损害。
- 本轮只验证振动＋声音融合的 RQ2/RQ3。RQ1 的直接证据仍来自 HUSTmotor E1；轮轨 Frozen-VIB/Frozen-MIC 的同窗逐类对照暂缓。三模态融合内部的 Frozen/Tent-BN1d 复验待第三模态配对与覆盖核验，不以双模态与三模态的性能差作为研究问题。

---

## 7. Discussion & Conclusion

### 7.1 Multimodal Interpretation and Protocol Dependence

**[P37] 三层证据的共同解释**

- **Topic Sentence：** 相对模态表现、分支/融合适应响应与类别错误后果共同构成多模态TTA的风险分析主线。
- **意群推演：** E1刻画指定独立诊断器下的相对表现，E3-4揭示独立模态与融合配置的适应分化，E4显示融合整体收益与类别损害并存。E2/E4同时改变组成、顺序与重置，因此当前差异描述协议依赖，不分离单一因素。分支统计诊断、类别表现相关性与模态物理因果贡献属于不同解释层次。

### 7.2 Evidence Scope and Candidate Failure Modes

**[P38] 物理覆盖与无标签多模态证据的失效边界**

- **Topic Sentence：** 当前结论受 HUST 与 SCARA 的物理采集覆盖和无标签证据有效性约束，通用形式化并不扩大已验证范围。
- **意群推演：** HUST 每类每频率只有一条记录，同故障跨频率电机、各故障电机及未知健康/完整设备映射的边界见附录 A.3；SCARA 使用第 1 批历史 50 窗数组，振动存在循环补齐，采样点物理同步尚未核实，详见 A.6。Fold、Seed 和流重排均不增加独立采集。多模态共同失准、伪类别污染和短 Episode 是待检验解释；拒更、阈值及回退须由合法无标签信息决定，其必要性与效果随候选方法验证。

### 7.3 Conclusion

**[P39] 结论与贡献确认条件**

- **Topic Sentence：** 现有 HUSTmotor E1 支持相对模态诊断表现的类别异质性，HUSTmotor/SCARA 的固定目标工况实验及轮轨轴承 E5 支持指定协议下适应收益与损害及错误后果的分化。
- **意群推演：** E1 对应 RQ1，E2/E4 对应 RQ2，逐窗配对错误分析对应 RQ3；轮轨 E5 将 RQ2/RQ3 的观察扩展至本台架实测变速记录构造的混合流，不验证 RQ1 的动态单模态异质性或跨轴承泛化。后续围绕 C1/C2，在 E4 主要场景和 E2 对照下检验非等价机制、最近邻增量及独立有效性。当前证据是指定工业记录、模型及协议下的描述性和基线适应结果，不等于新方法已成立或唯一致因已确认。

---

## 8. Contribution–Evidence–Claim Alignment

| 候选贡献 | 当前证据作用 | 确认条件 |
|---|---|---|
| **C1 — Condition-Aware Class-Wise Modality Adaptation** | E1提供类别条件多模态动机；E2/E3-4/E4呈现配置及协议下的收益/损害；E3-2/E3-3提供辅助统计诊断 | 待定义和验证证据到动作的非等价机制、真实有效作用、最近邻增量及独立有效性 |
| **C2 — Class-wise Adaptation Evaluation under Natural Operating-condition Changes** | RQ1–RQ3联合相对模态表现、类别收益与具体错误后果，E4区分全局、方向和任务层次 | 待验证新增评价目标、决策价值及最近邻未覆盖内容；自然工况变化与实验流类别比例分别解释 |

候选方法框架与消融仍为计划；详细证据状态、稿件规范和核验记录归入附录，避免与主体科学论证混排。

---

## 附录：数值合同、引用入口与稿件规范

以下材料服务于正文撰写、图表制作与内部核查，不作为主论文叙述段落。数值口径沿用既有正式结果；已有数据与图件制作完成是不同状态。

### A.1 完整符号与维度合同

率在公式中使用比例；表中率为百分数、差值为百分点（pp）。通用符号与HUST实例分开，HUST具体数值位于§5、§6及本附录。除非明确写出源端参考，风险与混淆量指目标评价；省略的 $\mathbf d_s,\mathbf d_t,f,s,\pi$ 索引始终受相同源训练身份、窗口、协议及汇总合同约束。

| 符号 | 含义 | 维度 / 范围与约束 |
|---|---|---|
| $\mathcal M,m,M$；$q$；$a$ | 物理模态集合与数量；合法诊断配置；方法 | $\mathcal M=\{m_1,\ldots,m_M\},M\ge2$；$q\in\mathcal Q$包含独立单模态及融合配置，$a\in\mathcal A$；BN不是所有配置/方法的必要条件 |
| $\mathbf d_s,\mathbf d_t,\mathcal D,\mathcal T$；$D_i$ | 工况描述、源/目标、有向任务集合及样本工况变量 | $D_i$取值$\mathbf d\in\mathcal D$，可为标量、向量或预定义类别；$\mathbf d_s\ne\mathbf d_t$；每任务固定一个目标工况，不预设频率或任务数量 |
| $\mathcal C,\mathcal C_F,\mathcal C_N$；$K,K_F,K_N$；$c,j$ | 闭集标签、故障/正常集合及真实/预测类 | $\mathcal C=\mathcal C_F\cup\mathcal C_N$，交集为空；$K=K_F+K_N$；相关指标只在对应集合/评价分母非空时定义 |
| $f,s$ | 源划分与模型训练随机Seed索引 | 数量由数据集实例指定，不构成独立物理重复；训练Seed与目标流Seed分开 |
| $\rho,i,k,\pi,\mathcal B_k$ | 记录、样本、批序号、流协议及批集合 | $\mathcal U_t^\pi=(\mathcal B_1,\ldots,\mathcal B_T)$；$\pi$规定组织、顺序、预测/更新和状态边界；$\rho$不用作Recall |
| $X_i=\{X_i^{(m)}\}_{m\in\mathcal M}$；$X^{(m)},B,C_m,L_m$ | 单样本多模态观测；模态批输入及维度 | $X_i^{(m)}\in\mathcal X_m$；时间序列批可为$\mathbb R^{B\times C_m\times L_m}$，不要求不同模态等通道、等长度或等采样率；非时间序列保留通用输入空间 |
| $h_m,h_F,D_m,D_F$ | 模态编码与融合表示 | $h_m=F_m(X^{(m)})\in\mathbb R^{B\times D_m}$；$h_F=\operatorname{Fuse}(\{h_m\})\in\mathbb R^{B\times D_F}$；维度及融合算子不预定 |
| $D_q,W_q,b_q,Z,p$ | 配置$q$分类头输入维度、可选线性头、Logits及概率 | 若采用线性头，$W_q\in\mathbb R^{K\times D_q}$、$b_q\in\mathbb R^K$；$Z,p\in\mathbb R^{B\times K}$，$\sum_cp_{ic}=1$；不强制使用线性头 |
| $\theta_0,\phi,S_k,o,\eta,u^{\mathrm{rng}}$ | 源参数、可适应子集、优化器、方法辅助及随机状态 | $S=(\theta,o,\eta,u^{\mathrm{rng}})$；$\phi\subseteq\theta$，不是第二份模型；重置边界由$\pi$规定 |
| $\kappa,N_{\kappa,c},S_{\kappa,c},Q_{\kappa,c}$ | 文献表示索引与Gaussian软充分统计 | $\kappa$索引原方法单模态/融合表示；N标量、S向量、Q按原方法协方差定义；不将其设为候选方法必要组件 |
| $\nu_k$；$\gamma_\ell,\beta_\ell$；$\omega_{ic}$ | BN批统计、仿射参数；文献软责任度 | 仅适用含BN的具体实现；每层通道向量；$\omega\in[0,1]^{B\times K}$，不用BN符号$\gamma$表示责任度 |
| $r_m(c,\mathbf d)$；$\delta_{c,m,n},\Gamma_{c,m,n}$ | 指定冻结单模态诊断器Recall、任意两模态差值及目标减源变化 | $m,n\in\mathcal M,m\ne n$；Recall $[0,1]$、$\delta\in[-1,1]$、$\Gamma\in[-2,2]$；固定源训练身份 |
| $\Pi_{q,a},r_{q,a,c},e_{q,a,c}$ | 协议条件的行混淆率、Recall、错误率 | $\Pi\in[0,1]^{K\times K}$、行和为1；依赖$\mathbf d_s,\mathbf d_t,\pi,f,s$及其规定的在线状态轨迹；$r=\Pi(c,c),e=1-r$ |
| $G_{q,a,c},\Delta e_{q,a,c}$ | Recall增益、错误率变化 | 方法$a$减同模型自身Frozen，同目标窗口及协议配对；均在$[-1,1]$，$\Delta e=-G$ |
| $FN_{q,a,c},FC_{q,a,c}$ | 故障漏报条件率、其他故障类型混淆条件率 | 仅$c\in\mathcal C_F$；同以该真实故障类为分母；二者为率而非原始计数 |
| $MR_F,MR_{\mathrm{All}},\Delta MR,FMR,FAR$ | 故障/全类宏Recall、适应减Frozen宏Recall、漏报率、误报率 | 宏平均分母为$K_F,K$；FMR以真实故障、FAR以真实正常样本为分母；多正常类不能直接写成单个正常类的$1-r$ |
| $CC,CW,WC,WW,\mathrm{NetCorrect}$ | 两方法配对正确性转移计数、净正确数 | C/W表示参照与新方法的正确/错误；$\mathrm{NetCorrect}=WC-CW$，不是FN/FC分解 |
| $\mu_B,v_B,\mu_S,v_S,z_\mu,r^{\mathrm{var}}$ | 批/源BN输入均值与方差、标准化均值偏移、方差比 | 每层通道向量；$z_\mu=(\mu_B-\mu_S)/\sqrt{v_S+\epsilon}$，$r^{\mathrm{var}}=(v_B+\epsilon)/(v_S+\epsilon)>0$；档案的$\ln r$指此方差比 |
| $E_m(c,X_i,\mathbf d),\mathscr U_\psi,u_k$ | 候选类别条件证据、动作映射及动作 | $m\in\mathcal M$；$\mathscr U_\psi$不用协议符号$\pi$；证据维度、动作与更新集合均[待补]；动作$u_k$与方法$a$、随机状态$u^{\mathrm{rng}}$分开 |
| $G_{\mathrm{macro}},H_{\max},[v]_+$ | 平均故障增益、最大正向类别损害、正部 | $[-1,1]$、$[0,1]$、$\max(v,0)$；仅供离线研究评价，不是在线标签损失 |

### A.2 Fig./Table唯一编号与状态

| 编号 | 唯一标题 | 主体位置与用途 | 证据状态 |
|---|---|---|---|
| Fig. 1 | 三层研究问题与两项候选贡献 | P6：异质性→适应收益与损害→错误后果 | 计划概念图 |
| Fig. 2 | HUST输入、模型配置与源模型结构 | P20–21：HUST实例与独立/融合配置 | 实现与协议已有，图待制作 |
| Fig. 3 | 冻结跨工况类别模态表现（E1） | P13、P28：Delta/Gamma及排序反转 | 冻结证据已有 |
| Fig. 4 | 记录级先预测后更新与状态重置 | P22：记录级协议与状态边界 | 协议已有，图待制作 |
| Fig. 5 | VA三方法总体及类别适应变化（E2） | P29：Frozen、BN辅助对照及Tent | 冻结证据已有 |
| Fig. 6 | 配对正确性转移与批次增量（E3-1） | P29：Tent−Frozen总体与Tent−BN批次 | 冻结证据已有 |
| Fig. 7 | 分支与Fusion输入统计路径变化（E3-2） | P31：两个聚合口径及无标签输出 | 20模型证据已有 |
| Fig. 8 | 七种BN统计干预的类别响应（E3-3） | P32：I1–I7与类别代价 | 探索性证据已有 |
| Fig. 9 | E4 Mixed-class Streaming TTA协议、整体收益与类别风险 | P23、P33–35：混合流、整体/类别及错误后果 | 正式派生证据已有，图待制作 |
| Fig. 10 | 候选类别条件证据到适应动作链条 | P17、P19、P36 | 计划，最终机制未定 |
| Table 1 | 数据、采集层级、源训练与目标协议 | P20–25：实例与可比性合同 | 已有协议，正文表待整理 |
| Table 2 | 指标、配对单位与聚合合同 | P16、P26–27：分母、配对及SD | 定义已有 |
| Table 3 | E1类别模态异质性及Source–Target配对 | P28：900/72/11/42与Delta/Gamma | 冻结证据已有 |
| Table 4 | E2三方法故障Recall及配对差值 | P29 | 冻结证据已有 |
| Table 5 | E3-1总体正确性转移及Tent−BN批次增量 | P29：A总体、B批次 | 冻结证据已有 |
| Table 6 | E3-2分支与Fusion输入统计 | P31：A分支、B末端、C输出 | 20模型证据已有 |
| Table 7 | E3-3干预条件与类别代价 | P32：I/C条件映射 | 探索性证据已有 |
| Table 8 | E3-4三配置总体与逐类适应变化 | P30：配置、类别与方向 | Recall已有，逐类FN/FC仍待补；VA复用E2 |
| Table 9 | E4整体性能、类别收益/损害与FN/FC后果 | P33–35：A整体、B类别、C后果 | §6.4 已列 A–D 面板；候选结果待测 |
| Table 10 | 最近邻机制、协议与公平性能比较 | P25、P36–37：A机制/权限、B性能 | A按已核范围；B待执行 |
| Table 11 | 候选核心机制的必要性消融 | P19、P36 | 计划，组件与结果均未锁定 |

| Table 12 | 轮轨 E5 整流适应收益、类别损害与错误后果 | P41–42：A 整体及损害计数、B 错误率 | 已有双模态多 Seed 实验结果 |

### A.3 数据、模型与精确数值合同（制表基准）

**Table 1补充合同。** HUST批输入为$X^V\in\mathbb R^{B\times3\times2048}$、$X^A\in\mathbb R^{B\times1\times2048}$。VA有$H_V,H_A\in\mathbb R^{B\times512}$、$H_{VA}=[H_V,H_A]\in\mathbb R^{B\times1024}$，$W_{VA}\in\mathbb R^{6\times1024},b_{VA}\in\mathbb R^6$，$Z=H_{VA}W_{VA}^{\top}+\mathbf1_Bb_{VA}^{\top}$。按列分块为$Z=H_VW_V^{\top}+H_AW_A^{\top}+\mathbf1_Bb_{VA}^{\top}$，$W_V,W_A\in\mathbb R^{6\times512}$，仅为拼接头代数恒等式。

官方说明同一故障类别跨四档频率使用同一电机，各故障电机独立；健康电机及完整设备序列号映射未知，不能断言六状态共用一机或必为六机。每记录五个内部Block不是五次采集，块序不认证绝对时钟连续性，Run/Session独立性未知。

**Table 3数值合同（HUST E1）。** 900/900目标配对Macro Recall低于Source Holdout，分母为3配置×4源×3目标×5Fold×5Seed。Source Holdout每项96窗（每类16），Target480窗（每类80）；同一Source Holdout用于三个目标配对。72个六类×12方向单元中，11个在五Seed均值层面排序反转，VA有42个零Recall单元。

| 类别 | 目标端V−A等方向均值pp |
|---|---:|
| UNBAL | +35.671 |
| BF | +17.317 |
| BOW | +8.350 |
| MISAL | −19.150 |
| BROKEN | −0.154 |
| H | −6.650 |

这些是$\delta_{c,V,A}(\mathbf d_t)$汇总，不是Gamma。30→10 Hz的$\Gamma_{c,V,A}$示例为BROKEN −103.25 pp、UNBAL +98.50 pp；11/72不是显著性检验。

**Table 4数值合同（HUST E2）。** 率单位%，差值单位pp。

| 方法 | Macro Recall–Faults | 相对 Frozen 配对差值 |
|---|---:|---:|
| Frozen | 30.215833% | — |
| BN-stat-only | 18.712500% | −11.503333 pp |
| Tent-BN1d | 18.766667% | −11.449167 pp |

另注：`Tent-BN1d − BN-stat-only = +0.054167 pp`。

**Table 5数值合同（HUST E3-1）。** Panel A：`Tent − Frozen` 在144000次重复模型—窗口评价中，`CW = 30690`、`WC = 17449`、`NetCorrect = −13241`（`CC = 8503`、`WW = 87358`）。Panel B：`Tent − BN` 五批增量（每批分母28800次评价，五批净增量合计+60次正确预测，含正常H）：

| Batch | CW | WC | NetCorrect |
|---|---:|---:|---:|
| 1 | 0 | 0 | 0 |
| 2 | 18 | 31 | +13 |
| 3 | 46 | 55 | +9 |
| 4 | 58 | 70 | +12 |
| 5 | 72 | 98 | +26 |

Panel B五批净增+60次包含正常H，与仅故障子集的+65次或+0.054167 pp使用不同分母，分别保留。

**Table 6数值合同（HUST E3-2）。** Panel A为Frozen输入路径18有效层等权的分支统计；Panel B为两个末端Fusion BN的各1800批×512通道（其中 $z_\mu=(\mu_B-\mu_S)/\sqrt{v_S+\epsilon}$，$r^{\mathrm{var}}=(v_B+\epsilon)/(v_S+\epsilon)$）。Panel C：Frozen→Full-BN输出熵 `0.226879 → 1.026947 nats`，Argmax翻转 `21873/28800 = 75.947917%`。

| 统计层级 / 分支 | Mean $\lvert z_\mu\rvert$ | Pooled RMS$(z_\mu)$ | Mean $\lvert\ln r^{\mathrm{var}}\rvert$ |
|---|---:|---:|---:|
| Panel A — Vibration 分支 | 1.757216 | — | 3.274141 |
| Panel A — Acoustic 分支 | 0.784638 | — | 2.221861 |
| Panel B — V Fusion 输入 | 5.475479 | 14.695469 | 4.049638 |
| Panel B — A Fusion 输入 | 2.628655 | 4.744425 | 2.683437 |

批方差采用correction=0，沿用各BN原eps；对数方差比与Recall区分。分支统计先每层通道等权，再1800批等权，最后18有效层等权；末端Fusion是另一聚合口径。Pooled RMS按A.5所列定义计算；无标签输出熵及Argmax变化不等于新增错误。

**Table 7条件合同（HUST E3-3）。** 论文编号 `I1–I7` 对应冻结档案条件 `C1–C7`（与候选贡献 `C1/C2` 不同命名空间），在相同20模型、360基础Episode上比较（新增2520条件Episode）：

| 论文编号 | 冻结条件编号 | 使用当前批BN统计的模块 | 整体 Fault Macro Recall 相对 Frozen 变化 |
|---|---|---|---:|
| I1 | C1 | V-fusion-only | −10.670833 pp (`19.583333%`) |
| I2 | C2 | A-fusion-only | +1.712500 pp (`31.966667%`) |
| I3 | C3 | Both-fusion-only | −9.495833 pp (`20.758333%`) |
| I4 | C4 | Full-BN except V-fusion | −14.245833 pp (`16.008333%`) |
| I5 | C5 | Full-BN except A-fusion | −11.245833 pp (`19.008333%`) |
| I6 | C6 | V-early-only | −2.466667 pp (`27.787500%`) |
| I7 | C7 | A-early-only | −0.045833 pp (`30.208333%`) |

注：Frozen 基准为 `30.254167%`，Full-BN 为 `18.741667%`；`I2` 虽整体提升 `+1.712500 pp`（`UNBAL +36.395833 pp`），但 `BROKEN`（`−16.104167 pp`）与 `MISAL`（`−20.604167 pp`）均出现Recall下降。

本表Frozen与Full-BN属于20模型子集，其基准不与Table 4的100模型总体混用。七条件为统计路径干预：全局eval、Dropout关闭、全部affine冻结，无反向传播或优化器更新；仅选中BN使用当前批统计，其余使用源running statistics。early-only只切换首先执行的一个BN模块，不是整个早期阶段；模型和记录复用保持探索性解释。

**Table 8数值合同（HUST E3-4）。** 按各配置自身Frozen配对（`VA` 复用 E2）：

| 配置 / 类别 | `VIB` ($\Delta$ pp) | `ACOUSTIC` ($\Delta$ pp) | `VA` ($\Delta$ pp) |
|---|---:|---:|---:|
| **总体 Fault Macro Recall** | **−11.364167** (`33.053333% → 21.689167%`) | **−8.334167** (`24.646667% → 16.312500%`) | **−11.449167** (`30.215833% → 18.766667%`) |
| `BF` | −20.879 | −19.308 | −26.404 |
| `BOW` | +9.646 | +17.563 | +15.671 |
| `BROKEN` | −15.383 | −14.658 | −33.421 |
| `MISAL` | +6.933 | −17.413 | −12.867 |
| `UNBAL` | −37.138 | −7.854 | −0.225 |
| `H`（正常参照） | +0.983 | +2.963 | +2.075 |

三种模型配置对应两种物理模态；BROKEN的独立VIB/ACOUSTIC冻结Recall接近，适应损害在配置间仍不同。表中变化均相对各配置自身Frozen，VA复用E2，逐类FN/FC状态见A.6。

**Table 9数值合同（HUST E4，Protocol B）。**

* **Panel A — 整体指标：** Fault Macro Recall `30.2158% → 64.7058%`（`+34.4900 pp`，五训练Seed样本SD `0.7563 pp`；12方向均值全提高，任务级 `290提高 / 10下降`）；Six-class Macro Recall `27.2174% → 67.9056%`（`+40.6882 pp`，`299提高 / 1下降`）；`FMR` `0.5125% → 1.6733%`（`+1.1608 pp`）；`FAR` `87.7750% → 16.0958%`（`−71.6792 pp`）。
* **Panel B & C — 各类别召回率与错误后果（12方向等权全局均值，每类分母24000次评价）：**

| 真实类别 | Frozen Recall | Tent Recall | Recall变化pp | FN计数 Frozen→Tent | ΔFN pp | FC计数 Frozen→Tent | ΔFC pp |
|---|---:|---:|---:|---|---:|---|---:|
| `BF` | 49.996% | 91.925% | +41.929 | 608→1496 | +3.700 | 11393→442 | −45.629 |
| `BOW` | 0.000% | 60.363% | +60.363 | 0→34 | +0.142 | 24000→9479 | −60.504 |
| `BROKEN` | 52.192% | 76.325% | +24.133 | 0→38 | +0.158 | 11474→5644 | −24.292 |
| `MISAL` | 30.817% | 66.858% | +36.042 | 0→388 | +1.617 | 16604→7566 | −37.658 |
| `UNBAL` | 18.075% | 28.058% | +9.983 | 7→52 | +0.188 | 19655→17214 | −10.171 |
| `H`（正常参照） | 12.225% | 83.904% | +71.679 | — | — | — | — |

* **补充说明：** 全故障漏报 `615→2008`、类型混淆 `83126→40345`、正常误报 `21066→3863`；`CC/CW/WC/WW` 为 `32270/6923/65514/39293`；WW中类型混淆→漏报1913次、漏报→类型混淆6次。11/60方向×故障类负均值（含 `BROKEN` `30→5/10/20` 分别 `−44.75/−72.25/−50.00 pp`，`UNBAL` `20→5/30→5` 分别 `−67.10/−50.05 pp`，`BF` `20→30` `−11.30 pp`，`MISAL` `10→30` `−0.70 pp`）及 `221/300` 任务内异号收益（其中211任务整体故障Recall仍提高）与全局类均值分别解释。

**E4配对后果与来源补充。** 漏报新增/修复1969/576，类型混淆新增/修复6819/49600；错误种类转换与正确性修复分开。11个负方向×故障类均值包括BF五项、BROKEN三项、MISAL一项、UNBAL两项，H不计入60的分母。

主矩阵仅含stream_seed=20261128，前期另外四个顺序独立解释；单模型Balanced的78%不作为多模型基准。每类24000是重复模型—窗口评价，五故障全局FN增加、FC减少与条件性Recall损害并存。

**SCARA 制表基准。** 下表为 12 方向等权平均的 Recall（%）。E1 为冻结评价，E2/E3-4 为逐记录 Tent-BN1d，E4 为主随机混合流。

| 模型与协议 | 花键卡滞 | 螺旋卡滞 | 正常 | 缺滚珠 | Macro-All |
|---|---:|---:|---:|---:|---:|
| 电信号 Frozen |42.03|24.69|69.75|32.97|42.36|
| 振动 Frozen |80.39|68.58|30.34|76.83|64.04|
| 融合 Frozen |62.78|26.54|65.72|56.05|52.77|
| 电信号逐记录 Tent |21.84|32.26|32.06|22.13|27.07|
| 振动逐记录 Tent |25.95|21.61|14.80|36.25|24.65|
| 融合逐记录 Tent |22.95|22.16|20.69|30.69|24.12|
| 融合混合流 Tent |85.15|56.16|97.13|100.00|84.61|

仅对三个故障类计算 Macro-Faults，逐记录适应前后依次为电信号 33.23→25.41%、振动 75.27→27.94%、融合 48.46→25.27%。每种模型配置×协议共 60,000 次配对预测，其中故障 45,000 次、正常 15,000 次。Fold、Seed 及方向间重复评价不增加物理采集数。SCARA 融合 hidden128，HUST 融合 hidden89，跨数据集比较需保留容量差异。

### A.4 仓库证据、公开复核与本地入口

**交付范围。** 实验已完成、大纲已收录结果、Git 已交付运行入口是三件不同的事。以下区分 clone 后可打开的材料和仍依赖本机资产的复核入口；成稿时再替换为正式文献引用或补充材料索引。历史审查档案及其 SHA 清单保持原样。

**仓库内可访问。**

- [HUST E1 配置](../../src/S02_Configs/hust_e1_v0_1.json)、[模型实现](../../src/S01_Package/hust_e1_models.py)、[指标实现](../../src/S01_Package/hust_e1_evaluation.py)：本 PR 已跟踪的配置与实现；本机另有未提交的实现增量，不能据此声称完整正式运行栈已交付。
- [SCARA 历史协议 v0.2](../experiments/S02_SCARA_E1/E1_protocol_v0.2.md)、[v0.3](../experiments/S02_SCARA_E1/E1_protocol_v0.3.md)：历史 A/C 路线，不等同于本轮 B1 Fusion50 的全套执行代码。
- [SCARA 公开聚合计数](../experiments/S02_SCARA_E1/Fusion50_B1_0to3_Seed42_FiveFold_Test_20261201/public_summary.json)、[独立汇总校验入口](../experiments/S02_SCARA_E1/Fusion50_B1_0to3_Seed42_FiveFold_Test_20261201/verify_summary.py)：按方向×训练 Seed 提供三模态正确数、源域 OOF、E2 配对转移及 E4 流敏感性计数。仅依赖 Python 标准库，可复核 52.77%、24.12%、84.61%、12/11 方向计数及 E2 错误后果，不包含原数组、逐窗预测、标准化参数或检查点。

从仓库根目录运行：

```bash
python -B paper/experiments/S02_SCARA_E1/Fusion50_B1_0to3_Seed42_FiveFold_Test_20261201/verify_summary.py
```

此入口验证公开聚合计数及其算术一致性，不代替从原始信号重跑实验或独立核验标签。正式统计仅使用训练 Seed 0～4；目录沿用先导名称，Seed 42 的五个模型不进入正式结果。

**本地复核入口（未随本 PR 交付）。** 以下代码路径用于定位已有本机材料，不是 clone 后可打开的链接。

- HUST 冻结结果：`paper/experiments/S02_HUST_E1/E1_v0.1_frozen_results.md`、`paper/experiments/S02_HUST_E2/E2_frozen_results.md`、`paper/experiments/S02_HUST_E3/E3_v0.1_diagnostic_results.md`、`paper/experiments/S02_HUST_E3/E3-4_frozen_results.md`。分别登记 E1 的 900 配对、E2 协议、E3 辅助诊断及 E3-4 对照；精确值以各文件登记的正式 CSV 为准。
- HUST E4 外部结果根目录记为 `<HUST_RUN_ROOT>/E4_MixedClass_Pilot/P2_Random_AllDirections/`，其中 `audit_report.md`、`global_metric_summary.csv`、`table_B_global_class_recall_and_change_counts.csv`、`table_B_direction_class_recall.csv`、`table_B_model_target_class_pairs.csv`、`scoring/metrics.csv`、`scoring/confusion_matrices.csv`、`table_D_global_class_error_consequences.csv` 是本地复核入口。它们包含 290/300 故障宏 Recall 改善及类别后果；`<HUST_RUN_ROOT>` 是本机外部结果位置的占位符，不是仓库路径。
- HUST E2–E4 运行代码（包括 `src/S01_Package/hust_e2_adaptation.py`）与上述结果未纳入本 PR，不能据大纲中的数字推断其已发布。
- SCARA 同目录中的 `run_suite.py`、`run_test.py`、`run_e2.py`、`scara_full_results.sqlite3` 和五个先导 `best.pt` 仅在本机。现有 `run_suite.py:summarize` 可从本地结果复算；CLI 还依赖本地数组检查、模型代码及 NumPy/PyTorch 环境，不是本次公开校验入口。此次只读复算使用 SQLite `mode=ro` 和既有评分标签，未训练或推理。完整重跑仍需这些运行依赖、合法数据及源检查点。

- 轮轨 E5 的本机复核入口为 `src/S03_Scripts/rail_e5_pilot.py`、20 组运行目录下的 `paired_predictions.npz` 与汇总 `multiseed_results.json`。本次大纲仅收录设置与聚合结果，不发布原始 MAT、运行脚本、逐窗预测或检查点。

**外部文献。** [AdaPGC-plus固定原文v1](https://arxiv.org/html/2611.03232v1)、[TTSA正式题录](https://proceedings.mlr.press/v267/chen25ch.html)、[DiagConTA DOI](https://doi.org/10.1109/TII.2026.3691586)、[PHMT固定代码](https://github.com/Bojian-Chen/PHMT/tree/48541657ba8a68e1d8c7dc22c3278cdfd92d3128)：对应的方法原文、正式题录及固定版本代码。

### A.5 稿件写作与引用规范

1. **文献引用与学术归因规范：**
   * 正文排版时，所有本地路径或内部档案标记须替换为正式文献引用或补充材料索引，不将目录结构、执行日志或工程流程包装为科学贡献。
   * 所有外部文献的出版年份、会议/期刊名称、页码及 DOI 须在核对原 PDF 与正式题录后填入，不推测或补造题录信息；论文原文与固定开源代码之间的公式或实现差异须分别引用说明。
   * 候选方法与评价体系（`C1`、`C2`）在完成公平对照与独立验证前保持待验证表述，不预填预期成绩；标准条件概率恒等式（如 $1 - r = FN + FC$）仅作分析分解工具，不包装为原创定理。
2. **数值与指标呈现口径：**
   * 数学公式中的比率统一使用 $[0,1]$ 比例表示，结果表格中的比率统一为百分数（`%`），差值统一为百分点（`pp`）。
   * 配对差值直接沿用正式统计文件的配对计算结果，不由四舍五入后的显示均值重新相减；缺分母类别保持未定义（`NA`），不填零。
   * 严格区分不同口径指标：目标端模态差值 $\delta_{c,V,A}(\mathbf d_t)$ 与跨工况变化 $\Gamma_{c,V,A}$ 分开；`Tent − BN` 批次增量与 `Tent − Frozen` 总体转移分开；`Pooled RMS`（$\sqrt{\operatorname{mean}(\mathrm{batchRMS}^2)}$）不替换为批次 RMS 的算术均值。
3. **归因与外推边界规范：**
   * 物理模态（$m$）、网络配置（$q$）与适应方法（$a$）严格区分；独立单模态诊断器的表现差异与 `VA` 融合内部编码分支的边际贡献分开，不将配置比较直接推导为物理模态因果贡献。
   * 重复模型—窗口评价次数（如 144,000 次）、内部 Block 划分、Fold/Seed 组合及随机流重排均反映计算与协议敏感性，不表述为独立物理采集样本量；训练 Seed（`0–4`）样本标准差不作为跨设备物理置信区间。
   * Protocol A 与 Protocol B 同时改变样本组成、排列顺序及记录间状态重置，当前对比仅陈述协议相关性，不作单因素归因，亦不将受控 HUST 结果外推至所有多模态组合或跨设备泛化。

### A.6 待补事项、证据边界与实验说明

#### A.6.1 待补齐事项与未验证边界

1. **方法核心定义（`C1`，待验证）：** 确定类别条件证据的维度与估计器、适应动作映射 $\mathscr U_\psi$、优化目标、更新参数集合、触发条件及计算复杂度；明确相对 AdaPGC 等方法的非等价增量（对应 `Fig. 10`、`Table 11`）。
2. **评价独立价值（`C2`，待验证）：** 明确超出常规逐类指标的评价目标、决策价值与独立有效性验证方案。
3. **公平近邻与候选方法实验：** AdaPGC、AdaPGC-plus、DASP 等在统一骨干、权限与预算下的公平移植与运行尚待完成（`Table 10B`）；候选新方法主对比、必要性消融及独立采集/跨设备验证均待执行。
4. **既有实验细节补全：** HUST E3-4 逐类正式 `FN/FC` 及配对变化表、引用槽位的原文段落定位仍待补齐；SCARA E2 的配对错误聚合来源见 A.4。冻结源 BN 统计下的纯参数 TTA 尚未执行。
5. **数据与验证范围：** HUSTmotor 有 24 条记录、1,920 个唯一窗口。SCARA 本轮使用第 1 批 50 窗融合数组，16 条类别×负载记录共 800 个窗口。历史 A/C 准入记录与本轮协议分别保留。振动序列存在循环补齐，源域 OOF 仅反映记录内留出表现。电振按数组索引配对，采样点物理同步尚未核实。
6. **未锁定机制与待检验解释：** Gaussian、Gate、Prototype、动态融合、保守更新及阈值/回退均为候选。工况信息允许但不强制使用；HUST 的 `set_frequency_hz` 已知，不要求实时估计转速。共同模态失准、伪类别污染及短 Episode（HUST 80 窗、SCARA 50 窗）的致因仍待独立检验。

#### A.6.2 实验复用、执行契约与统计说明

1. **已冻结资产复用：** HUST E3-2 与 E3-3 共用 20 个对角 Fold/Seed `VA` 模型（每源 $f=s+1$ 的五组合）及 360 个基础 Episode；E3-4 的 `VA` 项复用 E2 结果。HUST E4 正式矩阵包含 275 个新增完整任务及 25 个 `5→10 Hz` 主流复用任务。SCARA E3-4 的 Fusion 项也复用对应 E2，不作为独立重复实验。
2. **预测与更新顺序：** 两数据集均在当前批更新前固定该批预测，末批仅预测。HUST 执行契约为 `Predict → 原子 Save → 读回 Verify → Adapt`，保存或核验失败时不更新；SCARA 在内存固定预测后更新，再以唯一任务键写入紧凑 SQLite，不能声称采用同一逐批落盘过程。
3. **状态恢复范围：** Protocol A 每条记录独立恢复；Protocol B 在完整目标流边界恢复（HUST 480 窗、SCARA 200 窗），预算区块之间不重置。恢复覆盖模型参数、BN 属性、优化器、随机及其他方法状态，任务间独立初始化。
4. **历史中断尝试：** HUST E4 四个旧中断尝试不计入正式评分，其恢复证明仍未知；获批全新重启并完整完成的任务才纳入正式矩阵。
5. **统计解释：** 未进行窗口 bootstrap 或事后显著性推断。当前观察不分离 Batch 组成、窗口顺序、记录间状态重置及模态可靠性的单一因果作用。
