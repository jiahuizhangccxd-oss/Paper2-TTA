# Paper2-TTA：二级大纲与段落意群蓝图（V1.3.1）

* **Candidate Title:** Fault-Type-Specific Modality Heterogeneity and Adaptation Harm in Multimodal Test-Time Adaptation for Industrial Fault Diagnosis
* **中文对应题目：** 面向工业故障诊断的多模态测试时适应：故障类型相关的模态异质性与适应损害分析及应对
* **研究定位：** 面向固定源工况到固定目标工况迁移的工业旋转机械多模态（振动与声学）故障诊断测试时适应（Test-Time Adaptation, TTA）论文蓝图。
* **执行边界：** 本文件仅提供论文结构、段落主题句、意群推演、数学形式化定义与证据边界对照，不替代正式正文，不包含未执行的实验结论或未经验证的方法优势声明。

---

## 0. Scientific Mainline, Abstract Blueprint & Contributions

### 0.1 Single Scientific Mainline（单一科学主线）
$$\text{Problem} \rightarrow \text{Setting} \rightarrow \text{Gap} \rightarrow \text{Hypothesis} \rightarrow \text{Method} \rightarrow \text{Theory/Protocol} \rightarrow \text{Experiment} \rightarrow \text{Claim}$$

* **核心科学主张（候选）：** 在当前受控 HUST 记录范围内，工况变化伴随故障类型相关的相对模态诊断表现差异，统一的无标签测试时适应策略在改善部分故障类别的同时，可能在另一些故障类别上诱发严重负迁移（体现为故障漏报或故障类型混淆）。为此，本文围绕无目标真实标签与单类别记录 Episode 约束，探索一种利用**类别条件多模态判别证据**指导适应决策的多模态 TTA 方法，检验是否能够相对冻结融合及现有策略改善平均故障诊断表现并降低类别级损害；有效性仍是待验证假说。
* **核心实证基础与边界：**
  * **已有受控描述性证据（HUSTmotor 协议内）：** E1 显示 72 个“类别 $\times$ 有向工况”单元中有 11 个在五 Seed 均值层面发生振动/声学诊断排序反转，VA 模型在 42/72 单元 Recall 为 0，且 900/900 目标配对 Macro Recall 低于对应 Source Holdout；E2 与 E3-4 显示 `Tent-BN1d` 在 `VIB`、`ACOUSTIC` 与 `VA` 三种配置下的故障 Macro Recall 分别较 `Frozen` 下降 `11.364167`、`8.334167` 与 `11.449167 pp`，且不同故障类型呈现出明显分化（`BF` 与 `BROKEN` 大幅受损，`MISAL` 在模型配置间出现改善/损害方向冲突，`UNBAL` 三配置均下降但损害幅度不同，`BOW` 获得正向改善）；E3-1 揭示逐窗口转移中新增错误（`CW = 30,690`）与修复错误（`WC = 17,449`）并存；E3-2 与 E3-3 描述了分支及融合层面的统计偏移与干预敏感性；二者复用同一批20个模型，属于辅助诊断，不构成独立确认或核心机制证明。
  * **尚未锁定的研究部分：** 候选方法（`C1`）的具体类别条件证据公式、适应动作映射、优化目标，以及在统一协议下相对 AdaPGC / AdaPGC-plus 等最近邻方法的公平对比与独立设备验证均处于待完成状态，不预先宣称方法有效性或跨设备普适性。

### 0.2 Abstract Blueprint（四句式摘要结构蓝图）
1. **背景与痛点（面向大同行）：** 在工业旋转机械多模态故障诊断中，运行工况变化会改变振动与声学信号的诊断表现；当目标域缺乏真实标签时，统一的无标签测试时适应方法可能在提升部分类别的同时损害另一些类别，甚至引发故障漏报或类型混淆。
2. **问题与思路（直指差异）：** 本文在 HUSTmotor 六类闭集工况迁移设定下，从**故障类型相关的跨模态表现分化**、**适应引发的类别级风险变化**以及**漏报与故障间混淆的具体后果**三个层面系统刻画多模态适应行为，并探索在单类别记录 Episode 约束下利用无标签类别条件判别证据指导适应决策的方法框架。
3. **实证发现与边界（审稿人可核查）：** 基于受控 HUST 实验，跨模态诊断表现随故障类型与工况方向呈现明显异质性（E1）；统一 `Tent-BN1d` 虽在部分类别或迁移方向带来改善，但整体故障召回率仍低于冻结模型（E2、E3-4），且逐窗口预测转移中新增错误与修复错误高度不均（E3-1），分支统计偏移与受控 BN 层级干预进一步反映了统计路径与层级上下文敏感性（E3-2、E3-3）。
4. **后续验证与价值：** 明确与 AdaPGC / AdaPGC-plus 等既有可靠性感知多模态 TTA 方法的实质边界，围绕无标签类别条件证据向适应动作的转化建立公平对照与消融验证准则，为降低工业多模态 TTA 中的类别级负迁移提供可验证路径。

### 0.3 Contributions（两项候选贡献与三层论证结构）

1. **C1 — Condition-Aware Class-Wise Modality Adaptation：** 方法创新候选。研究“无标签类别条件判别证据 → 适应决策 → 受控更新”；独立创新性尚未成立，须相对 AdaPGC / AdaPGC-plus 等最近邻证明可测量、非等价的机制差异与独立增量。持久类别 Gate、动态融合与保守更新均不是已经确定的贡献或最终实现。
2. **C2 — Class-wise Adaptation Evaluation under Natural Operating-condition Changes：** 评价与有效性边界候选。研究自然工况变化下类别级收益、损害及错误后果的评价目标和决策价值；仅增加逐类 Recall、混淆矩阵或风险统计不足以确立新评价方法，独立价值仍待核验。

**论证结构：** Modality Heterogeneity → Adaptation Harm → Error Consequences。三层分别回答“相对诊断表现怎样变化”“适应改善或损害哪些类”“错误变成了漏报还是故障混淆”；它们组织证据，不构成三项已成立的贡献。E1支持当前记录内的描述性异质性，E2/E3-4支持已测配置的适应结果，E3-1至E3-3提供辅助诊断；C1/C2仍需后续验证。

### 0.4 Notation Contract（全文符号、维度与范围）

率在公式中使用比例；表中率为百分数、差值为百分点（pp）。除非明确写出源端 OOF，以下风险与混淆量指目标评价；省略的 $d_s,d_t,f,s$ 索引始终受相同配对与汇总合同约束。

| 符号 | 含义 | 维度 / 范围与约束 |
|---|---|---|
| $m$；$q$；$a$ | 物理模态；独立训练的模型配置；评价方法 | $m\in\{V,A\}$；$q\in\{\mathrm{VIB},\mathrm{ACOUSTIC},\mathrm{VA}\}$；$a\in\mathcal A$，当前参照为 Frozen、BN-stat-only、Tent-BN1d，候选方法尚未定义 |
| $d_s,d_t,\mathcal D,\mathcal T$ | 源/目标设定频率及有向迁移集合 | $\mathcal D=\{5,10,20,30\}$ Hz，$d_s\ne d_t$；$\lvert\mathcal T\rvert=12$；不是实测轴转速 |
| $\mathcal C,\mathcal C_F,\mathcal C_H$；$c,j$ | 闭集标签及真实/预测类 | 六类；故障集五类；$\mathcal C_H=\{H\}$；$c,j\in\mathcal C$ |
| $f,s$ | Fold、Seed | $f\in\{1,\ldots,5\}$；$s\in\{0,\ldots,4\}$；不是独立物理重复 |
| $\rho,i,k,\mathcal B_{\rho,k}$ | Recording、窗口、批序号及批集合 | 每记录80窗，$i=1,\ldots,80$；$k=1,\ldots,5$，每批16窗；$\rho$不用作Recall |
| $B,L,X^V,X^A$ | 批量、窗长和配对输入 | $B=16,L=2048$；$X^V\in\mathbb R^{B\times3\times L}$；$X^A\in\mathbb R^{B\times1\times L}$ |
| $H_V,H_A,H_{VA}$ | VA模型两个分支及特征维拼接 | $B\times512$、$B\times512$、$B\times1024$；不等同于独立单模态模型的内部特征 |
| $W_{VA},b_{VA},Z,p$ | 线性头、Logits、softmax概率 | $W_{VA}\in\mathbb R^{6\times1024}$，$b_{VA}\in\mathbb R^6$；$Z,p\in\mathbb R^{B\times6}$，$p_{ic}\in[0,1],\sum_cp_{ic}=1$ |
| $\theta_0,\phi,S_{\rho,k},o,u^{\mathrm{rng}}$ | 源模型、可适应参数、状态、优化器及随机状态 | 状态 $S=(\theta,\phi,o,u^{\mathrm{rng}})$；$\phi$是模型参数的可更新子集，非第二份独立模型 |
| $\kappa,N_{\kappa,c},S_{\kappa,c},Q_{\kappa,c}$ | 文献表示索引与Gaussian软充分统计 | $\kappa\in\{V,A,F\}$，F表示融合；N为标量、S为特征向量、Q维度按原方法协方差参数化，非新方法定义 |
| $\nu_{\rho,k}$ | 当前批各有效BN层的均值与方差 | 每层两个通道向量；区别于可持久更新的affine参数 |
| $\gamma_\ell,\beta_\ell$；$\omega_{ic}$ | BN仿射参数；文献软类别责任度 | BN层向量长为通道数；$\omega\in[0,1]^{B\times6}$；责任度不用$\gamma$，避免冲突 |
| $r_m(c,d;d_s,f,s)$；$\delta_c,\Gamma_c$ | 冻结单模态Recall、V−A及其目标减源变化 | Recall $[0,1]$；$\delta\in[-1,1]$；$\Gamma\in[-2,2]$；固定源训练身份 |
| $\Pi_{q,a},r_{q,a,c},e_{q,a,c}$ | 行条件混淆率、Recall、错误率 | $\Pi\in[0,1]^{6\times6}$、行和为1；$r=\Pi(c,c)$，$e=1-r$ |
| $G_{q,a,c},\Delta e_{q,a,c}$ | Recall增益、错误率变化 | 新方法减同模型自身Frozen；均在$[-1,1]$，$\Delta e=-G$ |
| $FN_{q,a,c},FC_{q,a,c}$ | 故障漏报条件率、其他故障类型混淆条件率 | 仅$c\in\mathcal C_F$；同以该真实故障类为分母；二者为率而非原始计数 |
| $MR_F,MR_{\mathrm{All}},FMR,FAR$ | 五故障宏Recall、六类宏Recall、漏报率、误报率 | 均在$[0,1]$；FMR以真实故障为分母，FAR以真实H为分母 |
| $CC,CW,WC,WW,\mathrm{NetCorrect}$ | 两方法配对正确性转移计数、净正确数 | C/W表示参照与新方法的正确/错误；$\mathrm{NetCorrect}=WC-CW$，不是FN/FC分解 |
| $\mu_B,v_B,\mu_S,v_S,z_\mu,r^{\mathrm{var}}$ | 批/源BN输入均值与方差、标准化均值偏移、方差比 | 每层通道向量；$z_\mu=(\mu_B-\mu_S)/\sqrt{v_S+\epsilon}$，$r^{\mathrm{var}}=(v_B+\epsilon)/(v_S+\epsilon)>0$；档案的$\ln r$指此方差比 |
| $E_m(c,x,d),\pi,u_{\rho,k}$ | 候选类别条件证据、决策映射及动作 | 证据维度、动作空间与更新集合均[待补]；$u_{\rho,k}$不用$a$，区别于方法索引；随机状态另写$u^{\mathrm{rng}}$ |
| $G_{\mathrm{macro}},H_{\max},[v]_+$ | 平均故障增益、最大正向类别损害、正部 | $[-1,1]$、$[0,1]$、$\max(v,0)$；仅供离线研究评价，不是在线标签损失 |


---

## 1. Introduction（引言意群蓝图）

### 1.1 Operating-Condition Shifts and Class-Wise Heterogeneity in Industrial Multimodal Diagnosis
* **[P1] 工况变化与跨工况多模态诊断的现实挑战**
  * **Topic Sentence：** 工业旋转机械在不同运行工况下采集的振动与声学信号存在分布偏移，使单一源工况训练的多模态故障诊断模型在跨工况部署时面临性能退化风险。
  * **Micro-Logic：** 运行工况变化改变机械激励与声振传播特性 $\rightarrow$ 振动与声学传感器提供互补但非平稳的状态观测 $\rightarrow$ 源域训练的固定模型在目标工况下易出现泛化下降 $\rightarrow$ 需研究无标签目标工况下的多模态测试时适应。
  * **Hard Anchors：** HUST：XYZ振动、Sound声学、5/10/20/30 Hz、六类24记录；Table 1。[Cite: HUSTmotor官方README与详细说明/物理采集与工况定义]。
  * **Transition：** 工况迁移提出适应需求，但首先要判断不同类别是否面临同样的跨模态变化。

* **[P2] 故障类型相关的跨模态诊断表现异质性**
  * **Topic Sentence：** 工况变化下的跨模态诊断表现不能简单概括为振动或声学某一模态全局占优，因为不同故障类型对两种模态的相对诊断表现及跨工况变化方向存在明显分化。
  * **Micro-Logic：** 总体平均指标会掩盖不同故障类别之间的性能差异 $\rightarrow$ E1 分别评估单模态与联合模型在各故障类型上的诊断召回率 $\rightarrow$ 在 72 个“类别 $\times$ 有向工况”单元中发现 11 个五 Seed 均值层面的 VIB/ACOUSTIC 排序反转，且联合模型在 42/72 单元出现零召回 $\rightarrow$ 表明跨模态表现具有强烈的故障类型与工况方向依赖性。
  * **Hard Anchors：** E1：11/72反转、VA零Recall 42/72、900/900配对；Fig. 3、Table 3。[Cite: E1冻结结果/描述性异质性与统计单位]。
  * **Transition：** 冻结状态的类别差异引出第二个问题：统一适应是否对所有类别都有益。

* **[P3] 统一无标签适应的类别级收益与损害分化**
  * **Topic Sentence：** 即使在测试阶段振动与声学传感器均完整可用，统一的无标签测试时适应策略也可能在改善少数故障类型的同时，对其他故障类型造成严重诊断损害。
  * **Micro-Logic：** 常规 TTA（如 `Tent-BN1d`）通过最小化目标批次预测熵更新归一化参数 $\rightarrow$ 预测分布尖锐化并不保证真实故障类别识别率同步提升 $\rightarrow$ E2 与 E3-4 显示 `Tent-BN1d` 虽改善了 `BOW` 等类别，却在 `BF` 与 `BROKEN` 等关键故障上导致大幅召回率下降，并使整体故障 Macro Recall 低于冻结模型 $\rightarrow$ 进一步区分故障漏报（误判为正常）与故障类型混淆具有直接工程意义。
  * **Hard Anchors：** E2 VA Frozen 30.215833%、Tent 18.766667%、正式差值−11.449167 pp；E3-4逐类结果；Fig. 5、Table 4、Table 8。[Cite: Tent/熵更新机制]。
  * **Transition：** 理解这些损害需要先承认现有方法已经覆盖了哪些可靠性与选择机制。

### 1.2 Boundaries of Existing Multimodal TTA and Remaining Research Gap
* **[P4] 现有多模态 TTA 的机制覆盖边界**
  * **Topic Sentence：** 现有可靠性感知与非对称多模态 TTA 方法已经探索了类别条件统计建模、跨模态预测散度比较及模态选择性更新，因此不能将常规类别分布估计或简单模态门控视为尚未解决的空白。
  * **Micro-Logic：** AdaPGC已有类别条件Gaussian、软责任度及跨模态可靠性比较与非对称纠偏 $\rightarrow$ AdaPGC-plus扩展到单模态—融合表示的类条件联合Gaussian，在缺失模态时条件估计融合表示 $\rightarrow$ DASP、TTSA、SuMi已有非对称更新、路由或样本选择机制 $\rightarrow$ 这些是最近邻已有基础，不能声称现有工作完全缺少类别条件建模，也不能预断它们无法解决当前问题。
  * **Hard Anchors：** [Cite: AdaPGC/类条件Gaussian、软责任度与非对称纠偏]；[Cite: AdaPGC-plus/单模态—融合类条件联合Gaussian]；[Cite: DASP、TTSA、SuMi/各自非对称或选择机制]。出版年份、会议与DOI仅按已核验题录录入。
  * **Transition：** 最近邻已有类别条件建模，因此缺口必须落在当前协议中的证据到动作及独立增量。

* **[P5] 剩余科学缺口：从静态可靠性评估到面向错误后果的类别条件适应决策**
  * **Topic Sentence：** 本文不将“类别条件模态可靠性”本身包装为新概念，而是聚焦于自然工况变化与单类别记录约束下，如何利用无标签类别条件判别证据指导具体适应动作以抑制类别级负迁移。
  * **Micro-Logic：** E1 与 E3-4 表明冻结状态下的单模态优势（如 `BF` 上振动领先声学 `17.317 pp`）并不能保证适应后免于受损（`VA` 仍下降 `26.404 pp`），且不同模型配置在 `MISAL` 上出现适应方向冲突，在 `UNBAL` 上表现出不同损害幅度 $\rightarrow$ 现有可靠性信号能否有效预测并规避此类类别级漏报与混淆仍需公平验证 $\rightarrow$ 研究问题自然收敛于“无标签类别条件证据 $\rightarrow$ 适应决策 $\rightarrow$ 类别级风险控制”。
  * **Hard Anchors：** BF冻结V−A +17.317 pp与VA适应Recall −26.404 pp属于不同模型比较；E3-4 MISAL/UNBAL配置差异；Table 8、Table 9。它们提供问题动机，不证明因果联系或最近邻失效。
  * **Transition：** 据此将问题分成可分别检验的RQ1、RQ2和RQ3。

### 1.3 Research Questions and Summary of Contributions
* **[P6] 三个递进研究问题与贡献定位**
  * **Topic Sentence：** 本文以三个递进研究问题组织现有证据，并将方法与评价贡献分别保留为C1、C2两项待验证候选。
  * **Micro-Logic：** **RQ1（模态异质性）：** 当前受控HUST记录中，不同故障类型的振动与声学诊断表现如何随工况方向变化？ $\rightarrow$ **RQ2（适应损害与错误后果）：** 指定无标签TTA对哪些类产生收益或损害，新增错误与修复错误如何分布，其漏报与故障间混淆怎样变化？ $\rightarrow$ **RQ3（证据驱动的适应决策）：** 无目标标签与单类别记录Episode下，类别条件证据能否支持有效适应动作？ $\rightarrow$ 三层论证支撑C1/C2的后续检验，不将研究问题或分析层次直接登记为正式贡献；E3-4逐类FN/FC仍待补。
  * **Hard Anchors：** RQ1/RQ2/RQ3对应三层论证；C1/C2名称及候选状态以§0.3和§8.1为准；Fig. 1。[待补: 方法独立增量和评价决策价值]。
  * **Transition：** 下一节逐一明确构成比较起点的已有机制。

---

## 2. Related Work（相关工作意群蓝图）

### 2.1 Entropy-Minimization Test-Time Adaptation
* **[P7] 基于预测熵最小化的基础 TTA 及其局限**
  * **Topic Sentence：** 以 Tent 为代表的测试时适应方法通过最小化目标批次预测熵在线更新归一化层仿射参数，但熵下降并不等价于真实分类风险降低。
  * **Micro-Logic：** 源模型在目标分布下可能出现预测偏差 $\rightarrow$ Tent对六类概率优化 $\mathcal L_{\mathrm{ent}}=-(1/B)\sum_{i=1}^{B}\sum_{c\in\mathcal C}p_{ic}\log p_{ic}$，更新BN仿射参数$\gamma_\ell,\beta_\ell$ $\rightarrow$ 当前Tent-BN1d同时以当前批统计前向，熵降低不保证真实分类风险降低，可能强化错误预测 $\rightarrow$ 用类别风险和正确性转移评价；冻结源BN统计的纯参数TTA尚未执行，不能由Frozen→Tent归因得出。
  * **Hard Anchors：** [Cite: Tent/目标熵最小化、BN affine与目标统计路径]；当前Tent-style BN1d的Adam及时序见Table 1、Fig. 4，不称官方代码逐行复现。
  * **Transition：** 多模态可靠性方法进一步利用跨模态信息，不能简化成单模态Tent。

### 2.2 Reliability-Aware and Asymmetric Multimodal TTA
* **[P8] 类别条件统计与跨模态可靠性纠偏（AdaPGC 与 AdaPGC-plus）**
  * **Topic Sentence：** AdaPGC 与 AdaPGC-plus 通过维护类别条件高斯分布及跨模态预测散度实现模态可靠性校准与缺失表示恢复，确立了类别条件多模态 TTA 的代表性基线。
  * **Micro-Logic：** AdaPGC对单模态及融合表示维护类别条件Gaussian的软充分统计$(N_{\kappa,c},S_{\kappa,c},Q_{\kappa,c})$（$\kappa$为单模态或融合表示索引）与软责任度$\omega_{i,c}$，比较单模态与融合预测的对称KL散度，利用可靠侧stop-gradient实施非对称纠偏 $\rightarrow$ AdaPGC-plus以单模态表示和融合表示组成类条件联合Gaussian，利用完整模态目标实例在线配对统计，缺失时条件推断融合表示；plus是扩展版/仓库区分名，不另赋予未核验出版身份 $\rightarrow$ 当前完整双模态、单类别记录及严格重置协议需公平核对访问权限和状态使用，新增动作是否非等价尚待证明。
  * **Hard Anchors：** [Cite: AdaPGC/原文§4.2–4.3、N/S/Q与可靠侧对齐]；[Cite: AdaPGC-plus/arXiv:2611.03232v1 §IV-B Eq.17与§IV-C]；Table 9A。
  * **Transition：** 除类条件统计外，选择性更新和样本机制也是必须对照的已有路径。

* **[P9] 非对称更新与模态选择性适应（DASP、TTSA、SuMi）**
  * **Topic Sentence：** DASP、TTSA 和 SuMi 分别从稳定性与可塑性解耦、模态路由及噪声样本筛选角度缓解跨模态适应失衡，进一步界定了模态级选择机制的研究边界。
  * **Micro-Logic：** DASP利用特征相关性冗余诊断及稳定/可塑性适配器进行非对称更新；具体冗余公式的论文与固定代码实现差异须分别注明 $\rightarrow$ TTSA针对单模态分布偏移使用模态适配器与路由选择，不自动覆盖两模态同时退化 $\rightarrow$ SuMi结合IQR smoothing、单模态辅助低熵样本选择与互信息共享 $\rightarrow$ 类别条件证据到动作的新增价值必须与这些机制比较，不能以已有模态保护或路由本身宣称创新。
  * **Hard Anchors：** [Cite: DASP/冗余诊断与稳定/可塑适配器，公式与代码差异待明确引用]；[Cite: TTSA/单模态分布偏移下路由]；[Cite: SuMi/IQR、样本筛选与互信息]；Table 9A。
  * **Transition：** 模态缺失和持续多域方法还涉及不同信息权限，需单独比较协议。

### 2.3 Missing-Modality TTA and Dynamic Industrial Fault Diagnosis
* **[P10] 模态缺失 TTA 与动态工况工业适应的协议差异**
  * **Topic Sentence：** MiDl的模态缺失与完整实例更新权限、DiagConTA的连续多域访问，与当前完整双模态记录级重置协议存在需要公平核对的差异。
  * **Micro-Logic：** MiDl（末字母为小写l，Mutual information with self-Distillation）以互信息和自蒸馏应对模态缺失，论文以完整模态实例提供更新机会；当前两种物理模态均完整输入 $\rightarrow$ DiagConTA包含伪标签筛选、随机恢复及原型引导对齐，其域级访问与多epoch适应区别于本研究五批先预测后更新；不能将域级归一化等同逐样本Online TTA $\rightarrow$ 固定PHMT实现存在需要区分的训练、目标标签模型选择与离线评分权限，论文全部结果与该版本对应关系尚未完全核实，不能宣称它已满足严格隔离或整篇结果无效。Table 9A按任务、源统计、目标访问、时序和重置比较，性能列仍待补。
  * **Hard Anchors：** [Cite: MiDl/互信息、自蒸馏及完整实例更新权限]；[Cite: DiagConTA/CTTA、原型对齐与域级访问，DOI 10.1109/TII.2026.3691586]；PHMT固定代码48541657ba8a68e1d8c7dc22c3278cdfd92d3128；Table 9A。
  * **Transition：** 这些差异要求在方法之前定义当前任务、访问权限及统计对象。

---

## 3. Problem Formulation（问题形式化意群蓝图）

### 3.1 Closed-Set Multimodal Diagnosis under Operating-Condition Shifts
* **[P11] 跨工况双模态故障诊断与单源测试时适应定义**
  * **Topic Sentence：** 本文研究六类闭集工业故障诊断场景下，将单一源工况训练的多模态模型无标签适应到其他目标运行工况的测试时适应问题。
  * **Micro-Logic：** 设单窗配对观测$(x^V,x^A,Y)\sim P_d$，其中$x^V\in\mathbb R^{3\times L}$、$x^A\in\mathbb R^{1\times L}$；批张量$X^V\in\mathbb R^{B\times3\times L}$、$X^A\in\mathbb R^{B\times1\times L}$，当前$B=16,L=2048$ $\rightarrow$ $d_s,d_t\in\mathcal D=\{5,10,20,30\}$ Hz、$d_s\ne d_t$，共12个有向方向；频率是$\texttt{set\_frequency\_hz}$，不等于实测轴转速；共享六类闭集$\mathcal C=\{BF,BOW,BROKEN,H,MISAL,UNBAL\}$，五故障集$\mathcal C_F=\mathcal C\setminus\{H\}$ $\rightarrow$ 区分两种物理模态$m\in\{V,A\}$与三种独立训练配置$q\in\{VIB,ACOUSTIC,VA\}$。VA的$H_V=F_V(X^V),H_A=F_A(X^A)\in\mathbb R^{B\times512}$，沿特征维拼接$H_{VA}=[H_V,H_A]\in\mathbb R^{B\times1024}$，$Z_{VA}=H_{VA}W_{VA}^{\top}+\mathbf1_Bb_{VA}^{\top}\in\mathbb R^{B\times6}$，$W_{VA}\in\mathbb R^{6\times1024}$、$b_{VA}\in\mathbb R^6$（Fig. 2）；单模态与VA容量、训练和可更新规模不同，不能把配置差异解释为物理模态的因果贡献。当前是单源、每次固定单目标的闭集单域TTA，各目标独立实验，不是连续多工况CTTA。
  * **Hard Anchors：** 两模态/三配置、六类闭集、12方向、512+512→1024→6；Fig. 2、Table 1；[Cite: HUSTmotor/设定频率和标签]。
  * **Transition：** 输入与输出确定后，还须规定目标记录如何组成Episode并推进状态。

### 3.2 Online Prediction-then-Update Protocol and Data Access Rules
* **[P12] 单类别记录 Episode、在线预测-更新时序与数据隔离协议**
  * **Topic Sentence：** 目标适应以每条记录构成独立重置的计算Episode，遵循先保存预测、后更新及记录间完整恢复源状态的时序；计算重置不等于物理采集独立。
  * **Micro-Logic：** 固定$d_t$下每条记录$\rho\in\mathcal R(d_t)$有80窗、五批$\mathcal B_{\rho,1:5}$、每批16窗，对应单一真实类别$c(\rho)$；真实类别和按类别组织文件的身份线索不提供给适应器，也不假设批内存在多类 $\rightarrow$ 以源模型及空优化器状态初始化$S_{\rho,0}=(\theta_0,\phi_0,o_0,u^{\mathrm{rng}}_0)$，其中$\phi$是$\theta$的可适应子集；第$k$批先保存$\hat P_{\rho,k}=\operatorname{Predict}(\mathcal B_{\rho,k};S_{\rho,k-1},\nu_{\rho,k})$，$\nu$表示该批BN统计，使用更新前affine参数；保存后仅$k=1,2,3,4$更新$S_{\rho,k}=\operatorname{Adapt}(S_{\rho,k-1},\mathcal B_{\rho,k})$，第5批仅预测 $\rightarrow$ 同记录跨批保留状态，记录及目标工况之间恢复源参数、BN属性、随机与适应状态并清空Adam；不得访问目标真实标签、未来批次或离线评分反馈（Fig. 4）。先预测后更新并不表示首批只用源统计：Tent首批已使用当前批BN统计，但尚无先前affine更新。
  * **Hard Anchors：** 80窗、5×16窗、四次更新、末批不更新；BN当前批统计与更新前affine分开；Fig. 4、Table 1；[Cite: E2与E3-4正式预测时序和reset协议]。
  * **Transition：** 时序明确后，三个分析层次才能拥有不混淆的数学对象。

### 3.3 Three-Level Formalization of Heterogeneity, Adaptation Harm, and Error Consequences
* **[P13] 第一层：故障类型相关的跨模态诊断表现异质性**
  * **Topic Sentence：** 通过独立单模态诊断器在各故障类别与工况下的召回率差值及其跨工况变化，操作性地量化振动与声学的相对诊断表现异质性。
  * **Micro-Logic：** 以固定源训练身份的单模态诊断器$g_m^{d_s,f,s}$定义$r_m(c,d;d_s,f,s)=P(g_m^{d_s,f,s}(x^m)=c\mid Y=c,D=d)$，实测采用既有记录的经验Recall，不假定记录内窗口独立同分布 $\rightarrow$ 固定该源身份后，$\delta_c(d)=r_V(c,d)-r_A(c,d)$、$\Gamma_c(d_s,d_t)=\delta_c(d_t)-\delta_c(d_s)$；严格反转为$\mathbb I[\delta_c(d_s)\delta_c(d_t)<0]$，零差不算反转 $\rightarrow$ 源端先作五Fold OOF，目标端先算各Fold Recall再算术平均，每Seed分别计算后汇总五Seed；11/72是五Seed均值层面的反转，非显著性检验。上述量不是模态固有信息量或VA内部边际因果贡献（Fig. 3、Table 3）。
  * **Hard Anchors：** $\delta_c(d)$、$\Gamma_c(d_s,d_t)$、反转指示及OOF/Fold/Seed聚合；Fig. 3、Table 3；[Cite: E1冻结结果/模型条件化的操作性度量]。
  * **Transition：** 相对模态表现变化不同于适应相对Frozen的类别风险变化。

* **[P14] 第二层与第三层：类别级适应风险变化及故障漏报/类型混淆分解**
  * **Topic Sentence：** 通过适应前后的类别错误风险差值衡量适应收益与损害，并进一步将类别错误分解为故障漏报与故障类型混淆以刻画实际诊断后果。
  * **Micro-Logic：** 对$q$及方法$a$定义$\Pi_{q,a}(c,j\mid d_s,d_t,f,s)=P(\hat Y_{q,a}=j\mid Y=c,D=d_t;d_s,f,s)$、$r_{q,a,c}=\Pi_{q,a}(c,c)$、$e_{q,a,c}=1-r_{q,a,c}$，并固定配对身份再省略索引 $\rightarrow$ Recall增益$G_{q,a,c}=r_{q,a,c}-r_{q,\mathrm{Frozen},c}$，错误率变化$\Delta e_{q,a,c}=e_{q,a,c}-e_{q,\mathrm{Frozen},c}=-G_{q,a,c}$；$\Delta e>0$为损害，不能把Recall差值的正号同义用于错误率 $\rightarrow$ **仅对$c\in\mathcal C_F$**定义$FN_{q,a,c}=\Pi_{q,a}(c,H)$、$FC_{q,a,c}=\sum_{j\in\mathcal C_F\setminus\{c\}}\Pi_{q,a}(c,j)$，同以该真实类为分母，故$1-r_{q,a,c}=FN_{q,a,c}+FC_{q,a,c}$且$\Delta e_{q,a,c}=\Delta FN_{q,a,c}+\Delta FC_{q,a,c}$。均衡故障类下$FMR=\frac15\sum_{c\in\mathcal C_F}FN_{q,a,c}$，一般为按真实故障数加权的漏报率；$FAR=1-\Pi_{q,a}(H,H)$，正常H不套用故障FN/FC分解。$1-MR_F=\frac15\sum_c(FN_c+FC_c)$，所以FMR不等于$1-MR_F$；CW/WC表示两方法正确性转移，不等于FN/FC（Table 2、Table 4）。[待补: E3-4逐类正式FN/FC及其配对变化表，本轮不从混淆矩阵新提取或评分]。
  * **Hard Anchors：** $\Delta e=-G$、故障类$1-r=FN+FC$、$\Delta e=\Delta FN+\Delta FC$；Table 2、Table 4、Table 8；[待补: E3-4正式逐类FN/FC]。
  * **Transition：** 风险分解之后，还需说明离线评价目标和物理推断边界。

* **[P15] 多目标研究准则与机械采集层级边界**
  * **Topic Sentence：** 候选方法的离线研究评价同时关注五类故障平均增益与最大类别损害，但这些有标签评价准则不能作为在线适应损失。
  * **Micro-Logic：** 以$G_{\mathrm{macro}}=\frac15\sum_{c\in\mathcal C_F}G_{q,a,c}$、$H_{\max}=\max_{c\in\mathcal C_F}[\Delta e_{q,a,c}]_+$及FMR/FAR评价候选，不预设阈值或折中权重；它们依赖独立离线真实标签，不能用于在线优化、目标调参、检查点或停止时间选择 $\rightarrow$ HUST的24条类别×频率记录每条80窗、五个内部Block属于同一Recording，不是五次独立物理采集，块序不认证跨块绝对时钟连续性 $\rightarrow$ 官方说明同一故障类别跨四档频率使用同一电机、各故障电机独立；健康电机与完整设备序列号映射未知，不能断言六状态共用一机或必为六机。类别与个体、记录因素仍可能混杂，Run/Session独立性未知；Fold/Seed只描述训练敏感性，不支撑跨设备因果外推（Table 1）。
  * **Hard Anchors：** $G_{\mathrm{macro}}$与$H_{\max}$仅离线评价；24记录与未知Run/Session；Table 1、Table 2；[Cite: HUSTmotor官方README和详细说明§2.2/同类跨频率对象一致、各故障电机独立及映射边界]。
  * **Transition：** 在这些限制下，下一节只提出候选证据到动作链条，不预填实现。

---

## 4. Methodology（候选方法蓝图，具体机制待锁定）

### 4.1 Overall Framework: Condition-Aware Class-Wise Modality Adaptation
* **[P16] 总体框架设计与核心机制定位**
  * **Topic Sentence：** C1保留一个核心方法候选：将合法无标签类别条件判别证据转化为适应决策，并检验受控更新是否具有最近邻未覆盖的独立增量。
  * **Micro-Logic：** 单类别记录Episode没有真实类别输入，证据需在候选类别假设下构造，如何表示或加权这些假设仍待确定 $\rightarrow$ 建立“无标签类别条件判别证据 → 适应决策 → 受控更新”的候选链条，动作可涉及分支或融合的更新选择、步长、跳过或回退，但均未锁定 $\rightarrow$ AdaPGC已具备类别条件Gaussian、软责任度及跨模态可靠性比较和非对称纠偏，不能以其“仅比较散度”为差异；必须给出非等价动作及可测增量。动态融合、保守更新为可能的辅助机制，不另包装为贡献（Fig. 9，计划图；[待补: 核心证据定义、动作空间、独立性论证及结果]）。
  * **Hard Anchors：** C1唯一核心候选链条；Fig. 9、Table 10为计划；[Cite: AdaPGC及扩展版/最近邻机制覆盖]；[待补: 非等价机制与有效性证据]。
  * **Transition：** 核心链条的第一步是检验哪些合法无标签信息具有判别作用。

### 4.2 Label-Free Class-Wise Modality Evidence and Operating-Condition Context
* **[P17] 无标签类别条件模态证据构建与工况辅助信息检验**
  * **Topic Sentence：** 类别条件模态证据须基于合法无标签信号与预先登记的源域参考信息构造，而设定工况元数据仅在证明提供独立判别增量后纳入核心机制。
  * **Micro-Logic：** Entropy、Margin、Stability、Cross-modal Agreement/Disagreement、Prototype相似度仅是候选证据来源，不是最终创新公式 $\rightarrow$ 研究候选$E_m(c,x,d)$能否在错误伪类别、两模态同时失准及短Episode下保有判别力；其维度、估计器及源参考权限尚待定义，不能默认必须采用Gaussian、Gate或Prototype $\rightarrow$ 当前工况信息允许但不强制作为辅助输入：HUST可用已知set_frequency_hz，不要求实时估计转速。可比较条件/无条件证据的增量，但具体编码、作用位置及是否进入核心方法由独立验证决定，不预设已实现未见工况泛化。
  * **Hard Anchors：** 允许使用已知工况元数据，具体编码与使用均未锁定；[待补: 证据估计、源参考权限、独立增量和错误伪类别稳健性]。
  * **Transition：** 证据只有作用于明确动作并产生可测效果，才能成为方法机制。

### 4.3 Evidence-to-Action Mapping, Modality Interaction, and Persistent State Control
* **[P18] 从判别证据到适应动作的映射、融合交互与安全状态管理**
  * **Topic Sentence：** 候选类别条件证据必须影响明确的适应动作；融合与保守更新只有在证明必要性时才纳入实现。
  * **Micro-Logic：** 候选动作写为$u_{\rho,k}=\pi(E_V,E_A,d,S_{\rho,k-1})$，动作$u$与方法索引$a$、随机状态$u^{\mathrm{rng}}$分开；发生于该批已保存预测之后，只影响后续预测 $\rightarrow$ 既有线性头可按特征分块等价写为$Z=H_VW_V^{\top}+H_AW_A^{\top}+\mathbf1_Bb_{VA}^{\top}$，$W_V,W_A\in\mathbb R^{6\times512}$；这是拼接分类头的代数恒等式，不是模态因果贡献或新融合方法 $\rightarrow$ 后续在源模型判别结构、权限及时序内比较更新/拒更/回退动作，检查其触发与有效作用；不提前锁定损失、Gaussian、持久Gate或参数集合。[待补: 机制定义、最终目标、状态细节与复杂度]，Table 10仅规划已被选定机制的必要消融。
  * **Hard Anchors：** 批行矩阵线性头恒等式及动作/方法符号区分；Fig. 9、Table 10；[待补: 最终优化目标、更新集合、触发规则与复杂度]。
  * **Transition：** 候选仍待锁定，接下来先固定已有实验的数据、源模型和评价条件。

---

## 5. Experimental Setup（实验设计意群蓝图）

### 5.1 Dataset Structure, Source Models, and Online Adaptation Protocol
* **[P19] HUSTmotor 数据集切分与 300 个源模型基线构建**
  * **Topic Sentence：** 实验在 HUSTmotor 六类四工况数据集上按五折内部块划分与五组随机种子训练 300 个源模型，为所有适应方法提供统一且可复现的初始化起点。
  * **Micro-Logic：** 每档频率六类各80窗；五Fold轮换训练288窗、开发96窗、留出96窗，每类48/16/16窗 $\rightarrow$ 三配置×4源频率×5Fold×5Seed共300个源模型，Seed为0–4；源训练子集288窗拟合逐通道均值与总体标准差（ddof=0），归一化绑定源模型冻结，目标不重新拟合；模型选择只用源开发数据 $\rightarrow$ 单模态隐藏宽128、VA隐藏宽89，各输出512维，不能把跨配置差值归因于物理模态本身（Fig. 2、Table 1；[待补: 正文训练超参数汇总及已登记配置逐项引用]）。
  * **Hard Anchors：** 300源模型=3配置×4源×5Fold×5Seed，Seed00–04；训练/开发/留出288/96/96窗；源训练集标准化；Fig. 2、Table 1。
  * **Transition：** 共同源模型还不足以保证公平，目标访问、重置与更新预算也必须匹配。

* **[P20] 目标域 Episode 执行协议与基线公平准入**
  * **Topic Sentence：** 已测方法按相同源初始化、目标记录、预测时序及配对单位比较；最近邻与候选方法的公平适配仍是待执行计划。
  * **Micro-Logic：** 每配置100源模型×3非源目标频率×6记录=1800次模型—记录Episode评价，不是1800条独立物理记录；每次80窗、五批16窗，前四批保存预测后更新，第五批仅预测 $\rightarrow$ Frozen为自身主参照、Tent-BN1d为基础TTA对照；BN-stat-only仅作辅助统计路径对照，不是另一研究方向。Tent以当前批BN统计前向，再对有效BN affine做熵更新；Adam lr=0.001、betas=(0.9,0.999)、weight_decay=0，卷积与分类头冻结，源Normalization不变 $\rightarrow$ Frozen→Tent同时改变统计路径和affine参数；Tent−BN才比较同统计路径下额外affine更新的轨迹效应，冻结源BN下的纯参数TTA尚未执行。未来AdaPGC/AdaPGC-plus/DASP需先核验源统计权限、骨干、时序、重置与预算，不能宣称已完成同预算比较（Fig. 4、Table 9）。
  * **Hard Anchors：** 100模型/配置、1800次Episode、144000次模型—窗口评价；VA 36 BN/72affine张量/6656标量，单模态各18 BN/36张量/4352标量；Fig. 4、Table 1、Table 9。
  * **Transition：** 匹配执行协议后，须统一指标、分母、配对和聚合顺序。

### 5.2 Evaluation Metrics and Statistical Analysis Units
* **[P21] 多维度评价指标与机械采集层级统计口径**
  * **Topic Sentence：** 实验以五类故障 Macro Recall（$MR_F$）为核心指标，结合漏报率、误报率、错误后果分解及逐窗口正确性转移，并以原始采集记录与故障类别为基本统计解释单位。
  * **Micro-Logic：** 报告$MR_F=\frac15\sum_{c\in\mathcal C_F}r_c$、$MR_{\mathrm{All}}=\frac16\sum_{c\in\mathcal C}r_c$、FMR、FAR、$\Delta e_c$及$(\Delta FN_c,\Delta FC_c)$，缺分母类别保留NA，不填零 $\rightarrow$ CC/CW/WC/WW以同Checkpoint、record_id、window_id配对；CW为参照正确新方法错误，WC反之，NetCorrect=WC−CW，Argmax翻转还包括WW内错类改变 $\rightarrow$ E1源端五Fold Holdout汇成OOF，目标先各Fold Recall后平均；E2/E3-4先每完整记录计数，每Seed五Fold Recall算术平均，五Seed汇总，总体12方向等权。SD为五个Seed各自跨12方向均值的样本SD（ddof=1），配对差值同理，不是物理独立采集置信区间 $\rightarrow$ 每配置每方法144000次模型—窗口评价，对应24条记录/1920唯一窗口；每方向每类80唯一窗口经25模型重复评价。E3-2/E3-3仅20个对角Fold/Seed模型（每源f=s+1的五组合），不是100模型总体的随机独立确认子样本，二者不可混算（Table 2）。
  * **Hard Anchors：** 表中统计单位、NA、聚合与配对键；Table 2；20模型子集不与100模型总体混算；[Cite: E1/E2/E3/E3-4冻结统计合同]。
  * **Transition：** 按照该统计合同，先报告没有目标适应的E1基线。

---

## 6. Experimental Results（实验结果意群蓝图）

### 6.1 Frozen Cross-Condition Modality Heterogeneity (E1)
* **[P22] E1：冻结诊断器的跨工况性能退化与类别相关模态排序反转**
  * **Topic Sentence：** E1在当前受控HUST记录中观察到冻结跨工况诊断下降及类别相关的相对模态表现变化，未进行独立采集层面的显著性推断。
  * **Micro-Logic：** 900/900目标配对Macro Recall低于对应Source Holdout，分母为3配置×4源×3目标×5Fold×5Seed，即300 Checkpoint各配3目标；Source Holdout每项96窗（每类16），Target480窗（每类80），同一Source Holdout用于三个目标配对，不是900个独立物理样本 $\rightarrow$ 72个六类×12方向单元中11个在五Seed均值层面VIB/ACOUSTIC排序反转，VA在42/72单元零Recall $\rightarrow$ 五故障类的目标端V−A等方向均值为UNBAL +35.671、BF +17.317、BOW +8.350、MISAL −19.150、BROKEN −0.154 pp；这些是$\delta_c(d_t)$的汇总，**不是Gamma**。H目标端均值−6.650 pp；Gamma另按目标减源计算，例如30→10 Hz的BROKEN −103.25 pp、UNBAL +98.50 pp（Fig. 3、Table 3）。
  * **Hard Anchors：** E1正式11/72、42/72、900/900；目标Delta与Gamma分开；Fig. 3、Table 3；[Cite: E1正式CSV的target_delta与gamma字段]。
  * **Transition：** 冻结风险为适应比较提供参照，下一步考察Tent带来的变化。

### 6.2 Overall and Fault-Type-Specific Adaptation Effects (E2, E3-1 & E3-4)
* **[P23] E2 与 E3-1：Tent-BN1d 的整体召回下降与逐窗口错误转移分化**
  * **Topic Sentence：** 在联合 `VA` 模型上，`Tent-BN1d` 的故障 Macro Recall 较 `Frozen` 下降 `11.449167 pp`，逐窗口分析揭示其修复部分原有错误的同时引入了更大规模的新增错误。
  * **Micro-Logic：** E2的故障Macro Recall为Frozen 30.215833%、BN-stat-only 18.712500%、Tent-BN1d 18.766667%；正式配对差值依次为BN−Frozen −11.503333 pp、Tent−BN +0.054167 pp、Tent−Frozen −11.449167 pp，不从显示均值重新相减；Tent相对Frozen伴随FMR上升、FAR下降，后者不等于总体改善（Fig. 5、Table 4） $\rightarrow$ E3-1在144000次重复模型—窗口评价中，Tent−Frozen的CW=30690、WC=17449、NetCorrect=−13241，既修复错误也引入更多错误（Fig. 6、Table 5A） $\rightarrow$ 删除没有正式依据的Tent−Frozen五批净正确数序列，改用同BN统计路径的Tent−BN五批增量：$(CW,WC,NetCorrect)$依次为$(0,0,0)$、$(18,31,+13)$、$(46,55,+9)$、$(58,70,+12)$、$(72,98,+26)$（Table 5B）。这比较额外affine熵更新的累积轨迹作用，不是Tent−Frozen，也不是更新次数的独立因果效应。
  * **Hard Anchors：** E2三方法六位率及三项正式差值；E3-1 Tent−Frozen总体错误流、Tent−BN五批增量；Fig. 5、Fig. 6、Table 4、Table 5A/B。
  * **Transition：** VA结果还需与单模态配置比较，但不能把配置差异归因为模态因果贡献。

* **[P24] E3-4：单模态与多模态配置下的五类故障适应响应分化**
  * **Topic Sentence：** `Tent-BN1d` 在 `VIB`、`ACOUSTIC` 与 `VA` 三种模型配置下均导致整体故障召回率下降，但五种故障类型呈现出损害幅度差异、模型配置间方向冲突与正向改善等响应模式。
  * **Micro-Logic：** 三配置整体故障 Macro Recall 分别下降 `11.364167 pp`（`VIB`: `33.053333% -> 21.689167%`）、`8.334167 pp`（`ACOUSTIC`: `24.646667% -> 16.312500%`）与 `11.449167 pp`（`VA`: `30.215833% -> 18.766667%`，复用 E2） $\rightarrow$ 按故障角色剖析：**优先受损类** `BF`（`VA` 降 `26.404 pp`）与 `BROKEN`（独立VIB/ACOUSTIC冻结Recall接近但 `VA` 降 `33.421 pp`）；**模型配置响应分歧类** `MISAL`（`VIB` 升 `6.933 pp` 而 `ACOUSTIC` 降 `17.413 pp`、`VA` 降 `12.867 pp`）与 `UNBAL`（三配置均下降，`VIB` 降 `37.138 pp`、`ACOUSTIC` 降 `7.854 pp`，`VA` 降 `0.225 pp`）；**正向对照类** `BOW`（三配置分别提升 `9.646`、`17.563`、`15.671 pp`）与**正常参照** `H`（微升 `0.983`–`2.963 pp`），并结合 12 个有向工况差异说明异质性（对应 `Table 8`；待补各故障类 $FN_c / FC_c$ 离线分解表）。
  * **Hard Anchors：** E3-4三配置及逐类正式差值；VA复用E2，非独立重复；Table 8；[待补: 逐类FN/FC正式离线提取表]。
  * **Transition：** 结果差异引出辅助BN诊断，仍不能直接识别核心机制。

### 6.3 Auxiliary Mechanism Diagnostics: BN Statistical Shifts and Layer Interventions (E3-2 & E3-3)
* **[P25] E3-2 与 E3-3：多模态分支统计偏移与受控 BN 层级统计干预的探索性分析**
  * **Topic Sentence：** E3-2/E3-3提供BN统计路径及层级敏感性的辅助探索性诊断，不能据此认定类别条件模态机制已被独立确认。
  * **Micro-Logic：** 二者使用相同20个对角Fold/Seed VA模型，E3-2为360次模型—记录Episode、1800批；不能与100模型E2/E3-4合并 $\rightarrow$ Frozen输入路径的**分支级**均值为V：Mean $|z_\mu|$ 1.757216、Mean $|\ln r^{\mathrm{var}}|$ 3.274141；A：0.784638、2.221861。每层先通道等权，再1800批等权，最后18有效层等权。**末端Fusion输入**分别为V：Mean $|z_\mu|$ 5.475479、pooled RMS 14.695469、Mean $|\ln r^{\mathrm{var}}|$ 4.049638；A：2.628655、4.744425、2.683437。两种口径分开，pooled RMS不是batch RMS均值（Fig. 7、Table 6A/B） $\rightarrow$ Full-BN相对Frozen平均输出熵0.226879→1.026947 nats，Argmax翻转21873/28800=75.947917%，是无标签输出变化，不等于新增错误率 $\rightarrow$ E3-3属于Exploratory Controlled Mechanistic Diagnosis，与E3-2复用模型和记录，非独立确认性实验；论文I1–I7逐一对应冻结档案条件C1–C7（Table 7），区别于候选贡献C1/C2。I2（A-fusion-only）故障Macro Recall +1.712500 pp，同时UNBAL +36.395833 pp、BROKEN −16.104167 pp、MISAL −20.604167 pp，不能只报总体增益。统计背景依赖仅支持受控干预敏感性，不证明唯一因果致因（Fig. 8）。
  * **Hard Anchors：** 20模型、360基础Episode、1800批；分支与Fusion口径分开；I1–I7映射冻结C1–C7；Fig. 7、Fig. 8、Table 6、Table 7；[Cite: E3辅助诊断冻结结果]。
  * **Transition：** 辅助诊断未完成方法验证，最近邻对照与候选消融继续保持计划状态。

### 6.4 Planned Fair Comparisons, Proposed Method Evaluation, and Ablations（待执行）
* **[P26] 最近邻公平对比、候选方法主实验与机制消融计划**
  * **Topic Sentence：** 候选方法的有效性、相对现有可靠性和非对称多模态 TTA 方法的实质增量以及各组件必要性，将通过统一协议下的主对比、消融与独立验证予以检验。
  * **Micro-Logic：** 未来在批准的同骨干、信息权限、预测时序及匹配预算下比较Frozen、Tent-BN1d、AdaPGC、AdaPGC-plus、DASP及候选方法；Table 9A登记已核验机制与权限，Table 9B性能结果全部待补，不预先宣称最近邻失败 $\rightarrow$ 同步报告五故障及逐类Recall、FMR/FAR、$(\Delta FN_c,\Delta FC_c)$与开销；Table 10仅在核心机制确定后规划去除类别条件证据、全局/静态替代，以及实际采用的工况输入、融合或保守更新的必要性检验，不把未采用组件变成强制消融 $\rightarrow$ 独立记录/设备验证依赖真实数据和协议准入；SCARA A/C未通过既有准入、正式跨负载目标评价未执行，不能充当已验证的第二数据集。[待补: 方法、最近邻公平适配、结果与独立验证；不构成本轮实验授权]。
  * **Hard Anchors：** Table 9B、Table 10和Fig. 9全部是计划；[待补: 公平近邻结果、候选方法、消融、开销与独立验证]；SCARA既有准入失败不改写。
  * **Transition：** 这些缺口决定讨论能够支持哪些判断及哪些候选仍有创新风险。

---

## 7. Discussion & Conclusion（讨论与结论意群蓝图）

### 7.1 Scientific Insights, Methodological Differentiation, and Generalization Boundaries
* **[P27] 核心科学启示与最近邻方法差异化定位**
  * **Topic Sentence：** 在当前受控HUST记录范围内，冻结单模态优势不能保证适应后不受损；类别条件证据能否改善这一问题仍需方法与最近邻比较。
  * **Micro-Logic：** 连接冻结模态排序差异、类别适应收益/损害和错误后果三层问题，保持E3 BN辅助诊断与核心机制证明分开 $\rightarrow$ E1和E3-4不是同一量，不能从二者相关描述推导模态价值导致适应损害，也不能说静态优势完全没有预测关系 $\rightarrow$ 相对AdaPGC/AdaPGC-plus/DASP/DiagConTA，C1需证明证据到动作的非等价增量，C2需证明评价目标与决策价值；当前不能以常规类别Gaussian、门控或新增逐类统计宣布创新成立。
  * **Hard Anchors：** E1描述性表现、E2/E3-4适应结果、E3辅助诊断各有边界；Table 9、§8.1；C1/C2均待验证。
  * **Transition：** 候选定位还须受到真实采集独立性、信息权限和失败模式的约束。

* **[P28] 物理采集局限性、无标签失效边界与安全退路**
  * **Topic Sentence：** 单类别记录限制统计推断；双模态同时退化、伪类别归属误差及短Episode样本受限等潜在失效风险，以及保守更新或拒更的必要性仍需评估。
  * **Micro-Logic：** 每类每频率一条记录、内部Block及Fold/Seed非独立采集，完整设备映射和Run/Session未知，限制外推 $\rightarrow$ 强偏移下伪类别污染、双模态同时失准和80窗短Episode是候选失效解释，尚未证明短Episode或更新次数不足导致现有负结果 $\rightarrow$ 拒更、阈值或回退仅为待验证候选；阈值/停止规则不得用已见目标标签选择。E3-3模型与记录复用、E3-4 VA复用E2必须保留，不能作为独立重复确认。
  * **Hard Anchors：** 每类每频率单记录、未知设备映射/Run/Session、20模型复用及VA复用；[待补: 独立记录与设备验证、候选失效与回退验证]。
  * **Transition：** 因此结论应同时保留已有发现、未完成验证和可收窄候选的条件。

### 7.2 Conclusion
* **[P29] 全文总结与后续验证准则**
  * **Topic Sentence：** 当前受控HUST证据支持三层研究问题的描述性与适应结果分析，C1方法和C2评价贡献仍以独立增量及有效性验证为确认条件。
  * **Micro-Logic：** 概括类别相关模态表现差异、已测Tent-BN1d的类别收益与损害，以及尚需补齐的错误后果分解 $\rightarrow$ 保留合法无标签证据到适应动作的候选设计目标，不写成已经有效的新方法 $\rightarrow$ 依据最近邻公平比较、必要消融和独立采集证据确认、收窄或放弃C1/C2；结论限于受控HUST记录，不外推所有TTA无效或跨设备泛化。
  * **Hard Anchors：** 受控HUST范围、三层论证与两候选贡献；§8.1及§8.4；不预填新方法结果或跨设备结论。
  * **Transition：** 最后用贡献—证据映射、统一图表合同与Pre-Drafting Audit检查是否具备进入正文的条件。

---

## 8. Contribution–Evidence–Claim Alignment & Version Delta（证据对齐与版本对照）

### 8.1 两项候选贡献的 Hypothesis–Protocol–Evidence–Claim 映射

| 候选贡献 | 假说 / 独立价值要求 | 已有证据与计划 | 当前声明边界 |
|---|---|---|---|
| **C1 — Condition-Aware Class-Wise Modality Adaptation** | 无真实目标标签的类别条件证据若能有效估计可靠性并转化为适应动作，可能改善平均诊断表现并抑制类别损害；须相对AdaPGC等证明非等价机制 | E1提供描述性动机；E2/E3-4是已测基线的适应结果；E3-1至E3-3为辅助诊断；Fig. 9、Table 9B、Table 10为候选方法及公平验证计划 | **待定义、待验证**。现有负结果不证明C1有效；纯参数TTA未验证；不把BN敏感性当作类别条件机制证明 |
| **C2 — Class-wise Adaptation Evaluation under Natural Operating-condition Changes** | 须证明新增评价目标、决策价值、独立有效性及最近邻未覆盖内容，不能仅靠逐类Recall或混淆矩阵确立新方法 | 三层论证使用$\Gamma_c$、$\Delta e_{q,a,c}$及$(\Delta FN_{q,a,c},\Delta FC_{q,a,c})$；协议与指标见§3.1–3.3、Table 1–2；已有描述/基线证据见Fig. 3–8、Table 3–8，E3-4逐类FN/FC待补 | **候选评价与有效性边界贡献，独立价值尚未确认**。$1-r=FN+FC$只是故障类条件概率分解，不是原创定理；不把三层分析改成三个正式贡献 |

### 8.2 相对V1.3的修订及保留内容

1. 恢复C1方法、C2评价两项候选；三层论证结构保留，删除第三项已成立贡献的暗示。
2. 保留原论文英文/中文题目、0–8节、P1–P29、四句摘要与有效论证；每个意群补齐Topic Sentence、Micro-Logic、Hard Anchors、Transition。保留双层读者适配及正文不夹带执行日志的原则。
3. 用正式E2六位率与配对差值、E3-1 Tent−BN五批增量替代无依据序列；E3-2分支/Fusion口径分开；E3-3明确模型复用、探索性定位和I/C条件映射；E3-4 VA复用E2。
4. 补齐统计单位、标签权限、预测时序、reset和完整符号合同；修正批行矩阵的线性头方向，区分目标Delta与Gamma、Recall增益与错误率变化、CW/WC与FN/FC。
5. 承认最近邻已有类别条件机制，删除对AdaPGC的“仅比较散度”弱化描述；MiDl统一末字母小写l；C1最终机制、损失、参数集合均不预填。
6. 已发表结果的负值、失败、未知独立性与当前HUST边界保留；下列待补项不以文字修订冒充实验完成。

### 8.3 Fig./Table唯一编号、标题、用途及证据状态

编号用于本文蓝图，不代表图件已经生成。**“已有证据”表示冻结数据可支撑绘图/制表，图件排版仍待完成；“计划”表示尚无方法结果，不能画成已验证性能。** 下列标题为唯一登记标题，正文只引用这些编号；A/B表示同一编号内的不同面板。

| 编号 | 唯一标题 | 用途 / 正文位置 | 状态 |
|---|---|---|---|
| Fig. 1 | 三层研究问题与两项候选贡献 | §0.3、P6：异质性→损害→错误后果；不把层次当贡献 | 计划概念图，无性能结论 |
| Fig. 2 | HUST输入、模型配置与源模型结构 | P11、P19：两物理模态、三配置、512/1024/6维度 | 已有实现与协议，图待制作 |
| Fig. 3 | 冻结跨工况类别模态表现（E1） | P2、P13、P22：Delta/Gamma、排序反转与零Recall | 已有冻结证据 |
| Fig. 4 | 记录级先预测后更新与状态重置 | P12、P20：当前批BN、更新前affine、四次更新和末批只预测 | 已有正式协议，图待制作 |
| Fig. 5 | VA三方法总体及类别适应变化（E2） | P3、P23：Frozen、BN辅助对照与Tent | 已有冻结证据 |
| Fig. 6 | 配对正确性转移与批次增量（E3-1） | P23：Tent−Frozen总体；Tent−BN五批增量分面 | 已有冻结证据，不绘制旧无依据序列 |
| Fig. 7 | 分支与Fusion输入统计路径变化（E3-2） | P25：两种聚合口径及无标签输出变化 | 20模型已有证据 |
| Fig. 8 | 七种BN统计干预的类别响应（E3-3） | P25：I1–I7、总体与类别代价 | 同一20模型的探索性证据 |
| Fig. 9 | 候选类别条件证据到适应动作链条 | P16、P18、P26：拟议机制与待验证环节 | 计划，最终机制未定 |
| Table 1 | 数据、采集层级、源训练与目标协议 | P1、P11–12、P15、P19–20：数据与权限合同 | 已有协议，正文表待整理 |
| Table 2 | 指标、配对单位与聚合合同 | P14–15、P21：符号、分母、SD、FN/FC与CW/WC区别 | 已有定义，FN/FC正式明细另待补 |
| Table 3 | E1类别模态异质性及Source–Target配对 | P2、P13、P22：72/11/42/900与Delta/Gamma | 已有冻结证据 |
| Table 4 | E2三方法故障Recall及配对差值 | P3、P14、P23：精确率和差值 | 已有冻结证据；数值合同见下 |
| Table 5 | E3-1总体正确性转移及Tent−BN批次增量 | P23：A总体Tent−Frozen；B批次Tent−BN | 已有冻结证据；两参照不得混用 |
| Table 6 | E3-2分支与Fusion输入统计 | P25：A分支级；B末端Fusion输入；C输出变化 | 已有20模型证据；非100模型总体 |
| Table 7 | E3-3干预条件与类别代价 | P25：I1–I7映射冻结条件，保留I2损害 | 已有探索性证据 |
| Table 8 | E3-4三配置总体与逐类适应变化 | P3、P14、P24：配置、类别、方向与错误后果 | 总体/Recall已有；逐类FN/FC待补；VA复用E2 |
| Table 9 | 最近邻机制、协议与公平性能比较 | P5、P10、P20、P26–27：A已有机制/权限；B待执行性能 | A仅按原文/固定代码已核范围；B全部待补 |
| Table 10 | 候选核心机制的必要性消融 | P18、P26：类条件证据及实际选用的辅助机制 | 计划；方法未定，组件和结果均未锁定 |

**Table 4数值合同。** 率单位%，差值单位pp；差值直接沿用正式CSV，不由显示均值重新计算。

| 方法 | Macro Recall–Faults |
|---|---:|
| Frozen | 30.215833% |
| BN-stat-only | 18.712500% |
| Tent-BN1d | 18.766667% |

| 配对比较 | 正式差值 |
|---|---:|
| BN-stat-only − Frozen | −11.503333 pp |
| Tent-BN1d − BN-stat-only | +0.054167 pp |
| Tent-BN1d − Frozen | −11.449167 pp |

**Table 5数值合同。** A：Tent−Frozen在144000次重复模型—窗口评价中，CW=30690、WC=17449、NetCorrect=−13241。B如下；每批分母28800次评价，比较为Tent−BN，不是Tent−Frozen：

| Batch | CW | WC | NetCorrect |
|---|---:|---:|---:|
| 1 | 0 | 0 | 0 |
| 2 | 18 | 31 | +13 |
| 3 | 46 | 55 | +9 |
| 4 | 58 | 70 | +12 |
| 5 | 72 | 98 | +26 |

B的五批净增量合计+60次正确预测，包含正常H；不能拿它替代仅故障子集的+65次或+0.054167 pp。不同分母必须保留。

**Table 6数值合同。** A为Frozen输入路径18有效层等权的分支统计；B为两个末端Fusion BN的各1800批×512通道。原档案的“Mean $|\ln r|$”在本文写作Mean $\lvert\ln r^{\mathrm{var}}\rvert$，其中$r^{\mathrm{var}}$是方差比，区别于Recall。

| A：分支 | Mean $\lvert z_\mu\rvert$ | Mean $\lvert\ln r^{\mathrm{var}}\rvert$ |
|---|---:|---:|
| Vibration | 1.757216 | 3.274141 |
| Acoustic | 0.784638 | 2.221861 |

| B：Frozen Fusion输入 | Mean $\lvert z_\mu\rvert$ | Pooled RMS$(z_\mu)$ | Mean $\lvert\ln r^{\mathrm{var}}\rvert$ |
|---|---:|---:|---:|
| V | 5.475479 | 14.695469 | 4.049638 |
| A | 2.628655 | 4.744425 | 2.683437 |

$z_\mu=(\mu_B-\mu_S)/\sqrt{v_S+\epsilon}$，$r^{\mathrm{var}}=(v_B+\epsilon)/(v_S+\epsilon)$；批方差为correction=0，沿用各BN原eps。Pooled RMS为$\sqrt{\operatorname{mean}(\mathrm{batchRMS}^2)}$，不能替换为batch RMS的均值。C：Frozen→Full-BN输出熵0.226879→1.026947 nats，Argmax翻转21873/28800=75.947917%；没有标签的输出变化不等于错误增加。

**Table 7条件合同。** 以下“冻结C编号”仅指历史干预条件，和候选贡献C1/C2不是同一个命名空间。七条件在同一20模型、同一360基础Episode上比较，新增2520条件Episode，不是2520条新物理记录。早期条件仅切换首先执行的一个BN模块，不是整个早期阶段。E3-2/E3-3均为统计路径诊断：全局eval、Dropout关闭，全部affine冻结，无反向传播或优化器更新；七干预条件仅让选中BN使用当前批统计，未选中BN使用源running statistics。

| 论文编号 | 冻结条件编号 | 使用当前批BN统计的模块 |
|---|---|---|
| I1 | C1 | V-fusion-only |
| I2 | C2 | A-fusion-only |
| I3 | C3 | Both-fusion-only |
| I4 | C4 | Full-BN except V-fusion |
| I5 | C5 | Full-BN except A-fusion |
| I6 | C6 | V-early-only |
| I7 | C7 | A-early-only |

I2相对Frozen：故障Macro Recall +1.712500 pp，UNBAL +36.395833 pp，同时BROKEN −16.104167 pp、MISAL −20.604167 pp。全文将其定位为探索性受控机制诊断；共享E3-2模型与记录不能记为独立确认。

**Table 8总体数值合同。** 按各配置自身Frozen配对，三种模型配置不代表三种物理模态；VA Tent复用E2，非独立重复。逐类Recall和12方向在P24及正式档案保留，逐类FN/FC另列待补。

| 配置 | Frozen | Tent-BN1d | 正式差值 |
|---|---:|---:|---:|
| VIB | 33.053333% | 21.689167% | −11.364167 pp |
| ACOUSTIC | 24.646667% | 16.312500% | −8.334167 pp |
| VA | 30.215833% | 18.766667% | −11.449167 pp |

**证据与引用入口。** 以下为蓝图的本地核验锚点，正文排版时改为对应文献/补充材料引用，不把目录或执行日志写成科学贡献。

- [E1冻结结果](../experiments/S02_HUST_E1/E1_v0.1_frozen_results.md)：72单元、11反转、42零Recall、900配对、OOF与目标聚合。
- [E2冻结结果](../experiments/S02_HUST_E2/E2_frozen_results.md)：三方法、BN/affine与信息权限；六位精度以其登记正式CSV为准。
- [E3辅助诊断冻结结果](../experiments/S02_HUST_E3/E3_v0.1_diagnostic_results.md)：错误流、20模型、分支/Fusion统计、七条件及类别代价。
- [E3-4冻结结果](../experiments/S02_HUST_E3/E3-4_frozen_results.md)：三配置、配对合同、VA复用和总体/逐类结果。
- [模型实现](../../src/S01_Package/hust_e1_models.py)、[指标实现](../../src/S01_Package/hust_e1_evaluation.py)、[适应实现](../../src/S01_Package/hust_e2_adaptation.py)：仅静态核对维度、定义与当前协议。
- [AdaPGC-plus固定原文v1](https://arxiv.org/html/2611.03232v1)、[TTSA正式题录](https://proceedings.mlr.press/v267/chen25ch.html)、[DiagConTA DOI](https://doi.org/10.1109/TII.2026.3691586)、[PHMT固定代码](https://github.com/Bojian-Chen/PHMT/tree/48541657ba8a68e1d8c7dc22c3278cdfd92d3128)：原文、题录和代码分别承担对应论据，不能互相替代。其他引用槽位在原PDF具体段落与题录核对后填入，不编造年份、会议或DOI。

### 8.4 Pre-Drafting Audit（进入正文前的审查）

- **首句串读：** P1–P6按“工况迁移→类别模态差异→适应损害→最近邻已有覆盖→剩余问题→两候选”衔接；P7–P10界定已有方法；P11–P15定义任务、时序、三层对象与边界；P16–P18只提出候选机制；P19–P21给协议与统计；P22–P25报告已有结果和辅助诊断；P26标计划；P27–P29回到证据支持范围。每个意群围绕其Topic Sentence，不把候选方法写成结果。该串读不补足尚缺方法。
- **待补证据：** [待补: C1唯一证据定义、维度、动作、目标、参数集合及非等价性]；[待补: C2新增评价目标、决策价值和独立有效性]；[待补: E3-4逐类正式FN/FC提取及配对变化]；[待补: 公平最近邻、候选方法与必要消融结果、计算开销]；[待补: 训练超参数正文汇总、各引用槽位的原文位置及题录]；[待补: 独立记录/设备验证及其合格协议]。
- **弱归因风险：** E1是固定诊断器表现，不是模态固有信息量；E2/E3-4不是模态价值变化证明；Frozen→Tent不分离纯参数效应；E3-2统计失配不是故障因果解释；E3-3受控BN干预仅支持该路径条件下的敏感性；单模态/VA配置有容量和训练差异；少量方向/类别的收益不能外推全部工况或全部TTA。
- **统计与复用：** 900是Checkpoint—目标视图配对；144000是重复模型—窗口评价；五内部Block不是五次采集。E3-2/E3-3共用20模型；E2/E3-4使用100模型/配置，VA结果复用；没有新增独立确认。Run/Session、完整设备映射未知，Seed SD不当作物理置信区间，不使用窗口bootstrap或事后显著性结论。
- **符号与图表：** $m$与$q$、方法$a$与动作$u$、记录$\rho$与Recall $r$、BN $\gamma$与责任度$\omega$、方差比$r^{\mathrm{var}}$与Recall分开；批行矩阵乘法、率/pp、$\Delta e=-G$及故障类FN/FC恒等式统一。Fig. 1–9、Table 1–10仅按§8.3解释；已有数据与计划图表分开。未完成的FN/FC和方法结果保留待补。
- **作者待决定：** 在理解现有证据与最近邻后，决定C1/C2保留、收窄或放弃；核心证据与动作选择；是否使用工况辅助输入及验证方式；若需评价折中，另行确定离线准则及不使用目标标签选参的方案；后续最小决定性实验、独立验证数据和执行授权。此处列出问题，不代填批准、不启动实验。
