# Prédicteur des chances de gagner à Clash Royale

> Projet 2 — INF1007, automne 2026
> Équipe : Justin Arseneault (2534578), Louis Emery (2534613)
> Dépôt : https://github.com/Justin-Becky/projet_2_ml

## Description

Clash Royale est un jeu en un contre un où chaque joueur affronte l'autre avec un deck de 8 cartes.
Notre application permet à un joueur de composer son deck et celui de son adversaire, de régler le niveau
de chaque carte et le taux de victoire (winrate) des deux joueurs, puis d'obtenir **la probabilité que le joueur A
gagne la partie**.

L'application comporte trois onglets :

- **Entrainement** : statistiques de chaque modèle sauvegardé (temps, nombre de lignes, score), graphique qui compare
  les modèles, matrice de confusion du modèle choisi et bouton **TRAIN** pour le ré-entraîner ;
- **Prédiction** : choix des 16 cartes en cliquant sur leurs images, niveaux (◀ ▶, de 1 à 16), winrates
  (0 à 100 %), choix du modèle, bouton « Prédire » et historique des prédictions ;
- **Comparaison joueur** : graphiques d'analyse des 200 000 parties (répartition de la cible, effet de l'écart de
  winrate et de l'écart de niveau, cartes les plus jouées, cartes qui gagnent le plus et le moins).

## Jeu de données

| Élément | Détail |
|---|---|
| Nom | Clash-Royale-Matchups-June2026 |
| Source | https://www.kaggle.com/datasets/jackmangione/clash-royale-matchups-june2026/data |
| Licence | CC BY-NC-SA 4.0 (usage non commercial, partage dans les mêmes conditions) |
| Fichiers bruts | 6 fichiers `2026-06-21_0.parquet` à `_5.parquet` (737 280 lignes et 36 colonnes chacun, environ 300 Mo, non inclus dans le dépôt) |
| Fichier utilisé | `donnees/data_set_final.parquet` : 200 000 parties enrichies, inclus dans le dépôt |

Le fichier dérivé `donnees/data_set_final.parquet` est distribué sous la même licence CC BY-NC-SA 4.0.
Le dépassement de la limite de 50 000 lignes de l'énoncé a été autorisé par le professeur (voir `DECISIONS.md`).

### Préparation des données

1. **Enrichissement** (`src/donnes.py`) : pour chaque joueur des 200 000 premières parties du fichier brut, nous
   récupérons son taux de victoire avec l'API officielle de Clash Royale (8 requêtes en parallèle, résultats gardés
   dans un cache JSON pour ne pas refaire les appels).
2. **Cible équilibrée** : dans les données brutes, le gagnant est toujours le premier joueur. Pour une partie sur
   deux, tirée au hasard, nous échangeons les deux joueurs et leurs cartes. La cible `Joueur_A_gagne` est ainsi
   équilibrée : 100 181 victoires de A contre 99 819 de B (50,1 % / 49,9 %).
3. **Nettoyage** : les 362 parties dont un winrate est manquant (joueur introuvable dans l'API) sont retirées
   (`dropna`). Les colonnes de texte (identifiants des joueurs, date, mode de jeu) ne sont pas données au modèle.

### Graphiques d'exploration

`python analyse.py` (depuis `src/`) enregistre les graphiques d'analyse dans `graphiques/` avec `savefig`
(répartition de la cible, effet de l'écart de winrate et de l'écart de niveau, cartes les plus jouées, cartes qui
gagnent le plus et le moins). Les mêmes graphiques sont affichés dans l'onglet **Comparaison joueur**.

![Victoires du joueur A selon l'écart de niveau moyen des cartes](graphiques/ecart_niveau.png)

Avec plus de 2 niveaux de cartes d'avance en moyenne, le joueur A gagne 90 % de ses parties ; avec plus de 2 niveaux
de retard, seulement 13 %. Le niveau des cartes est la variable qui sépare le plus les gagnants des perdants.

### Variables

| Colonnes | Type | Description |
|---|---|---|
| `Joueur_A_carte_1` à `_8`, `Joueur_B_carte_1` à `_8` | Catégorielle (numéro de carte, 0 à 175) | Les 8 cartes du deck de chaque joueur |
| `Joueur_A_niveau_carte_1` à `_8`, `Joueur_B_niveau_carte_1` à `_8` | Numérique (1 à 16) | Niveau de chaque carte |
| `Joueur_A_winrate`, `Joueur_B_winrate` | Numérique (0 à 1) | Taux de victoire de chaque joueur (API) |
| `Joueur_A_gagne` | Booléen | **Cible** : vrai si le joueur A gagne |
| `Joueur_A`, `Joueur_B`, `Date`, `game_mode` | Texte | Identifiants des joueurs, date et mode de jeu : non utilisés par le modèle ni affichés |

### Régénérer le jeu de données (facultatif)

Le fichier final est déjà dans le dépôt. Pour le recréer :

1. Télécharger `2026-06-21_1.parquet` sur Kaggle (lien ci-dessus) et le placer dans `donnees/`.
2. Créer un compte sur https://developer.clashroyale.com/, aller dans **My Account** et créer une clé.
3. Mettre `45.79.218.79` comme adresse IP autorisée (c'est le proxy `proxy.royaleapi.dev`, qui permet d'utiliser la
   clé quelle que soit votre adresse IP).
4. Créer `src/variables_secretes.py` contenant `CR_API_KEY = "votre clé"` (ce fichier est ignoré par Git).
5. Supprimer `donnees/data_set_final.parquet`, puis lancer l'application : `main.py` le recrée.

## Installation

Python 3.12 est recommandé (version utilisée par la CI). L'onglet Entrainement utilise `grouped_bar`, qui demande
**Matplotlib 3.11 ou plus** (indiqué dans `requirements.txt`).

```bash
git clone https://github.com/Justin-Becky/projet_2_ml.git
cd projet_2_ml
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Sous macOS ou Linux, remplacer la 4e ligne par `source .venv/bin/activate`.

## Lancement

À lancer depuis le dossier `src/` (les images de l'interface sont chargées par rapport à ce dossier) :

```bash
cd src
python main.py
```

Au lancement, `main.py` vérifie que `donnees/data_set_final.parquet` existe, charge les modèles déjà sauvegardés dans
`modeles/` (5 000, 20 000, 100 000 et 200 000 parties) sans les ré-entraîner, puis ouvre la fenêtre en plein écran.
Pour ré-entraîner un modèle : onglet **Entrainement**, choisir le modèle, bouton **TRAIN**.

## Structure du code

```
projet_2_ml/
├── src/
│   ├── main.py          # point d'entrée : vérifie les données, charge les modèles, ouvre la fenêtre
│   ├── config.py        # constantes : chemins, liste des cartes, noms des colonnes
│   ├── donnes.py        # enrichissement des données avec l'API (winrates) et mélange des joueurs
│   ├── modele.py        # entraînement, évaluation, prédiction, validation, sauvegarde et métadonnées
│   ├── analyse.py       # calculs, graphiques d'analyse des parties et enregistrement en PNG
│   ├── exceptions.py    # exceptions personnalisées
│   ├── historique.py    # écriture et lecture de l'historique des prédictions (CSV)
│   ├── interface.py     # fenêtre principale, onglets et graphiques d'analyse
│   ├── deck.py          # construction des deux decks (cartes, cases, niveaux)
│   ├── prediction.py    # panneau de prédiction et fenêtre d'historique
│   ├── entraineur.py    # onglet Entrainement (statistiques, graphiques, ré-entraînement)
│   ├── scroll.py        # zone défilante
│   └── images/          # images des 176 cartes et de l'interface
├── tests/               # tests pytest (données, modèle, analyse, historique)
├── donnees/             # data_set_final.parquet (+ historique.csv, créé à l'usage)
├── graphiques/          # graphiques d'exploration en PNG (savefig, produits par analyse.py)
├── modeles/             # modèles .joblib + métadonnées .json
└── pytest.ini           # configuration de pytest (src/ ajouté au chemin)
```

### Classes principales

| Classe | Fichier | Rôle |
|---|---|---|
| `RegressionLineaire` | `modele.py` | Modèle (pipeline `StandardScaler` + `LogisticRegression`) : entraînement, score, matrice de confusion, prédiction, validation des saisies, sauvegarde et métadonnées. Malgré son nom, c'est une **régression logistique**. |
| `CarteBase` | `deck.py` | Classe parente **abstraite** des images de cartes (nom, index, clic, `__str__`, `__repr__`). Méthode abstraite `scale_pix`. |
| `Carte`, `CaseDeck` | `deck.py` | Classes enfants de `CarteBase` : une carte de la liste (survol, gris) et une case du deck (niveau). Chacune redéfinit `scale_pix` (polymorphisme). |
| `DeckPanel`, `CreationDeck`, `ControleNiveau` | `deck.py` | Un deck de 8 cases, l'onglet Prédiction complet et les boutons de niveau |
| `PanneauPrediction`, `FenetreHistorique` | `prediction.py` | Saisie, prédiction, messages d'erreur et historique |
| `Entraineur`, `TrainWorker` | `entraineur.py` | Onglet Entrainement ; l'entraînement tourne dans un fil séparé (`QThread`) pour ne pas figer la fenêtre |
| `MainWindow`, `Canevas` | `interface.py` | Fenêtre principale et graphiques Matplotlib intégrés |
| `ProjetError`, `DonneeInvalideError`, `ModeleIntrouvableError` | `exceptions.py` | Exceptions du projet : une saisie invalide affiche un message au lieu de faire planter l'application |

## Résultats du modèle

- **Modèle** : régression logistique (`C=0.01`), variables mises à l'échelle avec `StandardScaler`.
- **Séparation** : 80 % entraînement, 20 % test, `random_state=42`.
- **Métrique** : **exactitude** (proportion de parties dont le gagnant est bien prédit). La cible étant équilibrée,
  l'exactitude n'est pas trompeuse et se comprend facilement.
- **Référence** : prédire toujours la classe la plus fréquente donne **50,1 %** (cible équilibrée).

| Modèle | Parties de test | Exactitude | Temps d'entraînement |
|---|---|---|---|
| Référence (classe majoritaire) | — | 50,1 % | — |
| `regression_5000` | 1 000 | 67,0 % | 0,16 s |
| `regression_20000` | 4 000 | 68,8 % | 0,17 s |
| `regression_100000` | 20 000 | 68,2 % | 0,23 s |
| `regression_200000` | 40 000 | 67,6 % | 0,37 s |

Matrice de confusion de `regression_200000` (40 000 parties de test) :

| | Prédit : B gagne | Prédit : A gagne |
|---|---|---|
| **Réel : B gagne** | 13 470 | 6 501 |
| **Réel : A gagne** | 6 452 | 13 505 |

**Analyse** :

- Tous les modèles battent nettement la référence (environ +18 points).
- Le modèle se trompe dans environ **1 partie sur 3**. Les deux types d'erreurs sont presque égaux (6 501 et 6 452) :
  il ne favorise ni le joueur A ni le joueur B.
- **Ajouter des données n'aide presque plus** au-delà de 20 000 parties : l'exactitude reste autour de 68 %.
- Les graphiques d'analyse montrent ce qui compte le plus : avec plus de 2 niveaux de cartes d'avance en moyenne,
  A gagne 90 % du temps ; avec plus de 20 points de winrate d'avance, 81 %. Ce sont des corrélations, pas des causes.

**Limites** :

- Les numéros de cartes sont traités comme des nombres : pour le modèle, la carte 120 est « plus grande » que la
  carte 3, ce qui n'a pas de sens. Un encodage par carte (one-hot) serait plus juste.
- Les winrates ont été récupérés en novembre pour des parties jouées en juin : ils incluent peut-être ces mêmes
  parties et ne reflètent pas exactement le niveau du joueur au moment de la partie.
- L'issue d'une partie dépend aussi de la façon de jouer, que les données ne contiennent pas.
- Une carte absente des données d'entraînement est refusée par l'application plutôt que de donner une prédiction
  sans valeur.

## Tests et couverture

À lancer depuis la racine du projet :

```bash
python -m pytest -v
python -m coverage run --source=src -m pytest
python -m coverage report
```

27 fonctions de test (31 cas avec `parametrize`), sur la logique et non sur l'interface :

- `test_donnees.py` (5) : critères du jeu de données (colonnes, taille, cible équilibrée, bornes des valeurs,
  cartes connues de l'interface) ;
- `test_modele.py` (16) : entraînement, score meilleur que le hasard, prédiction, validation des saisies (cas limites
  et `pytest.raises`), sauvegarde et rechargement (`pytest.approx`), métadonnées, méthodes spéciales ;
- `test_analyse.py` (3) : statistiques des cartes et effet de l'écart de winrate ;
- `test_historique.py` (3) : ajout et lecture de l'historique, fichier absent.

Les tests entraînent un modèle sur 5 000 parties du vrai jeu de données et n'écrivent jamais dans `modeles/`
(dossier temporaire).

**Couverture** (`coverage report`) : **18 %** sur l'ensemble de `src/`, **72 %** sur les modules de logique
(`modele.py` 93 %, `historique.py` 100 %, `exceptions.py` 100 %, `config.py` 100 %, `analyse.py` 40 %).
Les fichiers d'interface graphique (`deck.py`, `interface.py`, `prediction.py`, `entraineur.py`, `scroll.py`), `main.py`
et `donnes.py` (appels à l'API) ne sont pas testés, comme le permet l'énoncé (tests hors interface).

L'intégration continue (`.github/workflows/tests.yml`) lance les tests et la couverture à chaque push, avec Python 3.12.

## Outil du chapitre 7

Une **lambda sert de clé de tri** dans `lister_modeles` (`modele.py`) et `remplir_modeles` (`prediction.py`) :
`key=lambda nom: (len(nom), nom)` trie les modèles par longueur puis par ordre alphabétique, ce qui place
`regression_5000` avant `regression_20000`.

## Documentation consultée

- pandas : [10 minutes to pandas](https://pandas.pydata.org/docs/user_guide/10min.html) et
  [read_parquet](https://pandas.pydata.org/docs/reference/api/pandas.read_parquet.html)
- scikit-learn : [LogisticRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html)
  et [confusion_matrix](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.confusion_matrix.html)
- PySide6 : [Qt for Python](https://doc.qt.io/qtforpython-6/)
- Matplotlib : [Embedding in Qt](https://matplotlib.org/stable/gallery/user_interfaces/embedding_in_qt_sgskip.html)
  et [grouped_bar](https://matplotlib.org/3.11.0/api/_as_gen/matplotlib.pyplot.grouped_bar.html)
- pytest : [documentation officielle](https://docs.pytest.org/)
- API Clash Royale : https://developer.clashroyale.com/

## Utilisation de l'IA

Voir [`JOURNAL_IA.md`](JOURNAL_IA.md). Les décisions du projet sont dans [`DECISIONS.md`](DECISIONS.md).