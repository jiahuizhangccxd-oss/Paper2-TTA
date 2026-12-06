# 06｜原始文献阅读与比较

> 作者直接编辑本页；AI 增删条目、状态或原文解释前展示 diff 并获确认。
> 文献获取和只读核验可按既有授权继续，不因等待本页写入确认停止全部工作。

只记录真正进入研究判断或论文论证的文献。检索结果、摘要宣传语和仅用于浏览的论文不必全部登记。

[历史100条快照](../refs/literature_20261029/RECENT_100.csv) 保留95份PDF、5条待获取的阶段状态。
[当前100条视图](../refs/directed_reading_20261029/RECENT_100_current_view.csv) 为96份PDF、4条待获取；
具体缺失条目见[当前缺失子集](../refs/directed_reading_20261029/RECENT_100_current_missing.csv)。
旧主库 manifest.csv、missing.csv 保存119条主库记录：111份PDF、8条缺失，位置见[08](08_EXECUTION.md)。
近期100条与主库119条统计范围不同且存在交集：当前96份PDF是主库111份PDF的精确路径子集，不能相加。
新存储根的123个PDF是五个正式归档目录的文件数，不代表123篇独立作品，也不代表深读数量。
取得PDF不自动升级全文核验、阅读或verified状态；历史快照及版本差异保持原样。

| Ref ID | Bib key | Verified source | Research question | Method/data | Main evidence | Limitation | Supports/refutes claim | Relation to our work | Full text checked | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| DSDA-TMech-2026 | Han2026DSDA | [IEEE DOI](https://doi.org/10.1109/TMECH.2026.3698965); [THUFDD/DSDA code](https://github.com/THUFDD/DSDA) | Online fault diagnosis under time-varying operating conditions; unlabeled online stream adaptation | Gearbox rig; six vibration channels at 12.8 kHz; four stable speeds (2000/1500/1000/500 r/min) sequentially switched at fixed 20 Nm torque; also a separate varying-torque setting | DSDA separates frequent incremental diagnostic-model updates from periodic feature-extractor contrastive updates; uses offline/online memory banks and confidence-aware dynamic temperature adjustment. Reports 0.879 average accuracy in the time-varying-speed setting; ablation compares FE, DM and DTA components | Speed experiment is sequential switching among known stable conditions, not continuous ramping; conclusion explicitly leaves unseen and continuously evolving conditions for future work. Uses vibration rather than vibration/acoustic modality comparison; class-wise Recall and fault-miss/type-confusion decomposition are not reported at the depth needed for this project | Supports the relevance of temporally ordered online diagnosis and condition-aware evaluation; does not establish continuous-speed adaptation or multimodal class-wise heterogeneity | Method/experiment-design reference for Paper2-TTA E5. Borrow time-ordered stream, event/condition timeline and time-resolved reporting. Do not transplant DSDA memory banks/DTA into core Tent-BN1d protocol. See [detailed reading note](../refs/directed_reading_20261029/cards/DSDA-TMech-2026.md) | Yes — supplied accepted manuscript, 9 pages; sections/figures/tables checked | full_text_checked |

## Status

- `to_read`
- `screened`
- `full_text_checked`
- `verified`
- `excluded`

`verified` 只用于已核验原文且能准确说明主要结果与限制的来源。排除文献时记录真实理由，不因其结论不利于当前工作而删除。

## 每个条目怎样人工填写

Ref ID/Bib key 采用稳定身份；Verified source 给出 DOI/出版原文和页码、节、表或图位置。
Research question 与 Method/data 写原作者研究什么、允许什么信息；Main evidence 写真实结果及条件；
Limitation 写原文或可核验方法边界，区分原作者限制与本综述判断。
Relation to our work 写确切重合、剩余差异与竞争解释，不能因原文未提某个词就判断未研究该机制。
Supports/refutes claim 可为空；未形成正式 claim 不需要虚构 ID。Full text checked 只能按真实阅读填写。

全文与书目保持原格式：本模板书目为 `paper/refs/references.bib`；本项目 PDF 存储与历史字段解析见 [08](08_EXECUTION.md)，
不得把尚未创建的路径写成已完成归档。统计独立工作、取得全文、深读核验分别报告。
短记录直接写表格；必要长笔记在本页按 Ref ID 附加，不创建重复 reading matrix。
