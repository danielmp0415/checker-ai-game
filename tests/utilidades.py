"""Preparacion comun de las pruebas.

Se importa al principio de cada archivo de prueba: hace que pygame funcione
sin abrir ninguna ventana y que se puedan importar los modulos del juego.
"""
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
CARPETA_PROYECTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if CARPETA_PROYECTO not in sys.path:
    sys.path.insert(0, CARPETA_PROYECTO)

import pygame  # noqa: E402

pygame.init()
VENTANA = pygame.display.set_mode((800, 800))

from constantes import ROJO, AZUL  # noqa: E402
from ficha import Ficha  # noqa: E402
from tablero import Tablero  # noqa: E402


def tablero_con(*fichas):
    """Crea un tablero vacio con las fichas indicadas.

    Cada ficha es (fila, columna, color) o (fila, columna, color, es_reina).
    Devuelve el tablero y la lista de fichas creadas, en el mismo orden.
    """
    tablero = Tablero()
    tablero.tablero = [[None] * 8 for _ in range(8)]
    creadas = []
    for datos in fichas:
        fila, columna, color = datos[:3]
        ficha = Ficha(fila, columna, color)
        ficha.reina = len(datos) > 3 and datos[3]
        tablero.tablero[fila][columna] = ficha
        creadas.append(ficha)
    tablero.rojas_restantes = sum(f.color == ROJO for f in creadas)
    tablero.azules_restantes = sum(f.color == AZUL for f in creadas)
    tablero.reinas_rojas = sum(f.color == ROJO and f.reina for f in creadas)
    tablero.reinas_azules = sum(f.color == AZUL and f.reina for f in creadas)
    return tablero, creadas
