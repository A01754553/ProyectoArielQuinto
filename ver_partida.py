# Juega UNA partida contra el aleatorio y la va dibujando en la terminal.

from dagor import JuegoOrugas, JugadorOrugasAleatorio
from equipo5 import JugadorOrugasEquipo5

if __name__ == '__main__':
    juego = JuegoOrugas(
        JugadorOrugasEquipo5('Equipo 5'),
        JugadorOrugasAleatorio('RandomBoy'),
        5, 8)                        # 5 renglones x 8 columnas
    print(juego.inicia(veces=1, delta_max=2))