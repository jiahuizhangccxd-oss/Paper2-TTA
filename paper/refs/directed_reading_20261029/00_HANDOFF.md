# 定向精读与 Problem Setting 证据交接

日期：2026-10-29。工作目录：`D:\Research\zjh-TTA-Learning`。

本轮输出目录：`D:\Research\zjh-TTA-Learning\outputs\01a187a5-2255-7732-a0bb-41c5bbcf1a3e\directed_reading_20261029`。

完成15张定向阅读证据卡：**14篇已确认独立作品 + 1个待映射补充M02**；同作品的预印本、正式版、跨库副本没有重复占位。3篇经典Tent/CoTTA/NOTE仅作基线，未冒充近两年新方法。每卡包括任务/物理样本/I-O shape、完整流转、更新/重置、原方法伪代码和评价边界；154条定位证据，128条差异/待核记录（并非128个已证实错误）。

本轮15卡均登记为`partial`并写明实际范围，**没有批量升级为全文精读**。原项目2026-08-20的Tent全文/附录精读历史保留；它与近期表的本轮局部阅读口径分别记录。生成笔记、PDF身份通过和代码静态阅读均不等于运行复现。

## 本地交付

|用途|文件|
|---|---|
|关键论文入选理由、与Q001的关系、此前与本轮阅读范围|[01_SELECTION.md](01_SELECTION.md)|
|可上传GPT的15卡总集，含题录、来源、A–D、伪代码和逐判断证据|[02_EVIDENCE_CARDS.md](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/02_EVIDENCE_CARDS.md)；每篇原卡在[cards/](cards/)|
|统一32列协议/I-O对照，另有阅读登记、差异待核、154条逐项证据工作表|[03_PROTOCOL_COMPARISON.xlsx](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/03_PROTOCOL_COMPARISON.xlsx)；[CSV](03_PROTOCOL_COMPARISON.csv)|
|论文—代码/论文内部差异及待核项|[04_CODE_DIFFERENCES_AND_OPEN_QUESTIONS.md](04_CODE_DIFFERENCES_AND_OPEN_QUESTIONS.md)；[逐项CSV](04_OPEN_ISSUES.csv)|
|下一轮条件维度、最近论文、证据缺口、可比性判断|[05_SETTING_EVIDENCE.md](05_SETTING_EVIDENCE.md)；[多模态补充](05_SETTING_MULTIMODAL_NOTES.md)|
|本轮实际阅读/代码检查索引|[READING_STATUS.csv](READING_STATUS.csv)；[CODE_READING_INDEX.csv](CODE_READING_INDEX.csv)|
|近期100条当前投影及当前4条缺全文|[RECENT_100_current_view.csv](RECENT_100_current_view.csv)；[RECENT_100_current_missing.csv](RECENT_100_current_missing.csv)|
|获取结果、Skill核验/归档与文件保护验收|[acquisition_followup.json](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/acquisition_followup.json)、[verification/](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/verification)、[qa/final_audit.json](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/qa/final_audit.json)|

当前原库仍为：`D:\Research\zjh-TTA-Learning\papers\topic_survey_batch01_20261019\library`。`manifest.csv`和`missing.csv`均在该目录；原100条文献表/指南/审核快照仍在`D:\Research\zjh-TTA-Learning\docs\literature_20261029`。旧RECENT_100.csv和audit保留阶段一历史，当前变化请读本轮current_view；不能把两者不同状态当隐式覆盖。

## 实际阅读范围与代码状态

下面仅列本轮实际页节。函数/行号及“取得但未读”的边界在对应卡evidence和CODE_READING_INDEX中，不把整个下载仓库都称为已检查。

|PaperID|实读PDF页节|附录/尚缺材料|代码实际状态/固定提交|
|---|---|---|---|
|DOC001|本轮PDF pp.3–5（§3、§4、§4.1），p13（附录A/B）；既有精读笔记用于背景，未声称本轮重读全部15页。|本轮读p13的附录A/B，p14–15图示未重新逐图核对。|已静态检查官方示例的适应/重置/评价入口；外部RobustBench loader/accuracy未逐文件核对；无运行。；e9e926a668d85244c66a6d5c006efbd2b82e83e8|
|EP68|1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12|读PDF p11–12全部实验设置、数据集、batch表3、运行时间表4；p9–11参考文献仅查关联，不逐篇追溯。|已静态检查官方当前commit部分文件；未运行、未安装、未前向。；69501de496fcbed478e8bd61895750278f0daa55|
|Compute_eval|1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16|读PDF p12 A.1在线计时及B.1；p13–14 batch/3seed/11orders；p15 C单模型、D架构与p16表图；p10–11参考文献非逐项核查。|已静态检查官方作者repo当前commit部分文件；未执行/安装/前向。；8e21fad470f6bc4cd9a55cf52e3e0adb6f78bc65|
|BoTTA|1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12|预印本无单列附录；读p1–12全部正文、设置及结果讨论。p13–14参考文献仅定位TTAB/既有方法，不逐篇核验；正式版PDF未读。|未核验源码；只有官方代码声明和2026-10-29 API404记录。不能写代码已证实。；未取得|
|CoTTA|PDF pp.1,3–8：§3.1–3.2、Algorithm1、§4.1–4.5、Tables2–6。|本地11页为正式主文+参考文献；论文提及supplement未在该文件中，本轮未取得/核查额外supplement和分割实现。|官方CIFAR核心、loader、evaluation和config已静态核查；ImageNet/segmentation未核。；c212a204b32be4005092e4323105a24a29ad2952|
|NOTE|PDF pp.1,3–10；p14 checklist（种子0/1/2）；未逐读11–13参考文献。|本地14页没有正文引用的Appendix A；其数据窗口shape和完整硬件/超参数细节不能从该文件补造。|官方视觉NOTE/IABN/PBRS/预加载/评价/配置已静态核查；没有HARTH/ExtraSensory/KITTI实现核验。；a714a2a2a9406903ba787b0bc240a95dd0342de5|
|M03|1, 3, 4, 5, 6, 7, 8, 9, 14, 15, 16, 17, 18|附录A/B（PDF14–15）细读数据/缺失表示/IQR实现；C.1–C.3（16–18）定向读任务扩展和参数敏感性；其余结果页未逐表审查。|静态代码已读取；未执行、未导入、未安装。只对所列文件/范围负责。；d0c08a855c4401e5b6a820bbd772852eaa78f40e|
|M05|1, 3, 4, 5, 6, 7, 8, 10, 14, 15|附录A/B.1–B.3（PDF14–15）细读完整模态更新理由、优化/种子；其余附录结果与所有架构训练细节未逐项审查。|静态代码已读取；未执行、未导入、未安装。只对所列文件/范围负责。；49ecb07108a69c950c944507b6f71b496d8fcac0|
|NMM01|1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15|所获18页会议版PDF未见独立附录，PDF15–18为结论/参考文献；方法§3–4与实验§5重点定向细读，未逐项核所有引用。|未取得代码；2026-10-29 GitHub REST repository/commits/tree返回404。未声称检查过代码。 另已读取PDF1给出的官方项目页，HTML92行仍指向同一GitHub地址，未发现迁移入口。；None|
|EM05|1, 3, 4, 5, 6, 7, 8|本地10页author_manuscript标记CVPR2026页15020起；方法/实验主体已读，未找到本文件独立附录，未取supplement，不当完整附录已读。|静态代码已读取；未执行、未导入、未安装。只对所列文件/范围负责。；f43db39556d9bf14e96b83ea783bb41194a6e97b|
|IND-D08|1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12|SI未取得，未读Algorithm S.1、Tables S.1/S.3–S.5及额外数据集/ResNet32结果。|候选仓库部分静态核查；未确认最终论文官方实现/分支，不能标官方复现完成。；48541657ba8a68e1d8c7dc22c3278cdfd92d3128（git ls-remote HEAD）|
|IND02|1, 2, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 34, 35, 36, 37, 39, 40, 41, 42, 43, 44, 45|本文件无独立appendix段；已读52页版本的新增合成高维例§5.4与§6局限；正式版本/补充文件未取得核对。|无本地对应代码；公开检索未确认作者官方实现，不以第三方博客填补。；未确认|
|IND-D21|1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16|已读AppendixA图A1/A2（PDF15–16）；没有补充代码/完整AutoML配置。|没有本地对应论文代码，公开检索未确认官方实现；未声称完成代码核验。；未确认|
|TS-T09|1, 2, 3, 4, 5, 6, 7, 10, 11, 12, 13, 14, 15|已读PDF10–15 Supplemental：L10/batch256、last20%normal validation、SWaT5倍downsample、1/5steps、hard/mod各缓存≥16、SGD与grid、Table6–11和局限。|官方论文p1明确GitHub链接；固定commit必要MLP/FPM/predict/loader/config路径已静态核查。未运行、未核查全部TimesNet/TSB-AD分支、未复现实验。；28c9679e503832f59e351208cde63657fcb51cad（git ls-remote HEAD；所有raw URL固定此SHA）|
|M02|1, 3, 4, 5, 6, 7, 16, 17|附录C/D/E（PDF16–17）定向读路由趋势、超参/平衡损失；理论证明附录未逐步审查。|静态代码已读取；未执行、未导入、未安装。只对所列文件/范围负责。；af7d4e7547465d18f121a45e23a6ab0b715dce1a|

官方代码实际核查9篇：Tent、CoTTA、NOTE、EP68、Compute_eval、SuMi、MiDl、DASP、TTSA。CANDI也已核查官方固定提交，合计**10篇官方代码有明确静态检查范围**。DiagConTA另有PHMT候选代码检查，但对应最终论文/分支关系未确认，不能计作官方复现；BoTTA、AVReCAP仓库不可读；TARD、NC-TTDA未确认可读官方实现。仅说明所读文件，未安装依赖或执行下载代码。

代码来源/许可保留在各快照README/LICENSE或provenance/inventory；CANDI为Modified MIT且含non-commercial条款，不能当无条件标准MIT。PHMT未取得许可及论文对应说明；NOTE许可证文件未成功读取，保留待核，不凭记忆补许可。源文件只用于本地静态学习。

## 获取、归档及保护状态

- 新增独立论文：0；已有条目补全文：1（EM03/R102）；新PDF身份核验通过：1。EM03采用**七作者arXiv2410.22373v2、13页预印本**，首页有正式ACM DOI；不是旧五作者v1，也不是publisher PDF。正式版9页题录与13页预印本内容/附录对应未逐字比对。
- EM03只读首页/题名/作者/DOI/版本，仍`abstract_only`，未加入完成精读的15卡。其余M10、EM02、R01、R02公开获取403，未用网页或不一致PDF充数。当前近期100条：96份合格PDF、4条未获全文；阅读仍95条partial、5条abstract_only。
- 原库全体119项目引用现有111份合格PDF、8条missing；这8条包含近期100之外背景材料，不能与近期4条混淆。
- 现有110份原库PDF及其旧核验/人工内容未覆盖。19条已核实但规范登记受保护、21条标识待核、旧库2条所有权待办均保留；M02未因本轮可读而强行计入确认作品。
- 已先用当前Skill核验、dry-run，再正式归档EM03，事务`c38c69a662d743d9ad1fa9537fc94598`为COMMITTED。13条原库引用只补实际reading_scope且保留此前范围，事务`9e1785ec4f0045b7816a86306d2bf72f`为COMMITTED；CoTTA/NOTE不新建重复引用，以独立阅读ledger承接。
- M02/M03的LITERATURE与当前method_boundary仅把“待全文”改成“全文已获取，完整协议尚待核对”；历史原字段/来源快照不改，旧LITERATURE字节已备份至qa。未解决强标识映射保护，也未改Skill。
- 初次EM03 verify因路径拼写错误产生invalid报告，已原样保留；随后正确实际路径的新报告独立通过。首次归档输入的空manual_review被拒绝后按契约移除空值，重新预演通过；未改核验器放行规则。

## 下一轮上传给GPT

建议上传以下4份即可开始Setting条件讨论：

1. `02_EVIDENCE_CARDS.md`：自包含的关键论文事实与证据卡。
2. `03_PROTOCOL_COMPARISON.xlsx`（若不便读Excel，换`03_PROTOCOL_COMPARISON.csv`）：统一对照。
3. `04_CODE_DIFFERENCES_AND_OPEN_QUESTIONS.md`：避免把论文与当前实现静默统一。
4. `05_SETTING_EVIDENCE.md`：条件维度、最接近工作、覆盖范围与证据缺口。

`00_HANDOFF.md`可额外一起上传说明状态；通常不需一次上传全部PDF/源码。若讨论某个未核协议，再定向提供该PDF版本、对应卡和已固定commit的少量文件。请GPT先基于证据区分权限/时间/状态/预算，提出多个明确Problem Setting供讨论；尚不要求最终方法。

本轮停在定向阅读与Setting证据整理。没有设计新算法、训练、模型前向、统计实验、付费API或Git commit/push；原方法伪代码仅用于解释已有执行流程。Excel由bundled Node的artifact-tool生成，检查了四表渲染和导出XML错误值，没有声称打开原生Excel做了运行验证。
