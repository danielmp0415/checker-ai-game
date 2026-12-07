"""Reglas de movimiento, coronacion, contadores y fin de partida."""
import unittest

from utilidades import tablero_con, ROJO, AZUL, Tablero


class TestReglas(unittest.TestCase):

    def test_captura_obligatoria(self):
        # Si una ficha roja puede comer, las demas no pueden moverse
        t, (a, b, _, _) = tablero_con((5, 0, ROJO), (5, 4, ROJO), (4, 5, AZUL), (0, 1, AZUL))
        self.assertEqual(t.obtener_movimientos_validos(a), {})
        self.assertEqual(list(t.obtener_movimientos_validos(b)), [(3, 6)])

    def test_cadena_se_completa_entera(self):
        t, (r, _, _) = tablero_con((6, 1, ROJO), (5, 2, AZUL), (3, 4, AZUL))
        movimientos = t.obtener_movimientos_validos(r)
        self.assertEqual(list(movimientos), [(2, 5)])
        self.assertEqual(len(movimientos[(2, 5)]), 2)

    def test_doble_salto_que_termina_en_fila_0(self):
        t, (r, _, _) = tablero_con((4, 1, ROJO), (3, 2, AZUL), (1, 4, AZUL))
        movimientos = t.obtener_movimientos_validos(r)
        self.assertIn((0, 5), movimientos)
        self.assertEqual(len(movimientos[(0, 5)]), 2)

    def test_ficha_normal_no_come_hacia_atras(self):
        t, (r, _) = tablero_con((3, 3, ROJO), (4, 4, AZUL))
        self.assertNotIn((5, 5), t.obtener_movimientos_validos(r))

    def test_reina_cambia_de_direccion_en_la_cadena(self):
        # (6,1) -> (4,3) -> (2,5) subiendo, y luego (4,7) bajando
        t, (k, *_) = tablero_con((6, 1, ROJO, True), (5, 2, AZUL), (3, 4, AZUL), (3, 6, AZUL))
        movimientos = t.obtener_movimientos_validos(k)
        self.assertIn((4, 7), movimientos)
        self.assertEqual(len(movimientos[(4, 7)]), 3)

    def test_coronar_capturando_termina_el_turno(self):
        t, (r, _, _) = tablero_con((2, 1, ROJO), (1, 2, AZUL), (1, 4, AZUL))
        movimientos = t.obtener_movimientos_validos(r)
        self.assertEqual(list(movimientos), [(0, 3)])
        self.assertEqual(len(movimientos[(0, 3)]), 1)

    def test_reina_da_la_vuelta_y_vuelve_a_su_casilla(self):
        t, (k, *_) = tablero_con((4, 2, ROJO, True),
                                 (3, 3, AZUL), (1, 3, AZUL), (1, 1, AZUL), (3, 1, AZUL))
        movimientos = t.obtener_movimientos_validos(k)
        self.assertEqual({d: len(s) for d, s in movimientos.items()}, {(4, 2): 4})


class TestEstado(unittest.TestCase):

    def test_tablero_inicial(self):
        t = Tablero()
        self.assertEqual(t.rojas_restantes, 12)
        self.assertEqual(t.azules_restantes, 12)
        self.assertEqual(len(t.obtener_todas_fichas(ROJO)), 12)
        # Al principio solo pueden moverse las 4 fichas de la fila delantera, 7 movimientos
        self.assertEqual(len(t.movimientos_de_color(ROJO)), 7)

    def test_contador_de_reinas(self):
        t, (r,) = tablero_con((1, 0, ROJO))
        t.mover(r, 0, 1)
        self.assertEqual(t.reinas_rojas, 1)
        # Moverse otra vez por la fila de coronacion no vuelve a contar
        t.mover(r, 1, 2)
        t.mover(r, 0, 3)
        self.assertEqual(t.reinas_rojas, 1)
        # Al capturar una reina, el contador baja
        t.eliminar([r])
        self.assertEqual(t.reinas_rojas, 0)

    def test_pierde_quien_no_puede_mover_en_su_turno(self):
        t, _ = tablero_con((6, 1, AZUL), (7, 0, ROJO), (7, 2, ROJO))
        self.assertEqual(t.ganador(AZUL), ROJO)
        self.assertIsNone(t.ganador(ROJO))

    def test_pierde_quien_se_queda_sin_fichas(self):
        t, _ = tablero_con((5, 0, ROJO))
        self.assertEqual(t.ganador(), ROJO)

    def test_copiar_no_comparte_fichas(self):
        t = Tablero()
        copia = t.copiar()
        copia.tablero[2][1].mover(3, 0)
        self.assertEqual(t.tablero[2][1].fila, 2)


if __name__ == "__main__":
    unittest.main()
