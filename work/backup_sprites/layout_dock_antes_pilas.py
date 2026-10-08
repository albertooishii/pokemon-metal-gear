"""Plano del Muelle (36x58) medido sobre referencias/pantalla 1.png (1 casilla ~ 15.8 px de la referencia).
Dos alturas: plataforma superior y cornisa baja + agua. Al agua se entra saltando por el hueco de la barandilla;
se sale solo por la escalera. De la cornisa baja a la plataforma se pasa tumbado bajo la estructura (RACK).
Lo usan paint_dock.py y elevator_doors.py; las posiciones de eventos estan en dock_events.rb."""
W, H = 36, 58
cls = [["rock"] * W for _ in range(H)]
def fill(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): cls[y][x] = c

LATTICE  = (12, 0, 20, 3)                 # torre de celosia
GATE     = (15, 17, 4)                    # puertas del ascensor x0..x1, fila del dintel (puertas en la siguiente)
PANEL    = (18, 4)                        # panel CALL (en la pared del fondo, junto al montacargas; se usa desde (18, 5))
HAZARD   = [(x, 6) for x in (15, 16, 17)]
POOLWALL = (13, 25, 34)                   # pared norte de la balsa (con barandilla)
LEDGE    = [(x, 34) for x in (18, 19, 20, 21)]   # hueco sin barandilla: se salta al agua
LAMPS    = (15, 23)
BULKHEADS = [(4, 7, 11, 9), (1, 28, 5, 32)]      # bloques de pared: arriba-izq. y abajo-izq. (x0, y0, x1, y1)

fill(*LATTICE, "lattice")
fill(12, 5, 21, 7, "floor"); fill(GATE[0], GATE[2], GATE[1], GATE[2], "gate_top"); fill(GATE[0], GATE[2] + 1, GATE[1], GATE[2] + 1, "gate")
cls[PANEL[1]][PANEL[0]] = "panel"
fill(22, 5, 30, 7, "floor")                      # parte alta de la derecha (cajas grandes)
fill(31, 5, 31, 38, "floor")                     # borde bajo la valla de la derecha (antes la valla flotaba sobre roca)
for x in range(12, 32):                          # pared del fondo: el suelo no acaba en seco contra la roca
    if cls[4][x] == "rock": cls[4][x] = "backwall"
cls[PANEL[1]][PANEL[0]] = "panel"
fill(4, 8, 30, 33, "floor")                      # plataforma principal
fill(1, 28, 3, 33, "floor")                      # bajo el bloque de abajo-izquierda
for x0, y0, x1, y1 in BULKHEADS: fill(x0, y0, x1, y1, "bulk")
fill(4, 34, 12, 36, "floor")                     # plataforma superior junto a la balsa (izquierda)
fill(26, 34, 30, 38, "floor")                    # cornisa derecha (racion)
fill(POOLWALL[0], POOLWALL[2], POOLWALL[1], POOLWALL[2], "poolwall")
for x, y in LEDGE: cls[y][x] = "ledge"
fill(3, 37, 12, 39, "face")                      # desnivel entre plataforma y cornisa baja
fill(3, 40, 12, 44, "floor")                     # cornisa baja (aqui empieza Snake)
fill(3, 45, 12, 45, "face")                      # borde de la cornisa baja sobre el agua
STAIRS = [(11, 45), (12, 45), (11, 46), (12, 46)]   # escalera para salir del agua
for x, y in STAIRS: cls[y][x] = "stairs"
fill(13, 35, 25, 48, "water"); fill(4, 47, 12, 48, "water"); fill(3, 46, 10, 46, "water")
for y in range(49, H):                           # canal en forma de bovedilla hacia el mar
    l = 5 + round((y - 49) * 1.0); r = 28 - round((y - 49) * 1.0)
    for x in range(2, 34): cls[y][x] = "water" if l <= x <= r else "stone"
fill(26, 39, 33, 48, "stone"); fill(2, 46, 2, 48, "stone"); fill(3, 47, 3, 48, "stone")

# contenedores: (x0, ancho, fila superior del techo, fila superior del frente, fila inferior del frente)
# las pilas en L se forman con dos piezas que comparten el frente
CONT = [(9, 8, 13, 17, 20),                          # arriba-izquierda (rectangular)
        (21, 4, 10, 16, 19), (25, 5, 12, 16, 19),    # arriba-derecha (en L: la columna izquierda sube mas)
        (10, 4, 21, 26, 29), (14, 4, 23, 26, 29),    # abajo-izquierda (en L)
        (21, 9, 22, 26, 29)]                         # abajo-derecha (rectangular)
CRATES = [(27, 6, 3, 3), (27, 9, 3, 3), (5, 16, 2, 2), (16, 30, 2, 2)]   # cajas grandes (x, y, ancho, alto)
DRUMS = [(9, 37, 2, 3, "green"), (11, 37, 2, 3, "red")]   # dos bidones grandes junto al paso tumbado (x, y, ancho, alto)
PIPE = (3, 5, 38)                                # tuberia sobre el desnivel (x0..x1, fila)
RACKS = [(6, 37, 3, 3),                          # estructuras bajo las que se pasa tumbado (x, y, ancho, alto):
         (26, 34, 5, 2)]                         #   cornisa baja -> plataforma, y la entrada a la cornisa de la racion derecha
RACK = RACKS[0]
JBOX = (28, 31, 2, 2)                            # caja de ventilacion (abajo a la derecha)
FENCE_H = [(22, 30, 5)]                          # barandilla superior derecha
FENCE_V = [(31, 6, 38)]                          # barandilla del borde derecho (baja hasta la roca)
CRAWL = [(x + i, y + j) for x, y, w, h in RACKS for i in range(w) for j in range(h)]

blocked_obj = set()
for x0, w, rt, ft, fb in CONT:
    for i in range(w):
        for y in range(rt, fb + 1): blocked_obj.add((x0 + i, y))
for x, y, w, h in CRATES:
    for i in range(w):
        for j in range(h): blocked_obj.add((x + i, y + j))
for x, y, w, h, _ in DRUMS:
    for i in range(w):
        for j in range(h): blocked_obj.add((x + i, y + j))
for i in range(JBOX[2]):
    for j in range(JBOX[3]): blocked_obj.add((JBOX[0] + i, JBOX[1] + j))
for x0, x1, y in FENCE_H:
    for x in range(x0, x1 + 1): blocked_obj.add((x, y))
for x, y0, y1 in FENCE_V:
    for y in range(y0, y1 + 1): blocked_obj.add((x, y))
for x in range(PIPE[0], PIPE[1] + 1): blocked_obj.add((x, PIPE[2]))
for x, y in CRAWL: cls[y][x] = "floor"           # el paso bajo la estructura es suelo (solo tumbado)
