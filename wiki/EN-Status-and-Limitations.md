🌐 [Türkçe](TR-Durum-ve-Sinirliliklar) · **English**

# Status and Limitations

Today NRA is a working research prototype, not a product. The management review package assesses the project's technology readiness level as **TRL 3** (analytical and experimental proof of concept). The strongest proven result is the correctness of routing: the exact regime returned the same result as exhaustive search in all 6,100 queries tested. On the other hand, learning without names is weak, no advantage over established methods has been shown, the scaling question is open, and the system has never been tried in the field. This page summarises, with sources, what works, what does not work yet, and the recommended next step.

Sources: [`docs/management-review/NRA_EXECUTIVE_REPORT.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/management-review/NRA_EXECUTIVE_REPORT.md), [`NRA_TECHNICAL_ASSESSMENT.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/management-review/NRA_TECHNICAL_ASSESSMENT.md), [`NRA_EVIDENCE_REGISTER.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/management-review/NRA_EVIDENCE_REGISTER.md) (22 November 2026), and §10 and the "Sonuç" (Conclusion) section of the article (`docs/article/celsushub/article.tr.html`, in Turkish).

---

## 1. Current status

| Item | Status | Evidence |
|---|---|---|
| Technical specification | 0.1.0 frozen; 0.2.0-rc4 is a draft, not frozen (14.7–14.12 awaiting approval) | [B-03] |
| Core code | 33 modules under `src/nra/`, 8,706 lines of Python | [K-00] |
| Automated tests | 107 in the core, 9 in the webcam demo; all passed during the review | [T-01, T-11] |
| Architectural invariants | Each of the 15 invariants is checked automatically | [T-10] |
| Independent check scripts | 21 scripts that recompute the report's numbers with separate code (not run during the review) | [K-20] |
| Comparative experiment | Against COBWEB/CLASSIT and HNSW; the protocol was written before the runs | [D-05, D-06] |
| Working application | Webcam demo for teaching objects, guided experiment mode | [K-17, D-11] |
| Packaging, API documentation, continuous integration | Not present at the date of the management review | [M-01] |
| Version control | Not present at the date of the review [B-05]; the code is now published in this GitHub repository | [B-05] |

**Technology readiness level: TRL 3.** Rationale: there is analytical and experimental evidence for the critical functions (simulation, comparison); the components work together in a laboratory environment but have not been validated in a relevant environment. The webcam demo approaches TRL 4 for a single, narrow function. The proposed twelve-month target is TRL 5 in a single use case still to be chosen (`NRA_TECHNICAL_ASSESSMENT.md`, Section 10; `NRA_EXECUTIVE_REPORT.md`, Section 5).

The management review's verdict: today NRA is not a product candidate but a well-documented research architecture. It merits a limited validation investment with criteria written in advance; the comparative evidence needed for a larger investment does not exist.

## 2. What works

- **Routing is correct.** The exact regime returned the same result as exhaustive search in 6,100/6,100 queries [D-01]. On a pre-built network of 10,000 concepts, this took an average of 642 node visits per query (6.4% of exhaustive search); 131 in the experimental arm.
- **Structural integrity.** The fifteen invariants are checked before every structural change; in the runs examined, the number of rejected changes was zero [T-10, D-03].
- **Reproducibility.** Seeded and deterministic; the same input gives the same result [T-07].
- **Teaching with names.** In a synthetic 48-object test, accuracy went from 0.333 → 0.875 (single run) [D-09].
- **Perceiver-independent core.** In the webcam demo, the eye was switched from eight hand-defined features to a ResNet-50 summary; the core did not change [K-17].
- **Backward-compatible extension.** The 0.2 extensions are switched on by flags; with them off, the 95 tests of 0.1.0 pass unchanged [T-09].

Details and numbers: [[Results and Evaluation|EN-Results-and-Evaluation]].

## 3. What does not work yet, and what has not been shown

| Limitation | What was measured | Evidence |
|---|---|---|
| **Learning without names is weak** | In the synthetic world 0.40–0.42 at 100 categories, 0.07 at 1,000 categories; in the image test, unnamed 0.333 (0.1.0) and 0.281 (0.2) | [D-03, D-04, D-10] |
| **No advantage over established methods** | At 100 categories COBWEB 0.543/0.639, NRA 0.424; at 10,000 concepts NRA 2,765 and HNSW 334 score computations | [D-05, D-06] |
| **Behind classical methods on standard datasets** | With names, k = 10: basic NRA 0.25 / 0.40 / 0.63 and the experimental Advanced NRA 0.73 / 0.73 / 0.61 on CORe50 NC, CORe50 NI and OpenLORIS; Streaming LDA 0.82 / 0.82 / 0.98. Without names Advanced NRA is 12–16 points behind DP-means | [[Benchmarks|EN-Benchmarks]] |
| **Scaling is open** | Visit exponent 0.94 (almost linear); skip exponent 1.13 (above linear); the budgeted regime missed its target | [D-02] |
| **Rejecting the unknown is weak** | In synthetic testing, false "I recognise it" for untaught objects 0.86–0.94; with a real camera, 6 of 12 questions | [D-09, D-11] |
| **Retention of old knowledge not proven** | Lenient accuracy of early categories 0.74 → 0.52 | [D-07] |
| **Distinguishing capabilities not measured** | The benefit of association and episodic memory, distributed operation, robustness to message loss | [B-10] |
| **Not tried in the field** | The evidence comes from simulations and the desk-top webcam demo; the real-camera evidence is a single session | Article §9; [D-11] |
| **No literature review done** | The originality assessment rests on general knowledge | Article §10; `NRA_TECHNICAL_ASSESSMENT.md` Sections 0 and 8 |
| **Not distributed** | "Decentralised" describes how the architecture makes decisions; the simulation runs in a single process and writes to a single file | [B-12]; article |
| **NRA does not give the answer in the webcam demo** | On the 8766 page, the main answer on screen comes from the exemplar memory | [B-04, K-22] |

### 3.1 The limit of independence

The 0.2 extensions (P1–P6) and their measurements were designed, implemented and measured **with the same assistant, on the same day** (22 November 2026) as the one that prepared the management review report [B-16]. The acceptance criteria were written before the runs and the test set was used once (`experiments/v02-measurements/STAGE0_freeze.json`); even so, this is not an independent evaluation. In addition:

- The 0.2 image results are from a single run.
- The development and test sets come from the same generator; what is "independent" is the object catalogue, not the kind of data.
- The synthetic gain of the candidate queue was measured only on development seeds; at 1,000 categories, on a single seed [D-12].
- The real-camera result is a single session and carries a suspicion of a placement error [D-11].

### 3.2 Engineering gaps

- The state files are in `pickle` format [M-02]; untrusted files must not be loaded.
- There is no coverage measurement and no performance regression test [M-03].
- There are no automated tests for the webcam page's JavaScript code (including experiment mode).
- A full copy of the state is taken for every structural change [K-21]; in a prototype this makes correctness easier, but it does not scale.
- With the 0.2 settings, observation time rose from 3 ms to 18 ms, and the thousand-category run from 141 s to 806 s [D-09, D-12].

## 4. Open questions

The article's "Sonuç" (Conclusion) section highlights three questions:

1. **Is there a gain over simple baselines?** Does this structure provide a measurable gain compared with simple methods (for example nearest neighbour) built on top of a frozen eye?
2. **Can scaling be kept sublinear?** Can the routing cost be kept at a sublinear level as the number of concepts grows?
3. **Can unnamed learning become usable?** Can learning without names be brought up to a usable level?

The management review adds two questions: does association and episodic memory provide a measurable benefit, and can rejection of the unknown be fixed (`NRA_EXECUTIVE_REPORT.md`, Section 11).

## 5. Recommended next step: a gated validation phase

The management review recommends not a product investment but a **three-month, gated scientific validation phase** (Phase A). The phase's success and stop criteria are written in advance.

| Work package | Success criterion |
|---|---|
| A0. Version control, backup, one-command testing | Repository and automated tests |
| A1. Independent validation of the 0.2 results (reserve test seeds 9100–9109, multi-seed image test) | Candidate queue gain above the threshold on 10 test seeds |
| A2. Task and metric for association and episodic memory; comparison with a simple baseline | Beat the baseline on at least one metric written in advance |
| A3. Rejecting the unknown | Bring false recognition on similar unknowns down to the level of the exemplar memory |
| A4. Repeated experiment with a real camera | At least 5 sessions; result with a confidence interval |
| A5. Literature review and positioning | Written originality assessment |

Source: `NRA_TECHNICAL_ASSESSMENT.md`, Section 12. The effort estimates are marked as assumptions in the document.

- **Decision point (month 3):** is there an advantage over a baseline in A2 or A3?
- **Stop criterion:** if it cannot beat a simple baseline (exemplar memory, COBWEB or vector search) on any task, the project is removed from the product track; it continues as an academic publication or as open research code.
- The single question after three months: is NRA measurably better than a simple alternative on at least one task?

Later phases (technical maturation, pilot) and ways to contribute: [[Roadmap and Contributing|EN-Roadmap-and-Contributing]].

---

## See also

- [[Results and Evaluation|EN-Results-and-Evaluation]]
- [[Roadmap and Contributing|EN-Roadmap-and-Contributing]]
- [[Use Cases|EN-Use-Cases]]
- [[Specification and Invariants|EN-Specification-and-Invariants]]
- [[Frequently Asked Questions|EN-FAQ]]
- [[Home|EN-Home]]
