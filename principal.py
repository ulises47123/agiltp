import tkinter as tk
from tkinter import ttk, messagebox
import threading
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "modulos"))

from gestor_docx import generar_word
from persistencia import cargar_materias, guardar_materias, cargar_config, guardar_config
from temas import GestorTemas

def corregir_nombre(texto: str) -> str:
    return " ".join(palabra.capitalize() for palabra in texto.split())

class AppCaratula:
    def __init__(self, root):
        self.root = root
        self.root.title("Generador de Carátulas - I.E.S. N° 5")
        self.root.geometry("680x700")
        self.root.resizable(False, False)
        self.root.configure(bg="#eef2f6")  # color de fondo general estilo HTML

        # Cargar datos
        self.tema_actual, self.nombre_institucion, self.ruta_logo = cargar_config()
        self.materias_dict = cargar_materias()
        self.materias_lista = list(self.materias_dict.keys())

        self.gestor_temas = GestorTemas()
        self._after_id = None

        # Variables para control de animación pastel
        self.animacion_activa = False

        # Crear la interfaz con estilo moderno
        self.crear_widgets()

        # Aplicar tema guardado
        self.cambiar_tema(self.tema_actual)

    def crear_widgets(self):
        # Contenedor principal (tarjeta blanca)
        self.card_frame = tk.Frame(self.root, bg="#ffffff", highlightthickness=0)
        self.card_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # --- HEADER (similar al HTML) ---
        header_frame = tk.Frame(self.card_frame, bg="#ffffff")
        header_frame.pack(fill=tk.X, pady=(10, 0))
        tk.Label(header_frame, text="Generador de Carátulas", font=("Segoe UI", 18, "bold"),
                 bg="#ffffff", fg="#2c3e50").pack()
        tk.Label(header_frame, text="I.E.S. N° 5 - Herramienta Administrativa",
                 font=("Segoe UI", 10), bg="#ffffff", fg="#7f8c8d").pack(pady=(2, 15))

        # Separador sutil
        tk.Frame(self.card_frame, height=1, bg="#cfd9df").pack(fill=tk.X, padx=5)

        # --- CONTENIDO PRINCIPAL (similar a .content) ---
        content_frame = tk.Frame(self.card_frame, bg="#ffffff")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # 1. Materia (con combobox y botones)
        # Etiqueta
        tk.Label(content_frame, text="Materia", font=("Segoe UI", 10, "bold"),
                 bg="#ffffff", fg="#2c3e50", anchor="w").pack(fill=tk.X, pady=(0, 5))
        # Combobox (usamos ttk para mejor estilo)
        self.combo_materia = ttk.Combobox(content_frame, values=self.materias_lista,
                                          state="readonly", font=("Segoe UI", 10))
        self.combo_materia.pack(fill=tk.X, pady=(0, 10))
        if self.materias_lista:
            self.combo_materia.current(0)

        # Botones agregar/eliminar (alineados horizontalmente)
        btn_frame = tk.Frame(content_frame, bg="#ffffff")
        btn_frame.pack(fill=tk.X, pady=(0, 15))
        self.btn_agregar = tk.Button(btn_frame, text="+ Agregar Materia", command=self.agregar_materia,
                                     bg="#f1f5f9", fg="#1e88e5", font=("Segoe UI", 9, "bold"),
                                     relief=tk.FLAT, padx=10, pady=5, cursor="hand2")
        self.btn_agregar.pack(side=tk.LEFT, padx=(0, 10))
        self.btn_eliminar = tk.Button(btn_frame, text="- Eliminar Materia", command=self.eliminar_materia,
                                      bg="#fef2f2", fg="#e53935", font=("Segoe UI", 9, "bold"),
                                      relief=tk.FLAT, padx=10, pady=5, cursor="hand2")
        self.btn_eliminar.pack(side=tk.LEFT)

        # 2. Tema del trabajo
        tk.Label(content_frame, text="Tema del Trabajo", font=("Segoe UI", 10, "bold"),
                 bg="#ffffff", fg="#2c3e50", anchor="w").pack(fill=tk.X, pady=(0, 5))
        self.entry_tema = tk.Entry(content_frame, font=("Segoe UI", 10), relief=tk.SOLID,
                                   bd=1, highlightthickness=0)
        self.entry_tema.pack(fill=tk.X, pady=(0, 15))
        self.entry_tema.configure(bg="#f7f9fa", fg="#2c3e50")

        # 3. Alumnos
        tk.Label(content_frame, text="Alumnos", font=("Segoe UI", 10, "bold"),
                 bg="#ffffff", fg="#2c3e50", anchor="w").pack(fill=tk.X, pady=(0, 5))
        alumnos_sub = tk.Frame(content_frame, bg="#ffffff")
        alumnos_sub.pack(fill=tk.X)
        self.text_alumnos = tk.Text(alumnos_sub, height=4, font=("Segoe UI", 10),
                                    relief=tk.SOLID, bd=1, wrap=tk.WORD)
        self.text_alumnos.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.text_alumnos.configure(bg="#f7f9fa", fg="#2c3e50")
        tk.Label(alumnos_sub, text="(Separados por coma)", font=("Segoe UI", 8),
                 bg="#ffffff", fg="#7f8c8d").pack(side=tk.RIGHT, padx=(5,0))
        # Espaciado después
        tk.Frame(content_frame, height=10, bg="#ffffff").pack()

        # 4. Tarjeta de configuración institucional (estilo .institutional-card)
        inst_card = tk.Frame(content_frame, bg="#f8fafc", relief=tk.FLAT, bd=1,
                             highlightbackground="#cfd9df", highlightthickness=1)
        inst_card.pack(fill=tk.X, pady=(10, 15))
        # Header de la tarjeta
        inst_header = tk.Frame(inst_card, bg="#f8fafc")
        inst_header.pack(fill=tk.X, padx=15, pady=(10,5))
        tk.Label(inst_header, text="Configuración Institucional", font=("Segoe UI", 10, "bold"),
                 bg="#f8fafc", fg="#2c3e50").pack(side=tk.LEFT)
        self.btn_config = tk.Button(inst_header, text="Configurar", command=self.configurar_institucion,
                                    bg="#ffffff", fg="#2c3e50", font=("Segoe UI", 8),
                                    relief=tk.FLAT, bd=1, padx=8, pady=2, cursor="hand2")
        self.btn_config.pack(side=tk.RIGHT)

        # Datos de institución
        info_frame = tk.Frame(inst_card, bg="#f8fafc")
        info_frame.pack(fill=tk.X, padx=15, pady=(0,10))
        self.lbl_institucion = tk.Label(info_frame, text=f"Institución: {self.nombre_institucion}",
                                        font=("Segoe UI", 9), bg="#f8fafc", fg="#5a6c7e", anchor="w")
        self.lbl_institucion.pack(fill=tk.X)
        self.lbl_logo = tk.Label(info_frame, text=f"Logo: {self.ruta_logo}",
                                 font=("Segoe UI", 9), bg="#f8fafc", fg="#5a6c7e", anchor="w")
        self.lbl_logo.pack(fill=tk.X)

        # 5. Selector de tema visual (alineado a la derecha)
        theme_frame = tk.Frame(content_frame, bg="#ffffff")
        theme_frame.pack(fill=tk.X, pady=(5, 10))
        tk.Label(theme_frame, text="Tema de la ventana:", font=("Segoe UI", 9),
                 bg="#ffffff", fg="#2c3e50").pack(side=tk.LEFT)
        self.combo_temas = ttk.Combobox(theme_frame, values=["claro", "oscuro", "pastel"],
                                        state="readonly", width=12)
        self.combo_temas.current(["claro", "oscuro", "pastel"].index(self.tema_actual))
        self.combo_temas.bind("<<ComboboxSelected>>", lambda e: self.cambiar_tema(self.combo_temas.get()))
        self.combo_temas.pack(side=tk.LEFT, padx=(10, 0))

        # 6. Botón principal "Generar Carátula"
        self.btn_generar = tk.Button(content_frame, text="Generar Carátula", command=self.generar,
                                     bg="#4CAF50", fg="white", font=("Segoe UI", 12, "bold"),
                                     relief=tk.FLAT, padx=20, pady=12, cursor="hand2")
        self.btn_generar.pack(fill=tk.X, pady=(10, 0))

        # --- BARRA DE ESTADO (similar al footer HTML) ---
        status_frame = tk.Frame(self.card_frame, bg="#f1f5f9", height=40)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        self.status_indicator = tk.Label(status_frame, text="●", font=("Segoe UI", 10),
                                         bg="#f1f5f9", fg="#4CAF50")
        self.status_indicator.pack(side=tk.LEFT, padx=(15, 5))
        self.status_label = tk.Label(status_frame, text="Listo para generar", font=("Segoe UI", 9),
                                     bg="#f1f5f9", fg="#5a6c7e")
        self.status_label.pack(side=tk.LEFT)

    def cambiar_tema(self, tema):
        self.tema_actual = tema
        estilo = self.gestor_temas.obtener_estilo(tema)
        guardar_config(tema, self.nombre_institucion, self.ruta_logo)

        # Cancelar animación anterior si existe
        if self._after_id:
            self.root.after_cancel(self._after_id)
            self._after_id = None

        if estilo["bg"] == "animado":
            # Animación pastel
            def animar():
                nuevo_color = self.gestor_temas.animar_pastel()
                self.root.configure(bg=nuevo_color)
                self.card_frame.configure(bg=nuevo_color)
                # Actualizar fondos de todos los frames internos que sean blancos originalmente
                for child in self.card_frame.winfo_children():
                    if isinstance(child, tk.Frame):
                        child.configure(bg=nuevo_color)
                        for sub in child.winfo_children():
                            if isinstance(sub, tk.Frame):
                                sub.configure(bg=nuevo_color)
                            elif isinstance(sub, tk.Label):
                                sub.configure(bg=nuevo_color)
                            elif isinstance(sub, tk.Button):
                                # Mantener colores de botones pero cambiar fondo si es necesario
                                if sub not in (self.btn_generar, self.btn_agregar, self.btn_eliminar, self.btn_config):
                                    sub.configure(bg=nuevo_color)
                self._after_id = self.root.after(50, animar)
            self._after_id = self.root.after(50, animar)
        else:
            # Temas estáticos claro/oscuro
            bg = estilo["bg"]
            fg = estilo["fg"]
            panel_bg = estilo["panel"] if "panel" in estilo else bg
            btn_bg = estilo.get("btn_adj", "#bdc3c7")
            # Colores específicos para los diferentes elementos
            self.root.configure(bg=bg)
            self.card_frame.configure(bg=panel_bg)
            # Recorrer y aplicar colores
            def apply_colors(widget):
                try:
                    if isinstance(widget, tk.Frame):
                        widget.configure(bg=panel_bg)
                    elif isinstance(widget, tk.Label):
                        widget.configure(bg=panel_bg, fg=fg)
                    elif isinstance(widget, tk.Button):
                        if widget == self.btn_generar:
                            widget.configure(bg="#4CAF50", fg="white")
                        elif widget in (self.btn_agregar, self.btn_eliminar, self.btn_config):
                            # Mantener sus colores originales (no sobreescribir)
                            pass
                        else:
                            widget.configure(bg=btn_bg, fg=fg)
                    elif isinstance(widget, ttk.Combobox):
                        # No se puede cambiar fondo fácilmente, se deja
                        pass
                    for child in widget.winfo_children():
                        apply_colors(child)
                except:
                    pass
            apply_colors(self.card_frame)
            # Actualizar barra de estado
            self.status_indicator.configure(bg=panel_bg, fg="#4CAF50")
            self.status_label.configure(bg=panel_bg, fg=fg)

    def agregar_materia(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Nueva Materia")
        ventana.geometry("320x180")
        ventana.transient(self.root)
        ventana.grab_set()
        ventana.configure(bg="#ffffff")

        tk.Label(ventana, text="Nombre de la materia:", bg="#ffffff", font=("Segoe UI", 10)).pack(pady=(15,5))
        entry_materia = tk.Entry(ventana, width=30, font=("Segoe UI", 10))
        entry_materia.pack()
        tk.Label(ventana, text="Nombre del docente:", bg="#ffffff", font=("Segoe UI", 10)).pack(pady=(10,5))
        entry_docente = tk.Entry(ventana, width=30, font=("Segoe UI", 10))
        entry_docente.pack()

        def guardar():
            materia = entry_materia.get().strip()
            docente = entry_docente.get().strip()
            if not materia or not docente:
                messagebox.showwarning("Datos incompletos", "Complete ambos campos")
                return
            if materia in self.materias_dict:
                messagebox.showwarning("Ya existe", "Esa materia ya está registrada")
                return
            self.materias_dict[materia] = docente
            guardar_materias(self.materias_dict)
            self.materias_lista = list(self.materias_dict.keys())
            self.combo_materia['values'] = self.materias_lista
            self.combo_materia.set(materia)
            ventana.destroy()
            messagebox.showinfo("Éxito", f"Materia '{materia}' agregada")

        tk.Button(ventana, text="Guardar", command=guardar, bg="#4CAF50", fg="white",
                  font=("Segoe UI", 9), relief=tk.FLAT, padx=10).pack(pady=15)

    def eliminar_materia(self):
        materia_actual = self.combo_materia.get()
        if not materia_actual:
            messagebox.showwarning("Sin selección", "No hay ninguna materia seleccionada")
            return
        if not messagebox.askyesno("Confirmar eliminación", f"¿Eliminar la materia '{materia_actual}'?"):
            return
        del self.materias_dict[materia_actual]
        guardar_materias(self.materias_dict)
        self.materias_lista = list(self.materias_dict.keys())
        self.combo_materia['values'] = self.materias_lista
        if self.materias_lista:
            self.combo_materia.current(0)
        else:
            self.combo_materia.set('')
        messagebox.showinfo("Eliminado", f"Materia '{materia_actual}' eliminada")

    def configurar_institucion(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Configuración Institucional")
        ventana.geometry("450x220")
        ventana.transient(self.root)
        ventana.grab_set()
        ventana.configure(bg="#ffffff")

        tk.Label(ventana, text="Nombre de la Institución:", bg="#ffffff", font=("Segoe UI", 10)).pack(pady=(15,5))
        entry_nombre = tk.Entry(ventana, width=50, font=("Segoe UI", 10))
        entry_nombre.insert(0, self.nombre_institucion)
        entry_nombre.pack()

        tk.Label(ventana, text="Ruta del logo (archivo .png):", bg="#ffffff", font=("Segoe UI", 10)).pack(pady=(10,5))
        entry_logo = tk.Entry(ventana, width=50, font=("Segoe UI", 10))
        entry_logo.insert(0, self.ruta_logo)
        entry_logo.pack()

        def guardar():
            nuevo_nombre = entry_nombre.get().strip()
            nueva_ruta = entry_logo.get().strip()
            if not nuevo_nombre:
                messagebox.showwarning("Error", "El nombre no puede estar vacío")
                return
            self.nombre_institucion = nuevo_nombre
            self.ruta_logo = nueva_ruta
            guardar_config(self.tema_actual, nuevo_nombre, nueva_ruta)
            self.lbl_institucion.config(text=f"Institución: {nuevo_nombre}")
            self.lbl_logo.config(text=f"Logo: {nueva_ruta}")
            ventana.destroy()
            messagebox.showinfo("Éxito", "Configuración guardada")

        tk.Button(ventana, text="Guardar", command=guardar, bg="#4CAF50", fg="white",
                  font=("Segoe UI", 9), relief=tk.FLAT, padx=10).pack(pady=15)

    def generar(self):
        materia = self.combo_materia.get()
        if not materia:
            messagebox.showerror("Error", "Seleccione una materia")
            return
        docente = self.materias_dict[materia]
        tema = self.entry_tema.get().strip()
        if not tema:
            messagebox.showerror("Error", "Ingrese el tema del trabajo")
            return
        alumnos_raw = self.text_alumnos.get("1.0", tk.END).strip()
        if not alumnos_raw:
            messagebox.showerror("Error", "Ingrese al menos un alumno")
            return

        tema_corr = corregir_nombre(tema)
        alumnos_corr = ", ".join(corregir_nombre(a.strip()) for a in alumnos_raw.split(",") if a.strip())

        self.btn_generar.config(state=tk.DISABLED, text="Generando...")
        self.status_label.config(text="Generando carátula...")
        self.status_indicator.config(fg="#f39c12")

        def tarea():
            try:
                archivo = generar_word(
                    materia=materia,
                    docente=docente,
                    tema_raw=tema_corr,
                    alumnos_raw=alumnos_corr,
                    nombre_inst=self.nombre_institucion,
                    ruta_logo=self.ruta_logo
                )
                self.root.after(0, lambda: self.generacion_exitosa(archivo))
            except Exception as e:
                self.root.after(0, lambda: self.generacion_fallida(str(e)))

        threading.Thread(target=tarea, daemon=True).start()

    def generacion_exitosa(self, archivo):
        self.btn_generar.config(state=tk.NORMAL, text="Generar Carátula")
        self.status_label.config(text="Listo")
        self.status_indicator.config(fg="#4CAF50")
        messagebox.showinfo("Éxito", f"Carátula generada correctamente:\n{archivo}")

    def generacion_fallida(self, error):
        self.btn_generar.config(state=tk.NORMAL, text="Generar Carátula")
        self.status_label.config(text="Error")
        self.status_indicator.config(fg="#e53935")
        messagebox.showerror("Error", f"No se pudo generar la carátula:\n{error}")

if __name__ == "__main__":
    root = tk.Tk()
    app = AppCaratula(root)
    root.mainloop()
