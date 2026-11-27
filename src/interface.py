
from PySide6.QtGui import QIcon, Qt
from PySide6.QtWidgets import QMainWindow, QApplication, QHBoxLayout, QWidget, QTabWidget
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import pandas as pd
from config import TABS_NAME, COLONNES_NIVEAUX, FICHIER_FINALE
from scroll import scroll_area
from deck import CreationDeck
from entraineur import Entraineur
from analyse import charger_parties, toutes_les_figures

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        # <editor-fold desc="Titre et Icon">
        self.window_icon = QIcon("Images/window_icon")
        self.setWindowIcon(self.window_icon)
        self.window_name = "Projet 2 Machine Learning"
        self.setWindowTitle(self.window_name)
        # </editor-fold>

        # <editor-fold desc="Layout">
        self.widget_principal = QWidget()
        self.setCentralWidget(self.widget_principal)
        self.tabs = QTabWidget()
        self.tabs_widget = self.setup_tabs(self.tabs, TABS_NAME)
        self.layout_principal = self.setup_layout(self.widget_principal)
        # </editor-fold>

    def setup_layout(self, widget_principal: QWidget = None) -> QHBoxLayout | None:
        """
        prend un widget_principal

        Construit un layout horizontal contenant QTabWidget() (un widget qui permet d'avoir plusieurs tabs et de se
        déplacer de l'un à l'autre) à gauche et un QVBoxLayout() à droite.

        Met le layout horizontal dans le widget_principal

        Il retourne le QTabWidget et le QVBoxLayout
        """
        if widget_principal is None:
            return None

        layout = QHBoxLayout()

        scroll, contenu_layout = scroll_area()
        self.tabs.addTab(scroll, "Comparaison joueur")

        df = charger_parties()
        for creer_figure in toutes_les_figures(df).values():
            canevas = Canevas(creer_figure)
            canevas.setMinimumHeight(450)
            contenu_layout.addWidget(canevas)

        layout.addWidget(self.tabs)
        widget_principal.setLayout(layout)
        return layout

    @staticmethod
    def setup_tabs(tab_widget: QTabWidget, tabs_rajouter: list):
        """
        Prend en paramètre tab_widget un QTabWidget et lui rajoute les tabs de la liste tabs_rajouter avec chacun le nom
        comme titre et un QVBoxLayout

        Retourne None
        """
        for tab in tabs_rajouter:
            widget = QWidget()
            layout = CreationDeck() if tab == "Prédiction" else Entraineur()
            widget.setLayout(layout)

            if tab == "Prédiction":
                widget.setMaximumSize(600, 1000)
                # La page de l'onglet est un conteneur qui centre le widget horizontalement
                page = QWidget()
                layout_page = QHBoxLayout(page)
                layout_page.addWidget(widget, alignment=Qt.AlignmentFlag.AlignHCenter)
                tab_widget.addTab(page, tab)
            else:
                tab_widget.addTab(widget, tab)

        return tab_widget


class Canevas(FigureCanvas):
    """Affiche une figure Matplotlib dans l'interface."""
    def __init__(self, figure: Figure):
        super().__init__(figure)

    def wheelEvent(self, event):
        # Ignore le wheelEvent pour le laisser au QScrollArea
        event.ignore()


if __name__ == "__main__":
    app = QApplication()
    main_window = MainWindow()
    main_window.show()
    app.exec()
