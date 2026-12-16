🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · **Deutsch** · [Français](FR-Home) · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# Architektur: Routing-Logik als Lernprinzip

Diese Seite beschreibt, wie NRA (Neural Routing Architecture) funktioniert: das Prinzip „Konzept = Knoten“, Nachrichtenaustausch nur mit Nachbarn, inhaltsbasiertes Routing, Hüllen und sichere obere Schranken, Beschneiden (*pruning*) ohne Risiko, das richtige Konzept zu verpassen, Erkennungsschwelle und die Antwort „Das erkenne ich nicht“ sowie das Lernen in zwei Geschwindigkeiten (Statistik-Updates und Geburt, Erprobung und Verfestigung von Kandidatenkonzepten). Grundlage sind Abschnitt 4 des Artikels, die eingefrorene Spezifikation (`docs/spec/nra-v0.1-specification.tr.md`, Version 0.1.0) und der Code im Paket `src/nra/`. NRA ist ein Forschungsprototyp (TRL 3): Der Routing-Teil arbeitet in den Tests korrekt, ein Vorteil gegenüber etablierten Verfahren wurde jedoch nicht gezeigt.

Die maßgebliche Fassung ist die türkische Seite [TR-Mimari](TR-Mimari).

---

## 1. Überblick

In NRA gilt:

- **Jedes Konzept wird durch einen Knoten dargestellt.**
- Knoten tauschen Nachrichten **nur mit ihren direkt verbundenen Nachbarn** aus.
- Eine Beobachtung (z. B. die Zahlenmerkmale eines Objekts aus der Kamera) betritt das Netz und sucht, **Station für Station** wie ein Paket, das Konzept, zu dem sie gehört.
- Unterschied zum Netzwerkpaket: **Die Erkennungsnachricht hat keine Zieladresse; sie wird nach ihrem Inhalt geroutet.**

![Abbildung 6. Erkennung in NRA: Ein Zweig, dessen obere Schranke unter der Erkennungsschwelle liegt, wird nicht geöffnet. Die Zahlen sind illustrativ.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-06-recognition.de.png)

*Abbildung 6. Erkennung in NRA: Ein Zweig, dessen obere Schranke unter der Erkennungsschwelle liegt, wird nicht geöffnet. Die Zahlen sind illustrativ (Beschriftungen auf Türkisch).*

Die Kernidee ist die **Zusammenfassung**: Jeder Knoten veröffentlicht für die höchste Punktzahl, die die Konzepte unter ihm einer Beobachtung geben können, eine **sichere obere Schranke**. Liegt diese Schranke unter der Erkennungsschwelle, wird der Zweig nicht betreten, denn das richtige Konzept kann dort mit Sicherheit nicht liegen. So berührt die Beobachtung „rotes Auto“ den Zweig „Obst“ gar nicht – und diese Auslese erfolgt **ohne Risiko, das richtige Konzept zu verpassen**.

Auch das Lernen ist **lokal** und läuft in **zwei Geschwindigkeiten** ab: Jede Begegnung aktualisiert sofort die Statistiken der betroffenen Knoten; strukturelle Änderungen wie die Geburt eines neuen Konzepts erfolgen in einem eigenen Schritt. **Das System wird zu keinem Zeitpunkt als Ganzes neu trainiert.**

## 2. Zuordnung: Netzwerk → NRA

(Details zu den Netzwerkbegriffen: [Networking Primer](EN-Networking-Primer), auf Englisch.)

| Im Computernetz | In NRA | Entsprechung in der Spezifikation |
|---|---|---|
| Router | Knoten (Konzept oder reiner Routing-Verzeichnisknoten) | Knoten `CONCEPT`, `INDEX` (§3.1) |
| Routing-Tabelle | Begrenzte lokale Tabelle, die nur die eigenen Kinder enthält | `routing_table`, höchstens `index_capacity` Einträge (§7.1) |
| Routenzusammenfassung („`10.20.0.0/16` liegt hinter mir“) | Hülle: Zusammenfassung, die alle Konzepte unter dem Knoten abdeckt | `envelope` (§7.2) |
| Ausgangswahl per Longest Prefix Match | Auswahl der zu öffnenden Zweige anhand der aus der Hülle berechneten sicheren oberen Schranke | Beschneidungsregel (§7.4) |
| Routing-Update (OSPF-LSA) | Ein geändertes Konzept kündigt seine Zusammenfassung den Eltern an | Nachricht `PROTOTYPE_UPDATE` (§6.3, §7.2) |
| TTL | Tiefenbegrenzung der Anfrage | Kopffeld `ttl`; sinkt bei jedem `RECOGNIZE` um eins (§6.2, §7.3) |
| ICMP „Ziel nicht erreichbar“ | Antwort „Das erkenne ich nicht“ | Anfragestatus `NO_MATCH` (§6.4) |
| Ankündigung eines neuen Netzes | Geburt eines neuen Konzepts | Geburt: Pool → Kandidat → Probezeit → Aktivierung (§9.2) |

Weitere Analogien aus Spezifikation und Code:

| Im Netz | In NRA | Hinweis |
|---|---|---|
| OSPF Hello | Nachricht `NEIGHBOR_HELLO` | Reserviert; im verlustfreien v0.1 **nicht verwendet** (§6.3) |
| Löschen ungenutzter ARP-/MAC-Einträge | Ausmusterung eines Kandidaten, der die Erprobung nicht besteht | §9.2 |
| `traceroute` | `execution_path` in der Ausgabe, nicht geöffnete Zweige und Rivalen | §7.5 |
| BGP-artiges Teilen von Konzepten, VLAN-artige Trennung der Sinne, DNS-artige Sprachanbindung | **Außerhalb des Umfangs** von v0.1; späteren Versionen vorbehalten | §1.4 |

## 3. Grundprinzipien

Die sechs Prinzipien der Spezifikation (§1.2):

| # | Prinzip | Bedeutung |
|---|---|---|
| 1 | Identität, Bedeutung und Zugriff sind getrennt | Die Adresse eines Konzepts bestimmt seine Identität; gelernte Verbindungen bestimmen, wie man es erreicht |
| 2 | Der Zugriff ist verteilt | Strukturierte Nachrichten, sichere obere Schranken und begrenzte lokale Tabellen; **es gibt keine zentrale Konzepttabelle** |
| 3 | Das Lernen hat zwei Geschwindigkeiten | Begegnungen aktualisieren lokale Statistiken; strukturelle Änderungen werden mit unabhängiger Evidenz geprüft |
| 4 | Das Gedächtnis ist selektiv | Statistiken, Lernstichproben, geschützte Evidenz und episodisches Gedächtnis sind voneinander getrennt |
| 5 | Erfolg wird experimentell bestimmt | Dass NRA nicht besser abschneidet als bestehende Verfahren, ist ebenfalls ein gültiges Ergebnis |
| 6 | Drei Beziehungen sind getrennt | Semantische Beziehung, Routing-Beziehung und statistische Zugehörigkeit werden nicht derselben Kante oder demselben Zähler aufgebürdet |

## 4. Knotentypen und Identität

| Typ | Aufgabe | Konzept? | Kennung |
|---|---|---|---|
| `ENTRY` | Startet und sammelt die Anfrage (Sammler); hält eine begrenzte Eingangstabelle | Nein | `ENTRY-n` |
| `BACKGROUND` | Hält die Verteilung aller Begegnungen (`p_0`) und die Gesamtzahl der Szenen (`N`) | Nein | Keine |
| `CONCEPT` | Gelerntes Konzept; aktiver Verarbeitungsknoten | Ja | `CONCEPT_n` |
| `INDEX` | Nur Routing; trägt eine zusammenfassende Hülle | Nein | `INDEX_n` |
| `CANDIDATE` | Kandidat in der Probezeit; wird im Schatten bewertet | Noch nicht | `CONCEPT_n` (reserviert) |

> **Regel:** Jedes Konzept ist ein Knoten, aber nicht jeder Knoten ist ein Konzept. Ein `INDEX`-Knoten routet nur, trägt weder Namen noch Bedeutung und wird nie als Antwort zurückgegeben. `BACKGROUND` ist eine gemeinsame statistische Referenz, **kein Konzeptverzeichnis**.

**Identitätsregeln:** Die Kennung ist eine **flache, bedeutungsfreie und dauerhafte** Nummer ohne Kategorie- oder Ortsinformation. Sie wird einmal vergeben und **nie wiederverwendet** (auch nicht die eines ausgemusterten Kandidaten oder eines verschmolzenen Konzepts). Bei einer Verschmelzung lebt die alte Kennung als `MERGED_INTO`-Eintrag weiter; Verweise darauf werden auf die neue Kennung aufgelöst. **Der Name ist nicht Teil der Identität:** Im Kameraaufbau ist der vom Nutzer vergebene Name (etwa „kupa“, Tasse) nur ein an die Kennung gehängtes Etikett. Kurz: *Identität* = unveränderliche Nummer, *Ort* = aktuelle Lage im Netz, *Bedeutung* = mit der Zeit gelernte Verteilung und Beziehungen.

### Zustand eines `CONCEPT`-Knotens

| Feld | Inhalt |
|---|---|
| `concept_id`, `status` | Kennung; `ACTIVE` oder `MERGED_INTO:<id>` |
| `birth_prior` | Bei der Geburt übernommener, danach unveränderlicher Prior |
| `exclusive_stats` | Suffiziente Statistiken der Begegnungen, die direkt diesem Knoten gehören |
| `aggregate_stats` | Suffiziente Statistiken dieses Knotens und aller seiner eindeutigen Nachkommen |
| `semantic_parents`, `semantic_children` | Ein- und ausgehende Spezialisierungskanten |
| `association_out` | Ausgehende Assoziationskanten und ihre Zähler |
| `routing_table` | Kind-Einträge (Konzept oder `INDEX`) mit je einer Kopie der Hülle |
| `envelope` | An die Eltern veröffentlichte Hülle des Teilnetzes |
| `active_sample` | Reservoir-Stichprobe der eigenen Begegnungen (standardmäßig höchstens 64) |
| `scene_count`, `aggregate_scene_count` | Szenenzähler (für das Erinnern) |
| `typical_evidence` | Typisches Evidenzniveau |
| `episodes` | Episodische Einträge (standardmäßig höchstens 20) |

> **Protokollregeln liegen nicht im Knoten.** Alle Knoten führen dasselbe Protokoll aus; von Knoten zu Knoten ändert sich nur der Zustand. Eine allgemeinverständliche Beschreibung des Knoteninhalts steht in [NRA und neuronale Netze](DE-NRA-vs-Neural-Networks#was-ein-knoten-speichert).

## 5. Kanten und Zähler

| Typ | Bedeutung | Zyklen | In der Erkennung genutzt? |
|---|---|---|---|
| Spezialisierung A → B | B ist eine speziellere Form von A | Verboten | Ja |
| Assoziation A → B | Wenn A gesehen wird, erscheint B in derselben Szene | Erlaubt | **Nein** (nur beim Erinnern) |
| Verzeichnis P → X | Trägt keine Bedeutung; routet | Verboten | Ja |
| Abkürzung `ENTRY` → X | Trägt keine Bedeutung; liefert früh gute Kandidaten | Keine | Ja |

- Kanten sind **gerichtet**.
- Jede Kante trägt eine typspezifische Wahrscheinlichkeit als **zwei Zähler**: wie oft versucht, wie oft erfolgreich. Das Verhältnis gibt die Stärke, die Zahl der Versuche das Vertrauen; ausgewertet wird mit einem Beta-Prior.
- Ähnlichkeit wird nicht in der Kante gespeichert, sondern aus zwei Verteilungen berechnet.
- Der Erkennungsgraph (Spezialisierungs- und Verzeichniskanten) ist **gerichtet und azyklisch**.

## 6. Eingabe: Begegnung und Merkmalsvektor

- NRA **verarbeitet keine Rohbilder.** Der Sensor („Auge“) liegt außerhalb von NRA und liefert für jede Begegnung einen **Merkmalsvektor** fester Länge. Im Kameraaufbau sind das 64 Zahlen.
- **Begegnung:** Beobachtungen derselben, ununterbrochen verfolgten Entität; eine einzelne Lernprobe.
- **Szene:** Kontext gemeinsam beobachteter Begegnungen.
- **Unbekannt ist nicht null:** `known_mask` gibt an, welche Dimensionen gemessen wurden; 0 heißt „beobachtet und nicht vorhanden“.
- Felder eines Begegnungsdatensatzes: `observation_id`, `encounter_id`, `scene_id`; `timestamp`, `sensor_type` (in v0.1 `VISION`), `schema_version`; `features`, `known_mask`.

## 7. Evidenz und Erkennungsschwelle

Jedes Konzept besitzt eine einzige, in sich geschlossene **prädiktive Verteilung** `p_c(x)`. Für stetige Dimensionen wird eine Student-t-Verteilung auf Normal-Inverse-Gamma-Basis verwendet, für binäre Dimensionen Beta-Bernoulli; die Dimensionen gelten als bedingt unabhängig (eine ausdrückliche Annahme).

Die **Evidenz** misst, wie viel besser das Konzept die Beobachtung erklärt als der Hintergrund (Log-Likelihood-Verhältnis):

```text
E(c, x) = Σ_{k ∈ K_x} [ log p_c(x_k) − log p_0(x_k) ]

K_x : in der Beobachtung bekannte Dimensionen
p_c : kanonische prädiktive Verteilung des Konzepts
p_0 : Verteilung von BACKGROUND im Schnappschuss der Anfrage
```

Einfach gesagt beantwortet der Knoten die Frage: *„Passen diese Zahlen deutlich besser zu meinem Mittelwert und meiner Streuung als ein gewöhnliches Bild, das zu keinem Konzept gehört?“*

| Eigenschaft | Erläuterung |
|---|---|
| Pfadunabhängigkeit | Die Evidenz ist gleich, egal auf welchem Weg man das Konzept erreicht |
| Erkennungsschwelle `T_tanı` | Größe und Hinlänglichkeit der Evidenz sind getrennt; die Schwelle wird experimentell kalibriert, null wird nicht als ausreichend angenommen. Im Code `T_recog`, Standard 6,0 nat |
| Schnappschuss | Eine Anfrage läuft auf einem einzigen Schnappschuss von Graph und Modellen; Updates werden erst nach der Anfrage angewandt |

## 8. Nachrichten: nur mit Nachbarn, inhaltsbasiert geroutet

- Nachrichten sind logisch; in v0.1 werden sie in einer **Ereigniswarteschlange** verarbeitet. Die Simulation ist verlustfrei und deterministisch.
- Es wird kein kostenloser, unbegrenzter Kanal angenommen: Der Weg jeder Nachricht ist definiert und **ihre Kosten werden gezählt**. Jede Weiterleitung ist ein Hop.
- `RECOGNIZE` hat **keine Zieladresse** (`destination_id` darf leer sein); geroutet wird nach dem Inhalt.

Kopffelder: `query_id`, `message_id`, `branch_id`, `message_type`, `source_id` (Sammler), `destination_id` (bei Erkennung ggf. `null`), `ttl`, `priority`, `schema_version`, `graph_version`, `payload`.

| Typ (v0.1) | Richtung | Aufgabe |
|---|---|---|
| `RECOGNIZE` | Eltern → Kind | Fordert die eigene Evidenz und die Schranken der Kinder an |
| `REPORT` | Knoten → Sammler | Kennung, Typ, Evidenz, semantische Eltern, obere Schranken der Kind-Einträge |
| `EXPAND` | Sammler → Knoten | Kinder, die auf der nächsten Ebene zu öffnen sind |
| `ALREADY_VISITED` | Knoten → Absender | Kurzantwort auf das zweite Eintreffen derselben Anfrage |
| `EVALUATE` | Sammler → Vorfahr | Fordert die Evidenz eines noch nicht bewerteten semantischen Vorfahren des besten Kandidaten an |
| `CONFIRM` | Sammler → Eigentümer und Vorfahren | Meldet das Lern-Update |
| `PROTOTYPE_UPDATE` | Knoten → Eltern | Veröffentlicht die neue Hülle (wie OSPF-LSA) |
| `NEIGHBOR_HELLO` | Zwischen Nachbarn | Reserviert; in v0.1 nicht verwendet |
| `RECALL_ASSOCIATIONS`, `RECALL_EPISODES` | Vom Konzept | Erinnern von Assoziationen und Episoden |

| Anfragestatus | Bedeutung |
|---|---|
| `COMPLETED` | Alle nicht beschnittenen Zweige wurden geöffnet |
| `PARTIAL_TTL` | Ein nicht beschnittener Zweig konnte wegen abgelaufener TTL nicht geöffnet werden |
| `PARTIAL_BUDGET` | Ein nicht beschnittener Zweig konnte wegen erschöpften Budgets nicht geöffnet werden |
| `NO_MATCH` | Durch Schranken gezeigt, dass kein Konzept die Erkennungsschwelle überschreiten kann („Das erkenne ich nicht“) |

> Eine Suche, die wegen TTL oder Budget endet, ist **keine erfolgreiche Suche.**

## 9. Hülle und sichere obere Schranke

Jeder Knoten veröffentlicht eine Hülle, die die prädiktiven Parameter aller Konzepte seines Teilnetzes **dimensionsweise abdeckt** (bei stetigen Dimensionen ein Parameterkasten, bei binären ein Wahrscheinlichkeitsintervall). Auch Parameter aus Geburts-Priors gehören dazu.

```text
U_u(x) = Σ_{k ∈ K_x} [ sup_{θ ∈ Θ_{u,k}} log p(x_k | θ) − log p_0(x_k) ]

Pflichteigenschaft:   U_u(x) ≥ max_{c ∈ T_u} E(c, x)
(T_u: alle Konzepte im Teilnetz von u)
```

| Regel | Erläuterung |
|---|---|
| Sicherheit zuerst | Eine **lockere, aber sichere** Schranke ist zulässig; eine **enge, aber unsichere** nicht |
| Atomarität | Ein Modell-Update und die nötige Hüllenänderung werden in derselben Version angewandt; mit veralteter Hülle wird keine Exaktheit behauptet |
| Ankündigung | Wächst die Hülle, sendet der Knoten allen Eltern `PROTOTYPE_UPDATE`; diese Nachrichten zählen zu den Kosten |
| Tabellengrenze | Keine Tabelle überschreitet `index_capacity`; bei Überlauf werden Einträge so gruppiert, dass das Gesamtwachstum der Hüllen minimal ist, und unter `INDEX`-Knoten gehängt (R-Baum-artig; quadratische Teilung nach Guttman) |

> **Warum „ohne das richtige Konzept zu verpassen“?** Die obere Schranke ist ein Wert, den kein Konzept im Teilnetz übertreffen kann. Liegt sie unter der Schwelle, kann kein Konzept dieses Zweigs die Schwelle erreichen; den Zweig nicht zu öffnen, ändert das Ergebnis also nicht. Netzwerkentsprechung: Deckt die Routenzusammenfassung das Ziel nicht ab, wird das Paket nicht in diese Richtung geschickt.

## 10. Ablauf der Erkennung und Beschneiden

1. `ENTRY` nimmt die Begegnung entgegen und holt von `BACKGROUND` den Schnappschuss (`log p_0(x_k)` für jede bekannte Dimension und `N`).
2. `ENTRY` eröffnet eine Anfrage und berechnet für jeden Eintrag der Eingangstabelle die obere Schranke; das ist die erste Ebene. Die beste Evidenz `S_best` ist anfangs undefiniert.
3. Auf jeder Ebene: Der Sammler wendet Beschneidungsregel und Budget an; jeder geöffnete Knoten erhält von seinem Elternknoten `RECOGNIZE` (TTL sinkt um eins); hat der Knoten die Anfrage schon erhalten, antwortet er `ALREADY_VISITED`, sonst berechnet er – falls er ein Konzept ist – seine Evidenz sowie die Schranke jedes Tabelleneintrags und schickt `REPORT`; sind alle Berichte der Ebene da, aktualisiert der Sammler `S_best` und meldet die zu öffnenden Kinder per `EXPAND`.
4. Sind keine Zweige mehr offen, wird das Ergebnis ausgewählt.

**Beschneidungsregel:**

```text
Zweig u wird beschnitten  ⇔  U_u(x) < max( T_tanı , S_best − s_min )

S_best : höchste bisher in der gesamten Anfrage berechnete Konzeptevidenz
s_min  : Trennabstand (schützt nahe Rivalen)
```

- Die Regel stellt sicher, dass **jeder Rivale, der dem Gewinner näher als `s_min` kommen könnte, vollständig bewertet wird**. Ausgabe ist nicht die gesamte Rangfolge, sondern **bester Kandidat plus Menge naher Rivalen**.
- Ein veraltetes `S_best` bewirkt nur weniger Beschneidung und gefährdet die Sicherheit nicht.

```mermaid
flowchart TD
    A["Auge: Bild → Merkmalsvektor (64 Zahlen)"] --> B["ENTRY: Anfrage eröffnet, BACKGROUND-Schnappschuss geholt"]
    B --> C["Für jeden Eintrag der Eingangstabelle obere Schranke U aus der Hülle berechnen"]
    C --> D{"U < max(T_tanı, S_best − s_min)?"}
    D -- "Ja" --> E["Zweig beschnitten: kein Konzept im Teilnetz kann die Schwelle erreichen"]
    D -- "Nein" --> F{"TTL oder Budget übrig?"}
    F -- "Nein" --> G["Zweig nicht geöffnet: Anfrage PARTIAL_TTL / PARTIAL_BUDGET"]
    F -- "Ja" --> H["RECOGNIZE: Knoten meldet Evidenz und Kind-Schranken per REPORT"]
    H --> I["Sammler aktualisiert S_best, meldet zu öffnende Kinder per EXPAND"]
    I --> D
    E --> J{"Noch Zweige zu öffnen?"}
    I --> J
    J -- "Nein" --> K{"Beste Evidenz ≥ T_tanı?"}
    K -- "Ja" --> L["Ergebnis: erkanntes Konzept + nahe Rivalen + Pfad"]
    K -- "Nein" --> M["NO_MATCH: 'Das erkenne ich nicht'"]
    L --> N["Schnelles Lernen: Zähler von Eigentümer und Vorfahren aktualisiert"]
    M --> O["Beobachtung in den ENTRY-Pool: Quelle für Kandidatenkonzepte"]
```

| Suchmodus | Bedingung | Erwartung |
|---|---|---|
| Exakt | Unbegrenztes Budget, sichere Hüllen | Derselbe beste Kandidat wie bei der vollständigen Suche |
| Budgetiert | Begrenztes Budget | Geringere Kosten; Verfehlen möglich |

Ein Konzept kann **nur bei partieller Suche** verfehlt werden.

## 11. Ergebnisauswahl und „Das erkenne ich nicht“

1. **Bester Kandidat** (`best_evidence_concept`): Konzept mit der höchsten Evidenz.
2. **Bewertung der Vorfahren:** Für noch nicht bewertete semantische Vorfahren wird die Evidenz per `EVALUATE` angefordert.
3. **Qualifizierte Vorfahren:** solche, deren Evidenz sowohl `T_tanı` als auch `E(b, x) − δ_iniş` übersteigt.
4. **Gemeldetes Konzept** (`reported_concept`): das allgemeinste qualifizierte; bei Gleichstand deterministisch (erst Evidenz, dann Zahl bestätigter Begegnungen, dann kleinere Kennung).
5. **Rivalen:** Konzepte, die weder Vorfahr noch Nachkomme des besten Kandidaten sind und deren Evidenz über `max(T_tanı, E(b, x) − s_min)` liegt.
6. **Kanonischer Eigentümer:** der eine Knoten, dem die Begegnung zugerechnet wird.

Beispiel aus der Spezifikation: Bei `E(A) = 5.00`, `E(B) = 5.06`, `δ_iniş = 0.20` und B als Kind von A ist B der beste Kandidat, gemeldet wird A.

Die Ausgabe enthält `best_evidence_concept`, `reported_concept`, `reported_alternatives`, `canonical_owner`, `evidence_score`, `rivals`, `execution_path`, `valid_semantic_paths`, `status`. Da festgehalten wird, welche Knoten die Anfrage durchlief und wer der nächste Rivale war, lässt sich die Entscheidung wie mit `traceroute` nachverfolgen.

> **„Das erkenne ich nicht“ ist kein Fehler, sondern Teil des Entwurfs.** `NO_MATCH` wird ausgegeben, wenn kein besuchtes Konzept `T_tanı` überschreitet **und** die Schranke jedes nicht geöffneten Zweigs unter `T_tanı` liegt. Das System zwingt die Beobachtung nicht in eine Klasse. Nichtwissen eingestehen zu können ist auch der erste Schritt zum Lernen eines neuen Konzepts: Nicht erkannte Beobachtungen sammeln sich im Pool, aus dem Kandidatenkonzepte entstehen.

## 12. Lernen in zwei Geschwindigkeiten

| | Schnelles Lernen | Strukturelle Konsolidierung |
|---|---|---|
| Wann | Bei jeder Begegnung, nach Abschluss der Anfrage | In einem eigenen Schritt, durch Zähler ausgelöst |
| Was ändert sich | Zähler und Hüllen der betroffenen Knoten | Graphstruktur: Geburt, Verschmelzung, Aufbau von `INDEX`, Beförderung |
| Maß | — | Mittlerer Log-Vorhersagegewinn `G` pro Begegnung |
| Code | [`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py) | [`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py), [`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py), [`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py), [`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py) |

### 12.1 Schnelles Lernen: Drei-Zonen-Regel

| Zone | Bedingung | Update | Wohin die Begegnung geschrieben wird |
|---|---|---|---|
| Stark | Status `COMPLETED`, beste Evidenz über `T_tanı`, kein Rivale | Kanonischer Eigentümer und alle semantischen Vorfahren | In die Stichprobe des Eigentümers |
| Unsicher | Evidenz über `T_tanı`, aber Rivale vorhanden oder Suche partiell | Eigentümer (spezifischster gemeinsamer Vorfahr der Rivalen) und Vorfahren | Zum Eigentümer, markiert als „ungelöst“ |
| Unerklärt | Status `NO_MATCH` | Kein Konzept | In den `ENTRY`-Pool |

- **Einmalzählung:** Jede Begegnung hat genau einen kanonischen Eigentümer; auch im Graphen mit mehreren Eltern wird ein Nachkomme nur einmal gezählt.
- Das Update ist ein **Zähler- und Summen-Update**: keine Rückpropagation, keine Gewichtskorrektur.
- `BACKGROUND` wird mit jeder Begegnung aktualisiert.
- **Grenze:** Eine selbstsichere, aber falsche Erkennung kann ohne externes Feedback keine Regel abfangen.

### 12.2 Strukturelle Konsolidierung: ein einziges Maß

```text
G = (1/N) Σ_t [ log p_getrennt(x_t) − log p_vereint(x_t) ]

G > δ_ayır                 → getrennte Struktur bevorzugt
G < δ_birleş               → vereinte Struktur bevorzugt
δ_birleş ≤ G ≤ δ_ayır      → bestehende Struktur bleibt
```

Gemeinsame Regeln: **Datentrennung** (die Daten, die einen Kandidaten erzeugen, sind von denen getrennt, die ihn prüfen; der Gewinn wird nur auf Begegnungen **nach** der Entstehung gemessen); **Schattenbewertung** (bis zur Aktivierung betritt der Kandidat den Produktionsgraphen nicht und beeinflusst keine Antwort); **atomare Anwendung** (eine Strukturänderung wird nach Prüfung der Invarianten als neue Graphversion in einem Schritt übernommen); **Wartezeit** (nach einer Strukturoperation ist die Gegenoperation an denselben Knoten eine Zeit lang gesperrt).

### 12.3 Wie entsteht ein neues Konzept?

Kurz gesagt: Sammeln sich ähnliche, aber nicht erkannte Beobachtungen, entsteht ein **Kandidatenkonzept**; es wird an neuen Beobachtungen **geprüft** und, wenn es sich bewährt, zu einem **dauerhaften Knoten**.

1. **Pool.** Eine Begegnung, die einem Knoten gehört, kommt in dessen Stichprobe. Begegnungen, die kein Konzept erklärt, gehen in den `ENTRY`-Pool.
2. **Kandidat.** In der Konsolidierung wird der Pool lokal geclustert. Ein Cluster mit mindestens `n_aday` Begegnungen aus mindestens zwei verschiedenen Szenen wird als `CANDIDATE` vorgeschlagen. Sein Geburts-Prior ist die aktuelle Verteilung des Knotens, unter dem er entsteht.
3. **Probezeit.** Auf späteren Begegnungen wird der Mischungsgewinn gemessen:
   ```text
   G = (1/N) Σ_t [ log( π · p_aday(x_t) + (1 − π) · p_kalan(x_t) ) − log p_A(x_t) ]
   ```
4. **Aktivierung.** Bei `N ≥ n_min` und `G > δ_ayır` wird der Kandidat in der nächsten Graphversion als Kind aktiviert; die Zugehörigkeit seiner Begegnungen geht auf ihn über.
5. **Ausmusterung.** Ist das Probefenster abgelaufen, ohne dass die Bedingung erfüllt ist, wird seine Kennung ausgemustert und seine Begegnungen kehren in den Pool zurück.

> **Auch das erste Konzept entsteht so; es wird nicht von Hand angelegt.** Eine Teilung ist kein eigener Mechanismus, sondern mehrere Geburten am selben Knoten.

### 12.4 Weitere Strukturoperationen

| Operation | Kurzbeschreibung |
|---|---|
| **Verschmelzung** | Zwei dauerhaft rivalisierende Konzepte verschmelzen, wenn sie im Erscheinungs- und im Kontextkanal gleichwertig sind; die Kennung mit mehr Begegnungen bleibt, die andere wird `MERGED_INTO` |
| **`INDEX`-Aufbau** | Überschreitet eine Tabelle `index_capacity`, werden Einträge gruppiert; Ziel sind enge Schranken, nicht Bedeutung |
| **`INDEX`-Beförderung** | Teilen die Mitglieder eine gemeinsame, vorhersagbare Struktur, wird der `INDEX` zu einem neuen Konzept befördert |

### 12.5 Benennen im Kameraaufbau

Laut Artikel steigt im Modus, in dem der Nutzer einem Objekt einen Namen gibt, die Genauigkeit im synthetischen Test von 33 % auf 88 %; das Lernen ohne Namen ist noch schwach. Diese Funktion stammt aus den 0.2-Erweiterungen, die auf der Spezifikation 0.1.0 aufsetzen (siehe `docs/reports/v0.2-improvement-proposal.tr.md` und [`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py); mit ausgeschalteten Flags entspricht das Verhalten 0.1.0).

## 13. Invarianten

Die Spezifikation enthält 15 Invarianten; jede entspricht einem automatischen Test in der Simulation ([`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py), `tests/test_invariants.py`). Die für die Architektur wichtigsten:

| Nr. | Invariante |
|---|---|
| INV-2 | Der Erkennungsgraph ist gerichtet und azyklisch |
| INV-3 | Zu jedem aktiven Konzept führt mindestens ein Pfad von `ENTRY` |
| INV-4 | Keine Routing-Tabelle überschreitet `index_capacity` |
| INV-5 | In jedem Schnappschuss gilt `U_u(x) ≥ max E(c, x)` (Hüllensicherheit) |
| INV-9 | Im exakten Modus enthält ein beschnittener Zweig kein Konzept, das dem besten Kandidaten näher als `s_min` ist; `NO_MATCH` nur, wenn durch Schranken gezeigt |
| INV-10 | `CANDIDATE` beeinflusst weder den Produktionsgraphen noch die Erkennungsantwort |
| INV-13 | Kein Knoten führt außerhalb seiner begrenzten lokalen Tabelle ein Konzeptverzeichnis; der Sammler hält nur den Zustand seiner eigenen Anfrage |

Vollständige Liste: [Specification and Invariants](EN-Specification-and-Invariants) (Englisch).

## 14. Parameter

Die Standardwerte stehen in der Klasse `Params` in `src/nra/config.py`. Sie wurden **nur in Entwicklungswelten** gewählt und vor den Tests eingefroren; der Kameraaufbau überschreibt einige davon.

| Parameter (Spezifikation / Code) | Aufgabe | Standard |
|---|---|---|
| `T_tanı` / `T_recog` | Erkennungsschwelle | 6,0 (nat) |
| `s_min` | Trennabstand: Schutz naher Rivalen | 1,5 |
| `δ_iniş` / `delta_descend` | Spezifitätsniveau der Meldung | 1,0 |
| `δ_ayır` / `delta_split` | Annahmeschwelle für eine neue Trennung | 0,05 |
| `κ` / `kappa` | Pseudozähler-Gewicht des Geburts-Priors | 4,0 |
| `n_aday` / `n_candidate` | Mindestzahl Begegnungen für einen Kandidaten | 10 |
| `n_min` | Mindestzahl Prüfbegegnungen für eine Strukturentscheidung | 30 |
| `TTL` / `ttl` | Anfragetiefe | 64 |
| `index_capacity` | Obergrenze der Routing-Tabelle | 8 |
| `reservoir_quota` | Aktive Stichprobe pro Knoten | 64 |
| `candidate_quota` | Gleichzeitig geprüfte Kandidaten | 8 |
| `episode_capacity` | Episodenplätze pro Konzept | 20 |

## 15. Codeübersicht (`src/nra/`)

| Modul | Aufgabe | Spezifikation |
|---|---|---|
| [`graph.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/graph.py) | Knoten (`ConceptNode`, `IndexNode`, `EntryNode`, `Background`), Kantenzähler, Zustand; Knoten verweisen nur über Kennungen aufeinander | §3–4 |
| [`ids.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/ids.py) | Vergabe und Protokoll der Kennungen (`MERGED_INTO`, `RETIRED`, `PROMOTED_TO`) | §3.2 |
| [`schema.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/schema.py) | Merkmalsschema und Begegnungsdatensatz | §2 |
| [`stats.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/stats.py) | Suffiziente Statistiken: Anzahl, Summe, Quadratsumme (ganzzahlige Zähler) | §3.3, §8.2 |
| [`model.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/model.py) | Wahrscheinlichkeitsmodell und Evidenz (Student-t, Beta-Bernoulli, Geburts-Prior) | §5 |
| [`messages.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/messages.py) | Nachrichtenkopf und Kostenzähler | §6 |
| [`envelope.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope.py) | Hülle und Berechnung der sicheren oberen Schranke | §7.2 |
| [`indexing.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/indexing.py) | Routing-Tabellen, Aufbau von `INDEX`, Verbreitung der Hüllen | §7.2, §8.4, §9.4 |
| [`recognition.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recognition.py) | Nachrichtenbasierte Erkennungsanfrage (`run_query`, `recognize`) und vollständige Vergleichssuche (`exhaustive`) | §6–7 |
| [`selection.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/selection.py) | Ergebnisauswahl und Anfragestatus; dieselbe Auswahl gilt für die vollständige Suche | §7.5, §8.2 |
| [`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py) | Schnelles Lernen: Drei-Zonen-Regel, Einmalzählung, Zähler-Updates | §8 |
| [`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py) | Geburt und Teilung: Pool → Kandidat → Probezeit → Aktivierung/Ausmusterung | §9.2 |
| [`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py) | Verschmelzung | §9.3 |
| [`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py) | Beförderung eines `INDEX` zum Konzept | §9.5 |
| [`structure.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/structure.py) | Gemeinsame Helfer für Strukturänderungen | §8–9 |
| [`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py) | Aktive Stichprobe (Reservoir), geschützter Evidenzspeicher, episodisches Gedächtnis | §10, §11.3 |
| [`recall.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recall.py) | Erinnern von Assoziationen und Episoden | §11 |
| [`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py) | Prüfungen der Invarianten | §12 |
| [`config.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/config.py) | Parameter, bestätigte Regeln, Implementierungsentscheidungen, 0.2-Flags | §13, §17 |
| [`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py) | Gesamtsystem: Erkennung + schnelles Lernen + Konsolidierung + Erinnern; Strukturänderungen in einer gestaffelten Kopie | — |
| [`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py) | 0.2-Vorschläge (per Flag aktivierbar) | Entwurf v0.2 |
| [`world.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/world.py), [`harness.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/harness.py), [`experiments.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/experiments.py), [`metrics.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/metrics.py), [`report.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/report.py) | Synthetische Welt, Versuchsaufbau, Experimente, Messungen und Berichtstabellen | §15 |

Ausführlicher Code-Leitfaden: [Code Guide](EN-Code-Guide) (Englisch).

## 16. Gemessener Stand und Grenzen

![Abbildung 10. Durchschnittlich besuchte Knoten pro Anfrage im vorab aufgebauten Netz mit 10.000 Konzepten.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-10-visits.de.png)

*Abbildung 10. Durchschnittlich besuchte Knoten pro Anfrage im vorab aufgebauten Netz mit 10.000 Konzepten (Beschriftungen auf Türkisch).*

| Thema | Stand |
|---|---|
| Korrektheit des Routings | In **allen 6.100 getesteten Anfragen** dasselbe Erkennungsergebnis wie die vollständige Suche |
| Besuchskosten | Im vorab aufgebauten Netz mit 10.000 Konzepten durchschnittlich **642** Knoten pro Anfrage; im Versuchsarm mit engerer Zusammenfassung **131** |
| Lernen mit Namen | Im synthetischen Test **33 % → 88 %** |
| Lernen ohne Namen | Etwa **40 %** (100 Kategorien), **7 %** (1.000 Kategorien): noch schwach |
| Skalierung | Die Besuchszahl wächst nahezu proportional zur Konzeptzahl; das angestrebte sublineare Wachstum ist in der Hauptversion **noch nicht erreicht** |
| Überlegenheit | Dass NRA besser ist als etablierte Verfahren, wurde **nicht gezeigt** |

> **Wichtig**
>
> - „Dezentral“ beschreibt heute **die Architektur, nicht die Hardware**: Die Knoten sind Teile einer Simulation, die auf einem einzigen Rechner in einem einzigen Programm läuft. Dezentral ist die Art der Entscheidungsfindung.
> - Solange die Hülle sicher ist, verpasst das Beschneiden das richtige Konzept nicht; ein Verfehlen ist nur bei budgetierter oder durch TTL abgebrochener partieller Suche möglich.
> - Die meisten Bausteine sind für sich genommen nicht neu; erprobt wird, sie gemeinsam in einer dezentralen Architektur zu betreiben.

Details: [Ergebnisse und Grenzen](DE-Results-and-Limitations).

## Siehe auch

- [Startseite](DE-Home) · [NRA und neuronale Netze](DE-NRA-vs-Neural-Networks) · [Erste Schritte](DE-Getting-Started) · [Ergebnisse und Grenzen](DE-Results-and-Limitations)
- Auf Englisch: [Networking Primer](EN-Networking-Primer) · [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) · [Eye: ResNet and Memory](EN-Vision-Eye-and-Memory) · [Glossary](EN-Glossary)
