🌐 [Türkçe](TR-Sartname-ve-Degismezler) · **English**

# Specification and Invariants

NRA's behaviour is defined by a written technical specification (a contract) that is maintained alongside the code. The version in force is **0.1.0**, frozen on 15 November 2026 ([`docs/spec/nra-v0.1-specification.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/spec/nra-v0.1-specification.tr.md), in Turkish). This page summarizes the structure of the specification, its core definitions and parameters, the **15 invariants** (INV-1 … INV-15), each of which is tested automatically in the simulation, the status of the **unfrozen 0.2 draft**, and how a provision of the specification becomes final. The specification also sets an explicit limit on itself: it claims that the architecture is internally well defined and can be carried into a simulation; it does not claim that scalability, learning success, scientific novelty, or that the brain works this way has been proven. This wiki page does not replace the specification; in case of conflict, the text of the specification prevails.

## Documents and versions

| Document | Version and status | Contents |
|---|---|---|
| [`nra-v0.1-specification.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/spec/nra-v0.1-specification.tr.md) ("v0.1 Contract") | **0.1.0, frozen** (15 November 2026) | The specification in force. The simulation (`src/nra/`) and the tests (`tests/`) are written against this version (`nra.config.SPEC_VERSION = "0.1.0"`) |
| [`nra-v0.2-specification-draft.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/spec/nra-v0.2-specification-draft.tr.md) ("v0.2 Contract, draft") | **0.2.0-rc4, draft; not frozen** (22 November 2026) | The 0.1.0 body unchanged + approved and pending items in Section 14 |
| [`v0.2-improvement-proposal.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.2-improvement-proposal.tr.md) ("Improvement Proposal") | Approved and implemented (22 November 2026) | Proposals P1–P6, acceptance criteria, final test results |
| [`v0.1-simulation-report.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.1-simulation-report.tr.md) ("v0.1 Simulation Report") | Against 0.1.0 | Translation of the specification into code, decisions taken where it was ambiguous, measurements |
| [`src/comparison/PROTOKOL.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/PROTOKOL.md) ("Protocol") | Approved (16 November 2026) | How the comparison baselines in Specification 15.3 are to be run |

All of these documents are in Turkish.

## Structure of the specification (0.1.0)

The specification has 20 sections. Apart from the places marked as "implementation choice" in Section 17, every sentence is a contractual provision.

| Section | Topic | Gist |
|---|---|---|
| 1 | Purpose and scope | Six core principles; decision levels (principle, condition, hypothesis); v0.1 scope (single robot, single `ENTRY`, single sense: vision, static objects, lossless and deterministic single-process simulation, one component per concept); terms |
| 2 | Perception interface | NRA does not process raw images; for each encounter the perceiver produces a fixed-length feature vector and a `known_mask`. **Unknown is not zero** |
| 3 | Nodes, identity and status | `ENTRY`, `BACKGROUND`, `CONCEPT`, `INDEX`, `CANDIDATE`; flat, meaningless and permanent identity; `MERGED_INTO` |
| 4 | Links and counters | Specialization, association, index and shortcut links; every link has two counters (trials, successes) |
| 5 | Probability model and evidence | One canonical predictive distribution per concept; evidence is a log-likelihood ratio |
| 6 | Messaging contract | Message header, ten message types, query states; message counts and hop counts are reported separately |
| 7 | Recognition | Envelope and safe upper bound, level-by-level query flow, pruning, result selection, two search regimes (exact, budgeted) |
| 8 | Fast learning | Three-zone rule; canonical owner and single counting; counter updates |
| 9 | Structural consolidation | A single measure (log predictive gain); birth and split, merge, creation and promotion of `INDEX` |
| 10 | Memory | Four parts: concept statistics, active sample, protected evidence store, episodic memory |
| 11 | Recall | Associative recall (`DIRECT` and `SUBTREE` modes, approximate lower confidence bound of lift) and episodic recall |
| 12 | Invariants | INV-1 … INV-15 (below) |
| 13 | Parameters | List of tunable values (below) |
| 14 | Approval record | Approval record of the six details that were proposals in rc1 |
| 15 | Experiment protocol | Primary hypothesis, measurements, comparison baselines, discipline |
| 16 | Assumptions and limits | Unproven claims, known limits, on novelty |
| 17 | Implementation choices | Non-binding choices made in the development world and frozen before testing |
| 18 | Prior work | Verification status of the references |
| 19 | Traceability | Mapping of decision rounds Q1–Q38 to sections |
| 20 | Versioning and change rule | Versioning and the approval rule |

### Six core principles (Section 1.2)

1. Identity, meaning and access are separate.
2. Access is distributed: structured messages, safe upper bounds and bounded local tables; there is no central concept table.
3. Learning has two speeds: encounters update local statistics; structural changes are tested with independent evidence.
4. Memory is selective.
5. Success is determined by experiment; NRA not turning out better than existing methods is also a valid experimental result.
6. Semantic relation, routing relation and statistical ownership are never loaded onto the same link or the same counter.

## Core definitions

### Node types (Section 3.1)

| Type | Role | Is it a concept? | Identity space |
|---|---|---|---|
| `ENTRY` | Starts and collects the query; keeps a bounded entry table | No | `ENTRY-n` |
| `BACKGROUND` | Holds the distribution over all encounters (`p_0`) and the total scene count (`N`) | No | None |
| `CONCEPT` | A learned concept; active processing node | Yes | `CONCEPT_n` |
| `INDEX` | Routing only; carries a summary envelope, is never returned as an answer | No | `INDEX_n` |
| `CANDIDATE` | A candidate in its trial period; evaluated in the shadow | Not yet | `CONCEPT_n` (reserved) |

"Every concept is a node; not every node is a concept." The state of a `CONCEPT` node keeps `exclusive_stats` (encounters it owns directly) separate from `aggregate_stats` (itself and all of its distinct descendants); this separation is the basis of the single-counting rule.

### Encounter record (Section 2.2)

`observation_id`, `encounter_id`, `scene_id`, `timestamp`, `sensor_type` (`VISION` in v0.1), `schema_version`, `features`, `known_mask`. Its counterpart in code is `nra.schema.EncounterRecord`; the experiment harness's scoring field `true_category` is not given to NRA.

### Evidence and upper bound (Sections 5.2 and 7.2)

```text
E(c, x) = Σ_{k ∈ K_x} [ log p_c(x_k) − log p_0(x_k) ]

U_u(x) = Σ_{k ∈ K_x} [ sup_{θ ∈ Θ_{u,k}} log p(x_k | θ) − log p_0(x_k) ]
Required property:  U_u(x) ≥ max_{c ∈ T_u} E(c, x)
```

- Evidence is the same regardless of the path by which the concept is reached. Continuous dimensions use a Student-t predictive based on Normal-Inverse-Gamma, binary dimensions a Beta-Bernoulli predictive; dimensions are assumed conditionally independent (an explicit assumption).
- For the envelope, "a loose but safe bound is acceptable; a tight but unsafe bound is not."

### Pruning and result selection (Sections 7.4 and 7.5)

```text
branch u is pruned  ⇔  U_u(x) < max( T_tanı , S_best − s_min )
```

(`T_tanı` is the recognition threshold.)

Fields of the result record: `best_evidence_concept`, `reported_concept`, `reported_alternatives`, `canonical_owner`, `evidence_score`, `rivals`, `execution_path`, `valid_semantic_paths`, `status`. Deterministic ordering: first by higher evidence, then by more confirmed encounters, then by smaller identity. The same result selection is also applied to exhaustive search and to all comparison baselines.

### Query states (Section 6.4)

| State | Meaning |
|---|---|
| `COMPLETED` | All unpruned branches were expanded |
| `PARTIAL_TTL` | An unpruned branch could not be expanded because the TTL ran out |
| `PARTIAL_BUDGET` | An unpruned branch could not be expanded because the budget ran out |
| `NO_MATCH` | It was shown by bounds that no concept can pass the recognition threshold |

### Three-zone learning (Section 8.1)

| Zone | Condition | Update |
|---|---|---|
| Strong | `COMPLETED`, evidence above `T_tanı`, no rivals | Canonical owner and all of its semantic ancestors |
| Ambiguous | Evidence above the threshold but there are rivals or the search is partial | The most specific common ancestor of the rivals and its ancestors; with an "unresolved" mark |
| Unexplained | `NO_MATCH` | No concept; the encounter goes to the `ENTRY` pool |

`CONFIRM` is the result of the system's own candidate selection, not a confirmation coming from the outside world. The specification spells out one consequence of this explicitly: without external feedback, no rule can catch a confident but wrong recognition.

### The single measure of structural consolidation (Section 9.1)

```text
G = (1/N) Σ_t [ log p_ayrı(x_t) − log p_tek(x_t) ]
G > δ_ayır  → separate structure;   G < δ_birleş → merged structure;   in between → current structure is kept
```

(`p_ayrı`: separate model; `p_tek`: single model; `δ_ayır`: split threshold; `δ_birleş`: merge threshold.)

The data that builds a candidate and the data that tests it are separate; the gain is measured only on encounters that arrive after the candidate is created. A candidate does not enter the production graph until it is activated (shadow evaluation).

### Approximate lower confidence bound of lift (Section 11.2)

```text
Lift(A, B) = ( n_AB · N ) / ( n_A · n_B )
a = n_AB + 0.5;  b = n_A − n_AB + 0.5;  c = n_B − n_AB + 0.5;  d = N − n_A − n_B + n_AB + 0.5;  N' = a+b+c+d
L   = a · N' / ( (a + b) · (a + c) )
SE  = sqrt( 1/a − 1/(a + b) − 1/(a + c) + (2·L − 1)/N' )
LCB = exp( ln L − 1.645 · SE )        one-sided 95%
```

The specification states that this is an "approximate" bound and that conservativeness is not guaranteed. The simulation report (Section 9.9) measured that coverage in the development worlds stays below the nominal 95%.

## Parameters (Section 13)

The specification gives the list of parameters and their roles; it does not give numerical values. All parameters are tuned under the discipline of Section 15.5 and frozen before testing. The frozen values in the simulation are in the `Params` class in [`src/nra/config.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/config.py); according to the code comment, these values were chosen only in the development worlds (seeds 1000–1003, 100 categories, 10,000 encounters) and frozen on 15 November 2026.

| Specification | Role | In code (`Params`) | Frozen value |
|---|---|---|---|
| `κ` | Pseudo-count weight of the birth prior | `kappa` | 4.0 |
| Beta prior (`α`, `β`) | Interpretation of link counters | `link_alpha`, `link_beta` | 1.0, 1.0 |
| `T_tanı` | Recognition threshold | `T_recog` | 6.0 (nats) |
| `s_min` | Separation margin | `s_min` | 1.5 |
| `δ_iniş` | Reported specificity level | `delta_descend` | 1.0 |
| `δ_ayır` | Acceptance threshold for a new conceptual split | `delta_split` | 0.05 |
| `δ_birleş_görünüm`, `δ_birleş_bağlam` | Merge thresholds (appearance, context) | `delta_merge_view`, `delta_merge_context` | 0.02, 0.02 |
| `n_aday` | Minimum encounters to propose a candidate | `n_candidate` | 10 |
| `n_min` | Minimum test encounters for a structural decision | `n_min` | 30 |
| Trial window | Maximum encounters over which a candidate is tested | `trial_window` | 400 |
| Cooldown | Period during which the reverse structural operation is forbidden | `cooldown` | 1000 |
| Consolidation trigger | Number of new encounters that starts consolidation | `consolidation_trigger` | 50 |
| `TTL` | Query depth | `ttl` | 64 |
| `query_budget` | Maximum node visits per query | `query_budget`, `budget_growth`, `budget_max` | ∞ (exact regime), 2.0, ∞ |
| `index_capacity` | Upper limit of the routing table | `index_capacity` | 8 |
| Shortcut quota | Number of shortcuts in the `ENTRY` table | `shortcut_quota` | 2 |
| `reservoir_quota` | Active samples per node | `reservoir_quota` | 64 |
| Unresolved quota and timeout | Limit on unresolved records per node | `unresolved_quota`, `unresolved_timeout` | 32, 2000 |
| Candidate quota | Number of candidates tested at the same time | `candidate_quota` | 8 |
| `episode_capacity`, `first_encounters_reserved` | Episode slots | `episode_capacity`, `first_encounters_reserved` | 20, 3 |

Additional notes:

- The confidence level of lift is not a parameter: one-sided 95% (`z = 1.645`; `LIFT_Z` in code).
- `merge_quota = 4` is in `Params` in code, but the code comment marks it as an implementation choice (`Impl`); it is not in the Section 13 list of the specification.
- The webcam demos do not use these values; in live use they use separate, reduced values so that a concept can be born after a few presentations (`apps/webcam-demo/core.py`, `DEMO_PARAMS`). These are not the specification's frozen experimental values.
- The implementation choices of Section 17 are in the `Impl` class in code (for example the envelope computation, pool clustering, the `INDEX` grouping heuristic, the KMV summary in `SUBTREE` mode).

## Invariants: INV-1 … INV-15

Section 12 of the specification contains **exactly 15 invariants**; Section 12 of the 0.2 draft carries the same 15 rows. According to the specification, "every invariant corresponds to an automatic test in the simulation." The "Invariant" column below is a translation of the specification text.

| No. | Invariant | How it is tested (specification) |
|---|---|---|
| INV-1 | An identity is assigned once, carries no meaning and is never reused; `MERGED_INTO` and retired records remain resolvable | The log of all identity assignments is scanned |
| INV-2 | The recognition graph (specialization and index links) is a directed acyclic graph | Cycle search on every graph version |
| INV-3 | Every active concept has at least one path from `ENTRY` over the recognition graph | Reachability scan on every graph version |
| INV-4 | No node's routing table exceeds `index_capacity` | Table sizes on every graph version |
| INV-5 | In every snapshot, `U_u(x) ≥ max E(c, x)` (for all c in u's subnetwork) | Property test with random observations |
| INV-6 | Evidence is path-independent; a query runs on a single snapshot | Comparison of queries reaching the same concept by different paths |
| INV-7 | Every encounter has a single canonical owner; `aggregate(A)` equals the sum of `exclusive` over A and its distinct descendants | Recomputing statistics from ownership records; with multi-parent examples |
| INV-8 | Every request received gets exactly one response, and every query terminates | Matching of request and response counts |
| INV-9 | In the exact regime, a pruned branch contains no concept within `s_min` of the best candidate; `NO_MATCH` is returned only when shown by bounds | Comparison with exhaustive search |
| INV-10 | A `CANDIDATE` does not affect the production graph or the recognition answer; its gain is measured only on encounters that arrive after it | Answer equality of runs with and without candidates |
| INV-11 | Replay does not increment any counter or statistic | Comparison before and after replay |
| INV-12 | A structural change is atomic; no new graph version is published without INV-1 through INV-7 being verified | Check before every publication |
| INV-13 | No node keeps a concept index outside its bounded local table; the collector keeps only the state of its own query | Size check of node states |
| INV-14 | An `INDEX` node is never returned as an answer; an index link does not count as specialization | Check of result and link types |
| INV-15 | Every stored number has a defined counted event and a rule that reads it | Data model review |

### Testing the invariants in code

State-level checks are in [`src/nra/invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py); the test for each invariant is in [`tests/test_invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_invariants.py). According to the simulation report, most tests additionally perform a negative control with a deliberately corrupted state.

| No. | `src/nra/invariants.py` | `tests/test_invariants.py` |
|---|---|---|
| INV-1 | `check_inv1` | `test_inv1_ids_once_meaningless_never_reused` |
| INV-2 | `check_inv2` | `test_inv2_recognition_graph_acyclic` |
| INV-3 | `check_inv3` | `test_inv3_every_active_concept_reachable` |
| INV-4 | `check_inv4` | `test_inv4_table_capacity_respected` |
| INV-5 | `check_envelopes`, `check_inv5_probes` | `test_inv5_upper_bound_safe_property` |
| INV-6 | (at query level) | `test_inv6_evidence_path_independent_single_snapshot` |
| INV-7 | `check_inv7` | `test_inv7_single_assignment_single_count`, `test_inv7_multi_parent_single_count` |
| INV-8 | `check_inv8_result` | `test_inv8_every_request_answered_and_terminates` |
| INV-9 | (comparison with exhaustive search) | `test_inv9_exact_regime_pruning_safe` |
| INV-10 | (run with / without candidates) | `test_inv10_candidates_do_not_affect_answers` |
| INV-11 | (replay) | `test_inv11_replay_does_not_increment` |
| INV-12 | `check_structural` | `test_inv12_structural_change_atomic_and_verified` |
| INV-13 | `check_inv13` | `test_inv13_no_central_index_bounded_local_state` |
| INV-14 | `check_inv14_state`, `check_inv14_result` | `test_inv14_index_never_answer_not_specialization` |
| INV-15 | `check_inv15` | `test_inv15_every_stored_number_has_event_and_reader` |

INV-12 is implemented in `System.transaction`: a structural change (birth, merge, promotion, shortcut) is made on a staged copy, INV-1 … INV-7 are checked with `check_structural`, and the new graph version is published only if the check passes. The scope of the check is selected with `Impl.verify_structural` (`full`, `cheap`, `off`; default `cheap`). In large experiment runs this check can be turned off (`verify_structural="off"`); the invariants are tested separately under `tests/`.

With the tests for INV-1 … INV-15 and the tests written for the other 0.1.0 provisions, the core suite had 95 tests in 0.1.0; with the 12 tests of the 0.2 extensions added, it became 107 (see [[Installation and Testing|EN-Installation-and-Testing]]).

### Proposed invariant that is not in force

Item 14.9 of the 0.2 draft, which is **pending approval** (scene-ownership log, Option A), proposes a new invariant: **INV-16** — in every graph version, `scene_count`, `aggregate_scene_count` and the association counters are equal to the values recomputed from the log. This item has not been approved; INV-16 does not exist in code and the number of invariants in force is 15.

## Status of the 0.2 draft

The 0.2 draft (`0.2.0-rc4`) is **not frozen**; the version in force is 0.1.0. The body of the draft (Sections 1–13, 15, 18) is identical to 0.1.0. What changes is Section 14 and the records tied to it (16.1, 16.2, 17, 19, 20). Approved and pending items will be moved into the relevant sections at freezing time.

### Items pending approval (14.7–14.12)

The 0.1.0 simulation showed that the specification is silent on five points; proposals were written for these points. The sixth item is a proposed protocol change. None of them is a provision until the document owner approves it.

| Item | Topic | Kind |
|---|---|---|
| 14.7 | To whom `ALREADY_VISITED` is returned | Clarification |
| 14.8 | The path of `EVALUATE` and `CONFIRM` | Clarification |
| 14.9 | Scene-ownership log (proposal: Option A; new invariant INV-16) | Scope change |
| 14.10 | Scene and association counters when ownership moves (depends on 14.9) | Scope change |
| 14.11 | Under `NO_MATCH`, the best candidate is diagnostic information only; the `best_evidence_scope` field | Clarification |
| 14.12 | Search order: per round, the `b` branches with the highest bound (`b = 8` in the measurement); the envelope representation remains an implementation choice | Provision change (7.3) |

The code for 14.12 is ready in separate experiment arms (`src/nra/search_arm.py`, `src/nra/envelope_dyn.py`), but **the production path has not changed**: search in production is the level-by-level search of 0.1.0.

### Approved items (14.13–14.18) and P1–P6

The improvement package (P1–P6) was approved by the document owner on 22 November 2026 and implemented in code. According to the draft, only 14.13, 14.14 and 14.15 are provisions; 14.16 records implementation choices, 14.17 the experiment arms that were not accepted, and 14.18 a guarantee record. The provision texts of these items in the draft await the document owner's final reading.

| Proposal | Topic | Place in the draft | Flag in code (`Config.ext`) | Acceptance criterion | In the webcam demo (`goz_core.py`) |
|---|---|---|---|---|---|
| **P1** | Within-concept exemplar evidence | 14.17 (arm not accepted) | `exemplar`, `ex_veto` | Not met | Off |
| **P2** | "Same thing" signal (`same_as`) | 14.13 (provision) | `links` | Met | On |
| **P3** | Provisional concept | 14.14 (provision) | `provisional` | Met | On |
| **P4** | Candidate timeout and proportional quota | 14.15 (provision); pool quota and clustering 14.16 (implementation choice) | `cand_global_timeout`, `cand_quota_dynamic`; `entry_pool_quota`, `cluster_method`, `cluster_k_dynamic` | Partially | On |
| **P5(a)** | Per-concept dimension weights | 14.17 (arm not accepted) | `dim_weights` | Not met | Off |
| **P5(b)** | Wider input (128 or 256 dimensions) | 14.17 (perceiver side) | — | Not met | Off (kept at 64 dimensions) |
| **P6** | Background prior | Fully fixed form is an arm not accepted in 14.17; "strong prior" form is an implementation choice in 14.16 | `bg_fixed` (fully fixed); strong prior via `Impl.bg_*` | Partially | On, in the "strong prior" form |

Key points:

- **All flags are off by default** (`nra.config.Ext`). With the flags off, behaviour is exactly the same as 0.1.0; according to the draft, the 95 tests of 0.1.0 pass unchanged.
- Because 14.13 adds a field to the encounter record and changes the canonical owner rule, it is a 0.2 change under Section 20.
- The signal (P2) is not language; the system does not interpret the content of the signal, it only checks whether two signals are equal, and the signal is not used in recognition. The draft requires that signalled results not be presented as "unlabelled learning" success.
- A provisional concept (P3) does not enter the recognition graph; the second-stage report is outside the envelope and exact-regime guarantee (14.18).
- Limits the draft adds to 16.2: when many objects were taught without a signal, 14.13–14.15 brought no gain (accuracy 0.333 → 0.281 with 48 objects); most untaught objects were taken as recognized as an existing concept (0.86–0.94); a wrongly given signal distorts the concept's distribution and the system cannot catch this on its own.

For details of the measurements, see [[Results and Evaluation|EN-Results-and-Evaluation]] and [[Reproducing Experiments|EN-Reproducing-Experiments]].

## Approval of specification changes

Section 20 of the specification sets out the change rule:

- Corrections that add clarity are versioned as **0.1.x**; decisions that change the scope or an invariant are versioned as **0.2**.
- **No provision changes without the approval of the document owner.**
- The simulation and the independent tests are produced from the same version and state which version they were written against.
- Errors that emerge during implementation are handled as a separate engineering process; if they require changing the contract, a new version is opened.

In practice this means:

1. **A proposal and a provision are separate.** Having been written as a proposal, a review or a measurement result does not make something a provision. The approval record of the improvement package says so explicitly: "An item is not a provision until the document owner explicitly approves it." This is why 14.7–14.12 in the draft still stand as "pending approval"; even if the measurement for 14.12 met the criterion written in advance, the decision belongs to the document owner.
2. **An approval record is kept.** In 0.1.0, the six details that were proposals in rc1 were revised through review in rc2 and approved on 15 November 2026 (Sections 14.1–14.6). The P1–P6 package was approved on 22 November 2026 and written into the draft as 14.13–14.18.
3. **An approved item is still tested against its criterion.** P1, P5 and the fully fixed background reference were approved and implemented, but because they did not meet the acceptance criterion written in advance, they did not become provisions (14.17); they remain in code behind flags and are not enabled in any demo.
4. **Implementation choices are not provisions.** The choices in Section 17 are made in the development world and frozen before testing; changing them does not change the specification version.
5. **Separate experiment arms do not change production.** Arms such as `search_arm`, `envelope_dyn` and `lift_bounds` take measurements without changing the production path, the `Config` defaults or the specification; making them permanent requires separate approval.

## See also

- [[Architecture|EN-Architecture]] — a complete account of the mechanisms in the specification
- [[Code Guide|EN-Code-Guide]] — which module implements each section of the specification
- [[Installation and Testing|EN-Installation-and-Testing]] — running the invariant tests
- [[Reproducing Experiments|EN-Reproducing-Experiments]] — how the experiment discipline of Section 15 is applied
- [[Results and Evaluation|EN-Results-and-Evaluation]] — findings with respect to the primary hypothesis
- [[Status and Limitations|EN-Status-and-Limitations]] — known limits and open decisions
- [[Glossary|EN-Glossary]] — terms
- [[Home|EN-Home]]
