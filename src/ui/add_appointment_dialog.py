from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QDateTimeEdit, QMessageBox
)
from PyQt6.QtCore import Qt, QDateTime
from src.controllers.appointments_controller import AppointmentsController
from src.controllers.patients_controller import PatientsController

class AddAppointmentDialog(QDialog):
    """
    Diálogo para agendar una cita.
    Permite buscar un paciente de la base de datos y asignar fecha/hora.
    """
    def __init__(self, parent=None, paciente_preseleccionado=None):
        super().__init__(parent)
        self.setWindowTitle("Agendar Nueva Cita")
        self.resize(400, 450)
        self.setObjectName("modal_bright")
        self.paciente_preseleccionado = paciente_preseleccionado
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        lbl_title = QLabel("Nueva Cita Médica")
        lbl_title.setObjectName("lbl_headline")
        layout.addWidget(lbl_title)

        self.inputs = {}

        # Paciente
        lbl_paciente = QLabel("Seleccionar Paciente")
        lbl_paciente.setProperty("class", "lbl_form")
        self.inputs['paciente'] = QComboBox()
        self.inputs['paciente'].setEditable(True)
        self.inputs['paciente'].setPlaceholderText("Busque por nombre o cédula...")
        
        # Cargar pacientes
        pacientes = PatientsController.obtener_lista_pacientes()
        for p in pacientes:
            display = f"{p['nombre']} {p['apellido']} ({p['cedula']})"
            self.inputs['paciente'].addItem(display, p['id'])
        
        # Preseleccionar paciente si se proporciona
        if self.paciente_preseleccionado:
            paciente_id = self.paciente_preseleccionado.get('id')
            for i in range(self.inputs['paciente'].count()):
                if self.inputs['paciente'].itemData(i) == paciente_id:
                    self.inputs['paciente'].setCurrentIndex(i)
                    break
            self.inputs['paciente'].setEnabled(False)

        # Fecha y Hora
        lbl_fecha = QLabel("Fecha y Hora de la Cita")
        lbl_fecha.setProperty("class", "lbl_form")
        self.inputs['fecha'] = QDateTimeEdit()
        self.inputs['fecha'].setCalendarPopup(True)
        self.inputs['fecha'].setDateTime(QDateTime.currentDateTime())
        self.inputs['fecha'].setDisplayFormat("yyyy-MM-dd HH:mm")

        # Motivo
        lbl_motivo = QLabel("Motivo de la Cita")
        lbl_motivo.setProperty("class", "lbl_form")
        self.inputs['motivo'] = QLineEdit()
        self.inputs['motivo'].setPlaceholderText("Ej: Control post-operatorio")

        layout.addWidget(lbl_paciente)
        layout.addWidget(self.inputs['paciente'])
        
        layout.addWidget(lbl_fecha)
        layout.addWidget(self.inputs['fecha'])
        
        layout.addWidget(lbl_motivo)
        layout.addWidget(self.inputs['motivo'])

        # Botones
        btn_layout = QHBoxLayout()
        self.btn_cancel = QPushButton("Cancelar")
        self.btn_cancel.setObjectName("btn_secondary")
        self.btn_cancel.clicked.connect(self.reject)

        self.btn_save = QPushButton("Confirmar Cita")
        self.btn_save.clicked.connect(self.handle_save)

        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)

        layout.addLayout(btn_layout)

    def handle_save(self):
        errors = []
        
        index = self.inputs['paciente'].currentIndex()
        if index < 0:
            errors.append("Debe seleccionar un paciente")

        fecha_min = QDateTime.currentDateTime()
        if self.inputs['fecha'].dateTime() < fecha_min:
            errors.append("La fecha y hora debe ser futura")

        motivo = self.inputs['motivo'].text().strip()
        if not motivo:
            errors.append("El motivo de la cita es requerido")
        elif len(motivo) < 3:
            errors.append("El motivo debe tener al menos 3 caracteres")

        if errors:
            QMessageBox.warning(self, "Validación", "Corrija los siguientes errores:\n• " + "\n• ".join(errors))
            return

        paciente_id = self.inputs['paciente'].currentData()
        fecha_hora = self.inputs['fecha'].dateTime().toString("yyyy-MM-dd HH:mm")

        exito, msj = AppointmentsController.agendar_cita(paciente_id, fecha_hora, motivo)
        if exito:
            QMessageBox.information(self, "Cita Agendada", msj)
            self.accept()
        else:
            QMessageBox.critical(self, "Error", msj)
