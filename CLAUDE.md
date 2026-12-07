# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Proyecto

Juego de damas en Python + pygame-ce: el humano juega con ROJO contra una IA minimax (AZUL). Todo el código, los identificadores, los comentarios y los textos están en español: mantenlo así.

## Comandos

```
pip install -r requirements.txt                              # pygame-ce
python main.py                                               # jugar
python -m unittest discover -s tests                         # todas las pruebas (~3 s, sin ventana)
python -m unittest discover -s tests -p test_tablero.py      # un archivo
cd tests && python -m unittest test_tablero.TestReglas.test_captura_obligatoria   # una prueba
```

No hay linter ni paso de build configurados.

## Arquitectura

Flujo: `main.main()` crea la `Pantalla` → `menu.elegir_dificultad(pantalla, reloj)` (devuelve `(nombre, profundidad)` o `None`) → bucle de partida. En el bucle, cuando `juego.turno == AZUL`, se llama a `minimax.mejor_movimiento()` de forma síncrona y el resultado se aplica con `Juego.movimiento_ia()`.

**Convenciones del modelo de datos que afectan a varios archivos:**
- Los colores `ROJO` y `AZUL` de `constantes.py` son a la vez el color de dibujo y la identidad del jugador. Se usan en las reglas, en los turnos y en `ganador()`.
- AZUL empieza en las filas 0-2 y avanza hacia abajo, hasta la fila 7. ROJO avanza hacia arriba, hasta la fila 0. La IA evalúa desde el punto de vista de AZUL: un valor positivo es bueno para la IA.
- En `Tablero.tablero` (una matriz 8x8), las casillas vacías son `None` y las ocupadas tienen una `Ficha`, que siempre es verdadera en un `if`. Comprueba con `if ficha:` o `is None`, no con `0`.
- `Tablero` guarda contadores incrementales: `rojas_restantes`, `azules_restantes`, `reinas_rojas` y `reinas_azules`. Solo los actualizan `mover()` y `eliminar()`, y `copiar()` los copia. Si montas una posición a mano, tienes que ajustarlos tú (en las pruebas lo hace `tablero_con`).
- `Juego.movimiento_ia()` sustituye el objeto `Tablero` entero por la copia que devuelve la IA. Por eso cualquier referencia a una `Ficha` anterior deja de ser válida, y `cambiar_turno()` borra `seleccionada`.

**Reglas** (damas clásicas, elegidas en lugar de las españolas con reina voladora). Toda la lógica está en la segunda mitad de `tablero.py`:
- `movimientos_de_color(color)` es la fuente de verdad y devuelve una lista de `(ficha, destino, saltadas)`. Aquí se aplica la captura obligatoria: si existe alguna captura, solo se devuelven capturas.
- `obtener_movimientos_validos(ficha)` filtra esa lista para una ficha y la devuelve como `{destino: saltadas}`. La interfaz la usa para dibujar y mover.
- `_capturas()` busca recursivamente cadenas completas, nunca a medias. Las fichas saltadas siguen en el tablero hasta el final de la cadena y no se pueden saltar dos veces. La casilla de salida cuenta como vacía, así que una reina puede acabar donde empezó. Si una ficha normal llega a la fila de coronación, la cadena termina ahí.
- Si dos cadenas acaban en el mismo destino, solo se guarda la que come más fichas, porque el diccionario usa el destino como clave.
- `ganador(turno)`: pierde quien no tiene fichas o quien no puede mover cuando le toca. Sin `turno`, solo cuenta fichas.

**IA** (`minimax.py`):
- `mejor_movimiento()` es la raíz. Busca con la ventana `(mejor - EPS, inf)` para obtener valores exactos de todas las jugadas empatadas con la mejor, y luego elige una de ellas al azar.
- `minimax()` aplica la poda alfa-beta y devuelve solo el valor.
- Una victoria vale `±(VICTORIA + profundidad)`, así la IA prefiere ganar antes.
- Las jugadas hijas se generan con `Tablero.copiar()` (no `deepcopy`) y se ordenan de más a menos capturas para que la poda funcione mejor.
- Los pesos de `evaluar()` son constantes de la clase `Tablero`.
- En la raíz se llama a `pygame.event.pump()` para que la ventana no aparezca como "No responde".
- `obtener_todos_los_movimientos()` guarda en cada tablero hijo `ultima_jugada`, una `tablero.Jugada` con origen, destino y fichas capturadas en orden de salto. `Jugada.recorrido()` reconstruye las casillas de la cadena a partir de esos datos. `Juego.movimiento_ia()` la copia en `juego.ultima_jugada_ia`, que se dibuja en cian y se borra cuando el jugador mueve. `copiar()` la pone a `None`.
- Los niveles de dificultad (las profundidades) están en `menu.DIFICULTADES`. Si añades un nivel, añade también su tecla en `menu.TECLAS`.

**Ventana y panel** (`pantalla.py`, `panel.py`):
- Nada dibuja directamente en la ventana. Todo va a `pantalla.lienzo`, que mide 800 de alto y tiene un ancho variable, calculado para tener la misma forma que la ventana. Ese ancho está entre `800 + PANEL_MINIMO` y `800 + PANEL_MAXIMO`.
- `pantalla.rect_tablero` es la zona del tablero, de 800×800 a la izquierda. `pantalla.rect_panel` es el resto.
- `Pantalla.presentar()` escala el lienzo a la ventana y, para el siguiente frame, vuelve a calcular el ancho del lienzo, que crea de nuevo si ha cambiado. Por eso no hay que guardar referencias a `pantalla.lienzo` entre frames, y hay que usar `presentar()` en lugar de `pygame.display.update()`.
- Las posiciones del ratón (`evento.pos` y `pygame.mouse.get_pos()`) van en coordenadas de la ventana y hay que pasarlas por `pantalla.a_lienzo()`, que devuelve `None` si el clic cae en las bandas negras.
- `Juego` dibuja en su propia superficie de 800×800 (`superficie_tablero` en `main`), que luego se copia en `rect_tablero`. Después `panel.dibujar_panel()` dibuja el panel con el tiempo (`Juego.tiempo_ms()`, que se para con `terminar()`), los movimientos (`Juego.movimientos`, uno por color) y los contadores del tablero.
- El menú dibuja `panel.dibujar_fondo(..., con_titulo=False)` y centra los botones en el ancho actual del lienzo: `menu._rects_botones(ancho)`.
- `panel.py` guarda en caché las fuentes, el degradado y la corona pequeña. Las fuentes se recrean solas si pygame se ha cerrado y vuelto a abrir.
- La ventana se abre con el 85 % del alto del escritorio y el panel a `PANEL_IDEAL`, porque en pantallas de 1366×768 una ventana de 800 de alto deja la barra de título fuera de la pantalla.


El nombre del juego («Checker AI Game») está en `constantes.TITULO`, y lo usan el título de la ventana, el menú y el panel. El panel reduce el tamaño de letra del título hasta que cabe en su ancho.

`constantes.py` dibuja la corona de las reinas al importarse con `dibujar_corona()`, usando solo primitivas de pygame y ninguna imagen. Por eso importar cualquier módulo del juego requiere pygame. El panel usa la misma función para dibujar su icono pequeño.

## Pruebas

- Usan `unittest` y SDL con el driver `dummy`, así que no se abre ninguna ventana.
- Cada archivo de prueba debe importar primero `utilidades`, que configura el entorno, añade la raíz al `sys.path` e inicializa pygame.
- `tablero_con((fila, col, color[, reina]), ...)` monta posiciones y ajusta los contadores.
- `main.main()` termina llamando a `pygame.quit()`. Por eso las pruebas que lo ejecutan reinician pygame en `tearDown`, y las demás usan `pygame.display.get_surface()` en lugar de guardar una referencia a la ventana.
- Las pruebas que simulan clics usan `ventana_sin_escala()`, que hace que `pantalla.tamano_inicial` devuelva `(800 + PANEL_IDEAL, 800)`. Así la escala es 1 y las coordenadas de la ventana coinciden con las del lienzo.
- Los eventos de ratón y teclado se simulan sustituyendo `pygame.event.get` (ver `eventos_simulados` en `tests/test_juego.py`).
- `tests/test_ia.py` comprueba que la poda alfa-beta da el mismo valor que un minimax completo. Si cambias cómo se puntúan los finales de partida en `minimax.py`, actualiza también `minimax_sin_poda`.
