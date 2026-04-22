from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QMessageBox, QDateEdit
)
from PyQt6.QtCore import Qt, QDate
from src.controllers.admin_controller import AdminController

class AddUserDialog(QDialog):
    """
    Diálogo para registrar nuevo personal médico o administrativo.
    Sigue el estilo Vitalis Desktop (modal_bright).
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Registrar Nuevo Personal")
        self.resize(450, 600)
        self.setObjectName("modal_bright")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(14)

        lbl_title = QLabel("Nuevo Registro de Personal")
        lbl_title.setObjectName("lbl_headline")
        layout.addWidget(lbl_title)

        self.inputs = {}

        lbl_nombre = QLabel("Nombre Completo *")
        lbl_nombre.setProperty("class", "lbl_form")
        self.inputs['nombre'] = QLineEdit()
        self.inputs['nombre'].setPlaceholderText("Ej: Dr. Juan Pérez")

        lbl_cedula = QLabel("Cédula de Identidad *")
        lbl_cedula.setProperty("class", "lbl_form")
        self.inputs['cedula'] = QLineEdit()
        self.inputs['cedula'].setPlaceholderText("Ej: 12345678")
        self.inputs['cedula'].setText("V-")
        self.inputs['cedula'].setCursorPosition(2)
        self.inputs['cedula'].textChanged.connect(lambda t: self._on_cedula_changed(t, self.inputs['cedula']))
        self.inputs['cedula'].editingFinished.connect(lambda: self._format_cedula_on_focus_lost(self.inputs['cedula']))

        lbl_rol = QLabel("Rol del Sistema *")
        lbl_rol.setProperty("class", "lbl_form")
        self.inputs['rol'] = QComboBox()
        self.inputs['rol'].addItem("Administrador", 1)
        self.inputs['rol'].addItem("Médico / Clínico", 2)
        self.inputs['rol'].addItem("Bioanalista", 3)

        lbl_especialidad = QLabel("Especialidad")
        lbl_especialidad.setProperty("class", "lbl_form")
        self.inputs['especialidad'] = QComboBox()
        self.inputs['especialidad'].addItems([
            "", "Medicina General", "Pediatría", "Ginecología", "Cardiología",
            "Dermatología", "Neurología", "Oftalmología", "Ortopedia", "Psicología",
            "Nutrición", "Laboratorio Clínico", "Otro"
        ])

        lbl_telefono = QLabel("Teléfono")
        lbl_telefono.setProperty("class", "lbl_form")
        self.inputs['telefono'] = QLineEdit()
        self.inputs['telefono'].setPlaceholderText("Ej: 0414-1234567")

        lbl_email = QLabel("Correo Electrónico")
        lbl_email.setProperty("class", "lbl_form")
        self.inputs['email'] = QLineEdit()
        self.inputs['email'].setPlaceholderText("Ej: correo@ejemplo.com")

        lbl_direccion = QLabel("Dirección")
        lbl_direccion.setProperty("class", "lbl_form")
        self.inputs['direccion'] = QLineEdit()
        self.inputs['direccion'].setPlaceholderText("Dirección de habitación")

        lbl_fecha = QLabel("Fecha de Ingreso")
        lbl_fecha.setProperty("class", "lbl_form")
        self.inputs['fecha_ingreso'] = QDateEdit()
        self.inputs['fecha_ingreso'].setCalendarPopup(True)
        self.inputs['fecha_ingreso'].setDate(QDate.currentDate())
        self.inputs['fecha_ingreso'].setDisplayFormat("yyyy-MM-dd")

        lbl_pass = QLabel("Contraseña Inicial *")
        lbl_pass.setProperty("class", "lbl_form")
        self.inputs['password'] = QLineEdit()
        self.inputs['password'].setEchoMode(QLineEdit.EchoMode.Password)
        self.inputs['password'].setPlaceholderText("Mínimo 6 caracteres")

        layout.addWidget(lbl_nombre)
        layout.addWidget(self.inputs['nombre'])
        layout.addWidget(lbl_cedula)
        layout.addWidget(self.inputs['cedula'])
        layout.addWidget(lbl_rol)
        layout.addWidget(self.inputs['rol'])
        layout.addWidget(lbl_especialidad)
        layout.addWidget(self.inputs['especialidad'])
        layout.addWidget(lbl_telefono)
        layout.addWidget(self.inputs['telefono'])
        layout.addWidget(lbl_email)
        layout.addWidget(self.inputs['email'])
        layout.addWidget(lbl_direccion)
        layout.addWidget(self.inputs['direccion'])
        layout.addWidget(lbl_fecha)
        layout.addWidget(self.inputs['fecha_ingreso'])
        layout.addWidget(lbl_pass)
        layout.addWidget(self.inputs['password'])

        btn_layout = QHBoxLayout()
        self.btn_cancel = QPushButton("Cancelar")
        self.btn_cancel.setObjectName("btn_secondary")
        self.btn_cancel.clicked.connect(self.reject)

        self.btn_save = QPushButton("Registrar Personal")
        self.btn_save.clicked.connect(self.handle_save)

        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)

        layout.addLayout(btn_layout)

    def _on_cedula_changed(self, text, cedula_input):
        if not text.startswith('V-') and not text.startswith('E-') and not text.startswith('J-') and not text.startswith('P-') and not text.startswith('G-'):
            if text:
                cedula_input.blockSignals(True)
                cedula_input.setText('V-' + text.replace('V-', '').replace('E-', '').replace('J-', '').replace('P-', '').replace('G-', ''))
                cedula_input.blockSignals(False)
                cedula_input.setCursorPosition(2)

    def _format_cedula_on_focus_lost(self, input_field):
        text = input_field.text().strip().upper()
        if text and not text.startswith(('V-', 'E-', 'J-', 'P-', 'G-')):
            input_field.setText('V-' + text)
        elif text in ['V-', 'E-', 'J-', 'P-', 'G-']:
            input_field.setText('')

    def handle_save(self):
        nombre = self.inputs['nombre'].text().strip()
        cedula = self.inputs['cedula'].text().strip().upper()
        rol_id = self.inputs['rol'].currentData()
        password = self.inputs['password'].text().strip()

        cedula_limpia = cedula.replace('V-', '').replace('E-', '').replace('J-', '').replace('P-', '').replace('G-', '')
        if not nombre or not cedula or cedula in ['V-', 'E-', 'J-', 'P-', 'G-', '']:
            QMessageBox.warning(self, "Campos Obligatorios", "Nombre, Cédula y Contraseña son requeridos.")
            return
        
        if not cedula_limpia.isdigit() or len(cedula_limpia) < 5 or len(cedula_limpia) > 8:
            QMessageBox.warning(self, "Validación", "Cédula inválida (mínimo 5 dígitos, máximo 8).")
            return
        
        if len(password) < 6:
            QMessageBox.warning(self, "Seguridad", "La contraseña debe tener al menos 6 caracteres.")
            return

        datos = {
            "nombre_completo": nombre,
            "cedula": cedula,
            "rol_id": rol_id,
            "password": password,
            "telefono": self.inputs['telefono'].text().strip(),
            "email": self.inputs['email'].text().strip(),
            "especialidad": self.inputs['especialidad'].currentText(),
            "direccion": self.inputs['direccion'].text().strip(),
            "fecha_ingreso": self.inputs['fecha_ingreso'].date().toString("yyyy-MM-dd")
        }

        exito, msj = AdminController.registrar_usuario(datos)
        if exito:
            QMessageBox.information(self, "Éxito", msj)
            self.accept()
        else:
            QMessageBox.critical(self, "Error", f"No se pudo registrar: {msj}")
