# Compute_eval — Evaluation of Test-Time Adaptation Under Computational Time Constraints

作者：Motasem Alfarra; Hani Itani; Alejandro Pardo; Shyma Yaser Alhuwaider; Merey Ramazanova; Juan Camilo Perez; Zhipeng Cai; Matthias Müller; Bernard Ghanem

正式题录：ICML 2024；2024；DOI：未登记；arXiv：2304.04795v2。

[正式/可靠入口](https://proceedings.mlr.press/v235/alfarra24a.html)

本地PDF：[实际文件](D:/Research/zjh-TTA-Learning/papers/topic_survey_batch01_20261019/library/P01_dynamic_multimodal_balance/R24_2024_Evaluation_of_Test_Time_Adaptation_Under_Computational_Time_Constraints.pdf)

SHA256：`09e49db43961d95e57ba9cbd58d9592241496b6936ad07a166e962d60c32e806`

版本界限：ICML2024/PMLR235正式16页；arxiv2304.04795旧标题Revisiting…与此为同作品，不重复计选样。早于本轮近24月窗口，作为经典评价参照。

## 入选和实际阅读范围

给出耗时如何改变可用适配样本数的明确协议；同时暴露基础推理并发假设、调度/预测时刻的重要边界，是后续预算公平性的必要参照。[S1–S8]

既有范围：本轮阅读摘要、引言、正文§3（PDF p3-4）和实验设置（p5），检索§4.1-4.6范围；附录未精读。

本轮范围：已定向读正式版任务、协议、全部主要实验讨论及关键附录；静态检查官方当前commit的evaluation/dataloader/config/Tent/CoTTA/Basic。未读完15适配器或发布配置，未复现实验，保持partial。

实际阅读PDF页：[1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16]。读PDF p12 A.1在线计时及B.1；p13–14 batch/3seed/11orders；p15 C单模型、D架构与p16表图；p10–11参考文献非逐项核查。

状态：`partial`。笔记生成不构成全文精读认证。

关联问题：

- Q001：流是否等待适配，忙碌样本如何预测？
- Q001：等样本/等更新与等耗时是否是不同比较？
- Q001：源信息、并发模型和调度重置是否属于公平性条件？

## A. 任务定义与输入输出

### 研究任务

闭集图像分类TTA/CTTA的计算受限评价框架；引入流速调度而非提出新adaptation loss。[S1,S8]

### 原始数据

ImageNet对象照片的C/3DCC合成腐蚀图，R为200类rendition图；RoTTA附加CIFAR10-C实验。原文件ImageFolder类别目录，不是原始振动/声音/视频流。[S4,S10]

### 模态

单视觉图像；3DCC用深度估计生成腐蚀但并非把深度作为第二模态输入；多增强不等于多模态。[S4；PDF p5/p8 §4.4]

### 样本单位

一张对象图像；实际调度单位为batch，普通B64，MEMO一图；论文用sample x_t符号承载此批次设置。[S1,S4,S10]

### 模型输入含义

ImageFolder图像裁剪转RGB浮点tensor并ImageNet normalize；MEMO专用流程接受图像再增强，未读其完整transform。[S10,S19,S21]

### 模型输入shape

普通ImageNet路径[B,3,224,224]为静态预处理接口推断，默认[64,3,224,224]，最后batch可能更小；非运行观察。MEMO内部多视图shape未核实。[S11,S21]

### 模型输出含义

分类logits/score，ImageNet-R取mask列，argmax类别，再与仅评估可用label计top1。[S11,S12]

### 模型输出shape

普通ImageNet模型[B,1000]、R mask后[B,200]及预测[B]为接口/类数推断；CIFAR10-C/ViT附加实验未由当前官方代码路径核实。[S4,S11,S21]

### 源/目标/域/类别

源ImageNet监督预训练；目标corruption severity5、R、3DCC；episodic每域独立，continual串联15域再clean，类别固定，不是类别增量。[S4,S5]

### 数据权限

适配无目标标签；训练源模型需要源监督；EATA/TTAC有源数据权限，不能视为统一source-free；历史target状态依method。评价器持label但不传进适配器forward。[S1,S6,S12]


## B. 数据流

### 真实数据链

corruption/severity图像目录 → crop/ToTensor/normalize → 默认shuffle batch64 → availability/delay调度 → 若空闲调用适配器g并测耗时+base timing → 若忙调用当前基础predictor → 每batchargmax与label计准确率 → 跨域汇总；MEMO另有逐图分支。[S10–S19]

### batch构成

普通批64张，同域数据默认shuffle，不配对多模态；MEMO按图增强；PTTA附加RoTTA另有类别不均衡与memory而非默认IID路径。[S4,S10；PDF p8–9 §4.5]

### 到达与排序

人为corruption段，域内随机打乱。主Fig3指定brightness起；当前all_ordered代码实际gaussian起，all随机顺序且Python随机未在main seed。需重现原序列才可比。[S5,S10,S14]

### 域切换

论文episodic域后reset；continual不reset。代码main跨域保留method但delay每次evaluation重置为0，因此适配调度获得域开始机会；exp_type并未实现统一reset。[S5,S13]

### 重复访问

单个流遍历各batch一次作为调度/评价输入；适配只用其中一部分，未适配batch无自动缓存等以后回放。适配器如MEMO/CoTTA内部多视图/重复forward；11order×3seed属于重复实验，非同一次流只访问一次的证明。[S5,S8,S12,S17,S19]

### 缓存与访问权限

默认主协议需要适配与最近模型并发能力；慢g忙时仍推理其他batch。纸面称最近adapted模型，代码用wrapper.model（CoTTA为student）。没有统一协议级目标memory，memory为具体基线。[S2,S3,S12,S17]

### 预测—更新—评价

论文抽象g把adapt/predict合并；实际Tent先forward得z，再backward/step，再返回缓存z评价，所以评价不来自更新后重前向；skip batch只当前模型forward。CoTTA适配/skip使用teacher/student不同predictor。[S15–S17]

### 未来数据/完整目标集访问

主调度只用当前batch测耗时与已有模型，未见全目标集统计用于调度；官方推荐超参来源和§4.6学习率搜索没有无标签选模保证，不能宣称完全杜绝测试信息影响。主协议本身非物理线程并发实测，是按耗时模拟skip。[S1,S2,S6,S12,S19]

### 具体流转例子

示意，固定C=3：t0的64张由g适配并返回预测，随后t1/t2各64张由当前model.model只预测，t3再适配；每张都计入error，只约1/3 batch贡献梯度。真实代码C逐次计时变化；不得把示意C当该方法恒定实测。[S2,S12,S20]


## C. 模型更新机制

### 源模型训练

主实验torchvision ImageNet预训练ResNet50-BN，不重训；本轮未下载权重或检查源训练完整划分。[S4,S11]

### 测试初始化

main创建pretrained模型并包进method，普通evaluation start delay0；模型/优化器仅创建一次。episodic需每次启动单域或明确外部重置，当前exp_type开关不能承担此保证。[S13,S14]

### 可训练参数

本协议自身不指定；已读Tent只有BN2d affine，CoTTA当前实现各层启用梯度；其他15基线须逐项核查不可统一。[S8,S16,S18,S21]

### 冻结部分

Tent卷积/fc参数冻结，源统计并非永久保留；CoTTA有anchor、EMA、source snapshot。不是所有方法仅更新BN。[S16,S18]

### 归一化状态

Tent关闭BN running_mean/var，skip forward仍当前batch归一化；CoTTA BN同样关闭running；不能把skip定义为所有网络状态/统计都绝对不变。[S16,S18]

### 损失和反馈

无协议新增loss；具体g原法反馈。Tent是softmax entropy；CoTTA读到对称teacher/student CE，anchor confidence触发增强teacher、EMA及随机恢复；其他entropy/PL/diffusion仅纸面分类。[S8,S15–S18]

### 前反向与更新次数

g可适配batch：Tent默认1 forward+1 backward+1step，外加1 base timing forward。skip batch1 base forward、无gradient step。CoTTA常规student+anchor+teacher共3 forward，触发再32 teacher forward，1backward/step，另1base timing forward；未统一核查其他方法。计时g包括其内部操作，附加base计时不在g耗时中。[S12,S15,S17,S19]

### 跨batch状态

模型/optimizer momentum跨batch；CoTTA教师EMA、anchor、source state、restore mask，delay作为evaluation调度器状态跨batch但每域重置。具体memory仅method相关，本卡不假定都无回放。[S12,S13,S17,S18]

### 重置规则

论文episodic每域reset、continual不reset；代码Tent episodic硬设False，CoTTA episodicFalse但定义reset，main不调用；跨域delay始终reset0。此实现与声称的各模式需配置/外部脚本核实。[S5,S13；tta_methods/tent.py L19–25；cotta.py L24–25]

### 跳过/触发

protocol delay>0跳过适配、仍预测；delay0调g后按ceil eta×time_ratio计未来skip。过滤触发属于基线内部，CoTTA均值anchor confidence<0.1触发32增强。[S12,S17]

### 原协议伪代码

```text
协议还原，以已检查普通evaluation代码为准（非新算法）
M = wrap(pretrained_source_model); delay = 0
for B_t, y_t in loader:  # y_t only evaluator reads
  if delay == 0:
    z_t, tau_g = timed_call(M,B_t) # includes original method update; Tent returns pre-step cached logits
    _, tau_f = timed_call(M.model,B_t) # extra timing forward
    delay = max(0, ceil(eta*tau_g/tau_f)-1)
  else:
    z_t = M.model(B_t) # single-model special case uses random labels instead
    delay -= 1
  yhat_t = argmax(mask_if_ImageNet_R(z_t))
  evaluate(yhat_t,y_t)
# each new delayed_eval_online call resets delay, not M; paper episodic requires source reset separately.[S12–S19]
```


## D. 评价与边界

### 划分与潜在泄漏

源训练ImageNet对比目标clean-val腐蚀/R/3DCC；固定图像的合成腐蚀不是独立自然时间流。11种domain order是人工协议。目标label只计metric，source权限因baseline不一致，发布时数据/调参历史未完整核实。[S4–S6,S10,S12,S21]

### 超参数/选模

官方推荐超参，Tent §4.6对4学习率展示结果；没有给出部署无标签early stop/选h机制，不能与EP68选模规则等同。主base实时可用/并发假设也要列为资源权限。[S3,S6]

### 指标/种子/重复统计

top1 error(%)按样本计，再报告corruption均值；3seeds，continual附录11orders×3seeds报告标准差；固定主B64、附录1/16/32/128，eta5档。[S5,S7,S12]

### 计算与访问预算

通过相对耗时向上取整减少适配机会，计g内部教师/augmentation/backward；主实现另做base timing forward，加载/传输不在计时段。需同时报告模型副本与并发推理开销、源训练/预计算、内存，论文主协议不提供全面端侧能耗测量；MEMO计时同步与single_model实现另有差异。[S2,S3,S6,S7,S12,S19]

### 可支持结论与外推边界

结论可用于人工图像腐蚀流中效率排名与过适应关系；不能推出所有工业连续流或多模态最佳方法。实时基础推理假设/两模型并发可行性、设备计时、label相关/缓存策略改变都可能改结论。single-model随机预测是严格特例，不是现实系统唯一策略。[S1–S8,S19]

## 论文—代码检查与差异

已静态检查官方作者repo当前commit部分文件；未执行/安装/前向。

冻结commit：`8e21fad470f6bc4cd9a55cf52e3e0adb6f78bc65`。

- https://github.com/MotasemAlfarra/Online_Test_Time_Adaptation

实际检查的文件（不表示整仓库核验）：

- [README.md](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/Compute_eval/README.md)
- [LICENSE](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/Compute_eval/LICENSE)
- [main.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/Compute_eval/main.py)
- [utils/dataloader.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/Compute_eval/utils/dataloader.py)
- [utils/online_eval.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/Compute_eval/utils/online_eval.py)
- [utils/argparse.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/Compute_eval/utils/argparse.py)
- [tta_methods/tent.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/Compute_eval/tta_methods/tent.py)
- [tta_methods/cotta.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/Compute_eval/tta_methods/cotta.py)
- [tta_methods/basic.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/Compute_eval/tta_methods/basic.py)
- [utils/average_complexity_utils.py（附属旧fixed-delay路径）](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/Compute_eval/utils/average_complexity_utils.py)

差异/边界：

- 论文脚注仓库连字符链接404；真实作者仓库下划线可用，README仍旧标题及2023 citation，明确ICML2024并匹配arxiv/结果，记录而不改正式题录。[S9]
- 论文p5列C=k时跳i+1..i+k，与代码C−1和p4每k次一次不一致。[S20]
- README all_ordered称Fig3顺序，但代码从gaussian起而Fig3从brightness起；需实际配置定位。[S14]
- exp_type参数未用于main reset，跨域delay重置但method不重置；不能当所有episodic配置已复现。[S13]
- Tent适配branch返回pre-update缓存输出，CoTTA adapt/skip用teacher/student，论文抽象没有明确这些输出时刻。[S15,S17]
- MEMO专用计时无cuda同步、single_model参数被kwargs忽略，和普通分支不同。[S19]
- main只torch.seed，Python random corruption-order不由该seed确保；论文3seed结果无法只由默认main验证。[S14]

## 证据登记

标记分别为“论文明确说明”“代码已证实”“推断”“未核实”；页码均为PDF页，不与印刷页混用。代码路径相对本轮目录，具体冻结版本见上。

| ID | 证据等级 | 判断 | 证据位置 |
|---|---|---|---|
| S1 | 论文明确说明 | 评估图像分类TTA在固定速率目标数据流下的有效性；提出评价协议而非新模型。假设基础模型实时推理速度与流一致，慢适应只能适应部分batch。 | PDF p3–4 §3.1/§3.2，RTTA1–2；p4–5 §4 |
| S2 | 论文明确说明 | C(g)是流速与适配速度的向上取整比值，每个可适应batch根据实际耗时在线计算；eta缩放流速。忙于适配时仍由最近适应模型预测其他batch。 | PDF p4 §3.2/Online computation；p5 §4；p7 §4.3；Fig2 |
| S3 | 论文明确说明 | 主设置实质允许并行部署适配器和当前模型。附录C专门研究单模型情形，忙时随机分类只是其严格特例，不是主协议。 | PDF p3 Fig2；p15 Appendix C；p16 Table10 |
| S4 | 论文明确说明 | 主模型torchvision ImageNet pretrained ResNet50-BN；batch64，MEMO逐图；ImageNet-C15种corruption severity5，也用ImageNet-R/3DCC，CIFAR10-C用于RoTTA PTTA；拓展ViT/GN/ResNet18。 | PDF p4–5 §4；p8–9 §4.4/§4.5；p12 B.1；p15–16 D |
| S5 | 论文明确说明 | episodic每腐蚀恢复源模型；continual顺序串联corruption再clean，无域间reset。附录11种domain order×3种seed。主图Fig3从brightness到clean，非真实连续采集。 | PDF p5 Table2；p6 Fig3；p7 §4.2；p13–14 Appendix B.2/Table8 |
| S6 | 论文明确说明 | 15基线推荐超参来自其official implementations；EATA与TTAC允许源训练数据，其他方法权限各异；§4.6只展示Tent学习率对结果的影响，没有给出无标签选模方案。 | PDF p5 §4；p9 §4.6/Table6 |
| S7 | 论文明确说明 | 结果以top1分类error，跨corruption平均，3seed；batch ablation1/16/32/128；eta1/16到1。GPU计时前后cuda.synchronize，计算相对speed。 | PDF p5–9 §4；p12 A.1/B.1；p13–14 Fig6–7/Table8 |
| S8 | 论文明确说明 | 协议包装任意g，可改输入/参数/输出；例如Tent BN熵，CoTTA teacher EMA/distill，MEMO多增强，DDA diffusion输入；因此协议没有单一共同loss和可训练集合。 | PDF p2–4 §2/§3.1 |
| S9 | 代码已证实 | 论文脚注连字符repo404，作者下划线repo README匹配arxiv2304.04795、ICML2024及论文结果。静态冻结SHA8e21fad470f6bc4cd9a55cf52e3e0adb6f78bc65；MIT许可证已保存。 | code/Compute_eval/README.md L2–28/103–114；LICENSE；commit.json |
| S10 | 代码已证实 | ImageFolder读corruption/severity目录；ImageNet-C/3DCC CenterCrop224/ToTensor/ImageNetNormalize；ImageNet-R另Resize256；DataLoader默认shuffle=True、batch64，非自然时间序。 | code/Compute_eval/utils/dataloader.py:ImageNet_C_data L17–29/ImageNet_R_data L78–91/get_dataloader L93–112；utils/argparse.py L44–48 |
| S11 | 推断 | 依据RGB ImageFolder→ToTensor及224裁剪，普通batch模型输入[B,3,224,224]，默认B64；模型ImageNet1000类输出[B,1000]，R按200-class mask选列，最终argmax[B]。没有运行forward，本轮未读torchvision/resnets全部定义。 | code/Compute_eval/utils/dataloader.py L20–28/81–90；main.py L17；utils/online_eval.py L17–19；PDF p8 §4.4 |
| S12 | 代码已证实 | delayed_eval_online以delay计数，delay0调用适配器并额外调用model.model计base time，delay设max(0,ceil(time_tta/time_base*eta)-1)。忙时不适配、只当前model.model前向，delay减一；每个batch标签仅在num_correct比较。 | code/Compute_eval/utils/online_eval.py:delayed_eval_online L8–41 |
| S13 | 代码已证实 | 每域调用delayed_eval_online会把delay重新置0，即域开始时调度重新可适配；main仅在循环前初始化method，无域间reset调用。--exp_type参数注释not used，不能靠该开关自动保证episodic reset。 | code/Compute_eval/main.py:main L16–39；utils/online_eval.py L21–25；utils/argparse.py L75–80 |
| S14 | 代码已证实 | get_cp的all随机shuffle腐蚀列表，all_ordered实际保留gaussian_noise开头的标准列表，没有实现README所称Fig3 brightness开头；添加clean取test_val。main仅torch.manual_seed，不保证Python random.shuffle受--seed控制。 | code/Compute_eval/utils/dataloader.py:get_cp L114–138；README.md L76–83；main.py L55–58 |
| S15 | 代码已证实 | Tent.forward内部steps默认1；forward_and_adapt先model(x)得outputs，再entropy backward/optimizer.step，返回缓存outputs；一次更新的评价为更新前输出，无update后重新前向。额外base计时前向结果丢弃。 | code/Compute_eval/tta_methods/tent.py L27–34/45–65；utils/argparse.py L21–22；utils/online_eval.py L27–31 |
| S16 | 代码已证实 | Tent只训练BN2d affine weight/bias，其他冻结；BN running stats关闭并置None，跳过适配的base前向仍使用当前batch统计。SGD固定lr0.00025/momentum0.9，模型/优化器跨batch持久。 | code/Compute_eval/tta_methods/tent.py:collect_params L73–87/configure_model L103–117/prepare_tent_model_and_optimizer L59–65 |
| S17 | 代码已证实 | CoTTA适配分支返回更新前教师预测；含student/anchor/EMA各1前向，anchor概率均值<0.1再32增强teacher前向，一次对称CE反向/SGD、EMA0.999、随机恢复0.001。skip分支直接model.model学生输出，非同一个teacher predictor。 | code/Compute_eval/tta_methods/cotta.py:forward_and_adapt L58–97；softmax_entropy L154–157；utils/online_eval.py L35–36 |
| S18 | 代码已证实 | CoTTA configure_model先冻结后各层重新enable梯度，BN关闭running统计；保存source model、optimizer、teacher、anchor副本。其reset方法恢复并重建teacher但main没有域间调用。 | code/Compute_eval/tta_methods/cotta.py L20–28/reset L47–55/configure_model L196–212/copy_model_and_optimizer L179–187 |
| S19 | 代码已证实 | 普通分支计时cuda同步且图像已在device，计时不包括dataloader/传输；MEMO专用分支无cuda同步、接受单图dataset，single_model通过kwargs忽略，忙时仍base预测。不能声称两分支单模型/计时口径完全一致。 | code/Compute_eval/utils/online_eval.py L8–19/24–31；delayed_eval_online_memo L44–74 |
| S20 | 论文明确说明 | p5对C=k的文字列出i+1至i+k被跳过，与p4“每k样本适配一次”及代码skip k−1不完全一致；本卡分别记录，不擅自改原文。 | PDF p4 §3.2与p5 §4的online computation描述；code/Compute_eval/utils/online_eval.py L27–37 |
| S21 | 未核实 | 尚未检查除Tent/CoTTA/Basic外所有适配器与完整models/resnets、MEMO transforms及imagenet_r_mask定义，不能声称15基线源码全核；论文发布时commit/完整配置与当前冻结版本关系未确认。 | 本轮code_checks.files范围 |

## 待核问题

- 待复核论文发布提交/所有命令，尤其Fig3排序、episodic reset、跨域timer可用性是否与当前代码相同。
- 需要逐法核查EATA/TTAC源访问与memory、MEMO/DDA时间分支、RoTTA PTTA附加实验实现。
- 尚未读models/resnets及R mask具体值，输出维度为接口推断，不能称运行shape。
- 需要澄清并发两个模型是否共享硬件，g忙时模型版本的可见性与实际预测截止时间；当前代码是串行模拟。
- 等wall-clock仍不等能耗/内存；未来比较需说明计时包含初始化、源预计算及额外base forward何种成本，当前文献不完整覆盖。

本轮未执行下载仓库的代码、训练、模型前向或统计实验；未修改正式库、旧笔记或阅读状态。
