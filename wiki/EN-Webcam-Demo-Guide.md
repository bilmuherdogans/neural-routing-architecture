🌐 [Türkçe](TR-Kamera-Duzenegi-Kullanim-Kilavuzu) · **English**

# Webcam Demo Guide

This page explains, step by step, how to teach objects to NRA with the webcam demo in the `apps/webcam-demo/` folder and how to test what it has learned. The demo has two separate servers: the older experiment that works with eight colour/shape numbers (port 8765), and the version that uses a pre-trained ResNet-50 model as its "eye" (port 8766). Port 8766 is the recommended version for teaching objects. Everything runs on the local computer; the camera image never leaves the computer. The demo is a research prototype: the results on screen come from one person's desk-top trials and are not a general accuracy guarantee.

The demo pages are in Turkish. Below, each button or label is given in its original Turkish in quotes, followed by an English gloss in parentheses.

Sources: [`apps/webcam-demo/README.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/README.md), [`docs/guides/webcam-trial-guide.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/guides/webcam-trial-guide.tr.md) (in Turkish), `apps/webcam-demo/eye.html`, `apps/webcam-demo/index.html`, `apps/webcam-demo/eye_server.py`.

---

## 1. Two servers: which one should I start?

> **To test NRA, use the Eye demo (ResNet-50): `python eye_server.py` in `apps/webcam-demo`, or double-click `start.cmd`, then open http://localhost:8766.** The eight-number demo on port 8765 is an older experiment kept for reference; it is not the one to test with.

| | Eight-number eye | Real eye (recommended) |
|---|---|---|
| Server | `apps/webcam-demo/server.py` | `apps/webcam-demo/eye_server.py` |
| Address | `http://localhost:8765` | `http://localhost:8766` |
| Page | `index.html` | `eye.html` |
| Eye | The browser reduces the object to 8 numbers (colour, brightness, size, aspect ratio, fill ratio, edge density, colour variety) | ResNet-50 turns the cropped image into 2048 numbers; the demo reduces these to 64 numbers |
| Who gives the answer | NRA | The main answer on screen comes from the **exemplar memory**; NRA's own answer appears beside it as an `[NRA: …]` note |
| Memory file | `apps/webcam-demo/durum.pkl` | `apps/webcam-demo/goz_durum.pkl` |
| Concept images | `apps/webcam-demo/resimler/` | `apps/webcam-demo/goz_resimler/` |
| Candidates tested at the same time | at most 8 | at most 64 |
| Experiment mode | no | yes |

- The two servers are independent of each other. Something you teach on one does not exist on the other.
- Both can stay open at the same time; their ports are different.
- The servers can be reached only from this computer (`127.0.0.1` / `::1`; `eye_server.py` rejects requests from any other address).
- For details on "the answer comes from the exemplar memory" in the real eye, see [[Eye: ResNet and Memory|EN-Vision-Eye-and-Memory]] and evidence-register entries [B-04], [K-22] (`docs/management-review/NRA_EVIDENCE_REGISTER.md`).

## 2. Starting up

First complete the installation: [[Installation and Testing|EN-Installation-and-Testing]]. The real eye needs `numpy`, `scipy`, `torch`, `torchvision`, `Pillow` and the `nra` package from the parent folder. The model weights are not in the repository; you must download them to `apps/webcam-demo/eye_model/resnet50-0676ba61.pth` (the root `README.md` gives the link). The calibration file `eye_calibration_v1.npz` is in the repository.

**On Windows:** double-click the `start.cmd` file in the `apps/webcam-demo` folder. This file runs the command `python eye_server.py`.

**From the command line:**

```bash

**Interface language.** Both pages have a language selector at the top right: Türkçe, English, Deutsch, Français, Español, 中文, العربية (right to left), 日本語. The choice is remembered by the browser. Only the display changes: what you teach, the memory and the server are the same in every language, and names you type are shown as you typed them.
cd apps/webcam-demo
python eye_server.py        # gerçek göz  -> http://localhost:8766
python server.py            # sekiz sayı  -> http://localhost:8765
```

(The comments read "real eye" and "eight numbers".)

1. When the server reports that it is ready ("hazır"), open the address in the browser. The real eye takes a few seconds to start (the model is loaded).
2. Do not close the server window. If you close it, the page says "Sunucuya ulaşılamadı" (Could not reach the server).
3. Do not open the HTML file directly (by double-clicking it); always use the `localhost` address.
4. If the code has changed, stop the server with `Ctrl+C`, start it again, then reload the page.

## 3. First teaching session (step by step, 8766)

On 8766, three cards under "Ne yapmak istiyorsun?" (What do you want to do?) choose what the page does: **"Öğret"** (Teach) saves examples only when you press the button; **"Tanı"** (Recognise) keeps naming whatever comes into view and saves nothing; **"Kendi kendine öğren"** (Learn by itself) also saves what it does not recognise. Choosing a card starts nothing: **Tanı** and **Kendi kendine öğren** run when you press the green button (**"Tanımayı başlat"** (Start recognising) or **"Öğrenmeyi başlat"** (Start learning)) and end when you press it again, now red. The same button is on the camera image, and a label with a red dot shows there while one of them is running. For the steps below, keep the **Öğret** card selected.

1. Press "Kamerayı aç" (Open camera) and grant the browser camera permission. If there is more than one camera, choose one with "Kamerayı değiştir" (Switch camera).
2. Use steady lighting and a plain, single-colour background.
3. Clear the frame. Press "Boş arka planı kaydet" (Save empty background). The page finds the object by looking at how the image differs from this empty view.
4. Show the object. The **region painted blue** in the image should cover the object. Keep your arm and your shadow outside this region.
5. If the blue region does not cover the object, or spills onto the surface, open "Ayarlar" (Settings) and move the slider under "Mavi alan" (Blue area): right makes the area tighter, left makes it wider.
6. Type a name in the "Nesnenin adı" (Object name) field (for example `kupa`, "mug").
7. Press "Göster ve öğret" (Show and teach) at least 3 times. Turn or shift the object slightly with each press. Teaching 6–10 different angles, distances and views under the same name is recommended.
8. Change the name when you move on to another object. To improve an earlier object, type its name again or use the "Bu nesneye örnek ekle" (Add an example to this object) button on its object card.

Notes:

- Three examples are a lower bound; they do not guarantee recognition from every angle.
- Under "Ayarlar" (Settings) → "Sahne" (Scene) you can set the number of teachings per scene between 1 and 30 (default 3). The value is remembered by the browser.
- If the "Sahneyi kendiliğinden kapat" (Close the scene automatically) box is ticked, scenes close automatically. If you untick it, you close them by hand with "Sahneyi şimdi kapat" (Close the scene now).
- "Varsayılana dön" (Reset to default) restores each setting.
- Use a single camera within one lesson. The same object produces different numbers on different cameras.

## 4. Recognition and testing

- "Bu ne?" (What is this?) only asks; it teaches nothing. On 8766 it sits under the **Öğret** card; the **Tanı** card does the same without a button.
- Do not test with "Göster ve öğret" (Show and teach): every question would also become a lesson and contaminate the result.
- Possible answers:

| Answer | Meaning |
|---|---|
| "Tanıyorum: kupa" (I recognise it: mug) | There is a single, clear match |
| "Emin değilim: A olabilir, ama B de yakın" (I'm not sure: it could be A, but B is close too) | It is caught between two concepts; to avoid learning wrongly, it records this encounter to neither |
| "Tanımıyorum" (I don't recognise this) | It is not similar enough to any concept. This is normal at the start of a lesson |
| `[NRA: …]` note (8766) | NRA's own answer; the main answer comes from the exemplar memory |
| "tanıyorum (geçici)" (I recognise it (provisional)) (8766) | 0.2 extension P3: after three consistent showings NRA reports the provisional concept; a few more showings make it permanent |

To make the test repeatable, ask each question three times and note "how many correct out of 3".

## 5. Naming

- In the real eye (8766), the name you type is passed to NRA as a "same thing" signal (0.2 extension P2). Images taught under the same name are gathered into one concept. If you later give an NRA concept a name that another concept already has, the two concepts merge.
- If the name field is empty, similar images are grouped automatically. You can name them later in the "Öğrettiğin nesneler" (Objects you taught) section.
- On the eight-number page (8765), the name is only a label on the page. After a concept is born, you type its name on that row in the "Kavramlar" (Concepts) box. If two concepts were born from the same object, you can give both the same name.
- The effect of naming was measured: in a synthetic 48-object test, NRA's accuracy rose from 0.333 to 0.875 with named teaching and did not rise with unnamed teaching. Details: [[Results and Evaluation|EN-Results-and-Evaluation]].

## 6. Continuous recognition and self-learning

| | On the 8766 page | On the 8765 page |
|---|---|---|
| Continuous recognition | the **"Tanı"** (Recognise) card | the "Sürekli bak" (Watch continuously) box |
| Self-learning | the **"Kendi kendine öğren"** (Learn by itself) card | the "Tanımadığını kendiliğinden öğren" (Learn what you don't recognise on your own) box |

**Continuous recognition:**

1. Select the card and press "Tanımayı başlat" (Start recognising) (8766) or tick the box (8765). An object that enters the frame gets a label within about one second, without pressing any button.
2. A green label means recognised, amber means "not sure", dark means "I don't recognise this".
3. This mode only asks; it teaches nothing.

**Self-learning** (only while continuous recognition is on):

1. It starts off every time the page opens; you turn it on yourself. On 8766 press "Öğrenmeyi başlat" (Start learning); the corner label reads "Öğreniyor" (Learning) until you press "Öğrenmeyi durdur" (Stop learning). Above the button you choose how many images it saves each time you show something: 1–20, default 10, and you can change it while it runs. After three images the object is already recognised; past that point it keeps learning only the object it started learning in that showing, not one it knew before.
2. If the answer is "I don't recognise this" and the object is holding still, it records up to the chosen number of images (default 10) each time it enters the frame.
3. To continue, take the object out of the frame and show it again. The scene closes when the object leaves.
4. It does not touch anything it recognises or is unsure about. For an undecided result, type the correct name and teach it by hand.
5. It does not learn while the object is moving, while the blue region is larger than a quarter of the frame, or while the waiting area or the candidate slots are full. It writes the reason in parentheses on the label.
6. **It cannot be undone and it is not selective.** It may record anything that enters the frame and is not recognised (your hand, your arm). Check what was recorded in the strip of recent showings.
7. Keep it off while you are testing something without teaching it: on 8766 use the **Tanı** card or "Bu ne?".

Self-learning worked with a real camera (8765, one pen, 32 showings), but two concepts were born from the same pen; 12 of the showings were recognised. In simulation, an object took 10–15 entries to become recognisable with the real eye (4–7 with the eight-number eye). Source: `docs/guides/webcam-trial-guide.tr.md`, the "Takılırsanız" (If you get stuck) and "Deneme: gerçek göz" (Trial: real eye) sections.

## 7. Concept images

- The page stores a small cropped image of the object at each showing. A few images appear next to each concept; this is how you can tell what "concept 3" is.
- The images stay **only on this computer**: in `apps/webcam-demo/resimler/` for 8765 (96×96 pixels, at most 400 images) and in `apps/webcam-demo/goz_resimler/` for 8766 (at most 160 pixels, 20 kB JPEG).
- The images are only an aid for the page. NRA does not see the image; it sees only the numbers.
- If your face or anything else got into the blue region, it will be in the image too. To delete it, delete the entire memory or empty the folder.
- Separate logging of 2048 features is off by default. `NRA_LOG_SAMPLES=1` → `apps/webcam-demo/goz_ornekler.f32`, `goz_ornekler.jsonl`
  Set `$env:NRA_LOG_SAMPLES="1"` in PowerShell before starting the server. Logging covers teaching and individual queries, excludes live queries, and survives single-object deletion. Sample memory and thumbnails are stored separately.

## 8. Memory section

The "Teknik ayrıntılar ve bellek" (Technical details and memory) section on 8766, and the "Bellek" (Memory) section on 8765, show:

- how many showings and how many concepts have been learned,
- the location and size of the memory file and the time of the last save,
- how full the waiting area (observations not recognised and waiting, at most 64) and the candidate slots are.

What you need to know:

- The memory is written to disk after every teaching. Closing the server, the browser or the computer does not erase it.
- The empty-background recording is not persistent. Record it again each time you open the page.
- The state files are in `pickle` format [M-02]. Load only files you created yourself.
- The real limit is not the disk but the **candidate slots**. On 8765, at most 8 candidates are tested at the same time; once all eight are full, new things cannot become concepts. In a measurement with synthetic data this happened somewhere between 30 and 96 objects (`docs/guides/webcam-trial-guide.tr.md`, the "Bellek" (Memory) item). On 8766 there are 64 slots.
- In the real eye, the old state is backed up automatically the first time it starts (`goz_durum.pkl.before-v02-*.bak`).
- "Tüm öğrenilenleri sil" (Delete everything learned) (8766) or "Her şeyi sil ve baştan başla" (Delete everything and start over) (8765) deletes the memory, the log and the concept images. This cannot be undone. On 8766 it sits under the object list, in the "Baştan başla" (Start over) box. To delete a single object, press "Bu nesneyi sil" (Delete this object) on its card: its samples and images are deleted, the NRA concepts that came mostly from it stop answering, and the other objects stay. This cannot be undone either.

## 9. Experiment mode (8766 only)

The "Deney modu" (Experiment mode) button, under "Teknik ayrıntılar ve bellek" (Technical details and memory), starts a guided test. Objects are requested not by name but by **group and sequence number**. Source: `apps/webcam-demo/eye.html`, the "deney modu" (experiment mode) section.

**Groups:**

| Group | Objects | Taught? | What to choose |
|---|---|---|---|
| KOLAY (EASY) | 4 | Yes | Four objects that do not resemble each other at all |
| ÇİFT (PAIR) A, B, C, D | 2 each (8 in total) | Yes | In each pair, two objects that resemble each other (for example two mugs) |
| BENZER YABANCI (SIMILAR UNKNOWN) | 3 | No | Objects that resemble the ones you taught but that you never taught |
| FARKLI YABANCI (DIFFERENT UNKNOWN) | 3 | No | Objects that resemble none of the ones you taught |

**Flow:**

1. Open the camera. Continuous recognition switches off automatically in experiment mode.
2. Clear the table and press "Hazır" (Ready) (or the space bar): the background is recorded.
3. **First teaching round:** each of the 12 objects to be taught is shown 3 times. Place the object for the first showing and turn it slightly for the following ones. Withdraw your hand each time.
4. **Second teaching round:** the same objects once more, in the same order; this time show different sides. 72 teachings in total.
5. **Test:** each taught object is asked 3 times and each unknown object 2 times, in random order. In a full experiment this makes 36 + 12 = **48 questions**. Nothing is taught during the test, and the answer is not shown on screen.
6. For an object or group you do not have, use the "Bu nesne yok, atla" (This object is missing, skip) / "Bu grup yok, atla" (This group is missing, skip) button.
7. At the end, a results table appears separately for the exemplar memory and for NRA: recognised correctly, not sure, wrong "I recognise it", confused with its pair partner, I don't recognise this.
8. The result is written **only locally**, as JSON, to the `apps/webcam-demo/deney_kayitlari/` folder. If the server cannot write it, the result stays in the browser.

An experiment left unfinished resumes where it stopped when the page is reopened. For the unknown groups, the correct behaviour is "I don't recognise this".

Results of the first real-camera session run in this mode: [[Results and Evaluation|EN-Results-and-Evaluation]] ([D-11]).

## 10. Practical tips

- **Keep the lighting steady.** Changing light from a window shifts the measurements. Something you taught in the evening may not be recognised if you ask about it in daytime.
- **Use a plain surface.** A bare table, a sheet of paper or a wall.
- **Keep your hand outside the blue region.** In the real-camera trial, when the pen was inside a fist or the hand was prominent, both eyes almost never recognised the pen (1–2 correct out of 56 questions).
- **Do not start with a single object.** Show at least 2–3 different objects in turn. Recognising means discriminating: a system that has been shown only one thing recognises it very narrowly. In a 24-showing real-camera lesson in which only a hand was shown, 7 of the 24 showings were recognised; after a pen was taught in between, 19 of the same 24 showings were recognised (8765, `webcam-trial-guide.tr.md`, second act).
- **Keep large objects away from the camera.** If the blue region exceeds a quarter of the frame, the page warns you and self-learning does not take that look. In a real-camera lesson where the blue region covered 29–60% of the frame, no concept was born at all.
- **Show it a little differently each time.** Another angle, pose, distance. The system recognises as broadly as the variety it has seen.
- **Thin, shiny objects are hard.** Objects such as a pen cover only a small part of the cropped frame (median 5.5%).
- **Do not expect similar objects to be told apart.** If the eye does not see two objects as different numbers, NRA cannot separate them either.

## 11. Privacy

- The camera image **does not leave your computer.** Nothing is sent to the internet.
- The servers can be reached only through `localhost`.
- In the real eye, the 224×224 patch passed to the model is not written to disk.
- What is written to disk: the memory file (numbers), concept images (small cropped images), and on 8766 the raw feature numbers and the experiment records. All of it stays locally under `apps/webcam-demo/`.
- For this reason the repository contains no camera images, memory states or experiment records. These are personal data.
- Before sharing anything, review the `resimler/`, `goz_resimler/`, `deney_kayitlari/` folders and the `*.pkl` files yourself.

## 12. Troubleshooting

| Symptom | What to do |
|---|---|
| "Sunucuya ulaşılamadı" (Could not reach the server) | Is the server window still open? Run `python eye_server.py` (or `server.py`) again |
| Server does not start: model file not found | Download the file `apps/webcam-demo/eye_model/resnet50-0676ba61.pth` ([Installation and Testing](EN-Installation-and-Testing)) |
| "Nesneyi göremedim" (I couldn't see the object) / "Nesne görünmüyor" (Object not visible) appears | The camera or the lighting has shifted. Clear the frame and record the background again |
| "Çok büyük bir alan değişti" (Too large an area changed) / "Mavi bölge büyük" (Blue region is large) | Move the object farther away or record the background again |
| Still no concept after thirty showings (8765) | The showings may not resemble each other. Look at the "Ölçülen sayılar" (Measured numbers) box; keep the lighting and the surface steady |
| Two or three concepts were born from one object | Look at the concept images; if it is the same object, give them the same name |
| It does not recognise something it knows | Teach a few more examples from other angles; put other objects in between |
| It says "I recognise it" for an object it was never taught | A known weakness ([D-09], [D-11]). Teach more examples to separate similar objects |
| "Aday yuvaları dolu" (Candidate slots are full) (8765) | Show the concepts already attached again, or start over |
| Self-learning learns nothing | Read the reason on the label: the object is not still, the blue region is large, or the slots are full |
| "Kamerayı değiştir" (Switch camera) cannot be pressed | The browser sees only one camera |
| "Öteki kamera açılamadı" (The other camera could not be opened) | Another program may be using the camera; close that program |
| The real eye is very slow | While the computer was busy with other heavy work, one look took 6–11 seconds instead of 0.03 seconds. Close the heavy jobs |
| Old save could not be read (8765) | The server moves the file aside under the name `durum.pkl.okunamadi` and starts empty |

Known limits: there is no "wrong" button for correcting answers; something learned wrongly can be fixed only by deleting it and teaching it again. The eight-number eye is not real object recognition; to it, two objects of the same colour and shape are the same. In the eight-number demo the parameters have been reduced for live trials (6 showings for a candidate and 8 for testing; the specification's frozen values are 10 and 30); for this reason the behaviour in the demo cannot be compared one-to-one with the experiments in the report.

---

## See also

- [[Eye: ResNet and Memory|EN-Vision-Eye-and-Memory]]
- [[Installation and Testing|EN-Installation-and-Testing]]
- [[Results and Evaluation|EN-Results-and-Evaluation]]
- [[Status and Limitations|EN-Status-and-Limitations]]
- [[Frequently Asked Questions|EN-FAQ]]
- [[Home|EN-Home]]
