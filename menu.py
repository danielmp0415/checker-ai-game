import pygame
from constantes import ANCHO, ALTO, NEGRO, AMARILLO, MARRON_CLARO, TITULO
from tablero import Tablero
import panel

# (nombre, descripcion, profundidad de busqueda de la IA)
DIFICULTADES = [
    ("Fácil", "La IA mira 2 jugadas por delante", 2),
    ("Normal", "La IA mira 4 jugadas por delante", 4),
    ("Difícil", "La IA mira 6 jugadas por delante", 6),
]

BOTON_ANCHO = 420
BOTON_ALTO = 90
SEPARACION = 24
TECLAS = (pygame.K_1, pygame.K_2, pygame.K_3)
FONDO_BOTON = (58, 38, 24)  # Marron muy oscuro: buen contraste con el texto claro


def _rects_botones(ancho_lienzo):
    alto_total = len(DIFICULTADES) * BOTON_ALTO + (len(DIFICULTADES) - 1) * SEPARACION
    y_inicial = ALTO // 2 - alto_total // 2 + 60
    x = (ancho_lienzo - BOTON_ANCHO) // 2
    return [pygame.Rect(x, y_inicial + i * (BOTON_ALTO + SEPARACION), BOTON_ANCHO, BOTON_ALTO)
            for i in range(len(DIFICULTADES))]


def _crear_fondo(pantalla, tablero_inicial):
    """Tablero inicial y panel decorado, oscurecidos, detras de los botones."""
    fondo = pygame.Surface(pantalla.lienzo.get_size())
    fondo.blit(tablero_inicial, (0, 0))
    panel.dibujar_fondo(fondo, pantalla.rect_panel, con_titulo=False)
    sombra = pygame.Surface(fondo.get_size())
    sombra.set_alpha(170)
    sombra.fill(NEGRO)
    fondo.blit(sombra, (0, 0))
    return fondo


def _texto_centrado(destino, fuente, texto, color, centro):
    superficie = fuente.render(texto, True, color)
    destino.blit(superficie, superficie.get_rect(center=centro))


def elegir_dificultad(pantalla, reloj):
    """Muestra el panel de dificultad hasta que el usuario elige una.

    'pantalla' es la Pantalla del juego: se dibuja en su lienzo.

    Devuelve (nombre, profundidad), o None si el usuario cierra la ventana o pulsa ESC.
    """
    fuente_titulo = pygame.font.Font(None, 96)
    fuente_subtitulo = pygame.font.Font(None, 40)
    fuente_boton = pygame.font.Font(None, 48)
    fuente_descripcion = pygame.font.Font(None, 26)

    tablero_inicial = pygame.Surface((ANCHO, ALTO))
    Tablero().dibujar(tablero_inicial)
    fondo = None

    while True:
        reloj.tick(60)

        # El lienzo cambia de ancho si el usuario redimensiona la ventana
        ancho = pantalla.lienzo.get_width()
        if fondo is None or fondo.get_size() != pantalla.lienzo.get_size():
            fondo = _crear_fondo(pantalla, tablero_inicial)
        botones = _rects_botones(ancho)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return None
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return None
                if evento.key in TECLAS:
                    nombre, _, profundidad = DIFICULTADES[TECLAS.index(evento.key)]
                    return nombre, profundidad
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                pos = pantalla.a_lienzo(evento.pos)
                for rect, (nombre, _, profundidad) in zip(botones, DIFICULTADES):
                    if pos is not None and rect.collidepoint(pos):
                        return nombre, profundidad

        # Dibujo
        lienzo = pantalla.lienzo
        lienzo.blit(fondo, (0, 0))
        _texto_centrado(lienzo, fuente_titulo, TITULO, AMARILLO, (ancho // 2, 150))
        _texto_centrado(lienzo, fuente_subtitulo, "Elige la dificultad", MARRON_CLARO, (ancho // 2, 215))

        raton = pantalla.a_lienzo(pygame.mouse.get_pos())
        for i, (rect, (nombre, descripcion, _)) in enumerate(zip(botones, DIFICULTADES)):
            encima = raton is not None and rect.collidepoint(raton)
            pygame.draw.rect(lienzo, MARRON_CLARO if encima else FONDO_BOTON, rect, border_radius=14)
            pygame.draw.rect(lienzo, AMARILLO if encima else MARRON_CLARO, rect, width=3, border_radius=14)
            color_texto = NEGRO if encima else MARRON_CLARO
            _texto_centrado(lienzo, fuente_boton, nombre, color_texto, (rect.centerx, rect.y + 32))
            _texto_centrado(lienzo, fuente_descripcion, descripcion, color_texto, (rect.centerx, rect.y + 66))
            _texto_centrado(lienzo, fuente_descripcion, str(i + 1), color_texto, (rect.x + 24, rect.centery))

        _texto_centrado(lienzo, fuente_descripcion, "Haz clic o pulsa 1, 2 o 3  ·  ESC para salir",
                        MARRON_CLARO, (ancho // 2, ALTO - 50))
        pantalla.presentar()
