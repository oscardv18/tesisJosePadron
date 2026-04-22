from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QDialog, QMenu
)
from PyQt6.QtCore import Qt, pyqtSignal
from src.controllers.patients_controller import PatientsController
from src.ui.add_patient_dialog import AddPatientDialog
from PyQt6.QtCore import Qt

class PatientsView(QWidget):
    """
    Vista de Directorio Avanzado de Pacientes para cargar en el QStackedWidget.
    Mapeada sobre el diseño de: The Clinical Sanctuary.
    """
    # Señal para notificar a MainWindow que se debe abrir un perfil
    go_to_profile = pyqtSignal(dict)

    def __init__(self, usuario_data=None):
        super().__init__()
        self.usuario_data = usuario_data or {"id": 1, "nombre_rol": "Administrador"}
        # Cache local de pacientes para no hacer query constante en el click
        self.pacientes_registrados = []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 5, 40, 20)
        layout.setSpacing(10)
        
        # --- Cabecera: Título y Acciones ---
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        # Título
        lbl_title = QLabel("Directorio de Pacientes")
        lbl_title.setObjectName("lbl_headline")
        header_layout.addWidget(lbl_title)
        
        header_layout.addStretch()

        # Barra de búsqueda
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Buscar por nombre o cédula...")
        self.search_bar.setFixedWidth(300)
        header_layout.addWidget(self.search_bar)
        
        # Botón Nuevo Paciente
        self.btn_new_patient = QPushButton("+ Registrar Nuevo Paciente")
        self.btn_new_patient.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_new_patient.clicked.connect(self.open_add_dialog)
        header_layout.addWidget(self.btn_new_patient)

        layout.addLayout(header_layout)

        # --- Tabla Grilla DataGrid ---
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Cédula", "Nombre", "Apellido", "Edad", "Sexo"])
        
        # Comportamiento TableGrid para que parezca una app web moderna
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(False)  # No-Line Rule
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.table.setObjectName("table_patients")
        self.table.itemDoubleClicked.connect(self.on_row_double_click)

        # Context Menu for Soft Delete
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.mostrar_context_menu)

        # Carga real de la vista
        self.load_data()
        
        layout.addWidget(self.table)
        self.setLayout(layout)

    def load_data(self):
        self.pacientes_registrados = PatientsController.obtener_lista_pacientes()
        self.table.setRowCount(len(self.pacientes_registrados))
        
        for row, data in enumerate(self.pacientes_registrados):
            items = [data['cedula'], data['nombre'], data['apellido'], data['edad'], data['sexo']]
            for col, value in enumerate(items):
                cell = QTableWidgetItem(str(value))
                cell.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                self.table.setItem(row, col, cell)
                
    def open_add_dialog(self):
        dialog = AddPatientDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_data() # Refresca al guardar exitosamente
            
    def on_row_double_click(self, item):
        row = item.row()
        paciente = self.pacientes_registrados[row]
        self.go_to_profile.emit(paciente)

    def mostrar_context_menu(self, position):
        item = self.table.itemAt(position)
        if item is not None:
            menu = QMenu()
            action_ver = menu.addAction("Ver Ficha de Paciente")
            action_inactivar = menu.addAction("Inactivar Paciente (Archivo Muerto)")
            action = menu.exec(self.table.viewport().mapToGlobal(position))
            
            if action == action_ver:
                row = item.row()
                paciente = self.pacientes_registrados[row]
                self.go_to_profile.emit(paciente)
            
            elif action == action_inactivar:
                row = item.row()
                paciente_id = self.pacientes_registrados[row]['id']
                if PatientsController.inactivar_paciente(paciente_id):
                    self.load_data()
