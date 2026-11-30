"""El agua con su orilla de B/N (la de la costa de la isla Akun; tambien el rio, el arroyo y las termas del bosque): water(F, wet_px, ground)
pone el autotile animado (el agua del Muelle) en las casillas que moja wet_px (la mascara del agua, en px: curvas, sin dientes de casilla)
y encima, en la capa de objetos, la orilla en escalones y ondulada: el suelo sigue unos px dentro de las casillas de agua (tapa su borde de
autotile), luego el suelo mojado, la espuma y el agua clara de lo poco hondo, que deja ver el agua de debajo; lo hondo, mas oscuro. En las
casillas de suelo, lo mismo pero en el suelo (lo mojado). Devuelve las casillas de agua. tile(casilla): el autotile de cada una (el rio,
con su corriente; el mar...); kit_water: el agua de B/N del kit Essentials-BW (el mar y las corrientes, animados), en los azules apagados de
MGS o en los suyos; water_frame: el agua de unas casillas en su fotograma k, para verla (y su GIF)."""
import numpy as np
from PIL import Image
from scipy import ndimage
import os
from sotano import A, cells, hexc, OUT
from nieve import periodic

KIT = "referencias/essentials_bw/repo/Graphics/Autotiles/"
MGS_BLUES = ("#183442", "#22495a", "#2d6072", "#47798a", "#6f9ea8", "#a9cacc")
MGS_DEEP = ("#0e2029", "#16323e", "#1f4250", "#2f5966", "#4b7682", "#7799a0")   # (lo hondo, mas oscuro: el Muelle)
def mgs_water():                                                           # el agua de B/N en los azules de MGS (el autor): el mar, el mar hondo y las
    return (kit_water("Sea without shore", "Mar MGS"), kit_water("Sea without shore", "Mar MGS hondo", MGS_DEEP),   #   corrientes del rio
            kit_water("Water current east", "Corriente MGS este"), kit_water("Water current south", "Corriente MGS sur"))
def kit_water(src, dst, ramp=MGS_BLUES):                                   # (a work/blocks/<dst>.png; blocks_map.rb lo copia al juego; src:
    a = np.array(Image.open(src if src.endswith(".png") else KIT + src + ".png").convert("RGBA"))   #   del kit, o la ruta de otra hoja)
    if ramp:                                                               # (por su luz, a la rampa de azules)
        vis = a[..., 3] > 0; L = a[..., :3].astype(float) @ np.array([0.3, 0.59, 0.11])
        lo, hi = np.percentile(L[vis], 1), np.percentile(L[vis], 99.5)
        st = np.array([hexc(h) for h in ramp], float); l = np.clip((L - lo) / max(1, hi - lo), 0, 1) * (len(st) - 1)
        i = np.minimum(l.astype(int), len(st) - 2); f = (l - i)[..., None]
        a[..., :3][vis] = (st[i] * (1 - f) + st[i + 1] * f)[vis].astype(np.uint8)
    Image.fromarray(a).save(OUT + dst + ".png"); return dst

def kit_fill(src, k):
    """el fotograma k del agua de B/N del kit como hoja de autotile de RMXP (96x128, a x2): el mar, tal cual; una corriente (una baldosa de
    32 px), repetida por toda la hoja (casa sola: asi cualquier cuarto del autotile la continua)"""
    a = np.array(Image.open(KIT + src + ".png").convert("RGBA"))
    if a.shape[0] == 128: return a[:, (k % (a.shape[1] // 96)) * 96:][:, :96]
    t = a[:, (k % (a.shape[1] // 32)) * 32:][:, :32]; return np.tile(t, (4, 3, 1))

def water_frame(tiles, W, H, k=0):
    """el agua de las casillas tiles ({casilla: autotile}) en su fotograma k, a pixeles de arte (RGBA): el autotile de RMXP compuesto por
    cuartos; la baldosa animada (32 px de alto, las corrientes), entera en cada casilla"""
    from foso_metal import compose
    img = np.zeros((H * A, W * A, 4), np.uint8)
    for name in set(tiles.values()):
        p = OUT + name + ".png" if os.path.exists(OUT + name + ".png") else "game/Graphics/Autotiles/" + name + ".png"
        a = np.array(Image.open(p).convert("RGBA"))[::2, ::2]; fw = 48 if a.shape[0] == 64 else 16
        fr = a[:, (k % (a.shape[1] // fw)) * fw:][:, :fw]; cs = {c for c, n in tiles.items() if n == name}
        part = compose(cs, fr, W, H) if fw == 48 else np.zeros_like(img)
        if fw == 16:
            for x, y in cs: part[y * A:(y + 1) * A, x * A:(x + 1) * A] = fr
        m = part[..., 3] > 0; img[m] = part[m]
    return img

def water(F, wet_px, ground, autotile="Dock water", wet=lambda t: t * [0.74, 0.76, 0.8] + [0, 3, 8], foam=("#cfdedb", "#a6cccc"), tile=None, pad=3, tag=16, deep=True,
          shallow=("#97c6c8", "#86bec2", "#7db6bb")):
    W, H, AW, AH = F.W, F.H, F.AW, F.AH
    def cmask(cs):
        m = np.zeros((AH, AW), bool)
        for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
        return m
    cover = wet_px.reshape(H, A, W, A).mean((1, 3))
    SEA = {(x, y) for x in range(W) for y in range(H) if cover[y, x] > 0.15}     # las casillas de agua: las que moja (asi la de suelo, seca)
    F.autos.update({c: ((tile and tile(c)) or autotile, (15, 0, tag)) for c in SEA})   # (tag: 16, el charco de serie; 7, el agua en la que
    #                                                                         se surfea: la de la isla Akun, el autor)
    land_c = cmask(set(cells(0, 0, W - 1, H - 1)) - SEA)
    wob = np.tile(periodic(128, 61, ((5, 1.0), (2, 0.3))), (AH // 128 + 1, AW // 128 + 1))[:AH, :AW] - 0.5
    wob2 = np.tile(periodic(128, 62, ((7, 1.0),)), (AH // 128 + 1, AW // 128 + 1))[:AH, :AW] - 0.5
    land = ~wet_px | land_c | (ndimage.distance_transform_edt(~land_c) <= pad)  # (siempre pad px de suelo: el borde del autotile, tapado;
    land = ndimage.binary_opening(land, np.ones((3, 3), bool)) | land_c | (ndimage.distance_transform_edt(~land_c) <= pad)   #  0, sin borde)
    d_sea = ndimage.distance_transform_edt(~land); d_land = ndimage.distance_transform_edt(land)
    d2 = d_sea + wob2 * 10
    over = np.zeros((AH, AW, 4), np.uint8)
    def band(m, c, a=255): over[m] = (*hexc(c), a)
    over[land & ~land_c] = np.dstack([ground, np.full((AH, AW), 255, np.uint8)])[land & ~land_c]
    wm = land & (d_land <= 5 + wob * 6)
    wet_c = wet(ground).clip(0, 255).astype(np.uint8)
    over[wm & ~land_c, :3] = wet_c[wm & ~land_c]; F.G[wm & land_c] = wet_c[wm & land_c]
    sea = ~land
    band(sea & (d_sea <= 3), foam[0]); band(sea & (d_sea > 3) & (d_sea <= 4), foam[1])   # la espuma
    band(sea & (d_sea > 4) & (d2 <= 12), shallow[0], 190)                         # lo poco hondo, en escalones
    band(sea & (d2 > 12) & (d2 <= 22), shallow[1], 120)
    band(sea & (d2 > 22) & (d2 <= 34), shallow[2], 60)
    if deep:                                                                  # lo hondo (deep=False: poco hondo, en el que se mete Snake)
        band(sea & (d2 > 56) & (d2 <= 84), "#0e2a36", 70)
        band(sea & (d2 > 84), "#0c2430", 110)
    F.obj.alpha_composite(Image.fromarray(np.where(cmask(SEA)[..., None], over, 0).astype(np.uint8), "RGBA"))
    return SEA

def bridge(R, X0, X1, Y0, Y1, snow=False):
    """un puente de madera de norte a sur sobre el agua (px de arte, R de Floor): tablas de lado a lado (con su veta y las juntas en sombra),
    sus largueros con luz arriba a los dos lados y su sombra en el agua; snow: con nieve en los largueros y en los cantos de las tablas"""
    R(X0 - 2, Y0 + 6, X1 + 4, Y1 + 2, (10, 20, 30, 90))                             # (su sombra en el agua)
    for yy in range(Y0, Y1, 6):
        R(X0, yy, X1, yy + 5, "#8a6f4e"); R(X0, yy, X1, yy + 1, "#a88b64"); R(X0, yy + 5, X1, yy + 6, "#4e3d2a")
        for xx in range(X0 + 7 + (yy // 6 % 2) * 9, X1 - 4, 18): R(xx, yy + 2, xx + 5, yy + 3, "#765d40")
    for xx in (X0 - 3, X1 - 3):
        R(xx, Y0 - 2, xx + 6, Y1 + 2, "#5e4a33"); R(xx, Y0 - 2, xx + 6, Y0, "#b49670"); R(xx + 1, Y0, xx + 2, Y1 + 2, "#9c7f59")
        for yy in range(Y0 + 4, Y1, 24): R(xx - 1, yy, xx + 7, yy + 3, "#3e3022")
    if snow:
        for xx in (X0 - 3, X1 - 3): R(xx, Y0 - 3, xx + 6, Y0 - 1, "#eef3f9"); R(xx + 1, Y0 - 1, xx + 6, Y0, "#cfd9e7")
        for yy in range(Y0, Y1, 6):
            for xx in range(X0 + 2 + (yy * 7) % 11, X1 - 3, 13): R(xx, yy, xx + 4 + (yy // 6) % 3, yy + 1, "#e3eaf3")

def bridge_ew(R, X0, X1, Y0, Y1):
    """el mismo puente de madera, de este a oeste (sobre un arroyo que baja): las tablas de arriba abajo, con la luz por la izquierda y la
    junta en sombra a la derecha; sus largueros arriba (con luz) y abajo (en sombra, mas grueso: se le ve el canto) y su sombra en el agua,
    debajo"""
    R(X0 + 2, Y1 - 2, X1 + 2, Y1 + 6, (10, 20, 30, 90))                             # (su sombra en el agua, debajo)
    for xx in range(X0, X1, 6):
        R(xx, Y0, xx + 5, Y1, "#8a6f4e"); R(xx, Y0, xx + 1, Y1, "#a88b64"); R(xx + 5, Y0, xx + 6, Y1, "#4e3d2a")
        for yy in range(Y0 + 7 + (xx // 6 % 2) * 9, Y1 - 4, 18): R(xx + 2, yy, xx + 3, yy + 5, "#765d40")
    R(X0 - 2, Y0 - 3, X1 + 2, Y0 + 3, "#5e4a33"); R(X0 - 2, Y0 - 3, X1 + 2, Y0 - 1, "#b49670"); R(X0, Y0 + 1, X1, Y0 + 2, "#9c7f59")
    R(X0 - 2, Y1 - 3, X1 + 2, Y1 + 4, "#5e4a33"); R(X0 - 2, Y1 - 3, X1 + 2, Y1 - 1, "#9c7f59"); R(X0 - 2, Y1 + 2, X1 + 2, Y1 + 4, "#3e3022")
    for xx in range(X0 + 4, X1, 24):
        for yy in (Y0 - 3, Y1 - 3): R(xx, yy - 1, xx + 3, yy + 7, "#3e3022")

def pond(AW, AH, rects, r=12):
    """el agua como en Pokemon (Anil, B/N: el autor): por la cuadricula, rectangulos de casillas (x0, y0, x1, y1, inclusive) con sus esquinas
    redondeadas (r px); su union, como mascara en px de arte"""
    from PIL import ImageDraw
    m = Image.new("L", (AW, AH), 0); d = ImageDraw.Draw(m)
    for x0, y0, x1, y1 in rects: d.rounded_rectangle((x0 * A, y0 * A, (x1 + 1) * A - 1, (y1 + 1) * A - 1), radius=r, fill=255)
    return np.asarray(m) > 0

