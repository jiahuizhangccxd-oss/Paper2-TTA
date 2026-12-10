# Q001 概念、发展脉络与方法分类

> 关联研究问题：[Q001](./00_research_questions.md#q001--在线测试时适应相关高质量论文调研)  
> 论文主记录：[01_paper_list.md](./01_paper_list.md)  
> 更新日期：2026-10-13
> 阅读范围：本文主要依据论文官方元信息、摘要和方法概述整理；概念比较包含本项目的归纳，不等同于对全部论文的全文复审。

## 1. 领域发展脉络

下图是问题设定的演进关系，不表示后一类严格包含前一类：

```text
Domain Adaptation / Domain Generalization
                  │
                  ├── 训练阶段预先增强跨域能力（DG）
                  └── 使用目标域数据做域对齐（DA）
                                   ↓
Test-Time Training（源训练时设计自监督任务，测试时优化该任务）
                                   ↓
Test-Time Adaptation（部署期利用无标签测试数据调整预测过程）
                  ├── Episodic TTA：每次适配后重置
                  └── Online TTA：状态跨测试样本/批次保留
                                   ↓
Continual Test-Time Adaptation（长测试流、多次或渐进漂移、强调抗遗忘）
                                   ↓
Data Stream / Concept Drift 视角（显式考虑时序、漂移检测、有限内存与在线评测）
```

关键转折可由以下代表工作理解：

1. **TTT（ICML 2020）**：把单个无标签测试样本变成自监督学习任务，并在预测前更新模型；论文明确说明该方案可扩展到在线数据流。
2. **Tent（ICLR 2021）**：无需为测试时自监督任务重新设计源训练流程，直接通过预测熵最小化更新归一化相关参数，成为 Fully TTA 的基础基线。
3. **CoTTA（CVPR 2022）**：把重点推进到连续变化目标域中的误差累积与遗忘。
4. **NOTE（NeurIPS 2022）**：显式挑战测试流 IID 假设，处理时间相关和类别成段出现。
5. **EATA（ICML 2022）**：同时关注更新效率、无效样本过滤和对源知识的遗忘。
6. **RoTTA / SAR（CVPR / ICLR 2023）**：进一步处理动态、混合、小批量、非 IID 和标签分布不平衡等更现实的部署条件。

### 1.1 面向当前课题的树状思维导图

```text
多模态不平衡工业信号故障诊断（部署期分布变化）
├── A. 部署前：让源模型先具备跨工况能力
│   ├── Domain Generalization：DomainBed → SWAD / Fishr → DGNSCA / Dual-Mixup
│   ├── 工业跨域表征：DANN / CDAN / MCD → 多层 MMD → 工业 transfer diagnosis
│   └── 类别不平衡预训练：Focal / LDAM → Balanced Softmax → BCL / PaCo / MiSLAS
├── B. 部署时：利用无标签测试信号适应
│   ├── 单次或短时适应：TTT → Tent → TTT++ / MEMO / T3A
│   ├── 伪标签、近邻与对比：SHOT → AdaContrast / TAST → NRC / AaD
│   ├── 小批次与非 IID 稳定性：TTN / DELTA → NOTE / SAR / RoTTA
│   └── 低资源适配：LAME / EcoTTA / MECTA / FOA
├── C. 长期运行：在连续工况变化中不遗忘
│   ├── 教师与恢复：CoTTA → RMT → ViDA / Versatile CTTA
│   ├── 参数保护：EWC → EATA；梯度约束：GEM / OGD
│   ├── 回放与记忆：DER / MIR / GDumb
│   └── 工业 CTTA：DiagConTA（PCL + Top-k PL/MMI + SR/PGCA）
├── D. 数据流现实约束
│   ├── 单遍/有限内存：VFDT → Online Bagging → ARF / SRP
│   ├── 漂移检测：DDM → ADWIN
│   ├── 动态不平衡：Learn++.NIE → OOB/UOB/WEOB
│   └── 评测：test-then-train、prequential、检测延迟、遗忘、资源消耗
└── E. 本课题尚待打通的交叉点
    ├── 模态可靠性：缺失、异步、噪声、强模态支配
    ├── 少数故障保护：先验漂移、伪标签偏置、memory 被健康类占满
    ├── 边界未知的长期适应：何时更新、何时停止、何时回滚
    └── 开放世界：未知工况与新故障同时出现
```

这棵树表达的是“问题和方法如何前后衔接”，不是互斥分类。比如 DiagConTA 同时属于工业故障诊断、CTTA、伪标签/原型与抗遗忘；RoTTA 同时连接非 IID 流、动态类别分布、记忆库和教师–学生。每篇论文的唯一主记录仍以 [01_paper_list.md](./01_paper_list.md) 为准。

## 2. 核心概念的工作定义

> 以下是本项目为统一记录而采用的工作定义。论文可能使用不同名称或把边界画在不同位置，归类时应同时记录论文原术语。

| 概念 | 研究目标 | 测试时数据与标签 | 源数据访问 | 是否更新 | 数据到达与状态 | 典型评测关注点 |
|---|---|---|---|---|---|---|
| **Domain Adaptation (DA)** | 利用目标域数据缩小源–目标域差异 | 常有无标签或少量有标签目标训练集 | 通常可访问源数据，具体设定依方法而定 | 通常在部署前或独立适配阶段更新 | 常按离线数据集处理 | 目标域最终性能、域对齐 |
| **Domain Generalization (DG)** | 不访问目标域训练数据也能泛化到未知域 | 目标数据只用于最终评测 | 训练时访问一个或多个源域 | 部署时通常不更新 | 非在线要求 | 未见域性能、严格模型选择 |
| **Test-Time Training (TTT)** | 用测试样本上的辅助自监督任务改善当前预测 | 无标签测试样本 | 测试时通常不访问源数据；源训练需预设辅助任务 | 是 | 可逐样本，也可扩展到流 | 自监督任务是否与主任务共享有效表征 |
| **Test-Time Adaptation (TTA)** | 在部署/推理期间利用测试数据适应分布偏移 | 通常无标签 | 视设定而定；Fully TTA 常不访问源数据 | 可更新模型、统计量、提示或仅输出 | 可 episodic，也可 online | 适配收益、稳定性、是否泄漏未来信息 |
| **Online TTA (OTTA)** | 测试样本/批次到达后即时预测并适配 | 无标签流 | 通常不访问源数据 | 通常更新且保留状态 | 顺序流；状态跨时间保留 | test-then-train、延迟、非 IID、批大小 |
| **Continual TTA (CTTA)** | 在长期、多次或渐进变化中持续适配并保留已有能力 | 无标签长期测试流 | 通常不访问源数据 | 是，状态持续累积 | 多域序列或连续漂移 | 误差累积、遗忘、旧域恢复、长期稳定性 |
| **Online Learning** | 数据逐步到达时持续最小化预测损失或遗憾 | 标签可能立即、延迟或完全不可得 | 不以源域约束为定义核心 | 通常更新 | 单遍或有限遍数据流 | regret、prequential performance、资源预算 |
| **Data Stream Learning** | 在潜在无限流、有限内存和变化分布下持续预测 | 标签反馈机制依场景而定 | 不以源域为核心 | 通常更新 | 强调时间顺序、吞吐与有限内存 | 漂移检测、窗口/回放、吞吐、在线指标 |
| **Concept Drift** | 描述数据生成机制随时间变化 | 不是单独算法；是环境变化类型 | 不适用 | 不适用 | 可能突变、渐变、周期或复现 | 漂移前后性能、检测延迟、误报/漏报 |

## 3. 七组容易混淆的关系

### 3.1 TTA 与 Domain Adaptation

- **共同点：** 都处理训练分布与目标分布不一致。
- **核心区别：** DA 通常把目标数据作为一个独立适配阶段的数据集，并常允许同时访问源数据；TTA 把适配放在部署/推理过程内，数据可按样本或批次到达，常强调无测试标签和源数据不可用。
- **边界案例：** Source-Free Domain Adaptation 与批量 TTA 很接近；应根据数据是否预先收集、是否重复训练、是否要求即时预测和是否长期保留状态来区分，而不是只看算法损失函数。

### 3.2 TTA 与 Test-Time Training

- TTT 通常在源训练时就联合设计主任务与自监督辅助任务，测试时优化该辅助任务。
- TTA 是更宽的部署期适配范畴，可用熵最小化、伪标签、教师–学生、原型、统计量调整、输入提示或输出图优化，并不必然需要源训练阶段的辅助头。
- 因而 TTT 可视为 TTA 的一条技术路线，但不是所有 TTA 都是 TTT。

### 3.3 普通 TTA 与 Online TTA

- “普通 TTA”可能只表示测试阶段适配，并未承诺样本按时间顺序到达或状态持续保留。
- Online TTA 要求明确流式顺序、模型状态如何跨步保留，以及当前样本何时用于更新。真实在线评测应优先采用 **test-then-train**：先预测当前样本，再以其无标签信息适配，防止把更新后的结果回填为当前预测。
- Episodic TTA 常在每个样本、批次或域后重置；Online TTA 通常不重置或只在触发条件下重置。

### 3.4 Online TTA 与 Continual TTA

- 两者都可顺序处理无标签测试流。
- 本项目把 **Online TTA** 视为强调“即时到达与即时更新”的操作协议，把 **CTTA** 视为强调“长期、多次分布变化下的稳定性、记忆与抗遗忘”的问题设定。
- 一篇论文可以同时属于两者。命名在现有文献中不统一，不能仅凭标题决定分类。

### 3.5 Online TTA 与 Online Learning

- Online Learning 是更广的学习范式，理论上常允许观测真实损失或标签反馈，并关注累计 regret。
- Online TTA 通常没有测试标签反馈，只能构造熵、自监督、一致性或伪标签目标；其根本难点是“无监督更新是否可信”。
- Online Learning 的回放、动态 regret、变化检测和资源预算思想可迁移到 OTTA，但不能直接假定监督在线学习的结论仍成立。

### 3.6 Online TTA 与 Data Stream Learning

- Data Stream Learning 更强调潜在无限流、单遍处理、有限内存、概念漂移检测、吞吐与标签延迟。
- OTTA 更强调预训练模型在无标签测试流上的部署期自适应。
- 二者交叉处是现实的持续部署：既要处理模型适配，也要规定内存、时序、漂移、反馈和计算预算。

### 3.7 Concept Drift 的角色

常用分解是：

- **Covariate shift：** `P(X)` 变化，而 `P(Y|X)` 近似不变；许多 corruption/domain-shift TTA 隐含接近这一假设。
- **Label/prior shift：** `P(Y)` 变化；类别成段出现和健康类占多数会使熵最小化、伪标签和 BN 统计产生偏置。
- **Real concept drift：** `P(Y|X)` 变化；旧决策边界本身可能失效，仅对齐边缘分布不一定足够。
- **Recurring drift：** 旧工况再次出现；适合检验方法能否恢复旧域能力，而不只是适应最后一个域。

工业故障流往往同时包含多种变化：负载/转速改变 `P(X)`，故障发生率改变 `P(Y)`，设备磨损和维修可能改变 `P(Y|X)`。实验必须分别控制，避免把所有变化都笼统称为 domain shift。

## 4. 方法分类体系

| 分类维度 | 主要类别 | 代表方法 | 主要风险 |
|---|---|---|---|
| **适配信号** | 熵/信息最大化；伪标签；教师–学生；自监督；对比学习；原型/近邻；统计对齐 | Tent、EATA、CoTTA、TTT、AdaContrast、TAST、FOA | 低熵错误被强化、确认偏差、自监督任务与主任务错位 |
| **更新对象** | 全模型；归一化统计/仿射参数；轻量适配器；分类头/原型；输入 prompt；仅输出 | MEMO、Tent、EcoTTA、T3A、FOA、LAME | 全模型不稳定；轻量更新容量不足；批内输出法依赖批结构 |
| **时间状态** | episodic 重置；online 累积；教师 EMA；有限记忆库；随机恢复 | Tent 配置、CoTTA、NOTE、RoTTA | 累积误差、遗忘、记忆被多数类占满 |
| **流假设** | IID 批次；小批量；非 IID 时间相关；混合偏移；渐进/复现漂移 | NOTE、SAR、RoTTA、RMT | 在随机打乱数据上有效但真实流中失效 |
| **稳定机制** | 样本筛选；源模型/参数约束；sharpness-aware 更新；回放；漂移触发 | EATA、SAR、CoTTA、DER、ARF | 过度保守导致无法适应；触发器检测延迟 |
| **多模态位置** | 数据级；特征级；决策级；跨模态一致性；模态缺失恢复 | MLFNet、M2FN、T2MFDF、待研究方案 | 模态冲突、异步采样、强模态支配、缺失模态 |
| **类别不平衡机制** | loss；logit；sampling；memory；prototype | LDAM、Balanced Softmax、Logit Adjustment、NOTE、TAST | 在线类别先验估计本身可能被错误伪标签污染 |

## 5. 代表方法横向对比

| 方法 | 原论文任务名 | 在线/持续 | 测试标签 | 测试时源数据 | 更新对象 | 更新粒度/状态 | 核心保护机制 |
|---|---|---:|---:|---:|---|---|---|
| **TTT** | Test-Time Training | 可扩展到在线 | 不需要 | 通常不需要 | 共享特征参数 | 单样本自监督更新；是否重置依协议 | 源训练阶段联合辅助任务 |
| **Tent** | Fully Test-Time Adaptation | 可在线累积 | 不需要 | 不需要 | 归一化统计与仿射参数 | 批次级熵最小化 | 限制可训练参数 |
| **LAME** | Online TTA | 是 | 不需要 | 不需要 | 不更新模型，仅优化输出 | 当前批次 | 图结构正则与参数无关优化 |
| **EATA** | Efficient TTA | 是 | 不需要 | 不需要；需源模型统计/Fisher 信息 | 受控参数子集 | 样本筛选后更新并累积 | 排除高熵/冗余样本，Fisher 正则抗遗忘 |
| **NOTE** | Continual TTA | 是 | 不需要 | 不需要 | 模型/归一化相关部分 | 非 IID 流；有限记忆 | IABN + prediction-balanced reservoir |
| **CoTTA** | Continual Test-Time Domain Adaptation | 是 | 不需要 | 不需要访问源样本 | 学生模型，教师 EMA | 长期流式累积 | 增强平均、EMA 教师、随机恢复源权重 |
| **RoTTA** | Practical / Dynamic TTA | 是 | 不需要 | 不需要访问源样本 | 教师–学生与归一化 | 动态非 IID 流 + memory bank | 鲁棒 BN、类别/时效/不确定性记忆与时间感知更新 |
| **SAR** | Stable TTA in Dynamic Wild World | 是 | 不需要 | 不需要访问源样本 | 选定参数 | 小批次/混合偏移，持续更新 | 可靠样本筛选 + sharpness-aware entropy minimization |
| **ARF** | Evolving Data Stream Classification | 是 | 通常需要标签反馈 | 不适用 | 在线树集成 | 数据流级 | 漂移检测、后台树替换、在线 bagging |

说明：表中“源数据”指原始源域样本，不等同于允许保留源模型、源模型参数统计或离线估计的 Fisher 信息。每篇论文的精确实现和实验协议仍应以原文为准。

## 6. Q001 建议采用的统一评测协议

### 6.1 数据流与因果顺序

- 保留真实时间顺序，不随机打乱后声称 online。
- 默认使用 test-then-train，并明确一个样本是否可以参与其自身预测前的无监督更新。
- 分开报告 episodic、online、continual 三种状态管理；明确何时重置模型、优化器、BN 统计、教师和记忆库。
- 构造并分别报告：突变、渐变、混合、周期复现、非 IID 类别块、动态类别先验和模态故障。

### 6.2 可用信息与资源预算

- 明确测试时是否可访问源样本、源统计、源模型副本、目标域缓存和数据增强。
- 明确标签反馈是无、延迟还是即时；无监督 TTA 不得暗用目标标签选择学习率、停止点或阈值。
- 报告更新参数量、反传次数、每样本延迟、吞吐、峰值内存、memory 大小和硬件。

### 6.3 指标

- 分类：Accuracy、Macro-F1、Balanced Accuracy、Macro Recall、G-mean、每类召回率。
- 在线：prequential performance、随时间性能曲线、累计错误或面积、适应延迟。
- 持续性：旧工况遗忘量、旧域恢复性能、最终域性能与全程平均性能。
- 稳定性：坍塌次数、错误更新比例、不同种子均值与方差。
- 漂移检测（如使用）：检测延迟、误报率、漏报率。

## 7. 当前已核验的直接依据

- [TTT：PMLR / ICML 2020](https://proceedings.mlr.press/v119/sun20b.html)：官方页面确认单样本无标签自监督更新，并说明可自然扩展到 online stream。
- [NOTE：NeurIPS 2022](https://proceedings.neurips.cc/paper_files/paper/2022/hash/ae6c7dbd9429b3a75c41b5fb47e57c9e-Abstract-Conference.html)：官方摘要明确讨论 temporal correlation、non-IID stream、IABN 与 PBRS。
- [EATA：PMLR / ICML 2022](https://proceedings.mlr.press/v162/niu22a.html)：官方页面确认样本高效熵最小化与抗遗忘正则。
- 其他论文的主链接与当前核验状态见 [论文主清单](./01_paper_list.md)。重要结论仍需在精读阶段用论文正文和第二个可靠来源交叉核验。
