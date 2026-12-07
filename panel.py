"""Panel lateral: decoracion e informacion de la partida."""
import pygame
from constantes import ROJO, AZUL, AMARILLO, GRIS, MARRON_CLARO, MARRON_OSCURO, TITULO, dibujar_corona

# Paleta del panel (madera oscura, a juego con el tablero)
FONDO_ARRIBA = (56, 37, 24)
FONDO_ABAJO = (28, 18, 11)
TARJETA = (68, 45, 29)
BORDE_TARJETA = (108, 77, 52)
TEXTO = MARRON_CLARO
TEXTO_APAGADO = (178, 148, 114)
SOMBRA = (16, 10, 6)

MARGEN = 28
ANCHO_CONTENIDO_MAXIMO = 470
ESPACIO = 14

_fuentes = {}
_degradados = {}
_iconos = {}


def _fuente(tamano):
    fuente = _fuentes.get(tamano)
    if fuente is not None:
        try:
            fuente.size("")
        except pygame.error:
            # pygame se cerro y se volvio a abrir: las fuentes guardadas ya no valen
            _fuentes.clear()
            fuente = None
    if fuente is None:
        fuente = _fuentes[tamano] = pygame.font.Font(None, tamano)
    return fuente


def _texto(lienzo, texto, tamano, color, **posicion):
    superficie = _fuente(tamano).render(texto, True, color)
    rect = superficie.get_rect(**posicion)
    lienzo.blit(superficie, rect)
    return rect


def _corona_pequena():
    if "corona" not in _iconos:
        _iconos["corona"] = dibujar_corona(24, 18)
    return _iconos["corona"]


def _formatear_tiempo(ms):
    segundos = ms // 1000
    horas, segundos = divmod(segundos, 3600)
    minutos, segundos = divmod(segundos, 60)
    return f"{horas}:{minutos:02d}:{segundos:02d}" if horas else f"{minutos:02d}:{segundos:02d}"


def dibujar_fondo(lienzo, rect, con_titulo=True):
    """Fondo decorado del panel: degradado de madera, separacion con el tablero, titulo y franja de damero."""
    if rect.size not in _degradados:
        degradado = pygame.Surface(rect.size)
        for y in range(rect.height):
            t = y / max(1, rect.height - 1)
            color = [round(a + (b - a) * t) for a, b in zip(FONDO_ARRIBA, FONDO_ABAJO)]
            pygame.draw.line(degradado, color, (0, y), (rect.width, y))
        _degradados.clear()  # Solo se guarda el tamano actual
        _degradados[rect.size] = degradado
    lienzo.blit(_degradados[rect.size], rect)

    # Separacion con el tablero: sombra y filo claro
    pygame.draw.rect(lienzo, SOMBRA, (rect.x, rect.y, 8, rect.height))
    pygame.draw.line(lienzo, BORDE_TARJETA, (rect.x + 8, rect.y), (rect.x + 8, rect.bottom), 2)

    contenido = _rect_contenido(rect)
    if not con_titulo:
        return contenido
    # Titulo: el tamano de letra mas grande (hasta 76) que quepa en el ancho del panel
    tamano = 76
    while tamano > 30 and _fuente(tamano).size(TITULO)[0] > contenido.width:
        tamano -= 2
    _texto(lienzo, TITULO, tamano, SOMBRA, center=(contenido.centerx + 3, rect.y + 69))
    _texto(lienzo, TITULO, tamano, TEXTO, center=(contenido.centerx, rect.y + 66))

    # Franja de damero bajo el titulo
    lado = 14
    casillas = contenido.width // lado
    x0 = contenido.centerx - casillas * lado // 2
    for i in range(casillas):
        for fila in range(2):
            color = MARRON_CLARO if (i + fila) % 2 == 0 else MARRON_OSCURO
            pygame.draw.rect(lienzo, color, (x0 + i * lado, rect.y + 104 + fila * lado, lado, lado))
    return contenido


def _rect_contenido(rect):
    ancho = min(rect.width - 2 * MARGEN - 8, ANCHO_CONTENIDO_MAXIMO)
    return pygame.Rect(rect.x + 8 + (rect.width - 8 - ancho) // 2, rect.y, ancho, rect.height)


def _tarjeta(lienzo, rect, etiqueta):
    pygame.draw.rect(lienzo, SOMBRA, rect.move(0, 3), border_radius=14)
    pygame.draw.rect(lienzo, TARJETA, rect, border_radius=14)
    pygame.draw.rect(lienzo, BORDE_TARJETA, rect, width=2, border_radius=14)
    _texto(lienzo, etiqueta, 22, TEXTO_APAGADO, topleft=(rect.x + 16, rect.y + 13))


def _ficha_icono(lienzo, centro, radio, color, apagada=False):
    if apagada:
        pygame.draw.circle(lienzo, BORDE_TARJETA, centro, radio, 2)
        return
    pygame.draw.circle(lienzo, GRIS, centro, radio + 1)
    pygame.draw.circle(lienzo, color, centro, radio)


def _fila_jugador(lienzo, rect, y, nombre, color, restantes, reinas, total=12):
    """Una fila del recuento de fichas: icono, nombre, numero, reinas y mini-fichas."""
    x = rect.x + 16
    _ficha_icono(lienzo, (x + 14, y + 14), 14, color)
    _texto(lienzo, nombre, 32, TEXTO, midleft=(x + 38, y + 15))
    numero = _texto(lienzo, str(restantes), 48, TEXTO, midright=(rect.right - 16, y + 15))
    if reinas:
        texto = _texto(lienzo, f"x{reinas}", 26, AMARILLO, midright=(numero.left - 12, y + 17))
        corona = _corona_pequena()
        lienzo.blit(corona, corona.get_rect(midright=(texto.left - 4, y + 15)))

    # Mini-fichas: las que quedan en color, las comidas apagadas
    disponible = rect.width - 32
    paso = disponible / total
    radio = max(4, min(9, int(paso * 0.38)))
    for i in range(total):
        cx = round(rect.x + 16 + paso * (i + 0.5))
        _ficha_icono(lienzo, (cx, y + 50), radio, color, apagada=i >= restantes)


def dibujar_panel(lienzo, rect, juego, nombre_dificultad, ganador):
    """Dibuja el panel completo con el estado actual de la partida."""
    contenido = dibujar_fondo(lienzo, rect)
    x, ancho = contenido.x, contenido.width
    y = rect.y + 150

    # Turno / resultado
    tarjeta = pygame.Rect(x, y, ancho, 84)
    if ganador is not None:
        _tarjeta(lienzo, tarjeta, "RESULTADO")
        mensaje, color = ("¡Has ganado!", ROJO) if ganador == ROJO else ("Gana la IA", AZUL)
        color_texto = AMARILLO
    elif juego.turno == ROJO:
        _tarjeta(lienzo, tarjeta, "TURNO")
        mensaje, color, color_texto = "Te toca mover", ROJO, TEXTO
    else:
        _tarjeta(lienzo, tarjeta, "TURNO")
        mensaje, color, color_texto = "La IA piensa...", AZUL, TEXTO
    _ficha_icono(lienzo, (tarjeta.x + 30, tarjeta.y + 56), 11, color)
    _texto(lienzo, mensaje, 36, color_texto, midleft=(tarjeta.x + 52, tarjeta.y + 57))
    y = tarjeta.bottom + ESPACIO

    # Tiempo y dificultad
    medio = (ancho - ESPACIO) // 2
    tiempo = pygame.Rect(x, y, medio, 100)
    dificultad = pygame.Rect(x + medio + ESPACIO, y, ancho - medio - ESPACIO, 100)
    _tarjeta(lienzo, tiempo, "TIEMPO")
    _texto(lienzo, _formatear_tiempo(juego.tiempo_ms()), 56, TEXTO, midbottom=(tiempo.centerx, tiempo.bottom - 14))
    _tarjeta(lienzo, dificultad, "DIFICULTAD")
    _texto(lienzo, nombre_dificultad, 44, AMARILLO, midbottom=(dificultad.centerx, dificultad.bottom - 18))
    y = tiempo.bottom + ESPACIO

    # Movimientos
    movs = pygame.Rect(x, y, ancho, 100)
    _tarjeta(lienzo, movs, "MOVIMIENTOS")
    _texto(lienzo, str(sum(juego.movimientos.values())), 56, TEXTO, bottomleft=(movs.x + 18, movs.bottom - 14))
    detalle_ia = _texto(lienzo, f"IA {juego.movimientos[AZUL]}", 30, TEXTO, bottomright=(movs.right - 18, movs.bottom - 20))
    _ficha_icono(lienzo, (detalle_ia.left - 14, detalle_ia.centery), 8, AZUL)
    detalle_tu = _texto(lienzo, f"Tú {juego.movimientos[ROJO]}", 30, TEXTO,
                        bottomright=(detalle_ia.left - 36, movs.bottom - 20))
    _ficha_icono(lienzo, (detalle_tu.left - 14, detalle_tu.centery), 8, ROJO)
    y = movs.bottom + ESPACIO

    # Fichas que quedan
    fichas = pygame.Rect(x, y, ancho, 214)
    _tarjeta(lienzo, fichas, "FICHAS")
    tablero = juego.tablero
    _fila_jugador(lienzo, fichas, fichas.y + 44, "Tú", ROJO, tablero.rojas_restantes, tablero.reinas_rojas)
    pygame.draw.line(lienzo, BORDE_TARJETA, (fichas.x + 16, fichas.y + 122), (fichas.right - 16, fichas.y + 122))
    _fila_jugador(lienzo, fichas, fichas.y + 136, "IA", AZUL, tablero.azules_restantes, tablero.reinas_azules)

    # Teclas
    ayuda = "R: otra partida  ·  M: menú  ·  ESC: salir" if ganador is not None else "ESC: salir"
    _texto(lienzo, ayuda, 24, TEXTO_APAGADO, midbottom=(contenido.centerx, rect.bottom - 22))
