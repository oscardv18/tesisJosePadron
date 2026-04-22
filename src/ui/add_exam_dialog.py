from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QComboBox, QTextEdit, QPushButton, QMessageBox, QDateEdit
)
from PyQt6.QtCore import Qt, QDate
from src.controllers.medical_controller import MedicalController

class AddExamDialog(QDialog):
    """
    Diálogo para registrar un nuevo examen/laboratorio del paciente.
    """
    def __init__(self, paciente_id, parent=None):
        super().__init__(parent)
        self.paciente_id = paciente_id
        self.setWindowTitle("Nuevo Examen")
        self.resize(500, 500)
        self.setObjectName("modal_bright")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        lbl_headline = QLabel("Registrar Laboratorio / Examen")
        lbl_headline.setObjectName("lbl_headline")
        layout.addWidget(lbl_headline)

        # Campos
        self.inputs = {}

        lbl_fecha = QLabel("Fecha de Recepción")
        lbl_fecha.setProperty("class", "lbl_form")
        self.inputs['fecha'] = QDateEdit()
        self.inputs['fecha'].setCalendarPopup(True)
        self.inputs['fecha'].setDate(QDate.currentDate())
        self.inputs['fecha'].setDisplayFormat("yyyy-MM-dd")

        lbl_tipo = QLabel("Tipo de Examen")
        lbl_tipo.setProperty("class", "lbl_form")
        self.inputs['tipo'] = QComboBox()
        self.inputs['tipo'].addItems([
            "", "Hematología Completa", "Perfil 20", 
            "Examen de Orina", "Examen de Heces", 
            "Marcadores Tumorales", "Electrocardiograma", "Otro"
        ])

        lbl_res = QLabel("Resultados y Observaciones")
        lbl_res.setProperty("class", "lbl_form")
        self.inputs['resultados'] = QTextEdit()

        layout.addWidget(lbl_fecha)
        layout.addWidget(self.inputs['fecha'])
        layout.addWidget(lbl_tipo)
        layout.addWidget(self.inputs['tipo'])
        layout.addWidget(lbl_res)
        layout.addWidget(self.inputs['resultados'])

        # Botones
        button_layout = QHBoxLayout()
        self.btn_cancel = QPushButton("Cancelar")
        self.btn_cancel.setObjectName("btn_secondary")
        self.btn_cancel.clicked.connect(self.reject)

        self.btn_save = QPushButton("Guardar Examen")
        self.btn_save.clicked.connect(self.handle_save)

        button_layout.addStretch()
        button_layout.addWidget(self.btn_cancel)
        button_layout.addWidget(self.btn_save)

        layout.addLayout(button_layout)

    def handle_save(self):
        tipo = self.inputs['tipo'].currentText()
        resultados = self.inputs['resultados'].toPlainText().strip()
        
        if not tipo or not resultados:
            QMessageBox.warning(self, "Requerido", "Debe agragar el tipo de examen y los resultados.")
            return

        datos = {
            'paciente_id': self.paciente_id,
            'fecha': self.inputs['fecha'].date().toString("yyyy-MM-dd"),
            'tipo': tipo,
            'resultados': resultados
        }

        exito, msg = MedicalController.registrar_examen(datos)
        if exito:
            self.accept()
        else:
            QMessageBox.critical(self, "Error", f"Error guardando: {msg}")
