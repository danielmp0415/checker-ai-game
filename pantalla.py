import os
import pygame
from constantes import ANCHO, ALTO, NEGRO, TITULO

# Que la ventana aparezca centrada en el escritorio
os.environ.setdefault("SDL_VIDEO_CENTERED", "1")

# Parte del escritorio que ocupa la ventana al abrirse
# (deja sitio para la barra de titulo y la barra de tareas)
PROPORCION_INICIAL = 0.85

# Ancho del panel lateral de informacion (en pixeles del lienzo)
PANEL_MINIMO = 340   # Por debajo de esto el panel no se estrecha mas: aparecen bandas negras arriba y abajo
PANEL_IDEAL = 420    # Ancho al abrir el juego
PANEL_MAXIMO = 1000  # Solo en ventanas muy anchas (mas de 2.25:1) aparecen bandas negras a los lados


def tamano_inicial():
    """Tamano (ancho, alto) de la ventana al abrirla, para que quepa en el escritorio."""
    ancho_escritorio, alto_escritorio = pygame.display.get_desktop_sizes()[0]
    alto = min(ALTO, int(alto_escritorio * PROPORCION_INICIAL))
    ancho = min(round(alto * (ANCHO + PANEL_IDEAL) / ALTO), int(ancho_escritorio * 0.95))
    return ancho, alto


def ancho_lienzo_para(ancho_ventana, alto_ventana):
    """Ancho del lienzo para que, con alto ALTO, tenga la misma forma que la ventana."""
    ancho = round(ALTO * ancho_ventana / max(1, alto_ventana))
    return max(ANCHO + PANEL_MINIMO, min(ancho, ANCHO + PANEL_MAXIMO))


class Pantalla:
    """Ventana normal (mover, minimizar, maximizar, redimensionar).

    Todo se dibuja en 'lienzo', que mide ALTO de alto y de ancho lo que haga
    falta para tener la forma de la ventana: el tablero (ANCHO x ALTO) a la
    izquierda y el panel de informacion en el resto. presentar() escala el
    lienzo a la ventana y a_lienzo() convierte las posiciones del raton.
    """

    def __init__(self, titulo=TITULO):
        self.ventana = pygame.display.set_mode(tamano_inicial(), pygame.RESIZABLE)
        pygame.display.set_caption(titulo)
        self.lienzo = None
        self._ajustar_lienzo()

    @property
    def rect_tablero(self):
        return pygame.Rect(0, 0, ANCHO, ALTO)

    @property
    def rect_panel(self):
        return pygame.Rect(ANCHO, 0, self.lienzo.get_width() - ANCHO, ALTO)

    def _ajustar_lienzo(self):
        """Adapta el lienzo y la escala al tamano actual de la ventana."""
        self.ventana = pygame.display.get_surface()
        ancho_ventana, alto_ventana = self.ventana.get_size()
        ancho = ancho_lienzo_para(ancho_ventana, alto_ventana)
        if self.lienzo is None or self.lienzo.get_width() != ancho:
            self.lienzo = pygame.Surface((ancho, ALTO))

        self.escala = min(ancho_ventana / ancho, alto_ventana / ALTO)
        tamano = (max(1, round(ancho * self.escala)), max(1, round(ALTO * self.escala)))
        self.destino = pygame.Rect((0, 0), tamano)
        self.destino.center = (ancho_ventana // 2, alto_ventana // 2)

    def presentar(self):
        """Copia el lienzo a la ventana (escalado), la refresca y se adapta si la ventana cambio de tamano."""
        self.ventana.fill(NEGRO)
        if self.destino.size == self.lienzo.get_size():
            self.ventana.blit(self.lienzo, self.destino)
        else:
            self.ventana.blit(pygame.transform.smoothscale(self.lienzo, self.destino.size), self.destino)
        pygame.display.flip()
        # Para el siguiente frame (el usuario puede haber cambiado el tamano de la ventana)
        self._ajustar_lienzo()

    def a_lienzo(self, pos):
        """Convierte una posicion de la ventana a coordenadas del lienzo.

        Devuelve None si la posicion cae en las bandas negras.
        """
        if not self.destino.collidepoint(pos):
            return None
        x = (pos[0] - self.destino.x) / self.escala
        y = (pos[1] - self.destino.y) / self.escala
        return min(int(x), self.lienzo.get_width() - 1), min(int(y), ALTO - 1)
