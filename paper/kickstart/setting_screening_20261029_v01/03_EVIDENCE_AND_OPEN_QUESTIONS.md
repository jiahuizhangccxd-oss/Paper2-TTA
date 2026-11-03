# 文献证据与未核实问题

使用既有15张partial卡片及本轮追加页节，不将静态代码判断当复现实验。M02仍待映射补充。区别一律是潜在区别待核，未做穷尽新颖性检索。

|键|等级|支持判断|实际位置|入口/范围|
|---|---|---|---|---|
|BoTTA/S14|论文明确说明|端设备RaspberryPi4B8GB与NVIDIAJetsonOrin；§9/Fig11报峰值memory及CPU/GPU utilization。v2没有完整energy/latency测量定义、计时边界或重复统计协议。|PDF p6 §4.1.5；p12 §9/Fig11|../../refs/directed_reading_20261029/cards/BoTTA.md；上一轮partial卡片；非复现实验|
|BoTTA/S2|论文明确说明|设源/目标固定类集C(Ds)=C(Dt)，仅研究input covariate shift；ΔT是设备可随机访问的有限无标签适配子集，Dt是完整目标范围。不是新类增量。|PDF p3–4 §2.3/Table1；p5 §4.1.1|../../refs/directed_reading_20261029/cards/BoTTA.md；上一轮partial卡片；非复现实验|
|BoTTA/S6|论文明确说明|periodic adaptation：设备缓冲目标样本，按资源可用性与buffer大小决定下一次适配；适配后模型冻结供forthcoming samples预测；本研究将适配与冻结评估分离，不是逐个batch适应同时评价。|PDF p2 Fig1；p6 §4.2.4|../../refs/directed_reading_20261029/cards/BoTTA.md；上一轮partial卡片；非复现实验|
|CoTTA/C2|论文明确说明|污染序列、40天气域回访和统计口径|PDF pp.6–8（7206–7208），§4.1–4.5，Tables2–6|../../refs/directed_reading_20261029/cards/CoTTA.md；上一轮partial卡片；非复现实验|
|CoTTA/C3|代码已证实|35次前向、批平均anchor置信、logits平均、EMA后恢复、返回旧teacher输出|code/CoTTA/cifar/cotta.py:forward_and_adapt L95–126, softmax_entropy L129–132, configure_model L171–187, reset L84–91|../../refs/directed_reading_20261029/cards/CoTTA.md；上一轮partial卡片；非复现实验|
|CoTTA/C4|代码已证实|域reset/数组转换/评分及配置|code/CoTTA/cifar/cifar10c.py:evaluate L38–57；cifar/robustbench/data.py:load_corruptions_cifar L181–236；robustbench/utils.py:clean_accuracy L210–229；code/CoTTA/cifar/cfgs/cifar10/cotta.yaml L1–34|../../refs/directed_reading_20261029/cards/CoTTA.md；上一轮partial卡片；非复现实验|
|Compute_eval/S1|论文明确说明|评估图像分类TTA在固定速率目标数据流下的有效性；提出评价协议而非新模型。假设基础模型实时推理速度与流一致，慢适应只能适应部分batch。|PDF p3–4 §3.1/§3.2，RTTA1–2；p4–5 §4|../../refs/directed_reading_20261029/cards/Compute_eval.md；上一轮partial卡片；非复现实验|
|Compute_eval/S12|代码已证实|delayed_eval_online以delay计数，delay0调用适配器并额外调用model.model计base time，delay设max(0,ceil(time_tta/time_base*eta)-1)。忙时不适配、只当前model.model前向，delay减一；每个batch标签仅在num_correct比较。|code/Compute_eval/utils/online_eval.py:delayed_eval_online L8–41|../../refs/directed_reading_20261029/cards/Compute_eval.md；上一轮partial卡片；非复现实验|
|Compute_eval/S19|代码已证实|普通分支计时cuda同步且图像已在device，计时不包括dataloader/传输；MEMO专用分支无cuda同步、接受单图dataset，single_model通过kwargs忽略，忙时仍base预测。不能声称两分支单模型/计时口径完全一致。|code/Compute_eval/utils/online_eval.py L8–19/24–31；delayed_eval_online_memo L44–74|../../refs/directed_reading_20261029/cards/Compute_eval.md；上一轮partial卡片；非复现实验|
|Compute_eval/S2|论文明确说明|C(g)是流速与适配速度的向上取整比值，每个可适应batch根据实际耗时在线计算；eta缩放流速。忙于适配时仍由最近适应模型预测其他batch。|PDF p4 §3.2/Online computation；p5 §4；p7 §4.3；Fig2|../../refs/directed_reading_20261029/cards/Compute_eval.md；上一轮partial卡片；非复现实验|
|Compute_eval/S3|论文明确说明|主设置实质允许并行部署适配器和当前模型。附录C专门研究单模型情形，忙时随机分类只是其严格特例，不是主协议。|PDF p3 Fig2；p15 Appendix C；p16 Table10|../../refs/directed_reading_20261029/cards/Compute_eval.md；上一轮partial卡片；非复现实验|
|EM04/REG|已有题录/partial阅读记录|已有直接多模态开放集TTA近邻；本轮未新读其完整协议，不据此推断其是否支持CTTA。|docs/literature_20261029/LITERATURE.md L1909–1927；既有范围已核对前两页身份，读取摘要、方法与关键评价段落：§2–3.3/PDF3–5；§4.1/PDF5–6。未完成全文精读、全部附录或代码审查。|../../refs/directed_reading_20261029/RECENT_100_current_view.csv；既有记录级证据，不是本轮新精读|
|EM05/C1|代码已证实|冗余实际实现/adapter/skip/KL方向/输出为step前|code/he4cs__DASP/methods/dasp.py:11–22,35–60,72–166；models/cav_mae.py:566–592,724–743|../../refs/directed_reading_20261029/cards/EM05.md；上一轮partial卡片；非复现实验|
|EM05/C2|代码已证实|steps1、重置model+optimizer、评分logits、配置协议|code/he4cs__DASP/methods/base.py:13–55,114–130；test_time.py:18–102；utils/eval_utils.py:10–33；conf.py:20,67–70；cfgs/ks50_c/dasp.yaml:6–73|../../refs/directed_reading_20261029/cards/EM05.md；上一轮partial卡片；非复现实验|
|EM05/S2|论文明确说明|冗余/biased集合/稳定可塑adapter/冻结与KL/损失|PDF4–5 §3.2–3.3；Eq1–11；Fig4|../../refs/directed_reading_20261029/cards/EM05.md；上一轮partial卡片；非复现实验|
|EM05/S3|论文明确说明|episodic每域reset、continual/interleaved、batch/Adam/δ/系数|PDF6–8 §4.1–4.3；Tables1–7|../../refs/directed_reading_20261029/cards/EM05.md；上一轮partial卡片；非复现实验|
|EP10/RC11|论文明确说明|任务定义为source模型、无源样本、目标样本按序到达且处理后不可访问；先以当前模型生成/评价预测，再无标签适应。不是历史raw replay|p3 §3.1；p18 Algorithm1（paper顺序，未代码核验）|sources/RECURRENCE_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|EP10/RC12|论文明确说明|用预测集中度及累积EMA触发/选择性重置，保存source权重、参数与Fisher的CMA/EMA积累，重置时保留/恢复历史知识；不是每域从零开始|p3–5 §3.3–3.5；p18 Algorithm1|sources/RECURRENCE_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|EP10/RC13|论文明确说明|IN-C取4种最高级污染、每种5K图，整个固定序列20次、合计400K；IN-D109也循环4域20次。这是固定benchmark循环，不是20次独立原始采集；CCC/CIN-C另为不同长流|p5 §4.1；p19 AppendixB|sources/RECURRENCE_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|EP10/RC14|论文明确说明＋待核|超参数用CCC-Hard某holdout的5%选择后跨数据集用；困难污染/域根据source accuracy筛选。这里的标签/验证权限属于benchmark/选模条件，不能静默视为工业全无标签部署选模。是否用标签做holdout调参的完整过程本轮未读源码确认|p5–6 §4.1；p19 B|sources/RECURRENCE_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|EP28/RC01|论文明确说明|Recurring TTA重复访问D个分布K次；主实验K=20。CIFAR/ImageNet腐蚀分类、DomainNet固定类别；用Dirichlet构造类别相关batch，不是工业新采集记录序列|p3 §3.1；p7 §5.2|sources/RECURRENCE_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|EP28/RC03|论文明确说明|需每类源分布特征均值/对角协方差。可以预先随模型提供；论文实际遵循另一方式：取无标签源分布样本，用源模型伪标签估计，默认用100%源validation/test集合|p6 §4 Eq6；p23–24 E.4|sources/RECURRENCE_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|EP28/RC04|论文明确说明|采用mean-teacher、running feature统计、源模型锚点及类别平衡memory。memory是64张历史目标图像；论文讨论未来可换为特征，说明当前不是仅参数/统计缓存|p6 §4；p23 E.3；p22 Algorithm1输入|sources/RECURRENCE_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|EP28/RC05|推断/仍待核|主实验是同一视觉benchmark环境循环，未给独立新工业run回访证据。不能把K=20视为20次独立采集；每轮图像是否同index重放/重排，以及loader内采样变化需源码，此处未核|p7 §5.2+p20 D.3；未读源码|sources/RECURRENCE_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|EP35/RC06|论文明确说明|区分Recurring CSC（结构顺序回访）、CDC（动态变化回访）、CCC（渐变）。目标域数训练时未知；分类20轮，ACDC分割四天气重复10轮|p3 §3.1；p7 §5|sources/RECURRENCE_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|EP35/RC07|论文明确说明|用冻结ImageNet预训练VGG19的batch style特征做在线域聚类；源域style均值初始化质心，源style距离分位定阈值。实际Table10/H用2000 source examples，不是只给权重即可原样初始化|p5 §4.1；p29相关文字；p35 Table10、p36 H开头|sources/RECURRENCE_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|EP35/RC08|论文明确说明|保留style向量reservoir、动态质心及域专属可训练参数池；只更新选中模型，再按软assignment形成预测参数。只存可训练参数而非完整模型，仍有多模型状态容量，Kmax=16/M=1024|p5–6 §4.1–4.2；p35 Table10|sources/RECURRENCE_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|EP35/RC10|推断/仍待核|20轮视觉benchmark及10轮ACDC重复不是独立工业新run回访的证据；未从这些页确认每visit原图index、采样/重排及分割帧是否相同。没有代码核查，不填成已证实“严格同图重播”或“每轮新样本”|p7 §5及未核代码边界|sources/RECURRENCE_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|EP68/S2|论文明确说明|S-ACC使用源验证标签；C-ACC通常使用有标签ImageNet-C选择，在ImageNet-C任务时改用CIFAR100-C；ENT、CON、SND不直接使用目标测试标签；ORACLE用全部目标标签、100-rnd用100个随机目标标签，MED是超参数运行的中位性能参照。|PDF p3 §3.1|../../refs/directed_reading_20261029/cards/EP68.md；上一轮partial卡片；非复现实验|
|EP68/S3|论文明确说明|每个候选超参数适应运行累积统计后再选择最终配置；S-ACC只在整段适应结束后计算以节约成本。|PDF p4 §4.3 Hyperparameter Selection|../../refs/directed_reading_20261029/cards/EP68.md；上一轮partial卡片；非复现实验|
|H01|原说明明确说明|数据对象为Spectra-Quest机械故障模拟实验台电机，6状态H/BF/BOW/BROKEN/MISAL/UNBAL；制造商预设故障，每台故障电机独立。|D:/数据集/Read me for details.pdf：PDF pp.1–2 §1/§2.1–2.2/Table1|sources/HUST_SCARA_EVIDENCE.md；不将六类当同一台电机的连续故障演化；每类独立个体使类与个体可能混杂，不能证明跨个体泛化。|
|H02|原说明明确说明|原数据包含TREA331加速度传感器的三通道振动及AWA14004声学；原txt五列为时间、三振动、声音。|D:/数据集/Read me for details.pdf：PDF pp.3–5 §2.3/§2.5|sources/HUST_SCARA_EVIDENCE.md；能确认振动/声学两个物理测量族；原说明正文未逐列写X/Y/Z轴顺序，其轴顺序来自项目登记，不能以4ch自行推导。|
|H03|原说明明确说明|四种离散转速5/10/20/30 Hz；采样25.6kHz，每次163840点即6.4秒；原始24txt=六状态乘四工况。|D:/数据集/Read me for details.pdf：PDF pp.4–5 Table2、§2.5/§3|sources/HUST_SCARA_EVIDENCE.md；这是定工况短记录，不是实际连续变速部署流；同文件列时间对齐是记录级配对证据，但采集硬件时钟/跨设备延迟精度未核。|
|H04|本地文件头已核查|四个*_data.npy均shape(480,2048,4)、dtype=float64、C-order；对应label shape(480,) float64。|D:/数据集/HUST_motor_2048/ 四个data/label NPY；本轮sources/HUST_SCARA_array_header_observations.json|sources/HUST_SCARA_EVIDENCE.md；只读header及各label前四项，没有运行分布统计、完整标签频次核查或模型。不能仅从shape断言每类80样本。|
|H05|项目记录明确说明＋代码静态核查|项目登记按每类每转速一个163840点record，以2048长度/2048步长切80个非重叠窗口；预处理代码data_slice确实用整步无重叠切片。|D:/github/MBGM/paper/experiments/data_protocol_audit.md:L26–28；D:/github/MBGM/paper/tex/main_revision_formal.tex:L360；D:/Research/zjh-数据预处理/generate_HUST_datasets.py:data_slice L49–72|sources/HUST_SCARA_EVIDENCE.md；本轮未取得24个原始txt作字节/窗口逆向比对；2048/25600=0.08秒为采样参数推断；同record非重叠不等于独立采集。|
|H06|项目记录明确说明＋代码静态核查|MBGM当前主入口把branch A设(0,2)即X/Z振动，B设(1,3)即Y振动+声学；计算分支不是纯两物理模态。|D:/github/MBGM/paper/tex/main_revision_formal.tex:L358–377；D:/github/MBGM/paper/experiments/data_protocol_audit.md:L13/L25；D:/github/MBGM/src/train_test.py:L1785–1786；MyDataset.py:HUSTDataset.__getitem__ L415–423|sources/HUST_SCARA_EVIDENCE.md；HUSTDataset类缺省fallback为(0,1)/(2,3)，主入口实际默认覆盖为(0,2)/(1,3)，必须绑定配置；按振动(0,1,2)/声学(3)构造新任务需显式登记，不视作原MBGM相同主干输入。|
|H08|代码静态核查＋项目登记|源工况与目标工况先隔离；源样本按类随机train/val，默认权重0.7/(0.7+0.2)；同class-speed record窗口可跨源train/val。|D:/github/MBGM/src/MyHelper.py:_stratified_train_val_indices L41–57, get_data_loaders L76–89；paper/experiments/data_protocol_audit.md:L32–35/L46–52；formal.tex:L387|sources/HUST_SCARA_EVIDENCE.md；现有source random-window验证不是record-isolated；新Setting不能直接继承为完全独立选模证据。若源条件仅一个且每类仅一原记录，缺独立同条件验证记录；可讨论留出另一源条件或额外记录，但不在本轮执行。|
|IND-A02/A2-2|论文明确说明|源期DANN/GRL，源稳定条件/故障类别有标签；部署M_off按每条件每类随机保留原始有标签源样本，M_on初始从M_off选，再存在线高置信伪标签，FIFO最大1024，联合memory回放。|PDF pp2–3 §II.B–C Eqs2–8；p4 §III.B|sources/INDUSTRIAL_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|IND-A02/A2-3|论文明确说明|当前模型先产生样本伪标签，过滤后入在线memory；从M_off∪M_on抽batch回放更新；实验每次online update30 epochs、offline50epochs；5次独立试验。|PDF p3 §II.C；p4 §III.B|sources/INDUSTRIAL_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|IND-A02/A2-4|论文明确说明|采集台为异步电机/变负载系统；原文列三轴振动、三相电流、torque和key-phase八通道同步采集，12.8kHz；送模型为6维raw信号、1024窗/stride64、batch128×6144。|PDF pp3–4 §III.A/B|sources/INDUSTRIAL_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|IND-A02/A2-5|论文明确说明|离线15/40Nm，在线20→30→15→40Nm；前两者未见工况、后两者已见源工况用于遗忘评价。每稳态序列用30/50/70%三个故障引入位置：之前healthy、之后fault。|PDF p4 §III.B|sources/INDUSTRIAL_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|IND-A03/A3-1|论文明确说明|固定K故障类别分类，源期带标签/工况索引稳定条件；线上无真实故障标签，也无显式工况信息；block流包含未见transitional conditions。|PDF p2 §II.A|sources/INDUSTRIAL_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|IND-A03/A3-2|论文明确说明|源期DANN建立特征空间；M_off保存按类别的source anchor原始样本，初始及每N_f步使用当前encoder重新投影原型。|PDF p2 §II.B Eq2；p3 §II.C Eq10|sources/INDUSTRIAL_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|IND-A03/A3-4|论文明确说明|实际模型输入是电机侧和齿轮箱轴侧两组三轴振动，6通道1024点展开6144维；12.8kHz、窗口stride16。|PDF p3 §III.A–B；p4 §III.C|sources/INDUSTRIAL_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|IND-A03/A3-5|论文明确说明|ScenarioI在线1000rpm下20Nm稳态→20到15Nm过渡→15Nm稳态；ScenarioII 20Nm下2000rpm稳态→2000到1500rpm过渡→1500rpm稳态。使用最初10%窗口offline，剩90%稳态+所有transition构造online流。|PDF p4 TableI/§III.B|sources/INDUSTRIAL_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|IND-A03/A3-6|论文明确说明|目标流约25%引入故障、50%恢复healthy、75%再次引入故障，以模拟故障间歇发生/复发；报告cumulative accuracy。|PDF p4 §III.B/D；另浏览p5 Figure3/TableII|sources/INDUSTRIAL_NEAREST_FOLLOWUP.md；本轮追加定向页节，仍partial；非官方代码核查或实验复现|
|IND-D08/D1|论文明确说明|区分test-time domain(全集多epoch)、batch、online；本文采用前者的连续域阶段。|PDF3 §II-D；PDF4 §II-E/III-A；PDF11–12 §V|../../refs/directed_reading_20261029/cards/IND-D08.md；上一轮partial卡片；非复现实验|
|IND-D08/D2|论文明确说明|共享C类、阶段当前域权限、特征/原型/输出定义。|PDF4 §III-A/B，Eq1|../../refs/directed_reading_20261029/cards/IND-D08.md；上一轮partial卡片；非复现实验|
|IND-D08/D6|论文明确说明|五库、人工域序、阶段后全域矩阵、FFT1024→32×32、128batch/40epoch/SGD、10seeds。|PDF8–9 §IV-A–E|../../refs/directed_reading_20261029/cards/IND-D08.md；上一轮partial卡片；非复现实验|
|IND-D08/D8|论文明确说明|作者承认清晰边界、多阶段，不是逐渐漂移在线流；PGCA需要stagewise prototypes。|PDF11–12 §V|../../refs/directed_reading_20261029/cards/IND-D08.md；上一轮partial卡片；非复现实验|
|IND-D21/N1|论文明确说明|六库/七任务、各域条件、balanced变换、UdS加速度与位置。|PDF5–6 §3.1 Table2|../../refs/directed_reading_20261029/cards/IND-D21.md；上一轮partial卡片；非复现实验|
|IND-D21/N2|论文明确说明|HP-ConvNet/Bayesian搜索，AutoFESC逐sensor特征与选择分类搜索空间。|PDF6–8 §3.2.1–3.2.2 Figs1/2 Table3|../../refs/directed_reading_20261029/cards/IND-D21.md；上一轮partial卡片；非复现实验|
|IND-D21/N3|论文明确说明|late fusion、N×mSK、zscore/PCA2/kNN5、仅正常边界、每域独立single-shot。|PDF8–10 §3.2.3 Fig3；p9已渲染核对|../../refs/directed_reading_20261029/cards/IND-D21.md；上一轮partial卡片；非复现实验|
|IND-D21/N5|论文明确说明|70%target作adaptation、abnormal subsample平衡、10iterations；accuracy与后AUROC/FPR95任务不同。|PDF10 §4；PDF11–12 Fig4 Tables4/5|../../refs/directed_reading_20261029/cards/IND-D21.md；上一轮partial卡片；非复现实验|
|IND-D21/N6|论文明确说明|当前single-source、normal/abnormal特征重叠局限、continual列future；PCA2风险。|PDF12–13 §§5–6；PDF15–16 AppendixA图A1/A2（已视觉检查）|../../refs/directed_reading_20261029/cards/IND-D21.md；上一轮partial卡片；非复现实验|
|IND02/T1|论文明确说明|已知健康source和少量健康target；无fault训练；control与measurement角色。|PDF14–17 §§3.1–3.3|../../refs/directed_reading_20261029/cards/IND02.md；上一轮partial卡片；非复现实验|
|IND02/T2|论文明确说明|AE输入[x,w]输出measurement；h主要w；AE冻结、MSE训练h、testAdaBN。|PDF18–20 §4.1–4.2 Algorithm1|../../refs/directed_reading_20261029/cards/IND02.md；上一轮partial卡片；非复现实验|
|IND02/T4|论文明确说明|实际两流设施、表中过程量、1Hz/人为故障、2500和500正常target校准及逐case测试。|PDF24–30 §5.2 Tables1/2；PDF35–37/39 §5.3 Tables5/6|../../refs/directed_reading_20261029/cards/IND02.md；上一轮partial卡片；非复现实验|
|IND02/T7|论文明确说明|显著shift触发再训练、自动α与更复杂残差时序分析只是未来方向。|PDF43–45 §6|../../refs/directed_reading_20261029/cards/IND02.md；上一轮partial卡片；非复现实验|
|K01|原论文/官方数据页明确|PMSM定子故障数据身份，Mendeley v5|Abstract/Specifications; official v5 title/DOI; HumanLab EstablishedDataset#2|sources/KAIST_EVIDENCE.md；本轮原文/静态代码/metadata的有限检查；不是实验|
|K02|原论文明确|一轴振动25.6kHz与三相电流100kHz，每条件120秒|Specifications/§2; official v5 Description|sources/KAIST_EVIDENCE.md；本轮原文/静态代码/metadata的有限检查；不是实验|
|K03|原论文明确|固定3000RPM与固定加载；不作多速多载数据|Value of Data; §3.1; Table2|sources/KAIST_EVIDENCE.md；本轮原文/静态代码/metadata的有限检查；不是实验|
|K04|用户条件及原论文；混杂结论推断|三功率各一台设备，功率/个体/结构参数混杂|§3.1/Table1; user condition|sources/KAIST_EVIDENCE.md；本轮原文/静态代码/metadata的有限检查；不是实验|
|K05|原论文声明；本地待核|作者声明同步；本地副本跨文件时间戳/公共触发未核|Value of Data末段; missing raw TDMS|sources/KAIST_EVIDENCE.md；本轮原文/静态代码/metadata的有限检查；不是实验|
|K07|代码静态核查|两原生采样率、1/3通道，normal/interturn/intercoil合三类|preprocess_pmsm.py:20–27,121–123|sources/KAIST_EVIDENCE.md；本轮原文/静态代码/metadata的有限检查；不是实验|
|K08|代码静态核查|按power/family/severity条件配对，不检查跨模态时间|preprocess_pmsm.py:57–85|sources/KAIST_EVIDENCE.md；本轮原文/静态代码/metadata的有限检查；不是实验|
|K09|代码静态核查|只检查单文件内通道长度/Fs/start一致|preprocess_pmsm.py:96–112|sources/KAIST_EVIDENCE.md；本轮原文/静态代码/metadata的有限检查；不是实验|
|K10|代码静态核查/数学换算|默认0.08s->2048振动点与8000电流点；必须同物理区间而非同点数|preprocess_pmsm.py:91–94,114–123,129–158,184–186|sources/KAIST_EVIDENCE.md；本轮原文/静态代码/metadata的有限检查；不是实验|
|K12|元数据已读|6 smoke manifest均16record且1窗/record；1000W3份NPY header确认|receipts/headers below|sources/KAIST_EVIDENCE.md；本轮原文/静态代码/metadata的有限检查；不是实验|
|K13|未核实|完整原始副本、独立重复run、正常两family文件是否副本、下载版本hash未核|E:/电机数据集 unavailable; article file lists not repeat-session design|sources/KAIST_EVIDENCE.md；本轮原文/静态代码/metadata的有限检查；不是实验|
|K14|拟定协议|可构造缺失/噪声/类比例/设备序，不能当自然发生|conditioned on actual raw access and pairing verification|sources/KAIST_EVIDENCE.md；本轮原文/静态代码/metadata的有限检查；不是实验|
|K15|原论文明确及任务拟定|三类固定空间可定义；severity注入非真实时间退化|§3.2/Table2; local LABELS|sources/KAIST_EVIDENCE.md；本轮原文/静态代码/metadata的有限检查；不是实验|
|M02/C3|代码已证实|新域新seed重建模型/Adam、shuffle、一遍与评分|code/chenmc1996__Uni-Modal-Distribution-Shift/run_tsa.py:85–181；dataloader.py预处理/中间帧/返回fbank,image|../../refs/directed_reading_20261029/cards/M02.md；上一轮partial卡片；代码结论仅静态检查；M02待映射补充|
|M02/S1|论文明确说明|单模态边缘变化/条件标签不变、架构|PDF3 §3.1–3.2|../../refs/directed_reading_20261029/cards/M02.md；上一轮partial卡片；代码结论仅静态检查；M02待映射补充|
|M02/S3|论文明确说明|数据/source权限/5seeds/算时|PDF5–7 §4.1–4.2；Tables1–4|../../refs/directed_reading_20261029/cards/M02.md；上一轮partial卡片；代码结论仅静态检查；M02待映射补充|
|M03/C2|代码已证实|每域新源模型/optimizer、shuffle、一遍及update后评价|code/zrguo__SuMi/main.py:143–159；train.py:11–38,41–76；initiate/train_model|../../refs/directed_reading_20261029/cards/M03.md；上一轮partial卡片；非复现实验|
|M03/C3|代码已证实|张量shape/单帧选择/音频预处理/默认类别与统计|code/zrguo__SuMi/main.py:29–55,99–138；dataloader.py:103–125,166–229,274–319；models/cav_mae.py forward_eval|../../refs/directed_reading_20261029/cards/M03.md；上一轮partial卡片；非复现实验|
|M03/S1|论文明确说明|任务/源目标权限/weak与strong OOD定义|PDF4 §3.1|../../refs/directed_reading_20261029/cards/M03.md；上一轮partial卡片；非复现实验|
|M03/S3|论文明确说明|数据、优化器、阈值、batch、5seeds、single/mixed-domain实验|PDF7–9 §4.1–4.2；Tables1–4；Figs4–6|../../refs/directed_reading_20261029/cards/M03.md；上一轮partial卡片；非复现实验|
|M03/S5|论文明确说明|数据单位、零缺失、IQR插值、类别平衡、附录任务扩展|PDF14–18 Appendix A/B/C.1–C.3|../../refs/directed_reading_20261029/cards/M03.md；上一轮partial卡片；非复现实验|
|M05/C1|代码已证实|tar读取/shuffle/metadata视图/配对与缺失/预处理|code/meryusha__midl_tta/datasets/dataset_builders.py:106–140,199–340；build_dataset_inference/custom_video_imu_decoder；common/transforms.py:143–180|../../refs/directed_reading_20261029/cards/M05.md；上一轮partial卡片；非复现实验|
|M05/C2|代码已证实|LN更新/固定预测表/SGD/MI与KL方向/评分logits|code/meryusha__midl_tta/lightning_module.py:808–867,870–892,933–991,997–1059；tta_lightning_model|../../refs/directed_reading_20261029/cards/M05.md；上一轮partial卡片；非复现实验|
|M05/C3|代码已证实|完整子集适应保存末态后评缺失子集、batch3/3视图、source预测预计算|code/meryusha__midl_tta/scripts/inference/tta_epic/tta_inference_epic.sh:58–125；README.md:38–85；configs/finetune/EPIC/default.yaml:63–79；configs/finetune/default.yaml:123–150|../../refs/directed_reading_20261029/cards/M05.md；上一轮partial卡片；非复现实验|
|M05/S1|论文明确说明|输入m/P/任务/zero padding/源模型权限|PDF3–4 §3.1|../../refs/directed_reading_20261029/cards/M05.md；上一轮partial卡片；非复现实验|
|M05/S2|论文明确说明|严格预测后更新、当前样本近似、完整模态更新、MI+KL|PDF4–5 §3.2/§4；Eq1–2；PDF14 Appendix A|../../refs/directed_reading_20261029/cards/M05.md；上一轮partial卡片；非复现实验|
|M05/S3|论文明确说明|数据/类别/官方划分/缺失率/MBT|PDF6 §5.1|../../refs/directed_reading_20261029/cards/M05.md；上一轮partial卡片；非复现实验|
|M05/S4|论文明确说明|LTA/Ego4D额外权限、LN-only/grid search/SGD/5 seeds|PDF7–8 §5.3–5.4；PDF14 B.1；PDF15 B.3|../../refs/directed_reading_20261029/cards/M05.md；上一轮partial卡片；非复现实验|
|NMM01/S1|论文明确说明|任务/source-free/一次forward/unknown boundary/disjoint/相同类先验及模型tokens|PDF4–5 §3|../../refs/directed_reading_20261029/cards/NMM01.md；上一轮partial卡片；非复现实验|
|NMM01/S4|论文明确说明|每task完整testset/B32/Adam/τ/结果顺序/source forgetting/buffer ablations|PDF11–15 §5.1–5.2；Tables1–3；Figs5–9|../../refs/directed_reading_20261029/cards/NMM01.md；上一轮partial卡片；非复现实验|
|NOTE/N1|论文明确说明|IABN统计纠偏、PBRS与适配频率/推理顺序|PDF pp.3–6，§2/§3.1–3.3，Eq1–6，Algorithm1|../../refs/directed_reading_20261029/cards/NOTE.md；上一轮partial卡片；非复现实验|
|NOTE/N2|论文明确说明|源IABN训练、人工/真实流、数据权限和种子|PDF pp.6–10，§4/§4.1/§6，Tables1–3；p14 checklist|../../refs/directed_reading_20261029/cards/NOTE.md；上一轮partial卡片；非复现实验|
|NOTE/N3|代码已证实|PL前向、评价第二前向、64触发、memory重用且仅熵更新|code/NOTE/learner/note.py:NOTE.__init__ L15–49, train_online L52–134；learner/dnn.py:evaluation_online L381–468|../../refs/directed_reading_20261029/cards/NOTE.md；上一轮partial卡片；非复现实验|
|NOTE/N4|代码已证实|全目标预加载、真类造Dirichlet、尾部丢弃与checkpoint初始化|code/NOTE/learner/dnn.py:__init__ L22–115, target_data_processing L118–225；tta.sh L126–146逐TGT启动|../../refs/directed_reading_20261029/cards/NOTE.md；上一轮partial卡片；非复现实验|
|SC01|原说明明确说明|机器人J3轴丝杠4状态：正常、缺10个滚珠、花键螺母卡滞、螺旋螺母卡滞；六电通道同时采集：速度反馈、电流反馈、U/V/W相反馈电流、d轴反馈电流。|D:/数据集/SCARA机器人多模态数据说明.pdf：PDF p1 §1.1|sources/HUST_SCARA_EVIDENCE.md；不能把每个电通道当独立物理模态；六电通道内部同时采集不自动证明电-振跨设备硬同步。|
|SC02|原说明明确说明|0/3/6/9kg四负载，另有2500/3000/3500/4000r/min最大转速；有限电采样为1024点、1/1.6/8kHz，1与1.6kHz上升沿触发；500Hz连续电采样每工况>2min。|D:/数据集/SCARA机器人多模态数据说明.pdf：PDF pp.1–2 §1.1–1.2/Table1|sources/HUST_SCARA_EVIDENCE.md；MBGM目前processed子集为4000r、1.6kHz，不能把原说明所有采集设置都当已在本地processed库可用；1.6kHz仅4000r能覆盖完整运动周期。|
|SC03|原说明明确说明|原说明有12根丝杠/16个健康状态样本、四批，正常丝杠可去滚珠后作为Ball；表2提供物理丝杠编号；振动每工况重复采两次，文件名含编号/负载/转速/次数。|D:/数据集/SCARA机器人多模态数据说明.pdf：PDF pp.2–4 §1.3/Table2、§2末段|sources/HUST_SCARA_EVIDENCE.md；不能以class/load命名替代物理丝杠ID；同一正常丝杠与缺滚珠故障若跨训练/测试需考虑个体关联。此处证明原设计有重复记录，不证明全部记录/配对map当前可访问。|
|SC04|原说明明确说明|振动有相同名义负载/转速，但独立设备，采样1.6/3.2/6.4/12.8/25.6/51.2kHz；每次20或30完整周期加一个余量周期。|D:/数据集/SCARA机器人多模态数据说明.pdf：PDF pp.3–4 §2/Table3|sources/HUST_SCARA_EVIDENCE.md；说明没有电采集触发与振动起点共时的配对表、时钟误差或逐样本映射；工况一致、文件等长或采样率相同都不足证明同一物理时间窗。|
|SC05|本地文件头已核查|现可见processed路径仅第1批/4000r/1600Hz_elc，四负载data均(200,1024,9) float64、C-order；label(200,) float64。|D:/数据集/机器人数据集/SCARA_datasets/electrical_vibration_1600Hz_vib/第1批/4000r/1600Hz_elc/ 四个data/label；本轮sources/HUST_SCARA_array_header_observations.json|sources/HUST_SCARA_EVIDENCE.md；仅header与label前4项。Npy有9列不能自行证明9个传感器、同步或raw文件对应；未跑采样分布统计。|
|SC06|项目记录明确说明＋代码静态核查|当前MBGM每stored acquisition为样本，选1–5五电流通道与6–7两振动通道，0/8不用；getitem返回float [5,1024]与[2,1024]（由header+切片静态推断）。|D:/github/MBGM/src/MyDataset.py:SCARADataset L63–70/L145–159；paper/experiments/data_protocol_audit.md:L20–28；formal.tex:L362–389|sources/HUST_SCARA_EVIDENCE.md；电列0为speed来自登记，8未知；两振动的安装轴/单位/物理来源仍未取得。当前npy样本绑定是stored bundle，不等于已核实电-振同步。|
|SC07|项目记录明确说明|每1024点样本被登记为独立采集而非共享长record滑窗，原说明也给独立触发有限采样。|D:/github/MBGM/paper/experiments/data_protocol_audit.md:L26–28/L47；D:/数据集/SCARA机器人多模态数据说明.pdf：PDF p2 §1.2|sources/HUST_SCARA_EVIDENCE.md；独立采集不构成连续部署时间；processed样本序号/物理丝杠/原csv/振动片段映射与实际时间戳未随npy保留，本轮未核可逆映射。|
|SC08|代码静态核查|SCARA按文件名kg分source/target；source random class-stratified train/val；test loader shuffle=False；target标签与load元数据均由Dataset返回。|D:/github/MBGM/src/MyDataset.py:SCARADataset L73–107/L145–159；src/MyHelper.py:L76–89/L137–148|sources/HUST_SCARA_EVIDENCE.md；shuffle=False只保持构造后的数组顺序，不能证明真实时间顺序；若拟定无标签/未知边界流，需隔离这些元数据，不能直接把现有DG/UDA训练器当TTA实现。|
|TS-T09/C3|代码已证实|先读source train/val和整test baseline/labels；主TTA循环score先记录再adapt；直接窗口metrics。|code/kimanki_CANDI/predictor.py:Predictor.predict:34–80；get_results:141–167|../../refs/directed_reading_20261029/cards/TS-T09.md；上一轮partial卡片；非复现实验|
|TS-T09/C4|代码已证实|冻结AE、val raw+latent/cov、两类buffer独立S步，optimizer持久，test label只用于选样异常计数（已读路径）。|code/kimanki_CANDI/tta/candi/adapter_candi.py:CANDIAdapter.__init__:106–161、get_samples_to_adapt:164–244、adapt:247–285、MLPAdapter.calculate_loss:299–309|../../refs/directed_reading_20261029/cards/TS-T09.md；上一轮partial卡片；非复现实验|
|TS-T09/S1|论文明确说明|时序train/val/test定义、window重建score、normal validation参考、Mahalanobis FPM。|PDF3–4 Problem Formulation/FPM Eqs1–8|../../refs/directed_reading_20261029/cards/TS-T09.md；上一轮partial卡片；非复现实验|
|TS-T09/S3|论文明确说明|normal last20%val、L10/batch256/downsample5；1/5steps grid、SGD momentum/clip、min16缓存、A40/3seeds。|PDF5–6 Experimental Setup；PDF11 Additional Implementation Details；PDF12 Table7|../../refs/directed_reading_20261029/cards/TS-T09.md；上一轮partial卡片；非复现实验|
|TS-T09/S4|论文明确说明|51/38变量、五SMD选择、Table3hard/mod样本成本、异常污染10%/25%。|PDF5 Datasets；PDF7 Table3；PDF10 Dataset Characteristics Table5|../../refs/directed_reading_20261029/cards/TS-T09.md；上一轮partial卡片；非复现实验|
|X01|代码静态核查|当前encoder输入为[B,C,T]；默认per_sample按当前样本每通道时间轴中心化/标准化，另支持source_fitted/none。|D:/github/MBGM/src/MaskModel.py:MBGM1DEncoder.normalize_input L103–134；src/train_test.py:L1732–1739|sources/HUST_SCARA_EVIDENCE.md；新任务不能笼统声称模型从不访问源统计；需固定模式。窗口内全时域标准化用完整当前窗，若输出要求早于窗结束则不满足该时限。源期幅值标准化也可能改变人工幅值噪声/质量定义，未实验验证。|
|X03|代码静态核查＋实际运行待核|load_data默认norm=False返回原信号；norm=True对整条record按通道fit StandardScaler后才切窗。主程序默认False，当前NPY是否确由该参数生成没有运行命令/原始比对证据。|D:/Research/zjh-数据预处理/generate_HUST_datasets.py:load_data L12–46；main L77–90、99–103|sources/NORMALIZATION_FOLLOWUP.md；若采用norm=True的全record预处理，目标流会预用同record后续统计；这里只是条件性权限风险，不断言现NPY已经泄漏。需核生成参数，或只使用源固定/当前窗可观测的预处理。|

## 优先未决项（不阻塞其他候选）

- 文献区别：IND-A02/IND-A03已覆盖工业无标签在线/过渡工况、重遇源工况与故障复发；EP10/EP28/EP35已研究重置/回访。EM04直接多模态开放集。不能以15卡样本有限宣称宽泛问题空白。本轮追加页节见sources两个FOLLOWUP。
- S02：自然类×工况模态价值变化仍未测；不能由通道shape或人工加噪声证明。HUST故障类-个体混杂、SCARA配对/运动相位是竞争解释。
- S03：缺失/恢复段必须只给当前可见模态，原模型完整模态预计算、先处理完整子流均是额外权限。真实掉线与明示mask代理分开。
- S05：HUST严格独立新run回访C；SCARA成对独立repeat B；若关键run无法确认就暂缓，不换成同record代理后仍声称同Setting。
- S06：先验改变、局部类暂缺和仅顺序相关不同；故障引入/恢复已有直接工业近邻。需固定类别/来源、有限不重复样本池且不给适应器真实先验。
- 选模：原MBGM同record随机源验证、目标整池UDA或目标标签日志不能自动继承为本轮盲测权限；无目标test标签的选模需要独立源开发材料。
- 数据：SCARA电—振共同物理时间/丝杠ID、KAIST完整TDMS/共同起点/0%正常副本、HUST24txt映射分别检查，不将所有待核变为全轮启动门槛。
- 泛化：本次三个台架不证明自然故障发生率、长期现场轨迹或独立功率效应；结果必须按实际验证范围限缩。
- 文献全文待办：M10/EM02/R01/R02仍缺；EM03仅七作者v2首页身份核对。它们可能收缩候选区别，不能当已排除的相关研究。

## 证据等级的使用

“论文明确说明”是指定版本原文；“代码已证实”仅是指定commit的静态行为；“推断”是由shape/索引/采样信息推导，未实测；“待核实”不补造成事实。数据原说明、项目记录和NPY header另分层。潜在重叠/泄漏只列风险，不在无原始逐窗映射/运行证据时定罪。
