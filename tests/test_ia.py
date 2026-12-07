"""IA: minimax con poda alfa-beta."""
import random
import unittest

from utilidades import tablero_con, ROJO, AZUL, Tablero
import minimax as M


def minimax_sin_poda(posicion, profundidad, max_jugador):
    """Minimax completo, como referencia para comprobar la poda alfa-beta."""
    if posicion.rojas_restantes <= 0:
        return M.VICTORIA + profundidad
    if posicion.azules_restantes <= 0:
        return -(M.VICTORIA + profundidad)
    if profundidad == 0:
        return posicion.evaluar()
    hijos = M.obtener_todos_los_movimientos(posicion, AZUL if max_jugador else ROJO)
    if not hijos:
        return -(M.VICTORIA + profundidad) if max_jugador else M.VICTORIA + profundidad
    valores = [minimax_sin_poda(h, profundidad - 1, not max_jugador) for h in hijos]
    return max(valores) if max_jugador else min(valores)


def jugar_contra_aleatorio(profundidad, semilla, max_jugadas=200):
    """Partida entre la IA (azul) y un jugador que mueve al azar (rojo). Devuelve el ganador."""
    rng = random.Random(semilla)
    tablero, turno = Tablero(), ROJO
    for _ in range(max_jugadas):
        if tablero.ganador(turno) is not None:
            break
        if turno == AZUL:
            _, tablero = M.mejor_movimiento(tablero, profundidad)
        else:
            tablero = rng.choice(M.obtener_todos_los_movimientos(tablero, ROJO))
        turno = ROJO if turno == AZUL else AZUL
    return tablero.ganador(turno)


class TestIA(unittest.TestCase):

    def test_poda_da_el_mismo_valor_que_minimax_completo(self):
        rng = random.Random(1)
        tablero, turno = Tablero(), AZUL
        comprobadas = 0
        for paso in range(30):
            hijos = M.obtener_todos_los_movimientos(tablero, turno)
            if not hijos:
                break
            if paso % 5 == 0 and turno == AZUL:
                con_poda = M.mejor_movimiento(tablero, 3)[0]
                self.assertAlmostEqual(con_poda, minimax_sin_poda(tablero, 3, True))
                comprobadas += 1
            tablero = rng.choice(hijos)
            turno = ROJO if turno == AZUL else AZUL
        self.assertGreater(comprobadas, 0)

    def test_ia_sin_movimientos_devuelve_none(self):
        t, _ = tablero_con((6, 1, AZUL), (7, 0, ROJO), (7, 2, ROJO))
        valor, nuevo = M.mejor_movimiento(t, 4)
        self.assertIsNone(nuevo)
        self.assertLess(valor, -M.VICTORIA)

    def test_ia_captura_cuando_puede(self):
        # Captura obligatoria: la unica jugada es comer
        t, _ = tablero_con((2, 1, AZUL), (3, 2, ROJO), (7, 6, ROJO))
        _, nuevo = M.mejor_movimiento(t, 2)
        self.assertEqual(nuevo.rojas_restantes, 1)

    def test_ia_no_modifica_el_tablero_original(self):
        t = Tablero()
        antes = [[(f.color, f.reina) if f else None for f in fila] for fila in t.tablero]
        M.mejor_movimiento(t, 3)
        despues = [[(f.color, f.reina) if f else None for f in fila] for fila in t.tablero]
        self.assertEqual(antes, despues)

    def test_la_ia_informa_de_su_jugada(self):
        # Doble captura: (1,2) salta (2,3) y (4,5) y acaba en (5,6)
        t, _ = tablero_con((1, 2, AZUL), (2, 3, ROJO), (4, 5, ROJO), (7, 0, ROJO))
        _, nuevo = M.mejor_movimiento(t, 2)
        jugada = nuevo.ultima_jugada
        self.assertEqual(jugada.origen, (1, 2))
        self.assertEqual(jugada.destino, (5, 6))
        self.assertEqual([(f, c) for f, c, *_ in jugada.capturadas], [(2, 3), (4, 5)])
        self.assertEqual(jugada.recorrido(), [(1, 2), (3, 4), (5, 6)])
        # Coincide con el tablero: origen vacio, ficha en destino, capturadas eliminadas
        self.assertIsNone(nuevo.obtener_ficha(1, 2))
        self.assertEqual(nuevo.obtener_ficha(5, 6).color, AZUL)
        self.assertIsNone(nuevo.obtener_ficha(2, 3))
        self.assertIsNone(nuevo.obtener_ficha(4, 5))

    def test_jugada_coincide_con_el_tablero_en_partida(self):
        rng = random.Random(5)
        tablero, turno = Tablero(), AZUL
        for _ in range(40):
            if tablero.ganador(turno) is not None:
                break
            hijos = M.obtener_todos_los_movimientos(tablero, turno)
            hijo = rng.choice(hijos)
            j = hijo.ultima_jugada
            self.assertEqual(tablero.obtener_ficha(*j.origen).color, turno)
            self.assertEqual(hijo.obtener_ficha(*j.destino).color, turno)
            for fila, columna, color, reina in j.capturadas:
                ficha = tablero.obtener_ficha(fila, columna)
                self.assertEqual((ficha.color, ficha.reina), (color, reina))
                self.assertIsNone(hijo.obtener_ficha(fila, columna))
            self.assertEqual(j.recorrido()[-1], j.destino)
            tablero, turno = hijo, (ROJO if turno == AZUL else AZUL)

    def test_ia_gana_a_un_jugador_aleatorio(self):
        for semilla in range(3):
            with self.subTest(semilla=semilla):
                self.assertEqual(jugar_contra_aleatorio(profundidad=4, semilla=semilla), AZUL)


if __name__ == "__main__":
    unittest.main()
