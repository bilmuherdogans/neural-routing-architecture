🌐 [Türkçe](TR-Sonuclar-ve-Degerlendirme) · **English**

# Results and Evaluation

This page collects every result measured for NRA so far, together with the file each number comes from. The results fall into four groups: the v0.1 simulation (synthetic worlds), a comparison against COBWEB/CLASSIT and HNSW under a pre-registered protocol (synthetic), the v0.2 extensions (a synthetic image test), and real-camera trials (single sessions). Short verdict: routing works correctly on every query tested; teaching with names gives a clear gain; but NRA has **not been shown** to be better than established methods, and learning without names is weak. The groups were measured under different conditions; do not link their numbers directly to one another.

IDs in square brackets (for example [D-05]) are evidence rows in [`docs/management-review/NRA_EVIDENCE_REGISTER.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/management-review/NRA_EVIDENCE_REGISTER.md). To reproduce: [[Reproducing Experiments|EN-Reproducing-Experiments]].

The charts on this page are taken from the management review package (chart labels in Turkish).

---

## 0. Reading rules

| Evidence group | Data | Repetitions | Confidence |
|---|---|---|---|
| A. v0.1 simulation | Synthetic worlds, 16 hand-defined features | 5 test seeds (2000–2004); 5 and 3 for learning | High |
| B. Comparison | The same synthetic worlds | 10 test seeds (9000–9009), single use | High |
| C. v0.2 extensions | Synthetic object shapes passed through ResNet-50 (48 + 12) | Single run, single stream order | Medium |
| D. Real camera | Desktop, single user | One session each | Low |

- "Accuracy" does not mean the same thing everywhere. In the synthetic world, "true-category accuracy" (strict) ties a concept to a category through the **majority mapping rule** (Section 2.3). In the image test, accuracy means giving the correct name.
- Synthetic results do not generalize to real data ([`docs/reports/comparison-report.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/comparison-report.tr.md), Section 7).

---

## 1. v0.1 simulation

Source: [`docs/reports/v0.1-simulation-report.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.1-simulation-report.tr.md) (Sections 1, 8, 9); raw outputs in `results/run_full/` (`summary.md` and JSON). Specification 0.1.0, parameters frozen; no parameter was tuned on the test worlds.

### 1.1 Exactness: same result as exhaustive search [D-01]

In the exact regime (unlimited budget), NRA's result was compared with exhaustive search, which examines every concept one by one.

| Graph | Concepts | Seeds × queries | Equivalent |
|---|---|---|---|
| Constructed (DAG) | 100 | 5 × 300 | 1500 / 1500 |
| Constructed | 1,000 | 5 × 300 | 1500 / 1500 |
| Constructed | 10,000 | 5 × 300 | 1500 / 1500 |
| Learned, 100-category world | 79–92 | 5 × 200 | 1000 / 1000 |
| Learned, 1,000-category world | 89–145 | 3 × 200 | 600 / 600 |
| **Total** | | | **6100 / 6100** |

Source: simulation report Section 8; `results/run_full/constructed_*.json` (`exact.equivalent_rate = 1.0`).

### 1.2 Scaling: visits and hops [D-02]

Exact regime, constructed graphs, mean of 5 seeds (simulation report 9.1):

| Concepts | Visits per query | Ratio to exhaustive search | Hops (no aggregation) | Hops (full aggregation) |
|---|---|---|---|---|
| 100 | 8.8 | 8.8% | 33.9 | 30.7 |
| 1,000 | 72.4 | 7.2% | 441.7 | 302.3 |
| 10,000 | 642.1 | 6.4% | 5,819.6 | 2,916.2 |

- The growth exponent of visits is **α = 0.94 ± 0.07**: only slightly below exhaustive search, i.e. it grows almost linearly with the number of concepts.
- The hop exponent of control messages is **1.13 ± 0.08** (no aggregation, the frozen default): above linear. If relays are fully aggregated it is 1.00.
- The same protocol with the true subtree maximum (oracle bound) would give α ≈ 0.32. According to the report, the bottleneck is not the protocol but the looseness of the box envelope.
- **Experimental arm** (partitioned functional envelope, best branch first; 14.12 in the 0.2 draft, awaiting approval): at 10,000 concepts, visits drop from 640 to **131** and the exponent from 0.94 to 0.74. The cost is 16.5 times more envelope memory per entry (report Section 1, item 8).

![G2/G7 Number of concepts and query cost](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/management-review/charts/g2_g7_concept_query_cost.en.png)

*G2/G7: constructed graphs; source `results/run_full/constructed_*.json`.*

### 1.3 Budgeted regime

The target "≥ 95% Recall@1 at lower cost" **did not hold in the production arm**. For example, at 10,000 concepts a budget of 128 gives Recall@1 of 0.012; the budget that reaches 100% (32→1024, iterative) costs 1,563 visits, more expensive than the exact regime (642). Source: simulation report 9.3.

### 1.4 Incremental (unnamed) learning [D-03, D-04]

| World | Encounters | Concepts learned | DCR | Accuracy (strict) | Source |
|---|---|---|---|---|---|
| 100 categories (5 seeds) | 10,000 | 86.4 ± 5.7 | 0.497 | 0.397 ± 0.045 | Report 9.5 |
| 1,000 categories (3 seeds) | 40,000 | 124.7 ± 31.0 | 0.305 | 0.070 ± 0.039 | Report 9.5 |

- In the same worlds, a graph **constructed** from the true hierarchy reaches an accuracy of 0.855 (100 categories). The low accuracy comes from the learned concepts, not from the search.
- DCR ≈ 0.50: roughly half of the concepts born were opened for a category that already had a concept (duplicate concept).
- With 1,000 categories, 49% of encounters remained in the unexplained region.
- No multi-parent concept ever formed in the learned graphs [B-15].
- The value for 100 categories in the comparison report is 0.424; the difference comes from the seed set (simulation: 5 seeds; comparison: 10 separate test seeds) — `NRA_TECHNICAL_ASSESSMENT.md` 6.2.

![G8 Learning process](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/management-review/charts/g8_learning_process.en.png)

*G8: number of concepts and visits; the raw record contains no accuracy-over-time curve. Source `results/run_full/learned_*.json`.*

### 1.5 Retention of old knowledge [D-07]

Categories were spread over the first half of the stream (3 seeds). The lenient accuracy of categories introduced early fell from **0.735 → 0.523** as new categories arrived (3,000 → 12,000 encounters). The report attributes part of this to new concepts sharing the region of old concepts; whether there is permanent degradation was not separated out (report 9.7). The claim "learns without disrupting the old" is not supported by these data.

### 1.6 Association and the lift bound [D-08, B-10]

- Coverage of the lower confidence bound of lift is below the nominal 95%: `DIRECT` 0.71, `SUBTREE` 0.86 (development worlds only; report 9.9).
- The **benefit** of association and episodic memory was not measured; the specification defines no metric for it (report 9.8).

### 1.7 The simulation's own verdict

> "Birincil hipotez bu deneylerde güçlü biçimiyle desteklenmedi." ("The primary hypothesis was not supported in its strong form in these experiments.") — `v0.1-simulation-report.tr.md`, Section 1

Exactness and "fewer visits" were achieved; sublinear growth is weak, coordination cost is unfavourable, and the budgeted target was not met.

---

## 2. Comparison with COBWEB/CLASSIT and HNSW

Source: [`docs/reports/comparison-report.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/comparison-report.tr.md); raw numbers `results/comparison/test/summary.json`; protocol `src/comparison/PROTOCOL.md`.

### 2.1 Protocol

- **Baselines:** COBWEB/CLASSIT (incremental concept hierarchy), HNSW (approximate nearest-neighbour search) and a combination of the two (HNSW over COBWEB concepts).
- **Baseline validation:** Both baselines were written for this work and cross-checked against off-the-shelf libraries before the runs. The COBWEB code built exactly the same tree as `concept_formation` (0.3.9) with `cutoff = 0`; the HNSW code gave results on par with faiss (1.16.0) (report 2.2).
- **Seeds:** development 1000–1003; test 9000–9009, **first and only use**.
- **Freezing:** choices were frozen on 16 November 2026 at 16:50:12. After testing, no setting was changed and no result was looked at and then re-run.
- **None of NRA's parameters were tuned.** NRA was run unmodified from the `src/nra/` package.
- **Thresholds (written before the runs):** ± 0.05 for accuracy; 0.80 and 1.25 for the cost ratio; ± 0.10 for the growth exponent.
- **Equal conditions:** the same encounters in the same order; the same scorer (each hierarchy is converted into an NRA-style graph and scored with NRA's evidence). Two readings for learning: **K1** equal number of concepts (the COBWEB tree is pruned down to NRA's concept count), **K2** equal memory. A baseline may not use more resources than NRA.

### 2.2 Verdict table: learning [D-04, D-05]

Mean ± standard deviation over 10 test seeds; strict accuracy.

| World | NRA | COBWEB K1 (equal concepts) | COBWEB K2 (equal memory) | Labelled reference (majority mapping) | Protocol verdict |
|---|---|---|---|---|---|
| 100 categories, 10,000 encounters | **0.424 ± 0.045** (86 concepts) | 0.543 ± 0.037 | 0.639 ± 0.031 (1,678 concepts) | 0.515 ± 0.036 | **NRA worse** |
| 1,000 categories, 40,000 encounters | **0.069 ± 0.016** (122 concepts) | 0.115 ± 0.023 | 0.063 ± 0.076 (557 concepts) | 0.497 ± 0.018 | **equal** (see caveat) |

**The "equal" label at 1,000 categories does not show equivalence** (report Section 1 and 3.2):

- COBWEB in the K2 setting **got stuck at the root in 8 of 10 seeds**: 39,494–39,928 of the 40,000 encounters stayed at the root and no tree could be built. This row is not a comparison against a working COBWEB tree.
- In the K1 reading, NRA's 122 concepts put a ceiling of at most 0.122 on accuracy. COBWEB is still above NRA in 10 of 10 seeds (difference −0.046 [−0.053; −0.039]); because the difference fell below the threshold, it received the "equal" label.
- The other frozen COBWEB tree gives **0.562 ± 0.024** under the same memory limit (not part of the verdict; with the same threshold it would be "NRA worse").
- A COBWEB tuned separately at this scale gives 0.424 ± 0.136 with the same memory. This is not an equal condition; NRA was not tuned at this scale.
- The verdict is flagged "scorer-dependent": COBWEB's own classification gives 0.116 ± 0.077.

![G3 Method comparison](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/management-review/charts/g3_method_comparison.en.png)

*G3: source `results/comparison/test/summary.json` (soru1); test seeds 9000–9009.*

![G1 Number of categories and accuracy](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/management-review/charts/g1_category_accuracy.en.png)

*G1: at 1,000 categories, the "same memory" COBWEB setting failed to build a tree in 8 of 10 seeds.*

### 2.3 Accuracy figures depend on the mapping rule

All "accuracy" figures in this section were measured with the majority rule, which maps a concept to **the most frequent category among the encounters written to its subtree**. This rule affects the figures considerably (report Sections 3.3 and 7):

- On the same data, the reference that knows the labels scores **0.659 with identity mapping** and **0.515 with majority mapping** (100 categories); at 1,000 categories, 0.658 versus 0.497.
- 28% (100 categories) and 31% (1,000 categories) of the probes come from categories that never appear in the stream; under this rule they cannot be counted as correct in any learned graph. The upper bound on accuracy is therefore 0.721 and 0.694.
- The rule rewards a method that keeps many small nodes. In K2, COBWEB's high accuracy costs 1,678 concepts and a duplicate-concept rate of 0.96; in NRA that rate is 0.43.
- The rule was applied identically to all methods. Even so, a figure such as "NRA is 42% accurate" should not be quoted without stating the rule.

The report's method/data decomposition: at 100 categories, NRA is 0.119 below COBWEB with the same number of concepts; **at least 0.119** of the low accuracy comes from the method.

### 2.4 Verdict table: search cost [D-06]

10,000 concepts, at the 0.95 Recall@1 point (report Section 1, items 5–8):

| Configuration | Score computations / query | Ratio vs HNSW (334) [95% CI] | Verdict |
|---|---|---|---|
| NRA-Ü (current design) | 2,765 | 8.28 [7.92; 8.65] | **NRA worse** |
| NRA-D (experimental arm) | 403 | 1.21 [1.16; 1.26] | Equal on score computations; NRA better on node expansions (0.27). **Unit-dependent** |

- Growth exponent (score computations, 100–10,000 concepts): NRA-Ü 0.93, NRA-D 0.57, HNSW 0.33. Both NRA configurations grow faster than HNSW.
- Index memory per concept: NRA-Ü 68, NRA-D 1,112, HNSW 50 numbers. NRA-D uses about 22 times as much index memory to catch up with HNSW.
- NRA-D's node-expansion result depends on how HNSW is counted; with the second HNSW setting the node-expansion ratio is 3.97 (NRA worse).
- **Exact regime:** NRA guarantees the same result as exhaustive search; HNSW is an approximate search. Cost of the exact regime relative to HNSW's 0.99 point: NRA-Ü 2.66 (worse), NRA-D 0.56 (better). The guarantee itself did not enter the numerical verdict.

### 2.5 Combination (COBWEB + HNSW)

| World | Accuracy difference (NRA − combination) | Score-computation ratio | Verdict |
|---|---|---|---|
| 100 categories | −0.221 (NRA-Ü), −0.217 (NRA-D) | 0.25 / 0.21 | Trade-off |
| 1,000 categories | 0.002 / 0.005 | 0.35 / 0.27 | NRA better — but both sides have very low accuracy (0.065 and 0.063), and the combination's tree is stuck at the root in 8 of 10 seeds |

### 2.6 The report's conclusion

According to the concluding paragraph in Section 1 of the report, NRA did not outperform existing methods on accuracy in this comparison, nor on search cost for large concept sets. Where NRA came out ahead: the exact-regime guarantee; query cost at around a hundred concepts; far fewer, and less duplicated, concepts than COBWEB with the same memory. NRA-specific capabilities (association, episodic memory, distributed operation) were not measured in this comparison.

---

## 3. v0.2 extensions (P1–P6)

Source: [`docs/reports/v0.2-improvement-proposal.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.2-improvement-proposal.tr.md), Section 8; raw results `experiments/v02-measurements/measure_test.json`, `measure_development.json`, `measure_demo_multi_object_test.json`, `p4_synthetic_100.json`, `p4_synthetic_1000.json`; pre-registered criteria `experiments/v02-measurements/STAGE0_freeze.json`.

**How it was measured:** 48 synthetic objects + 12 new, untaught objects. The images were passed through the ResNet-50 eye; the objects are not real but generated shapes. The test set was generated from a separate catalogue and run **once**. Only NRA was measured (no exemplar memory). Single run, single stream order.

### 3.1 Main result [D-09, D-10]

| Measure | 0.1.0 | 0.2 (demo setting) |
|---|---|---|
| **Named teaching:** test accuracy | 0.333 | **0.875** |
| Named: single-concept-per-object rate | 0.333 | 1.000 |
| Named: false "I recognise this" on a new object | 0.889 | 0.861 |
| **Unnamed teaching:** test accuracy | 0.333 | **0.281** |
| Unnamed: false "I recognise this" on a new object | 0.889 | 0.944 |
| Observation time, mean / max (named) | 3 ms / 38 ms | 18 ms / 155 ms |

On the development set: named 0.276 → 0.885; unnamed 0.276 → 0.234.

![G4 Version comparison](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/management-review/charts/g4_version_comparison.en.png)

*G4: source `experiments/v02-measurements/measure_test.json`; single run; 0.1.0 cannot use the name, so its value in the "named" column is the same as unnamed.*

**How to read it** (`NRA_TECHNICAL_ASSESSMENT.md`, Section 7): most of the 0.33 → 0.88 difference comes from using a piece of information (the name) that 0.1.0 could not use. This is not "better learning under the same conditions". Under the same conditions (unnamed), 0.2 is slightly worse. Rejecting an untaught object is weak in both versions.

### 3.2 Item by item

| Item | What | Result | In the demo |
|---|---|---|---|
| P2 | Name = "same thing" signal | Passed (single-concept rate 1.00) | on |
| P3 | Fast provisional concept | Passed (first recognition at the 5th teaching in the phone sequence) | on |
| P4 | Candidate queue | Partially (below) | on |
| P6 | Strong background prior | Partially: phone passed; the false-recognition criterion on new objects was exceeded (0.861) | on |
| P1 | Within-concept exemplar evidence | Failed; harmful in the unnamed stream | off |
| P5(a), P5(b) | Dimension weighting, input width | Failed | off |

**Phone sequence** (development data, a single recorded sequence) [D-13]: recognised after teaching 7/24 (0.1.0) → 20/24 (0.2 unnamed) → 24/24 (0.2 named).

**Candidate queue (P4), synthetic world** [D-12] — development seeds only:

| World | Seed | Before → after |
|---|---|---|
| 100 categories | 1000 | accuracy 0.454 → 0.518 |
| 100 categories | 1001 | accuracy 0.406 → 0.480 |
| 1,000 categories | 1000 (single seed) | unexplained rate 0.613 → 0.057; concepts 94 → 259; accuracy 0.055 → 0.178; time 141 s → 806 s |

Not validated with test seeds. In the multi-object unnamed image test, P4 brings no gain (0.333 → 0.333).

![G9 Candidate queue](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/management-review/charts/g9_candidate_queue.en.png)

*G9: source `experiments/v02-measurements/p4_sentetik_*.json`; development seeds only.*

### 3.3 Why is the agreement rule off? [D-14]

In the camera application, the answer on screen comes from the exemplar memory. If the `NRA_AGREEMENT_UPGRADE` rule in `eye_core.py` is turned on, an "emin değilim" ("I'm not sure") answer is upgraded to "tanıyorum" ("I recognise this") when the exemplar memory and NRA give the same name. Measurement (`measure_demo_multi_object_test.json`, synthetic test set, named teaching):

| Measure | Rule off (as shipped) | Rule on |
|---|---|---|
| "I recognise this" and correct name | 0.531 | 0.870 |
| "I'm not sure" | 0.469 | 0.125 |
| **False "I recognise this" on a new object** | **0.028** | **0.472** |

Correct recognition increases, but the rate of saying "I recognise this" to a never-taught object rises about 17-fold. The rule was therefore shipped off; turning it on is the document owner's decision.

---

## 4. Real-camera trials

All of these are **single sessions by a single user**. The results indicate a direction; they do not deliver a verdict. Camera images and experiment logs are personal data and are therefore not in the repository.

### 4.1 First 12-object experiment (experiment mode, 22 November 2026) [D-11]

- **Setup:** real eye (8766), 0.2 setting, named teaching; 12 taught objects, 72 teachings; 47 questions in the test (35 on taught objects, 12 on 6 untaught objects).
- **Source:** `apps/webcam-demo/deney_kayitlari/deney-20261122-203259.json` (local log; not in the repository). The figures are taken from the management review package and the G5 chart.

| | NRA | Exemplar memory |
|---|---|---|
| Taught objects, 35 questions: recognised correctly | **32** | 30 |
| Taught objects: false "I recognise this" | 3 | 2 |
| Taught objects: not sure | 0 | 3 |
| Untaught objects, 12 questions: false "I recognise this" | **6** | 4 |
| Untaught objects: not sure | 0 | 3 |
| Untaught objects: "I don't recognise this" (correct behaviour) | 6 | 5 |

![G5 Real-camera experiment](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/management-review/charts/g5_real_camera.en.png)

*G5: single session; at least one error is suspected in object placement; low statistical power.*

**Limits:** single session; small number of questions; the user reported that the grouping was faulty [D-11]. Interpretation: on taught objects NRA is on par with the exemplar memory; it is weaker at rejecting untaught objects. The technical assessment summarizes this as "partially: on par with the exemplar memory".

### 4.2 Other real-camera observations

| Observation | Figure | Setup | Source |
|---|---|---|---|
| First live trial: bottle and mug were learned; the pen did not become a reliable concept | no figure | 0.2, 22 November | `docs/article/celsushub/article.tr.html` §9–10; no log file [B-14] |
| On a similar untaught object (plastic bottle), the exemplar memory was wrong and NRA rejected it | no figure | 0.2 | Session note only; the only observation that contradicts D-11 [D-15] |
| Lesson showing only a hand: 7 of 24 showings recognised; 19 after a pen was taught in between | 7/24 → 19/24 | 8765, 0.1.0 | `webcam-trial-guide.tr.md`, second act |
| Auto-learning: the same pen was learned 32 times, two concepts were born, 12 were recognised | 12/32 | 8765 | Same guide, "Takılırsanız" ("If you get stuck") |
| The blue region covered 29–60% of the frame; no concept was born in 26 showings | 0 concepts | 8765 | Same guide, "Takılırsanız" ("If you get stuck") |
| Masking the background raised cross-lesson pen recognition | 18–20% → 42–48% | Real eye, from small images; the other pens were painted into the image; the mask was not added to the demo | Same guide, "Deneme: gerçek göz" ("Trial: real eye") |

In the last row only the blue pen is real; the other pens compared are painted copies of the same image. Not validated with a real second object.

### 4.3 Comparing the two eyes on sample images (not the real camera)

The eight-number eye and the real eye were measured in the same lesson with 2,632 showings generated from 47 local sample images (guide, "Deneme: gerçek göz" ("Trial: real eye")). On new showings of taught objects, accuracy was 84–89% for the eight-number eye and 98–99% for the real eye; "I don't recognise this" on a never-taught object was 59–81% versus 78%. These are photo and texture samples, not camera images.

---

## 5. Where does each claim stand?

From `NRA_TECHNICAL_ASSESSMENT.md`, Section 6.5:

| Claim | Status |
|---|---|
| Exact search gives the same result as exhaustive search | Supported (within the tested range) |
| Exact search visits fewer nodes than exhaustive search | Supported (6–9% of them) |
| Visits grow sublinearly | Weak (exponent 0.94) |
| Control-message cost is acceptable | Not supported (exponent 1.13) |
| Budgeted search gives 95% hit rate more cheaply | Not supported in the production arm |
| Incremental learning builds meaningful concepts | Weak |
| Learns or searches better than existing methods | **Not supported** |
| Works well with named teaching (0.2) | Supported by a single run |
| Rejects the unknown | Not supported |
| Association and episodic memory are useful | Not measured |
| Works in a distributed way | Not measured |

Some of these measurements (the 0.2 extensions and their measurements) were written on the same day by the same assistant that prepared the management review [B-16]; independent verification is needed.

---

## See also

- [[Benchmarks on Standard Datasets|EN-Benchmarks]]: CORe50 and OpenLORIS next to classical methods, and the Advanced NRA extension (December 2026)
- [[Status and Limitations|EN-Status-and-Limitations]]
- [[Reproducing Experiments|EN-Reproducing-Experiments]]
- [[Webcam Demo Guide|EN-Webcam-Demo-Guide]]
- [[Specification and Invariants|EN-Specification-and-Invariants]]
- [[Roadmap and Contributing|EN-Roadmap-and-Contributing]]
- [[References|EN-References]]
- [[Home|EN-Home]]
