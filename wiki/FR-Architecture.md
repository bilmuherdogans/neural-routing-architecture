🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · **Français** · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# Architecture : appliquer la logique de routage à l’apprentissage

Cette page décrit le fonctionnement de NRA (Neural Routing Architecture) : le principe « concept = nœud », l’échange de messages uniquement entre voisins, le routage par le contenu, les enveloppes et bornes supérieures sûres, l’élagage (*pruning*) sans risque de manquer le bon concept, le seuil de reconnaissance et la réponse « Je ne reconnais pas cela », ainsi que l’apprentissage à deux vitesses (mise à jour des statistiques ; naissance, mise à l’épreuve et consolidation des concepts candidats). Elle s’appuie sur la section 4 de l’article, sur la spécification gelée (`docs/spec/nra-v0.1-specification.tr.md`, version 0.1.0) et sur le code du paquet `src/nra/`. NRA est un prototype de recherche (TRL 3) : la partie routage fonctionne correctement lors des tests, mais sa supériorité sur les méthodes établies n’a pas été démontrée.

La version de référence est la page turque [TR-Mimari](TR-Mimari).

---

## 1. Vue d’ensemble

Dans NRA :

- **Chaque concept est représenté par un nœud.**
- Les nœuds échangent des messages **uniquement avec les voisins auxquels ils sont reliés**.
- Une observation (par exemple les caractéristiques numériques d’un objet vu par la caméra) entre dans le réseau et cherche, **étape par étape** comme un paquet, le concept auquel elle appartient.
- Différence avec un paquet réseau : **le message de reconnaissance n’a pas d’adresse de destination ; il est acheminé selon son contenu.**

![Figure 6. Reconnaissance dans NRA : une branche dont la borne supérieure est inférieure au seuil de reconnaissance n’est pas ouverte. Les valeurs sont illustratives.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-06-recognition.fr.png)

*Figure 6. Reconnaissance dans NRA : une branche dont la borne supérieure est inférieure au seuil de reconnaissance n’est pas ouverte. Les valeurs sont illustratives (légendes en turc).*

L’idée centrale est le **résumé** : chaque nœud publie une **borne supérieure sûre** du score le plus élevé que les concepts situés sous lui peuvent attribuer à une observation. Si cette borne est inférieure au seuil de reconnaissance, la branche n’est pas explorée, car le bon concept ne peut certainement pas s’y trouver. Ainsi, l’observation « voiture rouge » ne passe jamais par la branche « fruits », et cette élimination se fait **sans risque de manquer le bon concept**.

L’apprentissage est lui aussi **local** et se déroule à **deux vitesses** : chaque rencontre met immédiatement à jour les statistiques des nœuds concernés ; les changements structurels, comme la naissance d’un nouveau concept, ont lieu dans une étape distincte. **À aucun moment le système n’est réentraîné dans son ensemble.**

## 2. Correspondance réseau → NRA

(Pour les notions de réseau, voir [Networking Primer](EN-Networking-Primer), en anglais.)

| Dans un réseau informatique | Dans NRA | Équivalent dans la spécification |
|---|---|---|
| Routeur | Nœud (concept, ou nœud d’index qui ne fait que router) | Nœuds `CONCEPT`, `INDEX` (§3.1) |
| Table de routage | Table locale bornée ne contenant que les enfants du nœud | `routing_table`, au plus `index_capacity` entrées (§7.1) |
| Résumé de routes (« `10.20.0.0/16` est derrière moi ») | Enveloppe : résumé couvrant tous les concepts situés sous le nœud | `envelope` (§7.2) |
| Choix de l’interface de sortie par correspondance du plus long préfixe | Choix des branches à ouvrir selon la borne supérieure sûre calculée à partir de l’enveloppe | Règle d’élagage (§7.4) |
| Mise à jour de routage (LSA OSPF) | Un concept modifié annonce son résumé à ses parents | Message `PROTOTYPE_UPDATE` (§6.3, §7.2) |
| TTL | Limite de profondeur de la requête | Champ d’en-tête `ttl` ; décrémenté à chaque `RECOGNIZE` (§6.2, §7.3) |
| ICMP « destination inaccessible » | Réponse « Je ne reconnais pas cela » | État de requête `NO_MATCH` (§6.4) |
| Annonce d’un nouveau réseau | Naissance d’un nouveau concept | Naissance : réserve → candidat → période d’essai → activation (§9.2) |

Analogies supplémentaires présentes dans la spécification et le code :

| Dans un réseau | Dans NRA | Remarque |
|---|---|---|
| Hello OSPF | Message `NEIGHBOR_HELLO` | Réservé ; **non utilisé** dans la v0.1 sans perte (§6.3) |
| Suppression d’une entrée ARP/MAC inutilisée | Retrait d’un candidat qui échoue à l’épreuve | §9.2 |
| `traceroute` | `execution_path` dans la sortie, branches non ouvertes et rivaux | §7.5 |
| Partage de concepts façon BGP, séparation des sens façon VLAN, liaison au langage façon DNS | **Hors du périmètre** de la v0.1 ; laissés aux versions ultérieures | §1.4 |

## 3. Principes fondamentaux

Les six principes de la spécification (§1.2) :

| # | Principe | Signification |
|---|---|---|
| 1 | Identité, sens et accès sont distincts | L’adresse d’un concept détermine son identité ; les liens appris déterminent comment l’atteindre |
| 2 | L’accès est distribué | Messages structurés, bornes supérieures sûres et tables locales bornées ; **il n’existe aucune table centrale des concepts** |
| 3 | L’apprentissage a deux vitesses | Les rencontres mettent à jour des statistiques locales ; les changements structurels sont évalués sur des données indépendantes |
| 4 | La mémoire est sélective | Statistiques, échantillons d’apprentissage, preuves protégées et mémoire épisodique sont séparés |
| 5 | Le succès se détermine par l’expérience | Que NRA ne fasse pas mieux que les méthodes existantes est aussi un résultat valable |
| 6 | Trois relations sont distinctes | La relation sémantique, la relation de routage et l’appartenance statistique ne sont pas portées par le même lien ni le même compteur |

## 4. Types de nœuds et identité

| Type | Rôle | Concept ? | Identifiant |
|---|---|---|---|
| `ENTRY` | Lance et collecte la requête (collecteur) ; tient une table d’entrée bornée | Non | `ENTRY-n` |
| `BACKGROUND` | Tient la distribution de toutes les rencontres (`p_0`) et le nombre total de scènes (`N`) | Non | Aucun |
| `CONCEPT` | Concept appris ; nœud de traitement actif | Oui | `CONCEPT_n` |
| `INDEX` | Routage uniquement ; porte une enveloppe de résumé | Non | `INDEX_n` |
| `CANDIDATE` | Candidat en période d’essai ; évalué dans l’ombre | Pas encore | `CONCEPT_n` (réservé) |

> **Règle :** tout concept est un nœud, mais tout nœud n’est pas un concept. Un nœud `INDEX` ne fait que router, ne porte ni nom ni sens et n’est jamais renvoyé comme réponse. `BACKGROUND` est une référence statistique commune, **pas un répertoire de concepts**.

**Règles d’identité :** l’identifiant est un numéro **plat, sans signification et permanent**, sans information de catégorie ni de position. Il est attribué une seule fois et **jamais réutilisé** (y compris celui d’un candidat retiré ou d’un concept fusionné). Lors d’une fusion, l’ancien identifiant survit sous forme d’entrée `MERGED_INTO` ; les références vers lui sont résolues vers le nouvel identifiant. **Le nom ne fait pas partie de l’identité :** dans le dispositif caméra, le nom donné par l’utilisateur (par exemple « kupa », tasse) n’est qu’une étiquette attachée à l’identifiant. En bref : *identité* = numéro invariable, *position* = place actuelle dans le réseau, *sens* = distribution et relations apprises au fil du temps.

### État d’un nœud `CONCEPT`

| Champ | Contenu |
|---|---|
| `concept_id`, `status` | Identifiant ; `ACTIVE` ou `MERGED_INTO:<id>` |
| `birth_prior` | A priori fixé à la naissance, invariable ensuite |
| `exclusive_stats` | Statistiques suffisantes des rencontres appartenant directement à ce nœud |
| `aggregate_stats` | Statistiques suffisantes de ce nœud et de tous ses descendants uniques |
| `semantic_parents`, `semantic_children` | Liens de spécialisation entrants et sortants |
| `association_out` | Liens d’association sortants et leurs compteurs |
| `routing_table` | Entrées enfants (concept ou `INDEX`) avec une copie de leur enveloppe |
| `envelope` | Enveloppe du sous-réseau publiée aux parents |
| `active_sample` | Échantillon réservoir des rencontres du nœud (64 au plus par défaut) |
| `scene_count`, `aggregate_scene_count` | Compteurs de scènes (pour le rappel) |
| `typical_evidence` | Niveau de preuve typique |
| `episodes` | Entrées de mémoire épisodique (20 au plus par défaut) |

> **Les règles du protocole ne résident pas dans le nœud.** Tous les nœuds exécutent le même protocole ; seul l’état varie d’un nœud à l’autre. Pour une description accessible du contenu d’un nœud, voir [NRA et réseaux de neurones](FR-NRA-vs-Neural-Networks#ce-que-stocke-un-nœud).

## 5. Liens et compteurs

| Type | Signification | Cycles | Utilisé pour la reconnaissance ? |
|---|---|---|---|
| Spécialisation A → B | B est une forme plus spécifique de A | Interdits | Oui |
| Association A → B | Quand A est vu, B apparaît dans la même scène | Autorisés | **Non** (sert au rappel) |
| Index P → X | Sans signification ; sert au routage | Interdits | Oui |
| Raccourci `ENTRY` → X | Sans signification ; fournit tôt un bon candidat | Aucun | Oui |

- Les liens sont **orientés**.
- Chaque lien porte une probabilité propre à son type sous forme de **deux compteurs** : nombre d’essais et nombre de succès. Le rapport donne la force, le nombre d’essais la confiance ; l’interprétation se fait avec un a priori bêta.
- La similarité n’est pas stockée dans le lien ; elle est calculée à partir de deux distributions.
- Le graphe de reconnaissance (liens de spécialisation + d’index) est **orienté et acyclique**.

## 6. Entrée : rencontre et vecteur de caractéristiques

- NRA **ne traite pas d’images brutes.** Le capteur (l’« œil ») est extérieur à NRA et produit pour chaque rencontre un **vecteur de caractéristiques** de longueur fixe. Dans le dispositif caméra, ce vecteur compte 64 nombres.
- **Rencontre :** observations d’une même entité suivie sans interruption ; un seul exemple d’apprentissage.
- **Scène :** contexte des rencontres observées ensemble.
- **Inconnu n’est pas zéro :** `known_mask` indique quelles dimensions ont été mesurées ; 0 signifie « observé et absent ».
- Champs d’un enregistrement de rencontre : `observation_id`, `encounter_id`, `scene_id` ; `timestamp`, `sensor_type` (`VISION` en v0.1), `schema_version` ; `features`, `known_mask`.

## 7. Preuve et seuil de reconnaissance

Chaque concept possède une unique **distribution prédictive** autonome `p_c(x)`. Pour les dimensions continues, on utilise une loi de Student fondée sur une Normale-Inverse-Gamma ; pour les dimensions binaires, une prédictive Bêta-Bernoulli ; les dimensions sont supposées conditionnellement indépendantes (hypothèse explicite).

La **preuve** mesure à quel point le concept explique mieux l’observation que le fond (rapport de log-vraisemblance) :

```text
E(c, x) = Σ_{k ∈ K_x} [ log p_c(x_k) − log p_0(x_k) ]

K_x : dimensions connues dans l'observation
p_c : distribution prédictive canonique du concept
p_0 : distribution de BACKGROUND dans l'instantané de la requête
```

En termes simples, le nœud répond à la question : *« Ces nombres correspondent-ils nettement mieux à ma moyenne et à ma dispersion qu’une image ordinaire n’appartenant à aucun concept ? »*

| Propriété | Explication |
|---|---|
| Indépendance du chemin | La preuve est la même quel que soit le chemin par lequel on atteint le concept |
| Seuil de reconnaissance `T_tanı` | L’ampleur et la suffisance de la preuve sont distinctes ; le seuil est calibré expérimentalement, on ne suppose pas que zéro suffit. Dans le code `T_recog`, 6,0 nats par défaut |
| Instantané | Une requête s’exécute sur un instantané unique du graphe et des modèles ; les mises à jour sont appliquées après la requête |

## 8. Messages : seulement entre voisins, routés par le contenu

- Les messages sont logiques ; en v0.1, ils sont traités dans une **file d’événements**. La simulation est sans perte et déterministe.
- Aucun canal gratuit et illimité n’est supposé : le chemin de chaque message est défini et **son coût est compté**. Chaque relais est un saut.
- `RECOGNIZE` **n’a pas d’adresse de destination** (`destination_id` peut être vide) ; il est routé par son contenu.

Champs d’en-tête : `query_id`, `message_id`, `branch_id`, `message_type`, `source_id` (collecteur), `destination_id` (éventuellement `null` pour la reconnaissance), `ttl`, `priority`, `schema_version`, `graph_version`, `payload`.

| Type (v0.1) | Sens | Rôle |
|---|---|---|
| `RECOGNIZE` | Parent → enfant | Demande au nœud sa propre preuve et les bornes de ses enfants |
| `REPORT` | Nœud → collecteur | Identifiant, type, preuve, parents sémantiques, bornes supérieures des entrées enfants |
| `EXPAND` | Collecteur → nœud | Enfants à ouvrir au niveau suivant |
| `ALREADY_VISITED` | Nœud → expéditeur | Réponse abrégée à une seconde arrivée de la même requête |
| `EVALUATE` | Collecteur → ancêtre | Demande la preuve d’un ancêtre sémantique pas encore évalué du meilleur candidat |
| `CONFIRM` | Collecteur → propriétaire et ancêtres | Notifie la mise à jour d’apprentissage |
| `PROTOTYPE_UPDATE` | Nœud → parents | Publie la nouvelle enveloppe (à la manière d’une LSA OSPF) |
| `NEIGHBOR_HELLO` | Entre voisins | Réservé ; non utilisé en v0.1 |
| `RECALL_ASSOCIATIONS`, `RECALL_EPISODES` | Depuis un concept | Rappel des associations et des épisodes |

| État de requête | Signification |
|---|---|
| `COMPLETED` | Toutes les branches non élaguées ont été ouvertes |
| `PARTIAL_TTL` | Une branche non élaguée n’a pas pu être ouverte faute de TTL |
| `PARTIAL_BUDGET` | Une branche non élaguée n’a pas pu être ouverte faute de budget |
| `NO_MATCH` | Il a été démontré, par les bornes, qu’aucun concept ne peut franchir le seuil (« Je ne reconnais pas cela ») |

> Une recherche interrompue par le TTL ou le budget **n’est pas une recherche réussie.**

## 9. Enveloppe et borne supérieure sûre

Chaque nœud publie une enveloppe qui **couvre, dimension par dimension**, les paramètres prédictifs de tous les concepts de son sous-réseau (boîte de paramètres pour une dimension continue, intervalle de probabilité pour une dimension binaire). Les paramètres issus des a priori de naissance y sont inclus.

```text
U_u(x) = Σ_{k ∈ K_x} [ sup_{θ ∈ Θ_{u,k}} log p(x_k | θ) − log p_0(x_k) ]

Propriété obligatoire :   U_u(x) ≥ max_{c ∈ T_u} E(c, x)
(T_u : tous les concepts du sous-réseau de u)
```

| Règle | Explication |
|---|---|
| La sûreté d’abord | Une borne **lâche mais sûre** est acceptée ; une borne **serrée mais non sûre** ne l’est pas |
| Atomicité | Une mise à jour de modèle et la modification d’enveloppe qu’elle entraîne sont appliquées dans la même version ; aucune exactitude n’est revendiquée avec une enveloppe périmée |
| Annonce | Quand l’enveloppe s’élargit, le nœud envoie `PROTOTYPE_UPDATE` à tous ses parents ; ces messages sont comptés dans le coût |
| Limite de table | Aucune table ne dépasse `index_capacity` ; en cas de dépassement, les entrées sont regroupées de façon à minimiser l’élargissement total des enveloppes et placées sous des nœuds `INDEX` (à la manière d’un R-tree ; découpage quadratique de Guttman) |

> **Pourquoi « sans manquer le bon concept » ?** La borne supérieure est une valeur qu’aucun concept du sous-réseau ne peut dépasser. Si elle est sous le seuil, aucun concept de la branche ne peut franchir le seuil ; ne pas ouvrir la branche ne change donc pas le résultat. Équivalent réseau : si le résumé de routes ne couvre pas la destination, le paquet n’est pas envoyé dans cette direction.

## 10. Déroulement de la reconnaissance et élagage

1. `ENTRY` reçoit la rencontre et demande l’instantané à `BACKGROUND` (`log p_0(x_k)` pour chaque dimension connue, et `N`).
2. `ENTRY` ouvre une requête et calcule la borne supérieure de chaque entrée de sa table d’entrée ; c’est le premier niveau. La meilleure preuve `S_best` est initialement indéfinie.
3. À chaque niveau : le collecteur applique la règle d’élagage et le budget ; chaque nœud ouvert reçoit `RECOGNIZE` de son parent (le TTL diminue de un) ; si le nœud a déjà reçu la requête, il répond `ALREADY_VISITED`, sinon – s’il est un concept – il calcule sa preuve ainsi que la borne de chaque entrée de sa table et envoie `REPORT` ; une fois tous les rapports du niveau reçus, le collecteur met à jour `S_best` et annonce les enfants à ouvrir via `EXPAND`.
4. Quand il ne reste plus de branche à ouvrir, le résultat est sélectionné.

**Règle d’élagage :**

```text
la branche u est élaguée  ⇔  U_u(x) < max( T_tanı , S_best − s_min )

S_best : plus forte preuve de concept calculée jusqu'ici dans toute la requête
s_min  : marge de séparation (protège les rivaux proches)
```

- La règle garantit que **tout rival susceptible de s’approcher du gagnant à moins de `s_min` est entièrement évalué**. La sortie n’est pas un classement complet, mais **le meilleur candidat et l’ensemble des rivaux proches**.
- Un `S_best` périmé ne fait qu’élaguer moins ; il ne compromet pas la sûreté.

```mermaid
flowchart TD
    A["Œil : image → vecteur de caractéristiques (64 nombres)"] --> B["ENTRY : ouverture de la requête, instantané BACKGROUND obtenu"]
    B --> C["Borne supérieure U calculée depuis l'enveloppe pour chaque entrée de la table d'entrée"]
    C --> D{"U < max(T_tanı, S_best − s_min) ?"}
    D -- "Oui" --> E["Branche élaguée : aucun concept du sous-réseau ne peut franchir le seuil"]
    D -- "Non" --> F{"Reste-t-il du TTL ou du budget ?"}
    F -- "Non" --> G["Branche non ouverte : requête PARTIAL_TTL / PARTIAL_BUDGET"]
    F -- "Oui" --> H["RECOGNIZE : le nœud transmet sa preuve et les bornes de ses enfants par REPORT"]
    H --> I["Le collecteur met à jour S_best et annonce les enfants à ouvrir par EXPAND"]
    I --> D
    E --> J{"Reste-t-il des branches à ouvrir ?"}
    I --> J
    J -- "Non" --> K{"Meilleure preuve ≥ T_tanı ?"}
    K -- "Oui" --> L["Résultat : concept reconnu + rivaux proches + chemin suivi"]
    K -- "Non" --> M["NO_MATCH : 'Je ne reconnais pas cela'"]
    L --> N["Apprentissage rapide : compteurs du propriétaire et de ses ancêtres mis à jour"]
    M --> O["Observation versée dans la réserve ENTRY : source de concepts candidats"]
```

| Régime de recherche | Condition | Attendu |
|---|---|---|
| Exact | Budget illimité, enveloppes sûres | Même meilleur candidat que la recherche exhaustive |
| Budgété | Budget limité | Coût moindre ; un échec est possible |

Un concept ne peut être manqué **que lors d’une recherche partielle**.

## 11. Choix du résultat et « Je ne reconnais pas cela »

1. **Meilleur candidat** (`best_evidence_concept`) : le concept à la preuve la plus forte.
2. **Évaluation des ancêtres :** la preuve des ancêtres sémantiques pas encore évalués du meilleur candidat est demandée par `EVALUATE`.
3. **Ancêtres qualifiés :** ceux dont la preuve dépasse à la fois `T_tanı` et `E(b, x) − δ_iniş`.
4. **Concept rapporté** (`reported_concept`) : le plus général des ancêtres qualifiés ; en cas d’égalité, choix déterministe (d’abord la preuve, puis le nombre de rencontres confirmées, puis le plus petit identifiant).
5. **Rivaux :** concepts qui ne sont ni ancêtres ni descendants du meilleur candidat et dont la preuve dépasse `max(T_tanı, E(b, x) − s_min)`.
6. **Propriétaire canonique :** l’unique nœud auquel la rencontre est attribuée.

Exemple de la spécification : avec `E(A) = 5.00`, `E(B) = 5.06`, `δ_iniş = 0.20` et B enfant de A, le meilleur candidat est B et le concept rapporté est A.

La sortie contient `best_evidence_concept`, `reported_concept`, `reported_alternatives`, `canonical_owner`, `evidence_score`, `rivals`, `execution_path`, `valid_semantic_paths`, `status`. Comme les nœuds traversés et le rival le plus proche sont enregistrés, la décision peut être suivie comme avec `traceroute`.

> **« Je ne reconnais pas cela » n’est pas une erreur, mais un élément de la conception.** `NO_MATCH` est renvoyé quand aucun concept visité ne franchit `T_tanı` **et** que la borne de chaque branche non ouverte reste sous `T_tanı`. Le système ne force pas l’observation dans une classe. Savoir dire qu’on ne sait pas est aussi la première étape pour apprendre un nouveau concept : les observations non reconnues s’accumulent dans la réserve d’où naissent les concepts candidats.

## 12. Apprentissage à deux vitesses

| | Apprentissage rapide | Consolidation structurelle |
|---|---|---|
| Quand | À chaque rencontre, après la fin de la requête | Dans une étape distincte, déclenchée par des compteurs |
| Ce qui change | Compteurs et enveloppes des nœuds concernés | Structure du graphe : naissance, fusion, création d’`INDEX`, promotion |
| Mesure | — | Gain moyen de log-prédiction `G` par rencontre |
| Code | [`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py) | [`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py), [`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py), [`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py), [`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py) |

### 12.1 Apprentissage rapide : la règle des trois zones

| Zone | Condition | Mise à jour | Où la rencontre est inscrite |
|---|---|---|---|
| Forte | État `COMPLETED`, meilleure preuve au-dessus de `T_tanı`, aucun rival | Propriétaire canonique et tous ses ancêtres sémantiques | Dans l’échantillon du propriétaire |
| Incertaine | Preuve au-dessus de `T_tanı`, mais rival présent ou recherche partielle | Propriétaire (ancêtre commun le plus spécifique des rivaux) et ses ancêtres | Chez le propriétaire, marquée « non résolue » |
| Inexpliquée | État `NO_MATCH` | Aucun concept | Dans la réserve `ENTRY` |

- **Comptage unique :** chaque rencontre a un seul propriétaire canonique ; dans un graphe à parents multiples, un descendant atteint par plusieurs chemins n’est compté qu’une fois.
- La mise à jour est une **mise à jour de compteurs et de sommes** : pas de rétropropagation, pas de correction de poids.
- `BACKGROUND` est mis à jour à chaque rencontre.
- **Limite :** aucune règle ne peut détecter, sans retour externe, une reconnaissance sûre d’elle mais erronée.

### 12.2 Consolidation structurelle : une seule mesure

```text
G = (1/N) Σ_t [ log p_séparé(x_t) − log p_unique(x_t) ]

G > δ_ayır                 → structure séparée préférée
G < δ_birleş               → structure fusionnée préférée
δ_birleş ≤ G ≤ δ_ayır      → structure actuelle conservée
```

Règles communes : **séparation des données** (les données qui créent un candidat sont distinctes de celles qui l’évaluent ; le gain n’est mesuré que sur les rencontres arrivées **après** sa création) ; **évaluation dans l’ombre** (jusqu’à son activation, le candidat n’entre pas dans le graphe de production et n’influe sur aucune réponse) ; **application atomique** (un changement structurel est appliqué en une fois, comme nouvelle version du graphe, après vérification des invariants) ; **délai de carence** (après une opération structurelle, l’opération inverse sur les mêmes nœuds est interdite pendant un temps).

### 12.3 Comment naît un nouveau concept ?

En bref : lorsque des observations semblables mais non reconnues s’accumulent, un **concept candidat** se forme ; il est **mis à l’épreuve** sur de nouvelles observations et, s’il s’avère utile, devient un **nœud permanent**.

1. **Réserve.** Une rencontre appartenant à un nœud est ajoutée à son échantillon. Les rencontres qu’aucun concept n’explique vont dans la réserve `ENTRY`.
2. **Candidat.** Lors de la consolidation, la réserve est partitionnée localement. Un groupe d’au moins `n_aday` rencontres issues d’au moins deux scènes différentes est proposé comme `CANDIDATE`. Son a priori de naissance est la distribution actuelle du nœud sous lequel il naît.
3. **Période d’essai.** Le gain de mélange est mesuré sur les rencontres ultérieures :
   ```text
   G = (1/N) Σ_t [ log( π · p_aday(x_t) + (1 − π) · p_kalan(x_t) ) − log p_A(x_t) ]
   ```
4. **Activation.** Si `N ≥ n_min` et `G > δ_ayır`, le candidat est activé comme enfant dans la version suivante du graphe ; la propriété de ses rencontres lui est transférée.
5. **Retrait.** Si la fenêtre d’essai expire sans que la condition soit remplie, son identifiant est retiré et ses rencontres retournent dans la réserve.

> **Le premier concept naît aussi de cette façon ; il n’est pas créé à la main.** La division n’est pas un mécanisme à part : ce sont plusieurs naissances sous le même nœud.

### 12.4 Autres opérations structurelles

| Opération | Résumé |
|---|---|
| **Fusion** | Deux concepts restés rivaux en permanence fusionnent s’ils sont équivalents à la fois dans le canal d’apparence et dans le canal de contexte ; l’identifiant le plus riche en rencontres est conservé, l’autre devient `MERGED_INTO` |
| **Création d’`INDEX`** | Quand une table dépasse `index_capacity`, les entrées sont regroupées ; le but est d’obtenir des bornes serrées, non du sens |
| **Promotion d’`INDEX`** | Si ses membres partagent une structure commune et prévisible, l’`INDEX` est promu en nouveau concept |

### 12.5 Nommage dans le dispositif caméra

Selon l’article, dans le mode où l’utilisateur enseigne en donnant un nom à l’objet, l’exactitude au test synthétique passe de 33 % à 88 % ; l’apprentissage sans nom reste faible. Cette fonction provient des extensions 0.2 ajoutées à la spécification 0.1.0 (voir `docs/reports/v0.2-improvement-proposal.tr.md` et [`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py) ; drapeaux désactivés, le comportement est celui de 0.1.0).

## 13. Invariants

La spécification compte 15 invariants ; chacun correspond à un test automatique de la simulation ([`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py), `tests/test_invariants.py`). Ceux qui définissent le plus directement l’architecture :

| N° | Invariant |
|---|---|
| INV-2 | Le graphe de reconnaissance est orienté et acyclique |
| INV-3 | Il existe au moins un chemin depuis `ENTRY` vers chaque concept actif |
| INV-4 | Aucune table de routage ne dépasse `index_capacity` |
| INV-5 | Dans chaque instantané, `U_u(x) ≥ max E(c, x)` (sûreté de l’enveloppe) |
| INV-9 | En régime exact, une branche élaguée ne contient aucun concept plus proche du meilleur candidat que `s_min` ; `NO_MATCH` n’est renvoyé que s’il est démontré par les bornes |
| INV-10 | Un `CANDIDATE` n’affecte ni le graphe de production ni la réponse de reconnaissance |
| INV-13 | Aucun nœud ne tient de répertoire de concepts en dehors de sa table locale bornée ; le collecteur ne conserve que l’état de sa propre requête |

Liste complète : [Specification and Invariants](EN-Specification-and-Invariants) (en anglais).

## 14. Paramètres

Les valeurs par défaut se trouvent dans la classe `Params` de `src/nra/config.py`. Elles ont été choisies **uniquement sur des mondes de développement** et gelées avant les tests ; le dispositif caméra en modifie certaines.

| Paramètre (spécification / code) | Rôle | Défaut |
|---|---|---|
| `T_tanı` / `T_recog` | Seuil de reconnaissance | 6,0 (nats) |
| `s_min` | Marge de séparation : protection des rivaux proches | 1,5 |
| `δ_iniş` / `delta_descend` | Niveau de spécificité rapporté | 1,0 |
| `δ_ayır` / `delta_split` | Seuil d’acceptation d’une nouvelle séparation | 0,05 |
| `κ` / `kappa` | Poids en pseudo-comptes de l’a priori de naissance | 4,0 |
| `n_aday` / `n_candidate` | Nombre minimal de rencontres pour proposer un candidat | 10 |
| `n_min` | Nombre minimal de rencontres d’épreuve pour une décision structurelle | 30 |
| `TTL` / `ttl` | Profondeur de requête | 64 |
| `index_capacity` | Taille maximale d’une table de routage | 8 |
| `reservoir_quota` | Échantillon actif par nœud | 64 |
| `candidate_quota` | Candidats évalués simultanément | 8 |
| `episode_capacity` | Emplacements d’épisodes par concept | 20 |

## 15. Carte du code (`src/nra/`)

| Module | Rôle | Spécification |
|---|---|---|
| [`graph.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/graph.py) | Nœuds (`ConceptNode`, `IndexNode`, `EntryNode`, `Background`), compteurs de liens, état ; les nœuds ne se référencent que par identifiant | §3–4 |
| [`ids.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/ids.py) | Attribution et journal des identifiants (`MERGED_INTO`, `RETIRED`, `PROMOTED_TO`) | §3.2 |
| [`schema.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/schema.py) | Schéma des caractéristiques et enregistrement de rencontre | §2 |
| [`stats.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/stats.py) | Statistiques suffisantes : effectif, somme, somme des carrés (compteurs entiers) | §3.3, §8.2 |
| [`model.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/model.py) | Modèle probabiliste et preuve (Student, Bêta-Bernoulli, a priori de naissance) | §5 |
| [`messages.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/messages.py) | En-tête des messages et compteurs de coût | §6 |
| [`envelope.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope.py) | Enveloppe et calcul de la borne supérieure sûre | §7.2 |
| [`indexing.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/indexing.py) | Tables de routage, création d’`INDEX`, diffusion des enveloppes | §7.2, §8.4, §9.4 |
| [`recognition.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recognition.py) | Requête de reconnaissance par messages (`run_query`, `recognize`) et recherche exhaustive de comparaison (`exhaustive`) | §6–7 |
| [`selection.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/selection.py) | Choix du résultat et états de requête ; même sélection appliquée à la recherche exhaustive | §7.5, §8.2 |
| [`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py) | Apprentissage rapide : règle des trois zones, comptage unique, mises à jour des compteurs | §8 |
| [`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py) | Naissance et division : réserve → candidat → période d’essai → activation/retrait | §9.2 |
| [`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py) | Fusion | §9.3 |
| [`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py) | Promotion d’un `INDEX` en concept | §9.5 |
| [`structure.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/structure.py) | Utilitaires communs aux changements structurels | §8–9 |
| [`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py) | Échantillon actif (réservoir), dépôt de preuves protégées, mémoire épisodique | §10, §11.3 |
| [`recall.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recall.py) | Rappel des associations et des épisodes | §11 |
| [`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py) | Vérifications des invariants | §12 |
| [`config.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/config.py) | Paramètres, règles approuvées, choix d’implémentation, drapeaux 0.2 | §13, §17 |
| [`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py) | Système complet : reconnaissance + apprentissage rapide + consolidation + rappel ; changements structurels appliqués sur une copie préparée | — |
| [`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py) | Propositions 0.2 (activées par drapeau) | Brouillon v0.2 |
| [`world.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/world.py), [`harness.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/harness.py), [`experiments.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/experiments.py), [`metrics.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/metrics.py), [`report.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/report.py) | Monde synthétique, banc d’essai, expériences, mesures et tableaux de rapport | §15 |

Guide détaillé du code : [Code Guide](EN-Code-Guide) (en anglais).

## 16. État mesuré et limites

![Figure 10. Nombre moyen de nœuds visités par requête dans le réseau préconstruit de 10 000 concepts.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-10-visits.fr.png)

*Figure 10. Nombre moyen de nœuds visités par requête dans le réseau préconstruit de 10 000 concepts (légendes en turc).*

| Sujet | État |
|---|---|
| Exactitude du routage | Sur **la totalité des 6 100 requêtes testées**, même résultat de reconnaissance que la recherche exhaustive |
| Coût en visites | Dans le réseau préconstruit de 10 000 concepts, **642** nœuds en moyenne par requête ; **131** dans le bras expérimental à résumé plus serré |
| Apprentissage avec nom | Sur le test synthétique, **33 % → 88 %** |
| Apprentissage sans nom | Environ **40 %** (100 catégories), **7 %** (1 000 catégories) : encore faible |
| Passage à l’échelle | Le nombre de visites croît presque proportionnellement au nombre de concepts ; la croissance sous-linéaire visée n’est **pas encore atteinte** dans la version principale |
| Supériorité | La supériorité de NRA sur les méthodes établies **n’a pas été démontrée** |

> **Points importants**
>
> - « Décentralisé » qualifie aujourd’hui **l’architecture, pas le matériel** : les nœuds font partie d’une simulation exécutée sur un seul ordinateur, dans un seul programme. Ce qui est décentralisé, c’est la manière de décider.
> - Tant que l’enveloppe est sûre, l’élagage ne manque pas le bon concept ; un échec n’est possible qu’en recherche partielle, budgétée ou à TTL épuisé.
> - La plupart des composants ne sont pas nouveaux pris isolément ; ce qui est expérimenté, c’est de les faire fonctionner ensemble dans une architecture décentralisée.

Détails : [Résultats et limites](FR-Results-and-Limitations).

## Voir aussi

- [Accueil](FR-Home) · [NRA et réseaux de neurones](FR-NRA-vs-Neural-Networks) · [Prise en main](FR-Getting-Started) · [Résultats et limites](FR-Results-and-Limitations)
- En anglais : [Networking Primer](EN-Networking-Primer) · [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) · [Eye: ResNet and Memory](EN-Vision-Eye-and-Memory) · [Glossary](EN-Glossary)
