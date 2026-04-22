import sys
import os
import logging
import sqlite3
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.database.database import get_connection
from src.controllers.audit_controller import AuditController


class MedicalInventoryController:
    """Maneja el catálogo de medicamentos y el recetario."""

    @staticmethod
    def obtener_medicamentos(activos_solo=True):
        """Obtiene lista de medicamentos del catálogo."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            query = "SELECT * FROM medicamentos"
            if activos_solo:
                query += " WHERE activo = 1"
            cursor.execute(query)
            return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Error al obtener medicamentos: {e}")
            return []
        finally:
            conn.close()

    @staticmethod
    def agregar_medicamento(datos, usuario_id=1):
        """Agrega un nuevo medicamento al catálogo."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO medicamentos (nombre, principio_activo, presentacion, concentracion, fabricante, activo)
                VALUES (?, ?, ?, ?, ?, 1)
            ''', (
                datos['nombre'],
                datos.get('principio_activo', ''),
                datos.get('presentacion', ''),
                datos.get('concentracion', ''),
                datos.get('fabricante', '')
            ))
            conn.commit()
            AuditController.registrar_accion(usuario_id, f"Agregó medicamento: {datos['nombre']}", "medicamentos")
            logger.info(f"Medicamento agregado: {datos['nombre']}")
            return True, "Medicamento agregado al catálogo."
        except sqlite3.IntegrityError as e:
            conn.rollback()
            logger.error(f"Medicamento duplicado: {e}")
            return False, "El medicamento ya existe en el catálogo."
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"Error de SQLite al agregar medicamento: {e}")
            return False, f"Error de base de datos: {str(e)}"
        except Exception as e:
            conn.rollback()
            logger.exception("Error inesperado al agregar medicamento")
            return False, f"Error inesperado: {str(e)}"
        finally:
            conn.close()

    @staticmethod
    def inactivar_medicamento(medicamento_id, usuario_id=1):
        """Inactiva un medicamento del catálogo."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE medicamentos SET activo = 0 WHERE id = ?", (medicamento_id,))
            if cursor.rowcount == 0:
                logger.warning(f"No se encontró medicamento con ID {medicamento_id}")
                return False
            conn.commit()
            AuditController.registrar_accion(usuario_id, f"Inactivó medicamento ID: {medicamento_id}", "medicamentos")
            logger.info(f"Medicamento inactivado: ID {medicamento_id}")
            return True
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"Error al inactivar medicamento: {e}")
            return False
        finally:
            conn.close()

    @staticmethod
    def crear_receta(datos, usuario_id=1):
        """Crea una nueva receta médica."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO recetas (paciente_id, usuario_id, consulta_id, observaciones)
                VALUES (?, ?, ?, ?)
            ''', (
                datos['paciente_id'],
                usuario_id,
                datos.get('consulta_id'),
                datos.get('observaciones', '')
            ))
            conn.commit()
            receta_id = cursor.lastrowid
            
            for med in datos.get('medicamentos', []):
                cursor.execute('''
                    INSERT INTO receta_detalles (receta_id, medicamento_id, dosis, frecuencia, duracion, instrucciones)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    receta_id,
                    med['medicamento_id'],
                    med['dosis'],
                    med['frecuencia'],
                    med.get('duracion', ''),
                    med.get('instrucciones', '')
                ))
            conn.commit()
            
            AuditController.registrar_accion(usuario_id, f"Creó receta para paciente ID: {datos['paciente_id']}", "recetas")
            logger.info(f"Receta creada: ID {receta_id} para paciente {datos['paciente_id']}")
            return True, f"Receta #{receta_id} creada exitosamente."
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"Error de SQLite al crear receta: {e}")
            return False, f"Error de base de datos: {str(e)}"
        except Exception as e:
            conn.rollback()
            logger.exception("Error inesperado al crear receta")
            return False, f"Error inesperado: {str(e)}"
        finally:
            conn.close()

    @staticmethod
    def obtener_recetas_paciente(paciente_id):
        """Obtiene historial de recetas de un paciente."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT r.id, r.fecha_receta, r.observaciones, u.nombre_completo as medico
                FROM recetas r
                JOIN usuarios u ON r.usuario_id = u.id
                WHERE r.paciente_id = ?
                ORDER BY r.fecha_receta DESC
            ''', (paciente_id,))
            
            recetas = []
            for row in cursor.fetchall():
                cursor.execute('''
                    SELECT rd.dosis, rd.frecuencia, rd.duracion, rd.instrucciones, m.nombre, m.presentacion
                    FROM receta_detalles rd
                    JOIN medicamentos m ON rd.medicamento_id = m.id
                    WHERE rd.receta_id = ?
                ''', (row['id'],))
                
                medicamentos = [dict(m) for m in cursor.fetchall()]
                
                recetas.append({
                    'id': row['id'],
                    'fecha': row['fecha_receta'],
                    'medico': row['medico'],
                    'observaciones': row['observaciones'],
                    'medicamentos': medicamentos
                })
            
            return recetas
        except sqlite3.Error as e:
            logger.error(f"Error al obtener recetas del paciente: {e}")
            return []
        finally:
            conn.close()