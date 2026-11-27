import pytest

from historique import ajouter_prediction, creer_entree, lire_historique

CARTES = [1, 2, 3, 4, 5, 6, 7, 8]
NIVEAUX = [11] * 8


def test_lire_historique_fichier_absent_renvoie_liste_vide(tmp_path):
    """Cas limite : aucune prédiction encore faite, pas de plantage."""
    assert lire_historique(str(tmp_path / "historique.csv")) == []


def test_ajouter_puis_lire_la_plus_recente_en_premier(tmp_path):
    """Cas usuel : deux prédictions ajoutées, relues dans l'ordre inverse (la plus récente d'abord)."""
    fichier = str(tmp_path / "historique.csv")
    ajouter_prediction(creer_entree("m1", 0.6, CARTES, NIVEAUX, 0.4, CARTES, NIVEAUX, 0.7), fichier)
    ajouter_prediction(creer_entree("m2", 0.4, CARTES, NIVEAUX, 0.6, CARTES, NIVEAUX, 0.2), fichier)

    lignes = lire_historique(fichier)
    assert len(lignes) == 2
    assert lignes[0]["modele"] == "m2"
    assert lignes[1]["favori"] == "Joueur A"
    assert float(lignes[0]["proba_a"]) == pytest.approx(0.2)


def test_creer_entree_proba_exactement_50_pourcent():
    """Cas limite : à 50 % pile, le joueur A est considéré favori, et les listes deviennent du texte."""
    entree = creer_entree("m", 0.5, CARTES, NIVEAUX, 0.5, CARTES, NIVEAUX, 0.5)
    assert entree["favori"] == "Joueur A"
    assert entree["cartes_a"] == "1 2 3 4 5 6 7 8"
