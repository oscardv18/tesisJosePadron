import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.database.database import get_connection

class SettingsController:
    """Maneja las constantes dinámicas de la aplicación, como nombres de clínica."""

    @staticmethod
    def obtener_configuraciones():
        """Devuelve diccionario clave-valor de configuración."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT clave, valor FROM configuracion")
        filas = cursor.fetchall()
        conn.close()

        config = {}
        for r in filas:
            config[r['clave']] = r['valor']
        return config

    @staticmethod
    def actualizar_configuracion(nuevos_datos):
        """Actualiza múltiples configuraciones a la vez."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            for clave, valor in nuevos_datos.items():
                cursor.execute("UPDATE configuracion SET valor = ? WHERE clave = ?", (valor, clave))
            conn.commit()
            return True, "Configuraciones guardadas exitosamente."
        except Exception as e:
            conn.rollback()
            return False, str(e)
        finally:
            conn.close()
