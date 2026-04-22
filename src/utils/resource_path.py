import sys
import os

def resource_path(relative_path):
    """Obtiene la ruta absoluta al recurso.
    Funciona para desarrollo y para el .exe de PyInstaller."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)
