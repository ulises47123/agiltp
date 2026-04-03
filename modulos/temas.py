class GestorTemas:
    def __init__(self):
        # Paleta de colores pastel para la animación
        self.colores_rgb = [
            (255, 183, 178), (255, 218, 193), (226, 240, 203), 
            (181, 234, 215), (199, 206, 234)
        ]
        self.color_origen = self.colores_rgb[0]
        self.color_destino = self.colores_rgb[1]
        self.paso = 0
        self.total_pasos = 120 # Controla la velocidad de la transición (más alto = más lento)

    def animar_pastel(self):
        """Calcula el color intermedio (interpolación) para un efecto fluido"""
        r = int(self.color_origen[0] + (self.color_destino[0] - self.color_origen[0]) * (self.paso / self.total_pasos))
        g = int(self.color_origen[1] + (self.color_destino[1] - self.color_origen[1]) * (self.paso / self.total_pasos))
        b = int(self.color_origen[2] + (self.color_destino[2] - self.color_origen[2]) * (self.paso / self.total_pasos))
        
        self.paso += 1
        if self.paso > self.total_pasos:
            self.paso = 0
            self.color_origen = self.color_destino
            # Buscar el siguiente color en la lista circular
            idx = (self.colores_rgb.index(self.color_destino) + 1) % len(self.colores_rgb)
            self.color_destino = self.colores_rgb[idx]
            
        return "#%02x%02x%02x" % (r, g, b)

    def obtener_estilo(self, tema):
        """Retorna la configuración de colores según el tema seleccionado"""
        if tema == "claro":
            return {
                "bg": "#f4f4f4", 
                "fg": "#333333", 
                "panel": "white", 
                "btn_adj": "#bdc3c7"
            }
        elif tema == "oscuro":
            return {
                "bg": "#121212", 
                "fg": "#ffffff", 
                "panel": "#1e1e1e", 
                "btn_adj": "#34495e"
            }
        else: # Caso "pastel"
            return {
                "bg": "animado", # Se maneja en el bucle
                "fg": "#4d4d4d", 
                "panel": "white", 
                "btn_adj": "#f8c291"
            }
