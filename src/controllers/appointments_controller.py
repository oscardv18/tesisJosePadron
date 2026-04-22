import sys
import os
import logging
import sqlite3
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.database.database import get_connection


class AppointmentsController:
    """Maneja la lógica de la Agenda Clínica y las citas programadas."""

    @staticmethod
    def obtener_citas_por_fecha(fecha_str):
        """Devuelve las citas agendadas para un día en específico."""
        conn = get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT c.id, c.fecha_hora, c.motivo, c.estado, p.nombre, p.apellido, p.cedula
                FROM citas c
                JOIN pacientes p ON c.paciente_id = p.id
                WHERE c.fecha_hora LIKE ?
                ORDER BY c.fecha_hora ASC
            ''', (f"{fecha_str}%",))
            
            filas = cursor.fetchall()
            resultados = []
            for r in filas:
                resultados.append({
                    'id': r['id'],
                    'fecha_hora': r['fecha_hora'],
                    'motivo': r['motivo'],
                    'estado': r['estado'],
                    'paciente': f"{r['nombre']} {r['apellido']}",
                    'cedula': r['cedula']
                })
            return resultados
        except sqlite3.Error as e:
            logger.error(f"Error al obtener citas por fecha: {e}")
            return []
        finally:
            conn.close()

    @staticmethod
    def obtener_citas_semana(inicio_semana_str):
        """Devuelve las citas para toda una semana comenzando en inicio_semana_str."""
        conn = get_connection()
        cursor = conn.cursor()
        
        try:
            inicio = datetime.strptime(inicio_semana_str, "%Y-%m-%d")
            fin = inicio + timedelta(days=7)
            fin_str = fin.strftime("%Y-%m-%d")
            
            cursor.execute('''
                SELECT c.id, c.fecha_hora, c.motivo, c.estado, p.nombre, p.apellido, p.cedula
                FROM citas c
                JOIN pacientes p ON c.paciente_id = p.id
                WHERE c.fecha_hora >= ? AND c.fecha_hora < ?
                ORDER BY c.fecha_hora ASC
            ''', (inicio_semana_str, fin_str))
            
            filas = cursor.fetchall()
            resultados = []
            for r in filas:
                resultados.append({
                    'id': r['id'],
                    'fecha_hora': r['fecha_hora'],
                    'motivo': r['motivo'],
                    'estado': r['estado'],
                    'paciente': f"{r['nombre']} {r['apellido']}",
                    'cedula': r['cedula']
                })
            return resultados
        except sqlite3.Error as e:
            logger.error(f"Error al obtener citas de la semana: {e}")
            return []
        except ValueError as e:
            logger.error(f"Formato de fecha inválido: {e}")
            return []
        finally:
            conn.close()

    @staticmethod
    def obtener_citas_por_paciente(paciente_id):
        """Devuelve todas las citas de un paciente ordenadas por fecha descendente."""
        conn = get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, fecha_hora, motivo, estado
                FROM citas
                WHERE paciente_id = ?
                ORDER BY fecha_hora DESC
            ''', (paciente_id,))
            
            filas = cursor.fetchall()
            resultados = []
            for r in filas:
                resultados.append({
                    'id': r['id'],
                    'fecha_hora': r['fecha_hora'],
                    'motivo': r['motivo'],
                    'estado': r['estado']
                })
            return resultados
        except sqlite3.Error as e:
            logger.error(f"Error al obtener citas del paciente: {e}")
            return []
        finally:
            conn.close()

    @staticmethod
    def obtener_citas_proximas(paciente_id=None, dias=7):
        """Devuelve citas pendientes en los próximos N días. Si paciente_id es None, devuelve todas."""
        conn = get_connection()
        cursor = conn.cursor()
        
        try:
            hoy = datetime.now().strftime("%Y-%m-%d")
            fin = (datetime.now() + timedelta(days=dias)).strftime("%Y-%m-%d")
            
            if paciente_id:
                cursor.execute('''
                    SELECT c.id, c.fecha_hora, c.motivo, c.estado, p.nombre, p.apellido, p.cedula
                    FROM citas c
                    JOIN pacientes p ON c.paciente_id = p.id
                    WHERE c.estado = 'Pendiente' 
                    AND c.paciente_id = ?
                    AND c.fecha_hora >= ? AND c.fecha_hora < ?
                    ORDER BY c.fecha_hora ASC
                ''', (paciente_id, hoy, fin))
            else:
                cursor.execute('''
                    SELECT c.id, c.fecha_hora, c.motivo, c.estado, p.nombre, p.apellido, p.cedula
                    FROM citas c
                    JOIN pacientes p ON c.paciente_id = p.id
                    WHERE c.estado = 'Pendiente' 
                    AND c.fecha_hora >= ? AND c.fecha_hora < ?
                    ORDER BY c.fecha_hora ASC
                ''', (hoy, fin))
            
            filas = cursor.fetchall()
            resultados = []
            for r in filas:
                resultados.append({
                    'id': r['id'],
                    'fecha_hora': r['fecha_hora'],
                    'motivo': r['motivo'],
                    'estado': r['estado'],
                    'paciente': f"{r['nombre']} {r['apellido']}",
                    'cedula': r['cedula']
                })
            return resultados
        except sqlite3.Error as e:
            logger.error(f"Error al obtener citas próximas: {e}")
            return []
        finally:
            conn.close()

    @staticmethod
    def obtener_citas_hoy():
        """Devuelve todas las citas pendientes para hoy."""
        conn = get_connection()
        cursor = conn.cursor()
        
        try:
            hoy = datetime.now().strftime("%Y-%m-%d")
            cursor.execute('''
                SELECT c.id, c.fecha_hora, c.motivo, c.estado, p.nombre, p.apellido, p.cedula, p.telefono
                FROM citas c
                JOIN pacientes p ON c.paciente_id = p.id
                WHERE c.estado = 'Pendiente' AND c.fecha_hora LIKE ?
                ORDER BY c.fecha_hora ASC
            ''', (f"{hoy}%",))
            
            filas = cursor.fetchall()
            resultados = []
            for r in filas:
                resultados.append({
                    'id': r['id'],
                    'fecha_hora': r['fecha_hora'],
                    'motivo': r['motivo'],
                    'estado': r['estado'],
                    'paciente': f"{r['nombre']} {r['apellido']}",
                    'cedula': r['cedula'],
                    'telefono': r.get('telefono', '')
                })
            return resultados
        except sqlite3.Error as e:
            logger.error(f"Error al obtener citas de hoy: {e}")
            return []
        finally:
            conn.close()

    @staticmethod
    def agendar_cita(paciente_id, fecha_hora, motivo):
        """Inserta una cita pendiente."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO citas (paciente_id, fecha_hora, motivo, estado)
                VALUES (?, ?, ?, 'Pendiente')
            ''', (paciente_id, fecha_hora, motivo))
            conn.commit()
            logger.info(f"Cita agendada para paciente {paciente_id}")
            return True, "Cita agendada."
        except sqlite3.IntegrityError as e:
            conn.rollback()
            logger.error(f"Error de integridad al agendar cita: {e}")
            return False, "Error: Paciente no encontrado."
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"Error de SQLite al agendar cita: {e}")
            return False, f"Error de base de datos: {str(e)}"
        except Exception as e:
            conn.rollback()
            logger.exception("Error inesperado al agendar cita")
            return False, f"Error inesperado: {str(e)}"
        finally:
            conn.close()

    @staticmethod
    def cambiar_estado(cita_id, nuevo_estado):
        """Permite cambiar a 'Completada', 'Cancelada', o 'Pendiente'."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE citas SET estado = ? WHERE id = ?", (nuevo_estado, cita_id))
            if cursor.rowcount == 0:
                logger.warning(f"No se encontró cita con ID {cita_id}")
                return False
            conn.commit()
            logger.info(f"Estado de cita {cita_id} cambiado a {nuevo_estado}")
            return True
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"Error de SQLite al cambiar estado de cita: {e}")
            return False
        except Exception as e:
            conn.rollback()
            logger.exception("Error inesperado al cambiar estado de cita")
            return False
        finally:
            conn.close()
