from collections import deque
from functools import lru_cache
import math

# ______________________________________________________________

# Distanta Manhattan intre doua celule
def manhattan(p1, p2):
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

def manhattan_heur(state):
    """
        - Pentru fiecare cutie alege cea mai apropiata tinta
    care nu a fost deja luata de alta cutie
        - Adauga distanta minima de la player la oricare cutie,
    pentru a favoriza miscarea spre cea mai utila cutie.

    Euristica nu neaparat consistenta. (bazata pe asignare greedy)
    """

    # pozitia player-ului
    player = (state.player.x, state.player.y)

    # pozitiile cutiilor
    boxes  = [(b.x, b.y) for b in state.boxes.values()]

    # lista tintelor
    targets= state.targets
    remaining_tgts = targets[:]

    # costuri intre cutii si tinte:
    cost_bt = 0
    for b in boxes:
        # calculam distanta Manhattan intre cutie si fiecare tinta libera
        dists = [(manhattan(b, t), t) for t in remaining_tgts]

        # alegem cea mai apropiata tinta
        d, tbest = min(dists, key=lambda x: x[0])

        cost_bt += d
        remaining_tgts.remove(tbest) # tinta nu mai este libera

    # cost intre player si cea mai apropiata cutie
    dists_pb = [manhattan(player, b) for b in boxes]
    cost_pb = min(dists_pb) if dists_pb else 0 # daca nu mai exista cutii, este 0

    return cost_bt + cost_pb # valoarea euristicii

# ______________________________________________________________

def _bfs_static(key):
    """
    Pornim din toate tintele cu distanta 0
    si construim distanta minima pana la fiecare celula accesibila
    """

    h, w, walls, targets = key
    walls   = set(walls)
    targets = list(targets)

    dist = {} # rezultatul final
    q = deque() # coada BFS

    # Initializam sursele
    for t in targets:
        dist[t] = 0
        q.append(t)

    # 4 directii
    dirs = [(1,0), (-1,0), (0,1), (0,-1)]

    while q:
        x, y = q.popleft()
        for dx, dy in dirs:
            nx, ny = x + dx, y + dy

            # in interior + nu e perete
            if 0 <= nx < h and 0 <= ny < w and (nx,ny) not in walls:

                # daca inca e nevizitat
                if (nx,ny) not in dist:
                    dist[(nx,ny)] = dist[(x,y)] + 1 # crestem distanta
                    q.append( (nx,ny) )
    return dist

# optimizare pentru a sti rezultatul atunci cand
# apelam funtia cu aceleasi argumente
@lru_cache(maxsize=None)
def _precompute_distances(state):
    """
    Memoreaza dictionarul dist[(x,y)] = distanta reala
    pana la cel mai apropiat target, fara a depinde de pozitia
    jucatorului sau a cutiilor (doar pereti si tinte)
    """
    h, w    = state.length, state.width
    walls   = set(state.obstacles)
    targets = state.targets

    # cheia cache-ului contine doar informatia statica
    key_static = (h, w, tuple(sorted(walls)), tuple(sorted(targets)))
    return _bfs_static(key_static)

def bfs_heur(state):
    """
    Calculam suma celor mai scurte distante de la fiecare cutie
    la cea mai apropiata tinta + distanta Manhattan player-cutie.

        - Distantele celula-tinta se calculeaza cu un BFS care
    pleaca simultan din toate tintele.
        - Rezultatul BFS-ului este memorat in cache (se calculeaza
    o singura data per harta)
    """
    dist = _precompute_distances(state)

    # costul total intre cutii si tinte
    boxes   = [ (b.x, b.y) for b in state.boxes.values() ]
    targets_cost = sum( dist.get(pos, math.inf) for pos in boxes )

    # Daca cel putin o cutie nu are drum catre vreo tinta, returnam un
    # numar mare pentru ca nodul sa nu mai fie prioritar(posibil dead-lock)
    if math.isinf(targets_cost):
        return 10_000

    # distanta intre player si cutia cea mai apropiata
    px, py = state.player.x, state.player.y
    d_player = min( abs(px-bx) + abs(py-by) for bx,by in boxes )

    return targets_cost + d_player

# ______________________________________________________________

def nearest_heuristic(state):
    """
    Pentru fiecare cutie luam distanta Manhattan pana la
    cel mai apropiat target si le adunam

        - Nu ia in calcul pereti(mai ieftina, dar mai aproximativa)
        - Nu tine cont de distanta player-cutie (poate oscila)
    """
    box_positions = [(box.x, box.y) for box in state.boxes.values()]
    target_positions = state.targets

    total = 0

    for box in box_positions:
        # Calculam distanta Manhattan pana la fiecare tinta
        # si o alegem pe cea mai mica
        d = min(abs(box[0] - target[0]) + abs(box[1] - target[1])
                for target in target_positions)
        
        total += d

    return total
