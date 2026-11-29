
# Project: Adversarial Caterpillars
#
# Date: 02-Dec-2026
# Authors:
#          A01754553 Carlos Leonardo Gonzalez Vilchis
#          A01753449 Maximiliano Arriaga Navarro

from collections import deque
import time
from dagor import JugadorOrugas


class JugadorOrugasEquipo5(JugadorOrugas):

    type Posicion = tuple[str, tuple[tuple[str, ...], ...]]

    # Segundos máximos que se dedican a buscar un tiro. El límite del
    # torneo es de 2 segundos, así que queda un buen margen.
    TIEMPO_MAX: float = 1.0

    # Valor de una posición ganadora. Una posición perdedora vale lo
    # mismo, pero negativo. Es mayor que cualquier valor que devuelva el
    # conteo de territorio (como máximo 98 casillas).
    VICTORIA: int = 1000

    __limite: float
    __agotado: bool

    def __init__(self, nombre: str) -> None:
        super().__init__(nombre)
        self.__limite = 0.0
        self.__agotado = False

    # Evalúa una posición desde el punto de vista de este jugador.
    # Si la posición es terminal devuelve +VICTORIA o -VICTORIA. Si no,
    # devuelve la diferencia entre las casillas vacías a las que este
    # jugador llega antes que su contrario y las que llega el contrario
    # antes que este jugador.
    # Complejidad: O(R * C) donde R = renglones y C = columnas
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

        # Localiza las cabezas de las dos orugas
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

        # Búsqueda a lo ancho que avanza por capas desde las dos cabezas
        # a la vez. Una casilla vacía es de quien llega primero a ella.
        # Si llegan al mismo tiempo, es de quien tiene el turno.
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

    # Minimax con poda alfa-beta (listado 8.20 de KOPEC). El jugador
    # original siempre es este jugador. maximizando es True cuando el
    # turno de la posición es de este jugador.
    # Complejidad: O(b ^ d) en el peor caso, donde b <= 4 es el número
    # de tiros posibles y d es la profundidad.
    def __alfabeta(self,
                   posicion: Posicion,
                   maximizando: bool,
                   profundidad: int,
                   alfa: float,
                   beta: float) -> float:
        # Caso base: se acabó el tiempo. El valor devuelto no importa
        # porque tira descarta la profundidad que no se pudo completar.
        if time.time() > self.__limite:
            self.__agotado = True
            return 0

        # Caso base: profundidad máxima alcanzada
        if profundidad == 0:
            return self.heuristica(posicion)

        hijos: tuple[JugadorOrugasEquipo5.Posicion, ...] = (
            self.posiciones_siguientes(posicion))

        # Caso base: posición terminal. Quien tiene el turno ya no puede
        # crecer, así que pierde. Mientras más profundidad queda, más
        # pronto ocurre: conviene ganar pronto y perder tarde.
        if not hijos:
            valor: int = self.VICTORIA + profundidad
            return -valor if maximizando else valor

        # Casos recursivos
        resultado: float
        if maximizando:
            for hijo in hijos:
                resultado = self.__alfabeta(
                    hijo, False, profundidad - 1, alfa, beta)
                if self.__agotado:
                    return 0
                alfa = max(resultado, alfa)
                if beta <= alfa:
                    break
            return alfa
        else:
            for hijo in hijos:
                resultado = self.__alfabeta(
                    hijo, True, profundidad - 1, alfa, beta)
                if self.__agotado:
                    return 0
                beta = min(resultado, beta)
                if beta <= alfa:
                    break
            return beta

    # Equivalente a find_best_move() del libro: devuelve el mejor tiro
    # entre los posibles para la profundidad indicada, junto con su valor.
    def __mejor_tiro(
            self,
            posibles: list[Posicion],
            profundidad: int) -> tuple[Posicion, float]:
        mejor_valor: float = float('-inf')
        mejor_posicion: JugadorOrugasEquipo5.Posicion = posibles[0]
        for p in posibles:
            valor: float = self.__alfabeta(
                p, False, profundidad - 1, mejor_valor, float('inf'))
            if self.__agotado:
                break
            if valor > mejor_valor:
                mejor_valor = valor
                mejor_posicion = p
        return (mejor_posicion, mejor_valor)

    # Profundización iterativa (sección 8.4 de KOPEC): se busca con
    # profundidad 1, luego 2, luego 3, etc., hasta que se acabe el
    # tiempo. Se devuelve el mejor tiro de la última profundidad que se
    # alcanzó a completar.
    def tira(self, posicion: Posicion) -> Posicion:
        posibles: tuple[JugadorOrugasEquipo5.Posicion, ...] = (
            self.posiciones_siguientes(posicion))
        mejor: JugadorOrugasEquipo5.Posicion = posibles[0]
        if len(posibles) == 1:
            return mejor
        self.__limite = time.time() + self.TIEMPO_MAX
        self.__agotado = False
        libres: int = sum(ren.count(' ') for ren in posicion[1])
        try:
            for profundidad in range(1, libres + 1):
                # El mejor tiro de la profundidad anterior se prueba
                # primero para que la poda sea más efectiva
                ordenados: list[JugadorOrugasEquipo5.Posicion] = (
                    [mejor] + [p for p in posibles if p != mejor])
                candidato: JugadorOrugasEquipo5.Posicion
                valor: float
                candidato, valor = self.__mejor_tiro(ordenados, profundidad)
                if self.__agotado:
                    break
                mejor = candidato
                if valor >= self.VICTORIA:
                    break
        except Exception:
            ...
        return mejor