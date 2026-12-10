# 文献证据与必要定向补查

文献事实保留“论文明确说明 / 代码已证实 / 推断 / 待核实”原层级。本轮角色分类、动机与反证是研究分析，不是论文结论。15卡仍partial（14确认作品＋M02映射待核补充）；没有新的全文获取、归档、文献数量扩充或阅读状态升级。

## 最近工作在任务、流、更新、状态和评价上的比较

|作品|任务/输入|数据流|更新与输出|历史状态/重置|评价边界|证据键|
|---|---|---|---|---|---|---|
|DASP / EM05|音视频闭集分类，非工业物理多传感|人工单模态/交错污染；已读loader还打乱样本|稳定/可塑adapter更新，返回step前缓存logits|continual保留adapter/Adam；episodic域reset，另有默认关闭的batch reset|accuracy；预算含额外分支/参考，完整统一计时未核|EM05/S2,S3,C1,C2|
|SuMi / M03|音视频为主，附录其他模态任务|含双模态污染/缺失；当前入口逐域随机/重载|论文affine；代码LN；三路适应后重新前向评分|LN/Adam跨batch；当前main逐corruption重建|5-seed accuracy论文；代码batch聚合/实际结果配置待核|M03/S1,S3,S5,C1,C2|
|MiDl / M05|egocentric动作/声音分类，A/V可用性|论文交错因果；已读EPIC脚本完整子集适应后缺失子集评估|论文先预测后仅完整样本更新；默认LN，SGD|单次流保留LN/momentum；额外LTA/warmup另组|5-seed accuracy；完整模态率影响预算，预计算/暖启动计入|M05/S1,S2,S4,C2,C3|
|AVReCAP / NMM01|音视频CTTA，类别空间及先验相同|无边界、任务不重复；同基础clip可能跨污染重复|QKV更新、输入统计检索参数；准确报分时序无代码核|参数/输入统计快照，跨域无源reset；optimizer替换规则未知|mean accuracy与final source drop；快照/额外网络成本需计|NMM01/S1,S2,S4|
|NOTE|视觉＋真实传感活动任务，非本库工业诊断|人工Dirichlet和真实传感顺序；当前视觉shell逐污染新进程|预测伪类PBRS，熵更新IABN affine/统计；代码周期64|PBRS/raw、计数、norm/optimizer状态保留；shell重启|时间相关accuracy；并不知道真实类先验；缓存资源不可省略|NOTE/N1,N2,N3,N4|
|IND-A02|多传感闭集工业TTA；实际6维模态选取待核|负载序列并重遇源工况；不同故障引入位置|带标签source raw＋target FIFO；online更新30epochs|双raw memory；准确score时机/跨段reset未说明|5次试验；stride64重叠/record划分待核，非已证泄漏|IND-A02/A2-2,A2-3,A2-4,A2-5|
|IND-A03|两组三轴振动工业故障分类，非异质双模态|无工况标签的过渡块；已含故障/健康/故障再现|source raw anchor；每块多步，触发/次数/输出时机待核|anchor重投影/特征坐标状态；reset细节未核|constructed steady+transition流；累计accuracy，独立run未知|IND-A03/A3-1,A3-2,A3-3,A3-4,A3-5,A3-6|
|DiagConTA / IND-D08|工业固定故障分类|已知域阶段/整目标集，多epoch，非严格prequential|源原型/旧模型，目标阶段40epochs|阶段保持旧知识；已知边界、各域accuracy矩阵|SI未得；PHMT候选代码关系未确认，不能强加给正式论文|IND-D08/D2,D6,D8|
|PeTTA / EP28|视觉分类recurring TTA|D域×20轮/类相关batch；全部index重复未核代码|mean teacher/源锚统计；准确时序沿论文未核代码|64目标raw memory＋source class stats|独立工业新run未证；已直接研究持久/回访稳定|EP28/RC01,RC03,RC04,RC05|
|ReservoirTTA / EP35|视觉演化与回访TTA|CSC/CDC/CCC重复轮次；loader index未核|额外冻结VGG style与source校准；base TTA权限另核|style reservoir＋域参数池；源2000样本预计算|与工业新run差异未核；不将raw样本缓存与参数池混同|EP35/RC06,RC07,RC08,RC10|
|ASR / EP10|长期视觉TTA|IN-C固定序列循环；先预测/评分再更新|选择性参数/状态重置，依赖基底方法|无历史raw；权重、Fisher/CMA/EMA；optimizer reset待核|已读paper而非源码；holdout选模权限与工业同条件差异待核|EP10/RC11,RC12,RC13,RC14|
|TARD / IND02|正常源训练的异常检测|可信正常目标校准后测试；前向平滑可能需延迟|冻结AE，校准adaptor＋测试AdaBN统计|测试统计可更新；跨case流/未来平滑时间细节待核|2500/500正常目标，非无前缀；正式版等同性未核|IND02/T1,T2,T4|
|NC-TTDA / IND-D21|正常/异常检测（源训练可为多类）|每目标条件独立正常校准|late fusion、PCA/kNN正常边界；非权重梯度CTTA|single-shot每域校准；continual为future方向|normal目标身份有权限；全部选模/划分细节待核|IND-D21/N3,N6|
|CANDI / TS-T09|多变量时间序列异常检测，非多类故障|实体内连续流，先保存score再adapt|SANA更新＋hard/mod缓存；依赖source normal val raw/latent|实体内保留adapter/optimizer与缓存；跨entity新建|阈值正常val；最终grid选择权限未全核；不等于weights-only|TS-T09/S3,C3,C4|
|AEO / EM04|已有直接多模态open-set TTA|已有读范围不足判断CTTA/stream覆盖|机制/官方代码尚未本轮补读|状态/重置本轮未核|只能作为直接最近工作，不能称其缺CTTA|EM04/REG|
|Compute_eval / BoTTA|前者流速预算评估，后者有限buffer设备TTA|前者全到达评分；后者adapt后freeze评估|忙时跳更新仍预测；teacher/多视图/预计算要计入|预算本身不创造持续状态问题|工业deadline/硬件未给；BoTTA已读为预印本非正式版|Compute_eval/S1,S2,S3,S12,S19；BoTTA/S6|

## 三种证据不能互换

“已有方法未考虑”只可用于已读定义明确排除的范围，例如AVReCAP任务不重复/相同先验，或当前SuMi入口逐污染重建。MiDl只在完整样本更新是机制条件，不是全部TTA不能更新的定理。

“已有证据显示失效”必须有同一任务、权限、预算下的实际结果；当前没有HUST/SCARA/KAIST证据证实DASP、MiDl、NOTE、PeTTA/ASR在本轮主问题失败。不能把代码与论文差异自动转成失效结论。

“尚未核实”包括类级模态表现换位是否导致信号误导、恢复后额外损害、稀有故障的历史更新损害、新run回访与已有算法实质区别。不能用缺少检索命中宣布空白。

## 不扩充整批文献的最小补查队列

|ID|对象|只需补核的问题|可能改变的决定|
|---|---|---|---|
|F01|NOTE / IND-A02 / IND-A03|局部暂缺、同池顺序、故障首次/再次出现是否已有类级更新vs冻结对照？准确输出时机/重置/次数如何？|S06是否仍独立，或仅已有方法工业验证|
|F02|PeTTA / ReservoirTTA / ASR|工业物理输入/同权限下是否已有新run回访；只读关键loader/config可确认index与reset，现未核部分不先断言|S05区别与需要的采集强度|
|F03|MiDl / SuMi|完整论文是否已有缺失段→恢复段的更新开关对照；发布两阶段脚本与正式主结果所用版本关系|S03是否有尚待研究的状态问题|
|F04|DASP / SuMi|是否已有类条件反馈可靠性分析；具体超参/类级指标与更新输出一致性|S02条件方向可否升级|
|F05|EM04/AEO|仅补任务/流/更新/state/reset/未知评分关键章节与官方相关函数，不下载或执行模型|S13继续暂缓还是已完全覆盖|
|F06|TARD / NC-TTDA|正常调试后统计更新、故障吸收/阈值老化与未来平滑时延；正式版/预印本对应|S07/S08扩展边界|
|F07|部署资料|是否真有源raw/原型/缓存限制、报警deadline、允许重置和正常调试身份|P04/P06权限，不能把限制当贡献|
|F08|独立开发材料|类级固定诊断器表现变化、正常长段、真实缺失/重装等已有记录/报告的证据；当前不运行模型验证|四讨论候选的动机强弱|


## 可定位证据（条数见CSV，仍沿用原证据范围）

### BoTTA/S6

**论文明确说明**；BoTTA: Benchmarking On-device Test Time Adaptation。periodic adaptation：设备缓冲目标样本，按资源可用性与buffer大小决定下一次适配；适配后模型冻结供forthcoming samples预测；本研究将适配与冻结评估分离，不是逐个batch适应同时评价。
位置：PDF p2 Fig1；p6 §4.2.4。
既有入口：[BoTTA.md](../../refs/directed_reading_20261029/cards/BoTTA.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### CoTTA/C3

**代码已证实**；Continual Test-Time Domain Adaptation。35次前向、批平均anchor置信、logits平均、EMA后恢复、返回旧teacher输出
位置：code/CoTTA/cifar/cotta.py:forward_and_adapt L95–126, softmax_entropy L129–132, configure_model L171–187, reset L84–91。
既有入口：[CoTTA.md](../../refs/directed_reading_20261029/cards/CoTTA.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### Compute_eval/S1

**论文明确说明**；Evaluation of Test-Time Adaptation Under Computational Time Constraints。评估图像分类TTA在固定速率目标数据流下的有效性；提出评价协议而非新模型。假设基础模型实时推理速度与流一致，慢适应只能适应部分batch。
位置：PDF p3–4 §3.1/§3.2，RTTA1–2；p4–5 §4。
既有入口：[Compute_eval.md](../../refs/directed_reading_20261029/cards/Compute_eval.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### Compute_eval/S12

**代码已证实**；Evaluation of Test-Time Adaptation Under Computational Time Constraints。delayed_eval_online以delay计数，delay0调用适配器并额外调用model.model计base time，delay设max(0,ceil(time_tta/time_base*eta)-1)。忙时不适配、只当前model.model前向，delay减一；每个batch标签仅在num_correct比较。
位置：code/Compute_eval/utils/online_eval.py:delayed_eval_online L8–41。
既有入口：[Compute_eval.md](../../refs/directed_reading_20261029/cards/Compute_eval.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### Compute_eval/S19

**代码已证实**；Evaluation of Test-Time Adaptation Under Computational Time Constraints。普通分支计时cuda同步且图像已在device，计时不包括dataloader/传输；MEMO专用分支无cuda同步、接受单图dataset，single_model通过kwargs忽略，忙时仍base预测。不能声称两分支单模型/计时口径完全一致。
位置：code/Compute_eval/utils/online_eval.py L8–19/24–31；delayed_eval_online_memo L44–74。
既有入口：[Compute_eval.md](../../refs/directed_reading_20261029/cards/Compute_eval.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### Compute_eval/S2

**论文明确说明**；Evaluation of Test-Time Adaptation Under Computational Time Constraints。C(g)是流速与适配速度的向上取整比值，每个可适应batch根据实际耗时在线计算；eta缩放流速。忙于适配时仍由最近适应模型预测其他batch。
位置：PDF p4 §3.2/Online computation；p5 §4；p7 §4.3；Fig2。
既有入口：[Compute_eval.md](../../refs/directed_reading_20261029/cards/Compute_eval.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### Compute_eval/S3

**论文明确说明**；Evaluation of Test-Time Adaptation Under Computational Time Constraints。主设置实质允许并行部署适配器和当前模型。附录C专门研究单模型情形，忙时随机分类只是其严格特例，不是主协议。
位置：PDF p3 Fig2；p15 Appendix C；p16 Table10。
既有入口：[Compute_eval.md](../../refs/directed_reading_20261029/cards/Compute_eval.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### EM04/REG

**已有题录/partial阅读记录**；Towards Robust Multimodal Open-set Test-time Adaptation via Adaptive Entropy-aware Optimization。已有直接多模态开放集TTA近邻；本轮未新读其完整协议，不据此推断其是否支持CTTA。
位置：docs/literature_20261029/LITERATURE.md L1909–1927；既有范围已核对前两页身份，读取摘要、方法与关键评价段落：§2–3.3/PDF3–5；§4.1/PDF5–6。未完成全文精读、全部附录或代码审查。。
既有入口：[RECENT_100_current_view.csv](../../refs/directed_reading_20261029/RECENT_100_current_view.csv)。
范围：上阶段原记录（不是本轮新增阅读）：既有记录级证据，不是本轮新精读。本轮再审不升级。

### EM05/C1

**代码已证实**；Decoupling Stability and Plasticity for Multi-Modal Test-Time Adaptation。冗余实际实现/adapter/skip/KL方向/输出为step前
位置：code/he4cs__DASP/methods/dasp.py:11–22,35–60,72–166；models/cav_mae.py:566–592,724–743。
既有入口：[EM05.md](../../refs/directed_reading_20261029/cards/EM05.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### EM05/C2

**代码已证实**；Decoupling Stability and Plasticity for Multi-Modal Test-Time Adaptation。steps1、重置model+optimizer、评分logits、配置协议
位置：code/he4cs__DASP/methods/base.py:13–55,114–130；test_time.py:18–102；utils/eval_utils.py:10–33；conf.py:20,67–70；cfgs/ks50_c/dasp.yaml:6–73。
既有入口：[EM05.md](../../refs/directed_reading_20261029/cards/EM05.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### EM05/S2

**论文明确说明**；Decoupling Stability and Plasticity for Multi-Modal Test-Time Adaptation。冗余/biased集合/稳定可塑adapter/冻结与KL/损失
位置：PDF4–5 §3.2–3.3；Eq1–11；Fig4。
既有入口：[EM05.md](../../refs/directed_reading_20261029/cards/EM05.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### EM05/S3

**论文明确说明**；Decoupling Stability and Plasticity for Multi-Modal Test-Time Adaptation。episodic每域reset、continual/interleaved、batch/Adam/δ/系数
位置：PDF6–8 §4.1–4.3；Tables1–7。
既有入口：[EM05.md](../../refs/directed_reading_20261029/cards/EM05.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### EP10/RC11

**论文明确说明**；When and Where to Reset Matters for Long-Term Test-Time Adaptation。任务定义为source模型、无源样本、目标样本按序到达且处理后不可访问；先以当前模型生成/评价预测，再无标签适应。不是历史raw replay
位置：p3 §3.1；p18 Algorithm1（paper顺序，未代码核验）。
既有入口：[RECURRENCE_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/RECURRENCE_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### EP10/RC12

**论文明确说明**；When and Where to Reset Matters for Long-Term Test-Time Adaptation。用预测集中度及累积EMA触发/选择性重置，保存source权重、参数与Fisher的CMA/EMA积累，重置时保留/恢复历史知识；不是每域从零开始
位置：p3–5 §3.3–3.5；p18 Algorithm1。
既有入口：[RECURRENCE_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/RECURRENCE_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### EP10/RC13

**论文明确说明**；When and Where to Reset Matters for Long-Term Test-Time Adaptation。IN-C取4种最高级污染、每种5K图，整个固定序列20次、合计400K；IN-D109也循环4域20次。这是固定benchmark循环，不是20次独立原始采集；CCC/CIN-C另为不同长流
位置：p5 §4.1；p19 AppendixB。
既有入口：[RECURRENCE_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/RECURRENCE_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### EP28/RC01

**论文明确说明**；Persistent Test-time Adaptation in Recurring Testing Scenarios。Recurring TTA重复访问D个分布K次；主实验K=20。CIFAR/ImageNet腐蚀分类、DomainNet固定类别；用Dirichlet构造类别相关batch，不是工业新采集记录序列
位置：p3 §3.1；p7 §5.2。
既有入口：[RECURRENCE_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/RECURRENCE_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### EP28/RC03

**论文明确说明**；Persistent Test-time Adaptation in Recurring Testing Scenarios。需每类源分布特征均值/对角协方差。可以预先随模型提供；论文实际遵循另一方式：取无标签源分布样本，用源模型伪标签估计，默认用100%源validation/test集合
位置：p6 §4 Eq6；p23–24 E.4。
既有入口：[RECURRENCE_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/RECURRENCE_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### EP28/RC04

**论文明确说明**；Persistent Test-time Adaptation in Recurring Testing Scenarios。采用mean-teacher、running feature统计、源模型锚点及类别平衡memory。memory是64张历史目标图像；论文讨论未来可换为特征，说明当前不是仅参数/统计缓存
位置：p6 §4；p23 E.3；p22 Algorithm1输入。
既有入口：[RECURRENCE_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/RECURRENCE_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### EP28/RC05

**推断/仍待核**；Persistent Test-time Adaptation in Recurring Testing Scenarios。主实验是同一视觉benchmark环境循环，未给独立新工业run回访证据。不能把K=20视为20次独立采集；每轮图像是否同index重放/重排，以及loader内采样变化需源码，此处未核
位置：p7 §5.2+p20 D.3；未读源码。
既有入口：[RECURRENCE_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/RECURRENCE_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### EP35/RC06

**论文明确说明**；ReservoirTTA: Prolonged Test-time Adaptation for Evolving and Recurring Domains。区分Recurring CSC（结构顺序回访）、CDC（动态变化回访）、CCC（渐变）。目标域数训练时未知；分类20轮，ACDC分割四天气重复10轮
位置：p3 §3.1；p7 §5。
既有入口：[RECURRENCE_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/RECURRENCE_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### EP35/RC07

**论文明确说明**；ReservoirTTA: Prolonged Test-time Adaptation for Evolving and Recurring Domains。用冻结ImageNet预训练VGG19的batch style特征做在线域聚类；源域style均值初始化质心，源style距离分位定阈值。实际Table10/H用2000 source examples，不是只给权重即可原样初始化
位置：p5 §4.1；p29相关文字；p35 Table10、p36 H开头。
既有入口：[RECURRENCE_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/RECURRENCE_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### EP35/RC08

**论文明确说明**；ReservoirTTA: Prolonged Test-time Adaptation for Evolving and Recurring Domains。保留style向量reservoir、动态质心及域专属可训练参数池；只更新选中模型，再按软assignment形成预测参数。只存可训练参数而非完整模型，仍有多模型状态容量，Kmax=16/M=1024
位置：p5–6 §4.1–4.2；p35 Table10。
既有入口：[RECURRENCE_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/RECURRENCE_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### EP68/S2

**论文明确说明**；Realistic Evaluation of Test-Time Adaptation: Unsupervised Model Selection。S-ACC使用源验证标签；C-ACC通常使用有标签ImageNet-C选择，在ImageNet-C任务时改用CIFAR100-C；ENT、CON、SND不直接使用目标测试标签；ORACLE用全部目标标签、100-rnd用100个随机目标标签，MED是超参数运行的中位性能参照。
位置：PDF p3 §3.1。
既有入口：[EP68.md](../../refs/directed_reading_20261029/cards/EP68.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### EP68/S3

**论文明确说明**；Realistic Evaluation of Test-Time Adaptation: Unsupervised Model Selection。每个候选超参数适应运行累积统计后再选择最终配置；S-ACC只在整段适应结束后计算以节约成本。
位置：PDF p4 §4.3 Hyperparameter Selection。
既有入口：[EP68.md](../../refs/directed_reading_20261029/cards/EP68.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### H01

**原说明明确说明**；HUST_SCARA_EVIDENCE.json。数据对象为Spectra-Quest机械故障模拟实验台电机，6状态H/BF/BOW/BROKEN/MISAL/UNBAL；制造商预设故障，每台故障电机独立。
位置：D:/数据集/Read me for details.pdf：PDF pp.1–2 §1/§2.1–2.2/Table1。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：不将六类当同一台电机的连续故障演化；每类独立个体使类与个体可能混杂，不能证明跨个体泛化。。本轮再审不升级。

### H02

**原说明明确说明**；HUST_SCARA_EVIDENCE.json。原数据包含TREA331加速度传感器的三通道振动及AWA14004声学；原txt五列为时间、三振动、声音。
位置：D:/数据集/Read me for details.pdf：PDF pp.3–5 §2.3/§2.5。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：能确认振动/声学两个物理测量族；原说明正文未逐列写X/Y/Z轴顺序，其轴顺序来自项目登记，不能以4ch自行推导。。本轮再审不升级。

### H03

**原说明明确说明**；HUST_SCARA_EVIDENCE.json。四种离散转速5/10/20/30 Hz；采样25.6kHz，每次163840点即6.4秒；原始24txt=六状态乘四工况。
位置：D:/数据集/Read me for details.pdf：PDF pp.4–5 Table2、§2.5/§3。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：这是定工况短记录，不是实际连续变速部署流；同文件列时间对齐是记录级配对证据，但采集硬件时钟/跨设备延迟精度未核。。本轮再审不升级。

### H04

**本地文件头已核查**；HUST_SCARA_EVIDENCE.json。四个*_data.npy均shape(480,2048,4)、dtype=float64、C-order；对应label shape(480,) float64。
位置：D:/数据集/HUST_motor_2048/ 四个data/label NPY；本轮sources/HUST_SCARA_array_header_observations.json。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：只读header及各label前四项，没有运行分布统计、完整标签频次核查或模型。不能仅从shape断言每类80样本。。本轮再审不升级。

### H05

**项目记录明确说明＋代码静态核查**；HUST_SCARA_EVIDENCE.json。项目登记按每类每转速一个163840点record，以2048长度/2048步长切80个非重叠窗口；预处理代码data_slice确实用整步无重叠切片。
位置：D:/github/MBGM/paper/experiments/data_protocol_audit.md:L26–28；D:/github/MBGM/paper/tex/main_revision_formal.tex:L360；D:/Research/zjh-数据预处理/generate_HUST_datasets.py:data_slice L49–72。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮未取得24个原始txt作字节/窗口逆向比对；2048/25600=0.08秒为采样参数推断；同record非重叠不等于独立采集。。本轮再审不升级。

### H06

**项目记录明确说明＋代码静态核查**；HUST_SCARA_EVIDENCE.json。MBGM当前主入口把branch A设(0,2)即X/Z振动，B设(1,3)即Y振动+声学；计算分支不是纯两物理模态。
位置：D:/github/MBGM/paper/tex/main_revision_formal.tex:L358–377；D:/github/MBGM/paper/experiments/data_protocol_audit.md:L13/L25；D:/github/MBGM/src/train_test.py:L1785–1786；MyDataset.py:HUSTDataset.__getitem__ L415–423。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：HUSTDataset类缺省fallback为(0,1)/(2,3)，主入口实际默认覆盖为(0,2)/(1,3)，必须绑定配置；按振动(0,1,2)/声学(3)构造新任务需显式登记，不视作原MBGM相同主干输入。。本轮再审不升级。

### H08

**代码静态核查＋项目登记**；HUST_SCARA_EVIDENCE.json。源工况与目标工况先隔离；源样本按类随机train/val，默认权重0.7/(0.7+0.2)；同class-speed record窗口可跨源train/val。
位置：D:/github/MBGM/src/MyHelper.py:_stratified_train_val_indices L41–57, get_data_loaders L76–89；paper/experiments/data_protocol_audit.md:L32–35/L46–52；formal.tex:L387。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：现有source random-window验证不是record-isolated；新Setting不能直接继承为完全独立选模证据。若源条件仅一个且每类仅一原记录，缺独立同条件验证记录；可讨论留出另一源条件或额外记录，但不在本轮执行。。本轮再审不升级。

### IND-A02/A2-5

**论文明确说明**；Replay-guided Test-time Adaptation for Fault Diagnosis Under Unseen Operating Conditions。离线15/40Nm，在线20→30→15→40Nm；前两者未见工况、后两者已见源工况用于遗忘评价。每稳态序列用30/50/70%三个故障引入位置：之前healthy、之后fault。
位置：PDF p4 §III.B。
既有入口：[INDUSTRIAL_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/INDUSTRIAL_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### IND-A03/A3-1

**论文明确说明**；Asymmetric Adaptation-based Real-time Fault Diagnosis Under Transitional Operating Conditions。固定K故障类别分类，源期带标签/工况索引稳定条件；线上无真实故障标签，也无显式工况信息；block流包含未见transitional conditions。
位置：PDF p2 §II.A。
既有入口：[INDUSTRIAL_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/INDUSTRIAL_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### IND-A03/A3-2

**论文明确说明**；Asymmetric Adaptation-based Real-time Fault Diagnosis Under Transitional Operating Conditions。源期DANN建立特征空间；M_off保存按类别的source anchor原始样本，初始及每N_f步使用当前encoder重新投影原型。
位置：PDF p2 §II.B Eq2；p3 §II.C Eq10。
既有入口：[INDUSTRIAL_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/INDUSTRIAL_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### IND-A03/A3-3

**论文明确说明**；Asymmetric Adaptation-based Real-time Fault Diagnosis Under Transitional Operating Conditions。每block到达后允许n个inner-loop更新，特征器和分类器不同学习率，当前block损失重新计算；source memory周期性重投影。
位置：PDF p3 Eqs7–10。
既有入口：[INDUSTRIAL_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/INDUSTRIAL_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮定向读PDF1–4任务定义/权限/更新/数据流与实验设置；非全文精读、无代码核查/新下载/运行。另浏览p5结果图表文字，但未据此作性能主张。。本轮再审不升级。

### IND-A03/A3-4

**论文明确说明**；Asymmetric Adaptation-based Real-time Fault Diagnosis Under Transitional Operating Conditions。实际模型输入是电机侧和齿轮箱轴侧两组三轴振动，6通道1024点展开6144维；12.8kHz、窗口stride16。
位置：PDF p3 §III.A–B；p4 §III.C。
既有入口：[INDUSTRIAL_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/INDUSTRIAL_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### IND-A03/A3-5

**论文明确说明**；Asymmetric Adaptation-based Real-time Fault Diagnosis Under Transitional Operating Conditions。ScenarioI在线1000rpm下20Nm稳态→20到15Nm过渡→15Nm稳态；ScenarioII 20Nm下2000rpm稳态→2000到1500rpm过渡→1500rpm稳态。使用最初10%窗口offline，剩90%稳态+所有transition构造online流。
位置：PDF p4 TableI/§III.B。
既有入口：[INDUSTRIAL_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/INDUSTRIAL_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### IND-A03/A3-6

**论文明确说明**；Asymmetric Adaptation-based Real-time Fault Diagnosis Under Transitional Operating Conditions。目标流约25%引入故障、50%恢复healthy、75%再次引入故障，以模拟故障间歇发生/复发；报告cumulative accuracy。
位置：PDF p4 §III.B/D；另浏览p5 Figure3/TableII。
既有入口：[INDUSTRIAL_NEAREST_FOLLOWUP.md](../setting_screening_20261029_v01/sources/INDUSTRIAL_NEAREST_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮追加定向页节，仍partial；非官方代码核查或实验复现。本轮再审不升级。

### IND-D08/D2

**论文明确说明**；DiagConTA: Continual Test-Time Domain Adaptation for Industrial Fault Diagnosis Under Dynamic Working Conditions。共享C类、阶段当前域权限、特征/原型/输出定义。
位置：PDF4 §III-A/B，Eq1。
既有入口：[IND-D08.md](../../refs/directed_reading_20261029/cards/IND-D08.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### IND-D08/D6

**论文明确说明**；DiagConTA: Continual Test-Time Domain Adaptation for Industrial Fault Diagnosis Under Dynamic Working Conditions。五库、人工域序、阶段后全域矩阵、FFT1024→32×32、128batch/40epoch/SGD、10seeds。
位置：PDF8–9 §IV-A–E。
既有入口：[IND-D08.md](../../refs/directed_reading_20261029/cards/IND-D08.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### IND-D21/N1

**论文明确说明**；Practical Test-Time Domain Adaptation for Industrial Condition Monitoring by Leveraging Normal-Class Data。六库/七任务、各域条件、balanced变换、UdS加速度与位置。
位置：PDF5–6 §3.1 Table2。
既有入口：[IND-D21.md](../../refs/directed_reading_20261029/cards/IND-D21.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### IND-D21/N3

**论文明确说明**；Practical Test-Time Domain Adaptation for Industrial Condition Monitoring by Leveraging Normal-Class Data。late fusion、N×mSK、zscore/PCA2/kNN5、仅正常边界、每域独立single-shot。
位置：PDF8–10 §3.2.3 Fig3；p9已渲染核对。
既有入口：[IND-D21.md](../../refs/directed_reading_20261029/cards/IND-D21.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### IND-D21/N6

**论文明确说明**；Practical Test-Time Domain Adaptation for Industrial Condition Monitoring by Leveraging Normal-Class Data。当前single-source、normal/abnormal特征重叠局限、continual列future；PCA2风险。
位置：PDF12–13 §§5–6；PDF15–16 AppendixA图A1/A2（已视觉检查）。
既有入口：[IND-D21.md](../../refs/directed_reading_20261029/cards/IND-D21.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### IND02/T1

**论文明确说明**；TARD: Test-time domain adaptation for robust fault detection under evolving operating conditions。已知健康source和少量健康target；无fault训练；control与measurement角色。
位置：PDF14–17 §§3.1–3.3。
既有入口：[IND02.md](../../refs/directed_reading_20261029/cards/IND02.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### IND02/T2

**论文明确说明**；TARD: Test-time domain adaptation for robust fault detection under evolving operating conditions。AE输入[x,w]输出measurement；h主要w；AE冻结、MSE训练h、testAdaBN。
位置：PDF18–20 §4.1–4.2 Algorithm1。
既有入口：[IND02.md](../../refs/directed_reading_20261029/cards/IND02.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### IND02/T4

**论文明确说明**；TARD: Test-time domain adaptation for robust fault detection under evolving operating conditions。实际两流设施、表中过程量、1Hz/人为故障、2500和500正常target校准及逐case测试。
位置：PDF24–30 §5.2 Tables1/2；PDF35–37/39 §5.3 Tables5/6。
既有入口：[IND02.md](../../refs/directed_reading_20261029/cards/IND02.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### K01

**原论文/官方数据页明确**；KAIST_EVIDENCE.json。PMSM定子故障数据身份，Mendeley v5
位置：Abstract/Specifications; official v5 title/DOI; HumanLab EstablishedDataset#2。
既有入口：[KAIST_EVIDENCE.md](../setting_screening_20261029_v01/sources/KAIST_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮原文/静态代码/metadata的有限检查；不是实验。本轮再审不升级。

### K02

**原论文明确**；KAIST_EVIDENCE.json。一轴振动25.6kHz与三相电流100kHz，每条件120秒
位置：Specifications/§2; official v5 Description。
既有入口：[KAIST_EVIDENCE.md](../setting_screening_20261029_v01/sources/KAIST_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮原文/静态代码/metadata的有限检查；不是实验。本轮再审不升级。

### K03

**原论文明确**；KAIST_EVIDENCE.json。固定3000RPM与固定加载；不作多速多载数据
位置：Value of Data; §3.1; Table2。
既有入口：[KAIST_EVIDENCE.md](../setting_screening_20261029_v01/sources/KAIST_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮原文/静态代码/metadata的有限检查；不是实验。本轮再审不升级。

### K04

**用户条件及原论文；混杂结论推断**；KAIST_EVIDENCE.json。三功率各一台设备，功率/个体/结构参数混杂
位置：§3.1/Table1; user condition。
既有入口：[KAIST_EVIDENCE.md](../setting_screening_20261029_v01/sources/KAIST_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮原文/静态代码/metadata的有限检查；不是实验。本轮再审不升级。

### K05

**原论文声明；本地待核**；KAIST_EVIDENCE.json。作者声明同步；本地副本跨文件时间戳/公共触发未核
位置：Value of Data末段; missing raw TDMS。
既有入口：[KAIST_EVIDENCE.md](../setting_screening_20261029_v01/sources/KAIST_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮原文/静态代码/metadata的有限检查；不是实验。本轮再审不升级。

### K07

**代码静态核查**；KAIST_EVIDENCE.json。两原生采样率、1/3通道，normal/interturn/intercoil合三类
位置：preprocess_pmsm.py:20–27,121–123。
既有入口：[KAIST_EVIDENCE.md](../setting_screening_20261029_v01/sources/KAIST_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮原文/静态代码/metadata的有限检查；不是实验。本轮再审不升级。

### K08

**代码静态核查**；KAIST_EVIDENCE.json。按power/family/severity条件配对，不检查跨模态时间
位置：preprocess_pmsm.py:57–85。
既有入口：[KAIST_EVIDENCE.md](../setting_screening_20261029_v01/sources/KAIST_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮原文/静态代码/metadata的有限检查；不是实验。本轮再审不升级。

### K09

**代码静态核查**；KAIST_EVIDENCE.json。只检查单文件内通道长度/Fs/start一致
位置：preprocess_pmsm.py:96–112。
既有入口：[KAIST_EVIDENCE.md](../setting_screening_20261029_v01/sources/KAIST_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮原文/静态代码/metadata的有限检查；不是实验。本轮再审不升级。

### K10

**代码静态核查/数学换算**；KAIST_EVIDENCE.json。默认0.08s->2048振动点与8000电流点；必须同物理区间而非同点数
位置：preprocess_pmsm.py:91–94,114–123,129–158,184–186。
既有入口：[KAIST_EVIDENCE.md](../setting_screening_20261029_v01/sources/KAIST_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮原文/静态代码/metadata的有限检查；不是实验。本轮再审不升级。

### K12

**元数据已读**；KAIST_EVIDENCE.json。6 smoke manifest均16record且1窗/record；1000W3份NPY header确认
位置：receipts/headers below。
既有入口：[KAIST_EVIDENCE.md](../setting_screening_20261029_v01/sources/KAIST_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮原文/静态代码/metadata的有限检查；不是实验。本轮再审不升级。

### K13

**未核实**；KAIST_EVIDENCE.json。完整原始副本、独立重复run、正常两family文件是否副本、下载版本hash未核
位置：E:/电机数据集 unavailable; article file lists not repeat-session design。
既有入口：[KAIST_EVIDENCE.md](../setting_screening_20261029_v01/sources/KAIST_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮原文/静态代码/metadata的有限检查；不是实验。本轮再审不升级。

### K14

**拟定协议**；KAIST_EVIDENCE.json。可构造缺失/噪声/类比例/设备序，不能当自然发生
位置：conditioned on actual raw access and pairing verification。
既有入口：[KAIST_EVIDENCE.md](../setting_screening_20261029_v01/sources/KAIST_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮原文/静态代码/metadata的有限检查；不是实验。本轮再审不升级。

### K15

**原论文明确及任务拟定**；KAIST_EVIDENCE.json。三类固定空间可定义；severity注入非真实时间退化
位置：§3.2/Table2; local LABELS。
既有入口：[KAIST_EVIDENCE.md](../setting_screening_20261029_v01/sources/KAIST_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：本轮原文/静态代码/metadata的有限检查；不是实验。本轮再审不升级。

### M02/C3

**代码已证实**；Test-Time Selective Adaptation for Uni-Modal Distribution Shift in Multi-Modal Data。新域新seed重建模型/Adam、shuffle、一遍与评分
位置：code/chenmc1996__Uni-Modal-Distribution-Shift/run_tsa.py:85–181；dataloader.py预处理/中间帧/返回fbank,image。
既有入口：[M02.md](../../refs/directed_reading_20261029/cards/M02.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；代码结论仅静态检查；M02待映射补充。本轮再审不升级。

### M02/S1

**论文明确说明**；Test-Time Selective Adaptation for Uni-Modal Distribution Shift in Multi-Modal Data。单模态边缘变化/条件标签不变、架构
位置：PDF3 §3.1–3.2。
既有入口：[M02.md](../../refs/directed_reading_20261029/cards/M02.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；代码结论仅静态检查；M02待映射补充。本轮再审不升级。

### M03/C1

**代码已证实**；Smoothing the Shift: Towards Stable Test-Time Adaptation under Complex Multimodal Noises。三适应forward+更新后评分forward、筛选、仅LN、skip
位置：code/zrguo__SuMi/src/sumi.py:29–37,47–109,112–155；forward_and_adapt/configure_model。
既有入口：[M03.md](../../refs/directed_reading_20261029/cards/M03.md)。
范围：上阶段原记录（不是本轮新增阅读）：上阶段partial原卡证据；本轮不升级。本轮再审不升级。

### M03/C2

**代码已证实**；Smoothing the Shift: Towards Stable Test-Time Adaptation under Complex Multimodal Noises。每域新源模型/optimizer、shuffle、一遍及update后评价
位置：code/zrguo__SuMi/main.py:143–159；train.py:11–38,41–76；initiate/train_model。
既有入口：[M03.md](../../refs/directed_reading_20261029/cards/M03.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### M03/C3

**代码已证实**；Smoothing the Shift: Towards Stable Test-Time Adaptation under Complex Multimodal Noises。张量shape/单帧选择/音频预处理/默认类别与统计
位置：code/zrguo__SuMi/main.py:29–55,99–138；dataloader.py:103–125,166–229,274–319；models/cav_mae.py forward_eval。
既有入口：[M03.md](../../refs/directed_reading_20261029/cards/M03.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### M03/S1

**论文明确说明**；Smoothing the Shift: Towards Stable Test-Time Adaptation under Complex Multimodal Noises。任务/源目标权限/weak与strong OOD定义
位置：PDF4 §3.1。
既有入口：[M03.md](../../refs/directed_reading_20261029/cards/M03.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### M03/S3

**论文明确说明**；Smoothing the Shift: Towards Stable Test-Time Adaptation under Complex Multimodal Noises。数据、优化器、阈值、batch、5seeds、single/mixed-domain实验
位置：PDF7–9 §4.1–4.2；Tables1–4；Figs4–6。
既有入口：[M03.md](../../refs/directed_reading_20261029/cards/M03.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### M03/S5

**论文明确说明**；Smoothing the Shift: Towards Stable Test-Time Adaptation under Complex Multimodal Noises。数据单位、零缺失、IQR插值、类别平衡、附录任务扩展
位置：PDF14–18 Appendix A/B/C.1–C.3。
既有入口：[M03.md](../../refs/directed_reading_20261029/cards/M03.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### M05/C1

**代码已证实**；Test-Time Adaptation for Combating Missing Modalities in Egocentric Videos。tar读取/shuffle/metadata视图/配对与缺失/预处理
位置：code/meryusha__midl_tta/datasets/dataset_builders.py:106–140,199–340；build_dataset_inference/custom_video_imu_decoder；common/transforms.py:143–180。
既有入口：[M05.md](../../refs/directed_reading_20261029/cards/M05.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### M05/C2

**代码已证实**；Test-Time Adaptation for Combating Missing Modalities in Egocentric Videos。LN更新/固定预测表/SGD/MI与KL方向/评分logits
位置：code/meryusha__midl_tta/lightning_module.py:808–867,870–892,933–991,997–1059；tta_lightning_model。
既有入口：[M05.md](../../refs/directed_reading_20261029/cards/M05.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### M05/C3

**代码已证实**；Test-Time Adaptation for Combating Missing Modalities in Egocentric Videos。完整子集适应保存末态后评缺失子集、batch3/3视图、source预测预计算
位置：code/meryusha__midl_tta/scripts/inference/tta_epic/tta_inference_epic.sh:58–125；README.md:38–85；configs/finetune/EPIC/default.yaml:63–79；configs/finetune/default.yaml:123–150。
既有入口：[M05.md](../../refs/directed_reading_20261029/cards/M05.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### M05/S1

**论文明确说明**；Test-Time Adaptation for Combating Missing Modalities in Egocentric Videos。输入m/P/任务/zero padding/源模型权限
位置：PDF3–4 §3.1。
既有入口：[M05.md](../../refs/directed_reading_20261029/cards/M05.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### M05/S2

**论文明确说明**；Test-Time Adaptation for Combating Missing Modalities in Egocentric Videos。严格预测后更新、当前样本近似、完整模态更新、MI+KL
位置：PDF4–5 §3.2/§4；Eq1–2；PDF14 Appendix A。
既有入口：[M05.md](../../refs/directed_reading_20261029/cards/M05.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### M05/S4

**论文明确说明**；Test-Time Adaptation for Combating Missing Modalities in Egocentric Videos。LTA/Ego4D额外权限、LN-only/grid search/SGD/5 seeds
位置：PDF7–8 §5.3–5.4；PDF14 B.1；PDF15 B.3。
既有入口：[M05.md](../../refs/directed_reading_20261029/cards/M05.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### NMM01/S1

**论文明确说明**；Audio-Visual Continual Test-Time Adaptation without Forgetting。任务/source-free/一次forward/unknown boundary/disjoint/相同类先验及模型tokens
位置：PDF4–5 §3。
既有入口：[NMM01.md](../../refs/directed_reading_20261029/cards/NMM01.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### NMM01/S2

**论文明确说明**；Audio-Visual Continual Test-Time Adaptation without Forgetting。输入shape/统计/检索/EMA/新增merge与memory
位置：PDF7–10 §4.2–4.3；Eq1–9；Fig4。
既有入口：[NMM01.md](../../refs/directed_reading_20261029/cards/NMM01.md)。
范围：上阶段原记录（不是本轮新增阅读）：上阶段partial原卡证据；本轮不升级。本轮再审不升级。

### NMM01/S4

**论文明确说明**；Audio-Visual Continual Test-Time Adaptation without Forgetting。每task完整testset/B32/Adam/τ/结果顺序/source forgetting/buffer ablations
位置：PDF11–15 §5.1–5.2；Tables1–3；Figs5–9。
既有入口：[NMM01.md](../../refs/directed_reading_20261029/cards/NMM01.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### NOTE/N1

**论文明确说明**；NOTE: Robust Continual Test-time Adaptation Against Temporal Correlation。IABN统计纠偏、PBRS与适配频率/推理顺序
位置：PDF pp.3–6，§2/§3.1–3.3，Eq1–6，Algorithm1。
既有入口：[NOTE.md](../../refs/directed_reading_20261029/cards/NOTE.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### NOTE/N2

**论文明确说明**；NOTE: Robust Continual Test-time Adaptation Against Temporal Correlation。源IABN训练、人工/真实流、数据权限和种子
位置：PDF pp.6–10，§4/§4.1/§6，Tables1–3；p14 checklist。
既有入口：[NOTE.md](../../refs/directed_reading_20261029/cards/NOTE.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### NOTE/N3

**代码已证实**；NOTE: Robust Continual Test-time Adaptation Against Temporal Correlation。PL前向、评价第二前向、64触发、memory重用且仅熵更新
位置：code/NOTE/learner/note.py:NOTE.__init__ L15–49, train_online L52–134；learner/dnn.py:evaluation_online L381–468。
既有入口：[NOTE.md](../../refs/directed_reading_20261029/cards/NOTE.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### NOTE/N4

**代码已证实**；NOTE: Robust Continual Test-time Adaptation Against Temporal Correlation。全目标预加载、真类造Dirichlet、尾部丢弃与checkpoint初始化
位置：code/NOTE/learner/dnn.py:__init__ L22–115, target_data_processing L118–225；tta.sh L126–146逐TGT启动。
既有入口：[NOTE.md](../../refs/directed_reading_20261029/cards/NOTE.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### SC01

**原说明明确说明**；HUST_SCARA_EVIDENCE.json。机器人J3轴丝杠4状态：正常、缺10个滚珠、花键螺母卡滞、螺旋螺母卡滞；六电通道同时采集：速度反馈、电流反馈、U/V/W相反馈电流、d轴反馈电流。
位置：D:/数据集/SCARA机器人多模态数据说明.pdf：PDF p1 §1.1。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：不能把每个电通道当独立物理模态；六电通道内部同时采集不自动证明电-振跨设备硬同步。。本轮再审不升级。

### SC02

**原说明明确说明**；HUST_SCARA_EVIDENCE.json。0/3/6/9kg四负载，另有2500/3000/3500/4000r/min最大转速；有限电采样为1024点、1/1.6/8kHz，1与1.6kHz上升沿触发；500Hz连续电采样每工况>2min。
位置：D:/数据集/SCARA机器人多模态数据说明.pdf：PDF pp.1–2 §1.1–1.2/Table1。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：MBGM目前processed子集为4000r、1.6kHz，不能把原说明所有采集设置都当已在本地processed库可用；1.6kHz仅4000r能覆盖完整运动周期。。本轮再审不升级。

### SC03

**原说明明确说明**；HUST_SCARA_EVIDENCE.json。原说明有12根丝杠/16个健康状态样本、四批，正常丝杠可去滚珠后作为Ball；表2提供物理丝杠编号；振动每工况重复采两次，文件名含编号/负载/转速/次数。
位置：D:/数据集/SCARA机器人多模态数据说明.pdf：PDF pp.2–4 §1.3/Table2、§2末段。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：不能以class/load命名替代物理丝杠ID；同一正常丝杠与缺滚珠故障若跨训练/测试需考虑个体关联。此处证明原设计有重复记录，不证明全部记录/配对map当前可访问。。本轮再审不升级。

### SC04

**原说明明确说明**；HUST_SCARA_EVIDENCE.json。振动有相同名义负载/转速，但独立设备，采样1.6/3.2/6.4/12.8/25.6/51.2kHz；每次20或30完整周期加一个余量周期。
位置：D:/数据集/SCARA机器人多模态数据说明.pdf：PDF pp.3–4 §2/Table3。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：说明没有电采集触发与振动起点共时的配对表、时钟误差或逐样本映射；工况一致、文件等长或采样率相同都不足证明同一物理时间窗。。本轮再审不升级。

### SC05

**本地文件头已核查**；HUST_SCARA_EVIDENCE.json。现可见processed路径仅第1批/4000r/1600Hz_elc，四负载data均(200,1024,9) float64、C-order；label(200,) float64。
位置：D:/数据集/机器人数据集/SCARA_datasets/electrical_vibration_1600Hz_vib/第1批/4000r/1600Hz_elc/ 四个data/label；本轮sources/HUST_SCARA_array_header_observations.json。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：仅header与label前4项。Npy有9列不能自行证明9个传感器、同步或raw文件对应；未跑采样分布统计。。本轮再审不升级。

### SC06

**项目记录明确说明＋代码静态核查**；HUST_SCARA_EVIDENCE.json。当前MBGM每stored acquisition为样本，选1–5五电流通道与6–7两振动通道，0/8不用；getitem返回float [5,1024]与[2,1024]（由header+切片静态推断）。
位置：D:/github/MBGM/src/MyDataset.py:SCARADataset L63–70/L145–159；paper/experiments/data_protocol_audit.md:L20–28；formal.tex:L362–389。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：电列0为speed来自登记，8未知；两振动的安装轴/单位/物理来源仍未取得。当前npy样本绑定是stored bundle，不等于已核实电-振同步。。本轮再审不升级。

### SC07

**项目记录明确说明**；HUST_SCARA_EVIDENCE.json。每1024点样本被登记为独立采集而非共享长record滑窗，原说明也给独立触发有限采样。
位置：D:/github/MBGM/paper/experiments/data_protocol_audit.md:L26–28/L47；D:/数据集/SCARA机器人多模态数据说明.pdf：PDF p2 §1.2。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：独立采集不构成连续部署时间；processed样本序号/物理丝杠/原csv/振动片段映射与实际时间戳未随npy保留，本轮未核可逆映射。。本轮再审不升级。

### SC08

**代码静态核查**；HUST_SCARA_EVIDENCE.json。SCARA按文件名kg分source/target；source random class-stratified train/val；test loader shuffle=False；target标签与load元数据均由Dataset返回。
位置：D:/github/MBGM/src/MyDataset.py:SCARADataset L73–107/L145–159；src/MyHelper.py:L76–89/L137–148。
既有入口：[HUST_SCARA_EVIDENCE.md](../setting_screening_20261029_v01/sources/HUST_SCARA_EVIDENCE.md)。
范围：上阶段原记录（不是本轮新增阅读）：shuffle=False只保持构造后的数组顺序，不能证明真实时间顺序；若拟定无标签/未知边界流，需隔离这些元数据，不能直接把现有DG/UDA训练器当TTA实现。。本轮再审不升级。

### TS-T09/C3

**代码已证实**；CANDI: Curated Test-Time Adaptation for Multivariate Time-Series Anomaly Detection Under Distribution Shift。先读source train/val和整test baseline/labels；主TTA循环score先记录再adapt；直接窗口metrics。
位置：code/kimanki_CANDI/predictor.py:Predictor.predict:34–80；get_results:141–167。
既有入口：[TS-T09.md](../../refs/directed_reading_20261029/cards/TS-T09.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### TS-T09/C4

**代码已证实**；CANDI: Curated Test-Time Adaptation for Multivariate Time-Series Anomaly Detection Under Distribution Shift。冻结AE、val raw+latent/cov、两类buffer独立S步，optimizer持久，test label只用于选样异常计数（已读路径）。
位置：code/kimanki_CANDI/tta/candi/adapter_candi.py:CANDIAdapter.__init__:106–161、get_samples_to_adapt:164–244、adapt:247–285、MLPAdapter.calculate_loss:299–309。
既有入口：[TS-T09.md](../../refs/directed_reading_20261029/cards/TS-T09.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### TS-T09/S1

**论文明确说明**；CANDI: Curated Test-Time Adaptation for Multivariate Time-Series Anomaly Detection Under Distribution Shift。时序train/val/test定义、window重建score、normal validation参考、Mahalanobis FPM。
位置：PDF3–4 Problem Formulation/FPM Eqs1–8。
既有入口：[TS-T09.md](../../refs/directed_reading_20261029/cards/TS-T09.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### TS-T09/S3

**论文明确说明**；CANDI: Curated Test-Time Adaptation for Multivariate Time-Series Anomaly Detection Under Distribution Shift。normal last20%val、L10/batch256/downsample5；1/5steps grid、SGD momentum/clip、min16缓存、A40/3seeds。
位置：PDF5–6 Experimental Setup；PDF11 Additional Implementation Details；PDF12 Table7。
既有入口：[TS-T09.md](../../refs/directed_reading_20261029/cards/TS-T09.md)。
范围：上阶段原记录（不是本轮新增阅读）：上一轮partial卡片；非复现实验。本轮再审不升级。

### X03

**代码静态核查＋实际运行待核**；NORMALIZATION_FOLLOWUP.json。load_data默认norm=False返回原信号；norm=True对整条record按通道fit StandardScaler后才切窗。主程序默认False，当前NPY是否确由该参数生成没有运行命令/原始比对证据。
位置：D:/Research/zjh-数据预处理/generate_HUST_datasets.py:load_data L12–46；main L77–90、99–103。
既有入口：[NORMALIZATION_FOLLOWUP.md](../setting_screening_20261029_v01/sources/NORMALIZATION_FOLLOWUP.md)。
范围：上阶段原记录（不是本轮新增阅读）：若采用norm=True的全record预处理，目标流会预用同record后续统计；这里只是条件性权限风险，不断言现NPY已经泄漏。需核生成参数，或只使用源固定/当前窗可观测的预处理。。本轮再审不升级。
