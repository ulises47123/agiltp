import tkinter as tk
import subprocess
import sys
import os
import platform

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRINCIPAL_PATH = os.path.join(BASE_DIR, "principal.py")
APP_PATH = os.path.join(BASE_DIR, "dar formato al doxc", "app.py")
ICONO_PATH = os.path.join(BASE_DIR, "pingo.ico")   # Ajusta si tu icono tiene otro nombre
CARPETA_SALIDA = os.path.join(BASE_DIR, "salida")

def obtener_escritorio():
    """Devuelve la ruta al escritorio del usuario actual (funciona en Windows y Linux/macOS)."""
    sistema = platform.system()
    if sistema == "Windows":
        try:
            import ctypes.wintypes
            CSIDL_DESKTOP = 0x0000
            buf = ctypes.create_unicode_buffer(ctypes.wintypes.MAX_PATH)
            ctypes.windll.shell32.SHGetFolderPathW(None, CSIDL_DESKTOP, None, 0, buf)
            return buf.value
        except:
            # Fallback
            return os.path.join(os.path.expanduser("~"), "Desktop")
    else:
        # Linux / macOS
        # Primero intentar con xdg-user-dir (común en Linux)
        try:
            resultado = subprocess.run(["xdg-user-dir", "DESKTOP"], capture_output=True, text=True)
            if resultado.returncode == 0:
                ruta = resultado.stdout.strip()
                if ruta and os.path.exists(ruta):
                    return ruta
        except:
            pass
        # Posibles nombres comunes
        home = os.path.expanduser("~")
        candidatos = ["Desktop", "Escritorio", "桌面", "Desk"]
        for nombre in candidatos:
            ruta = os.path.join(home, nombre)
            if os.path.exists(ruta):
                return ruta
        # Último recurso: usar ~/Desktop
        return os.path.join(home, "Desktop")

def crear_acceso_directo_salida():
    """Crea un acceso directo (Windows .lnk) o enlace simbólico (Linux/macOS) en el escritorio apuntando a la carpeta 'salida'."""
    # Asegurar que la carpeta 'salida' existe
    if not os.path.exists(CARPETA_SALIDA):
        os.makedirs(CARPETA_SALIDA)
        print("Carpeta 'salida' creada en el directorio del programa.")

    escritorio = obtener_escritorio()
    if not escritorio or not os.path.exists(escritorio):
        # Si no existe el escritorio, no hacemos nada (no mostrar error molesto)
        return

    sistema = platform.system()
    if sistema == "Windows":
        lnk_path = os.path.join(escritorio, "salida.lnk")
        if os.path.exists(lnk_path):
            return
        ps_script = f'''
        $WScriptShell = New-Object -ComObject WScript.Shell
        $Shortcut = $WScriptShell.CreateShortcut("{lnk_path}")
        $Shortcut.TargetPath = "{CARPETA_SALIDA}"
        $Shortcut.Save()
        '''
        try:
            subprocess.run(["powershell", "-Command", ps_script], check=True, capture_output=True)
        except:
            pass
    else:
        # Linux/macOS: enlace simbólico
        symlink_path = os.path.join(escritorio, "salida")
        if os.path.islink(symlink_path) or os.path.exists(symlink_path):
            return
        try:
            os.symlink(CARPETA_SALIDA, symlink_path)
        except:
            pass

class InicioApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Inicio - Generador de Carátulas")
        self.root.geometry("550x450")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2f")

        # Intentar cargar el icono (sin mostrar error si falla)
        try:
            if os.path.exists(ICONO_PATH):
                # En Windows funciona con iconbitmap, en Linux podemos usar iconphoto con un PNG
                if platform.system() == "Windows":
                    self.root.iconbitmap(ICONO_PATH)
                else:
                    # Para Linux/macOS, necesitaríamos un PNG. Si no, simplemente ignoramos.
                    # Podemos intentar convertir el .ico a PNG si tenemos PIL, pero no es necesario.
                    pass
        except:
            pass

        # Crear acceso directo a la carpeta 'salida' (sin molestar si falla)
        crear_acceso_directo_salida()

        # Variables para la animación
        self.ancho = 40
        self.puntos_totales = self.ancho - 2
        self.paso = 0
        self.total_pasos = 30
        self.animacion_activa = True

        self.main_frame = tk.Frame(self.root, bg="#1e1e2f")
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.titulo = tk.Label(self.main_frame, text="Iniciando herramientas...",
                               font=("Courier New", 14, "bold"),
                               fg="#ffffff", bg="#1e1e2f")
        self.titulo.pack(pady=30)

        self.barra_label = tk.Label(self.main_frame, text="", font=("Courier New", 14),
                                    fg="#00ff00", bg="#1e1e2f")
        self.barra_label.pack(pady=20)

        self.porcentaje_label = tk.Label(self.main_frame, text="0%",
                                         font=("Courier New", 12),
                                         fg="#ffffff", bg="#1e1e2f")
        self.porcentaje_label.pack()

        self.animar_barra()
        self.root.after(5100, self.mostrar_bienvenida_y_botones)

    def animar_barra(self):
        if not self.animacion_activa:
            return
        progreso = self.paso / self.total_pasos
        comidos = int(progreso * self.puntos_totales)

        barra = ['[']
        barra.extend([' '] * comidos)
        barra.append('C' if self.paso % 2 == 0 else 'O')
        restantes = self.puntos_totales - comidos - 1
        barra.extend(['*'] * restantes)
        barra.append(']')

        porcentaje = int(progreso * 100)
        self.barra_label.config(text=''.join(barra))
        self.porcentaje_label.config(text=f"{porcentaje}%")

        self.paso += 1
        if self.paso <= self.total_pasos:
            self.root.after(5000 // self.total_pasos, self.animar_barra)
        else:
            self.animacion_activa = False

    def mostrar_bienvenida_y_botones(self):
        self.barra_label.pack_forget()
        self.porcentaje_label.pack_forget()
        self.titulo.config(text="¡Bienvenido a mi programa!")

        bienvenida = tk.Label(self.main_frame, text="¿Qué quieres hacer?",
                              font=("Arial", 16), fg="#ffffff", bg="#1e1e2f")
        bienvenida.pack(pady=20)

        self.btn_caratula = tk.Button(self.main_frame, text="📄 Crear una carátula",
                                      command=self.ejecutar_caratula,
                                      font=("Arial", 12), bg="#4CAF50", fg="white",
                                      padx=20, pady=10, cursor="hand2", relief=tk.RAISED)
        self.btn_caratula.pack(pady=10)

        self.btn_formato = tk.Button(self.main_frame, text="🤖 Dar formato actividad IA",
                                     command=self.ejecutar_formato,
                                     font=("Arial", 12), bg="#2196F3", fg="white",
                                     padx=20, pady=10, cursor="hand2", relief=tk.RAISED)
        self.btn_formato.pack(pady=10)

        self.tiktok_label = tk.Label(self.root, text="Visítanos en TikTok como ulises3743",
                                     font=("Arial", 9), fg="#aaa", bg="#1e1e2f")
        self.tiktok_label.place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-10)

    def ejecutar_caratula(self):
        try:
            subprocess.Popen([sys.executable, PRINCIPAL_PATH])
        except Exception as e:
            print(f"Error al ejecutar principal.py: {e}")

    def ejecutar_formato(self):
        try:
            subprocess.Popen([sys.executable, APP_PATH])
        except Exception as e:
            print(f"Error al ejecutar app.py: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = InicioApp(root)
    root.mainloop()
