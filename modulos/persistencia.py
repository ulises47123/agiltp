import os

def cargar_materias():
    materias_dict = {}
    if not os.path.exists("materias.txt"):
        with open("materias.txt", "w", encoding="utf-8") as f:
            f.write("EDI:David Roberto\n")
    with open("materias.txt", "r", encoding="utf-8") as f:
        for linea in f:
            if ":" in linea:
                m, d = linea.strip().split(":")
                materias_dict[m.strip()] = d.strip()
    return materias_dict

def guardar_materias(materias_dict):
    with open("materias.txt", "w", encoding="utf-8") as f:
        for m, d in materias_dict.items():
            f.write(f"{m}:{d}\n")

def cargar_config():
    # Defecto por si el archivo no existe
    defecto = ("claro", "INSTITUTO DE EDUCACIÓN SUPERIOR N° 5\n“JOSÉ EUGENIO TELLO”", "assets/icono.png")
    if not os.path.exists("config.txt"):
        return defecto
    try:
        with open("config.txt", "r", encoding="utf-8") as f:
            datos = f.read().split("|")
            if len(datos) == 3: return datos[0], datos[1], datos[2]
    except: pass
    return defecto

def guardar_config(tema, nombre, logo):
    with open("config.txt", "w", encoding="utf-8") as f:
        f.write(f"{tema}|{nombre}|{logo}")
