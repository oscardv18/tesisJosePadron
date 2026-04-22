from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt
from src.controllers.patients_controller import PatientsController
from src.controllers.medical_controller import MedicalController
from src.utils.pdf_generator import generar_reporte_global_pacientes

class ReportsView(QWidget):
    """
    Centro global de reportes para la clínica.
    """
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(24)
        
        # --- Cabecera ---
        lbl_headline = QLabel("Centro Global de Reportes")
        lbl_headline.setObjectName("lbl_headline")
        layout.addWidget(lbl_headline)

        # Info
        lbl_info = QLabel("Seleccione el reporte maestro que necesita generar. Los documentos se compilarán en PDF de alta calidad y se abrirán automáticamente.")
        lbl_info.setStyleSheet("color: #4c616c; font-size: 14px;")
        lbl_info.setWordWrap(True)
        layout.addWidget(lbl_info)

        # --- Contenedor de Botones ---
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)

        # Card 1: Directorio General
        card_dir = QFrame()
        card_dir.setObjectName("container_card")
        card_dir_layout = QVBoxLayout(card_dir)
        card_dir_layout.setContentsMargins(24, 24, 24, 24)
        
        lbl_dir_title = QLabel("Directorio Maestro")
        lbl_dir_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #016064;")
        lbl_dir_desc = QLabel("Exporta la lista completa de pacientes activos registrados en el sistema, incluyendo información de contacto y demográfica.")
        lbl_dir_desc.setWordWrap(True)
        lbl_dir_desc.setStyleSheet("color: #4c616c; margin-top: 5px; margin-bottom: 15px;")
        
        btn_export_dir = QPushButton("Exportar Censo a PDF")
        btn_export_dir.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_export_dir.clicked.connect(self.exportar_pacientes)
        
        card_dir_layout.addWidget(lbl_dir_title)
        card_dir_layout.addWidget(lbl_dir_desc)
        card_dir_layout.addWidget(btn_export_dir)
        cards_layout.addWidget(card_dir)

        # Espaciador para no hacer las tarjetas gigantes horizontalmente si la pantalla es muy ancha
        cards_layout.addStretch()
        
        layout.addLayout(cards_layout)
        layout.addStretch()

    def exportar_pacientes(self):
        try:
            pacientes = PatientsController.obtener_lista_pacientes()
            if not pacientes:
                QMessageBox.warning(self, "Sin datos", "No hay pacientes registrados en el sistema.")
                return
                
            filename = generar_reporte_global_pacientes(pacientes)
        except Exception as e:
            QMessageBox.critical(self, "Error de Sistema", f"Fallo en la generación PDF:\n{str(e)}")
