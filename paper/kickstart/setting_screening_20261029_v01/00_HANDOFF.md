# Problem Setting 提出与初筛交接

开始日2026-10-29，交付日2026-10-30；目录名沿用开始日期，不静默改动历史。

工作项目：`D:\Research\zjh-TTA-Learning`。

本轮目录：`D:\Research\zjh-TTA-Learning\outputs\01a187a5-2255-7732-a0bb-41c5bbcf1a3e\setting_screening_20261029_v01`。

用户任务是在已有文献/定向阅读基础上提出约10–20个实质不同Setting、明确七类条件、用HUST/SCARA/KAIST作初步可行性筛选，再筛约3–5项；停止在问题与条件，不生成新算法或运行实验。本轮关联原Q001，S01–S15是候选编号，不重排/复用原研究问题编号。

## 交付结论

15个候选；优先讨论S02、S03、S06，S05为严格新独立run资料满足后才可推进的条件储备。不是4个已验证课题。候选表43列、45个Setting×数据条件行、108条可定位证据。没有主观总分。

|交付|路径/说明|
|---|---|
|15候选通俗问题、七类条件、数学任务定义/流程、近邻/反证/筛选|[01_CANDIDATE_SETTINGS.md](01_CANDIDATE_SETTINGS.md)|
|Excel与CSV总表|[01_CANDIDATE_SETTINGS.xlsx](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/setting_screening_20261029_v01/01_CANDIDATE_SETTINGS.xlsx)；[CSV](01_CANDIDATE_SETTINGS.csv)。四表：筛选概览/候选总表/数据可行性/定位证据|
|3主讨论＋1储备详解|[02_SHORTLIST.md](02_SHORTLIST.md)，逐个含权限、符号、数据支持、最小metadata核查、风险/组内决策|
|文献/数据证据及待核|[03_EVIDENCE_AND_OPEN_QUESTIONS.md](03_EVIDENCE_AND_OPEN_QUESTIONS.md)；[证据CSV](03_EVIDENCE_REGISTER.csv)|
|事实、拟定协议、待检查事项|[04_DATA_FEASIBILITY_CHECKLIST.md](04_DATA_FEASIBILITY_CHECKLIST.md)；[45行CSV](04_DATA_FEASIBILITY.csv)|
|组内讨论摘要|[05_GROUP_DISCUSSION.md](05_GROUP_DISCUSSION.md)|
|稳定编号主数据/审核|[candidate_registry.json](candidate_registry.json)；[qa/final_audit.json](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/setting_screening_20261029_v01/qa/final_audit.json)；[独立审查处理](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/setting_screening_20261029_v01/qa/review_resolution.json)|

下一次给GPT/组内讨论可优先上传02_SHORTLIST.md、01_CANDIDATE_SETTINGS.xlsx（或CSV）、03_EVIDENCE_AND_OPEN_QUESTIONS.md、04_DATA_FEASIBILITY_CHECKLIST.md、05_GROUP_DISCUSSION.md；无需全部原PDF/原始信号。若聚焦某个待核点，再定向提供来源说明或指定版本论文。

## 实际读取与证据边界

已定位并阅读上一轮交接、入选、卡片总集/15卡结构、32列协议CSV及Excel结构、代码差异/待核、Setting依据、多模态补充；原路径`D:\Research\zjh-TTA-Learning\outputs\01a187a5-2255-7732-a0bb-41c5bbcf1a3e\directed_reading_20261029`。原15卡仍14确认＋M02待映射补充，全部partial，未因本轮筛选升级。

另外在现有库定向补读5篇关键页，未新增文献或下载代码：

|PaperID|实际页节|状态|
|---|---|---|
|IND-A02|1, 2, 3, 4|partial；本轮定向读PDF1–4任务定义/权限/更新/数据流与实验设置；非全文精读、无代码核查/新下载/运行。|
|IND-A03|1, 2, 3, 4|partial；本轮定向读PDF1–4任务定义/权限/更新/数据流与实验设置；非全文精读、无代码核查/新下载/运行。另浏览p5结果图表文字，但未据此作性能主张。|
|EP28|3, 5, 6, 7, 20, 22, 23, 24|partial；定向读PDF3、5–7、20；p23–24仅E.3–E.4；p22仅Algorithm1输入/初始化。其他理论证明/完整结果/源码未核。|
|EP35|3, 5, 6, 7, 29, 35, 36|partial；定向读PDF3、5–7；p29仅source样本/阈值文字；p35–36仅Table10/H参数、2000source样本与容量说明。未核源码/全部附录。|
|EP10|3, 4, 5, 6, 18, 19|partial；定向读PDF3–6；p18仅Algorithm1/Table14；p19仅AppendixB数据构造。未核其余完整实验/源码。|

页节事实见[sources/INDUSTRIAL_NEAREST_FOLLOWUP.md](sources/INDUSTRIAL_NEAREST_FOLLOWUP.md)与[RECURRENCE_NEAREST_FOLLOWUP.md](sources/RECURRENCE_NEAREST_FOLLOWUP.md)。这些近邻已经研究工业过渡/源工况重遇/故障复发、长期回访/重置，不能以宽泛关键词宣布空白。EM04直接多模态open-set由已有记录补入，未假称本轮新精读。论文与代码静态判断、推断/待核仍分开，不当复现实验。

数据只读范围：HUST6页原说明、SCARA4页原说明、当前MBGM正式源的数据段/审计与必要dataset/loader/normalization静态代码；16个HUST/SCARA NPY头及label各前4项。KAIST原论文/官方v5页、已有preprocess_pmsm.py静态文本、6个smoke manifest和3个NPY头。没有遍历/统计波形，也没有执行这些脚本。

|数据|实际路径|关键限制|
|---|---|---|
|HUST|`D:\数据集\HUST_motor_2048`；说明`D:\数据集\Read me for details.pdf`|三轴振动＋声学；旧分支不等于物理模态；24个短record不支持同工况新run回访，类-个体混杂|
|SCARA|`D:\数据集\机器人数据集\SCARA_datasets\electrical_vibration_1600Hz_vib\第1批\4000r\1600Hz_elc`；说明`D:\数据集\SCARA机器人多模态数据说明.pdf`|独立trigger样本不是自然连续流；电—振共时配对/丝杠ID待核；两次振动采集仅是独立repeat线索|
|KAIST|`D:\Research\zjh-数据预处理\processed_pmsm_smoke`；静态脚本`D:\Research\zjh-数据预处理\preprocess_pmsm.py`|完整`E:\电机数据集`不可读，仅smoke；固定速载/个体功率混杂；作者同步声明与本地跨文件时钟待核并列|

KAIST一手来源：[原论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC9957734/)、[Mendeley v5](https://data.mendeley.com/datasets/rgn5brrgrn/5)，CC BY4.0；本轮没有下载整库。HUST/SCARA原说明与项目事实/代码范围见[sources/HUST_SCARA_EVIDENCE.md](sources/HUST_SCARA_EVIDENCE.md)；KAIST分层事实见[sources/KAIST_EVIDENCE.md](sources/KAIST_EVIDENCE.md)。外部项目文件只有读取；MBGM正式论文、审稿回复与训练代码不改。

## 剩余关键门槛

- S02自然类级模态价值变化尚未证实；只用独立开发/既有报告判断动机，不用最终test标签挑换位案例。
- S03可先明示构造缺失/恢复，不能称真实掉线；物理配对与record隔离需最小核查，不能访问未来完整模态。
- S06构造类比例/类簇不等于生产先验，不能复制相同稀有窗口延长证据；源开发/目标评价必须隔离。
- S05：HUST C、SCARA B、KAIST C。SCARA若无法恢复可信成对新run，就降C/暂缓，不以同record代理偷换。
- 全record scaler、源原型/源样本、额外正常目标数据、历史raw、模型池、微批等待与多次访问都是权限/预算条件，不能免费挪入主协议。

## 验收与停止点

旧输入/卡片/manifest等53文件哈希未变；所读外部说明/正式源/静态代码/metadata的登记哈希亦核对一致。当前安装curator源未改。新Excel全部单元格与导出payload比对、错误值扫描与四表渲染检查完成；不声称原生Excel或模型执行验证。实际计数/检查证据在qa/final_audit.json。

本轮完成问题提出、权限/流/状态条件明确及初筛。没有新增算法模块/损失/方法伪代码、训练/模型前向/统计实验、付费API或Git commit/push。没有变动文献阅读状态或原始数据。组内确定问题后才进入方法阶段。
