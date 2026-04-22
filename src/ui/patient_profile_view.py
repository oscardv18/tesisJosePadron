from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QScrollArea, QFrame, QSizePolicy, QDialog, QMessageBox,
    QComboBox, QGridLayout
)
from PyQt6.QtCore import Qt
from datetime import datetime
from src.controllers.medical_controller import MedicalController
from src.controllers.appointments_controller import AppointmentsController
from src.controllers.medical_inventory_controller import MedicalInventoryController
from src.ui.add_consultation_dialog import AddConsultationDialog
from src.ui.add_exam_dialog import AddExamDialog
from src.ui.add_appointment_dialog import AddAppointmentDialog
from src.utils.pdf_generator import generar_historial_pdf

class PatientProfileView(QWidget):
    """
    Vista Integral de Perfil Clínico para el paciente.
    Incorpora la tarjeta (card) resumen y el timeline (historial).
    """
    def __init__(self, paciente_data, volver_callback=None, usuario_data=None):
        """
        paciente_data espera un doc de BD.
        volver_callback es la funcion manejadora del router para retroceder.
        """
        super().__init__()
        self.paciente_data = paciente_data
        self.volver_callback = volver_callback
        self.usuario_data = usuario_data or {"id": 1, "nombre_rol": "Administrador"}
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(24)

        # --- Superior: Acciones Rápidas (Back / CTA) ---
        top_bar = QHBoxLayout()
        self.btn_back = QPushButton("← Regresar")
        self.btn_back.setObjectName("btn_link")
        if self.volver_callback:
            self.btn_back.clicked.connect(self.volver_callback)
            
        top_bar.addWidget(self.btn_back)
        top_bar.addStretch()

        # Botón PDF Exportación
        self.btn_export_pdf = QPushButton("📥 Exportar PDF")
        self.btn_export_pdf.setObjectName("btn_secondary")
        self.btn_export_pdf.clicked.connect(self.exportar_a_pdf)
        top_bar.addWidget(self.btn_export_pdf)
        
        self.btn_new_consulta = QPushButton("+ Nueva Consulta")
        self.btn_new_consulta.clicked.connect(self.open_add_consultation)
        
        self.btn_new_examen = QPushButton("+ Nuevo Examen")
        self.btn_new_examen.setObjectName("btn_secondary")
        self.btn_new_examen.clicked.connect(self.open_add_exam)

        rol = self.usuario_data.get('nombre_rol', '')
        if rol == 'Bioanalista':
            self.btn_new_consulta.hide()
        elif rol in ['Clinico', 'Médico']:
            self.btn_new_examen.hide()
        
        top_bar.addWidget(self.btn_new_examen)
        top_bar.addWidget(self.btn_new_consulta)
        layout.addLayout(top_bar)

        # --- Alerta Crítica (Paso 26) ---
        antecedentes = str(self.paciente_data.get('antecedentes', '')).lower()
        if any(keyword in antecedentes for keyword in ['alergia', 'alérgic', 'diabétic', 'hipertens']):
            alert_frame = QFrame()
            alert_frame.setObjectName("container_card")
            # Override el bg del container para darle styling de Alerta
            alert_frame.setStyleSheet("QFrame#container_card { background-color: #fcf1eb; border-left: 5px solid #d45c43; }")
            alert_layout = QHBoxLayout(alert_frame)
            alert_layout.setContentsMargins(15, 15, 15, 15)
            
            lbl_icon = QLabel("⚠️ ALERTA MÉDICA RIESGO:")
            lbl_icon.setStyleSheet("color: #d45c43; font-weight: 800; font-size: 14px; font-family: 'Inter';")
            
            lbl_alert = QLabel("El paciente presenta alergias o condiciones crónicas en su historial.")
            lbl_alert.setStyleSheet("color: #4c616c; font-size: 14px; font-weight: bold;")
            
            alert_layout.addWidget(lbl_icon)
            alert_layout.addWidget(lbl_alert)
            alert_layout.addStretch()
            
            layout.addWidget(alert_frame)

        # --- Bloque 1: Card de Resumen ---
        card_frame = QFrame()
        card_frame.setObjectName("container_card")
        card_layout = QVBoxLayout(card_frame)
        card_layout.setContentsMargins(24, 24, 24, 24)

        nombre_txt = f"{self.paciente_data['nombre']} {self.paciente_data['apellido']}"
        lbl_nombre = QLabel(nombre_txt)
        lbl_nombre.setObjectName("lbl_display")

        # Tags horizontales para datos clave
        tags_layout = QHBoxLayout()
        lbl_cedula = QLabel(f"Cédula: {self.paciente_data['cedula']}")
        lbl_cedula.setProperty("class", "chip_secondary")
        
        lbl_sexedad = QLabel(f"{self.paciente_data['sexo']}  |  {self.paciente_data.get('edad', '?')} años")
        lbl_sexedad.setProperty("class", "chip_secondary")

        tags_layout.addWidget(lbl_cedula)
        tags_layout.addWidget(lbl_sexedad)
        tags_layout.addStretch()

        lbl_antecedentes = QLabel(f"Antecedentes: {self.paciente_data.get('antecedentes', 'Ninguno reportado')}")
        lbl_antecedentes.setWordWrap(True)
        lbl_antecedentes.setStyleSheet("margin-top: 12px; color: #3e494a; font-size: 14px;")
        
        telefono = self.paciente_data.get('telefono', '')
        email = self.paciente_data.get('email', '')
        
        contacto_layout = QHBoxLayout()
        if telefono:
            lbl_telefono = QLabel(f"📞 {telefono}")
            lbl_telefono.setStyleSheet("color: #016064; font-size: 13px; margin-top: 8px;")
            contacto_layout.addWidget(lbl_telefono)
        if email:
            lbl_email = QLabel(f"✉️ {email}")
            lbl_email.setStyleSheet("color: #016064; font-size: 13px; margin-top: 8px; margin-left: 20px;")
            contacto_layout.addWidget(lbl_email)
        contacto_layout.addStretch()

        card_layout.addWidget(lbl_nombre)
        card_layout.addLayout(tags_layout)
        card_layout.addWidget(lbl_antecedentes)
        card_layout.addLayout(contacto_layout)
        
        layout.addWidget(card_frame)

        # --- Bloque 1.5: Citas Agendadas ---
        self.citas_section = self.crear_seccion_citas()
        layout.addWidget(self.citas_section)

        # --- Bloque 1.7: Recetas Médicas ---
        self.recetas_section = self.crear_seccion_recetas()
        layout.addWidget(self.recetas_section)

        # --- Bloque 2: Línea de Tiempo (Historial Clínico) ---
        lbl_historial = QLabel("Línea de Tiempo Clínica")
        lbl_historial.setObjectName("lbl_headline")
        layout.addWidget(lbl_historial)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setStyleSheet("background-color: transparent;")

        timeline_container = QWidget()
        timeline_container.setStyleSheet("background-color: transparent;")
        self.timeline_layout = QVBoxLayout(timeline_container)
        self.timeline_layout.setContentsMargins(0, 0, 0, 0)
        self.timeline_layout.setSpacing(16)

        self.load_timeline_data()
        
        self.timeline_layout.addStretch()
        scroll_area.setWidget(timeline_container)
        layout.addWidget(scroll_area)

    def crear_seccion_citas(self):
        frame = QFrame()
        frame.setObjectName("container_card")
        layout = QVBoxLayout(frame)
        
        header = QHBoxLayout()
        lbl_titulo = QLabel("Citas Agendadas")
        lbl_titulo.setObjectName("lbl_headline")
        
        self.btn_agendar = QPushButton("+ Agendar Cita")
        self.btn_agendar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_agendar.clicked.connect(self.open_agendar_cita)
        
        header.addWidget(lbl_titulo)
        header.addStretch()
        header.addWidget(self.btn_agendar)
        layout.addLayout(header)
        
        self.citas_container = QWidget()
        self.citas_layout = QVBoxLayout(self.citas_container)
        self.citas_layout.setContentsMargins(0, 0, 0, 0)
        self.citas_layout.setSpacing(10)
        
        self.load_citas_data()
        
        layout.addWidget(self.citas_container)
        return frame

    def load_citas_data(self):
        while self.citas_layout.count():
            item = self.citas_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        
        citas = AppointmentsController.obtener_citas_por_paciente(self.paciente_data['id'])
        
        if not citas:
            lbl_vacio = QLabel("No hay citas agendadas para este paciente.")
            lbl_vacio.setStyleSheet("color: #6e797a; font-style: italic; margin: 10px;")
            self.citas_layout.addWidget(lbl_vacio)
        else:
            for cita in citas:
                self.crear_cita_card(cita)

    def crear_cita_card(self, cita):
        card = QFrame()
        card.setObjectName("container_card")
        card.setStyleSheet("QFrame { border: 1px solid #e1e3e4; margin-bottom: 8px; }")
        layout = QGridLayout(card)
        
        try:
            fecha_dt = datetime.strptime(cita['fecha_hora'], "%Y-%m-%d %H:%M:%S")
            fecha_str = fecha_dt.strftime("%d/%m/%Y - %I:%M %p")
        except:
            fecha_str = cita['fecha_hora']
        
        estado = cita['estado']
        color_estado = "#4c616c"
        bg_estado = "#f5f5f5"
        
        if estado == "Pendiente":
            color_estado = "#b8860b"
            bg_estado = "#fff8e1"
        elif estado == "Completada":
            color_estado = "#2e7d32"
            bg_estado = "#e8f5e9"
        elif estado == "Cancelada":
            color_estado = "#c62828"
            bg_estado = "#ffebee"
        
        lbl_fecha = QLabel(f"📅 {fecha_str}")
        lbl_fecha.setStyleSheet("font-weight: bold; color: #3e494a;")
        
        lbl_motivo = QLabel(cita['motivo'])
        lbl_motivo.setWordWrap(True)
        lbl_motivo.setStyleSheet("color: #4c616c;")
        
        combo_estado = QComboBox()
        combo_estado.addItems(["Pendiente", "Completada", "Cancelada"])
        combo_estado.setCurrentText(estado)
        combo_estado.setStyleSheet(f"""
            QComboBox {{
                background-color: {bg_estado};
                color: {color_estado};
                padding: 4px 8px;
                border-radius: 4px;
                font-weight: bold;
            }}
        """)
        combo_estado.currentTextChanged.connect(lambda text, cid=cita['id']: self.cambiar_estado_cita(cid, text))
        
        layout.addWidget(lbl_fecha, 0, 0)
        layout.addWidget(combo_estado, 0, 1, Qt.AlignmentFlag.AlignRight)
        layout.addWidget(lbl_motivo, 1, 0, 1, 2)
        
        self.citas_layout.addWidget(card)

    def cambiar_estado_cita(self, cita_id, nuevo_estado):
        AppointmentsController.cambiar_estado(cita_id, nuevo_estado)
        self.load_citas_data()

    def open_agendar_cita(self):
        dialog = AddAppointmentDialog(self, self.paciente_data)
        if dialog.exec():
            self.load_citas_data()

    def crear_seccion_recetas(self):
        frame = QFrame()
        frame.setObjectName("container_card")
        layout = QVBoxLayout(frame)
        
        header = QHBoxLayout()
        lbl_titulo = QLabel("Recetas Médicas")
        lbl_titulo.setObjectName("lbl_headline")
        
        header.addWidget(lbl_titulo)
        header.addStretch()
        layout.addLayout(header)
        
        self.recetas_container = QWidget()
        self.recetas_layout = QVBoxLayout(self.recetas_container)
        self.recetas_layout.setContentsMargins(0, 0, 0, 0)
        self.recetas_layout.setSpacing(10)
        
        self.load_recetas_data()
        
        layout.addWidget(self.recetas_container)
        return frame

    def load_recetas_data(self):
        while self.recetas_layout.count():
            item = self.recetas_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        
        recetas = MedicalInventoryController.obtener_recetas_paciente(self.paciente_data['id'])
        
        if not recetas:
            lbl_vacio = QLabel("No hay recetas médicas para este paciente.")
            lbl_vacio.setStyleSheet("color: #6e797a; font-style: italic; margin: 10px;")
            self.recetas_layout.addWidget(lbl_vacio)
        else:
            for receta in recetas:
                self.crear_receta_card(receta)

    def crear_receta_card(self, receta):
        card = QFrame()
        card.setObjectName("container_card")
        card.setStyleSheet("QFrame { border: 1px solid #e1e3e4; margin-bottom: 8px; }")
        layout = QVBoxLayout(card)
        
        try:
            fecha_dt = datetime.strptime(receta['fecha'], "%Y-%m-%d %H:%M:%S")
            fecha_str = fecha_dt.strftime("%d/%m/%Y")
        except:
            fecha_str = receta.get('fecha', '')[:10] if receta.get('fecha') else 'N/A'
        
        header = QLabel(f"💊 {fecha_str} - Dr. {receta.get('medico', 'N/A')}")
        header.setStyleSheet("font-weight: bold; color: #016064;")
        
        layout.addWidget(header)
        
        if receta.get('observaciones'):
            obs = QLabel(f"Observaciones: {receta['observaciones']}")
            obs.setStyleSheet("color: #4c616c; font-size: 13px; margin-bottom: 8px;")
            obs.setWordWrap(True)
            layout.addWidget(obs)
        
        for med in receta.get('medicamentos', []):
            med_text = f"• {med.get('nombre', 'N/A')}"
            if med.get('presentacion'):
                med_text += f" ({med['presentacion']})"
            med_text += f" - {med.get('dosis', '')}"
            if med.get('frecuencia'):
                med_text += f" - {med['frecuencia']}"
            if med.get('duracion'):
                med_text += f" - {med['duracion']}"
            
            lbl_med = QLabel(med_text)
            lbl_med.setStyleSheet("color: #3e494a; font-size: 13px; margin-left: 10px;")
            layout.addWidget(lbl_med)
        
        self.recetas_layout.addWidget(card)

    def load_timeline_data(self):
        # Limpiar timeline layout actual (excepto el stretch final, así que borramos todo hacia atrás)
        while self.timeline_layout.count() > 0:
            item = self.timeline_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        historial = MedicalController.obtener_historial_clinico(self.paciente_data['id'])
        
        if not historial:
            lbl_vacio = QLabel("No hay registros clínicos para este paciente.")
            lbl_vacio.setStyleSheet("color: #6e797a; font-style: italic;")
            self.timeline_layout.addWidget(lbl_vacio)
        else:
            for evento in historial:
                self.crear_timeline_card(evento)
                
        self.timeline_layout.addStretch()

    def crear_timeline_card(self, evento):
        item_frame = QFrame()
        item_frame.setObjectName("container_card")
        item_layout = QVBoxLayout(item_frame)
        
        is_consulta = evento['tipo_evento'] == 'consulta'
        
        # Estética de Stitch dependiendo del tipo de evento
        header_color = "#016064" if is_consulta else "#4c616c" # Primario para consulta, Secundario para examen
        titulo = "Consulta Médica" if is_consulta else f"Examen: {evento['tipo']}"
        
        lbl_tipo = QLabel(titulo)
        lbl_tipo.setStyleSheet(f"font-weight: bold; font-family: 'Inter'; font-size: 14px; color: {header_color};")
        
        lbl_fecha = QLabel(evento['fecha'])
        lbl_fecha.setProperty("class", "lbl_form")
        
        if is_consulta:
            lbl_1 = QLabel(f"<b>Motivo:</b> {evento['motivo']}")
            lbl_2 = QLabel(f"<b>Diagnóstico:</b> {evento.get('diagnostico', 'N/A')}")
        else:
            lbl_1 = QLabel("<b>Resultados del Laboratorio:</b>")
            lbl_2 = QLabel(evento['resultados'])
            lbl_2.setWordWrap(True)
        
        lbl_1.setWordWrap(True)
        
        item_layout.addWidget(lbl_fecha)
        item_layout.addWidget(lbl_tipo)
        item_layout.addWidget(lbl_1)
        item_layout.addWidget(lbl_2)
        
        # Insertamos antes del stretch
        count = self.timeline_layout.count()
        if count > 0:
            self.timeline_layout.insertWidget(count - 1, item_frame)
        else:
            self.timeline_layout.addWidget(item_frame)

    def open_add_consultation(self):
        dialog = AddConsultationDialog(self.paciente_data, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_timeline_data()
            
    def open_add_exam(self):
        dialog = AddExamDialog(self.paciente_data['id'], self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_timeline_data()

    def exportar_a_pdf(self):
        try:
            historial = MedicalController.obtener_historial_clinico(self.paciente_data['id'])
            filename = generar_historial_pdf(self.paciente_data, historial)
            # QMessageBox.information(self, "PDF Generado", f"Historial guardado como:\n{filename}")
        except Exception as e:
            QMessageBox.critical(self, "Error al generar PDF", f"Hubo un error exportando el historial: {str(e)}")
