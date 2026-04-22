from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QTextEdit, QPushButton, QMessageBox, QDateEdit
)
from PyQt6.QtCore import Qt, QDate
from src.controllers.medical_controller import MedicalController
from src.utils.pdf_generator import generar_recipe_pdf

class AddConsultationDialog(QDialog):
    """
    Diálogo para registrar una nueva consulta médica de un paciente.
    """
    def __init__(self, paciente_data, parent=None):
        super().__init__(parent)
        self.paciente_data = paciente_data
        self.paciente_id = paciente_data['id']
        self.setWindowTitle("Nueva Consulta")
        self.resize(600, 700)
        self.setObjectName("modal_bright")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        lbl_headline = QLabel("Registrar Especialidad Clínica")
        lbl_headline.setObjectName("lbl_headline")
        layout.addWidget(lbl_headline)

        # Campos
        self.inputs = {}

        # Fecha
        lbl_fecha = QLabel("Fecha de Evaluación")
        lbl_fecha.setProperty("class", "lbl_form")
        self.inputs['fecha'] = QDateEdit()
        self.inputs['fecha'].setCalendarPopup(True)
        self.inputs['fecha'].setDate(QDate.currentDate())
        self.inputs['fecha'].setDisplayFormat("yyyy-MM-dd")

        lbl_motivo = QLabel("Motivo de Consulta")
        lbl_motivo.setProperty("class", "lbl_form")
        self.inputs['motivo'] = QTextEdit()
        self.inputs['motivo'].setMaximumHeight(60)

        lbl_sintomas = QLabel("Síntomas Reportados")
        lbl_sintomas.setProperty("class", "lbl_form")
        self.inputs['sintomas'] = QTextEdit()
        self.inputs['sintomas'].setMaximumHeight(80)

        lbl_diagnostico = QLabel("Diagnóstico")
        lbl_diagnostico.setProperty("class", "lbl_form")
        self.inputs['diagnostico'] = QTextEdit()
        self.inputs['diagnostico'].setMaximumHeight(80)

        lbl_tratamiento = QLabel("Tratamiento Recomendado (Interno)")
        lbl_tratamiento.setProperty("class", "lbl_form")
        self.inputs['tratamiento'] = QTextEdit()
        self.inputs['tratamiento'].setMaximumHeight(60)

        lbl_prescripcion = QLabel("Prescripción Médica (Récipe / Opcional)")
        lbl_prescripcion.setProperty("class", "lbl_form")
        self.inputs['prescripcion'] = QTextEdit()
        self.inputs['prescripcion'].setPlaceholderText("Si llena este campo, se auto-generará un Récipe en PDF.")
        self.inputs['prescripcion'].setMaximumHeight(80)
        
        layout.addWidget(lbl_fecha)
        layout.addWidget(self.inputs['fecha'])
        
        layout.addWidget(lbl_motivo)
        layout.addWidget(self.inputs['motivo'])
        
        layout.addWidget(lbl_sintomas)
        layout.addWidget(self.inputs['sintomas'])
        
        layout.addWidget(lbl_diagnostico)
        layout.addWidget(self.inputs['diagnostico'])
        
        layout.addWidget(lbl_tratamiento)
        layout.addWidget(self.inputs['tratamiento'])

        layout.addWidget(lbl_prescripcion)
        layout.addWidget(self.inputs['prescripcion'])

        # Botones
        button_layout = QHBoxLayout()
        self.btn_cancel = QPushButton("Cancelar")
        self.btn_cancel.setObjectName("btn_secondary")
        self.btn_cancel.clicked.connect(self.reject)

        self.btn_save = QPushButton("Guardar Consulta")
        self.btn_save.clicked.connect(self.handle_save)

        button_layout.addStretch()
        button_layout.addWidget(self.btn_cancel)
        button_layout.addWidget(self.btn_save)

        layout.addLayout(button_layout)

    def handle_save(self):
        motivo = self.inputs['motivo'].toPlainText().strip()
        if not motivo:
            QMessageBox.warning(self, "Requerido", "El motivo es obligatorio.")
            return

        datos = {
            'paciente_id': self.paciente_id,
            'fecha': self.inputs['fecha'].date().toString("yyyy-MM-dd"),
            'motivo': motivo,
            'sintomas': self.inputs['sintomas'].toPlainText().strip(),
            'diagnostico': self.inputs['diagnostico'].toPlainText().strip(),
            'tratamiento': self.inputs['tratamiento'].toPlainText().strip()
        }

        exito, msg = MedicalController.registrar_consulta(datos)
        if exito:
            prescripcion_txt = self.inputs['prescripcion'].toPlainText().strip()
            if prescripcion_txt:
                try:
                    generar_recipe_pdf(self.paciente_data, prescripcion_txt)
                except Exception as e:
                    QMessageBox.warning(self, "Error con Récipe", f"La consulta se guardó, pero hubo un error generando el PDF del récipe: {str(e)}")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", f"Error guardando: {msg}")
