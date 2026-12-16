🌐 [Türkçe](TR-Kaynaklar) · **English**

# References

This page collects two kinds of sources: (1) the bibliography of the article the project owner published on Celsus Hub on 14 December 2026 (with the article's numbering, as is) and the "Önceki çalışmalar" (Prior work) list of the frozen specification; (2) the project documents in the repository, each with a one-line description and a link. Numbers in square brackets on the wiki pages (e.g. [6]) refer to the article references in the first table.

## Contents

1. [The article's bibliography](#1-the-articles-bibliography)
2. [The specification's prior work list](#2-the-specifications-prior-work-list)
3. [The article itself and its figures](#3-the-article-itself-and-its-figures)
4. [Project documents (`docs/`)](#4-project-documents-docstr)
5. [Code and measurement folders](#5-code-and-measurement-folders)

---

## 1. The article's bibliography

The bibliography in the article, in numerical order, is as follows. The citations are reproduced as written in the article.

| No. | Citation | Where it is used in the article | Wiki page |
|---|---|---|---|
| [1] | Azevedo, F. A. C. et al. (2009). Equal numbers of neuronal and nonneuronal cells make the human brain an isometrically scaled-up primate brain. *Journal of Comparative Neurology*, 513(5), 532–541. | About eighty-six billion neurons in the brain | [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) |
| [2] | Hebb, D. O. (1949). *The Organization of Behavior*. Wiley. | Viewing a concept as an assembly of neurons that become active together; knowledge being stored in connection strength | [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) |
| [3] | Teyler, T. J. and DiScenna, P. (1986). The hippocampal memory indexing theory. *Behavioral Neuroscience*, 100(2), 147–154. | The theory that the hippocampus serves as a kind of index for memories | [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) |
| [4] | Fisher, D. H. (1987). Knowledge acquisition via incremental conceptual clustering. *Machine Learning*, 2, 139–172. | COBWEB, the well-known method of incremental concept formation; comparison study | [Results and Evaluation](EN-Results-and-Evaluation) |
| [5] | Malkov, Y. A. and Yashunin, D. A. (2020). Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 42(4), 824–836. | HNSW, the widely used method for nearest-neighbour search; comparison study | [Results and Evaluation](EN-Results-and-Evaluation) |
| [6] | He, K., Zhang, X., Ren, S. and Sun, J. (2016). Deep residual learning for image recognition. *IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*. | The eye in the setup: ResNet-50 | [Eye, ResNet and Memory](EN-Vision-Eye-and-Memory) |
| [7] | McCloskey, M. and Cohen, N. J. (1989). Catastrophic interference in connectionist networks: The sequential learning problem. *Psychology of Learning and Motivation*, 24, 109–165. | A neural network may forget part of what it learned before when something new is added | [NRA vs Neural Networks](EN-NRA-vs-Neural-Networks) |

## 2. The specification's prior work list

The frozen specification (`docs/spec/nra-v0.1-specification.tr.md`, Section 18) additionally lists the sources for the comparison baselines and methods. According to the specification, citations marked "Doğrulandı" (Verified) were checked online during the work; the others ("Kontrol edilmeli", To be checked) should be checked before being carried into another document. The table below reproduces this list and its status markers as is.

| Topic | Source | Status in the specification |
|---|---|---|
| OSPF | J. Moy, *OSPF Version 2*, RFC 2328 (1998) | Verified |
| Synaptic plasticity | Magee & Grienberger, *Annu. Rev. Neurosci.* 43:95–117 (2020) | Verified |
| Hippocampal indexing | Teyler & DiScenna, *Behav. Neurosci.* 100(2):147–154 (1986) | Verified |
| Packet switching in the brain | Graham & Rockmore, *J. Cogn. Neurosci.* 23:267–276 (2011) | Verified |
| Communication in brain networks | Avena-Koenigsberger, Mišić & Sporns, *Nat. Rev. Neurosci.* 19:17–33 (2018) | Verified |
| Incremental concept hierarchy (COBWEB) | Fisher, *Machine Learning* 2(2):139–172 (1987) | Verified |
| Concept formation on numeric features (CLASSIT) | Gennari, Langley & Fisher, *Artificial Intelligence* 40:11–61 (1989) | To be checked |
| Graph-based approximate search (HNSW) | Malkov & Yashunin, *IEEE TPAMI* 42(4):824–836 (2020) | To be checked |
| Learned routing (Q-routing) | Boyan & Littman, *NIPS 6* (1994) | To be checked |
| Pruning by bounds | Guttman, R-trees, *SIGMOD* (1984); Ciaccia, Patella & Zezula, M-tree, *VLDB* (1997) | To be checked |
| Sequential predictive evaluation | Dawid, *J. R. Stat. Soc. A* 147(2):278–292 (1984) | To be checked |
| Reservoir sampling | Vitter, *ACM TOMS* 11(1):37–57 (1985) | To be checked |

> **Note:** **A systematic literature review that would establish NRA's place among related work has not yet been carried out**; the article states this explicitly and lists it among the next steps. See [[Status and Limitations|EN-Status-and-Limitations]].

## 3. The article itself and its figures

| File | Description |
|---|---|
| [`docs/article/celsushub/article.tr.html`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/article/celsushub/article.tr.html) | The HTML body of the article published on Celsus Hub on 14 December 2026 (in Turkish); the primary source for this wiki's concept pages |
| [`docs/article/celsushub/make_figures.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/article/celsushub/make_figures.py) | The script that generates the article's figures (SVG/PNG) |

The numbers in the file names match the figure numbers in the article (figure labels in Turkish):

| In the article | File | Caption | Wiki page |
|---|---|---|---|
| Figure 1 | `figure-01-domain-name.png` | The message exchange on the local network, in name resolution and in the connection before a page opens | [Networking Primer](EN-Networking-Primer) |
| Figure 2 | `figure-02-routing-table.png` | Longest prefix match in the routing table | [Networking Primer](EN-Networking-Primer) |
| Figure 3 | `figure-03-packet-journey.png` | The IP address stays constant end to end; the frame is rewritten at every hop | [Networking Primer](EN-Networking-Primer) |
| Figure 4 | `figure-04-ospf-adjacency.png` | Two OSPF routers first recognise each other, then compare their summary lists and request only the missing entries | [Networking Primer](EN-Networking-Primer) |
| Figure 5 | `figure-05-network-and-mind.png` | In a network the address determines the destination; in the mind, the content does | [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) |
| Figure 6 | `figure-06-recognition.png` | Recognition in NRA: a branch whose upper bound stays below the recognition threshold is not opened. The numbers are illustrative | [Architecture](EN-Architecture) |
| Figure 7 | `figure-07-ann-vs-nra.png` | In an artificial neural network knowledge is spread across the weights; in NRA every concept is a separate node | [NRA vs Neural Networks](EN-NRA-vs-Neural-Networks) |
| Figure 8 | `figure-08-resnet.png` | ResNet perceives, NRA learns and recognizes | [Eye, ResNet and Memory](EN-Vision-Eye-and-Memory) |
| Figure 9 | `figure-09-where-is-the-mug.png` | What is learned is not a picture but a small summary held inside the mug node itself | [Eye, ResNet and Memory](EN-Vision-Eye-and-Memory) |
| Figure 10 | `figure-10-visits.png` | Mean number of nodes visited per query in a pre-built network of 10,000 concepts | [Results and Evaluation](EN-Results-and-Evaluation) |

An SVG version of each figure is also in the same folder.

## 4. Project documents (`docs/`)

| Document | One-line description |
|---|---|
| [`nra-v0.1-specification.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/spec/nra-v0.1-specification.tr.md) | The core design contract (technical specification), version 0.1.0, frozen (15 November 2026); nodes, messages, recognition, learning, memory, 15 invariants and the experimental protocol |
| [`nra-v0.2-specification-draft.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/spec/nra-v0.2-specification-draft.tr.md) | The 0.2 draft of the specification (0.2.0-rc4, 22 November 2026); not frozen |
| [`v0.1-simulation-report.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.1-simulation-report.tr.md) | Turning the specification into a working simulation, and the results of the Section 15.2 measurements (15 November 2026) |
| [`nra-article-draft.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/article/nra-article-draft.tr.md) | The technical article describing the architecture, the simulation and the findings in full (15 November 2026); PDF version [`nra-article-draft.tr.pdf`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/article/nra-article-draft.tr.pdf), figures in `draft-figures/` |
| [`nra-for-everyone.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/guides/nra-for-everyone.tr.md) | A description of the project that requires no technical knowledge (15 November 2026) |
| [`neural-routing-architecture.tr.pdf`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/article/neural-routing-architecture.tr.pdf) | A four-page theoretical concept note (15 November 2026); one of the source documents of the specification |
| [`comparison-report.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/comparison-report.tr.md) | Comparison report against existing methods: COBWEB/CLASSIT, HNSW and the combination of the two (specification §15.3) |
| [`v0.2-improvement-proposal.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.2-improvement-proposal.tr.md) | The 0.2 improvement proposal package (P1–P6); approved and implemented (22 November 2026), enabled by flags |
| [`webcam-trial-guide.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/guides/webcam-trial-guide.tr.md) | Guide to teaching and testing with the `apps/webcam-demo/` camera setup |

## 5. Code and measurement folders

| Folder | Content |
|---|---|
| [`src/nra/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/nra) | The Python package of the NRA simulation (specification 0.1.0 and the flagged 0.2 extensions). Module map: [Architecture](EN-Architecture), [Code Guide](EN-Code-Guide) |
| [`tests/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/tests) | Automatic tests (invariants, equivalence with exhaustive search, reproducibility, etc.) |
| [`apps/webcam-demo/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/apps/webcam-demo) | The camera-based demo setup (the first 8-number eye and the ResNet-50 eye) |
| [`results/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/results) | Experiment outputs (JSON and summary tables) |
| [`src/comparison/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/comparison) | Protocol and scripts of the COBWEB/HNSW comparison study |
| [`experiments/v02-measurements/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/experiments/v02-measurements) | Measurement scripts and raw results of the 0.2 proposals |
| [`experiments/independent-checks/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/experiments/independent-checks) | Audit scripts and their outputs that independently recompute the results in the reports |
| [`docs/management-review/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/docs/management-review) | Management review package |

## See also

- [[Home|EN-Home]]
- [[Specification and Invariants|EN-Specification-and-Invariants]]
- [[Results and Evaluation|EN-Results-and-Evaluation]]
- [[Reproducing Experiments|EN-Reproducing-Experiments]]
- [[Code Guide|EN-Code-Guide]]
- [[Glossary|EN-Glossary]]
