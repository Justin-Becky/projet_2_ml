import pytest

from analyse import charger_parties, statistiques_cartes, victoires_par_tranche, TRANCHES_WINRATE


@pytest.fixture(scope="module")
def parties():
    return charger_parties()


def test_chaque_partie_compte_16_cartes(parties):
    """Chaque partie apporte 8 cartes par joueur : le total des parties par carte vaut 16 fois le nombre de parties."""
    assert statistiques_cartes(parties)["parties"].sum() == 16 * len(parties)


def test_victoires_par_carte_en_moyenne_50_pourcent(parties):
    """Dans chaque partie, un joueur gagne et l'autre perd : en moyenne pondérée, les cartes gagnent 50 % du temps."""
    stats = statistiques_cartes(parties)
    moyenne = (stats["victoires"] * stats["parties"]).sum() / stats["parties"].sum()
    assert moyenne == pytest.approx(50.0)


def test_meilleur_winrate_gagne_plus_souvent(parties):
    """Résultat attendu de l'analyse : plus l'écart de winrate est grand, plus A gagne (première < dernière tranche)."""
    pourcentages = victoires_par_tranche(parties, "ecart_winrate", TRANCHES_WINRATE)["victoires_a"]
    assert pourcentages.iloc[0] < 50 < pourcentages.iloc[-1]
