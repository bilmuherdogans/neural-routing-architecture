🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · **Français** · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# Résultats et limites

Cette page rassemble les résultats mesurés à ce jour pour NRA, la manière dont ils ont été obtenus et les limites du projet. Elle s’appuie sur les pages turques [TR-Sonuclar-ve-Degerlendirme](TR-Sonuclar-ve-Degerlendirme) et [TR-Durum-ve-Sinirliliklar](TR-Durum-ve-Sinirliliklar) ; versions plus détaillées en anglais : [Results and Evaluation](EN-Results-and-Evaluation) et [Status and Limitations](EN-Status-and-Limitations). Les identifiants entre crochets (par exemple [D-05]) renvoient aux lignes du registre des preuves [`reports/management-review/NRA_EVIDENCE_REGISTER.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/reports/management-review/NRA_EVIDENCE_REGISTER.md).

**En bref :** le routage fonctionne correctement sur toutes les requêtes testées ; l’apprentissage avec nom apporte un gain net ; mais la supériorité de NRA sur les méthodes établies **n’a pas été démontrée**, et l’apprentissage sans nom reste faible. Les groupes de résultats ont été mesurés dans des conditions différentes ; ne reliez pas directement leurs chiffres entre eux.

---

## 1. Règles de lecture

| Groupe de preuves | Données | Répétitions | Confiance |
|---|---|---|---|
| A. Simulation v0.1 | Mondes synthétiques, 16 caractéristiques définies à la main | 5 graines de test (2000–2004), 5 et 3 pour l’apprentissage | Élevée |
| B. Comparaison | Mêmes mondes synthétiques | 10 graines de test (9000–9009), usage unique | Élevée |
| C. Extensions v0.2 | Formes d’objets synthétiques passées par ResNet-50 (48 + 12) | Une exécution, un seul ordre de flux | Moyenne |
| D. Caméra réelle | Sur un bureau, un seul utilisateur | Une session chacune | Faible |

- « Exactitude » ne désigne pas partout la même chose. Dans le monde synthétique, l’« exactitude de catégorie réelle » (stricte) associe un concept à une catégorie selon une **règle de majorité** (voir 3.3). Au test d’images, l’exactitude signifie que le bon nom est donné.
- Les résultats synthétiques ne se généralisent pas aux données réelles.

## 2. Simulation v0.1

Source : `docs/tr/NRA_v0.1_Simulasyon_Raporu.md` ; sorties brutes dans `results/run_full/`. Spécification 0.1.0, paramètres gelés ; aucun paramètre n’a été ajusté sur les mondes de test.

### 2.1 Exactitude : même résultat que la recherche exhaustive [D-01]

En régime exact (budget illimité), le résultat de NRA a été comparé à une recherche exhaustive qui examine chaque concept un à un.

| Graphe | Concepts | Graines × requêtes | Équivalents |
|---|---|---|---|
| Construit (DAG) | 100 | 5 × 300 | 1 500 / 1 500 |
| Construit | 1 000 | 5 × 300 | 1 500 / 1 500 |
| Construit | 10 000 | 5 × 300 | 1 500 / 1 500 |
| Appris, monde à 100 catégories | 79–92 | 5 × 200 | 1 000 / 1 000 |
| Appris, monde à 1 000 catégories | 89–145 | 3 × 200 | 600 / 600 |
| **Total** | | | **6 100 / 6 100** |

### 2.2 Passage à l’échelle : visites et sauts [D-02]

Régime exact, graphes construits, moyenne sur 5 graines :

| Concepts | Visites par requête | Part de la recherche exhaustive | Sauts (sans regroupement) | Sauts (regroupement complet) |
|---|---|---|---|---|
| 100 | 8,8 | 8,8 % | 33,9 | 30,7 |
| 1 000 | 72,4 | 7,2 % | 441,7 | 302,3 |
| 10 000 | 642,1 | 6,4 % | 5 819,6 | 2 916,2 |

- Exposant de croissance des visites **α = 0,94 ± 0,07** : un peu mieux que la recherche exhaustive, mais presque linéaire en nombre de concepts.
- Exposant des sauts des messages de contrôle **1,13 ± 0,08** (sans regroupement) : au-dessus du linéaire. Avec regroupement complet des relais, 1,00.
- Avec le vrai maximum du sous-réseau (borne oracle), le même protocole donnerait α ≈ 0,32. Selon le rapport, le goulot d’étranglement n’est pas le protocole mais le manque de finesse de l’enveloppe en boîte.
- **Bras expérimental** (enveloppe fonctionnelle par morceaux, meilleure branche d’abord ; 14.12 dans le brouillon 0.2, en attente d’approbation) : à 10 000 concepts, les visites passent de 640 à **131** et l’exposant de 0,94 à 0,74. Contrepartie : 16,5 fois plus de mémoire d’enveloppe par entrée.

![G2/G7 Nombre de concepts et coût des requêtes](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/reports/management-review/grafikler/g2_g7_kavram_sorgu_maliyeti.png)

*G2/G7 : graphes construits ; source `results/run_full/constructed_*.json` (légendes en turc).*

### 2.3 Régime budgété

L’objectif « ≥ 95 % de Recall@1 pour un coût moindre » **n’a pas été atteint dans le bras de production**. Exemple : à 10 000 concepts et budget 128, Recall@1 vaut 0,012 ; le budget qui atteint 100 % (32 → 1024, itératif) coûte 1 563 visites, plus que le régime exact (642).

### 2.4 Apprentissage incrémental sans nom [D-03, D-04]

| Monde | Rencontres | Concepts appris | DCR | Exactitude (stricte) |
|---|---|---|---|---|
| 100 catégories (5 graines) | 10 000 | 86,4 ± 5,7 | 0,497 | 0,397 ± 0,045 |
| 1 000 catégories (3 graines) | 40 000 | 124,7 ± 31,0 | 0,305 | 0,070 ± 0,039 |

- Un graphe **construit** à partir de la vraie hiérarchie atteint 0,855 dans les mêmes mondes (100 catégories). La faible exactitude ne vient donc pas de la recherche, mais des concepts appris.
- DCR ≈ 0,50 : environ la moitié des concepts nés l’ont été pour une catégorie qui avait déjà un concept (doublon).
- À 1 000 catégories, 49 % des rencontres sont restées dans la zone inexpliquée.
- Aucun concept à parents multiples ne s’est formé dans les graphes appris [B-15].
- Le rapport de comparaison donne 0,424 pour 100 catégories ; l’écart tient à l’ensemble de graines (simulation : 5 graines ; comparaison : 10 graines de test distinctes).

### 2.5 Préservation des connaissances anciennes [D-07]

L’exactitude souple des catégories introduites tôt est passée de **0,735 à 0,523** à mesure que de nouvelles catégories arrivaient (3 000 → 12 000 rencontres, 3 graines). Le rapport en attribue une partie au fait que les nouveaux concepts partagent la région des anciens ; la présence d’une dégradation durable n’a pas été isolée. L’affirmation « apprend sans abîmer l’ancien » **n’est pas étayée** par ces données.

### 2.6 Association et borne du lift [D-08, B-10]

La couverture de la borne inférieure de confiance du lift est inférieure aux 95 % nominaux (`DIRECT` 0,71, `SUBTREE` 0,86 ; mondes de développement uniquement). L’**utilité** de l’association et de la mémoire épisodique n’a pas été mesurée ; la spécification ne définit aucun critère pour cela.

Verdict du rapport de simulation lui-même : l’hypothèse principale n’a pas été confirmée sous sa forme forte. L’exactitude et le « moins de visites » ont été obtenus ; la croissance sous-linéaire est faible, le coût de coordination défavorable, l’objectif budgété non atteint.

## 3. Comparaison avec COBWEB/CLASSIT et HNSW

Source : `docs/tr/NRA_Karsilastirma_Raporu.md` ; chiffres bruts `results/karsilastirma/sinama/ozet.json` ; protocole `karsilastirma/PROTOKOL.md`.

### 3.1 Protocole

- **Références :** COBWEB/CLASSIT (hiérarchie de concepts incrémentale), HNSW (recherche approximative des plus proches voisins) et leur combinaison (HNSW sur les concepts de COBWEB).
- **Validation :** les deux références ont été écrites pour ce travail et vérifiées en amont contre des bibliothèques existantes (COBWEB : arbre identique à `concept_formation` 0.3.9 avec `cutoff = 0` ; HNSW : même niveau que faiss 1.16.0).
- **Graines :** développement 1000–1003 ; test 9000–9009, **première et unique utilisation**. Tous les choix ont été gelés le 16 novembre 2026 à 16:50:12 ; aucun réglage n’a été modifié ensuite et aucun résultat n’a été relancé après consultation.
- **Aucun paramètre de NRA n’a été ajusté.**
- **Seuils fixés à l’avance :** exactitude ± 0,05 ; rapport de coût 0,80 et 1,25 ; exposant de croissance ± 0,10.
- **Conditions égales :** mêmes rencontres dans le même ordre, même fonction de score (chaque hiérarchie est convertie en graphe de type NRA et notée avec la preuve de NRA). Deux lectures : **K1** nombre égal de concepts, **K2** mémoire égale.

### 3.2 Verdict sur l’apprentissage [D-04, D-05]

Moyenne ± écart-type sur 10 graines de test ; exactitude stricte.

| Monde | NRA | COBWEB K1 (concepts égaux) | COBWEB K2 (mémoire égale) | Référence étiquetée (règle de majorité) | Verdict du protocole |
|---|---|---|---|---|---|
| 100 catégories, 10 000 rencontres | **0,424 ± 0,045** (86 concepts) | 0,543 ± 0,037 | 0,639 ± 0,031 (1 678 concepts) | 0,515 ± 0,036 | **NRA moins bon** |
| 1 000 catégories, 40 000 rencontres | **0,069 ± 0,016** (122 concepts) | 0,115 ± 0,023 | 0,063 ± 0,076 (557 concepts) | 0,497 ± 0,018 | **égal** (voir réserve) |

**L’étiquette « égal » à 1 000 catégories n’établit pas d’équivalence :**

- COBWEB en réglage K2 **est resté bloqué à la racine pour 8 graines sur 10** : 39 494 à 39 928 des 40 000 rencontres sont restées à la racine, aucun arbre ne s’est construit.
- En lecture K1, les 122 concepts de NRA plafonnent l’exactitude à 0,122. COBWEB reste au-dessus de NRA pour 10 graines sur 10 (écart −0,046 [−0,053 ; −0,039]) ; l’écart étant sous le seuil, l’étiquette est « égal ».
- L’autre arbre COBWEB gelé, avec la même limite de mémoire, obtient **0,562 ± 0,024** (hors verdict ; avec le même seuil, « NRA moins bon »).
- Un COBWEB réglé spécifiquement pour cette échelle obtient 0,424 ± 0,136 avec la même mémoire – ce ne sont pas des conditions égales, NRA n’ayant pas été réglé.
- Le verdict est marqué « dépendant de la fonction de score » : la classification propre de COBWEB donne 0,116 ± 0,077.

![G3 Comparaison des méthodes](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/reports/management-review/grafikler/g3_yontem_karsilastirma.png)

*G3 : source `results/karsilastirma/sinama/ozet.json` ; graines de test 9000–9009 (légendes en turc).*

### 3.3 Les chiffres d’exactitude dépendent de la règle d’association

Toutes les exactitudes ont été mesurées avec une règle de majorité qui associe un concept à **la catégorie la plus fréquente parmi les rencontres inscrites dans son sous-réseau**. Cette règle influe fortement sur les chiffres :

- La référence qui connaît les étiquettes obtient, sur les mêmes données, **0,659 avec l’association par identité** mais **0,515 avec la règle de majorité** (100 catégories) ; à 1 000 catégories, 0,658 contre 0,497.
- 28 % (100 catégories) et 31 % (1 000 catégories) des sondes proviennent de catégories jamais vues dans le flux ; avec cette règle, elles ne peuvent être comptées justes dans aucun graphe appris. Le plafond est donc de 0,721 et 0,694.
- La règle favorise les méthodes qui gardent beaucoup de petits nœuds : la forte exactitude de COBWEB en K2 se paie de 1 678 concepts et d’un taux de doublons de 0,96 ; chez NRA, ce taux est de 0,43.
- Un chiffre comme « NRA est exact à 42 % » ne devrait jamais être cité sans préciser la règle.

À 100 catégories, NRA se situe 0,119 sous COBWEB à nombre égal de concepts ; **au moins 0,119** de la faible exactitude est donc imputable à la méthode.

### 3.4 Verdict sur le coût de recherche [D-06]

10 000 concepts, point 0,95 de Recall@1 :

| Variante | Calculs de score / requête | Rapport à HNSW (334) [IC à 95 %] | Verdict |
|---|---|---|---|
| NRA-Ü (conception actuelle) | 2 765 | 8,28 [7,92 ; 8,65] | **NRA moins bon** |
| NRA-D (bras expérimental) | 403 | 1,21 [1,16 ; 1,26] | Égal en calculs de score ; NRA meilleur en ouvertures de nœuds (0,27). **Dépend de l’unité** |

- Exposant de croissance (calculs de score, 100–10 000 concepts) : NRA-Ü 0,93, NRA-D 0,57, HNSW 0,33. Les deux variantes de NRA croissent plus vite que HNSW.
- Mémoire d’index par concept : NRA-Ü 68, NRA-D 1 112, HNSW 50 nombres ; NRA-D utilise environ 22 fois plus de mémoire d’index pour rattraper HNSW.
- Le résultat de NRA-D en ouvertures de nœuds dépend de la façon de compter HNSW ; avec le second réglage de HNSW, le rapport est de 3,97 (NRA moins bon).
- **Régime exact :** NRA garantit le même résultat que la recherche exhaustive ; HNSW est approximatif. Rapporté au point 0,99 de HNSW, le coût du régime exact vaut : NRA-Ü 2,66 (moins bon), NRA-D 0,56 (meilleur). La garantie elle-même n’est pas entrée dans le verdict chiffré.

**Combinaison (COBWEB + HNSW) :** à 100 catégories, un compromis (NRA moins exact de 0,221 / 0,217, mais avec 0,25 / 0,21 des calculs de score) ; à 1 000 catégories, verdict formel « NRA meilleur », mais l’exactitude des deux côtés est très faible (0,065 et 0,063) et l’arbre de la combinaison est bloqué à la racine pour 8 graines sur 10.

**Conclusion du rapport :** NRA n’a pas surpassé les méthodes existantes en exactitude, ni en coût de recherche pour les grands ensembles de concepts. NRA prend l’avantage sur la garantie du régime exact, sur le coût des requêtes autour d’une centaine de concepts, et par des concepts bien moins nombreux et moins dupliqués que COBWEB à mémoire égale. Les capacités propres à NRA (association, mémoire épisodique, fonctionnement distribué) n’ont pas été mesurées dans cette comparaison.

## 4. Extensions v0.2 (P1–P6)

**Mesure :** 48 objets synthétiques + 12 objets nouveaux non appris ; les images passent par l’œil ResNet-50, les objets sont des formes générées et non réelles. L’ensemble de test provient d’un catalogue distinct et n’a été utilisé **qu’une fois**. Seul NRA est mesuré (sans mémoire d’exemples). Une exécution, un seul ordre de flux.

| Mesure | 0.1.0 | 0.2 (réglage du dispositif) |
|---|---|---|
| **Apprentissage avec nom :** exactitude de test | 0,333 | **0,875** |
| Avec nom : taux « un concept par objet » | 0,333 | 1,000 |
| Avec nom : faux « je reconnais » sur objet nouveau | 0,889 | 0,861 |
| **Apprentissage sans nom :** exactitude de test | 0,333 | **0,281** |
| Sans nom : faux « je reconnais » sur objet nouveau | 0,889 | 0,944 |
| Temps d’observation, moyen / maximal (avec nom) | 3 ms / 38 ms | 18 ms / 155 ms |

Sur l’ensemble de développement : avec nom 0,276 → 0,885 ; sans nom 0,276 → 0,234.

![G4 Comparaison des versions](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/reports/management-review/grafikler/g4_surum_karsilastirma.png)

*G4 : source `iyilestirme_onerisi/olc_sinama.json` ; une exécution ; 0.1.0 ne peut pas utiliser le nom, sa valeur dans la colonne « avec nom » est donc celle sans nom (légendes en turc).*

**Comment le lire :** l’essentiel du saut 0,33 → 0,88 vient de l’utilisation d’une information que 0.1.0 ne pouvait pas exploiter (le nom). Ce n’est **pas** « mieux apprendre dans les mêmes conditions » ; dans les mêmes conditions (sans nom), 0.2 est légèrement moins bon. Le rejet des objets non appris est faible dans les deux versions.

| Élément | Contenu | Résultat | Dans le dispositif |
|---|---|---|---|
| P2 | Nom = signal « même chose » | Réussi (taux d’un concept 1,00) | activé |
| P3 | Concept provisoire rapide | Réussi (séquence téléphone : première reconnaissance au 5e apprentissage) | activé |
| P4 | File de candidats | Partiel | activé |
| P6 | A priori de fond fort | Partiel : téléphone réussi ; critère de fausse reconnaissance sur objet nouveau dépassé (0,861) | activé |
| P1 | Preuve par exemples au sein du concept | Échec ; nuisible sans nom | désactivé |
| P5(a), P5(b) | Pondération des dimensions, largeur d’entrée | Échec | désactivé |

**Séquence téléphone** (données de développement, un seul enregistrement) [D-13] : reconnus après apprentissage 7/24 (0.1.0) → 20/24 (0.2 sans nom) → 24/24 (0.2 avec nom).

**File de candidats (P4), monde synthétique** [D-12], graines de développement uniquement : 100 catégories, exactitude 0,454 → 0,518 (graine 1000) et 0,406 → 0,480 (graine 1001) ; 1 000 catégories (une seule graine), part inexpliquée 0,613 → 0,057, concepts 94 → 259, exactitude 0,055 → 0,178, durée 141 s → 806 s. Non confirmé sur les graines de test ; aucun gain au test d’images sans nom (0,333 → 0,333).

**Pourquoi la règle de concordance est-elle désactivée ?** [D-14] Si `NRA_AGREEMENT_UPGRADE` était activée, « pas sûr » serait promu en « je reconnais » quand la mémoire d’exemples et NRA donnent le même nom. Les bonnes reconnaissances passeraient de 0,531 à 0,870, mais les faux « je reconnais » sur objet nouveau de **0,028 à 0,472** – environ 17 fois plus. La règle a donc été livrée désactivée.

## 5. Essais avec une vraie caméra

Il s’agit toujours de **sessions uniques d’un seul utilisateur**. Elles indiquent une tendance, sans permettre de conclure. Les images de caméra et les journaux d’expérience sont des données personnelles et ne figurent pas dans le dépôt.

### 5.1 Première expérience à 12 objets (mode expérience, 22 novembre 2026) [D-11]

Vrai œil (8766), réglage 0.2, apprentissage avec nom ; 12 objets appris, 72 apprentissages ; 47 questions au test (35 sur les objets appris, 12 sur 6 objets non appris).

| | NRA | Mémoire d’exemples |
|---|---|---|
| Objets appris, 35 questions : bien reconnus | **32** | 30 |
| Objets appris : faux « je reconnais » | 3 | 2 |
| Objets appris : pas sûr | 0 | 3 |
| Objets non appris, 12 questions : faux « je reconnais » | **6** | 4 |
| Objets non appris : pas sûr | 0 | 3 |
| Objets non appris : « je ne reconnais pas » (comportement correct) | 6 | 5 |

![G5 Expérience avec une vraie caméra](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/reports/management-review/grafikler/g5_gercek_kamera.png)

*G5 : une seule session ; au moins une erreur de placement soupçonnée ; faible puissance statistique (légendes en turc).*

**Réserves :** une session, peu de questions ; l’utilisateur a signalé un regroupement erroné. Interprétation : sur les objets appris, NRA fait jeu égal avec la mémoire d’exemples ; il est plus faible pour rejeter les objets non appris.

### 5.2 Autres observations avec une vraie caméra

| Observation | Chiffre | Dispositif |
|---|---|---|
| Premier essai en direct : bouteille et tasse apprises ; le stylo n’est pas devenu un concept fiable | aucun chiffre | 0.2 |
| Sur un objet semblable non appris (bouteille en plastique), la mémoire d’exemples s’est trompée et NRA a rejeté | aucun chiffre ; simple note de session, seule observation contredisant D-11 [D-15] | 0.2 |
| Leçon avec la seule main : 7 sur 24 reconnues ; 19 après l’ajout d’un stylo | 7/24 → 19/24 | 8765, 0.1.0 |
| Apprentissage autonome : le même stylo appris 32 fois, deux concepts nés, 12 reconnus | 12/32 | 8765 |
| Zone bleue couvrant 29 à 60 % de l’image ; aucun concept en 26 présentations | 0 concept | 8765 |
| Masquer le support a amélioré la reconnaissance du stylo d’une leçon à l’autre | 18–20 % → 42–48 % | Vrai œil, à partir de petites images ; seul le stylo bleu est réel, les autres sont des copies recolorées de la même image ; masque non intégré au dispositif |

Avec 2 632 présentations produites à partir de 47 images d’exemple locales (photos et textures, **pas** des images de caméra), l’œil à huit nombres atteignait 84 à 89 % sur de nouvelles présentations d’objets appris, le vrai œil 98 à 99 % ; « je ne reconnais pas » sur des objets jamais appris : 59 à 81 % contre 78 %.

## 6. Où en est chaque affirmation ?

| Affirmation | État |
|---|---|
| La recherche exacte donne le même résultat que la recherche exhaustive | Étayée (dans la plage testée) |
| La recherche exacte visite moins de nœuds que la recherche exhaustive | Étayée (6 à 9 %) |
| Les visites croissent de façon sous-linéaire | Faible (exposant 0,94) |
| Le coût des messages de contrôle est acceptable | Non étayée (exposant 1,13) |
| La recherche budgétée atteint 95 % à moindre coût | Non étayée dans le bras de production |
| L’apprentissage incrémental forme des concepts pertinents | Faible |
| Apprend ou cherche mieux que les méthodes existantes | **Non étayée** |
| Fonctionne bien avec apprentissage par le nom (0.2) | Étayée par une seule exécution |
| Rejette l’inconnu | Non étayée |
| L’association et la mémoire épisodique sont utiles | Non mesurée |
| Fonctionne de façon distribuée | Non mesurée |

## 7. État et limites

**Maturité : TRL 3** (preuve analytique et expérimentale du concept). Les fonctions critiques disposent de preuves analytiques et expérimentales (simulation, comparaison) ; les composants fonctionnent ensemble en laboratoire mais n’ont pas été validés dans un environnement pertinent. Le dispositif caméra approche le TRL 4 pour une seule fonction étroite. Objectif proposé à douze mois : TRL 5 dans un domaine d’application choisi. Verdict de l’évaluation de direction : NRA n’est pas aujourd’hui un candidat produit, mais une architecture de recherche bien documentée, qui mérite un investissement de validation limité, aux critères fixés à l’avance ; les preuves comparatives manquent pour un investissement plus important.

Ce qui fonctionne : un routage correct (6 100/6 100) ; quinze invariants vérifiés avant chaque changement structurel (zéro changement rejeté dans les exécutions examinées) ; la reproductibilité (graines, déterminisme) ; l’apprentissage avec nom (0,333 → 0,875, une exécution) ; un cœur indépendant du capteur (passage de huit caractéristiques à ResNet-50 sans modifier le cœur) ; une extension rétrocompatible (drapeaux 0.2 désactivés, les 95 tests de 0.1.0 passent inchangés). Tests : 107 pour le cœur et 9 pour le dispositif caméra.

| Limite | Ce qui a été mesuré |
|---|---|
| **Apprentissage sans nom faible** | Synthétique : 0,40–0,42 à 100 catégories, 0,07 à 1 000 ; test d’images sans nom : 0,333 (0.1.0) et 0,281 (0.2) |
| **Aucune supériorité sur les méthodes établies** | 100 catégories : COBWEB 0,543/0,639, NRA 0,424 ; 10 000 concepts : NRA 2 765, HNSW 334 calculs de score |
| **Passage à l’échelle ouvert** | Exposant des visites 0,94 (quasi linéaire) ; exposant des sauts 1,13 (au-dessus du linéaire) ; objectif budgété non atteint |
| **Rejet de l’inconnu faible** | Synthétique : faux « je reconnais » 0,86–0,94 ; caméra réelle : 6 questions sur 12 |
| **Préservation de l’ancien non démontrée** | Exactitude souple des premières catégories 0,74 → 0,52 |
| **Capacités distinctives non mesurées** | Utilité de l’association et de la mémoire épisodique, fonctionnement distribué, résistance à la perte de messages |
| **Jamais essayé sur le terrain** | Preuves issues des simulations et du dispositif caméra de bureau ; caméra réelle : une seule session |
| **Pas de revue de la littérature** | L’évaluation d’originalité repose sur des connaissances générales |
| **Non distribué** | « Décentralisé » désigne la manière de décider ; la simulation tourne dans un seul processus et écrit dans un seul fichier |
| **Dans la caméra, ce n’est pas NRA qui répond** | Sur 8766, la réponse principale vient de la mémoire d’exemples |

**Limite d’indépendance :** les extensions 0.2 et leurs mesures ont été conçues, implémentées et mesurées **par le même assistant, le même jour** (22 novembre 2026), que celui qui a préparé le rapport d’évaluation de direction [B-16]. Les critères d’acceptation ont été écrits avant les exécutions et l’ensemble de test utilisé une seule fois ; il ne s’agit pas pour autant d’une évaluation indépendante. En outre : les résultats d’images 0.2 proviennent d’une seule exécution ; ensembles de développement et de test sont issus du même générateur ; le gain synthétique de la file de candidats n’a été mesuré que sur des graines de développement ; le résultat caméra est une session unique avec soupçon d’erreur de placement.

**Lacunes techniques :** fichiers d’état au format `pickle` (ne pas charger de fichiers non fiables) ; pas de mesure de couverture ni de tests de régression de performance ; pas de tests automatiques pour le JavaScript de la page caméra ; une copie complète de l’état par changement structurel (ne passe pas à l’échelle) ; en réglage 0.2, le temps d’observation est passé de 3 ms à 18 ms et l’exécution à mille catégories de 141 s à 806 s.

## 8. Questions ouvertes

1. **Y a-t-il un gain par rapport à des références simples ?** Cette structure apporte-t-elle un avantage mesurable face à des méthodes simples bâties sur un œil gelé (par exemple les plus proches voisins) ?
2. **Peut-on maintenir un passage à l’échelle sous-linéaire ?** Le coût du routage peut-il rester sous-linéaire quand le nombre de concepts augmente ?
3. **L’apprentissage sans nom peut-il devenir utilisable ?**

L’évaluation de direction ajoute deux questions : l’association et la mémoire épisodique apportent-elles une utilité mesurable, et le rejet de l’inconnu peut-il être corrigé ?

## 9. Prochaines étapes : une phase de validation à jalons

L’évaluation ne recommande pas un investissement produit, mais une **phase de validation scientifique de trois mois, à jalons** (phase A), dont les critères de succès et d’arrêt sont fixés à l’avance.

| Lot de travail | Critère de succès |
|---|---|
| A0. Gestion de versions, sauvegarde, tests en une commande | Dépôt et tests automatiques |
| A1. Confirmation indépendante des résultats 0.2 (graines de test de réserve 9100–9109, test d’images multi-graines) | Gain de la file de candidats au-dessus du seuil sur 10 graines de test |
| A2. Tâche et mesure pour l’association et la mémoire épisodique ; comparaison à une référence simple | Battre la référence sur au moins une mesure fixée à l’avance |
| A3. Rejet de l’inconnu | Ramener la fausse reconnaissance des étrangers semblables au niveau de la mémoire d’exemples |
| A4. Expériences répétées avec une vraie caméra | Au moins 5 sessions ; résultat avec intervalle de confiance |
| A5. Revue de la littérature et positionnement | Évaluation écrite de l’originalité |

- **Point de décision (3e mois) :** y a-t-il, en A2 ou A3, un avantage sur une référence ?
- **Critère d’arrêt :** si NRA ne bat une référence simple (mémoire d’exemples, COBWEB ou recherche vectorielle) dans aucune tâche, l’objectif produit est abandonné ; le projet se poursuit comme publication académique ou code de recherche ouvert.

Phases suivantes et façons de contribuer : [Roadmap and Contributing](EN-Roadmap-and-Contributing) (en anglais). Reproduire les expériences : [Reproducing Experiments](EN-Reproducing-Experiments) (en anglais).

## Voir aussi

- [Accueil](FR-Home) · [Architecture](FR-Architecture) · [NRA et réseaux de neurones](FR-NRA-vs-Neural-Networks) · [Prise en main](FR-Getting-Started)
- En anglais : [Results and Evaluation](EN-Results-and-Evaluation) · [Status and Limitations](EN-Status-and-Limitations) · [Specification and Invariants](EN-Specification-and-Invariants) · [FAQ](EN-FAQ)
