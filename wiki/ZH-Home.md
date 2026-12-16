🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · [Français](FR-Home) · [Español](ES-Home) · **中文** · [العربية](AR-Home) · [日本語](JA-Home)

# NRA —— 神经路由架构（中文 Wiki）

NRA（Neural Routing Architecture，神经路由架构）是一个研究原型，它把计算机网络中去中心化的路由逻辑移植到学习问题上。每个概念都是一个拥有身份标识的节点。节点只与邻居通信，并发布“安全上界”摘要（称为“包络”，envelope）。一个观测会像数据包一样被逐跳路由到它所属的概念；如果不存在合适的概念，系统会回答 **“我不认识这个”**。本 Wiki 介绍项目的核心概念、代码、实验和当前状态。

> **状态：** 研究原型（TRL 3）。在测试中，路由给出的结果与穷举搜索完全一致。在学习质量上优于现有方法这一点**尚未得到证明**。详见 [结果与局限](ZH-Results-and-Limitations)。

## 核心思想

- **概念即节点。** 每个概念对应一个节点，其身份是一个无语义、永久不变的编号；名称（例如“杯子”）只是附在身份上的标签。
- **只与邻居通信。** 不存在中央概念表；每个节点只保存其子节点的有限本地路由表。
- **按内容路由。** 识别消息没有目标地址，而是根据观测内容逐跳转发。
- **包络与安全上界。** 每个节点发布一个上界，保证其子网中任何概念对该观测的证据分数都不会超过它；若上界低于识别阈值，就不进入该分支——这种剪枝**不会漏掉正确概念**。
- **“我不认识这个”是设计的一部分。** 系统不会把观测强行归入某个类别；未被识别的观测会积累起来，成为候选新概念的来源。
- **双速学习。** 每次遭遇只更新相关节点的计数器（无反向传播）；新概念的诞生等结构性变化在单独阶段进行，并需用后续独立数据检验。系统任何时候都不会整体重新训练。

## 一览：计算机网络与 NRA 的对应

![在网络中由地址决定目的地，在心智中由内容决定](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-05-network-and-mind.zh.png)

*在网络中由地址决定目的地，在心智中由内容决定（图中标注为土耳其语）。*

| 计算机网络 | NRA |
|---|---|
| 路由器 | 概念节点 |
| 路由汇总 | 包络（安全上界） |
| OSPF LSA | 向父节点通告摘要 |
| TTL | 深度限制 |
| ICMP“目标不可达” | “我不认识这个” |
| `traceroute` | 决策轨迹 |

## 如实的现状摘要

| 方面 | 现状 |
|---|---|
| 成熟度 | 研究原型，技术就绪度 **TRL 3**；不是产品 |
| 路由正确性 | 在全部 **6,100** 个测试查询中，NRA 与穷举搜索给出相同的识别结果 |
| 访问开销 | 在预先构建的 10,000 个概念的图中，每个查询平均访问 **642** 个节点；在使用更紧凑摘要的实验分支中为 **131** |
| 命名教学 | 在合成测试中，准确率由 **33% 提升到 88%**（单次运行） |
| 无命名学习 | 仍然较弱：100 个类别时约 **40%**，1,000 个类别时约 **7%** |
| 与现有方法比较 | **未能证明**优于 COBWEB/CLASSIT 或 HNSW |
| 扩展性 | 访问次数几乎与概念数同比例增长；目标中的次线性增长在主版本中**尚未实现**，扩展性问题仍待解决 |

“去中心化”目前描述的是**架构**而非硬件：所有节点都是在一台计算机、一个程序中运行的模拟的组成部分。

## 页面列表

**中文页面**

1. [架构](ZH-Architecture)：节点、包络、识别、双速学习、候选概念
2. [NRA 与人工神经网络](ZH-NRA-vs-Neural-Networks)：知识存放在哪里、如何学习、可追溯性、ResNet-50“眼睛”
3. [入门指南](ZH-Getting-Started)：安装、测试、启动摄像头演示、第一次教学
4. [结果与局限](ZH-Results-and-Limitations)：关键结果、比较结论、局限、开放问题、下一步

**以下主题目前只有英文版**

- [Networking Primer](EN-Networking-Primer)（网络基础，英文）
- [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy)（大脑与路由类比，英文）
- [Vision Eye and Memory](EN-Vision-Eye-and-Memory)（眼睛、ResNet 与记忆，英文）
- [Use Cases](EN-Use-Cases)（应用场景，英文）
- [Webcam Demo Guide](EN-Webcam-Demo-Guide)（摄像头演示完整指南，英文）
- [Code Guide](EN-Code-Guide)（代码指南，英文）
- [Reproducing Experiments](EN-Reproducing-Experiments)（复现实验，英文）
- [Specification and Invariants](EN-Specification-and-Invariants)（规范与不变量，英文）
- [Results and Evaluation](EN-Results-and-Evaluation)、[Status and Limitations](EN-Status-and-Limitations)（完整版结果与现状，英文）
- [Roadmap and Contributing](EN-Roadmap-and-Contributing)（路线图与贡献，英文）
- [Glossary](EN-Glossary)、[FAQ](EN-FAQ)、[References](EN-References)（术语表、常见问题、参考文献，英文）

## 论文

本 Wiki 的概念页面改编自 [发表在 Celsus Hub 上的土耳其语文章](https://celsushub.com/tr/blog/tr-1d5790c1-93f1-408f-a990-7ce17c220a7c)：*"Bilgisayar Ağlarının Yönlendirme Mantığıyla Öğrenme: Sinirsel Yönlendirme Mimarisi (NRA)"*（《以计算机网络的路由逻辑进行学习：神经路由架构（NRA）》）。

## 许可证

代码采用 [PolyForm Noncommercial 1.0.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE) 许可，文档采用 [CC BY-NC-SA 4.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE-docs) 许可。**不允许商业使用。**
