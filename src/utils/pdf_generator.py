import os
import platform
import subprocess
from fpdf import FPDF
from datetime import datetime

class InformePDF(FPDF):
    def header(self):
        try:
            from src.controllers.settings_controller import SettingsController
            config = SettingsController.obtener_configuraciones()
            nombre_clinica = config.get('clinica_nombre', 'Fundación Creando Mi Vida')
        except Exception:
            nombre_clinica = 'Fundación Creando Mi Vida'

        # Arial bold 15
        self.set_font('helvetica', 'B', 16)
        # Título
        self.set_text_color(1, 96, 100) # Brand Primary Color (#016064)
        self.cell(0, 10, nombre_clinica, align='C', new_x="LMARGIN", new_y="NEXT")
        self.set_font('helvetica', 'I', 11)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, 'Historial Clínico Integral del Paciente', align='C', new_x="LMARGIN", new_y="NEXT")
        self.ln(5)

    def footer(self):
        # Posición a 1.5 cm desde abajo
        self.set_y(-15)
        # Arial italic 8
        self.set_font('helvetica', 'I', 8)
        self.set_text_color(160, 160, 160)
        # Número de página
        self.cell(0, 10, f'Página {self.page_no()}', align='C')

def generar_historial_pdf(paciente_data, historial_clinico):
    """
    Genera un archivo PDF con la ficha del paciente y su timeline y lo abre vía OS nativo.
    """
    pdf = InformePDF()
    pdf.add_page()
    
    # 1. Datos Personales
    pdf.set_fill_color(248, 250, 251) # surface_bright
    pdf.set_font('helvetica', 'B', 12)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, 'DATOS DEMOGRÁFICOS', new_x="LMARGIN", new_y="NEXT", fill=True)
    
    pdf.set_font('helvetica', '', 11)
    
    # Grid simple FPDF2 nativo usando cell / string manipulation o multi_cell
    texto_demografico = (
        f"Cédula de Identidad: {paciente_data['cedula']}\n"
        f"Nombre Completo: {paciente_data['nombre']} {paciente_data['apellido']}\n"
        f"Sexo: {paciente_data['sexo']}\n"
        f"Edad Estimada: {paciente_data.get('edad', 'No disp')} años"
    )
    pdf.multi_cell(0, 8, texto_demografico, border=0, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    # 2. Historial de Eventos
    pdf.set_font('helvetica', 'B', 12)
    pdf.cell(0, 10, 'HISTORIAL DE EVENTOS MÉDICOS', new_x="LMARGIN", new_y="NEXT", fill=True)
    pdf.ln(2)

    if not historial_clinico:
        pdf.set_font('helvetica', 'I', 11)
        pdf.cell(0, 10, 'No existen registros clínicos asociados a este paciente.', new_x="LMARGIN", new_y="NEXT")
    else:
        for ev in historial_clinico:
            pdf.set_font('helvetica', 'B', 11)
            if ev['tipo_evento'] == 'consulta':
                pdf.set_text_color(1, 96, 100) # primario
                pdf.cell(0, 8, f" Consulta General - {ev['fecha']}", new_x="LMARGIN", new_y="NEXT")
                
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', '', 10)
                pdf.multi_cell(0, 6, f"Motivo: {ev.get('motivo', 'N/A')}", new_x="LMARGIN", new_y="NEXT")
                pdf.multi_cell(0, 6, f"Síntomas: {ev.get('sintomas', 'N/A')}", new_x="LMARGIN", new_y="NEXT")
                pdf.multi_cell(0, 6, f"Diagnóstico: {ev.get('diagnostico', 'N/A')}", new_x="LMARGIN", new_y="NEXT")
                pdf.multi_cell(0, 6, f"Tratamiento: {ev.get('tratamiento', 'N/A')}", new_x="LMARGIN", new_y="NEXT")
                
            else:
                pdf.set_text_color(76, 97, 108) # secundario
                pdf.cell(0, 8, f" Laboratorio / Examen: {ev.get('tipo', 'Estudio')} - {ev['fecha']}", new_x="LMARGIN", new_y="NEXT")
                
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', '', 10)
                pdf.multi_cell(0, 6, f"Resultados:\n{ev.get('resultados', 'N/A')}", new_x="LMARGIN", new_y="NEXT")
            
            pdf.ln(4) # Espacio entre tarjetas de la franja del tiempo

    # 3. Guardar Documento
    filename = f"historial_{paciente_data['cedula']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    
    # Usar variable APP_DATA dir o la raiz del proyecto: 
    # Optaremos por guardarlos en la carpeta raíz para fácil acceso en esta versión de MVP.
    pdf.output(filename)
    
    # 4. Lanzar Visor del SO
    try:
        os_name = platform.system().lower()
        if 'windows' in os_name:
            os.startfile(filename)
        elif 'linux' in os_name:
            subprocess.call(('xdg-open', filename))
        elif 'darwin' in os_name: # Mac
            subprocess.call(('open', filename))
    except Exception as e:
        print(f"No se pudo abrir automáticamente. Archivo guardado como {filename}. Error: {e}")
    
    return filename

def generar_recipe_pdf(paciente_data, prescripcion):
    """Genera una receta/récipe en A5."""
    pdf = FPDF(format='A5')
    pdf.add_page()
    
    # Header: Fundación
    try:
        from src.controllers.settings_controller import SettingsController
        config = SettingsController.obtener_configuraciones()
        nombre_clinica = config.get('clinica_nombre', 'Fundación Creando Mi Vida')
    except Exception:
        nombre_clinica = 'Fundación Creando Mi Vida'

    pdf.set_font('helvetica', 'B', 14)
    pdf.set_text_color(1, 96, 100) # Brand Primary
    pdf.cell(0, 10, nombre_clinica, align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.set_font('helvetica', 'I', 10)
    pdf.set_text_color(128, 128, 128)
    pdf.cell(0, 8, 'RÉCIPE E INDICACIONES MÉDICAS', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    # Datos del paciente
    pdf.set_font('helvetica', '', 10)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 6, f"Paciente: {paciente_data['nombre']} {paciente_data['apellido']}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Cédula: {paciente_data['cedula']}   -   Fecha: {datetime.now().strftime('%Y-%m-%d')}", new_x="LMARGIN", new_y="NEXT")
    
    pdf.ln(5)
    
    # Cajón literal de la Posología (Prescripción)
    pdf.set_font('helvetica', 'B', 11)
    pdf.cell(0, 8, "Rx / Indicaciones:", new_x="LMARGIN", new_y="NEXT")
    
    pdf.set_font('helvetica', '', 10)
    pdf.multi_cell(0, 6, prescripcion)

    # Margen Footer (Firmas)
    pdf.set_y(-30)
    pdf.set_font('helvetica', '', 10)
    pdf.cell(0, 6, "_____________________________", align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, "Sello y Firma del Médico", align='C', new_x="LMARGIN", new_y="NEXT")

    filename = f"recipe_{paciente_data['cedula']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    pdf.output(filename)
    
    try:
        os_name = platform.system().lower()
        if 'windows' in os_name:
            os.startfile(filename)
        elif 'linux':
            subprocess.call(('xdg-open', filename))
    except Exception:
        pass
        
    return filename

def generar_reporte_global_pacientes(pacientes_list):
    """Genera un reporte tipo Censo con todos los pacientes."""
    pdf = InformePDF()
    pdf.add_page()
    
    pdf.set_font('helvetica', 'B', 14)
    pdf.set_text_color(1, 96, 100)
    pdf.cell(0, 10, 'Censo General de Pacientes Activos', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    
    # Encabezados de tabla
    pdf.set_fill_color(1, 96, 100) # primario
    pdf.set_text_color(255, 255, 255)
    pdf.set_font('helvetica', 'B', 10)
    
    # Columnas
    pdf.cell(30, 8, 'Cédula', border=1, align='C', fill=True)
    pdf.cell(60, 8, 'Nombre Completo', border=1, align='C', fill=True)
    pdf.cell(20, 8, 'Edad', border=1, align='C', fill=True)
    pdf.cell(30, 8, 'Sexo', border=1, align='C', fill=True)
    pdf.cell(50, 8, 'F. Nacimiento', border=1, align='C', fill=True, new_x="LMARGIN", new_y="NEXT")
    
    # Datos
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('helvetica', '', 9)
    fill = False
    
    for p in pacientes_list:
        pdf.set_fill_color(240, 240, 240)
        nombre_completo = f"{p['nombre']} {p['apellido']}"[:25] # Truncar para que cuadre
        
        pdf.cell(30, 8, str(p['cedula']), border=1, align='C', fill=fill)
        pdf.cell(60, 8, nombre_completo, border=1, align='L', fill=fill)
        pdf.cell(20, 8, str(p.get('edad', '-')), border=1, align='C', fill=fill)
        pdf.cell(30, 8, str(p['sexo']), border=1, align='C', fill=fill)
        pdf.cell(50, 8, str(p['fecha_nacimiento']), border=1, align='C', fill=fill, new_x="LMARGIN", new_y="NEXT")
        
        fill = not fill # Filas cebra
        
    filename = f"censo_pacientes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    pdf.output(filename)
    
    try:
        os_name = platform.system().lower()
        if 'windows' in os_name:
            os.startfile(filename)
        elif 'linux':
            subprocess.call(('xdg-open', filename))
        elif 'darwin':
            subprocess.call(('open', filename))
    except Exception:
        pass
        
    return filename
