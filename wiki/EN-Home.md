🌐 [Türkçe](TR-Ana-Sayfa) · **English**

# NRA — Neural Routing Architecture (English Wiki)

NRA (Neural Routing Architecture) is a research prototype that carries the decentralized routing logic of computer networks over to learning. Every concept is a node with an identity. Nodes talk only to their neighbours and publish safe upper-bound summaries (envelopes). An observation is routed hop by hop to the concept it belongs to; if no suitable concept exists, the system says **"I don't recognise this"**. This wiki documents the project's concepts, code, experiments and current status.

> **Status:** Research prototype (TRL 3). In tests, routing returns the same result as exhaustive search. An advantage in learning quality over established methods has **not been shown**. Details: [[Status and Limitations|EN-Status-and-Limitations]].

## Where to start?

| Your goal | Read |
|---|---|
| Understand the idea | [Networking Primer](EN-Networking-Primer) → [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) → [Architecture](EN-Architecture) |
| See how it differs from neural networks | [NRA vs Neural Networks](EN-NRA-vs-Neural-Networks) |
| Try it with a camera | [Installation and Testing](EN-Installation-and-Testing) → [Webcam Demo Guide](EN-Webcam-Demo-Guide) |
| Use what I taught in my own program | [Integration Guide](EN-Integration-Guide) |
| Study the code | [Code Guide](EN-Code-Guide) → [Specification and Invariants](EN-Specification-and-Invariants) |
| Evaluate the results | [Results and Evaluation](EN-Results-and-Evaluation) → [Reproducing Experiments](EN-Reproducing-Experiments) |
| Contribute | [Roadmap and Contributing](EN-Roadmap-and-Contributing) |

## All pages

**Concepts**
1. [[Networking Primer|EN-Networking-Primer]]: the journey of a packet, DHCP, DNS, ARP, routing protocols and their counterparts in NRA
2. [[Brain and Routing Analogy|EN-Brain-and-Routing-Analogy]]: the analogy and its limits
3. [[Architecture|EN-Architecture]]: nodes, envelopes, recognition, two-speed learning, candidate concepts
4. [[NRA vs Neural Networks|EN-NRA-vs-Neural-Networks]]: where knowledge lives, how learning happens, traceability
5. [[Eye: ResNet and Memory|EN-Vision-Eye-and-Memory]]: the ResNet-50 eye, what a node stores, persistence
6. [[Use Cases|EN-Use-Cases]]: a factory example that works with little data

**Usage**

7. [[Installation and Testing|EN-Installation-and-Testing]]
8. [[Webcam Demo Guide|EN-Webcam-Demo-Guide]]
9. [[Code Guide|EN-Code-Guide]]
10. [[Reproducing Experiments|EN-Reproducing-Experiments]]

**Evidence and status**

11. [[Specification and Invariants|EN-Specification-and-Invariants]]
12. [[Results and Evaluation|EN-Results-and-Evaluation]] · [[Benchmarks on Standard Datasets|EN-Benchmarks]]
13. [[Status and Limitations|EN-Status-and-Limitations]]
14. [[Roadmap and Contributing|EN-Roadmap-and-Contributing]]

**Reference**

15. [[Glossary|EN-Glossary]]
16. [[Frequently Asked Questions|EN-FAQ]]
17. [[References|EN-References]]

## NRA at a glance

![In a network the address determines the destination; in the mind, the content does](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-05-network-and-mind.en.png)

*In a network the address determines the destination; in the mind, the content does (figure labels in Turkish).*

| Computer network | NRA |
|---|---|
| Router | Concept node |
| Route summary | Envelope (safe upper bound) |
| OSPF LSA | Summary advertisement to the parent |
| TTL | Depth limit |
| ICMP "destination unreachable" | "I don't recognise this" |
| `traceroute` | Decision trace |

## Article

The concept pages of this wiki were adapted into documentation form from the [article published on Celsus Hub](https://celsushub.com/tr/blog/tr-1d5790c1-93f1-408f-a990-7ce17c220a7c) (in Turkish): *"Bilgisayar Ağlarının Yönlendirme Mantığıyla Öğrenme: Sinirsel Yönlendirme Mimarisi (NRA)"* (Learning with the Routing Logic of Computer Networks: Neural Routing Architecture (NRA)).

## License

The code is licensed under [PolyForm Noncommercial 1.0.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE) and the documentation under [CC BY-NC-SA 4.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE-docs). Commercial use is not permitted.

## Other languages

[Türkçe](TR-Ana-Sayfa) · [Deutsch](DE-Home) · [Français](FR-Home) · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)
