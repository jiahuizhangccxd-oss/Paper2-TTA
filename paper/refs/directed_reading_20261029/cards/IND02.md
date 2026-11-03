# IND02 — TARD: Test-time domain adaptation for robust fault detection under evolving operating conditions

作者：Han Sun; Olga Fink  
题录：Reliability Engineering & System Safety / 2026；DOI `10.1016/j.ress.2025.112135`；文件版本 `preprint`。
来源：https://linkinghub.elsevier.com/retrieve/pii/S0951832025013341

本地 PDF：`D:\Research\zjh-TTA-Learning\papers\topic_survey_batch01_20261019\library\P01_dynamic_multimodal_balance\R30_2026_TARD_Test_time_domain_adaptation_for_robust_fault_detection_under_evolving_operating_conditions.pdf`  
SHA256：`b6b7e270335a0e2018ca3caebd1a77c24f8bf159f84d158f831b85d6e48a75ad`

**阅读状态：partial（定向阅读；不等同全文精读）。**
实际定向读arXiv2507.16354v2：PDF1–2、14–30、34–37、39–45，重点§3/4、Algorithm1、§5.1–5.4、§6；p21评分公式渲染核对，p22架构段核查。未逐页读52页，相关工作及全部参考文献未系统检查；未查到可确认官方代码。
实际页码（PDF页，从1起）：1, 2, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 34, 35, 36, 37, 39, 40, 41, 42, 43, 44, 45。
附录范围：本文件无独立appendix段；已读52页版本的新增合成高维例§5.4与§6局限；正式版本/补充文件未取得核对。

## 入选理由与研究问题

READING_GUIDE第6组正常类暖启动、工业控制量与测量量分离的代表；需清楚区分目标正常数据上50epoch训练与线上仅AdaBN更新，查因果平滑和传感器维度。

- Q001：正常目标暖启动/源权限与纯无标签流是否同一设置
- Q001：多变量工业信号中工况变化与故障变化如何区分
- Q001：延迟、未来访问和异常检测输出的协议约束

前期阅读范围（保留原记录）：已阅读全文可提取性/页数及前两页身份；有针对性阅读PDF p1–3、14–24、37及章节/表格定位（Sec.3/4/5.1/5.3）。未逐页阅读52页或全文精读。

证据标记：论文明确说明 / 代码已证实（静态，不是运行验证）/ 推断 / 未核实。候选代码关系与官方代码状态分别记录。

## A. 任务与输入输出

### 预测任务

重建式正常vs故障检测（binary anomaly/fault detection），不预测六/三类故障类型或SOH/RUL。源和校准目标只有已知健康数据，无已标注故障训练。[T1,T4]

### 原始数据/物理量

Cranfield三相流实验台24过程变量，空气/水流量控制以及压力/液位/密度/温度/阀位/泵电流等测量；PRONTO混合水/气流实验台Table6列4control+13measurement。本文使用1Hz过程信号；PRONTO原库其他高频/超声/视觉记录存在不代表本模型实际融合它们。[T4]

### 模态

按物理角色分control variables w与measurement x；多个传感器过程变量在同一向量中，非显式声视频双编码器融合。控制量改变先验正常，测量异常需保留。[T1,T2]

### 样本单位

1Hz一个时间点的同步过程变量向量；AE为fully connected，不是滑窗网络；检测分数另作时间平滑。[T2,T3,T4]

### 模型输入类型

实值过程向量X=[x,w]；模型先重建测量x，h用control w预测纠正Δx。§4.2有一句称h用预测与control，Algorithm1/后段仅control，保留歧义。[T2]

### 模型输入 shape

形式[B,kx+kw]；按Tables1/6计数推断Cranfield[B,24]=[B,22+2]、PRONTO[B,17]=[B,13+4]，并非代码验证。合成实验100+10或1000+100。原文件字段/预处理未有代码核对。[T4,T6]

### 模型输出

AE测量重建xhat、adapter Δx、调整后重建；相对残差→聚合分数→时间平滑→阈值二值标签。[T2,T3]

### 输出 shape

按§4.2逻辑xhat/Δx应[B,kx]、score/label[B]；§5.1却把decoder写回原信号维度、adapter写回control原维度，kx≠kw时矛盾，准确层shape未核实。不能把合理修正当论文事实。[T2,T3]

### 源/目标/工况

Cranfield源T1/T2/T3正常运行，逐fault-case为target；PRONTO初始3000正常样本源、不同工况fault-case为target；工况可连续改变，不是统一固定C类标签的CTTA分类。[T4]

### 可用信息权限

源仅健康数据无fault标签，适配不再取源raw；目标预先有已知正常2500(Cranfield)/500(PRONTO)样本供adapter多epoch训练、含validation的统计和阈值校准。在线混有fault的test不需真标签反馈；仍有正常身份先验，不能宣称完全无目标监督信息。[T1,T4]


## B. 数据流

### 实际处理链

1Hz过程原文件→分正常源/目标正常校准/剩余test（读取格式预处理未说明）→区分w/x→源AE监督自身MSE→目标正常数据冻结AE训练h50epoch→求校准均值/残差阈值→测试batch AE+h前向且h的AdaBN更新→聚合残差并时间平滑→二类指标。[T1–T5]

### 批次与配对

源/adapter训练batch128；线上batch处理并更新h统计，测试batch大小是否也128/尾batch/顺序shuffle未明确列出。时间平滑保留时序，但dataloader未读，不能断言严格序列。[T3,T5]

### 到达顺序/时间相关

实验是实际流设备采集、人为注入故障，Cranfield/PRONTO1Hz连续信号；每fault-case分别校准/评价，不是多种机器域随机拼流。是否目标正常样本取严格前缀/随机抽样未完全说明，PRONTO source明确initial3000。[T4]

### 域切换

没有流式域检测器或跨case统一状态规则；各case是单独target试验。未来触发retrain是§6展望，不是已实现触发。[T4,T7]

### 重复访问

known-normal target校准50epoch反复访问；测试仅前向/AdaBN统计，未说明反传在线训练h权重。[T3,T5]

### 缓存/历史访问

校准数据、均值、验证残差阈值可用；无明示历史目标raw replay，AdaBN统计跨batch持续；平滑需要长度l窗口。[T3,T5]

### 预测、更新、评价先后

测试每batch前向时h AdaBN用当前batch统计，并输出校正重建；同一前向内统计更新/归一化先后无代码不能定。无test batch gradient update。Eq4的si平滑使用si…si+l-1，需延迟l-1步或未来值后才能评价时点i。[T2,T3,T5]

### 未来/全目标集访问

Eq4明确向前平滑，p21渲染已核：不是仅历史回看。论文未给l取值、实时alarm时间对齐和检测延迟；不能擅自改成过去窗口。目标训练含validation均值已获正常校准数据，不等于完整test集统计。[T3]

### 具体流转示例

示意：校准阶段取某target已知健康2500点，让h用2个control学习对22measurement的纠正（逻辑shape，实际层矛盾待核）；测试batch到来只更新h的BN均值/方差并得si；若l=5（示意值，文未说明），时点i评分要到i+4才可算平滑，不应当成零延迟报警。


## C. 模型更新机制

### 源模型训练

AE正常source MSE，500epoch；encoder三FC+BN+ReLU维50→50→10；decoder10→50→50→信号维。Adam LR1e-5、batch128；输出是否只measurement见shape歧义。[T3]

### 测试初始化

源AE参数固定；每个target随机初始化h，两FC+BN/ReLU后ReLU；正常目标上50epoch微调。[T2,T3]

### 更新参数

校准期仅h权重，线上仅h内AdaBN均值/方差；论文没有明确测试batch梯度更新h仿射/权重。[T2,T3,T5]

### 冻结参数

AE全部权重和AE的BN冻结；线上适配器学习权重是否额外梯度无已读证据，不把continual自动理解为SGD。[T2,T3]

### 归一化状态

h AdaBN统计在正常目标训练和混合test时每batch更新；measurement x不直接进h，目的减少把fault变化学为正常；统计估计规则/动量未说明。[T2,T3]

### 损失与反馈

校准以已知正常target measurement为重建监督MSE，Δx补偿domain gap；test无fault标签/伪标签loss，依control统计适应。残差Eq2用目标train含val均值缩放，Eq3聚合表述存在max/sum下标歧义。[T2,T3]

### 前向/反向/更新次数

正常校准每batch AE1前向+h1前向+MSE1反向只更新h；online每batch AE1+h1前向，无已说明反向/optimizer step。UQ补充例10独立模型每batch各前向，不是主方法零成本组成。[T2,T5,T6]

### 持续状态

固定AE、h权重、h BN运行均值方差、正常校准均值/阈值、长度l残差平滑；无EMA教师、memory replay、class prototypes。optimizer Adam只明确正常校准阶段。[T2,T3,T5]

### 状态重置

每target/case初始化h并校准；test跨batch BN接续，跨case/长流无重置/恢复规则说明。大永久变化triggered retrain仅展望。[T7]

### 跳过/触发

没有已实现跳更新/漂移检测/自动threshold adjustment；α经验选，案例统一1.0。[T3,T4,T7]

### 原方法还原伪代码

```text
# 还原Algorithm1/§4–5，保持评分公式歧义
fθ ← train AE on known-normal source for 500 epochs (MSE)
for target case:
    freeze fθ including AE-BN; randomly initialize hφ
    for epoch=1..50:
        for known-normal target batch B=[x,w]:
            xhat ← fθ(B); delta ← hφ(w)
            φ ← Adam step on MSE(xhat+delta,x)
    scale,threshold ← target normal calibration incl validation
    for test batch B=[x,w]:
        xhat ← frozen fθ(B)
        delta ← hφ(w) with AdaBN statistics updated on current batch
        score_i ← paper Eqs2/3(xhat+delta,x,scale)
        smooth_i ← mean(score_i ... score_(i+l-1)) # future/delay unresolved
        label_i ← smooth_i > α*normal_residual_threshold
        evaluate binary label # target fault labels never optimizer feedback
```


## D. 评价与适用边界

### 划分单位与潜在泄漏

源正常运行T1–3，Cranfield每fault-case2500正常target适配、剩余测试；PRONTO初始3000源/500目标，其余normal+fault评价。目标正常样本挑选是否仅早期、是否随机、validation比例和l平滑跨边界未知；可能有时间相邻/未来平滑依赖，须报告。[T4]

### 选模/早停/调参

α经验权衡，两个real case设1.0；threshold来自healthy validation/target train residual；AE/adapter fixed500/50epoch。没有完整validation切分、lr/α/l选择过程、早停/多seed主表细节；不能说无目标标签调参已被代码证实。[T3,T4]

### 指标/随机种子/重复

主表Accuracy/F1/AUC，无事件delay指标；主表全局随机seed/重复次数未说明。§5.2的UQ只针对top separator input blockage另训10独立初值模型，输出平均score和std；不能推广为所有实验10seed。[T4,T6]

### 资源预算边界

offline源500epoch+target正常h50epoch；online每batch一个固定AE和h前向+BN+score平滑；合成100/1000sensor给training/inference延迟和参数Table9，但硬件/计时边界不完整；UQ额外10模型成本单列。未经运行，不声称实际实时吞吐。[T3,T5,T6]

### 可支持结论与外推边界

支持正常目标暖启动、control可与measurement可靠区分、目标工况变化主要反映w的二类检测。不能外推无正常暖启动、control被故障反向影响/污染、严格零延迟、双模态故障分类或类别增量；大shift恢复与自动阈值为future。[T1,T7]

## 论文—代码与来源核对

无本地对应代码；公开检索未确认作者官方实现，不以第三方博客填补。

固定 commit：`未确认`。

实际获取/检查文件（范围详见下方证据位置，获取不等于全部逐行阅读）：


仓库来源：

差异与限制：

- 同一论文内部：§4.2称AE重建measurement、h输出纠正；§5.1写回原signal/control维度，需实际代码或作者确认。
- §4.2先有h以预测+control为输入一句，后文和Algorithm1仅control。
- Eq3 max与求和的文字/符号需作者解释，未擅自替换为标准mean+max。
- Eq4 si+q直接含未来；在线表述缺报警时间对齐/窗口l证据。

## 证据定位

- **[T1] 论文明确说明**：已知健康source和少量健康target；无fault训练；control与measurement角色。  
  位置：PDF14–17 §§3.1–3.3
- **[T2] 论文明确说明**：AE输入[x,w]输出measurement；h主要w；AE冻结、MSE训练h、testAdaBN。  
  位置：PDF18–20 §4.1–4.2 Algorithm1
- **[T3] 论文明确说明**：残差/阈值/向前平滑；网络维度、500/50epoch、lr1e-5/batch128、AE-BN冻结。  
  位置：PDF21–23 §§4.3/5.1 Eqs2–5；p21原公式已渲染检查
- **[T4] 论文明确说明**：实际两流设施、表中过程量、1Hz/人为故障、2500和500正常target校准及逐case测试。  
  位置：PDF24–30 §5.2 Tables1/2；PDF35–37/39 §5.3 Tables5/6
- **[T5] 论文明确说明**：在线仅一个AE+h前向和h AdaBN更新的预算叙述。  
  位置：PDF23 §5.1；PDF42–43 §5.4
- **[T6] 论文明确说明**：10模型ensemble仅UQ例；高维合成100/1000sensor、10/100control及Table9成本。  
  位置：PDF34 §5.2 UQ；PDF40–43 §5.4 Table9
- **[T7] 论文明确说明**：显著shift触发再训练、自动α与更复杂残差时序分析只是未来方向。  
  位置：PDF43–45 §6
- **[T8] 推断**：按Tables1/6计数输入24/17维、逻辑测量输出22/13维；adapter层维度叙述不一致，不能确认具体张量。  
  位置：PDF19 §4.2 vs PDF22 §5.1；PDF28 Table1/PDF37 Table6
- **[T9] 未核实**：测试批次大小、shuffle、BN统计动量、l数值/延迟、源/目标validation单位与主表重复数。  
  位置：上述已读§§3–6未给可复原配置；无官方代码核对

## 待核问题

- 获取正式PDF/官方源码及配置，澄清AE/h输入输出维度和Eq3。
- 目标正常校准的选择单位/时序前缀、validation划分与alpha/l模型选择。
- online BN是否有污染、统计动量/重置，测试batch大小与因果/延迟评价。
- Table9计时硬件、是否含源/校准训练与全ensemble成本；主表重复数。

本轮没有运行训练脚本、模型前向或统计实验；文件/行号均指本轮保存的静态快照。
