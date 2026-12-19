🌐 [Türkçe](TR-Kod-Rehberi) · **English**

# Code Guide

This page gives a map of the repository and a module-by-module reference guide to the code: the purpose of each module in the `src/nra/` package, its main classes and functions, and which section of the specification it implements; followed by the webcam demos (`apps/webcam-demo/`), the comparison baselines (`src/comparison/`), the independent verification scripts (`experiments/independent-checks/`) and the 0.2 measurements (`experiments/v02-measurements/`). The code is a research prototype (TRL 3): a single-process, deterministic and lossless Python simulation of specification 0.1.0. "Messages" and "hops" are logical counts; There is no real network and no real distributed execution. The packages `nra` and `comparison` live under `src/` and install with `python -m pip install -e .` (`pyproject.toml`); the pinned dependencies are in `requirements.txt`. The module descriptions are taken from the source files' own docstrings and from the module table in Section 3 of the [simulation report](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.1-simulation-report.tr.md) (in Turkish).

Many folder, file and identifier names in the repository are Turkish (for example `comparison` = comparison, `experiments/independent-checks` = independent verification, `experiments/v02-measurements` = improvement proposal, `goz` = eye). They are kept unchanged here.

## Repository map

| Folder | Contents |
|---|---|
| [`src/nra/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/nra) | The NRA core: the simulation of specification 0.1.0, the 0.2 extensions (behind flags, off by default) and separate experiment arms |
| [`tests/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/tests) | Core tests (pytest; 107 tests) |
| [`apps/webcam-demo/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/apps/webcam-demo) | Webcam demos: the eight-feature demo (port 8765) and the ResNet-50 eye demo (port 8766), their tests and article generators |
| [`src/comparison/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/comparison) | The comparison baselines of Specification 15.3: COBWEB/CLASSIT, HNSW and their combination; protocol, selection, scoring, report generation |
| [`experiments/independent-checks/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/experiments/independent-checks) | Verification scripts that recompute the numbers in the reports with separately written code, and their outputs (`out_*.json`) |
| [`experiments/v02-measurements/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/experiments/v02-measurements) | Measurement scripts, raw results and freeze record of the 0.2 improvement package (P1–P6) |
| [`results/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/results) | Experiment outputs (JSON, logs, summary tables) |
| [`docs/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/docs) | Documents: `spec/` (specification 0.1.0 and the 0.2 draft), `reports/` (simulation, comparison and improvement reports), `guides/`, `article/` (article draft, concept note, the `celsushub/` web article), `management-review/` (management review package). The old-to-new path map is in `docs/README.md` |
| `wiki/` | Source pages of this wiki |

Main documents in `docs/` (all in Turkish): `nra-v0.1-specification.tr.md` (the specification in force), `nra-v0.2-specification-draft.tr.md` (draft), `v0.2-improvement-proposal.tr.md` (improvement proposal), `v0.1-simulation-report.tr.md` (simulation report), `comparison-report.tr.md` (comparison report), `webcam-trial-guide.tr.md` (webcam trial guide), `nra-for-everyone.tr.md` (explanation for everyone), `nra-article-draft.tr.md` (the article, and its PDF).

## How the components relate

```mermaid
flowchart TD
    subgraph Girdi["Input (the perceiver is outside NRA)"]
        W["world.py<br/>synthetic world and stream"]
        CAM["apps/webcam-demo<br/>core.py (8 features) / eye.py (ResNet-50 → 64)"]
    end
    W --> REC["schema.py<br/>FeatureSchema, EncounterRecord"]
    CAM --> REC
    REC --> SYS["system.py · System<br/>observe / recognize / consolidate / recall"]

    SYS --> RCG["recognition.py<br/>collector, level-by-level query, pruning"]
    RCG --> ENV["envelope.py<br/>envelope and upper bound"]
    RCG --> MSG["messages.py<br/>message, hop, visit counters"]
    RCG --> SEL["selection.py<br/>result selection, states"]
    ENV --> MOD["model.py<br/>Student-t, Beta-Bernoulli, evidence"]
    SEL --> EXT["extensions.py<br/>0.2 second stage (behind flags)"]

    SYS --> LRN["learning.py<br/>three-zone rule, single counting"]
    LRN --> STA["stats.py · structure.py<br/>sufficient statistics, ownership moves"]
    LRN --> MEM["memory.py<br/>reservoir, unresolved store, episodic memory, KMV"]

    SYS --> CON["consolidation"]
    CON --> CAN["candidates.py<br/>birth and split"]
    CON --> MRG["merge.py<br/>merge"]
    CON --> PRO["promotion.py<br/>INDEX promotion"]
    CON --> IDX["indexing.py<br/>INDEX creation, envelope propagation"]
    CON --> INV["invariants.py<br/>INV-1…INV-7 check (INV-12)"]

    SYS --> RCL["recall.py<br/>DIRECT / SUBTREE, episodes"]

    G["graph.py · ids.py<br/>nodes, State, identity log"] -. state .- SYS
    CFG["config.py<br/>Params, ApprovedRules, Impl, Ext"] -. configuration .- SYS

    subgraph Deney["Experiment harness"]
        H["harness.py<br/>constructed graph, query sets"]
        X["experiments.py · metrics.py · report.py"]
        ARM["search_arm*.py · envelope_dyn*.py<br/>coverage.py · lift_bounds.py"]
    end
    H --> SYS
    X --> H
    ARM --> SYS

    KAR["src/comparison/<br/>COBWEB/CLASSIT, HNSW"] --> SYS
    BD["experiments/independent-checks/"] -. recomputation .- X
    IYI["experiments/v02-measurements/"] --> SYS
```

## Short usage example

When the script below is saved in the repository root (for example as `ornek.py`) and run with `python ornek.py`, it learns in a small synthetic world, recognizes a query and compares the result with exhaustive search. It was tried from the repository root while this wiki was being written; it took a few seconds. (The printed labels are in Turkish: "kavram sayısı" = number of concepts, "bölgeler" = zones, "tam aramayla aynı" = same as exhaustive search.)

```python
from collections import Counter

from nra import Config, System
from nra.world import WorldConfig, make_world, Stream, run_stream
from nra.harness import query_set

seed = 1000                                    # development seed
w = make_world(WorldConfig(n_categories=20), seed=seed)
s = System(w.schema, Config(seed=seed))

zones = Counter()
run_stream(s, Stream(w, seed, 2000), lambda rec, res, out: zones.update([out.zone]))
print("kavram sayısı:", s.n_concepts())
print("bölgeler:", dict(zones))

rec = query_set(w, seed + 7, 1, novel_frac=0.0)[0]
obs = s.observation(rec)
res = s.recognize(obs)                         # message-passing query (exact regime)
full = s.exhaustive(obs)                       # exhaustive search baseline
print(res.status, res.best, res.reported, round(res.evidence_score or 0, 2), res.cost.V_total)
print("tam aramayla aynı:", res.comparable() == full.comparable())
if res.reported:
    print(s.recall_associations(res.reported, mode="DIRECT")["mode"])
```

Output obtained in the trial:

```text
kavram sayısı: 37
bölgeler: {'unexplained': 290, 'strong': 1403, 'uncertain': 307}
COMPLETED CONCEPT_28 CONCEPT_28 13.68 6
tam aramayla aynı: True
DIRECT
```

Notes: `System.observe(rec)` recognizes an encounter and applies fast learning, returning `(QueryResult, LearnOutcome)`; `run_stream` calls `System.close_scene` after each scene. `res.best` is the specification's `best_evidence_concept` field and `res.reported` is `reported_concept`. `res.comparable()` returns the fields that are compared with exhaustive search (best candidate, reported concept, alternatives, rivals, status, canonical owner).

## `src/nra/` modules

Names exported by the package ([`src/nra/__init__.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/__init__.py)): `Config`, `Params`, `Impl`, `ApprovedRules`, `DEFAULT`, `SPEC_VERSION`, `FeatureSchema`, `EncounterRecord`, `Observation`, `System`.

### Summary table

| Module | Specification | Purpose |
|---|---|---|
| `config.py` | 13, 17, approved rules; 0.2 extensions | `Params`, `ApprovedRules`, `Impl`, `Ext`, `Config`; `LIFT_Z = 1.645` |
| `ids.py` | 3.2, 11.3, INV-1 | Identity assignment and identity log |
| `schema.py` | 2 | Feature schema, encounter record, mask, quantization |
| `stats.py` | 3.3, 8.2 | Integer sufficient statistics |
| `model.py` | 5 | Predictive distributions, birth prior, evidence |
| `envelope.py` | 7.2 | Envelope (parameter box) and safe upper bound |
| `graph.py` | 3, 4 | Nodes, link counters, `State`, audit log |
| `messages.py` | 6 | Message header, message and hop counters |
| `recognition.py` | 6, 7 | Event queue, collector, level-by-level query, exhaustive search |
| `selection.py` | 7.5, 7.6, 8.2 | Result selection, states |
| `learning.py` | 8 | Three-zone rule, single counting, scene and association counters |
| `indexing.py` | 7.1, 8.4, 9.4 | Routing tables, `INDEX` creation, envelope propagation |
| `candidates.py` | 9.2 | Pool clustering, candidate, shadow trial, activation |
| `merge.py` | 9.3 | Merge proposal, two-channel shadow test |
| `promotion.py` | 9.5 | Promotion of an `INDEX` to a concept |
| `structure.py` | 8.2, 9 | Single-counted union statistics, ownership moves |
| `memory.py` | 10, 11.3 | Reservoir, protected store, episodic memory, KMV scene sketch |
| `recall.py` | 11 | Associative and episodic recall |
| `invariants.py` | 12 | Invariant checks |
| `system.py` | — | `System`, which ties everything together; atomic structural publication (INV-12) |
| `extensions.py` | 0.2 draft 14.13–14.18 | P1, P3, P5(a) second stage and P2/P4 helpers |
| `world.py` | 17 | Synthetic world generator and stream |
| `harness.py` | 15.3 | Constructed graph, query sets, equivalence, α fitting |
| `metrics.py` | 15.2 | Recall@1, DCR, true-category accuracy |
| `experiments.py` | 15 | Experiment suite (test seeds) |
| `report.py` | 15.2 | Summary tables from experiment JSON files |
| `coverage.py` | 11.2 | Lift LCB coverage (development worlds only) |
| `lift_bounds.py` | 11.2 (separate arm) | Comparison of CUR / CP / BOOT bounds |
| `search_arm.py`, `search_arm_exp.py` | 7.2, 7.3, 17 (separate arm) | Functional envelope and search order experiment arm |
| `envelope_dyn.py`, `envelope_dyn_exp.py` | 7.2, 8.4, 17 (separate arm) | Updating the functional envelope during learning |

### Configuration and data model

**[`config.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/config.py)** — Four blocks and the `Config` that combines them:

- `ApprovedRules`: the single configuration point for the six details approved in 0.1.0 (relaying control messages along the execution path, deterministic ordering, the canonical owner rule, the lift interval, the episodic memory policy, the association scope). `validate()` rejects an unimplemented option with `NotImplementedError` ("no silent guessing").
- `Params`: the Section 13 parameters; their values were chosen in the development worlds and frozen (see [[Specification and Invariants|EN-Specification-and-Invariants]]).
- `Impl`: the Section 17 implementation choices and the decisions taken where the specification is ambiguous (number of pieces in the envelope computation, pool clustering, `INDEX` grouping, branch order in budgeted mode, KMV sketch size, shortcut selection, `verify_structural`, the background base prior `bg_*`).
- `Ext`: the flags of the 0.2 proposals (P1–P6); all off by default. `ext_of(cfg)` returns the default for configurations loaded from older records.
- `Config(params, rules, impl, seed, ext)`: `with_params`, `with_impl`, `with_ext`, `with_seed`, `exact()` (unlimited budget) and `budgeted(budget, budget_max)`. A few consistency conditions are checked on construction (`κ > 0`, `index_capacity` at least 2 greater than the shortcut quota, `δ_birleş_görünüm ≤ δ_ayır`, i.e. appearance merge threshold ≤ split threshold).

**[`ids.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/ids.py)** — Identities are flat, meaningless and permanent; there are three namespaces: `CONCEPT_n` (candidates are also allocated from here), `INDEX_n`, `ENTRY-n`. `IdRegistry` (`new_concept_id`, `new_index_id`, `activate`, `retire`, `merge`, `promote`, `remove_index`, `resolve`) logs and resolves merges (`MERGED_INTO`), candidate retirement (`RETIRED`) and promotion (`PROMOTED_TO`). `id_key` is the deterministic sort key.

**[`schema.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/schema.py)** — `FeatureSchema` (version, dimension types, resolution; `make(n_cont, n_bin)`, `quantize`), `EncounterRecord` (the Section 2.2 fields; plus `true_category`, which is not given to NRA, and the optional 0.2 `same_as` signal), `Observation` (the quantized observation inside NRA). Continuous values are converted to integer units at the schema's resolution; this keeps the sufficient statistics integral, so INV-7 / INV-11 can be tested exactly without floating-point error. An unknown dimension is excluded by the mask (unknown ≠ zero).

**[`stats.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/stats.py)** — `SuffStats`: three integer counters per dimension (`n`, `s1`, `s2`) and an encounter count; the order of additions and removals does not change the result.

**[`model.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/model.py)** — Normal-Inverse-Gamma prior → Student-t predictive for continuous dimensions; Beta → Beta-Bernoulli for binary dimensions. `prior_from_predictive` builds the birth prior (a `κ`-weighted copy); `posterior_predictive`, `logpdf_parts`, `evidence` (`E(c, x)`), `background_logp`, the batched `evidence_matrix` (for exhaustive search) and the sequential `SeqModel` used in shadow evaluation live here.

**[`envelope.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope.py)** — `Envelope`: a (μ, s, ν) box for continuous dimensions, a q interval for binary dimensions. `EnvTable` holds the envelope copies of a routing table stacked together and computes upper bounds with `bounds`. Computation of the `sup` term (an implementation choice): the nearest point for μ, the clipped mode of the unimodal density for s, and for ν the larger of two safe lower bounds over a range split into geometric pieces; the bound is always safe and tightens as the number of pieces (`Impl.nu_pieces`) grows.

**[`graph.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/graph.py)** — Nodes refer to each other only by identity; a node handler cannot access another node's state (INV-13). Classes: `LinkCounter` (trials/successes), `ConceptNode`, `IndexNode`, `EntryNode`, `Background` (`p_0` and `N`), `AuditLog` (the experiment harness's complete encounter log; outside the model), `State` (all mutable state of one graph version; helpers such as `ancestors`, `descendants`, `roots`, `compute_envelope`).

**[`messages.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/messages.py)** — The Section 6.2 header fields and implementation additions (`sender_id`, `in_reply_to`, `hops`). `Cost` holds the message, hop and visit counters (`V_total`, `messages`, `hops`, and a second count with full merging, `hops_merged`). Message and hop counts are reported separately.

### Recognition

**[`recognition.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recognition.py)** — A query is processed in an event queue. The collector lives in `ENTRY` and holds only the state of its own query (`QueryState`; discarded when the query ends). Main elements: `Snapshot` (graph version, observation and `BACKGROUND` values), `node_evidence` (path-independent evidence), `handle_recognize`, `handle_expand`, `handle_evaluate`, `run_query`, `recognize` (a query left partial is repeated with an increased budget up to the upper limit, Section 7.6) and `exhaustive` (exhaustive search: the same prototypes, the same evidence formula, the same result selection; the only difference is that the whole graph is searched). `REPORT` and `EXPAND` are relayed along the execution path, `EVALUATE` is carried over semantic links; every relay is a hop.

**[`selection.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/selection.py)** — `select_result` is applied both to the NRA query and to exhaustive search (Section 7.5: best candidate, qualified ancestors `Q`, most general qualified ones `M`, reported concept, rivals, canonical owner). `order_key` is the deterministic ordering; `status_from` determines the states of Section 7.6. `QueryResult` is the result record; `comparable()` returns the fields compared with exhaustive search. 0.2 fields: `via`, `provisional`, `provisional_evidence`.

### Fast learning and memory

**[`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py)** — `zone_of` (strong / ambiguous / unexplained), `common_ancestor` (the most specific common ancestor of the rivals in the ambiguous zone), `learn` (single-counted update using the query's snapshot; the statistics and the envelope propagation they require become visible in the same version), `close_scene` (association and scene counters when a scene closes; only among canonical owners). `LearnOutcome` carries the zone, the canonical owner and the update set.

**[`structure.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/structure.py)** — `union_stats` (statistics of subnetworks, each descendant once), `update_set` (the owner and all its semantic ancestors), `move_assignment` (moves ownership; does not add a second time), `new_concept`, `place_in_routing`, `recompute_aggregate_scene_count`.

**[`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py)** — `Reservoir` (active sample; reservoir sampling, Vitter's Algorithm R), `UnresolvedStore` (unresolved records; quota and timeout), `EpisodeMemory` (permanent slots reserved for first encounters + surprise slots; on ties the smaller `observation_id` is evicted), `LossCounters` (records deleted because of limits), `SceneSketch` (KMV sketch; scene de-duplication in `SUBTREE` mode), `intersection_size` (intersection estimate and whether it is exact).

### Structural consolidation

**[`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py)** — Birth and split: pool → candidate → trial period → activation or retirement. Implementation choices: pool clustering by hard EM (diagonal Gaussian + Bernoulli; number of components by BIC), an in-sample pre-filter (`cluster_min_gain`), hard assignment to the highest-responsibility component in the shadow mixture. Functions: `refresh_pool`, `propose_candidates`, `observe_candidates`, `decide_candidates`, `activate`, `retire`; in 0.2, `_ready` (P3: a candidate born from a small cluster must satisfy the 0.1.0 birth condition before it becomes permanent).

**[`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py)** — Candidate pairs come from `ENTRY`'s bounded rival-pair counter. `ContextModel` (context channel: independent Beta-Bernoulli over scene companions), `MergeTrial` (appearance and context gains `Gv`, `Gc`), `propose_merges`, `observe_merges`, `decide_merges`, `apply_merge` (the identity with more encounters is kept; the other becomes `MERGED_INTO`).

**[`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py)** — `INDEX` promotion: only `INDEX` nodes whose records are all concepts are tested; for each member, a joint model built from the other members at proposal time is compared sequentially with a reference model. `propose_promotions`, `observe_promotions`, `decide_promotions`, `apply_promotion`.

**[`indexing.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/indexing.py)** — Routing tables, `INDEX` creation and envelope propagation. Grouping is R-tree-like: when a table overflows, its records are split in two by a quadratic split (Guttman) that tries to minimize the total envelope growth. `INDEX` is semantically transparent. Functions: `insert_record`, `remove_record`, `holder_under`, `quadratic_split`, `propagate_envelopes`.

### Recall and invariants

**[`recall.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recall.py)** — `lift_lcb` (the 0.1.0 formula), `recall_associations` (`DIRECT` or `SUBTREE`; the answer states which mode it was computed with; ancestor–descendant pairs are not computed; if the KMV sketch was truncated the result is marked "approximate"), `recall_episodes` (no completeness is claimed).

**[`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py)** — State-level checks (`check_inv1`, `check_inv2`, `check_inv3`, `check_inv4`, `check_envelopes`, `check_inv5_probes`, `check_inv7`, `check_inv13`, `check_inv14_state`, `check_inv15`), query-level helpers (`check_inv8_result`, `check_inv14_result`) and `check_structural`, which checks INV-1 … INV-7 before publication. Details: [[Specification and Invariants|EN-Specification-and-Invariants]].

### System

**[`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py)** — `System(schema, cfg)` ties all the parts together:

| Method | Role |
|---|---|
| `observation(rec)` | `EncounterRecord` → `Observation` |
| `recognize(obs, budget=None, count_cost=True)` | Message-passing query; if the 0.2 second stage is enabled, `extensions.post` is applied |
| `exhaustive(obs)` | Exhaustive search baseline |
| `observe(rec)` | Recognition + fast learning; `consolidate()` when the consolidation trigger is reached |
| `close_scene(scene_id)` | Scene closure: association and scene counters |
| `consolidate()` | Candidate, merge and promotion decisions; audit search of unresolved records; new proposals; shortcut maintenance; timeouts |
| `transaction(label, fn)` | Applies a structural change on a staged copy; publishes it if the invariants pass (INV-12) |
| `recall_associations(cid, rings=1, mode="DIRECT")`, `recall_episodes(cid)` | Recall |
| `bind_link(token, cid)`, `sweep_linked_pool()` | 0.2 (P2) signal binding |
| `n_concepts()` | Number of active concepts |

It also keeps the counters `cost_recognition`, `cost_learning`, `cost_consolidation`, `cost_recall`, `rejected_changes` (changes that failed the invariant check) and, for the experiment harness, `history`.

### 0.2 extensions

**[`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py)** — All functions are enabled by `Config.ext` flags; with the flags off, none of them changes the result. The second stage of recognition (`post`) runs after the message-passing query finishes and is outside the envelope/upper-bound guarantee: P5(a) dimension weights (`dim_weights`, `weighted_evidence`), P1 exemplar evidence (`exemplar_distance`, `exemplar_spread`; "rescue" and optional "veto") and P3 provisional concept reporting. P2/P4 helpers: `links_of`, `resolve_link`, `candidate_quota`, `host_cap`, `min_members`, `min_scenes`, `cluster_k`, `agglo_clusters` (agglomerative clustering). If the number of concepts does not exceed `rescore_limit`, it looks at all concepts; otherwise only at the concepts the query expanded; its cost is written to a separate counter. For which items are provisions, see [[Specification and Invariants|EN-Specification-and-Invariants]].

### Experiment harness

**[`world.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/world.py)** — Synthetic world generator (a Section 17 implementation choice). `WorldConfig` (default 100 categories, 8 continuous + 8 binary dimensions, 5% unknown dimensions, theme-based scenes), `make_world(wc, seed)`, `Stream(world, seed, n_encounters)` (deterministic scene-by-scene stream), `run_stream(system, stream, on_encounter=None)`. True category identities are known only to the experiment harness.

**[`harness.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/harness.py)** — `build_constructed` builds the NRA graph from the world's true hierarchy using NRA's own structural operations. This is a test fixture that bypasses learning; in the reports it is kept apart as the "constructed graph" and not mixed up with learned graphs. Also `add_extra_parents` (multi-parent DAG), `query_set` (known categories + noise at a `novel_frac` rate), `equivalent`, `run_queries`, `fit_alpha` (`V(N) ≈ a·N^α`, log–log least squares) and `oracle_bound_visits` (oracle bound diagnostic).

**[`metrics.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/metrics.py)** — `concept_majority`, `dcr`, `true_accuracy`, `wrong_existing`, `recall_at_1`, `memory_report`, `structure_report`.

**[`experiments.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/experiments.py)** and **[`report.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/report.py)** — The Section 15 experiment suite (constructed graphs, learned graphs, retention of old knowledge, two hop counts) and the summary tables. Commands: [[Reproducing Experiments|EN-Reproducing-Experiments]].

### Separate experiment arms

These modules do not change the production path (`recognize`, `learn`, the `Config` defaults, `envelope.py`, `indexing.py`); they carry their own options only internally.

- **[`coverage.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/coverage.py)** — Coverage of the lift lower confidence bound; development worlds only. Graph constructed from the true hierarchy, fixed concept set, two checkpoints (scene 200 and scene 1,000), `DIRECT` and `SUBTREE` (plus `SUBTREE` with the KMV sketch).
- **[`lift_bounds.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/lift_bounds.py)** — Comparison of three bound methods: `CUR` (the frozen 0.1.0 formula), `CP` (Clopper–Pearson joint bound), `BOOT` (scene-level bootstrap). "No method is declared the winner."
- **[`search_arm.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/search_arm.py)** — Envelope (`box` or segmented `functional`) × search order (`level`, `best_first`, `dive_then_level`) on constructed, static graphs. `arm_recognize` performs a single trial. The `best_first` order is not in the specification (7.3); making it permanent requires 0.2 approval (draft 14.12).
- **[`search_arm_exp.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/search_arm_exp.py)** — Runner for this arm: `dev` (selection of the number of segments G and the batch size b on the development seeds), `test` (new test seeds 3000–3004), `seen` (comparison only, on the already-seen seeds 2000–2004).
- **[`envelope_dyn.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope_dyn.py)** — Updating the functional envelope during learning; kept as a shadow and only reads the production state. Three publication policies (`eager`, `lazy` δ = 0, `lazy` δ > 0), two payload encodings (`full`, `delta`), a simple byte model (`ByteModel`), a safety check (`DynShadow.check_safety`), `ShadowSystem`.
- **[`envelope_dyn_exp.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope_dyn_exp.py)** — Runner for this arm: `dev` (1000–1003) and `test` (4000–4004); setups S1 (constructed graph) and S2 (graph learned from scratch).

## `tests/`

| File | Number of tests (functions) | Topic |
|---|---|---|
| [`conftest.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/conftest.py) | — | Shared fixtures; the test worlds use seeds separate from the development seeds |
| [`test_components.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_components.py) | 9 | Probability model, envelope bound, lift LCB, episodic memory, three-zone rule, single configuration point for the approved rules |
| [`test_invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_invariants.py) | 17 | INV-1 … INV-15 and a full check of `INDEX` promotion |
| [`test_v010.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_v010.py) | 15 | Provisions specific to 0.1.0: canonical owner and single counting, multi-parent online learning, two hop counts |
| [`test_exact_equivalence.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_exact_equivalence.py) | 5 | In the exact regime, the same best candidate as exhaustive search on every query |
| [`test_reproducibility.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_reproducibility.py) | 3 | Same seed → same learning path, counters and costs |
| [`test_search_arm.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_search_arm.py) | 6 | Safety of the functional envelope and exactness in the arms |
| [`test_envelope_dyn.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_envelope_dyn.py) | 13 | The published envelope stays above the true envelope in every version |
| [`test_lift_bounds.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_lift_bounds.py) | 6 | CUR, CP, BOOT helpers |
| [`test_ext_v02.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_ext_v02.py) | 12 | 0.2 proposals (P1–P6) |

With parametrized tests, 107 tests are collected in total (95 from 0.1.0 + 12 from 0.2). Running them: [[Installation and Testing|EN-Installation-and-Testing]].

## `apps/webcam-demo/`

There are two separate webcam demos with separate memories. In both, images never leave the computer; the servers listen only on `127.0.0.1` and `::1`. The parameters in the webcam demo are not the specification's frozen experimental values. For usage, see [[Webcam Demo Guide|EN-Webcam-Demo-Guide]]; for details of the eye and memory, see [[Eye: ResNet and Memory|EN-Vision-Eye-and-Memory]].

### Eight-feature demo (port 8765)

- **[`core.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/core.py)** — There is no camera here: the browser reduces each presentation to eight numbers (`FEATURES`: red share, green share, brightness, size in the image, aspect ratio, shape fill, edge and texture density, colour variety). `DemoBrain` passes these numbers to `nra.System` as encounter records and turns the answer into plain Turkish sentences (`observe`, `recognize`, `close_scene`, `set_name`, `recall`, `status`, `memory`, `save`, `load`). Concept names are kept outside NRA, only in the demo (Specification 3.2: a name is not part of the identity). `ThumbStore` keeps thumbnails under `resimler/`. `DEMO_PARAMS` are reduced values for live use (`kappa=0.05`, `n_candidate=6`, `n_min=8`, `consolidation_trigger=4`, `trial_window=80`, `cooldown=20`, `unresolved_timeout=200`); according to the code comment, in the fake-data trial with κ = 4, 15 concepts were born from four objects and none of them was recognized afterwards. State is written to `durum.pkl`.
- **[`server.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/server.py)** — Local HTTP server (default 8765; changed with the `PORT` environment variable). Page: [`index.html`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/index.html). Endpoints: `GET /api/status`, `/api/thumb`, `/api/recall`; `POST /api/observe`, `/api/recognize`, `/api/close_scene`, `/api/name`, `/api/reset`. No external dependencies: the standard library, numpy, scipy and `nra`.
- **[`fake_data_trial.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/fake_data_trial.py)** — End-to-end trial without a camera: four fake objects, learning, recognition, save/load.
- **[`kappa_trial.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/kappa_trial.py)** — The effect of κ (and optionally `n_aday`, the candidate threshold) with the same four fake objects.

### ResNet-50 eye demo (port 8766)

- **[`eye.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/eye.py)** — `Eye`: cropped 224×224 image → ResNet-50 trained on ImageNet (classifier layer removed) → 2048 numbers → scaling to unit length → fixed projection → 64 numbers → standardization with a fixed centre and scale. Weights are read from `eye_model/resnet50-0676ba61.pth` with `torch.load(weights_only=True)`; the calibration is in [`eye_calibration_v1.npz`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/eye_calibration_v1.npz). The calibration was computed not with real camera data but with proxy presentations generated from local sample images. NRA does not learn vision; NRA builds concepts on top of the numbers given by the off-the-shelf model. The ResNet weights are not retrained.
- **[`visual_memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/visual_memory.py)** — `VisualMemory`: a local exemplar memory over the 2048-dimensional ResNet features, independent of NRA. Cosine similarity (not probability); reporting a known object requires at least 3 supporting exemplars and a margin over rival objects. Constants: `MIN_SAMPLES = 3`, `MAX_SAMPLES = 48`, `MAX_OBJECTS = 64`, `MIN_SIMILARITY = 0.80`, `MIN_SUPPORT = 0.76`, `MARGIN = 0.04`.
- **[`eye_core.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/eye_core.py)** — `GozBrain(DemoBrain)`: the core that works with the 64-number eye; it keeps the exemplar memory and NRA together. The main answer on screen comes from the exemplar memory; the `[NRA: …]` note in the result line is NRA's own answer. Settings: `GOZ_PARAMS` (candidate quota 64 instead of 8), `GOZ_EXT` (P2, P3, P4 on: `links`, `provisional`, `cand_global_timeout=200`, `cand_quota_dynamic`, `entry_pool_quota=512`, `cluster_k_dynamic`, `cluster_method="agglo"`), `GOZ_BG` (the "strong prior" form of P6: `bg_lam0 = bg_a0 = bg_b0 = 50`). A typed name goes to NRA as a "same thing" signal (`link_token`). `NRA_AGREEMENT_UPGRADE = False`: the agreement rule, which would turn "not sure" into "I recognise this" when the two paths give the same name, is shipped switched off; turning it on is the document owner's decision. State is in `goz_durum.pkl`; only with `NRA_LOG_SAMPLES=1` (off by default), the 2048 features of non-live requests are written to `goz_ornekler.f32` and `goz_ornekler.jsonl`; thumbnails are under `goz_resimler/`. On first start, the old state is backed up and upgraded in place (`upgrade`).
- **[`eye_server.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/eye_server.py)** — Local HTTP server (default 8766). Page: [`eye.html`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/eye.html). Endpoints: `GET /api/status`, `/api/thumb`, `/api/recall`, `/api/export`; `POST /api/observe`, `/api/recognize`, `/api/close_scene`, `/api/name`, `/api/object_name`, `/api/exam_log` (result log of the experiment mode; only numbers and names, under `deney_kayitlari/`), `/api/reset`. Launcher: [`start.cmd`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/start.cmd).
- **[`nra_objects.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/nra_objects.py)** — Writes the taught objects as `nra-objects.json` and recognises them in another program, without the server; see the [[Integration Guide|EN-Integration-Guide]]. Test: `test_export.py`.
- **Tests** — [`test_learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/test_learning.py) (8 tests: single object, named views, save/load, phone regression and 0.2 tests) and [`test_api.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/test_api.py) (1 test: real image → ResNet → HTTP learning, in a temporary folder). 5 tests that rely on private camera recordings are skipped if the recordings are not present.

### Article generators

Under [`apps/webcam-demo/article/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/apps/webcam-demo/article) are the generator for the eye architecture article (`build_article.py`; figures with matplotlib) and, under `nra150/`, the tracing and build scripts for the 150-question Q&A report (`trace_scenarios.py`, `build_report.py`). According to their docstrings, the user's memory is neither loaded nor modified; the outputs stay in their own folders.

## `src/comparison/`

The baselines of Specification 15.3: COBWEB/CLASSIT, HNSW and COBWEB/CLASSIT + HNSW. The protocol ([`PROTOCOL.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/PROTOCOL.md)) was approved on 16 November 2026 and written before the runs. The `nra` package is only imported; none of its files is modified. Both baselines are code written within the project; the protocol explains why (the off-the-shelf `concept_formation` package has no `cutoff`; off-the-shelf HNSW libraries do not work directly with NRA's masked likelihood-ratio evidence) and uses off-the-shelf packages only for cross-checking.

| File | Role |
|---|---|
| [`__init__.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/__init__.py) | Adds the repository root to `sys.path`; `SONUC = results/comparison`, `PAKETLER = src/comparison/_vendor` (cross-checking only) |
| [`cobweb.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/cobweb.py) | COBWEB/CLASSIT: Fisher (1987) control structure (place, new child, merge, split); CLASSIT's 1/σ term, `acuity`, `cutoff`; nodes hold NRA's `SuffStats` counters. With `cutoff = 0` and `acuity = 1/(2√π)` it builds the same tree as `concept_formation` |
| [`hnsw.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/hnsw.py) | HNSW: Malkov and Yashunin (2020), Algorithms 1, 2, 4, 5; `mL = 1/ln M`; at most `2M` links in the base layer. Distances are precomputed in batch; counters count the values the algorithm requests. Distance spaces are selected in `isler.Uzaylar`: centre distance (L2), forward KL, reverse KL, Jeffreys |
| [`transform.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/transform.py) | Converting hierarchies into NRA-style graphs (same scorer, Specification 7.5); reducing the COBWEB tree (`en_kalabalik`, `kesit`, `bellege_sigdir`); labelled reference |
| [`metrics.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/metrics.py) | Shared scorer (`KavramKumesi`, `dogruluk`), memory counting (`nra_ogrenme_bellegi`, `nra_dizin_bellegi`), statistics and labels (`etiket_fark`, `etiket_oran`) |
| [`jobs.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/jobs.py) | Experiment jobs: `is_arama_nra`, `is_arama_hnsw`, `is_ogrenme_nra`, `is_ogrenme_cobweb`, `is_birlesim`; scoring `yapi_ve_puan` |
| [`seeds.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/seeds.py) | Seed sets and stage check; a seed that does not fit the stage is rejected |
| [`selection.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/selection.py) | Selection rules on the development seeds (operating point, HNSW and COBWEB selection) |
| [`run.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/run.py), [`run2.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/run2.py) | Run driver: validation, development, preselection, combination, freezing and test steps |
| [`pre_merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/pre_merge.py), [`hnsw_test_remaining.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/hnsw_test_remaining.py) | Helper drivers to use idle cores (they do not change the selection) |
| [`summary.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/summary.py) | SHA-256 digests of the `src/nra/` and `src/comparison/` sources |
| [`analysis.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/analysis.py) | Analysis and labelling of the test results |
| [`audit.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/audit.py) | Recomputes the main numbers from the raw files without using the analysis code; checks the discipline conditions |
| [`tables.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/tables.py), [`report_text.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/report_text.py), [`write_report.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/write_report.py) | Generation of the comparison report; numbers are read from the result files, not typed by hand |
| [`sinamalar/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/comparison/tests) | 22 unit tests (COBWEB, HNSW, converter); seeds 810–829 |
| [`capraz/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/comparison/crosscheck) | Cross-checking: `check_cobweb.py` (`concept_formation` 0.3.9) and `check_hnsw.py` (`faiss` 1.16.0) |
| [`smoke/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/comparison/smoke) | Smoke scripts used while the protocol was being written (smoke seeds 801–803 only); not results |

## `experiments/independent-checks/`

Scripts that re-check the numbers and claims in the reports with separately written code. They write their outputs (`out_*.json`) to their own folder. What they check and how they are run: [[Reproducing Experiments|EN-Reproducing-Experiments]].

| Group | Scripts |
|---|---|
| General check of the simulation | `verify_nra.py` (reproduction, independent evidence and exhaustive search, multi-parent single counting, growth exponents), `verify_owner.py` (canonical owner with multi-element `M`) |
| Envelope and search order | `verify_envelope.py`, `verify_envelope2.py`, `verify_envelope3.py`, `verify_hybrid.py`, `verify_hybrid_order.py`, `verify_bestfirst_budget.py` |
| Search core arm | `verify_search_arm.py`, `compare_search_arm.py`, `verify_dive.py` |
| Envelope update arm | `verify_envelope_dyn.py`, `verify_envdyn_merges.py` |
| Lift bound | `lift_coverage.py`, `lift_bounds_preview.py`, `verify_lift_bounds.py`, `verify_selection.py` |
| Scene counters (measurement for draft 14.9) | `verify_scene_counts.py` |
| Comparison protocol | `verify_comparison_selection.py`, `verify_comparison_matching.py`, `verify_comparison_root_lock.py` |

## `experiments/v02-measurements/`

The measurement setup of the 0.2 improvement package (P1–P6). The scripts in this folder do not touch the live webcam memory. Most of them read data files that are not in the repository (`apps/webcam-demo/test_data/phone_regression.npz`, `cok_nesne.npz`, `cok_nesne_sinama.npz`); for details, see [[Installation and Testing|EN-Installation-and-Testing]] and [[Reproducing Experiments|EN-Reproducing-Experiments]].

| File | Role |
|---|---|
| [`STAGE0_freeze.json`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/STAGE0_freeze.json) | SHA-256 digests of the development and test sets, the acceptance criteria written in advance, the configuration frozen before the final run |
| [`measure.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/measure.py) | NRA-only measurement setup (no exemplar memory): phone sequence and multi-object exam, unnamed and named |
| [`measure_demo.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/measure_demo.py) | The application's combined answer (exemplar memory + NRA), 0.1.0 and 0.2 arms |
| [`p4_synthetic.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/p4_synthetic.py) | Effect of P4 in the synthetic world (development seeds only) |
| [`multi_object_generate.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/multi_object_generate.py) | Draws the views of 48 + 12 synthetic objects and passes them through the real ResNet-50; only the 2048 raw numbers are saved |
| [`multi_object_exam.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/multi_object_exam.py) | Pre-proposal multi-object exam (exemplar memory unnamed/named, NRA only, association) |
| [`p1_pre_measurement.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/p1_pre_measurement.py) | Preliminary measurement of P1 as an outer layer |
| [`nra2048_measurement.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/nra2048_measurement.py), [`nra2048_second_round.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/nra2048_second_round.py) | NRA only, 64 and 2048 dimensions, phone sequence |
| [`sample_memory_measurement.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/sample_memory_measurement.py) | The same phone sequence with the exemplar memory on |
| [`calibration_wide.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/calibration_wide.py) | 128- and 256-dimensional calibration files for P5(b) |
| [`summary.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/summary.py) | Reduces the output of `measure.py` to short lines (stdin) |
| `*.json`, `*.log` | Raw results and run logs |

## `results/`

| Folder | Contents | Produced by |
|---|---|---|
| `run_full/` | Constructed and learned graphs, retention of old knowledge; `summary.md` | `nra.experiments`, `nra.report` |
| `hops_merged/` | Two hop counts | `nra.experiments --suite hops` |
| `oracle/` | Oracle bound diagnostic | `oracle_script.py` in the folder |
| `dev_tuning/` | Development grids (`grid`…`grid5`) and `summary.txt` | `dev2.py` and `agg.py` in the folder |
| `coverage/` | Lift LCB coverage | `nra.coverage` |
| `lift_bounds/` | Three bound methods | `nra.lift_bounds` |
| `search_arm/` | Search core arm | `nra.search_arm_exp` |
| `envelope_dyn/` | Envelope update arm | `nra.envelope_dyn_exp` |
| `src/comparison/` | Comparison: validation, development, `frozen_choices.json`, test | `comparison.run`, `analiz`, `denetim` |

## See also

- [[Architecture|EN-Architecture]] — conceptual account of the architecture the code implements
- [[Specification and Invariants|EN-Specification-and-Invariants]] — the provisions the modules implement
- [[Installation and Testing|EN-Installation-and-Testing]] — dependencies and tests
- [[Reproducing Experiments|EN-Reproducing-Experiments]] — commands, seeds and outputs
- [[Eye: ResNet and Memory|EN-Vision-Eye-and-Memory]] — the ResNet eye and the exemplar memory
- [[Webcam Demo Guide|EN-Webcam-Demo-Guide]]
- [[Status and Limitations|EN-Status-and-Limitations]]
- [[Roadmap and Contributing|EN-Roadmap-and-Contributing]]
- [[Home|EN-Home]]
