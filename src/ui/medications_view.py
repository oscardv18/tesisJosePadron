from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QTableWidget, QTableWidgetItem, QPushButton,
    QHeaderView, QAbstractItemView, QFrame, QDialog,
    QLineEdit, QComboBox, QTextEdit, QMessageBox, QGridLayout
)
from PyQt6.QtCore import Qt
from src.controllers.medical_inventory_controller import MedicalInventoryController


class MedicationsView(QWidget):
    """
    Vista para gestionar el catálogo de medicamentos.
    """
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 5, 40, 10)
        layout.setSpacing(15)

        header_layout = QHBoxLayout()
        lbl_headline = QLabel("Catálogo de Medicamentos")
        lbl_headline.setObjectName("lbl_headline")
        header_layout.addWidget(lbl_headline)
        
        header_layout.addStretch()
        
        self.btn_add = QPushButton("+ Agregar Medicamento")
        self.btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add.clicked.connect(self.abrir_agregar)
        
        self.btn_refresh = QPushButton("↻ Actualizar")
        self.btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_refresh.clicked.connect(self.load_data)
        
        header_layout.addWidget(self.btn_refresh)
        header_layout.addWidget(self.btn_add)
        
        layout.addLayout(header_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "Nombre", "Principio Activo", "Presentación", "Concentración", "Fabricante"])
        
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(True)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        
        layout.addWidget(self.table)
        
        self.load_data()

    def load_data(self):
        medicamentos = MedicalInventoryController.obtener_medicamentos(activos_solo=False)
        self.table.setRowCount(len(medicamentos))
        
        for row, m in enumerate(medicamentos):
            items = [
                str(m.get('id', '')),
                m.get('nombre', ''),
                m.get('principio_activo', ''),
                m.get('presentacion', ''),
                m.get('concentracion', ''),
                m.get('fabricante', '')
            ]
            
            for col, value in enumerate(items):
                cell = QTableWidgetItem(str(value))
                cell.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                
                if col == 0:
                    cell.setForeground(Qt.GlobalColor.gray)
                
                self.table.setItem(row, col, cell)

    def abrir_agregar(self):
        dialog = AddMedicationDialog(self)
        if dialog.exec():
            self.load_data()


class AddMedicationDialog(QDialog):
    """Diálogo para agregar un nuevo medicamento al catálogo."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Agregar Medicamento")
        self.resize(450, 400)
        self.setObjectName("modal_bright")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        lbl_title = QLabel("Nuevo Medicamento")
        lbl_title.setObjectName("lbl_headline")
        layout.addWidget(lbl_title)

        self.inputs = {}
        
        grid = QGridLayout()
        grid.setSpacing(12)
        
        lbl_nombre = QLabel("Nombre *")
        lbl_nombre.setProperty("class", "lbl_form")
        self.inputs['nombre'] = QLineEdit()
        self.inputs['nombre'].setPlaceholderText("Ej: Acetaminofén")
        
        lbl_principio = QLabel("Principio Activo")
        lbl_principio.setProperty("class", "lbl_form")
        self.inputs['principio_activo'] = QLineEdit()
        self.inputs['principio_activo'].setPlaceholderText("Ej: Paracetamol")
        
        lbl_presentacion = QLabel("Presentación")
        lbl_presentacion.setProperty("class", "lbl_form")
        self.inputs['presentacion'] = QComboBox()
        self.inputs['presentacion'].addItems(["", "Tableta", "Cápsula", "Jarabe", "Inyección", "Crema", "Gotas", "Suspensión", "Pomada", "Otro"])
        
        lbl_concentracion = QLabel("Concentración")
        lbl_concentracion.setProperty("class", "lbl_form")
        self.inputs['concentracion'] = QLineEdit()
        self.inputs['concentracion'].setPlaceholderText("Ej: 500mg")
        
        lbl_fabricante = QLabel("Fabricante")
        lbl_fabricante.setProperty("class", "lbl_form")
        self.inputs['fabricante'] = QLineEdit()
        self.inputs['fabricante'].setPlaceholderText("Ej: Genfar")

        grid.addWidget(lbl_nombre, 0, 0)
        grid.addWidget(self.inputs['nombre'], 0, 1)
        grid.addWidget(lbl_principio, 1, 0)
        grid.addWidget(self.inputs['principio_activo'], 1, 1)
        grid.addWidget(lbl_presentacion, 2, 0)
        grid.addWidget(self.inputs['presentacion'], 2, 1)
        grid.addWidget(lbl_concentracion, 3, 0)
        grid.addWidget(self.inputs['concentracion'], 3, 1)
        grid.addWidget(lbl_fabricante, 4, 0)
        grid.addWidget(self.inputs['fabricante'], 4, 1)
        
        layout.addLayout(grid)

        btn_layout = QHBoxLayout()
        self.btn_cancel = QPushButton("Cancelar")
        self.btn_cancel.setObjectName("btn_secondary")
        self.btn_cancel.clicked.connect(self.reject)

        self.btn_save = QPushButton("Guardar")
        self.btn_save.clicked.connect(self.handle_save)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)

        layout.addLayout(btn_layout)

    def handle_save(self):
        nombre = self.inputs['nombre'].text().strip()
        
        if not nombre:
            QMessageBox.warning(self, "Validación", "El nombre del medicamento es requerido.")
            return

        datos = {
            'nombre': nombre,
            'principio_activo': self.inputs['principio_activo'].text().strip(),
            'presentacion': self.inputs['presentacion'].currentText(),
            'concentracion': self.inputs['concentracion'].text().strip(),
            'fabricante': self.inputs['fabricante'].text().strip()
        }
        
        exito, msj = MedicalInventoryController.agregar_medicamento(datos)
        if exito:
            QMessageBox.information(self, "Éxito", msj)
            self.accept()
        else:
            QMessageBox.critical(self, "Error", msj)