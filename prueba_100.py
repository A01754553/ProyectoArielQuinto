# Juega 100 partidas contra el aleatorio en varios tamaños de tablero y
# solo imprime cuántas gana cada jugador (sin dibujar los tableros).

import contextlib
import io
from dagor import JuegoOrugas, JugadorOrugasAleatorio
from equipo5 import JugadorOrugasEquipo5

TAMANOS = [(4, 4), (4, 10), (6, 6), (5, 8), (8, 8), (10, 10)]

if __name__ == '__main__':
    for renglones, columnas in TAMANOS:
        juego = JuegoOrugas(
            JugadorOrugasEquipo5('Equipo 5'),
            JugadorOrugasAleatorio('RandomBoy'),
            renglones, columnas)
        with contextlib.redirect_stdout(io.StringIO()):   # silencia dagor
            resultado = juego.inicia(veces=100, delta_max=2)
        print(f'{renglones}x{columnas}: {resultado}')