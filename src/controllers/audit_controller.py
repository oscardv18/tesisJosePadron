import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.database.database import get_connection

class AuditController:
    """Maneja las reglas de negocio de la Bitácora de Auditoría Clínica."""

    @staticmethod
    def registrar_accion(usuario_id, accion, tabla_afectada):
        """Registra un evento importante en la tabla auditoria."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO auditoria (usuario_id, accion, tabla_afectada)
                VALUES (?, ?, ?)
            ''', (usuario_id, accion, tabla_afectada))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            return False
        finally:
            conn.close()

    @staticmethod
    def obtener_bitacora():
        """Devuelve el historial de auditoría uniendo con el nombre del usuario, cronológicamente descendente."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT a.id, a.fecha_hora, a.accion, a.tabla_afectada, u.nombre_completo AS usuario
            FROM auditoria a
            JOIN usuarios u ON a.usuario_id = u.id
            ORDER BY a.fecha_hora DESC
        ''')
        filas = cursor.fetchall()
        conn.close()

        resultados = []
        for r in filas:
            resultados.append({
                'id': r['id'],
                'fecha_hora': r['fecha_hora'],
                'accion': r['accion'],
                'tabla_afectada': r['tabla_afectada'],
                'usuario': r['usuario']
            })
        return resultados
