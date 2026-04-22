from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView
)
from PyQt6.QtCore import Qt
from src.controllers.audit_controller import AuditController

class AuditView(QWidget):
    """
    Vista Bitácora de Auditoría. Solo Lectura.
    Para monitorear trazabilidad médica (quién registró qué).
    """
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(24)

        lbl_headline = QLabel("Bitácora de Auditoría")
        lbl_headline.setObjectName("lbl_headline")
        layout.addWidget(lbl_headline)

        lbl_desc = QLabel("Registro inmutable de actividades sensibles de usuarios dentro del sistema clínico.")
        lbl_desc.setStyleSheet("color: #6e797a; font-size: 14px;")
        layout.addWidget(lbl_desc)

        # Grilla
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Fecha / Hora", "Usuario", "Acción Ejecutada", "Módulo"])
        
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(False)  
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        layout.addWidget(self.table)
        self.load_data()

    def load_data(self):
        registros = AuditController.obtener_bitacora()
        self.table.setRowCount(len(registros))
        
        for row, r in enumerate(registros):
            items = [r['fecha_hora'], r['usuario'], r['accion'], r['tabla_afectada']]
            for col, value in enumerate(items):
                cell = QTableWidgetItem(str(value))
                cell.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                self.table.setItem(row, col, cell)
