# TTA/CTTA主线重筛交接

日期：2026-10-30。项目：`D:\Research\zjh-TTA-Learning`。本轮输出：`D:\Research\zjh-TTA-Learning\outputs\01a187a5-2255-7732-a0bb-41c5bbcf1a3e\tta_ctta_rescreen_20261030_v01`。

结论：**3个独立主问题S06/S05/S03＋1个条件性TTA方向S02，共4讨论候选**。S06为长期OTTA/CTTA状态问题，S05/S03为CTTA；S02单域TTA先行。其余2共同协议、2子条件、3验证场景、4暂缓扩展，共15原ID。独立不等于创新成立，适应可能不如冻结。

|交付|本地文件|
|---|---|
|15条重筛总表|[Excel](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/tta_ctta_rescreen_20261030_v01/01_RESCREEN_SETTINGS.xlsx)、[CSV](01_RESCREEN_SETTINGS.csv)、[完整Markdown](01_RESCREEN_SETTINGS.md)|
|四项压缩说明|[可上传Markdown](02_FOCUS_SETTINGS.md)、[每项一页的四页PDF](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/tta_ctta_rescreen_20261030_v01/02_FOCUS_SETTINGS.pdf)；单卡在[cards/](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/tta_ctta_rescreen_20261030_v01/cards/)|
|最近工作五维协议比较与必要定向补查|[证据与待核](03_EVIDENCE_AND_OPEN_QUESTIONS.md)、[93条定位CSV](03_EVIDENCE_REGISTER.csv)|
|只用已知事实的A/B/C与最小门槛|[数据清单](04_DATA_FEASIBILITY_CHECKLIST.md)|
|需要组内决定的选择|[讨论摘要](05_GROUP_DISCUSSION.md)|
|旧排序变化、角色去向、具体纠错|[修改说明](06_CHANGELOG.md)|
|主数据/保留检查|rescreen_registry.json；[验收JSON](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/tta_ctta_rescreen_20261030_v01/qa/final_audit.json)|

建议先读讨论摘要和四页卡，再核总表、修改说明与最近证据。下一轮给GPT上传Excel（或CSV）、02_FOCUS_SETTINGS.md、03_EVIDENCE_AND_OPEN_QUESTIONS.md、06_CHANGELOG.md即可；决定数据门槛时加04。原PDF/原始信号可按具体待核问题再提供，不必整库上传。

## 实际读取与重新核对边界

读取当前AGENTS.md、README，以及上一阶段候选registry/CSV/对应Excel结构与值、02–05说明、交接和数据来源记录；前阶段15卡JSON/关键卡文字、32列协议CSV、差异/待核、Setting依据及多模态补充用作已读证据。原输出目录分别为`D:\Research\zjh-TTA-Learning\outputs\01a187a5-2255-7732-a0bb-41c5bbcf1a3e\setting_screening_20261029_v01`与`D:\Research\zjh-TTA-Learning\outputs\01a187a5-2255-7732-a0bb-41c5bbcf1a3e\directed_reading_20261029`，不臆造路径、不覆盖。

本轮没有重新全文精读PDF或扩大检索。论文页码/公式范围沿用原partial卡及上轮5篇定向补读；这些均显式为历史证据再审，不谎称本轮重新读完。15卡仍14确认作品＋M02待映射补充，全部partial；19受保护登记/21标识待核/2旧库所有权问题不改。读取安装的project-paper-curator SKILL.md确认边界，本轮无下载/核验/归档事务，不触发归档写入。

本轮直接静态复核5个代码文件，仅相关行段，commit为既有卡登记版本；没有重新核远程HEAD或运行任何下载代码：

|文件（相对上阶段code/）|实际行段|既有commit|
|---|---|---|
|NOTE/learner/note.py|52–134|a714a2a2a9406903ba787b0bc240a95dd0342de5|
|NOTE/utils/memory.py|76–166|a714a2a2a9406903ba787b0bc240a95dd0342de5|
|meryusha__midl_tta/scripts/inference/tta_epic/tta_inference_epic.sh|58–125|49ecb07108a69c950c944507b6f71b496d8fcac0|
|meryusha__midl_tta/lightning_module.py|997–1059|49ecb07108a69c950c944507b6f71b496d8fcac0|
|he4cs__DASP/methods/dasp.py|72–166|f43db39556d9bf14e96b83ea783bb41194a6e97b|

代码SHA在qa/code_recheck_index.json；NOTE预测类PBRS/未知先验、MiDl入口/预步输出、DASP选择路径/预步输出已复核。其余代码判断沿用原范围，未核差异仍未知，不作为性能失败证据。

## 数据与待核

沿用HUST/SCARA/KAIST先前只读资料，本轮没有遍历波形或全面审计。S05严格新run HUST C/SCARA B/KAIST C；S02自然换位与反馈失真B/待证；S03缺失恢复主要构造且物理配对B；S06有限人工顺序池可限定使用，record隔离/真实生产频率仍B/C。KAIST固定速载、功率/个体混杂，SCARA非自然连续流，HUST旧分支非物理模态。不能把A当实验通过。

只需定向核NOTE/工业近邻是否已有局部缺类损害对照、回访方法与新run/权限关系、MiDl恢复协议、DASP类级反馈机制、部署资源理由。若这些已充分覆盖或关键损害不存在，优先级应下降。没有充分证据不表示无人研究。

## 验收与停止点

旧输入266个文件SHA未变；3张新工作表、15×23总表和93条定位，逐单元格比对1138项，保存后无公式/错误值，筛选/冻结窗格存在；三个表关键范围渲染查看。PDF4页，每页一个候选，Poppler逐页视觉检查；未声称原生Excel运行验证。

本轮完成重审、条件澄清、筛选和必要定向补查清单。未产生新模块、损失、算法伪代码或实验安排，未运行训练/前向/统计实验，未改训练代码/原始数据/MBGM论文/审稿回复，未混电池SOH，未调用付费API或commit/push。组内选择问题与权限后再进入方法阶段。
