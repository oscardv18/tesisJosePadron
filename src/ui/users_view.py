from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QMessageBox, QMenu
)
from PyQt6.QtCore import Qt
from src.database.database import get_connection
from src.controllers.admin_controller import AdminController
from src.ui.add_user_dialog import AddUserDialog
from src.ui.view_user_dialog import ViewUserDialog

class UsersView(QWidget):
    """
    Directorio de Personal Médico / Administrativo.
    Se conecta a la tabla 'usuarios' con roles.
    """
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(24)
        
        # --- Cabecera ---
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        lbl_title = QLabel("Gestión de Personal")
        lbl_title.setObjectName("lbl_headline")
        header_layout.addWidget(lbl_title)
        
        header_layout.addStretch()
        
        self.btn_backup = QPushButton("Crear Respaldo de BD")
        self.btn_backup.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_backup.clicked.connect(self.correr_respaldo)
        header_layout.addWidget(self.btn_backup)
        
        self.btn_new_user = QPushButton("+ Registrar Personal")
        self.btn_new_user.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_new_user.setObjectName("btn_secondary")
        self.btn_new_user.clicked.connect(self.abrir_registro_personal)
        header_layout.addWidget(self.btn_new_user)

        layout.addLayout(header_layout)

        # --- Tabla de Personal ---
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Username (Cédula)", "Rol ID", "Estado"])
        
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(False)  # No-Line Rule
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.table.setObjectName("table_patients") # Reutilizamos el estilo del Theme QSS
        
        # Soft-Delete Policy (ContextMenu)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.mostrar_context_menu)
        
        layout.addWidget(self.table)
        self.setLayout(layout)
        
        self.load_data()

    def correr_respaldo(self):
        exito, msj = AdminController.crear_respaldo_bd()
        if exito:
            QMessageBox.information(self, "Backup Exitoso", msj)
        else:
            QMessageBox.critical(self, "Error de Backup", msj)

    def abrir_registro_personal(self):
        dialog = AddUserDialog(self)
        if dialog.exec():
            self.load_data()

    def load_data(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre_completo, cedula, rol_id, activo, telefono, email, especialidad, direccion, fecha_ingreso FROM usuarios WHERE activo = 1")
        filas = cursor.fetchall()
        conn.close()
        
        self.usuarios = [dict(fila) for fila in filas]

        self.table.setRowCount(len(self.usuarios))
        
        for row, data in enumerate(self.usuarios):
            rol = "Administrador" if data['rol_id'] == 1 else "Médico"
            estado = "Activo" if data['activo'] == 1 else "Inactivo"
            nombre_display = f"{data['nombre_completo']} ({data['cedula']})"
            
            items = [data['id'], nombre_display, rol, estado]
            for col, value in enumerate(items):
                cell = QTableWidgetItem(str(value))
                cell.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                self.table.setItem(row, col, cell)

    def mostrar_context_menu(self, position):
        item = self.table.itemAt(position)
        if hasattr(self, 'usuarios') and item is not None:
            menu = QMenu()
            action_ver = menu.addAction("Ver Detalle de Personal")
            action_inactivar = menu.addAction("Inactivar Usuario (Dar de Baja)")
            action = menu.exec(self.table.viewport().mapToGlobal(position))
            
            if action == action_ver:
                row = item.row()
                user_data = self.usuarios[row]
                dialog = ViewUserDialog(user_data, self)
                dialog.exec()
            
            elif action == action_inactivar:
                row = item.row()
                usuario_id = self.usuarios[row]['id']
                if AdminController.inactivar_usuario(usuario_id):
                    self.load_data()
