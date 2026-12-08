# CoopSoM-MIMO｜文献排雷与前提审计

**2026 年 12 月 8 日，北京时间。结论：值得用 3–4 天试错，不值得现在写大架构。** 审计范围为 2024–2026 年代表工作，另回溯必要先例；不是系统综述。本文给的是尚未执行的实验方案。下载入口与源码已查，未下载数据/权重，未跑推理或训练。

检索从三条线交叉：`collaborative perception + semantic communication / JSCC`、`collaborative sensing + MIMO / precoding / concurrent access`、`spatial confidence / supply-demand + sparse transmission / packet loss`；用 IEEE/CVF/NeurIPS、arXiv 正文和作者官方代码交叉核对，沿 SoM-MIMO、SComCP、CoDS 的引用追踪。对拿不到全文的近邻仅做摘要级判断；本报告不能证明没有其他工作。

## 1. 创新性：原始版本碰撞，问题可以收窄

SoM-MIMO 原文第 VI 节确实把跨智能体的区域/模态信息分发、接收端融合留作未来工作，而且已明确提出按**任务贡献、特征保真度与信道条件**加权。实验实际做的是 Cityscapes 单图实例分割与点对点数字 SVD-MIMO，不是多视角融合。题录建议区分 **2025 Early Access / 预印本**与 **2026 TWC 卷 25, 3818–3829**（DOI `10.1109/TWC.2025.3606237`）。[SoM-MIMO 正文 §VI][som] · [期刊元数据][som-doi]

| 最近邻 | 已覆盖的技术 | 对本项目的约束 |
|---|---|---|
| Where2comm，NeurIPS 2022（必要基线）[原文][where] | 空间置信度、请求/共享、置信度感知注意力融合。 | Top-K 前景与置信度注意力不是贡献；其稀疏掩码可做基线，不等同于实际无线开销。 |
| Zhou 等，IEEE Network 2024；PragComm，IEEE TPAMI 2026（2024 预印本）[Zhou][zhou] · [PragComm][prag] | 前者已有信道自适应区域特征、稳健融合、协作方调度；后者做空间/时间稀疏、字典索引、协作方选择。 | 不写“首次联合考虑通信与协作”，也不把选队友或 receiver demand 单独当创新。 |
| S²CP，IEEE WCL 2025 [原文][s2cp] | PointPillars + MDCA 特征提炼 + 抗扰 JSCC；V2XSet / 实采 V2V4Real，AWGN/Rician/Rayleigh。 | “真实多车数据 + 有噪语义传输”不是空白。 |
| SComCP，2025 预印本 / IEEE TVT 2026 [原文 §IV][scom] · [DOI][scom-doi] | 重要性选块 + JSCC，OPV2V，报等 channel uses；Fig. 12 已报告 0 dB 下加重要性选择反而恶化弱编解码基线，并归因为噪声传播。 | 现象 (a) 有先例，但该比较不是“是否低于同头 ego-only”；现象 (b) 的稀疏选块也不能单独当贡献。 |
| CoSDH，CVPR 2025；SEC，2026 年 11 月预印本 [CoSDH][cosdh] · [SEC][sec] | 前者按 ego 需求/队友供给找互补区域，加入晚融；后者用双向需求–供给共识、严格稀疏预算和几何对齐。 | 高前景置信度不等于高增量；简单 `队友置信度 × ego 缺口` 至多是强视觉基线，不能当新方法。 |
| CoDS，IEEE TWC 2026（2025 预印本）[期刊][cods-j] · [原文 §III-D][cods] | 数字语义量化与传输；用软译码信息评估 token 可靠度、丢弃坏特征；按语义损伤加权训练，直接讨论“错特征比缺特征更有害”。 | “低 SNR 过滤”和“错特征损伤不同”都不是新发现；本项目的损伤必须由 ego 条件化的**任务**反事实支持，而非再做特征距离加权；对照 CRC、流级可靠性门控和协作缺失。 |
| MIMO 重要性先例：SIA-SC、Importance-Aware MIMO Resource Allocation [SIA-SC][sia] · [Allocation][alloc] | SVD 空间流与语义重要性的匹配已有；亦有单用户子信道分配/功率优化。 | 不能把“好内容上好子信道”当贡献，也不能只对照固定顺序。 |
| CoSC，Wang 等，IEEE TWC 2026；RVQ-CP，Shao 等，IEEE IoT-J 2026 [CoSC DOI][cosc] · [RVQ-CP DOI][rvq] | **公开摘要级核查**：前者已把可靠正交通道、并发融合与语义融合导向预编码放在协作感知中；后者按 RVQ 层的边际检测效用和链路状态调节数字传输。 | 两篇是投稿前必读全文。不声称“首个协作语义预编码/首个边际效用分配”。需逐式核对 CoSC 的资源粒度、RVQ-CP 的调度效用及边信息；本轮未核到可逐式验证的全文和代码，不据此断言它们没做某项。 |
| SoM-MTM、RSTA（2026 预印本）；CoLC（CVPR 2026）[SoM-MTM][mtm] · [RSTA][rsta] · [CoLC][colc] | 分别做丢包 token 恢复、联合语义/链路可靠性筛选的接收端适配、稀疏点云补全的早期融合。 | 不把“首次 SoM 协同”“首次语义与信道双门控”或“低负载击败随机即创新”写入摘要。 |
| SCC-BEVSS，IEEE WCNC 2026 [会议][scc-conf] · [DOI][scc] | 多视角图像 BEV 分割与语义压缩/JSCC（摘要级核查），不是实例掩码。 | 如果改成 RGB 分割，需要重新排雷；“用多图而不是 LiDAR”本身也不新。 |

**可辩护但未证实的缝隙：接收端新增证据的收益与错误接纳的代价不同，且因位置、队友和链路而异。** 与其把置信度最高的 tile 排到强流，不如问：**固定空口资源和能量时，哪一块队友信息最值得被可靠地交付、何时宁可回退 ego？** 首先测一个明确反转：在几何配准无误的同一帧上，弱链路队友可能是遮挡目标的唯一信息源，强链路队友则可能高度冗余；只看 SNR 会丢掉前者，只看置信度则可能接纳它的错误证据。跨三个节点的固定预算检查是对两节点结论的扩展，不是首日必做。

**候选机制，不是已定架构。** 先用 ego 可观测性和对端检测响应算互补代理；把普通 top-K 与互补 top-K 作为两行参照。若在干净块、坏块/擦除的配对试验中出现稳定反转，可考虑给 tile `t`、流 `s` 估算 `p_accept_good(s) × G(t|ego) − p_accept_bad(s) × L(t|ego)`：`G` 是从缺失到正确的边际收益，`L` 是从缺失到错误接纳的损害。概率来自允许的接收信息/开发集链路模型，测试真值仅做评估；被拒绝视为擦除，不凭空加收益。若该问题退化为同质错误惩罚下的 `价值 × 成功率` 排序，就把排序保留为基线，不能把一个排序规则包装成方法。走论文至少要胜过 `互补选择 + 简单 SVD 排序 + CRC/硬门控` 这一独立组合，而非仅胜随机或全图池化。

具体地，先对少量已限制候选范围的开发样例，冻结其他消息，做同位置的“擦除／正确交付／错误接纳”三次推理；使用检测分数或损失的变化来诊断 `G` 与 `L` 的异质性，不能把全局非可加 AP 当成可逐 tile 相加的效用。另做**同场景互换两队友的信道条件**，不换观测与位姿；可以排除“差链路队友碰巧看见更难目标”的解释。若误码保护后几乎不再接受错误消息，焦点应转到**给哪些互补块更多可靠资源**，而非强保留双置信度融合。

**与旧稿切割：**仅借鉴 WiFo-Semantic 的等能量/等负载、给定信道配对、随机优先级对照与主任务指标优先。禁用 CSI 预测/老化、时间模型、离线 FPN 通道敏感度/频点排序、任何特权教师蒸馏和 WiFo 相关训练、剪枝或分析；本轮感知模型冻结，SVD 按本次帧块的空间流做，不在频域/时间轴造新模块。[旧项目实验纪律][wifo]

## 2. 数据：先做同步仿真闭环，再做实采检验

| 数据集 | 采集与标注 | 下载、标定与评分风险 | 16 GB 判定 |
|---|---|---|---|
| **OPV2V** [论文][opv] · [官方数据说明][opv-data] | CARLA/OpenCDA 仿真；同一场景的独立传感器和位姿，LiDAR/RGB、3D 框；默认测试 2,170 帧另有 Culver City 口径。 | 官方说明提供 Drive 和分卷。先取默认 `test` 与一个匹配权重；仅读 LiDAR/位姿不代表下载包不含图像。核对车 ID、时间戳、可见范围、ego 坐标、评估类；不要混入 Culver City。 | **首选闭环**，PointPillars 单帧冻结推理。仿真多视角有效，不是单图裁剪，也不是实采。 |
| **DAIR-V2X-C** [论文][dair] · [下载与样例][dair-code] · [入口说明][dair-start] | 实采车–路，3D 框；用 C 协作子集，而非单车或单路集。 | 官方仓库列公开全量入口和 C example；先试样例。时间配对、两端坐标链与系统偏差、标注版本和划分是首要风险；CoAlign/HEAL 某些配置用补全标注，不能和原始标注混比分。 | **实采首选之一**，有匹配权重、成对数据易取时跑。它验证真实视角，不提供此实验的 SVD CSI。 |
| **V2V4Real** [发布/下载][v2v4] · [devkit][v2v4-code] | 实采双车同步 LiDAR/RGB、3D 框；官网报告 20K LiDAR 和 40K RGB 帧。 | 官网 US/Asia 镜像、分包；开发套件用 OPV2V 风格结构且提供预训练模型。仍须核对评估类、官方切分、坐标轴与时间配对。本轮未下载验证镜像或权重。 | **如果优先发表 V2V 叙事，和 DAIR 二选一时优先本项**；和 OPV2V 的任务及加载方式较接近，不能声称实采 3 个以上节点。 |
| **WILDTRACK / MultiviewX** [EPFL][wild] · [MVDet][mvdet] | WILDTRACK 为实采 7 固定相机、400 标注帧；MultiviewX 为 Unity 仿真 6 相机、400 标注帧。任务是地平面行人检测，而非实例分割。 | 有官方数据/MVDet 权重入口；路径、预训练 checkpoint、地面单应性和固定相机可见域需对齐；官方评分口径多为 MODA/MODP/Precision/Recall，不能和 3D AP 混表。 | **若必须走 RGB，选 WILDTRACK 做可行性分支**；固定几何简单，但 400 帧且单站点，不适合推断移动 V2V。 |
| **CooperScene**，2026 [论文及项目入口][cooperscene] | 实采三车一 RSU；提供商用 C-V2X 通信刻画。 | 不把无线观测当作可逐帧分解的复数 MIMO 矩阵；要先审计数据字段与同步，再决定可用于约束什么。 | **期刊候选，不进第一周**：可为链路条件或外部有效性建锚，非 V1 依赖。 |

下载便利性基于官方入口、分包和权重可见性，不是实测下载时间/文件大小。建议先确认压缩包字节数与权限，再预留下载+解压+缓存的空间。本机读到 RTX 5060 Ti 总显存 **16,311 MiB**、检查时空闲约 12.3 GiB（不是承诺）；先以 `batch=1`、`eval + inference_mode`、2 agent 实测峰值，建议给桌面和 NMS 留余量，项目进程的显存预留量先以 ≤10–12 GiB 为目标。样例上先可视化 10–20 帧：位姿变换方向、车/路 ID、配对时间差、框朝向与 ego 原点都过，再开始跑 AP。不要把对齐问题归为信道污染。

**下载与权重的回退顺序：**先验证 [OPV2V test 分包][opv-data] 和 [OPV2V PointPillars Attentive 权重入口][oc-att]（官方表对应 `spconv 1.2.1`，Box 可达不代表下载成功）。若无配套环境或下载受阻，再看 V2V4Real 自带的 PointPillars 模型、或 V2XSet 官方 `spconv 2.x` [Where2comm 权重][oc-v2x] 作为仿真冒烟备选；后者不能冒充 OPV2V 或实采。用 Attentive 时，`psm_single` 可由同一个冻结后端逐车计算，但这只复用了置信度选块思想，不是跑了 Where2comm 自己的 checkpoint。

## 3. 底座：协作框架上挂独立 PHY，不改成多视角 Mask R-CNN

| 选项 | 已存在的环节与接入点 | 真正的工作量 / 选择 |
|---|---|---|
| PKU-PCNI/SoM-MIMO [代码][som-code] | `som_mimo_backbone.py` / `som_mimo_rcnn.py` 接 Detectron2/FPN；`HFF_HFS.py`、`MCE_MCD.py` 与既有空间尺寸耦合；`channel.py` 的 `source_to_channel` 把特征排到 `Nt` 流并显式 SVD。README 的 C12/24/48 权重面向 Cityscapes。 | 覆盖 SVD/基带参考，不具备多 agent 标定、坐标变换、协作标签和多车评估。直接增加视角要重做 2D/FPN→公共坐标、稀疏表示和评估，不是几天级。**参考，不作底座**。 |
| OpenCOOD / Where2comm [模型库][oc] · [模型代码][oc-w2c] · [安装][oc-install] | `point_pillar_where2comm.py` 有 `spatial_features_2d`、单车置信度 `psm_single`、`fusion_net`；若为 multiscale，实际入融合的可能是另一层 `spatial_features`，不能盲挂。候选从单尺度 PointPillar Attentive/Where2comm 冻结权重开始。 | **推荐**。先复现未改的无通信/干净协作。Hook 到实际跨 agent 张量：先保持上游投影约定，在 remote slice 上 pack→channel→unpack，再进入原几何融合或做可比的轻量融合，ego 张量不走链路。README 列出的公开 Where2comm 权重表在 V2XSet，不能误当作 OPV2V 权重。OPV2V 可先用 Attentive 官方权重；若要宣称跑了完整 Where2comm，另核对对应权重/配置。 |
| CoAlign / HEAL / V2V4Real devkit [CoAlign][coalign] · [HEAL][heal] · [V2V4Real][v2v4-code] | 进一步处理实采/异构；CoAlign 有 DAIR/OPV2V checkpoint 和可选预计算校正；V2V4Real 同族接口和本域模型。 | 实采用与本域 checkpoint 配套的上游，不在试验周引入异构模型、姿态校正训练或跨模态。HEAL README 特别提示其公开权重与旧 `spconv` 版本布局问题，不把 2.x 可装当作 1.x 权重可用。 |

**安装先验：**Blackwell 要使用已有可支持架构的 PyTorch/CUDA 组合；PyTorch 2.7 提供 CUDA 12.8 的 Blackwell 支持起点，官方旧 `cu113` 示例不照抄。优先隔离环境（Windows 原生或现有可用的 Linux/WSL，先验证，不假定已装好）。模型兼容性门槛：严格加载固定版本权重→真实数据 `batch=1`→跑通 pillar/scatter、BEV warp、NMS/IoU CUDA 或验证等价的替代算子。扩展卡住半天就先走纯 PointPillars 路径，检查模块是否只是导入依赖，或选择有匹配权重/算子的 devkit；不为赶进度静默换评估器或靠 `strict=False` 忽略关键权重。[PyTorch 官方][pytorch] · [OpenCOOD 安装][oc-install]

**发布边界：**OpenCOOD `LICENSE` 是限制进一步转交软件及衍生物的 Academic Software License。首轮在隔离工作区只读依赖上游，项目单独写通用信道/统计模块；不要直接把上游 fork 或改版推到新仓库，发布适配代码、数据和权重前先核验各自许可和授权。[许可证原文][oc-license]

## 4. 最小证伪：冻结模型，分开检验融合、选块和映射

**任务和固定条件。** 主任务是 ego 坐标中的协作 3D 目标检测；主指标使用固定版本 OpenCOOD 的 `AP@0.7`（匹配 **BEV 旋转框 IoU**，不是三维体积 IoU），辅报 `AP@0.5`、误检数与 ego 难观测目标召回；不是 Cityscapes Mask mAP。[匹配函数][eval] · [IoU 实现][eval-iou] 所有方法用同一场景、ego、coop GT、ROI、后处理和噪声种子。先 ego+1 teammate；Day 3 在可用的 ego+2 teammate 上把一条好链路固定，改变另一条做增量对照。仅在配对和无噪闭环成立后，加入几何偏差作独立压力测试。数据按场景切分；调参用开发场景，最终按官方 test 或预先固定的独立场景评估，不从测试删掉“困难帧”。

**最小链路。** TDMA 正交分割（两节点时一条远端链路）；每条链各用准静态 2×2 复数块衰落 `H = UΣVᴴ`，先 Rayleigh 及一个固定奇异值比诊断，成对保留同一 `H`、名义发射能量和噪声过程。两流等功率时每流有效 SNR 为 `P_s σ_s²/N₀`；按总体期望归一化，不逐样本重标到同一 Frobenius 范数而消掉深衰落。增加等奇异值负对照 `H=aU`（按预设 `a`，不随机提升发射能量）；排序在该对照上的平均边际收益应近零。先默认理想瞬时 CSI，列出导频/反馈按什么假设计账；正式稿加有限 CSI/估计误差敏感性而非回到 CSI 预测。2×2 两流不是 MU-MIMO，奇异值不是频点。名义 SNR 可扫 −5/0/5/10/20 dB，论文只主张有业务意义的工作区，不靠极端噪声点。

**数字链路口径。** 复数噪声经 `Uᴴ`、均衡、QPSK 解调，到固定量化 token；scale 用开发集冻结或传输并收费。先用无 FEC 模式做物理诊断，随后在同预算增设 CRC 丢弃模式和匹配码率 FEC（或明确标注经验证的 BLER/擦除代理、不可冒充实测）。比较“错误接收”与“未收到”，不可把 Gaussian 噪声直接加到特征称为数字 MIMO。用无噪 bit round-trip、序列化、索引恢复、位姿变换、掉线时 ego 输出逐项验收，加实际 BER/BLER、按流 SNR 和假警的诊断。

### A｜低质量合作是否比独自感知更差？

| 组别 | 保持不变 / 唯一改变 | 解释 |
|---|---|---|
| A0：ego-only，禁用远端输入 | 同一检测头、坐标范围、GT；用有效掩码完全绕开协作分支，核对与直接 ego 输入一致。 | 基准；不用零填充加一个虚假 agent，也不用另一个权重冒充配对对照。 |
| A1：干净协作；另报量化无误码协作 | 同一选块、码率/支持集、融合权重；噪声关。再单列无预算的 dense clean 参考，不称严格数学上界。 | 若干净协作不优于 A0，先查坐标、权重、融合与样本，不能解释为无线损害。 |
| A2：坏链路＋原冻结融合 | 唯一改变远端链路；主曲线同时报裸比特错误接纳（压力测试）及 CRC 擦除，二者不可混。 | 同场景估 `ΔAP=AP(A2)−AP(A0)`；加等位置/等数量擦除反事实，以区分“错了”与“少了”。 |
| A3：SNR-only 硬门限、等额擦除、置信度-only、联合门控 | 复用 A2 的 bit/packet 随机样本；CRC 有效性 + 可选的流级软可靠性均来自接收端；任何另传置信度收费。 | 先与硬丢弃比。联合门控既要在低 SNR 减少 AP 损失，也不能靠永远关掉队友；报告高 SNR 保留的增益。 |
| A4：ego+好队友 vs 同场景追加坏队友 | 好队友的包、资源与融合输入不变；两个组都注明预留给可选队友的 slot，禁掉时不把资源回填好队友。 | 把“坏数据污染健康协作”与“协作没有收益”分离；配对量为 `AP(好+坏)−AP(好)`。 |

### B｜固定预算时，稀疏和 SVD 排序分别贡献什么？

| 对照 | 同一包预算、验证目标 |
|---|---|
| D0 / D1：均匀全图 | 用平均池化/固定规则网格作无需训练的 dense 编码，固定插值解码，D0 按顺序/多随机映射；D1 按同类任务优先级映射。再做可选强 dense（匹配开发数据/训练量的通道 bottleneck），不以只输给池化证明普遍优势。 |
| R0 / R1：空间随机 | 同索引编码、同 K，用独立种子；R0 随机/均匀交织，R1 给被抽到的块按同一优先分数排序。 |
| S0 / S1：单车置信度 top-K | 将 `psm_single` 聚合到固定 tile 后选块；S0 随机/均匀交织，S1 将优先块映射到强流。两组仅换映射和逆映射。 |
| C0 / C1：互补 top-K | 固定同一 ego 需求（可观测性而非简单 `1−置信度`）和同一队友响应；C0 随机/均匀交织，C1 强流排序。正式稿须增加等账本的简化 CoSDH/Where2comm 及检测框晚融 + CRC，明确哪些是复现、哪些是同底座代理。 |
| PHY 对照 | 同 rank-2、同流占用、同每流能量、相同编码/调制；同一索引/头的保护策略，不能仅给 S1/C1 免费侧信令。另报主模单流 MRT：同一时间–频率额度、同一总能量与协议开销，单流可用数据容量按实体现，不加倍时间追回载荷。 |

`S0−R0` 估选择增益；`S1−S0` / `C1−C0` 估映射净增益；`(S1−S0)−(R1−R0)` 用于检验二者交互。候选机制最终应对照 C1+硬门控，而不是把 C1 当作新方法。冻结相同接收策略完成 B；只在确定各项净作用后做联合消融。若均匀码用更少的头，则允许把剩余资源花在 payload 上；若为了隔离因素强行固定有效 payload，也应另报不强行补齐的端到端净预算结果。

**预算表至少两层。** 固定每帧 TDMA 时频使用上限（一次 MIMO use 是**一个**共同的时频位置；2 个并行层是 2 个 complex symbol slots，不能叫 2 倍带宽）和整个节点/帧发射能量。相同载频带宽/slot 结构时可报资源占用，不直接声称实测 Mbps 或无线时延。单列 `payload + 索引/位图 + ego 请求 + 流序/必要置信度信令 + 量化参数 + header/CRC + FEC + padding`，再加 pilot、反馈、控制时隙等占用；默认位姿/同步信息从数据集给定，若申明端到端协议须计账。没有可靠掩码/索引的包不可拿真索引恢复，除非同等标为理想控制面、占用已计。实现上固定强/弱流容量、按接收端可恢复的约定序列化。例：2,048 个 MIMO uses 中预留 128 个只用于头/导频/反馈，1,920 个数据 uses × 2 流 × 2 bit/QPSK = 7,680 gross bit；每 tile 32 个 4-bit 系数 + 10-bit 地址，若 tile 不跨流，每流 3,840 bit 可传 27 个，合计 **54 个 tile**、228 bit 填充；无额外地址的规则 dense 在同预算可传 60 个等尺寸单元。该例是裸链路记账演示；具体头部预留、CRC/FEC 码块取整、控制面能量和是否支持两流都要实记，超额则减 K。

**执行次序与去留线（建议预注册，非已得结果）。**

| 时间 | 验收 / 不通过就停在哪里 |
|---|---|
| Day 1 | 先拿一个可用 checkpoint+数据入口。10–20 帧先看几何、缓存张量和无噪 round-trip；在有限场景验证 ego-only 和干净协作、记录 wall time 与峰值显存，两车无干净增益就停查。缓存预通信张量、变换、预测置信度和 GT，按场景分片，逐帧上 GPU，不整集驻留。 |
| Day 2 | 按场景预选 100–300 帧，2–3 个预算（按有线基线可传量制定）、3 个配对信道/映射种子。优先画 A0/A1/A2/A3 的 AP–SNR 和 B 的差值；同帧/链路用共同随机数；完整 AP 由统一检测评估器全局重算，不平均帧 AP。子集只做方向性判断。 |
| Day 3–4 | 锁预算和门限后，优先跑关键对照在独立 OPV2V 划分上的结果；若数据、权重和实测推理时间允许，再做一个实采趋势核验，超出四天就单列延期。按场景成簇配对 bootstrap，整簇重算 AP 差值（种子共享，不能把重复信道当独立场景），报 95% 区间及各种子，不只报最大值。弱/强不均质和均衡奇异值负对照必做。遮挡切片只用于评估，使用预定的可见性/点数标准并保留官方 AP 主结果。 |
| Go / No-go | 建议 (a) 在至少两个相邻、实际有意义的低 SNR 点 `ΔAP@0.7 ≤ −1` 点且区间上界 < 0，干净协作正增益；有效防护应在低 SNR 少掉分且高 SNR 不丢净协作收益。若只在故意接纳错误比特时恶化、CRC/硬门限足够，就不写广义“无线污染”贡献。(b) 预选中低一档 SNR 和预算下，相对较强的全图/随机对照 `≥+1 AP@0.7` 点，并要求相同 mask 的排序净增益例如 `≥+0.5` 点（主要差值区间下界 > 0，至少另一个非极端条件同向）。若仅稀疏有效、只在一条人工深衰落流上有效、或只靠未计信令获胜，降级为诊断，不强留 MIMO 论文线。门槛为项目决策线，不是领域通用显著性标准。 |

## 5. ICME 取舍与期刊扩写边界

ICME 2027 官网当前列 **2026 年 12 月 30 日**常规稿截止（含 Special Sessions），**6 页含图表与引用**；确切时区/时刻以 CMT 通知核对，不自行换算。建议 **12 月 12 日**做内部 go/no-go。只有干净闭环、独立预算核对、强基线和可解释差值都成立时再写；六页只讲一项核心机制（基于链路可靠度的 ego 条件化证据交付）、两条诊断曲线和一张同预算主表、加一个实采趋势。若只有仿真且只有简单排序的微小增益，不为赶 deadline 堆模块。[官网日期][icme-date] · [作者指南][icme-auth]

ICME 采用双匿名并禁止在审期间有显著重叠的稿件。投稿材料不要直接放带身份的 GitHub 项目链接；与旧稿的切割应体现在研究问题、模型、数据、信道变量及主对照上，不只在命名上。[作者指南][icme-auth]

TWC 扩写应新增问题而非拉长 ICME：如有限反馈下的多协作者/空间层联合预算、优化分析，以及有限 CSI 和异构信道的验证。TMM 扩写则围绕协作证据的校准、真实视角/遮挡与观测和无线退化的解耦，增加跨域/任务检验。不要把期刊增量寄托在 CSI 老化、蒸馏或更大的骨干上。

**本轮决策请求：**若认可该门槛，下一步只批准 `OPV2V / LiDAR / PointPillars / ego+1 / 冻结推理` 的 Day 1；收到无噪 AP 与预算预检后才开放 A/B，无需预先承诺最终方法。

[som]: https://arxiv.org/html/2509.02031#S6
[som-doi]: https://doi.org/10.1109/TWC.2025.3606237
[where]: https://proceedings.neurips.cc/paper_files/paper/2022/hash/1f5c5cd01b864d53cc5fa0a3472e152e-Abstract.html
[zhou]: https://arxiv.org/abs/2406.03086
[prag]: https://ieeexplore.ieee.org/document/11478377/
[s2cp]: https://rongpeng.info/images/pdfs/papers/2025_Liu_Semantic%20communication%20empowered%20collaborative%20perception%20in%20constrained%20network.pdf
[scom]: https://arxiv.org/html/2507.00895#S4
[scom-doi]: https://doi.org/10.1109/TVT.2026.3654968
[cosdh]: https://openaccess.thecvf.com/content/CVPR2025/papers/Xu_CoSDH_Communication-Efficient_Collaborative_Perception_via_Supply-Demand_Awareness_and_Intermediate-Late_Hybridization_CVPR_2025_paper.pdf
[sec]: https://arxiv.org/abs/2611.22439
[cods]: https://arxiv.org/html/2512.22513#S3.SS4
[cods-j]: https://ieeexplore.ieee.org/document/11554267/
[sia]: https://arxiv.org/abs/2312.16057
[alloc]: https://doi.org/10.3390/e27060605
[cosc]: https://doi.org/10.1109/TWC.2026.3674666
[rvq]: https://doi.org/10.1109/JIOT.2026.3743737
[mtm]: https://arxiv.org/abs/2608.13245
[rsta]: https://arxiv.org/abs/2608.00056
[colc]: https://arxiv.org/abs/2603.00682
[scc-conf]: https://wcnc2026.ieee-wcnc.org/ieee-wireless-communications-and-networking-conference-21/events/mlois6-semantic-communications
[scc]: https://doi.org/10.1109/WCNC65185.2026.11555458
[wifo]: https://github.com/LinkDry/WiFo-Semantic/blob/2b4ac5b12c78ac7e68fcc2518ac9f90d75275f7a/README.md
[opv]: https://arxiv.org/abs/2109.07644
[opv-data]: https://github.com/DerrickXuNu/OpenCOOD/blob/main/docs/md_files/data_intro.md
[dair]: https://arxiv.org/abs/2204.05575
[dair-code]: https://github.com/AIR-THU/DAIR-V2X#dataset
[dair-start]: https://github.com/AIR-THU/DAIR-V2X/blob/main/docs/get_started.md
[v2v4]: https://mobility-lab.seas.ucla.edu/v2v4real/
[v2v4-code]: https://github.com/ucla-mobility/V2V4Real
[wild]: https://www.epfl.ch/labs/cvlab/data/data-wildtrack/
[mvdet]: https://github.com/hou-yz/MVDet
[cooperscene]: https://arxiv.org/abs/2606.31219
[som-code]: https://github.com/PKU-PCNI/SoM-MIMO
[oc]: https://github.com/DerrickXuNu/OpenCOOD
[oc-att]: https://ucla.app.box.com/v/UCLA-MobilityLab-OPV2V/file/1621110356814
[oc-v2x]: https://ucla.app.box.com/v/UCLA-MobilityLab-OPV2V/file/1621122986293
[oc-w2c]: https://github.com/DerrickXuNu/OpenCOOD/blob/main/opencood/models/point_pillar_where2comm.py
[oc-install]: https://github.com/DerrickXuNu/OpenCOOD/blob/main/docs/md_files/installation.md
[oc-license]: https://github.com/DerrickXuNu/OpenCOOD/blob/main/LICENSE
[eval]: https://github.com/DerrickXuNu/OpenCOOD/blob/main/opencood/utils/eval_utils.py
[eval-iou]: https://github.com/DerrickXuNu/OpenCOOD/blob/main/opencood/utils/common_utils.py
[coalign]: https://github.com/yifanlu0227/CoAlign
[heal]: https://github.com/yifanlu0227/HEAL
[pytorch]: https://pytorch.org/blog/pytorch-2-7/
[icme-date]: https://2027.ieeeicme.org/about/important-dates
[icme-auth]: https://2027.ieeeicme.org/authors/initial-author-instructions
