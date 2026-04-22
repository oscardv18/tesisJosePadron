import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.database.database import get_connection
from src.controllers.audit_controller import AuditController

class MedicalController:
    """Maneja las reglas de negocio de registros clínicos (Consultas y Exámenes)."""

    @staticmethod
    def registrar_consulta(datos):
        """Inserta una consulta en SQL."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO consultas (paciente_id, usuario_id, fecha_consulta, motivo, sintomas, diagnostico, tratamiento)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                datos['paciente_id'], 
                datos.get('usuario_id', 1), # Default admin MVP
                datos['fecha'], 
                datos['motivo'], 
                datos['sintomas'], 
                datos['diagnostico'], 
                datos['tratamiento']
            ))
            conn.commit()
            AuditController.registrar_accion(datos.get('usuario_id', 1), f"Registró consulta para paciente ID: {datos['paciente_id']}", "consultas")
            return True, "Consulta guardada."
        except Exception as e:
            conn.rollback()
            return False, str(e)
        finally:
            conn.close()

    @staticmethod
    def registrar_examen(datos):
        """Inserta un examen en SQL."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO examenes (paciente_id, usuario_id, fecha_examen, tipo_examen, resultados)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                datos['paciente_id'],
                datos.get('usuario_id', 1),
                datos['fecha'],
                datos['tipo'],
                datos['resultados']
            ))
            conn.commit()
            AuditController.registrar_accion(datos.get('usuario_id', 1), f"Registró examen '{datos['tipo']}' para paciente ID: {datos['paciente_id']}", "examenes")
            return True, "Examen guardado."
        except Exception as e:
            conn.rollback()
            return False, str(e)
        finally:
            conn.close()

    @staticmethod
    def obtener_historial_clinico(paciente_id):
        """
        Unifica consultas y examenes de un paciente.
        Regresa lista de diccionarios ordenados cronológicamente descendente.
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        historial = []

        # Extraer Consultas
        cursor.execute('''
            SELECT id, fecha_consulta, motivo, sintomas, diagnostico, tratamiento 
            FROM consultas WHERE paciente_id = ?
        ''', (paciente_id,))
        for c in cursor.fetchall():
            historial.append({
                'tipo_evento': 'consulta',
                'id': c['id'],
                'fecha': c['fecha_consulta'],
                'motivo': c['motivo'],
                'sintomas': c['sintomas'],
                'diagnostico': c['diagnostico'],
                'tratamiento': c['tratamiento']
            })

        # Extraer Examenes
        cursor.execute('''
            SELECT id, fecha_examen, tipo_examen, resultados 
            FROM examenes WHERE paciente_id = ?
        ''', (paciente_id,))
        for e in cursor.fetchall():
            historial.append({
                'tipo_evento': 'examen',
                'id': e['id'],
                'fecha': e['fecha_examen'],
                'tipo': e['tipo_examen'],
                'resultados': e['resultados']
            })

        conn.close()

        # Ordenar ambas listas cronológicamente (más recientes de primero)
        # Asume formato fecha YYYY-MM-DD o YYYY-MM-DD HH:MM
        historial_ordenado = sorted(historial, key=lambda x: x['fecha'], reverse=True)
        return historial_ordenado
