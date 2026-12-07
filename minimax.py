import random
import pygame
from constantes import AZUL, ROJO
from tablero import Jugada

VICTORIA = 1000   # Valor de ganar: mayor que cualquier ventaja de material
EPS = 1e-6        # Tolerancia para comparar evaluaciones (son decimales)


def mejor_movimiento(tablero, profundidad):
    """Busca la mejor jugada para la IA (AZUL).

    Devuelve (valor, nuevo_tablero). Si hay varias jugadas igual de buenas
    elige una al azar, para que la IA no juegue siempre igual.
    nuevo_tablero es None si la IA no tiene ningun movimiento.
    """
    hijos = obtener_todos_los_movimientos(tablero, AZUL)
    if not hijos:
        return -(VICTORIA + profundidad), None

    mejor = float('-inf')
    empatados = []
    for hijo in hijos:
        pygame.event.pump()  # Evita que Windows marque la ventana como "No responde"
        # Ventana (mejor - EPS, inf): las jugadas peores se podan, pero las que
        # empatan con la mejor se calculan con su valor exacto.
        valor = minimax(hijo, profundidad - 1, mejor - EPS, float('inf'), False)
        if valor > mejor + EPS:
            mejor = valor
            empatados = [hijo]
        elif valor > mejor - EPS:
            empatados.append(hijo)

    return mejor, random.choice(empatados)


def minimax(posicion, profundidad, alfa, beta, max_jugador):
    """Minimax con poda alfa-beta. Devuelve solo la evaluacion de la posicion.

    max_jugador=True significa que le toca mover a AZUL (la IA).
    Las victorias valen mas cuanto antes llegan (se suma la profundidad restante).
    """
    if posicion.rojas_restantes <= 0:
        return VICTORIA + profundidad
    if posicion.azules_restantes <= 0:
        return -(VICTORIA + profundidad)
    if profundidad == 0:
        return posicion.evaluar()

    color = AZUL if max_jugador else ROJO
    hijos = obtener_todos_los_movimientos(posicion, color)
    if not hijos:
        # Quien no puede mover cuando le toca, pierde
        return -(VICTORIA + profundidad) if max_jugador else VICTORIA + profundidad

    if max_jugador:
        mejor = float('-inf')
        for hijo in hijos:
            mejor = max(mejor, minimax(hijo, profundidad - 1, alfa, beta, False))
            alfa = max(alfa, mejor)
            if alfa >= beta:
                break  # El rival nunca permitira llegar aqui: poda
        return mejor
    else:
        mejor = float('inf')
        for hijo in hijos:
            mejor = min(mejor, minimax(hijo, profundidad - 1, alfa, beta, True))
            beta = min(beta, mejor)
            if alfa >= beta:
                break
        return mejor


def simular_movimiento(ficha, destino, tablero, saltadas):
    tablero.mover(ficha, destino[0], destino[1])
    if saltadas:
        tablero.eliminar(saltadas)
    return tablero


def obtener_todos_los_movimientos(tablero, color):
    """Devuelve los tableros resultantes de cada jugada posible de 'color'.

    Las capturas (sobre todo las multiples) van primero: asi la poda
    alfa-beta encuentra antes las buenas jugadas y descarta mas ramas.
    """
    jugadas = sorted(tablero.movimientos_de_color(color), key=lambda jugada: len(jugada[2]), reverse=True)

    movimientos = []
    for ficha, destino, saltadas in jugadas:
        tablero_temporal = tablero.copiar()
        ficha_temporal = tablero_temporal.obtener_ficha(ficha.fila, ficha.columna)
        simular_movimiento(ficha_temporal, destino, tablero_temporal, saltadas)
        # Se guarda la jugada para poder mostrar en pantalla lo que ha hecho la IA
        tablero_temporal.ultima_jugada = Jugada(
            origen=(ficha.fila, ficha.columna),
            destino=destino,
            capturadas=tuple((s.fila, s.columna, s.color, s.reina) for s in saltadas))
        movimientos.append(tablero_temporal)
    return movimientos
