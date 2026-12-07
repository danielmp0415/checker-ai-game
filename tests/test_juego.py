"""Interaccion: seleccion de fichas, turnos, panel de dificultad, ventana escalable y bucle principal."""
import unittest
from unittest import mock

from utilidades import tablero_con, ROJO, AZUL
import pygame
from juego import Juego
import main
import menu
import minimax
import pantalla
import panel
from pantalla import Pantalla


def ventana():
    # Siempre la ventana activa: main() cierra pygame y se vuelve a abrir en tearDown
    return pygame.display.get_surface()


TAMANO_SIN_ESCALA = (800 + pantalla.PANEL_IDEAL, 800)


def ventana_sin_escala(tamano=TAMANO_SIN_ESCALA):
    """Abre la ventana con este tamano. Por defecto, igual que el lienzo: los clics no se escalan."""
    return mock.patch.object(pantalla, "tamano_inicial", lambda: tamano)


def eventos_simulados(por_frame):
    """Sustituye pygame.event.get: en el frame n devuelve los eventos por_frame[n]."""
    frame = [0]
    original = pygame.event.get

    def get():
        frame[0] += 1
        return original() + por_frame.get(frame[0], [])
    return mock.patch.object(pygame.event, "get", get)


def tecla(k):
    return [pygame.event.Event(pygame.KEYDOWN, key=k)]


def clic(pos):
    return [pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1)]


class TestSeleccion(unittest.TestCase):

    def test_cambiar_de_ficha_y_deseleccionar(self):
        j = Juego(ventana())
        self.assertTrue(j.seleccionar(5, 0))
        self.assertTrue(j.seleccionar(5, 2))
        self.assertEqual(j.seleccionada.columna, 2)
        # Clic en una casilla vacia sin movimiento: deselecciona
        self.assertFalse(j.seleccionar(4, 0))
        self.assertIsNone(j.seleccionada)

    def test_mover_cambia_el_turno(self):
        j = Juego(ventana())
        j.seleccionar(5, 2)
        self.assertTrue(j.seleccionar(4, 3))
        self.assertEqual(j.turno, AZUL)
        self.assertIsNone(j.seleccionada)

    def test_no_se_pueden_seleccionar_fichas_del_rival(self):
        j = Juego(ventana())
        self.assertFalse(j.seleccionar(2, 1))

    def test_reina_termina_la_cadena_en_su_casilla(self):
        t, _ = tablero_con((4, 2, ROJO, True),
                           (3, 3, AZUL), (1, 3, AZUL), (1, 1, AZUL), (3, 1, AZUL), (7, 6, AZUL))
        j = Juego(ventana())
        j.tablero = t
        j.seleccionar(4, 2)
        self.assertTrue(j.seleccionar(4, 2))
        self.assertEqual(t.azules_restantes, 1)
        self.assertEqual(j.turno, AZUL)


class TestUltimaJugadaIA(unittest.TestCase):

    def test_se_muestra_hasta_que_el_jugador_mueve(self):
        j = Juego(ventana())
        j.seleccionar(5, 2)
        j.seleccionar(4, 3)
        self.assertIsNone(j.ultima_jugada_ia)
        _, nuevo = minimax.mejor_movimiento(j.tablero, 2)
        j.movimiento_ia(nuevo)
        self.assertIs(j.ultima_jugada_ia, nuevo.ultima_jugada)
        # El jugador mueve: la marca desaparece
        ficha, destino, _ = j.tablero.movimientos_de_color(ROJO)[0]
        j.seleccionar(ficha.fila, ficha.columna)
        j.seleccionar(*destino)
        self.assertIsNone(j.ultima_jugada_ia)

    def test_se_dibuja_en_el_tablero(self):
        lienzo = pygame.Surface((800, 800))
        t, _ = tablero_con((1, 2, AZUL), (2, 3, ROJO), (4, 5, ROJO), (7, 0, ROJO))
        j = Juego(lienzo)
        j.tablero = t
        j.turno = AZUL
        j.dibujar()
        sin_marca = lienzo.get_at((250, 150))   # centro de la casilla de salida (1,2)
        _, nuevo = minimax.mejor_movimiento(t, 2)
        j.movimiento_ia(nuevo)
        j.dibujar()
        self.assertNotEqual(lienzo.get_at((250, 150)), sin_marca)   # casilla de salida resaltada
        self.assertEqual(lienzo.get_at((350, 250))[:3], (255, 255, 255))  # X blanca sobre (2,3)


class TestPanelDificultad(unittest.TestCase):

    def test_clic_en_cada_boton(self):
        botones = menu._rects_botones(TAMANO_SIN_ESCALA[0])
        for rect, (nombre, _, profundidad) in zip(botones, menu.DIFICULTADES):
            with self.subTest(nombre=nombre), ventana_sin_escala(), eventos_simulados({2: clic(rect.center)}):
                self.assertEqual(menu.elegir_dificultad(Pantalla(), pygame.time.Clock()), (nombre, profundidad))

    def test_teclas_1_2_3(self):
        for tecla_numero, (nombre, _, profundidad) in zip(menu.TECLAS, menu.DIFICULTADES):
            with self.subTest(nombre=nombre), eventos_simulados({2: tecla(tecla_numero)}):
                self.assertEqual(menu.elegir_dificultad(Pantalla(), pygame.time.Clock()), (nombre, profundidad))

    def test_escape_cierra(self):
        with eventos_simulados({2: tecla(pygame.K_ESCAPE)}):
            self.assertIsNone(menu.elegir_dificultad(Pantalla(), pygame.time.Clock()))

    def test_clic_en_ventana_pequena(self):
        # Ventana a la mitad de tamano: el lienzo se ve a la mitad, y los clics se escalan
        mitad = (TAMANO_SIN_ESCALA[0] // 2, TAMANO_SIN_ESCALA[1] // 2)
        rect = menu._rects_botones(TAMANO_SIN_ESCALA[0])[2]
        clic_ventana = (rect.centerx // 2, rect.centery // 2)
        with ventana_sin_escala(mitad), eventos_simulados({2: clic(clic_ventana)}):
            self.assertEqual(menu.elegir_dificultad(Pantalla(), pygame.time.Clock())[0], "Difícil")


class TestVentanaEscalable(unittest.TestCase):

    def redimensionar(self, p, tamano):
        pygame.display.set_mode(tamano, pygame.RESIZABLE)  # como si el usuario cambiara el tamano
        p.presentar()

    def test_ventana_redimensionable_y_cabe_en_pantallas_pequenas(self):
        set_mode = mock.Mock(wraps=pygame.display.set_mode)
        with mock.patch.object(pygame.display, "get_desktop_sizes", lambda: [(1366, 768)]), \
                mock.patch.object(pygame.display, "set_mode", set_mode):
            p = Pantalla()
        self.assertTrue(set_mode.call_args.args[1] & pygame.RESIZABLE)
        ancho, alto = p.ventana.get_size()
        self.assertLessEqual(alto, 768 * pantalla.PROPORCION_INICIAL)
        self.assertLessEqual(ancho, 1366)
        # Se abre con el panel lateral a su ancho ideal
        self.assertAlmostEqual(p.rect_panel.width, pantalla.PANEL_IDEAL, delta=3)

    def test_maximizada_no_deja_bandas_negras(self):
        p = Pantalla()
        self.redimensionar(p, (1366, 705))  # tu pantalla con la ventana maximizada
        self.assertEqual(p.destino.width, 1366)
        self.assertGreater(p.rect_panel.width, pantalla.PANEL_IDEAL)
        self.assertEqual(p.rect_tablero, pygame.Rect(0, 0, 800, 800))

    def test_ventana_cuadrada_mantiene_el_panel_minimo(self):
        p = Pantalla()
        self.redimensionar(p, (600, 600))
        self.assertEqual(p.rect_panel.width, pantalla.PANEL_MINIMO)
        # Sobra alto: bandas negras arriba y abajo
        self.assertEqual(p.destino.width, 600)
        self.assertLess(p.destino.height, 600)
        self.assertIsNone(p.a_lienzo((300, 2)))

    def test_convertir_clic_en_ventana_pequena(self):
        mitad = (TAMANO_SIN_ESCALA[0] // 2, TAMANO_SIN_ESCALA[1] // 2)
        with ventana_sin_escala(mitad):
            p = Pantalla()
        self.assertEqual(p.a_lienzo((200, 200)), (400, 400))
        self.assertEqual(p.a_lienzo((0, 0)), (0, 0))

    def test_ventana_muy_ancha_con_bandas_negras(self):
        p = Pantalla()
        self.redimensionar(p, (1500, 500))
        self.assertEqual(p.rect_panel.width, pantalla.PANEL_MAXIMO)
        self.assertGreater(p.destino.x, 0)
        self.assertIsNone(p.a_lienzo((p.destino.x // 2, 250)))   # clic en la banda izquierda
        self.assertEqual(pygame.display.get_surface().get_at((p.destino.x // 2, 250))[:3], (0, 0, 0))
        centro_tablero = (p.destino.x + round(400 * p.escala), 250)
        x, y = p.a_lienzo(centro_tablero)
        self.assertAlmostEqual(x, 400, delta=2)
        self.assertAlmostEqual(y, 400, delta=2)


class TestPanelInformacion(unittest.TestCase):

    def test_cuenta_movimientos_de_cada_jugador(self):
        j = Juego(ventana())
        j.seleccionar(5, 2)
        j.seleccionar(4, 3)
        self.assertEqual(j.movimientos, {ROJO: 1, AZUL: 0})
        j.movimiento_ia(minimax.mejor_movimiento(j.tablero, 2)[1])
        self.assertEqual(j.movimientos, {ROJO: 1, AZUL: 1})
        j.reiniciar()
        self.assertEqual(j.movimientos, {ROJO: 0, AZUL: 0})

    def test_el_reloj_se_para_al_terminar(self):
        j = Juego(ventana())
        j.inicio -= 65000
        self.assertGreaterEqual(j.tiempo_ms(), 65000)
        j.terminar()
        parado = j.tiempo_ms()
        pygame.time.wait(30)
        self.assertEqual(j.tiempo_ms(), parado)

    def test_corona_dibujada_con_fondo_transparente(self):
        from constantes import dibujar_corona, TAMANO_CORONA, CORONA
        self.assertEqual(CORONA.get_size(), TAMANO_CORONA)
        corona = dibujar_corona(60, 45)
        self.assertEqual(corona.get_at((0, 0)).a, 0)        # esquina transparente
        self.assertEqual(corona.get_at((59, 44)).a, 0)
        oro = corona.get_at((15, 34))                      # banda de oro, a la izquierda del rubi
        self.assertGreater(oro.a, 240)                      # opaca (el escalado suave deja ~253)
        self.assertGreater(oro.r, 150)
        self.assertGreater(oro.g, 100)

    def test_formato_del_tiempo(self):
        self.assertEqual(panel._formatear_tiempo(0), "00:00")
        self.assertEqual(panel._formatear_tiempo(154000), "02:34")
        self.assertEqual(panel._formatear_tiempo(3725000), "1:02:05")

    def test_se_dibuja_con_cualquier_ancho_y_estado(self):
        t, _ = tablero_con((5, 0, ROJO), (0, 1, AZUL, True))
        for ancho_panel in (pantalla.PANEL_MINIMO, pantalla.PANEL_IDEAL, pantalla.PANEL_MAXIMO):
            for ganador in (None, ROJO, AZUL):
                with self.subTest(ancho=ancho_panel, ganador=ganador):
                    lienzo = pygame.Surface((800 + ancho_panel, 800))
                    j = Juego(ventana())
                    j.tablero = t
                    panel.dibujar_panel(lienzo, pygame.Rect(800, 0, ancho_panel, 800), j, "Normal", ganador)
                    # El panel no pinta encima del tablero
                    self.assertEqual(lienzo.get_at((400, 400))[:3], (0, 0, 0))


class TestBuclePrincipal(unittest.TestCase):

    def tearDown(self):
        # main() llama a pygame.quit(): volver a dejar pygame listo para las demas pruebas
        pygame.init()
        pygame.display.set_mode((800, 800))

    def test_partida_con_la_dificultad_elegida(self):
        profundidades = []
        original = main.mejor_movimiento

        def espia(tablero, profundidad):
            profundidades.append(profundidad)
            return original(tablero, profundidad)

        eventos = {2: tecla(pygame.K_1),              # Facil
                   4: clic((50, 550)),                # selecciona la ficha (5,0)
                   5: clic((150, 450)),               # la mueve a (4,1)
                   9: tecla(pygame.K_ESCAPE)}
        with mock.patch.object(main, "mejor_movimiento", espia), ventana_sin_escala(), eventos_simulados(eventos):
            main.main()
        self.assertEqual(profundidades, [2])

    def test_m_vuelve_al_panel_al_acabar(self):
        titulos = []
        original = pygame.display.set_caption
        eventos = {2: tecla(pygame.K_1), 4: tecla(pygame.K_m), 6: tecla(pygame.K_3), 8: tecla(pygame.K_ESCAPE)}
        with mock.patch.object(Juego, "ganador", lambda self: ROJO), \
                mock.patch.object(pygame.display, "set_caption", lambda t: (titulos.append(t), original(t))), \
                eventos_simulados(eventos):
            main.main()
        self.assertEqual(titulos, ["Checker AI Game", "Checker AI Game - Fácil", "Checker AI Game - Difícil"])


if __name__ == "__main__":
    unittest.main()
