# IND-D08 — DiagConTA: Continual Test-Time Domain Adaptation for Industrial Fault Diagnosis Under Dynamic Working Conditions

作者：Bojian Chen; Jingde Li; Qi Li; Jinchuan Qian; Xinmin Zhang; Changqing Shen; Zhihuan Song  
题录：IEEE Transactions on Industrial Informatics / 2026；DOI `10.1109/tii.2026.3691586`；文件版本 `publisher`。
来源：https://ieeexplore.ieee.org/document/11538045/

本地 PDF：`D:\Research\zjh-TTA-Learning\papers\topic_survey_batch01_20261019\library\P01_dynamic_multimodal_balance\R108_2026_DiagConTA_Continual_Test_Time_Domain_Adaptation_for_Industrial_Fault_Diagnosis_Under_Dynamic_Working_Conditions.pdf`  
SHA256：`d03e06dafb0a897ef94c0d3c0ad9175a21f08949d5fbb98bb327ff4df3600ca7`

**阅读状态：partial（定向阅读；不等同全文精读）。**
重读12页正文，重点§III–IV/PDF4–11、§V/PDF11–12；核对FFT输入、Top-k域级访问、SR/PGCA、阶段后准确率矩阵与选模描述。未取得SI；候选PHMT仓库仅静态检查，方法与最终论文的对应未确认。
实际页码（PDF页，从1起）：1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12。
附录范围：SI未取得，未读Algorithm S.1、Tables S.1/S.3–S.5及额外数据集/ResNet32结果。

## 入选理由与研究问题

READING_GUIDE第6组的直接工业CTTA锚点，已有正文阅读；本轮要核实域级访问、原型/恢复状态与遗忘评价，明确其与严格单遍在线流的差异。

- Q001：工况域阶段与边界未知流能否直接比较
- Q001：无源/无历史目标原始数据时保留什么状态
- Q001：抗遗忘与当前工况适应如何分别评价

前期阅读范围（保留原记录）：沿用旧记录已读正文12页；本轮只重看原英文PDF p1–2、6–9，未读补充材料。；本轮补记目标/核心/条件/协议字段，依据原英文PDF pp.1–2、6–9；既有docs/03_reading_notes.md与本轮filtered_mainline_industrial.json。

证据标记：论文明确说明 / 代码已证实（静态，不是运行验证）/ 推断 / 未核实。候选代码关系与官方代码状态分别记录。

## A. 任务与输入输出

### 预测任务

闭集多类别故障分类；源/目标共享C类。是域增量式CTTA，而非类别增量。论文把test-time domain adaptation定义为全域多epoch适配，见[ D1,D2 ]。

### 原始数据/物理量

四个轴承诊断库SDUST/iFLYTEK/PU Real/PU Artificial及一个行星齿轮箱WT；正文称时域振动信号经FFT。每库传感器物理通道、采样率、段长/重叠及类别详表在未取得SI；不据同名公开库猜测。[D2,D6]

### 模态

正文没有成对多模态联合输入/模态融合机制；5个数据集是独立案例，不等于5个模态。iFLYTEK候选代码注释为声音信号，但未确认对应最终实现。[D6,C1]

### 样本单位

一段信号的1024维频域向量再重排32×32；原时域段具体取样及1024频点是否单边谱未在已读正文说明。候选dataloader把FFT绝对值整段reshape。[D6,C1]

### 模型输入类型

实数FFT幅值图；32×32仅计算排列，不是工业相机图像。

### 模型输入 shape

论文明确每例32×32；批/通道轴未在正文列明。候选PHMT代码reshape为[B,1,32,32]（候选代码事实，不直接当成最终论文配置）。[D6,C1]

### 模型输出

原型内积logits、softmax分类分布z、argmax故障类别；中间特征h∈R^m作L2归一化，C个单位原型。[D2,D3]

### 输出 shape

每例logits/概率[C]；批[B,C]为按公式推断；中间[B,m]、原型[C,m]，m正文未说明。[D2]

### 源/目标/工况

一个有标签工况源域+T个无标签目标工况域；SDUST选6个不同转速且交替负载，iFLYTEK选5个不同转速；人工排列多种域序，清晰阶段边界。[D2,D6]

### 可用信息权限

源样本/标签仅预训练可用；适配只访问完整当前目标域、无当前目标标签、无源/过去目标原始数据；保留上一阶段模型和类别原型。阶段后离线评价访问各域及真标签；此评价权限不能移入适配。[D2,D5,D6]


## B. 数据流

### 实际处理链

信号文件→分域/采样（SI未核）→FFT1024向量→32×32→当前域全部样本前向生成Top-k集合/类中心/kNN伪标签→按mini-batch最小化联合损失→每梯度步SR→当前域多epoch完成→评价所有域→保存本阶段模型供下一域。[D3–D6]

### 批次与配对

正文batch128，完整域Top-k依赖所有实例，不是只看当前batch；域内是否shuffle正文未说明。候选PHMT trainloader shuffle=True（同数据集testloader shuffle=False），默认batch64与文不同。[D6,C1,C2]

### 到达顺序/时间相关

数据来自工况数据集，但连续场景由不同工况人工交替排列；并非原始物理采集时间顺序的边界未知流。[D6,D8]

### 域切换

域边界已知；每域独立训练阶段，最后模型接续到下一阶段；无新类别引入。[D2,D6]

### 重复访问

每目标域40 epoch；Top-k预算随epoch从平均每类样本数的30%升至60%，同域反复访问。[D3,D6]

### 缓存/历史访问

只保留上一模型/原型，不回放旧目标原始样本；当前域允许全集访问和伪标签生成。[D2,D4,D5]

### 预测、更新、评价先后

全域适配后评价该阶段模型在全部域的准确率矩阵R；不报告严格逐到达样本的prequential误差。候选代码还每epoch目标标签选best，尚未确认属于最终实现。[D6,C3]

### 未来/全目标集访问

Top-k/类中心/多epoch在当前域所有样本上计算；相对严格时间流可访问同域后续样本。阶段后测试全部域也包含未适配域，但论文称仅评价；是否影响选模需与候选代码差异核查。[D3,D6,C3]

### 具体流转示例

示意：S0监督预训练→一次性持有S1工况全部样本，在S1跑40 epoch并生成Top-k/kNN伪标签；每batch更新后10%参数位置恢复上一阶段值→完成S1后测S0…S5→进入S2。示意域名和样本路径用于解释，不是新增实验。


## C. 模型更新机制

### 源模型训练

源域交叉熵+αPCL（α=1），单位球特征/原型，PCL拉近类原型并排斥异类实例与原型；此源训练变化属于方法成本。[D2,D3,D6]

### 测试初始化

第1目标域从源模型开始；后续域从上一阶段结束模型初始化并固定其副本/旧原型作约束。[D2,D4,D5]

### 更新参数

正文整体θ和当前原型通过目标联合loss梯度调整，PGCA称当前原型向旧原型靠拢；精确参数子集/SI配置未核实。不能根据SHOT祖先推断其冻结分类器。[D4,D5]

### 冻结参数

上一阶段模型/原型为固定参照；源样本与旧目标样本不可访问。候选ours_simple仅backbone optimizer更新，不等于最终论文声明。[D4,C4]

### 归一化状态

特征和原型L2单位归一化为论文明确；ResNet内部BN运行统计/仿射及SR是否含buffer正文未说明。候选训练调用train()，SR只weight/bias，需确认最终版本。[D2,C4]

### 损失与反馈

βCE(kNN伪标签)+Lent+Ldiv+γPGCA；β=.3、γ=.1、τ=.07；Ldiv鼓励目标边际多样性；Top-k不是使用真目标标签，r_k按N/C设预算并不等于真实类平衡。[D3–D5,D7]

### 前向/反向/更新次数

每epoch需当前域特征/预测用于Top-k与kNN；每训练batch一次联合loss反传后SR，精确额外前向次数/伪标签刷新频率需SI/最终代码核对。40 epoch而非每到达1步；无论文EMA教师。[D3–D6]

### 持续状态

保留上一域θ和C个原型；当前θ/原型、当前域伪标签与Top-k/kNN集合、优化器状态。无原始历史回放；是否跨域保留SGD动量正文未说明；候选代码每域新建optimizer。[D2,D4,C2]

### 状态重置

不逐batch/逐域恢复源模型；SR逐梯度步按Bernoulli(b=.1)恢复上一阶段θ，不是恢复源θ。域完成把当前变成下一域旧模型；候选优化器重建待确认。[D4,D6]

### 跳过/触发

没有基于检测器的跳过或崩溃恢复触发说明；Top-k只用于构造更可靠伪标签，不是只更新选中少数样本。[D3,D5]

### 原方法还原伪代码

```text
# 还原论文§III；伪标签刷新频率/参数子集等待SI
θ ← SupervisedTrain(source, CE + α PCL)
for known domain D_t in prescribed order:
    θ_old,p_old ← frozen copy(θ)
    for epoch=1..40:
        H,Z ← forward current domain D_t
        Q,Qprime,yhat ← TopKCentroidThenKNN(H,Z, r_k(epoch), k=8)
        for B in D_t:
            L ← .3 CE(B,yhat)+Lent(B)+Ldiv(B)+.1 PGCA(B,p_old)
            θprime ← gradient_step(θ,L)
            θ ← M*θ_old+(1-M)*θprime, M~Bernoulli(.1)
    evaluate θ on all domains for accuracy matrix R # labels evaluation only
# 不把阶段后评价改写成流中先预测后更新
```


## D. 评价与适用边界

### 划分单位与潜在泄漏

正文未给原始运行/机器级train-test隔离、窗口重叠；SI缺失。候选PHMT同Dataset同时作为train/test并按目标test标签选epoch，可能是transductive评价/目标标签选模；不能据此直接断言论文结果泄漏，须确认分支与最终配置。[D6,C2,C3]

### 选模/早停/调参

正文：SDUST domain scenario1、一个seed网格搜kNN k与恢复b，之后固定转到所有数据集/域序/10seeds。该validation setting标签和数据如何与最终测试隔离未说明；候选代码best目标accuracy与正文描述不一致需核查。[D6,D7,C3]

### 指标/随机种子/重复

A最终所有域平均准确率、平均A、AAD阶段对角适应、BWT过去域遗忘；十随机种子、多人工域序均值/标准差。平均A分母/聚合请以原式/最终实现核对，不从OCR抄错；类比例变动/极端不平衡仅局限讨论。[D6,D7]

### 资源预算边界

ResNet14，SGD momentum.9，LR .1→.001余弦40epoch/batch128；需包含PCL源训练、全域伪标签前向、centroid/kNN、旧模型/原型、每阶段全部域回测及网格搜索。未读SI/未实测延迟显存/FLOPs，不能以参数恢复无importance估计断言总成本低。[D3–D7]

### 可支持结论与外推边界

支持五个选定工况库、已知边界、完整域多遍适配下的适应与保留权衡；不能外推至边界未知单遍、模态失配/异步/丢失、真实类别增量或标签先验剧变。作者§V明确stagewise prototype对boundary-free在线可能不适合。[D8]

## 论文—代码与来源核对

候选仓库部分静态核查；未确认最终论文官方实现/分支，不能标官方复现完成。

固定 commit：`48541657ba8a68e1d8c7dc22c3278cdfd92d3128（git ls-remote HEAD）`。

实际获取/检查文件（范围详见下方证据位置，获取不等于全部逐行阅读）：

- main.py
- dataloader_domain.py
- trainer/trainer.py
- utils/set.py
- trainer/ours_simple.py
- trainer/ours.py
- trainer/source_train.py（仅已定位/提取部分）
- utils/eval_metric.py（已获取，未作为结论依据）
- loss_function.py（已获取，未系统检查）

仓库来源：
- https://github.com/Bojian-Chen/PHMT；旧库另链DiaConTA，本轮网页未交付，不冒充已读。

差异与限制：

- 代码候选无README/论文引用/许可证，无法确认与DiagConTA最终版严格对应。
- ours_simple每epoch目标标签accuracy选best；论文仅描述单validation scenario选超参数。
- 候选源/目标同Dataset train/test，当前域zscore使用整域统计。
- 候选main batch64/iFLYTEK64 vs正文统一128。
- 候选ours_simple仅step backbone，论文PGCA叙述当前原型梯度调整；对应分支/参数冻结需核。

## 证据定位

- **[D1] 论文明确说明**：区分test-time domain(全集多epoch)、batch、online；本文采用前者的连续域阶段。  
  位置：PDF3 §II-D；PDF4 §II-E/III-A；PDF11–12 §V
- **[D2] 论文明确说明**：共享C类、阶段当前域权限、特征/原型/输出定义。  
  位置：PDF4 §III-A/B，Eq1
- **[D3] 论文明确说明**：PCL源训练；全当前域Top-k→中心→再次Top-k→kNN；预算30%–60%；CE+MMI。  
  位置：PDF5–6 §III-B/C，Eqs2–16
- **[D4] 论文明确说明**：SR每梯度更新后恢复上一域参数，旧原型固定/当前原型PGCA调整。  
  位置：PDF7 §III-D，Eqs17–20
- **[D5] 论文明确说明**：总目标.3CE+MMI+.1PGCA、当前域数据和旧模型/原型。  
  位置：PDF7 §III-E Eq21；PDF4 §III-A
- **[D6] 论文明确说明**：五库、人工域序、阶段后全域矩阵、FFT1024→32×32、128batch/40epoch/SGD、10seeds。  
  位置：PDF8–9 §IV-A–E
- **[D7] 论文明确说明**：SDUST单scenario单seed选k和b，后固定转移；极不平衡Top-k预算局限。  
  位置：PDF9 §IV-E；PDF11 §IV-H/I
- **[D8] 论文明确说明**：作者承认清晰边界、多阶段，不是逐渐漂移在线流；PGCA需要stagewise prototypes。  
  位置：PDF11–12 §V
- **[C1] 代码已证实**：候选PHMT：MAT的data/label、FFT绝对值、当前域整体zscore、[B,1,32,32]；仓库与论文最终配置未确认。  
  位置：code/Bojian-Chen_PHMT@48541657ba8a68e1d8c7dc22c3278cdfd92d3128/dataloader_domain.py:13–55；main.py:37–38
- **[C2] 代码已证实**：候选PHMT train/test共享同Dataset；train shuffle；每session构造新optimizer。  
  位置：code/Bojian-Chen_PHMT/utils/set.py:set_dataset:53–62、set_optimizer:67–106；trainer/trainer.py:54–64
- **[C3] 代码已证实**：候选ours_simple每epoch使用目标真标签accuracy选best；该分支与论文最终版本关系待核。  
  位置：code/Bojian-Chen_PHMT/trainer/ours_simple.py:340–366；trainer/trainer.py:155–176
- **[C4] 代码已证实**：候选ours_simple保存旧模型/原型、Top-k每epoch，反传后仅backbone optimizer.step，classifier有梯度但未step；SR触及weight/bias；不据此替代论文PGCA机制。  
  位置：code/Bojian-Chen_PHMT/trainer/ours_simple.py:177–218、237–326

## 待核问题

- 取得SI核查每类样本、设备/运行级划分、窗口重叠、各域样本量与确切序列。
- 确认官方最终代码仓库、commit与配置，解释候选best目标标签、同Dataset和原型更新差异。
- 验证正文选k/b的validation是否与最终SDUST测试隔离。
- 核实BN统计、SGD动量跨域重置与Top-k刷新频率；不能从一般SHOT经验补造。

本轮没有运行训练脚本、模型前向或统计实验；文件/行号均指本轮保存的静态快照。
