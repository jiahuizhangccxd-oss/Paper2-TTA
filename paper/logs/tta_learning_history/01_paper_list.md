# 多模态不平衡工业信号故障诊断：TTA / Online Learning 核心论文清单

> 研究方向：**多模态（多传感器/信号-文本）+ 类别不平衡 + 工业故障诊断 + 部署期分布漂移**  
> 条目数：**100 篇**；最近扩展日期：**2026-10-13**
> 排序原则：不是只看会议名，而是综合考虑 **与课题的直接相关性、方法奠基性、在线/非 IID 适用性、可复现性和发表质量**。  
> 核验范围：标题、作者、年份、正式发表场所和方法摘要均由会议/期刊官网、OpenReview、PMLR、CVF、IEEE Xplore、出版社或 DOI 页面核对；本表属于“元信息 + 摘要/方法级速读”，不等同于逐页全文复审。
> 关联研究问题：[Q001](./00_research_questions.md#q001--在线测试时适应相关高质量论文调研)；概念边界与横向对比见 [02_concepts.md](./02_concepts.md)。

> **本地论文归档：** P0 必读论文的下载状态与本地阅读入口见 [`papers/00_index.md`](D:/Research/zjh-TTA-Learning/papers/00_index.md)；来源与 SHA-256 校验记录见 [`papers/download_log.md`](D:/Research/zjh-TTA-Learning/papers/download_log.md)。

> **术语说明：** Online TTA 与 CTTA 在不同论文中的使用并不完全一致。本项目统一按 [02_concepts.md](./02_concepts.md) 中的工作定义归类，同时保留每篇论文自称的任务名称。

## 1. 如何使用这份清单

### 优先级

- **P0**：第一轮必读。直接决定研究问题、基线和总体框架。
- **P1**：第二轮精读。补齐多模态融合、长尾校准、源自由适应与工程部署。
- **P2**：第三轮选读。用于扩展实验、理解理论来源和构造更完整的对比组。

编号 1–40 保留自首版清单，新增论文使用 41–100 的连续编号；**编号是稳定索引，不再等同于严格名次**，实际阅读先后以 P0/P1/P2 以及第 7 节阅读路线为准。七步速读总结见 [05_seven_step_reading_matrix.md](./05_seven_step_reading_matrix.md)，跨论文的已解决/未解决问题见 [06_problem_landscape.md](./06_problem_landscape.md)。

### 推荐的研究问题拆解

1. **测试流怎么变？** 域/工况连续变化、样本时间相关、类别先验漂移、传感器噪声与缺失模态应分别建模。
2. **无标签时凭什么更新？** 比较熵最小化、教师–学生、邻域/原型、自监督重构、对比学习和无反传适应。
3. **如何不遗忘、不塌缩？** 引入样本筛选、回放/记忆库、源模型约束、平坦极小值和随机恢复。
4. **如何照顾少数故障？** 不能只报告总体准确率；需联合 Balanced Softmax / Logit Adjustment / BCL，并报告 Macro-F1、Balanced Accuracy、G-mean、每类召回率。
5. **多模态如何落地？** 将数据级、特征级、决策级融合与 TTA 分开消融；额外测试模态缺失、异步采样和单模态退化。

---

## 2. 核心 Test-Time Adaptation / Online TTA（36 篇）

| 编号 / 优先级 | 论文与作者 | 来源、级别与链接 | 研究问题与关键方法 | 与本课题的关联 |
|---|---|---|---|---|
| **1 / P0** | **Tent: Fully Test-Time Adaptation by Entropy Minimization** — Dequan Wang, Evan Shelhamer, Shaoteng Liu, Bruno Olshausen, Trevor Darrell (2021) | **ICLR 2021，顶级 ML 会议，Spotlight**；[OpenReview](https://openreview.net/forum?id=uXl3bZLkr3c) · [arXiv PDF](https://arxiv.org/pdf/2006.10726) · [代码](https://github.com/DequanWang/tent) · [精读笔记](./03_reading_notes.md#2-tent-fully-test-time-adaptation-by-entropy-minimization) | Fully TTA 奠基基线：只用当前无标签测试数据，通过预测熵最小化更新归一化统计及 BN 的仿射参数。 | 必须实现的第一基线；可直接检验振动/声学/电流等模态在工况漂移下是否能靠轻量在线更新获益。注意小批次和类别不平衡可能导致坍塌。 |
| **2 / P0** | **Continual Test-Time Domain Adaptation (CoTTA)** — Qin Wang, Olga Fink, Luc Van Gool, Dengxin Dai (2022) | **CVPR 2022，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content/CVPR2022/html/Wang_Continual_Test-Time_Domain_Adaptation_CVPR_2022_paper.html) · [PDF](https://openaccess.thecvf.com/content/CVPR2022/papers/Wang_Continual_Test-Time_Domain_Adaptation_CVPR_2022_paper.pdf) | 面向连续变化目标域；用 EMA 教师、增强平均预测和随机参数恢复减少伪标签误差累积与灾难性遗忘。 | 与长期运行设备的连续工况切换最接近；可将不同传感器增强、教师置信度和源权重恢复改造成多模态版本。 |
| **3 / P0** | **NOTE: Robust Continual Test-time Adaptation Against Temporal Correlation** — Taesik Gong et al. (2022) | **NeurIPS 2022，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper_files/paper/2022/hash/ae6c7dbd9429b3a75c41b5fb47e57c9e-Abstract-Conference.html) · [代码](https://github.com/TaesikGong/NOTE) | 指出现实测试流非 IID、类别会成段出现；提出 Instance-Aware BN 与 Prediction-Balanced Reservoir Sampling。 | **高度关键**：工业故障流通常时间相关且健康类占绝对多数；PBRS 可作为类别平衡记忆库的直接原型。 |
| **4 / P0** | **Efficient Test-Time Model Adaptation without Forgetting (EATA)** — Shuaicheng Niu et al. (2022) | **ICML 2022，顶级 ML 会议，正式录用**；[PMLR](https://proceedings.mlr.press/v162/niu22a.html) · [PDF](https://proceedings.mlr.press/v162/niu22a/niu22a.pdf) · [代码](https://github.com/mr-eggplant/EATA) | 过滤高熵和冗余样本以减少反传；用 Fisher 正则保护重要参数，降低对源知识的遗忘。 | 适合高频传感器流和受限边缘设备；样本筛选还可防止大量重复健康样本淹没稀有故障。 |
| **5 / P0** | **Robust Test-Time Adaptation in Dynamic Scenarios (RoTTA)** — Longhui Yuan, Binhui Xie, Shuang Li (2023) | **CVPR 2023，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content/CVPR2023/html/Yuan_Robust_Test-Time_Adaptation_in_Dynamic_Scenarios_CVPR_2023_paper.html) · [代码](https://github.com/BIT-DA/RoTTA) | 定义 Practical TTA：分布连续变化且采样相关；结合鲁棒 BN、兼顾时效性/不确定性/类别平衡的记忆库及时间感知教师–学生更新。 | 几乎覆盖本课题的“在线 + 非 IID + 不平衡”三重困难；建议作为主方法最强相关基线之一。 |
| **7 / P0** | **Towards Stable Test-Time Adaptation in Dynamic Wild World (SAR)** — Shuaicheng Niu et al. (2023) | **ICLR 2023，顶级 ML 会议，Oral**；[OpenReview](https://openreview.net/forum?id=g2YraF75Tj) · [arXiv](https://arxiv.org/abs/2302.12400) · [代码](https://github.com/mr-eggplant/SAR) | 研究混合偏移、小批次和在线标签不平衡下的失稳；采用可靠样本筛选与 sharpness-aware entropy minimization，并偏好 batch-agnostic normalization。 | 直接针对工业小批次、类别先验变化与模型坍塌；可用于判断 BN 是否应替换为 GN/LN，以及是否需要梯度范数/熵双重门控。 |
| **8 / P0** | **Test-Time Training with Self-Supervision for Generalization under Distribution Shifts (TTT)** — Yu Sun et al. (2020) | **ICML 2020，顶级 ML 会议，正式录用**；[PMLR](https://proceedings.mlr.press/v119/sun20b.html) · [PDF](https://proceedings.mlr.press/v119/sun20b/sun20b.pdf) | 训练时联合主任务和自监督辅助任务；测试时在单个无标签样本上优化辅助目标，再执行主任务预测。 | 为工业信号设计物理一致的自监督任务提供范式，例如掩码重构、跨模态预测、时序排序或频带恢复。 |
| **9 / P0** | **Contrastive Test-Time Adaptation (AdaContrast)** — Dian Chen, Dequan Wang, Trevor Darrell, Sayna Ebrahimi (2022) | **CVPR 2022，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content/CVPR2022/html/Chen_Contrastive_Test-Time_Adaptation_CVPR_2022_paper.html) · [代码](https://github.com/DianCh/AdaContrast) | 目标域对比学习 + 在线伪标签 + memory queue；用目标特征近邻软投票修正伪标签。 | 很适合扩展为跨模态对比 TTA；但记忆库必须防止健康类占满，并避免把未知故障强行贴到已知类。 |
| **12 / P0** | **Robust Mean Teacher for Continual and Gradual Test-Time Adaptation (RMT)** — Mario Döbler, Robert A. Marsden, Bin Yang (2023) | **CVPR 2023，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content/CVPR2023/html/Dobler_Robust_Mean_Teacher_for_Continual_and_Gradual_Test-Time_Adaptation_CVPR_2023_paper.html) · [代码](https://github.com/mariodoebler/test-time-adaptation) | 以均值教师处理连续/渐进漂移；用对称交叉熵降低噪声伪标签影响，并用对比学习将目标特征拉回源域结构。 | 可对应设备从轻微退化到严重故障的渐进过程；对称损失和跨模态对比可分别处理伪标签噪声与模态一致性。 |
| **13 / P1** | **EcoTTA: Memory-Efficient Continual Test-Time Adaptation via Self-Distilled Regularization** — Junha Song, Jungsoo Lee, In So Kweon, Sungha Choi (2023) | **CVPR 2023，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content/CVPR2023/html/Song_EcoTTA_Memory-Efficient_Continual_Test-Time_Adaptation_via_Self-Distilled_Regularization_CVPR_2023_paper.html) · [PDF](https://openaccess.thecvf.com/content/CVPR2023/papers/Song_EcoTTA_Memory-Efficient_Continual_Test-Time_Adaptation_via_Self-Distilled_Regularization_CVPR_2023_paper.pdf) | 冻结主干，仅训练轻量 meta networks；自蒸馏约束其输出不要偏离源模型，从而降低激活内存、遗忘和误差累积。 | 适合嵌入式诊断与多分支模态网络；可比较“全模型更新、归一化更新、适配器更新”的内存–精度权衡。 |
| **16 / P1** | **Test-Time Adaptation via Self-Training with Nearest Neighbor Information (TAST)** — Minguk Jang, Sae-Young Chung, Hye Won Chung (2023) | **ICLR 2023，顶级 ML 会议，正式录用**；[ICLR 官方列表](https://iclr.cc/virtual/2023/papers.html) · [arXiv](https://arxiv.org/abs/2207.10792) · [代码](https://github.com/mingukjang/TAST) | 冻结特征提取器，在顶部加入多个轻量适配模块；利用近邻支持集构造伪标签，并匹配原型分布后集成预测。 | 与少数类原型、故障簇和多模态邻域天然兼容；需特别研究记忆库的类平衡和跨工况近邻可靠性。 |
| **17 / P1** | **Test-Time Model Adaptation with Only Forward Passes (FOA)** — Shuaicheng Niu, Chunyan Miao, Guohao Chen, Pengcheng Wu, Peilin Zhao (2024) | **ICML 2024，顶级 ML 会议，正式录用**；[PMLR](https://proceedings.mlr.press/v235/niu24a.html) · [代码](https://github.com/mr-eggplant/FOA) | 不修改模型权重、不依赖反传；用无梯度 CMA-ES 优化输入 prompt，并通过激活平移对齐源/目标统计。 | 面向量化、固化或不支持反传的工业边缘硬件；可把 prompt 改造成可学习的信号校准/模态门控参数。 |
| **21 / P1** | **Test-Time Training with Masked Autoencoders** — Yossi Gandelsman, Yu Sun, Xinlei Chen, Alexei A. Efros (2022) | **NeurIPS 2022，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper_files/paper/2022/hash/bcdec1c2d60f94a93b6e36f937aa0530-Abstract-Conference.html) · [PDF](https://proceedings.neurips.cc/paper_files/paper/2022/file/bcdec1c2d60f94a93b6e36f937aa0530-Paper-Conference.pdf) | 使用掩码自编码作为单样本测试时自监督任务，并从偏差–方差角度解释其增益。 | 可迁移为时域片段、频谱块或模态掩码重构；是“缺失模态 + 测试时适应”很自然的结合点。 |
| **22 / P1** | **MEMO: Test Time Robustness via Adaptation and Augmentation** — Marvin Zhang, Sergey Levine, Chelsea Finn (2022) | **NeurIPS 2022，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper_files/paper/2022/hash/fc28053a08f59fccb48b11f2e31e81c7-Abstract-Conference.html) | 对单个测试样本做多种增强，最小化增强后平均预测的熵；不要求改变源训练流程。 | 可系统比较工业信号增强是否保持故障语义；适合小批次，但多次增强和全参数更新的延迟需评估。 |
| **23 / P1** | **Parameter-Free Online Test-Time Adaptation (LAME)** — Malik Boudiaf, Romain Mueller, Ismail Ben Ayed, Luca Bertinetto (2022) | **CVPR 2022，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content/CVPR2022/html/Boudiaf_Parameter-Free_Online_Test-Time_Adaptation_CVPR_2022_paper.html) · [代码](https://github.com/fiveai/LAME) | 不更新模型参数，而以 Laplacian Adjusted Maximum-likelihood Estimation 优化批内输出；强调超参数失配时的可靠性。 | 作为低风险、低开销对照很有价值；但依赖批内图结构，须检验时间相关或单类批次是否破坏假设。 |
| **34 / P2** | **Test-Time Classifier Adjustment Module for Model-Agnostic Domain Generalization (T3A)** — Yusuke Iwasawa, Yutaka Matsuo (2021) | **NeurIPS 2021，顶级 ML 会议，正式录用**；[OpenReview/PDF](https://openreview.net/pdf?id=e_yvNqkJKAW) | 不反传；用在线无标签数据和源分类器构造类原型，仅调整最终线性分类决策。 | 与长尾故障分类器重平衡、原型更新结合简单；可作为“冻结多模态编码器，仅适配分类头”的高效基线。 |
| **41 / P0** | **TTT++: When Does Self-Supervised Test-Time Training Fail or Thrive?** — Yuejiang Liu, Parth Kothari, Bastien van Delft, Baptiste Bellot-Gurlet, Taylor Mordan, Alexandre Alahi (2021) | **NeurIPS 2021，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper/2021/hash/b618c3210e934362ac261db280128c22-Abstract.html) | 分析原始 TTT 何时失效，并通过训练对齐、特征对齐与在线适应提高辅助任务和主任务的一致性。 | 指导工业信号自监督任务的选择，避免“重建/排序损失下降但故障识别反而变差”。 |
| **42 / P0** | **Test Time Adaptation via Conjugate Pseudo-labels** — Sachin Goyal, Mingjie Sun, Aditi Raghunathan, J. Zico Kolter (2022) | **NeurIPS 2022，顶级 ML 会议，正式录用**；[官方页](https://papers.neurips.cc/paper_files/paper/2022/hash/28e9eff897f98372409b40ae1ed3ea4c-Abstract-Conference.html) · [代码](https://github.com/locuslab/tta_conjugate) | 从训练损失的凸共轭推导测试时无监督损失，并解释为特定 soft pseudo-label 自训练。 | 为不同故障损失（包括长尾损失）设计匹配的 TTA 目标，而不是默认套用熵最小化。 |
| **43 / P1** | **A Versatile Framework for Continual Test-Time Domain Adaptation: Balancing Discriminability and Generalizability** — Xu Yang, Xuan Chen, Moqi Li, Kun Wei, Cheng Deng (2024) | **CVPR 2024，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content/CVPR2024/html/Yang_A_Versatile_Framework_for_Continual_Test-Time_Domain_Adaptation_Balancing_Discriminability_CVPR_2024_paper.html) | 以自适应阈值、源模型修正、多样性记分和软参数对齐同时提高当前域判别性与未来域泛化。 | 适合研究工业连续工况中“当前适应收益”和“后续域可迁移性”的冲突。 |
| **44 / P1** | **MECTA: Memory-Economic Continual Test-Time Model Adaptation** — Junyuan Hong, Lingjuan Lyu, Jiayu Zhou, Michael Spranger (2023) | **ICLR 2023，顶级 ML 会议，正式录用**；[项目页](https://jyhong.gitlab.io/publication/mecta2023/) · [代码](https://github.com/SonyAI/MECTA) | 用自适应归一化、选择性停止反传缓存、剪枝与参数恢复降低 CTTA 峰值内存。 | 多传感器分支网络显存压力更大；应联合报告准确率、峰值显存、延迟和能耗。 |
| **45 / P0** | **TTN: A Domain-Shift Aware Batch Normalization in Test-Time Adaptation** — Hyesu Lim, Byeonggeun Kim, Jaegul Choo, Sungha Choi (2023) | **ICLR 2023，顶级 ML 会议，正式录用**；[arXiv](https://arxiv.org/abs/2302.05155) · [项目页](https://sites.google.com/view/ttn-test-time-normalization/home) | 按层/通道域偏移敏感性插值源 BN 与目标批统计，减少小批次和非 IID 流下的统计失真。 | 可检验不同工业信号层对转速、负载及传感器噪声的敏感性，但依赖 BN 架构。 |
| **46 / P0** | **DELTA: Degradation-Free Fully Test-Time Adaptation** — Bowen Zhao, Chen Chen, Shu-Tao Xia (2023) | **ICLR 2023，顶级 ML 会议，正式录用**；[OpenReview PDF](https://openreview.net/pdf?id=eGm22rqG93) · [arXiv](https://arxiv.org/abs/2301.13018) | 用 Test-time Batch Renormalization 修正统计估计，并以 Dynamic Online re-weighting 缓解时间相关和类别不平衡造成的更新偏置。 | 直接连接“非 IID + 类别不平衡 + TTA”，应作为工业健康类占多数场景的重要基线。 |
| **47 / P1** | **DomainAdaptor: A Novel Approach to Test-Time Adaptation** — Jian Zhang, Lei Qi, Yinghuan Shi, Yang Gao (2023) | **ICCV 2023，顶级视觉会议，正式录用**；[CVF PDF](https://openaccess.thecvf.com/content/ICCV2023/papers/Zhang_DomainAdaptor_A_Novel_Approach_to_Test-time_Adaptation_ICCV_2023_paper.pdf) · [代码](https://github.com/koncle/DomainAdaptor) | AdaMixBN 动态融合源/目标统计，Generalized Entropy Minimization 改善少数据目标域适配。 | 可改造成传感器分支专属 adapter，并测试单样本或极小批次工业流。 |
| **48 / P1** | **ViDA: Homeostatic Visual Domain Adapter for Continual Test Time Adaptation** — Jiaming Liu et al. (2024) | **ICLR 2024，顶级 ML 会议，正式录用**；[ICLR 官方页](https://proceedings.iclr.cc/paper_files/paper/2024/hash/d3e38662377dcce6203f4bb91b2a9b03-Abstract-Conference.html) | 以高秩/低秩 adapter 分担域特有与域共享知识，并用 Homeostatic Knowledge Allotment 协调二者。 | 可映射为多传感器共享/专属适配支路，研究参数高效的稳定性–可塑性平衡。 |
| **49 / P1** | **AETTA: Label-Free Accuracy Estimation for Test-Time Adaptation** — Taeckyung Lee, Sorn Chottananurak, Taesik Gong, Sung-Ju Lee (2024) | **CVPR 2024，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content/CVPR2024/html/Lee_AETTA_Label-Free_Accuracy_Estimation_for_Test_Time_Adaptation_CVPR_2024_paper.html) · [代码](https://github.com/taeckyung/AETTA) | 用适配模型与 dropout 推理的预测分歧，在无标签、无源数据条件下估计当前准确率并触发恢复。 | 解决工业部署无法用目标标签监控 TTA 的关键缺口，可作为在线报警/回滚控制器。 |
| **50 / P1** | **Universal Test-Time Adaptation Through Weight Ensembling, Diversity Weighting, and Prior Correction (ROID)** — Robert A. Marsden, Mario Döbler, Bin Yang (2024) | **WACV 2024，同行评审视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content/WACV2024/html/Marsden_Universal_Test-Time_Adaptation_Through_Weight_Ensembling_Diversity_Weighting_and_Prior_WACV_2024_paper.html) | 用确定性/多样性权重、源–适配模型权重平均及类别先验修正覆盖静态、动态与时间相关 TTA。 | 与工业类先验漂移高度相关；需防止“强制多样性”在健康类真实占多数时产生虚假故障。 |
| **51 / P1** | **COME: Test-Time Adaption by Conservatively Minimizing Entropy** — Qingyang Zhang, Yatao Bian, Xinke Kong, Peilin Zhao, Changqing Zhang (2025) | **ICLR 2025，顶级 ML 会议，正式录用**；[ICLR 官方页](https://proceedings.iclr.cc/paper_files/paper/2025/hash/2ea18fdc667e0ef2ad82b2b4d65147ad-Abstract-Conference.html) · [arXiv](https://arxiv.org/abs/2410.10894) | 显式建模预测不确定性，以保守熵最小化抑制不可靠样本上的过度置信和模型坍塌。 | 可把约束强度与漂移检测联动：突变时提高可塑性，稳定期增强安全保护。 |
| **52 / P1** | **Entropy is not Enough for Test-Time Adaptation: From the Perspective of Disentangled Factors (DeYO)** — Jonghyun Lee et al. (2024) | **ICLR 2024，顶级 ML 会议，正式录用**；[ICLR 官方页](https://proceedings.iclr.cc/paper_files/paper/2024/hash/cd0665986c1e9c15f6569ac944bcf88a-Abstract-Conference.html) | 用破坏对象后的预测差 PLPD 识别依赖形状而非虚假因素的样本，再联合熵进行筛选和加权。 | 工业信号可将视觉遮挡替换为时间片、频带或传感器通道遮挡，检验可靠样本选择。 |
| **53 / P1** | **Exploiting the Intrinsic Neighborhood Structure for Source-Free Domain Adaptation (NRC)** — Shiqi Yang, Yaxing Wang, Joost van de Weijer, Luis Herranz, Shangling Jui (2021) | **NeurIPS 2021，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper_files/paper/2021/hash/f5deaeeae1538fb6c45901d524ee2f98-Abstract.html) · [代码](https://github.com/Albert0147/NRC_SFDA) | 通过互惠近邻、扩展邻域与自正则利用目标域内在流形结构。 | 为故障状态邻域与有限记忆库提供强基线，但全目标域 memory bank 不等于严格在线。 |
| **54 / P1** | **Attracting and Dispersing: A Simple Approach for Source-Free Domain Adaptation (AaD)** — Shiqi Yang, Yaxing Wang, Kai Wang, Shangling Jui, Joost van de Weijer (2022) | **NeurIPS 2022，顶级 ML 会议，正式录用**；[论文](https://papers.nips.cc/paper_files/paper/2022/file/26300457961c3e056ea61c9d3ebec2a4-Paper-Conference.pdf) · [代码](https://github.com/Albert0147/AaD_SFDA) | 同时吸引局部相似目标样本、分散远邻预测，兼顾判别性与类别多样性。 | 在真实长尾故障流上分散项可能违背类别先验，适合与 prior-aware 权重结合。 |
| **55 / P2** | **Generalized Source-Free Domain Adaptation** — Shiqi Yang, Yaxing Wang, Joost van de Weijer, Luis Herranz, Shangling Jui (2021) | **ICCV 2021，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content/ICCV2021/html/Yang_Generalized_Source-Free_Domain_Adaptation_ICCV_2021_paper.html) | 要求适配后同时保持源域与目标域能力，将只看目标性能的 SFDA 扩展为统一模型评测。 | 可为 CTTA 的稳定性–可塑性评价提供思路，但通常离线访问完整目标域。 |
| **56 / P1** | **Test-Time Prompt Tuning for Zero-Shot Generalization in Vision-Language Models (TPT)** — Manli Shu et al. (2022) | **NeurIPS 2022，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper_files/paper/2022/hash/5bf2b802e24106064dc547ae9283bb0c-Abstract-Conference.html) | 对单个测试样本的增强视图做置信筛选并最小化边际熵，在线优化 CLIP 文本 prompt。 | 为“信号 + 文本知识”故障诊断提供轻量适配路线，但需要工业语义标签与可靠文本编码器。 |
| **57 / P1** | **Align Your Prompts: Test-Time Prompting with Distribution Alignment for Zero-Shot Generalization (PromptAlign)** — Jameel Abdul Samadh et al. (2023) | **NeurIPS 2023，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper_files/paper/2023/hash/fe8debfd5a36ada52e038c8b2078b2ce-Abstract-Conference.html) | 以代理源统计对齐单样本目标特征，并联合优化视觉/文本 prompt。 | 可把源统计替换为设备健康基准统计，研究多模态 prompt 在未知工况下的适配。 |
| **58 / P1** | **Historical Test-Time Prompt Tuning for Vision Foundation Models (HisTPT)** — Jingyi Zhang, Jiaxing Huang, Xiaoqin Zhang, Ling Shao, Shijian Lu (2024) | **NeurIPS 2024，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper_files/paper/2024/hash/178ae4ba29022eb7bf509c2e27bc8ab8-Abstract-Conference.html) | 维护局部、难样本和全局三类知识库，并自适应检索历史知识约束持续 prompt 更新。 | 对应工业历史工况记忆；必须加入类别平衡和隐私预算，防止健康样本淹没故障知识。 |
| **59 / P1** | **Frustratingly Easy Test-Time Adaptation of Vision-Language Models (ZERO)** — Matteo Farina, Gianni Franchi, Giovanni Iacca, Massimiliano Mancini, Elisa Ricci (2024) | **NeurIPS 2024，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper_files/paper/2024/hash/e92cb6f981a2cacb2a710ecaa0d7b141-Abstract-Conference.html) | 仅增强、筛选高置信预测并在零温度下聚合，无需反传即可形成强 VLM TTA 基线。 | 适合边缘设备，也提醒后续复杂方法必须与简单无梯度基线公平比较。 |
| **60 / P1** | **Dual Prototype Evolving for Test-Time Generalization of Vision-Language Models (DPE)** — Ce Zhang, Simon Stepputtis, Katia Sycara, Yaqi Xie (2024) | **NeurIPS 2024，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper_files/paper/2024/hash/38b787fc530d0b31825827e2cc306656-Abstract-Conference.html) | 在线演化视觉和文本双原型，并学习残差使两种模态持续对齐。 | 与多模态故障诊断高度契合；需验证长尾类原型是否会被多数健康样本拖偏。 |

---

## 3. 多模态 / 多传感器工业故障诊断（25 篇）

| 编号 / 优先级 | 论文与作者 | 来源、级别与链接 | 研究问题与关键方法 | 与本课题的关联 |
|---|---|---|---|---|
| **6 / P0** | **MLFNet: A Novel Multi-Level Fusion Mechanical Fault Diagnosis Network under Limited and Imbalanced Datasets Using Multi-Source Information** — Yue Yu, Hamid Reza Karimi, Marek Pawelczyk (2026) | **Mechanical Systems and Signal Processing, Vol. 243，高水平机械信号处理期刊，正式发表**；[出版社全文页](https://www.sciencedirect.com/science/article/pii/S0888327025013755) · [DOI](https://doi.org/10.1016/j.ymssp.2025.113674) | 在 limited & imbalanced 条件下统一数据级、特征级、决策级融合；包含信号图像化、动态多尺度提取、层次特征融合和双分类器加权。 | **与课题最直接匹配的工业论文**。应重点复现其数据构造、三层融合和不平衡协议，再加入 Online TTA/非 IID 流，形成清晰增量。 |
| **10 / P0** | **T2MFDF: An LLM-Enhanced Multimodal Fault Diagnosis Framework Integrating Time-Series and Textual Data** — Jiajing Zhou, Yuanjun Guo, Zhile Yang, Jinning Yang, Zhao An, Kang Li, Seán F. McLoone (2025) | **IEEE Transactions on Instrumentation and Measurement, Vol. 74，高水平仪器测量期刊，正式发表**；[IEEE Xplore](https://ieeexplore.ieee.org/abstract/document/11052760) · [DOI](https://doi.org/10.1109/TIM.2025.3583374) | 融合振动时序与文本描述；用 BERT/LLM 表示故障语义，并加入多模态数据增强，评估跨数据集迁移。 | 提供“信号 + 文本/维修知识”路线；可进一步研究目标工况无标签时的跨模态一致性 TTA，以及文本先验对少数故障的帮助。 |
| **14 / P1** | **M2FN: An End-to-End Multi-Task and Multi-Sensor Fusion Network for Intelligent Fault Diagnosis** — Jian Cui, Ping Xie, Xiao Wang, Jing Wang, Qun He, Guoqian Jiang (2022) | **Measurement, Vol. 204，高水平测量与信号期刊，正式发表**；[出版社页面](https://www.sciencedirect.com/science/article/pii/S0263224122012817) · [DOI](https://doi.org/10.1016/j.measurement.2022.112085) | 端到端融合振动与电流信号，并用多任务学习提升表征判别性和鲁棒性。 | 适合作为多传感器融合主干；可在其融合层、模态分支或分类头分别挂接 TTA，比较适配位置。 |
| **18 / P1** | **A Rolling Bearing Fault Diagnosis Method Based on Multimodal Knowledge Graph** — Cheng Peng, Yanyan Sheng, Weihua Gui, Zhaohui Tang, Changyun Li (2024) | **IEEE Transactions on Industrial Informatics 20(11)，高水平工业信息期刊，正式发表**；[IEEE Xplore](https://ieeexplore.ieee.org/abstract/document/10621043) · [DOI](https://doi.org/10.1109/TII.2024.3431074) | 将振动时序、频谱和数据集描述文本构造成多模态知识图谱；用关系级联图注意网络做知识图谱补全，建模复合故障关系。 | 适合研究少数/复合故障的语义结构；知识图谱可作为 TTA 的稳定锚点，避免在线模型被多数健康样本带偏。 |
| **24 / P1** | **Fault Diagnosis of Rotating Machinery Equipped with Multiple Sensors Using Space-Time Fragments** — Xunshi Yan, Zhe Sun, Jingjing Zhao, Zhengang Shi, Chen-an Zhang (2019) | **Journal of Sound and Vibration, Vol. 456，高水平声学与振动期刊，正式发表**；[出版社页面](https://www.sciencedirect.com/science/article/pii/S0022460X19303050) · [DOI](https://doi.org/10.1016/j.jsv.2019.05.036) | 在数据级把多通道振动构造成时空片段，提取多通道轴心轨迹直方图，再以 KNN 分类；显式保留传感器间时空耦合。 | 是理解“多传感器不等于简单拼接”的基础工程论文；可把其时空耦合特征作为轻量、可解释的多模态基线。 |
| **61 / P0** | **DiagConTA: Continual Test-Time Domain Adaptation for Industrial Fault Diagnosis Under Dynamic Working Conditions** — Bojian Chen, Jingde Li, Qi Li, Jinchuan Qian, Xinmin Zhang, Changqing Shen, Zhihuan Song (2026) | **IEEE Transactions on Industrial Informatics 22(9)，高水平工业信息期刊，正式发表**；[DOI](https://doi.org/10.1109/TII.2026.3691586) · [代码 PHMT](https://github.com/Bojian-Chen/PHMT) · [代码 DiaConTA](https://github.com/Bojian-Chen/DiaConTA) | 源域用 PCL 获得可泛化初始化；目标阶段联合 Top-k 伪标签、MMI、SR 与 PGCA，在不访问源/历史目标原始数据时平衡适应和遗忘。 | 当前最直接的工业 CTTA 必读论文；但依赖清晰域边界和阶段式目标域访问，尚非严格边界未知单遍在线流。 |
| **62 / P0** | **Deep Model Based Domain Adaptation for Fault Diagnosis** — W. Lu, B. Liang, Y. Cheng, D. Meng, J. Yang, T. Zhang (2017) | **IEEE Transactions on Industrial Electronics 64(3)，高水平工业期刊，正式发表**；[DOI](https://doi.org/10.1109/TIE.2016.2627020) | 较早将深度域适应用于跨工况机械故障诊断，联合学习故障判别特征和跨域一致特征。 | 是工业 UDA 到 source-free/TTA 演化的前置工作；其源/目标同时可见假设宽于部署期适应。 |
| **63 / P0** | **An Adaptive Multi-Sensor Data Fusion Method Based on Deep Convolutional Neural Networks for Fault Diagnosis of Planetary Gearbox** — L. Jing, T. Wang, M. Zhao, P. Wang (2017) | **Sensors 17(2)，同行评审期刊，正式发表**；[DOI](https://doi.org/10.3390/s17020414) | 用 CNN 自动提取并融合多个传感器的互补表征，减少固定手工融合权重的限制。 | 多传感器融合经典起点；应扩展到传感器退化、缺失模态、跨工况和分支更新不平衡。 |
| **64 / P1** | **A New Deep Learning Model for Fault Diagnosis With Good Anti-Noise and Domain Adaptation Ability on Raw Vibration Signals** — W. Zhang, G. Peng, C. Li, Y. Chen, Z. Zhang (2017) | **Sensors 17(2)，同行评审期刊，正式发表**；[DOI](https://doi.org/10.3390/s17020425) | 从原始振动信号学习抗噪、跨工况表征，减少手工特征依赖。 | 适合作为端到端工业诊断入门；其“domain adaptation ability”需与显式 UDA/TTA 严格区分。 |
| **65 / P1** | **Transfer Learning With Neural Networks for Bearing Fault Diagnosis in Changing Working Conditions** — R. Zhang, H. Tao, L. Wu, Y. Guan (2017) | **IEEE Access 5，同行评审期刊，正式发表**；[DOI](https://doi.org/10.1109/ACCESS.2017.2720965) | 通过参数迁移和微调复用已有工况知识，降低新工况的数据需求。 | 帮助区分监督迁移、UDA、DG 和 TTA；若目标标签参与微调则不能作为无标签适应基线。 |
| **66 / P0** | **Fault Diagnosis for Rotating Machinery Using Multiple Sensors and Convolutional Neural Networks** — M. Xia, T. Li, L. Xu, L. Liu, C. W. de Silva (2018) | **IEEE/ASME Transactions on Mechatronics 23(1)，高水平机电期刊，正式发表**；[DOI](https://doi.org/10.1109/TMECH.2017.2728371) | 将多个测点信号组织为联合输入，由 CNN 学习多传感器融合特征。 | 是“多传感器融合—分支互补—动态工况适应”链条的重要前驱；原设定通常默认传感器始终可靠。 |
| **67 / P1** | **A New Convolutional Neural Network-Based Data-Driven Fault Diagnosis Method** — L. Wen, X. Li, L. Gao, Y. Zhang (2018) | **IEEE Transactions on Industrial Electronics 65(7)，高水平工业期刊，正式发表**；[DOI](https://doi.org/10.1109/TIE.2017.2774777) | 构造二维信号表示并用 CNN 端到端学习故障类别。 | 常被后续迁移诊断用作骨干；必须警惕重叠切片后随机划分导致的训练–测试泄漏。 |
| **68 / P2** | **Preprocessing-Free Gear Fault Diagnosis Using Small Datasets With Deep Convolutional Neural Network-Based Transfer Learning** — P. Cao, S. Zhang, J. Tang (2018) | **IEEE Access 6，同行评审期刊，正式发表**；[DOI](https://doi.org/10.1109/ACCESS.2018.2837621) | 以 CNN 迁移学习缓解齿轮目标任务数据少、预处理依赖强的问题。 | 可连接小样本和长尾故障，但“小样本”不等同于“无标签”，需核对目标标签权限。 |
| **69 / P1** | **Artificial Intelligence for Fault Diagnosis of Rotating Machinery: A Review** — R. Liu, B. Yang, E. Zio, X. Chen (2018) | **Mechanical Systems and Signal Processing 108，高水平信号处理期刊，正式综述**；[DOI](https://doi.org/10.1016/j.ymssp.2018.02.016) | 梳理旋转机械智能诊断的数据、特征和模型路线。 | 适合补齐工业背景和经典数据集，但早于现代 TTA/CTTA，需要与本清单近年论文配合阅读。 |
| **70 / P0** | **Cross-Domain Fault Diagnosis of Rolling Element Bearings Using Deep Generative Neural Networks** — X. Li, W. Zhang, Q. Ding (2019) | **IEEE Transactions on Industrial Electronics 66(7)，高水平工业期刊，正式发表**；[DOI](https://doi.org/10.1109/TIE.2018.2868023) | 以生成式表征学习和分布匹配完成无标签目标域轴承诊断。 | 代表工业 UDA 的生成式路线；整批目标域和源数据访问假设仍不符合 fully test-time 部署。 |
| **71 / P0** | **Highly Accurate Machine Fault Diagnosis Using Deep Transfer Learning** — H. Shao, H. Jiang, H. Zhao, F. Wang (2019) | **IEEE Transactions on Industrial Informatics 15(4)，高水平工业信息期刊，正式发表**；[DOI](https://doi.org/10.1109/TII.2018.2864759) | 通过深层预训练、特征迁移和目标适配提高跨机器/工况诊断性能。 | 是工业 transfer learning 强基线；必须明确其目标标签和源数据权限宽于 TTA。 |
| **72 / P0** | **Deep Convolutional Transfer Learning Network: A New Method for Intelligent Fault Diagnosis of Machines With Unlabeled Data** — L. Guo, Y. Lei, S. Xing, T. Yan, N. Li (2019) | **IEEE Transactions on Industrial Electronics 66(9)，高水平工业期刊，正式发表**；[DOI](https://doi.org/10.1109/TIE.2018.2877090) | 联合卷积判别表示与域差异约束，利用无标签目标机械数据训练迁移诊断模型。 | 是工业 UDA 到 source-free/TTA 的关键桥梁；需把离线源目标联合训练改造成只保留源模型的顺序更新。 |
| **73 / P0** | **An Intelligent Fault Diagnosis Approach Based on Transfer Learning From Laboratory Bearings to Locomotive Bearings** — B. Yang, Y. Lei, F. Jia, S. Xing (2019) | **Mechanical Systems and Signal Processing 122，高水平信号处理期刊，正式发表**；[出版社页面](https://www.sciencedirect.com/science/article/pii/S0888327018308367) · [DOI](https://doi.org/10.1016/j.ymssp.2018.12.051) | 以 CNN、多层域对齐和伪标签把实验室轴承知识迁移到真实机车轴承。 | 比单一实验台跨速度更接近真实跨设备迁移；仍需扩展到长期连续现场漂移。 |
| **74 / P1** | **Multi-Layer Domain Adaptation Method for Rolling Bearing Fault Diagnosis** — X. Li, W. Zhang, Q. Ding, J.-Q. Sun (2019) | **Signal Processing 157，高水平信号处理期刊，正式发表**；[DOI](https://doi.org/10.1016/j.sigpro.2018.12.005) | 在多个网络层最小化多核 MMD，同时处理浅层统计差异与深层语义差异。 | 可研究测试时仅更新最敏感层，降低多层全量对齐的计算和超参数成本。 |
| **75 / P1** | **Deep Transfer Network for Rotating Machine Fault Analysis** — W. Qian, S. Li, X. Jiang (2019) | **Pattern Recognition 96，高水平模式识别期刊，正式发表**；[DOI](https://doi.org/10.1016/j.patcog.2019.106993) | 联合深层判别特征和跨域迁移约束处理旋转机械域偏移。 | 适合比较全局对齐与类条件结构保持，并进一步加入不平衡目标先验。 |
| **76 / P1** | **Deep Learning and Its Applications to Machine Health Monitoring** — R. Zhao, R. Yan, Z. Chen, K. Mao, P. Wang, R. X. Gao (2019) | **Mechanical Systems and Signal Processing 115，高水平信号处理期刊，正式综述**；[DOI](https://doi.org/10.1016/j.ymssp.2018.05.050) | 系统介绍 AE、DBN、CNN、RNN 等在机器健康监测中的应用。 | 为初学者建立“信号—网络—诊断任务”框架；需用近年 CTTA 和多模态论文补充。 |
| **77 / P0** | **Applications of Machine Learning to Machine Fault Diagnosis: A Review and Roadmap** — Y. Lei, B. Yang, X. Jiang, F. Jia, N. Li, A. K. Nandi (2020) | **Mechanical Systems and Signal Processing 138，高水平信号处理期刊，正式综述**；[DOI](https://doi.org/10.1016/j.ymssp.2019.106587) | 从工程问题、学习方法和真实应用障碍给出机器故障诊断路线图。 | 有助于审视随机划分、实验台数据、现场迁移和可信评测，也是提出工业 CTTA 研究问题的背景文献。 |
| **78 / P2** | **Sparse Deep Stacking Network for Fault Diagnosis of Motor** — C. Sun, M. Ma, Z. Zhao, X. Chen (2018) | **IEEE Transactions on Industrial Informatics 14(7)，高水平工业信息期刊，正式发表**；[DOI](https://doi.org/10.1109/TII.2018.2790988) | 用稀疏约束和深度堆叠结构学习有限样本下的紧凑电机故障表示。 | 可作为轻量模型背景，并启发测试时只更新少量参数/梯度的资源受限方案。 |
| **79 / P0** | **DGNSCA: A Domain Generalized Network Leveraging Similarity and Class-Conditional Contrast for Robust Fault Diagnosis of Rotating Machinery Under Unseen Operating Conditions** — C. Guo, Y. Sun (2026) | **IEEE Sensors Journal 26(4)，同行评审期刊，正式发表**；[DOI](https://doi.org/10.1109/JSEN.2025.3649745) | 结合相似性建模和类条件对比学习，在训练期不访问目标工况时学习可迁移表征。 | 是 industrial DG 而非 TTA，可作为 source-only 强基线并与在线原型更新组合。 |
| **80 / P1** | **A Lightweight Network With Dual-Mixup Data Augmentation for Fault Diagnosis of Rotating Machinery Under Unknown Operating Conditions** — X. Sun, Y. Yang, M. Tan, J. Zhu, H. Jing (2025) | **IEEE Sensors Journal 25(17)，同行评审期刊，正式发表**；[DOI](https://doi.org/10.1109/JSEN.2025.3592948) | 以轻量骨干和双 Mixup 数据增强提高未知工况泛化。 | 连接轻量部署与工业 DG；增强生成的偏移未必覆盖真实连续漂移，适合再叠加低成本 TTA。 |

---

## 4. 类别不平衡 / 长尾学习（13 篇）

| 编号 / 优先级 | 论文与作者 | 来源、级别与链接 | 研究问题与关键方法 | 与本课题的关联 |
|---|---|---|---|---|
| **11 / P0** | **Balanced Meta-Softmax for Long-Tailed Visual Recognition** — Jiawei Ren et al. (2020) | **NeurIPS 2020，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper/2020/hash/2ba61cc3a8f44143e1f2f13b2b729ab3-Abstract.html) · [PDF](https://proceedings.neurips.cc/paper_files/paper/2020/file/2ba61cc3a8f44143e1f2f13b2b729ab3-Paper.pdf) | 指出普通 Softmax 在长尾训练下产生有偏梯度；提出 Balanced Softmax，并以 Meta Sampler 学习采样率。 | 与在线标签先验漂移直接相关；应比较“固定训练先验、滑动窗口先验、记忆库先验”三种 logit 校准方式。 |
| **15 / P1** | **Long-Tail Learning via Logit Adjustment** — Aditya Krishna Menon et al. (2021) | **ICLR 2021，顶级 ML 会议，正式录用**；[ICLR 官方列表](https://iclr.cc/virtual/2021/papers.html?filter=titles) · [arXiv](https://arxiv.org/abs/2007.07314) | 根据标签频率进行训练时或后处理 logit 调整；从统计一致性角度解释 balanced error 优化。 | 实现简单，适合与任意 TTA 叠加；关键研究点是部署时类别先验未知且随时间变化时如何稳健估计。 |
| **19 / P1** | **Balanced Contrastive Learning for Long-Tailed Visual Recognition (BCL)** — Jianggang Zhu et al. (2022) | **CVPR 2022，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content/CVPR2022/html/Zhu_Balanced_Contrastive_Learning_for_Long-Tailed_Visual_Recognition_CVPR_2022_paper.html) · [PDF](https://openaccess.thecvf.com/content/CVPR2022/papers/Zhu_Balanced_Contrastive_Learning_for_Long-Tailed_Visual_Recognition_CVPR_2022_paper.pdf) | 通过 class-averaging 平衡负类梯度，并用 class-complement 让每批次包含所有类的对比参照，改善尾类表征几何。 | 可与 AdaContrast/TAST 结合，形成“类别平衡的跨模态在线对比适应”；尤其适合故障类极少且模态互补的情况。 |
| **20 / P1** | **Learning Imbalanced Datasets with Label-Distribution-Aware Margin Loss (LDAM-DRW)** — Kaidi Cao, Colin Wei, Adrien Gaidon, Nikos Arechiga, Tengyu Ma (2019) | **NeurIPS 2019，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper_files/paper/2019/hash/621461af90cadfdaf0e8d4cc25129f91-Abstract.html) · [代码](https://github.com/kaidic/LDAM-DRW) | 按类别频率设置不同分类间隔，并提出延迟重加权训练策略，先学表征、后处理不平衡。 | 为“表征学习和类别平衡分阶段”提供依据；可把源训练用 LDAM-DRW，测试阶段再用 RoTTA/SAR。 |
| **26 / P2** | **Decoupling Representation and Classifier for Long-Tailed Recognition** — Bingyi Kang et al. (2020) | **ICLR 2020，顶级 ML 会议，正式录用**；[ICLR 官方列表](https://iclr.cc/virtual_2020/papers.html?filter=keywords&search=transfer+learning) · [arXiv](https://arxiv.org/abs/1910.09217) · [代码](https://github.com/facebookresearch/classifier-balancing) | 发现自然采样可学到较好表征，而主要偏差常集中在分类器；提出表征与分类器解耦、后期重平衡分类头。 | 支持冻结多模态编码器、只在线调整分类器/原型的低风险路线；可与 T3A、Logit Adjustment 对照。 |
| **29 / P2** | **Focal Loss for Dense Object Detection** — Tsung-Yi Lin, Priya Goyal, Ross Girshick, Kaiming He, Piotr Dollár (2017) | **ICCV 2017，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content_iccv_2017/html/Lin_Focal_Loss_for_ICCV_2017_paper.html) · [PDF](https://openaccess.thecvf.com/content_ICCV_2017/papers/Lin_Focal_Loss_for_ICCV_2017_paper.pdf) | 通过调制因子降低易样本损失权重，把学习集中到难样本；原始场景是极端前景–背景不平衡。 | 工业诊断中常用但不应自动视为最优；健康类中的“难样本”可能是噪声，需与 LDAM/Balanced Softmax 做严格对比。 |
| **81 / P1** | **Online Class Imbalance Learning and Its Applications in Fault Detection** — Shuo Wang, Leandro L. Minku, Xin Yao (2013) | **International Journal of Computational Intelligence and Applications 12(4)，同行评审期刊，正式发表**；[DOI](https://doi.org/10.1142/S1469026813400014) | 把在线学习与类别不平衡联合建模，并讨论在线重采样集成在故障检测数据流中的应用。 | 与实时工业故障检测直接相关；提醒我们必须用少数类召回率、G-mean 等指标，而不能只看总体准确率。 |
| **82 / P1** | **Incremental Learning of Concept Drift from Streaming Imbalanced Data** — Gregory Ditzler, Robi Polikar (2013) | **IEEE Transactions on Knowledge and Data Engineering 25(10)，高水平数据挖掘期刊，正式发表**；[DOI](https://doi.org/10.1109/TKDE.2012.136) | 提出 Learn++.NIE 与 Learn++.CDS，在不保存旧数据的增量集成框架中同时处理概念漂移和类别不平衡。 | 是“漂移 + 不平衡”联合问题的经典起点；其监督标签与数据块假设需要改造成无标签、边界未知的工业 OTTA。 |
| **83 / P1** | **Resampling-Based Ensemble Methods for Online Class Imbalance Learning** — Shuo Wang, Leandro L. Minku, Xin Yao (2015) | **IEEE Transactions on Knowledge and Data Engineering 27(5)，高水平数据挖掘期刊，正式发表**；[DOI](https://doi.org/10.1109/TKDE.2014.2345380) | 深入分析静态/动态不平衡流，改进 OOB/UOB，并以自适应加权组合二者形成 WEOB。 | 可作为带标签数据流上界和记忆/采样策略来源；也能帮助分析健康类占多数时不同重采样方向的代价。 |
| **84 / P1** | **Class-Balanced Loss Based on Effective Number of Samples** — Yin Cui, Menglin Jia, Tsung-Yi Lin, Yang Song, Serge Belongie (2019) | **CVPR 2019，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content_CVPR_2019/html/Cui_Class-Balanced_Loss_Based_on_Effective_Number_of_Samples_CVPR_2019_paper.html) · [DOI](https://doi.org/10.1109/CVPR.2019.00949) | 用样本“有效数量”而非原始频数构造类别权重，缓解直接按逆频率重加权的过度补偿。 | 可用于源域不平衡预训练；在线阶段需研究有效数量如何在伪标签受污染、类别先验变化时稳定估计。 |
| **85 / P2** | **Long-Tailed Recognition by Routing Diverse Distribution-Aware Experts (RIDE)** — Xudong Wang, Long Lian, Zhongqi Miao, Ziwei Liu, Stella X. Yu (2021) | **ICLR 2021，顶级 ML 会议，正式录用**；[OpenReview](https://openreview.net/forum?id=D9I3drBz4UC) · [代码](https://github.com/frank-xwang/RIDE-LongTailRecognition) | 以多专家降低方差、分布感知多样性损失降低头尾偏差，并用动态路由减少推理开销。 | 多传感器分支可类比专家，但应区分“类别专家”和“模态分支”；测试时路由还需应对传感器退化与先验漂移。 |
| **86 / P1** | **Improving Calibration for Long-Tailed Recognition** — Zhisheng Zhong, Jiequan Cui, Shu Liu, Jiaya Jia (2021)；方法名：MiSLAS | **CVPR 2021，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content/CVPR2021/html/Zhong_Improving_Calibration_for_Long-Tailed_Recognition_CVPR_2021_paper.html) | 以混合采样、标签感知平滑和两阶段解耦训练同时改善长尾准确率与概率校准。 | TTA 高度依赖置信度筛选，校准失真会直接污染伪标签；因此应联合报告 ECE、Macro-F1 和尾类召回。 |
| **87 / P1** | **Parametric Contrastive Learning** — Jiequan Cui, Zhisheng Zhong, Shu Liu, Bei Yu, Jiaya Jia (2021)；方法名：PaCo | **ICCV 2021，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content/ICCV2021/html/Cui_Parametric_Contrastive_Learning_ICCV_2021_paper.html) | 把可学习的类别中心加入监督对比学习，以参数化分类目标与样本对比共同缓解长尾偏置。 | 可为多模态少数故障构造稳定类锚点，并与 AdaContrast/DiagConTA 的原型或对比目标结合；在线伪标签噪声仍是核心风险。 |

---

## 5. 域适应与域泛化基础（7 篇）

| 编号 / 优先级 | 论文与作者 | 来源、级别与链接 | 研究问题与关键方法 | 与本课题的关联 |
|---|---|---|---|---|
| **25 / P1** | **Do We Really Need to Access the Source Data? Source Hypothesis Transfer for Unsupervised Domain Adaptation (SHOT)** — Jian Liang, Dapeng Hu, Jiashi Feng (2020) | **ICML 2020，顶级 ML 会议，正式录用**；[PMLR](https://proceedings.mlr.press/v119/liang20a.html) · [代码](https://github.com/tim-learn/SHOT) | 源自由 UDA：固定源分类器，利用信息最大化和自监督伪标签更新目标特征提取器。 | 是 TTA 与传统 UDA 的重要桥梁；适合讨论模型交付后源数据不可访问的工业隐私/数据治理约束。 |
| **27 / P2** | **In Search of Lost Domain Generalization (DomainBed)** — Ishaan Gulrajani, David Lopez-Paz (2021) | **ICLR 2021，顶级 ML 会议，正式录用**；[ICLR 官方页](https://iclr.cc/virtual/2021/poster/2998) · [OpenReview](https://openreview.net/forum?id=lQdXeXDoWtI) · [代码](https://github.com/facebookresearch/DomainBed) | 统一数据集、算法和模型选择协议后，许多复杂 DG 方法未稳定超过精调 ERM；强调不能偷看目标域做模型选择。 | 对实验设计极关键：应设置严格工况留出、时间顺序划分和无目标标签调参，防止滑窗泄漏与测试集调参。 |
| **28 / P2** | **SWAD: Domain Generalization by Seeking Flat Minima** — Junbum Cha et al. (2021) | **NeurIPS 2021，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper_files/paper/2021/hash/bcb41ccdc4363c6848a1d760f26c28a0-Abstract.html) · [代码](https://github.com/khanrc/swad) | 用密集、过拟合感知的随机权重平均寻找平坦极小值，提高未知域泛化。 | 可作为源模型预训练策略，并与 SAR 的测试时 sharpness-aware 更新形成“训练前稳健 + 部署后适应”组合。 |
| **30 / P2** | **Fishr: Invariant Gradient Variances for Out-of-Distribution Generalization** — Alexandre Rame, Corentin Dancette, Matthieu Cord (2022) | **ICML 2022，顶级 ML 会议，正式录用**；[PMLR](https://proceedings.mlr.press/v162/rame22a.html) · [代码](https://github.com/alexrame/fishr) | 匹配不同源域的损失梯度方差，使局部损失景观跨域更一致。 | 可把不同设备、转速、负载或传感器布置视作源域；研究梯度不变性是否改善后续在线 TTA 稳定性。 |
| **31 / P2** | **Conditional Adversarial Domain Adaptation (CDAN)** — Mingsheng Long, Zhangjie Cao, Jianmin Wang, Michael I. Jordan (2018) | **NeurIPS 2018，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper/2018/hash/ab88b15733f543179858600245108dd8-Abstract.html) | 域判别器同时条件化于特征和类别预测，并用熵控制样本的可迁移性，解决多峰类别分布的错配。 | 适合作为“能访问源数据的离线上界/对照”；类别条件对齐比无条件边缘分布对齐更适合多故障模式。 |
| **32 / P2** | **Maximum Classifier Discrepancy for Unsupervised Domain Adaptation (MCD)** — Kuniaki Saito, Kohei Watanabe, Yoshitaka Ushiku, Tatsuya Harada (2018) | **CVPR 2018，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content_cvpr_2018/html/Saito_Maximum_Classifier_Discrepancy_CVPR_2018_paper.html) | 两个分类器先最大化目标样本预测差异以发现源支持集外样本，再让特征生成器最小化差异以对齐任务决策边界。 | 双分类器思想可迁移到多模态分支不一致度、未知工况检测和不确定样本筛选。 |
| **33 / P2** | **Domain-Adversarial Training of Neural Networks (DANN)** — Yaroslav Ganin et al. (2016) | **Journal of Machine Learning Research 17(59)，顶级 ML 期刊，正式发表**；[JMLR](https://www.jmlr.org/papers/v17/15-239.html) · [PDF](https://www.jmlr.org/papers/volume17/15-239/15-239.pdf) | 用梯度反转层联合优化任务分类和域混淆，学习对域不可辨、对任务可辨的表征。 | 工业跨工况/跨设备适应的经典起点；也是判断 Online TTA 相比可访问源数据 UDA 付出多少性能代价的基线。 |

---

## 6. Continual / Online Learning 与 Data Stream（19 篇）

| 编号 / 优先级 | 论文与作者 | 来源、级别与链接 | 研究问题与关键方法 | 与本课题的关联 |
|---|---|---|---|---|
| **35 / P2** | **Dark Experience for General Continual Learning: A Strong, Simple Baseline (DER/DER++)** — Pietro Buzzega et al. (2020) | **NeurIPS 2020，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper/2020/hash/b704ea2c39778f07c617f6b7ce480e9e-Abstract.html) · [代码](https://github.com/aimagelab/mammoth) | 在任务边界模糊、类别/域渐变的数据流中，用 reservoir replay 保存历史样本及旧 logits，通过蒸馏式一致性降低遗忘。 | 可为 Online TTA 的记忆库加入“历史 logits”而不只存伪标签；需要考虑无真标签场景下 DER++ 的限制。 |
| **36 / P2** | **Online Continual Learning with Maximally Interfered Retrieval (MIR)** — Rahaf Aljundi et al. (2019) | **NeurIPS 2019，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper/2019/hash/15825aee15eb335cc13f9b559f166ee8-Abstract.html) · [代码](https://github.com/optimass/Maximally_Interfered_Retrieval) | 不随机回放，而优先检索将在下一次参数更新中受干扰最大的记忆样本。 | 可把有限工业记忆预算集中到易遗忘的少数故障或旧工况；代价是额外的候选打分和梯度估计。 |
| **37 / P2** | **Gradient Episodic Memory for Continual Learning (GEM)** — David Lopez-Paz, Marc'Aurelio Ranzato (2017) | **NeurIPS 2017，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper/2017/hash/f87522788a2be2d171666752f97ddebb-Abstract.html) | 保存每个旧任务的少量样本，并约束新梯度不增加旧任务损失；同时提出遗忘和前/后向迁移指标。 | 为“适应新工况但不损害旧故障”提供显式约束思路；原方法依赖任务/标签，需改成伪标签或自监督损失。 |
| **38 / P2** | **Overcoming Catastrophic Forgetting in Neural Networks (EWC)** — James Kirkpatrick et al. (2017) | **PNAS 114(13)，高水平综合期刊，正式发表**；[PNAS/DOI](https://doi.org/10.1073/pnas.1611835114) | 用 Fisher 信息估计参数对旧任务的重要性，并对重要参数偏移施加二次惩罚。 | EATA 的直接思想来源；适合理解参数保护，但固定 Fisher 在长时间多模态漂移下可能过时。 |
| **39 / P2** | **Adaptive Random Forests for Evolving Data Stream Classification (ARF)** — Heitor M. Gomes et al. (2017) | **Machine Learning 106(9–10)，高水平 ML 期刊，正式发表**；[Springer/DOI](https://doi.org/10.1007/s10994-017-5642-8) | 将在线 bagging、随机特征子空间和每棵树的漂移检测/后台替换结合，处理演化数据流。 | 非深度但强有力的数据流基线；可用于低算力设备，也可用漂移检测器决定何时启动/停止神经网络 TTA。 |
| **40 / P2** | **Experience Replay for Continual Learning (CLEAR)** — David Rolnick, Arun Ahuja, Jonathan Schwarz, Timothy Lillicrap, Gregory Wayne (2019) | **NeurIPS 2019，顶级 ML 会议，正式录用**；[官方页](https://proceedings.neurips.cc/paper_files/paper/2019/hash/fa7cdfad1a5aaf8370ebeda47a1ff1c3-Abstract.html) | 在多任务强化学习中混合新数据与旧经验，结合 off-policy 学习、行为克隆和值函数一致性，平衡可塑性和稳定性。 | 虽非分类主线，但“当前流 + 历史流 + 输出一致性”的设计可帮助组织在线诊断回放；优先级低于 DER/MIR。 |
| **88 / P2** | **Mining High-Speed Data Streams** — Pedro M. Domingos, Geoff Hulten (2000) | **KDD 2000，数据挖掘旗舰会议，正式录用**；[ACM DOI](https://doi.org/10.1145/347090.347107) | 以 Hoeffding bound 构造可单遍、有限内存增量生长的决策树（VFDT），奠定高速流分类基础。 | 为工业实时流的吞吐、内存和单遍约束提供基本参照；可作为深度 TTA 之外的低成本在线基线。 |
| **89 / P2** | **Online Bagging and Boosting** — Nikunj C. Oza, Stuart J. Russell (2001) | **AISTATS 2001，重要统计机器学习会议，正式录用**；[PMLR](https://proceedings.mlr.press/r3/oza01a.html) | 用 Poisson 重采样把 batch bagging/boosting 转化为逐样本在线更新。 | 是 OOB/UOB、Leveraging Bagging 和多种流式集成的前驱；可帮助设计少数故障的动态采样频率。 |
| **90 / P2** | **Learning with Drift Detection** — João Gama, Pedro Medas, Gladys Castillo, Pedro Rodrigues (2004) | **SBIA 2004，同行评审人工智能会议，正式录用**；[Springer DOI](https://doi.org/10.1007/978-3-540-28645-5_29) | DDM 根据在线错误率及其标准差监控分布变化，在警告/漂移阈值触发数据缓存与模型重置。 | 可作为“何时启动或回滚 TTA”的监督上界；无标签工业流需要用代理误差或分布统计替代真实错误率。 |
| **91 / P2** | **Learning from Time-Changing Data with Adaptive Windowing** — Albert Bifet, Ricard Gavaldà (2007) | **SDM 2007，重要数据挖掘会议，正式录用**；[SIAM DOI](https://doi.org/10.1137/1.9781611972771.42) | ADWIN 以统计检验自适应收缩/扩张滑动窗口，检测均值变化并丢弃过时数据。 | 可控制工业 CTTA 的记忆窗口和类别先验估计周期，但高维特征、多重漂移和无标签代理量会影响误报率。 |
| **92 / P2** | **Leveraging Bagging for Evolving Data Streams** — Albert Bifet, Geoffrey Holmes, Bernhard Pfahringer (2010) | **ECML PKDD 2010，重要机器学习/数据挖掘会议，正式录用**；[Springer DOI](https://doi.org/10.1007/978-3-642-15880-3_15) | 放大在线 bagging 的重采样随机性，并结合 ADWIN 和输出码提升演化数据流上的集成性能。 | 提供“随机化集成 + 漂移检测”的成熟模板，可与多个传感器分支或轻量适配器集成对照。 |
| **93 / P1** | **A Survey on Concept Drift Adaptation** — João Gama, Indrė Žliobaitė, Albert Bifet, Mykola Pechenizkiy, Abdelhamid Bouchachia (2014) | **ACM Computing Surveys 46(4)，高水平综述期刊，正式发表**；[ACM DOI](https://doi.org/10.1145/2523813) | 系统梳理 concept drift 的定义、检测、适应、评测及突变/渐变/周期等类型。 | 是理解“工况变化不总等于同一种 domain shift”的基础；适合用来设计工业流的漂移类型与标签反馈协议。 |
| **94 / P1** | **Learning under Concept Drift: A Review** — Jie Lu, Anjin Liu, Fan Dong, Feng Gu, João Gama, Guangquan Zhang (2019) | **IEEE Transactions on Knowledge and Data Engineering 31(12)，高水平数据挖掘期刊，正式发表**；[IEEE DOI](https://doi.org/10.1109/TKDE.2018.2876857) | 从漂移检测、理解和适应三部分整理 130 余篇工作，并强调真实问题定义与评测。 | 用来检查工业 CTTA 是否只做了“域序列分类”，却没有真正评估漂移检测、延迟、恢复和长期资源消耗。 |
| **95 / P1** | **Streaming Random Patches for Evolving Data Stream Classification** — Heitor Murilo Gomes, Jesse Read, Albert Bifet (2019) | **ICDM 2019，数据挖掘旗舰会议，正式录用**；[IEEE DOI](https://doi.org/10.1109/ICDM.2019.00034) · [代码](https://github.com/hmgomes/StreamingRandomPatches) | 在在线 bagging 中联合随机样本和随机特征子空间，并为各成员配置漂移检测与替换机制。 | 对多传感器/多特征子空间的在线集成很有启发；是检验深度适配是否真正优于成熟流方法的重要基线。 |
| **96 / P2** | **iCaRL: Incremental Classifier and Representation Learning** — Sylvestre-Alvise Rebuffi, Alexander Kolesnikov, Georg Sperl, Christoph H. Lampert (2017) | **CVPR 2017，顶级视觉会议，正式录用**；[CVF](https://openaccess.thecvf.com/content_cvpr_2017/html/Rebuffi_iCaRL_Incremental_Classifier_CVPR_2017_paper.html) · [DOI](https://doi.org/10.1109/CVPR.2017.587) | 以 exemplar memory、知识蒸馏和 nearest-mean-of-exemplars 分类器实现类增量表征学习。 | 为新故障类别逐步出现提供经典基线；但依赖真实标签和类别边界，不能直接当作无监督 CTTA。 |
| **97 / P2** | **Riemannian Walk for Incremental Learning: Understanding Forgetting and Intransigence** — Arslan Chaudhry, Puneet K. Dokania, Thalaiyasingam Ajanthan, Philip H. S. Torr (2018) | **ECCV 2018，顶级视觉会议，正式录用**；[ECVA](https://www.ecva.net/papers/eccv_2018/papers_ECCV/html/Arslan_Chaudhry__Riemannian_Walk_ECCV_2018_paper.php) · [DOI](https://doi.org/10.1007/978-3-030-01252-6_33) | 提出 forgetting 与 intransigence 指标，并以 RWalk 在参数重要性约束下平衡保留旧知识和学习新任务。 | 提醒工业 CTTA 不能只报告新工况提升，还要量化无法适应与旧工况遗忘两侧；原方法仍依赖任务标签。 |
| **98 / P2** | **Orthogonal Gradient Descent for Continual Learning** — Mehrdad Farajtabar, Navid Azizan, Alex Mott, Ang Li (2020) | **AISTATS 2020，重要统计机器学习会议，正式录用**；[PMLR](https://proceedings.mlr.press/v108/farajtabar20a.html) | 把新任务梯度投影到旧任务输出梯度的正交补空间，在不保存旧样本的情况下抑制遗忘。 | 可启发多传感器分支的梯度冲突调节；无标签 TTA 中历史梯度基底如何可靠构建和压缩仍需验证。 |
| **99 / P2** | **Continual Learning with Hypernetworks** — Johannes von Oswald, Christian Henning, João Sacramento, Benjamin F. Grewe (2020) | **ICLR 2020，顶级 ML 会议，正式录用**；[ICLR 官方页](https://iclr.cc/virtual_2020/poster_SJgwNerKvB.html) · [OpenReview](https://openreview.net/forum?id=SJgwNerKvB) | 以任务条件 hypernetwork 生成目标网络权重，并正则化旧任务的权重生成结果以保持记忆。 | 提供参数生成式的工况专属模型思路；但需要任务/域身份，不符合边界未知流，必须增加在线状态发现。 |
| **100 / P2** | **GDumb: A Simple Approach that Questions Our Progress in Continual Learning** — Ameya Prabhu, Philip H. S. Torr, Puneet K. Dokania (2020) | **ECCV 2020，顶级视觉会议，正式录用**；[ECVA](https://www.ecva.net/papers/eccv_2020/papers_ECCV/html/3587_ECCV_2020_paper.php) · [DOI](https://doi.org/10.1007/978-3-030-58536-5_31) · [代码](https://github.com/drimpossible/GDumb) | 只维护类别平衡记忆，评测时从头训练；其简单强基线揭示许多 CL 协议和复杂方法可能被高估。 | 要求本课题把简单 memory-only/retrain 基线纳入对照，防止把记忆库收益误归因于复杂在线适配机制。 |

---

## 7. 建议的四阶段阅读路线

### 阶段 A：先把问题和强基线搭起来（1–2 周）

按顺序读：**DiagConTA（先做问题级速读）→ TTT → Tent → CoTTA → NOTE → EATA → RoTTA → SAR**。

产出：

- 一张统一问题设定表：是否访问源数据、是否在线、是否连续漂移、是否非 IID、是否标签先验漂移、是否允许记忆库、更新哪些参数。
- 可运行基线：Source Only、Tent、CoTTA、NOTE/RoTTA 至少四个。
- 工业流协议：按时间顺序构造健康占多数、故障成段出现、工况逐步变化的测试流。

### 阶段 B：解决多模态与不平衡（第 3–4 周）

按顺序读：**MLFNet → T2MFDF → M2FN → Balanced Softmax → Logit Adjustment → LDAM → BCL → MiSLAS → TAST/AdaContrast**。

产出：

- 多模态主干与三种融合位置：数据级、特征级、决策级。
- 不平衡策略矩阵：loss、logit、sampling、memory 四类方法分别消融。
- 跨模态一致性损失与类别平衡记忆库的初版设计。

### 阶段 C：提高长期稳定性和部署效率（第 5–6 周）

按顺序读：**RMT → EcoTTA/MECTA → FOA → AETTA → TTT-MAE → DER → MIR → RWalk/OGD → EWC**。

产出：

- 适配–遗忘曲线、累计错误、恢复到旧工况后的性能。
- 参数量、峰值内存、每样本延迟、反传次数和能耗代理指标。
- 模态缺失/传感器失效、未知故障和量化模型的压力测试。

### 阶段 D：补齐严格实验与离线对照（第 7 周以后）

按顺序读：**Concept Drift 两篇综述 → DDM/ADWIN → ARF/SRP → Learn++.NIE/OOB-UOB → DomainBed → SHOT → DANN/CDAN/MCD → SWAD/Fishr**。

产出：

- 防泄漏的数据切分与模型选择规则。
- “无适应 / 域泛化 / 离线 UDA / 源自由 UDA / Online TTA”五类设置的公平对照。
- 深度 TTA 与传统数据流模型的精度–资源 Pareto 图。

---

## 8. 最值得形成论文创新点的交叉方向

1. **Class-Prior-Aware Multimodal CTTA**：用滑动窗口/记忆库估计动态类别先验，将 Balanced Softmax 或 Logit Adjustment 融入 RoTTA/NOTE。
2. **Cross-Modal Reliable Sample Selection**：只有当振动、声学、电流或文本分支在语义上相互支持时才更新；模态冲突时降低梯度或转入保守预测。
3. **Minority-Preserving Memory**：同时优化类别平衡、时间新鲜度、不确定性和代表性，防止健康类占满 memory bank。
4. **Missing-Modality Test-Time Training**：以掩码模态重构/跨模态预测为自监督目标，在传感器失效或模态退化时在线恢复表征。
5. **Drift-Triggered Adaptation**：用 ARF/漂移检测器或特征统计变化决定何时适配，避免在稳定期无效反传和错误累积。
6. **Knowledge-Anchored TTA**：用故障知识图谱、物理特征或源类原型作为稳定锚点，限制伪标签把模型拉向错误多数类。

## 9. 实验报告最低要求

- 不只报告 Accuracy；至少加入 **Macro-F1、Balanced Accuracy、Macro Recall、G-mean、每类召回率**。
- 同时报告在线指标：**prequential accuracy、随时间性能曲线、适应前后即时性能、遗忘量、恢复旧工况性能**。
- 明确 test-then-train 还是 train-then-test；真实在线评估应先预测再用该无标签样本适配，避免未来信息泄漏。
- 保留时间顺序，禁止随机打乱测试流后宣称“online”；窗口切分不得让相邻重叠片段跨训练/测试集。
- 对每种方法报告：可否访问源数据、可否使用目标标签、记忆大小、批大小、更新参数、反传次数、学习率选择来源和是否重置模型。
- 多模态必须测试：全模态、单模态退化、随机缺失模态、连续缺失模态、模态间异步/时钟漂移。


## 2026-10-29 扩充工作入口

原编号1–100和原题录保留。用户最新要求先完成近两年100篇相关文献，再进入下一步；这一目标不同于上方历史100篇混合年份清单，不能将旧总数当作新目标完成。新增与历史候选补全的唯一当前状态记录在各库manifest，生成投影、全文入口与逐篇局部阅读依据见 [本轮文献表](../../refs/literature_20261029/LITERATURE.md)。历史M01–M10编号保留，库内UID/RID继续续编，不重编号。完成情况以 [验收/范围入口](D:/Research/zjh-TTA-Learning/docs/literature_20261029/README.md) 为准。
