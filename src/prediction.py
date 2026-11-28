import glob
import os

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QGridLayout, QLabel, QPushButton, QSpinBox, QWidget, QDialog, QVBoxLayout, \
    QTableWidget, QTableWidgetItem, QHeaderView

from modele import RegressionLogistique
from config import dossier_modeles
from historique import COLONNES_HISTORIQUE, ajouter_prediction, creer_entree, lire_historique
from exceptions import ProjetError


class PanneauPrediction(QWidget):
    """
    Panneau sous les decks : choix du modèle, winrate des deux joueurs, bouton Prédire et résultat.
    Il lit les cartes et les niveaux directement dans les deux DeckPanel.
    """
    def __init__(self, deck_panel_a, deck_panel_b):
        super().__init__()
        self.deck_panel_a = deck_panel_a
        self.deck_panel_b = deck_panel_b
        # Les modèles déjà chargés, pour ne pas relire le fichier à chaque prédiction
        self.modeles = {}

        layout = QGridLayout(self)

        # Première ligne, le choix du modèle
        layout.addWidget(QLabel("Modèle :"), 0, 0)
        self.choix_modele = QComboBox()
        layout.addWidget(self.choix_modele, 0, 1, 1, 3)

        # Deuxième ligne, le winrate des deux joueurs
        layout.addWidget(QLabel("Winrate joueur A :"), 1, 0)
        self.winrate_a = self.creer_winrate()
        layout.addWidget(self.winrate_a, 1, 1)
        layout.addWidget(QLabel("Winrate joueur B :"), 1, 2)
        self.winrate_b = self.creer_winrate()
        layout.addWidget(self.winrate_b, 1, 3)

        # Troisième lige, le bouton pour prédire
        self.bouton_predire = QPushButton("Prédire")
        self.bouton_predire.clicked.connect(self.predire)
        layout.addWidget(self.bouton_predire, 2, 0, 1, 4)

        # La quartrième ligne pour les messages d'erreurs et les résultats
        self.bouton_historique = QPushButton("Voir l'historique")
        self.bouton_historique.clicked.connect(self.ouvrir_historique)
        layout.addWidget(self.bouton_historique, 3, 0, 1, 4)
        self.resultat = QLabel("Mets 8 cartes dans chaque deck, puis clique sur Prédire.")
        self.resultat.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.resultat.setWordWrap(True)
        layout.addWidget(self.resultat, 4, 0, 1, 4)

        self.remplir_modeles()

    def ouvrir_historique(self):
        """Ouvre la fenêtre de l'historique des prédictions."""
        FenetreHistorique(self).exec()

    @staticmethod
    def creer_winrate():
        """
        Une case pour entrer un winrate en pourcentage (50 % par défaut).
        Retourne le winrate
        """
        winrate = QSpinBox()
        winrate.setRange(0, 100)
        winrate.setValue(50)
        winrate.setSuffix(" %")
        return winrate

    def remplir_modeles(self):
        """Met dans la liste tous les fichiers .joblib du dossier des modèles"""
        fichiers = glob.glob(os.path.join(dossier_modeles, "*.joblib"))
        # Trier par longueur puis par nom met regression_5000 avant regression_20000
        for fichier in sorted(fichiers, key=lambda f: (len(f), f)):
            nom = os.path.splitext(os.path.basename(fichier))[0]
            self.choix_modele.addItem(nom, fichier)

        if self.choix_modele.count() == 0:
            self.choix_modele.addItem("Aucun modèle : entraîne-en un d'abord")
            self.bouton_predire.setEnabled(False)

    def modele_choisi(self) -> RegressionLogistique:
        """Charge le modèle choisi la première fois, puis le garde en mémoire."""
        fichier = self.choix_modele.currentData()
        if fichier not in self.modeles:
            self.modeles[fichier] = RegressionLogistique.load(fichier)
        return self.modeles[fichier]

    def predire(self):
        """
        Lit les deux decks et les winrates, demande la probabilité au modèle choisi, affiche le résultat
        et l'ajoute à l'historique. Affiche un message clair (jamais de plantage) si une saisie est invalide.
        """
        try:
            cartes_a, niveaux_a = self.deck_panel_a.cartes_et_niveaux()
            cartes_b, niveaux_b = self.deck_panel_b.cartes_et_niveaux()
            modele = self.modele_choisi()
            # Les spinbox sont en %, le modèle a été entraîné avec des winrates entre 0 et 1
            proba_a = modele.predict(self.winrate_a.value() / 100, cartes_a, niveaux_a,
                                     self.winrate_b.value() / 100, cartes_b, niveaux_b)
        except ProjetError as erreur:
            self.resultat.setText(f"Impossible de prédire : {erreur}")
            return

        favori = "Joueur A" if proba_a >= 0.5 else "Joueur B"
        self.resultat.setText(
            f"{favori} favori. A : {proba_a:.0%}, B : {1 - proba_a:.0%} "
            f"(modèle {modele.nom}, exactitude {modele.score:.1%})"
        )

        entree = creer_entree(modele.nom, self.winrate_a.value() / 100, cartes_a, niveaux_a,
                              self.winrate_b.value() / 100, cartes_b, niveaux_b, proba_a)
        try:
            ajouter_prediction(entree)
        except OSError:
            self.resultat.setText(self.resultat.text() + "\n(Historique non enregistré)")


class FenetreHistorique(QDialog):
    """Petite fenêtre qui affiche toutes les prédictions enregistrées dans historique.csv."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Historique des prédictions")
        self.resize(900, 400)

        layout = QVBoxLayout(self)
        lignes = lire_historique()

        if not lignes:
            layout.addWidget(QLabel("Aucune prédiction pour l'instant."))
            return

        tableau = QTableWidget(len(lignes), len(COLONNES_HISTORIQUE))
        tableau.setHorizontalHeaderLabels(COLONNES_HISTORIQUE)
        for i, ligne in enumerate(lignes):
            for j, colonne in enumerate(COLONNES_HISTORIQUE):
                tableau.setItem(i, j, QTableWidgetItem(ligne[colonne]))
        tableau.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        tableau.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(tableau)
