# Checker AI Game

**English** · [Español](#español)

A checkers game in Python and pygame: you play the **red** pieces against an AI that plays the **blue** ones, using minimax search with alpha-beta pruning.

![A game in progress: the AI's last move is marked in cyan, with the side panel showing turn, time, difficulty, moves and pieces left](docs/partida.png)

## Features

- **Three difficulty levels**: Easy, Normal and Hard. The AI looks 2, 4 or 6 moves ahead.
- **See what the AI did**: its last move stays marked in cyan. You can see where the piece started, the path it took (through every jump of a multiple capture), where it landed, and an ✕ on every piece it captured.
- **Info panel**: whose turn it is, elapsed time, difficulty, number of moves (total and per player), and the pieces and kings each player has left.
- **Help while you play**: green dots show your legal moves, and a yellow ring marks pieces that are forced to capture.
- **A normal window**: you can move, minimize, maximize and resize it. The board and the panel adapt to any size.
- **No image files**: everything is drawn with code, including the kings' crown.

![Difficulty menu](docs/menu.png)

## Getting started

Requires Python 3 and [pygame-ce](https://pyga.me/).

```
pip install -r requirements.txt
python main.py
```

- Choose a difficulty with the mouse or with the keys **1**, **2** and **3**.
- Click a red piece, then click where you want to move it.
- When the game ends, press **R** to play again, **M** to go back to the difficulty menu, or **ESC** to quit.

## Rules (classic checkers)

- Pieces move one square diagonally forward and can only capture forward.
- A piece that reaches the last row becomes a king. Kings move and capture one square in all four diagonal directions.
- Capturing is mandatory, and a chain of jumps must be completed in full.
- If a piece is crowned while capturing, its turn ends there.
- You lose if you run out of pieces or have no legal move on your turn.

## Tests

The tests use `unittest`, which comes with Python. They don't open a window:

```
python -m unittest discover -s tests
```

The code, comments and in-game text are in Spanish.

---

## Español

Juego de damas en Python con pygame: tú juegas con las fichas **rojas** contra una IA que juega con las **azules**. La IA usa búsqueda minimax con poda alfa-beta.

### Características

- **Tres niveles de dificultad**: Fácil, Normal y Difícil. La IA mira 2, 4 o 6 jugadas por delante.
- **Ves lo que hizo la IA**: su última jugada queda marcada en cian. Se ve la casilla de salida, el recorrido (pasando por cada salto de una captura múltiple), la ficha en su casilla de llegada y una ✕ sobre cada ficha que se comió.
- **Panel de información**: de quién es el turno, el tiempo de partida, la dificultad, los movimientos (total y de cada jugador) y las fichas y reinas que le quedan a cada uno.
- **Ayudas al jugar**: puntos verdes con tus movimientos posibles y un anillo amarillo en las fichas que están obligadas a comer.
- **Ventana normal**: se puede mover, minimizar, maximizar y cambiar de tamaño. El tablero y el panel se adaptan a cualquier tamaño.
- **Sin imágenes**: todo se dibuja con código, también la corona de las reinas.

### Cómo jugar

Necesitas Python 3 y [pygame-ce](https://pyga.me/).

```
pip install -r requirements.txt
python main.py
```

- Elige la dificultad con el ratón o con las teclas **1**, **2** y **3**.
- Haz clic en una ficha roja y luego en la casilla adonde quieras moverla.
- Al terminar la partida, pulsa **R** para jugar otra vez, **M** para volver al menú de dificultad o **ESC** para salir.

### Reglas (damas clásicas)

- Las fichas avanzan una casilla en diagonal y solo comen hacia delante.
- La ficha que llega a la última fila se corona. Las reinas se mueven y comen una casilla en las cuatro diagonales.
- Comer es obligatorio, y una cadena de saltos se completa entera.
- Si una ficha se corona comiendo, su turno termina ahí.
- Pierde quien se queda sin fichas o sin movimientos cuando le toca.

### Archivos

| Archivo | Contenido |
|---|---|
| `main.py` | Bucle principal y mensaje de fin de partida. |
| `pantalla.py` | Ventana redimensionable: el juego dibuja en un lienzo (tablero y panel) que se escala a la ventana. |
| `panel.py` | Panel lateral con el turno, el tiempo, la dificultad, los movimientos y las fichas de cada jugador. |
| `menu.py` | Menú inicial de dificultad. Los niveles se ajustan en `DIFICULTADES`. |
| `juego.py` | Turnos, selección de fichas y marcas de la última jugada de la IA. |
| `tablero.py` | Estado del tablero, reglas de movimiento y evaluación para la IA. |
| `ficha.py` | Una ficha: posición, si es reina y cómo se dibuja. |
| `minimax.py` | IA: minimax con poda alfa-beta. |
| `constantes.py` | Tamaños, colores y el dibujo de la corona de las reinas. |

### Pruebas

Usan `unittest`, que viene con Python, y no abren ninguna ventana:

```
python -m unittest discover -s tests
```

| Archivo | Qué prueba |
|---|---|
| `tests/test_tablero.py` | Reglas de movimiento, coronación, contadores y fin de partida. |
| `tests/test_ia.py` | La poda alfa-beta da el mismo resultado que un minimax completo, y la IA gana a un jugador al azar. |
| `tests/test_juego.py` | Selección de fichas, menú de dificultad, ventana escalable, panel de información y bucle principal, con eventos simulados. |
| `tests/utilidades.py` | Preparación común y `tablero_con(...)` para montar posiciones. |
