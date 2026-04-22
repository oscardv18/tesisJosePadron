import sys
import os
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.database.database import get_connection

class StatsController:
    """Extrae métricas inteligentes de la BD para el Dashboard."""

    @staticmethod
    def get_total_pacientes():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as tr FROM pacientes")
        res = cursor.fetchone()
        conn.close()
        return res['tr'] if res else 0

    @staticmethod
    def get_consultas_mes_actual():
        conn = get_connection()
        cursor = conn.cursor()
        mes_actual = datetime.now().strftime('%Y-%m')
        
        # Filtra registros del mes actual de las consultas
        cursor.execute("SELECT COUNT(*) as tq FROM consultas WHERE fecha_consulta LIKE ?", (f"{mes_actual}%",))
        res = cursor.fetchone()
        conn.close()
        return res['tq'] if res else 0
        
    @staticmethod
    def get_total_personol_medico():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as tr FROM usuarios")
        res = cursor.fetchone()
        conn.close()
        return res['tr'] if res else 0

    @staticmethod
    def get_consultas_ultimos_6_meses():
        # Genera una lista de tuplas [(etiqueta_mes, conteo)]
        conn = get_connection()
        cursor = conn.cursor()
        resultados = []
        
        meses_nombres = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
        
        hoy = datetime.now()
        # Generamos las llaves iterativas hacia atrás (6 meses)
        for i in range(5, -1, -1):
            fecha_objetivo = hoy.replace(day=1) - timedelta(days=28 * i)
            # Para evitar bugs de febrero, calculamos el target manualmente restando por mes
            mes_calculado = (hoy.month - 1 - i) % 12 + 1
            ano_calculado = hoy.year + ((hoy.month - 1 - i) // 12)
            
            str_like = f"{ano_calculado}-{mes_calculado:02d}%"
            cursor.execute("SELECT COUNT(*) as ct FROM consultas WHERE fecha_consulta LIKE ?", (str_like,))
            q_res = cursor.fetchone()
            conteo = q_res['ct'] if q_res else 0
            
            resultados.append((meses_nombres[mes_calculado-1], conteo))
            
        conn.close()
        return resultados
