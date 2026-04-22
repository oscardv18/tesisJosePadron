from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QScrollArea, QWidget
)
from PyQt6.QtCore import Qt

class ViewUserDialog(QDialog):
    """
    Diálogo para visualizar información detallada del personal.
    """
    def __init__(self, user_data, parent=None):
        super().__init__(parent)
        self.user_data = user_data
        self.setWindowTitle("Perfil del Usuario")
        self.resize(500, 600)
        self.setObjectName("modal_bright")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        lbl_title = QLabel("👤 Perfil del Usuario")
        lbl_title.setObjectName("lbl_headline")
        layout.addWidget(lbl_title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(15)

        info_frame = QFrame()
        info_frame.setObjectName("container_card")
        info_layout = QVBoxLayout(info_frame)
        info_layout.setContentsMargins(20, 20, 20, 20)
        
        def add_info_row(label, value, icon=""):
            if not value:
                return
            row = QHBoxLayout()
            lbl_key = QLabel(f"{icon} {label}:")
            lbl_key.setStyleSheet("color: #016064; font-weight: bold; font-size: 13px;")
            lbl_val = QLabel(str(value))
            lbl_val.setStyleSheet("color: #3e494a; font-size: 13px;")
            lbl_val.setWordWrap(True)
            row.addWidget(lbl_key)
            row.addWidget(lbl_val, 1)
            info_layout.addLayout(row)

        add_info_row("Nombre", self.user_data.get('nombre_completo', ''))
        add_info_row("Cédula", self.user_data.get('cedula', ''), "🪪")
        
        rol_id = self.user_data.get('rol_id', 1)
        rol_text = "Administrador" if rol_id == 1 else "Médico / Clínico"
        if rol_id == 3: rol_text = "Bioanalista"
        add_info_row("Rol", rol_text, "🏷️")
        
        estado = "Activo" if self.user_data.get('activo', 1) == 1 else "Inactivo"
        add_info_row("Estado", estado, "✅")
        
        add_info_row("Especialidad", self.user_data.get('especialidad', ''), "🏥")
        add_info_row("Teléfono", self.user_data.get('telefono', ''), "📞")
        add_info_row("Email", self.user_data.get('email', ''), "✉️")
        add_info_row("Dirección", self.user_data.get('direccion', ''), "📍")
        add_info_row("Fecha de Ingreso", self.user_data.get('fecha_ingreso', ''), "📅")

        content_layout.addWidget(info_frame)

        stats_frame = QFrame()
        stats_frame.setObjectName("container_card")
        stats_layout = QVBoxLayout(stats_frame)
        stats_layout.setContentsMargins(20, 20, 20, 20)
        
        lbl_stats = QLabel("📊 Estadísticas Personales")
        lbl_stats.setStyleSheet("font-weight: bold; color: #016064; font-size: 14px;")
        stats_layout.addWidget(lbl_stats)
        
        try:
            from src.database.database import get_connection
            conn = get_connection()
            cursor = conn.cursor()
            user_id = self.user_data.get('id', 0)
            
            cursor.execute("SELECT COUNT(*) FROM consultas WHERE usuario_id = ?", (user_id,))
            total_consultas = cursor.fetchone()[0] or 0
            
            cursor.execute("SELECT COUNT(DISTINCT paciente_id) FROM consultas WHERE usuario_id = ?", (user_id,))
            pacientes_unicos = cursor.fetchone()[0] or 0
            
            cursor.execute("SELECT COUNT(*) FROM examenes WHERE usuario_id = ?", (user_id,))
            total_examenes = cursor.fetchone()[0] or 0
            
            conn.close()
            
            add_info_row("Consultas atendidas", total_consultas, "🩺")
            add_info_row("Pacientes atendidos", pacientes_unicos, "👥")
            add_info_row("Exámenes realizados", total_examenes, "🔬")
        except Exception as e:
            print(f"Error cargando estadísticas: {e}")

        content_layout.addWidget(stats_frame)
        
        scroll.setWidget(content)
        layout.addWidget(scroll)

        btn_layout = QHBoxLayout()
        self.btn_close = QPushButton("Cerrar")
        self.btn_close.clicked.connect(self.accept)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_close)
        
        layout.addLayout(btn_layout)
