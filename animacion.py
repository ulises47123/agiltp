import time
import sys

# Duración: 5 segundos
duracion = 5.0
pasos = 30                     # cuadros por segundo
pausa = duracion / pasos

# Configuración de la línea
ancho = 20                     # caracteres totales dentro de [ ... ]
puntos_totales = ancho - 2     # espacio para asteriscos (sin contar los corchetes)

for i in range(pasos + 1):
    progreso = i / pasos
    comidos = int(progreso * puntos_totales)

    # Construcción de la barra
    barra = ['[']
    # Espacios por los puntos ya comidos
    barra.extend([' '] * comidos)
    # Pac‑man (alterna boca abierta/cerrada)
    barra.append('C' if i % 2 == 0 else 'O')
    # Asteriscos restantes
    restantes = puntos_totales - comidos - 1
    barra.extend(['*'] * restantes)
    barra.append(']')

    # Porcentaje opcional (lo puedes quitar si molesta)
    porcentaje = int(progreso * 100)
    sys.stdout.write('\r' + ''.join(barra) + f' {porcentaje}%')
    sys.stdout.flush()
    time.sleep(pausa)

print()   # salto de línea final
