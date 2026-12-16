🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · [Français](FR-Home) · [Español](ES-Home) · **中文** · [العربية](AR-Home) · [日本語](JA-Home)

# 架构：把路由逻辑带入学习

本页以参考文档的深度说明 NRA（Neural Routing Architecture，神经路由架构）的工作方式：概念即节点、只与邻居通信、按内容路由、包络与安全上界、不漏掉正确概念的剪枝、识别阈值与“我不认识这个”的回答，以及双速学习（统计量更新与候选概念的诞生、检验和固化）。基本叙述来自论文第 4 节，精确定义来自已冻结的规范（`docs/spec/nra-v0.1-specification.tr.md`，版本 0.1.0）以及 `src/nra/` 包中的代码。NRA 是研究原型（TRL 3）；路由部分在测试中工作正确，但尚未证明优于现有方法。

## 1. 概述

在 NRA 中：

- **每个概念由一个节点表示。**
- 节点**只与直接相连的邻居**交换消息。
- 一个观测（例如摄像头中某个物体的数值特征）进入网络，像数据包一样**逐跳前进**，寻找它所属的概念。
- 与网络数据包的区别：**识别消息没有目标地址，而是按消息内容路由。**

![图 6：NRA 中的识别——上界低于识别阈值的分支不会被展开。数字仅为示意。](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-06-recognition.zh.png)

*图 6：NRA 中的识别——上界低于识别阈值的分支不会被展开。数字仅为示意（图中标注为土耳其语）。*

这一结构的核心思想是**摘要**：每个节点发布一个**安全上界**，即其下所有概念对某个观测可能给出的最高分数的上限。如果该上界低于识别阈值，就不进入这个分支，因为可以确定正确概念不可能在其中。因此，“红色汽车”的观测根本不会经过“水果”分支，而且这种排除**没有漏掉正确概念的风险**。

学习同样是**局部的**，并以**两种速度**进行：每次遭遇立即更新相关节点的统计量；新概念诞生之类的结构性变化在单独阶段完成。**任何阶段都不会从头重新训练整个系统。**

## 2. 网络到 NRA 的映射表

（网络概念的细节见英文页面 [Networking Primer](EN-Networking-Primer)。）

| 计算机网络 | NRA | 规范中的对应 |
|---|---|---|
| 路由器 | 节点（概念节点，或只负责路由的索引节点） | `CONCEPT`、`INDEX` 节点（§3.1） |
| 路由表 | 只包含自身子节点的有限本地表 | `routing_table`，最多 `index_capacity` 条（§7.1） |
| 路由汇总（“`10.20.0.0/16` 在我后面”） | 包络：覆盖节点之下全部概念的摘要 | `envelope`（§7.2） |
| 用最长前缀匹配选出接口 | 依据由包络算出的安全上界选择要展开的分支 | 剪枝规则（§7.4） |
| 路由更新（OSPF LSA） | 概念变化时向父节点通告其摘要 | `PROTOTYPE_UPDATE` 消息（§6.3、§7.2） |
| TTL | 查询的深度限制 | 报头字段 `ttl`；每次 `RECOGNIZE` 减一（§6.2、§7.3） |
| “目标不可达”（ICMP） | “我不认识这个” | 查询状态 `NO_MATCH`（§6.4） |
| 通告一个新网络 | 新概念的诞生 | 诞生：池 → 候选 → 试用期 → 激活（§9.2） |

规范和代码中的其他类比：

| 网络 | NRA | 说明 |
|---|---|---|
| OSPF Hello | `NEIGHBOR_HELLO` 消息 | 规范中已保留；在无丢包的 v0.1 中**不使用**（§6.3） |
| 删除不再使用的 ARP/MAC 表项 | 让未通过检验的候选退役 | §9.2 |
| `traceroute` | 查询输出中的 `execution_path`、未展开的分支和竞争者 | §7.5 |
| 类 BGP 的概念共享、类 VLAN 的感官隔离、类 DNS 的语言绑定 | **不在** v0.1 范围内，留待后续版本 | §1.4 |

## 3. 基本原则

规范（§1.2）的六条原则：

| # | 原则 | 含义 |
|---|---|---|
| 1 | 身份、语义与访问相互分离 | 概念的地址决定其身份；学到的连接决定如何访问它 |
| 2 | 访问是分布式的 | 使用结构化消息、安全上界和有限本地表；**不存在中央概念表** |
| 3 | 学习是双速的 | 遭遇更新局部统计量；结构性变化需用独立证据检验 |
| 4 | 记忆是选择性的 | 统计量、学习样本、受保护证据和情节记忆彼此分开 |
| 5 | 成功由实验决定 | NRA 不优于现有方法，也是有效的实验结果 |
| 6 | 三种关系相互分离 | 语义关系、路由关系和统计归属不加载在同一条连接或同一个计数器上 |

## 4. 节点类型与身份

| 类型 | 作用 | 是概念吗？ | 身份空间 |
|---|---|---|---|
| `ENTRY` | 发起并汇总查询（汇聚者）；保存有限的入口表 | 否 | `ENTRY-n` |
| `BACKGROUND` | 保存全部遭遇的分布（`p_0`）和场景总数（`N`） | 否 | 无 |
| `CONCEPT` | 已学到的概念；活动的处理节点 | 是 | `CONCEPT_n` |
| `INDEX` | 只负责路由；携带汇总包络 | 否 | `INDEX_n` |
| `CANDIDATE` | 试用期中的候选；在“影子”中评估 | 尚不是 | `CONCEPT_n`（已预留） |

> **规则：** 每个概念都是节点，但并非每个节点都是概念。`INDEX` 节点只做路由，不带概念名称或语义，也不会作为答案返回。`BACKGROUND` 是公共的统计参照，**不是概念目录**。

**身份规则：** 身份是**扁平、无语义且永久**的编号，不携带类别或位置信息；一经分配**永不复用**（包括已退役候选和已合并概念的编号）；合并后旧身份以 `MERGED_INTO` 记录继续存在，指向它的引用会解析到新身份；**名称不是身份的一部分**——在摄像头演示中，用户给出的名称（如“杯子”）只是附在节点身份上的标签。身份是不变的编号，位置是它此刻在网络中的连接位置，语义是随时间学到的分布与关系。

`CONCEPT` 节点保存的状态包括：`concept_id`、`status`（`ACTIVE` 或 `MERGED_INTO:<id>`）；`birth_prior`（诞生时获得且此后不变的先验）；`exclusive_stats`（直接归属于本节点的遭遇的充分统计量）；`aggregate_stats`（本节点及其所有不重复后代的充分统计量）；`semantic_parents`/`semantic_children`；`association_out`（外向联想连接及计数器）；`routing_table`（子节点条目及其包络副本）；`envelope`（向父节点发布的子网包络）；`active_sample`（蓄水池样本，默认最多 64 个）；`scene_count`、`aggregate_scene_count`；`typical_evidence`；`episodes`（情节记忆，默认最多 20 条）。

> **协议规则不存放在节点中。** 所有节点运行同一协议，节点之间不同的只是状态。

## 5. 连接与计数器

| 类型 | 含义 | 环 | 用于识别吗？ |
|---|---|---|---|
| 特化 A → B | B 是 A 的更特殊形式 | 禁止 | 是 |
| 联想 A → B | 看到 A 时，B 也出现在同一场景中 | 允许 | **否**（用于回忆） |
| 索引 P → X | 无语义，只做路由 | 禁止 | 是 |
| 捷径 `ENTRY` → X | 无语义，提前提供好的候选 | 无 | 是 |

连接是**有向**的。每条连接以**两个计数器**表示其类型特有的单个概率：尝试了多少次、成功了多少次；比例给出强度，尝试次数给出置信度，按 Beta 先验解释。相似度不存储在连接中，而是由两个分布计算得出。识别图（特化 + 索引连接）是**有向无环图**。

## 6. 输入：遭遇与特征向量

- NRA **不处理原始图像。** 感知器（“眼睛”）位于 NRA 之外，为每次遭遇产生固定长度的**特征向量**。在摄像头演示中该向量为 64 个数。
- **遭遇（encounter）：** 对同一实体连续跟踪得到的观测；一个学习样本。
- **场景（scene）：** 一同被观测到的遭遇的上下文。
- **未知不等于零：** `known_mask` 指明哪些维度被测量了；0 表示“观测到且不存在”。
- 遭遇记录字段：`observation_id`、`encounter_id`、`scene_id`；`timestamp`、`sensor_type`（v0.1 中为 `VISION`）、`schema_version`；`features`、`known_mask`。

## 7. 证据与识别阈值

每个概念有一个自足的**预测分布** `p_c(x)`。连续维度使用基于 Normal-Inverse-Gamma 的 Student-t 预测，二值维度使用 Beta-Bernoulli 预测；各维度假定条件独立（显式假设）。

**证据**是概念相对于背景对观测解释得有多好（对数似然比）：

```text
E(c, x) = Σ_{k ∈ K_x} [ log p_c(x_k) − log p_0(x_k) ]

K_x : 观测中已知的维度
p_c : 概念的规范预测分布
p_0 : BACKGROUND 在查询快照中的分布
```

通俗地说，节点回答的问题是：*“与一张不属于任何概念的普通图像相比，这些数是否明显更符合我的均值和离散程度？”*

| 性质 | 说明 |
|---|---|
| 与路径无关 | 无论从哪条路径到达概念，证据都相同 |
| 识别阈值 `T_tanı` | 证据的大小与“是否足够”是分开的；阈值通过实验校准，不假定零就足够。代码中为 `T_recog`，默认 6.0 nat |
| 快照 | 一次查询在图和模型的单一快照上运行；更新在查询结束后才应用 |

## 8. 消息传递：只与邻居通信，按内容路由

- 消息是逻辑性的；在 v0.1 中由一个**事件队列**处理。模拟无丢包且确定。
- 不假定免费、无限的信道：每条消息的路径都有定义，**开销被计数**；每次中继算一跳。
- `RECOGNIZE` 消息**没有目标地址**（`destination_id` 可为空），按内容路由。

报头字段：`query_id`、`message_id`、`branch_id`；`message_type`；`source_id`（发起查询的汇聚节点）；`destination_id`（识别消息中可为 `null`）；`ttl`（剩余深度）；`priority`；`schema_version`、`graph_version`；`payload`。

| 消息类型（v0.1） | 方向 | 作用 |
|---|---|---|
| `RECOGNIZE` | 父 → 子 | 请节点给出自身证据及子节点上界 |
| `REPORT` | 节点 → 汇聚者 | 身份、类型、证据、语义父节点、子条目上界 |
| `EXPAND` | 汇聚者 → 节点 | 下一层要展开的子节点 |
| `ALREADY_VISITED` | 节点 → 发送者 | 同一查询第二次到达时的简短回复 |
| `EVALUATE` | 汇聚者 → 祖先 | 请最佳候选尚未评估的语义祖先给出证据 |
| `CONFIRM` | 汇聚者 → 归属节点及其祖先 | 通知学习更新 |
| `PROTOTYPE_UPDATE` | 节点 → 父节点 | 发布新包络（类似 OSPF LSA） |
| `NEIGHBOR_HELLO` | 邻居之间 | 已保留；v0.1 中不使用 |
| `RECALL_ASSOCIATIONS`、`RECALL_EPISODES` | 由概念发出 | 联想与情节回忆 |

| 查询状态 | 含义 |
|---|---|
| `COMPLETED` | 所有未剪枝的分支都已展开 |
| `PARTIAL_TTL` | 某个未剪枝分支因 TTL 耗尽而未能展开 |
| `PARTIAL_BUDGET` | 某个未剪枝分支因预算耗尽而未能展开 |
| `NO_MATCH` | 已由上界证明没有任何概念能越过识别阈值（“我不认识这个”） |

> 因 TTL 或预算耗尽而结束的搜索**不是成功的搜索。**

## 9. 包络与安全上界

每个节点发布一个包络，**逐维覆盖**其子网中所有概念的预测参数（连续维度为参数盒，二值维度为概率区间）。来自诞生先验的参数也包含在内。

```text
U_u(x) = Σ_{k ∈ K_x} [ sup_{θ ∈ Θ_{u,k}} log p(x_k | θ) − log p_0(x_k) ]

必需性质：   U_u(x) ≥ max_{c ∈ T_u} E(c, x)
（T_u：u 的子网中的全部概念）
```

| 规则 | 说明 |
|---|---|
| 安全优先 | 接受**宽松但安全**的上界；不接受**紧但不安全**的上界 |
| 原子性 | 模型更新及其所需的包络变化在同一版本中应用；不用过时包络声称精确 |
| 通告 | 包络扩大时，节点向所有父节点发送 `PROTOTYPE_UPDATE`；这些消息计入开销 |
| 表容量 | 任何表都不超过 `index_capacity` 条；超出时，按包络总增长最小的方式分组并放到 `INDEX` 节点之下（类 R 树；Guttman 二次分裂） |

> **为什么“不会漏掉正确概念”？** 上界是子网中任何概念都无法超过的值。若上界低于阈值，该分支中就没有概念能越过阈值，因此不展开该分支不会改变结果。网络中的对应：路由汇总不覆盖目的地时，数据包不会被发往那个方向。

## 10. 识别流程与剪枝

1. `ENTRY` 接收遭遇，并向 `BACKGROUND` 请求快照（每个已知维度的 `log p_0(x_k)` 以及 `N`）。
2. `ENTRY` 打开一个查询，为入口表中的每个条目计算上界，作为第一层。最佳证据 `S_best` 初始未定义。
3. 每一层中：汇聚者应用剪枝规则和预算；向每个要展开的节点由其父节点发送 `RECOGNIZE`（TTL 减一）；若节点已收到过该查询，则返回 `ALREADY_VISITED`，否则（若为概念）计算自身证据，为表中每个条目计算上界，并向汇聚者发送 `REPORT`；该层全部报告到齐后，汇聚者更新 `S_best`，并用 `EXPAND` 通知要展开的子节点。
4. 没有可展开的分支时，选出结果。

**剪枝规则：**

```text
分支 u 被剪除  ⇔  U_u(x) < max( T_tanı , S_best − s_min )

S_best : 整个查询中到目前为止算得的最高概念证据
s_min  : 区分裕度（保护接近的竞争者）
```

该规则保证凡可能与胜者相差在 `s_min` 以内的竞争者都会被**完整评估**。搜索输出不是完整排序，而是**最佳候选及接近的竞争者集合**。节点知道的 `S_best` 可能过时；过时的值只会导致剪得更少，不会破坏安全性。

### 识别流程图

```mermaid
flowchart TD
    A["眼睛：图像 → 特征向量（64 个数）"] --> B["ENTRY：打开查询，获取 BACKGROUND 快照"]
    B --> C["为入口表中每个条目由包络计算上界 U"]
    C --> D{"U < max(T_tanı, S_best − s_min)?"}
    D -- "是" --> E["剪除分支：该子网中没有能越过阈值的概念"]
    D -- "否" --> F{"还有 TTL 或预算吗？"}
    F -- "否" --> G["分支未能展开：查询状态 PARTIAL_TTL / PARTIAL_BUDGET"]
    F -- "是" --> H["RECOGNIZE：节点 REPORT 自身证据和子节点上界"]
    H --> I["汇聚者更新 S_best，用 EXPAND 通知要展开的子节点"]
    I --> D
    E --> J{"还有待展开的分支吗？"}
    I --> J
    J -- "否" --> K{"最佳证据 ≥ T_tanı?"}
    K -- "是" --> L["结果：识别出的概念 + 接近的竞争者 + 路径"]
    K -- "否" --> M["NO_MATCH：「我不认识这个」"]
    L --> N["快速学习：更新归属节点及其祖先的计数器"]
    M --> O["观测进入 ENTRY 池：候选概念的来源"]
```

| 搜索模式 | 条件 | 预期 |
|---|---|---|
| 精确 | 预算无限，包络安全 | 与穷举搜索相同的最佳候选 |
| 有预算 | 预算有限 | 开销更低；可能漏检 |

漏掉概念**只可能发生在部分搜索中**。

## 11. 结果选择与“我不认识这个”

1. **最佳候选**（`best_evidence_concept`）：证据最高的概念。
2. **祖先评估：** 用 `EVALUATE` 请求最佳候选尚未评估的语义祖先的证据。
3. **合格祖先：** 证据同时超过 `T_tanı` 和 `E(b, x) − δ_iniş` 的祖先。
4. **报告的概念**（`reported_concept`）：合格者中最一般的那个；若有多个，按确定性顺序选择（先证据，再已确认遭遇数，再较小的身份编号）。
5. **竞争者：** 既不是最佳候选的祖先也不是其后代、且证据高于 `max(T_tanı, E(b, x) − s_min)` 的概念。
6. **规范归属节点：** 该遭遇被计入的唯一节点。

规范中的例子：若 `E(A) = 5.00`、`E(B) = 5.06`、`δ_iniş = 0.20`，且 B 是 A 的子节点，则最佳候选为 B，报告的概念为 A。

结果输出包含：`best_evidence_concept`、`reported_concept`、`reported_alternatives`、`canonical_owner`、`evidence_score`、`rivals`、`execution_path`、`valid_semantic_paths`、`status`。查询经过了哪些节点、最接近的竞争者是谁都被记录下来，因此决策可以像 `traceroute` 一样被追踪。

> **“我不认识这个”不是错误，而是设计的一部分。** 当没有任何被访问的概念超过 `T_tanı`，**并且**每个未展开分支的上界都低于 `T_tanı` 时，返回 `NO_MATCH`。系统不会强行把观测归入某一类。能够说“不知道”也是学习新概念的第一步：未被识别的观测会在池中积累，成为候选概念的来源。

## 12. 双速学习

| | 快速学习 | 结构巩固 |
|---|---|---|
| 时机 | 每次遭遇，查询结束后 | 单独步骤，由计数器触发 |
| 改变什么 | 相关节点的计数器和包络 | 图结构：诞生、合并、建立 `INDEX`、晋升 |
| 度量 | — | 每次遭遇的平均对数预测增益 `G` |
| 代码 | [`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py) | [`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py)、[`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py)、[`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py)、[`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py) |

### 12.1 快速学习：三区规则

| 区域 | 条件 | 更新对象 | 遭遇写入何处 |
|---|---|---|---|
| 强 | 状态 `COMPLETED`，最佳证据高于 `T_tanı`，无竞争者 | 规范归属节点及其全部语义祖先 | 归属节点的样本 |
| 不确定 | 证据高于 `T_tanı`，但有竞争者或搜索不完整 | 归属节点（竞争者的最特化公共祖先）及其祖先 | 归属节点，标记为“未解决” |
| 无法解释 | 状态 `NO_MATCH` | 不更新任何概念 | `ENTRY` 池 |

- **单次计数：** 每个遭遇只有一个规范归属节点；在多父图中，即使后代可经不同路径到达，也只计一次。
- 更新是**计数器与累加和的更新**：没有反向传播，也没有权重修正。`BACKGROUND` 随每次遭遇更新。
- **局限：** 没有外部反馈时，任何规则都无法发现“自信但错误”的识别。

### 12.2 结构巩固：单一度量

```text
G = (1/N) Σ_t [ log p_分离(x_t) − log p_单一(x_t) ]

G > δ_ayır                 → 倾向分离结构
G < δ_birleş               → 倾向合并结构
δ_birleş ≤ G ≤ δ_ayır      → 保持现有结构
```

共同规则：**数据分离**（生成候选的数据与检验它的数据分开，增益只在候选生成**之后**到来的遭遇上测量）；**影子评估**（候选在激活前不进入生产图，不影响任何回答）；**原子应用**（结构变化在验证不变量后作为新图版本一次性应用）；**冷却期**（一次结构操作后，同一批节点在一段时间内不能做相反操作）。

### 12.3 新概念如何诞生

论文中的通俗说法：彼此相似但未被识别的观测积累起来后，会形成一个**候选概念**；该候选用新的观测**检验**，若确实有用，就变成**永久节点**。

规范中的步骤：

1. **池。** 归属某节点的遭遇被加入该节点的样本；任何概念都无法解释的遭遇进入 `ENTRY` 池。
2. **候选。** 巩固时在本地对池进行聚类。至少包含 `n_aday` 个遭遇且至少来自两个不同场景的簇被提议为 `CANDIDATE`；其诞生先验是它所诞生的节点在当时的分布。
3. **试用期。** 在候选之后到来的遭遇上测量混合增益：
   ```text
   G = (1/N) Σ_t [ log( π · p_候选(x_t) + (1 − π) · p_其余(x_t) ) − log p_A(x_t) ]
   ```
4. **激活。** 若 `N ≥ n_min` 且 `G > δ_ayır`，候选在下一个图版本中作为子节点激活，其遭遇的归属转移给它。
5. **退役。** 试用窗口结束时若条件未满足，候选的身份退役，其遭遇返回池中。

> **第一个概念也是这样诞生的，不是手工创建的。** 分裂不是独立机制：它就是同一节点下的多次诞生。

### 12.4 其他结构操作

| 操作 | 概要 |
|---|---|
| **合并** | 持续互为竞争者的两个概念，若在外观和上下文两个通道上都等价，则合并；保留遭遇较多的身份，另一个变为 `MERGED_INTO` |
| **建立 `INDEX`** | 表超过 `index_capacity` 时对条目分组；目的不是语义，而是紧的上界 |
| **`INDEX` 晋升** | 若成员共享可预测的共同结构，`INDEX` 晋升为新概念 |

### 12.5 摄像头演示中的命名

据论文所述，在用户为物体命名来教学的模式下，合成测试的准确率从 33% 升至 88%；不命名的自主学习目前仍较弱。命名功能来自在 0.1.0 规范之上增加的 0.2 扩展（见 `docs/reports/v0.2-improvement-proposal.tr.md` 和 [`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py)；标志关闭时行为与 0.1.0 相同）。

## 13. 不变量

规范中有 15 个不变量，每个都对应模拟中的一项自动检查（[`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py)、`tests/test_invariants.py`）。与架构最直接相关的：

| 编号 | 不变量 |
|---|---|
| INV-2 | 识别图是有向无环图 |
| INV-3 | 从 `ENTRY` 到每个活动概念至少有一条路径 |
| INV-4 | 任何路由表都不超过 `index_capacity` |
| INV-5 | 每个快照中 `U_u(x) ≥ max E(c, x)`（包络安全） |
| INV-9 | 在精确模式下，被剪除的分支不含与最佳候选相差在 `s_min` 以内的概念；只有在由上界证明时才返回 `NO_MATCH` |
| INV-10 | `CANDIDATE` 不影响生产图和识别结果 |
| INV-13 | 除有限本地表外，任何节点都不保存概念目录；汇聚者只保存自己查询的状态 |

完整列表见英文页面 [Specification and Invariants](EN-Specification-and-Invariants)。

## 14. 参数

默认值位于 `src/nra/config.py` 的 `Params` 类中。这些值**只在开发世界中**选定，并在测试前冻结；摄像头演示会用自己的设置改变其中一些。

| 参数（规范 / 代码） | 作用 | 默认值 |
|---|---|---|
| `T_tanı` / `T_recog` | 识别阈值 | 6.0（nat） |
| `s_min` | 区分裕度：保护接近的竞争者 | 1.5 |
| `δ_iniş` / `delta_descend` | 报告的特化程度 | 1.0 |
| `δ_ayır` / `delta_split` | 接受新分离的阈值 | 0.05 |
| `κ` / `kappa` | 诞生先验的伪计数权重 | 4.0 |
| `n_aday` / `n_candidate` | 提议候选所需的最少遭遇数 | 10 |
| `n_min` | 结构决策所需的最少检验遭遇数 | 30 |
| `TTL` / `ttl` | 查询深度 | 64 |
| `index_capacity` | 路由表上限 | 8 |
| `reservoir_quota` | 每个节点的活动样本数 | 64 |
| `candidate_quota` | 同时检验的候选数 | 8 |
| `episode_capacity` | 每个概念的情节槽位 | 20 |

## 15. 代码地图（`src/nra/`）

| 模块 | 作用 | 规范 |
|---|---|---|
| [`graph.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/graph.py) | 节点（`ConceptNode`、`IndexNode`、`EntryNode`、`Background`）、连接计数器、状态；节点之间只通过身份互相引用 | §3–4 |
| [`ids.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/ids.py) | 身份分配与身份日志（`MERGED_INTO`、`RETIRED`、`PROMOTED_TO`） | §3.2 |
| [`schema.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/schema.py) | 特征模式与遭遇记录 | §2 |
| [`stats.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/stats.py) | 充分统计量：计数、和、平方和（整数计数器） | §3.3、§8.2 |
| [`model.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/model.py) | 概率模型与证据（Student-t、Beta-Bernoulli、诞生先验） | §5 |
| [`messages.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/messages.py) | 消息报头与开销计数器 | §6 |
| [`envelope.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope.py) | 包络与安全上界计算 | §7.2 |
| [`indexing.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/indexing.py) | 路由表、建立 `INDEX`、包络发布 | §7.2、§8.4、§9.4 |
| [`recognition.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recognition.py) | 基于消息的识别查询（`run_query`、`recognize`）及用于比较的穷举搜索（`exhaustive`） | §6–7 |
| [`selection.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/selection.py) | 结果选择与查询状态；同一选择也应用于穷举搜索 | §7.5、§8.2 |
| [`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py) | 快速学习：三区规则、单次计数、计数器更新 | §8 |
| [`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py) | 诞生与分裂：池 → 候选 → 试用期 → 激活/退役 | §9.2 |
| [`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py) | 合并 | §9.3 |
| [`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py) | `INDEX` 晋升为概念 | §9.5 |
| [`structure.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/structure.py) | 结构变化的公共辅助函数 | §8–9 |
| [`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py) | 活动样本（蓄水池）、受保护证据存储、情节记忆 | §10、§11.3 |
| [`recall.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recall.py) | 联想与情节回忆 | §11 |
| [`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py) | 不变量检查 | §12 |
| [`config.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/config.py) | 参数、已批准规则、实现选择、0.2 标志 | §13、§17 |
| [`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py) | 整个系统：识别 + 快速学习 + 巩固 + 回忆；结构变化在分阶段副本上应用 | — |
| [`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py) | 0.2 提案（通过标志启用） | v0.2 草案 |
| [`world.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/world.py)、[`harness.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/harness.py)、[`experiments.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/experiments.py)、[`metrics.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/metrics.py)、[`report.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/report.py) | 合成世界、实验框架、实验、度量与报告表格 | §15 |

详细代码说明见英文页面 [Code Guide](EN-Code-Guide)。

## 16. 已测得的状态与局限

（详见 [结果与局限](ZH-Results-and-Limitations)。）

![图 10：在预先构建的 10,000 个概念的网络中，每个查询访问的平均节点数。](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-10-visits.zh.png)

*图 10：在预先构建的 10,000 个概念的网络中，每个查询访问的平均节点数（图中标注为土耳其语）。*

| 方面 | 现状 |
|---|---|
| 路由正确性 | 在全部 **6,100** 个测试查询中，NRA 与穷举搜索给出相同的识别结果 |
| 访问开销 | 10,000 个概念的预建网络中每查询平均 **642** 个节点；在使用更紧摘要的实验分支中为 **131** |
| 命名教学 | 合成测试中准确率 **33% → 88%** |
| 无命名学习 | 约 **40%**（100 个类别）、**7%**（1,000 个类别）：仍然较弱 |
| 扩展性 | 访问次数几乎与概念数同比例增长；目标中的次线性增长在主版本中**尚未实现** |
| 优越性 | **未证明** NRA 优于现有方法 |

> **要点**
>
> - “去中心化”目前描述的是**架构而非硬件**：节点是在一台计算机、一个程序中运行的模拟的组成部分。去中心化的是决策方式。
> - 只要包络是安全的，剪枝就不会漏掉正确概念；漏检只可能发生在有预算限制或 TTL 耗尽的部分搜索中。
> - 所用组件大多本身并不新颖；尝试的是让它们在一个去中心化架构中协同工作。

## 另见

- [NRA 与人工神经网络](ZH-NRA-vs-Neural-Networks)
- [入门指南](ZH-Getting-Started)
- [结果与局限](ZH-Results-and-Limitations)
- 英文页面：[Networking Primer](EN-Networking-Primer)、[Brain and Routing Analogy](EN-Brain-and-Routing-Analogy)、[Vision Eye and Memory](EN-Vision-Eye-and-Memory)、[Glossary](EN-Glossary)
- [首页](ZH-Home)
