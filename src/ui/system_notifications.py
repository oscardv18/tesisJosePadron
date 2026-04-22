import logging
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu, QMessageBox
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtCore import QObject, pyqtSignal
from src.utils.resource_path import resource_path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NotificationSignals(QObject):
    show_notification = pyqtSignal(str, str, int)


class SystemNotifications(QSystemTrayIcon):
    """
    Sistema de notificaciones del sistema usando QSystemTrayIcon.
    Muestra alerts visuales en la bandeja del sistema.
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.signals = NotificationSignals()
        
        try:
            pixmap = QPixmap(resource_path("src/assets/logo.png")).scaled(32, 32)
            icon = QIcon(pixmap)
            self.setIcon(icon)
        except Exception as e:
            logger.warning(f"No se pudo cargar el icono: {e}")
        
        self.setToolTip("Fundación Creando Mi Vida OS")
        
        self.create_menu()
        
        self.activated.connect(self.on_tray_activated)
        
        logger.info("Sistema de notificaciones inicializado")

    def create_menu(self):
        menu = QMenu()
        
        action_show = menu.addAction("Abrir aplicación")
        action_show.triggered.connect(self.show_window)
        
        menu.addSeparator()
        
        action_backup = menu.addAction("Crear respaldo ahora")
        action_backup.triggered.connect(self.trigger_backup)
        
        menu.addSeparator()
        
        action_quit = menu.addAction("Salir")
        action_quit.triggered.connect(self.quit_app)
        
        self.setContextMenu(menu)

    def show_notification(self, title, message, duration=3000):
        """
        Muestra una notificación del sistema.
        
        Args:
            title: Título de la notificación
            message: Mensaje a mostrar
            duration: Duración en milisegundos (por defecto 3 segundos)
        """
        if self.isVisible():
            self.showMessage(title, message, QSystemTrayIcon.MessageIcon.Information, duration)
            logger.info(f"Notificación mostrada: {title}")
        else:
            logger.warning("SystemTray no está visible")

    def notify_cita_hoy(self, citas_count):
        """Notifica si hay citas pendientes para hoy."""
        if citas_count > 0:
            self.show_notification(
                "Citas Pendientes",
                f"Tienes {citas_count} cita(s) pendiente(s) para hoy.",
                5000
            )

    def check_and_notify_citas_hoy(self):
        """Verifica las citas de hoy y muestra notificación."""
        try:
            from src.controllers.appointments_controller import AppointmentsController
            citas_hoy = AppointmentsController.obtener_citas_hoy()
            if citas_hoy:
                mensaje = "Citas para hoy:\n"
                for cita in citas_hoy[:5]:
                    try:
                        from datetime import datetime
                        fecha = datetime.strptime(cita['fecha_hora'], "%Y-%m-%d %H:%M:%S")
                        hora = fecha.strftime("%I:%M %p")
                    except:
                        hora = cita['fecha_hora']
                    mensaje += f"• {hora} - {cita['paciente']} ({cita['motivo']})\n"
                
                if len(citas_hoy) > 5:
                    mensaje += f"... y {len(citas_hoy) - 5} más"
                
                self.show_notification(f"Tienes {len(citas_hoy)} citas hoy", mensaje, 8000)
                return True
        except Exception as e:
            logger.error(f"Error al verificar citas de hoy: {e}")
        return False

    def check_and_notify_citas_proximas(self, dias=3):
        """Verifica las citas próximas y muestra notificación."""
        try:
            from src.controllers.appointments_controller import AppointmentsController
            citas_proximas = AppointmentsController.obtener_citas_proximas(dias=dias)
            if citas_proximas:
                mensaje = f"Citas en los próximos {dias} días:\n"
                for cita in citas_proximas[:5]:
                    try:
                        from datetime import datetime
                        fecha = datetime.strptime(cita['fecha_hora'], "%Y-%m-%d %H:%M:%S")
                        fecha_str = fecha.strftime("%d/%m %I:%M %p")
                    except:
                        fecha_str = cita['fecha_hora']
                    mensaje += f"• {fecha_str} - {cita['paciente']}\n"
                
                if len(citas_proximas) > 5:
                    mensaje += f"... y {len(citas_proximas) - 5} más"
                
                self.show_notification(f"Tienes {len(citas_proximas)} citas próximas", mensaje, 8000)
                return True
        except Exception as e:
            logger.error(f"Error al verificar citas próximas: {e}")
        return False

    def notify_new_appointment(self, paciente_nombre):
        """Notifica cuando se agenda una nueva cita."""
        self.show_notification(
            "Nueva Cita Agendada",
            f"Se ha agendado una cita para {paciente_nombre}.",
            3000
        )

    def notify_backup_complete(self, success):
        """Notifica el resultado del respaldo."""
        if success:
            self.show_notification(
                "Respaldo Completado",
                "El respaldo de la base de datos se completó exitosamente.",
                3000
            )
        else:
            self.show_notification(
                "Error en Respaldo",
                "No se pudo completar el respaldo automático.",
                5000
            )

    def on_tray_activated(self, reason):
        """Maneja el evento de clic en el icono de la bandeja."""
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.show_window()
        elif reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_window()

    def show_window(self):
        """Muestra la ventana principal."""
        from PyQt6.QtWidgets import QApplication
        for widget in QApplication.topLevelWidgets():
            if hasattr(widget, 'show') and hasattr(widget, 'activateWindow'):
                widget.show()
                widget.activateWindow()
                break

    def trigger_backup(self):
        """Dispara un respaldo manual."""
        from src.database.database import create_backup
        success = create_backup()
        self.notify_backup_complete(success)

    def quit_app(self):
        """Cierra la aplicación."""
        from PyQt6.QtWidgets import QApplication
        QApplication.instance().quit()


def create_notification_instance(parent=None):
    """
    Factory function para crear una instancia del sistema de notificaciones.
    
    Returns:
        SystemNotifications: Instancia configurada del sistema de notificaciones
    """
    notifications = SystemNotifications(parent)
    notifications.setVisible(True)
    return notifications