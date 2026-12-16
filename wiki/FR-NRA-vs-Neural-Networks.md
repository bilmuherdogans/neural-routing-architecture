🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · **Français** · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# NRA et réseaux de neurones artificiels

Cette page explique, à l’aide de tableaux comparatifs, en quoi NRA se distingue des réseaux de neurones artificiels (RNA) classiques et des grands modèles de langage (LLM) : où réside le savoir, comment il est appris, comment un nouveau concept est ajouté, ce qui se passe face à l’inconnu et si une décision peut être retracée. Le contenu s’appuie sur les sections 5 et 8 de l’article. Cette comparaison **ne répond pas à la question « lequel est le meilleur ? »** : les succès des réseaux de neurones sont évidents ; NRA est un prototype de recherche qui aborde une autre question par une autre voie.

> **Ne vous fiez pas au nom :** bien que le mot « neural » figure dans son nom, NRA n’est pas un réseau de neurones artificiel. La différence apparaît dans les questions de savoir **où réside le savoir** et **comment il évolue**.

La version de référence est la page turque [TR-NRA-ve-Yapay-Sinir-Aglari](TR-NRA-ve-Yapay-Sinir-Aglari).

---

![Figure 7. Dans un réseau de neurones, le savoir est réparti dans les poids ; dans NRA, chaque concept est un nœud distinct.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-07-ann-vs-nra.fr.png)

*Figure 7. Dans un réseau de neurones, le savoir est réparti dans les poids ; dans NRA, chaque concept est un nœud distinct (légendes en turc).*

## 1. Quatre analogies

### 1.1 La soupe et la bibliothèque – où est le savoir ?

| Réseau de neurones : la soupe | NRA : la bibliothèque |
|---|---|
| Le savoir ressemble au sel dans la soupe : on le goûte dans chaque cuillerée, mais on ne peut ni le montrer ni l’en retirer | Chaque concept est un livre distinct sur l’étagère, avec un identifiant |
| Le savoir « voiture » est réparti sur des millions de poids | Pour ranger un nouveau livre, inutile de réécrire les autres |

### 1.2 La sculpture et la ville – comment ajouter quelque chose ?

| Réseau de neurones classique : la sculpture | NRA : la ville |
|---|---|
| Entraîné sur un grand jeu de données par **rétropropagation**, en de nombreux passages, puis l’entraînement est terminé | Croît comme une ville : on construit un nouveau quartier et l’on plante un panneau à son entrée |
| Pour ajouter une nouvelle figure, il faut le plus souvent **resculpter** l’œuvre | Les anciennes rues restent en place |
| Sinon, le réseau peut **oublier** une partie de ce qu’il avait appris [7] | Quand un nouveau réseau rejoint Internet, on ne redémarre pas Internet ; seule la nouvelle route est annoncée |

**Rétropropagation :** l’erreur est renvoyée de la sortie vers l’entrée et tous les poids sont corrigés petit à petit. Le phénomène par lequel un nouvel apprentissage détériore l’ancien est connu dans la littérature sous le nom d’« oubli catastrophique / interférence catastrophique » (McCloskey et Cohen, 1989 ; voir [References](EN-References), en anglais).

### 1.3 Le QCM et « adresse introuvable » – face à l’inconnu

| Classifieur standard | NRA |
|---|---|
| Ressemble à un élève face à un QCM : même devant un objet jamais vu, **il coche l’une des réponses** | La réponse **« Je ne reconnais pas cela »** fait partie de la conception ; c’est l’équivalent du message réseau **« destination inaccessible »** |

Savoir dire qu’on ne sait pas est aussi la première étape pour apprendre un nouveau concept : dans NRA, les observations non reconnues s’accumulent dans la réserve d’où naissent les concepts candidats (voir [Architecture](FR-Architecture)).

### 1.4 La boîte noire et traceroute – peut-on retracer la décision ?

| Réseau de neurones : boîte noire | NRA : traceroute |
|---|---|
| Il est difficile d’expliquer **pourquoi** une réponse donnée a été produite | Les nœuds traversés par une requête, la raison pour laquelle telle branche n’a pas été ouverte et le rival le plus proche du concept gagnant sont **enregistrés** |

Cela revient à suivre le cheminement d’une pensée avec la commande `traceroute` (voir [Networking Primer](EN-Networking-Primer), en anglais).

## 2. Comparaison résumée : RNA classique et NRA

| | Réseau de neurones artificiel classique | NRA |
|---|---|---|
| **Où est le savoir ?** | Réparti sur tous les poids | Chaque concept dans un nœud distinct |
| **Comment apprend-il ?** | Avec beaucoup de données, par rétropropagation, entraînement par lots | À chaque rencontre, par mise à jour de compteurs locaux |
| **Nouveau concept** | Le plus souvent, réentraînement | Nouveau nœud ; les anciens ne changent pas |
| **Ce qu’il ne connaît pas** | Choisit quand même une classe | Peut dire « Je ne reconnais pas cela » |
| **Traçabilité** | Difficile | Le chemin de la requête est visible pas à pas |
| **Maturité** | Des décennies de succès avérés | Prototype au stade de la recherche |

> **La dernière ligne compte.** Cette comparaison ne répond pas à la question « lequel est le meilleur ? ». Les succès actuels des réseaux de neurones sont évidents. NRA aborde une autre question par une autre voie, et la valeur de cette approche **reste à démontrer expérimentalement**.

## 3. Entraînement et apprentissage : RNA, LLM et NRA

### 3.1 Comment entraîne-t-on un réseau de neurones ?

1. On rassemble des milliers, souvent des millions d’exemples.
2. Le réseau produit une prédiction pour chaque exemple.
3. L’erreur est calculée et, par rétropropagation, **tous les poids** sont légèrement corrigés.
4. L’opération est répétée en **parcourant le jeu de données de nombreuses fois**.
5. Une fois l’entraînement terminé, les poids sont **gelés** et le modèle est mis en service.
6. Pour ajouter une nouvelle classe, il faut le plus souvent **réentraîner** le modèle ou procéder à un **affinage** (*fine-tuning* : poursuivre brièvement l’entraînement du réseau avec de nouvelles données).

### 3.2 Les grands modèles de langage (LLM)

- Les LLM (Large Language Models) appliquent la même méthode **à très grande échelle** : des milliards de poids, du texte à l’échelle d’Internet et un entraînement de plusieurs semaines dans des centres de données.
- La tâche apprise est de **« prédire le fragment de mot suivant »** ; le langage, les connaissances et le raisonnement émergent comme sous-produits de cette tâche.
- Après l’entraînement, les poids **ne changent plus** pendant l’utilisation ; une information donnée au modèle dans une conversation reste limitée à cette conversation.

### 3.3 L’apprentissage dans NRA

- À chaque rencontre, seuls **les compteurs du nœud concerné** sont mis à jour (effectif, somme, somme des carrés). Aucun poids n’est entraîné par rétropropagation.
- Un nouveau concept est ajouté comme nouveau nœud ; les anciens nœuds ne sont pas touchés.
- Apprentissage et utilisation ont lieu en même temps : le système apprend en fonctionnant.

Détails : [Architecture](FR-Architecture) (apprentissage à deux vitesses) et, plus bas, [Ce que stocke un nœud](#ce-que-stocke-un-nœud).

### 3.4 Comparaison à trois

| | Entraînement d’un réseau de neurones | Entraînement d’un LLM | Apprentissage dans NRA |
|---|---|---|---|
| **Qu’est-ce qui change ?** | Tous les poids | Des milliards de poids | Uniquement les compteurs du nœud concerné |
| **Combien de données ?** | Entraînement à partir de zéro : des centaines, des milliers d’exemples par classe | Du texte à l’échelle d’Internet | Au premier essai, quelques présentations par concept (en donnant son nom) ; **pas encore de mesure systématique** |
| **Quand apprend-il ?** | Avant l’utilisation, dans une phase d’entraînement distincte | Avant l’utilisation | Pendant l’utilisation, à chaque rencontre |
| **Matériel** | Le plus souvent une carte graphique | Un centre de données | Un ordinateur ordinaire |
| **Ajouter quelque chose de nouveau** | Réentraînement ou affinage | Réentraînement, affinage ou documents fournis de l’extérieur | Un nouveau nœud ; les anciens restent intacts |
| **Ce qu’il sait faire** | Classer, détecter, prédire | Produire du langage, raisonner, écrire du code | Apprendre et reconnaître des concepts |

## 4. Propriétés qu’un réseau de neurones classique n’offre pas d’emblée

| Propriété | Dans NRA | Dans un réseau de neurones classique |
|---|---|---|
| **Identité d’un concept** | Le savoir « tasse » peut être montré directement, son contenu examiné et son nombre d’observations lu | La dernière couche contient des poids propres à la classe tasse, mais ce qui fait d’une tasse une tasse est réparti sur toutes les couches précédentes |
| **Supprimer ou corriger un seul concept** | Pour un concept mal appris, il suffit de retirer le nœud ; les autres concepts ne sont pas affectés | Faire « oublier » une seule classe est un sujet de recherche à part entière |
| **Connaître la quantité de preuves** | Chaque nœud sait sur combien d’observations il repose ; un concept vu deux fois ne répond pas avec la même assurance qu’un concept vu deux cents fois | — |
| **« Je ne reconnais pas cela » par conception** | Sans correspondance, l’observation n’est pas forcée dans une classe | Une classe est choisie malgré tout |
| **Pas de séparation entre entraînement et utilisation** | Le système apprend en fonctionnant ; pas d’étape « réentraîner puis recharger » | Entraînement et utilisation sont des phases distinctes |
| **Trace de la décision** | Les nœuds traversés et la raison pour laquelle telle branche n’a pas été ouverte sont enregistrés | Boîte noire |

## 5. Méthodes voisines dans le domaine des réseaux de neurones

Le domaine des réseaux de neurones propose aussi des méthodes visant à combler ces lacunes :

| Méthode | Lacune visée |
|---|---|
| Apprentissage à base d’exemples | Représentation explicite d’un concept par des exemples |
| Apprentissage à partir de peu d’exemples (*few-shot*) | Apprendre une nouvelle classe avec peu de données |
| Reconnaissance en ensemble ouvert (*open-set*) | Distinguer l’inconnu comme « inconnu » |
| Apprentissage continu (*continual learning*) | Apprendre du nouveau sans oublier l’ancien |

> **La différence de NRA** est de traiter ces propriétés non comme des solutions ajoutées après coup, mais comme des **règles fondamentales de l’architecture**. Qu’elle apporte un gain mesurable n’a pas encore été démontré ; une comparaison directe avec des méthodes simples bâties sur un œil gelé (par exemple les plus proches voisins) figure dans la liste des « prochaines étapes » de l’article. Voir [Résultats et limites](FR-Results-and-Limitations).

## 6. NRA ne remplace pas un LLM

> **Points importants**
>
> - NRA **n’est pas** un système destiné à remplacer un LLM. Il ne construit pas de phrases, ne répond pas aux questions et ne résume pas de textes.
> - Il remplit une tâche bien plus étroite : **il forme des concepts à partir de ce qu’il voit** et indique à quel concept appartient une observation ultérieure – ou qu’elle **n’appartient à aucun**.
> - Un LLM tire sa force d’énormes volumes de données. La question de NRA est exactement inverse : **que peut-on apprendre en fonctionnement, sans grandes données ni phase d’entraînement séparée ?**
> - La supériorité de NRA sur les méthodes établies n’a pas été démontrée.

## 7. Le dispositif NRA contient aussi un réseau de neurones

Le dispositif caméra de NRA utilise un réseau de neurones préentraîné et gelé (ResNet-50) pour convertir l’image en nombres. Ce n’est pas une contradiction : **ResNet perçoit, NRA apprend et reconnaît.**

![Figure 8. ResNet perçoit, NRA apprend et reconnaît.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-08-resnet.fr.png)

*Figure 8. ResNet perçoit, NRA apprend et reconnaît (légendes en turc).*

| Carte réseau | ResNet (l’œil) |
|---|---|
| Reçoit le signal électrique du câble et le convertit en bits | Reçoit l’image de la caméra et la convertit en 2048 nombres (le dispositif les réduit à 64) |
| **Ne décide pas** où va le paquet | **Ne décide pas** à quel concept appartient l’image |

Le ResNet-50 utilisé est un réseau courant de **50 couches**, préentraîné (sur ImageNet selon le commentaire du code). Ses poids sont **gelés** et sa dernière couche de classification est **retirée** : il ne dit jamais « ceci est une tasse » et n’apprend rien des objets présentés. Chaîne de traitement selon `apps/webcam-demo/eye.py` : recadrage de l’objet ramené à **224×224** → ResNet-50 produit **2048 nombres** → normalisation à longueur unité → réduction à **64 nombres** par une **projection fixe** (premières composantes principales des poids du classifieur ; 64×2048) → standardisation avec un centre et une échelle fixes. Seuls ces 64 nombres parviennent à NRA ; le paquet `nra` lui-même ne change pas. Selon le commentaire du code, l’image n’est pas écrite sur le disque et ne quitte pas l’ordinateur. La calibration de la projection a été calculée non pas sur des données de caméra réelles, mais sur des représentations de substitution produites à partir d’images d’exemple locales.

L’œil est interchangeable : la première version n’avait **pas** de ResNet et fournissait **8 nombres** issus de mesures simples (part de couleur, luminosité, taille, densité de contours…) ; l’essai actuel avec un « vrai œil » en fournit **64**. La qualité de l’œil influe **directement** sur le résultat : **ce qu’un œil faible ne sait pas distinguer, NRA ne le distinguera pas non plus.**

## Ce que stocke un nœud

Supposons qu’on ait montré une tasse à la caméra, donné son nom, et que le système ait appris le concept. **Les images ne sont pas comparées.** « Pas de table centrale » ne veut pas dire « rien n’est stocké », mais qu’il n’existe aucun enregistrement central du type **« cette image = tasse »** – de même que les routeurs ont une mémoire, sans qu’existe une liste unique de tout Internet tenue en un seul lieu.

![Figure 9. Ce qui est appris n’est pas une image, mais un petit résumé que le nœud « tasse » conserve en lui-même.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-09-where-is-the-mug.fr.png)

*Figure 9. Ce qui est appris n’est pas une image, mais un petit résumé que le nœud « tasse » conserve en lui-même (légendes en turc).*

| Stocké dans le nœud | À quoi cela sert | Champ spécification / code |
|---|---|---|
| **Nombre de rencontres** | Combien de fois le concept a été vu, et quelle est la force de la preuve | `count` ([`stats.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/stats.py)) |
| **Somme et somme des carrés par caractéristique** | Elles donnent la moyenne et la dispersion : l’aspect habituel de la tasse et l’ampleur de ses variations | `s1`, `s2` (`exclusive_stats`, `aggregate_stats`) |
| **A priori de naissance** | Connaissance initiale supposée lors de la création du concept | `birth_prior` ([`model.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/model.py)) |
| **Enveloppe** | Résumé annoncé au nœud parent ; c’est avec elle que se fait le routage | `envelope` ([`envelope.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope.py)) |
| **Table de routage locale** | Uniquement les résumés de ses propres enfants | `routing_table` ([`indexing.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/indexing.py)) |
| **Compteurs de liens** | Deux nombres par lien : nombre d’essais, nombre de succès | `LinkCounter` ([`graph.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/graph.py)) |
| **Au plus 64 observations d’exemple** | Exemples stockés sous forme de nombres ; servent si le concept doit être divisé ou fusionné | `active_sample`, `reservoir_quota = 64` ([`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py)) |
| **Au plus 20 épisodes** | Quand et dans quelle scène le concept a été vu pour la dernière fois | `episodes`, `episode_capacity = 20` ([`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py)) |

- Cette liste ne contient **aucun poids entraîné par rétropropagation** ; toutes les valeurs sont des **compteurs et des sommes**. Une nouvelle observation est ajoutée aux compteurs concernés.
- Le nom (« kupa », tasse) est une **étiquette** attachée à l’identifiant ; l’identifiant lui-même est un numéro permanent et sans signification.
- Selon la spécification, les statistiques proviennent des compteurs et non de l’échantillon ; supprimer un exemple ne les altère pas (§10.2). Dans le code, les compteurs sont entiers (`n`, `s1`, `s2` par dimension), si bien que l’ordre des ajouts et retraits ne modifie pas le résultat.

Quand la tasse est montrée à nouveau, l’œil produit une nouvelle suite de 64 nombres ; elle est acheminée, d’après les enveloppes, jusqu’au nœud « tasse », qui vérifie si elle correspond nettement mieux à sa moyenne et à sa dispersion qu’une image ordinaire n’appartenant à aucun concept. Si oui, la réponse est **« kupa »**, sinon **« Je ne reconnais pas cela »**. Le système **ne mémorise pas une image** ; il conserve un résumé de l’aspect habituel et de sa variabilité – c’est pourquoi la tasse est reconnue même sous un angle un peu différent.

**Persistance :** en fonctionnement, tous les nœuds sont en mémoire vive ; après chaque présentation, tout le réseau est écrit dans **un seul fichier** (l’article le nomme `durum.pkl` ; le dispositif avec ResNet utilise `goz_durum.pkl`). L’écriture est atomique : d’abord dans un fichier temporaire, puis remplacement du fichier principal par `os.replace`, de sorte qu’une coupure de courant n’abîme pas la sauvegarde précédente. Lors d’un test de fermeture forcée puis de redémarrage, **concepts, noms et réponses sont restés strictement identiques**. Le fichier est petit, car il ne contient aucune image : **88 Ko** après la première présentation, **114 Ko** après 48, **4 à 5 Mo** après 20 000 présentations synthétiques. Le dispositif fonctionne sur un **ordinateur ordinaire sans carte graphique**. Pour en savoir plus : [Eye: ResNet and Memory](EN-Vision-Eye-and-Memory) (en anglais).

> **« Décentralisé »** qualifie aujourd’hui **l’architecture, pas le matériel** : aucun nœud ne voit l’ensemble du réseau, mais tous s’exécutent comme une simulation dans un seul programme sur un seul ordinateur et sont écrits dans un seul fichier. La structure se prête à une répartition future sur plusieurs machines ; cela **n’a pas encore été fait**.

## Voir aussi

- [Accueil](FR-Home) · [Architecture](FR-Architecture) · [Prise en main](FR-Getting-Started) · [Résultats et limites](FR-Results-and-Limitations)
- En anglais : [Eye: ResNet and Memory](EN-Vision-Eye-and-Memory) · [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) · [Use Cases](EN-Use-Cases) · [Glossary](EN-Glossary) · [References](EN-References)
