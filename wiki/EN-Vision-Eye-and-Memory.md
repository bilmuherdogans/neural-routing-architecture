🌐 [Türkçe](TR-Goz-ResNet-ve-Bellek) · **English**

# Eye, ResNet and Memory

This page answers two questions about NRA's camera-based demo setup: (1) Why is there a neural network (ResNet-50) in the setup, and what is its job? (2) When a concept is learned, where and in what form is that knowledge kept, and what happens when the program is closed? The content is based on Sections 6 and 7 of the article, and the details on the comments in the `apps/webcam-demo/` and `src/nra/` code. In short: **ResNet perceives, NRA learns and recognizes**; what is learned is not a picture but a small summary of counters and sums held inside the concept node itself.

## Contents

1. [ResNet's role: the eye](#1-resnets-role-the-eye)
2. [From an image to 64 numbers](#2-from-an-image-to-64-numbers)
3. [The eye is a replaceable part](#3-the-eye-is-a-replaceable-part)
4. [A mug has been learned: where is the knowledge?](#4-a-mug-has-been-learned-where-is-the-knowledge)
5. [What a concept node holds](#5-what-a-concept-node-holds)
6. [When the mug is shown again](#6-when-the-mug-is-shown-again)
7. [Persistence: what happens when the program closes?](#7-persistence-what-happens-when-the-program-closes)
8. [File sizes and hardware](#8-file-sizes-and-hardware)
9. [What "decentralized" does and does not mean](#9-what-decentralized-does-and-does-not-mean)

---

## 1. ResNet's role: the eye

NRA's camera-based demo setup also contains an artificial neural network: **ResNet-50** [6]. This is a widely used **50-layer** network pre-trained on millions of photographs for image recognition. This is not a contradiction, because the roles of the two components are separate.

![Figure 8. ResNet perceives, NRA learns and recognizes.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-08-resnet.en.png)

*Figure 8. ResNet perceives, NRA learns and recognizes (figure labels in Turkish).*

### The network card analogy

| Network card | ResNet (eye) |
|---|---|
| Takes the electrical signal on the cable and turns it into bits | Takes the image from the camera and turns it into 2048 numbers (the setup reduces this to 64) |
| **Does not decide** where the packet will go | **Does not decide** which concept the image belongs to |

### Properties of the ResNet used

| Property | Status |
|---|---|
| Training | Pre-trained (on ImageNet, according to the code comments) |
| Weights | **Frozen**; they do not change while the setup is running |
| Final classification layer | **Removed**; there is no layer that names objects |
| Does it say "this is a mug"? | No |
| Does it learn from the objects shown to it? | No |

### Division of roles

| Component | What it does |
|---|---|
| **Eye (ResNet-50)** | Turns the image into numbers |
| **NRA** | Forms the concept, decides which observation belongs to which concept, gives the answer "I recognise this" or "I don't recognise this" |

## 2. From an image to 64 numbers

According to the comments in `apps/webcam-demo/eye.py`, the processing pipeline is:

1. The cropped object image is resized to **224×224**.
2. ResNet-50 (with the classifier layer removed) turns the image into **2048 numbers**.
3. This vector is scaled to unit length.
4. It is reduced to **64 numbers** by a **fixed projection** (the first principal components of the classifier weights; 64×2048).
5. It is standardized with a fixed centre and scale.

**Only these 64 numbers** go to NRA; NRA itself (the `nra` package) does not change. NRA does not learn to see: the ready-made model does the seeing, and NRA builds concepts on top of the numbers it provides. According to the code comments, the image is not written to disk and does not leave the computer.

> **Note:** According to the code comments, the calibration of the projection was computed not from real camera data but from proxy representations generated from local sample images.

## 3. The eye is a replaceable part

| Version | Eye | What goes to NRA |
|---|---|---|
| First version | There **was no** ResNet; simple measurements extracted from the image (such as colour share, brightness, size, edge density) | **8 numbers** |
| Today's "real eye" trial | Frozen ResNet-50 + fixed projection | **64 numbers** |

> **Key points**
>
> - The quality of the eye affects the result **directly**: a good eye makes NRA's job easier; **objects that a weak eye cannot tell apart, NRA cannot tell apart either.**
> - NRA processes not the image but **a sequence of numbers**. For this reason it is thought that another sensor (vibration, sound, temperature) could take the place of the eye; this has not yet been tested. See [[Use Cases|EN-Use-Cases]].
> - The specification, too, defines the sensor as outside NRA: "NRA does not process raw images" (`docs/spec/nra-v0.1-specification.tr.md`, §2.1).

## 4. A mug has been learned: where is the knowledge?

Scenario: A mug was shown to the camera, its name was spoken, and the system learned this concept. The next day, when the same mug is shown, the system answers "kupa" (mug).

Questions that come to mind: If there is no central database, where is this knowledge kept? Is a picture of the mug stored somewhere and compared with the new image?

**Answer: Pictures are not compared.**

| Statement | What it means | What it does not mean |
|---|---|---|
| "There is no central table" | There is no record that matches all concepts in one place | "Nothing is stored" |
| Counterpart in networks | Routers have memory too; what does not exist is a list of the whole internet kept in a single place | — |
| Counterpart in NRA | There is stored knowledge; what does not exist is a central record table that matches things in the form **"this picture = mug"** | — |

![Figure 9. What is learned is not a picture but a small summary held inside the mug node itself.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-09-where-is-the-mug.en.png)

*Figure 9. What is learned is not a picture but a small summary held inside the mug node itself.*

## 5. What a concept node holds

The eye turns the image of the mug into 64 numbers. These numbers reach the "mug" node, and the node updates its own counters. The complete set of information held in a concept node:

| Held in the node | What it is for | Specification / code field |
|---|---|---|
| **Encounter count** | Shows how many times the concept has been seen and how strong the evidence is | `count` ([`stats.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/stats.py)) |
| **Sum and sum of squares for each feature** | The mean and spread are computed from these values: they give how the mug usually looks and how much its appearance varies | `s1`, `s2` (`exclusive_stats`, `aggregate_stats`) |
| **Birth prior** | The default starting knowledge about the concept when it is first formed | `birth_prior` ([`model.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/model.py)) |
| **Envelope** | The summary advertised to the parent node; routing is done with it | `envelope` ([`envelope.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope.py)) |
| **Local routing table** | Summaries of its own children only | `routing_table` ([`indexing.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/indexing.py)) |
| **Link counters** | Two numbers for each link: how many times it was tried, how many times it worked | `LinkCounter` ([`graph.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/graph.py)) |
| **At most 64 sample observations** | Samples stored as numbers; used if the concept needs to be split or merged | `active_sample`, `reservoir_quota = 64` ([`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py)) |
| **At most 20 episode records** | Records when and in which scene the concept was last seen | `episodes`, `episode_capacity = 20` ([`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py)) |

> **Key points**
>
> - This list contains **no weights trained by backpropagation**; all the values held are **counters and sums**.
> - When a new observation arrives, its values are added to the corresponding counters.
> - The name ("kupa" (mug)) is a **label** attached to the node's identity; the identity itself is a meaningless, permanent number.
> - According to the specification, statistics come from counters, not from the sample; even if the sample is deleted, the statistics are not corrupted (§10.2).

In the code the counters are integers: according to the comments in `stats.py`, three integer counters are kept per dimension (`n`, `s1`, `s2`), and because all operations are on integers, the order of additions/removals does not change the result.

## 6. When the mug is shown again

1. The eye produces **a new sequence** of 64 numbers.
2. These numbers enter the network and, routed according to the envelopes, **reach the mug node** (see [[Architecture|EN-Architecture]]).
3. The node answers this question: *Do these numbers fit my mean and spread markedly better than they fit an ordinary image that belongs to no concept?*
4. If they fit, the answer is **"kupa" (mug)**; if not, it is **"I don't recognise this"**.

The system does not **memorize** a single image of the mug; it holds a summary of how the mug usually looks and how much its appearance varies. This is why the mug can be recognized even when it is shown from a slightly different angle. (Technically, this comparison is the log-likelihood ratio between the concept's predictive distribution and the background distribution, and it is compared with the recognition threshold.)

## 7. Persistence: what happens when the program closes?

**The knowledge is not erased.** In today's setup the situation is as follows:

| Stage | What happens |
|---|---|
| **While running** | All nodes are held in the computer's memory (RAM). Recognition and learning take place in memory |
| **After every showing** | The whole network is written to **a single file** on disk (`durum.pkl`) |
| **When reopened** | The program reads this file and continues where it left off |
| **If the file is deleted** | The system starts **from scratch**, knowing nothing |
| **If the file is copied to another computer** | With the same code version, what was learned moves to that computer as well |

### Atomic writing

1. The state is first written to **a temporary file**.
2. This file then **replaces the actual file** (`os.replace` in the code).
3. Result: even if the power fails during writing, **the previous save is not corrupted**.

### Forced-shutdown test

This was tested by force-closing and reopening the program: **the concepts, names and answers given remained exactly the same.**

> **Note on the file name:** The article calls the state file `durum.pkl`. In the code, the first 8-number setup uses `apps/webcam-demo/durum.pkl`, while the setup that works with the ResNet eye uses a separate file, `goz_durum.pkl`; the memories of the two setups are separate from each other. The writing method (temporary file + replacement) is the same in both.

### Thumbnail images

To be able to show concepts on screen, the setup keeps small **thumbnail images in a separate folder**. These images:

- are **not** part of NRA,
- are **not used** in recognition,
- and deleting them **does not affect** recognition.

## 8. File sizes and hardware

The file is small, because it contains no images:

| State | File size |
|---|---|
| After the first showing | **88 KB** |
| After 48 showings | **114 KB** |
| After 20,000 showings with synthetic data | **4–5 MB** |

**Hardware:** The setup runs on **an ordinary computer without a graphics card**.

For installing and using the setup, see [[Webcam Demo Guide|EN-Webcam-Demo-Guide]].

## 9. What "decentralized" does and does not mean

> **Limit:** The word "decentralized" today describes **the architecture, not the hardware**.

| What is decentralized | What is not decentralized (today) |
|---|---|
| The way decisions are made: no node sees the whole network | The nodes are parts of a simulation running inside a single program on a single computer |
| No operation scans all concepts | Everything is written to a single file |
| Every node knows only its own state and its neighbours' summaries | — |

This structure **lends itself to** distributing the nodes **across separate machines** in the future; however, this **has not yet been done** (it is on the article's "next steps" list; see [[Roadmap and Contributing|EN-Roadmap-and-Contributing]]).

## See also

- [[Architecture|EN-Architecture]]
- [[NRA vs Neural Networks|EN-NRA-vs-Neural-Networks]]
- [[Webcam Demo Guide|EN-Webcam-Demo-Guide]]
- [[Use Cases|EN-Use-Cases]]
- [[Status and Limitations|EN-Status-and-Limitations]]
- [[Glossary|EN-Glossary]]
- [[References|EN-References]]
