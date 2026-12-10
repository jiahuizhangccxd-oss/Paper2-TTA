# BoTTA — BoTTA: Benchmarking On-device Test Time Adaptation

作者：Michal Danilowski; Soumyajit Chatterjee; Abhirup Ghosh

正式题录：SenSys 2026；2026；DOI：10.1145/3774906.3800498；arXiv：2504.10149v2。

[正式/可靠入口](https://dl.acm.org/doi/10.1145/3774906.3800498)

本地PDF：[实际文件](D:/Research/zjh-TTA-Learning/papers/topic_survey_batch01_20261019/library/P01_dynamic_multimodal_balance/R28_2026_BoTTA_Benchmarking_On_device_Test_Time_Adaptation.pdf)

SHA256：`3e717b83f2012df0a689fd0254c30d4dc9157cf1bf2600c988c10a5e30cb119b`

版本界限：作品正式SenSys2026、DOI10.1145/3774906.3800498；本卡实读2025 arxiv2504.10149v2（14页），只记录该版证据；正式版13页/UCI-HAR等扩充未据此混入。独立作品只计1篇。[S1,S22]

## 入选和实际阅读范围

把有限目标缓存、有限类别/域覆盖、冻结部署及真实设备memory作为条件拆开。与strict online CTTA有关键边界，适合作为工业设备预算讨论的对照，而非直接多模态证据。[S2–S14]

既有范围：本轮阅读arXiv v2摘要与§2.3/§4（PDF p3-6）及部分结果p11；正式版仅题录/摘要和在线HTML局部，未全文精读。

本轮范围：定向读2025-04-16 arxivv2主体p1–12（含§2.3、§4全部、§5–9协议和结果、§10–11局限性解释）；没有官方源码检查、正式版全文对照或复现。保留partial。

实际阅读PDF页：[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]。预印本无单列附录；读p1–12全部正文、设置及结果讨论。p13–14参考文献仅定位TTAB/既有方法，不逐篇核验；正式版PDF未读。

状态：`partial`。笔记生成不构成全文精读认证。

关联问题：

- Q001：适应当前样本后立刻评价，还是缓存适配后冻结预测未来样本？
- Q001：适配类/域覆盖变化是否同时改变样本量？
- Q001：设备允许何种缓存、随机访问与资源时机？

## A. 任务定义与输入输出

### 研究任务

固定类别的图像分类TTA benchmark，研究有限目标子集与设备部署资源；periodic adaptation而非方法本身的CTTA持续流算法。[S2,S3,S6]

### 原始数据

CIFAR10-C合成污染对象图；PACS多域对象图。预印本没有原始振动/声音/IMU或其他模态输入；2026正式摘要额外数据不混入。[S1,S4]

### 模态

单视觉；corruption/domain/augmentation不是多模态。论文明确把其他模态留未来。[S1,S4]

### 样本单位

单幅图像/一个固定对象类；适配集ΔT是目标全集Dt子集，不是一个时间连续采样段的定义。[S2,S4,S8]

### 模型输入含义

原始图像经模型/TTAB预处理送入分类网络；具体dtype、缩放、归一化及resize pipeline本版未说明，未读官方code。[S5,S17]

### 模型输入shape

未说明。仅知batch64、ResNet26/50与ViT型号vit-small-patch16-224；不能用型号或CIFAR习惯补出实际tensor维度。本卡不填运行shape。[S5,S9,S17,S18]

### 模型输出含义

固定类预测与accuracy，通常分类logits/概率到类别的接口属于任务推断；输出实际源码不可查。[S2,S18]

### 模型输出shape

概念推断logits[B,K]/类别[B]，K10(CIFAR)/7(PACS)；论文未显式写output tensor shape，未代码核验。[S4,S18]

### 源/目标/域/类别

clean CIFAR10→CIFAR10-C Gaussian/Fog等；PACSPhoto→Art/Cartoon/Sketch，Fig7另有Sketch→Art设置。类别全集保持相同，适配子集可能只暴露其中k类；mixed-domain是随机混合而非明确域切换时间流。[S4,S10–S12,S20]

### 数据权限

适配器可随机访问有限无标签ΔT，评价器使用target labels；使用标签构造有限类别子集属于benchmark采样权限，不能视为部署已知真实类别。默认不访问源训练set、只有预训练model，源训练具体来源TTAB；历史target buffer允许存在，规则未具体化。[S2,S3,S5,S6,S11,S17]


## B. 数据流

### 真实数据链

已有clean/source checkpoint与target图像 → 按有限样本/类/域/复合腐蚀规则构造ΔT → batch64调用原TTA方法适配 → 取处理完ΔT的最终状态 → 保存/载入 → 冻结所有参数和test-batch BN → 分别预测ΔT、Dt、ΔOOD → 评价accuracy；设备另profile资源。[S3–S14]

### batch构成

64；尽量选择ΔT大小保证最后batch满。类别/样本可随机选，batch抽样随机；无多传感器配对/同步。v2没有足够细节保证样本顺序/迭代遍数完全还原。[S9,S11,S17]

### 到达与排序

从有限target集合随机抽取，不是原生时序流；§6固定预选集合但batch随机，§7混合domain随机选。没有真实连续采集时间戳、未知domain边界到达序列定义。[S2,S10–S12]

### 域切换

场景3是把k域样本混入ΔT，场景4是同图多腐蚀，均不能当连续域切换CTTA；设备periodic任务的确切域边界/切换触发未形式化。[S6,S12,S13,S17]

### 重复访问

允许随机访问小缓存，先适配后重新在ΔT评价必然再次访问同样本；Dt包含ΔT。原方法内部多轮/epoch数、跨period历史buffer重复与淘汰未说明，不能写严格单遍，也不能断言实际使用了固定多epoch。[S2,S6,S8,S17]

### 缓存与访问权限

ΔT为设备可访问缓存；性能评估再访问ΔT/Dt/ΔOOD标签。新一周期可缓冲目标用于下一机会，但本版未给容量/选择/回放算法。[S6,S8,S17]

### 预测—更新—评价

适配阶段先让原方法遍历ΔT，最终θΔT保存再load；评价阶段只冻结predict，不再用评价batch更新BN。不是同一到达batch更新后立刻算online accuracy；各原法adapt internal顺序未核实。[S6–S9,S15–S17]

### 未来数据/完整目标集访问

conceptual deployment在buffer积累后适配、用于未来样本；benchmark却在完整已知Dt/ΔOOD做离线冻结评估，未给真正带时钟未来流。研究者用类别/域label定义子集，adapter本身不可读标签；不能混称零label权限系统。[S3,S6,S8,S11,S12]

### 具体流转例子

示意：设备先缓存512张某污染图作为ΔT，原TTA方法在batch64上适配，最终checkpoint存盘后重载并冻结；用同512图、目标大集合Dt、未覆盖旧类ΔOOD分别算accuracy。这里512仅解释流程的示意取值；若Dt包含这512张，Dt准确率不等于纯held-out未来集。原法迭代次数与缓存更新规则未说明。[S6–S10]


## C. 模型更新机制

### 源模型训练

采用TTAB提供的ResNet26/50/ViT pretraining参数；本轮未拿到对应checkpoint hash/训练配置。CIFARclean训练、PACSPhoto等源域据图文；不同场景源域不能统一成一个。[S5,S10]

### 测试初始化

实验定义从θS对ΔT得θΔT；periodic部署后的下一轮从θS重启还是上次θΔT接着适配，本版未给统一实现。不得自行填reset规则。[S2,S6,S17]

### 可训练参数

取决于TTA基线，纸面TENT/SAR熵/归一化相关、SHOT encoder/伪标签、NOTE instance-aware BN、T3A分类器原型，无本benchmark统一新参数组。精确清单与实现都未核实；evaluation阶段全冻结。[S7,S15–S17]

### 冻结部分

evaluation冻结全部model参数且不test-time更新BN；T3A调classifier但不fine-tune encoder是纸面说明。adaptation阶段各基线的frozen参数未逐法核实。[S7,S15]

### 归一化状态

明确冻结评价阶段BN/currentbatch更新；适配时BN统计如何累计、storage/load是否包括buffers、NOTE IABN状态如何保存，源码不可查，本版未明确。[S7,S16,S17]

### 损失和反馈

本benchmark不提出新loss；表2有TENT entropy/SARsharpness-awareentropy/SHOTpseudo-label/NOTEIABN/T3Aoptimization-free。精确loss公式、权重、可信阈值等未说明，不根据方法名补造。[S15,S17]

### 前反向与更新次数

未说明每到达sample/batch具体forward/backward/update数；T3A不做encoder反向、其他方法有梯度是类别性纸面描述。epoch/多轮适配次数未说明；不能用batch64推导总预算。[S9,S15–S17]

### 跨batch状态

最终θΔT存storage/重载，部署frozen predictor+目标buffer；基线teacher/optimizer/prototype/normalization状态和跨周期保留规则均未核实。[S6,S7,S17]

### 重置规则

每个独立benchmark条件从source model适配是定义；跨batch/跨domain/跨period的确切reset或restore与source snapshot机制未说明。evaluation不更新。[S2,S6,S7,S17]

### 跳过/触发

conceptual机会由资源可用与buffer size决定，但没有给阈值算法/固定周期/自适应触发器。各方法samplefilter/skip未知。[S6,S17]

### 原协议伪代码

```text
benchmark协议还原（非新增算法；原adapter内部未说明处不补造）
for condition in limited_samples/classes/domains/compound_shift:
  Delta_T = sample_target_subset(condition)  # labels may define evaluation subsets; do not pass labels to adapter
  M = initialize_from_source_checkpoint()
  M_final = original_TTA_method(M, Delta_T, batch_size=64) # exact steps/epochs not specified here
  save(M_final); M_eval = reload(M_final)
  freeze_all_parameters(M_eval); disable_test_batch_BN_updates(M_eval)
  for E in [Delta_T, D_T, Delta_OOD_if_defined]:
    yhat = predict_frozen(M_eval,E)
    report_accuracy(yhat, labels_E) # evaluator only
# conceptual next period: buffer target data until resource/buffer opportunity; unspecified trigger/reset not invented.[S3,S6–S9,S17]
```


## D. 评价与边界

### 划分与潜在泄漏

ΔT⊂Dt，ΔT self-evaluation会复用适配样本，Dt也并非与ΔT完全互斥；ΔOOD在类/域维度不交，但均源固定类别世界。有限类别实验类数和样本数同时增长是混杂，paper已承认，不能单因果归因为类别覆盖。[S8,S11,S19,S20]

### 超参数/选模

选择处理完ΔT后的最终checkpoint，无基于target label early stop；为满末batch控制ΔTsize。原方法超参推荐/调优具体权限未给出，不能声称全部严格无label选模。[S5,S9,S17]

### 指标/种子/重复统计

accuracy及相对源模型accuracy比值；5次independentseed取median，§9例外；seed列表/置信区间未说明。场景2/3抽样会让domain/class组合和数据量变化，不能将单曲线差视为统一统计显著结论。[S9,S11,S12；PDF p8 Relative accuracy gains]

### 计算与访问预算

v2设备RaspberryPi4B8GB/JetsonOrin，峰值内存及CPU/GPU利用率；未提供统一forward/backward次数/adapter各epoch/全部预计算开销，原source训练未计本轮部署适配。正式版energy/latency不计本卡已读证据。[S14,S17,S22]

### 可支持结论与外推边界

支持有限cache、冻结部署、类/域覆盖与设备memory需要被显式评估；不能外推至严格单遍未知边界CTTA、真实工业多模态、多传感器异步输入或未知新类识别。paper称方法在其场景失败不等于所有TTA/数据均失败；SHOT排名受模型和冻结协议影响。[S2,S6–S14,S20,S21]

## 论文—代码检查与差异

未核验源码；只有官方代码声明和2026-10-29 API404记录。不能写代码已证实。

冻结commit：`未取得`。

- https://github.com/m-danilow/BoTTA（官方声明，当前公开访问404）

实际检查的文件（不表示整仓库核验）：


差异/边界：

- 正式版与本地v2预印本不同：只将v2的两图像dataset/memory-utilization视作已读内容；正式新增材料需要正式PDF。[S1,S22]
- 源码无法读取，因此没有论文—代码一致性结论；不因有GitHub URL就标代码验证完成。[S16]

## 证据登记

标记分别为“论文明确说明”“代码已证实”“推断”“未核实”；页码均为PDF页，不与印刷页混用。代码路径相对本轮目录，具体冻结版本见上。

| ID | 证据等级 | 判断 | 证据位置 |
|---|---|---|---|
| S1 | 论文明确说明 | 实读arxiv2504.10149v2，首页日期16Apr2025，14页；本版只以CIFAR10-C与PACS图像分类作实验证据，§4.2.1把其他模态留未来。不能将2026正式版的额外UCI-HAR/能耗指标合并进本版。 | PDF p1 frontmatter；p2 §1贡献；p6 §4.2.1 |
| S2 | 论文明确说明 | 设源/目标固定类集C(Ds)=C(Dt)，仅研究input covariate shift；ΔT是设备可随机访问的有限无标签适配子集，Dt是完整目标范围。不是新类增量。 | PDF p3–4 §2.3/Table1；p5 §4.1.1 |
| S3 | 论文明确说明 | 五种benchmark：有限适配样本、有限类别、混合域、单样本多重腐蚀、真实设备资源；评价器可读目标标签而adaptation工具不可读。 | PDF p4 §4.1；p5 §4.1.1–4.1.4；p6 §4.1.5 |
| S4 | 论文明确说明 | CIFAR10-C10类/15腐蚀×5级、每腐蚀10000图；PACS7类、Photo1670/Art2048/Cartoon2344/Sketch3929，域和类数量不平衡。只有图像输入，不是多个模态编码。 | PDF p6 §4.2.1 |
| S5 | 论文明确说明 | 基线TENT/SAR/SHOT/NOTE/T3A；模型ResNet26/50、ViT(vit-small-patch16-224)，预训练参数来自TTAB[42]，本版没有完整重新给出source训练划分。 | PDF p6 §4.2.2/Table2/§4.2.3 |
| S6 | 论文明确说明 | periodic adaptation：设备缓冲目标样本，按资源可用性与buffer大小决定下一次适配；适配后模型冻结供forthcoming samples预测；本研究将适配与冻结评估分离，不是逐个batch适应同时评价。 | PDF p2 Fig1；p6 §4.2.4 |
| S7 | 论文明确说明 | 冻结评估时不依据当前batch更新BN；模型保存到storage再load入memory；因此结果低于通常持续做test-time BN的文献，不可直接合并排名。 | PDF p6–7 §4.2.4 |
| S8 | 论文明确说明 | 评价三个集合：ΔT（与适配同样本）、Dt（包含ΔT的大目标集合）、ΔOOD（类别或域与适配子集不重合）；它们不是默认全部相互独立的held-out sets。 | PDF p5 §4.1.1–4.1.3；p7 §4.2.4 |
| S9 | 论文明确说明 | 全实验batch64；适配结束后存最终模型，不用目标label挑best checkpoint；尽量让ΔT大小使最后batch满。5次独立seed结果中位数，§9资源实验不遵循此5次规则。 | PDF p7 §4.2.4/Selecting the model |
| S10 | 论文明确说明 | 有限样本从同目标域随机取ΔT，Gaussian noise/Fog severity5；CIFAR模型源clean CIFAR10，PACS通常Photo预训练向Art/Cartoon/Sketch，方法比较随dataset/model不同。 | PDF p7 §5；p8 Fig3–5；p9 Fig6 |
| S11 | 论文明确说明 | 有限类别从k类每类取固定数：CIFAR960/PACS124，所以类别覆盖增加也增加适配样本量；作者自己指出这个混杂。类别与样本预先选择，batch选择可随机；具体5次类别抽样描述也存在“固定/随机选择”需澄清。 | PDF p9 §6；p10 Fig7–8及frog说明 |
| S12 | 论文明确说明 | 混合域uniform随机选k域，每域CIFAR960/PACS124；评价Dt/ΔT/未覆盖域ΔOOD，结果随具体随机domain组合变化，不是有时间戳的真实域切换流。 | PDF p10–11 §7/Fig9 |
| S13 | 论文明确说明 | 单图复合腐蚀只在CIFAR进行，五对与五组三重腐蚀手选，severity5；PACS无可控自然腐蚀生成函数故未测该场景。 | PDF p11 §8/Fig10 |
| S14 | 论文明确说明 | 端设备RaspberryPi4B8GB与NVIDIAJetsonOrin；§9/Fig11报峰值memory及CPU/GPU utilization。v2没有完整energy/latency测量定义、计时边界或重复统计协议。 | PDF p6 §4.1.5；p12 §9/Fig11 |
| S15 | 论文明确说明 | 纸面方法机制分类：TENT熵、SAR sharpness-aware熵、SHOT伪标签、NOTE instance-aware BN、T3A优化free分类器原型；本版未逐一给精确loss系数/参数集合/step数/EMA或buffer规则。 | PDF p3 §2.2；p6 Table2；p12 §9 |
| S16 | 未核实 | 官方发表页声明代码https://github.com/m-danilow/BoTTA，2026-10-29公开GitHub API commits/HEAD请求404；未读源码，未取到SHA，没有dataset/dataloader/adapt/reset/eval代码核验。 | code/BoTTA/fetch_error.txt；https://doi.org/10.1145/3774906.3800498 的代码声明（仅来源/可用性，非方法证据） |
| S17 | 未核实 | 正文未说明全部输入tensor layout/dtype/resize/normalization、每样本epoch数、buffer容量/淘汰/历史重放、跨periodic轮reset、源checkpoint hash、所有基线超参和资源测量进程边界。 | PDF p6–7 §4.2（已读范围）；官方源码不可用 |
| S18 | 推断 | 由分类任务及类数可抽象logits[B,K]、预测[B]，CIFAR K10/PACS K7；是任务接口推断，本文没有显式写tensor输出shape。ViT型号含224不足以证明所有实际输入都是224×224。 | PDF p3–4 §2.3；p6 §4.2.1/§4.2.3 |
| S19 | 论文明确说明 | 作者在同适配数据上的accuracy高于更大Dt的例子，用以说明小ΔT同集评价可乐观；该结论是本benchmark观察，不等于所有TTA同batch评价无效。 | PDF p7 §5 Evaluating on ΔT；p8 Fig3 |
| S20 | 论文明确说明 | 有限类别仍来自既有固定source类别全集；ΔOOD在此指未用于适配的旧类，不能解释为unknown新故障类/open-set识别。混合域ΔOOD则指未见域，两种OOD定义不同。 | PDF p4 §2.3；p5 §4.1.2/§4.1.3 |
| S21 | 论文明确说明 | 本版结论限定测试配置：SHOT单域/有限类常较好，但混合域可低于源模型；全部方法面对多重腐蚀退化。没有多模态故障诊断验证。 | PDF p9–12 §6–§10/Fig7–10 |
| S22 | 未核实 | 正式SenSys2026版本13页，当前原库仅此v2预印本，正式PDF未获取/未逐页读；版本扩充细节和真实源码不计已核验。 | 既有selection_registry.json version/citation_note，formal DOI10.1145/3774906.3800498 |

## 待核问题

- 需要正式SenSys2026 PDF，逐节对照预印本变化（UCI-HAR/计时能耗与结论范围），不替换旧PDF或静默合并证据。
- 官方仓库当前404，需要可合法访问的公开版本或作者归档；获得后核SHA再静态读dataset/forward/adapt/reset/evaluate。
- 适配ΔT实际epoch/每batchsteps/顺序、跨周期复用缓存与reset状态未说明。
- 冻结evaluation的BN buffers与method-specificmemory如何save/load未说明。
- 需要类覆盖固定样本总数的证据以拆开类数和样本量；本文现设计同时变化，不能宣布独立效应。
- Dt与ΔT重叠，需要独立未来held-out样本/带时钟流才能讨论真实在线部署的目标泛化；本文不直接提供这种协议。

本轮未执行下载仓库的代码、训练、模型前向或统计实验；未修改正式库、旧笔记或阅读状态。
