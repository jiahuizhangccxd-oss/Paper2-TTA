# HUST / SCARA：本轮只读数据可行性证据

日期：2026-10-29。所有原项目、原数据、正式论文与审稿回复均未修改。当前MBGM正式源文件仅作为项目既有事实来源，不作为已发表或实验复现证明；不继承MBGM+TTA旧草稿算法。

## 已定位路径与本轮范围

- HUST processed：`D:\数据集\HUST_motor_2048`，四个离散转速各data/label。
- SCARA processed：`D:\数据集\机器人数据集\SCARA_datasets\electrical_vibration_1600Hz_vib\第1批\4000r\1600Hz_elc`，四负载data/label。
- 原说明：`D:\数据集\Read me for details.pdf`（HUST6页）与`D:\数据集\SCARA机器人多模态数据说明.pdf`（4页）。本轮已读全文文字，未作图像计量核查。
- 当前MBGM实际主库：`D:\github\MBGM`；AGENTS已读并按其用户确认入口读取`paper/tex/main_revision_formal.tex`，未按旧paper.yaml从Markdown重建；未修改该库。
- 核查16个NPY头、每label前4项，结果见[header观察](HUST_SCARA_array_header_observations.json)。没有加载研究模型、执行项目代码或作数据分布/性能实验。

## 可追溯判断

|证据ID|数据|证据等级|支持的事实|来源定位|边界|
|---|---|---|---|---|
|H01|HUST|原说明明确说明|数据对象为Spectra-Quest机械故障模拟实验台电机，6状态H/BF/BOW/BROKEN/MISAL/UNBAL；制造商预设故障，每台故障电机独立。|D:/数据集/Read me for details.pdf：PDF pp.1–2 §1/§2.1–2.2/Table1|不将六类当同一台电机的连续故障演化；每类独立个体使类与个体可能混杂，不能证明跨个体泛化。|
|H02|HUST|原说明明确说明|原数据包含TREA331加速度传感器的三通道振动及AWA14004声学；原txt五列为时间、三振动、声音。|D:/数据集/Read me for details.pdf：PDF pp.3–5 §2.3/§2.5|能确认振动/声学两个物理测量族；原说明正文未逐列写X/Y/Z轴顺序，其轴顺序来自项目登记，不能以4ch自行推导。|
|H03|HUST|原说明明确说明|四种离散转速5/10/20/30 Hz；采样25.6kHz，每次163840点即6.4秒；原始24txt=六状态乘四工况。|D:/数据集/Read me for details.pdf：PDF pp.4–5 Table2、§2.5/§3|这是定工况短记录，不是实际连续变速部署流；同文件列时间对齐是记录级配对证据，但采集硬件时钟/跨设备延迟精度未核。|
|H04|HUST|本地文件头已核查|四个*_data.npy均shape(480,2048,4)、dtype=float64、C-order；对应label shape(480,) float64。|D:/数据集/HUST_motor_2048/ 四个data/label NPY；本轮sources/HUST_SCARA_array_header_observations.json|只读header及各label前四项，没有运行分布统计、完整标签频次核查或模型。不能仅从shape断言每类80样本。|
|H05|HUST|项目记录明确说明＋代码静态核查|项目登记按每类每转速一个163840点record，以2048长度/2048步长切80个非重叠窗口；预处理代码data_slice确实用整步无重叠切片。|D:/github/MBGM/paper/experiments/data_protocol_audit.md:L26–28；D:/github/MBGM/paper/tex/main_revision_formal.tex:L360；D:/Research/zjh-数据预处理/generate_HUST_datasets.py:data_slice L49–72|本轮未取得24个原始txt作字节/窗口逆向比对；2048/25600=0.08秒为采样参数推断；同record非重叠不等于独立采集。|
|H06|HUST|项目记录明确说明＋代码静态核查|MBGM当前主入口把branch A设(0,2)即X/Z振动，B设(1,3)即Y振动+声学；计算分支不是纯两物理模态。|D:/github/MBGM/paper/tex/main_revision_formal.tex:L358–377；D:/github/MBGM/paper/experiments/data_protocol_audit.md:L13/L25；D:/github/MBGM/src/train_test.py:L1785–1786；MyDataset.py:HUSTDataset.__getitem__ L415–423|HUSTDataset类缺省fallback为(0,1)/(2,3)，主入口实际默认覆盖为(0,2)/(1,3)，必须绑定配置；按振动(0,1,2)/声学(3)构造新任务需显式登记，不视作原MBGM相同主干输入。|
|H07|HUST|代码静态核查|HUSTDataset按文件名速度分源/目标，读取整个processed条件；每样本从[N,T,C]按分支取通道再transpose为[C,T]、float，输出one-hot类标签与speed。|D:/github/MBGM/src/MyDataset.py:HUSTDataset L335–423|代码返回speed元数据并不要求拟定适应器可访问域边界；未来Setting应在评分器和适应器接口隔离speed/标签。未执行loader。|
|H08|HUST|代码静态核查＋项目登记|源工况与目标工况先隔离；源样本按类随机train/val，默认权重0.7/(0.7+0.2)；同class-speed record窗口可跨源train/val。|D:/github/MBGM/src/MyHelper.py:_stratified_train_val_indices L41–57, get_data_loaders L76–89；paper/experiments/data_protocol_audit.md:L32–35/L46–52；formal.tex:L387|现有source random-window验证不是record-isolated；新Setting不能直接继承为完全独立选模证据。若源条件仅一个且每类仅一原记录，缺独立同条件验证记录；可讨论留出另一源条件或额外记录，但不在本轮执行。|
|SC01|SCARA|原说明明确说明|机器人J3轴丝杠4状态：正常、缺10个滚珠、花键螺母卡滞、螺旋螺母卡滞；六电通道同时采集：速度反馈、电流反馈、U/V/W相反馈电流、d轴反馈电流。|D:/数据集/SCARA机器人多模态数据说明.pdf：PDF p1 §1.1|不能把每个电通道当独立物理模态；六电通道内部同时采集不自动证明电-振跨设备硬同步。|
|SC02|SCARA|原说明明确说明|0/3/6/9kg四负载，另有2500/3000/3500/4000r/min最大转速；有限电采样为1024点、1/1.6/8kHz，1与1.6kHz上升沿触发；500Hz连续电采样每工况>2min。|D:/数据集/SCARA机器人多模态数据说明.pdf：PDF pp.1–2 §1.1–1.2/Table1|MBGM目前processed子集为4000r、1.6kHz，不能把原说明所有采集设置都当已在本地processed库可用；1.6kHz仅4000r能覆盖完整运动周期。|
|SC03|SCARA|原说明明确说明|原说明有12根丝杠/16个健康状态样本、四批，正常丝杠可去滚珠后作为Ball；表2提供物理丝杠编号；振动每工况重复采两次，文件名含编号/负载/转速/次数。|D:/数据集/SCARA机器人多模态数据说明.pdf：PDF pp.2–4 §1.3/Table2、§2末段|不能以class/load命名替代物理丝杠ID；同一正常丝杠与缺滚珠故障若跨训练/测试需考虑个体关联。此处证明原设计有重复记录，不证明全部记录/配对map当前可访问。|
|SC04|SCARA|原说明明确说明|振动有相同名义负载/转速，但独立设备，采样1.6/3.2/6.4/12.8/25.6/51.2kHz；每次20或30完整周期加一个余量周期。|D:/数据集/SCARA机器人多模态数据说明.pdf：PDF pp.3–4 §2/Table3|说明没有电采集触发与振动起点共时的配对表、时钟误差或逐样本映射；工况一致、文件等长或采样率相同都不足证明同一物理时间窗。|
|SC05|SCARA|本地文件头已核查|现可见processed路径仅第1批/4000r/1600Hz_elc，四负载data均(200,1024,9) float64、C-order；label(200,) float64。|D:/数据集/机器人数据集/SCARA_datasets/electrical_vibration_1600Hz_vib/第1批/4000r/1600Hz_elc/ 四个data/label；本轮sources/HUST_SCARA_array_header_observations.json|仅header与label前4项。Npy有9列不能自行证明9个传感器、同步或raw文件对应；未跑采样分布统计。|
|SC06|SCARA|项目记录明确说明＋代码静态核查|当前MBGM每stored acquisition为样本，选1–5五电流通道与6–7两振动通道，0/8不用；getitem返回float [5,1024]与[2,1024]（由header+切片静态推断）。|D:/github/MBGM/src/MyDataset.py:SCARADataset L63–70/L145–159；paper/experiments/data_protocol_audit.md:L20–28；formal.tex:L362–389|电列0为speed来自登记，8未知；两振动的安装轴/单位/物理来源仍未取得。当前npy样本绑定是stored bundle，不等于已核实电-振同步。|
|SC07|SCARA|项目记录明确说明|每1024点样本被登记为独立采集而非共享长record滑窗，原说明也给独立触发有限采样。|D:/github/MBGM/paper/experiments/data_protocol_audit.md:L26–28/L47；D:/数据集/SCARA机器人多模态数据说明.pdf：PDF p2 §1.2|独立采集不构成连续部署时间；processed样本序号/物理丝杠/原csv/振动片段映射与实际时间戳未随npy保留，本轮未核可逆映射。|
|SC08|SCARA|代码静态核查|SCARA按文件名kg分source/target；source random class-stratified train/val；test loader shuffle=False；target标签与load元数据均由Dataset返回。|D:/github/MBGM/src/MyDataset.py:SCARADataset L73–107/L145–159；src/MyHelper.py:L76–89/L137–148|shuffle=False只保持构造后的数组顺序，不能证明真实时间顺序；若拟定无标签/未知边界流，需隔离这些元数据，不能直接把现有DG/UDA训练器当TTA实现。|
|X01|HUST+SCARA|代码静态核查|当前encoder输入为[B,C,T]；默认per_sample按当前样本每通道时间轴中心化/标准化，另支持source_fitted/none。|D:/github/MBGM/src/MaskModel.py:MBGM1DEncoder.normalize_input L103–134；src/train_test.py:L1732–1739|新任务不能笼统声称模型从不访问源统计；需固定模式。窗口内全时域标准化用完整当前窗，若输出要求早于窗结束则不满足该时限。源期幅值标准化也可能改变人工幅值噪声/质量定义，未实验验证。|
|X02|HUST+SCARA|代码静态核查|standalone不构造target-training loader；da_method激活时将target test pool本身设target_train并shuffle。|D:/github/MBGM/src/MyHelper.py:get_data_loaders L72–89/L123–151；paper/experiments/data_protocol_audit.md:L49–52|历史完整目标池UDA可作为另一权限组，不能当单遍TTA/CTTA；本轮不修改代码，也不搬运其结果。|

## 对Setting可行性的条件性判断

A=现有数据可支持所述简化/构造子问题；B=关键材料需核；C=研究自然过程需额外轨迹/采集。A也不代表任何算法实验通过。不能以某个B项阻塞其他A子问题。

|ID|级别|支持范围/数据|最小缺口|下一项只读核查|限制|
|---|---|---|---|---|---|
|F01|A|HUST已存窗口的固定类跨离散转速分类、物理振动/声学构造扰动或缺失对照；HUST|需在协议中明确物理模态重组、训练/选模/测试按record或条件隔离；若只有一个源condition且要求同条件独立record验证，不能沿用A全条件结论。|只读保留NPY行→原record/offset映射，或显式按条件留出source validation；核查原24txt路径。|A仅表示可构造相应离线stream验证子问题，不表示自然噪声/缺失已发生或模型有效。|
|F02|A|SCARA第1批4000r下的固定4类跨负载、stored multichannel bundle分类/构造缺失子问题；SCARA|只对已存bundle的可复用分类任务，不包含精确电-振物理同步和真实时间顺序主张。|建立sample_idx到csv/丝杠/振动片段的只读映射；核对通道6/7；按独立acquisition而非任意切片分割。|不能把processed第1批同样本重复播放当新独立回访。|
|F03|B|真实采样配对下的电-振互补、不同采样率或不同相位窗口TTA；SCARA|缺电-振共同时间区间映射、原始trigger/timestamp、通道6/7物理来源。|查原csv与tdms的采集ID/触发日志；验证同一物理时间区间再定义配对窗；仅目录/metadata即可初步判断，非全面数据审计。|metadata无同步证明前，不设等时行对齐为既有事实。|
|F04|B|record独立且不共享采集会话的源选模；HUST; SCARA|HUST同condition每类仅一record，SCARA缺npysample到物理丝杠/原record映射；SCARA说明有多批但现processed仅第1批。|查可访问独立record/批次；HUST可讨论留出源condition验证但需明确与同condition泛化不同；SCARA补原ID map。|非重叠窗口仍共享record；无法以随机seed重复证明record独立。|
|F05|A（仅同record代理）；B（SCARA独立repeat）；C（HUST新独立回访）|人工工况切换代理与真正新独立record回访必须分开；HUST; SCARA|HUST原说明24txt，每class-speed只有一条6.4秒record，因此当前已知数据不支持S05所要求的同工况新独立record；该严格版本需额外记录为C。同record非重叠窗口仅能做弱代理。SCARA原说明每工况2次振动记录，可列B线索，但缺电-振配对、采集ID与回访时序，不升A。|HUST先查是否有未纳入原24txt的数据，若无则额外采集。SCARA只读核查两次tdms对应的原csv/健康身份/共同物理时间；无法绑定时需额外成对采集。|不可把相同测试窗重播或同一record的前/后半当新独立visit；SCARA独立有限采集样本也不自动证明工况离开后回访。|
|F06|C（真实过程）；A（明示构造代理）|同一设备自然连续变速/变负载中的健康到故障演化与自然传感器失效；HUST; SCARA|HUST独立故障电机短定工况，SCARA原资料不是已证实的跨负载连续故障演化流；需要故障发生时间、健康确认及同设备长程轨迹。|先核是否另有未纳入本processed库的现场/长程采集；若无则额外采集或选择独立公开数据。|人工排序、加噪声/掩码只能回答明确构造子问题，不能证明自然过程有效。|

## 必须保留的区别

1. **物理模态与分支**：HUST是振动+声学；原MBGM分支是X/Z与Y+声，不能将其当两物理模态。同型多轴振动也不是三种物理模态。SCARA五种电流反馈属于电测量族，另有振动族，具体配对精度仍待核。
2. **独立采集与连续流**：HUST窗口共享短record，SCARA是独立触发acquisition；两者都不能直接证明无边界真实部署。人工排列、噪声、缺失和回访必须标构造。
3. **record隔离**：HUST非重叠并不足以解决源train/val共享记录；SCARA需要原丝杠/CSV/TDMS map；每次回访用不重复窗口仍可能共享同record/设备，不等于新独立visit。
4. **现有代码权限**：默认eval shuffle=False只保持数组顺序，Dataset仍返回真标签与工况。拟定无标签/未知边界Setting需明确适应器不可见这些字段，而不是直接调用现有训练入口。
5. **归一化**：当前代码除per_sample外另有source_fitted/none。每窗标准化是全当前窗权限，幅值受损构造是否被标准化抵消需明确任务定义；本轮没有验证该推论。
6. **数据集不可混同**：HUST原说明每故障电机独立；SCARA有12物理丝杠/四批设计，但所见processed仅第一批。不能将三数据集共享类别，也不能把跨工况泛化直接外推跨个体。

## 未决材料

- HUST原24txt未定位；本轮未做原始→NPY逐窗身份核对。
- HUST类-个体混杂需保留；原文件相同时间列不证明硬件零延迟。
- SCARA电-振配对、原sample/record ID和两振动的物理来源待核。
- SCARA四批/两次重复在原说明存在，现processed仅定位第1批4000r，不能自动称其他批可实验。
- 源record不足时不能暗中用目标标签选模；原MBGM target每epoch日志也不能直接继承为盲评。

来源快照SHA256与搜索范围见[JSON登记](HUST_SCARA_EVIDENCE.json)。旧预处理脚本的SCARA段包含CWRU复制注释/命名，作为定位线索，不作为电-振物理意义或现用MBGM配置的可靠依据。
