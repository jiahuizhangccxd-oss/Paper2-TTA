# NOTE — NOTE: Robust Continual Test-time Adaptation Against Temporal Correlation

分类：经典TTA/连续流基线（不属于近两年新增）

本地PDF：[实际文件](D:/Research/zjh-TTA-Learning/papers/P0_must_read/P03_2022_NeurIPS_NOTE_Gong_et_al.pdf)

SHA256：`23ef8caadfb60a802970a3077d83d4c51a457074a6928702d42f46ee7e1acedd`

## 入选和实际阅读范围

把真实/人工时间相关流、单样本预测、PBRS回放、IABN状态和跨域重启分开，连接传感时序与TTA。

既有范围：原guide仅pp.3–5方法/Algorithm1；实验/附录尚未系统审查。本轮读协议、真实传感数据说明及官方视觉实现。

本轮范围：本轮为协议定向阅读，未据生成证据卡升级为全文精读。

实际阅读PDF页：PDF pp.1,3–10；p14 checklist（种子0/1/2）；未逐读11–13参考文献。。本地14页没有正文引用的Appendix A；其数据窗口shape和完整硬件/超参数细节不能从该文件补造。

本轮状态：`partial`。本卡保留历史阅读口径，不因本轮生成笔记认证全文精读。

关联问题：

- Q001：测试数据权限、预测/更新时序、状态与预算

## A. 任务定义与输入输出

### 研究任务

分类为本卡主线：CIFAR/ImageNet图像类别、HARTH活动、ExtraSensory行为；KITTI原文称object detection，本轮未核检测头/评价实现，不把它当普通分类已证实。

### 原始数据

CIFAR/ImageNet污染图像；HARTH22人、两组三轴加速度计；ExtraSensory手机运动/音频等传感信息。

### 模态

视觉主实验；HARTH两个同型三轴加速度传感器，ExtraSensory多传感信息。未说明音频raw还是提取特征，不能据此称独立多模态分支融合。

### 样本单位

视觉一图；传感活动窗口，精确长度/采样率本地正文未说明。

### 模型输入含义

视觉float图像经固定源均值/标准差NormalizeLayer；传感1D卷积输入，原始信号→窗口处理细节未说明。

### 模型输入shape

视觉CIFAR单样本1×3×32×32（dataset语义与ResNet输入结构推断）；memory默认64图。HARTH仅能确认两组三轴物理传感器，模型tensor通道/窗口长度未说明；ExtraSensory shape未说明。

### 模型输出含义

视觉ResNet.forward输出logits，argmax类别；HARTH/ExtraSensory分类。KITTI输出shape未核实。

### 模型输出shape

视觉B×10/100/1000（代码fc替换和论文类数）；HARTH B×12、ExtraSensory B×5为论文分类任务推断，未读对应代码；KITTI未核实。

### 源/目标/域/类别

clean源→corruption；HARTH15源用户、7目标用户，ExtraSensory16源/7目标；固定标签空间非类别增量。

### 数据权限

源期有标签且主实验将BN替为IABN训练；部署无源样本/目标标签优化，但源归一化均值/方差、仿射参数可用并更新。PBRS只用预测类别平衡；评价标签及人工流构造真标签由benchmark持有，不向适配损失提供。[N1,N2,N3] 算法部署不需要源样本；但当前官方runner main.py L112–129仍建立source_data_loader并传入DNN，是源文件访问/I/O脚手架权限；已读NOTE熵更新路径不使用这些源样本，不把runner称为无需源文件可直接运行。[N6]


## B. 数据流

### 真实数据链

图像文件→dataset/loader→预加载目标张量→按标签人工构造Dirichlet/随机/原顺序→逐样本IABN前向、预测→PBRS存取→评价旧输出→每64样本对最多64记忆重新batch/shuffle→entropy更新IABN；源码对PL和评分分别调用网络。[N3–N5]

### batch构成

推理单样本，适应memory64；conf.py训练batch128，64记忆一次epoch只形成一batch；不是64个新样本全部必须留存。

### 到达与排序

CIFAR以Dirichlet δ=0.1人工造non-IID流，ImageNet按类排序；HARTH/ExtraSensory正文称实际采集顺序，未取得其loader核验。

### 域切换

当前官方tta.sh对每个corruption单独启动main并载source checkpoint；域内continual不等于把15腐蚀连成无reset CTTA。真实用户间状态是否延续正文未明确，不推断。

### 重复访问

到达样本先预测；PBRS可保留并多次参与后续适配，故单次到达不等于单次使用。

### 缓存与访问权限

算法预测只依赖当前与历史记忆/状态；离线代码target_data_processing预载全集并用真标签构造人工流，不等于适配器获测试标签。实现占用大于算法64memory。

### 预测—更新—评价

正文§3.3先预测再memory管理/更新；默认代码先forward生成PBRS伪类并入memory，再evaluation_online额外forward评分，然后到64整点才更新。两次均在本次优化前。[N3]

### 未来数据/完整目标集访问

人工流构造访问全目标标签属benchmark权限，需隔离；代码预加载不自动证明未来样本统计进入因果损失；实际训练余数被裁掉，覆盖范围有差异。[N4]

### 具体流转例子

示意：t=63先预测传感窗口x63并尝试放入memory，无梯度更新；t=64先预测x64、PBRS决定替换，再将当时memory重用一次更新；x65继承IABN状态。即便x1仍在memory，可能在以后再次适配。t为示意序号。


## C. 模型更新机制

### 源模型训练

正文说明BN在源训练时替IABN；官方提供有/无IABN源checkpoint。不是所有off-the-shelf BN模型无差异可用。

### 测试初始化

convert_iabn再load_checkpoint；以源learned统计初始化；固定图像NormalizeLayer随后加入。

### 可训练参数

IABN/BN仿射参数，主干冻结。

### 冻结部分

非归一化网络参数与类别输出头；没有EMA教师。

### 归一化状态

推理IABN按实例统计与已学统计soft-shrinkage纠偏；适应时内部BN更新running统计(momentum0.01)，affine用entropy梯度；小空间位置可跳过instance correction。[N1,N5]

### 损失和反馈

预测熵；PBRS伪类别只用于选择记忆，不是用真实类作监督损失。

### 前反向与更新次数

论文说每样本1F推理、每64样本1次memory前向+1B+1opt。实际默认PBRS+learned_stats代码每样本另1F生成伪类，再1F评分，共2F，适配整点另1F+1B+1opt；epoch可配不能默认所有调用均只1F。[N3,N5]

### 跨batch状态

memory样本/伪类别、每预测类遇见计数、IABN running统计、γ/β、optimizer状态跨样本保留；无教师。 另外self.fifo(capacity=update_every_x)在默认learned_stats模式仍持续入队供评价接口；多为预载tensor引用，未测实际独立复制内存，不能直接再加64张物理副本。[N3]

### 重置规则

NOTE类未看到自动跨batch reset；官方视觉脚本每corruption新进程/source checkpoint重建memory与optimizer，已知条件级重启。

### 跳过/触发

非update_every_x=64整点跳过优化；no_adapt/no_optim为消融选项；IABN在h×w≤skip_thres不做instance correction不等价跳过整个适配。

### 原协议伪代码

```text
load source IABN model; initialize PBRS memory/counters and optimizer
for (t,x) in ordered target stream:  # default official NOTE flags
  z_for_memory = model.eval()(x[None]); pseudo = argmax(z_for_memory)
  PBRS.add_or_replace(x,pseudo)
  z_eval = model.eval()(x[None]); evaluate(argmax(z_eval), evaluator_label)
  if t % 64 != 0: continue
  for batch in shuffled(memory), one epoch:
    z = model.train()(batch)  # update running normalization statistics
    backward(mean(entropy(softmax(z)))); optimizer.step(); zero_grad()
```


## D. 评价与边界

### 划分与潜在泄漏

HARTH/ExtraSensory按用户跨域比样本随机划分更接近个体转移；窗口重叠与时间切分需缺失Appendix A。CIFAR人工流用标签排序不能当真实工况流。代码会裁掉不足update_every_x的尾部。

### 超参数/选模

正文α4、momentum0.01、lr1e-4，baseline依原文最佳/作者指南；未证明独立无目标标签选模，完整调参来源需Appendix A。

### 指标/种子/重复统计

classification error%均值±SD over3 seeds（checklist p14列0/1/2）；真实用户结果对各target平均。KITTI正文称object detection但表中classification error，任务/指标映射须补材料，未替作者修正。

### 计算与访问预算

算法单样本推理+64样本buffer、周期回放、EMA BN统计与Adam状态；静态实现两次样本F、全目标预载/裁尾/独立启动source加载需计入实现总资源。 main.py无条件source loader初始化的源文件I/O与缓存也需计入当前runner部署实现，和算法不需源样本的定义分开。[N6]

### 可支持结论与外推边界

针对时间相关与BN统计失配；不证明异步缺失模态融合、罕见故障均衡、未知新类别、所有Transformer或无限流稳定；memory预测平衡并非真实类先验可知。

## 论文—代码核查与差异

官方视觉NOTE/IABN/PBRS/预加载/评价/配置已静态核查；没有HARTH/ExtraSensory/KITTI实现核验。

冻结commit：`a714a2a2a9406903ba787b0bc240a95dd0342de5`。

- https://github.com/TaesikGong/NOTE

实际检查范围（个别文件仅下载未读处明确标记）：

- [learner/note.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/NOTE/learner/note.py)
- [learner/dnn.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/NOTE/learner/dnn.py)
- [utils/iabn.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/NOTE/utils/iabn.py)
- [utils/memory.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/NOTE/utils/memory.py)
- [utils/normalize_layer.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/NOTE/utils/normalize_layer.py)
- [models/ResNet.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/NOTE/models/ResNet.py)
- [main.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/NOTE/main.py)
- [conf.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/NOTE/conf.py)
- [data_loader/data_loader.py](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/NOTE/data_loader/data_loader.py)
- [tta.sh](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/NOTE/tta.sh)
- [README.md](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/code/NOTE/README.md)

差异/边界：

- 正文single-forward inference对推理概念成立，但默认实现PBRS伪标签和evaluation各forward一次；总部署计费不可只算一遍。
- 论文continual命名不可推导15腐蚀无reset；官方tta.sh逐域main重载source。
- 实际预加载完整目标/按update_every_x裁尾不是物理流式O(memory64)总内存；算法与评测脚手架资源分开。
- 本地论文引用Appendix A但14页文件没有该附录；HAR窗口与KITTI任务/指标待补。
- 算法不需部署源样本，但官方runner main.py仍构建source loader。不能仅凭算法定义声称当前脚本不访问源数据文件；已读adapt loss未使用源样本。

## 证据登记

标记分别为“论文明确说明”“代码已证实”“推断”“未核实”；以下PDF页码和印刷页码按原卡保留。代码相对本轮目录。

| ID | 证据等级 | 判断 | 证据位置 |
|---|---|---|---|
| N1 | 论文明确说明 | IABN统计纠偏、PBRS与适配频率/推理顺序 | PDF pp.3–6，§2/§3.1–3.3，Eq1–6，Algorithm1 |
| N2 | 论文明确说明 | 源IABN训练、人工/真实流、数据权限和种子 | PDF pp.6–10，§4/§4.1/§6，Tables1–3；p14 checklist |
| N3 | 代码已证实 | PL前向、评价第二前向、64触发、memory重用且仅熵更新 | code/NOTE/learner/note.py:NOTE.__init__ L15–49, train_online L52–134；learner/dnn.py:evaluation_online L381–468 |
| N4 | 代码已证实 | 全目标预加载、真类造Dirichlet、尾部丢弃与checkpoint初始化 | code/NOTE/learner/dnn.py:__init__ L22–115, target_data_processing L118–225；tta.sh L126–146逐TGT启动 |
| N5 | 代码已证实 | IABN前向/记忆采样与形状/配置 | code/NOTE/utils/iabn.py:convert_iabn L9–27, InstanceAwareBatchNorm2d.forward L46–79；utils/memory.py:PBRS L76–166；models/ResNet.py:ResNet.forward L94–102；conf.py L7–16；utils/normalize_layer.py L14–42 |
| N6 | 代码已证实 | 当前runner无条件读取source dataset脚手架，但已读适应loss只用目标memory；权限与资源分层记录 | code/NOTE/main.py:main L112–129；learner/dnn.py:__init__ L22–28；learner/note.py:train_online L108–130 |

## 待核问题

- 合法补充Appendix A及真实传感数据实现以确认窗口长度、采样率、标签/时间切分。
- 论文§4.1 KITTI object detection与Table2 classification error之间的任务映射待核实。
- 默认代码保留true labels供benchmark与日志，已读更新路径只用无标签feats；不得据全数据结构含标签直接声称监督适配。

独立静态核查：[审阅记录](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/directed_reading_20261029/qa/classics_independent_review.json)。本轮不执行论文代码，不改变原库。
