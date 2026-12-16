🌐 [Türkçe](TR-Kullanim-Alanlari) · **English**

# Use Cases

This page summarizes the kinds of work in which NRA's architectural properties could provide value, and the conditions required for that. The content is based on Section 9 of the article. **To date, NRA has not been tried in a factory, on a production line or at any other real site.** The evidence we have comes from simulations and from a camera setup built on a desk. What is listed below are not proven use cases but **candidate areas** suggested by the properties of the architecture.

> **Warning:** Nothing on this page is a product promise. NRA is a research-stage prototype (TRL 3) and has not been shown to be better than established methods. See [[Status and Limitations|EN-Status-and-Limitations]].

## Contents

1. [Example scenario: a factory with little data](#1-example-scenario-a-factory-with-little-data)
2. [The classical approach and the approach NRA proposes](#2-the-classical-approach-and-the-approach-nra-proposes)
3. [The operator's teaching flow](#3-the-operators-teaching-flow)
4. [Situations in which NRA could provide value](#4-situations-in-which-nra-could-provide-value)
5. [Under what conditions does it work without large training data?](#5-under-what-conditions-does-it-work-without-large-training-data)
6. [What has not yet been done](#6-what-has-not-yet-been-done)

---

## 1. Example scenario: a factory with little data

| Situation | Details |
|---|---|
| Product variety | **Forty kinds of parts** move along the production line |
| Data | There is **no time** to collect thousands of labelled photographs for each part |
| Team | There is **no data science team** to process this data |
| Rate of change | **A new part is added** to the line **every month** |

## 2. The classical approach and the approach NRA proposes

| Step | Classical approach | Approach NRA proposes |
|---|---|---|
| Data | Data are collected and labelled | The operator shows the part to the camera **a few times** and from a few different angles |
| Teaching | A model is trained and deployed to the site | The operator **says the part's name**; the system creates a node for this part |
| New part | The process **starts over** | The same procedure is repeated; **nothing needs to be redone for the old parts** |
| Unknown part | Assigned to the closest class | The system says **"I don't recognise this"** and asks the operator |

The counterparts of this difference in the architecture: new concept = new node, the old ones do not change; if there is no match, `NO_MATCH`. See [[Architecture|EN-Architecture]] and [[NRA vs Neural Networks|EN-NRA-vs-Neural-Networks]].

## 3. The operator's teaching flow

The step list of the scenario in the article:

1. The operator places the new part in front of the camera.
2. They show the part **a few times** and **from a few different angles / distances**.
3. They **say the part's name**.
4. The system creates a **node** for this part.
5. In subsequent showings the system recognizes the part by its name.
6. When the system encounters a part it does not recognise, it answers **"I don't recognise this"** and **asks the operator**.
7. When a new part arrives on the line, steps 1–4 are repeated for that part only.

For how this flow is carried out in today's webcam setup, see [[Webcam Demo Guide|EN-Webcam-Demo-Guide]].

## 4. Situations in which NRA could provide value

| Situation | Examples | Related NRA property |
|---|---|---|
| **A product range with few examples that changes often** | Recognizing parts, packaging, labels and tools | New concept = new node; no retraining |
| **Work in which saying "I don't know" costs less than a wrong decision** | Sorting, pre-screening, routing to an operator | The "I don't recognise this" answer as part of the design |
| **Environments where data cannot leave the organization** | Places operating on closed networks, such as military units and defence organizations | Learning takes place on the device; there is no need to send data to the cloud or to use a graphics card |
| **Environments where decisions must be explained** | Quality and audit records | The answer to "why was this decision made?" can be traced (the query's path is recorded) |
| **Systems taught in the field by non-experts** | Warehouses, laboratories, workshops and educational robotics | Teaching by showing and naming |
| **Data other than images** | Learning the normal operating state of a machine | NRA processes not images but sequences of numbers; instead of the eye, a sensor that turns vibration, sound or temperature measurements into numbers could be used. **This has not yet been tested** |

## 5. Under what conditions does it work without large training data?

According to the article, with today's measurements the system works when the following conditions are met:

| # | Condition | Explanation and measured status |
|---|---|---|
| 1 | **The eye must be able to tell the objects apart** | NRA sees only the numbers the eye produces. If two objects resemble each other in these numbers, NRA cannot tell them apart either. In the first live trial, **the bottle and the mug were learned; the pen, however, did not turn into a reliable concept** |
| 2 | **The object must be given a name** | In teaching where the user gives a name by saying "this is a mug", accuracy in the synthetic test rises **from 33% to 88%**. The system's learning on its own, without names, is **still weak** |
| 3 | **The object must be shown in several different ways** | A single showing teaches only a single angle; the object needs to be shown several times from different angles and distances |
| 4 | **The concepts must differ from one another at a coarse scale** | "Is it a screw or a nut?" is a realistic question for now; "does this screw have a hairline crack in its thread?" is not. Fine defect inspection requires a specialized eye that can see that defect |

> **Key points**
>
> - Environments where data and teaching time are limited are the environments NRA **was designed for**.
> - To be able to say that the system really works in a factory, **it has to be tried in the field; this trial has not yet been carried out.**
> - NRA's success is limited by the quality of the eye; what the eye cannot tell apart, NRA cannot tell apart either. See [[Eye, ResNet and Memory|EN-Vision-Eye-and-Memory]].

## 6. What has not yet been done

The work required before any claim can be made in any of the candidate areas on this page, as named in the article's "Next steps" and "Sharing the code with researchers" sections:

- A direct comparison on real images with simple methods built on a frozen eye (for example, nearest neighbour).
- Real camera testing with many objects and more than one user.
- Improving learning without names.
- Distributing the nodes across separate machines, and trials with data other than images.
- A trial at a real site (factory, production line, etc.).

Details: [[Roadmap and Contributing|EN-Roadmap-and-Contributing]].

## See also

- [[Architecture|EN-Architecture]]
- [[Eye, ResNet and Memory|EN-Vision-Eye-and-Memory]]
- [[NRA vs Neural Networks|EN-NRA-vs-Neural-Networks]]
- [[Webcam Demo Guide|EN-Webcam-Demo-Guide]]
- [[Results and Evaluation|EN-Results-and-Evaluation]]
- [[Status and Limitations|EN-Status-and-Limitations]]
- [[Roadmap and Contributing|EN-Roadmap-and-Contributing]]
