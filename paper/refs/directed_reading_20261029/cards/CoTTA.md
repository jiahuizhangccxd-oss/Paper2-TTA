# CoTTA — Continual Test-Time Domain Adaptation

分类：经典TTA/连续流基线（不属于近两年新增）

本地PDF：[实际文件](D:/Research/zjh-TTA-Learning/papers/P0_must_read/P02_2022_CVPR_CoTTA_Wang_et_al.pdf)

SHA256：`051e84bee98af97136dca92095a9894d639f82d5b29d92758f318412de928d9a`

## 入选和实际阅读范围

直接还原EMA教师、源模型锚点、增强平均与随机恢复的先后关系，并核算额外前向。

既有范围：已有guide记录§3/§4.1–4.4局部核查，旧docs03队列标待精读；本轮扩为协议定向阅读，不冒充11页连同补充材料全读。

本轮范围：本轮为协议定向阅读，未据生成证据卡升级为全文精读。

实际阅读PDF页：PDF pp.1,3–8：§3.1–3.2、Algorithm1、§4.1–4.5、Tables2–6。。本地11页为正式主文+参考文献；论文提及supplement未在该文件中，本轮未取得/核查额外supplement和分割实现。

本轮状态：`partial`。本卡保留历史阅读口径，不因本轮生成笔记认证全文精读。

关联问题：

- Q001：测试数据权限、预测/更新时序、状态与预算

## A. 任务定义与输入输出

### 研究任务

图像分类；另有Cityscapes→ACDC语义分割。

### 原始数据

clean RGB训练图像；目标污染图像，或恶劣天气道路RGB图像。

### 模态

单视觉模态，增强视图不是额外传感器模态。

### 样本单位

分类一张图像；分割一帧道路场景像素图。

### 模型输入含义

CIFAR .npy uint8图像 → float32/255 → NCHW；分割原1920×1080缩到960×540输入。

### 模型输入shape

CIFAR B×3×32×32（代码load_corruptions_cifar布局+数据集尺寸，推断并非实测）；cifar10 YAML B=200。分割输入B=1、RGB 540×960，B×3×540×960为论文尺寸与常规NCHW推断；未核分割代码。

### 模型输出含义

分类代码返回教师logits，损失内softmax；预测argmax。分割最终像素标签图，放大原分辨率评价。

### 模型输出shape

分类B×10/100/1000为论文类数与分类接口推断；只核CIFAR分类评分代码，ImageNet的模型forward本轮未核。分割类别通道数和内部logit分辨率本轮未说明，评价标签图1080×1920（推断）。

### 源/目标/域/类别

源clean训练分布；目标15污染type/severity，或ACDC Fog/Night/Rain/Snow；类别保持同任务，不是类增量。

### 数据权限

部署无源样本或目标标签；持有源权重anchor和恢复快照、student、teacher、optimizer。标签仅评分。当前batch可多次增强访问，无历史目标数据buffer。[C1,C2,C4]


## B. 数据流

### 真实数据链

CIFAR污染.npy/labels.npy → severity切片 → transpose NCHW/float32归一化 → 按200切片 → student/anchor/teacher前向与32增强teacher前向 → 用教师反馈更新student → EMA teacher → 随机恢复student → 返回更新前teacher输出评分。[C3,C4]

### batch构成

官方cifar10 YAML B=200，一批图像同污染条件；并非实际连续物理采集。

### 到达与排序

代码load_cifar10c显式shuffle=False，保持数组顺序；域顺序由config。论文渐进与ImageNet另取10种域序列，不应混为10 random seeds。

### 域切换

CIFAR依次15污染severity5；渐进severity1→5→1。ACDC每域400帧、四天气序列重复10次。标准CIFAR实现每severity的首域reset，后续域保留。[C2,C4]

### 重复访问

同一到达batch被32增强多次前向；分类每severity每type一轮；ACDC明确回访相同天气组10轮，不等价真实无限新流。

### 缓存与访问权限

算法不需要域标签；runner知道枚举条件。无显式样本回放，源权重保留不等于源数据回放。

### 预测—更新—评价

teacher反馈在当前step更新前生成并作为本batch评价；student更新→EMA→restore后仅影响未来调用。steps=1为主要配置。[C1,C3]

### 未来数据/完整目标集访问

适应函数不取未来batch；runner把整域张量预载到GPU，本身不证明用未来统计/标签优化；同时其物理内存不能仅按当前batch估计。

### 具体流转例子

示意：gaussian批A到达，源anchor低置信，取教师32增强平均反馈q_A；student向q_A更新，teacher EMA、student随机恢复后，A仍以预先得到的q_A评分；后续shot批B继承这组状态。A/B为示意。


## C. 模型更新机制

### 源模型训练

可复用既有source模型；CIFAR10 WRN28、CIFAR100 ResNeXt29、ImageNet ResNet50、分割SegFormerB5（论文§4.1）。

### 测试初始化

student/EMA teacher/source anchor均由源模型拷贝；optimizer snapshot保存。

### 可训练参数

分类实现开启所有模型参数，collect_params收集requires_grad的weight/bias。

### 冻结部分

anchor无optimizer更新；EMA teacher不走梯度更新。并非源数据可用。

### 归一化状态

CIFAR BN running统计置空、强制当前batch统计；其他层参数可梯度更新。[C3]

### 损失和反馈

student相对teacher软目标的交叉熵；teacher来自原始/增强输出；anchor平均置信阈值；随机恢复概率0.01，EMA 0.999、AP0.92为cifar YAML。

### 前反向与更新次数

实际固定CIFAR代码每step=student1+anchor1+teacher原始1+teacher增强32=35前向、1反向、1opt；32增强在阈值判断前无条件计算！论文描述低置信才需增强（理论3或35前向）；不将理论条件节省当实测代码节省。[C3]

### 跨batch状态

student、teacher EMA、optimizer跨batch/域；源anchor与快照保留；每step恢复student参数元素但不回滚optimizer矩。teacher EMA在restore之前更新。

### 重置规则

CoTTA.reset重载student/optimizer并重建teacher/anchor；episodic可每batch重置但默认False。runner只在每severity第一corruption reset，其余不reset。

### 跳过/触发

阈值选择教师输出，不跳过student更新；随机元素恢复每step发生，无额外塌缩检测。

### 原协议伪代码

```text
initialize student, teacher, anchor, source_snapshot, optimizer
for x in stream:  # actual static CIFAR implementation; steps=1
  z_s = student(x); conf = mean(max_softmax(anchor(x)))
  z_t = teacher(x)
  aug_logits = [teacher(augment(x)).detach() for k in range(32)]  # always computed
  z_feedback = mean(aug_logits) if conf < AP else z_t
  backward(CE(softmax(z_feedback), softmax(z_s))); optimizer.step(); zero_grad()
  teacher = EMA(teacher, student)
  randomly_restore_student_elements(source_snapshot, probability=RST)
  evaluate(argmax(z_feedback), evaluation_labels)  # cached before update
```


## D. 评价与边界

### 划分与潜在泄漏

CIFAR clean训练集对corrupted test，污染复用底图；ACDC真实帧但四域400帧被重复10轮。没有读分割loader，连续帧取样/视频隔离细节未核实。

### 超参数/选模

论文把pth选择移至supplement，当前本地无supplement；不能声称完全无目标标签调参。正文给优化器/恢复默认，code给AP但不证明选择来源。

### 指标/种子/重复统计

classification error%；CIFAR10 Table2括号SD over5 seeds；gradual Table3/Imagenet Table6为10种域顺序，后者另括号0.1含义需supplement；segmentation mIoU over40 domains。

### 计算与访问预算

三个模型实例、源状态快照、Adam状态、35F/1B当前实现、32增强缓存；分割7scale×flip另算，不拿CIFAR35F覆盖它。未测延迟/能耗。

### 可支持结论与外推边界

证明特定合成污染/天气任务持续适配；不覆盖真实工业多传感器、类别扩张、极低延迟或任意concept drift。

## 论文—代码核查与差异

官方CIFAR核心、loader、evaluation和config已静态核查；ImageNet/segmentation未核。

冻结commit：`c212a204b32be4005092e4323105a24a29ad2952`。

- https://github.com/qinenergy/cotta

实际检查范围（个别文件仅下载未读处明确标记）：

- [cifar/cotta.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/CoTTA/cifar/cotta.py)
- [cifar/cifar10c.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/CoTTA/cifar/cifar10c.py)
- [cifar/cifar10c_gradual.py（仅取回未逐函数分析）](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/CoTTA/cifar/cifar10c_gradual.py)
- [cifar/conf.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/CoTTA/cifar/conf.py)
- [cifar/cfgs/cifar10/cotta.yaml](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/CoTTA/cifar/cfgs/cifar10/cotta.yaml)
- [cifar/robustbench/data.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/CoTTA/cifar/robustbench/data.py)
- [cifar/robustbench/utils.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/CoTTA/cifar/robustbench/utils.py)
- [README.md](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/CoTTA/README.md)
- [LICENSE](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/CoTTA/LICENSE)

差异/边界：

- 论文Eq3在概率预测上平均；静态CIFAR代码先平均logits再softmax，非一般等价。
- 论文按输入置信叙述选择增强，代码以batch平均confidence比较阈值。
- 代码无条件先算32增强，故即使返回standard_ema仍支付35次前向；论文条件增强节省不可直接用于该快照预算。

## 证据登记

标记分别为“论文明确说明”“代码已证实”“推断”“未核实”；以下PDF页码和印刷页码按原卡保留。代码相对本轮目录。

| ID | 证据等级 | 判断 | 证据位置 |
|---|---|---|---|
| C1 | 论文明确说明 | 当前步在线预测和EMA/增强/恢复顺序 | PDF pp.3–6（印刷7203–7206），§3.1/§3.2，Eq1–8，Algorithm1 |
| C2 | 论文明确说明 | 污染序列、40天气域回访和统计口径 | PDF pp.6–8（7206–7208），§4.1–4.5，Tables2–6 |
| C3 | 代码已证实 | 35次前向、批平均anchor置信、logits平均、EMA后恢复、返回旧teacher输出 | code/CoTTA/cifar/cotta.py:forward_and_adapt L95–126, softmax_entropy L129–132, configure_model L171–187, reset L84–91 |
| C4 | 代码已证实 | 域reset/数组转换/评分及配置 | code/CoTTA/cifar/cifar10c.py:evaluate L38–57；cifar/robustbench/data.py:load_corruptions_cifar L181–236；robustbench/utils.py:clean_accuracy L210–229；code/CoTTA/cifar/cfgs/cifar10/cotta.yaml L1–34 |

## 待核问题

- 补充材料的AP选择/超参数监督来源未核；不能自动称无标签选模。
- 分割前处理、内部logit shape及多尺度flip次数需实际代码；本轮未核。
- 源权重anchor与snapshot占用要计入资源，即使没有source samples。

独立静态核查：[审阅记录](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/qa/classics_independent_review.json)。本轮不执行论文代码，不改变原库。
