# Research Questions

本文件用于记录本项目中的核心科研问题。

---

## Q001 — 在线测试时适应相关高质量论文调研

**日期：** 2026-08-20

**状态：** 进行中

**研究方向：**

* Test-Time Adaptation (TTA)
* Online Test-Time Adaptation (OTTA)
* Online Learning
* Data Stream Learning

### 原始问题

帮我找一些在线测试时适应，即 Test-Time Adaptation、Online Test-Time Adaptation、Online Learning 和 Data Stream 等关键词相关的论文，要求发表在三大会 NeurIPS、ICML、ICLR 上，或者发表在含金量与之相当的会议或期刊上，并对会议/期刊级别进行标注。

### 研究目的

希望系统了解在线测试时适应相关领域的发展脉络，为后续：

* 文献阅读
* 方法分类
* 算法复现
* 实验设计
* 研究方向选择
* 论文选题

建立基础文献库。

### 检索关键词

核心关键词：

* Test-Time Adaptation
* Test Time Adaptation
* TTA
* Online Test-Time Adaptation
* Online TTA
* OTTA
* Continual Test-Time Adaptation
* CTTA
* Test-Time Training
* Online Learning
* Data Stream Learning
* Streaming Learning
* Concept Drift
* Distribution Shift

扩展关键词：

* Source-Free Domain Adaptation
* Source-Free Adaptation
* Continual Learning
* Online Domain Adaptation
* Unsupervised Test-Time Adaptation
* Fully Test-Time Adaptation
* Test-Time Optimization

### 论文筛选要求

优先级：

**第一优先级**

* NeurIPS
* ICML
* ICLR

**第二优先级**

与上述会议学术影响力相近，并且与本研究主题高度相关的会议或期刊，例如：

* CVPR
* ICCV
* ECCV
* AAAI
* IJCAI
* AISTATS
* JMLR
* IEEE TPAMI
* IEEE TNNLS

需要明确标注论文发表 venue。

对于仅发布于 arXiv、尚未正式发表的论文，应单独标注：

`arXiv / Preprint`

不能与正式发表论文混淆。

### 期望输出

建立一份结构化论文表，至少包含：

| 字段                | 内容                                                |
| ----------------- | ------------------------------------------------- |
| Paper             | 论文名称                                              |
| Year              | 年份                                                |
| Venue             | 会议/期刊                                             |
| Level             | 顶会/顶刊/其他                                          |
| Category          | TTA / OTTA / CTTA / Online Learning / Data Stream |
| Problem           | 解决的问题                                             |
| Core Idea         | 核心思想                                              |
| Online            | 是否在线适应                                            |
| Source Data       | 是否需要源域数据                                          |
| Update Parameters | 是否更新模型参数                                          |
| Labels            | 是否需要测试标签                                          |
| Dataset           | 主要实验数据集                                           |
| Paper             | 官方论文链接                                            |
| Code              | 官方代码                                              |

### 进一步要求

论文不能只简单罗列。

需要尝试按照技术发展关系整理，例如：

```text
Domain Adaptation
        ↓
Test-Time Training
        ↓
Test-Time Adaptation
        ↓
Fully Test-Time Adaptation
        ↓
Online / Continual Test-Time Adaptation
        ↓
Data Stream / Continual Adaptation
```

同时需要分析：

1. TTA 与 Domain Adaptation 的区别；
2. TTA 与 Test-Time Training 的区别；
3. 普通 TTA 与 Online TTA 的区别；
4. Online TTA 与 Continual TTA 的区别；
5. Online TTA 与 Online Learning 的关系；
6. Online TTA 与 Data Stream Learning 的关系；
7. Concept Drift 在其中扮演什么角色；
8. 当前主流方法分别解决了什么问题；
9. 目前仍然存在哪些研究空白。

### 最终目标

在完成论文调研后，形成：

* 一份核心论文清单；
* 一张领域发展脉络图；
* 一套方法分类体系；
* 一份代表性方法对比表；
* 一份值得优先精读的论文 Top List；
* 一份潜在研究问题清单。

后续论文调研结果存入：

`docs/01_paper_list.md`

重要概念整理到：

`docs/02_concepts.md`

精读结果存入：

`docs/03_reading_notes.md`

发现的研究空白和潜在创新点记录到：

`docs/04_research_ideas.md`

### 范围澄清与当前进度

> 本节是后续工作记录，不覆盖上方“原始问题”。

- 当前整理版本以 **多模态/多传感器、类别不平衡、工业故障诊断、部署期分布漂移** 作为 Q001 的重点应用落点，同时保留通用 TTA / OTTA / CTTA / Online Learning / Data Stream Learning 方法作为理论与算法主线。
- 已建立 [核心论文主清单](./01_paper_list.md)，当前含 100 篇，并按 TTA、工业多模态/多传感器故障诊断、不平衡学习、域适应/域泛化、Continual/Online Learning 与 Data Stream 分类；编号 1–40 保留首版稳定索引，新增条目使用 41–100。
- 已建立 [概念与方法分类](./02_concepts.md)，包含领域发展脉络、核心概念边界、代表方法对比和评测协议。
- 已建立 [精读队列与笔记模板](./03_reading_notes.md)。已于 2026-08-20 完成 Tent 的 15 页正文、附录和官方代码说明精读；已于 2026-10-13 阅读 DiagConTA 主文 12 页并记录初学路线，补充材料与代码仍待系统核对；其余论文主要处于摘要/方法级速读或待精读状态。
- 已建立 [潜在研究问题清单](./04_research_ideas.md)。其中内容均为待验证研究假设，不作为已成立结论。
- 已建立 [100 篇论文七步阅读矩阵](./05_seven_step_reading_matrix.md)，把“宏观概览—研究问题—已有缺口—方法—实验—研究脉络—批判/Idea”统一到同一记录格式。
- 已建立 [已解决/未解决问题图谱](./06_problem_landscape.md)，并单列 DiagConTA 的贡献、适用边界及其与“多模态不平衡工业信号故障诊断”的连接。
- 待完成：将 P0 论文逐篇从摘要/方法级速读升级为全文精读与代码复现；补充页码、公式、严格实验协议和运行结果；根据复现实证持续修订研究空白与优先级。


### 2026-10-29 文献范围补充（Q001，保留原问题）

用户原始补充：

> 要找100篇近两年的相关文献，再开始下一步

本轮落点为“多模态/多传感器故障诊断与TTA/CTTA结合”。以2026-10-29为基准，核验2024-10-29至2026-10-29的100篇相关作品；经典背景不计入100，预印本与正式版不重复计作品。先进行检索、合法全文获取、题录与PDF身份核验、本地整理。状态：进行中。

本轮不设计方法、不启动实验、不修改MBGM正式论文或审稿回复、不混入电池SOH、不运行论文仓库代码、不commit/push。详细范围与进度见 [文献工作入口](D:/Research/zjh-TTA-Learning/docs/literature_20261029/README.md)，关联 [文献表](../../refs/literature_20261029/LITERATURE.md) 与 [阅读建议](D:/Research/zjh-TTA-Learning/docs/literature_20261029/READING_GUIDE.md)。100篇整理完成前不自动进入Problem Setting或方法阶段。

后续优先级澄清（用户原文）：

> 主要是TTA/CTTA相关的，其次多模态

据此以近期TTA/CTTA方法和评价协议为主体，多模态TTA/CTTA及工业应用优先形成子集；纯多模态融合/DG/UDA只保留必要背景，不用于凑满数量。


### 2026-10-29 第一阶段文献交付

已按TTA/CTTA为主、多模态为次形成近24个月100篇题录：90篇新增检索、10篇沿用/补全；95份全文身份通过、5篇待获取。79个作品的强标识可在只读证据视图确认，21条保留可靠入口待映射。另外，19条已核实arXiv别名的规范字段登记受当前Skill版本保护。阅读均明确实际范围，不作为全文精读或复现实验。结果与限制见 [文献表](../../refs/literature_20261029/LITERATURE.md)、[验收报告](../../refs/literature_20261029/audit.json)。本轮停止于文献交付，未进入方法或实验阶段。
