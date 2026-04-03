import os
from datetime import datetime
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Cm

def generar_word(materia, docente, tema_raw, alumnos_raw, nombre_inst, ruta_logo):
    """Genera la carátula con especificaciones exactas de fuente y tamaño"""
    
    # Formatear fecha y lista de alumnos
    lista_alumnos = [a.strip() for a in alumnos_raw.split(",") if a.strip()]
    fecha_hoy = datetime.now().strftime("%d de %B de %Y")
    
    if not os.path.exists("salida"): os.makedirs("salida")
    doc = Document()

    # --- TÍTULO INSTITUCIONAL (Arial 21, Negrita, Centrado) ---
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_inst = p_inst.add_run(nombre_inst.upper())
    r_inst.font.name = 'Arial'
    r_inst.font.size = Pt(21)
    r_inst.bold = True

    # --- LOGO (Centrado, 7.75cm x 7.38cm) ---
    if os.path.exists(ruta_logo):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run_logo = p_logo.add_run()
        run_logo.add_picture(ruta_logo, width=Cm(7.75), height=Cm(7.38))
    
    doc.add_paragraph("\n")

    # --- MATERIA (Arial 21, Negrita, Centrado) ---
    p_mat = doc.add_paragraph()
    p_mat.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_mat = p_mat.add_run(materia)
    r_mat.font.name = 'Arial'
    r_mat.font.size = Pt(21)
    r_mat.bold = True

    # --- TEMA (Arial 21, Negrita, Centrado) ---
    p_tema = doc.add_paragraph()
    p_tema.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_tema = p_tema.add_run(tema_raw)
    r_tema.font.name = 'Arial'
    r_tema.font.size = Pt(21)
    r_tema.bold = True

    doc.add_paragraph("\n\n")

    # --- INTEGRANTES / ALUMNO (Calibri 12) ---
    # Si hay más de uno, pone "Integrantes:", si es uno solo "Alumno:"
    etiqueta_alumno = "Integrantes:" if len(lista_alumnos) > 1 else "Alumno:"
    p_alu_tit = doc.add_paragraph()
    r_alu_tit = p_alu_tit.add_run(etiqueta_alumno)
    r_alu_tit.font.name = 'Arial' # Según tu indicación en **
    r_alu_tit.font.size = Pt(11)
    r_alu_tit.bold = True

    for alu in lista_alumnos:
        p_alu = doc.add_paragraph()
        r_alu = p_alu.add_run(alu)
        r_alu.font.name = 'Calibri'
        r_alu.font.size = Pt(12)

    doc.add_paragraph("\n")

    # --- PROFESOR (Calibri 11) ---
    p_prof = doc.add_paragraph()
    r_prof_tit = p_prof.add_run("Nombre del Profesor: ")
    r_prof_tit.font.name = 'Arial'
    r_prof_tit.font.size = Pt(11)
    r_prof_tit.bold = True
    
    r_prof_nom = p_prof.add_run(docente)
    r_prof_nom.font.name = 'Calibri'
    r_prof_nom.font.size = Pt(11)

    # --- FECHA (Calibri 11) ---
    p_fecha = doc.add_paragraph()
    r_fec_tit = p_fecha.add_run("Fecha: ")
    r_fec_tit.font.name = 'Arial'
    r_fec_tit.font.size = Pt(11)
    r_fec_tit.bold = True
    
    r_fec_dat = p_fecha.add_run(fecha_hoy)
    r_fec_dat.font.name = 'Calibri'
    r_fec_dat.font.size = Pt(11)

    # --- GUARDADO (Nombre del tema + DD-MM-AAAA) ---
    fecha_file = datetime.now().strftime("%d-%m-%Y")
    nombre_clean = tema_raw.replace(" ", "_")[:30]
    nombre_archivo = f"salida/{nombre_clean}_{fecha_file}.docx"
    doc.save(nombre_archivo)
    return nombre_archivo
