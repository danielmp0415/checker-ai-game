import pygame
from constantes import ANCHO, ALTO, TAMANO_CASILLA, ROJO, NEGRO, AZUL, AMARILLO, TITULO
from juego import Juego
from minimax import mejor_movimiento
from menu import elegir_dificultad
from pantalla import Pantalla
from panel import dibujar_panel

FPS = 60


def obtener_fila_columna_desde_mouse(pos):
    x, y = pos
    fila = y // TAMANO_CASILLA
    columna = x // TAMANO_CASILLA
    return fila, columna


def dibujar_ganador(lienzo, ganador, fuente_grande, fuente_pequena):
    # Fondo negro semitransparente sobre el tablero (el panel sigue mostrando el resumen)
    overlay = pygame.Surface((ANCHO, ALTO))
    overlay.set_alpha(128)
    overlay.fill(NEGRO)
    lienzo.blit(overlay, (0, 0))

    texto = fuente_grande.render("¡Has ganado!" if ganador == ROJO else "Gana la IA", True, AMARILLO)
    lienzo.blit(texto, texto.get_rect(center=(ANCHO // 2, ALTO // 2 - 30)))
    ayuda = fuente_pequena.render("R: jugar otra vez    M: menú    ESC: salir", True, AMARILLO)
    lienzo.blit(ayuda, ayuda.get_rect(center=(ANCHO // 2, ALTO // 2 + 30)))


def main():
    pygame.init()
    pantalla = Pantalla()
    reloj = pygame.time.Clock()

    # Panel inicial: elegir dificultad (None = el usuario ha cerrado)
    eleccion = elegir_dificultad(pantalla, reloj)
    if eleccion is None:
        pygame.quit()
        return
    nombre_dificultad, profundidad_ia = eleccion
    pygame.display.set_caption(f'{TITULO} - {nombre_dificultad}')

    ejecutando = True
    superficie_tablero = pygame.Surface((ANCHO, ALTO))
    juego = Juego(superficie_tablero)
    fuente_grande = pygame.font.Font(None, 72)
    fuente_pequena = pygame.font.Font(None, 36)

    while ejecutando:
        reloj.tick(FPS)

        ganador = juego.ganador()
        if ganador is None and juego.turno == AZUL:
            _, nuevo_tablero = mejor_movimiento(juego.obtener_tablero(), profundidad_ia)
            if nuevo_tablero is not None:
                juego.movimiento_ia(nuevo_tablero)
            ganador = juego.ganador()
        if ganador is not None:
            juego.terminar()  # Para el reloj

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    ejecutando = False
                elif evento.key == pygame.K_r and ganador is not None:
                    juego.reiniciar()
                    ganador = None
                elif evento.key == pygame.K_m and ganador is not None:
                    eleccion = elegir_dificultad(pantalla, reloj)
                    if eleccion is None:
                        ejecutando = False
                        break
                    nombre_dificultad, profundidad_ia = eleccion
                    pygame.display.set_caption(f'{TITULO} - {nombre_dificultad}')
                    juego.reiniciar()
                    ganador = None
            elif (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1
                  and ganador is None and juego.turno == ROJO):
                pos = pantalla.a_lienzo(evento.pos)
                # Solo cuentan los clics sobre el tablero (no en el panel ni en las bandas negras)
                if pos is not None and pantalla.rect_tablero.collidepoint(pos):
                    juego.seleccionar(*obtener_fila_columna_desde_mouse(pos))

        # Dibujar siempre el tablero (asi se ve la ultima jugada), el panel y encima el mensaje final
        lienzo = pantalla.lienzo
        juego.dibujar()
        lienzo.blit(superficie_tablero, pantalla.rect_tablero)
        dibujar_panel(lienzo, pantalla.rect_panel, juego, nombre_dificultad, ganador)
        if ganador is not None:
            dibujar_ganador(lienzo, ganador, fuente_grande, fuente_pequena)
        pantalla.presentar()

    pygame.quit()


if __name__ == "__main__":
    main()
