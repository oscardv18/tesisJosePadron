import sys
import os
import shutil
from datetime import datetime
from werkzeug.security import generate_password_hash

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.database.database import get_connection, DB_PATH

class AdminController:
    """Maneja las configuraciones, auditoría y operaciones críticas (Backup/SysAdmin)."""
    
    @staticmethod
    def crear_respaldo_bd():
        """Copia el DB_PATH a la carpeta backups con un timestamp seguro."""
        try:
            root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            backup_dir = os.path.join(root_dir, 'backups')
            
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
                
            timestamp = datetime.now().strftime('%Y%m%d_%H%M')
            backup_name = f"backup_database_{timestamp}.db"
            backup_path = os.path.join(backup_dir, backup_name)
            
            # Utilizar shutil para la copia binaria
            shutil.copy2(DB_PATH, backup_path)
            
            return True, f"Respaldo creado con éxito en:\n{backup_path}"
        except Exception as e:
            return False, f"Fallo creando backup: {str(e)}"

    @staticmethod
    def inactivar_usuario(user_id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE usuarios SET activo = 0 WHERE id = ?", (user_id,))
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            return False
        finally:
            conn.close()

    @staticmethod
    def registrar_usuario(datos):
        """Registra un nuevo usuario/médico con hashing de contraseña."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            pw_hash = generate_password_hash(datos['password'])
            cursor.execute('''
                INSERT INTO usuarios (rol_id, cedula, nombre_completo, contrasena_hash, activo, telefono, email, especialidad, direccion, fecha_ingreso)
                VALUES (?, ?, ?, ?, 1, ?, ?, ?, ?, ?)
            ''', (
                datos['rol_id'], datos['cedula'], datos['nombre_completo'], pw_hash,
                datos.get('telefono', ''),
                datos.get('email', ''),
                datos.get('especialidad', ''),
                datos.get('direccion', ''),
                datos.get('fecha_ingreso', '')
            ))
            conn.commit()
            return True, "Personal registrado exitosamente."
        except Exception as e:
            conn.rollback()
            return False, str(e)
        finally:
            conn.close()

    @staticmethod
    def seed_data_desarrollo():
        """Genera 20+ registros mock para poblar el MVP y ver métricas."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            import random
            from datetime import timedelta, date

            # 1. Crear pacientes si no hay
            nombres = ["María", "Jorge", "Lucía", "Antonio", "Carmen", "Javier", "Elena", "Carlos", "Isabel", "Ricardo"]
            apellidos = ["García", "Fernández", "Pérez", "González", "Rodríguez", "López", "Martínez", "Sánchez", "Ramírez", "Reyes"]
            sintomas_list = ["Fiebre alta y fatiga", "Dolor articular", "Migraña severa", "Dolor abdominal focalizado", "Asfixia leve al dormir"]
            diagnosticos = ["Infección Viral", "Síndrome inflamatorio", "Estrés agudo", "Gastritis aguda", "Sinusitis crónica"]
            motivos = ["Control bimensual", "Emergencia dolor crónico", "Seguimiento", "Chequeo Preventivo", "Derivación interna"]
            
            # Cargar 10 pacientes
            for i in range(10):
                fake_cedula = str(random.randint(10000000, 30000000))
                n = random.choice(nombres)
                a = random.choice(apellidos)
                d = date(random.randint(1950, 2010), random.randint(1, 12), random.randint(1, 28)).strftime('%Y-%m-%d')
                s = random.choice(["Masculino", "Femenino"])
                
                cursor.execute(
                    "INSERT OR IGNORE INTO pacientes (cedula, nombre, apellido, fecha_nacimiento, sexo, antecedentes, activo) VALUES (?, ?, ?, ?, ?, ?, 1)",
                    (fake_cedula, n, a, d, s, "Ninguno reportado")
                )
                
            # 2. Obtener los IDs insertados recien (o los que haya)
            cursor.execute("SELECT id FROM pacientes")
            pacientes_ids = [row[0] for row in cursor.fetchall()]
            
            # 3. Crear muchas consultas durante los ultimos 6 meses para que el Dashboard brinque
            today = date.today()
            for p_id in pacientes_ids:
                # Cada paciente tendrá entre 1 y 5 consultas históricas aleatorias
                for _ in range(random.randint(1, 4)):
                    dias_atras = random.randint(0, 180) # ultimos 6 meses
                    fecha_c = (today - timedelta(days=dias_atras)).strftime('%Y-%m-%d')
                    
                    cursor.execute('''
                        INSERT INTO consultas (paciente_id, usuario_id, fecha_consulta, motivo, sintomas, diagnostico, tratamiento)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        p_id, 
                        1, 
                        fecha_c, 
                        random.choice(motivos),
                        random.choice(sintomas_list),
                        random.choice(diagnosticos),
                        "Descanso de 48 horas y analgésicos."
                    ))
            
            conn.commit()
            return True, "Base de Datos sembrada mágicamente. Revisa tu lista."
        except Exception as e:
            conn.rollback()
            return False, f"Fallo sembrando datos: {str(e)}"
        finally:
            conn.close()
