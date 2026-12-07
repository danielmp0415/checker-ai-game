from dataclasses import dataclass

import pygame
from constantes import FILAS, COLUMNAS, TAMANO_CASILLA, ROJO, AZUL, MARRON_CLARO, MARRON_OSCURO
from ficha import Ficha


@dataclass(frozen=True)
class Jugada:
    """Una jugada ya hecha, para poder mostrarla en pantalla.

    capturadas: ((fila, columna, color, era_reina), ...) en el orden en que se saltaron.
    """
    origen: tuple
    destino: tuple
    capturadas: tuple = ()

    def recorrido(self):
        """Casillas por las que pasa la ficha: origen, cada aterrizaje de la cadena y destino."""
        casillas = [self.origen]
        fila, columna = self.origen
        for fila_capturada, columna_capturada, *_ in self.capturadas:
            # Cada salto aterriza justo al otro lado de la ficha capturada
            fila, columna = 2 * fila_capturada - fila, 2 * columna_capturada - columna
            casillas.append((fila, columna))
        if not self.capturadas:
            casillas.append(self.destino)
        return casillas


class Tablero:
    """Estado del tablero. Las casillas vacias valen None."""

    # Pesos de la evaluacion (positivo = bueno para AZUL, la IA)
    VALOR_FICHA = 1.0
    VALOR_REINA = 1.5
    BONO_AVANCE = 0.05      # por cada fila que avanza una ficha normal
    BONO_ULTIMA_FILA = 0.1  # fichas que se quedan en casa impiden que el rival corone
    BONO_CENTRO = 0.05      # control del centro del tablero

    def __init__(self):
        self.tablero = []
        self.rojas_restantes = self.azules_restantes = 0
        self.reinas_rojas = self.reinas_azules = 0
        self.ultima_jugada = None  # Jugada que produjo este tablero (la rellena la IA)
        self.crear_tablero()

    def crear_tablero(self):
        for fila in range(FILAS):
            self.tablero.append([])
            for columna in range(COLUMNAS):
                ficha = None
                if (fila + columna) % 2 == 1:  # Solo se juega en las casillas oscuras
                    if fila < 3:
                        ficha = Ficha(fila, columna, AZUL)
                        self.azules_restantes += 1
                    elif fila > 4:
                        ficha = Ficha(fila, columna, ROJO)
                        self.rojas_restantes += 1
                self.tablero[fila].append(ficha)

    def copiar(self):
        nuevo = Tablero.__new__(Tablero)
        nuevo.rojas_restantes = self.rojas_restantes
        nuevo.azules_restantes = self.azules_restantes
        nuevo.reinas_rojas = self.reinas_rojas
        nuevo.reinas_azules = self.reinas_azules
        nuevo.ultima_jugada = None
        nuevo.tablero = [[ficha.copiar() if ficha else None for ficha in fila] for fila in self.tablero]
        return nuevo

    # ------------------------------------------------------------------
    # Dibujo
    # ------------------------------------------------------------------
    def dibujar_casillas(self, ventana):
        ventana.fill(MARRON_OSCURO)
        for fila in range(FILAS):
            for columna in range(fila % 2, COLUMNAS, 2):
                rect = (columna * TAMANO_CASILLA, fila * TAMANO_CASILLA, TAMANO_CASILLA, TAMANO_CASILLA)
                pygame.draw.rect(ventana, MARRON_CLARO, rect)

    def dibujar(self, ventana):
        self.dibujar_casillas(ventana)
        for fila in self.tablero:
            for ficha in fila:
                if ficha:
                    ficha.dibujar(ventana)

    # ------------------------------------------------------------------
    # Consultas y cambios de estado
    # ------------------------------------------------------------------
    def evaluar(self):
        puntos = 0
        for fila in self.tablero:
            for ficha in fila:
                if not ficha:
                    continue
                if ficha.reina:
                    valor = self.VALOR_REINA
                else:
                    # AZUL avanza hacia abajo (fila 7), ROJO hacia arriba (fila 0)
                    avance = ficha.fila if ficha.color == AZUL else FILAS - 1 - ficha.fila
                    valor = self.VALOR_FICHA + self.BONO_AVANCE * avance
                    if avance == 0:
                        valor += self.BONO_ULTIMA_FILA
                if 3 <= ficha.fila <= 4 and 2 <= ficha.columna <= 5:
                    valor += self.BONO_CENTRO
                puntos += valor if ficha.color == AZUL else -valor
        return puntos

    def obtener_ficha(self, fila, columna):
        return self.tablero[fila][columna]

    def obtener_todas_fichas(self, color):
        return [ficha for fila in self.tablero for ficha in fila if ficha and ficha.color == color]

    def mover(self, ficha, fila, columna):
        self.tablero[ficha.fila][ficha.columna], self.tablero[fila][columna] =             self.tablero[fila][columna], self.tablero[ficha.fila][ficha.columna]
        ficha.mover(fila, columna)

        if fila == self._fila_coronacion(ficha.color) and not ficha.reina:
            ficha.coronar()
            if ficha.color == AZUL:
                self.reinas_azules += 1
            else:
                self.reinas_rojas += 1

    def eliminar(self, fichas):
        for ficha in fichas:
            self.tablero[ficha.fila][ficha.columna] = None
            if ficha.color == ROJO:
                self.rojas_restantes -= 1
                if ficha.reina:
                    self.reinas_rojas -= 1
            else:
                self.azules_restantes -= 1
                if ficha.reina:
                    self.reinas_azules -= 1

    def tiene_movimientos(self, color):
        return bool(self.movimientos_de_color(color))

    def ganador(self, turno=None):
        # Pierde quien se queda sin fichas, o quien no puede mover cuando le toca
        if self.rojas_restantes <= 0:
            return AZUL
        if self.azules_restantes <= 0:
            return ROJO
        if turno is not None and not self.tiene_movimientos(turno):
            return AZUL if turno == ROJO else ROJO
        return None

    # ------------------------------------------------------------------
    # Reglas de movimiento (damas clasicas)
    #  - Las fichas normales avanzan 1 casilla en diagonal hacia delante
    #    y solo capturan hacia delante.
    #  - Las reinas se mueven y capturan 1 casilla en las 4 diagonales.
    #  - Capturar es obligatorio, y una cadena de saltos se completa entera.
    #  - Si una ficha normal llega a la fila de coronacion capturando,
    #    se corona y el turno termina ahi.
    # ------------------------------------------------------------------
    DIRECCIONES_TODAS = ((-1, -1), (-1, 1), (1, -1), (1, 1))
    DIRECCIONES_ADELANTE = {ROJO: ((-1, -1), (-1, 1)), AZUL: ((1, -1), (1, 1))}

    def _direcciones(self, ficha):
        return self.DIRECCIONES_TODAS if ficha.reina else self.DIRECCIONES_ADELANTE[ficha.color]

    @staticmethod
    def _dentro(fila, columna):
        return 0 <= fila < FILAS and 0 <= columna < COLUMNAS

    @staticmethod
    def _fila_coronacion(color):
        return 0 if color == ROJO else FILAS - 1

    def _movimientos_simples(self, ficha):
        movimientos = {}
        for df, dc in self._direcciones(ficha):
            fila, columna = ficha.fila + df, ficha.columna + dc
            if self._dentro(fila, columna) and self.tablero[fila][columna] is None:
                movimientos[(fila, columna)] = []
        return movimientos

    def _capturas(self, ficha):
        """Devuelve {destino_final: [fichas capturadas]} de todas las cadenas completas."""
        capturas = {}
        direcciones = self._direcciones(ficha)
        corona = self._fila_coronacion(ficha.color)

        def buscar(fila, columna, saltadas):
            puede_seguir = False
            # Una ficha normal que acaba de coronar no sigue saltando
            if ficha.reina or not saltadas or fila != corona:
                for df, dc in direcciones:
                    f_medio, c_medio = fila + df, columna + dc
                    f_dest, c_dest = fila + 2 * df, columna + 2 * dc
                    if not self._dentro(f_dest, c_dest):
                        continue
                    medio = self.tablero[f_medio][c_medio]
                    destino = self.tablero[f_dest][c_dest]
                    # La casilla de salida cuenta como vacia (la ficha ya la ha dejado)
                    if (medio and medio.color != ficha.color and medio not in saltadas
                            and (destino is None or destino is ficha)):
                        puede_seguir = True
                        buscar(f_dest, c_dest, saltadas + [medio])
            if saltadas and not puede_seguir:
                anterior = capturas.get((fila, columna))
                if anterior is None or len(saltadas) > len(anterior):
                    capturas[(fila, columna)] = saltadas

        buscar(ficha.fila, ficha.columna, [])
        return capturas

    def movimientos_de_color(self, color):
        """Lista de (ficha, destino, saltadas) legales para 'color'.

        Si alguna ficha puede capturar, solo se devuelven capturas.
        """
        fichas = self.obtener_todas_fichas(color)
        capturas = [(ficha, destino, saltadas)
                    for ficha in fichas
                    for destino, saltadas in self._capturas(ficha).items()]
        if capturas:
            return capturas
        return [(ficha, destino, [])
                for ficha in fichas
                for destino in self._movimientos_simples(ficha)]

    def obtener_movimientos_validos(self, ficha):
        return {destino: saltadas
                for f, destino, saltadas in self.movimientos_de_color(ficha.color)
                if f is ficha}
