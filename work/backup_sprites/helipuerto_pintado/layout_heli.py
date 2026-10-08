"""Plano del Helipuerto (44x48) a partir de referencias/pantalla 2.png (VGCartography).
Norte: fachada del hangar de tanques (2 pisos). Planta: pasarela del 2F (fila 4) a la que se sube por la escalera
de la derecha; puerta principal vigilada; conducto bajo a la izquierda y conducto del 2F. Centro: asfalto con el
camion y el helipuerto elevado. Izquierda: almacen y cajas. Derecha: nieve con cuatro pilas de cajas. Sur: ascensor
que sube del Muelle. Lo usa paint_heli.py; las posiciones de eventos estan en heli_events.rb."""
W, H = 44, 48
cls = [["void"] * W for _ in range(H)]
def fill(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): cls[y][x] = c

# ---------- meseta nevada (bordes en acantilado) ----------
def edges(y):
    l = 3 if y <= 30 else 3 + (y - 30) * 2
    r = 40 if y <= 30 else 40 - (y - 30) * 2
    return l, r
for y in range(9, 36):
    l, r = edges(y); fill(l, y, r, y, "snow")
fill(16, 36, 24, 37, "snow")                       # repisa ante el ascensor

# ---------- edificio (fachada del hangar) ----------
UPPER   = (8, 0, 35, 3)       # muro del 2F
CATWALK = (8, 4, 37, 4)       # pasarela del 2F (se pisa)
FACADE  = (5, 5, 35, 8)       # muro de la planta baja
DOOR    = (18, 6, 23, 8)      # puerta principal (persiana)
STAIRS  = (36, 5, 37, 8)      # escalera exterior al 2F
DUCT_LOW = (9, 8)             # conducto bajo (se entra tumbado desde (9, 9))
DUCT_2F  = (20, 3)            # conducto del 2F (desde la pasarela, (20, 4))
LAMPS    = [(13, 7), (30, 7)] # focos en la fachada
fill(*UPPER, "wall"); fill(*CATWALK, "catwalk"); fill(*FACADE, "wall"); fill(*DOOR, "door"); fill(*STAIRS, "stairs")
fill(38, 4, 38, 8, "wall")

# ---------- asfalto, camion y helipuerto ----------
ROAD  = (15, 9, 26, 20)
TRUCK = (18, 11, 3, 5)        # x, y, ancho, alto (cabina arriba, caja con lona; se mira por detras desde (19, 16))
PAD   = (14, 21, 27, 31)      # superficie del helipuerto
PAD_FACE = 32                 # frente sur del helipuerto
PAD_STEPS = [(20, 32), (21, 32)]                        # escalones al sur (hacia el ascensor)
PAD_GAPS  = [(14, 26), (14, 27), (27, 26), (27, 27)]    # aberturas en la barandilla este/oeste
fill(*ROAD, "asphalt"); fill(*PAD, "pad"); fill(PAD[0], PAD_FACE, PAD[2], PAD_FACE, "padface")
for x, y in PAD_STEPS: cls[y][x] = "stairs"

# ---------- ascensor del Muelle ----------
LIFT    = (18, 38, 22, 39)    # plataforma (Snake llega en (20, 38))
LATTICE = (17, 40, 23, 47)    # torre de celosia que baja al Muelle
PANEL   = (23, 37)
fill(*LIFT, "lift"); fill(*LATTICE, "lattice")

# ---------- obstaculos ----------
STORE   = (3, 12, 9, 17, 20)  # almacen: x0, techo y0, x1, frente y0, frente y1
CRATES  = [(33, 12, 2, 2), (34, 17, 2, 2), (33, 22, 2, 2), (34, 27, 2, 2),   # derecha
           (4, 25, 2, 2), (6, 25, 2, 2), (4, 23, 2, 2)]                       # izquierda (granadas)
RAILS_V = [(14, 21, 31), (27, 21, 31)]                    # barandillas del helipuerto (x, y0, y1)
RAIL_H  = (14, 27, 31)                                    # barandilla sur del helipuerto (x0, x1, y)

blocked_obj = set()
for x0, y0, x1, f0, f1 in [STORE]:
    for x in range(x0, x1 + 1):
        for y in range(y0, f1 + 1): blocked_obj.add((x, y))
for x, y, w, h in CRATES + [TRUCK]:
    for i in range(w):
        for j in range(h): blocked_obj.add((x + i, y + j))
for x, y0, y1 in RAILS_V:
    for y in range(y0, y1 + 1):
        if (x, y) not in PAD_GAPS: blocked_obj.add((x, y))
for x in range(RAIL_H[0], RAIL_H[1] + 1):
    if (x, PAD_FACE) not in PAD_STEPS: blocked_obj.add((x, RAIL_H[2]))
blocked_obj.add(PANEL)

# hierba alta nevada (zona de captura, terrain tag 2 Grass): a la derecha, entre las pilas de cajas,
# sin pisar la ronda de Foxtrot (x = 37) ni la racion (37, 20)
SNOWGRASS = [(x, y) for x0, y0, x1, y1 in [(29, 13, 32, 19), (38, 13, 40, 18), (38, 21, 40, 26), (29, 24, 32, 28)]
             for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if cls[y][x] == "snow" and (x, y) not in blocked_obj]

WALKABLE = ("snow", "asphalt", "pad", "catwalk", "stairs", "lift")
