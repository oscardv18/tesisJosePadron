from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QFrame, QSizePolicy, QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.utils.resource_path import resource_path

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from src.controllers.stats_controller import StatsController
from src.controllers.admin_controller import AdminController

class DashboardView(QWidget):
    """
    Vista Inicial del Dashboard con métricas clave y reporte estadístico en Matplotlib.
    Mapeo tonal según 'The Clinical Sanctuary'.
    """
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 5, 40, 20)
        layout.setSpacing(15)
        # --- Cabecera ---
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        lbl_headline = QLabel("Dashboard Analítico")
        lbl_headline.setObjectName("lbl_headline")
        header_layout.addWidget(lbl_headline)
        
        header_layout.addStretch()
        
        self.btn_seed = QPushButton("Dev: Sembrar Datos BD")
        self.btn_seed.setObjectName("btn_secondary")
        self.btn_seed.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_seed.clicked.connect(self.correr_seed_data)
        
        import os
        if os.environ.get('APP_ENV') != 'development':
            self.btn_seed.hide()
        
        header_layout.addWidget(self.btn_seed)
        
        layout.addLayout(header_layout)

        # --- Fila 0: Hero Banner ---
        hero_frame = QFrame()
        hero_frame.setFixedHeight(180)
        hero_frame.setObjectName("container_card")
        hero_path = resource_path("src/assets/dashboard_hero.png").replace("\\", "/")
        hero_frame.setStyleSheet(f"""
            QFrame {{
                background-image: url('{hero_path}');
                background-position: center;
                background-repeat: no-repeat;
                border: none;
            }}
        """)
        hero_layout = QVBoxLayout(hero_frame)
        hero_layout.setAlignment(Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight)
        
        layout.addWidget(hero_frame)

        # --- Fila 1: KPIs Cards ---
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)
        
        total_p = StatsController.get_total_pacientes()
        total_c = StatsController.get_consultas_mes_actual()
        total_m = StatsController.get_total_personol_medico()

        cards_layout.addWidget(self.crear_kpi_card("Pacientes Registrados", total_p))
        cards_layout.addWidget(self.crear_kpi_card("Consultas este Mes", total_c))
        cards_layout.addWidget(self.crear_kpi_card("Personal Médico", total_m))
        
        layout.addLayout(cards_layout)

        # --- Fila 2: Gráfico Matplotlib ---
        lbl_chart_title = QLabel("Consultas Recientes (Últimos 6 Meses)")
        lbl_chart_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #4c616c; margin-top: 10px;")
        layout.addWidget(lbl_chart_title)

        # Frame contenedor para el gráfico simulando una card
        chart_frame = QFrame()
        chart_frame.setObjectName("container_card")
        chart_frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        chart_layout = QVBoxLayout(chart_frame)

        self.canvas = self.crear_grafico_matplotlib()
        chart_layout.addWidget(self.canvas)
        
        layout.addWidget(chart_frame)

    def correr_seed_data(self):
        exito, msj = AdminController.seed_data_desarrollo()
        if exito:
            QMessageBox.information(self, "Entorno Sembrado", f"{msj}\nPor favor cierra y abre la App o navega a otra pestaña para refrescar los gráficos.")
        else:
            QMessageBox.critical(self, "Error", msj)

    def crear_kpi_card(self, titulo, valor):
        card = QFrame()
        card.setObjectName("container_card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        
        lbl_val = QLabel(str(valor))
        lbl_val.setStyleSheet("font-size: 32px; font-weight: 800; color: #016064; font-family: 'Manrope';")
        lbl_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        lbl_tit = QLabel(titulo)
        lbl_tit.setStyleSheet("font-size: 14px; font-weight: 500; color: #4c616c;")
        lbl_tit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        card_layout.addWidget(lbl_val)
        card_layout.addWidget(lbl_tit)
        return card

    def crear_grafico_matplotlib(self):
        fig = Figure(figsize=(6, 3), dpi=100)
        # Background igual al surface_lowest (#ffffff)
        fig.patch.set_facecolor('#ffffff')
        
        ax = fig.add_subplot(111)
        ax.set_facecolor('#ffffff')
        
        # Eliminar bordes para el look "Clean corporativo"
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_visible(False)
        ax.spines['bottom'].set_color('#e1e3e4')
        
        # Datos del backend
        data_meses = StatsController.get_consultas_ultimos_6_meses()
        
        meses = [x[0] for x in data_meses]
        valores = [x[1] for x in data_meses]
        
        # Pintar barras
        bars = ax.bar(meses, valores, color='#016064', width=0.5, zorder=3)
        
        # Grilla subtle Y dictada por diseño
        ax.grid(axis='y', linestyle='-', alpha=0.3, color='#4c616c', zorder=0)
        ax.tick_params(axis='both', colors='#4c616c')
        
        # Etiquetas arriba de cada barra
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.annotate(f'{height}',
                            xy=(bar.get_x() + bar.get_width() / 2, height),
                            xytext=(0, 3),  # 3 points vertical offset
                            textcoords="offset points",
                            ha='center', va='bottom', color='#016064', fontweight='bold')
                            
        canvas = FigureCanvasQTAgg(fig)
        return canvas
