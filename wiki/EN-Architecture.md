🌐 [Türkçe](TR-Mimari) · **English**

# Architecture: Carrying Routing Logic Over to Learning

This page describes, at reference level, how NRA (Neural Routing Architecture) works: the concept = node principle, messaging only with neighbours, routing by content, the envelope and the safe upper bound, pruning without missing the right concept, the recognition threshold and the "I don't recognise this" answer, and two-speed learning (statistics update, and the birth, testing and consolidation of a candidate concept). The main account is based on Section 4 of the article, the exact definitions on the frozen specification (`docs/spec/nra-v0.1-specification.tr.md`, version 0.1.0), and the code in the `src/nra/` package. NRA is a research prototype (TRL 3); the routing part works correctly in tests, but it has not been shown to be better than established methods.

> **Notation:** Formula symbols are kept exactly as they appear in the Turkish specification (for example `T_tanı`, `δ_iniş`, `n_aday`); their code names are listed in [§14 Parameters](#14-parameters).

## Contents

1. [Overview](#1-overview)
2. [Mapping table from networks to NRA](#2-mapping-table-from-networks-to-nra)
3. [Core principles](#3-core-principles)
4. [Node types and identity](#4-node-types-and-identity)
5. [Links and counters](#5-links-and-counters)
6. [Input: encounter and feature vector](#6-input-encounter-and-feature-vector)
7. [Evidence and the recognition threshold](#7-evidence-and-the-recognition-threshold)
8. [Messaging: only with neighbours, routing by content](#8-messaging-only-with-neighbours-routing-by-content)
9. [Envelope and safe upper bound](#9-envelope-and-safe-upper-bound)
10. [Recognition flow and pruning](#10-recognition-flow-and-pruning)
11. [Result selection and "I don't recognise this"](#11-result-selection-and-i-dont-recognise-this)
12. [Two-speed learning](#12-two-speed-learning)
13. [Invariants](#13-invariants)
14. [Parameters](#14-parameters)
15. [Code map (`src/nra/`)](#15-code-map-nra)
16. [Measured status and limits](#16-measured-status-and-limits)

---

## 1. Overview

In NRA:

- **Every concept is represented by a node.**
- Nodes exchange messages **only with the neighbours they are connected to**.
- An observation (for example, the numerical features of an object coming from a camera) enters the network and, like a packet, **advances hop by hop** in search of the concept it belongs to.
- The difference from a network packet: **a recognition message has no destination address; it is routed according to its content.**

![Figure 6. Recognition in NRA: a branch whose upper bound stays below the recognition threshold is not opened. The numbers are illustrative.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-06-recognition.en.png)

*Figure 6. Recognition in NRA: a branch whose upper bound stays below the recognition threshold is not opened. The numbers are illustrative (figure labels in Turkish).*

The core idea of this structure is the **summary**: every node publishes a **safe upper bound** on the highest score that the concepts below it can give an observation. If this bound stays below the recognition threshold, the branch is not entered, because it is certain that the right concept cannot be found in that branch. In this way the red-car observation never visits the "fruit" branch; this elimination is done **without any risk of missing the right concept**.

Learning is also **local** and happens **at two different speeds**: every encounter immediately updates the statistics of the relevant nodes, while structural changes such as the birth of a new concept are made in a separate phase. **At no stage is the whole system retrained from scratch.**

## 2. Mapping table from networks to NRA

The mapping table from the article (for details on the networking concepts, see [[Networking Primer|EN-Networking-Primer]]):

| In a computer network | In NRA | Counterpart in the specification |
|---|---|---|
| Router | Node (a concept, or a directory node that only routes) | `CONCEPT`, `INDEX` nodes (§3.1) |
| Routing table | The node's limited local table containing only its own children | `routing_table`, at most `index_capacity` entries (§7.1) |
| Route summary ("`10.20.0.0/16` is behind me") | Envelope: a summary covering all the concepts below the node | `envelope` (§7.2) |
| Choosing the exit port by longest prefix match | Choosing which branches to open according to the safe upper bound computed from the envelope | Pruning rule (§7.4) |
| Routing update (OSPF LSA) | A concept advertising its summary to its parents when it changes | `PROTOTYPE_UPDATE` message (§6.3, §7.2) |
| TTL | The query's depth limit | `ttl` header field; decreases by one at every `RECOGNIZE` (§6.2, §7.3) |
| "Destination unreachable" (ICMP) | The answer "I don't recognise this" | Query status `NO_MATCH` (§6.4) |
| Advertising a new network | The birth of a new concept | Birth: pool → candidate → probation period → activation (§9.2) |

Additional analogies appearing in the specification and the code:

| In a network | In NRA | Note |
|---|---|---|
| OSPF Hello | `NEIGHBOR_HELLO` message | Reserved in the specification; **not used** in the lossless v0.1 (§6.3) |
| Deleting an unused ARP/MAC entry | Retiring a candidate that fails testing | §9.2 |
| `traceroute` | `execution_path` in the query output, the branches not opened, and the rivals | §7.5 |
| BGP-like concept sharing, VLAN-like separation of senses, DNS-like language binding | **Outside the scope** of v0.1; left to later versions | §1.4 |

## 3. Core principles

The six principles of the specification (§1.2):

| # | Principle | Meaning |
|---|---|---|
| 1 | Identity, meaning and access are separate | A concept's address determines its identity; learned links determine how it is accessed |
| 2 | Access is distributed | Structured messages, safe upper bounds and limited local tables are used; **there is no central concept table** |
| 3 | Learning has two speeds | Encounters update local statistics; structural changes are tested with independent evidence |
| 4 | Memory is selective | Statistics, learning samples, protected evidence and episodic memory are kept separate from one another |
| 5 | Success is determined by experiment | NRA turning out not to be better than existing methods is also a valid experimental result |
| 6 | The three relations are separate | The semantic relation, the routing relation and statistical ownership are not loaded onto the same link or counter |

## 4. Node types and identity

| Type | Role | Is it a concept? | Identity space |
|---|---|---|---|
| `ENTRY` | Starts and collects the query (collector); holds a limited entry table | No | `ENTRY-n` |
| `BACKGROUND` | Holds the distribution of all encounters (`p_0`) and the total number of scenes (`N`) | No | None |
| `CONCEPT` | A learned concept; an active processing node | Yes | `CONCEPT_n` |
| `INDEX` | Routing only; carries a summary envelope | No | `INDEX_n` |
| `CANDIDATE` | A candidate on probation; evaluated in the shadow | Not yet | `CONCEPT_n` (reserved) |

> **Rule:** Every concept is a node; not every node is a concept. An `INDEX` node only routes; it carries no concept name or meaning and is never returned as an answer. `BACKGROUND` is a shared statistical reference, **not a concept directory**.

### Identity rules

- An identity is a **flat, meaningless and permanent** number; it carries no category or location information.
- It is assigned once and **never reused** (including the identity of a retired candidate and of a merged concept).
- In a merge, the old identity lives on through a `MERGED_INTO` record; references to it are resolved to the new identity.
- **A name is not part of the identity.** In the webcam demo, the name given by the user (such as "kupa" (mug)) is a label attached to the node's identity.

| | Description |
|---|---|
| Identity | An unchanging number |
| Location | Its current connectional place in the network |
| Meaning | The distribution and relations learned over time |

### State held by a `CONCEPT` node

| Field | Content |
|---|---|
| `concept_id`, `status` | Identity; `ACTIVE` or `MERGED_INTO:<id>` |
| `birth_prior` | The prior taken at birth, which does not change afterwards |
| `exclusive_stats` | Sufficient statistics of the encounters owned directly by this node |
| `aggregate_stats` | Sufficient statistics of the encounters of this node and all its unique descendants |
| `semantic_parents`, `semantic_children` | Incoming and outgoing indexes of specialization links |
| `association_out` | Outgoing association links and their counters |
| `routing_table` | Child entries (concept or `INDEX`) and an envelope copy of each |
| `envelope` | The subnetwork envelope published to the parents |
| `active_sample` | A reservoir sample of the encounters owned by this node (default at most 64) |
| `scene_count`, `aggregate_scene_count` | Scene counters (for recall) |
| `typical_evidence` | Typical evidence level |
| `episodes` | Episodic memory records (default at most 20) |

> **Protocol rules do not live in the node.** All nodes run the same protocol; what differs from node to node is the state. For a plain-language account of what a node holds, see [[Eye, ResNet and Memory|EN-Vision-Eye-and-Memory]].

## 5. Links and counters

| Type | Meaning | Cycles | Used in recognition? |
|---|---|---|---|
| Specialization A → B | B is a more specific form of A | Forbidden | Yes |
| Association A → B | When A is seen, B is also seen in the same scene | Allowed | **No** (used in recall) |
| Index P → X | Carries no meaning; routes | Forbidden | Yes |
| Shortcut `ENTRY` → X | Carries no meaning; provides a good candidate early | None | Yes |

- Links are **directed**.
- Every link carries a single type-specific probability as **two counters**: how many times it was tried and how many times it worked. The ratio gives the strength, the number of trials gives the confidence; interpretation is done with a Beta prior.
- Similarity is not stored in the link; it is computed from two distributions.
- The recognition graph (specialization + index links) is a **directed acyclic** graph.

## 6. Input: encounter and feature vector

- NRA **does not process raw images.** The sensor (the "eye") is outside NRA and produces a fixed-length **feature vector** for each encounter. In the webcam demo this vector is 64 numbers (see [[Eye, ResNet and Memory|EN-Vision-Eye-and-Memory]]).
- **Encounter:** observations in which the same entity is tracked without interruption; a single learning example.
- **Scene:** the context of encounters observed together.
- **Unknown is not zero:** `known_mask` states which dimensions were measured; 0 means "observed and absent".

| Encounter record field | Content |
|---|---|
| `observation_id`, `encounter_id`, `scene_id` | Record, encounter and scene identities |
| `timestamp`, `sensor_type`, `schema_version` | Time, sensory modality (`VISION` in v0.1), schema version |
| `features`, `known_mask` | Feature vector and measured dimensions |

## 7. Evidence and the recognition threshold

Every concept has a single, self-contained **predictive distribution** `p_c(x)`. For continuous dimensions a Student-t predictive based on Normal-Inverse-Gamma is used, and for binary dimensions a Beta-Bernoulli predictive; the dimensions are assumed to be conditionally independent (an explicit assumption).

**Evidence** is how much better the concept explains the observation than the background does (a log-likelihood ratio):

```text
E(c, x) = Σ_{k ∈ K_x} [ log p_c(x_k) − log p_0(x_k) ]

K_x : known dimensions in the observation
p_c : the concept's canonical predictive distribution
p_0 : the distribution of BACKGROUND in the query snapshot
```

In plain terms, the node answers this question: *"Do these numbers fit my mean and spread markedly better than they fit an ordinary image that belongs to no concept?"*

| Property | Description |
|---|---|
| Path independence | The evidence is the same no matter by which path the concept is reached |
| Recognition threshold `T_tanı` | The magnitude of the evidence and its sufficiency are separate; the threshold is calibrated by experiment, and zero is not assumed to be sufficient. In the code `T_recog`, default 6.0 nats |
| Snapshot | A query runs on a single snapshot of the graph and the models; updates are applied after the query finishes |

## 8. Messaging: only with neighbours, routing by content

- Messages are logical; in v0.1 they are processed in an **event queue**. The simulation is lossless and deterministic.
- A free, unlimited channel is not assumed: the path each message follows is defined and **its cost is counted**. Every relay is one hop.
- A `RECOGNIZE` message **has no destination address** (`destination_id` may be empty); it is routed by content.

### Header fields

| Field | Content |
|---|---|
| `query_id`, `message_id`, `branch_id` | Query, individual message and branch identities |
| `message_type` | Message type |
| `source_id` | The node that started the query (the collector) |
| `destination_id` | Destination; may be `null` in a recognition message |
| `ttl` | Remaining depth |
| `priority` | Priority |
| `schema_version`, `graph_version` | Feature schema and the query's snapshot |
| `payload` | Message-specific content |

### Message types (v0.1)

| Type | Direction | Role |
|---|---|---|
| `RECOGNIZE` | Parent → child | Asks the node for its own evidence and the bounds of its children |
| `REPORT` | Node → collector | Identity, type, evidence, semantic parents, upper bounds of the child entries |
| `EXPAND` | Collector → node | The children to be opened at the next level |
| `ALREADY_VISITED` | Node → sender | A short reply to a second arrival of the same query |
| `EVALUATE` | Collector → ancestor | Asks a not-yet-evaluated semantic ancestor of the best candidate for its evidence |
| `CONFIRM` | Collector → owner and its ancestors | Announces the learning update |
| `PROTOTYPE_UPDATE` | Node → parents | Publishes the new envelope (similar to an OSPF LSA) |
| `NEIGHBOR_HELLO` | Between neighbours | Reserved; not used in v0.1 |
| `RECALL_ASSOCIATIONS`, `RECALL_EPISODES` | From a concept | Association and episode recall |

### Query statuses

| Status | Meaning |
|---|---|
| `COMPLETED` | All unpruned branches were opened |
| `PARTIAL_TTL` | An unpruned branch could not be opened because the TTL ran out |
| `PARTIAL_BUDGET` | An unpruned branch could not be opened because the budget ran out |
| `NO_MATCH` | It was shown, through the bounds, that no concept can pass the recognition threshold ("I don't recognise this") |

> A search that ends because of TTL or budget **is not a successful search.**

## 9. Envelope and safe upper bound

Every node publishes an envelope that **covers, dimension by dimension,** the predictive parameters of all the concepts in its subnetwork (a parameter box for a continuous dimension, a probability interval for a binary dimension). Parameters coming from birth priors are also included in the envelope.

```text
U_u(x) = Σ_{k ∈ K_x} [ sup_{θ ∈ Θ_{u,k}} log p(x_k | θ) − log p_0(x_k) ]

Required property:   U_u(x) ≥ max_{c ∈ T_u} E(c, x)
(T_u: all concepts in u's subnetwork)
```

| Rule | Description |
|---|---|
| Safety comes first | A **loose but safe** bound is accepted; a **tight but unsafe** bound is not |
| Atomicity | A model update and the envelope change it requires are applied in the same version; exactness is not claimed with a stale envelope |
| Advertisement | When the envelope widens, the node sends `PROTOTYPE_UPDATE` to all its parents; these messages are counted in the cost |
| Table limit | No table exceeds `index_capacity` entries; when it does, entries are grouped so that the total envelope growth is minimal and placed under `INDEX` nodes (R-tree-like; Guttman's quadratic split) |

> **Why "without missing the right concept"?** The upper bound is a value that no concept in the subnetwork can exceed. If the bound is below the threshold, no concept in that branch can pass the threshold. Therefore not opening such a branch does not change the result. The network counterpart: if a route summary does not cover the destination, the packet is not sent in that direction.

## 10. Recognition flow and pruning

### Flow steps

1. `ENTRY` receives the encounter and requests the snapshot from `BACKGROUND` (`log p_0(x_k)` for every known dimension, and `N`).
2. `ENTRY` opens a query. An upper bound is computed for every entry in the entry table; these form the first level. The best evidence `S_best` is initially undefined.
3. At every level:
   1. The collector applies the pruning rule and the budget.
   2. Each node to be opened receives `RECOGNIZE` from its parent (TTL decreases by one).
   3. If the node has already received the query, it returns `ALREADY_VISITED`. If not, and if it is a concept, it computes its own evidence; it computes an upper bound for every entry in its table and sends a `REPORT` to the collector.
   4. When all the reports for the level have arrived, the collector updates `S_best` and announces the children to be opened with `EXPAND`.
4. When no branches remain to be opened, the result is selected.

### Pruning rule

```text
branch u is pruned  ⇔  U_u(x) < max( T_tanı , S_best − s_min )

S_best : the highest concept evidence computed so far across the whole query
s_min  : separation margin (protects close rivals)
```

- The rule ensures that **every rival that could come within `s_min` of the winner is fully evaluated**. The output of the search is not the full ranking but **the best candidate and the set of close rivals**.
- The `S_best` known to a node may be stale; a stale value only causes less pruning and does not compromise safety.

### Recognition flowchart

```mermaid
flowchart TD
    A["Eye: image → feature vector (64 numbers)"] --> B["ENTRY: query opened, BACKGROUND snapshot taken"]
    B --> C["For each entry in the entry table, upper bound U is computed from the envelope"]
    C --> D{"U < max(T_tanı, S_best − s_min)?"}
    D -- "Yes" --> E["Branch pruned: no concept in that subnetwork can pass the threshold"]
    D -- "No" --> F{"Any TTL or budget left?"}
    F -- "No" --> G["Branch could not be opened: query PARTIAL_TTL / PARTIAL_BUDGET"]
    F -- "Yes" --> H["RECOGNIZE: node REPORTs its evidence and child bounds"]
    H --> I["Collector updates S_best, announces children to open with EXPAND"]
    I --> D
    E --> J{"Any branches left to open?"}
    I --> J
    J -- "No" --> K{"Best evidence ≥ T_tanı?"}
    K -- "Yes" --> L["Result: recognized concept + close rivals + path followed"]
    K -- "No" --> M["NO_MATCH: 'I don't recognise this'"]
    L --> N["Fast learning: counters of owner and its ancestors are updated"]
    M --> O["Observation goes to ENTRY pool: source of candidate concepts"]
```

### Two search regimes

| Regime | Condition | Expected |
|---|---|---|
| Exact | Unlimited budget, safe envelopes | The same best candidate as exhaustive search |
| Budgeted | Limited budget | Lower cost; a miss is possible |

A missed concept is possible **only in a partial search**.

## 11. Result selection and "I don't recognise this"

1. **Best candidate** (`best_evidence_concept`): the concept with the highest evidence.
2. **Ancestor evaluation:** the evidence of the best candidate's not-yet-evaluated semantic ancestors is requested with `EVALUATE`.
3. **Qualified ancestors:** ancestors whose evidence exceeds both `T_tanı` and `E(b, x) − δ_iniş`.
4. **Reported concept** (`reported_concept`): the most general among the qualified ones; if there is more than one, it is chosen by a deterministic ordering (first evidence, then the number of confirmed encounters, then the smaller identity).
5. **Rivals:** concepts that are neither an ancestor nor a descendant of the best candidate and whose evidence is above `max(T_tanı, E(b, x) − s_min)`.
6. **Canonical owner:** the single node to which the encounter will be counted.

Example from the specification: if `E(A) = 5.00`, `E(B) = 5.06`, `δ_iniş = 0.20` and B is a child of A, the best candidate is B and the reported concept is A.

**The result output** contains these fields: `best_evidence_concept`, `reported_concept`, `reported_alternatives`, `canonical_owner`, `evidence_score`, `rivals`, `execution_path`, `valid_semantic_paths`, `status`. Recording which nodes the query passed through and the closest rival makes it possible to trace the decision like `traceroute`.

> **"I don't recognise this" is not an error; it is part of the design.** `NO_MATCH` is returned when no visited concept passes `T_tanı` **and** the upper bound of every unopened branch stays below `T_tanı`. The system does not force the observation into a class. Being able to say that it does not know is also the first step to learning a new concept: unrecognized observations accumulate in the pool, which is the source of candidate concepts.

## 12. Two-speed learning

| | Fast learning | Structural consolidation |
|---|---|---|
| When | At every encounter, after the query finishes | In a separate step; triggered by counters |
| What changes | Counters and envelopes of the relevant nodes | Graph structure: birth, merging, `INDEX` construction and promotion |
| Measure | — | Mean log-predictive gain per encounter, `G` |
| Code | [`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py) | [`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py), [`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py), [`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py), [`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py) |

### 12.1 Fast learning: the three-zone rule

| Zone | Condition | Update | Where the encounter is written |
|---|---|---|---|
| Strong | Status `COMPLETED`, best evidence above `T_tanı`, no rivals | The canonical owner and all its semantic ancestors | To the owner's sample |
| Uncertain | Evidence above `T_tanı`, but there are rivals or the search is partial | The owner (the most specific common ancestor of the rivals) and its ancestors | To the owner, flagged as "unresolved" |
| Unexplained | Status `NO_MATCH` | No concept | To the `ENTRY` pool |

- **Single counting:** every encounter has a single canonical owner; in a multi-parent graph a descendant is counted once even if it is reached by different paths.
- The update is a **counter and sum update**: there is no backpropagation and no weight adjustment.
- `BACKGROUND` is updated with every encounter.
- **Limit:** No rule can catch a confident but wrong recognition without external feedback.

### 12.2 Structural consolidation: a single measure

```text
G = (1/N) Σ_t [ log p_ayrı(x_t) − log p_tek(x_t) ]

G > δ_ayır                 → separate structure preferred
G < δ_birleş               → merged structure preferred
δ_birleş ≤ G ≤ δ_ayır      → current structure kept
```

(`p_ayrı`: separate structure; `p_tek`: single structure.)

Common rules:

- **Data separation:** the data that creates a candidate and the data that tests it are separate; the gain is measured only on encounters that arrive **after** the candidate is created.
- **Shadow evaluation:** until it is activated, a candidate does not enter the production graph and does not affect any answer.
- **Atomic application:** a structural change is applied in one go as a new graph version after the invariants have been verified.
- **Cooldown:** after a structural operation, the reverse operation cannot be performed on the same nodes for a while.

### 12.3 How is a new concept born?

The plain account in the article: when observations that resemble one another but are not recognized accumulate, a **candidate concept** forms; this candidate is **tested** against new observations and, if it is seen to be genuinely useful, turns into a **permanent node**.

The steps in the specification:

1. **Pool.** An encounter owned by a node is added to that node's sample. Encounters that no concept can explain go to the `ENTRY` pool.
2. **Candidate.** During consolidation the pool is clustered locally. A cluster containing at least `n_aday` encounters and at least two different scenes is proposed as a `CANDIDATE`. The candidate's birth prior is the current distribution of the node under which it is born.
3. **Probation period.** On encounters arriving after the candidate, the mixture gain is measured (`p_aday`: candidate; `p_kalan`: remainder):
   ```text
   G = (1/N) Σ_t [ log( π · p_aday(x_t) + (1 − π) · p_kalan(x_t) ) − log p_A(x_t) ]
   ```
4. **Activation.** If `N ≥ n_min` and `G > δ_ayır`, the candidate is activated as a child in the next graph version; ownership of its encounters is transferred to it.
5. **Retirement.** If the condition has not been met when the probation window is full, the candidate's identity is retired and its encounters return to the pool.

> **The first concept is also born this way; it is not created by hand.** Splitting is not a separate mechanism: it is multiple births at the same node.

### 12.4 Other structural operations

| Operation | Summary |
|---|---|
| **Merging** | Two concepts that remain persistent rivals are merged if they are equivalent in both the appearance and the context channel; the identity with more encounters remains, the other becomes `MERGED_INTO` |
| **`INDEX` construction** | When a table exceeds `index_capacity`, entries are grouped; the goal is tight upper bounds, not meaning |
| **`INDEX` promotion** | If the members share a common and predictable structure, the `INDEX` is promoted to a new concept |

### 12.5 Naming in the webcam demo

According to the article, in the mode in which the user teaches by giving the object a name, accuracy in the synthetic test rises from 33% to 88%; learning on its own, without names, is still weak. This naming feature comes with the 0.2 extensions added on top of the 0.1.0 specification (see `docs/reports/v0.2-improvement-proposal.tr.md` and [`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py); with the flags off, the behaviour is that of 0.1.0).

## 13. Invariants

The specification has 15 invariants; each corresponds to an automatic test in the simulation ([`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py), `tests/test_invariants.py`). Those that define the architecture most directly:

| No. | Invariant |
|---|---|
| INV-2 | The recognition graph is directed and acyclic |
| INV-3 | Every active concept has at least one path from `ENTRY` |
| INV-4 | No routing table exceeds `index_capacity` |
| INV-5 | In every snapshot, `U_u(x) ≥ max E(c, x)` (envelope safety) |
| INV-9 | In the exact regime, a pruned branch contains no concept within `s_min` of the best candidate; `NO_MATCH` is returned only when shown by the bounds |
| INV-10 | A `CANDIDATE` does not affect the production graph or the recognition answer |
| INV-13 | No node holds a concept directory beyond its limited local table; the collector holds only the state of its own query |

Full list: [[Specification and Invariants|EN-Specification-and-Invariants]].

## 14. Parameters

The defaults are in the `Params` class in `src/nra/config.py`. These values were chosen **only in development worlds** and frozen before testing; the webcam demo changes some of them with its own settings.

| Parameter (specification / code) | Role | Default |
|---|---|---|
| `T_tanı` / `T_recog` | Recognition threshold | 6.0 (nats) |
| `s_min` | Separation margin: protection of close rivals | 1.5 |
| `δ_iniş` / `delta_descend` | Reported specificity level | 1.0 |
| `δ_ayır` / `delta_split` | Acceptance threshold for a new split | 0.05 |
| `κ` / `kappa` | Pseudo-count weight of the birth prior | 4.0 |
| `n_aday` / `n_candidate` | Minimum encounters to propose a candidate | 10 |
| `n_min` | Minimum test encounters for a structural decision | 30 |
| `TTL` / `ttl` | Query depth | 64 |
| `index_capacity` | Upper limit of a routing table | 8 |
| `reservoir_quota` | Active samples per node | 64 |
| `candidate_quota` | Number of candidates tested at the same time | 8 |
| `episode_capacity` | Episode slots per concept | 20 |

## 15. Code map (`src/nra/`)

| Module | Role | Specification |
|---|---|---|
| [`graph.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/graph.py) | Nodes (`ConceptNode`, `IndexNode`, `EntryNode`, `Background`), link counters, state; nodes refer to one another only by identity | §3–4 |
| [`ids.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/ids.py) | Identity assignment and identity log (`MERGED_INTO`, `RETIRED`, `PROMOTED_TO`) | §3.2 |
| [`schema.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/schema.py) | Feature schema and encounter record | §2 |
| [`stats.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/stats.py) | Sufficient statistics: count, sum, sum of squares (integer counters) | §3.3, §8.2 |
| [`model.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/model.py) | Probability model and evidence (Student-t, Beta-Bernoulli, birth prior) | §5 |
| [`messages.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/messages.py) | Message header and cost counters | §6 |
| [`envelope.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope.py) | Envelope and safe upper bound computation | §7.2 |
| [`indexing.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/indexing.py) | Routing tables, `INDEX` construction, envelope publication | §7.2, §8.4, §9.4 |
| [`recognition.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recognition.py) | Message-passing recognition query (`run_query`, `recognize`) and exhaustive search for comparison (`exhaustive`) | §6–7 |
| [`selection.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/selection.py) | Result selection and query statuses; the same selection is also applied to exhaustive search | §7.5, §8.2 |
| [`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py) | Fast learning: three-zone rule, single counting, counter updates | §8 |
| [`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py) | Birth and splitting: pool → candidate → probation period → activation/retirement | §9.2 |
| [`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py) | Merging | §9.3 |
| [`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py) | Promotion of an `INDEX` to a concept | §9.5 |
| [`structure.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/structure.py) | Shared helpers for structural changes | §8–9 |
| [`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py) | Active sample (reservoir), protected evidence store, episodic memory | §10, §11.3 |
| [`recall.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recall.py) | Association and episode recall | §11 |
| [`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py) | Checks of the invariants | §12 |
| [`config.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/config.py) | Parameters, approved rules, implementation choices, 0.2 flags | §13, §17 |
| [`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py) | The whole system: recognition + fast learning + consolidation + recall; structural changes are applied on a staged copy | — |
| [`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py) | 0.2 proposals (enabled by flag) | v0.2 draft |
| [`world.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/world.py), [`harness.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/harness.py), [`experiments.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/experiments.py), [`metrics.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/metrics.py), [`report.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/report.py) | Synthetic world, experiment harness, experiments, metrics and report tables | §15 |

Detailed code guide: [[Code Guide|EN-Code-Guide]].

## 16. Measured status and limits

The summary from Section 10 of the article (details: [[Results and Evaluation|EN-Results-and-Evaluation]]):

![Figure 10. Mean number of nodes visited per query in a pre-built network of 10,000 concepts.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-10-visits.en.png)

*Figure 10. Mean number of nodes visited per query in a pre-built network of 10,000 concepts.*

| Topic | Status |
|---|---|
| Correctness of routing | In **all 6,100 queries** tested, NRA gave the same recognition result as exhaustive search |
| Visit cost | In the pre-built network of 10,000 concepts, a mean of **642** nodes per query; **131** in the experimental arm that uses a tighter summary |
| Teaching by naming | Accuracy in the synthetic test **33% → 88%** |
| Learning without names | About **40%** (100 categories), **7%** (1,000 categories): still weak |
| Scaling | The number of visits grows at almost the same rate as the number of concepts; the targeted sublinear growth has **not yet been achieved** in the main version |
| Superiority | NRA has **not been shown** to be better than established methods |

> **Key points**
>
> - The word "decentralized" today describes **the architecture, not the hardware**: the nodes are parts of a simulation running inside a single program on a single computer. What is decentralized is the way decisions are made.
> - As long as the envelope is safe, pruning does not miss the right concept; a miss is possible only in a partial search that is budgeted or whose TTL runs out.
> - Most of the components used are not new on their own; what is being tried is making them work together in a single decentralized architecture.

## See also

- [[Networking Primer|EN-Networking-Primer]]
- [[Brain and Routing Analogy|EN-Brain-and-Routing-Analogy]]
- [[NRA vs Neural Networks|EN-NRA-vs-Neural-Networks]]
- [[Eye, ResNet and Memory|EN-Vision-Eye-and-Memory]]
- [[Specification and Invariants|EN-Specification-and-Invariants]]
- [[Code Guide|EN-Code-Guide]]
- [[Results and Evaluation|EN-Results-and-Evaluation]]
- [[Status and Limitations|EN-Status-and-Limitations]]
- [[Glossary|EN-Glossary]]
