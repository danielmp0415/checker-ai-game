import pygame

# Nombre del juego (titulo de la ventana, menu y panel)
TITULO = "Checker AI Game"

# Dimensiones del tablero
ANCHO = 800
ALTO = 800
FILAS = 8
COLUMNAS = 8
TAMANO_CASILLA = ANCHO // COLUMNAS

# Colores
NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)
ROJO = (255, 0, 0)          # Fichas del jugador humano
AZUL = (0, 0, 255)          # Fichas de la IA
VERDE = (0, 255, 0)         # Movimientos posibles
GRIS = (128, 128, 128)      # Borde de las fichas
AMARILLO = (255, 255, 0)    # Capturas obligatorias y texto de ganador
CIAN = (0, 220, 255)        # Ultima jugada de la IA
MARRON_CLARO = (240, 217, 181)
MARRON_OSCURO = (181, 136, 99)

# Corona que se dibuja sobre las reinas (dibujada con codigo, sin imagenes)
TAMANO_CORONA = (46, 34)
ORO = (242, 190, 46)
ORO_CLARO = (255, 228, 120)
ORO_OSCURO = (122, 78, 8)
PERLA = (255, 246, 222)
RUBI = (200, 28, 48)


def dibujar_corona(ancho, alto):
    """Dibuja una corona de oro con fondo transparente.

    Se dibuja 6 veces mas grande y se reduce al final: asi los bordes quedan suaves.
    """
    factor = 6
    w, h = ancho * factor, alto * factor
    lienzo = pygame.Surface((w, h), pygame.SRCALPHA)

    def p(x, y):  # Coordenadas relativas (0..1) a pixeles
        return round(x * w), round(y * h)

    borde = max(1, round(0.035 * h))
    puntas = [(0.10, 0.30), (0.50, 0.16), (0.90, 0.30)]
    cuerpo = [p(0.17, 0.74), p(*puntas[0]), p(0.33, 0.54), p(*puntas[1]),
              p(0.67, 0.54), p(*puntas[2]), p(0.83, 0.74)]

    # Cuerpo con picos
    pygame.draw.polygon(lienzo, ORO, cuerpo)
    pygame.draw.polygon(lienzo, ORO_OSCURO, cuerpo, borde)
    # Brillo en el centro del pico mayor
    pygame.draw.polygon(lienzo, ORO_CLARO, [p(0.50, 0.30), p(0.44, 0.58), p(0.50, 0.66), p(0.56, 0.58)])

    # Banda inferior
    banda = pygame.Rect(p(0.14, 0.68), (round(0.72 * w), round(0.22 * h)))
    pygame.draw.rect(lienzo, ORO, banda, border_radius=round(0.05 * h))
    pygame.draw.rect(lienzo, ORO_OSCURO, banda, borde, border_radius=round(0.05 * h))
    pygame.draw.line(lienzo, ORO_CLARO, (banda.x + 3 * borde, banda.y + 2 * borde),
                     (banda.right - 3 * borde, banda.y + 2 * borde), borde)

    # Rubi en el centro de la banda y perlas en las puntas
    cx, cy = banda.center
    r = round(0.08 * h)
    rombo = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    pygame.draw.polygon(lienzo, RUBI, rombo)
    pygame.draw.polygon(lienzo, ORO_OSCURO, rombo, borde)
    for x, y in puntas:
        radio = round(0.085 * h)
        pygame.draw.circle(lienzo, PERLA, p(x, y), radio)
        pygame.draw.circle(lienzo, ORO_OSCURO, p(x, y), radio, borde)

    return pygame.transform.smoothscale(lienzo, (ancho, alto))


CORONA = dibujar_corona(*TAMANO_CORONA)
