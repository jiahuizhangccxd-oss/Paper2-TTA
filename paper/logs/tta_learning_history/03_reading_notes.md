# Q001 精读笔记

> 关联研究问题：[Q001](./00_research_questions.md#q001--在线测试时适应相关高质量论文调研)  
> 建立日期：2026-08-20  
> 当前阅读状态：已完成 **Tent 全文与附录精读**；已完成 **DiagConTA 正文 12 页阅读**，但其补充材料与代码尚未系统核对。其余论文尚未完成逐篇全文精读。现有 [论文清单](./01_paper_list.md) 主要代表元信息与摘要/方法级速读，不能替代正文和附录核验。

## 1. 第一轮精读队列

| 顺序 | 论文 | 目的 | 当前状态 | 精读时重点核验 |
|---:|---|---|---|---|
| 1 | Tent (ICLR 2021) | 建立 Fully TTA 基线 | **全文与附录已完成，2026-08-20** | 已核验参数范围、BN 设置、online/episodic 协议、超参数、主要实验与作者明确局限 |
| 2 | DiagConTA (IEEE TII 2026) | 建立工业 CTTA 主线 | **正文已读，补充材料与代码待核验，2026-10-13** | 域序列假设、PCL、Top-k PL/MMI、SR/PGCA、A/平均 A/AAD/BWT、边界未知与不平衡局限 |
| 3 | TTT (ICML 2020) | 澄清 TTT 与 TTA 边界 | 已读官方摘要；正文待精读 | 源训练辅助任务、单样本更新、预测前后顺序、online 扩展 |
| 4 | CoTTA (CVPR 2022) | 理解 CTTA 的教师与恢复机制 | 待精读 | EMA、增强平均、随机恢复、序列协议、遗忘指标 |
| 5 | NOTE (NeurIPS 2022) | 处理时间相关和类块流 | 已读官方摘要；正文待精读 | IABN、PBRS、non-IID 流构造、memory 预算 |
| 6 | EATA (ICML 2022) | 研究效率与抗遗忘 | 已读官方摘要；正文待精读 | 样本过滤阈值、Fisher 来源、反传次数、ID/OOD 权衡 |
| 7 | RoTTA (CVPR 2023) | 对齐动态工业流设置 | 待精读 | robust BN、CSTU memory、时间感知更新、类别平衡 |
| 8 | SAR (ICLR 2023) | 理解小批量和不平衡下的稳定性 | 待精读 | 样本筛选、SAM 更新、恢复策略、batch-agnostic normalization |
| 9 | MLFNet (MSSP 2026) | 建立多模态不平衡工业主干 | 待精读 | 数据划分、有限/不平衡协议、三层融合、可复现细节 |
| 10 | Balanced Meta-Softmax (NeurIPS 2020) | 建立类别先验校准基础 | 待精读 | Balanced Softmax 推导、训练/测试先验假设 |
| 11 | AdaContrast (CVPR 2022) | 研究在线对比与 memory queue | 待精读 | 伪标签修正、近邻队列、更新顺序、类不平衡敏感性 |
| 12 | RMT (CVPR 2023) | 研究渐进漂移与均值教师 | 待精读 | warm-up、源数据/原型依赖、对称交叉熵、对比项 |
| 13 | ARF (Machine Learning 2017) | 引入数据流和漂移检测视角 | 待精读 | 标签反馈、漂移检测器、后台树替换、prequential 协议 |

## 2. Tent: Fully Test-Time Adaptation by Entropy Minimization

### 2.1 元信息与阅读范围

- **主记录：** [01_paper_list.md 中的 Tent](./01_paper_list.md#2-核心-test-time-adaptation--online-tta36-篇)
- **作者：** Dequan Wang、Evan Shelhamer、Shaoteng Liu、Bruno Olshausen、Trevor Darrell。
- **正式发表：** ICLR 2021，Spotlight；论文 PDF 首页明确标注“Published as a conference paper at ICLR 2021”。
- **官方入口：** [OpenReview](https://openreview.net/forum?id=uXl3bZLkr3c)；[arXiv v3 / HTML](https://arxiv.org/html/2006.10726v3)；[arXiv PDF](https://arxiv.org/pdf/2006.10726)；[官方代码](https://github.com/DequanWang/tent)。
- **代码状态：** 官方仓库采用 MIT License；GitHub 页面显示该仓库于 2025-02-15 被作者归档为只读。仓库 README 明确说明示例代码用于解释方法，不保证逐项复现论文中的 ImageNet-C 配置。
- **本次阅读范围：** 已阅读 15 页论文 PDF 的正文与附录，并核对官方代码 README。尚未逐文件审计实现，也未在本地运行复现实验。
- **核验日期：** 2026-08-20。

### 2.2 一句话定位

**论文原文：** Tent 定义并研究 Fully Test-Time Adaptation：部署时只有预训练模型和无标签目标测试数据，不访问源数据或测试标签；通过最小化预测熵，在线更新归一化统计量和归一化层的通道级仿射参数。

**本项目理解：** Tent 是研究 Online TTA 的最低复杂度梯度更新基线。它证明“只靠模型自己的分类预测”也能在部分分布偏移下提供适配信号，但没有解决非 IID、类别不平衡、长期误差累积、多模态冲突或真实 concept drift。

### 2.3 研究背景、问题与动机

**论文原文（第 1–2 节、表 1）：**

- 源域训练好的模型在未知测试分布上会因 dataset shift 降低精度。
- 现实部署中可能因隐私、带宽、商业或计算约束而无法携带源数据，也无法立即取得目标标签。
- Fine-tuning 需要目标标签；传统 Domain Adaptation 通常联合使用源数据和目标数据；TTT 需要在源训练阶段预先加入兼容的自监督辅助任务。
- Fully TTA 则不修改源训练过程，测试时只使用模型参数与无标签目标数据优化测试损失。

作者要回答的核心问题是：**不访问源数据、不修改源训练、没有目标标签时，能否在测试过程中用一个简单且直接关联主任务的目标更新模型？**

### 2.4 核心假设

**论文原文或方法隐含条件：**

1. 模型已经完成监督训练，能输出类别概率，并且可微。
2. 在论文考察的偏移上，较低预测熵通常与较低分类错误相关；熵可作为无需标签的适配信号。
3. 一个批次中的预测可以联合优化；共享的模型参数避免对每个单点直接取得平凡的 one-hot 解。
4. 归一化层的通道级尺度与偏置足以提供一部分适配容量，同时比更新全模型更稳定、高效。

**本项目分析：** 第 2、3 条在类别极不平衡、类别成段出现、batch size 很小或模型初始预测系统性错误时可能被破坏。此时“更确定”不等于“更正确”，反而可能强化多数类和错误伪标签。

### 2.5 方法与公式

给定目标样本 `x^t`，模型输出：

```math
\hat{y}=f_\theta(x^t)
```

Tent 最小化 Shannon entropy（论文第 3.1 节）：

```math
H(\hat{y})=-\sum_c p(\hat{y}_c)\log p(\hat{y}_c)
```

归一化与仿射变换（论文第 3.2 节、图 4）：

```math
\bar{x}=\frac{x-\mu}{\sigma}, \qquad x'=\gamma\bar{x}+\beta
```

- `μ, σ`：从当前目标批次估计的归一化统计量，不通过梯度优化。
- `γ, β`：所有归一化层、所有通道的 affine scale/shift，由预测熵梯度更新。
- 其余参数 `θ \ {γ, β}`：冻结。
- 源域归一化统计量：初始化适配时丢弃，改用目标批次统计量。
- 论文指出 `γ, β` 少于模型参数的 1%，因此更新维度较低。

### 2.6 在线、离线与 episodic 流程

**论文原文（第 3.3 节）：**

1. 收集所有归一化层的 `γ, β` 交给优化器；冻结其余参数。
2. 前向传播时，用当前目标批次估计每层的 `μ, σ` 并生成当前预测。
3. 对当前预测熵反向传播，更新 `γ, β`。
4. 默认流程中，参数更新发生在当前批次预测之后，因此只影响**下一批次**；除非对当前批次重新前向传播。
5. Online adaptation 可随测试流持续迭代而不设终止；offline adaptation 可先更新模型，再重新执行推理，并可运行多个 epoch。

**对实验实现的关键含义：** 复现时必须明确是 `test-then-train` 还是“先适配后重新预测当前批次”。两者使用信息的时序不同，不能把结果混在一起比较。

### 2.7 实验设置

**论文原文（第 4 节）：**

| 任务 | 数据集/偏移 | 模型 | 主要指标 |
|---|---|---|---|
| Corruption robustness | CIFAR-10-C、CIFAR-100-C、ImageNet-C；15 种 corruption、5 个 severity | CIFAR 用 R-26；ImageNet 用 R-50；均含 BatchNorm | Classification error |
| Digit domain adaptation | SVHN → MNIST / MNIST-M / USPS；另分析 MNIST → SVHN 失败案例 | R-26 + BatchNorm | Classification error |
| Semantic segmentation | GTA → Cityscapes，simulation-to-real | HRNet-W18 | IoU |
| Source-free adaptation | VisDA-C synthetic → real | ResNet-50 | Validation error |
| Architecture analysis | CIFAR-100-C 上 SAN 与 MDEQ | SAN-10、MDEQ-large | Classification error |

优化细节：

- ImageNet：SGD with momentum，batch size 64，learning rate 0.00025。
- 其他主要分类实验：Adam，batch size 128，learning rate 0.001。
- 作者将测试顺序随机打乱，并在方法间共享同一顺序以控制变量。
- 主要对比包括 Source、adversarial DA（RG）、self-supervised DA（UDA-SS）、TTT、test-time normalization（BN）和 pseudo-labeling（PL）。

### 2.8 主要结果

以下数值均为**论文作者报告**，尚未由本项目复现：

| 场景 | Source | BN | Tent | 其他重要对照/说明 |
|---|---:|---:|---:|---|
| CIFAR-10-C severity 5，error % | 40.8 | 17.3 | **14.3** | PL 15.7；TTT 17.5 |
| CIFAR-100-C severity 5，error % | 67.2 | 42.6 | **37.3** | PL 41.2；TTT 45.0 |
| ImageNet-C，error % | 待从表格逐项归档 | 约 49.9 | **44.0 online / 42.3 offline** | 作者对比 ANT 50.2、ANT+SIN 47.4 |
| SVHN → MNIST，error %，1 epoch | 18.2 | 15.7 | **10.0** | Tent 10 epochs 为 8.2 |
| SVHN → MNIST-M，error %，1 epoch | 39.7 | 39.7 | **37.0** | 改善较小 |
| SVHN → USPS，error %，1 epoch | 19.3 | 18.0 | **16.3** | Tent 10 epochs 为 14.4 |
| GTA → Cityscapes，IoU % | 28.8 | 31.4 | **35.8** | 单图 episodic、10 次迭代为 36.4 |
| VisDA-C，validation error % | 56.1 | 未报告于该段 | **45.6** | 更新除分类器外所有层可到 39.6，但已超出标准 Tent 参数化 |

重要负结果：在较难的 **MNIST → SVHN** 偏移中，Source error 为 71.3%，Tent 反而升至 **79.8%**。作者据此指出，困难偏移仍可能需要源–目标联合优化。

### 2.9 消融和分析结论

**论文原文（第 4.3 节、表 4、图 6–7、附录 C）：**

- 只更新目标 BN 统计量不如同时优化 `γ, β`；Tent 的效果不能简单等同于 test-time normalization。
- 只更新最后一层可短期改善，但继续优化后性能下降。
- 更新完整模型参数在该消融中从未优于未适配 Source 模型，支持低维 feature modulation 的稳定性选择。
- 在目标 train 上适配、目标 test 上评估仍有改善，说明收益并非只局限于参与更新的样本。
- BN 倾向于把 corruption feature 拉回 clean reference；Tent 的特征不一定更接近 clean reference，反而更接近使用目标标签优化的 oracle，说明其变换带有任务相关性。
- 相同设置也能改善 SAN 与 MDEQ，提供了一定架构泛化证据；但这些模型仍使用可适配的归一化结构。

### 2.10 作者明确给出的局限

**论文原文（第 4.2 节和第 6 节）：**

1. Tent 在 CIFAR-10.1 和 ImageNetV2 这类自然、未知的数据重采样偏移上没有改善。
2. 在 MNIST → SVHN 的困难域偏移上产生明显负迁移。
3. Entropy objective 需要批次联合优化，不能直接对单个分类样本做 episodic 更新；语义分割单图可行是因为一个图像包含大量像素预测。
4. Tent 和 TTT 都需要对模型进行完整前向与反向计算，测试开销仍不可忽略。
5. 只适配归一化 modulation 可能容量不足；更大偏移（如 VisDA）可能需要更广的参数化。
6. 熵与 calibration 可能相互影响，更好的不确定性估计可能决定适配质量。

### 2.11 本项目的补充批判

以下是**本项目分析，不是论文作者已经验证的结论**：

- 论文为控制变量随机打乱测试顺序，并使用较大 batch；这不能代表时间相关、类别成段出现的真实工业流。
- 标准分类实验依赖 BatchNorm 和批统计。工业边缘部署常见 batch size 1、小窗口、LayerNorm/GN 或不同模态异步到达，Tent 的直接适用性需要重新验证。
- 论文主要关注 covariate/domain shift，没有单独控制动态 `P(Y)`、类别极不平衡、real concept drift、旧工况复现或长期遗忘。
- 熵最小化不会主动维持类别多样性。在健康类占绝对多数时，它可能将模糊故障样本进一步推向健康类。
- 多模态融合模型中，若只对融合后的预测做熵最小化，强模态可能掩盖弱模态或故障模态；需要分支级可靠性或跨模态一致性约束。
- 论文的 error/IoU 指标不足以评价不平衡故障诊断；必须额外报告 Macro-F1、Balanced Accuracy、G-mean 和每类召回率。

### 2.12 对多模态不平衡工业故障诊断的价值

**可直接继承：**

- 将 Tent 作为所有复杂 Online/Continual TTA 方法之前的第一梯度更新基线。
- 对振动、声学、电流等分支分别比较：只适配归一化统计、适配 `γ, β`、适配融合层和完全冻结。
- 用“参数更新少于 1%”的思路控制边缘部署内存和灾难性漂移风险。

**待验证扩展：**

- 将全局 entropy 改为类别先验校正或类别平衡 entropy，防止健康类主导。
- 仅在多个模态预测一致且可靠时执行 Tent update；发生模态冲突时冻结或降低学习率。
- 使用滑动窗口或 minority-preserving memory 形成适合 batch size 1 的稳定更新批次。
- 为 BN、GN、LN 和轻量 adapter 分别设计可比的参数更新方案，避免把收益错误归因于 BN。

### 2.13 最小复现清单

1. **模型与数据：** 先用含 BatchNorm 的单模态模型完成 Source、BN、Tent 三基线，再扩展多模态。
2. **参数控制：** 验证只有归一化层 `γ, β` 的 `requires_grad=True`；其余权重冻结。
3. **统计控制：** 明确是否丢弃源 BN running statistics，以及当前批次统计如何计算。
4. **时序控制：** 分开实现论文默认的 test-then-train 与重复前向的 adapt-then-predict，禁止混报。
5. **状态控制：** 分开报告 episodic reset、domain-level reset 和 fully online continual 三种协议。
6. **流控制：** 同时测试论文式 shuffled IID、大类块 non-IID、真实时间顺序、动态类别先验和渐进工况。
7. **不平衡指标：** 除 Accuracy/Error 外，加入 Macro-F1、Balanced Accuracy、G-mean、每类召回率。
8. **资源指标：** 报告更新参数量、反传次数、每样本延迟、吞吐和峰值显存。
9. **负迁移检查：** 对每个工况报告 `Tent - Source`，保留所有变差结果，不只报告平均收益。
10. **代码核验：** 官方仓库示例不承诺完全复现论文配置；正式复现时应把论文超参数与代码默认值逐项对照并记录差异。

### 2.14 与后续论文的阅读连接

- **NOTE / RoTTA：** 检查如何修复 Tent 在 non-IID、类别块与动态流上的脆弱性。
- **EATA / SAR：** 检查如何筛选可靠样本、控制反传和避免熵最小化坍塌。
- **CoTTA / RMT：** 检查教师–学生、恢复和长期抗遗忘机制。
- **Balanced Softmax / Logit Adjustment：** 检查类别先验校正能否与 Tent objective 兼容。
- **MLFNet / M2FN：** 确定工业多模态模型中最合适的 normalization 与适配位置。

## 3. DiagConTA: Continual Test-Time Domain Adaptation for Industrial Fault Diagnosis Under Dynamic Working Conditions

### 3.1 元信息与阅读范围

- **主记录：** [01_paper_list.md 中的 DiagConTA](./01_paper_list.md#3-多模态--多传感器工业故障诊断25-篇)。
- **作者：** Bojian Chen、Jingde Li、Qi Li、Jinchuan Qian、Xinmin Zhang、Changqing Shen、Zhihuan Song。
- **正式发表：** IEEE Transactions on Industrial Informatics，vol. 22，no. 9，pp. 8210–8221，Sep. 2026；DOI：[`10.1109/TII.2026.3691586`](https://doi.org/10.1109/TII.2026.3691586)。
- **相关代码：** [DiaConTA](https://github.com/Bojian-Chen/DiaConTA)；[PHMT](https://github.com/Bojian-Chen/PHMT)。用户转述作者建议优先参考 PHMT 的代码组织；这属于学习路线信息，不是论文中的实验结论。
- **本次阅读范围：** 已阅读用户提供 PDF 的 12 页主文；尚未系统核对 supplementary information，也未逐文件审计或运行代码，因此标记为 **B（Body）**，不能写成“完整复现”。
- **核验日期：** 2026-10-13。

### 3.2 初学者先抓住的一句话

**论文明确提出的问题：** 一个故障诊断模型在部署后依次遇到多个无标签新工况，当前阶段又不能访问源域和历史目标域原始数据时，怎样既适应当前工况，又少忘记过去工况？

**本项目理解：** DiagConTA 把工业故障诊断从“一次源域到一次目标域的迁移”推进到“多个目标工况按阶段连续到来”的 CTTA。它不是严格的逐样本、边界未知实时流：主实验知道每个目标域阶段，并能在当前阶段的数据上训练多个 epoch。

### 3.3 按图 1、图 2 读懂任务与框架

先看正文图 1（第 8211 页）比较四种范式：

| 范式 | 源数据 | 目标域 | 是否顺序适应 | DiagConTA 与它的区别 |
|---|---|---|---:|---|
| Vanilla UDA | 适配时通常可访问 | 单目标域 | 否 | DiagConTA 在目标适配期不使用源原始数据，并处理多个目标域 |
| Continual UDA | 往往仍访问源域 | 多目标域 | 是 | DiagConTA 强调 source-free target adaptation |
| Test-time / Source-free DA | 不访问源原始数据 | 常为单目标域 | 不一定 | DiagConTA 让状态跨目标域阶段持续保留，并评估遗忘 |
| Continual test-time DA | 只保留源模型/知识 | 多个无标签目标域 | 是 | 这是论文采用的任务设定 |

再看正文图 2（第 8214 页）把 DiagConTA 分成两阶段：

```text
有标签源域
  └─ CE + PCL 预训练：得到更可泛化的初始模型与源类原型
       ↓
无标签目标域 D_T1 → D_T2 → ... → D_TT
  ├─ Top-k PL：用每类高置信样本构造质心，再用 kNN 生成伪标签
  ├─ MMI：以信息最大化促进确定且总体有区分度的预测
  ├─ SR：每次梯度更新后，随机把部分参数恢复到“上一阶段模型”
  └─ PGCA：用原型引导对比对齐，隐式保持跨阶段类结构
```

### 3.4 四个关键模块分别在解决什么

| 模块 | 原文位置 | 要解决的问题 | 初学时必须问的反问题 |
|---|---|---|---|
| **PCL（Prototype Contrastive Learning）** | 第 III-B 节，式 (2)–(3) | 普通 CE 源预训练的跨域初始能力不足；让样本靠近本类原型、远离异类样本/原型 | 增益来自 CTTA 算法，还是仅来自更强源预训练？必须与相同 PCL 初始化的基线公平比较 |
| **Top-k PL** | 第 III-C 节，式 (5)–(12) | 使用全部目标样本做质心会被错误预测污染；先选每类高置信样本再拟合 kNN | 每类固定预算在真实长尾目标域是否会选入大量伪少数样本，反而污染质心？ |
| **MMI（Maximize Mutual Information）** | 第 III-C 节 | 兼顾单样本低熵与整体预测多样性，减轻全体样本坍缩到少数类别 | 真实类别本来严重不平衡时，“鼓励多样性”是否会虚构故障类别？ |
| **SR（Stochastic Recovery）** | 第 III-D1 节，式 (17)–(18) | 显式限制模型从上一阶段状态漂移过远，缓解遗忘 | 已经被污染的上一阶段模型仍会成为错误锚点；恢复概率怎样在无标签时选择？ |
| **PGCA（Prototype-Guided Contrastive Alignment）** | 第 III-D2 节 | 用源/历史类原型约束目标表征，隐式保护类结构 | 阶段边界未知或新故障出现时，旧原型何时更新、淘汰或扩展？ |

### 3.5 实验协议该怎样读

**论文主文明确报告：**

- 数据集：四个轴承数据集 **SDUST、iFLYTEK、PU Real、PU Artificial**，以及一个行星齿轮箱数据集 **WT**（第 IV-A 节）。
- 数据流：选择不同转速/负载工况并按多种顺序组成 domain scenarios；每个域被当成一个 training stage（第 IV-B、IV-C 节）。
- 评价矩阵：在每个阶段后测试已见/未见各域，构造 accuracy matrix `R`；主指标包括 final performance `A`、average performance `Ā`、average adaptation `AAD`、backward transfer `BWT`。
- 实现信息：主文报告 batch size 128、每阶段 40 epochs，并在多个 domain scenarios、10 个随机种子上汇总结果；关键超参数只在 SDUST scenario 1、一个随机种子上网格搜索（第 8218 页）。
- 对比维度：Source、普通 TTA、源自由适应和 continual test-time adaptation 方法；主文还给出消融、伪标签质量、超参数敏感性、特征可视化和 accuracy matrices。

**本项目尚待核验：** 五个数据集的完整样本划分、各 scenario 的确切域顺序、所有 baseline 的实现版本与目标域调参细节主要位于 SI；在补充材料未核对前，不补写这些数字。

### 3.6 论文已经回答了什么

以下是**论文在其阶段式实验协议下提供的证据**，不等于在所有工业流中普遍成立：

1. 源域预训练不只是固定前置步骤；更可泛化的 PCL 初始化能改善后续阶段适应。
2. 只靠低质量伪标签连续更新会积累错误；用高置信样本构造类质心可提高主实验中的伪标签质量。
3. 只追求当前域适应或只保护旧知识都不够；SR 与 PGCA分别从参数和原型结构两侧处理稳定性–可塑性。
4. CTTA 应同时看当前域适应、最终整体表现和遗忘，而不是只报告最后一个目标域 Accuracy。
5. 在论文的五个故障诊断数据集、域阶段已知的设置中，DiagConTA 对比所选基线取得较强综合表现；具体数值在本项目复现前仍标注为作者报告。

### 3.7 论文没有解决什么

**作者在正文中明确承认：**

- 当前方法假定目标域边界清晰；PGCA 依赖阶段式原型估计，在 boundary-free online 场景可能不适用（第 8221 页）。
- Top-k PL 虽不直接假定目标域类别平衡，但高度不平衡时固定的 per-class top-k budget 可能降低类质心质量（第 8220 页）。
- 未来方向是面向 real-time data streams 的 open-world continual online TTA。

**本项目进一步分析（待实验验证）：**

- 主文没有建立多模态/多传感器融合、模态缺失、异步采样或传感器可靠性协议，不能直接证明其适用于“多模态不平衡”联合场景。
- 每阶段 40 epochs、batch size 128 与严格单遍、低延迟边缘部署仍有明显距离；需要报告吞吐、显存、能耗和 test-then-train 时序。
- 任务是已知类别的 closed-set diagnosis；新故障发现、未知类拒识、维修后概念改变仍未解决。
- `A/Ā/AAD/BWT` 以 Accuracy 为核心，不足以反映少数故障；应增加 Macro-F1、Balanced Accuracy、G-mean 和每类召回率。

### 3.8 第一次学习的五步计划

1. **第 1 次（30–45 分钟）：** 只读摘要、图 1、图 2、贡献和结论；用自己的话画出“源预训练 → 目标阶段 1 → 目标阶段 2”的数据可见性。
2. **第 2 次（60 分钟）：** 按 `PCL → Top-k PL/MMI → SR/PGCA` 做四张模块卡片；每张只写“输入、输出、损失/操作、解决的缺口、依赖假设”。
3. **第 3 次（60 分钟）：** 从 accuracy matrix 推导 `A、Ā、AAD、BWT` 各在测什么；特别区分“当前域学得好”和“过去域没有忘”。
4. **第 4 次（1–2 小时）：** 读补充材料，补齐数据划分、域序列、baseline、公平性与所有超参数；未找到的信息标“待核实”，不要猜。
5. **第 5 次（代码路线）：** 先从 PHMT 的 `main.py → dataloader_domain.py → trainer/ → utils/eval*.py` 跑通一个最小 scenario，再回查 DiaConTA 仓库的论文对应实现；先复现 Source/BN Adapt/Tent，再加入完整方法。

每次阅读至少留下五条记录：**一句话问题、信息可见性、模块—缺口映射、实验协议、一个可证伪的问题**。对当前课题最直接的可证伪问题是：`固定 per-class top-k + MMI 在健康类占绝对多数且故障成段出现时，是否会制造虚假类别平衡并损害少数故障原型？`

## 4. 单篇精读模板

后续每篇论文使用以下结构，且必须标注信息类型和原文位置：

```markdown
## [论文标题]

- 主记录：链接到 01_paper_list.md
- 阅读范围：仅摘要 / 正文部分 / 正文完成、附录未查 / 全文与附录完成
- 信息类型：论文原文 / 阅读者总结 / 待验证推论 / 待核实

### 1. 研究背景与问题
### 2. 研究动机与核心假设
### 3. 方法概述
### 4. 模型结构与更新参数
### 5. 损失函数与公式
### 6. 训练、预测与适应流程
### 7. 数据集与分布偏移设置
### 8. 实验配置与评测协议
### 9. 对比基线与主要结果
### 10. 消融实验
### 11. 优点与局限
### 12. 与其他方法的关系
### 13. 对 Q001 和工业多模态场景的价值
### 14. 可验证扩展与待核实问题
```

## 5. 精读时的共同检查项

- 论文称为 TTA、OTTA 或 CTTA 的依据是什么；是否只是后验归类。
- 当前样本是先预测还是先用于更新；是否存在未来样本或目标标签泄漏。
- 源数据、源模型副本、源统计和 Fisher 信息分别是否可用。
- 更新哪些参数，优化器状态是否跨样本保留，何时重置。
- batch size 为 1、小批量、类别单一批次和时间相关流时是否仍可运行。
- 目标标签是否被用于调参、early stopping、模型选择或挑选 corruption severity。
- memory 的容量、采样、替换策略及其类别平衡是否依赖预测标签。
- 是否报告长期平均性能、最差时刻、旧域恢复和计算资源，而不只报告最终平均准确率。


## 2026-10-29 定向阅读与扩充队列

本轮取得/核验PDF与实际学术阅读分开记录；新条目主要为摘要或方法/协议局部阅读，未升级为全文精读。逐篇范围、目标、核心思路、适用条件与页节定位见 [文献表](../../refs/literature_20261029/LITERATURE.md)；阅读顺序和后续仅待核对的设置维度见 [阅读建议](D:/Research/zjh-TTA-Learning/docs/literature_20261029/READING_GUIDE.md)。当前按用户补充要求扩至近两年100篇，尚未进入方法或实验阶段。
