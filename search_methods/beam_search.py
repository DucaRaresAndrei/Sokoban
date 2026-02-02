import heapq, time, random
from sokoban.map import Map

class BeamNode:
    """
    Nod folosit in fascicul beam.

    Retinem:
        - starea de tip Map
        - g: cost de la radacina
        - h: valoarea euristica
        - f = g + h  (pentru sortare sau selectionare)
        - parent: nodul parinte, pentru refacerea traseului
        - move: miscarea care a generat nodul
    """

    #__slots__ = ('state', 'g', 'h', 'f', 'parent', 'move')

    def __init__(self, state: Map, g: int, h: int,
                 parent: 'BeamNode' = None, move: int = None):
        self.state  = state
        self.g      = g
        self.h      = h
        self.f      = g + h
        self.parent = parent
        self.move   = move

    # Functie de comparare in heap:
    # triere dupa f, apoi dupa h
    def __lt__(self, other):
        if self.f != other.f: 
            return self.f < other.f
        return self.h < other.h # tie-break


class BeamSolver:
    """
    Implementarea algoritmului Beam Search cu:
        - fascicul de dimensiune fixa k
        - set "closed": nu mai extindem o stare deja extinsa
        - dictionar "seen": retinem cel mai mic cost gasit pentru o stare
        - filtru de dead-lock: cutie blocata langa pereti
    """
    def __init__(self, init_map: Map, h_fun, k=50):
        self.root_map = init_map
        self.h_fun    = h_fun
        self.k        = k
        random.seed(0)


    # Detectam blocaje simple: o cutie pozitionata intr-un colt
    # care nu este pe o tinta => stare pierduta
    @staticmethod
    def _is_deadlock(state: Map) -> bool:
        # Salvam coordonatele obstacolelor
        walls = set(state.obstacles)

        # Salvam coordonatele tintelor
        tgts  = set(state.targets)

        # Verificam pentru ficeare cutie
        for b in state.boxes.values():
            pos = (b.x, b.y)

            if pos in tgts:
                continue # cutia e pe target

            up    = (b.x + 1, b.y) in walls
            down  = (b.x - 1, b.y) in walls
            left  = (b.x, b.y - 1) in walls
            right = (b.x, b.y + 1) in walls

            # Daca cutia e intr-un colt, este blocaj
            if (up or down) and (left or right):
                return True
            
        # Nicio cutie nu e blocata
        return False
    

    def _reconstruct(self, node: BeamNode):
        """
        Reconstruim traseul parcurs, de la radacina pana la nodul curent
        """

        seq = []
        while node:
            seq.append(node.state.copy())
            node = node.parent
        return list(reversed(seq))
    

    def solve(self, max_iter=50_000):
        """
        Parcurge cel mult 50000 de mutari

        Si returneaza:
            - solved: True/False - s-a ajuns sau nu la stare finala
            - moves: numarul de miscari efectuate
            - pulls: numarul de trageri ale unei cutii
            - explored: numarul de stari prin care s-a trecut
            - trace: ruta de stari parcurse de algoritm
            - runtime: timpul de executie
        """
        t0 = time.time()

        # Nodul radacina
        root  = BeamNode(self.root_map.copy(), 0, self.h_fun(self.root_map))

        # fasciculul curent (lista de noduri)
        beam  = [root]

        # stari deja extinse
        closed = set()

        # cost minim gasit pentru fiecare stare
        seen   = {str(root.state): 0}

        explored = 0

        # Parcurgem pe rand starile
        for it in range(max_iter):

            # Verificam daca vreo stare din fascicul este solutie
            for n in beam:
                # Daca gasim solutia, reconstruim traseul si returnam informatiile
                if n.state.is_solved():
                    trace = self._reconstruct(n)
                    return True, n.g, n.state.undo_moves, explored, trace, time.time() - t0

            # Lista de candidati pentru urmatorul fascicul
            cand = []

            # Extindem nodurile din fasciculul curent
            for n in beam:
                s_key = str(n.state)

                if s_key in closed:
                    continue # deja extinsa la un nivel anterior

                closed.add(s_key)

                # Generam vecinii(mutarile pe care le putem face)
                for mv in n.state.filter_possible_moves():
                    child = n.state.copy()
                    child.apply_move(mv) # aplicam mutarea pentru a obtine noua stare

                    explored += 1

                    # Verificam daca noua stare este un deadlock, caz in care o ignoram
                    if self._is_deadlock(child):
                        continue

                    c_key = str(child)
                    g_new = n.g + 1 # noul cost(de la radacina pana la nodul curent)

                    # Verificam daca am mai intalnit starea, cu un cost mai mic sau egal,
                    # caz in care nu o vom pastra
                    if c_key in seen and g_new >= seen[c_key]:
                        continue

                    seen[c_key] = g_new # actualizam noul cost in dictionar

                    # Cream nodul corespunzator copilului
                    node = BeamNode(child, g_new, self.h_fun(child), n, mv)

                    # Adaugam nodul copil in lista de candidati
                    cand.append(node)

            # Dupa ce am extins fasciculul curent, verificam daca nu s-a generat
            # niciun candidat, caz in care fasciculul nu e de folos
            if not cand:
                break

            # Selectam cei mai buni k candidati
            best_k = heapq.nsmallest(self.k, cand)
            beam   = best_k # noul fascicul devine lista selectata

        # Daca nu s-a gasit solutia, luam cel mai bun nod ramas
        best = min(beam, key=lambda n: n.f)
        trace = self._reconstruct(best)
        return False, best.g, best.state.undo_moves, explored, trace, time.time() - t0
