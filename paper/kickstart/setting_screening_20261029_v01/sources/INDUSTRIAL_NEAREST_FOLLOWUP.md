# 直接工业近邻：已有库的追加定向阅读

日期2026-10-29。两篇均已在当前近期100表和库内，不能因未纳入上一轮15卡而忽略。此处只读既有PDF，不改manifest或历史reading_scope，仍`partial`，不运行代码或实验。不是新文献穷尽检索。

## IND-A02 — Replay-guided Test-time Adaptation for Fault Diagnosis Under Unseen Operating Conditions

作者：Wang, Yakun; Han, Pengyu; Liu, Zeyi; He, Xiao; Cai, Dongming; Zhao, Hongshuo。本轮文件：arXiv preprint 2605.22028v1；正式发表状态本轮未独立核实。
本地：`D:\Research\zjh-TTA-Learning\papers\topic_survey_batch01_20261019\library\P01_dynamic_multimodal_balance\R111_2026_Replay_guided_Test_time_Adaptation_for_Fault_Diagnosis_Under_Unseen_Operating_Conditions.pdf`；SHA256 `a504df68ac3d3f87a39ca27872c603c38909f4647143e1f8ad921065012b36e3`。
实际范围：本轮定向读PDF1–4任务定义/权限/更新/数据流与实验设置；非全文精读、无代码核查/新下载/运行。

|ID|证据等级|判断|原文位置|适用边界/待核|
|---|---|---|---|---|
|A2-1|论文明确说明|固定故障类别诊断；离线多个稳定工况有真标签；在线按时刻接收多通道样本，真实目标故障标签不可见，论文以旧模型H_(t−1)(x_t)生成置信和伪类。|PDF p2 §II.A；p3 §II.C Eqs6–7|预测/伪标签计算发生当前更新前已明确；最终用于TableI评价的是此输出还是本次更新后输出未明确，不能称严格prequential评分已核实。|
|A2-2|论文明确说明|源期DANN/GRL，源稳定条件/故障类别有标签；部署M_off按每条件每类随机保留原始有标签源样本，M_on初始从M_off选，再存在线高置信伪标签，FIFO最大1024，联合memory回放。|PDF pp2–3 §II.B–C Eqs2–8；p4 §III.B|不是fully source-free部署；source原始样本/标签与历史目标raw回放权限必须单列。不能只按标题TTA称权重-only。|
|A2-3|论文明确说明|当前模型先产生样本伪标签，过滤后入在线memory；从M_off∪M_on抽batch回放更新；实验每次online update30 epochs、offline50epochs；5次独立试验。|PDF p3 §II.C；p4 §III.B|具体update触发频率、每次epoch遍历对象、update前后评价输出、边界reset、optimizer跨域状态未完整可复原。到达一次不等于用一次，不能当同预算单步在线。|
|A2-4|论文明确说明|采集台为异步电机/变负载系统；原文列三轴振动、三相电流、torque和key-phase八通道同步采集，12.8kHz；送模型为6维raw信号、1024窗/stride64、batch128×6144。|PDF pp3–4 §III.A/B|送模型6个通道是否逐项对应振动3+电流3未在已读段明确枚举；可说有多物理采集和多传感输入，不能自动说双模态分支质量适配已验证。|
|A2-5|论文明确说明|离线15/40Nm，在线20→30→15→40Nm；前两者未见工况、后两者已见源工况用于遗忘评价。每稳态序列用30/50/70%三个故障引入位置：之前healthy、之后fault。|PDF p4 §III.B|已覆盖未见工况后重遇已见源工况、健康占优前段/故障晚到与回放稳定性。未确认同一目标工况多次回访且每visit来自新独立record。故障时点是实验序列安排，不能当自然实时发生已核。|
|A2-6|推断|1024窗stride64高度重叠；已读原文没有给源15/40Nm与线上同名15/40Nm的raw record ID隔离、purge gap或目标选模数据。|PDF p4 §III.A/B窗口、源/目标设置；全文来源仅本地该版本|只能列数据隔离/时序待核，不能直接断言已经发生标签泄漏或复用完全相同窗口。|

未决：
- 线上最终评分用哪个参数时刻输出；更新触发/30epoch具体遍历范围；未知域边界/状态reset规则。
- offline memory随机抽样的source train/validation隔离、目标标签是否仅评分、阈值/超参数选模数据未核。
- 已见源工况线上记录与源原record是否独立；高重叠窗口如何隔离。
- 6维raw实际物理通道选择、同步误差、每模态独立质量变化与自然类先验漂移覆盖待核。

## IND-A03 — Asymmetric Adaptation-based Real-time Fault Diagnosis Under Transitional Operating Conditions

作者：Zhao, Hongshuo; Liu, Zeyi; He, Xiao。本轮文件：arXiv preprint 2605.24457v1；正式发表状态本轮未独立核实。
本地：`D:\Research\zjh-TTA-Learning\papers\topic_survey_batch01_20261019\library\P01_dynamic_multimodal_balance\R112_2026_Asymmetric_Adaptation_based_Real_time_Fault_Diagnosis_Under_Transitional_Operating_Conditions.pdf`；SHA256 `5f4bb9290ba3672b53c8eb15310798f45f60f644cbfbe0e565f20490379877ed`。
实际范围：本轮定向读PDF1–4任务定义/权限/更新/数据流与实验设置；非全文精读、无代码核查/新下载/运行。另浏览p5结果图表文字，但未据此作性能主张。

|ID|证据等级|判断|原文位置|适用边界/待核|
|---|---|---|---|---|
|A3-1|论文明确说明|固定K故障类别分类，源期带标签/工况索引稳定条件；线上无真实故障标签，也无显式工况信息；block流包含未见transitional conditions。|PDF p2 §II.A|已经覆盖“工业过渡工况+未知在线工况标签”，不能把此宽泛条件宣布新问题。block内最终评分输出时刻未明确。|
|A3-2|论文明确说明|源期DANN建立特征空间；M_off保存按类别的source anchor原始样本，初始及每N_f步使用当前encoder重新投影原型。|PDF p2 §II.B Eq2；p3 §II.C Eq10|需要持续访问source raw anchors；不是只有固定source prototypes/权重的strict source-free部署。|
|A3-3|论文明确说明|每block到达后允许n个inner-loop更新，特征器和分类器不同学习率，当前block损失重新计算；source memory周期性重投影。|PDF p3 Eqs7–10|已读原文没给足n/N_f确切值、每次前后计分、BN统计/reset、缓存容量及总截止时间；不能用real-time标题推断1F/1step或已证明低预算。|
|A3-4|论文明确说明|实际模型输入是电机侧和齿轮箱轴侧两组三轴振动，6通道1024点展开6144维；12.8kHz、窗口stride16。|PDF p3 §III.A–B；p4 §III.C|是同型多测点振动而非振动+电流异质物理模态；监控torque/speed不等于模型融合它们。|
|A3-5|论文明确说明|ScenarioI在线1000rpm下20Nm稳态→20到15Nm过渡→15Nm稳态；ScenarioII 20Nm下2000rpm稳态→2000到1500rpm过渡→1500rpm稳态。使用最初10%窗口offline，剩90%稳态+所有transition构造online流。|PDF p4 TableI/§III.B|已覆盖实采过渡条件数据，但online整体流明确constructed，非完整自然部署轨迹的证明；源和后续稳态来自同条件剩余部分，不能称全部目标都是未见域。|
|A3-6|论文明确说明|目标流约25%引入故障、50%恢复healthy、75%再次引入故障，以模拟故障间歇发生/复发；报告cumulative accuracy。|PDF p4 §III.B/D；另浏览p5 Figure3/TableII|已覆盖故障出现/消失/再现及长健康段，对S05/S06直接构成近邻；不是传感器模态丢失/恢复。固定多类稀有先验的标签映射和稀有率控制仍需核实。|
|A3-7|推断|仅按高度重叠window前10%/后90%切分，若不另做purge则分割边界相邻窗可能共享1008/1024原始点；原文虽称prevent leakage，已读文字没有说明purge/record隔离。|PDF p3 stride16/length1024；p4 first10%/remaining90%|是基于窗口关系的潜在风险，不是本项目对原数据/代码已证实泄漏。不得把作者“prevent leakage”句子当完整独立性证据。|

未决：
- 最接近已有研究中“transitional/unseen/label-free”的精确共同协议；不能只比较名称。
- 未确定K、各故障标签在每stream中是否只有healthy+单故障、源/target record身份、purge gap及独立重复单位。
- n/N_f、BN/optimizer/reset、最终评分前后顺序、算力/延迟及source memory容量。
- 原文Introduction对DG的目标集访问描述不能作本项目DG定义；本卡按其方法/实际数据权限分类。

## 对候选Setting区别的约束

|Setting|近邻已经覆盖|潜在区别，待核实|筛选含义|
|---|---|---|---|
|S01|两篇都已研究工业固定类诊断、离线稳定工况预训练、无标签线上改变；IND-A03另明示未知工况标签和实采过渡段。|若S01限定异质物理模态、source-raw不可访问、单遍且严格预测后更新，可以是权限/任务差异；这些是拟定研究条件，不证明更优或新颖。|保留为基础设定/控制组或有条件候选；不能仅以“从静态到在线工业诊断”当主要区别。|
|S02|A02有多物理信号采集和6通道输入；A03用同型双测点振动。两篇均处理工况导致的预测/特征失配。|已读页没有物理模态贡献随工况换位的受控证据，也无分别操纵模态质量；故“模态价值换位”可作为潜在区别，但须证明并非仅整体工况漂移或人为噪声既有题。|推荐理由须聚焦可证伪的物理模态条件和权限差异，不能泛称首次多传感工业TTA；真实价值换位仍待数据证据。|
|S05|A02在线重遇已见源15/40Nm并评价遗忘；A03故障25/50/75出现/恢复/再现，已有记忆/原型维持稳定性。|新独立record的目标工况反复回访、未知边界、source raw禁用可能是更严格组合；A02/A03记录独立性和重访协议未核，不能因未说明就宣称未做。|S05保留需依赖新record材料与明确权限，HUST现24record不支持同class-speed新独立visit；SCARA仍B。工况回访/抗遗忘本身已有强近邻。|
|S06|A02改变30/50/70%故障引入时点，A03healthy/fault切换与复发；长healthy段、类别暂缺、伪标签错误累积已经相关。|固定多类下稀有故障比例持续变化与模态质量变化解耦、以及少数故障召回而非仅累计accuracy，可作为待核差别；不把类先验漂移/长正常段本身叫空白。|需并列这些直接工业近邻；目标先验必须benchmark构造而非适应器已知，只有同指标/预算/权限可比时才讨论收益。|

论文明确的主要边界是source raw memory、重复更新和流构造；它们与严格source-free/单遍候选能构成权限差异，但换更严权限并不自动构成有价值或有效的新问题。需说明这种限制在目标工业部署中的实际必要性，并给出能推翻动机的控制结果。

已提取文字保存在旧目录[IND-A02_followup_pdf_text.txt](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/setting_screening_20261029_v01/sources/IND-A02_followup_pdf_text.txt)与[IND-A03_followup_pdf_text.txt](D:/Research/zjh-TTA-Learning/outputs/01a187a5-2255-7732-a0bb-41c5bbcf1a3e/setting_screening_20261029_v01/sources/IND-A03_followup_pdf_text.txt)；提取全部6页不等于逐页精读全部6页。
