#Authors:
#A01754553 Carlos Leonardo Gonzalez Vilchis
#A01753449 Maximiliano Arriaga Navarro

from collections import deque
from dagor import JugadorOrugas

class JugadorOrugasEquipo5(JugadorOrugas):

    type Posicion = tuple[str, tuple[tuple[str, ...], ...]]

    #la usamso para saber cuantas jugadas hacia delante ver
    PROFUNDIDAD: int = 5

    #valor para cuando tengamos posicion ganadora pero si perdemos la restamos
    VICTORIA: int = 1000

    #evalua una posicion desde nuestro puunto de vista, si ay es una posicion final, devuelve si ganamos o no.
    #en caso de que no, devuelve las casillas que alcanzamos antes que el contrario
    def heuristica(self, posicion: Posicion) -> float:
        ganador: str | None = self.triunfo(posicion)
        if ganador == self.simbolo:
            return self.VICTORIA
        if ganador is not None:
            return -self.VICTORIA
        turno: str = posicion[0]
        tablero: tuple[tuple[str, ...], ...] = posicion[1]
        rens: int = len(tablero)
        cols: int = len(tablero[0])
        otro: str = (self.contrario.simbolo if turno == self.simbolo
                     else self.simbolo)

        #localiza las cabezas de las orugas
        cabeza_turno: tuple[int, int] = (0, 0)
        cabeza_otro: tuple[int, int] = (0, 0)
        r: int
        c: int
        for r in range(rens):
            for c in range(cols):
                if tablero[r][c] == turno:
                    cabeza_turno = (r, c)
                elif tablero[r][c] == otro:
                    cabeza_otro = (r, c)

        #BFS que sale de las dos cabezas al mismo tiempo. cada casilla vacia es de quien llega primero a ella
        cola: deque[tuple[int, int, bool]] = deque()
        cola.append((cabeza_turno[0], cabeza_turno[1], True))
        cola.append((cabeza_otro[0], cabeza_otro[1], False))
        visitadas: set[tuple[int, int]] = {cabeza_turno, cabeza_otro}
        diferencia: int = 0  # casillas de quien tiene el turno - del otro
        es_turno: bool
        nr: int
        nc: int
        while cola:
            r, c, es_turno = cola.popleft()
            for nr, nc in (((r - 1) % rens, c), ((r + 1) % rens, c),
                           (r, (c - 1) % cols), (r, (c + 1) % cols)):
                if tablero[nr][nc] == ' ' and (nr, nc) not in visitadas:
                    visitadas.add((nr, nc))
                    cola.append((nr, nc, es_turno))
                    diferencia += 1 if es_turno else -1
        return diferencia if turno == self.simbolo else -diferencia

    #simula las jugadas hasta la profunidad de 5 y luego las manda a heuristica para calificarlas
    #si movemos nosostros nos quedamos con el valor mas alto, pero si mueve el contrincante nos quedamos con el mas bajo
    def __minimax(self, 
                  posicion: Posicion, 
                  profundidad: int,
                  maximizando: bool) -> float:
        
        hijos: tuple[JugadorOrugasEquipo5.Posicion, ...] = (
            self.posiciones_siguientes(posicion))
        
        if profundidad == 0 or not hijos:
            return self.heuristica(posicion)
        
        valor: float
        if maximizando:
            mejor: float = float('-inf')
            for hijo in hijos:
                valor = self.__minimax(hijo, profundidad - 1, False)
                if valor > mejor:
                    mejor = valor
            return mejor
        else:
            peor: float = float('inf')
            for hijo in hijos:
                valor = self.__minimax(hijo, profundidad - 1, True)
                if valor < peor:
                    peor = valor
            return peor

    #prueba cada tiro posible y se queda con el que tenga el mejor valor
    def tira(self, posicion: Posicion) -> Posicion:
        posibles: tuple[JugadorOrugasEquipo5.Posicion, ...] = (
            self.posiciones_siguientes(posicion))
        mejor_posicion: JugadorOrugasEquipo5.Posicion = posibles[0]
        mejor_valor: float = float('-inf')
        valor: float
        for p in posibles:
            valor = self.__minimax(p, self.PROFUNDIDAD - 1, False)
            if valor > mejor_valor:
                mejor_valor = valor
                mejor_posicion = p
        return mejor_posicion