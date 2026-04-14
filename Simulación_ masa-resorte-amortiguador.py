import pygame
import matplotlib.pyplot as plt
import matplotlib.backends.backend_agg as agg
import numpy as np

pygame.init()

#creamos el tamaño de la ventana
info = pygame.display.Info()
print("Tamaño de la pantalla:", info.current_w, "x", info.current_h)
width, height = 1000, 600

#creamos la ventana
ventana = pygame.display.set_mode((width, height))
pygame.display.set_caption("Simulación de masa-resorte")

#Definimos colores
blanco, gris, azul, verde, negro = (255, 255, 255), (128, 128, 128), (0, 0, 255), (0, 255, 0), (0, 0, 0)

#Definimos las propiedades de los cuadritos
mass_size, magnet_size = 30, 40
velocidad = 0.2

#Definimos las propiedades de los cuadritos verdes (imanes)
x_left, x_right = 200, 800
magnet_x, magnet_y = width // 2, height // 2



# ================= PARÁMETROS FÍSICOS =================
m = 4e-4          # Masa del imán [kg]
k = 306.189       # Constante del resorte [N/m]
v = 0.0           # Velocidad inicial [m/s]

# Coeficiente de amortiguamiento [kg/s]
# Ajustar según el tipo de amortiguamiento:
# c = 0                      -> Subamortiguado
# c = 2*np.sqrt(m*k)         -> Críticamente amortiguado
# c > 2*np.sqrt(m*k)         -> Sobreamortiguado
c = 0.0
# =====================================================

def tipo_amortiguamiento(m, c, k):
    c_critico = 2*np.sqrt(m*k)
    if np.isclose(c, c_critico):
        return "Críticamente amortiguado"
    elif c > c_critico:
        return "Sobreamortiguado"
    elif c == 0:
        return "Sin amortiguamiento"
    else:
        return "Subamortiguado"
    
tipo = tipo_amortiguamiento(m, c, k)
print(f"Tipo de sistema: {tipo}")

datos_t = []
datos_x = []
tiempo = 0.0
dt = 0.00005
step_counter = 0 #contador para almacenar datos cada cierto número de pasos y evitar saturar la memoria

#Posición inicial del cuadrito azul (masa)
x_center = (x_left + x_right) // 2
x, y = x_center, magnet_y + (magnet_size//8)

x_limites = x - mass_size // 2

dragging = False

#Definimos los límites correctos
LEFT_LIMIT  = x_left + magnet_size
RIGHT_LIMIT = x_right - mass_size


PIXELS_PER_METER = 100000  # 100 píxeles = 1 metro

#Bucle principal del juego
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        #Detectar el click presionado sobre el cubito azul (masa)
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = event.pos
            if (x - mass_size // 2 <= mouse_x <= x + mass_size // 2) and (y <= mouse_y <= y + mass_size): 
                dragging = True
    
        #Soltar el cubito azul (masa) al soltar el click
        if event.type == pygame.MOUSEBUTTONUP:
            dragging = False

        #Mover el cubito azul (masa) mientras se arrastra solo en el eje horizontal
        if event.type == pygame.MOUSEMOTION and dragging:
            mouse_x, _ = event.pos #ignorar la coordenada y para mantener el movimiento horizontal
            x = mouse_x - mass_size // 2 #centrar el cubito azul en el cursor
            x_limites = x - mass_size // 2 
            v = 0 
            if x < LEFT_LIMIT: #limitar el movimiento a la izquierda
                x = LEFT_LIMIT
                v = 0
            if x > RIGHT_LIMIT: #limitar el movimiento a la derecha
                x = RIGHT_LIMIT
                v = 0
    
    #movimiento oscilatorio si se suelta el mouse
    if not dragging:
        displacement_px = x - x_center
        displacement_m = displacement_px / PIXELS_PER_METER

        F = -k * displacement_m - c * v
        acceleration = F / m

        v += acceleration * dt                  # m/s
        x += (v * dt) * PIXELS_PER_METER        # convertir a píxeles

        tiempo += dt
        datos_t.append(tiempo)
        datos_x.append(displacement_m)


        #limitar la física del sistema para evitar que la masa se salga de los imanes
        if x < LEFT_LIMIT:
            x = LEFT_LIMIT
            v = 0

        if x > RIGHT_LIMIT:
            x = RIGHT_LIMIT
            v = 0

    #Rellenar la ventana con el color blanco
    ventana.fill(blanco)

    #Dibujar el cuadrito azul (masa)
    pygame.draw.rect(ventana, azul, (x, y, mass_size, mass_size))

    #Dibujar los cuadritos verdes (imanes)
    pygame.draw.rect(ventana, verde, (x_left, magnet_y, magnet_size, magnet_size))
    pygame.draw.rect(ventana, verde, (x_right, magnet_y, magnet_size, magnet_size))

    #Dibujar un recuadro informativo con los parámetros físicos del sistema
    pygame.font.init()
    font = pygame.font.SysFont('Arial', 18, bold = False)
    bold_font = pygame.font.SysFont('Arial', 18, bold = True)
    info_rect = pygame.Rect(20, 20, 350, 150)
    pygame.draw.rect(ventana, gris, info_rect)
    pygame.draw.rect(ventana, negro, info_rect, 2) #borde azul para resaltar el recuadro
    displacement_px = x - x_center
    displacement_m = displacement_px / PIXELS_PER_METER

    #Definiendo coordenadas base para el label y el valor y evitar superposición
    x_label, x_valor = 30, 220

    #Definiendo label y valores para cada valor, para que aparezcan en negrilla el valor
    label_k = font.render("Constante de resorte (k):", True, blanco)
    valor_k = bold_font.render(f"{k} N/m", True, blanco)

    label_m = font.render("Masa (m):", True, blanco)
    valor_m = bold_font.render(f"{m} kg", True, blanco)

    label_c = font.render("Coeficiente de fricción (c):", True, blanco)
    valor_c = bold_font.render(f"{c} kg/s", True, blanco)

    label_desplazamiento = font.render("Desplazamiento:", True, blanco)
    valor_desplazamiento = bold_font.render(f"{displacement_m * 1000:.3f} mm", True, blanco)

    label_velocidad = font.render("Velocidad:", True, blanco)
    valor_velocidad = bold_font.render(f"{v * 1000:.3f} mm/s", True, blanco)

    label_aceleracion = font.render("Aceleración:", True, blanco)
    valor_aceleracion = bold_font.render(f"{acceleration * 1000:.3f} mm/s²", True, blanco)


    #Dibujar en dos columnas el label y el valor para cada parámetro
    ventana.blit(label_k, (x_label, 30)); ventana.blit(valor_k, (x_valor, 30))

    ventana.blit(label_m, (x_label, 50)); ventana.blit(valor_m, (x_valor, 50))

    ventana.blit(label_c, (x_label, 70)); ventana.blit(valor_c, (x_valor, 70))

    ventana.blit(label_desplazamiento, (x_label, 90)); ventana.blit(valor_desplazamiento, (x_valor, 90))

    ventana.blit(label_velocidad, (x_label, 110)); ventana.blit(valor_velocidad, (x_valor, 110))

    ventana.blit(label_aceleracion, (x_label, 130)); ventana.blit(valor_aceleracion, (x_valor, 130))

    #Dibujar la línea vertical guía
    for y_line in range(0, height, 20): #cada 20 pixeles
        pygame.draw.line(ventana, gris, (x_center + mass_size // 2, y_line), (x_center + mass_size // 2, y_line + 10))
    
    #Dibujar la línea horizontal guía
    for x_line in range(0, width, 20): #cada 20 pixeles
        pygame.draw.line(ventana, gris, (x_line, magnet_y + magnet_size // 2), (x_line + 10, magnet_y + magnet_size // 2))

    #Dibujar un título para la simulación
    title_font = pygame.font.SysFont('Arial', 24, bold = True)
    title = title_font.render("Simulación de sistema masa-resorte-amortiguador", True, negro)
    ventana.blit(title, (x_center - title.get_width() // 2, height - title.get_height() - 150))

    #Dibujar un subtítulo para indicar que se puede arrastrar la masa con el mouse
    subtitle_font = pygame.font.SysFont('Arial', 18, bold = False)
    subtitle = subtitle_font.render("<--Arrastra la masa lateralmente con el mouse-->", True, negro)
    ventana.blit(subtitle, (x_center - subtitle.get_width() // 2, height - title.get_height() - 120))
    
    #Dibujar autor
    subtitle_font = pygame.font.SysFont('Arial', 12, bold = False)
    subtitle = subtitle_font.render("Realizado por Andrés Mejía Caro.", True, negro)
    ventana.blit(subtitle, (x_center - subtitle.get_width() // 2, height - title.get_height() - 90))

    #Dibujar una línea guia del centro de la masa para visualizar mejor el desplazamiento
    for m_line in range(0, height, 20): #cada 20 pixeles desde -200 hasta 200
        pygame.draw.line(ventana, gris, (x + mass_size // 2, m_line), (x + mass_size // 2, m_line + 10))

    #Dibujamos la gráfica de desplazamiento a lo largo del tiempo para visualizar el comportamiento del sistema
    #max_points = 500
    #if len(datos_t) > max_points:
        #datos_t = datos_t[-max_points:]
        #datos_x = datos_x[-max_points:]
    #fig = plt.figure(figsize=(3, 2))
    #ax = fig.add_subplot(111)
    #ax.plot(datos_t, datos_x)
    #ax.set_xlabel('Tiempo (s)')
    #ax.set_ylabel('Desplazamiento (m)')
    #ax.set_title('Comportamiento del Sistema Masa-Resorte-Amortiguador')
    #canvas = agg.FigureCanvasAgg(fig)
    #canvas.draw()
    #renderer = canvas.get_renderer()
    #raw_data = renderer.buffer_rgba()
    #size = canvas.get_width_height()
    #surf = pygame.image.frombuffer(raw_data, size, "RGBA")
    #ventana.blit(surf, (width - size[0] - 20, 20)) #posicionar la gráfica en la esquina superior derecha con un margen de 20 pixeles
    #plt.close(fig)


    # Dibujar gráfica pequeña en esquina superior derecha
    max_points = 300
    if len(datos_t) > max_points:
        datos_t = datos_t[-max_points:]
        datos_x = datos_x[-max_points:]

    graph_width = 250

    escala_t = graph_width / max_points
    offset_x = width - 300
    offset_y = 150

    puntos = []
    for i in range(len(datos_t)):
        px = offset_x + i * escala_t   # índice en lugar de tiempo
        desplazamiento_mm = datos_x[i] * 1000  # convertir a mm para la gráfica
        py = offset_y - (desplazamiento_mm) * 25
        puntos.append((px, py))

    if len(puntos) > 1:
        pygame.draw.lines(ventana, azul, False, puntos, 2)
    
    # Dibujar título de la gráfica
    title_font = pygame.font.SysFont('Arial', 16, bold=True)
    title_text = title_font.render("Comportamiento del sistema tipo osciloscopio", True, negro)
    ventana.blit(title_text, (offset_x - 20, offset_y - 100))  # posición encima de la curva

    # Actualizar la pantalla
    pygame.display.update()

# Salir de Pygame al terminar el bucle
pygame.quit()




