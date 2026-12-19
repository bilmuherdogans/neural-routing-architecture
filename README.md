# NRA — Neural Routing Architecture

**Learning with the routing logic of computer networks.**

🌐 **Languages / Diller:** **English** · [Türkçe](README.tr.md) · Wiki: [Deutsch](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/DE-Home) · [Français](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/FR-Home) · [Español](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/ES-Home) · [中文](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/ZH-Home) · [العربية](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/AR-Home) · [日本語](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/JA-Home)

📖 **Documentation:** the full multilingual documentation lives in the [project wiki](https://github.com/bilmuherdogans/neural-routing-architecture/wiki) (also kept in this repository under [`wiki/`](wiki/)).

---

## What is NRA?

On the Internet, no single device knows the whole network. Each router keeps a local table and exchanges compact summaries with its neighbours, yet a packet still finds one destination among billions. NRA asks whether the same **decentralised routing logic** can be turned into a **learning model that routes by content instead of by address**.

In NRA:

- **Every concept is a node** with its own identity (no knowledge smeared across shared weights).
- Nodes **talk only to their neighbours** and publish a **safe upper bound ("envelope")** of the best score anything below them could reach. A branch whose bound is below the recognition threshold is never opened — pruning without the risk of missing the right concept.
- An observation is **routed hop by hop** to the concept it belongs to — or the system answers **"I don't recognise this"** (the counterpart of *destination unreachable*).
- Learning happens **while it is used**, at two speeds: encounters update node statistics immediately; new concepts are **born as candidates** from similar unrecognised observations and are promoted only after further evidence. The whole system is never retrained.
- Every decision leaves a **trace** of the nodes it passed through — like `traceroute`.

| Computer network | NRA |
|---|---|
| Router | Concept node |
| Route summary / aggregation | Envelope (safe upper bound) |
| OSPF LSA | Summary announcement to the parent |
| TTL | Depth limit |
| ICMP "destination unreachable" | "I don't recognise this" |
| `traceroute` | Decision trace |

## Webcam demo

A desk-top demo lets you teach objects to NRA with a webcam. A frozen, pre-trained **ResNet-50** acts as the *eye* (image → 2048 numbers → 64 numbers); **NRA learns and recognises** on top of those numbers. It runs on an ordinary CPU, images never leave the computer, and memory survives restarts (atomic state file). See the [Webcam Demo Guide](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Webcam-Demo-Guide). To use taught objects in your own program, see the [Integration Guide](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Integration-Guide).

## Current status — honest summary

NRA is a **research prototype (TRL 3)**: a working Python simulation, automated tests, and a camera demo.

| Question | What we measured |
|---|---|
| Is routing correct? | **Yes.** In all 6,100 tested queries NRA returned the same recognition result as an exhaustive search over all concepts. In a pre-built 10,000-concept graph this took on average 642 node visits per query (131 in the tighter-summary experimental arm). |
| Does named teaching work? | In a synthetic test where the user names objects, accuracy rose from 33 % to 88 % with the v0.2 extensions. A first real-camera session learned a bottle and a mug. |
| Does unsupervised learning work? | **Weak so far:** about 40 % at 100 categories and about 7 % at 1,000 categories in synthetic worlds. |
| Is it better than established methods? | **Not shown.** In a pre-registered comparison, COBWEB/CLASSIT scored higher at 100 categories (0.543 vs 0.424 with equal concept count). |
| How does it do on standard datasets? | **Behind the classical methods.** On CORe50 and OpenLORIS with frozen ResNet-50 features and names given, NRA scores 0.25 / 0.40 / 0.63 (CORe50 NC, CORe50 NI, OpenLORIS); Streaming LDA scores 0.82 / 0.82 / 0.98. The experimental **Advanced NRA** extension (off by default) reaches 0.73 / 0.73 / 0.61: level with nearest class mean on CORe50, worse on OpenLORIS. Without names it is 12–16 points behind DP-means. |
| Does cost scale sub-linearly? | **Open.** Visits are far fewer than exhaustive search but still grow almost proportionally with the number of concepts. |

Full numbers, protocols and caveats: [Benchmarks](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Benchmarks) · [Results and Evaluation](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Results-and-Evaluation) · [Status and Limitations](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Status-and-Limitations).

## Quick start

```bash
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python -m pip install -r requirements.txt
python -m pip install -e .        # installs the nra and comparison packages from src/
python -m pytest                  # core + comparison test suites
```

Webcam demo (needs `torch`, `torchvision`, `pillow` and the ResNet-50 weights):

> **To test NRA, use the Eye demo (ResNet-50): `python eye_server.py` in `apps/webcam-demo`, or double-click `start.cmd`, then open http://localhost:8766.** The eight-number demo on port 8765 is an older experiment kept for reference; it is not the one to test with.

```bash
python -m pip install -r requirements-demo.txt
curl -L https://download.pytorch.org/models/resnet50-0676ba61.pth -o apps/webcam-demo/eye_model/resnet50-0676ba61.pth
cd apps/webcam-demo
python eye_server.py              # then open http://localhost:8766
```

Details: [Installation and Testing](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Installation-and-Testing).

## Repository layout

| Path | Contents |
|---|---|
| [`src/nra/`](src/nra/) | The NRA core: graph, envelopes, recognition, learning, candidates, invariants, simulation harness |
| [`tests/`](tests/) | Core test suite (invariants, exact equivalence, reproducibility, v0.2 extensions) |
| [`apps/webcam-demo/`](apps/webcam-demo/) | Webcam demos: eight-feature demo (port 8765) and ResNet-50 eye demo (port 8766) |
| [`src/nra/experience/`](src/nra/experience/) | Experimental "Advanced NRA" extension (traces, identity hypotheses, undoable links, questions); off by default |
| [`benchmarks/`](benchmarks/) | CORe50 and OpenLORIS benchmarks against Streaming LDA, NCM, 1-NN and fine-tuning |
| [`src/comparison/`](src/comparison/) | Pre-registered comparison with COBWEB/CLASSIT and HNSW (protocol, implementations, scoring) |
| [`experiments/independent-checks/`](experiments/independent-checks/) | Independent verification scripts that re-derive reported numbers |
| [`experiments/v02-measurements/`](experiments/v02-measurements/) | v0.2 extension measurements |
| [`experiments/experience-layer/`](experiments/experience-layer/) | Advanced NRA measurements and the comparison with classical clustering |
| [`results/`](results/) | Numerical results (JSON / logs) behind the reports |
| [`docs/management-review/`](docs/management-review/) | Evidence-based assessment, evidence register, charts |
| [`docs/`](docs/) | Specification (v0.1 frozen, v0.2 draft), reports and the published article (Turkish) |
| [`wiki/`](wiki/) | Source of the multilingual wiki |

Not included on purpose: private camera images and recordings, live memory states, experiment logs, large intermediate simulation states (`*.pkl`), vendored binary packages and the ResNet-50 weights (download link above).

## Article

The concepts behind NRA are explained for a general audience in the (Turkish) article *"Bilgisayar Ağlarının Yönlendirme Mantığıyla Öğrenme: Sinirsel Yönlendirme Mimarisi (NRA)"*, published on [Celsus Hub](https://celsushub.com/tr/blog/tr-1d5790c1-93f1-408f-a990-7ce17c220a7c). A copy is in [`docs/article/celsushub/`](docs/article/celsushub/).

## Contributing

Criticism, independent re-runs and tests on your own data are the most valuable contributions. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Roadmap](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Roadmap-and-Contributing).

## License

- **Code:** [PolyForm Noncommercial 1.0.0](LICENSE) — free for research, education, personal and other non-commercial use; **commercial use is not permitted**.
- **Documentation, articles, reports, figures:** [CC BY-NC-SA 4.0](LICENSE-docs).
- Third-party components: see [NOTICE.md](NOTICE.md).

If you use NRA in research, please cite it — see [CITATION.cff](CITATION.cff).
