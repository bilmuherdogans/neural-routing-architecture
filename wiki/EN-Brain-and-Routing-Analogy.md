🌐 [Türkçe](TR-Beyin-ve-Yonlendirme-Benzetmesi) · **English**

# Brain and Routing Analogy

This page explains NRA's starting question and the analogy that gave rise to it: a resemblance between computer networks and the human brain, built around the question "how is the right destination found when there is no central table?" The page is based on Section 3 of the article and lists explicitly the places where the analogy **does not hold** as well as those where it **does**. NRA does not claim that the brain works this way; it only asks whether the decentralized routing logic of networks can be turned into a learning model that works with content instead of addresses.

> **The author's explicit caveat:** "In this article we do not claim that the brain works this way; we only take the following question seriously: can the decentralized routing logic of networks be turned into a learning model that works with content instead of addresses?" (Article, §3)

## Contents

1. [Starting observation: red car, green plum](#1-starting-observation-red-car-green-plum)
2. [What is assumed about the brain](#2-what-is-assumed-about-the-brain)
3. [What networks and the brain have in common](#3-what-networks-and-the-brain-have-in-common)
4. [Where the analogy does not hold](#4-where-the-analogy-does-not-hold)
5. [From the analogy to NRA: the question asked](#5-from-the-analogy-to-nra-the-question-asked)
6. [Similar principles and dissimilar mechanisms](#6-similar-principles-and-dissimilar-mechanisms)

---

## 1. Starting observation: red car, green plum

When you imagine a red car, the image appears in your mind at once; along with it, perhaps a road, the sound of an engine or a toy from childhood also comes to mind. **A green plum does not.**

This ordinary event is in fact a **network question**: in a structure made of a great many units, none of which knows the whole, how and why is the desired information reached correctly?

The situation on the internet is similar: someone who types `abc.com` does not end up at `xyz.org`, even though no device along the path knows the whole internet. For details on the networking side, see [[Networking Primer|EN-Networking-Primer]].

## 2. What is assumed about the brain

The article relies only on the following general facts about the brain. The source for each is on the [[References|EN-References]] page.

| Fact | Statement in the article | Source |
|---|---|---|
| Scale | The brain has about **eighty-six billion neurons** (nerve cells) and a far greater number of **synapses** (connection points) linking them | [1] Azevedo et al. (2009) |
| Representation of a concept | According to a widespread view in neuroscience, a concept is **the pattern of a distributed assembly of neurons that become active together**; memories and knowledge are likewise stored in the **strength of the connections** between neurons | [2] Hebb (1949) |
| The index idea | There are theories proposing that the hippocampus serves as a kind of **index** for memories; however, this index is not a list read line by line like a routing table | [3] Teyler and DiScenna (1986) |
| Absence of a centre | As far as is known, the brain has no central record, similar to a database table, that shows where each concept is located | — |
| Locality | No neuron knows the whole brain; each neuron communicates only with the neighbours it is connected to | — |

### Two sides of the question "where is the knowledge?"

The knowledge "car" is inside this structure, but it does not sit in a single cell like a file. That is why saying "the knowledge is stored here" is **both right and wrong**: the knowledge is somewhere, but not in one single place.

## 3. What networks and the brain have in common

![Figure 5. In a network the address determines the destination; in the mind, the content does.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-05-network-and-mind.en.png)

*Figure 5. In a network the address determines the destination; in the mind, the content does (figure labels in Turkish).*

| Property | Internet | Brain (widespread view reported by the article) |
|---|---|---|
| Central table | None; there is no single table containing all addresses | None, as far as is known |
| What the units know | Each hop knows only its neighbour | Each neuron communicates only with the neighbours it is connected to |
| Result | The packet reaches the right destination | The thought reaches its target |
| Wrong destination | Someone who types `abc.com` does not end up at `xyz.org` | The thought "red car" does not go to "green plum" |

The common point is this: **there is no central table, each hop knows only its neighbour, and yet the right destination is reached.**

## 4. Where the analogy does not hold

The article states the limits of the analogy explicitly. These limits also directly affect how NRA is designed.

| Limit | In a network | In the mind |
|---|---|---|
| What determines the destination? | An **address** | **Content** |
| The question asked | "Where?" | "What fits these features?" |
| Example | The packet goes to address `203.0.113.80` | When "red, with wheels, with windows" is said, the concept that fits these features becomes active |
| Calling by number | Routine | Nobody tells their brain "**fetch concept number 4,817**" |

In addition:

- **Scientific uncertainty:** Exactly how the brain stores and retrieves concepts is **still an open question** in neuroscience.
- **Index ≠ table:** Even the "index" theory proposed for the hippocampus does not mean a list read line by line like a routing table.

> **Key points**
>
> - The analogy is a **source of questions**, not a claim.
> - In a network, routing is done by address; in NRA it is done **by content**. This difference is reflected directly in NRA's design: a recognition message in NRA has no destination address. See [[Architecture|EN-Architecture]].
> - NRA is not presented as a model of how the brain works.

## 5. From the analogy to NRA: the question asked

The single question the article draws from this section is:

> Can the decentralized routing logic of networks be turned into a learning model that works **with content instead of addresses**?

NRA is a concrete attempt to answer this question. What was taken from networks and what was changed:

| Taken from networks | How it was changed in NRA |
|---|---|
| Decentralized structure, communicating only with neighbours | Every concept is a node; nodes exchange messages only with the neighbours they are connected to |
| Route summary | Envelope: a safe upper bound on the highest score that the concepts below a node can give an observation |
| "Destination unreachable" | The answer "I don't recognise this" |
| Destination address | **Removed**: a recognition message is routed according to its content |

The specification carries the same caution: the document claims that the architecture is internally well defined and can be carried over into simulation; it **does not claim** that scalability, learning success or scientific originality have been proven, nor **that the brain works this way** (see `docs/spec/nra-v0.1-specification.tr.md`, introduction).

## 6. Similar principles and dissimilar mechanisms

Among the project documents, `docs/article/nra-article-draft.tr.md` (the section "Beyinle ilişkisi ve önceki çalışmalar" (Relation to the brain and prior work)) additionally lists that the resemblance between NRA and the brain remains **at the level of theory**.

### Similar principles

| Principle | Counterpart in NRA |
|---|---|
| Two-speed learning | The idea that a new experience is recorded quickly and consolidated in a separate process also exists in memory theories; in NRA the statistics update is fast, and structural change happens in a separate step |
| What is seen together gets connected | NRA's association counters are the statistical counterpart of the idea that the connection between cells that fire together is strengthened |
| No centre | No node sees the whole network |
| The index idea | The theory proposing that the hippocampus holds not the content but an index pointing to the content is among the specification's sources |

### Dissimilar mechanisms

| In NRA | In the brain (widespread view) |
|---|---|
| A concept is **a single node** | A concept is a pattern of activity distributed across many cells |
| Search proceeds round by round; a collector, headed messages and a visit budget are used | These are engineering tools |
| There is an **exactness guarantee** such as "the same answer as exhaustive search" | The brain works approximately and noisily |
| Statistics are **explicit counters** | — |
| v0.1 receives no reward or error signal (no external feedback) | — |

> **Note:** A study on "packet switching in the brain" is also in the specification's reference list (Graham and Rockmore, 2011). This is a hypothesis, not an established fact.

## See also

- [[Networking Primer|EN-Networking-Primer]]
- [[Architecture|EN-Architecture]]
- [[NRA vs Neural Networks|EN-NRA-vs-Neural-Networks]]
- [[Status and Limitations|EN-Status-and-Limitations]]
- [[Glossary|EN-Glossary]]
- [[References|EN-References]]
