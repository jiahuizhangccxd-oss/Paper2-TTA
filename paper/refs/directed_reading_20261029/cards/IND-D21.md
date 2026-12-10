# IND-D21 — Practical Test-Time Domain Adaptation for Industrial Condition Monitoring by Leveraging Normal-Class Data

作者：Payman Goodarzi; Andreas Schütze  
题录：Sensors / 2025；DOI `10.3390/s25247614`；文件版本 `publisher`。
来源：https://www.mdpi.com/1424-8220/25/24/7614

本地 PDF：`D:\Research\zjh-TTA-Learning\papers\topic_survey_batch01_20261019\library\P01_dynamic_multimodal_balance\R109_2025_Practical_Test_Time_Domain_Adaptation_for_Industrial_Condition_Monitoring_by_Leveraging_Normal_Class_Data.pdf`  
SHA256：`e72acfe4200f6fbede7d10a751d8aeabf2bf18a01f5554573b563a2950db7248`

**阅读状态：partial（定向阅读；不等同全文精读）。**
定向读PDF1–13正文任务/方法/实验/讨论，p14数据声明，p15–16 AppendixA图A1/A2；图3/p9及附录图渲染核对。参考文献p17–19未逐条检查；未取得论文官方代码。
实际页码（PDF页，从1起）：1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16。
附录范围：已读AppendixA图A1/A2（PDF15–16）；没有补充代码/完整AutoML配置。

## 入选理由与研究问题

READING_GUIDE第6组的正常类目标校准和多传感器晚融合案例；检验标题online/TTDA是否真的采用持续模型更新，防止把二分类异常边界重建与多类故障诊断混同。

- Q001：正常目标数据身份/数量何时已知
- Q001：多传感器晚融合和模态可靠性证据
- Q001：独立单次校准与持续状态更新边界

前期阅读范围（保留原记录）：已读PDF首页、Sec.3.2.3–3.2.4、Sec.4（PDF p8–10）及相关章节定位；未19页全文精读。

证据标记：论文明确说明 / 代码已证实（静态，不是运行验证）/ 推断 / 未核实。候选代码关系与官方代码状态分别记录。

## A. 任务与输入输出

### 预测任务

源训练包括EA/HS/CWRU多类、OGW/PU/UdS二类；NC-TTDA后明确把多类任务转换为正常vs异常二分类。适配后AUROC不能当原故障类型分类accuracy。[N1,N3]

### 原始数据/物理量

六个公开condition monitoring库：EA电机轴、HS液压系统（HSa蓄能器/HSv阀两任务）、OGW导波、PU/CWRU/UdS轴承。UdS明确加速度传感器、B10位置变动；其余原始文件、采样率/周期段长转引[47]未在本文详述。[N1]

### 模态

每个传感器独立base model/feature extractor，晚融合；论文泛述可含振动/速度/压力/电流/温度/声视频，但不能把所有这些泛述当六库实际输入模态。同步与配对实现未说明。[N2,N3]

### 样本单位

N表示observations；源原始样本对应工艺周期/窗口及各sensor异采样对齐未说明，需追[47]与原数据说明。

### 模型输入类型

深度分支HP-ConvNet接受各传感器信号；FESC逐sensor提时/频/小波等特征→选择→LDA/SVM。NC-TTDA实际输入是已冻结集成模型的embedding/分类前距离。[N2,N3]

### 模型输入 shape

原信号/ConvNet张量shape未说明。论文集成特征写R^{N×(m·S·K)}，m模型数、S传感器数；每base选前2主成分后按定义推断每例2mS维。K符号在文同时用于embedding和PCA，需保留语境，不伪造m/S。[N3]

### 模型输出

源分类softmax/类别；部署正常vs异常的kNN距离型异常分数与二值判定。FESC SVM用分类前距离、LDA用类中心距离拼接。[N3,N4]

### 输出 shape

每例异常标量及正常/异常二值标量；按流程推断batch[N]；原多类输出C未逐库列全；不等于适配后仍能输出所有故障类。[N3]

### 源/目标/工况

每个库一个源+两个目标，人工选择domain shift：EA Axis3→5/7；HS cooler100%→20%/3%；OGW sensor pairs1&6→1&2/2&4；PU groups1→2/3；CWRU1hp→0/2hp；UdS位置2→1/3。[N1]

### 可用信息权限

源训练监督分类和AutoML；目标适配声明只需正常类数据，即有正常身份的one-class校准集（不是任意完全无标签故障混合流）。不要求目标故障类标签训练；异常数据标签用于平衡采样及评价。正文对源样本在test期是否技术隔离未给实现。[N3–N5]


## B. 数据流

### 实际处理链

各库原信号→分domain/平衡（详转引[47]）→每sensor独立HP-ConvNet或FESC→拼接集成特征→当前目标特征zscore→逐base PCA2→拼接→利用当前域正常类数据定kNN正常边界→对剩余样本得异常score→AUROC/FPR95。[N1–N5]

### 批次与配对

没有online batch大小、批同步、shuffle及sensor对齐细节；是域内一次性校准而非逐batch熵最小化。[N3]

### 到达顺序/时间相关

六库构造1源2目标工况，不提供真实连续时间顺序或流中变化率；target1/2独立评价。[N1,N5]

### 域切换

说明检测到shift后每个新工况独立single-shot校准；检测器具体统计阈值/延迟转引旧工作，本文未说明。[N3,N6]

### 重复访问

目标正常数据一次性定义边界；PCA/标准化可全集拟合，非单遍在线保证。无神经网络反传适配轮数。[N3]

### 缓存/历史访问

保存source-trained多个base models；当前目标正常reference/嵌入用于PCA/kNN。实际kNN是否保存全部参考点、容量、跨域旧边界路由未说明。

### 预测、更新、评价先后

先目标校准，再评价剩余目标测试集；前后的任务/指标变化：原accuracy→二类AUROC/FPR95，不能当同一指标直接提升。[N3–N5]

### 未来/全目标集访问

§4写70%目标域数据作adaptation并对abnormal classes subsample平衡，但§3称仅normal类校准；70%具体抽取单位/正常比例与PCA拟合是否含剩余test未澄清，不能擅自解释成严格仅正常前缀。[N5]

### 具体流转示例

示意：源cooler100%的已训集成模型固定；进入cooler20%工况且拿到已知正常周期，提取embedding后拟合zscore/PCA/kNN；对剩余周期输出异常分数。到3%工况重新独立拟合边界，不把前一次梯度/伪标签状态积累下去。示意不表示实际采样按该时间顺序。


## C. 模型更新机制

### 源模型训练

Bayesian优化HP-ConvNet架构/超参数并集成多个模型；或Auto-FESC从时/频/小波/PCA特征、Pearson/RELIEFF/RFE等选择、LDA/SVM搜索得到best m。确切预算和监督loss见[47]未在本文完整列出。[N2]

### 测试初始化

固定源训练ensemble；每新工况独立正常边界校准。[N3]

### 更新参数

测试期没有已说明的神经网络参数梯度更新；拟合目标zscore/PCA与kNN异常检测参考状态/决策边界。[N3]

### 冻结参数

base models沿用，未宣称微调其Conv/BN/分类权重；无EMA教师/伪标签自训练。[N3]

### 归一化状态

目标embedding的Z-score；PCA保留2主成分。基础网络BN running stats测试期是否改变未说明，不能拿图1中BN推断AdaBN。[N2,N3]

### 损失与反馈

正常类目标数据的embedding几何与k=5最近邻距离；无测试时熵loss、反传loss或故障类别伪标签。[N3]

### 前向/反向/更新次数

每sensor×m个base前向提特征；标准化+PCA拟合+kNN，无神经反向步骤。具体每目标样本访问次数和预计算次数未说明。[N3,N7]

### 持续状态

m×S模型、目标均值方差、PCA投影、正常参考/kNN状态；ensemble多样性与不确定性是shift识别线索，但阈值/更新实现缺失。[N3]

### 状态重置

各检测到的新工况single-shot独立适配，避免累积更新；不是证明长期CTTA无遗忘。旧域模型是否保留/何时切换、边界状态存储策略未说明。[N3,N6]

### 跳过/触发

声称shift检测触发；没有本文可复原的检测阈值/正常数据收集准则。

### 原方法还原伪代码

```text
# 还原§3.2.3–3.2.4，不补造shift detector
ensemble ← supervised AutoML on source
for independently detected target operating condition:
    N_t ← available known-normal target calibration data
    H_t ← concatenate per-sensor/base-model embeddings(N_t)
    norm_t,PCA_t ← fit target normalization and 2-PC projections # exact fit scope unresolved
    ref_t ← transformed normal data; detector_t ← kNN(ref_t,k=5)
    for remaining target observation x:
        h ← fixed ensemble features(x)
        score ← detector_t(norm_t,PCA_t,h)
        evaluate binary normal/anomaly AUROC/FPR95 # labels evaluation only
# no weight gradients; next condition independently calibrates
```


## D. 评价与适用边界

### 划分单位与潜在泄漏

原始run/device划分、窗口重叠/随机采样未说明；70%target adaptation与只正常类的范围有歧义，PCA/normalizer拟合范围需核。平衡/异常下采样用标签是实验构造权限，不是无标签部署现实。[N1,N5]

### 选模/早停/调参

每任务AutoML/Bayesian optimization；base m、搜索试验数、validation单位/标签、停止准则转引文献，本文不够。固定PCA2、k5；不能说已证明无目标标签选模。[N2,N3]

### 指标/随机种子/重复

原分类accuracy在适配前；适配后二分类AUROC、FPR95；10iterations均值（未给seed值/是否每次重搜模型）。六库但HS拆两任务共七任务，不是七个独立数据库。[N5]

### 资源预算边界

多sensor多模型前向、AutoML搜索/源训练、全域embedding预计算、zscore/PCA/kNN参考存储均需计入。作者p9–10给额外PCA/kNN O(m×K)概述，不包含整体集成/搜索/大样本近邻成本；未有端到端延迟/显存评测。[N7]

### 可支持结论与外推边界

支持选定域的normal-only一次边界校准二分类；不支持严格未知边界逐样本CTTA、所有故障类型持续分类、异步sensor数据融合或模态缺失稳定性结论。§6把continual adaptation列future work。[N6]

## 论文—代码与来源核对

没有本地对应论文代码，公开检索未确认官方实现；未声称完成代码核验。

固定 commit：`未确认`。

实际获取/检查文件（范围详见下方证据位置，获取不等于全部逐行阅读）：


仓库来源：

差异与限制：

- 论文§3只normal类与§4写70%target加异常类平衡的范围待澄清。
- PDF11正文说FESC适配前average accuracy5%，Table5为57.0%；按表与Fig4对照仍需作者勘误，不采用5%作结论。

## 证据定位

- **[N1] 论文明确说明**：六库/七任务、各域条件、balanced变换、UdS加速度与位置。  
  位置：PDF5–6 §3.1 Table2
- **[N2] 论文明确说明**：HP-ConvNet/Bayesian搜索，AutoFESC逐sensor特征与选择分类搜索空间。  
  位置：PDF6–8 §3.2.1–3.2.2 Figs1/2 Table3
- **[N3] 论文明确说明**：late fusion、N×mSK、zscore/PCA2/kNN5、仅正常边界、每域独立single-shot。  
  位置：PDF8–10 §3.2.3 Fig3；p9已渲染核对
- **[N4] 论文明确说明**：FESC分类前输出距离拼接，原多类转二类异常任务。  
  位置：PDF9 §3.2.3；PDF10 §3.2.4
- **[N5] 论文明确说明**：70%target作adaptation、abnormal subsample平衡、10iterations；accuracy与后AUROC/FPR95任务不同。  
  位置：PDF10 §4；PDF11–12 Fig4 Tables4/5
- **[N6] 论文明确说明**：当前single-source、normal/abnormal特征重叠局限、continual列future；PCA2风险。  
  位置：PDF12–13 §§5–6；PDF15–16 AppendixA图A1/A2（已视觉检查）
- **[N7] 论文明确说明**：作者对额外zscore/PCA/kNN开销的文字概述，无完整预算表。  
  位置：PDF9–10 §3.2.3

## 待核问题

- 正常类身份从何获得，70%target究竟仅normal或所有类划分，标签何时使用？
- PCA/Zscore只在normal calibration拟合还是用了完整目标集？
- 逐传感器输入原始物理量、段长/采样率、对齐/缺失处理与多模型m具体配置。
- 检测shift的阈值和延迟、每域边界储存/路由、原始采集级拆分与AutoML预算需代码/[47]。

本轮没有运行训练脚本、模型前向或统计实验；文件/行号均指本轮保存的静态快照。
