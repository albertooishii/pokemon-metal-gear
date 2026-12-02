"""Plano del Muelle (36x58) medido sobre referencias/pantalla 1.png (1 casilla ~ 15.8 px de la referencia).
Dos alturas: plataforma superior y cornisa baja + agua. Al agua se entra saltando por el hueco de la barandilla;
se sale solo por la escalera. De la cornisa baja a la plataforma se pasa tumbado bajo la estructura (RACK).
Lo usan tools/blocks/dock_blocks.py y elevator_doors.py; las posiciones de eventos estan en dock_events.rb."""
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
POOL_RAIL = [x for x in range(POOLWALL[0], POOLWALL[1] + 1) if (x, POOLWALL[2]) not in LEDGE]   # barandilla en el borde (fila de encima)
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
fill(4, 37, 12, 39, "face")                      # desnivel entre plataforma y cornisa baja (mismo ancho que la plataforma de arriba)
fill(4, 37, 5, 38, "floor")                      # paso junto a la campana: se gatea solo bajo el tubo (fila 39)
fill(4, 40, 12, 44, "floor")                     # cornisa baja (aqui empieza Snake)
fill(4, 45, 12, 45, "face")                      # borde de la cornisa baja sobre el agua
STAIRS = [(11, 45), (12, 45), (11, 46), (12, 46)]   # escalera para salir del agua
for x, y in STAIRS: cls[y][x] = "stairs"
fill(13, 35, 25, 48, "water"); fill(4, 47, 12, 48, "water"); fill(4, 46, 10, 46, "water")
for y in range(49, H):                           # canal en forma de bovedilla hacia el mar
    l = 5 + round((y - 49) * 1.0); r = 28 - round((y - 49) * 1.0)
    for x in range(2, 34): cls[y][x] = "water" if l <= x <= r else "stone"
fill(26, 39, 33, 48, "stone"); fill(2, 46, 2, 48, "stone"); fill(3, 45, 3, 48, "stone")                      # la roca de la orilla sujeta el agua por la izquierda

# contenedores: (x0, ancho, fila superior del techo, fila superior del frente, fila inferior del frente)
# las pilas en L se forman con dos piezas que comparten el frente
# contenedores horizontales, todos iguales: techo de 4x2 casillas; las pilas tienen 2 apiladas de alto (frente de 2 filas).
# Cada columna son contenedores seguidos de atras a delante: 2 (pila normal) o 3 (la columna larga de la L).
# (x0, ancho, fila superior del techo, fila superior del frente, fila inferior del frente)
CONT = [(9, 8, 13, 17, 18),                          # arriba-izquierda: 2x2
        (21, 4, 10, 16, 17), (25, 4, 12, 16, 17),    # arriba-derecha: L (3 + 2)
        (9, 4, 20, 26, 27), (13, 4, 22, 26, 27),     # abajo-izquierda: L (3 + 2)
        (21, 8, 22, 26, 27)]                         # abajo-derecha: 2x2
CRATES = [(5, 16, 2, 2), (16, 30, 2, 2)]         # cajas metalicas (x, y, ancho, alto)
FORKLIFT = (27, 6, 3, 6)                         # carretilla elevadora junto a la racion (como en MGS1; la cabina va detras)
DRUMS = [(9, 37, 2, 3, "green"), (11, 38, 2, 3, "red")]   # dos bidones grandes junto al paso tumbado (x, y, ancho, alto)
PIPE = (3, 5, 38)                                # tuberia sobre el desnivel (x0..x1, fila)
RACKS = [(6, 37, 3, 3),                          # estructuras bajo las que se pasa tumbado (x, y, ancho, alto):
         (26, 34, 5, 3),                         #   campana cornisa baja -> plataforma; tubo + campana de la cornisa de la racion
         (4, 39, 2, 1)]                          #   conducto de aire a la izquierda de la campana (se pasa gateando por debajo)
HOODS = [(6, 37, 3, 3), (28, 34, 3, 3)]          # (la de la derecha, pegada a la valla)          # campanas de ventilacion (cuadradas)
RACK = RACKS[0]
JBOX = (28, 31, 0, 0)                            # (quitada: no esta en MGS1) caja de conexiones; ancho/alto 0 = no hay
FENCE_H = [(22, 31, 5)]                          # barandilla superior derecha (hasta la esquina con la del borde)
FENCE_V = [(31, 5, 34),                          # barandilla del borde derecho (acaba una casilla antes del tubo que sale de la campana)
           (4, 10, 27)]                           # y otra igual en el borde izquierdo (no esta en MGS1)
GRATE_WALK = [(26, 34), (27, 34), (26, 35), (27, 35)]   # rejilla a la izquierda de la campana derecha: se pisa de pie hasta el tubo
GRATE_PIPE = [(26, 36), (27, 36)]                     # (y bajo el tubo, la rejilla: se pasa gateando por debajo, el autor)
CRAWL = [(x + i, y + j) for x, y, w, h in RACKS for i in range(w) for j in range(h) if (x + i, y + j) not in GRATE_WALK]

blocked_obj = set()
for x0, w, rt, ft, fb in CONT:
    for i in range(w):
        for y in range(rt, fb + 1): blocked_obj.add((x0 + i, y))
blocked_obj.add((31, 35))                           # (el codo del tubo de la derecha; debajo, junto a el, se pisa: el autor. En la 31,36, el Magnemite
#                                                     del cuadro, que en el posjuego ya no esta)
blocked_obj.add((25, 36))                           # el tubo de la campana derecha, donde se mete en el agua
#                                                     (bajo el tubo que sale de la campana hacia el agua se gatea: GRATE_PIPE va en CRAWL)   # junto al tubo y debajo, el borde sin barandilla: no se pisa
for x, y, w, h in CRATES + [FORKLIFT]:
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
for x, y in CRAWL: cls[y][x] = "floor"           # el paso bajo la estructura es suelo (solo tumbado)
