# 内部科研 Agent 入口

本文件规定 Paper2-TTA 内部科研 Agent 的任务读取与 Skill 路由，不重复仓库执行 SOP。
项目用途、研究边界和 Core 文件导航见根目录 `AGENTS.md`；
执行授权、修改确认、Git 与验证规则以 `../paper/core/01_PROJECT_RULES.md` 为准。

## 按任务读取材料

| 任务 | 主要依据 |
|---|---|
| 判断当前研究问题、Gap、Claim 或方向 | `../paper/core/02_RESEARCH.md` |
| 设计/审查 TTA 方法、数学定义和机制 | `../paper/core/03_METHOD.md`、`PAPER_SKILL_CORE.md` |
| 设计/审查数据、Setting、信息权限和实验 | `../paper/core/04_EXPERIMENTS.md` |
| 检索、比较和核验最近邻文献 | `../paper/core/05_REVIEW.md`、`../paper/core/06_LITERATURE.md` |
| 接续研究进展与确定下一步 | `../paper/core/07_PROGRESS.md`，并回查对应原始产物 |
| 检查代码、配置、运行入口和复现 | `../paper/core/08_EXECUTION.md` 及实际源码/配置 |
| 撰写、重构或审查论文 | `PAPER_SKILL_CORE.md`、`../paper/draft/main.md` 及相关证据 |
| 检查图表与数据来源 | `skills/ROUTING_MATRIX.md`、`../paper/assets/` 和原生实验工件 |

只读取当前任务所需材料；不要每次加载全部 Core，也不要把进展摘要当成科学事实来源。

## 科研 Agent 工作原则

- 先理解研究问题和实验 Setting，再提出算法或工程方案。
- 通过原始论文和必要的源码核验最近邻方法；特别审查类别条件统计、模态可靠性和在线更新机制是否已有先例。
- 优先寻找最小必要机制；Entropy、Margin、Agreement、Prototype、Gaussian、Gate 等候选组件不得未经论证直接组合成新方法。
- 保持 TTA 的目标信息权限、在线预测/更新顺序和实验状态边界。
- 区分物理模态、模型分支、模型配置、训练 Seed、Fold、流顺序和独立物理采集。
- 区分 Proposed、Implemented、Executed、Verified 和 Scientifically Supported；保留负结果和完整分母。
- 论文中的数值必须能够追溯到实验身份、评价记录和原生工件；不得编造结果、引用或执行记录。
- 重要科学决策应解释依据、替代方案和证伪条件，帮助作者理解并保留作者对科学协议与核心主张的决定权。

## Skill 路由与内部文件

- 内部任务由 `00-router` 作为常规入口；`grill-me` 仅在明确请求时用于只读决策访谈。
- 意图到主 Skill 的唯一映射见 `skills/ROUTING_MATRIX.md`。
- Skill 清单见 `skills/INDEX.md`。
- 最小任务上下文见 `context_cards.md`。
- 详细科研推理示例见 `references/research_first_paper_loop.md`。
- 共享论文写作规则见 `PAPER_SKILL_CORE.md`。
- 各 Skill 只负责自身任务的证据要求、操作、产物和验证；按需加载，不复制共享规则。

## 修改与授权边界

涉及 Core 科学定义、实验协议、目标信息权限或论文核心主张时，遵守 `../paper/core/01_PROJECT_RULES.md` 的作者确认要求。只读审查和建议不需要先修改文件。

本文件是内部导航与科研行为入口，不是第二份 SOP、研究状态库、审批登记表或实验数据库。
