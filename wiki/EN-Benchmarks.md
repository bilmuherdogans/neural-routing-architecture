🌐 [Türkçe](TR-Kiyaslama-Testleri) · **English**

# Benchmarks on Standard Datasets

This page reports how NRA does on two public continual-learning datasets, next to well-known methods, and what the experimental **Advanced NRA** extension changes. Measured 17–19 December 2026. The short version:

- With names given during teaching, **Advanced NRA reaches the level of a nearest-class-mean classifier on CORe50** (0.73, up from 0.25–0.40 for basic NRA), but it **does not beat Streaming LDA anywhere**, and on **OpenLORIS it is below basic NRA and below every classical method**.
- Without names, which is what the extension was designed for, **simple classical clustering is better**.

Harness and raw numbers: [`benchmarks/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/benchmarks), [`results/benchmarks/RESULTS.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/results/benchmarks/RESULTS.md), [`experiments/experience-layer/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/experiments/experience-layer).

---

## 1. Two terms

| Term | Meaning |
|---|---|
| **Basic NRA** | The NRA core with the 0.2 extensions, as used by the Eye page (port 8766). |
| **Advanced NRA** | Basic NRA plus the experience extension in [`src/nra/experience/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/nra/experience): short-lived traces, identity hypotheses, link reliability, undoable links, and questions to the user. **Off by default**; it is a research extension, not part of the specification, and has not been verified independently. On the Eye page it is switched on with `NRA_EXPERIENCE=1`. |

Advanced NRA does not change recognition evidence, thresholds, envelopes or pruning in the core. It keeps its own identity memory next to the concept graph and talks to the core through the "same thing" token of draft 0.2.

## 2. Setting

Every learner gets the **same frozen features**: the 2048 numbers of the ImageNet ResNet-50 used by the Eye page. Nothing is fine-tuned, so the comparison is about how each method learns from the stream.

| Dataset | Protocol | Training images used | Test images | Classes |
|---|---|---:|---:|---:|
| CORe50 | NC (new classes arrive in batches), run 0 | 4,000 | 44,972 | 50 |
| CORe50 | NI (new sessions of the same classes), run 0 | 4,000 | 44,972 | 50 |
| OpenLORIS-Object | IROS 2019 protocol | 25,110 | 20,295 | 69 |

Teaching follows the Eye page: 10 images per showing, the object's name given with each showing. Accuracy is the share of all test images answered correctly; "I don't know" counts as wrong. One run per protocol.

## 3. Named teaching

| Method | CORe50 NC | CORe50 NI | OpenLORIS |
|---|---:|---:|---:|
| Streaming LDA (Hayes & Kanan 2020) | 0.821 | 0.821 | 0.983 |
| Linear layer, joint training (upper bound, not streaming) | 0.806 | 0.801 | 0.974 |
| 1-nearest neighbour, stores every image | 0.686 | 0.686 | 0.993 |
| Nearest class mean | 0.740 | 0.740 | 0.795 |
| Linear layer fine-tuned on the stream, no replay | 0.087 | 0.707 | 0.830 |
| **Advanced NRA** | **0.732** | **0.730** | **0.610** |
| Advanced NRA, forced choice | 0.751 | 0.749 | 0.634 |
| Basic NRA ("known" answers only) | 0.253 | 0.403 | 0.628 |
| Basic NRA, available candidate | 0.331 | 0.466 | 0.676 |
| Eye sample memory, forced choice | 0.668 | 0.667 | 0.690 |
| Eye page, the answer shown on screen | 0.219 | 0.225 | 0.383 |

Advanced NRA answered 94 % of the CORe50 questions and 90 % of the OpenLORIS questions; basic NRA answered 42 %, 48 % and 70 %.

**How to read this**

- **CORe50.** Advanced NRA is level with nearest class mean, ahead of 1-NN, and 9 points behind Streaming LDA. In the hard NC protocol its accuracy did not fall as new classes arrived.
- **OpenLORIS.** Advanced NRA is slightly below basic NRA and far below the classical methods. Its accuracy moved between 0.62 and 0.72 during training and dropped to 0.59 after the last batch. A likely cause is that an identity keeps at most 64 traces while OpenLORIS shows each object about 120 times, so older environments fall out of memory. **This was not measured**, and the limit was not tuned on the test set.
- **Where the gain comes from.** In all three protocols the core's own recognition path inside Advanced NRA returned exactly the recorded basic-NRA result. With names, the extension does not change what the concept graph learns; the gain comes from the extension's own identity memory, which behaves much like a class mean.
- The Eye page's shown answer is low because the page abstains when unsure; when it does answer it is right 94–97 % of the time.

## 4. Learning without names

A smaller test: 50 objects, 400 showings of 3 frames each, 1,200 question frames, on recorded 64-number eye features of CORe50 and OpenLORIS. No names are given. "Blocked" shows each object's views together; "mixed" interleaves objects. The score counts a right answer only when it comes from a group that holds at least 6 teaching frames, mostly of one object. Plain accuracy would reward a method that simply keeps every showing as its own group.

| Method | CORe50 blocked | CORe50 mixed | OpenLORIS blocked | OpenLORIS mixed |
|---|---:|---:|---:|---:|
| DP-means | 30.8 | 27.3 | 50.9 | 49.7 |
| Agglomerative (average linkage, batch) | 31.2 | 31.7 | 51.1 | 50.2 |
| Sequential k-means (number of objects given) | 33.2 | 24.4 | 54.4 | 43.2 |
| Leader-follower | 11.8 | 19.3 | 37.1 | 38.2 |
| COBWEB/CLASSIT (frozen setting K1; it formed a single group) | 2.0 | 2.0 | 2.0 | 2.0 |
| **Advanced NRA** | **15.9** | **17.7** | **34.5** | **38.3** |
| Advanced NRA + 40 answered questions | 17.9 | 4.9 | 41.8 | 22.0 |
| Basic NRA | 18.2 | 22.8 | 33.4 | 36.9 |
| *With names, for scale:* nearest class mean | 74.4 | 74.4 | 83.4 | 83.4 |
| *With names, for scale:* Streaming LDA | 84.1 | 84.1 | 97.9 | 97.9 |

Values are percentages. Thresholds of the classical methods were chosen on the other dataset, not on the one being scored.

**How to read this**

- Advanced NRA is 12–16 points behind DP-means and agglomerative clustering. It is too cautious about joining showings: for 400 showings it ends with 255–356 separate identities.
- Advanced NRA is not better than basic NRA here. The extension's goal, better learning without names, **has not been reached**.
- Answering 40 of its questions helps when objects are shown in blocks and hurts when they are interleaved.

## 5. Limits

- One run per protocol; 10 images per showing. The run that uses every training image was not completed for NRA.
- The Advanced NRA figures in Section 3 come from the logs in `experiments/experience-layer/results/big_*.log`; the per-run JSON files were not written.
- These runs were made just before the core in the working copy was brought level with this repository. The one difference that mattered (a shadowed variable in `learning.py`) had already been fixed, and the basic-NRA path reproduced the recorded numbers exactly. The runs were not repeated afterwards.
- The unnamed test uses a 50-object sample whose sampling files are not in the repository, so Section 4 cannot be reproduced from the repository alone.
- One backbone (ResNet-50, ImageNet). Stream-51 could not be downloaded in December 2026.
- Advanced NRA has not been tried with a real camera.

## 6. Reproducing

```bash
pip install -r requirements-demo.txt
export NRA_DATA=~/nra-datasets
python benchmarks/features.py core50:NI:0 core50:NC:0 openloris:iros   # hours on a CPU; resumable
python benchmarks/run.py core50:NC:0 --methods ncm,slda,knn,naive,offline --per-showing 10
python benchmarks/run.py core50:NC:0 --methods eye --per-showing 10
python experiments/experience-layer/big_test.py core50:NC:0 --per-showing 10
python benchmarks/report.py
```

Dataset sources and licences are listed in [`benchmarks/README.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/benchmarks/README.md). No dataset file is stored in the repository.

## See also

- [[Results and Evaluation|EN-Results-and-Evaluation]]
- [[Status and Limitations|EN-Status-and-Limitations]]
- [[Reproducing Experiments|EN-Reproducing-Experiments]]
- [[Home|EN-Home]]
