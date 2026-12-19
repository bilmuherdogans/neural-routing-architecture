🌐 [Türkçe](TR-Ana-Sayfa) · [English](EN-Home) · [Deutsch](DE-Home) · **Français** · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)

# Prise en main

Cette page résume l’installation, les tests et l’utilisation du dispositif caméra. Elle s’appuie sur les pages turques [TR-Kurulum-ve-Testler](TR-Kurulum-ve-Testler) et [TR-Kamera-Duzenegi-Kullanim-Kilavuzu](TR-Kamera-Duzenegi-Kullanim-Kilavuzu) ; versions plus détaillées en anglais : [Installation and Testing](EN-Installation-and-Testing) et [Webcam Demo Guide](EN-Webcam-Demo-Guide).

Le dépôt est un prototype de recherche (TRL 3). Les dépendances figurent dans `requirements.txt` (cœur) et `requirements-demo.txt` (dispositif caméra) ; le code se trouve sous `src/` et s’installe comme paquet grâce à `pyproject.toml` ; il n’y a pas d’intégration continue. L’interface du dispositif caméra est en turc ; les boutons sont cités ci-dessous dans l’original turc, suivi d’une traduction française entre parenthèses.

## 1. Prérequis

| Composant | Pour quoi faire | Remarque |
|---|---|---|
| Python 3.11 ou plus récent | Tout | Développé et testé avec Python 3.13 ; les commandes de cette page ont été essayées avec Python 3.13.7 |
| `numpy`, `scipy` | Cœur `src/nra/`, méthodes de comparaison, cœur des dispositifs caméra | Obligatoire |
| `pytest` | `tests/` et `src/comparison/tests/` | Pour les tests |
| `matplotlib` | Générateurs de figures et d’article | Uniquement pour les figures |
| `torch`, `torchvision`, `Pillow` | Œil ResNet-50 (`apps/webcam-demo/eye.py`, `eye_server.py`, port 8766) et scripts de mesure produisant des images | Uniquement pour le dispositif avec œil ; la version CPU suffit (essayé avec `torch 2.10.0+cpu`, `torchvision 0.25.0+cpu`) |
| `resnet50-0676ba61.pth` | Poids de ResNet-50 | Absent du dépôt ; téléchargement ci-dessous |
| `concept_formation==0.3.9`, `faiss-cpu==1.16.0` | Uniquement la vérification croisée des méthodes de comparaison (`src/comparison/crosscheck/`) | Facultatif ; installé dans `src/comparison/_vendor/` |

L’ancien dispositif à huit caractéristiques (`apps/webcam-demo/server.py`, port 8765) ne requiert aucune dépendance externe hormis la bibliothèque standard, numpy, scipy et le paquet `nra` du dépôt.

## 2. Installation

PowerShell (Windows) :

```powershell

**Langue de l’interface.** Les deux pages ont un sélecteur de langue en haut à droite : Türkçe, English, Deutsch, Français, Español, 中文, العربية (de droite à gauche), 日本語. Le navigateur mémorise le choix. Seul l’affichage change : ce que vous apprenez au système, la mémoire et le serveur sont identiques dans toutes les langues, et les noms saisis s’affichent tels quels.
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
# Uniquement pour le dispositif avec l'œil ResNet-50 :
python -m pip install -r requirements-demo.txt
```

bash (Linux, macOS, Git Bash) :

```bash
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
# Uniquement pour le dispositif avec l'œil ResNet-50 :
python -m pip install -r requirements-demo.txt
```

Le code se trouve sous `src/` (`src/nra/`, `src/comparison/`). `python -m pip install -e .` installe les deux paquets en mode modifiable, si bien que `python -m nra.…` et `python -m comparison.…` fonctionnent. Lancez les commandes depuis la racine du dépôt pour que les chemins de sortie comme `results/…` soient corrects. `python -m pytest` exécute les tests du cœur (`tests/`) et ceux de la comparaison (`src/comparison/tests/`).

Si la console Windows renvoie une erreur de page de code sur les caractères turcs, passez la sortie en UTF-8 :

```powershell
$env:PYTHONIOENCODING = "utf-8"
```

```bash
export PYTHONIOENCODING=utf-8
```

Les exécutions de comparaison ont été faites avec `PYTHONDONTWRITEBYTECODE=1` (pour ne rien écrire dans `src/nra/__pycache__`) ; définissez aussi cette variable si vous voulez les reproduire à l’identique.

### Télécharger les poids de ResNet-50

Le dispositif attend les poids dans `apps/webcam-demo/eye_model/resnet50-0676ba61.pth`. Il s’agit des poids ResNet-50 de torchvision (environ 97,8 Mo ; source `download.pytorch.org`). `eye.py` les lit uniquement avec `torch.load(..., weights_only=True)` et ne réentraîne pas ResNet.

PowerShell :

```powershell
New-Item -ItemType Directory -Force apps/webcam-demo\eye_model | Out-Null
Invoke-WebRequest -Uri https://download.pytorch.org/models/resnet50-0676ba61.pth -OutFile apps/webcam-demo\eye_model\resnet50-0676ba61.pth
Get-FileHash apps/webcam-demo\eye_model\resnet50-0676ba61.pth -Algorithm SHA256
```

bash :

```bash
mkdir -p apps/webcam-demo/eye_model
curl -L -o apps/webcam-demo/eye_model/resnet50-0676ba61.pth https://download.pytorch.org/models/resnet50-0676ba61.pth
sha256sum apps/webcam-demo/eye_model/resnet50-0676ba61.pth
```

torchvision inscrit les huit premiers caractères de l’empreinte SHA-256 dans le nom du fichier ; l’empreinte du fichier téléchargé doit commencer par `0676ba61`. Le fichier de calibration `apps/webcam-demo/eye_calibration_v1.npz` (projection 64×2048, centre et échelle) se trouve dans le dépôt.

### Facultatif : paquets de vérification croisée

Les méthodes de comparaison (COBWEB/CLASSIT et HNSW) sont implémentées dans le projet ; les deux paquets tiers servent seulement à vérifier que cette implémentation n’est pas affaiblie.

```bash
python -m pip install --target src/comparison/_vendor --no-deps concept_formation==0.3.9 faiss-cpu==1.16.0
python src/comparison/crosscheck/check_cobweb.py
python src/comparison/crosscheck/check_hnsw.py
```

## 3. Lancer les tests

Tests du cœur :

```bash
python -m pytest tests
```

- 107 tests : 95 issus de 0.1.0 et 12 pour les extensions 0.2 (`tests/test_ext_v02.py`). Résultat attendu : `107 passed`. Durée variable selon la machine, environ 2,5 minutes (367 secondes dans un autre relevé).
- Ajoutez `-q` pour une sortie plus courte. Un seul fichier : `python -m pytest tests/test_invariants.py -q` (INV-1 … INV-15).

Tests unitaires des méthodes de comparaison (22 tests, environ 20 secondes) :

```bash
python -m pytest src/comparison/tests -q
```

Tests du dispositif caméra :

```bash
cd apps/webcam-demo
python -m unittest test_learning test_api
```

Avec les fichiers du dépôt, le résultat attendu est :

```text
Ran 9 tests
OK (skipped=5)
```

Quatre tests de `test_learning.py` sont ignorés sans l’enregistrement caméra privé `test_data/phone_regression.npz`, et celui de `test_api.py` sans la photo privée `test_data/phone.jpg`. Les tests ne modifient pas la mémoire de l’utilisateur ; les apprentissages sont écrits dans des dossiers temporaires.

## 4. Démarrer le dispositif caméra

> **Pour tester NRA, utilisez l’Œil (ResNet-50) : lancez `python eye_server.py` dans `apps/webcam-demo` (ou double-cliquez sur `start.cmd`), puis ouvrez http://localhost:8766.** Le dispositif à huit nombres du port 8765 est une expérience plus ancienne, conservée pour mémoire ; ce n’est pas celui à tester.

```bash
cd apps/webcam-demo
python eye_server.py      # œil ResNet-50 : http://localhost:8766
python server.py          # ancien dispositif à huit caractéristiques : http://localhost:8765
```

Sous Windows, `apps/webcam-demo\start.cmd` (double-clic) lance le serveur avec œil. Le **port 8766** est recommandé.

| | Œil à huit nombres | Vrai œil (recommandé) |
|---|---|---|
| Adresse | `http://localhost:8765` | `http://localhost:8766` |
| Œil | Le navigateur réduit l’objet à 8 nombres (couleur, luminosité, taille…) | ResNet-50 produit 2048 nombres, réduits à 64 par le dispositif |
| Qui répond | NRA | La réponse principale à l’écran vient de la **mémoire d’exemples** ; la réponse de NRA s’affiche à côté sous forme de note `[NRA: …]` |
| Fichier de mémoire | `apps/webcam-demo/durum.pkl` | `apps/webcam-demo/goz_durum.pkl` |
| Candidats évalués simultanément | 8 au plus | 64 au plus |

- Les deux serveurs sont indépendants ; ce qui est appris dans l’un n’existe pas dans l’autre. Ils peuvent fonctionner en même temps.
- Les serveurs ne sont accessibles que depuis l’ordinateur local (`127.0.0.1` / `::1`) ; le port peut être changé via la variable d’environnement `PORT`.
- Ouvrez la page quand le serveur est prêt ; le chargement du modèle prend quelques secondes. Laissez la fenêtre du serveur ouverte. **N’ouvrez pas le fichier HTML directement** ; passez toujours par l’adresse `localhost`.

## 5. Premier apprentissage (port 8766)

1. Cliquez sur **Kamerayı aç** (« Ouvrir la caméra ») et autorisez l’accès à la caméra. S’il y en a plusieurs, choisissez avec **Kamerayı değiştir** (« Changer de caméra »).
2. Prévoyez un éclairage stable et un fond simple et uni.
3. Videz le champ et cliquez sur **Boş arka planı kaydet** (« Enregistrer le fond vide »). La page trouve l’objet par différence avec cette image vide.
4. Montrez l’objet. La **zone colorée en bleu** doit le recouvrir ; votre bras et votre ombre doivent rester en dehors.
5. Si la zone bleue ne couvre pas l’objet ou déborde sur le support, ouvrez **Ayarlar** (« Réglages ») et déplacez le curseur sous **Mavi alan** (« Zone bleue ») : vers la droite la zone se resserre, vers la gauche elle s’élargit.
6. Saisissez un nom dans le champ **Nesnenin adı** (« Nom de l’objet »), par exemple `kupa`.
7. Cliquez au moins trois fois sur **Göster ve öğret** (« Montrer et apprendre »), en tournant ou déplaçant légèrement l’objet à chaque fois. Il est recommandé d’enseigner 6 à 10 angles, distances et aspects différents sous le même nom.
8. Pour passer à un autre objet, changez le nom. Pour améliorer un objet existant, saisissez de nouveau son nom ou utilisez le bouton **Bu nesneye örnek ekle** (« Ajouter un exemple à cet objet ») sur sa fiche.

Trois exemples constituent un minimum, pas une garantie de reconnaissance sous tous les angles. Dans **Ayarlar** (« Réglages ») → **Sahne** (« Scène »), on peut choisir entre 1 et 30 apprentissages par scène (3 par défaut). Utilisez une seule caméra par leçon : le même objet produit des nombres différents selon la caméra.

## 6. Reconnaître et tester

- **Bu ne?** (« Qu’est-ce que c’est ? ») ne fait qu’interroger, sans rien apprendre. Sur 8766, ce bouton se trouve sous la carte **Öğret** (« Apprendre »).
- Ne testez **pas** avec **Göster ve öğret** : chaque question deviendrait aussi une leçon et fausserait le résultat.

| Réponse | Signification |
|---|---|
| « Tanıyorum: kupa » (« Je reconnais : tasse ») | Une correspondance unique et nette |
| « Emin değilim: A olabilir, ama B de yakın » (« Je ne suis pas sûr : peut-être A, mais B est proche ») | Hésitation entre deux concepts ; pour ne pas apprendre de travers, la rencontre n’est attribuée à aucun |
| « Tanımıyorum » (« Je ne reconnais pas ») | Ne ressemble suffisamment à aucun concept ; normal en début de leçon |
| Note `[NRA: …]` (8766) | La réponse propre de NRA ; la réponse principale vient de la mémoire d’exemples |
| « tanıyorum (geçici) » (« je reconnais (provisoire) », 8766) | Extension 0.2 P3 : NRA signale un concept provisoire après trois présentations cohérentes ; quelques présentations de plus le rendent permanent |

Pour des tests reproductibles, posez chaque question trois fois et notez « combien de bonnes réponses sur 3 ».

**Donner un nom :** sur 8766, le nom saisi est transmis à NRA comme signal « même chose » (extension 0.2 P2) ; les images apprises sous le même nom sont regroupées dans un seul concept. Sans nom, les images semblables sont regroupées automatiquement et peuvent être nommées ensuite dans **Öğrettiğin nesneler** (« Objets que tu as appris »). Mesure : sur le test synthétique de 48 objets, l’exactitude de NRA est passée de 0,333 à 0,875 avec des noms, sans progresser sans nom.

**Reconnaissance continue et apprentissage autonome :** sur 8766, trois cartes sous **Ne yapmak istiyorsun?** (« Que veux-tu faire ? ») choisissent ce que fait la page : **Öğret** (« Apprendre »), **Tanı** (« Reconnaître ») et **Kendi kendine öğren** (« Apprendre seul ») ; choisir une carte ne lance rien : le bouton vert (**Tanımayı başlat** – « Lancer la reconnaissance », **Öğrenmeyi başlat** – « Lancer l’apprentissage ») lance, le même bouton arrête. Avec la carte **Tanı** (sur 8765, la case **Sürekli bak**), un objet entrant dans le champ reçoit une étiquette au bout d’environ une seconde (vert = reconnu, ambre = pas sûr, sombre = non reconnu) ; ce mode n’apprend rien. La carte **Kendi kendine öğren** (« Apprendre seul ») ne fonctionne qu’après **Öğrenmeyi başlat**. Elle enregistre par entrée dans le champ autant d’images que le nombre choisi au-dessus du bouton (1 à 20, 10 par défaut) lorsque la réponse est « Tanımıyorum ». **Elle est irréversible et non sélective :** elle peut apprendre tout ce qui n’est pas reconnu, y compris votre main ou votre bras. Pour tester, utilisez la carte **Tanı**.

**Utiliser dans votre programme :** sous **Başka bir sistemde kullan** (« Utiliser dans un autre système »), ce qui a été appris se télécharge dans un fichier ; voir l’[Integration Guide](EN-Integration-Guide) (en anglais).

**Mode expérience (8766 uniquement) :** le bouton **Deney modu** (« Mode expérience »), sous **Teknik ayrıntılar ve bellek**, lance un test guidé par groupes (KOLAY – « facile », ÇİFT A–D – « paire », BENZER YABANCI – « étranger semblable », FARKLI YABANCI – « étranger différent ») : 12 objets appris en deux tours (72 apprentissages), puis 48 questions pendant lesquelles rien n’est appris. Les résultats sont écrits **uniquement en local**, au format JSON, dans `apps/webcam-demo/deney_kayitlari/`.

**Mémoire :** la mémoire est écrite sur le disque après chaque apprentissage et survit à la fermeture du serveur, du navigateur ou de l’ordinateur. En revanche, le fond vide enregistré n’est pas persistant : enregistrez-le à chaque ouverture de la page. **Tüm öğrenilenleri sil** (« Effacer tout ce qui a été appris », 8766) ou **Her şeyi sil ve baştan başla** (« Tout effacer et recommencer », 8765) supprime la mémoire, le journal et les images de concepts – **de façon irréversible**. Sur 8766, le bouton se trouve sous la liste des objets, dans le cadre **Baştan başla** (« Recommencer »). Pour supprimer un seul objet, utilisez **Bu nesneyi sil** (« Supprimer cet objet ») sur sa carte ; les autres objets restent. Les fichiers d’état sont au format `pickle` ; ne chargez que des fichiers que vous avez créés vous-même.

## 7. Conseils pratiques

- **Gardez un éclairage stable.** La lumière changeante d’une fenêtre fait varier les mesures ; ce qui a été appris le soir peut ne pas être reconnu en journée.
- **Utilisez un fond simple :** table nue, feuille de papier ou mur.
- **Gardez la main hors de la zone bleue.** Lors de l’essai avec une vraie caméra, quand le stylo était dans le poing ou la main bien visible, les deux yeux ne l’ont presque jamais reconnu (1 à 2 bonnes réponses sur 56 questions).
- **Ne commencez pas avec un seul objet.** Montrez en alternance au moins 2 ou 3 objets différents. Reconnaître, c’est distinguer : dans une leçon où seule la main était montrée, 7 présentations sur 24 étaient reconnues ; après l’apprentissage d’un stylo, 19 des mêmes 24 l’étaient (8765).
- **Éloignez les gros objets de la caméra.** Si la zone bleue dépasse le quart de l’image, la page avertit. Dans une leçon où elle couvrait 29 à 60 % de l’image, aucun concept n’est né.
- **Montrez l’objet un peu différemment à chaque fois :** autre angle, autre position, autre distance. Le système reconnaît aussi largement que la diversité qu’il a vue.
- **Les objets fins et brillants sont difficiles.** Un stylo n’occupe qu’une petite part du recadrage (médiane 5,5 %).
- **N’attendez pas de distinction entre objets semblables.** Si l’œil ne voit pas deux objets comme des nombres différents, NRA ne peut pas les séparer.

Limites connues : il n’existe pas de bouton « faux » pour corriger ; une erreur d’apprentissage ne se corrige qu’en effaçant puis en réapprenant. L’œil à huit nombres n’est pas une véritable reconnaissance d’objets. Dans le dispositif à huit nombres, les paramètres sont réduits pour les essais en direct (6 présentations pour un candidat, 8 pour l’épreuve ; valeurs gelées de la spécification : 10 et 30), son comportement n’est donc pas directement comparable aux expériences des rapports.

## 8. Confidentialité

- L’image de la caméra **ne quitte pas votre ordinateur** ; rien n’est envoyé sur Internet.
- Les serveurs ne sont accessibles que via `localhost`.
- Avec le vrai œil, le recadrage 224×224 transmis au modèle n’est pas écrit sur le disque.
- Sont écrits sur le disque : le fichier de mémoire (des nombres), les images de concepts (petits recadrages ; `apps/webcam-demo/resimler/` ou `apps/webcam-demo/goz_resimler/`) et les journaux d’expérience – le tout en local sous `apps/webcam-demo/`.
- Le journal distinct des 2048 caractéristiques est désactivé par défaut. `NRA_LOG_SAMPLES=1` → `apps/webcam-demo/goz_ornekler.f32`, `goz_ornekler.jsonl`
- Si votre visage est entré dans la zone bleue, il figure aussi sur l’image du concept. Vérifiez `resimler/`, `goz_resimler/`, `deney_kayitlari/` et les fichiers `*.pkl` avant tout partage.

## 9. Fichiers absents du dépôt

Les fichiers suivants **ne sont volontairement pas distribués** (données caméra privées, états de mémoire en cours, gros états intermédiaires, paquets installés de l’extérieur) :

| Fichier ou dossier | Contenu | Conséquence |
|---|---|---|
| `apps/webcam-demo/test_data/phone_regression.npz` | Caractéristiques ResNet d’une séquence de téléphone enregistrée (24 apprentissages + 1 requête) | 4 tests caméra ignorés ; certaines mesures « téléphone » de `experiments/v02-measurements/` ne s’exécutent pas |
| `apps/webcam-demo/test_data/phone.jpg` | Photo d’un objet unique | `test_api.py` ignoré |
| `goz_durum.pkl`, `durum.pkl`, `*.bak` | États de mémoire en cours | Les dispositifs démarrent avec une mémoire vide |
| `goz_ornekler.f32`, `goz_ornekler.jsonl` | Le journal distinct des 2048 caractéristiques est désactivé par défaut. | `NRA_LOG_SAMPLES=1` |
| `resimler/`, `goz_resimler/` | Petites images des présentations | Se recréent à l’usage |
| `deney_kayitlari/` | Journaux du mode expérience | — |
| `apps/webcam-demo/eye_model/resnet50-0676ba61.pth` | Poids de ResNet-50 | Téléchargement comme ci-dessus |
| `experiments/v02-measurements/cok_nesne.npz`, `cok_nesne_sinama.npz` | Caractéristiques ResNet de 48 + 12 objets synthétiques | Certains scripts de mesure ne s’exécutent pas ; régénérables avec `multi_object_generate.py` (poids ResNet requis) |
| `results/comparison/<étape>/durum/*.pkl` | États NRA enregistrés par les exécutions de comparaison | Il faut d’abord relancer le travail d’apprentissage |
| `src/comparison/_vendor/` | `faiss-cpu` et `concept_formation` | Seule la vérification croisée est concernée |

Les résultats d’expériences conservés (fichiers JSON, journaux et résumés sous `results/`) sont en revanche dans le dépôt ; les chiffres des rapports peuvent y être relus. Pour reproduire les expériences : [Reproducing Experiments](EN-Reproducing-Experiments) (en anglais).

## Voir aussi

- [Accueil](FR-Home) · [Architecture](FR-Architecture) · [NRA et réseaux de neurones](FR-NRA-vs-Neural-Networks) · [Résultats et limites](FR-Results-and-Limitations)
- En anglais : [Installation and Testing](EN-Installation-and-Testing) · [Webcam Demo Guide](EN-Webcam-Demo-Guide) · [Code Guide](EN-Code-Guide) · [FAQ](EN-FAQ)
