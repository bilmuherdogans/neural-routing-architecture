🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · **Deutsch** · [Français](FR-Home) · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# Ergebnisse und Grenzen

Diese Seite fasst die bisher gemessenen Ergebnisse von NRA, ihre Messweise und die Grenzen des Projekts zusammen. Grundlage sind die türkischen Seiten [TR-Sonuclar-ve-Degerlendirme](TR-Sonuclar-ve-Degerlendirme) und [TR-Durum-ve-Sinirliliklar](TR-Durum-ve-Sinirliliklar); ausführlicher auf Englisch: [Results and Evaluation](EN-Results-and-Evaluation) und [Status and Limitations](EN-Status-and-Limitations). Kennungen in eckigen Klammern (z. B. [D-05]) verweisen auf Zeilen im Evidenzregister [`reports/management-review/NRA_EVIDENCE_REGISTER.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/reports/management-review/NRA_EVIDENCE_REGISTER.md).

**Kurzfazit:** Das Routing arbeitet in allen getesteten Anfragen korrekt; Lernen mit Namen bringt einen deutlichen Gewinn; dass NRA besser ist als etablierte Verfahren, wurde jedoch **nicht gezeigt**, und Lernen ohne Namen ist schwach. Die Ergebnisgruppen wurden unter verschiedenen Bedingungen gemessen; ihre Zahlen sollten nicht direkt miteinander verknüpft werden.

---

## 1. Lesehinweise

| Evidenzgruppe | Daten | Wiederholungen | Vertrauen |
|---|---|---|---|
| A. Simulation v0.1 | Synthetische Welten, 16 von Hand definierte Merkmale | 5 Testseeds (2000–2004), beim Lernen 5 bzw. 3 | Hoch |
| B. Vergleich | Dieselben synthetischen Welten | 10 Testseeds (9000–9009), einmalig verwendet | Hoch |
| C. Erweiterungen v0.2 | Synthetische Objektformen, durch ResNet-50 geleitet (48 + 12) | Ein Lauf, eine Stromreihenfolge | Mittel |
| D. Echte Kamera | Am Schreibtisch, ein Nutzer | Jeweils eine Sitzung | Niedrig |

- „Genauigkeit“ bedeutet nicht überall dasselbe. In der synthetischen Welt ordnet die (strenge) „Genauigkeit der wahren Kategorie“ ein Konzept per **Mehrheitszuordnung** einer Kategorie zu (siehe 3.3). Im Bildtest bedeutet Genauigkeit, dass der richtige Name genannt wird.
- Synthetische Ergebnisse lassen sich nicht auf echte Daten verallgemeinern.

## 2. Simulation v0.1

Quelle: `docs/tr/NRA_v0.1_Simulasyon_Raporu.md`; Rohdaten in `results/run_full/`. Spezifikation 0.1.0, Parameter eingefroren; in den Testwelten wurde kein Parameter angepasst.

### 2.1 Exaktheit: dasselbe Ergebnis wie die vollständige Suche [D-01]

Im exakten Modus (unbegrenztes Budget) wurde das Ergebnis von NRA mit einer vollständigen Suche verglichen, die jedes Konzept einzeln prüft.

| Graph | Konzepte | Seeds × Anfragen | Gleichwertig |
|---|---|---|---|
| Aufgebaut (DAG) | 100 | 5 × 300 | 1.500 / 1.500 |
| Aufgebaut | 1.000 | 5 × 300 | 1.500 / 1.500 |
| Aufgebaut | 10.000 | 5 × 300 | 1.500 / 1.500 |
| Gelernt, Welt mit 100 Kategorien | 79–92 | 5 × 200 | 1.000 / 1.000 |
| Gelernt, Welt mit 1.000 Kategorien | 89–145 | 3 × 200 | 600 / 600 |
| **Summe** | | | **6.100 / 6.100** |

### 2.2 Skalierung: Besuche und Hops [D-02]

Exakter Modus, aufgebaute Graphen, Mittel über 5 Seeds:

| Konzepte | Besuche pro Anfrage | Anteil an vollständiger Suche | Hops (ohne Bündelung) | Hops (voll gebündelt) |
|---|---|---|---|---|
| 100 | 8,8 | 8,8 % | 33,9 | 30,7 |
| 1.000 | 72,4 | 7,2 % | 441,7 | 302,3 |
| 10.000 | 642,1 | 6,4 % | 5.819,6 | 2.916,2 |

- Wachstumsexponent der Besuche **α = 0,94 ± 0,07**: etwas besser als die vollständige Suche, aber nahezu linear in der Konzeptzahl.
- Hop-Exponent der Kontrollnachrichten **1,13 ± 0,08** (ohne Bündelung): über linear. Bei voller Bündelung der Weiterleitungen 1,00.
- Mit dem echten Teilnetz-Maximum (Orakelschranke) ergäbe dasselbe Protokoll α ≈ 0,32. Laut Bericht ist der Engpass nicht das Protokoll, sondern die Lockerheit der Kastenhülle.
- **Versuchsarm** (gestückelte funktionale Hülle, bester Zweig zuerst; im 0.2-Entwurf 14.12, Bestätigung ausstehend): Bei 10.000 Konzepten sinken die Besuche von 640 auf **131**, der Exponent von 0,94 auf 0,74. Preis: 16,5-mal mehr Hüllenspeicher pro Eintrag.

![G2/G7 Konzeptzahl und Anfragekosten](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/reports/management-review/grafikler/g2_g7_kavram_sorgu_maliyeti.png)

*G2/G7: aufgebaute Graphen; Quelle `results/run_full/constructed_*.json` (Beschriftungen auf Türkisch).*

### 2.3 Budgetierter Modus

Das Ziel „≥ 95 % Recall@1 bei geringeren Kosten“ wurde **im Produktionsarm nicht erreicht**. Beispiel: Bei 10.000 Konzepten und Budget 128 liegt Recall@1 bei 0,012; das Budget, das 100 % erreicht (32 → 1024, iterativ), ist mit 1.563 Besuchen teurer als der exakte Modus (642).

### 2.4 Inkrementelles Lernen ohne Namen [D-03, D-04]

| Welt | Begegnungen | Gelernte Konzepte | DCR | Genauigkeit (streng) |
|---|---|---|---|---|
| 100 Kategorien (5 Seeds) | 10.000 | 86,4 ± 5,7 | 0,497 | 0,397 ± 0,045 |
| 1.000 Kategorien (3 Seeds) | 40.000 | 124,7 ± 31,0 | 0,305 | 0,070 ± 0,039 |

- Ein aus der wahren Hierarchie **aufgebauter** Graph erreicht in denselben Welten 0,855 (100 Kategorien). Die niedrige Genauigkeit stammt also nicht aus der Suche, sondern aus den gelernten Konzepten.
- DCR ≈ 0,50: Etwa die Hälfte der entstandenen Konzepte wurde für eine Kategorie angelegt, die bereits ein Konzept hatte (Duplikat).
- Bei 1.000 Kategorien blieben 49 % der Begegnungen in der unerklärten Zone.
- In gelernten Graphen entstand nie ein Konzept mit mehreren Eltern [B-15].
- Der Vergleichsbericht nennt für 100 Kategorien 0,424; der Unterschied kommt von der Seed-Menge (Simulation 5 Seeds, Vergleich 10 eigene Testseeds).

### 2.5 Bewahrung alten Wissens [D-07]

Die flexible Genauigkeit früh eingeführter Kategorien fiel mit dem Hinzukommen neuer Kategorien von **0,735 auf 0,523** (3.000 → 12.000 Begegnungen, 3 Seeds). Der Bericht führt das teilweise darauf zurück, dass neue Konzepte den Bereich alter teilen; ob eine dauerhafte Verschlechterung vorliegt, wurde nicht getrennt. Die Behauptung „lernt, ohne Altes zu beschädigen“ wird von diesen Daten **nicht gestützt**.

### 2.6 Assoziation und Lift-Schranke [D-08, B-10]

Die Überdeckung der unteren Konfidenzschranke des Lifts liegt unter den nominalen 95 % (`DIRECT` 0,71, `SUBTREE` 0,86; nur Entwicklungswelten). Der **Nutzen** von Assoziationen und episodischem Gedächtnis wurde nicht gemessen; die Spezifikation definiert dafür kein Kriterium.

Das eigene Urteil des Simulationsberichts: Die Haupthypothese wurde in ihrer starken Form nicht gestützt. Exaktheit und „weniger Besuche“ wurden erreicht; sublineares Wachstum ist schwach, die Koordinationskosten sind ungünstig, das Budgetziel wurde verfehlt.

## 3. Vergleich mit COBWEB/CLASSIT und HNSW

Quelle: `docs/tr/NRA_Karsilastirma_Raporu.md`; Rohzahlen `results/karsilastirma/sinama/ozet.json`; Protokoll `karsilastirma/PROTOKOL.md`.

### 3.1 Protokoll

- **Vergleichsverfahren:** COBWEB/CLASSIT (inkrementelle Konzepthierarchie), HNSW (approximative Nächste-Nachbarn-Suche) und ihre Kombination (HNSW auf COBWEB-Konzepten).
- **Validierung:** Beide Verfahren wurden für diese Arbeit implementiert und vorab mit fertigen Bibliotheken kreuzgeprüft (COBWEB mit `concept_formation` 0.3.9 bei `cutoff = 0` identischer Baum; HNSW auf dem Niveau von faiss 1.16.0).
- **Seeds:** Entwicklung 1000–1003; Test 9000–9009, **erste und einzige Verwendung**. Alle Festlegungen wurden am 16. November 2026 um 16:50:12 eingefroren; danach wurde nichts angepasst und kein Ergebnis nach Ansicht erneut gerechnet.
- **Kein Parameter von NRA wurde angepasst.**
- **Vorab festgelegte Schwellen:** Genauigkeit ± 0,05; Kostenverhältnis 0,80 und 1,25; Wachstumsexponent ± 0,10.
- **Gleiche Bedingungen:** gleiche Begegnungen in gleicher Reihenfolge, gleiche Bewertungsfunktion (jede Hierarchie wird in einen NRA-artigen Graphen übersetzt und mit der NRA-Evidenz bewertet). Zwei Lesarten: **K1** gleiche Konzeptzahl, **K2** gleicher Speicher.

### 3.2 Urteil Lernen [D-04, D-05]

Mittel ± Standardabweichung über 10 Testseeds, strenge Genauigkeit:

| Welt | NRA | COBWEB K1 (gleiche Konzeptzahl) | COBWEB K2 (gleicher Speicher) | Etikettierte Referenz (Mehrheitszuordnung) | Urteil |
|---|---|---|---|---|---|
| 100 Kategorien, 10.000 Begegnungen | **0,424 ± 0,045** (86 Konzepte) | 0,543 ± 0,037 | 0,639 ± 0,031 (1.678 Konzepte) | 0,515 ± 0,036 | **NRA schlechter** |
| 1.000 Kategorien, 40.000 Begegnungen | **0,069 ± 0,016** (122 Konzepte) | 0,115 ± 0,023 | 0,063 ± 0,076 (557 Konzepte) | 0,497 ± 0,018 | **gleich** (siehe Vorbehalt) |

**Das Etikett „gleich“ bei 1.000 Kategorien zeigt keine Gleichwertigkeit:**

- COBWEB in der K2-Einstellung **blieb in 8 von 10 Seeds an der Wurzel hängen**: 39.494–39.928 der 40.000 Begegnungen verblieben an der Wurzel, es entstand kein Baum.
- In der K1-Lesart begrenzen NRAs 122 Konzepte die Genauigkeit auf höchstens 0,122. COBWEB liegt dennoch in 10 von 10 Seeds über NRA (Differenz −0,046 [−0,053; −0,039]); da sie unter der Schwelle blieb, lautet das Etikett „gleich“.
- Der andere eingefrorene COBWEB-Baum erreicht bei gleicher Speichergrenze **0,562 ± 0,024** (nicht urteilsrelevant; nach derselben Schwelle „NRA schlechter“).
- Ein für diesen Maßstab eigens abgestimmtes COBWEB erreicht 0,424 ± 0,136 – keine gleiche Bedingung, da NRA nicht abgestimmt wurde.
- Das Urteil ist als „abhängig von der Bewertungsfunktion“ markiert: COBWEBs eigene Klassifikation ergibt 0,116 ± 0,077.

![G3 Methodenvergleich](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/reports/management-review/grafikler/g3_yontem_karsilastirma.png)

*G3: Quelle `results/karsilastirma/sinama/ozet.json`; Testseeds 9000–9009 (Beschriftungen auf Türkisch).*

### 3.3 Genauigkeitszahlen hängen von der Zuordnungsregel ab

Alle Genauigkeiten wurden mit einer Mehrheitsregel gemessen, die ein Konzept der **häufigsten Kategorie der in seinem Teilnetz verbuchten Begegnungen** zuordnet. Diese Regel beeinflusst die Zahlen erheblich:

- Die etikettenkundige Referenz erreicht auf denselben Daten **0,659 mit Identitätszuordnung**, aber **0,515 mit Mehrheitszuordnung** (100 Kategorien); bei 1.000 Kategorien 0,658 gegenüber 0,497.
- 28 % (100 Kategorien) bzw. 31 % (1.000 Kategorien) der Prüfanfragen stammen aus Kategorien, die im Strom nie vorkommen; sie können in keinem gelernten Graphen als richtig zählen. Die Obergrenze liegt daher bei 0,721 bzw. 0,694.
- Die Regel belohnt Verfahren mit vielen kleinen Knoten: COBWEBs hohe Genauigkeit in K2 kostet 1.678 Konzepte und eine Duplikatrate von 0,96; bei NRA beträgt sie 0,43.
- Eine Zahl wie „NRA ist zu 42 % genau“ sollte nie ohne Nennung der Regel weitergegeben werden.

Bei 100 Kategorien liegt NRA 0,119 unter COBWEB mit gleicher Konzeptzahl; **mindestens 0,119** der niedrigen Genauigkeit gehen also auf die Methode zurück.

### 3.4 Urteil Suchkosten [D-06]

10.000 Konzepte, Punkt 0,95 Recall@1:

| Variante | Score-Berechnungen / Anfrage | Verhältnis zu HNSW (334) [95-%-KI] | Urteil |
|---|---|---|---|
| NRA-Ü (aktueller Entwurf) | 2.765 | 8,28 [7,92; 8,65] | **NRA schlechter** |
| NRA-D (Versuchsarm) | 403 | 1,21 [1,16; 1,26] | Bei Score-Berechnungen gleich; beim Öffnen von Knoten NRA besser (0,27). **Einheitenabhängig** |

- Wachstumsexponent (Score-Berechnungen, 100–10.000 Konzepte): NRA-Ü 0,93, NRA-D 0,57, HNSW 0,33. Beide NRA-Varianten wachsen schneller als HNSW.
- Indexspeicher pro Konzept: NRA-Ü 68, NRA-D 1.112, HNSW 50 Zahlen; NRA-D braucht etwa 22-mal so viel Indexspeicher, um zu HNSW aufzuschließen.
- Das Knotenöffnungs-Ergebnis von NRA-D hängt davon ab, wie HNSW gezählt wird; mit der zweiten HNSW-Einstellung liegt das Verhältnis bei 3,97 (NRA schlechter).
- **Exakter Modus:** NRA liefert garantiert dasselbe Ergebnis wie die vollständige Suche; HNSW ist approximativ. Gemessen am 0,99-Punkt von HNSW betragen die Kosten des exakten Modus: NRA-Ü 2,66 (schlechter), NRA-D 0,56 (besser). Die Garantie selbst floss nicht ins zahlenmäßige Urteil ein.

**Kombination (COBWEB + HNSW):** Bei 100 Kategorien ein Zielkonflikt (NRA um 0,221 bzw. 0,217 weniger genau, aber nur 0,25 bzw. 0,21 der Score-Berechnungen); bei 1.000 Kategorien formal „NRA besser“, doch die Genauigkeit beider Seiten ist sehr niedrig (0,065 und 0,063) und der Baum der Kombination steckt in 8 von 10 Seeds an der Wurzel fest.

**Fazit des Berichts:** NRA war bestehenden Verfahren in der Genauigkeit nicht überlegen und bei großen Konzeptmengen auch nicht bei den Suchkosten. Vorn liegt NRA bei der Garantie des exakten Modus, bei den Anfragekosten um etwa hundert Konzepte sowie mit deutlich weniger und weniger duplizierten Konzepten als COBWEB bei gleichem Speicher. NRA-spezifische Fähigkeiten (Assoziation, episodisches Gedächtnis, verteilter Betrieb) wurden in diesem Vergleich nicht gemessen.

## 4. Erweiterungen v0.2 (P1–P6)

**Messweise:** 48 synthetische Objekte + 12 nicht gelernte neue Objekte; die Bilder liefen durch das ResNet-50-Auge, die Objekte sind erzeugte Formen, keine echten. Die Testmenge stammt aus einem eigenen Katalog und wurde **einmal** verwendet. Gemessen wurde nur NRA (ohne Beispielgedächtnis). Ein Lauf, eine Stromreihenfolge.

| Maß | 0.1.0 | 0.2 (Einstellung des Aufbaus) |
|---|---|---|
| **Lernen mit Namen:** Testgenauigkeit | 0,333 | **0,875** |
| Mit Namen: Anteil „ein Konzept pro Objekt“ | 0,333 | 1,000 |
| Mit Namen: falsches „Ich erkenne“ bei neuem Objekt | 0,889 | 0,861 |
| **Lernen ohne Namen:** Testgenauigkeit | 0,333 | **0,281** |
| Ohne Namen: falsches „Ich erkenne“ bei neuem Objekt | 0,889 | 0,944 |
| Beobachtungszeit, Mittel / Maximum (mit Namen) | 3 ms / 38 ms | 18 ms / 155 ms |

In der Entwicklungsmenge: mit Namen 0,276 → 0,885; ohne Namen 0,276 → 0,234.

![G4 Versionsvergleich](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/reports/management-review/grafikler/g4_surum_karsilastirma.png)

*G4: Quelle `iyilestirme_onerisi/olc_sinama.json`; ein Lauf; 0.1.0 kann keine Namen nutzen, daher entspricht ihr Wert in der Spalte „mit Namen“ dem ohne Namen (Beschriftungen auf Türkisch).*

**So zu lesen:** Der Großteil des Sprungs 0,33 → 0,88 kommt daher, dass eine Information genutzt wird, die 0.1.0 nicht nutzen kann (der Name). Das ist **kein** „besseres Lernen unter gleichen Bedingungen“; unter gleichen Bedingungen (ohne Namen) ist 0.2 etwas schlechter. Das Zurückweisen nicht gelernter Objekte ist in beiden Versionen schwach.

| Punkt | Inhalt | Ergebnis | Im Aufbau |
|---|---|---|---|
| P2 | Name = Signal „dasselbe Ding“ | Bestanden (Anteil ein Konzept 1,00) | an |
| P3 | Schnelles vorläufiges Konzept | Bestanden (Telefonsequenz: erste Erkennung beim 5. Lernvorgang) | an |
| P4 | Kandidatenwarteschlange | Teilweise | an |
| P6 | Starker Hintergrund-Prior | Teilweise: Telefon bestanden; Kriterium für Fehlerkennung neuer Objekte überschritten (0,861) | an |
| P1 | Beispielevidenz innerhalb des Konzepts | Nicht bestanden; schadet ohne Namen | aus |
| P5(a), P5(b) | Dimensionsgewichtung, Eingabebreite | Nicht bestanden | aus |

**Telefonsequenz** (Entwicklungsdaten, eine Aufnahme) [D-13]: nach dem Lernen erkannt 7/24 (0.1.0) → 20/24 (0.2 ohne Namen) → 24/24 (0.2 mit Namen).

**Kandidatenwarteschlange (P4), synthetische Welt** [D-12], nur Entwicklungsseeds: 100 Kategorien Genauigkeit 0,454 → 0,518 (Seed 1000) und 0,406 → 0,480 (Seed 1001); 1.000 Kategorien (ein Seed) unerklärter Anteil 0,613 → 0,057, Konzepte 94 → 259, Genauigkeit 0,055 → 0,178, Laufzeit 141 s → 806 s. Nicht mit Testseeds bestätigt; im Bildtest ohne Namen kein Gewinn (0,333 → 0,333).

**Warum ist die Übereinstimmungsregel aus?** [D-14] Würde `NRA_AGREEMENT_UPGRADE` eingeschaltet, würde „unsicher“ zu „Ich erkenne“ hochgestuft, wenn Beispielgedächtnis und NRA denselben Namen nennen. Richtige Erkennungen stiegen von 0,531 auf 0,870, aber falsches „Ich erkenne“ bei neuen Objekten von **0,028 auf 0,472** – etwa 17-mal mehr. Deshalb wurde die Regel ausgeschaltet ausgeliefert.

## 5. Versuche mit echter Kamera

Alle sind **einzelne Sitzungen eines einzelnen Nutzers**. Sie zeigen eine Richtung, liefern aber kein Urteil. Kamerabilder und Versuchsprotokolle sind private Daten und nicht im Repository.

### 5.1 Erster Versuch mit 12 Objekten (Versuchsmodus, 22. November 2026) [D-11]

Echtes Auge (8766), Einstellung 0.2, Lernen mit Namen; 12 gelernte Objekte, 72 Lernvorgänge; im Test 47 Fragen (35 zu gelernten, 12 zu 6 nicht gelernten Objekten).

| | NRA | Beispielgedächtnis |
|---|---|---|
| Gelernte Objekte, 35 Fragen: richtig erkannt | **32** | 30 |
| Gelernte Objekte: falsches „Ich erkenne“ | 3 | 2 |
| Gelernte Objekte: unsicher | 0 | 3 |
| Nicht gelernte Objekte, 12 Fragen: falsches „Ich erkenne“ | **6** | 4 |
| Nicht gelernte Objekte: unsicher | 0 | 3 |
| Nicht gelernte Objekte: „Ich erkenne das nicht“ (richtiges Verhalten) | 6 | 5 |

![G5 Versuch mit echter Kamera](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/reports/management-review/grafikler/g5_gercek_kamera.png)

*G5: eine Sitzung; mindestens ein Verdacht auf einen Platzierungsfehler; geringe statistische Aussagekraft (Beschriftungen auf Türkisch).*

**Vorbehalte:** eine Sitzung, wenige Fragen; der Nutzer meldete eine fehlerhafte Gruppierung. Deutung: Bei gelernten Objekten liegt NRA gleichauf mit dem Beispielgedächtnis, beim Zurückweisen nicht gelernter Objekte schwächer.

### 5.2 Weitere Beobachtungen mit echter Kamera

| Beobachtung | Zahl | Aufbau |
|---|---|---|
| Erster Live-Versuch: Flasche und Tasse gelernt; der Stift wurde kein verlässliches Konzept | keine Zahl | 0.2 |
| Bei einem nicht gelernten ähnlichen Objekt (Plastikflasche) irrte das Beispielgedächtnis, NRA wies zurück | keine Zahl; nur Sitzungsnotiz, die einzige Beobachtung im Widerspruch zu D-11 [D-15] | 0.2 |
| Lektion nur mit der Hand: 7 von 24 erkannt; nach zusätzlichem Stift 19 | 7/24 → 19/24 | 8765, 0.1.0 |
| Selbstständiges Lernen: derselbe Stift 32-mal gelernt, zwei Konzepte entstanden, 12 erkannt | 12/32 | 8765 |
| Blauer Bereich bedeckte 29–60 % des Bildes; in 26 Vorführungen kein Konzept | 0 Konzepte | 8765 |
| Maskieren des Untergrunds erhöhte die lektionsübergreifende Stifterkennung | 18–20 % → 42–48 % | Echtes Auge, aus kleinen Bildern; nur der blaue Stift ist echt, die anderen Stifte sind eingefärbte Kopien desselben Bildes; Maske nicht in den Aufbau übernommen |

Mit 2.632 Vorführungen aus 47 lokalen Beispielbildern (Fotos und Texturen, **keine** Kamerabilder) erreichte das Acht-Zahlen-Auge bei neuen Vorführungen gelernter Objekte 84–89 %, das echte Auge 98–99 %; „Das erkenne ich nicht“ bei nie gelernten Objekten 59–81 % gegenüber 78 %.

## 6. Welche Behauptung steht wo?

| Behauptung | Stand |
|---|---|
| Exakte Suche liefert dasselbe Ergebnis wie die vollständige Suche | Gestützt (im getesteten Bereich) |
| Exakte Suche besucht weniger Knoten als die vollständige Suche | Gestützt (6–9 %) |
| Besuche wachsen sublinear | Schwach (Exponent 0,94) |
| Kosten der Kontrollnachrichten akzeptabel | Nicht gestützt (Exponent 1,13) |
| Budgetierte Suche liefert 95 % Treffer billiger | Im Produktionsarm nicht gestützt |
| Inkrementelles Lernen bildet sinnvolle Konzepte | Schwach |
| Lernt oder sucht besser als bestehende Verfahren | **Nicht gestützt** |
| Funktioniert gut beim Lernen mit Namen (0.2) | Durch einen Lauf gestützt |
| Weist Unbekanntes zurück | Nicht gestützt |
| Assoziation und episodisches Gedächtnis sind nützlich | Nicht gemessen |
| Läuft verteilt | Nicht gemessen |

## 7. Stand und Grenzen

**Reifegrad: TRL 3** (analytischer und experimenteller Nachweis des Konzepts). Kritische Funktionen sind analytisch und experimentell belegt (Simulation, Vergleich); die Komponenten arbeiten im Labor zusammen, sind aber nicht in einer relevanten Umgebung validiert. Der Kameraaufbau nähert sich für eine einzige, enge Funktion TRL 4. Empfohlenes Zwölf-Monats-Ziel: TRL 5 in einem ausgewählten Anwendungsfeld. Urteil der Managementbewertung: NRA ist heute kein Produktkandidat, sondern eine gut dokumentierte Forschungsarchitektur, die eine begrenzte, mit vorab festgelegten Kriterien versehene Validierungsinvestition verdient; für eine größere Investition fehlt vergleichende Evidenz.

Was funktioniert: korrektes Routing (6.100/6.100); fünfzehn Invarianten werden vor jeder Strukturänderung geprüft (in den untersuchten Läufen null abgelehnte Änderungen); Reproduzierbarkeit (Seeds, deterministisch); Lernen mit Namen (0,333 → 0,875, ein Lauf); ein vom Sensor unabhängiger Kern (Wechsel von acht Merkmalen zu ResNet-50 ohne Kernänderung); abwärtskompatible Erweiterung (mit ausgeschalteten 0.2-Flags bestehen die 95 Tests von 0.1.0 unverändert). Getestet: 107 Kerntests und 9 Kameratests.

| Einschränkung | Was gemessen wurde |
|---|---|
| **Lernen ohne Namen schwach** | Synthetisch 0,40–0,42 bei 100 und 0,07 bei 1.000 Kategorien; Bildtest ohne Namen 0,333 (0.1.0) bzw. 0,281 (0.2) |
| **Keine Überlegenheit gegenüber etablierten Verfahren** | 100 Kategorien: COBWEB 0,543/0,639, NRA 0,424; 10.000 Konzepte: NRA 2.765, HNSW 334 Score-Berechnungen |
| **Skalierung offen** | Besuchsexponent 0,94 (nahezu linear); Hop-Exponent 1,13 (über linear); Budgetziel verfehlt |
| **Zurückweisen von Unbekanntem schwach** | Synthetisch falsches „Ich erkenne“ 0,86–0,94; echte Kamera 6 von 12 Fragen |
| **Bewahrung alten Wissens nicht belegt** | Flexible Genauigkeit früher Kategorien 0,74 → 0,52 |
| **Kennzeichnende Fähigkeiten nicht gemessen** | Nutzen von Assoziation und episodischem Gedächtnis, verteilter Betrieb, Robustheit gegen Nachrichtenverlust |
| **Nicht im Feld erprobt** | Evidenz aus Simulationen und dem Schreibtisch-Kameraaufbau; echte Kamera nur eine Sitzung |
| **Keine Literaturrecherche** | Die Originalitätsbewertung beruht auf Allgemeinwissen |
| **Nicht verteilt** | „Dezentral“ ist die Entscheidungsweise der Architektur; die Simulation läuft in einem Prozess und schreibt in eine Datei |
| **In der Kamera antwortet nicht NRA** | Auf 8766 stammt die Hauptantwort aus dem Beispielgedächtnis |

**Grenze der Unabhängigkeit:** Die 0.2-Erweiterungen und ihre Messungen wurden mit **demselben Assistenten am selben Tag** (22. November 2026) entworfen, umgesetzt und gemessen, der auch den Managementbericht erstellte [B-16]. Abnahmekriterien wurden vor den Läufen festgelegt und die Testmenge einmal verwendet; eine unabhängige Bewertung ist das dennoch nicht. Zudem: 0.2-Bildergebnisse sind ein Lauf; Entwicklungs- und Testmenge stammen aus demselben Generator; der synthetische Gewinn der Kandidatenwarteschlange wurde nur auf Entwicklungsseeds gemessen; das Kameraergebnis ist eine Sitzung mit Verdacht auf Platzierungsfehler.

**Technische Lücken:** Zustandsdateien im `pickle`-Format (keine fremden Dateien laden); keine Abdeckungsmessung und keine Performance-Regressionstests; keine automatischen Tests für das JavaScript der Kameraseite; pro Strukturänderung eine vollständige Zustandskopie (skaliert nicht); in der 0.2-Einstellung stieg die Beobachtungszeit von 3 ms auf 18 ms und der Lauf mit tausend Kategorien von 141 s auf 806 s.

## 8. Offene Fragen

1. **Gibt es einen Gewinn gegenüber einfachen Vergleichsverfahren?** Bringt die Struktur gegenüber einfachen Methoden auf einem eingefrorenen Auge (etwa Nächster-Nachbar) einen messbaren Vorteil?
2. **Lässt sich die Skalierung sublinear halten?** Bleiben die Routing-Kosten bei wachsender Konzeptzahl sublinear?
3. **Wird Lernen ohne Namen brauchbar?**

Die Managementbewertung ergänzt: Bringen Assoziation und episodisches Gedächtnis einen messbaren Nutzen, und lässt sich das Zurückweisen von Unbekanntem verbessern?

## 9. Nächste Schritte: eine Validierungsphase mit Toren

Empfohlen wird keine Produktinvestition, sondern eine **dreimonatige wissenschaftliche Validierungsphase mit Entscheidungstoren** (Phase A), deren Erfolgs- und Abbruchkriterien vorab festgelegt werden.

| Arbeitspaket | Erfolgskriterium |
|---|---|
| A0. Versionsverwaltung, Backup, Tests mit einem Befehl | Repository und automatische Tests |
| A1. Unabhängige Bestätigung der 0.2-Ergebnisse (Reserve-Testseeds 9100–9109, Bildtest mit mehreren Seeds) | Gewinn der Kandidatenwarteschlange über der Schwelle in 10 Testseeds |
| A2. Aufgabe und Maß für Assoziation und episodisches Gedächtnis; Vergleich mit einfacher Basislinie | Basislinie in mindestens einem vorab festgelegten Maß übertreffen |
| A3. Zurückweisen von Unbekanntem | Fehlerkennung bei ähnlichen Fremden auf das Niveau des Beispielgedächtnisses senken |
| A4. Wiederholte Versuche mit echter Kamera | Mindestens 5 Sitzungen; Ergebnis mit Konfidenzintervall |
| A5. Literaturrecherche und Positionierung | Schriftliche Originalitätsbewertung |

- **Entscheidungspunkt (Monat 3):** Gibt es in A2 oder A3 einen Vorteil gegenüber einer Basislinie?
- **Abbruchkriterium:** Schlägt NRA in keiner Aufgabe eine einfache Basislinie (Beispielgedächtnis, COBWEB oder Vektorsuche), wird das Produktziel aufgegeben; das Projekt läuft als akademische Veröffentlichung oder offener Forschungscode weiter.

Weitere Phasen und Beitragsmöglichkeiten: [Roadmap and Contributing](EN-Roadmap-and-Contributing) (Englisch). Experimente nachstellen: [Reproducing Experiments](EN-Reproducing-Experiments) (Englisch).

## Siehe auch

- [Startseite](DE-Home) · [Architektur](DE-Architecture) · [NRA und neuronale Netze](DE-NRA-vs-Neural-Networks) · [Erste Schritte](DE-Getting-Started)
- Auf Englisch: [Results and Evaluation](EN-Results-and-Evaluation) · [Status and Limitations](EN-Status-and-Limitations) · [Specification and Invariants](EN-Specification-and-Invariants) · [FAQ](EN-FAQ)
