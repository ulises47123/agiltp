import os
import tkinter as tk
from tkinter import scrolledtext, filedialog, messagebox
import pyperclip
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ----------------------------------------------------------------------
# CONFIGURACIÓN (guardar última carpeta)
# ----------------------------------------------------------------------
CONFIG_FILE = "formateador_config.ini"

def guardar_ultima_carpeta(ruta):
    """Guarda la última carpeta usada en un archivo de configuración."""
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            f.write(ruta)
    except:
        pass

def cargar_ultima_carpeta():
    """Carga la última carpeta usada desde el archivo de configuración."""
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return f.read().strip()
    except:
        pass
    return os.getcwd()  # carpeta actual si no hay config

# ----------------------------------------------------------------------
# CLASE FORMATEADOR (mismo motor, sin membrete)
# ----------------------------------------------------------------------
class FormateadorAPA:
    def __init__(self, doc_base, texto_ia):
        self.doc_base = doc_base
        self.texto_ia = texto_ia
        self.doc = Document(doc_base) if os.path.exists(doc_base) else Document()
        self.contador_num = 1

    def _configurar_pagina_a4(self):
        section = self.doc.sections[0]
        section.page_height = Inches(11.69)
        section.page_width = Inches(8.27)

    def _asegurar_posicion_pagina_2(self):
        tiene_salto = False
        for p in self.doc.paragraphs:
            if 'w:br' in p._element.xml or 'lastRenderedPageBreak' in p._element.xml:
                tiene_salto = True
                break
        if not tiene_salto:
            self.doc.add_page_break()

    def _limpiar_bordes(self, table):
        tbl = table._tbl
        tblPr = tbl.find(qn('w:tblPr'))
        tblBorders = OxmlElement('w:tblBorders')
        for border in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
            b = OxmlElement(f'w:{border}')
            b.set(qn('w:val'), 'none')
            tblBorders.append(b)
        tblPr.append(tblBorders)

    def _aplicar_borde_horizontal(self, cell):
        tcPr = cell._tc.get_or_add_tcPr()
        edge = OxmlElement('w:bottom')
        edge.set(qn('w:val'), 'single')
        edge.set(qn('w:sz'), '4')
        edge.set(qn('w:color'), '000000')
        tcPr.append(edge)

    def aplicar_estilo(self, p, tipo):
        pf = p.paragraph_format
        pf.line_spacing = 1.5
        pf.space_after = Pt(0)
        run = p.runs[0] if p.runs else p.add_run()
        run.font.name = 'Arial'
        run.font.size = Pt(11)

        if tipo == "titulo":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run.bold = True
        elif tipo == "subtitulo":
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run.bold = True
        elif tipo == "cuerpo":
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.first_line_indent = Inches(0.5)
        elif tipo == "lista":
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.left_indent = Inches(0.5)
            pf.first_line_indent = Inches(-0.25)

    def procesar(self, output_path):
        self._configurar_pagina_a4()
        self._asegurar_posicion_pagina_2()

        lineas = [l.strip() for l in self.texto_ia.splitlines()]

        idx = 0
        while idx < len(lineas):
            linea = lineas[idx]
            if not linea or linea.startswith("///comentario///"):
                idx += 1
                continue

            if linea.startswith("///titulo///"):
                p = self.doc.add_paragraph(linea.replace("///titulo///", ""))
                self.aplicar_estilo(p, "titulo")
            elif linea.startswith("///subtitulo///"):
                p = self.doc.add_paragraph(linea.replace("///subtitulo///", ""))
                self.aplicar_estilo(p, "subtitulo")
            elif linea.startswith("///cuerpo///"):
                p = self.doc.add_paragraph(linea.replace("///cuerpo///", ""))
                self.aplicar_estilo(p, "cuerpo")
            elif linea.startswith("///item///"):
                p = self.doc.add_paragraph(f"• {linea.replace('///item///', '')}")
                self.aplicar_estilo(p, "lista")
            elif linea.startswith("///numerado_inicio///"):
                self.contador_num = 1
            elif linea.startswith("///numerado_item///"):
                p = self.doc.add_paragraph(f"{self.contador_num}. {linea.replace('///numerado_item///', '')}")
                self.aplicar_estilo(p, "lista")
                self.contador_num += 1
            elif linea.startswith("///anexo"):
                self.doc.add_page_break()
                titulo = "Anexo 1" if "anexo1" in linea else "Anexo 2"
                p = self.doc.add_paragraph(titulo)
                self.aplicar_estilo(p, "titulo")
            elif linea.startswith("///tabla_inicio///"):
                partes = linea.split("///")
                num_cols = int(partes[2]) if len(partes) > 2 and partes[2].strip().isdigit() else 0
                idx += 1
                filas_datos = []
                while idx < len(lineas) and not lineas[idx].startswith("///tabla_fin///"):
                    if lineas[idx].startswith("///fila///"):
                        contenido = lineas[idx].replace("///fila///", "").strip()
                        if "///celda///" in contenido:
                            celdas = [c.strip() for c in contenido.split("///celda///")]
                        else:
                            celdas = [c.strip() for c in contenido.split("///")]
                        filas_datos.append(celdas)
                    idx += 1
                if filas_datos:
                    if num_cols == 0:
                        num_cols = len(filas_datos[0])
                    tabla = self.doc.add_table(rows=len(filas_datos), cols=num_cols)
                    self._limpiar_bordes(tabla)
                    for r_idx, fila in enumerate(filas_datos):
                        for c_idx, texto in enumerate(fila):
                            if c_idx >= num_cols:
                                break
                            celda = tabla.cell(r_idx, c_idx)
                            celda.text = texto
                            p_cell = celda.paragraphs[0]
                            run = p_cell.runs[0]
                            run.font.name = 'Arial'
                            run.font.size = Pt(11)
                            if r_idx == 0:
                                run.bold = True
                                p_cell.alignment = WD_ALIGN_PARAGRAPH.CENTER
                                self._aplicar_borde_horizontal(celda)
                            if r_idx == len(filas_datos) - 1:
                                self._aplicar_borde_horizontal(celda)
            elif linea.startswith("///imagen///"):
                ruta = linea.replace("///imagen///", "").strip()
                p = self.doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                if ruta and os.path.exists(ruta):
                    p.add_run().add_picture(ruta, width=Inches(5))
                else:
                    run = p.add_run("[IMAGEN: archivo no encontrado]")
                    run.italic = True
                    run.font.name = 'Arial'
                    run.font.size = Pt(11)
            idx += 1

        self.doc.save(output_path)
        return output_path


# ----------------------------------------------------------------------
# INTERFAZ GRÁFICA (con sobrescritura automática del original)
# ----------------------------------------------------------------------
class Aplicacion:
    def __init__(self, root):
        self.root = root
        self.root.title("Formateador APA Institucional")
        self.root.geometry("850x750")
        self.root.resizable(True, True)

        self.archivo_word = tk.StringVar()

        # Frame consigna
        frame_consigna = tk.LabelFrame(root, text="1. Consignas del docente", padx=5, pady=5)
        frame_consigna.pack(fill="both", expand=False, padx=10, pady=5)
        tk.Label(frame_consigna, text="Pega aquí la(s) consigna(s) del profesor:").pack(anchor="w")
        self.texto_consigna = scrolledtext.ScrolledText(frame_consigna, height=6, width=90)
        self.texto_consigna.pack(fill="both", expand=True, padx=5, pady=5)
        btn_copiar_prompt = tk.Button(frame_consigna, text="Copiar prompt + consigna al portapapeles", command=self.copiar_prompt, bg="#2196F3", fg="white")
        btn_copiar_prompt.pack(pady=5)

        # Frame respuesta IA
        frame_ia = tk.LabelFrame(root, text="2. Respuesta de la IA (con códigos ///...///)", padx=5, pady=5)
        frame_ia.pack(fill="both", expand=True, padx=10, pady=5)
        self.texto_ia = scrolledtext.ScrolledText(frame_ia, height=12, width=90)
        self.texto_ia.pack(fill="both", expand=True, padx=5, pady=5)

        # Frame seleccionar Word original
        frame_word = tk.LabelFrame(root, text="3. Documento Word con carátula (original)", padx=5, pady=5)
        frame_word.pack(fill="x", padx=10, pady=5)
        tk.Label(frame_word, text="Archivo base:").pack(side="left", padx=5)
        tk.Entry(frame_word, textvariable=self.archivo_word, width=60).pack(side="left", padx=5)
        tk.Button(frame_word, text="Examinar...", command=self.seleccionar_archivo).pack(side="left", padx=5)

        # Botón principal
        frame_boton = tk.Frame(root)
        frame_boton.pack(pady=15)
        self.btn_generar = tk.Button(frame_boton, text="▶ PROCESAR Y SOBRESCRIBIR ORIGINAL ◀", command=self.generar,
                                     bg="#4CAF50", fg="white", font=("Arial", 12, "bold"), padx=20, pady=10)
        self.btn_generar.pack()

        # Barra de estado
        self.status = tk.Label(root, text="Listo. Pasos: 1) Pega consigna, 2) Copia prompt, 3) Pega respuesta IA, 4) Selecciona Word original, 5) Procesar (se reemplazará el original).",
                               bd=1, relief=tk.SUNKEN, anchor=tk.W, wraplength=800)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

        # Cargar última carpeta usada
        self.ultima_carpeta = cargar_ultima_carpeta()

    def seleccionar_archivo(self):
        archivo = filedialog.askopenfilename(
            title="Selecciona el documento Word con carátula",
            initialdir=self.ultima_carpeta,
            filetypes=[("Documentos Word", "*.docx"), ("Todos los archivos", "*.*")]
        )
        if archivo:
            self.archivo_word.set(archivo)
            # Guardar la carpeta para la próxima vez
            carpeta = os.path.dirname(archivo)
            guardar_ultima_carpeta(carpeta)
            self.ultima_carpeta = carpeta
            self.status.config(text=f"Archivo seleccionado: {os.path.basename(archivo)}")

    def copiar_prompt(self):
        consigna = self.texto_consigna.get("1.0", tk.END).strip()
        if not consigna:
            messagebox.showwarning("Advertencia", "No has pegado ninguna consigna.")
            return

        prompt = f"""Necesito que generes el contenido de un trabajo práctico siguiendo EXACTAMENTE las siguientes reglas:

1. NO USES NINGÚN FORMATO: ni negritas, ni cursivas, ni títulos con markdown, ni dibujes tablas con caracteres (como | o -). Tampoco uses asteriscos, guiones o numerales para listas.

2. Usa ÚNICAMENTE estos códigos especiales al inicio de cada línea (sin espacios antes):
   - ///titulo/// para el título principal.
   - ///subtitulo/// para subtítulos.
   - ///cuerpo/// para cada párrafo normal.
   - ///lista_inicio/// para comenzar una lista con viñetas.
   - ///item/// para cada elemento de la lista.
   - ///lista_fin/// para terminar la lista.
   - ///numerado_inicio/// para comenzar una lista numerada.
   - ///numerado_item/// para cada elemento numerado.
   - ///numerado_fin/// para terminar la lista numerada.
   - ///tabla_inicio/// N (donde N es el número de columnas).
   - ///fila/// contenido de una fila, con celdas separadas por ///celda/// (IMPORTANTE: usa exactamente "///celda///", no solo "///").
   - ///tabla_fin/// para cerrar la tabla.
   - ///imagen/// ruta_descripcion (si es necesario, usa un nombre de archivo como "imagen1.png").
   - ///anexo1/// o ///anexo2/// para forzar salto de página y título de anexo.
   - ///comentario/// para líneas que no deben aparecer.

3. No escribas nada fuera de estos códigos. Cada línea debe comenzar con uno de ellos o ser una línea en blanco (que se ignorará).

4. El contenido del trabajo es el siguiente (consigna del docente):

--- INICIO DE LA CONSIGNA ---
{consigna}
--- FIN DE LA CONSIGNA ---

5. Ejemplo de tabla correcta:
///tabla_inicio///3
///fila///Año///celda///Población///celda///Tasa
///fila///2020///celda///45.2///celda///2.1%
///tabla_fin///

6. NO agregues introducciones ni despedidas como "Claro, aquí tienes..." – solo el texto con los códigos.

Genera ahora el contenido."""
        pyperclip.copy(prompt)
        self.status.config(text="Prompt copiado al portapapeles. Pégalo en la IA y luego copia su respuesta aquí.")
        messagebox.showinfo("Copiado", "El prompt completo se ha copiado al portapapeles. Pégaselo a la IA y espera su respuesta.")

    def generar(self):
        # Validar archivo original
        ruta_original = self.archivo_word.get()
        if not ruta_original or not os.path.exists(ruta_original):
            messagebox.showerror("Error", "Debes seleccionar un archivo Word válido (con carátula).")
            return
        texto_ia = self.texto_ia.get("1.0", tk.END).strip()
        if not texto_ia:
            messagebox.showerror("Error", "No has pegado la respuesta de la IA.")
            return

        # Generar nombre para el archivo temporal (misma carpeta, sufijo _formateado)
        carpeta = os.path.dirname(ruta_original)
        nombre_base, ext = os.path.splitext(os.path.basename(ruta_original))
        temporal = os.path.join(carpeta, f"{nombre_base}_formateado{ext}")

        try:
            self.status.config(text="Procesando... generando archivo formateado temporal.")
            self.btn_generar.config(state=tk.DISABLED)
            self.root.update()

            formateador = FormateadorAPA(ruta_original, texto_ia)
            archivo_generado = formateador.procesar(temporal)

            # Verificar que el archivo temporal se haya creado correctamente
            if not os.path.exists(archivo_generado) or os.path.getsize(archivo_generado) == 0:
                raise Exception("El archivo temporal generado está vacío o no se pudo crear.")

            # Borrar el original
            os.remove(ruta_original)
            self.status.config(text="Original eliminado. Renombrando el nuevo archivo...")

            # Renombrar el temporal con el nombre original
            os.rename(archivo_generado, ruta_original)

            self.status.config(text=f"¡Éxito! El archivo original ha sido reemplazado por la versión formateada.")
            messagebox.showinfo("Completado", f"El documento original ha sido actualizado con el formato APA.\n\nArchivo: {ruta_original}")

        except Exception as e:
            self.status.config(text="Error durante el proceso.")
            messagebox.showerror("Error", f"Ocurrió un error:\n{str(e)}\n\nEl archivo original no ha sido modificado.")
        finally:
            self.btn_generar.config(state=tk.NORMAL)


# ----------------------------------------------------------------------
# PUNTO DE ENTRADA
# ----------------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = Aplicacion(root)
    root.mainloop()
