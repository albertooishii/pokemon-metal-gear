#!/usr/bin/env python3
"""La cima del ultimo piso de las VR Missions (Rojo; boceto aprobado: work/planos/cima_plano.py -> work/capturas/cima_plano.png): una
montana de frente, en 3/4, sobre el vacio de la VR. Abajo, la explanada donde llega Snake; encima, seis alturas, cada una mas estrecha que
la de debajo, con su cara de risco (acantilado.cliff_walls, la roca volcanica oscura de los tuneles, con nieve) y su cornisa nevada; por el centro,
la escalera tallada que las sube todas (acantilado.carved_stairs, la de la roca de Mewtwo del crater) hasta la cima (sin pico detras:
el autor). Alrededor, el vacio de las otras salas de la VR (vr_fondo.void: el autor).
Salida en work/blocks/: tileset, cima_blocks.json, cima_points.json y la vista previa (work/capturas/cima_mapa.png).
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/cima_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from scipy import ndimage
from sotano import Floor, A, OUT
from nieve import SNOW, hexc
from acantilado import cliff_walls, carved_stairs, _anil, _rock
from vr_fondo import void
VOLC = ("#241623", "#2e202d", "#372936", "#3f402c", "#50513f")                 # la roca volcanica oscura de los tuneles (la de la hoja de
#                                                                                 cueva de Anil, 302 filas mas abajo): el autor, con nieve encima

W, H = 45, 44
CX = W // 2                                                                     # (la columna de en medio: el camino, la escalera y Rojo)
MX, MY = 8, 6
FACE = 3                                                                        # (filas de cada cara de risco: seguidas, sin cornisas (el autor))
TOP, SB = 7, 12                                                                 # (la cima: su fila de arriba y la de abajo que se pisan)
PATH, SP = 2, 1                                                                 # (medio ancho del camino: 5 casillas; columnas de cada altura)
PB, STEP = 27, 5                                                                         # (la ultima fila del camino: donde llega Snake; filas entre los hombros)
# la montana alrededor de Rojo (el autor, con la cima del monte Plateado de referencia, sin copiarla): el camino va por la cresta, a la
# altura de debajo de la cima, y a los dos lados la montana cae en cinco alturas mas, cada una 2 columnas mas ancha por lado: sus paredes
# de lado, franjas de roca con la nieve encima, y por delante, sus caras en L, cada una mas abajo que la de dentro. Arriba, todas acaban
# en la misma fila (la montana sigue por detras). Solo se pisan el camino, la escalera tallada y la cima
def rr(x, y, x0, y0, x1, y1, rad):                                              # (la casilla, dentro del rectangulo x0..x1, y0..y1, con las
    cx, cy = x + 0.5, y + 0.5                                                   #   esquinas de abajo redondeadas)
    qx, qy = min(max(cx, x0 + rad), x1 - rad), min(cy, y1 - rad)
    return x0 <= cx <= x1 and y0 <= cy <= y1 and (cx - qx) ** 2 + (cy - qy) ** 2 <= rad * rad
def box(hw, y0, y1, rad=2.0): return {(x, y) for y in range(H) for x in range(W) if rr(x, y, CX - hw, y0, CX + hw + 1, y1 + 1, rad)}
def region(h):                                                                  # (lo que esta a la altura h o mas: 6 la cima, 5 la cresta...)
    if h == 6: return box(5, TOP, SB + FACE)                                    # (cada altura lleva dentro sus paredes: la cara, sus FACE
    n = 5 - h                                                                   #   filas de abajo; la de lado, la columna de cada borde)
    hw = 5 + SP * (n + 1)                                                       # (la de fuera, entera hasta abajo: sin muesca en el filo)
    low = box(hw if h == 1 else PATH + 1 + SP * n, TOP, PB + FACE * (n + 1), 1.0 if h > 1 else 2.0)
    shoulder = box(hw, TOP - n - 1, SB + FACE + (STEP * (n + 1) if h < 5 else 0))   # (por detras, una fila mas arriba que la de dentro:
    return shoulder | low | region(h + 1)                                       #   las capas de bajada, juntas; la cresta, sin hombros al
#                                                                                 pie de la escalera: sin rellanos al lado que no se pisan)
REG = {h: region(h) for h in range(1, 7)}
PATHC = {(x, y) for x in range(CX - PATH, CX + PATH + 1) for y in range(SB + FACE + 1, PB + 1)}

F = Floor(W, H); R, C = F.R, F.C
AW, AH = F.AW, F.AH
yy, xx = np.mgrid[0:AH, 0:AW]
def cmask(cs):
    m = np.zeros((AH, AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m

# =============================== EL VACIO DE LA VR Y LA NIEVE ===============================
# fuera de la montana, el mismo fondo de las otras salas de la VR (el autor): el vacio con la rejilla tenue (vr_fondo.void); dentro, la
# nieve de las laderas
void(F)
CLOUDS = F.G.copy()                                                             # (el fondo solo: para limpiar el filo de fuera)
R0 = 2 * A                                                                      # (el radio de las esquinas de arriba de la cima, redondas
#                                                                                 tambien por dentro de su roca (el autor); cada altura,
cx0, cx1 = (CX - 5) * A + R0, (CX + 6) * A - R0                                 #   A mas: la distancia al nucleo de la cima)
ARC = np.hypot(np.maximum(np.maximum(cx0 - xx, xx - cx1), 0), np.maximum(TOP * A + R0 - yy, 0))
def valley_of(k):                                                              # (con las esquinas en curva suave)
    low = ~cmask(REG[k])
    v = ndimage.gaussian_filter(low.astype(float), 6.0) > 0.5                  # (sin ruido: las franjas de los lados, rectas y sin dientes;
    v[:(TOP + 3) * A] = ARC[:(TOP + 3) * A] > R0 + A * (6 - k)                  #   arriba, curvas concentricas alrededor de la cima: el
    return v                                                                    #   borde de roca y nieve las dobla sin cortarse (el autor))
mount = ~valley_of(1)                                                           # (la silueta: la de la altura de fuera; con la curva del risco
d1, (iy1, ix1) = ndimage.distance_transform_edt(mount, return_indices=True)
band = mount & (d1 <= A) & ~((iy1 - yy) > np.abs(ix1 - xx))                    # (lo de A px del filo, salvo por abajo, que es cara)
#                                                                                 de la explanada); en el filo de los lados y de arriba,
F.G[mount & ~band] = F.tiled(SNOW)[mount & ~band]                               #   el fondo: la pared del lado tiene su borde transparente y,
                                                                                #   con nieve debajo, salia un contorno claro de pegatina (el autor)
G = F.G.copy()

# =============================== LOS RISCOS ===============================
# de la mas baja a la mas alta, como las terrazas del crater: la explanada sobre el vacio y cada altura sobre la de debajo. El valle de
# cada una (lo que queda por debajo), con el borde en curva suave
faces, sides = [], []
for k in range(1, 7):
    f_, s_ = cliff_walls(G, valley_of(k), VOLC, foot=VOLC[1], seed=300 + k)
    faces.append(f_); sides.append(s_)
# el borde de cada altura, por los lados y por arriba, con el dibujo de roca y nieve sin cortarse (el autor): la tira de roca de la
# meseta nevada de Anil (la pieza de lado de cliff_walls) a lo largo de todo el borde que no es cara, por la distancia al borde (en las
# esquinas, curvas concentricas; arriba, la misma pieza girada), y su canto de nieve por dentro
TL = {k: (_rock(_anil(t), VOLC), _anil(t)[..., 3] / 255) for k, t in (("l", 4480), ("r", 4484))}
face_all = np.any(faces, 0).astype(bool)
SNOWT = F.tiled(SNOW)
edge_px = np.zeros((AH, AW), bool)
for k in range(1, 7):                                                           # (cada borde: la nieve de la de fuera, la roca y su canto, por su
    reg = ~valley_of(k)                                                         #   profundidad; la pieza, a lo largo del borde (en las
    d, (iy, ix) = ndimage.distance_transform_edt(reg, return_indices=True)     #   curvas, por su angulo), y la de la derecha en ese lado)
    dx, dy = ix - xx, iy - yy
    m = reg & ~face_all & (d <= A) & ((np.abs(dx) >= np.abs(dy)) | (dy < 0) | (k == 1))   # (por abajo, la cara; en las esquinas de
    #                                                                             abajo de la de fuera, lo que no cubre, la franja)
    ys, xs = np.nonzero(m); dd = d[ys, xs]; c = np.clip(np.ceil(dd).astype(int) - 1, 0, A - 1)
    ddx, ddy = dx[ys, xs], dy[ys, xs]
    curva = (np.abs(ddx) > 0.5) & (np.abs(ddy) > 0.5)
    row = np.where(curva, (np.arctan2(-ddy, -ddx) * (R0 + A * (6 - k) - dd)).astype(int), np.where(np.abs(ddx) >= np.abs(ddy), ys, xs)) % A
    right = ddx > 0
    G[ys, xs] = CLOUDS[ys, xs] if k == 1 else SNOWT[ys, xs]                    # (debajo, la nieve; en la de fuera, el vacio)
    for key, sel in (("l", ~right), ("r", right)):
        rgb, al = TL[key]; col = np.where(sel, c if key == "l" else A - 1 - c, 0)[sel]; r_ = row[sel]
        a_ = al[r_, col][:, None]; yy_, xx_ = ys[sel], xs[sel]
        G[yy_, xx_] = (rgb[r_, col] * a_ + G[yy_, xx_] * (1 - a_)).astype(np.uint8)
        edge_px[yy_[a_[:, 0] > 0], xx_[a_[:, 0] > 0]] = True
    G[reg & ~face_all & (d > A) & (d <= A + 1) & ((np.abs(dx) >= np.abs(dy)) | (dy < 0))] = hexc("#eef3f9")   # (su canto, por dentro)
near_sky = ndimage.binary_dilation(~mount, structure=np.ones((1, 5), bool)) & mount   # (solo los lados: la capa de arriba, con su canto)               # (el canto de nieve de los lados, donde da al vacio: de
canto = np.zeros((AH, AW), bool)                                                #   roca, para que no haga de contorno de pegatina: el autor)
for c_ in ("#eef3f9", "#c3cddb"): canto |= (G == np.array(hexc(c_))).all(2)
G[canto & near_sky] = hexc(VOLC[2])
F.G[:] = G
face = np.zeros((AH, AW), bool); side = np.zeros((AH, AW), float)
for f_, s_ in zip(faces, sides): face |= f_.astype(bool); side = np.maximum(side, s_)
side = np.maximum(side, edge_px)
stray = band & ~face & (side == 0)                                              # (en el filo de fuera, lo que no es pared (los puntos del
stray &= ~ndimage.binary_dilation(mount & ~band, structure=np.ones((1, 3), bool))   #   canto que quedaban sueltos sobre el vacio), salvo el
F.G[stray] = CLOUDS[stray]                                                      #   canto de dentro de la pared, junto a la nieve: fondo)

# =============================== LA ESCALERA TALLADA ===============================
# al final del camino, de su ancho: en la cara de la cima, del camino a la cima
F.stairs |= carved_stairs(R, faces[-1].astype(bool), CX - PATH, CX + PATH, "#c3cddb", "#2e202d", "#50513f", "#241623")   # (los peldanos, nevados)

# =============================== EL FILO, LIMPIO ===============================
# lo que no esta unido a la montana (trazos sueltos de las piezas de lado, puntos del canto), en el vacio de alrededor: fondo otra vez
changed = (F.G != CLOUDS).any(2)
lab, n_ = ndimage.label(changed)                                                # (unido por los lados, no en diagonal)
main = np.bincount(lab.ravel())[1:].argmax() + 1
near_out = ndimage.binary_dilation(~mount, iterations=24)
loose_px = changed & (lab != main) & near_out
F.G[loose_px] = CLOUDS[loose_px]
outside = changed & near_out & ~mount & ~face                                   # (y todo lo que asoma fuera de la silueta sin ser una cara de
F.G[outside] = CLOUDS[outside]                                                  #   risco: el canto del borde de atras, los pelos de 1 px)
for _ in range(60):                                                             # (y los puntos sueltos del filo, aun dentro de la silueta: casi
    chg = (F.G != CLOUDS).any(2)                                                #   rodeados de nube; hasta que no quede ninguno)
    nb = sum(np.roll(np.roll(~chg, dy, 0), dx, 1).astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)
    odd = chg & (nb >= 5) & near_out & ~face
    if not odd.any(): break
    F.G[odd] = CLOUDS[odd]
chg = (F.G != CLOUDS).any(2)
nb = sum(np.roll(np.roll(~chg, dy, 0), dx, 1).astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)
assert not (chg & (nb >= 5) & near_out & ~face).any(), "quedan puntos sueltos en el filo"

# =============================== LO QUE SE PISA ===============================
SOLID = set()
for x in range(W):
    for y in range(H):
        if face[y * A:(y + 1) * A, x * A:(x + 1) * A].mean() > 0.35 or side[y * A:(y + 1) * A, x * A:(x + 1) * A].astype(bool).mean() > 0.3: SOLID.add((x, y))
FLOOR = ({c for c in REG[6] if c[1] < SB} | PATHC) - SOLID                    # (la cima, sin el canto de su cara, y el camino)
F.blocked |= ({(x, y) for x in range(W) for y in range(H)} - FLOOR) - F.stairs
WALK = {(x, y) for x in range(W) for y in range(H)} - F.blocked
ARRIVE = (CX, PB)                                                               # (al pie del camino)
ROJO = (CX, TOP + 2)                                                            # (en la cima, de espaldas)
seen, todo = set(), [ARRIVE]
while todo:
    c = todo.pop()
    if c in seen or c not in WALK: continue
    seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
assert ROJO in seen, "no se llega a la cima"
assert all(c in seen for c in F.stairs), "la escalera no sube seguida"
loose = WALK - seen
assert len(loose) <= 12, f"casillas sueltas: {sorted(loose)[:20]}"
F.blocked |= loose; WALK -= loose
edge_ = sorted(c for c in WALK if c[0] < MX or c[0] >= W - MX or c[1] < MY or c[1] >= H - MY)
assert not edge_, f"lo que se pisa llega al margen: {edge_[:12]}"
n = F.save("cima", "VR Missions Summit", WALK)
json.dump({"arrive": ARRIVE, "rojo": ROJO, "stairs": sorted(F.stairs)}, open(OUT + "cima_points.json", "w"))
g = Image.fromarray(F.G).convert("RGBA")
for layer in (F.obj, F.up, F.air, F.front): g.alpha_composite(layer)
g.resize((AW * 2, AH * 2), Image.NEAREST).save("work/capturas/cima_mapa.png")
print(f"cima: {n} baldosas; {len(WALK)} casillas transitables")
