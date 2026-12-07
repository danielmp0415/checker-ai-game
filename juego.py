import pygame
from constantes import ROJO, VERDE, AZUL, AMARILLO, CIAN, NEGRO, BLANCO, TAMANO_CASILLA
from tablero import Tablero


class Juego:
    def __init__(self, ventana):
        self.ventana = ventana
        self._iniciar()

    def _iniciar(self):
        self.seleccionada = None
        self.tablero = Tablero()
        self.turno = ROJO
        self.movimientos_validos = {}
        self.ultima_jugada_ia = None  # Se muestra en el tablero hasta que el jugador mueve
        # Datos para el panel de informacion
        self.movimientos = {ROJO: 0, AZUL: 0}
        self.inicio = pygame.time.get_ticks()
        self.fin = None

    def reiniciar(self):
        self._iniciar()

    def ganador(self):
        return self.tablero.ganador(self.turno)

    def terminar(self):
        """Para el reloj de la partida (se llama cuando hay ganador)."""
        if self.fin is None:
            self.fin = pygame.time.get_ticks()

    def tiempo_ms(self):
        """Duracion de la partida en milisegundos."""
        return (self.fin if self.fin is not None else pygame.time.get_ticks()) - self.inicio

    def dibujar(self):
        """Dibuja el estado actual sin refrescar la pantalla."""
        self.tablero.dibujar(self.ventana)
        self._dibujar_ultima_jugada_ia()
        self._dibujar_capturas_obligatorias()
        self.dibujar_movimientos_validos(self.movimientos_validos)

    def actualizar(self):
        self.dibujar()
        pygame.display.update()

    def seleccionar(self, fila, columna):
        # Si ya hay una ficha seleccionada, intentar moverla a la casilla pulsada
        if self.seleccionada and self._mover(fila, columna):
            return True

        # Si no, seleccionar (o cambiar a) otra ficha propia
        ficha = self.tablero.obtener_ficha(fila, columna)
        if ficha and ficha.color == self.turno:
            self.seleccionada = ficha
            self.movimientos_validos = self.tablero.obtener_movimientos_validos(ficha)
            return True

        self.seleccionada = None
        self.movimientos_validos = {}
        return False

    def _mover(self, fila, columna):
        if (fila, columna) not in self.movimientos_validos:
            return False
        ficha = self.tablero.obtener_ficha(fila, columna)
        # El destino debe estar vacio (o ser la casilla de salida, si una reina
        # termina una cadena de capturas donde empezo)
        if ficha and ficha is not self.seleccionada:
            return False

        saltadas = self.movimientos_validos[(fila, columna)]
        self.ultima_jugada_ia = None
        self.tablero.mover(self.seleccionada, fila, columna)
        if saltadas:
            self.tablero.eliminar(saltadas)
        self.cambiar_turno()
        return True

    def _dibujar_ultima_jugada_ia(self):
        """Marca la ultima jugada de la IA: casilla de salida, recorrido, llegada y fichas comidas."""
        jugada = self.ultima_jugada_ia
        if jugada is None:
            return
        mitad = TAMANO_CASILLA // 2

        def centro(fila, columna):
            return columna * TAMANO_CASILLA + mitad, fila * TAMANO_CASILLA + mitad

        # Capa transparente para los rellenos suaves
        capa = pygame.Surface(self.ventana.get_size(), pygame.SRCALPHA)

        # Casilla de salida resaltada
        fila, columna = jugada.origen
        capa.fill((*CIAN, 70), (columna * TAMANO_CASILLA, fila * TAMANO_CASILLA, TAMANO_CASILLA, TAMANO_CASILLA))

        # Fichas comidas: sombra de la ficha que habia
        radio = mitad - 15
        for fila, columna, color, _ in jugada.capturadas:
            pygame.draw.circle(capa, (*color, 90), centro(fila, columna), radio)
        self.ventana.blit(capa, (0, 0))

        # Recorrido de la ficha (pasa por cada salto en las capturas multiples)
        puntos = [centro(f, c) for f, c in jugada.recorrido()]
        pygame.draw.lines(self.ventana, CIAN, False, puntos, 5)
        for punto in puntos[:-1]:
            pygame.draw.circle(self.ventana, CIAN, punto, 8)

        # La ficha movida se vuelve a dibujar encima de la linea, con un anillo
        ficha_movida = self.tablero.obtener_ficha(*jugada.destino)
        if ficha_movida:
            ficha_movida.dibujar(self.ventana)
        pygame.draw.circle(self.ventana, CIAN, centro(*jugada.destino), mitad - 6, 4)

        # Una X sobre cada ficha comida (encima de todo para que se vea bien)
        brazo = radio // 2
        for fila, columna, _, _ in jugada.capturadas:
            x, y = centro(fila, columna)
            for dx in (-brazo, brazo):
                pygame.draw.line(self.ventana, NEGRO, (x - dx, y - brazo), (x + dx, y + brazo), 11)
            for dx in (-brazo, brazo):
                pygame.draw.line(self.ventana, BLANCO, (x - dx, y - brazo), (x + dx, y + brazo), 5)

    def _dibujar_capturas_obligatorias(self):
        # Marca con un anillo las fichas que estan obligadas a comer
        radio = TAMANO_CASILLA // 2 - 6
        for ficha, _, saltadas in self.tablero.movimientos_de_color(self.turno):
            if saltadas:
                pygame.draw.circle(self.ventana, AMARILLO, (ficha.x, ficha.y), radio, 4)

    def dibujar_movimientos_validos(self, movimientos):
        for fila, columna in movimientos:
            centro = (columna * TAMANO_CASILLA + TAMANO_CASILLA // 2, fila * TAMANO_CASILLA + TAMANO_CASILLA // 2)
            pygame.draw.circle(self.ventana, VERDE, centro, 15)

    def cambiar_turno(self):
        self.movimientos[self.turno] += 1  # Cuenta la jugada de quien acaba de mover
        self.seleccionada = None
        self.movimientos_validos = {}
        self.turno = AZUL if self.turno == ROJO else ROJO

    def obtener_tablero(self):
        return self.tablero

    def movimiento_ia(self, tablero):
        self.tablero = tablero
        self.ultima_jugada_ia = tablero.ultima_jugada
        self.cambiar_turno()
