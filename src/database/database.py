import sqlite3
import os
import logging
from werkzeug.security import generate_password_hash
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database.db')
BACKUP_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'backups')


def get_env(key, default=None):
    return os.environ.get(key, default)

def get_connection():
    """Establece conexión con la base de datos local SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    """Ejecuta los comandos SQL necesarios para construir la base de datos."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Tabla Roles
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_rol TEXT NOT NULL UNIQUE,
            permisos TEXT
        )
    ''')

    # Tabla Usuarios
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rol_id INTEGER NOT NULL,
            cedula TEXT NOT NULL UNIQUE,
            nombre_completo TEXT NOT NULL,
            contrasena_hash TEXT NOT NULL,
            activo INTEGER DEFAULT 1,
            telefono TEXT,
            email TEXT,
            especialidad TEXT,
            direccion TEXT,
            fecha_ingreso DATE,
            FOREIGN KEY (rol_id) REFERENCES roles (id)
        )
    ''')
    
    # Verificar y agregar columnas si no existen (migración)
    cursor.execute("PRAGMA table_info(usuarios)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'telefono' not in columns:
        cursor.execute("ALTER TABLE usuarios ADD COLUMN telefono TEXT")
    if 'email' not in columns:
        cursor.execute("ALTER TABLE usuarios ADD COLUMN email TEXT")
    if 'especialidad' not in columns:
        cursor.execute("ALTER TABLE usuarios ADD COLUMN especialidad TEXT")
    if 'direccion' not in columns:
        cursor.execute("ALTER TABLE usuarios ADD COLUMN direccion TEXT")
    if 'fecha_ingreso' not in columns:
        cursor.execute("ALTER TABLE usuarios ADD COLUMN fecha_ingreso TEXT")

    # Tabla Pacientes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pacientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cedula TEXT NOT NULL UNIQUE,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            fecha_nacimiento DATE,
            sexo TEXT,
            antecedentes TEXT,
            telefono TEXT,
            email TEXT
        )
    ''')
    
    # Verificar y agregar columnas si no existen (migración)
    cursor.execute("PRAGMA table_info(pacientes)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'telefono' not in columns:
        cursor.execute("ALTER TABLE pacientes ADD COLUMN telefono TEXT")
        logger.info("Columna 'telefono' agregada a pacientes")
    if 'email' not in columns:
        cursor.execute("ALTER TABLE pacientes ADD COLUMN email TEXT")
        logger.info("Columna 'email' agregada a pacientes")

    # Tabla Consultas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS consultas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paciente_id INTEGER NOT NULL,
            usuario_id INTEGER NOT NULL,
            fecha_consulta DATETIME NOT NULL,
            motivo TEXT NOT NULL,
            sintomas TEXT,
            diagnostico TEXT,
            tratamiento TEXT,
            FOREIGN KEY (paciente_id) REFERENCES pacientes (id),
            FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
        )
    ''')

    # Tabla Examenes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS examenes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paciente_id INTEGER NOT NULL,
            usuario_id INTEGER NOT NULL,
            fecha_examen DATETIME NOT NULL,
            tipo_examen TEXT NOT NULL,
            resultados TEXT,
            FOREIGN KEY (paciente_id) REFERENCES pacientes (id),
            FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
        )
    ''')

    # Tabla Citas (Agenda)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS citas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paciente_id INTEGER NOT NULL,
            fecha_hora DATETIME NOT NULL,
            motivo TEXT NOT NULL,
            estado TEXT DEFAULT 'Pendiente',
            FOREIGN KEY (paciente_id) REFERENCES pacientes (id)
        )
    ''')

    # Tabla Medicamentos (Catálogo)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS medicamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            principio_activo TEXT,
            presentacion TEXT,
            concentracion TEXT,
            fabricante TEXT,
            activo INTEGER DEFAULT 1
        )
    ''')

    # Tabla Recetas (Recetario)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recetas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paciente_id INTEGER NOT NULL,
            usuario_id INTEGER NOT NULL,
            consulta_id INTEGER,
            fecha_receta DATETIME DEFAULT CURRENT_TIMESTAMP,
            observaciones TEXT,
            FOREIGN KEY (paciente_id) REFERENCES pacientes (id),
            FOREIGN KEY (usuario_id) REFERENCES usuarios (id),
            FOREIGN KEY (consulta_id) REFERENCES consultas (id)
        )
    ''')

    # Tabla Detalle Recetas (Medicamentos prescritos)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS receta_detalles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            receta_id INTEGER NOT NULL,
            medicamento_id INTEGER NOT NULL,
            dosis TEXT NOT NULL,
            frecuencia TEXT NOT NULL,
            duracion TEXT,
            instrucciones TEXT,
            FOREIGN KEY (receta_id) REFERENCES recetas (id),
            FOREIGN KEY (medicamento_id) REFERENCES medicamentos (id)
        )
    ''')

    # Tabla Auditoría (Bitácora)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS auditoria (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            accion TEXT NOT NULL,
            tabla_afectada TEXT NOT NULL,
            fecha_hora DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
        )
    ''')

    # Tabla Configuración (Settings Dinámicos)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS configuracion (
            clave TEXT PRIMARY KEY,
            valor TEXT NOT NULL
        )
    ''')

    # Insertar configuración por defecto si está vacío
    cursor.execute("SELECT COUNT(*) FROM configuracion")
    if cursor.fetchone()[0] == 0:
        config_defaults = [
            ('clinica_nombre', get_env('CLINICA_NOMBRE', 'Fundación Creando Mi Vida')),
            ('clinica_rif', get_env('CLINICA_RIF', 'J-12345678-9')),
            ('clinica_telefono', get_env('CLINICA_TELEFONO', '+58 000 0000000'))
        ]
        cursor.executemany("INSERT INTO configuracion (clave, valor) VALUES (?, ?)", config_defaults)

    # Inserción de roles por defecto si no existen
    cursor.execute('''
        INSERT OR IGNORE INTO roles (id, nombre_rol, permisos)
        VALUES (1, 'Administrador', 'all'), (2, 'Clinico', 'read,write')
    ''')

    # Inserción de usuario administrador desde variables de entorno
    admin_cedula = get_env('ADMIN_CEDULA', '12345678')
    admin_password = get_env('ADMIN_PASSWORD', 'admin123')
    admin_nombre = get_env('ADMIN_NOMBRE', 'admin')
    
    default_hash = generate_password_hash(admin_password)
    try:
        cursor.execute('''
            INSERT OR IGNORE INTO usuarios (id, rol_id, cedula, nombre_completo, contrasena_hash, activo)
            VALUES (1, 1, ?, ?, ?, 1)
        ''', (admin_cedula, admin_nombre, default_hash))
        logger.info(f"Usuario administrador configurado con cédula: {admin_cedula}")
    except sqlite3.IntegrityError as e:
        logger.warning(f"Usuario admin ya existe o hay conflicto de integridad: {e}")

    # Insertar medicamentos de ejemplo si la tabla está vacía
    cursor.execute("SELECT COUNT(*) FROM medicamentos")
    if cursor.fetchone()[0] == 0:
        medicamentos_default = [
            ('Acetaminofén', 'Paracetamol', 'Tableta', '500mg', 'Genfar'),
            ('Ibuprofeno', 'Ibuprofeno', 'Tableta', '400mg', 'Bayer'),
            ('Amoxicilina', 'Amoxicilina', 'Cápsula', '500mg', 'Pfizer'),
            ('Metformina', 'Clorhidrato de metformina', 'Tableta', '850mg', 'Merck'),
            ('Losartán', 'Losartán potásico', 'Tableta', '50mg', 'Novartis'),
            ('Omeprazol', 'Omeprazol', 'Cápsula', '20mg', 'AstraZeneca'),
            ('Salbutamol', 'Sulfato de salbutamol', 'Inhalador', '100mcg/dosis', 'GSK'),
            ('Dipirona', 'Metamizol sódico', 'Inyección', '1g/2ml', 'Roche'),
            ('Cetirizina', 'Diclorhidrato de cetirizina', 'Tableta', '10mg', 'UCB'),
            ('Albuterol', 'Sulfato de albuterol', 'Jarabe', '2mg/5ml', 'Merck')
        ]
        cursor.executemany(
            "INSERT INTO medicamentos (nombre, principio_activo, presentacion, concentracion, fabricante, activo) VALUES (?, ?, ?, ?, ?, 1)",
            medicamentos_default
        )
        logger.info("Catálogo de medicamentos de ejemplo agregado")

    conn.commit()
    conn.close()
    logger.info("Base de datos inicializada y tablas creadas exitosamente.")


def create_backup():
    """Crea un backup automático de la base de datos."""
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
    
    if not os.path.exists(DB_PATH):
        logger.warning("No existe base de datos para respaldar")
        return False
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(BACKUP_DIR, f"backup_database_{timestamp}.db")
    
    try:
        import shutil
        shutil.copy2(DB_PATH, backup_path)
        logger.info(f"Backup creado exitosamente: {backup_path}")
        
        # Limpiar backups antiguos (mantener solo los últimos 10)
        cleanup_old_backups(10)
        return True
    except Exception as e:
        logger.error(f"Error al crear backup: {e}")
        return False


def cleanup_old_backups(max_backups=10):
    """Elimina backups antiguos manteniendo solo los últimos max_backups."""
    if not os.path.exists(BACKUP_DIR):
        return
    
    backups = sorted(
        [f for f in os.listdir(BACKUP_DIR) if f.startswith("backup_database_") and f.endswith(".db")],
        reverse=True
    )
    
    for old_backup in backups[max_backups:]:
        try:
            os.remove(os.path.join(BACKUP_DIR, old_backup))
            logger.info(f"Backup antiguo eliminado: {old_backup}")
        except Exception as e:
            logger.warning(f"No se pudo eliminar backup {old_backup}: {e}")


if __name__ == '__main__':
    create_tables()
    print("Base de datos inicializada y tablas creadas exitosamente.")
