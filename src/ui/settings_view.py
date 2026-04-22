from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QLineEdit, QMessageBox
)
from PyQt6.QtCore import Qt
from src.controllers.settings_controller import SettingsController

class SettingsView(QWidget):
    """
    Vista del Panel de Configuración Dinámica de la Clínica.
    """
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(24)
        
        lbl_headline = QLabel("Ajustes Clínicos y Constantes")
        lbl_headline.setObjectName("lbl_headline")
        layout.addWidget(lbl_headline)

        # Frame contenedor
        card_frame = QFrame()
        card_frame.setObjectName("container_card")
        card_layout = QVBoxLayout(card_frame)
        card_layout.setContentsMargins(24, 24, 24, 24)
        card_layout.setSpacing(16)

        # Campos
        self.inputs = {}
        
        lbl_nombre = QLabel("Nombre Legal de la Fundación/Institución")
        lbl_nombre.setProperty("class", "lbl_form")
        self.inputs['clinica_nombre'] = QLineEdit()
        self.inputs['clinica_nombre'].setPlaceholderText("Ej: Fundación Creando Mi Vida")
        
        lbl_rif = QLabel("RIF / Identificación Fiscal")
        lbl_rif.setProperty("class", "lbl_form")
        self.inputs['clinica_rif'] = QLineEdit()
        self.inputs['clinica_rif'].setPlaceholderText("Ej: J-12345678-9")
        
        lbl_tel = QLabel("Teléfono de Contacto Principal")
        lbl_tel.setProperty("class", "lbl_form")
        self.inputs['clinica_telefono'] = QLineEdit()

        card_layout.addWidget(lbl_nombre)
        card_layout.addWidget(self.inputs['clinica_nombre'])
        card_layout.addWidget(lbl_rif)
        card_layout.addWidget(self.inputs['clinica_rif'])
        card_layout.addWidget(lbl_tel)
        card_layout.addWidget(self.inputs['clinica_telefono'])

        btn_container = QHBoxLayout()
        btn_container.addStretch()
        
        self.btn_save = QPushButton("Guardar Cambios")
        self.btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save.clicked.connect(self.guardar_ajustes)
        btn_container.addWidget(self.btn_save)
        
        card_layout.addLayout(btn_container)
        layout.addWidget(card_frame)
        layout.addStretch()
        
        self.load_data()

    def load_data(self):
        config_db = SettingsController.obtener_configuraciones()
        for clave, valor in config_db.items():
            if clave in self.inputs:
                self.inputs[clave].setText(str(valor))

    def guardar_ajustes(self):
        nuevos_datos = {
            'clinica_nombre': self.inputs['clinica_nombre'].text().strip(),
            'clinica_rif': self.inputs['clinica_rif'].text().strip(),
            'clinica_telefono': self.inputs['clinica_telefono'].text().strip()
        }
        
        exito, msg = SettingsController.actualizar_configuracion(nuevos_datos)
        if exito:
            QMessageBox.information(self, "Éxito", msg)
        else:
            QMessageBox.critical(self, "Error", f"Fallo al guardar: {msg}")
