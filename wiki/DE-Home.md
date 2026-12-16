🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · **Deutsch** · [Français](FR-Home) · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# NRA – Neural Routing Architecture (deutsches Wiki)

NRA (Neural Routing Architecture, „neuronale Routing-Architektur“) ist ein Forschungsprototyp, der die dezentrale Routing-Logik von Computernetzen auf das Lernen überträgt. Jedes Konzept ist ein Knoten mit eigener Identität. Knoten kommunizieren nur mit ihren Nachbarn und veröffentlichen Zusammenfassungen in Form sicherer oberer Schranken (Hüllen, engl. *envelopes*). Eine Beobachtung wird Hop für Hop zu dem Konzept geleitet, zu dem sie gehört; gibt es kein passendes Konzept, antwortet das System **„Das erkenne ich nicht“**. Dieses Wiki beschreibt Konzepte, Code, Experimente und den aktuellen Stand des Projekts.

> **Stand:** Forschungsprototyp (TRL 3). Das Routing liefert in den Tests dasselbe Ergebnis wie eine vollständige Suche. Ein Vorteil gegenüber etablierten Verfahren wurde **nicht nachgewiesen**. Details: [Ergebnisse und Grenzen](DE-Results-and-Limitations).

## Kernideen

- **Konzept = Knoten.** Jedes gelernte Konzept ist ein eigener Knoten mit einer festen, bedeutungsfreien Kennung. Es gibt keine zentrale Konzepttabelle.
- **Nur Nachbarn reden miteinander.** Eine Erkennungsanfrage hat keine Zieladresse; sie wird anhand ihres Inhalts weitergeleitet.
- **Hüllen und sichere obere Schranken.** Jeder Knoten veröffentlicht eine Schranke für die höchste Punktzahl, die irgendein Konzept unter ihm erreichen könnte. Liegt sie unter der Erkennungsschwelle, wird der Zweig nicht geöffnet – ohne Risiko, das richtige Konzept zu verpassen.
- **„Das erkenne ich nicht“ ist Teil des Entwurfs.** Unbekannte Beobachtungen werden nicht in eine Klasse gezwungen, sondern sammeln sich als Rohmaterial für neue Konzepte.
- **Lernen in zwei Geschwindigkeiten.** Jede Begegnung aktualisiert sofort lokale Zähler; strukturelle Änderungen (z. B. die Geburt eines neuen Konzepts) werden getrennt geprüft. Das System wird nie als Ganzes neu trainiert.

## Wo anfangen?

| Ihr Ziel | Lesen Sie |
|---|---|
| Die Idee verstehen | [Netzwerk-Grundlagen](EN-Networking-Primer) (Englisch) → [Gehirn-und-Routing-Analogie](EN-Brain-and-Routing-Analogy) (Englisch) → [Architektur](DE-Architecture) |
| Den Unterschied zu neuronalen Netzen sehen | [NRA und neuronale Netze](DE-NRA-vs-Neural-Networks) |
| Mit einer Kamera ausprobieren | [Erste Schritte](DE-Getting-Started) |
| Ergebnisse bewerten | [Ergebnisse und Grenzen](DE-Results-and-Limitations) |
| Den Code studieren | [Code Guide](EN-Code-Guide) → [Specification and Invariants](EN-Specification-and-Invariants) (beide Englisch) |
| Beitragen | [Roadmap and Contributing](EN-Roadmap-and-Contributing) (Englisch) |

## NRA auf einen Blick

![Im Netz bestimmt die Adresse das Ziel, im Geist der Inhalt](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-05-network-and-mind.de.png)

*Im Netz bestimmt die Adresse das Ziel, im Geist der Inhalt (Abbildungsbeschriftungen auf Türkisch).*

| Computernetz | NRA |
|---|---|
| Router | Konzeptknoten |
| Routenzusammenfassung | Hülle (sichere obere Schranke) |
| OSPF-LSA | Ankündigung der Zusammenfassung an den Elternknoten |
| TTL | Tiefenbegrenzung |
| ICMP „Ziel nicht erreichbar“ | „Das erkenne ich nicht“ |
| `traceroute` | Entscheidungspfad |

## Ehrliche Bestandsaufnahme

| Thema | Stand |
|---|---|
| Reifegrad | Forschungsprototyp, **TRL 3**; kein Produkt |
| Korrektheit des Routings | In **allen 6.100 getesteten Anfragen** dasselbe Erkennungsergebnis wie die vollständige Suche |
| Besuchskosten | Im vorab aufgebauten Graphen mit 10.000 Konzepten durchschnittlich **642** besuchte Knoten pro Anfrage (6,4 % der vollständigen Suche); im Versuchsarm mit engerer Zusammenfassung **131** |
| Lernen mit Namen | Im synthetischen Test steigt die Genauigkeit von **33 % auf 88 %** (einzelner Lauf) |
| Lernen ohne Namen | Schwach: etwa **40 %** bei 100 Kategorien, etwa **7 %** bei 1.000 Kategorien |
| Vergleich mit COBWEB/HNSW | NRA war **nicht nachweislich besser** als diese etablierten Verfahren |
| Skalierung | Offen: Die Zahl der Besuche wächst nahezu linear mit der Zahl der Konzepte; das angestrebte sublineare Wachstum ist in der Hauptversion noch nicht erreicht |

## Seiten auf Deutsch

1. [Architektur](DE-Architecture): Knoten, Hüllen, Erkennung, Lernen in zwei Geschwindigkeiten, Kandidatenkonzepte
2. [NRA und neuronale Netze](DE-NRA-vs-Neural-Networks): wo das Wissen liegt, wie gelernt wird, Nachvollziehbarkeit; das ResNet-50-„Auge“
3. [Erste Schritte](DE-Getting-Started): Installation, Tests, Kameraaufbau, erstes Anlernen
4. [Ergebnisse und Grenzen](DE-Results-and-Limitations): Messergebnisse, Vergleiche, Einschränkungen, offene Fragen

## Weitere Seiten (auf Englisch)

[Networking Primer](EN-Networking-Primer) · [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) · [Eye: ResNet and Memory](EN-Vision-Eye-and-Memory) · [Use Cases](EN-Use-Cases) · [Installation and Testing](EN-Installation-and-Testing) · [Webcam Demo Guide](EN-Webcam-Demo-Guide) · [Code Guide](EN-Code-Guide) · [Reproducing Experiments](EN-Reproducing-Experiments) · [Specification and Invariants](EN-Specification-and-Invariants) · [Results and Evaluation](EN-Results-and-Evaluation) · [Status and Limitations](EN-Status-and-Limitations) · [Roadmap and Contributing](EN-Roadmap-and-Contributing) · [Glossary](EN-Glossary) · [FAQ](EN-FAQ) · [References](EN-References)

Die maßgebliche, vollständigste Fassung des Wikis ist die [türkische](TR-Ana-Sayfa).

## Artikel

Die Konzeptseiten dieses Wikis beruhen auf dem [auf Celsus Hub veröffentlichten Artikel](https://celsushub.com/tr/blog/tr-1d5790c1-93f1-408f-a990-7ce17c220a7c) (auf Türkisch): *„Bilgisayar Ağlarının Yönlendirme Mantığıyla Öğrenme: Sinirsel Yönlendirme Mimarisi (NRA)“* (Lernen mit der Routing-Logik von Computernetzen: Neural Routing Architecture).

## Lizenz

Der Code steht unter der [PolyForm Noncommercial 1.0.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE), die Dokumentation unter [CC BY-NC-SA 4.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE-docs). Eine kommerzielle Nutzung ist nicht gestattet.
