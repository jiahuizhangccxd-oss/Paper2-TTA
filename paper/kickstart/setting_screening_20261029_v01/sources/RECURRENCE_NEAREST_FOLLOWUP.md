# 回访与重置 Setting 的直接近邻补读

记录日期：2026-10-30。只复用现有文献库PDF，未下载新论文、未读取或运行新代码、未改manifest/阅读状态。以下是针对S05回访/重置条件的局部补读，三篇均仍为`partial`；PDF可解析/归档成功不代表全文精读。本轮提取了辅助逐页文本，实际阅读仅下列页节，不把提取页数当阅读页数。

**结论：域回访、未知域数、长期持续状态、选择性重置都有直接已有研究。S05不能以这些关键词本身作为未研究的区别。** 可以讨论的区别是工业物理双模态、允许的源准备/缓存/模型池预算，以及回访时使用不重复的独立原始记录；是否构成实质研究问题，还需对齐近邻权限与数据条件，不是创新结论。

## 1. EP28 / R59 — Persistent Test-time Adaptation in Recurring Testing Scenarios

- 既有正式库版本：NeurIPS 2024，41页；作者Trung-Hieu Hoang、Duc Minh Vo、Minh N. Do。复用`papers/topic_survey_batch01_20261019/library/P01_dynamic_multimodal_balance/R59_2024_Persistent_Test_time_Adaptation_in_Recurring_Testing_Scenarios.pdf`。
- 此前登记只读摘要和PDF1/7；本次实际补读PDF3（§2尾/§3.1）、5–7（§3.3/§4/§5.2）、20（附录D.1–D.3）、23–24中E.3–E.4段落；PDF22只查Algorithm1输入/初始化，不逐步核算法。其余理论证明、完整结果及源码未核验。

|本文件证据ID|等级|核对结果|PDF定位|
|---|---|---|---|
|RC01|论文明确说明|Recurring TTA重复访问D个分布K次；主实验K=20。CIFAR/ImageNet腐蚀分类、DomainNet固定类别；用Dirichlet构造类别相关batch，不是工业新采集记录序列|p3 §3.1；p7 §5.2|
|RC02|论文明确说明|附录说固定腐蚀顺序便于复现，也做每次回访随机域顺序；构造目的包括长期塌缩诊断|p20 D.1–D.3|
|RC03|论文明确说明|需每类源分布特征均值/对角协方差。可以预先随模型提供；论文实际遵循另一方式：取无标签源分布样本，用源模型伪标签估计，默认用100%源validation/test集合|p6 §4 Eq6；p23–24 E.4|
|RC04|论文明确说明|采用mean-teacher、running feature统计、源模型锚点及类别平衡memory。memory是64张历史目标图像；论文讨论未来可换为特征，说明当前不是仅参数/统计缓存|p6 §4；p23 E.3；p22 Algorithm1输入|
|RC05|推断/仍待核|主实验是同一视觉benchmark环境循环，未给独立新工业run回访证据。不能把K=20视为20次独立采集；每轮图像是否同index重放/重排，以及loader内采样变化需源码，此处未核|p7 §5.2+p20 D.3；未读源码|

**对S05的意义：** 回访下防塌缩且类相关并非空白；若S05要求不存历史raw、无源分布校准，权限就与PeTTA不同，必须让其额外资源显式列出。若只是把PeTTA回访协议换到工业分类，不应自动称实质新Setting。

## 2. EP35 / R66 — ReservoirTTA: Prolonged Test-time Adaptation for Evolving and Recurring Domains

- 既有正式库版本：NeurIPS 2025，47页；作者Guillaume Vray、Devavrat Tomar、Xufeng Gao、Jean-Philippe Thiran、Evan Shelhamer、Behzad Bozorgtabar。复用`.../R66_2025_ReservoirTTA_Prolonged_Test_time_Adaptation_for_Evolving_and_Recurring_Domains.pdf`。
- 此前登记读PDF1/6/7；本次读PDF3（§3.1）、5–7（§4–5）；p29只读源样本数/阈值敏感性文字，p35–36只读Table10/H中源校准、容量与实现说明。未精读理论、完整附录、源码或计时实现。

|证据ID|等级|核对结果|PDF定位|
|---|---|---|---|
|RC06|论文明确说明|区分Recurring CSC（结构顺序回访）、CDC（动态变化回访）、CCC（渐变）。目标域数训练时未知；分类20轮，ACDC分割四天气重复10轮|p3 §3.1；p7 §5|
|RC07|论文明确说明|用冻结ImageNet预训练VGG19的batch style特征做在线域聚类；源域style均值初始化质心，源style距离分位定阈值。实际Table10/H用2000 source examples，不是只给权重即可原样初始化|p5 §4.1；p29相关文字；p35 Table10、p36 H开头|
|RC08|论文明确说明|保留style向量reservoir、动态质心及域专属可训练参数池；只更新选中模型，再按软assignment形成预测参数。只存可训练参数而非完整模型，仍有多模型状态容量，Kmax=16/M=1024|p5–6 §4.1–4.2；p35 Table10|
|RC09|论文明确说明＋待核|主适应反馈无标签，paper background称源数据不可访问，但实现前准备实际取源样本；主方法历史style向量不是raw图像回放。基底TTA方法可另有Fisher/memory权限，不能统一称纯weights-only|p3背景；p5–7；p35–36；各基底实现未核|
|RC10|推断/仍待核|20轮视觉benchmark及10轮ACDC重复不是独立工业新run回访的证据；未从这些页确认每visit原图index、采样/重排及分割帧是否相同。没有代码核查，不填成已证实“严格同图重播”或“每轮新样本”|p7 §5及未核代码边界|

**对S05的意义：** 无已知域数时检测/重用历史域状态已经有直接近邻；“保留一个小状态”与其1024 style、16域参数、冻结VGG及源准备的预算权限不同，才是可明确比较的条件差异。多模态物理可靠性与工业独立run条件在本轮所读部分未见验证，属于潜在区别、待核。

## 3. EP10 / R41 — When and Where to Reset Matters for Long-Term Test-Time Adaptation

- 既有正式库版本：ICLR 2026，28页；作者Taejun Lim、Joong-Won Hwang、Kibok Lee。复用`.../R41_2026_When_and_Where_to_Reset_Matters_for_Long_Term_Test_Time_Adaptation.pdf`。
- 此前登记读PDF1/5；本次读PDF3–6（§3.1–§4.1及选择性reset/状态）；PDF18只查Algorithm1输入/顺序及Table14；PDF19只读附录B中IN-C/CIN-C/CCC/IN-D109的构造说明。其他结果/附录及源码未核。

|证据ID|等级|核对结果|PDF定位|
|---|---|---|---|
|RC11|论文明确说明|任务定义为source模型、无源样本、目标样本按序到达且处理后不可访问；先以当前模型生成/评价预测，再无标签适应。不是历史raw replay|p3 §3.1；p18 Algorithm1（paper顺序，未代码核验）|
|RC12|论文明确说明|用预测集中度及累积EMA触发/选择性重置，保存source权重、参数与Fisher的CMA/EMA积累，重置时保留/恢复历史知识；不是每域从零开始|p3–5 §3.3–3.5；p18 Algorithm1|
|RC13|论文明确说明|IN-C取4种最高级污染、每种5K图，整个固定序列20次、合计400K；IN-D109也循环4域20次。这是固定benchmark循环，不是20次独立原始采集；CCC/CIN-C另为不同长流|p5 §4.1；p19 AppendixB|
|RC14|论文明确说明＋待核|超参数用CCC-Hard某holdout的5%选择后跨数据集用；困难污染/域根据source accuracy筛选。这里的标签/验证权限属于benchmark/选模条件，不能静默视为工业全无标签部署选模。是否用标签做holdout调参的完整过程本轮未读源码确认|p5–6 §4.1；p19 B|
|RC15|待核实|ASR保留source参考与Fisher参数状态，不存原始目标样本；基底如EATA可能另需源Fisher样本，底层optimizer moments在选择性reset时具体清理规则未从所读页完全复原|p3–5/p18；未核对应代码|

**对S05的意义：** 单遍到达、无raw replay、未知未来域变化和选择性重置本身已有直接研究，不能单凭这些权限宣称不同。回访时拿新独立record、物理双模态质量变化/真实采集条件是需明确的评估与输入区别；是否足以支撑研究动机仍待验证。

## 对“独立新记录回访”的统一判断

1. 三篇都明确研究重复/回访或长期塌缩，不能写“回访未被研究”。
2. 本轮确认的是**分布/域回访**。EP10的IN-C实验明确循环相同有限数据集合；EP28/EP35现有页节未给新独立原始记录的run设计，实际index去重/重采样未核。不能把视觉循环当工业新run独立证据，也不能从局部未说明断言所有实验都是完全相同window重放。
3. 工业S05若要求回访用不重复且记录级隔离的新run，这是一项更严格的评价条件；它首先用于排除泄漏/重复记忆，不自动成为算法创新。若HUST/SCARA/KAIST只有单条原始run，各时间block只能提供受限代理证据，应标B/C；完全同窗播放不作新的独立复测。
4. 源准备/源统计、目标raw memory、style向量缓存、域参数池、Fisher/optimizer状态分别列资源。PeTTA、ReservoirTTA和ASR三者不能在省略这些差异后直接比较。

本补读没有生成新算法损失、模块或完整伪代码；公式/Algorithm编号仅用于定位已有工作。正式文献库及旧阅读证据保持原样。
