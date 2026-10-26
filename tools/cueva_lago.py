#!/usr/bin/env python3
"""El puzle del lago helado de la Cueva (como los de hielo de Pokemon: hay que pensar como cruzarlo). El lago (el del plano,
work/planos/cueva_mask.txt) ocupa la esquina de arriba a la izquierda de la camara; hay tierra abajo y a la derecha (se entra al hielo
desde cualquier punto de ella) y arriba la orilla esta cerrada salvo el paso de la salida, al que hay que llegar resbalando. Al pisar el hielo se resbala hasta chocar con una roca, un objeto o la pared, o hasta salir a tierra.
  - buscar: escalada al azar de las rocas que piden mas resbaladas para cruzar, sin atascos (desde todo sitio al que se llega se vuelve
    a tierra, con los objetos y sin ellos) y con dos objetos que obligan a desviarse; lo guarda en tools/blocks/cueva_lago.json
  - comprobar (lo que hay guardado): que se cruza en los dos sentidos, sin atascos, y cuantas resbaladas pide
Uso: python3 tools/cueva_lago.py buscar SEMILLA [PASOS] [SALIDA]  |  python3 tools/cueva_lago.py comprobar"""
import random, collections, sys, json
M = [l for l in open("work/planos/cueva_mask.txt").read().split("\n") if l]
LAKE = {(x, y) for y, row in enumerate(M) for x, c in enumerate(row) if c == "i" and x < 50}   # (el lago, tal cual en el plano)
TOP = min(y for _, y in LAKE)
OUT = "tools/blocks/cueva_lago.json"
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
def cell(x, y): return M[y][x] if 0 <= y < len(M) and 0 <= x < len(M[0]) else "#"
LAND = set(".cs")

def slide(p, d, block):                                             # (adonde se para: una casilla, "T" el paso de arriba o "L" la tierra)
    x, y = p
    while True:
        nx, ny = x + d[0], y + d[1]
        if (nx, ny) in block: return (x, y)
        if (nx, ny) in LAKE: x, y = nx, ny; continue
        if cell(nx, ny) in LAND: return "T" if ny < TOP else "L"
        return (x, y)

ENTRIES = {"T": [], "L": []}                                        # (desde tierra: la casilla de hielo que se pisa y hacia donde)
for x, y in sorted(LAKE):
    for d in DIRS:
        px, py = x - d[0], y - d[1]
        if (px, py) not in LAKE and cell(px, py) in LAND: ENTRIES["T" if py < TOP else "L"].append(((x, y), d))
KEEP = {c for c, _ in ENTRIES["T"]}                                  # (la entrada de la salida, siempre libre)

def nexts(s, block):
    if s in ("T", "L"): return [slide(c, d, block) for c, d in ENTRIES[s] if c not in block]
    return [slide(s, d, block) for d in DIRS]

def graph(block):                                                   # (todas las paradas posibles y adonde lleva cada resbalada)
    G = {"T": nexts("T", block), "L": nexts("L", block)}
    for c in LAKE - block: G[c] = nexts(c, block)
    return G

def walk(G, start):
    dist = {start: 0}; q = collections.deque([start])
    while q:
        s = q.popleft()
        for t in G.get(s, ()):
            if t not in dist: dist[t] = dist[s] + 1; q.append(t)
    return dist

def check(block):                                                   # (se cruza en los dos sentidos y nunca hay atasco) -> (desde L, desde T)
    G = graph(block); back = {}
    for s, ts in G.items():
        for t in ts: back.setdefault(t, set()).add(s)
    can = {"T", "L"}; q = collections.deque(["T", "L"])
    while q:
        t = q.popleft()
        for s in back.get(t, ()):
            if s not in can: can.add(s); q.append(s)
    fl, ft = walk(G, "L"), walk(G, "T")
    if "T" not in fl or "L" not in ft or not (set(fl) | set(ft)) <= can: return None
    return fl, ft

def score(rocks, items):
    block = rocks | set(items)
    for b in (rocks, rocks | {items[0]}, rocks | {items[1]}):      # (antes y despues de coger cada objeto)
        if not check(b): return -10 ** 6
    r = check(block)
    if not r: return -10 ** 6
    fl, ft = r; direct = fl["T"]; pen = 0
    for it in items:                                                # (hay que pararse a su lado: el objeto frena; y obliga a desviarse)
        near = [s for s in fl if isinstance(s, tuple) and abs(s[0] - it[0]) + abs(s[1] - it[1]) == 1]
        if not near: pen += 200; continue
        Gw = graph(rocks | (set(items) - {it}))
        via = min(fl[s] for s in near) + min(walk(Gw, s).get("T", 99) for s in near)
        if via <= direct + 1: pen += 100
    return direct * 10 + min(ft["L"], 6) - pen

TARGET, MAX_ROCKS = 13, 24                                          # (unas 13 resbaladas para cruzar, como un gimnasio de hielo; pocas rocas)
def goal(rocks, items):                                             # (lo que busca: cerca de TARGET resbaladas, con los objetos bien, pocas rocas)
    sc = score(rocks, items)
    if sc < -10 ** 5: return sc
    r = check(rocks | set(items)); direct = r[0]["T"]
    bad = 0 if sc > 0 and sc // 10 == direct else 1                # (score resta si un objeto no pide desviarse)
    return -abs(direct - TARGET) * 30 - max(0, len(rocks) - MAX_ROCKS) * 20 + min(r[1]["L"], 6) - bad * 500
CELLS = sorted(LAKE)
INNER = [c for c in CELLS if all((c[0] + a, c[1] + b) in LAKE for a in (-1, 0, 1) for b in (-1, 0, 1))]   # (los objetos, no en la orilla)
def search(seed, steps):
    random.seed(seed); best = None
    for restart in range(6):
        while True:
            rocks = set()
            n = random.randint(20, 26)
            while len(rocks) < n: rocks.add(random.choice(CELLS))
            items = random.sample(INNER, 2)
            rocks -= set(items) | KEEP
            sc = goal(rocks, items)
            if sc > -10 ** 5: break
        for _ in range(steps):
            r2, i2 = set(rocks), list(items)
            m = random.random()
            if m < 0.4 and r2: r2.remove(random.choice(sorted(r2)))
            if m > 0.25: r2.add(random.choice(CELLS))
            if random.random() < 0.08: i2[random.randrange(2)] = random.choice(INNER)
            r2 -= set(i2) | KEEP
            if len(r2) > MAX_ROCKS + 4: continue
            s2 = goal(r2, i2)
            if s2 >= sc: rocks, items, sc = r2, i2, s2
        if best is None or sc > best[0]: best = (sc, sorted(rocks), items)
        print(f"intento {restart}: {sc}", flush=True)
    return best

if __name__ == "__main__":
    if sys.argv[1] == "buscar":
        sc, rocks, items = search(int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 3000)
        json.dump({"rocks": [list(c) for c in rocks], "items": [list(c) for c in items], "score": sc}, open(sys.argv[4] if len(sys.argv) > 4 else OUT, "w"))
        print("guardado:", sc)
    else:
        P = json.load(open(OUT)); rocks = {tuple(c) for c in P["rocks"]}; items = [tuple(c) for c in P["items"]]
        assert score(rocks, items) > 0, "el puzle guardado no vale (atasco, no se cruza o un objeto no pide desviarse)"
        fl, ft = check(rocks | set(items))
        print(f"lago bien: {fl['T']} resbaladas para cruzar de abajo arriba, {ft['L']} de arriba abajo")
