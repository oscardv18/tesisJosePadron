from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QDateEdit, QTextEdit, QMessageBox
)
from PyQt6.QtCore import Qt, QDate
from src.controllers.patients_controller import PatientsController

class AddPatientDialog(QDialog):
    """
    Diálogo para registrar un nuevo paciente. 
    Diseñado bajo la "No-Line Rule" y colores modales de Vitalis Desktop.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Nuevo Paciente")
        self.resize(500, 600)
        
        # Overlay/Modal styling: surface_bright
        self.setObjectName("modal_bright")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        # Title
        lbl_title = QLabel("Registro Médico")
        lbl_title.setObjectName("lbl_headline")
        layout.addWidget(lbl_title)

        # Campos
        self.inputs = {}
        
        # Cedula
        lbl_cedula = QLabel("Cédula de Identidad")
        lbl_cedula.setProperty("class", "lbl_form")
        self.inputs['cedula'] = QLineEdit()
        self.inputs['cedula'].setPlaceholderText("Ej: 12345678")
        self.inputs['cedula'].setText("V-")
        self.inputs['cedula'].setCursorPosition(2)
        self.inputs['cedula'].textChanged.connect(self._on_cedula_changed)
        
        self.inputs['cedula'].editingFinished.connect(lambda: self._format_cedula_on_focus_lost(self.inputs['cedula']))
        
        # Nombres
        lbl_nombre = QLabel("Nombre")
        lbl_nombre.setProperty("class", "lbl_form")
        self.inputs['nombre'] = QLineEdit()
        
        # Apellidos
        lbl_apellido = QLabel("Apellido")
        lbl_apellido.setProperty("class", "lbl_form")
        self.inputs['apellido'] = QLineEdit()

        # Fecha de Nacimiento
        lbl_fecha = QLabel("Fecha de Nacimiento")
        lbl_fecha.setProperty("class", "lbl_form")
        self.inputs['fecha'] = QDateEdit()
        self.inputs['fecha'].setCalendarPopup(True)
        self.inputs['fecha'].setDate(QDate.currentDate().addYears(-30))
        self.inputs['fecha'].setDisplayFormat("yyyy-MM-dd")

        # Sexo
        lbl_sexo = QLabel("Sexo")
        lbl_sexo.setProperty("class", "lbl_form")
        self.inputs['sexo'] = QComboBox()
        self.inputs['sexo'].addItems(["", "Femenino", "Masculino"])
        
        # Antecedentes
        lbl_antecedentes = QLabel("Antecedentes Médicos (Opcional)")
        lbl_antecedentes.setProperty("class", "lbl_form")
        self.inputs['antecedentes'] = QTextEdit()
        self.inputs['antecedentes'].setPlaceholderText("Alergias, operaciones previas, etc...")
        
        # Teléfono
        lbl_telefono = QLabel("Teléfono (Opcional)")
        lbl_telefono.setProperty("class", "lbl_form")
        self.inputs['telefono'] = QLineEdit()
        self.inputs['telefono'].setPlaceholderText("Ej: 0414-1234567")
        
        # Email
        lbl_email = QLabel("Correo Electrónico (Opcional)")
        lbl_email.setProperty("class", "lbl_form")
        self.inputs['email'] = QLineEdit()
        self.inputs['email'].setPlaceholderText("Ej: correo@ejemplo.com")
        
        layout.addWidget(lbl_cedula)
        layout.addWidget(self.inputs['cedula'])
        
        layout.addWidget(lbl_nombre)
        layout.addWidget(self.inputs['nombre'])
        
        layout.addWidget(lbl_apellido)
        layout.addWidget(self.inputs['apellido'])
        
        layout.addWidget(lbl_fecha)
        layout.addWidget(self.inputs['fecha'])
        
        layout.addWidget(lbl_sexo)
        layout.addWidget(self.inputs['sexo'])
        
        layout.addWidget(lbl_antecedentes)
        layout.addWidget(self.inputs['antecedentes'])
        
        layout.addWidget(lbl_telefono)
        layout.addWidget(self.inputs['telefono'])
        
        layout.addWidget(lbl_email)
        layout.addWidget(self.inputs['email'])

        # Botones inferiores (Cancelar / Guardar)
        button_layout = QHBoxLayout()
        self.btn_cancel = QPushButton("Cancelar")
        self.btn_cancel.setObjectName("btn_secondary")
        self.btn_cancel.clicked.connect(self.reject)

        self.btn_save = QPushButton("Guardar Paciente")
        self.btn_save.clicked.connect(self.handle_save)
        
        button_layout.addStretch()
        button_layout.addWidget(self.btn_cancel)
        button_layout.addWidget(self.btn_save)

        layout.addLayout(button_layout)

    def _on_cedula_changed(self, text):
        cedula_input = self.inputs['cedula']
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
        elif text == 'V-' or text == 'E-' or text == 'J-' or text == 'P-' or text == 'G-':
            input_field.setText('')

    def handle_save(self):
        errors = []
        
        cedula = self.inputs['cedula'].text().strip().upper()
        nombre = self.inputs['nombre'].text().strip()
        apellido = self.inputs['apellido'].text().strip()
        sexo = self.inputs['sexo'].currentText()
        fecha_nacimiento = self.inputs['fecha'].date().toString("yyyy-MM-dd")
        antecedentes = self.inputs['antecedentes'].toPlainText().strip()
        telefono = self.inputs['telefono'].text().strip()
        email = self.inputs['email'].text().strip()

        cedula_limpia = cedula.replace('V-', '').replace('E-', '').replace('J-', '').replace('P-', '').replace('G-', '')
        if not cedula_limpia.isdigit() or len(cedula_limpia) < 5 or len(cedula_limpia) > 8:
            if cedula and cedula not in ['V-', 'E-', 'J-', 'P-', 'G-']:
                errors.append("Cédula inválida (mínimo 5 dígitos, máximo 8)")

        if not cedula or cedula in ['V-', 'E-', 'J-', 'P-', 'G-', '']:
            errors.append("Cédula es requerida")
        if not nombre:
            errors.append("Nombre es requerido")
        if not apellido:
            errors.append("Apellido es requerido")
        if not sexo:
            errors.append("Sexo es requerido")

        fecha_max = QDate.currentDate()
        if self.inputs['fecha'].date() > fecha_max:
            errors.append("Fecha de nacimiento no puede ser futura")

        if errors:
            QMessageBox.warning(self, "Validación de Datos", "Corrija los siguientes errores:\n• " + "\n• ".join(errors))
            return

        datos = {
            "cedula": cedula,
            "nombre": nombre,
            "apellido": apellido,
            "sexo": sexo,
            "fecha_nacimiento": fecha_nacimiento,
            "antecedentes": antecedentes,
            "telefono": telefono,
            "email": email
        }
        
        exito, msj = PatientsController.registrar_paciente(datos)
        if exito:
            self.accept()
        else:
            QMessageBox.critical(self, "Error de Sistema", f"No se pudo guardar: {msj}")
