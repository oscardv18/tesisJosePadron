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

class PatientsController:
    """Controlador que maneja las reglas de negocio de los Pacientes."""
    
    @staticmethod
    def _verificar_y_crear_columna_activo():
        """Auto-migra la base de datos de pacientes si viene sin la columna activo."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT activo FROM pacientes LIMIT 1")
        except sqlite3.OperationalError as e:
            logger.warning(f"Migración requerida: {e}")
            cursor.execute("ALTER TABLE pacientes ADD COLUMN activo INTEGER DEFAULT 1")
            conn.commit()
            logger.info("Columna 'activo' agregada a tabla pacientes")
        except sqlite3.Error as e:
            logger.error(f"Error de SQLite al verificar columna activo: {e}")
        finally:
            conn.close()

    @staticmethod
    def obtener_lista_pacientes():
        """Devuelve todos los pacientes, calculando dinámicamente la edad."""
        PatientsController._verificar_y_crear_columna_activo()

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, cedula, nombre, apellido, fecha_nacimiento, sexo, telefono, email FROM pacientes WHERE activo = 1")
        filas = cursor.fetchall()
        conn.close()

        resultados = []
        for p in filas:
            p_dict = dict(p)
            edad = PatientsController._calcular_edad(p_dict.get('fecha_nacimiento'))
            resultados.append({
                'id': p_dict.get('id'),
                'cedula': p_dict.get('cedula'),
                'nombre': p_dict.get('nombre'),
                'apellido': p_dict.get('apellido'),
                'fecha_nacimiento': p_dict.get('fecha_nacimiento'),
                'edad': str(edad),
                'sexo': p_dict.get('sexo'),
                'telefono': p_dict.get('telefono', ''),
                'email': p_dict.get('email', '')
            })
        return resultados
        
    @staticmethod
    def _calcular_edad(fecha_nac):
        if not fecha_nac: return 0
        try:
            # datetime.strptime("yyyy-mm-dd")
            nacimiento = datetime.strptime(fecha_nac, "%Y-%m-%d").date()
            hoy = datetime.today().date()
            edad = hoy.year - nacimiento.year - ((hoy.month, hoy.day) < (nacimiento.month, nacimiento.day))
            return edad
        except Exception:
            return 0

    @staticmethod
    def registrar_paciente(datos, usuario_id=1):
        """Inserta un nuevo paciente a la base de datos."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO pacientes (cedula, nombre, apellido, fecha_nacimiento, sexo, antecedentes, telefono, email)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (datos['cedula'], datos['nombre'], datos['apellido'], 
                  datos['fecha_nacimiento'], datos['sexo'], datos.get('antecedentes', ''),
                  datos.get('telefono', ''), datos.get('email', '')))
            conn.commit()
            AuditController.registrar_accion(usuario_id, f"Registró nuevo paciente (Cédula: {datos['cedula']})", "pacientes")
            logger.info(f"Paciente registrado: {datos['cedula']} por usuario {usuario_id}")
            return True, "Registrado exitosamente."
        except sqlite3.IntegrityError as e:
            conn.rollback()
            logger.error(f"Error de integridad al registrar paciente: {e}")
            return False, f"La cédula {datos['cedula']} ya existe en el sistema."
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"Error de SQLite al registrar paciente: {e}")
            return False, f"Error de base de datos: {str(e)}"
        except KeyError as e:
            logger.error(f"Datos faltantes en formulario: {e}")
            return False, f"Completar todos los campos requeridos."
        except Exception as e:
            conn.rollback()
            logger.exception("Error inesperado al registrar paciente")
            return False, f"Error inesperado: {str(e)}"
        finally:
            conn.close()

    @staticmethod
    def inactivar_paciente(paciente_id, usuario_id=1):
        PatientsController._verificar_y_crear_columna_activo()
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE pacientes SET activo = 0 WHERE id = ?", (paciente_id,))
            if cursor.rowcount == 0:
                logger.warning(f"No se encontró paciente con ID {paciente_id}")
                return False
            conn.commit()
            AuditController.registrar_accion(usuario_id, f"Inactivó paciente ID: {paciente_id}", "pacientes")
            logger.info(f"Paciente inactivado: ID {paciente_id} por usuario {usuario_id}")
            return True
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"Error de SQLite al inactivar paciente: {e}")
            return False
        except Exception as e:
            conn.rollback()
            logger.exception("Error inesperado al inactivar paciente")
            return False
        finally:
            conn.close()
