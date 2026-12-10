# 论文—代码差异与待核问题

差异不自动判定作者错误或数据泄漏。论文、代码、推断的适用范围见对应证据卡；代码从公开固定提交静态阅读，无结果复现。PHMT若未确认与DiagConTA关系，全部仅称候选代码，不强加给论文。


## DOC001 — Tent: Fully Test-Time Adaptation by Entropy Minimization

代码状态：已静态检查官方示例的适应/重置/评价入口；外部RobustBench loader/accuracy未逐文件核对；无运行。

commit：e9e926a668d85244c66a6d5c006efbd2b82e83e8

- DOC001-论文-01 / 论文—代码/内部差异：论文CIFAR B=128，解释示例B=200；README明确例子不保证论文复现，不能统一为同一配置。

- DOC001-论文-02 / 论文—代码/内部差异：论文控制shuffle，示例调用loader的False参数需结合外部v0.1确认；本轮标未核实。

- DOC001-论文-03 / 论文—代码/内部差异：当前100表partial与早期Tent完整精读历史口径不同，保留出处并在本轮阅读ledger说明。

- DOC001-待核-01 / 待核问题：外部RobustBench v0.1实际tensor变换与评分实现未随本轮静态追读。

- DOC001-待核-02 / 待核问题：若用作后续CTTA对照，必须明确是否取消评价域reset并重新统一协议；本轮不修改或运行。


证据入口：[对应卡片](cards/DOC001.md)；逐判断的页节/代码函数行号见该卡证据表。

## EP68 — Realistic Evaluation of Test-Time Adaptation: Unsupervised Model Selection

代码状态：已静态检查官方当前commit部分文件；未运行、未安装、未前向。

commit：69501de496fcbed478e8bd61895750278f0daa55

- EP68-论文-01 / 论文—代码/内部差异：正式PDF题名与仓库README引用题名措辞不同；关系由作者、会议、About标题及论文任务确认，未改题录。[S11]

- EP68-论文-02 / 论文—代码/内部差异：100-rnd代码分配可超100且按batch首样本抽样；未核实实际论文结果所用提交/配置与当前一致。[S21]

- EP68-论文-03 / 论文—代码/内部差异：SND论文说feature-space grouping，代码对batch output/logits算邻域熵；整目标集SND不应混同。[S20]

- EP68-论文-04 / 论文—代码/内部差异：Tent返回更新前输出，而CON增强侧在更新后；论文未明确此差别。[S17]

- EP68-论文-05 / 论文—代码/内部差异：正文CAT的SND与附录Table2 ENT有内部不一致；不能据此静默决定一种事实。[S23]

- EP68-论文-06 / 论文—代码/内部差异：DataLoader drop_last与accuracy全dataset分母不匹配时需检查；尚未运行不宣称误差量。[S22]

- EP68-论文-07 / 论文—代码/内部差异：根LICENSE请求404；conf.py有MIT历史声明，整仓库许可证不由此推定。

- EP68-待核-01 / 待核问题：需复核作者发布时commit/完整job与超参汇总脚本，核实100-label预算及候选共享抽样。

- EP68-待核-02 / 待核问题：需补检查CIFAR底层数据构造、完整source/target split以及ImageNet-C取全部还是RobustBench5000样本。

- EP68-待核-03 / 待核问题：需逐法读SAR/EATA/AdaContrast/RMT/MEMO/LAME forward/reset与source preprocessing；当前Tent结论不得扩展。

- EP68-待核-04 / 待核问题：需作者澄清CAT表述/指标方向及Table4是否包含所有surrogate/source开销。

- EP68-待核-05 / 待核问题：未运行任何实验；静态识别的潜在尾部计数问题尚无影响测量。


证据入口：[对应卡片](cards/EP68.md)；逐判断的页节/代码函数行号见该卡证据表。

## Compute_eval — Evaluation of Test-Time Adaptation Under Computational Time Constraints

代码状态：已静态检查官方作者repo当前commit部分文件；未执行/安装/前向。

commit：8e21fad470f6bc4cd9a55cf52e3e0adb6f78bc65

- Compute_eval-论文-01 / 论文—代码/内部差异：论文脚注仓库连字符链接404；真实作者仓库下划线可用，README仍旧标题及2023 citation，明确ICML2024并匹配arxiv/结果，记录而不改正式题录。[S9]

- Compute_eval-论文-02 / 论文—代码/内部差异：论文p5列C=k时跳i+1..i+k，与代码C−1和p4每k次一次不一致。[S20]

- Compute_eval-论文-03 / 论文—代码/内部差异：README all_ordered称Fig3顺序，但代码从gaussian起而Fig3从brightness起；需实际配置定位。[S14]

- Compute_eval-论文-04 / 论文—代码/内部差异：exp_type参数未用于main reset，跨域delay重置但method不重置；不能当所有episodic配置已复现。[S13]

- Compute_eval-论文-05 / 论文—代码/内部差异：Tent适配branch返回pre-update缓存输出，CoTTA adapt/skip用teacher/student，论文抽象没有明确这些输出时刻。[S15,S17]

- Compute_eval-论文-06 / 论文—代码/内部差异：MEMO专用计时无cuda同步、single_model参数被kwargs忽略，和普通分支不同。[S19]

- Compute_eval-论文-07 / 论文—代码/内部差异：main只torch.seed，Python random corruption-order不由该seed确保；论文3seed结果无法只由默认main验证。[S14]

- Compute_eval-待核-01 / 待核问题：待复核论文发布提交/所有命令，尤其Fig3排序、episodic reset、跨域timer可用性是否与当前代码相同。

- Compute_eval-待核-02 / 待核问题：需要逐法核查EATA/TTAC源访问与memory、MEMO/DDA时间分支、RoTTA PTTA附加实验实现。

- Compute_eval-待核-03 / 待核问题：尚未读models/resnets及R mask具体值，输出维度为接口推断，不能称运行shape。

- Compute_eval-待核-04 / 待核问题：需要澄清并发两个模型是否共享硬件，g忙时模型版本的可见性与实际预测截止时间；当前代码是串行模拟。

- Compute_eval-待核-05 / 待核问题：等wall-clock仍不等能耗/内存；未来比较需说明计时包含初始化、源预计算及额外base forward何种成本，当前文献不完整覆盖。


证据入口：[对应卡片](cards/Compute_eval.md)；逐判断的页节/代码函数行号见该卡证据表。

## BoTTA — BoTTA: Benchmarking On-device Test Time Adaptation

代码状态：未核验源码；只有官方代码声明和2026-10-29 API404记录。不能写代码已证实。

commit：未取得

- BoTTA-论文-01 / 论文—代码/内部差异：正式版与本地v2预印本不同：只将v2的两图像dataset/memory-utilization视作已读内容；正式新增材料需要正式PDF。[S1,S22]

- BoTTA-论文-02 / 论文—代码/内部差异：源码无法读取，因此没有论文—代码一致性结论；不因有GitHub URL就标代码验证完成。[S16]

- BoTTA-待核-01 / 待核问题：需要正式SenSys2026 PDF，逐节对照预印本变化（UCI-HAR/计时能耗与结论范围），不替换旧PDF或静默合并证据。

- BoTTA-待核-02 / 待核问题：官方仓库当前404，需要可合法访问的公开版本或作者归档；获得后核SHA再静态读dataset/forward/adapt/reset/evaluate。

- BoTTA-待核-03 / 待核问题：适配ΔT实际epoch/每batchsteps/顺序、跨周期复用缓存与reset状态未说明。

- BoTTA-待核-04 / 待核问题：冻结evaluation的BN buffers与method-specificmemory如何save/load未说明。

- BoTTA-待核-05 / 待核问题：需要类覆盖固定样本总数的证据以拆开类数和样本量；本文现设计同时变化，不能宣布独立效应。

- BoTTA-待核-06 / 待核问题：Dt与ΔT重叠，需要独立未来held-out样本/带时钟流才能讨论真实在线部署的目标泛化；本文不直接提供这种协议。


证据入口：[对应卡片](cards/BoTTA.md)；逐判断的页节/代码函数行号见该卡证据表。

## CoTTA — Continual Test-Time Domain Adaptation

代码状态：官方CIFAR核心、loader、evaluation和config已静态核查；ImageNet/segmentation未核。

commit：c212a204b32be4005092e4323105a24a29ad2952

- CoTTA-论文-01 / 论文—代码/内部差异：论文Eq3在概率预测上平均；静态CIFAR代码先平均logits再softmax，非一般等价。

- CoTTA-论文-02 / 论文—代码/内部差异：论文按输入置信叙述选择增强，代码以batch平均confidence比较阈值。

- CoTTA-论文-03 / 论文—代码/内部差异：代码无条件先算32增强，故即使返回standard_ema仍支付35次前向；论文条件增强节省不可直接用于该快照预算。

- CoTTA-待核-01 / 待核问题：补充材料的AP选择/超参数监督来源未核；不能自动称无标签选模。

- CoTTA-待核-02 / 待核问题：分割前处理、内部logit shape及多尺度flip次数需实际代码；本轮未核。

- CoTTA-待核-03 / 待核问题：源权重anchor与snapshot占用要计入资源，即使没有source samples。


证据入口：[对应卡片](cards/CoTTA.md)；逐判断的页节/代码函数行号见该卡证据表。

## NOTE — NOTE: Robust Continual Test-time Adaptation Against Temporal Correlation

代码状态：官方视觉NOTE/IABN/PBRS/预加载/评价/配置已静态核查；没有HARTH/ExtraSensory/KITTI实现核验。

commit：a714a2a2a9406903ba787b0bc240a95dd0342de5

- NOTE-论文-01 / 论文—代码/内部差异：正文single-forward inference对推理概念成立，但默认实现PBRS伪标签和evaluation各forward一次；总部署计费不可只算一遍。

- NOTE-论文-02 / 论文—代码/内部差异：论文continual命名不可推导15腐蚀无reset；官方tta.sh逐域main重载source。

- NOTE-论文-03 / 论文—代码/内部差异：实际预加载完整目标/按update_every_x裁尾不是物理流式O(memory64)总内存；算法与评测脚手架资源分开。

- NOTE-论文-04 / 论文—代码/内部差异：本地论文引用Appendix A但14页文件没有该附录；HAR窗口与KITTI任务/指标待补。

- NOTE-论文-05 / 论文—代码/内部差异：算法不需部署源样本，但官方runner main.py仍构建source loader。不能仅凭算法定义声称当前脚本不访问源数据文件；已读adapt loss未使用源样本。

- NOTE-待核-01 / 待核问题：合法补充Appendix A及真实传感数据实现以确认窗口长度、采样率、标签/时间切分。

- NOTE-待核-02 / 待核问题：论文§4.1 KITTI object detection与Table2 classification error之间的任务映射待核实。

- NOTE-待核-03 / 待核问题：默认代码保留true labels供benchmark与日志，已读更新路径只用无标签feats；不得据全数据结构含标签直接声称监督适配。


证据入口：[对应卡片](cards/NOTE.md)；逐判断的页节/代码函数行号见该卡证据表。

## M03 — Smoothing the Shift: Towards Stable Test-Time Adaptation under Complex Multimodal Noises

代码状态：静态代码已读取；未执行、未导入、未安装。只对所列文件/范围负责。

commit：d0c08a855c4401e5b6a820bbd772852eaa78f40e

- M03-论文-01 / 论文—代码/内部差异：论文Eq6的KL方向为unimodal||mixture，而代码F.kl_div(log_unimodal, mixture)实现mixture||unimodal。论文Eq4用单模态熵加和；代码75行除以(1+mu)，阈值标度不同。论文默认γu=e^-1；代码构造默认e/10，且train.py未传论文值。

- M03-论文-02 / 论文—代码/内部差异：论文weak OOD全程MIS、strong前半程；当前实现92行统一t<0.5*iters。

- M03-论文-03 / 论文—代码/内部差异：论文β=0.6/0.9；当前69行固定0.6，λ等默认与论文是否匹配未逐运行脚本确认；论文Alg1 quantile与附录B/代码min–max插值不是常规样本分位数估计，已保留其实际定义。

- M03-论文-04 / 论文—代码/内部差异：论文没有明确评分时序；代码使用更新后的同batch输出，且batch均值等权。

- M03-待核-01 / 待核问题：发布默认超参数与论文实验命令的对应关系；weak/strong模式是否另有未发布入口。

- M03-待核-02 / 待核问题：未知长度流如何设iter和t0；是否允许事先获知完整目标长度。

- M03-待核-03 / 待核问题：混合比例/严重度的样本具体生成与shuffle种子，当前仅检查论文描述与公开单域入口。

- M03-待核-04 / 待核问题：独立无标签选模、时间相关真实流、长期回访遗忘、峰值内存尚无本轮充分证据。


证据入口：[对应卡片](cards/M03.md)；逐判断的页节/代码函数行号见该卡证据表。

## M05 — Test-Time Adaptation for Combating Missing Modalities in Egocentric Videos

代码状态：静态代码已读取；未执行、未导入、未安装。只对所列文件/范围负责。

commit：49ecb07108a69c950c944507b6f71b496d8fcac0

- M05-论文-01 / 论文—代码/内部差异：论文严格交错到达→预测→仅完整样本更新；官方EPIC脚本58–125先has_video适应全部完整子流后用final checkpoint评no_video，不是相同因果协议。

- M05-论文-02 / 论文—代码/内部差异：论文KL写adapted||source；KLDivLoss(log adapted, source)实现source||adapted，不能静默合并。

- M05-论文-03 / 论文—代码/内部差异：论文SGD LR25×10^-4=0.0025；shell 0.00025，类又按TRAIN batch scaling/32阈值设置；运行最终LR未执行确认。

- M05-论文-04 / 论文—代码/内部差异：发布实现读预计算完整模态source预测表；该表的生成/内容/范围未获取，因此只确认文件依赖，未确认其对每个不可观测模态样本的访问权限。

- M05-论文-05 / 论文—代码/内部差异：论文5seed；README和示例脚本seed42，复现实验seed对应与预计算成本待核。

- M05-待核-01 / 待核问题：取得原始metadata CSV与source_prediction生成脚本，确认三个views、完整/缺失掩码和原始到达时刻。

- M05-待核-02 / 待核问题：发表主结果是否由当前公开双阶段shell得到；如有严格因果入口应另外核查。

- M05-待核-03 / 待核问题：超参数grid search具体数据/目标标签权限、最终LR与action联合评分实现待核。

- M05-待核-04 / 待核问题：永久缺失pAV=0不能从标准MiDl获得更新信号，暖启动表需要单独比较。


证据入口：[对应卡片](cards/M05.md)；逐判断的页节/代码函数行号见该卡证据表。

## NMM01 — Audio-Visual Continual Test-Time Adaptation without Forgetting

代码状态：未取得代码；2026-10-29 GitHub REST repository/commits/tree返回404。未声称检查过代码。 另已读取PDF1给出的官方项目页，HTML92行仍指向同一GitHub地址，未发现迁移入口。

commit：None

- NMM01-论文-01 / 论文—代码/内部差异：论文内部：PDF13称更大τ导致更大buffer，但§4.3规则是无距离<τ时才新增，按规则方向相反；未选一个当统一事实。

- NMM01-论文-02 / 论文—代码/内部差异：论文内部：PDF14将15×样本数称updates，与batch32/同页约439batches per task不一致。

- NMM01-论文-03 / 论文—代码/内部差异：论文PDF8初次buffer tuple的audio统计上标2与t=1叙述不一致，疑排印，待核。

- NMM01-待核-01 / 待核问题：仓库404：官方code、config、commit和实现不可核；optimizer moments检索/重置、评分前后、shuffle与边界待核。

- NMM01-待核-02 / 待核问题：确认任务disjoint意指domain不重复而非基础视频互斥；benchmark每域复用完整testset必须明确。

- NMM01-待核-03 / 待核问题：τ消融文字方向、更新计数/缺失随机种子/超参数选模权限待核。

- NMM01-待核-04 / 待核问题：有限snapshot真实总显存与延迟、反向预算、所有旧目标域遗忘尚缺充分证据。


证据入口：[对应卡片](cards/NMM01.md)；逐判断的页节/代码函数行号见该卡证据表。

## EM05 — Decoupling Stability and Plasticity for Multi-Modal Test-Time Adaptation

代码状态：静态代码已读取；未执行、未导入、未安装。只对所列文件/范围负责。

commit：f43db39556d9bf14e96b83ea783bb41194a6e97b

- EM05-论文-01 / 论文—代码/内部差异：论文Eq1–2中心化协方差平方均值；代码35–60联合std过滤后使用未中心化L2列归一化Gram的offdiag RMS，多了filter/平方根且缺center。

- EM05-论文-02 / 论文—代码/内部差异：论文G为空仍有unbiased stable路径；代码100–101直接skip所有优化。

- EM05-论文-03 / 论文—代码/内部差异：论文KL(adapted||source)；代码103–107的PyTorch KLDiv实现source||adapted。

- EM05-论文-04 / 论文—代码/内部差异：论文域级episodic不能等同base.py可选每batch MODEL.EPISODIC；默认False，reset_each_shift另控制每域reset。

- EM05-论文-05 / 论文—代码/内部差异：DataLoader shuffle=False但loader构建前random.shuffle(samples)，无法据前者声称时间顺序。

- EM05-待核-01 / 待核问题：作者稿与正式版/补充的差异未逐字对照，仍用本地author_manuscript范围说明。

- EM05-待核-02 / 待核问题：论文诊断公式、KL方向、G为空skip与当前code是否版本变化，待作者/正式补充澄清。

- EM05-待核-03 / 待核问题：同步偏移或两模态相似冗余时的诊断有效性、真实工业漂移和unknown-length流证据不足。

- EM05-待核-04 / 待核问题：独立选模、随机重复/统计范围、全计算预算与source/old-target forgetting待核。


证据入口：[对应卡片](cards/EM05.md)；逐判断的页节/代码函数行号见该卡证据表。

## IND-D08 — DiagConTA: Continual Test-Time Domain Adaptation for Industrial Fault Diagnosis Under Dynamic Working Conditions

代码状态：候选仓库部分静态核查；未确认最终论文官方实现/分支，不能标官方复现完成。

commit：48541657ba8a68e1d8c7dc22c3278cdfd92d3128（git ls-remote HEAD）

- IND-D08-论文-01 / 论文—代码/内部差异：代码候选无README/论文引用/许可证，无法确认与DiagConTA最终版严格对应。

- IND-D08-论文-02 / 论文—代码/内部差异：ours_simple每epoch目标标签accuracy选best；论文仅描述单validation scenario选超参数。

- IND-D08-论文-03 / 论文—代码/内部差异：候选源/目标同Dataset train/test，当前域zscore使用整域统计。

- IND-D08-论文-04 / 论文—代码/内部差异：候选main batch64/iFLYTEK64 vs正文统一128。

- IND-D08-论文-05 / 论文—代码/内部差异：候选ours_simple仅step backbone，论文PGCA叙述当前原型梯度调整；对应分支/参数冻结需核。

- IND-D08-待核-01 / 待核问题：取得SI核查每类样本、设备/运行级划分、窗口重叠、各域样本量与确切序列。

- IND-D08-待核-02 / 待核问题：确认官方最终代码仓库、commit与配置，解释候选best目标标签、同Dataset和原型更新差异。

- IND-D08-待核-03 / 待核问题：验证正文选k/b的validation是否与最终SDUST测试隔离。

- IND-D08-待核-04 / 待核问题：核实BN统计、SGD动量跨域重置与Top-k刷新频率；不能从一般SHOT经验补造。


证据入口：[对应卡片](cards/IND-D08.md)；逐判断的页节/代码函数行号见该卡证据表。

## IND02 — TARD: Test-time domain adaptation for robust fault detection under evolving operating conditions

代码状态：无本地对应代码；公开检索未确认作者官方实现，不以第三方博客填补。

commit：未确认

- IND02-论文-01 / 论文—代码/内部差异：同一论文内部：§4.2称AE重建measurement、h输出纠正；§5.1写回原signal/control维度，需实际代码或作者确认。

- IND02-论文-02 / 论文—代码/内部差异：§4.2先有h以预测+control为输入一句，后文和Algorithm1仅control。

- IND02-论文-03 / 论文—代码/内部差异：Eq3 max与求和的文字/符号需作者解释，未擅自替换为标准mean+max。

- IND02-论文-04 / 论文—代码/内部差异：Eq4 si+q直接含未来；在线表述缺报警时间对齐/窗口l证据。

- IND02-待核-01 / 待核问题：获取正式PDF/官方源码及配置，澄清AE/h输入输出维度和Eq3。

- IND02-待核-02 / 待核问题：目标正常校准的选择单位/时序前缀、validation划分与alpha/l模型选择。

- IND02-待核-03 / 待核问题：online BN是否有污染、统计动量/重置，测试batch大小与因果/延迟评价。

- IND02-待核-04 / 待核问题：Table9计时硬件、是否含源/校准训练与全ensemble成本；主表重复数。


证据入口：[对应卡片](cards/IND02.md)；逐判断的页节/代码函数行号见该卡证据表。

## IND-D21 — Practical Test-Time Domain Adaptation for Industrial Condition Monitoring by Leveraging Normal-Class Data

代码状态：没有本地对应论文代码，公开检索未确认官方实现；未声称完成代码核验。

commit：未确认

- IND-D21-论文-01 / 论文—代码/内部差异：论文§3只normal类与§4写70%target加异常类平衡的范围待澄清。

- IND-D21-论文-02 / 论文—代码/内部差异：PDF11正文说FESC适配前average accuracy5%，Table5为57.0%；按表与Fig4对照仍需作者勘误，不采用5%作结论。

- IND-D21-待核-01 / 待核问题：正常类身份从何获得，70%target究竟仅normal或所有类划分，标签何时使用？

- IND-D21-待核-02 / 待核问题：PCA/Zscore只在normal calibration拟合还是用了完整目标集？

- IND-D21-待核-03 / 待核问题：逐传感器输入原始物理量、段长/采样率、对齐/缺失处理与多模型m具体配置。

- IND-D21-待核-04 / 待核问题：检测shift的阈值和延迟、每域边界储存/路由、原始采集级拆分与AutoML预算需代码/[47]。


证据入口：[对应卡片](cards/IND-D21.md)；逐判断的页节/代码函数行号见该卡证据表。

## TS-T09 — CANDI: Curated Test-Time Adaptation for Multivariate Time-Series Anomaly Detection Under Distribution Shift

代码状态：官方论文p1明确GitHub链接；固定commit必要MLP/FPM/predict/loader/config路径已静态核查。未运行、未核查全部TimesNet/TSB-AD分支、未复现实验。

commit：28c9679e503832f59e351208cde63657fcb51cad（git ls-remote HEAD；所有raw URL固定此SHA）

- TS-T09-论文-01 / 论文—代码/内部差异：paper Eq3写α-percentile，而code取100-α；结合文中top α%/smaller α stricter，可保留为符号定义差异，不照抄第5百分位为阈值。

- TS-T09-论文-02 / 论文—代码/内部差异：paper Eq17 output residual是+；code inference与loss均为减（可重参数化但不宣称实验等价）。

- TS-T09-论文-03 / 论文—代码/内部差异：paper FPM写f_enc(X)和consistent latent；code get_representations(X+current SANA_in(X))，reference构造后固定，target表示会随SANA改变。

- TS-T09-论文-04 / 论文—代码/内部差异：paper附录称clip0.5；config有该flag，但所读CANDI adapt未调用clip_grad_norm_，不能只因config存在就称代码实施。

- TS-T09-论文-05 / 论文—代码/内部差异：paper说source Adam .001；固定commit config默认.0001，是否外部覆盖待核。

- TS-T09-论文-06 / 论文—代码/内部差异：完整程序预读source train/val与全test baseline/labels；主适配loop未见未来数据进入更新，不能同时宣称程序严格source-free/只访问test一次。

- TS-T09-论文-07 / 论文—代码/内部差异：默认TTA ratio路径test_labels仅已读selection污染计数；可选best_f1阈值会用目标标签，运行配置与调参流程须隔离说明。

- TS-T09-论文-08 / 论文—代码/内部差异：默认SWaT读取test_labels未与test_df.iloc[1:]完全同样截行，潜在索引对齐需原数据/作者核对，未运行故障复现。

- TS-T09-待核-01 / 待核问题：超参数grid最后以什么数据/标签/指标选模型，三seed是否各重调？

- TS-T09-待核-02 / 待核问题：source/validation runtime访问是否部署允许，是否可仅提供固定reference充分统计？不能未经研究改方法。

- TS-T09-待核-03 / 待核问题：确认窗口label与逐时点score对应、SWaT标签/median下采样对齐，以及F1是否窗口或点级。

- TS-T09-待核-04 / 待核问题：解释论文与官方代码α分位、输出符号、输入SANA对latent、clip和source LR差异。

- TS-T09-待核-05 / 待核问题：取得完整stream预算（reference规模/距离矩阵、缓存/重复steps、两次test scoring）和未知shift极端场景证据。


证据入口：[对应卡片](cards/TS-T09.md)；逐判断的页节/代码函数行号见该卡证据表。

## M02 — Test-Time Selective Adaptation for Uni-Modal Distribution Shift in Multi-Modal Data

代码状态：静态代码已读取；未执行、未导入、未安装。只对所列文件/范围负责。

commit：af7d4e7547465d18f121a45e23a6ab0b715dce1a

- M02-论文-01 / 论文—代码/内部差异：论文§3.5 traverse选最confident预测；TSA.py160–162直接两组logits相加。

- M02-论文-02 / 论文—代码/内部差异：论文Eq8里w(v)乘original，但紧接文字称w(v)≈1更接近adapted，方向自相矛盾；代码393–394明确audio=selection*original+(1-selection)*adapted、video反向。保留公式/文字差异。

- M02-论文-03 / 论文—代码/内部差异：论文未明确最终评分前后；代码完成Adam后traverse评分，且batch accuracy等权平均。

- M02-论文-04 / 论文—代码/内部差异：requires_grad与optimizer membership不同：configure_model开启LN并不代表US路径优化LN，collect_params仅三adapter/router参数。

- M02-待核-01 / 待核问题：正式PMLR/PDF身份已通过；DOI/arXiv强标识映射仍待复核，不绕过Skill保护登记。

- M02-待核-02 / 待核问题：traverse最自信 vs logits和、Eq8文字方向、发布代码与主结果具体对应待核。

- M02-待核-03 / 待核问题：调参标签权限/长期连续不reset或返回旧域协议未确认。

- M02-待核-04 / 待核问题：本轮未逐步审理论附录证明，零均值/非零均值shift理论不外推任意工业故障漂移。


证据入口：[对应卡片](cards/M02.md)；逐判断的页节/代码函数行号见该卡证据表。
