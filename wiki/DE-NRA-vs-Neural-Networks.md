🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · **Deutsch** · [Français](FR-Home) · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# NRA und künstliche neuronale Netze

Diese Seite erklärt anhand von Vergleichstabellen, worin sich NRA von klassischen künstlichen neuronalen Netzen (KNN) und großen Sprachmodellen (LLM) unterscheidet: wo das Wissen liegt, wie gelernt wird, wie ein neues Konzept hinzukommt, was bei Unbekanntem passiert und ob sich eine Entscheidung nachvollziehen lässt. Grundlage sind die Abschnitte 5 und 8 des Artikels. Der Vergleich ist **keine Antwort auf die Frage „Was ist besser?“**: Die Erfolge neuronaler Netze sind offenkundig; NRA ist ein Prototyp im Forschungsstadium, der eine andere Frage auf anderem Weg angeht.

> **Der Name täuscht:** Obwohl „neural“ im Namen steht, ist NRA kein künstliches neuronales Netz. Der Unterschied zeigt sich bei den Fragen, **wo das Wissen liegt** und **wie es sich verändert**.

Die maßgebliche Fassung ist die türkische Seite [TR-NRA-ve-Yapay-Sinir-Aglari](TR-NRA-ve-Yapay-Sinir-Aglari).

---

![Abbildung 7. Im neuronalen Netz verteilt sich das Wissen auf die Gewichte; in NRA ist jedes Konzept ein eigener Knoten.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-07-ann-vs-nra.de.png)

*Abbildung 7. Im neuronalen Netz verteilt sich das Wissen auf die Gewichte; in NRA ist jedes Konzept ein eigener Knoten (Beschriftungen auf Türkisch).*

## 1. Vier Analogien

### 1.1 Suppe und Bibliothek – wo liegt das Wissen?

| Neuronales Netz: Suppe | NRA: Bibliothek |
|---|---|
| Wissen ist wie das Salz in der Suppe: Man schmeckt es in jedem Löffel, kann es aber weder zeigen noch wieder herausholen | Jedes Konzept ist ein eigenes Buch im Regal und hat eine Kennung |
| Das Wissen „Auto“ ist auf Millionen von Gewichten verteilt | Um ein neues Buch ins Regal zu stellen, muss man die anderen nicht umschreiben |

### 1.2 Skulptur und Stadt – wie kommt etwas Neues hinzu?

| Klassisches neuronales Netz: Skulptur | NRA: Stadt |
|---|---|
| Wird mit einem großen Datensatz und **Rückpropagation** in vielen Durchläufen trainiert, dann ist das Training abgeschlossen | Wächst wie eine Stadt: Ein neues Viertel entsteht, am Eingang wird ein Schild aufgestellt |
| Soll eine neue Figur hinzukommen, muss die Skulptur meist **neu gemeißelt** werden | Die alten Straßen bleiben, wo sie sind |
| Andernfalls kann das Netz einen Teil des früher Gelernten **vergessen** [7] | Kommt ein neues Netz ins Internet, wird das Internet auch nicht neu gestartet; nur die neue Route wird angekündigt |

**Rückpropagation:** Der Fehler wird vom Ausgang zum Eingang zurückgereicht, und alle Gewichte werden schrittweise korrigiert. Dass neues Lernen altes Wissen zerstört, ist in der Literatur als „katastrophales Vergessen / katastrophale Interferenz“ bekannt (McCloskey und Cohen, 1989; siehe [References](EN-References), Englisch).

### 1.3 Multiple-Choice-Prüfung und „Adresse nicht gefunden“ – Begegnung mit Unbekanntem

| Standardklassifikator | NRA |
|---|---|
| Gleicht einem Schüler in einer Multiple-Choice-Prüfung: Auch bei einem nie gesehenen Objekt **kreuzt er eine der Optionen an** | Die Antwort **„Das erkenne ich nicht“** ist Teil des Entwurfs; sie entspricht der Netzwerkmeldung **„Ziel nicht erreichbar“** |

Nichtwissen eingestehen zu können ist auch der erste Schritt zum Lernen eines neuen Konzepts: Nicht erkannte Beobachtungen sammeln sich in NRA im Pool, aus dem Kandidatenkonzepte entstehen (siehe [Architektur](DE-Architecture)).

### 1.4 Blackbox und traceroute – lässt sich die Entscheidung nachverfolgen?

| Neuronales Netz: Blackbox | NRA: traceroute |
|---|---|
| Es ist schwer zu erklären, **warum** eine bestimmte Antwort gegeben wurde | Welche Knoten eine Anfrage durchlief, warum welcher Zweig nicht geöffnet wurde und welcher der nächste Rivale des Gewinners war, wird **protokolliert** |

Das ähnelt dem Verfolgen eines Gedankengangs mit dem Befehl `traceroute` (siehe [Networking Primer](EN-Networking-Primer), Englisch).

## 2. Kurzvergleich: klassisches KNN und NRA

| | Klassisches künstliches neuronales Netz | NRA |
|---|---|---|
| **Wo liegt das Wissen?** | Über alle Gewichte verteilt | Jedes Konzept in einem eigenen Knoten |
| **Wie wird gelernt?** | Mit großen Datenmengen, Rückpropagation, Batch-Training | Bei jeder Begegnung durch lokale Zähler-Updates |
| **Neues Konzept** | Meist erneutes Training | Neuer Knoten; die alten bleiben unverändert |
| **Unbekanntes** | Wählt trotzdem eine Klasse | Kann „Das erkenne ich nicht“ sagen |
| **Nachvollziehbarkeit** | Schwierig | Der Weg der Anfrage ist Schritt für Schritt sichtbar |
| **Reife** | Jahrzehntelang erprobter Erfolg | Prototyp im Forschungsstadium |

> **Die letzte Zeile ist wichtig.** Der Vergleich beantwortet nicht die Frage „Was ist besser?“. Die Erfolge neuronaler Netze sind offenkundig. NRA nähert sich einer anderen Frage auf anderem Weg, und der Wert dieses Ansatzes **muss erst experimentell gezeigt werden**.

## 3. Training und Lernen: KNN, LLM und NRA

### 3.1 Wie wird ein neuronales Netz trainiert?

1. Es werden Tausende, oft Millionen Beispiele gesammelt.
2. Das Netz erzeugt für jedes Beispiel eine Vorhersage.
3. Der Fehler wird berechnet, und per Rückpropagation werden **alle Gewichte** geringfügig korrigiert.
4. Der Vorgang wird in **vielen Durchläufen** über den Datensatz wiederholt.
5. Nach dem Training werden die Gewichte **eingefroren**, und das Modell geht in den Einsatz.
6. Soll eine neue Klasse hinzukommen, ist meist ein **erneutes Training** oder ein **Fine-Tuning** (kurzes Weitertrainieren des trainierten Netzes mit neuen Daten) nötig.

### 3.2 Große Sprachmodelle (LLM)

- LLMs (Large Language Models) sind dieselbe Methode **in sehr großem Maßstab**: Milliarden Gewichte, Text im Internetmaßstab und wochenlanges Training in Rechenzentren.
- Die gelernte Aufgabe ist **„das nächste Wortstück vorhersagen“**; Sprache, Wissen und Schlussfolgern entstehen als Nebenprodukt dieser Aufgabe.
- Nach dem Training **ändern sich die Gewichte im Einsatz nicht**; Informationen, die man dem Modell in einem Chat gibt, bleiben auf diesen Chat beschränkt.

### 3.3 Lernen in NRA

- Bei jeder Begegnung werden nur **die Zähler des betroffenen Knotens** aktualisiert (Anzahl, Summe, Quadratsumme). Es gibt keine per Rückpropagation trainierten Gewichte.
- Ein neues Konzept kommt als neuer Knoten hinzu; alte Knoten bleiben unberührt.
- Lernen und Nutzung geschehen gleichzeitig: Das System lernt im laufenden Betrieb.

Details: [Architektur](DE-Architecture) (Lernen in zwei Geschwindigkeiten) und unten [Was ein Knoten speichert](#was-ein-knoten-speichert).

### 3.4 Dreifacher Vergleich

| | Training eines neuronalen Netzes | Training eines LLM | Lernen in NRA |
|---|---|---|---|
| **Was ändert sich?** | Alle Gewichte | Milliarden Gewichte | Nur die Zähler des betroffenen Knotens |
| **Wie viele Daten?** | Beim Training von Grund auf Hunderte bis Tausende Beispiele pro Klasse | Text im Internetmaßstab | Im ersten Versuch einige Vorführungen pro Konzept (mit Namensnennung); **noch nicht systematisch gemessen** |
| **Wann wird gelernt?** | Vor dem Einsatz, in einer eigenen Trainingsphase | Vor dem Einsatz | Während des Einsatzes, bei jeder Begegnung |
| **Hardware** | Meist Grafikkarte | Rechenzentrum | Gewöhnlicher Computer |
| **Etwas Neues hinzufügen** | Neutraining oder Fine-Tuning | Neutraining, Fine-Tuning oder externe Dokumente bereitstellen | Ein neuer Knoten; alte bleiben unberührt |
| **Kann** | Klassifizieren, Erkennen, Vorhersagen | Sprache erzeugen, Schlussfolgern, Code schreiben | Konzepte lernen und erkennen |

## 4. Eigenschaften, die ein klassisches neuronales Netz nicht von Haus aus hat

| Eigenschaft | In NRA | Im klassischen neuronalen Netz |
|---|---|---|
| **Identität eines Konzepts** | Das Wissen „Tasse“ lässt sich direkt zeigen, sein Inhalt untersuchen und die Zahl der Sichtungen ablesen | In der letzten Schicht gibt es Gewichte der Klasse Tasse, doch was eine Tasse zur Tasse macht, ist über alle vorherigen Schichten verteilt |
| **Ein einzelnes Konzept löschen oder korrigieren** | Bei einem falsch gelernten Konzept genügt es, den Knoten zu entfernen; andere Konzepte sind nicht betroffen | Eine einzelne Klasse „vergessen zu lassen“ ist ein eigenes Forschungsthema |
| **Menge der Evidenz kennen** | Jeder Knoten weiß, auf wie vielen Beobachtungen er beruht; ein zweimal gesehenes Konzept antwortet nicht mit derselben Sicherheit wie ein zweihundertmal gesehenes | — |
| **„Das erkenne ich nicht“ als Teil des Entwurfs** | Ohne Treffer wird die Beobachtung nicht in eine Klasse gezwungen | Es wird trotzdem eine Klasse gewählt |
| **Keine Trennung von Training und Nutzung** | Das System lernt im Betrieb; es gibt keinen Schritt „neu trainieren und neu laden“ | Training und Nutzung sind getrennte Phasen |
| **Spur der Entscheidung** | Welche Knoten die Anfrage durchlief und warum welcher Zweig nicht geöffnet wurde, ist protokolliert | Blackbox |

## 5. Verwandte Methoden im Bereich neuronaler Netze

Auch dort gibt es Methoden, die diese Lücken schließen sollen:

| Methode | Angestrebte Lücke |
|---|---|
| Beispielbasiertes Lernen | Explizite Repräsentation eines Konzepts durch Beispiele |
| Few-Shot-Lernen | Neue Klassen mit wenigen Daten lernen |
| Open-Set-Erkennung | Unbekanntes als „unbekannt“ abgrenzen |
| Kontinuierliches Lernen (*continual learning*) | Neues lernen, ohne Altes zu vergessen |

> **Der Unterschied von NRA** besteht darin, diese Eigenschaften nicht als nachträglich ergänzte Lösungen, sondern als **Grundregeln der Architektur** zu behandeln. Ob dieser Unterschied einen messbaren Gewinn bringt, ist noch nicht gezeigt; ein direkter Vergleich mit einfachen Methoden auf einem eingefrorenen Auge (etwa Nächster-Nachbar) steht auf der Liste der „nächsten Schritte“ des Artikels. Siehe [Ergebnisse und Grenzen](DE-Results-and-Limitations).

## 6. NRA ersetzt kein LLM

> **Wichtig**
>
> - NRA ist **kein** System, das ein LLM ersetzen soll. Es bildet keine Sätze, beantwortet keine Fragen und fasst keine Texte zusammen.
> - Es erfüllt eine viel engere Aufgabe: **Es bildet aus dem Gesehenen Konzepte** und meldet, zu welchem Konzept eine spätere Beobachtung gehört – oder dass sie **zu keinem gehört**.
> - Ein LLM bezieht seine Stärke aus riesigen Datenmengen. Die Frage von NRA ist das Gegenteil: **Wie viel lässt sich ohne große Datenmengen und ohne getrennte Trainingsphase im laufenden Betrieb lernen?**
> - Dass NRA besser als etablierte Verfahren ist, wurde nicht gezeigt.

## 7. Auch im NRA-Aufbau steckt ein neuronales Netz

Im Kameraaufbau von NRA wird ein vortrainiertes, eingefrorenes neuronales Netz (ResNet-50) verwendet, um das Bild in Zahlen umzuwandeln. Das ist kein Widerspruch: **ResNet nimmt wahr, NRA lernt und erkennt.**

![Abbildung 8. ResNet nimmt wahr, NRA lernt und erkennt.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-08-resnet.de.png)

*Abbildung 8. ResNet nimmt wahr, NRA lernt und erkennt (Beschriftungen auf Türkisch).*

| Netzwerkkarte | ResNet (Auge) |
|---|---|
| Nimmt das elektrische Signal aus dem Kabel auf und wandelt es in Bits um | Nimmt das Kamerabild auf und wandelt es in 2048 Zahlen um (der Aufbau reduziert sie auf 64) |
| **Entscheidet nicht**, wohin das Paket geht | **Entscheidet nicht**, zu welchem Konzept das Bild gehört |

Das verwendete ResNet-50 ist ein verbreitetes Netz mit **50 Schichten**, laut Codekommentar auf ImageNet vortrainiert. Seine Gewichte sind **eingefroren**, die letzte Klassifikationsschicht ist **entfernt**; es sagt nie „das ist eine Tasse“ und lernt nichts aus den gezeigten Objekten. Verarbeitungskette laut `apps/webcam-demo/eye.py`: Objektausschnitt auf **224×224** skalieren → ResNet-50 liefert **2048 Zahlen** → auf Einheitslänge normieren → mit einer **festen Projektion** (erste Hauptkomponenten der Klassifikatorgewichte; 64×2048) auf **64 Zahlen** reduzieren → mit festem Zentrum und fester Skala standardisieren. Nur diese 64 Zahlen gehen an NRA; das Paket `nra` selbst bleibt unverändert. Laut Codekommentar wird das Bild nicht auf die Festplatte geschrieben und verlässt den Rechner nicht. Die Kalibrierung der Projektion wurde nicht mit echten Kameradaten, sondern mit Stellvertreterdarstellungen aus lokalen Beispielbildern berechnet.

Das Auge ist austauschbar: Die erste Version hatte **kein** ResNet und lieferte **8 Zahlen** aus einfachen Bildmessungen (Farbanteil, Helligkeit, Größe, Kantendichte usw.); der heutige Versuch mit „echtem Auge“ liefert **64 Zahlen**. Die Qualität des Auges wirkt sich **direkt** auf das Ergebnis aus: **Was ein schwaches Auge nicht unterscheiden kann, kann auch NRA nicht unterscheiden.**

## Was ein Knoten speichert

Angenommen, der Kamera wurde eine Tasse gezeigt, ihr Name genannt, und das System hat das Konzept gelernt. **Bilder werden nicht verglichen.** „Keine zentrale Tabelle“ heißt nicht „es wird nichts gespeichert“, sondern: Es gibt keinen zentralen Eintrag der Form **„dieses Bild = Tasse“** – so wie Router durchaus Speicher haben, es aber keine an einem Ort geführte Liste des gesamten Internets gibt.

![Abbildung 9. Gelernt wird kein Bild, sondern eine kleine Zusammenfassung, die der Tassen-Knoten in sich trägt.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-09-where-is-the-mug.de.png)

*Abbildung 9. Gelernt wird kein Bild, sondern eine kleine Zusammenfassung, die der Tassen-Knoten in sich trägt (Beschriftungen auf Türkisch).*

| Im Knoten gespeichert | Wozu | Feld in Spezifikation / Code |
|---|---|---|
| **Zahl der Begegnungen** | Wie oft das Konzept gesehen wurde und wie stark die Evidenz ist | `count` ([`stats.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/stats.py)) |
| **Summe und Quadratsumme je Merkmal** | Daraus ergeben sich Mittelwert und Streuung: wie die Tasse meist aussieht und wie stark ihr Aussehen variiert | `s1`, `s2` (`exclusive_stats`, `aggregate_stats`) |
| **Geburts-Prior** | Angenommenes Ausgangswissen bei der Entstehung des Konzepts | `birth_prior` ([`model.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/model.py)) |
| **Hülle** | An den Elternknoten angekündigte Zusammenfassung; mit ihr wird geroutet | `envelope` ([`envelope.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope.py)) |
| **Lokale Routing-Tabelle** | Nur die Zusammenfassungen der eigenen Kinder | `routing_table` ([`indexing.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/indexing.py)) |
| **Kantenzähler** | Zwei Zahlen je Kante: wie oft versucht, wie oft erfolgreich | `LinkCounter` ([`graph.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/graph.py)) |
| **Höchstens 64 Beispielbeobachtungen** | Als Zahlen gespeicherte Beispiele; werden genutzt, falls das Konzept geteilt oder verschmolzen werden muss | `active_sample`, `reservoir_quota = 64` ([`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py)) |
| **Höchstens 20 Episoden** | Wann und in welcher Szene das Konzept zuletzt gesehen wurde | `episodes`, `episode_capacity = 20` ([`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py)) |

- In dieser Liste gibt es **keine per Rückpropagation trainierten Gewichte**; alles sind **Zähler und Summen**. Eine neue Beobachtung wird zu den passenden Zählern addiert.
- Der Name („kupa“, Tasse) ist ein an die Kennung gehängtes **Etikett**; die Kennung selbst ist eine bedeutungsfreie, dauerhafte Nummer.
- Laut Spezifikation stammen die Statistiken aus den Zählern, nicht aus der Stichprobe; wird ein Beispiel gelöscht, bleiben die Statistiken intakt (§10.2). Im Code sind die Zähler ganzzahlig (`n`, `s1`, `s2` je Dimension), sodass die Reihenfolge von Addition und Subtraktion das Ergebnis nicht ändert.

Wird die Tasse erneut gezeigt, erzeugt das Auge eine neue Folge von 64 Zahlen; sie wird anhand der Hüllen zum Tassen-Knoten geroutet, und der Knoten prüft, ob sie deutlich besser zu seinem Mittelwert und seiner Streuung passt als ein gewöhnliches Bild ohne Konzept. Wenn ja, lautet die Antwort **„kupa“**, sonst **„Das erkenne ich nicht“**. Das System **merkt sich kein einzelnes Bild**, sondern eine Zusammenfassung von typischem Aussehen und Variation – daher wird die Tasse auch aus einem etwas anderen Winkel erkannt.

**Persistenz:** Während des Betriebs liegen alle Knoten im Arbeitsspeicher; nach jeder Vorführung wird das gesamte Netz in **eine einzige Datei** geschrieben (der Artikel nennt sie `durum.pkl`; der ResNet-Aufbau verwendet `goz_durum.pkl`). Geschrieben wird atomar: erst in eine temporäre Datei, dann per `os.replace` an die Stelle der eigentlichen Datei, sodass ein Stromausfall die vorherige Sicherung nicht beschädigt. In einem Test mit erzwungenem Beenden und Neustart blieben **Konzepte, Namen und Antworten exakt gleich**. Die Datei ist klein, weil sie keine Bilder enthält: **88 KB** nach der ersten Vorführung, **114 KB** nach 48, **4–5 MB** nach 20.000 synthetischen Vorführungen. Der Aufbau läuft auf einem **gewöhnlichen Rechner ohne Grafikkarte**. Ausführlich: [Eye: ResNet and Memory](EN-Vision-Eye-and-Memory) (Englisch).

> **„Dezentral“** beschreibt heute **die Architektur, nicht die Hardware**: Kein Knoten sieht das ganze Netz, aber alle Knoten laufen als Simulation in einem Programm auf einem Rechner und werden in eine Datei geschrieben. Die Struktur eignet sich für eine spätere Verteilung auf mehrere Maschinen; das ist **noch nicht umgesetzt**.

## Siehe auch

- [Startseite](DE-Home) · [Architektur](DE-Architecture) · [Erste Schritte](DE-Getting-Started) · [Ergebnisse und Grenzen](DE-Results-and-Limitations)
- Auf Englisch: [Eye: ResNet and Memory](EN-Vision-Eye-and-Memory) · [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) · [Use Cases](EN-Use-Cases) · [Glossary](EN-Glossary) · [References](EN-References)
