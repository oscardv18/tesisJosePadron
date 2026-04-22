from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QCalendarWidget, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QMenu, QSplitter,
    QFrame, QPushButton, QButtonGroup, QStackedWidget, QGridLayout
)
from PyQt6.QtCore import Qt, QDate, QSize
from PyQt6.QtGui import QColor
from src.controllers.appointments_controller import AppointmentsController
from src.ui.add_appointment_dialog import AddAppointmentDialog


class AppointmentsView(QWidget):
    """
    Vista Agenda Clínica.
    Soporta vista diaria y semanal conmutables.
    """
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 5, 40, 10)
        layout.setSpacing(5) 

        header_layout = QHBoxLayout()
        lbl_headline = QLabel("Agenda y Citas")
        lbl_headline.setObjectName("lbl_headline")
        header_layout.addWidget(lbl_headline)
        
        header_layout.addStretch()
        
        self.btn_group = QButtonGroup()
        self.btn_daily = QPushButton("Día")
        self.btn_weekly = QPushButton("Semana")
        self.btn_daily.setCheckable(True)
        self.btn_weekly.setCheckable(True)
        self.btn_daily.setChecked(True)
        self.btn_group.addButton(self.btn_daily)
        self.btn_group.addButton(self.btn_weekly)
        
        self.btn_daily.clicked.connect(lambda: self.switch_view('daily'))
        self.btn_weekly.clicked.connect(lambda: self.switch_view('weekly'))
        
        btn_style = """
            QPushButton {
                background-color: transparent;
                border: 1px solid #016064;
                color: #016064;
                padding: 6px 16px;
                border-radius: 4px;
            }
            QPushButton:checked {
                background-color: #016064;
                color: white;
            }
            QPushButton:hover {
                background-color: #018891;
                color: white;
            }
        """
        self.btn_daily.setStyleSheet(btn_style)
        self.btn_weekly.setStyleSheet(btn_style)
        
        header_layout.addWidget(self.btn_daily)
        header_layout.addWidget(self.btn_weekly)
        
        layout.addLayout(header_layout)

        self.stacked = QStackedWidget()
        
        self.setup_daily_view()
        self.setup_weekly_view()
        
        self.stacked.setCurrentIndex(0)
        layout.addWidget(self.stacked)
        
        self.load_data()

    def setup_daily_view(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(20)
        splitter.setStyleSheet("QSplitter::handle { background-color: transparent; }")
        
        panel_izq = QFrame()
        panel_izq.setObjectName("container_card")
        layout_izq = QVBoxLayout(panel_izq)
        layout_izq.setContentsMargins(20, 20, 20, 20)
        
        self.calendario = QCalendarWidget()
        self.calendario.setGridVisible(True)
        self.calendario.setVerticalHeaderFormat(QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader)
        self.calendario.clicked.connect(self.load_data)
        self.calendario.setStyleSheet("""
            QCalendarWidget QWidget#qt_calendar_navigationbar { 
                background-color: #016064; 
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }
            QCalendarWidget QToolButton { 
                color: white; 
                font-weight: bold;
                background-color: transparent; 
            }
            QCalendarWidget QToolButton:hover { 
                background-color: #018891; 
                border-radius: 4px;
            }
            QCalendarWidget QMenu {
                background-color: white;
                color: #3e494a;
            }
            QCalendarWidget QSpinBox { 
                color: #3e494a; 
                background-color: white; 
            }
            QCalendarWidget QAbstractItemView:enabled {
                color: #3e494a;
                selection-background-color: #016064;
                selection-color: white;
            }
        """)
        
        layout_izq.addWidget(self.calendario)
        layout_izq.addStretch()
        
        panel_der = QFrame()
        panel_der.setObjectName("container_card")
        layout_der = QVBoxLayout(panel_der)
        layout_der.setContentsMargins(20, 20, 20, 20)
        layout_der.setSpacing(16)
        
        top_der_layout = QHBoxLayout()
        self.lbl_fecha_sel = QLabel("Citas del Día")
        self.lbl_fecha_sel.setObjectName("lbl_display")
        self.lbl_fecha_sel.setStyleSheet("font-size: 18px;")
        
        self.btn_agendar = QPushButton("+ Agendar Cita")
        self.btn_agendar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_agendar.setFixedWidth(150)
        
        top_der_layout.addWidget(self.lbl_fecha_sel)
        top_der_layout.addStretch()
        top_der_layout.addWidget(self.btn_agendar)
        
        layout_der.addLayout(top_der_layout)
        self.btn_agendar.clicked.connect(self.abrir_add_cita)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Hora", "Paciente", "Motivo", "Estado"])
        
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(False)  
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.mostrar_context_menu)

        layout_der.addWidget(self.table)
        
        splitter.addWidget(panel_izq)
        splitter.addWidget(panel_der)
        splitter.setSizes([350, 650])
        
        layout.addWidget(splitter)
        self.stacked.addWidget(widget)

    def setup_weekly_view(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.weekly_container = QFrame()
        self.weekly_container.setObjectName("container_card")
        weekly_layout = QVBoxLayout(self.weekly_container)
        
        week_header = QHBoxLayout()
        self.lbl_week_title = QLabel("Vista Semanal")
        self.lbl_week_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #016064; padding: 10px;")
        
        self.btn_agendar_semana = QPushButton("+ Agendar Cita")
        self.btn_agendar_semana.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_agendar_semana.setFixedWidth(150)
        self.btn_agendar_semana.clicked.connect(self.abrir_add_cita)
        
        week_header.addWidget(self.lbl_week_title)
        week_header.addStretch()
        week_header.addWidget(self.btn_agendar_semana)
        
        weekly_layout.addLayout(week_header)
        
        self.week_grid = QGridLayout()
        self.week_grid.setSpacing(2)
        weekly_layout.addLayout(self.week_grid)
        
        layout.addWidget(self.weekly_container)
        self.stacked.addWidget(widget)

    def switch_view(self, view_type):
        if view_type == 'daily':
            self.stacked.setCurrentIndex(0)
        else:
            self.stacked.setCurrentIndex(1)
            self.load_weekly_data()
        self.load_data()

    def load_weekly_data(self):
        while self.week_grid.count():
            item = self.week_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        from datetime import datetime, timedelta
        
        fecha_sel = self.calendario.selectedDate()
        fecha = fecha_sel.toPyDate()
        
        dia_semana = fecha.weekday()
        inicio_semana = fecha - timedelta(days=dia_semana)
        
        dias = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']
        
        self.lbl_week_title.setText(f"Semana del {inicio_semana.strftime('%d/%m/%Y')} al {(inicio_semana + timedelta(days=6)).strftime('%d/%m/%Y')}")
        
        inicio_str = inicio_semana.strftime("%Y-%m-%d")
        citas_semana = AppointmentsController.obtener_citas_semana(inicio_str)
        
        citas_por_dia = {i: [] for i in range(7)}
        for c in citas_semana:
            try:
                fecha_cita = datetime.strptime(c['fecha_hora'], "%Y-%m-%d %H:%M:%S")
                dia_idx = fecha_cita.weekday()
                citas_por_dia[dia_idx].append(c)
            except:
                pass
        
        for i, dia in enumerate(dias):
            header = QLabel(dia)
            header.setStyleSheet("background-color: #016064; color: white; padding: 8px; font-weight: bold;")
            header.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.week_grid.addWidget(header, 0, i)
        
        horas = list(range(7, 19))
        
        for hora in horas:
            hora_label = QLabel(f"{hora}:00")
            hora_label.setStyleSheet("color: #4c616c; font-size: 11px; padding: 4px;")
            hora_label.setFixedHeight(40)
            self.week_grid.addWidget(hora_label, hora - 6, 0)
        
        colores_estado = {
            'Pendiente': QColor(255, 243, 205),
            'Completada': QColor(220, 252, 231),
            'Cancelada': QColor(254, 226, 226)
        }
        
        for dia_idx in range(7):
            for hora in horas:
                if dia_idx < len(citas_por_dia) and hora - 6 < len(citas_por_dia[dia_idx]):
                    c = [cit for cit in citas_por_dia[dia_idx] if datetime.strptime(cit['fecha_hora'], "%Y-%m-%d %H:%M:%S").hour == hora]
                    if c:
                        cita = c[0]
                        cell = QFrame()
                        cell.setStyleSheet(f"""
                            QFrame {{
                                background-color: {colores_estado.get(cita['estado'], '#f0f0f0').name()};
                                border: 1px solid #ddd;
                                border-radius: 4px;
                                padding: 2px;
                            }}
                        """)
                        cell_layout = QVBoxLayout(cell)
                        cell_layout.setContentsMargins(4, 2, 4, 2)
                        
                        nombre = QLabel(cita['paciente'][:15])
                        nombre.setStyleSheet("font-weight: bold; font-size: 10px;")
                        motivo = QLabel(cita['motivo'][:20])
                        motivo.setStyleSheet("font-size: 9px; color: #666;")
                        
                        cell_layout.addWidget(nombre)
                        cell_layout.addWidget(motivo)
                        self.week_grid.addWidget(cell, hora - 6 + 1, dia_idx + 1)
                    else:
                        cell = QFrame()
                        cell.setStyleSheet("background-color: #fafafa; border: 1px solid #eee;")
                        self.week_grid.addWidget(cell, hora - 6 + 1, dia_idx + 1)
                else:
                    cell = QFrame()
                    cell.setStyleSheet("background-color: #fafafa; border: 1px solid #eee;")
                    self.week_grid.addWidget(cell, hora - 6 + 1, dia_idx + 1)

    def abrir_add_cita(self):
        dialog = AddAppointmentDialog(self)
        if dialog.exec():
            self.load_data()

    def load_data(self):
        fecha_sel = self.calendario.selectedDate()
        fecha_str = fecha_sel.toString("yyyy-MM-dd")
        self.lbl_fecha_sel.setText(f"Citas para el {fecha_str}")
        
        self.citas_hoy = AppointmentsController.obtener_citas_por_fecha(fecha_str)
        self.table.setRowCount(len(self.citas_hoy))
        
        for row, c in enumerate(self.citas_hoy):
            hora_raw = c['fecha_hora'].split(' ')[1] if ' ' in c['fecha_hora'] else 'N/A'
            items = [hora_raw, f"{c['paciente']} ({c['cedula']})", c['motivo'], c['estado']]
            
            for col, value in enumerate(items):
                cell = QTableWidgetItem(str(value))
                if col == 3:
                    if value == 'Completada': cell.setForeground(Qt.GlobalColor.darkGreen)
                    elif value == 'Cancelada': cell.setForeground(Qt.GlobalColor.darkRed)
                    elif value == 'Pendiente': cell.setForeground(Qt.GlobalColor.darkYellow)
                
                cell.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                self.table.setItem(row, col, cell)

    def mostrar_context_menu(self, position):
        item = self.table.itemAt(position)
        if item is not None:
            menu = QMenu()
            action_completar = menu.addAction("Marcar como Completada")
            action_cancelar = menu.addAction("Marcar como Cancelada")
            action_pendiente = menu.addAction("Volver a Pendiente")
            
            action = menu.exec(self.table.viewport().mapToGlobal(position))
            
            if action:
                row = item.row()
                cita_id = self.citas_hoy[row]['id']
                nuevo_estado = ""
                if action == action_completar: nuevo_estado = "Completada"
                elif action == action_cancelar: nuevo_estado = "Cancelada"
                elif action == action_pendiente: nuevo_estado = "Pendiente"
                
                if nuevo_estado:
                    AppointmentsController.cambiar_estado(cita_id, nuevo_estado)
                    self.load_data()

    def abrir_add_cita(self):
        dialog = AddAppointmentDialog(self)
        if dialog.exec():
            self.load_data()

    def load_data(self):
        fecha_sel = self.calendario.selectedDate()
        fecha_str = fecha_sel.toString("yyyy-MM-dd")
        self.lbl_fecha_sel.setText(f"Citas para el {fecha_str}")
        
        self.citas_hoy = AppointmentsController.obtener_citas_por_fecha(fecha_str)
        self.table.setRowCount(len(self.citas_hoy))
        
        for row, c in enumerate(self.citas_hoy):
            hora_raw = c['fecha_hora'].split(' ')[1] if ' ' in c['fecha_hora'] else 'N/A'
            items = [hora_raw, f"{c['paciente']} ({c['cedula']})", c['motivo'], c['estado']]
            
            for col, value in enumerate(items):
                cell = QTableWidgetItem(str(value))
                if col == 3: # Estado
                    if value == 'Completada': cell.setForeground(Qt.GlobalColor.darkGreen)
                    elif value == 'Cancelada': cell.setForeground(Qt.GlobalColor.darkRed)
                    elif value == 'Pendiente': cell.setForeground(Qt.GlobalColor.darkYellow)
                
                cell.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                self.table.setItem(row, col, cell)

    def mostrar_context_menu(self, position):
        item = self.table.itemAt(position)
        if item is not None:
            menu = QMenu()
            action_completar = menu.addAction("Marcar como Completada")
            action_cancelar = menu.addAction("Marcar como Cancelada")
            action_pendiente = menu.addAction("Volver a Pendiente")
            
            action = menu.exec(self.table.viewport().mapToGlobal(position))
            
            if action:
                row = item.row()
                cita_id = self.citas_hoy[row]['id']
                nuevo_estado = ""
                if action == action_completar: nuevo_estado = "Completada"
                elif action == action_cancelar: nuevo_estado = "Cancelada"
                elif action == action_pendiente: nuevo_estado = "Pendiente"
                
                if nuevo_estado:
                    AppointmentsController.cambiar_estado(cita_id, nuevo_estado)
                    self.load_data()
