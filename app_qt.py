"""
Interface Qt moderne pour Fusée Launcher
Design moderne avec effets de transparence et animations
"""

import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QProgressBar, QListWidget, QFileDialog,
    QMessageBox, QFrame, QGraphicsDropShadowEffect, QListWidgetItem
)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QSize, pyqtSignal, QRect
from PyQt5.QtGui import QIcon, QFont, QPalette, QColor, QPixmap, QPainter, QLinearGradient, QPen, QBrush, QPolygonF, QPolygon

import fusee_launcher as fusee
import mock_arguments
import usb.core


class IconCreator:
    """Crée des icônes personnalisées épurées pour l'application"""
    
    @staticmethod
    def create_folder_icon(size=32, color="#ff0000"):
        """Crée une icône de dossier simple et épurée"""
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        painter.setPen(QPen(QColor(color), 2.5))
        painter.setBrush(QBrush(QColor(color)))
        
        # Onglet du dossier (en haut à gauche)
        painter.drawRoundedRect(6, 9, 10, 5, 2, 2)
        # Corps du dossier
        painter.drawRoundedRect(4, 13, size-8, size-17, 2, 2)
        
        painter.end()
        return QIcon(pixmap)
    
    @staticmethod
    def create_rocket_icon(size=32, color="#ff0000"):
        """Crée une icône de fusée simple et épurée"""
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        painter.setPen(QPen(QColor(color), 2.5))
        painter.setBrush(QBrush(QColor(color)))
        
        # Corps de la fusée (rectangle arrondi au sommet)
        painter.drawRoundedRect(size//2-5, 8, 10, 18, 3, 3)
        # Pointe (triangle)
        points = [QPoint(size//2, 4), QPoint(size//2-6, 8), QPoint(size//2+6, 8)]
        painter.drawPolygon(QPolygon(points))
        # Flammes (petits rectangles en bas)
        painter.setBrush(QBrush(QColor("#ff9900")))
        painter.setPen(QPen(QColor("#ff9900"), 1))
        painter.drawRoundedRect(size//2-4, 26, 3, 4, 1, 1)
        painter.drawRoundedRect(size//2+1, 26, 3, 4, 1, 1)
        
        painter.end()
        return QIcon(pixmap)
    
    @staticmethod
    def create_disk_icon(size=32, color="#cc0000"):
        """Crée une icône de disque simple et épurée"""
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        painter.setPen(QPen(QColor(color), 2.5))
        painter.setBrush(QBrush(QColor(color)))
        
        # Corps du disque
        painter.drawRoundedRect(6, 5, size-12, size-10, 3, 3)
        # Trou au centre (plus petit et épuré)
        painter.setPen(QPen(QColor(color), 1.5))
        painter.setBrush(QBrush(Qt.NoBrush))
        painter.drawEllipse(size//2-5, size//2-4, 10, 8)
        
        painter.end()
        return QIcon(pixmap)
    
    @staticmethod
    def create_star_icon(size=32, color="#ff0000"):
        """Crée une icône d'étoile simple et épurée"""
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        painter.setPen(QPen(QColor(color), 2))
        painter.setBrush(QBrush(QColor(color)))
        
        # Étoile simple : 5 points
        center_x, center_y = size // 2, size // 2
        points = []
        for i in range(10):
            angle = (i * 36 - 90) * 3.14159 / 180
            if i % 2 == 0:
                r = 10
            else:
                r = 5
            import math
            x = center_x + r * math.cos(angle)
            y = center_y + r * math.sin(angle)
            points.append(QPoint(int(x), int(y)))
        
        painter.drawPolygon(QPolygon(points))
        
        painter.end()
        return QIcon(pixmap)
    
    @staticmethod
    def create_plus_icon(size=32, color="#ff0000"):
        """Crée une icône de plus simple et épurée"""
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        pen = QPen(QColor(color), 3)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        
        # Plus simple et épuré
        painter.drawLine(size//2, 6, size//2, size-6)
        painter.drawLine(6, size//2, size-6, size//2)
        
        painter.end()
        return QIcon(pixmap)
    
    @staticmethod
    def create_minus_icon(size=32, color="#ff0000"):
        """Crée une icône de moins simple et épurée"""
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        pen = QPen(QColor(color), 3)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        
        # Moins centré et épuré
        painter.drawLine(6, size//2, size-6, size//2)
        
        painter.end()
        return QIcon(pixmap)
    
    @staticmethod
    def create_search_icon(size=32, color="#ff0000"):
        """Crée une icône de recherche simple et épurée"""
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        painter.setPen(QPen(QColor(color), 2.5))
        painter.setBrush(QBrush(Qt.NoBrush))
        
        # Cercle de la loupe
        painter.drawEllipse(6, 6, 14, 14)
        # Manche simplifié
        painter.drawLine(18, 18, 26, 26)
        
        painter.end()
        return QIcon(pixmap)
    
    @staticmethod
    def create_check_icon(size=32):
        """Crée une icône de validation"""
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Couleur du check
        painter.setPen(QPen(QColor("#00ff00"), 4))
        
        # Dessiner le check
        painter.drawLine(8, size//2, size//2-2, size-10)
        painter.drawLine(size//2-2, size-10, size-6, 8)
        
        painter.end()
        return QIcon(pixmap)
    
    @staticmethod
    def create_theme_icon(size=32, dark_mode=True):
        """Crée une icône de soleil/lune pour le changement de thème"""
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        if dark_mode:
            # Icône de soleil (pour passer en mode clair)
            color = QColor("#ffaa00")
            painter.setPen(QPen(color, 2))
            painter.setBrush(QBrush(color))
            
            # Cercle du soleil
            painter.drawEllipse(size//2-6, size//2-6, 12, 12)
            
            # Rayons
            for i in range(8):
                angle = i * 45
                import math
                x1 = size//2 + int(10 * math.cos(math.radians(angle)))
                y1 = size//2 + int(10 * math.sin(math.radians(angle)))
                x2 = size//2 + int(14 * math.cos(math.radians(angle)))
                y2 = size//2 + int(14 * math.sin(math.radians(angle)))
                painter.drawLine(x1, y1, x2, y2)
        else:
            # Icône de lune (pour passer en mode sombre)
            color = QColor("#ffcc00")
            painter.setPen(QPen(color, 2))
            painter.setBrush(QBrush(color))
            
            # Croissant de lune
            painter.drawEllipse(size//2-8, size//2-8, 16, 16)
            painter.setBrush(QBrush(QColor("#f0f0f0")))
            painter.drawEllipse(size//2-4, size//2-8, 14, 16)
        
        painter.end()
        return QIcon(pixmap)


class ModernButton(QPushButton):
    """Bouton personnalisé avec effets de survol"""
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setMinimumHeight(45)
        self.setCursor(Qt.PointingHandCursor)
        
        # Ombre portée
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)


class GlassWidget(QFrame):
    """Widget avec effet de verre/transparence"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAutoFillBackground(True)
        
        # Ombre portée pour effet de profondeur
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 100))
        shadow.setOffset(0, 5)
        self.setGraphicsEffect(shadow)


class PayloadInjectorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Thème par défaut (sombre)
        self.dark_mode = True
        
        # Chemin des fichiers
        self.favorites_file = self.resource_path("favorites.txt")
        self.favorites = self.load_favorites()
        
        # Ajouter hekate par défaut
        hekate_path = self.resource_path("payloads/hekate.bin")
        if os.path.exists(hekate_path) and hekate_path not in self.favorites:
            self.favorites.insert(0, hekate_path)
            self.save_favorites()
        
        self.payload_path = ''
        self.device_found = False
        self.usb_backend = None
        self.driver_error = None
        
        # Tenter d'initialiser le backend USB
        try:
            self.usb_backend = fusee.HaxBackend.create_appropriate_backend()
        except Exception as e:
            self.driver_error = str(e)
            print(f"⚠️  Warning: USB backend initialization failed: {e}")
            print("The application will start but USB features will be limited.")
            print("\n💡 Solution: Install libusbK driver using Zadig (https://zadig.akeo.ie/)")
        
        self.init_ui()
        self.start_device_detection()
    
    @staticmethod
    def resource_path(filename):
        """Retourne le chemin absolu d'une ressource"""
        if hasattr(sys, '_MEIPASS'):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base_path, filename)
    
    def init_ui(self):
        """Initialise l'interface utilisateur"""
        self.setWindowTitle('Payload Injector - Switch RCM')
        self.setFixedSize(1200, 650)
        
        # Icône de la fenêtre
        icon_path = self.resource_path("icons/icon.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal vertical
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(25, 20, 25, 20)
        main_layout.setSpacing(15)
        
        # En-tête avec titre et bouton de thème
        header_layout = QHBoxLayout()
        
        # Spacer gauche
        header_layout.addStretch()
        
        # Titre avec effet de gradient
        title_label = QLabel('FUSÉE LAUNCHER')
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont('Segoe UI', 36, QFont.Bold))
        header_layout.addWidget(title_label)
        
        # Spacer pour centrer le titre
        header_layout.addStretch()
        
        # Bouton de changement de thème
        self.btn_theme = QPushButton()
        self.btn_theme.setIcon(IconCreator.create_theme_icon(24, self.dark_mode))
        self.btn_theme.setIconSize(QSize(24, 24))
        self.btn_theme.setFixedSize(45, 45)
        self.btn_theme.setCursor(Qt.PointingHandCursor)
        self.btn_theme.setToolTip("Changer de thème")
        self.btn_theme.clicked.connect(self.toggle_theme)
        self.btn_theme.setStyleSheet("""
            QPushButton {
                background: rgba(255, 0, 0, 0.2);
                border: 1px solid rgba(255, 0, 0, 0.3);
                border-radius: 22px;
            }
            QPushButton:hover {
                background: rgba(255, 0, 0, 0.3);
                border: 1px solid rgba(255, 0, 0, 0.5);
            }
        """)
        header_layout.addWidget(self.btn_theme)
        
        main_layout.addLayout(header_layout)
        
        # Section de statut en haut
        status_container = GlassWidget()
        status_layout = QVBoxLayout(status_container)
        status_layout.setContentsMargins(15, 15, 15, 15)
        status_layout.setSpacing(10)
        
        # Barre de progression
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimumHeight(8)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setRange(0, 0)  # Mode indéterminé
        status_layout.addWidget(self.progress_bar)
        
        # Label de statut
        self.status_label = QLabel('Looking for Device...')
        self.status_label.setAlignment(Qt.AlignCenter)
        status_font = QFont('Segoe UI', 14, QFont.Medium)
        self.status_label.setFont(status_font)
        status_layout.addWidget(self.status_label)
        
        main_layout.addWidget(status_container)
        
        # Layout horizontal pour le contenu principal
        content_layout = QHBoxLayout()
        content_layout.setSpacing(15)
        
        # === COLONNE GAUCHE : Payload & Actions ===
        left_container = GlassWidget()
        left_layout = QVBoxLayout(left_container)
        left_layout.setContentsMargins(20, 20, 20, 20)
        left_layout.setSpacing(15)
        
        # Titre de la section
        payload_title = QLabel('PAYLOAD SELECTION')
        payload_font = QFont('Segoe UI', 12, QFont.Bold)
        payload_font.setLetterSpacing(QFont.AbsoluteSpacing, 1)
        payload_title.setFont(payload_font)
        left_layout.addWidget(payload_title)
        
        # Bouton de sélection
        self.btn_select = ModernButton('Select Payload')
        self.btn_select.setIcon(IconCreator.create_folder_icon(28))
        self.btn_select.setIconSize(QSize(28, 28))
        self.btn_select.setMinimumHeight(50)
        self.btn_select.setMaximumHeight(50)
        self.btn_select.clicked.connect(self.select_payload)
        left_layout.addWidget(self.btn_select)
        
        # Affichage du fichier sélectionné
        self.payload_label = QLabel('No payload selected')
        payload_font = QFont('Segoe UI', 11, QFont.Light)
        payload_font.setLetterSpacing(QFont.AbsoluteSpacing, 0.5)
        self.payload_label.setFont(payload_font)
        self.payload_label.setStyleSheet('padding: 15px; border-radius: 5px;')
        self.payload_label.setWordWrap(True)
        self.payload_label.setMinimumHeight(70)
        left_layout.addWidget(self.payload_label)
        
        # Spacer
        left_layout.addStretch()
        
        # Bouton d'injection principal
        self.btn_inject = ModernButton('INJECT PAYLOAD')
        self.btn_inject.setIcon(IconCreator.create_rocket_icon(32, icon_color if 'icon_color' in locals() else "#ffffff"))
        self.btn_inject.setIconSize(QSize(32, 32))
        self.btn_inject.setMinimumHeight(70)
        self.btn_inject.setMaximumHeight(70)
        inject_font = QFont('Segoe UI', 15, QFont.Bold)
        inject_font.setLetterSpacing(QFont.AbsoluteSpacing, 1)
        self.btn_inject.setFont(inject_font)
        self.btn_inject.clicked.connect(self.inject_payload)
        self.btn_inject.setEnabled(False)
        left_layout.addWidget(self.btn_inject)
        
        # Bouton de montage SD
        self.btn_mount = ModernButton('MOUNT SD ON PC')
        self.btn_mount.setIcon(IconCreator.create_disk_icon(28))
        self.btn_mount.setIconSize(QSize(28, 28))
        self.btn_mount.setMinimumHeight(60)
        self.btn_mount.setMaximumHeight(60)
        mount_font = QFont('Segoe UI', 13, QFont.Bold)
        mount_font.setLetterSpacing(QFont.AbsoluteSpacing, 0.5)
        self.btn_mount.setFont(mount_font)
        self.btn_mount.clicked.connect(self.mount_sd)
        self.btn_mount.setEnabled(False)
        left_layout.addWidget(self.btn_mount)
        
        content_layout.addWidget(left_container, 1)
        
        # === COLONNE DROITE : Favoris ===
        right_container = GlassWidget()
        right_layout = QVBoxLayout(right_container)
        right_layout.setContentsMargins(20, 20, 20, 20)
        right_layout.setSpacing(15)
        
        # Titre de la section
        fav_title = QLabel('FAVORITES')
        fav_font = QFont('Segoe UI', 12, QFont.Bold)
        fav_font.setLetterSpacing(QFont.AbsoluteSpacing, 1)
        fav_title.setFont(fav_font)
        right_layout.addWidget(fav_title)
        
        # Liste des favoris
        self.favorites_list = QListWidget()
        self.favorites_list.setMinimumHeight(250)
        self.favorites_list.itemClicked.connect(self.on_favorite_selected)
        right_layout.addWidget(self.favorites_list)
        
        # Boutons de gestion des favoris
        fav_buttons_layout = QHBoxLayout()
        
        self.btn_add_fav = ModernButton('Add')
        self.btn_add_fav.setIcon(IconCreator.create_plus_icon(24))
        self.btn_add_fav.setIconSize(QSize(24, 24))
        self.btn_add_fav.setMinimumHeight(45)
        self.btn_add_fav.setMaximumHeight(45)
        self.btn_add_fav.clicked.connect(self.add_favorite)
        fav_buttons_layout.addWidget(self.btn_add_fav)
        
        self.btn_remove_fav = ModernButton('Remove')
        self.btn_remove_fav.setIcon(IconCreator.create_minus_icon(24))
        self.btn_remove_fav.setIconSize(QSize(24, 24))
        self.btn_remove_fav.setMinimumHeight(45)
        self.btn_remove_fav.setMaximumHeight(45)
        self.btn_remove_fav.clicked.connect(self.remove_favorite)
        fav_buttons_layout.addWidget(self.btn_remove_fav)
        
        right_layout.addLayout(fav_buttons_layout)
        
        content_layout.addWidget(right_container, 1)
        
        main_layout.addLayout(content_layout)
        
        # Appliquer le style
        self.apply_style()
        
        # Mettre à jour la liste des favoris
        self.update_favorites_list()
        
        # Afficher un avertissement si le driver USB n'est pas chargé
        if self.driver_error:
            self.show_driver_warning()
    
    def apply_style(self):
        """Applique le style moderne à l'application"""
        style = """
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0a0a0a, stop:0.5 #1a0000, stop:1 #120000);
            }
            
            QLabel {
                color: #e0e0e0;
            }
            
            QLabel[text="FUSÉE LAUNCHER"] {
                color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ff0000, stop:1 #cc0000);
                padding: 10px;
            }
            
            GlassWidget {
                background: rgba(255, 0, 0, 0.08);
                border: 1px solid rgba(255, 0, 0, 0.2);
                border-radius: 15px;
                backdrop-filter: blur(10px);
            }
            
            ModernButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2a0000, stop:1 #4d0000);
                color: white;
                border: 1px solid rgba(255, 0, 0, 0.3);
                border-radius: 10px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 13px;
            }
            
            ModernButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4d0000, stop:1 #700000);
                border: 1px solid rgba(255, 0, 0, 0.5);
            }
            
            ModernButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1a0000, stop:1 #330000);
            }
            
            ModernButton:disabled {
                background: rgba(50, 50, 50, 0.3);
                color: rgba(255, 255, 255, 0.3);
                border: 1px solid rgba(100, 100, 100, 0.2);
            }
            
            QPushButton[text*="INJECT"] {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ff0000, stop:1 #cc0000);
                border: 1px solid rgba(255, 0, 0, 0.6);
            }
            
            QPushButton[text*="INJECT"]:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ff3333, stop:1 #ff0000);
                border: 1px solid rgba(255, 0, 0, 0.8);
            }
            
            QPushButton[text*="MOUNT"] {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1a0000, stop:1 #330000);
                border: 1px solid rgba(255, 0, 0, 0.4);
            }
            
            QPushButton[text*="MOUNT"]:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #330000, stop:1 #4d0000);
                border: 1px solid rgba(255, 0, 0, 0.6);
            }
            
            QProgressBar {
                border: none;
                border-radius: 4px;
                background: rgba(255, 0, 0, 0.1);
            }
            
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ff0000, stop:1 #cc0000);
                border-radius: 4px;
            }
            
            QListWidget {
                background: rgba(255, 0, 0, 0.05);
                border: 1px solid rgba(255, 0, 0, 0.2);
                border-radius: 8px;
                color: #e0e0e0;
                padding: 5px;
                font-size: 14px;
            }
            
            QListWidget::item {
                padding: 8px;
                border-radius: 5px;
                margin: 2px;
            }
            
            QListWidget::item:hover {
                background: rgba(255, 0, 0, 0.15);
            }
            
            QListWidget::item:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #cc0000, stop:1 #ff0000);
                color: white;
            }
        """
        self.setStyleSheet(style)
    
    def apply_light_style(self):
        """Applique le style clair à l'application"""
        style = """
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #f5f5f5, stop:0.5 #ffffff, stop:1 #f0f0f0);
            }
            
            QLabel {
                color: #2a2a2a;
            }
            
            QLabel[text="FUSÉE LAUNCHER"] {
                color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #cc0000, stop:1 #ff0000);
                padding: 10px;
            }
            
            GlassWidget {
                background: rgba(255, 255, 255, 0.7);
                border: 1px solid rgba(200, 200, 200, 0.5);
                border-radius: 15px;
            }
            
            ModernButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #e0e0e0, stop:1 #d0d0d0);
                color: #2a2a2a;
                border: 1px solid rgba(150, 150, 150, 0.3);
                border-radius: 10px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 13px;
            }
            
            ModernButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #d0d0d0, stop:1 #c0c0c0);
                border: 1px solid rgba(150, 150, 150, 0.5);
            }
            
            ModernButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #c0c0c0, stop:1 #b0b0b0);
            }
            
            ModernButton:disabled {
                background: rgba(200, 200, 200, 0.3);
                color: rgba(100, 100, 100, 0.5);
                border: 1px solid rgba(150, 150, 150, 0.2);
            }
            
            QPushButton[text*="INJECT"] {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ff3333, stop:1 #ff0000);
                color: white;
                border: 1px solid rgba(200, 0, 0, 0.6);
            }
            
            QPushButton[text*="INJECT"]:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ff6666, stop:1 #ff3333);
                border: 1px solid rgba(200, 0, 0, 0.8);
            }
            
            QPushButton[text*="MOUNT"] {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ffcccc, stop:1 #ffaaaa);
                color: #2a2a2a;
                border: 1px solid rgba(200, 0, 0, 0.4);
            }
            
            QPushButton[text*="MOUNT"]:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ffbbbb, stop:1 #ff9999);
                border: 1px solid rgba(200, 0, 0, 0.6);
            }
            
            QProgressBar {
                border: none;
                border-radius: 4px;
                background: rgba(200, 200, 200, 0.3);
            }
            
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ff0000, stop:1 #cc0000);
                border-radius: 4px;
            }
            
            QListWidget {
                background: rgba(255, 255, 255, 0.8);
                border: 1px solid rgba(200, 200, 200, 0.5);
                border-radius: 8px;
                color: #2a2a2a;
                padding: 5px;
                font-size: 14px;
            }
            
            QListWidget::item {
                padding: 8px;
                border-radius: 5px;
                margin: 2px;
            }
            
            QListWidget::item:hover {
                background: rgba(255, 0, 0, 0.1);
            }
            
            QListWidget::item:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ff0000, stop:1 #cc0000);
                color: white;
            }
        """
        self.setStyleSheet(style)
    
    def toggle_theme(self):
        """Bascule entre le thème clair et sombre"""
        self.dark_mode = not self.dark_mode
        
        if self.dark_mode:
            # Mode sombre
            self.apply_style()
            icon_color = "#ffffff"  # Icônes blanches
        else:
            # Mode clair
            self.apply_light_style()
            icon_color = "#000000"  # Icônes noires
        
        # Mettre à jour les icônes des boutons
        self.btn_select.setIcon(IconCreator.create_folder_icon(28, icon_color))
        self.btn_inject.setIcon(IconCreator.create_rocket_icon(32, icon_color))
        self.btn_mount.setIcon(IconCreator.create_disk_icon(28, icon_color))
        self.btn_add_fav.setIcon(IconCreator.create_plus_icon(24, icon_color))
        self.btn_remove_fav.setIcon(IconCreator.create_minus_icon(24, icon_color))
        
        # Mettre à jour les icônes de la liste des favoris
        self.update_favorites_list()
        
        # Mettre à jour l'icône du bouton de thème
        self.btn_theme.setIcon(IconCreator.create_theme_icon(24, self.dark_mode))
        
        # Mettre à jour le style du bouton de thème
        if self.dark_mode:
            self.btn_theme.setStyleSheet("""
                QPushButton {
                    background: rgba(255, 0, 0, 0.2);
                    border: 1px solid rgba(255, 0, 0, 0.3);
                    border-radius: 22px;
                }
                QPushButton:hover {
                    background: rgba(255, 0, 0, 0.3);
                    border: 1px solid rgba(255, 0, 0, 0.5);
                }
            """)
        else:
            self.btn_theme.setStyleSheet("""
                QPushButton {
                    background: rgba(255, 200, 200, 0.5);
                    border: 1px solid rgba(200, 0, 0, 0.3);
                    border-radius: 22px;
                }
                QPushButton:hover {
                    background: rgba(255, 150, 150, 0.6);
                    border: 1px solid rgba(200, 0, 0, 0.5);
                }
            """)
    
    def show_driver_warning(self):
        """Affiche un avertissement si le driver USB n'est pas disponible"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Warning)
        msg.setWindowTitle("USB Driver Required")
        msg.setText("USB Driver Not Found")
        msg.setInformativeText(
            "The libusbK driver is required to communicate with the Nintendo Switch.\n\n"
            "To install the driver:\n"
            "1. Download Zadig from: https://zadig.akeo.ie/\n"
            "2. Plug your Switch in RCM mode\n"
            "3. In Zadig: Options → List All Devices\n"
            "4. Select 'APX' or 'Nintendo Switch'\n"
            "5. Choose 'libusbK' as driver\n"
            "6. Click 'Replace Driver' or 'Install Driver'\n\n"
            "The application will run in limited mode until the driver is installed."
        )
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec_()
        
        # Mettre à jour le label de statut
        self.status_label.setText('USB Driver Not Found - See Help')
        self.status_label.setStyleSheet('color: #ff9800; font-weight: bold;')
    
    def start_device_detection(self):
        """Démarre la détection périodique de la Switch"""
        self.detection_timer = QTimer()
        self.detection_timer.timeout.connect(self.check_device)
        self.detection_timer.start(333)  # Toutes les 333ms
    
    def check_device(self):
        """Vérifie si une Switch est connectée en mode RCM"""
        # Si le backend USB n'est pas disponible, ne pas chercher
        if not self.usb_backend:
            return
            
        device = self.usb_backend.find_device(0x0955, 0x7321)
        
        if device and not self.device_found:
            self.device_found = True
            self.status_label.setText('Device Found!')
            self.progress_bar.setRange(0, 100)
            self.progress_bar.setValue(100)
            
            # Animation de succès
            self.animate_success()
            
        elif not device and self.device_found:
            self.device_found = False
            self.status_label.setText('Looking for Device...')
            self.progress_bar.setRange(0, 0)
        
        self.update_buttons_state()
    
    def animate_success(self):
        """Animation lors de la détection de la Switch"""
        # Simple effet visuel
        original_color = self.status_label.styleSheet()
        self.status_label.setStyleSheet('color: #00ff88; font-weight: bold;')
        
        QTimer.singleShot(1000, lambda: self.status_label.setStyleSheet(original_color))
    
    def select_payload(self):
        """Ouvre le dialogue de sélection de payload"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Payload",
            self.resource_path("payloads"),
            "Binary Files (*.bin);;All Files (*.*)"
        )
        
        if file_path:
            self.payload_path = file_path
            filename = os.path.basename(file_path)
            self.payload_label.setText(f'📄 {filename}\n{file_path}')
            self.update_buttons_state()
    
    def inject_payload(self):
        """Injecte le payload sélectionné"""
        args = mock_arguments.MockArguments()
        args.payload = self.payload_path
        args.relocator = self.resource_path('intermezzo.bin')
        
        try:
            self.status_label.setText('🚀 Injecting payload...')
            QApplication.processEvents()
            
            fusee.do_hax(args)
            
            QMessageBox.information(
                self,
                "Success",
                "Payload injected successfully!\nYour Switch should now boot the payload."
            )
            
        except usb.core.USBError as e:
            if e.errno == 13:
                QMessageBox.warning(
                    self,
                    "USB Permission Denied",
                    "Access denied to USB device.\n\n"
                    "Recommended solution:\n"
                    "1. Create a udev rule:\n"
                    "   sudo nano /etc/udev/rules.d/99-switch.rules\n"
                    '   SUBSYSTEM=="usb", ATTR{idVendor}=="0955", ATTR{idProduct}=="7321", MODE="0666"\n'
                    "2. Reload rules:\n"
                    "   sudo udevadm control --reload-rules\n"
                    "   sudo udevadm trigger\n"
                    "3. Unplug and replug the Switch.\n\n"
                    "If the Switch doesn't respond, it may be patched (incompatible with RCM)."
                )
            else:
                QMessageBox.critical(self, "USB Error", str(e))
                
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        
        finally:
            if self.device_found:
                self.status_label.setText('✅ Device Found!')
    
    def mount_sd(self):
        """Monte la carte SD de la Switch sur le PC"""
        args = mock_arguments.MockArguments()
        args.payload = self.resource_path('memloader.bin')
        args.relocator = self.resource_path('intermezzo.bin')
        
        try:
            self.status_label.setText('💾 Mounting SD card...')
            QApplication.processEvents()
            
            fusee.do_hax(args)
            
            QMessageBox.information(
                self,
                "Success",
                "SD card mounted successfully!\nYou should now see the SD card on your PC."
            )
            
        except usb.core.USBError as e:
            if e.errno == 13:
                QMessageBox.warning(
                    self,
                    "USB Permission Denied",
                    "Access denied to USB device.\n\n"
                    "Recommended solution:\n"
                    "1. Create a udev rule:\n"
                    "   sudo nano /etc/udev/rules.d/99-switch.rules\n"
                    '   SUBSYSTEM=="usb", ATTR{idVendor}=="0955", ATTR{idProduct}=="7321", MODE="0666"\n'
                    "2. Reload rules:\n"
                    "   sudo udevadm control --reload-rules\n"
                    "   sudo udevadm trigger\n"
                    "3. Unplug and replug the Switch."
                )
            else:
                QMessageBox.critical(self, "USB Error", str(e))
                
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        
        finally:
            if self.device_found:
                self.status_label.setText('✅ Device Found!')
    
    def load_favorites(self):
        """Charge les favoris depuis le fichier"""
        if os.path.exists(self.favorites_file):
            with open(self.favorites_file, 'r') as f:
                return [line.strip() for line in f if line.strip()]
        return []
    
    def save_favorites(self):
        """Sauvegarde les favoris dans le fichier"""
        with open(self.favorites_file, 'w') as f:
            for fav in self.favorites:
                f.write(fav + '\n')
    
    def update_favorites_list(self):
        """Met à jour l'affichage de la liste des favoris"""
        # Déterminer la couleur selon le thème
        icon_color = "#ffffff" if self.dark_mode else "#000000"
        
        self.favorites_list.clear()
        for fav in self.favorites:
            item = QListWidgetItem(os.path.basename(fav))
            item.setData(Qt.UserRole, fav)
            item.setIcon(IconCreator.create_star_icon(20, icon_color))
            self.favorites_list.addItem(item)
    
    def on_favorite_selected(self, item):
        """Appelé quand un favori est sélectionné"""
        path = item.data(Qt.UserRole)
        self.payload_path = path
        filename = os.path.basename(path)
        self.payload_label.setText(f'📄 {filename}\n{path}')
        self.update_buttons_state()
    
    def add_favorite(self):
        """Ajoute le payload courant aux favoris"""
        if self.payload_path and self.payload_path not in self.favorites:
            self.favorites.append(self.payload_path)
            self.save_favorites()
            self.update_favorites_list()
            QMessageBox.information(self, "Success", "Payload added to favorites!")
        elif self.payload_path in self.favorites:
            QMessageBox.information(self, "Info", "This payload is already in favorites.")
        else:
            QMessageBox.warning(self, "Warning", "Please select a payload first.")
    
    def remove_favorite(self):
        """Supprime le favori sélectionné"""
        current_item = self.favorites_list.currentItem()
        if current_item:
            path = current_item.data(Qt.UserRole)
            self.favorites.remove(path)
            self.save_favorites()
            self.update_favorites_list()
            QMessageBox.information(self, "Success", "Favorite removed!")
        else:
            QMessageBox.warning(self, "Warning", "Please select a favorite to remove.")
    
    def update_buttons_state(self):
        """Met à jour l'état des boutons selon l'état de l'application"""
        payload_selected = bool(self.payload_path)
        
        self.btn_inject.setEnabled(self.device_found and payload_selected)
        self.btn_mount.setEnabled(self.device_found)


def main():
    app = QApplication(sys.argv)
    
    # Configuration de la police par défaut
    font = QFont("Segoe UI", 13)
    app.setFont(font)
    
    # Créer et afficher la fenêtre
    window = PayloadInjectorApp()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
