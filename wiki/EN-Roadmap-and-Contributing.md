🌐 [Türkçe](TR-Yol-Haritasi-ve-Katki) · **English**

# Roadmap and Contributing

This page describes what NRA needs next and how you can contribute. The roadmap is compiled from three sources: the article's "Sonraki adımlar" (Next steps) list, the gated phases proposed by the management review package, and the items left open in the 0.2 specification draft. NRA is a research prototype; the most valuable contributions are criticism, independent reproduction of the results, and trials with your own data. The timelines below are proposals; the project has no person-month records.

---

## 1. Next steps (article)

Section §10 of the article, "Sonraki adımlar" (Next steps), presents the gaps as a work list at the same time (`docs/article/celsushub/article.tr.html`, in Turkish):

1. A systematic literature review, and establishing NRA's place among related work.
2. On real images, a direct comparison with simple methods built on top of a frozen eye (for example nearest neighbour).
3. Real-camera testing with many objects and with more than one user.
4. Showing whether the routing cost can be kept sublinear as the number of concepts grows.
5. Improving learning without names.
6. Distributing the nodes across separate machines, and trials with data other than images.

## 2. Gated phases (management review)

Source: `docs/management-review/NRA_EXECUTIVE_REPORT.md` (Section 11) and `NRA_TECHNICAL_ASSESSMENT.md` (Section 12).

### Phase A — Scientific validation (months 0–3)

| Work package | Success criterion |
|---|---|
| A0. Version control, backup, one-command testing | Repository and automated tests |
| A1. Independent validation of the 0.2 results (reserve test seeds 9100–9109, multi-seed image test) | Candidate queue gain above the threshold on 10 test seeds |
| A2. Task and metric for association and episodic memory; comparison with a simple baseline | Beat the baseline on at least one metric written in advance |
| A3. Rejecting the unknown | Bring false recognition on similar unknowns down to the level of the exemplar memory |
| A4. Repeated experiment with a real camera | At least 5 sessions; result with a confidence interval |
| A5. Literature review and positioning | Written originality assessment |

**Decision point:** is there an advantage over a baseline in A2 or A3? **Stop criterion:** if not, the product goal is dropped; the work continues as an academic publication or as open research code.

### Phase B — Technical maturation (months 3–6)

| Work package | Success criterion |
|---|---|
| B1. Improving unlabelled concept formation | At 100 categories, come within the threshold (0.05) of COBWEB's value at the same number of concepts |
| B2. Performance: removing the full copy, vectorising the hot paths | Below 20 ms per observation at 1,000 concepts |
| B3. Search-core decision (draft 14.12) and relay merging | Skip exponent below 1 |
| B4. Packaging, API, a versioned persistence format instead of `pickle` | Installable package, versioned state file |
| B5. Access by name and a simple query interface | "What is seen with this / when was it last seen" queries |

**Pivot criterion:** if B1 fails, the product is limited to "labelled on-site teaching".

### Phase C — Pilot (months 6–12)

A single domain, a single environment, real users; accuracy and false-recognition limits written in advance; a TRL 5 assessment at the end. The lowest-cost pilot candidate: a single facility, 20–50 object types, labelled teaching and a recorded test. **Stop criterion:** if the pilot does not stay within its limits over two iterations. Candidate domains: [[Use Cases|EN-Use-Cases]].

## 3. What remains open in the specification

Source: `docs/spec/nra-v0.2-specification-draft.tr.md` (version 0.2.0-rc4, not frozen) and `docs/reports/v0.2-improvement-proposal.tr.md` (Section 8.8) (both in Turkish).

- **Six items awaiting approval (14.7–14.12):** to whom `ALREADY_VISITED` returns; the path of `EVALUATE` and `CONFIRM`; the scene-ownership log; the counters when ownership moves; the best candidate in the `NO_MATCH` case; the search core (search order and envelope representation).
- **Approved 14.13–14.18:** implemented in the code; the clause texts await the document owner's final reading.
- **Freezing:** once all items have been decided, the document will be frozen as 0.2.0. Until then, the version in force is 0.1.0.
- **Document updates:** the text of INV-10 should be brought into line with the provisional-concept reporting in 0.2 [B-13]; the code size and test count in the simulation report are out of date [B-02].
- **Left open from the 0.2 package:** unnamed teaching did not improve; rejecting new objects is weak; there is no real-camera measurement for the multi-object 0.2 numbers; the candidate queue's thousand-category gain has not been validated on test seeds; P5(a) gave 0.281 → 0.385 in the unnamed flow and deserves separate investigation.
- **In the webcam demo:** background masking showed a benefit on small images, but it has not been validated with a real second object and has not been added to the demo (`webcam-trial-guide.tr.md`). Whether to switch on the agreement rule (`NRA_AGREEMENT_UPGRADE`) is the document owner's decision.

The specification process: [[Specification and Invariants|EN-Specification-and-Invariants]].

## 4. How can I contribute?

The detailed rules are in the [`CONTRIBUTING.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/CONTRIBUTING.md) file in the repository.

### 4.1 Reproduce a result

1. Pick a number from the [[Results and Evaluation|EN-Results-and-Evaluation]] page.
2. Run it again using the steps on the [[Reproducing Experiments|EN-Reproducing-Experiments]] page.
3. Write up what you found as an issue: the command, the environment (Python and package versions), the expected number and the number you got. **A matching result is valuable too.**

### 4.2 Do an independent evaluation

- Look for measurement pitfalls, unfairly configured baselines or invariant violations. Open an issue with a small example.
- The following especially need an independent eye: the measurement of the 0.2 extensions (done on the same day, with the same assistant [B-16]), the effect of the matching rule in the comparison, and rejection of the unknown.
- No systematic literature review has been done. Sources pointing to earlier work similar to NRA are welcome.

### 4.3 Try it with your own data

- Multi-object and multi-user sessions with a real camera (experiment mode exists for this: [[Webcam Demo Guide|EN-Webcam-Demo-Guide]]).
- Non-image data: a perceiver that turns vibration, sound or temperature measurements into numbers. According to the article, this has not been tested yet.
- When sharing results, **do not share camera images, personal recordings or memory files**; write up only the numbers and the method.

### 4.4 Code changes

- Before opening a pull request, run `python -m pytest tests` and the `apps/webcam-demo/` tests ([[Installation and Testing|EN-Installation-and-Testing]]).
- Add tests for new behaviour.
- **Preserve the invariants.** INV-1 … INV-15 must always pass.
- **Do not change the frozen specification.** 0.1.0 does not change through pull requests. Proposals for behaviour changes are opened first as issues; if accepted, they go into the next specification draft. No clause changes without the document owner's approval (draft, Section 20).
- **New extensions are added switched off by default.** The default configuration must continue to produce the 0.1.0 results.
- **Do not use test seeds for tuning.** Development and test seeds are listed separately in the protocol; re-running on test seeds that have already been seen does not count as a new test.
- Do not commit camera images, recordings, memory states or model weights.

### 4.5 Licence

By contributing, you agree that your contribution is distributed under the project's licences: PolyForm Noncommercial 1.0.0 for code, CC BY-NC-SA 4.0 for documentation. Commercial use is not permitted. See [[Frequently Asked Questions|EN-FAQ]].

## 5. Code of conduct

- Be respectful and concrete.
- Criticise ideas and measurements, not people.
- When you make a claim, show its source: file, command, seed.
- Share negative results too; the project rests on the discipline of reporting negative results.
- Do not put other people's personal data (images, recordings, names) in issues or pull requests.

---

## See also

- [[Status and Limitations|EN-Status-and-Limitations]]
- [[Results and Evaluation|EN-Results-and-Evaluation]]
- [[Reproducing Experiments|EN-Reproducing-Experiments]]
- [[Specification and Invariants|EN-Specification-and-Invariants]]
- [[Installation and Testing|EN-Installation-and-Testing]]
- [[Home|EN-Home]]
