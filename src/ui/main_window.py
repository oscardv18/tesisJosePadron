import sys
import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
    QPushButton, QStackedWidget, QLabel, QSpacerItem, 
    QSizePolicy
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.utils.resource_path import resource_path

# Importar vistas daughters
from src.ui.patients_view import PatientsView
from src.ui.patient_profile_view import PatientProfileView
from src.ui.dashboard_view import DashboardView
from src.ui.users_view import UsersView
from src.ui.reports_view import ReportsView
from src.ui.appointments_view import AppointmentsView
from src.ui.audit_view import AuditView
from src.ui.settings_view import SettingsView
from src.ui.medications_view import MedicationsView

class MainWindow(QMainWindow):
    """
    Ventana principal que aloja el Sidebar y el Layout dinámico.
    """
    def __init__(self, usuario_data=None):
        super().__init__()
        self.usuario_data = usuario_data or {"id": 1, "nombre_rol": "Administrador"}
        
        # Branding
        rol_display = self.usuario_data.get('nombre_rol', 'Admin')
        self.setWindowTitle(f"Fundación Creando Mi Vida OS - [{rol_display}]")
        self.resize(1200, 800)
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ---------------- 1. Sidebar ---------------- #
        self.sidebar = QWidget()
        self.sidebar.setObjectName("sidebar")
        # Sidebar fix width para escritorio
        self.sidebar.setFixedWidth(260)
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(20, 40, 20, 40)
        sidebar_layout.setSpacing(10)

        # Logo
        self.logo_lbl = QLabel()
        pm = QPixmap(resource_path("src/assets/logo.png")).scaled(120, 120, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.logo_lbl.setPixmap(pm)
        self.logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(self.logo_lbl)
        sidebar_layout.addSpacing(10)

        # Brand local
        brand_lbl = QLabel("Vitalis Desktop")
        brand_lbl.setObjectName("sidebar_brand")
        brand_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(brand_lbl)
        sidebar_layout.addSpacing(40)

        # Botones de navegación
        self.btn_dashboard = QPushButton("Dashboard Analítico")
        self.btn_dashboard.setObjectName("sidebar_btn_active")
        self.btn_dashboard.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_agenda = QPushButton("Agenda Diaria")
        self.btn_agenda.setObjectName("sidebar_btn")
        self.btn_agenda.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_patients = QPushButton("Pacientes")
        self.btn_patients.setObjectName("sidebar_btn")
        self.btn_patients.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_users = QPushButton("Cuerpo Médico (Staff)")
        self.btn_users.setObjectName("sidebar_btn")
        self.btn_users.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_reports = QPushButton("Centro de Reportes")
        self.btn_reports.setObjectName("sidebar_btn")
        self.btn_reports.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_medications = QPushButton("Medicamentos")
        self.btn_medications.setObjectName("sidebar_btn")
        self.btn_medications.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_audit = QPushButton("Bitácora (Logs)")
        self.btn_audit.setObjectName("sidebar_btn")
        self.btn_audit.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_settings = QPushButton("Ajustes de Clínica")
        self.btn_settings.setObjectName("sidebar_btn")
        self.btn_settings.setCursor(Qt.CursorShape.PointingHandCursor)

        sidebar_layout.addWidget(self.btn_dashboard)
        sidebar_layout.addWidget(self.btn_agenda)
        sidebar_layout.addWidget(self.btn_patients)
        sidebar_layout.addWidget(self.btn_users)
        sidebar_layout.addWidget(self.btn_reports)
        sidebar_layout.addWidget(self.btn_medications)
        sidebar_layout.addWidget(self.btn_audit)
        sidebar_layout.addWidget(self.btn_settings)

        # Eventos Click de Navegación
        self.btn_dashboard.clicked.connect(lambda: self.switch_view('dashboard'))
        self.btn_agenda.clicked.connect(lambda: self.switch_view('agenda'))
        self.btn_patients.clicked.connect(lambda: self.switch_view('patients'))
        self.btn_users.clicked.connect(lambda: self.switch_view('users'))
        self.btn_reports.clicked.connect(lambda: self.switch_view('reports'))
        self.btn_medications.clicked.connect(lambda: self.switch_view('medications'))
        self.btn_audit.clicked.connect(lambda: self.switch_view('audit'))
        self.btn_settings.clicked.connect(lambda: self.switch_view('settings'))

        sidebar_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))

        user_name = self.usuario_data.get('nombre_completo', 'Usuario')
        user_rol = self.usuario_data.get('nombre_rol', 'Admin')
        
        self.btn_perfil = QPushButton("Mi Perfil")
        self.btn_perfil.setObjectName("sidebar_btn")
        self.btn_perfil.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_perfil.clicked.connect(self.mostrar_perfil)
        sidebar_layout.addWidget(self.btn_perfil)

        self.user_info = QLabel(f"👤 {user_name}")
        self.user_info.setStyleSheet("color: #016064; font-size: 12px; font-weight: bold;")
        self.user_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(self.user_info)
        
        self.lbl_rol = QLabel(f"({user_rol})")
        self.lbl_rol.setStyleSheet("color: #4c616c; font-size: 10px;")
        self.lbl_rol.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(self.lbl_rol)

        sidebar_layout.addSpacing(10)

        self.btn_logout = QPushButton("Cerrar Sesión")
        self.btn_logout.setObjectName("sidebar_btn_logout")
        self.btn_logout.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_logout.clicked.connect(self.logout)
        sidebar_layout.addWidget(self.btn_logout)

        main_layout.addWidget(self.sidebar)

        # ---------------- 2. Contenido Central ---------------- #
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setObjectName("main_content")
        
        # Instanciar vistas inyectando los permisos
        self.dashboard_view = DashboardView()
        self.agenda_view = AppointmentsView()
        self.patients_view = PatientsView(self.usuario_data)
        self.users_view = UsersView()
        self.reports_view = ReportsView()
        self.medications_view = MedicationsView()
        self.audit_view = AuditView()
        self.settings_view = SettingsView()

        # RBAC Triage Visual (Ocultar Menús)
        rol = self.usuario_data.get('nombre_rol', '')
        if rol in ['Clinico', 'Médico', 'Bioanalista']:
            self.btn_users.hide()
            self.btn_audit.hide()
            self.btn_settings.hide()
        if rol == 'Bioanalista':
            self.btn_agenda.hide()

        # Añadir al stack
        self.stacked_widget.addWidget(self.dashboard_view)
        self.stacked_widget.addWidget(self.agenda_view)
        self.stacked_widget.addWidget(self.patients_view)
        self.stacked_widget.addWidget(self.users_view)
        self.stacked_widget.addWidget(self.reports_view)
        self.stacked_widget.addWidget(self.medications_view)
        self.stacked_widget.addWidget(self.audit_view)
        self.stacked_widget.addWidget(self.settings_view)
        
        # Configurar conexión del doble click para ir al Profile
        self.patients_view.go_to_profile.connect(self.navigate_to_profile)

        # Seleccionar por defecto
        self.stacked_widget.setCurrentWidget(self.dashboard_view)

        main_layout.addWidget(self.stacked_widget)
        
    def navigate_to_profile(self, paciente_data):
        # Crear vista de perfil dinamicamente y agregarla al stack
        profile_view = PatientProfileView(paciente_data, volver_callback=self.volver_al_directorio, usuario_data=self.usuario_data)
        self.stacked_widget.addWidget(profile_view)
        self.stacked_widget.setCurrentWidget(profile_view)
        
    def volver_al_directorio(self):
        # Removemos de forma segura la vista actual dinámica
        current_widget = self.stacked_widget.currentWidget()
        self.stacked_widget.setCurrentWidget(self.patients_view)
        # Limpieza de memoria (borramos la card antigua)
        self.stacked_widget.removeWidget(current_widget)
        current_widget.deleteLater()

    def logout(self):
        pass

    def mostrar_perfil(self):
        from src.ui.view_user_dialog import ViewUserDialog
        dialog = ViewUserDialog(self.usuario_data, self)
        dialog.exec()

    def switch_view(self, destination):
        # 1. Quitar la clase active a todos
        botones = [
            self.btn_dashboard, self.btn_agenda, self.btn_patients, 
            self.btn_users, self.btn_reports, self.btn_medications, self.btn_audit, self.btn_settings
        ]
        
        for btn in botones:
            btn.setObjectName("sidebar_btn")
        
        # 2. Refrescar el estilo usando update() de Qt para re-renderizado
        for btn in botones:
            btn.style().unpolish(btn)
            btn.style().polish(btn)
            
        # 3. Aplicar estilo e index correcto
        if destination == 'dashboard':
            self.btn_dashboard.setObjectName("sidebar_btn_active")
            self.stacked_widget.setCurrentWidget(self.dashboard_view)
        elif destination == 'agenda':
            self.btn_agenda.setObjectName("sidebar_btn_active")
            self.stacked_widget.setCurrentWidget(self.agenda_view)
            self.agenda_view.load_data()
        elif destination == 'patients':
            self.btn_patients.setObjectName("sidebar_btn_active")
            self.stacked_widget.setCurrentWidget(self.patients_view)
            self.patients_view.load_data()
        elif destination == 'users':
            self.btn_users.setObjectName("sidebar_btn_active")
            self.stacked_widget.setCurrentWidget(self.users_view)
        elif destination == 'reports':
            self.btn_reports.setObjectName("sidebar_btn_active")
            self.stacked_widget.setCurrentWidget(self.reports_view)
        elif destination == 'medications':
            self.btn_medications.setObjectName("sidebar_btn_active")
            self.stacked_widget.setCurrentWidget(self.medications_view)
            self.medications_view.load_data()
        elif destination == 'audit':
            self.btn_audit.setObjectName("sidebar_btn_active")
            self.stacked_widget.setCurrentWidget(self.audit_view)
            self.audit_view.load_data()
        elif destination == 'settings':
            self.btn_settings.setObjectName("sidebar_btn_active")
            self.stacked_widget.setCurrentWidget(self.settings_view)
            self.settings_view.load_data()
            
        # Polishing the activated one again
        target_btn = getattr(self, f"btn_{destination}")
        target_btn.style().unpolish(target_btn)
        target_btn.style().polish(target_btn)
