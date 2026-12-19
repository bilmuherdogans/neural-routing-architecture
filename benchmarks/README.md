# Benchmarks on standard continual-learning datasets

This folder measures the Eye (the webcam page on port 8766) and NRA on three public datasets that the
continual-learning field uses, next to well-known methods, under the same conditions. Results:
[`results/benchmarks/RESULTS.md`](../results/benchmarks/RESULTS.md) and the wiki page
[Benchmarks](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Benchmarks).

## What is compared

All learners get the **same frozen features**: the 2048 numbers of the ImageNet ResNet-50 the Eye page uses, computed
with the page's own preprocessing (224×224 bilinear resize, ImageNet normalisation). Nothing is fine-tuned. This is the
usual "streaming learning on a frozen backbone" setting (for example Hayes & Kanan, *Lifelong Machine Learning with
Deep Streaming Linear Discriminant Analysis*, CVPRW 2020), so the comparison is about **how each method learns from
the stream**, not about the backbone.

| Learner | What it is |
|---|---|
| `offline` | Linear layer trained on all training data at once (10 shuffled epochs). Upper bound, not a streaming method. |
| `knn` | 1-nearest neighbour over every training image (cosine). Strong but stores everything. |
| `slda` | Streaming LDA (Hayes & Kanan 2020): class means plus one shared covariance, shrinkage 1e-4. |
| `ncm` | Nearest class mean (cosine). |
| `naive` | Linear layer fine-tuned on the stream without replay. Shows catastrophic forgetting. |
| `gelismis` | Advanced NRA: the same brain with the experimental `nra.experience` extension switched on. Not in `run.py`; run it with `python experiments/experience-layer/big_test.py <protocol> --per-showing 10`. |
| `eye` | The Eye page's brain as shipped (`GozBrain`: VisualMemory with 48 views per object, plus NRA 0.2 settings), taught with names, scene closed every 3 teachings (the page's default). |

One `eye` run gives five answers:

- **page**: what the page would show. "I don't know" and "not sure" count as wrong; the table also shows how often it
  answered and how accurate those answers were.
- **memory** / **memory-best**: the Eye's sample memory alone; `memory-best` is its closest object even when unsure
  (forced choice, like the baselines).
- **nra** / **nra-best**: NRA's own answer, without the Eye's sample memory.

Measures: final accuracy on the whole test set; **forgetting** (for each class, its best accuracy during the stream
minus its accuracy at the end, averaged; measured on every 10th test image); stored vectors; comparisons per query
(for NRA: graph nodes visited); learning time per image on this machine's CPU.

## Datasets and protocols

| Dataset | Protocol used | Source | Licence |
|---|---|---|---|
| CORe50 (Lomonaco & Maltoni, CoRL 2017) | NI (8 batches of new sessions, 50 objects) and NC (10 objects, then 5 new per batch), run 0; test = sessions 3, 7, 10 | `core50_128x128.zip` and `batches_filelists.zip` from http://bias.csr.unibo.it/maltoni/download/core50/ and https://vlomonaco.github.io/core50/ | CC BY 4.0 |
| OpenLORIS-Object (She et al., ICRA 2020) | IROS 2019 lifelong-robotic-vision protocol: 69 objects, 12 batches over illumination, occlusion, object size and clutter | `train.zip`, `test.zip`, `batches_filelists.zip` from the Avalanche library's mirror `http://vps.continualai.org/data/openloris/` (checksums from Avalanche) | see the dataset's terms of use; research use |
| Stream-51 (Roady et al., CVPRW 2020) | class-instance ordering, seed 10, evaluated every 10 classes; novel test classes measure "I don't know" | `Stream-51.zip` from https://github.com/tyler-hayes/Stream-51 | code MIT; see the dataset page |

**Stream-51 could not be downloaded** in December 2026: the official host `klab.cis.rit.edu` no longer resolves, the
older Google Drive copy is gone, and Avalanche and Continuum point to the same dead address. The loader is written and
follows the official ordering code; put `Stream-51.zip` in `NRA_DATA/stream51/` and run the commands below.

No dataset file is stored in this repository. No downloaded pickle file is ever loaded: protocols come from the
datasets' plain-text file lists (or Stream-51's JSON).

## Running

```bash
pip install -r requirements-demo.txt          # torch, torchvision, pillow (CPU is enough)
export NRA_DATA=~/nra-datasets                # or set it in PowerShell: $env:NRA_DATA = "$HOME\nra-datasets"
python benchmarks/features.py core50:NI:0 core50:NC:0 openloris:iros     # hours on a CPU; resumable
python benchmarks/run.py core50:NI:0 --methods ncm,slda,knn,naive,offline
python benchmarks/run.py core50:NI:0 --methods eye
python benchmarks/report.py
python -m unittest benchmarks/test_benchmarks.py
```

`--stride k` keeps every k-th training frame of each batch. The results say which stride was used.

## Limits of this comparison

- One backbone (ResNet-50, ImageNet). Stronger backbones raise every row; the ranking between rows is what matters.
- One run (run 0, seed 0) per protocol unless the results file says otherwise; CPU timings are only an order of
  magnitude.
- The Eye keeps at most 48 views per object, by design; `knn` keeps all of them.
- The Eye page allows 64 objects. OpenLORIS has 69, so the limit is raised for that run, and the results say so.
