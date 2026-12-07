import pygame
from constantes import TAMANO_CASILLA, GRIS, CORONA


class Ficha:
    RELLENO = 15
    BORDE = 2

    def __init__(self, fila, columna, color):
        self.fila = fila
        self.columna = columna
        self.color = color
        self.reina = False
        self.x = 0
        self.y = 0
        self.calcular_posicion()

    def calcular_posicion(self):
        """Centro de la ficha en pixeles."""
        self.x = TAMANO_CASILLA * self.columna + TAMANO_CASILLA // 2
        self.y = TAMANO_CASILLA * self.fila + TAMANO_CASILLA // 2

    def coronar(self):
        self.reina = True

    def dibujar(self, ventana):
        radio = TAMANO_CASILLA // 2 - self.RELLENO
        pygame.draw.circle(ventana, GRIS, (self.x, self.y), radio + self.BORDE)
        pygame.draw.circle(ventana, self.color, (self.x, self.y), radio)
        if self.reina:
            ventana.blit(CORONA, (self.x - CORONA.get_width() // 2, self.y - CORONA.get_height() // 2))

    def mover(self, fila, columna):
        self.fila = fila
        self.columna = columna
        self.calcular_posicion()

    def copiar(self):
        # Copia rapida (mucho mas barata que deepcopy) para que la IA simule jugadas
        nueva = Ficha.__new__(Ficha)
        nueva.__dict__.update(self.__dict__)
        return nueva

    def __repr__(self):
        tipo = 'Reina' if self.reina else 'Ficha'
        return f"{tipo}({self.fila}, {self.columna}, {self.color})"
