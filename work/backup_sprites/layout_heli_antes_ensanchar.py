"""Plano del Helipuerto (44x56) a partir de referencias/pantalla 2 helipuerto (completo).png (VGCartography).
Norte: fachada del hangar de tanques (2 pisos) con su gran puerta, la pasarela del 2F y escaleras a los dos lados.
Izquierda: el edificio escalonado de hormigon y, al pie, el almacen de contenedores (granadas aturdidoras).
Centro: la carretera de asfalto con el camion, cajas metalicas y el helipuerto elevado y achaflanado.
Derecha: la ladera nevada con cuatro cajas metalicas en fila. Sur: el ascensor que sube del Muelle.
Lo usa tools/blocks/heli_blocks.py; las posiciones de eventos estan en heli_events.rb."""
W, H = 44, 56
cls = [["void"] * W for _ in range(H)]
def fill(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): cls[y][x] = c

# ---------- meseta nevada (bordes en acantilado) ----------
def edges(y):
    l = 3 if y <= 38 else 3 + (y - 38) * 2
    r = 40 if y <= 38 else 40 - (y - 38) * 2
    return l, r
for y in range(9, 44):
    l, r = edges(y); fill(l, y, r, y, "snow")
fill(12, 44, 20, 45, "snow")                       # repisa ante el ascensor

# ---------- edificio (fachada del hangar), como en MGS1 ----------
# Arriba, el muro trasero del hangar. Delante, la pasarela del 2F: en el centro queda metida (filas 2-3) y en las alas sale
# hacia delante (filas 3-4); en las esquinas de union hay dos cajones de ventilacion (recovecos para esconderse).
# Debajo, la planta baja: el centro (con la puerta) tambien metido, y las alas hasta la fila 8.
BACK      = (5, 0, 38, 1)                      # muro trasero (todo el ancho)
WALK_C    = (15, 2, 26, 3)                     # pasarela central (metida)
WALK_L    = (5, 3, 14, 4)                      # ala izquierda
WALK_R    = (27, 3, 38, 4)                     # ala derecha (llega hasta el borde, sobre la escalera)
VENTS     = [(12, 4, 13, 4), (28, 4, 29, 4)]   # cajones de ventilacion al borde de la pasarela (en vez de barandilla;
                                               # se puede pasar por detras de ellos)
FAC_C     = (15, 4, 26, 7)                     # planta baja central (debajo de la pasarela central)
FAC_L     = (5, 5, 14, 8)                      # planta baja del ala izquierda
FAC_R     = (27, 5, 32, 8)                     # planta baja del ala derecha
DOOR      = (18, 5, 23, 7)                     # puerta principal del hangar (dos hojas)
# escalera de la derecha (como en Pokemon, los tramos suben hacia arriba): primer tramo a la derecha, descanso y
# segundo tramo a su izquierda hasta la pasarela
STAIR1    = [(x, y) for x in (37, 38) for y in (7, 8, 9)]       # tramo 1 (sale una casilla hacia delante: filas 9 a 7)
LANDING   = [(x, 6) for x in range(35, 39)]                     # descanso
STAIR2    = [(x, y) for x in (35, 36) for y in (4, 5)]          # tramo 2 (sube 2 alturas, hasta la pasarela, fila 3)
STAIR_WALL = [(x, y) for x in (33, 34) for y in range(5, 9)] + [(x, y) for x in (35, 36) for y in (7, 8, 9)] + [(37, 5), (38, 5)]   # (37-38, 5): cara del ala sobre el descanso
DUCT_LOW  = (9, 8)                             # conducto bajo (se entra tumbado desde (9, 9))
DUCT_2F   = (24, 1)                            # conducto del 2F (desde la pasarela, (24, 2))
LAMPS     = [(13, 7), (30, 7)]                 # focos en la fachada
for r in (BACK, FAC_C, FAC_L, FAC_R): fill(*r, "wall")
fill(5, 2, 38, 2, "wall")                      # en las alas, el muro llega hasta la fila 2
for r in (WALK_C, WALK_L, WALK_R): fill(*r, "catwalk")
for r in VENTS: fill(*r, "wall")
fill(*DOOR, "door")
for x, y in STAIR1 + LANDING + STAIR2: cls[y][x] = "stairs"
for x, y in STAIR_WALL: cls[y][x] = "wall"
fill(15, 8, 26, 8, "asphalt")                  # delante del centro metido de la planta baja
CATWALK = (5, 2, 36, 4)                        # caja que abarca toda la pasarela (para el dibujo)
RECESSES = [(14, 3), (27, 3)]                  # recovecos junto a los cajones

# ---------- izquierda: edificio escalonado y almacen ----------
TERRACES = [(3, 9, 7, 13), (3, 14, 8, 22), (3, 34, 13, 37)]     # tres niveles que bajan hacia el sur (x0, y0, x1, y1);
                                                              # a su derecha queda libre la entrada al conducto bajo (9, 9)
STORE    = (3, 25, 10, 29, 32)  # almacen de contenedores: x0, techo y0, x1, frente y0, frente y1
STORE_DOOR = (7, 32)            # puerta de dos casillas (7-8, 32); se entra desde la fila 33, al pie de la rampa

# ---------- asfalto, camion, cajas y helipuerto ----------
ROAD  = (14, 9, 27, 24)
TRUCK = (17, 11, 3, 5)         # x, y, ancho, alto (cabina arriba, caja con lona; se sube por detras desde (18, 16))
ROAD_CRATES = [(24, 10, 2, 2), (24, 13, 2, 2)]
LEFT_CRATES = [(10, 12, 2, 2), (9, 23, 2, 2)]                          # cajas normales al pie del anexo                          # cajas metalicas junto a la carretera
LIGHTS = [(14, y) for y in (10, 15, 20)] + [(27, y) for y in (10, 15, 20)]   # luces del borde de la carretera
PAD   = (14, 25, 27, 35)      # superficie del helipuerto
PAD_FACE = 36                 # frente sur del helipuerto
PAD_STEPS = [(17, 36), (18, 36)]                        # escalones al sur (a la izquierda, como en MGS1)
PAD_GAPS  = [(14, y) for y in range(27, 33)] + [(27, 30), (27, 31)]   # rampa al oeste; abertura al este
RAMP      = [(x, y) for x in (12, 13) for y in range(27, 33)]
RAMP_SIDE = [(12, 33), (13, 33)]                         # costado de la rampa (no se pisa)   # rampa que baja del helipuerto hacia el oeste
RAIL_TOP  = [(x, 25) for x in (14, 15, 16, 25, 26, 27)]   # barandilla norte a los lados (en medio entra la carretera)
fill(*ROAD, "asphalt"); fill(*PAD, "pad"); fill(PAD[0], PAD_FACE, PAD[2], PAD_FACE, "padface")
for x, y in PAD_STEPS: cls[y][x] = "stairs"
for x, y in RAMP: cls[y][x] = "ramp"

# ---------- ascensor del Muelle ----------
LIFT    = (14, 46, 18, 47)    # plataforma (Snake llega en (16, 46))
LATTICE = (13, 48, 19, 55)    # torre de celosia que baja al Muelle
PANEL   = (19, 45)
fill(*LIFT, "lift"); fill(*LATTICE, "lattice")

# ---------- obstaculos ----------
CRATES  = [(33, 12, 2, 2), (33, 19, 2, 2), (34, 25, 2, 2), (34, 31, 2, 2)]   # cajas metalicas en fila por la ladera
CRATES += [(x, y, 2, 2) for y in (38, 40, 42) for x in (20, 22)]             # y 3 filas de 2 a la llegada del ascensor (como en MGS1)
RAILS_V = [(14, 25, 35), (27, 25, 35)]                    # barandillas del helipuerto (x, y0, y1)
RAIL_H  = (14, 27, 35)                                    # barandilla sur del helipuerto (x0, x1, y)

blocked_obj = set()
for x0, y0, x1, y1 in TERRACES:
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1): blocked_obj.add((x, y))
for x0, y0, x1, f0, f1 in [STORE]:
    for x in range(x0, x1 + 1):
        for y in range(y0, f1 + 1): blocked_obj.add((x, y))
for x, y, w, h in CRATES + ROAD_CRATES + LEFT_CRATES + [TRUCK]:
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
# sin pisar la ronda de Foxtrot (x = 37) ni la racion (36, 20)
SNOWGRASS = [(x, y) for x0, y0, x1, y1 in [(29, 13, 32, 23), (38, 13, 40, 20), (38, 25, 40, 32), (29, 28, 32, 35)]
             for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if cls[y][x] == "snow" and (x, y) not in blocked_obj]

WALKABLE = ("snow", "asphalt", "pad", "catwalk", "stairs", "lift", "ramp")
