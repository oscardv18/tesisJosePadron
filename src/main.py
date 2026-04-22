import sys
import os
import logging
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, 
    QHBoxLayout, QLabel, QLineEdit, QPushButton, 
    QSpacerItem, QSizePolicy, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIcon, QPixmap

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.database.database import create_tables, create_backup
from src.controllers.auth_controller import AuthController
from src.ui.main_window import MainWindow
from src.ui.system_notifications import create_notification_instance
from src.utils.resource_path import resource_path

app_window = None
tray_icon = None

class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Fundación Creando Mi Vida OS - Portal de Clínicos")
        self.resize(1000, 600)  # Dimensiones aproximadas de desktop app ratio
        self.init_ui()

    def init_ui(self):
        # Widget Central y Layout Principal (Horizontal)
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Panel Izquierdo (Marca / Ilustración)
        left_panel = QWidget()
        left_panel.setObjectName("login_left_panel")
        bg_path = resource_path("src/assets/login_bg.png").replace("\\", "/")
        left_panel.setStyleSheet(f"""
            QWidget#login_left_panel {{
                background-image: url('{bg_path}');
                background-position: center;
                background-repeat: no-repeat;
            }}
        """)
        left_panel_layout = QVBoxLayout(left_panel)
        left_panel_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Overlay oscuro para legibilidad
        overlay = QFrame()
        overlay.setStyleSheet("background-color: rgba(1, 96, 100, 160); border-radius: 0px;")
        overlay_layout = QVBoxLayout(overlay)
        overlay_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        lbl_welcome = QLabel("Transformando vidas\ncon calidez y ciencia.")
        lbl_welcome.setObjectName("lbl_headline")
        lbl_welcome.setStyleSheet("color: white; font-size: 28px;")
        lbl_welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        lbl_slogan = QLabel("Acceda a la plataforma integral de\ngestión clínica para la fundación.")
        lbl_slogan.setObjectName("lbl_subtitle")
        lbl_slogan.setStyleSheet("color: rgba(255, 255, 255, 200);")
        lbl_slogan.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        overlay_layout.addWidget(lbl_welcome)
        overlay_layout.addWidget(lbl_slogan)
        left_panel_layout.addWidget(overlay)

        # Panel Derecho (Formulario de Login)
        right_panel = QWidget()
        right_panel.setObjectName("container_card")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(60, 60, 60, 60)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Título del Formulario
        logo_lbl = QLabel()
        logo_pixmap = QPixmap(resource_path("src/assets/logo.png")).scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        logo_lbl.setPixmap(logo_pixmap)
        logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(logo_lbl)
        right_layout.addSpacing(10)

        lbl_title = QLabel("Portal de Clínicos")
        lbl_title.setObjectName("lbl_headline")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        
        lbl_instruction = QLabel("Ingrese sus credenciales de acceso")
        lbl_instruction.setObjectName("lbl_subtitle")
        lbl_instruction.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        # Controles
        lbl_usuario = QLabel("Nombre de Usuario")
        lbl_usuario.setProperty("class", "lbl_form")
        self.input_usuario = QLineEdit()
        self.input_usuario.setPlaceholderText("Ingrese su usuario")
        self.input_usuario.returnPressed.connect(self.handle_login)

        lbl_password = QLabel("Contraseña")
        lbl_password.setProperty("class", "lbl_form")
        self.input_password = QLineEdit()
        self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_password.setPlaceholderText("••••••••")
        self.input_password.returnPressed.connect(self.handle_login)

        self.btn_login = QPushButton("Iniciar Sesión")
        self.btn_login.clicked.connect(self.handle_login)

        self.btn_forgot_pwd = QPushButton("¿Olvidó su contraseña?")
        self.btn_forgot_pwd.setObjectName("btn_link")

        lbl_footer = QLabel("© 2024 Fundación Creando Mi Vida. Sistema de Gestión Médica Autorizado.")
        lbl_footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_footer.setStyleSheet("color: #6e797a; font-size: 10px; margin-top: 40px;")

        # Agregar elementos al layout derecho
        right_layout.addWidget(lbl_title)
        right_layout.addWidget(lbl_instruction)
        right_layout.addSpacing(20)
        right_layout.addWidget(lbl_usuario)
        right_layout.addWidget(self.input_usuario)
        right_layout.addSpacing(15)
        right_layout.addWidget(lbl_password)
        right_layout.addWidget(self.input_password)
        right_layout.addSpacing(30)
        right_layout.addWidget(self.btn_login)
        right_layout.addSpacing(10)
        right_layout.addWidget(self.btn_forgot_pwd, alignment=Qt.AlignmentFlag.AlignHCenter)
        right_layout.addStretch()
        right_layout.addWidget(lbl_footer)

        # Agregar paneles al layout principal
        # Distribución de pane balanceado (1:1 o 2:1)
        main_layout.addWidget(left_panel, stretch=1)
        main_layout.addWidget(right_panel, stretch=1)

    def handle_login(self):
        username = self.input_usuario.text().strip()
        password = self.input_password.text()
        
        if not username or not password:
            QMessageBox.warning(self, "Campos Requeridos", "Debe ingresar usuario y contraseña.")
            return
        
        exito, d_user = AuthController.validar_login(username, password)
        if exito:
            self.open_main_window(d_user)
        else:
            QMessageBox.warning(
                self, 
                "Credenciales Inválidas", 
                "El usuario o la contraseña son incorrectos. Intente nuevamente."
            )
            
    def open_main_window(self, usuario_data):
        global app_window, tray_icon
        app_window = MainWindow(usuario_data)
        
        app_window.btn_logout.clicked.connect(self.close_main_and_show_login)
        
        app_window.show()
        self.close()
        
        if tray_icon:
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(1000, self.check_notifications)

    def check_notifications(self):
        if tray_icon:
            tray_icon.check_and_notify_citas_hoy()
        
    def close_main_and_show_login(self):
        global app_window
        app_window.close()
        self.input_usuario.clear()
        self.input_password.clear()
        self.show()

def load_stylesheet(app):
    """Carga el archivo QSS para aplicar el Design System."""
    style_path = resource_path(os.path.join('src', 'styles', 'theme.qss'))
    if os.path.exists(style_path):
        with open(style_path, 'r', encoding='utf-8') as f:
            app.setStyleSheet(f.read())
    else:
        print(f"Advertencia: No se encontró archivo de estilos en {style_path}")

def main():
    global tray_icon
    
    create_tables()
    
    logger.info("Iniciando respaldo automático de base de datos...")
    if create_backup():
        logger.info("Respaldo automático completado exitosamente")
    else:
        logger.warning("No se pudo completar el respaldo automático")

    app = QApplication(sys.argv)
    
    load_stylesheet(app)
    
    tray_icon = create_notification_instance()
    
    login_window = LoginWindow()
    login_window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
