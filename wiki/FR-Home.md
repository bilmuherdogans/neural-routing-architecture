🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · **Français** · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# NRA – Neural Routing Architecture (wiki en français)

NRA (Neural Routing Architecture, « architecture de routage neuronal ») est un prototype de recherche qui transpose à l’apprentissage la logique de routage décentralisée des réseaux informatiques. Chaque concept est un nœud doté d’une identité. Les nœuds ne communiquent qu’avec leurs voisins et publient des résumés sous forme de bornes supérieures sûres (des enveloppes, *envelopes*). Une observation est acheminée saut par saut vers le concept auquel elle appartient ; s’il n’existe aucun concept adéquat, le système répond **« Je ne reconnais pas cela »**. Ce wiki documente les concepts, le code, les expériences et l’état actuel du projet.

> **État :** prototype de recherche (TRL 3). Lors des tests, le routage donne le même résultat qu’une recherche exhaustive. Aucun avantage sur les méthodes établies n’a été **démontré**. Détails : [Résultats et limites](FR-Results-and-Limitations).

## Idées clés

- **Concept = nœud.** Chaque concept appris est un nœud distinct, avec un identifiant fixe et sans signification. Il n’existe aucune table centrale des concepts.
- **Seuls les voisins se parlent.** Une requête de reconnaissance n’a pas d’adresse de destination ; elle est acheminée selon son contenu.
- **Enveloppes et bornes supérieures sûres.** Chaque nœud publie une borne du score le plus élevé que pourrait atteindre un concept situé sous lui. Si cette borne est inférieure au seuil de reconnaissance, la branche n’est pas ouverte – sans risque de manquer le bon concept.
- **« Je ne reconnais pas cela » fait partie de la conception.** Les observations inconnues ne sont pas forcées dans une classe ; elles s’accumulent et servent de matière première à de nouveaux concepts.
- **Apprentissage à deux vitesses.** Chaque rencontre met immédiatement à jour des compteurs locaux ; les changements structurels (par exemple la naissance d’un nouveau concept) sont évalués séparément. Le système n’est jamais réentraîné dans son ensemble.

## Par où commencer ?

| Votre objectif | À lire |
|---|---|
| Comprendre l’idée | [Notions de réseau](EN-Networking-Primer) (en anglais) → [Analogie cerveau-routage](EN-Brain-and-Routing-Analogy) (en anglais) → [Architecture](FR-Architecture) |
| Voir la différence avec les réseaux de neurones | [NRA et réseaux de neurones](FR-NRA-vs-Neural-Networks) |
| Essayer avec une caméra | [Prise en main](FR-Getting-Started) |
| Évaluer les résultats | [Résultats et limites](FR-Results-and-Limitations) |
| Étudier le code | [Code Guide](EN-Code-Guide) → [Specification and Invariants](EN-Specification-and-Invariants) (en anglais) |
| Contribuer | [Roadmap and Contributing](EN-Roadmap-and-Contributing) (en anglais) |

## NRA en un coup d’œil

![Dans un réseau, l’adresse détermine la destination ; dans l’esprit, c’est le contenu](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-05-network-and-mind.fr.png)

*Dans un réseau, l’adresse détermine la destination ; dans l’esprit, c’est le contenu (légendes de la figure en turc).*

| Réseau informatique | NRA |
|---|---|
| Routeur | Nœud de concept |
| Résumé de routes | Enveloppe (borne supérieure sûre) |
| LSA OSPF | Annonce du résumé au parent |
| TTL | Limite de profondeur |
| ICMP « destination inaccessible » | « Je ne reconnais pas cela » |
| `traceroute` | Trace de la décision |

## Bilan honnête

| Sujet | État |
|---|---|
| Maturité | Prototype de recherche, **TRL 3** ; pas un produit |
| Exactitude du routage | Sur **la totalité des 6 100 requêtes testées**, même résultat de reconnaissance que la recherche exhaustive |
| Coût en visites | Dans un graphe préconstruit de 10 000 concepts, **642** nœuds visités en moyenne par requête (6,4 % de la recherche exhaustive) ; **131** dans le bras expérimental à résumé plus serré |
| Apprentissage avec nom | Sur le test synthétique, l’exactitude passe de **33 % à 88 %** (une seule exécution) |
| Apprentissage sans nom | Faible : environ **40 %** avec 100 catégories, environ **7 %** avec 1 000 catégories |
| Comparaison avec COBWEB/HNSW | NRA ne s’est **pas montré meilleur** que ces méthodes établies |
| Passage à l’échelle | Question ouverte : le nombre de visites croît presque linéairement avec le nombre de concepts ; la croissance sous-linéaire visée n’est pas encore atteinte dans la version principale |

## Pages en français

1. [Architecture](FR-Architecture) : nœuds, enveloppes, reconnaissance, apprentissage à deux vitesses, concepts candidats
2. [NRA et réseaux de neurones](FR-NRA-vs-Neural-Networks) : où réside le savoir, comment on apprend, traçabilité ; l’« œil » ResNet-50
3. [Prise en main](FR-Getting-Started) : installation, tests, dispositif caméra, premier apprentissage
4. [Résultats et limites](FR-Results-and-Limitations) : résultats mesurés, comparaisons, limites, questions ouvertes

## Autres pages (en anglais)

[Networking Primer](EN-Networking-Primer) · [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) · [Eye: ResNet and Memory](EN-Vision-Eye-and-Memory) · [Use Cases](EN-Use-Cases) · [Installation and Testing](EN-Installation-and-Testing) · [Webcam Demo Guide](EN-Webcam-Demo-Guide) · [Code Guide](EN-Code-Guide) · [Reproducing Experiments](EN-Reproducing-Experiments) · [Specification and Invariants](EN-Specification-and-Invariants) · [Results and Evaluation](EN-Results-and-Evaluation) · [Status and Limitations](EN-Status-and-Limitations) · [Roadmap and Contributing](EN-Roadmap-and-Contributing) · [Glossary](EN-Glossary) · [FAQ](EN-FAQ) · [References](EN-References)

La version de référence, la plus complète, est le [wiki en turc](TR-Ana-Sayfa).

## Article

Les pages conceptuelles de ce wiki sont issues de l’[article publié sur Celsus Hub](https://celsushub.com/tr/blog/tr-1d5790c1-93f1-408f-a990-7ce17c220a7c) (en turc) : *« Bilgisayar Ağlarının Yönlendirme Mantığıyla Öğrenme: Sinirsel Yönlendirme Mimarisi (NRA) »* (Apprendre avec la logique de routage des réseaux informatiques : Neural Routing Architecture).

## Licence

Le code est publié sous licence [PolyForm Noncommercial 1.0.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE) et la documentation sous [CC BY-NC-SA 4.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE-docs). Toute utilisation commerciale est interdite.
