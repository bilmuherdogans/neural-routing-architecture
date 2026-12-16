🌐 [Türkçe](TR-Entegrasyon-Kilavuzu) · **English**

# Integration Guide

This page explains how another program can use the objects you taught in the Eye demo (http://localhost:8766). There are two ways:

| | 1. Download a file | 2. Ask the running demo |
|---|---|---|
| How | `nra-objects.json` + [`nra_objects.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/nra_objects.py) | HTTP requests to `localhost:8766` |
| Does the demo have to be running? | No | Yes, on the same computer |
| Language | Python (the file format is open, see below) | Any language that can send HTTP |
| Can it teach new objects? | No, it only recognises | Yes |
| NRA's own answer | Not included | Included, in the `nra` field |
| Good for | Another computer, a server, a Raspberry Pi class device | Trying an idea quickly, a program next to the demo |

> **Status:** research prototype (TRL 3). Both ways were tested with sample pictures, not in a real product. The licence does not permit commercial use (see [Licence](#licence)).

## What is transferred

The page's main answer comes from its **example memory**: for every object, up to 48 vectors of 2048 numbers produced by a fixed ResNet-50. The downloaded file holds those vectors, the object names and the decision thresholds.

- It holds **no camera images**.
- It does **not** hold NRA's own concept graph. The file gives the same answer as the page's main answer, but not the `[NRA: …]` note.
- **If you taught a face or a person, treat the file as personal data.** The person can be recognised from those numbers.

## Way 1: Download a file

1. Teach your objects. Each needs at least 3 samples; 6–10 different views work better.
2. **Name them.** Unnamed objects appear in the file as "nesne 2" (object 2).
3. On the page, open **Başka bir sistemde kullan** (Use in another system) and press **Öğrettiklerimi indir (JSON)** (Download what I taught).
4. Copy three files to the other system: `nra-objects.json`, `nra_objects.py` and the weights file `resnet50-0676ba61.pth` ([download](https://download.pytorch.org/models/resnet50-0676ba61.pth), 98 MB).
5. Install the packages: `pip install numpy torch torchvision pillow`

From the command line:

```bash
python nra_objects.py nra-objects.json photo.png --weights resnet50-0676ba61.pth
```

```json
{"image": "photo.png", "tone": "known", "object": "OBJECT_1", "name": "mug", "similarity": 0.986}
```

From your own code:

```python
from nra_objects import ObjectRecognizer

recognizer = ObjectRecognizer.load("nra-objects.json", weights="resnet50-0676ba61.pth")
answer = recognizer.recognize_image("photo.png")       # a path or a PIL image

if answer["tone"] == "known":
    print("This is:", answer["name"])
elif answer["tone"] == "unsure":
    print("Might be:", answer["name"])
else:
    print("I don't know this.")
```

When you teach something new, download the file again; it is a copy and does not update itself.

### Reading the answer

| `tone` | Meaning | What your program should do |
|---|---|---|
| `known` | Similar enough, supported by several samples, and clearly ahead of other objects | Use `name` |
| `unsure` | Similar, but weakly supported or too close to another object | Ask a person, or look again |
| `unknown` | Not similar to anything taught, or the object has fewer than 3 samples | Do not guess |

`similarity` is a cosine similarity, **not a probability**. 0.90 does not mean "90% certain".

### Crop the picture first

The page cuts the object out of the camera image before looking at it. Your program must do the same, or recognition gets worse:

- one object per picture;
- a **square** around the object, about 1.3 times its longer side;
- a similar background, light and camera to those used for teaching. A different camera usually needs new samples.

## Way 2: Ask the running demo

While `eye_server.py` is running, programs on the same computer can use the same API as the page.

```python
import base64, json, urllib.request

def ask(path, body):
    req = urllib.request.Request("http://localhost:8766" + path, json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))

image = "data:image/png;base64," + base64.b64encode(open("photo.png", "rb").read()).decode()
answer = ask("/api/recognize", {"image": image})
print(answer["tone"], answer.get("object_label"), answer.get("similarity"))
```

The same in JavaScript (Node.js 18 or later):

```js
import { readFileSync } from "node:fs";
const image = "data:image/png;base64," + readFileSync("photo.png").toString("base64");
const res = await fetch("http://localhost:8766/api/recognize", {
  method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ image }),
});
const answer = await res.json();
console.log(answer.tone, answer.object_label, answer.similarity);
```

| Request | Body | What it does |
|---|---|---|
| `POST /api/recognize` | `{"image"}` | Recognises; teaches nothing |
| `POST /api/observe` | `{"image", "name"}` | **Teaches** one sample; cannot be undone |
| `GET /api/status` | – | Lists the objects (`objects`) and the state of the memory |
| `POST /api/object_name` | `{"object": "OBJECT_1", "name": "mug"}` | Renames an object |
| `GET /api/export` | – | Downloads `nra-objects.json` |
| `POST /api/reset` | `{}` | **Deletes everything that was taught** |

- `image` is a JPEG or PNG data URL: at most 400 KB, each side 16–1024 pixels. It is resized to 224×224; the cropping rule above applies here too.
- Main fields of the answer: `tone`, `object_label` (the name), `best` (the object's id), `similarity`, `message` (Turkish text) and `nra` (NRA's own answer).
- On an error the answer is `{"ok": false, "message": "…"}` with an HTTP status of 400 or higher.

> **The server answers only this computer.** It has no password, so it listens only on `localhost`, and it refuses requests from web pages of other sites. Do not open it to the network as it is. For another computer use Way 1, or put your own authenticated service in front of it.

## File format

For those who want to read the file from another language. `nra-objects.json`, version 1:

| Field | Content |
|---|---|
| `format`, `version` | `"nra-objects"`, `1` |
| `encoder` | Which model produced the vectors and how a picture is prepared (size, mean, standard deviation) |
| `rules` | `min_similarity` 0.80, `min_support` 0.76, `margin` 0.04, `min_samples` 3 |
| `objects[]` | `id`, `name`, `named` (did the user give the name?), `vectors[]` |

Each vector is the base64 form of 2048 little-endian float32 numbers, scaled to unit length. The decision rule:

1. Scale the new picture's vector to unit length and take the dot product with every stored vector.
2. Each object's score is its highest value; its support is the mean of its three highest.
3. If the best score is below `min_similarity`: `unknown`.
4. If the second object is closer than `margin`: `unsure`.
5. If the object has fewer than `min_samples` vectors: `unknown`.
6. If its support is at least `min_support`: `known`, otherwise `unsure`.

Vectors can only be compared with vectors from the same model and weights. [`test_export.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/test_export.py) checks that `nra_objects.py` gives the same answers as the demo's own memory.

## Moving to another Eye demo

To continue teaching on another computer, stop both servers and copy `goz_durum.pkl` and the `goz_resimler/` folder (thumbnails, so **camera images**) into the other `apps/webcam-demo` folder. Both sides need the same version of the code. This replaces what was taught there; two memories cannot be merged yet.

> A `.pkl` file can run code when it is opened. Copy only your own file; never open one from somebody else. `nra-objects.json` does not have this risk.

## Not available yet

- Loading `nra-objects.json` back into a demo, or merging two memories.
- Exporting NRA's concept graph.
- Network access with authentication, a ready package (`pip install`) or an ONNX model for mobile devices.

## Licence

The code is under [PolyForm Noncommercial 1.0.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE): research, education and personal use are free, commercial use is not permitted.

See also: [[Webcam Demo Guide|EN-Webcam-Demo-Guide]] · [[Eye: ResNet and Memory|EN-Vision-Eye-and-Memory]] · [[Code Guide|EN-Code-Guide]]
