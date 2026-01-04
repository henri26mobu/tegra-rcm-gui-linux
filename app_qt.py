"""
Interface Qt moderne pour Fusée Launcher
Design moderne avec effets de transparence et animations
"""

import sys
import os
from datetime import datetime
from threading import Thread
import winreg
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QProgressBar, QListWidget, QFileDialog,
    QMessageBox, QFrame, QGraphicsDropShadowEffect, QListWidgetItem, QTextEdit, QDialog, QMenu, QAction
)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QSize, pyqtSignal, QRect, QObject, QMimeData
from PyQt5.QtGui import QIcon, QFont, QPalette, QColor, QPixmap, QPainter, QLinearGradient, QPen, QBrush, QPolygonF, QPolygon, QDrag
from PyQt5.QtMultimedia import QSound
import winsound
import subprocess

import fusee_launcher as fusee
import mock_arguments
import usb.core


# Signal global pour les logs
class LogSignals(QObject):
    """Classe pour émettre des signaux de logs"""
    new_log = pyqtSignal(str)

log_signals = LogSignals()


class NotificationManager:
    """Gère les notifications système et les sons"""
    
    @staticmethod
    def _play_sound_async(frequencies_and_durations):
        """Joue les sons dans un thread séparé"""
        def play():
            try:
                for freq, duration in frequencies_and_durations:
                    winsound.Beep(freq, duration)
            except:
                pass
        
        thread = Thread(target=play, daemon=True)
        thread.start()
    
    @staticmethod
    def play_success_sound():
        """Joue un son de succès en arrière-plan"""
        NotificationManager._play_sound_async([(800, 200), (1000, 200)])
    
    @staticmethod
    def play_error_sound():
        """Joue un son d'erreur en arrière-plan"""
        NotificationManager._play_sound_async([(400, 300), (300, 300)])
    
    @staticmethod
    def play_warning_sound():
        """Joue un son d'avertissement en arrière-plan"""
        NotificationManager._play_sound_async([(600, 200)])
    
    @staticmethod
    def _show_notification_async(title, message):
        """Affiche la notification dans un thread séparé"""
        def show():
            try:
                # Utiliser PowerShell pour afficher une notification Windows 10+
                ps_command = f'''
                [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null
                [Windows.UI.Notifications.ToastNotification, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null
                [Windows.Data.Xml.Dom.XmlDocument, System.Xml.XmlDocument, ContentType = WindowsRuntime] > $null
                
                $xml_str = @"
                <toast>
                    <visual>
                        <binding template="ToastText02">
                            <text id="1">{title}</text>
                            <text id="2">{message}</text>
                        </binding>
                    </visual>
                </toast>
                "@
                
                $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
                $xml.LoadXml($xml_str)
                $toast = New-Object Windows.UI.Notifications.ToastNotification $xml
                [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("Fusée Launcher").Show($toast)
                '''
                
                subprocess.run(
                    ["powershell", "-Command", ps_command],
                    capture_output=True,
                    timeout=2
                )
            except:
                # Si la notification système échoue, on ignore silencieusement
                pass
        
        thread = Thread(target=show, daemon=True)
        thread.start()
    
    @staticmethod
    def show_notification(title, message, icon_type="info"):
        """Affiche une notification système Windows en arrière-plan"""
        NotificationManager._show_notification_async(title, message)


class ThemeDetector:
    """Détecte le thème système Windows"""
    
    @staticmethod
    def get_system_theme():
        """Retourne True si le thème système est sombre, False sinon"""
        try:
            # Lire la clé de registre Windows pour le thème
            registry = winreg.ConnectRegistry(None, winreg.HKEY_CURRENT_USER)
            key = winreg.OpenKey(registry, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
            value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            winreg.CloseKey(key)
            # 0 = Dark theme, 1 = Light theme
            return value == 0
        except:
            # Par défaut, retourner True (sombre)
            return True


class LogsWindow(QMainWindow):
    """Fenêtre séparée pour afficher les logs en plein écran"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Logs - Payload Injector')
        self.setGeometry(100, 100, 800, 600)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Zone de texte pour les logs
        self.logs_text = QTextEdit()
        self.logs_text.setReadOnly(True)
        self.logs_text.setStyleSheet("""
            QTextEdit {
                background: #0a0a0a;
                color: #00ff00;
                border: 1px solid rgba(255, 0, 0, 0.2);
                border-radius: 8px;
                padding: 10px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 20px;
            }
            QScrollBar:vertical {
                background: rgba(0, 0, 0, 0.2);
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255, 0, 0, 0.4);
                border-radius: 5px;
            }
            QScrollBar::handle:vertical:hover {
                background: rgba(255, 0, 0, 0.6);
            }
        """)
        layout.addWidget(self.logs_text)
        
        # Bouton pour effacer les logs
        clear_button = QPushButton('Clear Logs')
        clear_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #cc0000, stop:1 #ff0000);
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4d0000, stop:1 #700000);
            }
        """)
        clear_button.clicked.connect(self.logs_text.clear)
        layout.addWidget(clear_button)
        
        # Connecter le signal global
        log_signals.new_log.connect(self.append_log)
    
    def append_log(self, message):
        """Ajoute un message aux logs"""
        self.logs_text.append(message)
        
        # Auto-scroll
        scroll_bar = self.logs_text.verticalScrollBar()
        scroll_bar.setValue(scroll_bar.maximum())


class DropZoneLabel(QLabel):
    """Zone de drop pour les payloads avec drag and drop"""
    
    file_dropped = pyqtSignal(str)  # Signal émis quand un fichier est dropé
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.original_style = ""
        
    def dragEnterEvent(self, event):
        """Accepte les fichiers droppés"""
        if event.mimeData().hasUrls():
            event.accept()
            # Changer le style pour indiquer que c'est dropable
            self.setStyleSheet(self.original_style + """
                QLabel {
                    background: rgba(0, 255, 100, 0.1) !important;
                    border: 2px dashed rgba(0, 255, 100, 0.5) !important;
                }
            """)
        else:
            event.ignore()
    
    def dragLeaveEvent(self, event):
        """Restaurer le style quand on quitte la zone"""
        self.setStyleSheet(self.original_style)
    
    def dropEvent(self, event):
        """Traiter les fichiers droppés"""
        self.setStyleSheet(self.original_style)
        
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if urls:
                file_path = urls[0].toLocalFile()
                self.file_dropped.emit(file_path)
                event.accept()
        else:
            event.ignore()


class CustomDialog(QDialog):
    """Boîte de dialogue personnalisée totalement stylisée"""
    
    def __init__(self, parent=None, title="Message", message="", icon_type="information", dark_mode=True):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setFixedSize(500, 280)
        self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.dark_mode = dark_mode
        
        # Déterminer les couleurs selon le mode
        if dark_mode:
            # Mode sombre
            bg_gradient = "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0a0a0a, stop:0.5 #1a0000, stop:1 #120000)"
            border_color = "rgba(255, 0, 0, 0.4)"
            title_color = "#ff6666"
            msg_color = "#e0e0e0"
            btn_bg = "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #cc0000, stop:1 #ff0000)"
            btn_bg_hover = "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4d0000, stop:1 #700000)"
            btn_bg_press = "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1a0000, stop:1 #330000)"
            btn_color = "white"
            window_color = "#0a0a0a"
        else:
            # Mode clair
            bg_gradient = "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #f5f5f5, stop:0.5 #ffffff, stop:1 #f0f0f0)"
            border_color = "rgba(200, 50, 50, 0.3)"
            title_color = "#c83232"
            msg_color = "#333333"
            btn_bg = "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ff6666, stop:1 #ff8888)"
            btn_bg_hover = "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ff4444, stop:1 #ff6666)"
            btn_bg_press = "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ff2222, stop:1 #ff4444)"
            btn_color = "white"
            window_color = "#f5f5f5"
        
        # Appliquer le stylesheet
        self.setStyleSheet(f"""
            CustomDialog {{
                background: {bg_gradient};
                border: 2px solid {border_color};
                border-radius: 8px;
            }}
            QLabel {{
                background: transparent;
            }}
            QPushButton {{
                background: {btn_bg};
                color: {btn_color};
                border: none;
                border-radius: 5px;
                font-weight: bold;
                font-size: 12px;
            }}
            QPushButton:hover {{
                background: {btn_bg_hover};
            }}
            QPushButton:pressed {{
                background: {btn_bg_press};
            }}
        """)
        
        # Utiliser palette aussi pour forcer les couleurs
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(window_color))
        palette.setColor(QPalette.WindowText, QColor(msg_color))
        self.setPalette(palette)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # En-tête avec titre
        header_label = QLabel(title)
        header_font = QFont('Segoe UI', 14, QFont.Bold)
        header_label.setFont(header_font)
        header_label.setStyleSheet(f"color: {title_color}; background: transparent;")
        layout.addWidget(header_label)
        
        # Message
        msg_label = QLabel(message)
        msg_font = QFont('Segoe UI', 11)
        msg_label.setFont(msg_font)
        msg_label.setStyleSheet(f"color: {msg_color}; background: transparent;")
        msg_label.setWordWrap(True)
        layout.addWidget(msg_label)
        
        layout.addStretch()
        
        # Bouton OK
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        ok_button = QPushButton('OK')
        ok_button.setFixedSize(100, 35)
        ok_button.clicked.connect(self.accept)
        button_layout.addWidget(ok_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    @staticmethod
    def show_dialog(parent, title, message, dark_mode=True):
        """Affiche une boîte de dialogue personnalisée"""
        dialog = CustomDialog(parent, title, message, dark_mode=dark_mode)
        dialog.exec_()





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
        
        # Thème par défaut (système)
        self.theme_mode = "system"  # "dark", "light", "system"
        self.dark_mode = ThemeDetector.get_system_theme()
        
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
        
        # Fenêtre des logs séparée
        self.logs_window = None
    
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
        self.setFixedSize(1400, 900)  # Taille augmentée
        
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
        title_font = QFont('Century Gothic', 38, QFont.Bold)
        title_font.setLetterSpacing(QFont.AbsoluteSpacing, 3)
        title_label.setFont(title_font)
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
        self.btn_theme.clicked.connect(self.show_theme_menu)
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
        status_layout.setContentsMargins(10, 10, 10, 10)
        status_layout.setSpacing(5)
        
        # Barre de progression
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimumHeight(6)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setRange(0, 0)  # Mode indéterminé
        status_layout.addWidget(self.progress_bar)
        
        # Label de statut
        self.status_label = QLabel('Looking for Device...')
        self.status_label.setAlignment(Qt.AlignCenter)
        status_font = QFont('Segoe UI', 13, QFont.Medium)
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
        payload_font = QFont('Segoe UI', 16, QFont.Bold)
        payload_font.setLetterSpacing(QFont.AbsoluteSpacing, 1.5)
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
        
        # Affichage du fichier sélectionné (zone de drag and drop)
        self.payload_label = DropZoneLabel('No payload selected\n\n(ou glissez un fichier ici)')
        payload_font = QFont('Segoe UI', 16, QFont.Light)
        payload_font.setLetterSpacing(QFont.AbsoluteSpacing, 0.5)
        self.payload_label.setFont(payload_font)
        self.payload_label.setStyleSheet('padding: 15px; border-radius: 5px; border: 2px dashed rgba(255, 0, 0, 0.2);')
        self.payload_label.original_style = 'padding: 15px; border-radius: 5px; border: 2px dashed rgba(255, 0, 0, 0.2);'
        self.payload_label.setAlignment(Qt.AlignCenter)
        self.payload_label.setWordWrap(True)
        self.payload_label.setMinimumHeight(70)
        self.payload_label.file_dropped.connect(self.load_payload_from_drop)
        left_layout.addWidget(self.payload_label)
        
        # Spacer
        left_layout.addStretch()
        
        # Bouton d'injection principal
        self.btn_inject = ModernButton('INJECT PAYLOAD')
        self.btn_inject.setIcon(IconCreator.create_rocket_icon(32, icon_color if 'icon_color' in locals() else "#ffffff"))
        self.btn_inject.setIconSize(QSize(32, 32))
        self.btn_inject.setMinimumHeight(70)
        self.btn_inject.setMaximumHeight(70)
        inject_font = QFont('Segoe UI', 19, QFont.Bold)
        inject_font.setLetterSpacing(QFont.AbsoluteSpacing, 1.5)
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
        mount_font = QFont('Segoe UI', 17, QFont.Bold)
        mount_font.setLetterSpacing(QFont.AbsoluteSpacing, 1)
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
        fav_font = QFont('Segoe UI', 16, QFont.Bold)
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
        
        # Zone de logs avec bouton d'expansion
        logs_header_layout = QHBoxLayout()
        
        logs_label = QLabel('LOGS')
        logs_label_font = QFont('Segoe UI', 13, QFont.Bold)
        logs_label.setFont(logs_label_font)
        logs_label.setStyleSheet("color: #ff6666;")
        logs_header_layout.addWidget(logs_label)
        
        logs_header_layout.addStretch()
        
        # Bouton pour ouvrir la fenêtre de logs
        self.btn_expand_logs = QPushButton('↔')
        self.btn_expand_logs.setToolTip("Ouvrir les logs en plein écran")
        self.btn_expand_logs.setFixedSize(30, 25)
        self.btn_expand_logs.setCursor(Qt.PointingHandCursor)
        self.btn_expand_logs.setStyleSheet("""
            QPushButton {
                background: rgba(255, 0, 0, 0.2);
                border: 1px solid rgba(255, 0, 0, 0.3);
                border-radius: 5px;
                color: #ff6666;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background: rgba(255, 0, 0, 0.3);
                border: 1px solid rgba(255, 0, 0, 0.5);
            }
        """)
        self.btn_expand_logs.clicked.connect(self.open_logs_window)
        logs_header_layout.addWidget(self.btn_expand_logs)
        
        main_layout.addLayout(logs_header_layout)
        
        # Zone de texte pour les logs
        self.logs_widget = QTextEdit()
        self.logs_widget.setReadOnly(True)
        self.logs_widget.setMaximumHeight(150)
        self.logs_widget.setStyleSheet("""
            QTextEdit {
                background: rgba(0, 0, 0, 0.4);
                color: #00ff00;
                border: 1px solid rgba(255, 0, 0, 0.2);
                border-radius: 8px;
                padding: 5px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 10px;
            }
            QScrollBar:vertical {
                background: rgba(0, 0, 0, 0.2);
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255, 0, 0, 0.4);
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background: rgba(255, 0, 0, 0.6);
            }
        """)
        main_layout.addWidget(self.logs_widget)
        
        # Log initial
        self.add_log("Application démarrée")
        if self.driver_error:
            self.add_log(f"⚠️  ERREUR: {self.driver_error}")
        else:
            self.add_log("✓ USB backend initialisé")
        
        # === RACCOURCIS CLAVIER ===
        self.btn_select.setShortcut("Ctrl+O")
        self.btn_select.setToolTip("Select Payload (Ctrl+O)")
        
        self.btn_inject.setShortcut("Ctrl+I")
        self.btn_inject.setToolTip("Inject Payload (Ctrl+I)")
        
        self.btn_mount.setShortcut("Ctrl+M")
        self.btn_mount.setToolTip("Mount SD on PC (Ctrl+M)")
        
        self.btn_add_fav.setShortcut("Ctrl+F")
        self.btn_add_fav.setToolTip("Add to Favorites (Ctrl+F)")
        
        self.btn_remove_fav.setShortcut("Ctrl+R")
        self.btn_remove_fav.setToolTip("Remove from Favorites (Ctrl+R)")
        
        self.btn_expand_logs.setShortcut("Ctrl+L")
        self.btn_expand_logs.setToolTip("Show Logs (Ctrl+L)")
        
        self.btn_theme.setShortcut("Ctrl+T")
        self.btn_theme.setToolTip("Toggle Theme - Mode actuel: Système (Ctrl+T)")
        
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
    
    def show_theme_menu(self):
        """Affiche le menu de sélection de thème"""
        menu = QMenu(self)
        
        # Style du menu selon le thème actuel
        if self.dark_mode:
            menu.setStyleSheet("""
                QMenu {
                    background: rgba(20, 20, 20, 0.95);
                    border: 1px solid rgba(255, 0, 0, 0.5);
                    border-radius: 8px;
                    padding: 5px;
                }
                QMenu::item {
                    padding: 8px 30px 8px 10px;
                    color: white;
                    background: transparent;
                }
                QMenu::item:selected {
                    background: rgba(255, 0, 0, 0.3);
                    border-radius: 4px;
                }
            """)
        else:
            menu.setStyleSheet("""
                QMenu {
                    background: rgba(255, 255, 255, 0.95);
                    border: 1px solid rgba(200, 0, 0, 0.5);
                    border-radius: 8px;
                    padding: 5px;
                }
                QMenu::item {
                    padding: 8px 30px 8px 10px;
                    color: black;
                    background: transparent;
                }
                QMenu::item:selected {
                    background: rgba(255, 200, 200, 0.5);
                    border-radius: 4px;
                }
            """)
        
        # Créer les actions pour chaque mode
        system_action = QAction("🖥️ Système", self)
        dark_action = QAction("🌙 Sombre", self)
        light_action = QAction("☀️ Clair", self)
        
        # Rendre les actions checkables et cocher le mode actuel
        system_action.setCheckable(True)
        dark_action.setCheckable(True)
        light_action.setCheckable(True)
        
        if self.theme_mode == "system":
            system_action.setChecked(True)
        elif self.theme_mode == "dark":
            dark_action.setChecked(True)
        else:  # light
            light_action.setChecked(True)
        
        # Connecter les actions
        system_action.triggered.connect(lambda: self.set_theme("system"))
        dark_action.triggered.connect(lambda: self.set_theme("dark"))
        light_action.triggered.connect(lambda: self.set_theme("light"))
        
        # Ajouter les actions au menu
        menu.addAction(system_action)
        menu.addAction(dark_action)
        menu.addAction(light_action)
        
        # Afficher le menu sous le bouton
        menu.exec_(self.btn_theme.mapToGlobal(self.btn_theme.rect().bottomLeft()))
    
    def set_theme(self, mode):
        """Définit le thème selon le mode spécifié: 'system', 'dark', ou 'light'"""
        # Ne rien faire si on est déjà dans ce mode
        if self.theme_mode == mode:
            return
        
        # Changer le mode
        self.theme_mode = mode
        
        # Définir dark_mode selon le mode choisi
        if mode == "system":
            self.dark_mode = ThemeDetector.get_system_theme()
            theme_name = "Système"
        elif mode == "dark":
            self.dark_mode = True
            theme_name = "Sombre"
        else:  # light
            self.dark_mode = False
            theme_name = "Clair"
        
        # Appliquer le style correspondant
        if self.dark_mode:
            self.apply_style()
            icon_color = "#ffffff"  # Icônes blanches
        else:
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
        
        # Mettre à jour le tooltip du bouton de thème
        self.btn_theme.setToolTip(f"Changer de thème - Mode actuel: {theme_name} (Ctrl+T)")
        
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
        
        # Log du changement
        self.add_log(f"🎨 Thème changé: {theme_name}")
    
    def toggle_theme(self):
        """Bascule entre les modes: Système -> Sombre -> Clair -> Système"""
        # Cycle: system -> dark -> light -> system
        if self.theme_mode == "system":
            self.set_theme("dark")
        elif self.theme_mode == "dark":
            self.set_theme("light")
        else:  # light
            self.set_theme("system")

        # Log le changement de thème
        self.add_log(f"🎨 Thème changé: {theme_name}")
    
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
    
    def add_log(self, message):
        """Ajoute un message aux logs avec timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.logs_widget.append(log_entry)
        
        # Émettre le signal global pour les autres vues
        log_signals.new_log.emit(log_entry)
        
        # Auto-scroll vers le bas
        scroll_bar = self.logs_widget.verticalScrollBar()
        scroll_bar.setValue(scroll_bar.maximum())
    
    def open_logs_window(self):
        """Ouvre la fenêtre des logs en plein écran"""
        if self.logs_window is None:
            self.logs_window = LogsWindow(self)
            
            # Ajouter les logs actuels
            text = self.logs_widget.toPlainText()
            self.logs_window.logs_text.setText(text)
        
        self.logs_window.show()
        self.logs_window.raise_()
        self.logs_window.activateWindow()
    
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
            self.add_log("✓ Switch détectée en mode RCM")
            
            # Animation de succès
            self.animate_success()
            
        elif not device and self.device_found:
            self.device_found = False
            self.status_label.setText('Looking for Device...')
            self.progress_bar.setRange(0, 0)
            self.add_log("⚠️  Switch déconnectée")
        
        self.update_buttons_state()
    
    def animate_success(self):
        """Animation lors de la détection de la Switch"""
        # Simple effet visuel
        original_color = self.status_label.styleSheet()
        self.status_label.setStyleSheet('color: #00ff88; font-weight: bold;')
        
        QTimer.singleShot(1000, lambda: self.status_label.setStyleSheet(original_color))
    
    def validate_payload(self, file_path):
        """Valide le payload sélectionné"""
        errors = []
        
        # Vérifier que le fichier existe
        if not os.path.exists(file_path):
            errors.append("Le fichier n'existe pas")
            self.add_log(f"❌ Erreur: Le fichier n'existe pas - {file_path}")
            return False, errors
        
        # Vérifier l'extension .bin
        if not file_path.lower().endswith('.bin'):
            errors.append("Le fichier doit avoir l'extension .bin")
            self.add_log(f"❌ Erreur: Extension invalide - doit être .bin")
            return False, errors
        
        # Vérifier la taille du fichier
        try:
            file_size = os.path.getsize(file_path)
            file_size_kb = file_size / 1024
            
            # Les payloads Fusée font généralement entre 50KB et 10MB
            if file_size == 0:
                errors.append("Le fichier est vide")
                self.add_log(f"❌ Erreur: Le fichier est vide")
                return False, errors
            
            if file_size < 50 * 1024:  # Moins de 50KB
                errors.append(f"Le fichier est trop petit ({file_size_kb:.1f}KB) - suspicion de fichier invalide")
                self.add_log(f"⚠️  Avertissement: Fichier très petit ({file_size_kb:.1f}KB)")
            
            if file_size > 10 * 1024 * 1024:  # Plus de 10MB
                errors.append(f"Le fichier est trop gros ({file_size_kb / 1024:.1f}MB) - suspicion de fichier invalide")
                self.add_log(f"⚠️  Avertissement: Fichier très gros ({file_size_kb / 1024:.1f}MB)")
            
            # Vérifier que c'est un fichier binaire
            try:
                with open(file_path, 'rb') as f:
                    header = f.read(4)
                    # Les payloads Fusée commencent généralement par des bytes spécifiques
                    self.add_log(f"✓ Validation réussie - Taille: {file_size_kb:.1f}KB")
            except Exception as e:
                errors.append(f"Impossible de lire le fichier: {str(e)}")
                self.add_log(f"❌ Erreur: Impossible de lire le fichier")
                return False, errors
            
            return True, []
            
        except Exception as e:
            errors.append(f"Erreur lors de la validation: {str(e)}")
            self.add_log(f"❌ Erreur: {str(e)}")
            return False, errors
    
    def select_payload(self):
        """Ouvre le dialogue de sélection de payload"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Payload",
            self.resource_path("payloads"),
            "Binary Files (*.bin);;All Files (*.*)"
        )
        
        if file_path:
            # Valider le payload
            is_valid, errors = self.validate_payload(file_path)
            
            if is_valid:
                self.payload_path = file_path
                filename = os.path.basename(file_path)
                file_size = os.path.getsize(file_path) / 1024
                self.payload_label.setText(f'📄 {filename}\n{file_path}\n✓ Taille: {file_size:.1f}KB')
                self.update_buttons_state()
            else:
                # Afficher le message d'erreur
                error_msg = "\n".join(errors)
                NotificationManager.play_error_sound()
                NotificationManager.show_notification("Erreur de validation", "Le payload n'est pas valide")
                CustomDialog.show_dialog(
                    self,
                    "Erreur de validation",
                    f"Le payload n'est pas valide:\n\n{error_msg}",
                    self.dark_mode
                )
                self.payload_path = ''
                self.payload_label.setText('No payload selected\n\n(ou glissez un fichier ici)')
                self.update_buttons_state()
    
    def load_payload_from_drop(self, file_path):
        """Charge un payload depuis drag and drop"""
        if file_path:
            self.add_log(f"📥 Payload droppé: {os.path.basename(file_path)}")
            
            # Valider le payload
            is_valid, errors = self.validate_payload(file_path)
            
            if is_valid:
                self.payload_path = file_path
                filename = os.path.basename(file_path)
                file_size = os.path.getsize(file_path) / 1024
                self.payload_label.setText(f'📄 {filename}\n{file_path}\n✓ Taille: {file_size:.1f}KB')
                self.add_log(f"✓ Payload chargé avec succès: {filename}")
                self.update_buttons_state()
            else:
                # Afficher le message d'erreur
                error_msg = "\n".join(errors)
                NotificationManager.play_error_sound()
                NotificationManager.show_notification("Erreur de validation", "Le payload n'est pas valide")
                CustomDialog.show_dialog(
                    self,
                    "Erreur de validation",
                    f"Le payload n'est pas valide:\n\n{error_msg}",
                    self.dark_mode
                )
                self.payload_path = ''
                self.payload_label.setText('No payload selected\n\n(ou glissez un fichier ici)')
                self.update_buttons_state()
    
    def inject_payload(self):
        """Injecte le payload sélectionné"""
        if not self.payload_path:
            self.add_log("❌ Aucun payload sélectionné")
            return
        
        # Ré-valider le payload avant l'injection
        is_valid, errors = self.validate_payload(self.payload_path)
        if not is_valid:
            self.add_log("❌ Payload invalide - Injection annulée")
            NotificationManager.play_error_sound()
            NotificationManager.show_notification("Erreur", "Payload invalide pour injection")
            CustomDialog.show_dialog(self, "Erreur", "Le payload n'est pas valide pour l'injection", self.dark_mode)
            return
            
        args = mock_arguments.MockArguments()
        args.payload = self.payload_path
        args.relocator = self.resource_path('intermezzo.bin')
        
        try:
            self.add_log("🚀 Début de l'injection...")
            self.status_label.setText('🚀 Injecting payload...')
            QApplication.processEvents()
            
            fusee.do_hax(args)
            
            self.add_log("✓ Injection réussie!")
            NotificationManager.play_success_sound()
            NotificationManager.show_notification("Succès", "Payload injected successfully!")
            CustomDialog.show_dialog(self, "Succès", "Payload injected successfully!\nYour Switch should now boot the payload.", self.dark_mode)
            
        except usb.core.USBError as e:
            if e.errno == 13:
                self.add_log(f"❌ Erreur USB: Permission refusée")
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
                self.add_log(f"❌ Erreur USB: {str(e)}")
                NotificationManager.play_error_sound()
                NotificationManager.show_notification("Erreur USB", str(e))
                CustomDialog.show_dialog(self, "Erreur USB", str(e), self.dark_mode)
                
        except Exception as e:
            self.add_log(f"❌ Erreur: {str(e)}")
            NotificationManager.play_error_sound()
            NotificationManager.show_notification("Erreur", str(e))
            CustomDialog.show_dialog(self, "Erreur", str(e), self.dark_mode)
        
        finally:
            if self.device_found:
                self.status_label.setText('✅ Device Found!')
    
    def mount_sd(self):
        """Monte la carte SD de la Switch sur le PC"""
        if not self.device_found:
            self.add_log("❌ Aucun appareil détecté")
            CustomDialog.show_dialog(self, "No Device", "Please connect a Switch in RCM mode first.", self.dark_mode)
            return
            
        args = mock_arguments.MockArguments()
        args.payload = self.resource_path('memloader.bin')
        args.relocator = self.resource_path('intermezzo.bin')
        
        try:
            self.add_log("💾 Montage de la carte SD...")
            self.status_label.setText('💾 Mounting SD card...')
            QApplication.processEvents()
            
            fusee.do_hax(args)
            
            self.add_log("✓ Carte SD montée avec succès!")
            NotificationManager.play_success_sound()
            NotificationManager.show_notification("Succès", "SD card mounted successfully!")
            CustomDialog.show_dialog(self, "Succès", "SD card mounted successfully!\nYou should now see the SD card on your PC.", self.dark_mode)
            
        except usb.core.USBError as e:
            if e.errno == 13:
                self.add_log(f"❌ Erreur USB: Permission refusée")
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
                self.add_log(f"❌ Erreur USB: {str(e)}")
                CustomDialog.show_dialog(self, "USB Error", str(e), self.dark_mode)
                
        except Exception as e:
            self.add_log(f"❌ Erreur: {str(e)}")
            CustomDialog.show_dialog(self, "Erreur", str(e), self.dark_mode)
        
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
        self.add_log(f"⭐ Favori sélectionné: {filename}")
        self.update_buttons_state()
    
    def add_favorite(self):
        """Ajoute le payload courant aux favoris"""
        if self.payload_path and self.payload_path not in self.favorites:
            self.favorites.append(self.payload_path)
            self.save_favorites()
            self.update_favorites_list()
            filename = os.path.basename(self.payload_path)
            self.add_log(f"⭐ Favori ajouté: {filename}")
            NotificationManager.play_success_sound()
            NotificationManager.show_notification("Succès", f"Payload '{filename}' added to favorites!")
            CustomDialog.show_dialog(self, "Succès", "Payload added to favorites!", self.dark_mode)
        elif self.payload_path in self.favorites:
            self.add_log(f"ℹ️  Favori déjà présent")
            CustomDialog.show_dialog(self, "Info", "This payload is already in favorites.", self.dark_mode)
        else:
            self.add_log(f"❌ Aucun payload sélectionné")
            CustomDialog.show_dialog(self, "Attention", "Please select a payload first.", self.dark_mode)
    
    def remove_favorite(self):
        """Supprime le favori sélectionné"""
        current_item = self.favorites_list.currentItem()
        if current_item:
            path = current_item.data(Qt.UserRole)
            filename = os.path.basename(path)
            self.favorites.remove(path)
            self.save_favorites()
            self.update_favorites_list()
            self.add_log(f"⭐ Favori supprimé: {filename}")
            NotificationManager.play_warning_sound()
            NotificationManager.show_notification("Info", f"Favorite '{filename}' removed!")
            CustomDialog.show_dialog(self, "Succès", "Favorite removed!", self.dark_mode)
        else:
            self.add_log(f"❌ Aucun favori sélectionné pour suppression")
            CustomDialog.show_dialog(self, "Attention", "Please select a favorite to remove.", self.dark_mode)
    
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
