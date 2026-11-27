"""
Analyse des parties : calculs (pandas et NumPy, sans boucle sur les lignes) et graphiques Matplotlib.

Chaque fonction figure_... reçoit le DataFrame préparé et renvoie une Figure, sans l'afficher ni l'enregistrer :
l'interface l'intègre dans un onglet et exploration.py l'enregistre avec savefig.
"""
import os

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from config import CARTES, FICHIER_FINALE, DOSSIER_GRAPHIQUES

CIBLE = "Joueur_A_gagne"
CARTES_A = [f"Joueur_A_carte_{i}" for i in range(1, 9)]
CARTES_B = [f"Joueur_B_carte_{i}" for i in range(1, 9)]
NIVEAUX_A = [f"Joueur_A_niveau_carte_{i}" for i in range(1, 9)]
NIVEAUX_B = [f"Joueur_B_niveau_carte_{i}" for i in range(1, 9)]

# Tranches pour regrouper les écarts entre les deux joueurs
TRANCHES_WINRATE = [-1, -0.2, -0.1, -0.05, 0, 0.05, 0.1, 0.2, 1]
TRANCHES_NIVEAU = [-16, -2, -1, -0.5, 0, 0.5, 1, 2, 16]
MIN_PARTIES_CARTE = 2000


def charger_parties(fichier: str = FICHIER_FINALE) -> pd.DataFrame:
    """
    Lit le jeu de données, retire les parties incomplètes et ajoute deux colonnes calculées :
    ecart_winrate (winrate de A moins celui de B) et ecart_niveau (niveau moyen des cartes de A moins celui de B).
    """
    df = pd.read_parquet(fichier).dropna()
    df[CIBLE] = df[CIBLE].astype(bool)
    df["ecart_winrate"] = df["Joueur_A_winrate"] - df["Joueur_B_winrate"]
    df["ecart_niveau"] = df[NIVEAUX_A].mean(axis=1) - df[NIVEAUX_B].mean(axis=1)
    return df


def victoires_par_tranche(df: pd.DataFrame, colonne: str, tranches: list[float]) -> pd.DataFrame:
    """
    Regroupe les parties par tranche de la colonne donnée et renvoie, pour chaque tranche,
    le pourcentage de victoires du joueur A et le nombre de parties.
    """
    groupes = df[CIBLE].groupby(pd.cut(df[colonne], tranches), observed=True)
    return pd.DataFrame({"victoires_a": groupes.mean() * 100, "parties": groupes.size()})


def statistiques_cartes(df: pd.DataFrame) -> pd.DataFrame:
    """
    Pour chaque carte : nombre de fois jouée et pourcentage de victoires du joueur qui l'avait dans son deck.

    Calcul vectorisé : on met bout à bout les 8 cartes de A de chaque partie (avec le résultat de A), puis
    les 8 cartes de B (avec le résultat inverse), et on regroupe par carte.
    """
    a_gagne = df[CIBLE].to_numpy()
    cartes = np.concatenate([df[CARTES_A].to_numpy().ravel(), df[CARTES_B].to_numpy().ravel()])
    victoires = np.concatenate([np.repeat(a_gagne, 8), np.repeat(~a_gagne, 8)])

    stats = pd.DataFrame({"carte": cartes, "victoire": victoires}).groupby("carte")["victoire"].agg(["size", "mean"])
    stats.columns = ["parties", "victoires"]
    stats["victoires"] *= 100
    noms = {index: nom for nom, index in CARTES.items()}
    stats["nom"] = stats.index.map(noms)
    return stats


def _barres_victoires(ax, etiquettes: list[str], pourcentages, titre: str, xlabel: str) -> None:
    """Dessine des barres de pourcentage de victoires avec une ligne à 50 % (aucun avantage)."""
    ax.bar(etiquettes, pourcentages, color="tab:blue")
    ax.axhline(50, color="gray", linestyle="--", label="50 % (aucun avantage)")
    ax.set_ylim(0, 100)
    ax.set_title(titre)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Victoires du joueur A (%)")
    ax.legend(loc="upper left")


def figure_repartition_cible(df: pd.DataFrame) -> Figure:
    """Nombre de victoires de A et de B : montre que la cible est équilibrée (ce qui justifie l'exactitude)."""
    comptes = df[CIBLE].value_counts().reindex([True, False])
    figure = Figure(figsize=(6, 4), layout="constrained")
    ax = figure.add_subplot()
    ax.bar(["A gagne", "B gagne"], comptes.to_numpy(), color=["tab:blue", "tab:orange"])
    ax.set_title("Répartition de la variable cible")
    ax.set_xlabel("Résultat de la partie")
    ax.set_ylabel("Nombre de parties")
    return figure


def figure_ecart_winrate(df: pd.DataFrame) -> Figure:
    """Pourcentage de victoires de A selon l'écart de winrate entre les deux joueurs."""
    stats = victoires_par_tranche(df, "ecart_winrate", TRANCHES_WINRATE)
    etiquettes = ["< -20", "-20 à -10", "-10 à -5", "-5 à 0", "0 à 5", "5 à 10", "10 à 20", "> 20"]
    figure = Figure(figsize=(8, 4), layout="constrained")
    _barres_victoires(figure.add_subplot(), etiquettes, stats["victoires_a"],
                      "Le joueur avec le meilleur winrate gagne plus souvent",
                      "Winrate de A moins winrate de B (points de %)")
    return figure


def figure_ecart_niveau(df: pd.DataFrame) -> Figure:
    """Pourcentage de victoires de A selon l'écart de niveau moyen des cartes."""
    stats = victoires_par_tranche(df, "ecart_niveau", TRANCHES_NIVEAU)
    etiquettes = ["< -2", "-2 à -1", "-1 à -0,5", "-0,5 à 0", "0 à 0,5", "0,5 à 1", "1 à 2", "> 2"]
    figure = Figure(figsize=(8, 4), layout="constrained")
    _barres_victoires(figure.add_subplot(), etiquettes, stats["victoires_a"],
                      "Des cartes de plus haut niveau donnent un gros avantage",
                      "Niveau moyen des cartes de A moins celui de B")
    return figure


def figure_cartes_populaires(df: pd.DataFrame, nb: int = 10) -> Figure:
    """Les nb cartes les plus jouées et le pourcentage de victoires de ceux qui les ont."""
    stats = statistiques_cartes(df).nlargest(nb, "parties")
    figure = Figure(figsize=(8, 4.5), layout="constrained")
    ax = figure.add_subplot()
    ax.barh(stats["nom"], stats["victoires"], color="tab:green")
    ax.axvline(50, color="gray", linestyle="--", label="50 %")
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_title(f"Les {nb} cartes les plus jouées")
    ax.set_xlabel("Victoires du joueur qui a la carte (%)")
    ax.set_ylabel("Carte")
    ax.legend(loc="lower right")
    return figure


def figure_meilleures_pires_cartes(df: pd.DataFrame, nb: int = 5) -> Figure:
    """Les nb cartes qui gagnent le plus et le moins souvent (cartes jouées au moins MIN_PARTIES_CARTE fois)."""
    stats = statistiques_cartes(df)
    stats = stats[stats["parties"] >= MIN_PARTIES_CARTE].sort_values("victoires")
    extremes = pd.concat([stats.head(nb), stats.tail(nb)])
    couleurs = ["tab:red"] * nb + ["tab:green"] * nb

    figure = Figure(figsize=(8, 4.5), layout="constrained")
    ax = figure.add_subplot()
    ax.barh(extremes["nom"], extremes["victoires"], color=couleurs)
    ax.axvline(50, color="gray", linestyle="--", label="50 %")
    ax.set_xlim(0, 100)
    ax.set_title(f"Cartes qui gagnent le plus (vert) et le moins (rouge)\n"
                 f"parmi celles jouées au moins {MIN_PARTIES_CARTE} fois")
    ax.set_xlabel("Victoires du joueur qui a la carte (%)")
    ax.set_ylabel("Carte")
    ax.legend(loc="lower right")
    return figure


def toutes_les_figures(df: pd.DataFrame) -> dict[str, Figure]:
    """Renvoie toutes les figures d'analyse, avec un nom de fichier pour chacune."""
    return {
        "repartition_cible": figure_repartition_cible(df),
        "ecart_winrate": figure_ecart_winrate(df),
        "ecart_niveau": figure_ecart_niveau(df),
        "cartes_populaires": figure_cartes_populaires(df),
        "meilleures_pires_cartes": figure_meilleures_pires_cartes(df),
    }

def enregistrer_figures(figures: dict[str, Figure], dossier: str = DOSSIER_GRAPHIQUES) -> list[str]:
    """
    Enregistre chaque figure en PNG (savefig) dans le dossier donné, sous le nom de sa clé.

    Crée le dossier s'il n'existe pas. Renvoie la liste des chemins des fichiers créés.
    """
    os.makedirs(dossier, exist_ok=True)
    chemins = []
    for nom, figure in figures.items():
        chemin = os.path.join(dossier, nom + ".png")
        figure.savefig(chemin, dpi=150)
        chemins.append(chemin)
    return chemins


if __name__ == "__main__":
    for fichier in enregistrer_figures(toutes_les_figures(charger_parties())):
        print("Enregistré :", fichier)
