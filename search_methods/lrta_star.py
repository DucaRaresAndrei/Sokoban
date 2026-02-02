import random
from search_methods.solver import Solver

class LRTASolver(Solver):
    """
    Implementarea algoritmului LRTA*
        - isi modifica euristica in timp ce exploreaza(decide pas cu pas)
    """

    def __init__(self, _map, h_fun):
        super().__init__(_map)

        # Dictionar ce memoreaza:
        #   - cheia: string(celula/cutie/player)
        #   - valoarea: estimarea invatata(costul minim estimat de la stare la solutie)
        self.H = {}

        # Functia euristica aleasa
        self.h_fun = h_fun

        # Seed fix pentru rezultate determinate
        random.seed(0)             #   pentru determinism


    def h(self, state):
        """
        Intoarce valoarea euristica pentru o stare
        Daca nu exista in dictionar, o calculeaza prin euristica aleasa
        """

        # transformam starea in string
        key = str(state)

        # verificam daca e prima data cand trecem prin ea
        if key not in self.H:
            self.H[key] = self.h_fun(state)

        return self.H[key]
    

    def solve(self, max_iter=50_000):
        """
        Parcurge cel mult 50000 de mutari

        Si returneaza:
            - solved: True/False - s-a ajuns sau nu la stare finala
            - moves: numarul de miscari efectuate
            - pulls: numarul de trageri ale unei cutii
            - explored: numarul de stari prin care s-a trecut
            - trace: ruta de stari parcurse de algoritm
        """

        # Starea de start
        current = self.map.copy() # copie pentru a pastra harta intacta
        trace   = [current.copy()]

        # Parcurgem pe rand starile
        for it in range(max_iter):

            # Verificam daca e stare finala
            if current.is_solved():
                return True, it, current.undo_moves, current.explored_states, trace

            # Generam vecinii(mutarile pe care le putem face)
            neighbours = current.get_neighbours()
            if not neighbours:
                # blocaj – intoarcem ce am parcurs
                return False, it, current.undo_moves, current.explored_states, trace

            # Selectam cea mai buna miscare
            min_f = float("inf")
            best  = [] # lista celor cu f minim

            for n in neighbours:
                f = 1 + self.h(n)
                if f < min_f:
                    min_f = f
                    best  = [n]
                elif f == min_f:
                    best.append(n)

            # tie-break pentru determinism
            best_state = sorted(best, key=lambda s: str(s))[0]

            # Actualizam H(s) invatat
            self.H[str(current)] = min_f

            # Avansam prin starea selectata
            current = best_state
            trace.append(current.copy())

        # Nu am gasit solutia in max_iter mutari
        return False, max_iter, current.undo_moves, current.explored_states, trace