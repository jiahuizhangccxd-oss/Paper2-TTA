# NMM01 · Audio-Visual Continual Test-Time Adaptation without Forgetting

确认独立作品计数：计入。阅读状态：partial。

入选理由：补足直接音视频CTTA：unknown boundary、跨batch参数快照检索与source forgetting；与一般多模态TTA/类别增量严格区分。

原阅读范围：已核对本地PDF前两页身份，读取摘要、方法与关键评估段落；位置：§3/PDF5、§4.2–4.5/PDF7–11、§5/PDF11–14。未完成全文精读、附录系统核对或代码审查。

本轮PDF物理页：1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15。所获18页会议版PDF未见独立附录，PDF15–18为结论/参考文献；方法§3–4与实验§5重点定向细读，未逐项核所有引用。

已定向细读所列方法、协议及附录页，并静态检查所列代码；未逐页审查所有结果、证明与参考文献，不标记全文精读。

PDF：[R21_2026_Audio_Visual_Continual_Test_Time_Adaptation_without_Forgetting.pdf](<D:\Research\zjh-TTA-Learning\papers\topic_survey_batch01_20261019\library\P01_dynamic_multimodal_balance\R21_2026_Audio_Visual_Continual_Test_Time_Adaptation_without_Forgetting.pdf>)

SHA256：`70ed4189791890a9781fc5ede9dd199212e945a46e831b7498eb33809c9cecdd`；版本：publisher。

## A. 任务定义与输入输出

**task**：音视频单标签分类；相同概念/类别空间下持续腐蚀域变化，不是class-incremental learning。[S1]

**raw_data**：Kinetics50和VGGSound测试音视频clip；单模态15视觉/6音频污染，2C采用AVRobustBench 15双模态污染。VGGSound309类/14046样本每task；Kinetics50每task2466样本。[S4]

**modalities**：audio spectrogram+对应visual frames；单/双模态污染，正文未把永久缺失或异步模态作为主评测。[S1,S4]

**sample_unit**：同clip配对音视频；每域遍历全部基础testset的corrupted副本，非真实一次采集的无限新事件流。[S4]

**input_type**：输入统计直接按原始模型输入visual frames/spectrogram计算均值和对角方差；模型为CAV-MAE audio/video encoder→concatenate tokens→joint attention→classifier。[S1,S2]

**input_shape**：论文视觉x_v∈R^[B,H,W,C]、音频x_a∈R^[B,T,F]；统计µv/Σv∈R^C、µa/Σa∈R^F。encoder tokens[B,Ta,D]/[B,Tv,D]，D通常768；fusion Q/K/V[D,D]。数值H/W/T/F和实际NCHW转换未说明/代码未核。[S1,S2]

**output_type**：classifier logits、softmax confidence与类别预测。[S1,S3]

**output_shape**：[B,Cclasses]；Kinetics50 Cclasses=50、VGGSound=309（依据数据类别与classifier定义推断）；注意文中输入通道C和类别A不同符号。[S1,S4]

**domains**：U个不重复、彼此disjoint的target tasks；unknown boundary；source→target covariate变化，论文假定p(yS)=p(yt)、同标签空间。任务是污染类型，非故障类别增加。[S1]

**permissions**：适应无source数据/目标标签；持有源checkpoint；只当前batch一次forward；保留历史输入统计+fusion参数snapshot，不缓存原始目标样本；source testset仅用于末态遗忘评价，不能当适应数据。[S1–S4]


## B. 数据流

**chain**：污染测试clip→paired视觉/谱图batch→当前batch原输入统计→与buffer统计比较→检索/装载QKV或保留前态→一次模型forward和损失→一步QKV更新→EMA更新匹配snapshot或新增/合并→评分；最终评分到底用更新前/后logits论文未明确，代码无法获取。[S1–S3]

**batch**：B=32；统计跨batch、空间/时间轴计算，默认假设对角协方差；配对已有，但真实同步误差或对齐器未说明。batch小至8敏感性有报告。[S2,S4]

**ordering**：每corruption spans whole testset，按Table1/2、Fig5列序依次人工构造；batch内shuffle未说明，不能标记真实时间相关流。[S4]

**domain_switch**：参数从不reset，边界不给方法；任务不重复是显式假设。benchmark构造器当然知道域顺序，但方法只看输入统计。[S1,S4]

**repetition**：文中称每batch只访问一次且single forward；同基础testset在15/6污染task出现多个corrupted副本。没有raw-example replay，snapshot retrieval不等于样本回放。[S1,S4]

**access**：buffer存Gaussian统计和QKV；检索比较当前batch与历史统计，无未来batch描述；构建不同任务会复用同基础内容，不是相同张量再次访问。[S2,S4]

**predict_update_evaluate**：检索发生在forward前，可能改变当前batch预测模型；one forward产生confidence/negative entropy，更新一次；论文未明确报分为此forward logits还是update后再预测，不能自补第二forward。[S1,S2,S3]

**future_access**：算法仅当前+历史buffer；τ和η通过报告的实验/消融确定，选模验证数据权限未明确；没有未来整目标统计的明确算法步骤。[S2,S4]

**example**：示意：B32到达，当前谱图/图像统计最接近buffer第7项且距离<τ→装入第7项QKV→对当前batch一次forward并一步优化→第7项统计与QKV作EMA；无匹配则沿用上batch参数更新后添新项，满buffer合并最相似项。7/32为示意。


## C. 模型更新机制

**source_training**：CAV-MAE在clean Kinetics50/VGGSound源训练集训练；源数据部署期不可访问。[S4]

**initialization**：t=0源模型，buffer空；第1batch按READ loss适应QKV后创建首snapshot。论文PDF8初始化元组将audio统计上标写为2，与t=1叙述不一致，保留排印待核。[S2]

**trainable**：仅joint-encoder attention Q/K/V projection matrices（D×D）；不是全部LN、不训练encoder/分类头。[S1,S3]

**frozen**：audio/video encoder及非QKV参数冻结；source权重通过这些冻结参数保留，无独立EMA teacher。[S3]

**normalization**：没有明确BN统计更新要求；输入统计只供检索，不能当归一化层running统计。snapshot统计EMA有moment-preserving variance更新。[S2]

**loss_feedback**：READ Lconf=E[-pmax log pmax]（非整个C类熵）+Lne对batch class-sum logits/概率再softmax的负熵；source/target labels不参与损失。[S3]

**forward_backward_steps**：§3明说每batch一次forward、§4.2/4.3一次gradient step。检索/EMA/merge在此之外；无可用代码确认exact backward/optimizer-state替换。不得用PDF14样本数称updates的文字代替batch计数。[S1–S4]

**state**：当前QKV、Adam状态（论文未说明snapshot检索时是否reset optimizer moments）、buffer每项(d,QKV)、EMAβ通常.99。匹配后仅对应项更新，未匹配新增；η约束时最相近两项直接均值合并。[S2]

**reset**：跨batch/域无source reset；检索覆盖当前QKV是状态替换，不等于重置整个模型。有限buffer合并后η−1，后续插入顺序的边界以paper为准待代码核实。[S1,S2]

**skip_trigger**：未提出按confidence跳过gradient；τ控制检索/新增，不是跳过适应。所有到达batch按READ loss适应。[S2,S3]

原方法还原伪代码（不是新算法）：

```text
论文还原，评价输出时机留空：
θ <- source; K <- empty
for current_batch x (no domain-boundary input):
  d <- channel/frequency mean & diagonal variance(x)
  if K has argmin_n KL_audio(d,dn)+KL_video(d,dn)<τ:
    n <- closest; θ.QKV <- K[n].QKV
  else: n <- none  # keep previous θ.QKV
  logits <- forward(θ,x)  # paper states single forward
  L <- READ_confidence(logits)+negative_batch_entropy(logits)
  Adam_step(L, θ.QKV only)
  if n exists: moment_preserving_EMA(K[n],d,θ.QKV)
  else: merge_closest_if_budget_needed(K); add(d,θ.QKV)
  evaluate(which_logits_unspecified, held_out_labels)
[S1–S4]
```


## D. 评价条件与适用边界

**split_leakage**：源clean训练、test污染域；每task完整testset副本，同一视频内容跨域重复，disjoint任务不保证样本内容独立。source forgetting为最终参数回测clean source testset，未测所有旧target域回访矩阵。[S1,S4]

**model_selection**：τ=.005 uni/.01 bi，η多个预算消融；超参如何不用目标标签确定、随机种子与重复次数未明确。不能把消融准确率曲线称部署无标签选模。[S4]

**metrics_seeds_repeats**：逐task/mean accuracy、final source accuracy drop；未发现明确5-seed均值±std（与SuMi不可默认继承）。PDF14称15×2466/15×14046 updates，同时B32且每task约439batches，疑把样本数称更新次数，待作者/代码澄清。[S4]

**budget**：每snapshot 3D²参数+2(C+F)统计；若D768 fp32，不计bias约6.75MiB/项（本项目符号推算，非测量）；η400单参数快照约2.64GiB，不能只由“memory efficient”字样断定内存低。检索O(η)、满buffer成对比较合并、Adam/冻结encoder权重和激活均需计。论文未统一FLOPs/latency公平预算。[S1,S2,S4]

**boundary**：支持相同类别先验、非重复污染任务下buffer参数检索和source末态保持；不能直接外推重复工况、标签先验漂移、类增量、工业同步多传感器或无预算流。标题without forgetting不是零遗忘保证，Fig7仍报source drop。

## 证据定位

| ID | 级别 | 支持判断 | 位置 |
|---|---|---|---|
| S1 | 论文明确说明 | 任务/source-free/一次forward/unknown boundary/disjoint/相同类先验及模型tokens | PDF4–5 §3 |
| S2 | 论文明确说明 | 输入shape/统计/检索/EMA/新增merge与memory | PDF7–10 §4.2–4.3；Eq1–9；Fig4 |
| S3 | 论文明确说明 | READ loss与仅QKV更新/encoders冻结 | PDF10–11 §4.4–4.5；Eq10–11 |
| S4 | 论文明确说明 | 每task完整testset/B32/Adam/τ/结果顺序/source forgetting/buffer ablations | PDF11–15 §5.1–5.2；Tables1–3；Figs5–9 |
| I1 | 推断 | snapshot memory按3D² fp32算；不是实测，不含optimizer/activation/其他状态 | 依据PDF5 D通常768、PDF8–10 buffer定义；3*768²*4 bytes=7077888 bytes/项 |

## 论文—代码差异与实际检查范围

未取得代码；2026-10-29 GitHub REST repository/commits/tree返回404。未声称检查过代码。

仓库：https://github.com/sarthaxxxxx/AVReCAP；commit：`None`。


- 论文内部：PDF13称更大τ导致更大buffer，但§4.3规则是无距离<τ时才新增，按规则方向相反；未选一个当统一事实。
- 论文内部：PDF14将15×样本数称updates，与batch32/同页约439batches per task不一致。
- 论文PDF8初次buffer tuple的audio统计上标2与t=1叙述不一致，疑排印，待核。

补查官方项目页：https://sarthaxxxxx.github.io/AVReCAP/index.html，已保存HTML；第92–95行Code链接仍指向当前404的同一仓库。没有读取到实现代码。

## 待核问题

- 仓库404：官方code、config、commit和实现不可核；optimizer moments检索/重置、评分前后、shuffle与边界待核。
- 确认任务disjoint意指domain不重复而非基础视频互斥；benchmark每域复用完整testset必须明确。
- τ消融文字方向、更新计数/缺失随机种子/超参数选模权限待核。
- 有限snapshot真实总显存与延迟、反向预算、所有旧目标域遗忘尚缺充分证据。
