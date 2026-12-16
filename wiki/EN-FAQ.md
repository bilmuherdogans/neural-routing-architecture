🌐 [Türkçe](TR-SSS) · **English**

# Frequently Asked Questions

This page collects questions that someone new to NRA might ask, with short answers. Every answer is based on a document in the project; for details, each links to the relevant wiki page. In short: NRA is an experimental learning architecture that keeps concepts in separate nodes and routes an observation to the right concept according to its content; it is a research prototype (TRL 3), and it has not been shown to be better than established methods.

---

## Basic concepts

### 1. What is NRA?

It is a memory architecture that learns while it runs: it builds concepts from observations, stores each concept in a separate node with a persistent identity, and reaches these concepts through content-based message routing [K-01, K-17]. The idea comes from the routing logic of computer networks: no router knows the whole network, yet the packet reaches the right destination. See [[Networking Primer|EN-Networking-Primer]], [[Architecture|EN-Architecture]].

### 2. Is NRA an artificial neural network?

No. The word "Neural" in its name describes its source of inspiration; there is no neural network inside the architecture. The core uses only `numpy` and `scipy` [B-08]. Knowledge is not spread across weights; each concept has its own statistics and its own identity. See [[NRA vs Neural Networks|EN-NRA-vs-Neural-Networks]].

### 3. The webcam demo has ResNet-50; isn't a neural network being used, then?

It is used, but as an "eye". The pre-trained ResNet-50 turns the image into numbers; its weights are not retrained. NRA does not learn to see; it builds concepts on top of the 64 numbers the model provides (`apps/webcam-demo/eye.py`). The perceiver is separate from the core [K-17]. See [[Eye: ResNet and Memory|EN-Vision-Eye-and-Memory]].

### 4. Will NRA replace large language models (LLMs)?

No. According to the management review, NRA does not compete with large models; it is a candidate memory component that could work alongside them (`NRA_EXECUTIVE_REPORT.md`, Section 10). The current code accepts only the `VISION` sense type [K-19]; it does not work with text. "Long-term memory for AI assistants" is only a candidate use case and has not been tested. See [[Use Cases|EN-Use-Cases]].

### 5. Does the brain really work like this?

That is not claimed. The specification states it explicitly: the document does not claim that the brain works this way (`nra-v0.2-specification-draft.tr.md`, introduction). The brain is an analogy and a source of inspiration. See [[Brain and Routing Analogy|EN-Brain-and-Routing-Analogy]].

### 6. What does "decentralised" mean? Does it run on several computers?

No. "Decentralised" describes the way decisions are made, not the hardware: no node sees the whole network. Today all nodes run on a single computer, in a single program, and are written to a single file. Distributed operation has not been measured (article; [B-12], [B-10]).

## Learning and recognition

### 7. Can NRA say "I don't know"?

Yes, by design. If no concept passes the threshold, the result is "no match"; if it is caught between two concepts, it says "not sure" [K-09]. **But in practice this is weak:** in synthetic testing it wrongly said "I recognise it" for 86–94% of untaught objects; in the real-camera session, for 6 of 12 questions [D-09, D-11]. See [[Results and Evaluation|EN-Results-and-Evaluation]].

### 8. Where is a learned object stored?

In the architecture, each concept is stored in its own node: its statistics, a limited number of exemplars, episode records and its links [K-01, K-14]. In the webcam demo everything stays on the local disk: `apps/webcam-demo/durum.pkl` in the eight-number demo and `apps/webcam-demo/goz_durum.pkl` in the real eye. Concept images are in a separate folder. See [[Webcam Demo Guide|EN-Webcam-Demo-Guide]].

### 9. Is what it learned erased when I turn off the computer?

No. The memory is written to disk after every showing and read back when the server starts. The only thing that is not persistent is the empty-background recording; you record it again each time you open the page (`webcam-trial-guide.tr.md`, "Kapatıp açınca ne kalır?" (What remains after closing and reopening?)).

### 10. How many showings does it need to learn an object?

On the real-eye page, at least 3 showings with a name; 6–10 different angles are recommended (`apps/webcam-demo/README.md`). Three examples are a lower bound, not a guarantee. When learning without names, a concept is born later: in the eight-number demo, when three objects were shown in turn, the first concept was born at roughly the 20th showing (measured with synthetic data).

### 11. Why shouldn't I start with a single object?

Because recognising means discriminating. If only one thing is shown, there is nothing else to discriminate it from, and the system recognises it very narrowly. With a real camera, in a lesson where only a hand was shown, 7 of 24 showings were recognised; after a pen was taught in between, 19 were recognised (`webcam-trial-guide.tr.md`). Show at least 2–3 different objects in turn.

### 12. Why does naming matter so much?

With 0.2 extension P2, the name is passed to NRA as a "these are the same thing" signal. In the synthetic 48-object test, accuracy rose from 0.333 to 0.875 with named teaching; with unnamed teaching it was 0.281 (0.333 in 0.1.0) [D-09, D-10]. Most of this difference comes from the name being additional information; it is not "better learning under the same conditions".

### 13. Can I correct something it learned wrongly?

In the architecture, deleting a single concept means removing that node (article, §8). In the current webcam demo, however, there is no "wrong" button and no way to delete a single concept; something learned wrongly can be fixed only by deleting the entire memory and teaching again. If two concepts were born from the same object, you can give both the same name.

### 14. Does it forget old things when it learns something new?

As a mechanism, the counters of old nodes are not touched; there is no forgetting of the weight-overwriting kind. But in the synthetic experiment, as new categories arrived, the accuracy of early categories fell from 0.74 to 0.52; whether this is permanent degradation was not disentangled [D-07]. The claim that "it learns without damaging what it already knows" is not supported by this data.

## Comparison and status

### 15. Is NRA better than COBWEB / HNSW / vector databases?

Not shown. In the comparison run under a protocol written in advance, COBWEB was more accurate at 100 categories (0.543 and 0.639 versus NRA's 0.424); at 10,000 concepts, NRA's current design performed 8.28 times more score computations than HNSW for the same hit rate [D-05, D-06]. The only guaranteed point where NRA comes out ahead is that the exact regime returns the same result as exhaustive search. See [[Results and Evaluation|EN-Results-and-Evaluation]].

### 16. Then what is NRA's value?

The features thought to be distinctive of the architecture (concept identity, amount of evidence, decision trace, association and episodic memory) do not exist in the same form in established methods. But their **benefit has not been measured** [B-10]. For now, the scientific contribution is at the level of "a new combination of known methods" (`NRA_EXECUTIVE_REPORT.md`, Section 10). See [[Status and Limitations|EN-Status-and-Limitations]].

### 17. How mature is the project? Can I use it in production?

No. The technology readiness level is TRL 3; it has never been tried in the field. There is no packaging and no API documentation; the state files are in `pickle` format [M-01, M-02]. See [[Status and Limitations|EN-Status-and-Limitations]].

### 18. Is there anything similar in the literature?

Most of the components are not new on their own: network routing, incremental concept learning and associative memory have been studied for a long time. A systematic literature review **has not been done yet**; originality is therefore not proven (article §10). Suggestions of related work are welcome as contributions. See [[References|EN-References]].

### 19. How far can I trust the results?

The levels of evidence differ. The most reliable are the comparison and exactness results obtained with 10 single-use test seeds. The 0.2 image results are from a single run; the real-camera result is from a single session. The 0.2 extensions and their measurements were written with the same assistant on the same day; this is a limit on independence [B-16]. Every number can be traced to its file in the evidence register.

## Installation and hardware

### 20. Do I need a GPU?

No. The core runs on an ordinary processor. A CPU is also sufficient for the webcam demo's ResNet-50 eye (`requirements-demo.txt`); computing one look took about 30 milliseconds on the development computer (`webcam-trial-guide.tr.md`). The article also states that neither sending data to the cloud nor a graphics card is needed.

### 21. Which Python version is required?

The code was tested with Python 3.13 (`requirements.txt`, simulation report). Dependencies: `numpy`, `scipy`, `matplotlib`, `pytest`; for the camera, also `torch`, `torchvision`, `pillow`. See [[Installation and Testing|EN-Installation-and-Testing]].

### 22. Why are the ResNet-50 weights not in the repository?

The file is large (97.8 MB) and is distributed under torchvision's own licence (`NOTICE.md`). Users download it themselves; the link is in the root `README.md` file.

### 23. Why do some camera tests say "skipped"?

Some tests in `apps/webcam-demo/test_learning.py` and `test_api.py` rely on a private camera recording (`test_data/phone_regression.npz`, `phone.jpg`). Because these recordings are personal data, they are not distributed; if the file is missing, the test is skipped. You can run them by supplying your own recording.

## Data, privacy and licence

### 24. Are my camera images sent anywhere?

No. The servers can be reached only from this computer (`localhost`); the image does not leave the computer. Only numbers, small concept images and experiment records are written to disk; all of it is local. See [[Webcam Demo Guide|EN-Webcam-Demo-Guide]].

### 25. Why are the camera images and experiment records not in the repository?

Because they are personal data. Camera images, memory states and experiment records are deliberately not distributed (root `README.md`). Even in the management review, the camera images were not opened, for privacy reasons (`NRA_EVIDENCE_REGISTER.md`, last section). For this reason, the real-camera results (for example [D-11]) cannot be reproduced from the files in the repository.

### 26. Can I use NRA commercially?

No. The code is distributed under the **PolyForm Noncommercial 1.0.0** licence: research, education, personal and other non-commercial uses are free; **commercial use is not permitted** (`LICENSE`). The documents, articles, reports and figures are licensed under **CC BY-NC-SA 4.0** (`LICENSE-docs`): they may be shared with attribution, for non-commercial purposes and under the same licence. For third-party components, see `NOTICE.md`.

### 27. Can I use the code for research at a university?

Yes; non-commercial research is covered by the licence. The author of the article has stated explicitly that they will share the code free of charge with researchers for use in R&D work (article §10). Independent reproduction and criticism are the most valuable contributions. See [[Roadmap and Contributing|EN-Roadmap-and-Contributing]].

### 28. How do I cite NRA?

The root `README.md` points to the `CITATION.cff` file in the repository for citation information. If an in-text citation is needed, give: the article's title *"Bilgisayar Ağlarının Yönlendirme Mantığıyla Öğrenme: Sinirsel Yönlendirme Mimarisi (NRA)"* (Learning with the Routing Logic of Computer Networks: Neural Routing Architecture (NRA)) ([Celsus Hub](https://celsushub.com/tr/blog/tr-1d5790c1-93f1-408f-a990-7ce17c220a7c), in Turkish), the repository address `https://github.com/bilmuherdogans/neural-routing-architecture`, the specification version you used (0.1.0 or 0.2.0-rc4) and the access date. The documentation licence (CC BY-NC-SA 4.0) requires attribution.

### 29. I found a bug, or I could not reproduce a result. What should I do?

Open an issue on GitHub: write what you ran, which number you expected and what you found. Results that do not match are valuable too. See [[Reproducing Experiments|EN-Reproducing-Experiments]] and [[Roadmap and Contributing|EN-Roadmap-and-Contributing]].

---

## See also

- [[Home|EN-Home]]
- [[Glossary|EN-Glossary]]
- [[Architecture|EN-Architecture]]
- [[Results and Evaluation|EN-Results-and-Evaluation]]
- [[Status and Limitations|EN-Status-and-Limitations]]
- [[Webcam Demo Guide|EN-Webcam-Demo-Guide]]
- [[Roadmap and Contributing|EN-Roadmap-and-Contributing]]
