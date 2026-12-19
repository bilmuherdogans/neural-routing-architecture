🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · **Deutsch** · [Français](FR-Home) · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# Erste Schritte

Diese Seite fasst Installation, Tests und die Bedienung des Kameraaufbaus zusammen. Grundlage sind die türkischen Seiten [TR-Kurulum-ve-Testler](TR-Kurulum-ve-Testler) und [TR-Kamera-Duzenegi-Kullanim-Kilavuzu](TR-Kamera-Duzenegi-Kullanim-Kilavuzu); ausführlicher auf Englisch: [Installation and Testing](EN-Installation-and-Testing) und [Webcam Demo Guide](EN-Webcam-Demo-Guide).

Das Repository ist ein Forschungsprototyp (TRL 3). Abhängigkeiten stehen in `requirements.txt` (Kern) und `requirements-demo.txt` (Kameraaufbau); der Code liegt unter `src/` und wird mit `pyproject.toml` als Paket installiert; Continuous Integration gibt es nicht. Die Oberfläche des Kameraaufbaus ist auf Türkisch; Schaltflächen werden unten im türkischen Original mit deutscher Übersetzung in Klammern genannt.

## 1. Voraussetzungen

| Komponente | Wofür | Hinweis |
|---|---|---|
| Python 3.11 oder neuer | Alles | Entwickelt und getestet mit Python 3.13; die Befehle dieser Seite wurden mit Python 3.13.7 ausprobiert |
| `numpy`, `scipy` | Kern `src/nra/`, Vergleichsverfahren, Kern der Kameraaufbauten | Pflicht |
| `pytest` | `tests/` und `src/comparison/tests/` | Für die Tests |
| `matplotlib` | Abbildungs- und Artikelgeneratoren | Nur für Abbildungen |
| `torch`, `torchvision`, `Pillow` | ResNet-50-Auge (`apps/webcam-demo/eye.py`, `eye_server.py`, Port 8766) und bildbasierte Messskripte | Nur für den Aufbau mit Auge; die CPU-Version genügt (getestet mit `torch 2.10.0+cpu`, `torchvision 0.25.0+cpu`) |
| `resnet50-0676ba61.pth` | ResNet-50-Gewichte | Nicht im Repository; Download siehe unten |
| `concept_formation==0.3.9`, `faiss-cpu==1.16.0` | Nur Kreuzprüfung der Vergleichsverfahren (`src/comparison/crosscheck/`) | Optional; wird nach `src/comparison/_vendor/` installiert |

Der ältere Aufbau mit acht Merkmalen (`apps/webcam-demo/server.py`, Port 8765) braucht keine externen Abhängigkeiten außer Standardbibliothek, numpy, scipy und dem Paket `nra` aus dem Repository.

## 2. Installation

PowerShell (Windows):

```powershell

**Sprache der Oberfläche.** Beide Seiten haben oben rechts eine Sprachauswahl: Türkçe, English, Deutsch, Français, Español, 中文, العربية (von rechts nach links), 日本語. Der Browser merkt sich die Wahl. Nur die Anzeige ändert sich: Was du beibringst, der Speicher und der Server sind in jeder Sprache gleich, und eingegebene Namen erscheinen so, wie du sie geschrieben hast.
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
# Nur für den Aufbau mit ResNet-50-Auge:
python -m pip install -r requirements-demo.txt
```

bash (Linux, macOS, Git Bash):

```bash
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
# Nur für den Aufbau mit ResNet-50-Auge:
python -m pip install -r requirements-demo.txt
```

Der Code liegt unter `src/` (`src/nra/`, `src/comparison/`). `python -m pip install -e .` installiert beide Pakete im bearbeitbaren Modus, sodass `python -m nra.…` und `python -m comparison.…` funktionieren. Führen Sie die Befehle aus dem Wurzelverzeichnis aus, damit Ausgabepfade wie `results/…` stimmen. `python -m pytest` startet die Kerntests (`tests/`) und die Vergleichstests (`src/comparison/tests/`).

Wenn die Windows-Konsole bei türkischen Zeichen einen Codepage-Fehler meldet, stellen Sie die Ausgabe auf UTF-8 um:

```powershell
$env:PYTHONIOENCODING = "utf-8"
```

```bash
export PYTHONIOENCODING=utf-8
```

Die Vergleichsläufe wurden mit `PYTHONDONTWRITEBYTECODE=1` ausgeführt (damit nichts nach `src/nra/__pycache__` geschrieben wird); setzen Sie diese Variable, wenn Sie das nachstellen wollen.

### ResNet-50-Gewichte herunterladen

Der Aufbau erwartet die Gewichte unter `apps/webcam-demo/eye_model/resnet50-0676ba61.pth`. Es sind die ResNet-50-Gewichte von torchvision (etwa 97,8 MB; Quelle `download.pytorch.org`). `eye.py` liest sie nur mit `torch.load(..., weights_only=True)` und trainiert ResNet nicht neu.

PowerShell:

```powershell
New-Item -ItemType Directory -Force apps/webcam-demo\eye_model | Out-Null
Invoke-WebRequest -Uri https://download.pytorch.org/models/resnet50-0676ba61.pth -OutFile apps/webcam-demo\eye_model\resnet50-0676ba61.pth
Get-FileHash apps/webcam-demo\eye_model\resnet50-0676ba61.pth -Algorithm SHA256
```

bash:

```bash
mkdir -p apps/webcam-demo/eye_model
curl -L -o apps/webcam-demo/eye_model/resnet50-0676ba61.pth https://download.pytorch.org/models/resnet50-0676ba61.pth
sha256sum apps/webcam-demo/eye_model/resnet50-0676ba61.pth
```

torchvision schreibt die ersten acht Zeichen des SHA-256-Hashes in den Dateinamen; der Hash der heruntergeladenen Datei muss mit `0676ba61` beginnen. Die Kalibrierungsdatei `apps/webcam-demo/eye_calibration_v1.npz` (64×2048-Projektion, Zentrum und Skala) liegt im Repository.

### Optional: Pakete für die Kreuzprüfung

Die Vergleichsverfahren (COBWEB/CLASSIT und HNSW) sind im Projekt selbst implementiert; die zwei fertigen Pakete dienen nur der Kontrolle, dass diese Implementierung nicht schwach ist.

```bash
python -m pip install --target src/comparison/_vendor --no-deps concept_formation==0.3.9 faiss-cpu==1.16.0
python src/comparison/crosscheck/check_cobweb.py
python src/comparison/crosscheck/check_hnsw.py
```

## 3. Tests ausführen

Kerntests:

```bash
python -m pytest tests
```

- 107 Tests: 95 aus 0.1.0 und 12 der 0.2-Erweiterungen (`tests/test_ext_v02.py`). Erwartet: `107 passed`. Dauer je nach Rechner etwa 2,5 Minuten (in einem anderen Protokoll 367 Sekunden).
- Für kürzere Ausgabe `-q` anhängen. Eine einzelne Datei: `python -m pytest tests/test_invariants.py -q` (INV-1 … INV-15).

Unit-Tests der Vergleichsverfahren (22 Tests, etwa 20 Sekunden):

```bash
python -m pytest src/comparison/tests -q
```

Tests des Kameraaufbaus:

```bash
cd apps/webcam-demo
python -m unittest test_learning test_api
```

Mit den Dateien aus dem Repository ist das erwartete Ergebnis:

```text
Ran 9 tests
OK (skipped=5)
```

Vier Tests in `test_learning.py` werden ohne die private Kameraaufnahme `test_data/phone_regression.npz` übersprungen, der Test in `test_api.py` ohne das private Foto `test_data/phone.jpg`. Die Tests verändern das Benutzergedächtnis nicht; Anlernvorgänge werden in temporäre Ordner geschrieben.

## 4. Kameraaufbau starten

> **Zum Testen von NRA das Auge (ResNet-50) verwenden: in `apps/webcam-demo` `python eye_server.py` ausführen (oder `start.cmd` doppelklicken) und http://localhost:8766 öffnen.** Der Aufbau mit acht Zahlen auf Port 8765 ist ein älteres, nur zur Dokumentation aufbewahrtes Experiment und nicht zum Testen gedacht.

```bash
cd apps/webcam-demo
python eye_server.py      # ResNet-50-Auge: http://localhost:8766
python server.py          # älterer Aufbau mit acht Merkmalen: http://localhost:8765
```

Unter Windows startet `apps/webcam-demo\start.cmd` (Doppelklick) den Server mit Auge. Empfohlen ist **Port 8766**.

| | Acht-Zahlen-Auge | Echtes Auge (empfohlen) |
|---|---|---|
| Adresse | `http://localhost:8765` | `http://localhost:8766` |
| Auge | Der Browser reduziert das Objekt auf 8 Zahlen (Farbe, Helligkeit, Größe usw.) | ResNet-50 liefert 2048 Zahlen, der Aufbau reduziert sie auf 64 |
| Wer antwortet | NRA | Die Hauptantwort auf dem Bildschirm stammt aus dem **Beispielgedächtnis**; die Antwort von NRA erscheint daneben als Notiz `[NRA: …]` |
| Gedächtnisdatei | `apps/webcam-demo/durum.pkl` | `apps/webcam-demo/goz_durum.pkl` |
| Gleichzeitig geprüfte Kandidaten | höchstens 8 | höchstens 64 |

- Beide Server sind unabhängig; was in einem gelernt wurde, kennt der andere nicht. Sie können gleichzeitig laufen.
- Die Server sind nur vom eigenen Rechner aus erreichbar (`127.0.0.1` / `::1`); der Port lässt sich mit der Umgebungsvariablen `PORT` ändern.
- Öffnen Sie die Seite, sobald der Server bereit ist; das Laden des Modells dauert einige Sekunden. Lassen Sie das Serverfenster offen. **Öffnen Sie die HTML-Datei nicht direkt**, sondern immer über die `localhost`-Adresse.

## 5. Erstes Anlernen (Port 8766)

1. Klicken Sie auf **Kamerayı aç** („Kamera öffnen“) und erlauben Sie den Kamerazugriff. Bei mehreren Kameras wählen Sie mit **Kamerayı değiştir** („Kamera wechseln“).
2. Sorgen Sie für gleichmäßiges Licht und einen schlichten, einfarbigen Hintergrund.
3. Räumen Sie das Bild frei und klicken Sie auf **Boş arka planı kaydet** („Leeren Hintergrund speichern“). Die Seite findet das Objekt über den Unterschied zu diesem leeren Bild.
4. Zeigen Sie das Objekt. Der **blau eingefärbte Bereich** sollte das Objekt abdecken; Arm und Schatten bleiben außerhalb.
5. Deckt der blaue Bereich das Objekt nicht ab oder läuft er auf den Untergrund über, öffnen Sie **Ayarlar** („Einstellungen“) und verschieben Sie den Regler unter **Mavi alan** („Blauer Bereich“): nach rechts wird er enger, nach links breiter.
6. Tragen Sie im Feld **Nesnenin adı** („Name des Objekts“) einen Namen ein (z. B. `kupa`).
7. Klicken Sie mindestens dreimal auf **Göster ve öğret** („Zeigen und lernen“) und drehen oder verschieben Sie das Objekt dabei jedes Mal etwas. Empfohlen sind 6–10 verschiedene Winkel, Abstände und Ansichten unter demselben Namen.
8. Für ein anderes Objekt ändern Sie den Namen. Um ein altes Objekt zu verbessern, geben Sie seinen Namen erneut ein oder nutzen auf seiner Karte **Bu nesneye örnek ekle** („Beispiel zu diesem Objekt hinzufügen“).

Drei Beispiele sind eine Untergrenze, keine Garantie für Erkennung aus jedem Winkel. Unter **Ayarlar** („Einstellungen“) → **Sahne** („Szene“) lässt sich die Zahl der Lernvorgänge pro Szene zwischen 1 und 30 wählen (Standard 3). Verwenden Sie in einer Lektion nur eine Kamera; dasselbe Objekt liefert in verschiedenen Kameras verschiedene Zahlen.

## 6. Erkennen und testen

- **Bu ne?** („Was ist das?“) – fragt nur und lernt nichts. Auf 8766 steht die Schaltfläche unter der Karte **Öğret** („Beibringen“).
- Testen Sie **nicht** mit **Göster ve öğret**: Jede Frage wäre zugleich eine Lektion und verfälscht das Ergebnis.

| Antwort | Bedeutung |
|---|---|
| „Tanıyorum: kupa“ („Ich erkenne: Tasse“) | Ein einziger, eindeutiger Treffer |
| „Emin değilim: A olabilir, ama B de yakın“ („Ich bin unsicher: A, aber B ist nah“) | Zwischen zwei Konzepten; um nichts Falsches zu lernen, wird die Begegnung keinem zugeschrieben |
| „Tanımıyorum“ („Ich erkenne das nicht“) | Ähnelt keinem Konzept genug; zu Beginn einer Lektion normal |
| Notiz `[NRA: …]` (8766) | Die eigene Antwort von NRA; die Hauptantwort kommt aus dem Beispielgedächtnis |
| „tanıyorum (geçici)“ („erkannt (vorläufig)“, 8766) | 0.2-Erweiterung P3: NRA meldet nach drei konsistenten Vorführungen ein vorläufiges Konzept; einige weitere machen es dauerhaft |

Fragen Sie für reproduzierbare Tests jede Frage dreimal und notieren Sie „wie viele von 3 richtig“.

**Namen vergeben:** Auf 8766 geht der Name als Signal „dasselbe Ding“ an NRA (0.2-Erweiterung P2); unter demselben Namen gelernte Bilder werden in einem Konzept gesammelt. Ohne Namen werden ähnliche Bilder selbstständig gruppiert und können später unter **Öğrettiğin nesneler** („Deine gelernten Objekte“) benannt werden. Gemessen wurde: Im synthetischen Test mit 48 Objekten stieg die Genauigkeit von NRA mit Namen von 0,333 auf 0,875, ohne Namen nicht.

**Dauererkennung und selbstständiges Lernen:** Auf 8766 wählen drei Karten unter **Ne yapmak istiyorsun?** („Was möchtest du tun?“), was die Seite tut: **Öğret** („Beibringen“), **Tanı** („Erkennen“) und **Kendi kendine öğren** („Selbst lernen“); die Wahl einer Karte startet noch nichts: die grüne Taste (**Tanımayı başlat** – „Erkennen starten“, **Öğrenmeyi başlat** – „Lernen starten“) startet, dieselbe Taste hält wieder an. Mit der Karte **Tanı** (auf 8765 dem Kästchen **Sürekli bak**) erhält ein Objekt im Bild nach etwa einer Sekunde ein Etikett (grün = erkannt, bernsteinfarben = unsicher, dunkel = nicht erkannt); dieser Modus lernt nichts. Die Karte **Kendi kendine öğren** („Selbst lernen“) läuft erst nach **Öğrenmeyi başlat**. Dann speichert sie bei „Tanımıyorum“ pro Eintritt ins Bild so viele Bilder, wie über der Taste gewählt (1–20, Standard 10). **Es ist nicht rückgängig zu machen und nicht wählerisch:** Es kann alles Unerkannte im Bild lernen, auch Hand oder Arm. Verwenden Sie zum Testen die Karte **Tanı**.

**In eigenen Programmen verwenden:** Unter **Başka bir sistemde kullan** („In einem anderen System verwenden“) lässt sich das Beigebrachte als Datei herunterladen; siehe [Integration Guide](EN-Integration-Guide) (Englisch).

**Versuchsmodus (nur 8766):** Die Schaltfläche **Deney modu** („Versuchsmodus“) unter **Teknik ayrıntılar ve bellek** startet einen geführten Test mit Gruppen (KOLAY – „leicht“, ÇİFT A–D – „Paar“, BENZER YABANCI – „ähnlich fremd“, FARKLI YABANCI – „anders fremd“): 12 gelernte Objekte in zwei Runden (72 Lernvorgänge), danach 48 Fragen, bei denen nichts gelernt wird. Ergebnisse werden **nur lokal** als JSON unter `apps/webcam-demo/deney_kayitlari/` gespeichert.

**Gedächtnis:** Das Gedächtnis wird nach jedem Lernvorgang auf die Festplatte geschrieben und überlebt das Schließen von Server, Browser oder Rechner. Der gespeicherte leere Hintergrund ist dagegen nicht dauerhaft und muss bei jedem Öffnen neu aufgenommen werden. **Tüm öğrenilenleri sil** („Alles Gelernte löschen“, 8766) bzw. **Her şeyi sil ve baştan başla** („Alles löschen und neu beginnen“, 8765) löscht Gedächtnis, Protokoll und Konzeptbilder – **nicht rückgängig zu machen**. Auf 8766 steht die Taste unter der Objektliste im Feld **Baştan başla** („Neu beginnen“). Ein einzelnes Objekt löscht **Bu nesneyi sil** („Dieses Objekt löschen“) auf seiner Karte; die anderen Objekte bleiben. Zustandsdateien sind im `pickle`-Format; laden Sie nur selbst erzeugte Dateien.

## 7. Praxistipps

- **Licht konstant halten.** Wechselndes Fensterlicht verschiebt die Messwerte; abends Gelerntes wird tagsüber eventuell nicht erkannt.
- **Schlichten Untergrund verwenden:** glatter Tisch, Papier oder Wand.
- **Hand aus dem blauen Bereich halten.** Im Versuch mit echter Kamera erkannten beide Augen einen Stift in der Faust oder bei deutlich sichtbarer Hand kaum (1–2 von 56 Fragen richtig).
- **Nicht mit nur einem Objekt beginnen.** Zeigen Sie mindestens 2–3 verschiedene Objekte im Wechsel. Erkennen heißt unterscheiden: In einer Lektion nur mit der Hand wurden 7 von 24 Vorführungen erkannt; nachdem zusätzlich ein Stift gelernt wurde, 19 von denselben 24 (8765).
- **Große Objekte weiter weg halten.** Bedeckt der blaue Bereich mehr als ein Viertel des Bildes, warnt die Seite. In einer Lektion, in der er 29–60 % bedeckte, entstand kein Konzept.
- **Jedes Mal etwas anders zeigen:** anderer Winkel, Lage, Abstand. Das System erkennt so breit, wie die gesehene Vielfalt reicht.
- **Dünne, glänzende Objekte sind schwierig.** Ein Stift bedeckt nur einen kleinen Teil des Ausschnitts (Median 5,5 %).
- **Keine Unterscheidung ähnlicher Objekte erwarten.** Sieht das Auge zwei Objekte nicht als verschiedene Zahlen, kann auch NRA sie nicht trennen.

Bekannte Grenzen: Es gibt keine Schaltfläche „falsch“ zum Korrigieren; falsch Gelerntes lässt sich nur durch Löschen und Neulernen beheben. Das Acht-Zahlen-Auge ist keine echte Objekterkennung. Im Acht-Zahlen-Aufbau sind die Parameter für Live-Versuche verkleinert (6 Vorführungen für einen Kandidaten, 8 für die Prüfung; eingefrorene Spezifikationswerte 10 und 30), daher ist sein Verhalten nicht direkt mit den Berichtsexperimenten vergleichbar.

## 8. Datenschutz

- Das Kamerabild **verlässt Ihren Rechner nicht**; nichts wird ins Internet gesendet.
- Die Server sind nur über `localhost` erreichbar.
- Beim echten Auge wird der 224×224-Ausschnitt für das Modell nicht gespeichert.
- Auf die Festplatte geschrieben werden: Gedächtnisdatei (Zahlen), Konzeptbilder (kleine Ausschnitte; `apps/webcam-demo/resimler/` bzw. `apps/webcam-demo/goz_resimler/`) und Versuchsprotokolle – alles lokal unter `apps/webcam-demo/`.
- Die separate Protokollierung von 2048 Merkmalen ist standardmäßig deaktiviert. `NRA_LOG_SAMPLES=1` → `apps/webcam-demo/goz_ornekler.f32`, `goz_ornekler.jsonl`
- Ist Ihr Gesicht in den blauen Bereich geraten, ist es auch im Konzeptbild. Prüfen Sie `resimler/`, `goz_resimler/`, `deney_kayitlari/` und `*.pkl`, bevor Sie etwas weitergeben.

## 9. Dateien, die nicht im Repository sind

Folgende Dateien werden **absichtlich nicht verteilt** (private Kameradaten, laufende Gedächtniszustände, große Zwischenstände, extern installierte Pakete):

| Datei oder Ordner | Inhalt | Auswirkung |
|---|---|---|
| `apps/webcam-demo/test_data/phone_regression.npz` | ResNet-Merkmale einer aufgezeichneten Telefonsequenz (24 Lernvorgänge + 1 Abfrage) | 4 Kameratests werden übersprungen; einige Telefonmessungen unter `experiments/v02-measurements/` laufen nicht |
| `apps/webcam-demo/test_data/phone.jpg` | Foto eines einzelnen Objekts | `test_api.py` wird übersprungen |
| `goz_durum.pkl`, `durum.pkl`, `*.bak` | Laufende Gedächtniszustände | Die Aufbauten starten mit leerem Gedächtnis |
| `goz_ornekler.f32`, `goz_ornekler.jsonl` | Die separate Protokollierung von 2048 Merkmalen ist standardmäßig deaktiviert. | `NRA_LOG_SAMPLES=1` |
| `resimler/`, `goz_resimler/` | Kleine Bilder der Vorführungen | Entstehen bei Benutzung neu |
| `deney_kayitlari/` | Protokolle des Versuchsmodus | — |
| `apps/webcam-demo/eye_model/resnet50-0676ba61.pth` | ResNet-50-Gewichte | Download wie oben |
| `experiments/v02-measurements/cok_nesne.npz`, `cok_nesne_sinama.npz` | ResNet-Merkmale von 48 + 12 synthetischen Objekten | Einige Messskripte laufen nicht; mit `multi_object_generate.py` neu erzeugbar (ResNet-Gewichte nötig) |
| `results/comparison/<Phase>/durum/*.pkl` | Gespeicherte NRA-Zustände der Vergleichsläufe | Zuerst muss der Lernjob erneut laufen |
| `src/comparison/_vendor/` | `faiss-cpu` und `concept_formation` | Nur die Kreuzprüfung ist betroffen |

Die gespeicherten Versuchsergebnisse (JSON-, Protokoll- und Zusammenfassungsdateien unter `results/`) liegen dagegen im Repository; die Zahlen der Berichte lassen sich daraus ablesen. Wie man die Experimente nachstellt: [Reproducing Experiments](EN-Reproducing-Experiments) (Englisch).

## Siehe auch

- [Startseite](DE-Home) · [Architektur](DE-Architecture) · [NRA und neuronale Netze](DE-NRA-vs-Neural-Networks) · [Ergebnisse und Grenzen](DE-Results-and-Limitations)
- Auf Englisch: [Installation and Testing](EN-Installation-and-Testing) · [Webcam Demo Guide](EN-Webcam-Demo-Guide) · [Code Guide](EN-Code-Guide) · [FAQ](EN-FAQ)
