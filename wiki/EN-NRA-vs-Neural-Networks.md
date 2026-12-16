🌐 [Türkçe](TR-NRA-ve-Yapay-Sinir-Aglari) · **English**

# NRA vs Neural Networks

This page uses comparison tables to explain how NRA differs from classical artificial neural networks and from large language models (LLMs): where knowledge resides, how it is learned, how a new concept is added, what happens when something unknown is encountered, and whether a decision can be traced. The content is based on Sections 5 and 8 of the article. This comparison **is not an answer to the question "which is better?"**: the success that neural networks have achieved today is plain to see; NRA is a research-stage prototype that approaches a different question by a different route.

> **Don't be misled by the name:** Although its name contains the word "neural", NRA is not an artificial neural network. The difference shows up in the questions of **where knowledge resides** and **how it changes**.

## Contents

1. [Four analogies](#1-four-analogies)
2. [Summary comparison: classical ANN and NRA](#2-summary-comparison-classical-ann-and-nra)
3. [Training and learning: ANN, LLM and NRA](#3-training-and-learning-ann-llm-and-nra)
4. [Properties not built into a classical neural network](#4-properties-not-built-into-a-classical-neural-network)
5. [Related methods in the neural network field](#5-related-methods-in-the-neural-network-field)
6. [NRA does not replace an LLM](#6-nra-does-not-replace-an-llm)
7. [There is also a neural network in the NRA setup](#7-there-is-also-a-neural-network-in-the-nra-setup)

---

![Figure 7. In an artificial neural network knowledge is spread across the weights; in NRA every concept is a separate node.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-07-ann-vs-nra.en.png)

*Figure 7. In an artificial neural network knowledge is spread across the weights; in NRA every concept is a separate node (figure labels in Turkish).*

## 1. Four analogies

The article explains the difference with four analogies.

### 1.1 Soup and library — where is the knowledge?

| Artificial neural network: soup | NRA: library |
|---|---|
| Knowledge is like the salt in a soup: every spoonful tastes of it, but you cannot point to the salt or take it back out of the soup | Every concept is a separate book on the shelf and has an identity |
| The knowledge "car" is spread across millions of weights | Putting a new book on the shelf does not require rewriting the other books |

### 1.2 Sculpture and city — how is something new added?

| Classical neural network: sculpture | NRA: city |
|---|---|
| It is trained over many rounds with a large dataset and **backpropagation**, and then training is finished | It grows like a city: a new neighbourhood is built and a sign is put up at its entrance |
| If you want to add a new figure, the sculpture usually has to be **re-carved** | The old streets stay where they are |
| Otherwise the network may **forget** part of what it learned before [7] | When a new network is added to the internet, the internet is not restarted either; only the new route is advertised |

**Backpropagation:** carrying the error backwards from the output to the input and correcting all the weights little by little. The phenomenon of new learning damaging old learning is known in the literature as "catastrophic forgetting / interference" (McCloskey and Cohen, 1989; see [[References|EN-References]]).

### 1.3 Multiple-choice exam and "address not found" — when facing the unknown

| Standard classifier | NRA |
|---|---|
| Like a student taking a multiple-choice exam: even when shown an object it has never seen before, it **ticks one of the options** | The answer **"I don't recognise this"** is part of the design; it is the counterpart of the network's **"destination unreachable"** message |

Being able to say that it does not know is also the first step to learning a new concept: in NRA, unrecognized observations accumulate in the pool, which is the source of candidate concepts (see [[Architecture|EN-Architecture]]).

### 1.4 Black box and traceroute — can a decision be traced?

| Neural network: black box | NRA: traceroute |
|---|---|
| It is hard to explain **why** a particular answer was given | Which nodes a query passed through, which branch was not opened and why, and which concept was the closest rival of the winner **are recorded** |

This is like tracing the path a thought followed with the `traceroute` command (see [[Networking Primer|EN-Networking-Primer]]).

## 2. Summary comparison: classical ANN and NRA

| | Classical artificial neural network | NRA |
|---|---|---|
| **Where is the knowledge?** | Spread across all the weights | Each concept in a separate node |
| **How does it learn?** | Batch training with large data and backpropagation | At every encounter, through local counter updates |
| **New concept** | Usually retraining | A new node; the old ones do not change |
| **Something it does not know** | Still chooses a class | Can say "I don't recognise this" |
| **Traceability** | Difficult | The query's path can be seen step by step |
| **Maturity** | Decades of proven success | A research-stage prototype |

> **The last row of the table matters.** This comparison is not an answer to the question "which is better?" The success that neural networks have achieved today is plain to see. NRA approaches a different question by a different route, and the value of this approach **has to be shown by experiments**.

## 3. Training and learning: ANN, LLM and NRA

### 3.1 How is a neural network trained?

1. Thousands, often millions, of examples are collected.
2. The network produces a prediction for each example.
3. The error is computed and, through backpropagation, **all the weights** are corrected by small amounts.
4. The process is repeated by **passing over the dataset many times**.
5. When training is finished, the weights are **frozen** and the model is put into use.
6. When a new class is to be added, the model usually needs to be **retrained** or **fine-tuned** (fine-tuning: training an already trained network for a short while longer on new data).

### 3.2 Large language models (LLMs)

- LLMs (Large Language Models) are the same method applied **at a very large scale**: billions of weights, internet-scale text, and training that lasts weeks in data centres.
- The task the model learns is **"predicting the next word piece"**; language, knowledge and reasoning ability emerge as by-products of this task.
- After training is finished, the weights **do not change** during use; information told to the model in a conversation stays limited to that conversation.

### 3.3 Learning in NRA

- At every encounter only **the counters of the relevant node** are updated (count, sum, sum of squares). There are no weights trained by backpropagation.
- A new concept is added as a new node; the old nodes are not touched.
- Learning and use happen at the same time: the system learns while it is running.

Details: [[Architecture|EN-Architecture]] (two-speed learning) and [[Eye, ResNet and Memory|EN-Vision-Eye-and-Memory]] (what a node holds).

### 3.4 Three-way comparison table

| | Neural network training | LLM training | Learning in NRA |
|---|---|---|---|
| **What changes?** | All the weights | Billions of weights | Only the counters of the relevant node |
| **How much data?** | When training from scratch, hundreds to thousands of examples per class | Internet-scale text | In the first trial, a few showings per concept (with the name spoken); **no systematic measurement has been made yet** |
| **When does it learn?** | Before use, in a separate training phase | Before use | During use, at every encounter |
| **Hardware** | Usually a graphics card | A data centre | An ordinary computer |
| **Adding something new** | Retraining or fine-tuning | Retraining, fine-tuning, or supplying documents from outside | A new node; the old ones are not touched |
| **What it can do** | Classification, detection, prediction | Language generation, reasoning, writing code | Learning and recognizing concepts |

## 4. Properties not built into a classical neural network

| Property | In NRA | In a classical neural network |
|---|---|---|
| **A concept's identity** | The knowledge "mug" can be pointed to directly, its content can be inspected, and how many times it has been seen can be read | The last layer has weights belonging to the mug class, but the knowledge that makes a mug a mug is spread across all the preceding layers |
| **Deleting or correcting a single concept** | For a wrongly learned concept it is enough to remove the corresponding node; other concepts are not affected | Making a model "forget" a single class is a research topic in its own right |
| **Knowing the amount of evidence** | Every node knows how many observations it is based on; a concept seen twice and a concept seen two hundred times do not answer with the same level of confidence | — |
| **"I don't recognise this" as part of the design** | If there is no match, the observation is not forced into a class | A class is chosen anyway |
| **No separation between training and use** | The system learns while running; there is no retrain-and-reload step | Training and use are separate phases |
| **Trace of the decision** | Which nodes the query passed through and which branch was not opened and why are recorded | Black box |

## 5. Related methods in the neural network field

The neural network field also has methods that aim to address these gaps:

| Method | Gap it targets |
|---|---|
| Exemplar-based learning | Representing a concept explicitly through examples |
| Few-shot learning | Learning a new class from little data |
| Open-set recognition | Separating the unknown as "unknown" |
| Continual learning | Learning new things without forgetting the old |

> **NRA's difference** is that it treats these properties not as solutions added afterwards but as **the basic rules of the architecture**. Whether this difference yields a measurable gain has not yet been shown; a direct comparison with simple methods built on a frozen eye (for example, nearest neighbour) is on the article's "next steps" list. See [[Status and Limitations|EN-Status-and-Limitations]].

## 6. NRA does not replace an LLM

> **Key points**
>
> - NRA is **not** a system that will replace an LLM. It does not construct sentences, answer questions or summarize text.
> - It performs a much narrower task: **it forms concepts from what it sees** and reports which concept a later observation belongs to, or that it **belongs to none of them**.
> - An LLM draws its strength from very large data. NRA's question is exactly the opposite: **without large data and without a separate training phase, how much can be learned while the system is running?**
> - NRA has not been shown to be better than established methods.

## 7. There is also a neural network in the NRA setup

NRA's camera-based demo setup uses a pre-trained, frozen neural network (ResNet-50) to turn the image into numbers. This is not a contradiction: ResNet **perceives**, NRA **learns and recognizes**. Details: [[Eye, ResNet and Memory|EN-Vision-Eye-and-Memory]].

## See also

- [[Architecture|EN-Architecture]]
- [[Eye, ResNet and Memory|EN-Vision-Eye-and-Memory]]
- [[Brain and Routing Analogy|EN-Brain-and-Routing-Analogy]]
- [[Use Cases|EN-Use-Cases]]
- [[Status and Limitations|EN-Status-and-Limitations]]
- [[Glossary|EN-Glossary]]
- [[References|EN-References]]
