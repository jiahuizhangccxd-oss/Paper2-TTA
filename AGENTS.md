# Paper2-TTA｜科研 Agent 入口

本仓库用于研究变工况下多模态工业故障诊断中的测试时适应（TTA），重点分析混合类别目标流中的类别级模态异质性、适应收益与损害，以及故障漏报（FN）和故障类型混淆（FC）的变化。

当前研究问题：RQ1 类别级模态异质性；RQ2 类别级适应收益与损害；RQ3 故障漏报（FN）与故障类型混淆（FC）的错误后果。正式 Claim 是否成立以 02_RESEARCH.md 的作者决定和证据状态为准。

执行任务前阅读 `README.md` 和 `paper/core/01_PROJECT_RULES.md`；
之后遵守所在目录的局部指令。科研状态以 `paper/core/02_RESEARCH.md` 为准，
不得根据论文大纲、历史记录或 AI 建议自行建立第二套科学定义。

## 按任务读取材料

- 项目说明与文件导航：`README.md`
- 研究问题、Research Gap、正式主张与作者决定：`paper/core/02_RESEARCH.md`
- 方法机制、数学定义与可证伪预测：`paper/core/03_METHOD.md`
- 数据划分、信息权限、实验 Setting 与评价协议：`paper/core/04_EXPERIMENTS.md`
- 文献综述范围与检索/纳入规则：`paper/core/05_REVIEW.md`
- 原始文献发现、局限与最近邻比较：`paper/core/06_LITERATURE.md`
- 基于真实产物的研究进展：`paper/core/07_PROGRESS.md`
- 实际代码、配置、运行入口与复现方式：`paper/core/08_EXECUTION.md`
- 当前论文大纲与正文：`paper/draft/main.md`
- 实验记录与证据：`paper/experiments/`
- 图表及其来源：`paper/assets/`
- 学术写作、证据和审稿规范：`.agent/PAPER_SKILL_CORE.md`

仅阅读当前任务需要的文件；编号是导航，不代表必须按顺序完成全部阶段。

## 研究边界

- 研究主线是多模态在线 TTA，不得擅自改成普通多模态分类、离线 UDA 或其他研究范式。
- 主要评价场景为混合类别目标流；记录级单类别流作为参照。
- 遵守 source-only 训练及目标端无标签适应边界；目标标签仅用于协议允许的离线评价。
- 预测/更新顺序、状态重置和参数更新范围以对应实验协议为准。
- HUSTmotor、SCARA 和轮轨轴承实验分别维护数据身份与协议；不得混用实验分母。
- HUSTmotor 的 VIB 是 X/Y/Z 三轴振动合并后的一个物理模态，ACO 为声学模态。
- HUSTmotor 动态速度 E5-A/E5-B 与轮轨轴承实测变速实验属于不同实验身份；未获作者确认不得合并或改写。

## 修改边界

`paper/core/02_RESEARCH.md` 是研究问题、正式主张、作者选择和正文入口的权威来源；
`03_METHOD.md` 与 `04_EXPERIMENTS.md` 分别记录方法定义和实验协议；
`07_PROGRESS.md` 只是进展摘要，不得反向覆盖科学决定。

AI 修改 Core 文件前，须按 `paper/core/01_PROJECT_RULES.md` 展示具体路径、理由和最小 diff，并取得作者确认。不得把候选方法、未运行实验或未核验结果写成已确认事实。

根目录 `AGENTS.md` 负责项目入口；内部科研 Agent 与 Skill 路由见 `.agent/AGENTS.md`。执行、授权、Git 和验证细则以 `paper/core/01_PROJECT_RULES.md` 为准。
