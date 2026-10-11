"""Plano del Helipuerto (47x56) a partir de referencias/pantalla 2 helipuerto (completo).png (VGCartography).
Norte: fachada del hangar de tanques (2 pisos) con su gran puerta, la pasarela del 2F y escaleras a los dos lados.
Izquierda: el edificio escalonado de hormigon y, al pie, el almacen de contenedores (granadas aturdidoras).
Centro: la carretera de asfalto con el camion, cajas metalicas y el helipuerto elevado y achaflanado.
Derecha: la ladera nevada con cuatro cajas metalicas en fila. Sur: el ascensor que sube del Muelle.
Lo usa tools/blocks/heli_blocks.py; las posiciones de eventos estan en heli_events.rb."""
W, H = 47, 56
cls = [["void"] * W for _ in range(H)]
def fill(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): cls[y][x] = c

# ---------- meseta nevada (bordes en acantilado) ----------
def edges(y):
    l = 3 if y <= 38 else 3 + (y - 38) * 2
    r = 43 if y <= 38 else 43 - (y - 38) * 2
    return l, r
for y in range(9, 44):
    l, r = edges(y); fill(l, y, r, y, "snow")
fill(15, 44, 23, 45, "snow")                       # repisa ante el ascensor
fill(24, 44, 30, 45, "snow"); fill(22, 46, 28, 46, "snow")   # paso abierto en la roca bajo las cajas: de la repisa a la ladera derecha

# ---------- edificio (fachada del hangar), como en MGS1 ----------
# Arriba, el muro trasero del hangar. Delante, la pasarela del 2F: en el centro queda metida (filas 2-3) y en las alas sale
# hacia delante (filas 3-4); en las esquinas de union hay dos cajones de ventilacion (recovecos para esconderse).
# Debajo, la planta baja: el centro (con la puerta) tambien metido, y las alas hasta la fila 8.
BACK      = (8, 0, 41, 1)                      # muro trasero (todo el ancho)
WALK_C    = (18, 2, 29, 3)                     # pasarela central (metida)
WALK_L    = (8, 3, 17, 4)                      # ala izquierda
WALK_R    = (30, 3, 41, 4)                     # ala derecha (llega hasta el borde, sobre la escalera)
VENTS     = [(15, 4, 16, 4), (31, 4, 32, 4)]   # cajones de ventilacion al borde de la pasarela (en vez de barandilla;
                                               # se puede pasar por detras de ellos)
FAC_C     = (18, 4, 29, 7)                     # planta baja central (debajo de la pasarela central)
FAC_L     = (8, 5, 17, 8)                      # planta baja del ala izquierda
FAC_R     = (30, 5, 35, 8)                     # planta baja del ala derecha
DOOR      = (21, 5, 26, 7)                     # puerta principal del hangar (dos hojas)
# escalera de la derecha (como en Pokemon, los tramos suben hacia arriba): primer tramo a la derecha, descanso y
# segundo tramo a su izquierda hasta la pasarela
STAIR1    = [(x, y) for x in (40, 41) for y in (7, 8, 9)]       # tramo 1 (sale una casilla hacia delante: filas 9 a 7)
LANDING   = [(x, 6) for x in range(38, 42)]                     # descanso
STAIR2    = [(x, y) for x in (38, 39) for y in (4, 5)]          # tramo 2 (sube 2 alturas, hasta la pasarela, fila 3)
STAIR_WALL = [(x, y) for x in (36, 37) for y in range(5, 9)] + [(x, y) for x in (38, 39) for y in (7, 8, 9)] + [(40, 5), (41, 5)]   # (37-38, 5): cara del ala sobre el descanso
DUCT_LOW  = (12, 8)                            # conducto bajo (se entra tumbado desde (12, 9))
DUCT_2F   = (27, 1)                            # conducto del 2F (desde la pasarela, (27, 2))
LAMPS     = [(16, 7), (33, 7)]                 # focos en la fachada
for r in (BACK, FAC_C, FAC_L, FAC_R): fill(*r, "wall")
fill(8, 2, 41, 2, "wall")                      # en las alas, el muro llega hasta la fila 2
for r in (WALK_C, WALK_L, WALK_R): fill(*r, "catwalk")
for r in VENTS: fill(*r, "wall")
fill(*DOOR, "door")
for x, y in STAIR1 + LANDING + STAIR2: cls[y][x] = "stairs"
for x, y in STAIR_WALL: cls[y][x] = "wall"
fill(18, 8, 29, 8, "asphalt")                  # delante del centro metido de la planta baja
CATWALK = (8, 2, 39, 4)                        # caja que abarca toda la pasarela (para el dibujo)
RECESSES = [(17, 3), (30, 3)]                  # recovecos junto a los cajones

# ---------- izquierda: edificio escalonado y almacen ----------
TERRACES = [(3, 9, 7, 13), (3, 14, 8, 22), (3, 35, 16, 38)]     # tres niveles que bajan hacia el sur (x0, y0, x1, y1);
                                                              # a su derecha queda libre la entrada al conducto bajo (12, 9)
STORE    = (3, 25, 10, 29, 32)  # almacen de contenedores: x0, techo y0, x1, frente y0, frente y1
STORE_DOOR = (7, 32)            # puerta del tamano de Snake; se entra desde el paso de las filas 33-34, al pie de la rampa
TENT     = (11, 16, 5, 4)       # carpa medica (x, y, ancho, alto): curacion, PC y el Vial; el tejado asoma a la fila 15
TENT_DOOR = (13, 19)            # entrada (se entra subiendo desde (13, 20))

# ---------- asfalto, camion, cajas y helipuerto ----------
ROAD  = (17, 9, 30, 24)
TRUCK = (20, 11, 3, 5)         # x, y, ancho, alto (cabina arriba, caja con lona; se sube por detras desde (21, 16))
ROAD_CRATES = [(27, 10, 2, 2), (27, 13, 2, 2)]
LEFT_CRATES = [(10, 12, 2, 2), (9, 23, 2, 2)]                          # cajas normales al pie del anexo                          # cajas metalicas junto a la carretera
LIGHTS = [(17, y) for y in (10, 15, 20)] + [(30, y) for y in (10, 15, 20)]   # luces del borde de la carretera
PAD   = (17, 25, 30, 35)      # superficie del helipuerto
PAD_FACE = 36                 # frente sur del helipuerto
PAD_STEPS = [(20, 36), (21, 36)]                        # escalones al sur (a la izquierda, como en MGS1)
PAD_GAPS  = [(17, y) for y in range(27, 33)] + [(30, 30), (30, 31)]   # rampa al oeste; abertura al este
RAMP      = [(x, y) for x in (15, 16) for y in range(27, 33)]
RAMP_SIDE = [(15, 33), (16, 33)]                         # costado de la rampa (no se pisa)   # rampa que baja del helipuerto hacia el oeste
RAIL_TOP  = [(x, 25) for x in (17, 18, 19, 28, 29, 30)]   # barandilla norte a los lados (en medio entra la carretera)
fill(*ROAD, "asphalt"); fill(*PAD, "pad"); fill(PAD[0], PAD_FACE, PAD[2], PAD_FACE, "padface")
for x, y in PAD_STEPS: cls[y][x] = "stairs"
for x, y in RAMP: cls[y][x] = "ramp"

# ---------- ascensor del Muelle ----------
LIFT    = (17, 46, 21, 47)    # plataforma (Snake llega en (19, 46))
LATTICE = (16, 48, 22, 55)    # torre de celosia que baja al Muelle
PANEL   = (22, 45)
fill(*LIFT, "lift"); fill(*LATTICE, "lattice")

# ---------- obstaculos ----------
CRATES  = [(36, 12, 2, 2), (36, 19, 2, 2), (37, 25, 2, 2), (37, 31, 2, 2)]   # cajas metalicas en fila por la ladera
CRATES += [(x, y, 2, 2) for y in (38, 40, 42) for x in (23, 25)] + [(25, 44, 2, 2)]   # y 3 filas de 2 a la llegada del ascensor (como en MGS1),
                                                                                       # con una mas bajo la derecha: una L donde se esconde Snake
RAILS_V = [(17, 25, 35), (30, 25, 35)]                    # barandillas del helipuerto (x, y0, y1)
RAIL_H  = (17, 30, 35)                                    # barandilla sur del helipuerto (x0, x1, y)

blocked_obj = set()
for x0, y0, x1, y1 in TERRACES:
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1): blocked_obj.add((x, y))
for x0, y0, x1, f0, f1 in [STORE]:
    for x in range(x0, x1 + 1):
        for y in range(y0, f1 + 1): blocked_obj.add((x, y))
for x, y, w, h in CRATES + ROAD_CRATES + LEFT_CRATES + [TRUCK, TENT]:
    for i in range(w):
        for j in range(h): blocked_obj.add((x + i, y + j))
for x, y0, y1 in RAILS_V:
    for y in range(y0, y1 + 1):
        if (x, y) not in PAD_GAPS: blocked_obj.add((x, y))
for x in range(RAIL_H[0], RAIL_H[1] + 1):
    if (x, PAD_FACE) not in PAD_STEPS: blocked_obj.add((x, RAIL_H[2]))
blocked_obj |= set(RAIL_TOP) | set(LIGHTS) | set(RAMP_SIDE)
blocked_obj.add(PANEL)

# hierba alta nevada (zona de captura, terrain tag 2 Grass): a la derecha, entre las cajas de la ladera,
# sin pisar la ronda de Foxtrot (x = 40) ni la racion (39, 20)
SNOWGRASS = [(x, y) for x0, y0, x1, y1 in [(32, 13, 35, 23), (41, 13, 43, 20), (41, 25, 43, 32), (32, 28, 35, 35)]
             for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if cls[y][x] == "snow" and (x, y) not in blocked_obj]

WALKABLE = ("snow", "asphalt", "pad", "catwalk", "stairs", "lift", "ramp")
