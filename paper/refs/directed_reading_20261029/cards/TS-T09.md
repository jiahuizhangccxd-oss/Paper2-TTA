# TS-T09 — CANDI: Curated Test-Time Adaptation for Multivariate Time-Series Anomaly Detection Under Distribution Shift

作者：HyunGi Kim; Jisoo Mok; Hyungyu Lee; Juhyeon Shin; Sungroh Yoon  
题录：Proceedings of the AAAI Conference on Artificial Intelligence 40(17), 15018–15026 (AAAI 2026) / 2026；DOI `10.1609/aaai.v40i17.38524`；文件版本 `preprint`。
来源：https://ojs.aaai.org/index.php/AAAI/article/view/38524

本地 PDF：`D:\Research\zjh-TTA-Learning\papers\topic_survey_batch01_20261019\library\P01_dynamic_multimodal_balance\R118_2026_CANDI_Curated_Test_Time_Adaptation_for_Multivariate_Time_Series_Anomaly_Detection_Under_Distribution_Shift.pdf`  
SHA256：`7426dca620d03b853763ef7924689fa95105b952e98467f9596a45515257ca8c`

**阅读状态：partial（定向阅读；不等同全文精读）。**
实际读PDF1–7正文方法实验、10–15全部补充Dataset/Implementation/鲁棒性/TSB-AD/局限；p8–9参考文献未逐条检查。静态读官方kimanki/CANDI固定commit28c9679…的dataset/loader、MLP forward、FPM/adapt、predict/evaluation、config/示例sh与LICENSE；未执行代码，未系统核查TimesNet和TSB-AD分支。
实际页码（PDF页，从1起）：1, 2, 3, 4, 5, 6, 7, 10, 11, 12, 13, 14, 15。
附录范围：已读PDF10–15 Supplemental：L10/batch256、last20%normal validation、SWaT5倍downsample、1/5steps、hard/mod各缓存≥16、SGD与grid、Table6–11和局限。

## 入选理由与研究问题

READING_GUIDE第7组直接多变量时序异常TTA案例；本轮读取附录缓存/多步预算，并与官方固定commit核查预测—更新、输入shape和源正常参考权限，补齐“少样本适应”实际开销。

- Q001：正常分布变化与故障异常如何区分
- Q001：历史目标缓存、源正常参考和严格单遍权限
- Q001：选模、predict/update顺序与compute公平性

前期阅读范围（保留原记录）：已阅读PDF p1、p3–6的样本筛选、适应器、算法与实验协议；未通读15页全文与附录。

证据标记：论文明确说明 / 代码已证实（静态，不是运行验证）/ 推断 / 未核实。候选代码关系与官方代码状态分别记录。

## A. 任务与输入输出

### 预测任务

多变量时序异常检测，滑窗重建误差为异常score；不是多类故障诊断、不是类别增量，multi-variable本身不等于声/视频多模态。[S1,S4]

### 原始数据/物理量

SWaT水处理工业控制系统51个sensor/actuator量，含正常与模拟cyber-attack；SMD服务器CPU/内存/磁盘等38维，选5台实体1-7/1-8/2-1/2-4/3-2。本文未逐变量列物理量/单位；SWaT attacks不等于所有自然机械故障。[S4]

### 模态

同步多变量过程/设备遥测向量，MLP展平联建模，SANA每变量时间卷积+变量attention；无双模态标签/音视频对齐。[S1,S2,C1]

### 样本单位

长度L10滑动窗口，stride1；正常训练末20%作validation，SWaT按5点median downsample。连续窗口重叠9/10，原时间点被多窗口重复使用；窗口一次到达不等于原点只访问一次。[S3,C1]

### 模型输入类型

源训练统计StandardScaler标准化后float32时序窗口；论文用[D,L]记号，代码batch[B,L,D]。SWaT读取Normal_v1/Attack_v0 CSV/XLSX，SMD读取预处理pkl。[S1,C1]

### 模型输入 shape

论文每例[D,10]；官方MLP assert输入[B,10,D]，SWaT[B,10,51]、SMD[B,10,38]，内部展平[B,10D]，latent默认[B,128]；D和latent由固定commit config/parser证实。[C1,C2]

### 模型输出

重建窗口[B,L,D]→各窗口全部元素MSE平均的标量异常score→固定阈值二值异常。dataset标签为窗口内任一异常即1，不是只最后时间点标签。[S1,C1,C2]

### 输出 shape

重建[B,10,D]；score/二值label[B]；latent[B,128]默认配置；论文时点st与代码window-any标签语义需要对应。[S1,C1,C2]

### 源/目标/工况

source正常train/val，test含自然正常分布变化与异常；保持原测试时间顺序，不把5个SMD实体拼为一个域切换流。另200多变量TSB-AD是独立基准集合，非单流200域。[S1,S4,S5]

### 可用信息权限

正常source train+validation先验；test无标签更新，需source-normal validation原始窗口与其latent reference/covariance。官方Predictor部署时还读train/val并预先整流计算baseline scores/test labels；已读路径test labels只累计入选异常数量和最后评价，不进入loss/selection mask。超参数grid最终选择是否用target labels未说明。[S3,C3,C4]


## B. 数据流

### 实际处理链

SWaTCSV/XLSX或SMDpkl→正常train前80%/val后20%→SWaT每5点median→fit scaler仅train并transform val/test→stride1取L10窗口→MLP reconstruction→score→依据val参考FPM选择hard/mod→各缓存积至≥16→分别SGD若干步更新SANA→下一batch；当前batch在更新前score用于评价。[C1–C4]

### 批次与配对

train/test256（最后batch可更小）；train默认shuffle=True，val/test=False；Predictor把train scoring也设不shuffle。样本各变量在同一时间窗行对齐；异步sensor如何处理未说明。[S3,C1,C3]

### 到达顺序/时间相关

test_loader顺序、不shuffle；时序真实采集且攻击人工注入，SMD人工选显著normality shift的5实体。没有固定人工域切换/已知边界，不是clean→corruption序列。[S4,C1]

### 域切换

同一entity中连续适应、不检测/重置域边界；跨独立entity重新构造Predictor/adapter，不等于跨entity状态持续。[C3,C4]

### 重复访问

test主适配循环一遍窗口；hard/mod缓存跨batch后各可重复S=1或5次优化，清空已用缓存；相邻窗重叠。执行脚本先对完整test做baseline前向并另遍历labels，非完整程序只访问test一次。[S3,C3,C4]

### 缓存/历史访问

R_fp来自正常val最高α%score窗口latent，R_mod来自Q1–Q3，cov/pinv从全val；保留目标hard/mod缓存直到触发，不存永久replay集。正常val原始窗口在adapter初始化被整批存入GPU输入字段。[C3,C4]

### 预测、更新、评价先后

官方Predictor先score并append当前batch输出/阈值label，再adapt；结果使用更新前score，下一batch受更新影响。hard先更新，再mod更新；两个集合均用同一到达batch更新前selection结果。[C3,C4]

### 未来/全目标集访问

主循环没有未来batch参与梯度/FPM；窗口终点t需已见t之前L点。完整程序预先计算全test基线scores/labels及normal train/val；ratio阈值路径不使用全test统计，但best_f1可选分支用test标签，默认TTA强制ratio。grid选模是否oracle仍未核实。[C3,C5]

### 具体流转示例

示意：batch_t有256个长度10窗口，先存256score；选hard12/mod20，若hard旧缓存8则hard20触发S步后清空，mod20也独立触发S步；该batch仍用旧score，下一batch用新SANA。S=5时一次到达可做10次optimizer更新（推断自两个循环），不是“每batch一次”。


## C. 模型更新机制

### 源模型训练

论文normal MLP-AE，Adam .001/余弦30epoch；官方config默认source LR.0001，需区分脚本覆盖/论文值。source checkpoint选择依据normal validation重建指标的trainer结构；已读train_step通用dict接口与MLP模块接口对应尚未完整追溯。[S3,C6]

### 测试初始化

MLP backbone pretrained固定，构造输入/输出SANA（TCN_iTrans，hidden512、attention1层、8heads），gate按配置0/.1/.5；初始化optimizer后用全部val representations算cov/pinv和hard/mod参考。[S2,S3,C2,C4]

### 更新参数

仅sana_in/sana_out参数：每变量Conv1d/ReLU/mean pooling、variable-attention/LayerNorm、各变量linear、tanh gate。优化器过滤requires_grad。[S2,C4]

### 冻结参数

所有backbone weights requires_grad=False；MLP无BN，故不能称BN adaptation。code get_representations先经当前sana_in后固定encoder，与paper用f_enc原输入的写法有差异。[S1,S2,C2,C4]

### 归一化状态

训练集拟合StandardScaler，目标不重估；latent L2归一化；SANA LayerNorm有可训参数，无已读MLP BN running stats。cov/pinv在normal val初始化固定，不逐batch更新。[C1,C2,C4]

### 损失与反馈

selected hard/mod窗口自身MSE；hard条件score>阈值且离val-hard最近Mahalanobis平方<χ²_d的5%分位；mod score<阈值且近val-Q1Q3；无fault label梯度。论文Eq17输出加SANA而代码减SANA，单列差异。[S1,S2,C4,C5]

### 前向/反向/更新次数

每到达batch1次AE+input/outputSANA评分前向，FPM再额外当前encoder/SANA前向；每类缓存达到16各做S次含backbone传播的重建前向+backward+SGD step，最多2S步（S1/5），冻结backbone不省去传回input adapter的梯度传播。还须算val预处理、成对Mahalanobis和baseline整test前向。[C3,C4]

### 持续状态

SANA参数、SGD Nesterov momentum.9/weight_decay.0001、固定Rfp/Rmod/cov_inv/阈值、hard/mod缓存、计数器跨batch保留；无CANDI EMA教师（EMA gamma grid属于M2N2基线）。[S3,C4]

### 状态重置

每个缓存更新后清空其raw windows/计数；持续保留SANA/optimizer，未定义长流失败恢复或域边界reset；下一独立case新建adapter。固定threshold不适应。[S5,C4]

### 跳过/触发

某类累计<16则跳过该类更新；未选样本只参与预测。没有已实现崩溃恢复；作者列future extreme-shift recovery。[S3,S5,C4]

### 原方法还原伪代码

```text
# 还原官方MLP路径，显式保留与论文符号差异
load frozen normal-source AE
attach trainable SANA_in/out; initialize SGD momentum state
val_score,val_z ← normal validation forward; fit fixed covariance pseudoinverse
τ ← percentile(val_score,100-α); Rfp ← top α%; Rmod ← Q1..Q3 latent
hard_buf,mod_buf ← empty
for chronological batch X[B,10,D]:
    recon ← AE(X+SANA_in(X)) - SANA_out(AE_output) # paper Eq17 is plus
    scores ← mean squared residual; append scores for evaluation BEFORE update
    z ← encoder(X+SANA_in(X)), L2 normalize
    append selected hard/mod X by score and nearest Mahalanobis criteria
    for buffer in [hard_buf,mod_buf]:
        if size(buffer)>=16:
            repeat S steps: minimize MSE(recon(buffer),buffer) over SANA only
            clear buffer # optimizer momentum persists
# test labels used only reporting contamination/final metrics on this inspected path
```


## D. 评价与适用边界

### 划分单位与潜在泄漏

正常train/val按时间前80/后20，窗口各split内创建，无跨split窗口；但train/val邻接、test窗口重叠导致强相关，不应按独立点误差解释。官方window标签为any异常；SWaT测试label读取与test features首行截取不同，有潜在对齐索引需核。main配置train_ratio=1会复制test作val，但默认.8，不能把可选分支当已使用泄漏。[C1]

### 选模/早停/调参

normal val给固定FPR阈值/参考。附录grid lr[.001,.003,.01,.03,.1]、gate[0,.1,.5]、steps[1,5]，M2N2还有EMA grid；最终选择用何数据/目标指标/标签未交代，不能断言公平无标签选模。已读sh固定SMD1-8 lr.03 gate.5 steps1；不执行。[S3,C5,C6]

### 指标/随机种子/重复

主AUROC、AUPRC与val固定FPRα=.5/1/5%的F1；3seeds平均、附录std/t-test；200TSB-AD另报VUS-PR/VUS-ROC。官方get_results直接窗口label计算score metrics/F1，没有已读路径point-adjust；不把其与事件级F1等同。[S3–S5,C3]

### 资源预算边界

应包含源训练/normal val全量score与latent/cov_inv参考，完整baseline test前向、每batch预测+选样额外encoder前向、两类缓存多步优化、reference Mahalanobis距离、GPU上val输入/latent和raw缓存、SANA参数/optimizer。Table6报附加参数MB而非总适应FLOPs/latency，单A40；“<2%”特定Hard-only样本比，不是默认Hard+Mod总处理量或全部数据集统一值。[S3,S4,C3,C4]

### 可支持结论与外推边界

支持有洁净normal train/val、已选实体normality shift下的窗口异常检测；不证明无source reference的TTA、多类工业故障、多模态异步/丢失、严格原点一次访问或极端shift自恢复。Table3作者承认hard中约10%/25%为真实异常，不能将mining解释为保证正常。[S4,S5]

## 论文—代码与来源核对

官方论文p1明确GitHub链接；固定commit必要MLP/FPM/predict/loader/config路径已静态核查。未运行、未核查全部TimesNet/TSB-AD分支、未复现实验。

固定 commit：`28c9679e503832f59e351208cde63657fcb51cad（git ls-remote HEAD；所有raw URL固定此SHA）`。

实际获取/检查文件（范围详见下方证据位置，获取不等于全部逐行阅读）：

- README.md
- LICENSE（Modified MIT, non-commercial permission条款，非无条件标准MIT）
- main.py
- config.py
- datasets/build.py
- datasets/loader.py
- datasets/util.py
- models/build.py
- models/mlp/modeling_mlp.py
- models/optimizer.py
- tta/adapter.py
- tta/candi/adapter_candi.py
- predictor.py
- threshold.py
- utils/parser.py
- trainer.py（选模段）
- scripts/SMD_1-8/SMD_1-8_alpha_5.0.sh
- scripts/SWaT/SWaT_alpha_5.0.sh
- layers/Transformer_EncDec.py/SelfAttention_Family.py（已获取，未系统逐层核查）

仓库来源：
- https://github.com/kimanki/CANDI

差异与限制：

- paper Eq3写α-percentile，而code取100-α；结合文中top α%/smaller α stricter，可保留为符号定义差异，不照抄第5百分位为阈值。
- paper Eq17 output residual是+；code inference与loss均为减（可重参数化但不宣称实验等价）。
- paper FPM写f_enc(X)和consistent latent；code get_representations(X+current SANA_in(X))，reference构造后固定，target表示会随SANA改变。
- paper附录称clip0.5；config有该flag，但所读CANDI adapt未调用clip_grad_norm_，不能只因config存在就称代码实施。
- paper说source Adam .001；固定commit config默认.0001，是否外部覆盖待核。
- 完整程序预读source train/val与全test baseline/labels；主适配loop未见未来数据进入更新，不能同时宣称程序严格source-free/只访问test一次。
- 默认TTA ratio路径test_labels仅已读selection污染计数；可选best_f1阈值会用目标标签，运行配置与调参流程须隔离说明。
- 默认SWaT读取test_labels未与test_df.iloc[1:]完全同样截行，潜在索引对齐需原数据/作者核对，未运行故障复现。

## 证据定位

- **[S1] 论文明确说明**：时序train/val/test定义、window重建score、normal validation参考、Mahalanobis FPM。  
  位置：PDF3–4 Problem Formulation/FPM Eqs1–8
- **[S2] 论文明确说明**：input/output SANA、variable temporal conv/attention/gate，backbone frozen，selected MSE。  
  位置：PDF4–5 SANA Eqs9–18 Fig3
- **[S3] 论文明确说明**：normal last20%val、L10/batch256/downsample5；1/5steps grid、SGD momentum/clip、min16缓存、A40/3seeds。  
  位置：PDF5–6 Experimental Setup；PDF11 Additional Implementation Details；PDF12 Table7
- **[S4] 论文明确说明**：51/38变量、五SMD选择、Table3hard/mod样本成本、异常污染10%/25%。  
  位置：PDF5 Datasets；PDF7 Table3；PDF10 Dataset Characteristics Table5
- **[S5] 论文明确说明**：200TSB-AD、VUS、正常train假设、固定阈值/无极端恢复局限。  
  位置：PDF13–15 Tables10/11、Limitations and Future Work
- **[C1] 代码已证实**：raw CSV/XLSX/pkl、分割/标准化、[B,L,D]float32、any-label窗口、顺序loader、SWaTmedian5。  
  位置：code/kimanki_CANDI@28c9679e503832f59e351208cde63657fcb51cad/datasets/build.py:TSDataset:42–107、SMDSegLoader:107–129、SWaTSegLoader:132–195；datasets/loader.py:6–36；datasets/util.py:4–15；utils/parser.py:45–54
- **[C2] 代码已证实**：MLP[B,L,C]reshape/score/normalized latent；输入SANA参与representation；SANA架构和LayerNorm。  
  位置：code/kimanki_CANDI/models/mlp/modeling_mlp.py:22–82；tta/candi/adapter_candi.py:15–104；config.py:27–32、124–140
- **[C3] 代码已证实**：先读source train/val和整test baseline/labels；主TTA循环score先记录再adapt；直接窗口metrics。  
  位置：code/kimanki_CANDI/predictor.py:Predictor.predict:34–80；get_results:141–167
- **[C4] 代码已证实**：冻结AE、val raw+latent/cov、两类buffer独立S步，optimizer持久，test label只用于选样异常计数（已读路径）。  
  位置：code/kimanki_CANDI/tta/candi/adapter_candi.py:CANDIAdapter.__init__:106–161、get_samples_to_adapt:164–244、adapt:247–285、MLPAdapter.calculate_loss:299–309
- **[C5] 代码已证实**：阈值100-α，best_f1可选test-label分支，TTA强制ratio；paper Eq17+而code减。  
  位置：code/kimanki_CANDI/threshold.py:_init_threshold:26–40；predictor.py:55–64；models/mlp/modeling_mlp.py:43–46；tta/candi/adapter_candi.py:306–308
- **[C6] 代码已证实**：config默认source LR.0001/steps1，sh指定SMD1-8 lr.03 gate.5；trainer按validation指标选源checkpoint，调参选择标准仍未知。  
  位置：code/kimanki_CANDI/config.py:89–97、104–110；scripts/SMD_1-8/SMD_1-8_alpha_5.0.sh:1；trainer.py:50–76、249–252
- **[I1] 推断**：两个独立cache均触发时一次到达2S次optimizer steps；stride1重叠意味着原点多次出现；冻结参数仍需反向到input SANA。  
  位置：据C1/C2/C4静态逻辑推导；未运行模型/计时

## 待核问题

- 超参数grid最后以什么数据/标签/指标选模型，三seed是否各重调？
- source/validation runtime访问是否部署允许，是否可仅提供固定reference充分统计？不能未经研究改方法。
- 确认窗口label与逐时点score对应、SWaT标签/median下采样对齐，以及F1是否窗口或点级。
- 解释论文与官方代码α分位、输出符号、输入SANA对latent、clip和source LR差异。
- 取得完整stream预算（reference规模/距离矩阵、缓存/重复steps、两次test scoring）和未知shift极端场景证据。

本轮没有运行训练脚本、模型前向或统计实验；文件/行号均指本轮保存的静态快照。
