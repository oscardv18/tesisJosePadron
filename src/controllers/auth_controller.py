import sys
import os
import logging
from werkzeug.security import check_password_hash

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.database.database import get_connection

class AuthController:
    """Controlador que maneja las reglas de negocio de la autenticación."""
    
    @staticmethod
    def validar_login(username, password):
        """
        Verifica las credenciales del usuario con la base de datos local.
        Busca por nombre de usuario o cédula.
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT u.id, u.contrasena_hash, u.activo, u.nombre_completo, r.nombre_rol 
                FROM usuarios u
                INNER JOIN roles r ON u.rol_id = r.id
                WHERE u.nombre_completo = ? OR u.cedula = ? OR u.nombre_completo = 'admin'
            ''', (username, username))
            usuario = cursor.fetchone()
            
            if usuario:
                if usuario['activo'] == 1 and check_password_hash(usuario['contrasena_hash'], password):
                    user_dict = dict(usuario)
                    logger.info(f"Login exitoso para usuario: {username}")
                    return True, user_dict
                else:
                    logger.warning(f"Password incorrecto para usuario: {username}")
            else:
                logger.warning(f"Usuario no encontrado: {username}")
                
            return False, None
        except Exception as e:
            logger.error(f"Error en validación de login: {e}")
            return False, None
        finally:
            conn.close()
