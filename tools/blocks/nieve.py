#!/usr/bin/env python3
"""Texturas y piezas del exterior nevado de Shadow Moses, compartidas por los mapas de fuera (Muelle, Helipuerto, Canon,
Pasillo subterraneo): la nieve (con destellos), el vacio, la roca de los acantilados (con vetas claras) y el hormigon del
Helipuerto (losas de 4x4 casillas), que se repiten cada 128 px (8x8 casillas); la hierba alta nevada del kit Essentials-BW
(snow_grass), los paneles de las fachadas (panel_wall), el techo de los bloques de hormigon (concrete_slab) y los bidones
quimicos del Muelle (drum)."""
import numpy as np
from scipy import ndimage
from paintlib import dither_levels, rng

P = 128
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
def periodic(n, seed, sig):
    r = rng(seed); v = sum(ndimage.gaussian_filter(r.random((n, n)), s, mode="wrap") * w for s, w in sig)
    return (v - v.min()) / (v.max() - v.min() + 1e-9)

VOID = ramp("#090c14", "#0d121c", "#121a28", "#182235")[dither_levels(periodic(P, 1, ((10, 0.8), (3, 0.2))), 4, 0.7)]
SNOW = ramp("#b4c1d6", "#c2cee0", "#cfd9e8", "#dbe3ef")[dither_levels(0.2 + periodic(P, 2, ((14, 1.0), (4, 0.25))) * 0.6, 4, 0.35)].copy()
_sp = rng(3).random((P, P)); SNOW[_sp > 0.993] = hexc("#f2f6fb"); SNOW[_sp < 0.006] = hexc("#a3b1c8")   # destellos
CONC = ramp("#454c59", "#4a5260", "#4f5766")[dither_levels(0.3 + periodic(P, 6, ((12, 1.0), (3, 0.3))) * 0.4, 3, 0.25)].copy()
for _g in (0, 64):                                                              # losas del helipuerto
    CONC[:, _g] = hexc("#353b46"); CONC[_g, :] = hexc("#353b46"); CONC[1:, _g + 1] = hexc("#596273"); CONC[_g + 1, 1:] = hexc("#596273")

def rock(AW, AH):
    """roca de acantilado del tamano del mapa (px) y sus vetas claras (mascara)"""
    tile = lambda t: np.tile(t, (AH // 64 + 1, AW // 64 + 1))[:AH, :AW]
    face = ramp("#2a3550", "#334060", "#3c4b6e", "#4a5a80")[dither_levels(tile(periodic(64, 33, ((2, 1.0),))), 4, 0.8)]
    return face, tile(periodic(64, 34, ((1.2, 1.0),))) > 0.66

# hierba alta del kit Essentials-BW (su 3x3 de Outdoor_winter o de Outdoor_summer, a sus pixeles reales): la baldosa de cada casilla de una
# zona (esquinas, bordes y centro segun sus vecinas), de A px; recolor(kit) -> kit, sus colores (los verdes de invierno, los apagados de MGS)
def tall_grass(cells, sheet, recolor, A=16):
    from PIL import Image
    kit = recolor(np.asarray(Image.open(sheet).convert("RGBA")).astype(float)[128:224:2, 128:224:2])
    out = {}
    for (x, y) in cells:
        col = 0 if (x - 1, y) not in cells else 2 if (x + 1, y) not in cells else 1
        row = 0 if (x, y - 1) not in cells else 2 if (x, y + 1) not in cells else 1
        out[(x, y)] = kit[row * A:(row + 1) * A, col * A:(col + 1) * A].clip(0, 255).astype(np.uint8)
    return out

# la nevada, en verdes de invierno: la del Helipuerto (aprobada), el Canon y el campo nevado
def snow_grass(cells, A=16):
    def winter(kit):
        lum = kit[..., :3] @ [0.3, 0.59, 0.11]; sol = kit[..., 3] > 250
        cut = np.quantile(lum[sol], [0.22, 0.5, 0.78, 0.92])
        tones = np.array([hexc(h)[:3] for h in ("#1d4a43", "#2c6a5c", "#3f8c74", "#68b092", "#eef4fb")], float)
        snowy = kit.copy(); snowy[sol, :3] = tones[np.searchsorted(cut, lum[sol])]; return snowy
    return tall_grass(cells, "referencias/essentials_bw/Outdoor_winter.png", winter, A)
GRASS_ATTR = (0x40, 0, 2)                                                       # (paso de mata: Snake se hunde; etiqueta 2: hierba)

# fachada de hormigon en paneles (la del Helipuerto): juntas cada step px y panel rehundido; R(x0, y0, x1, y1, color) del lienzo
def panel_wall(R, x0, y0, x1, y1, base, lite, dark, step):
    R(x0, y0, x1, y1, base)
    for xx in range(x0, x1, step):
        xe = min(xx + step, x1)                                                        # el ultimo panel no se sale del muro
        R(xx, y0, xx + 1, y1, dark); R(xx + 1, y0, xx + 2, y1, lite)                    # juntas
        if xe - xx > 14:
            R(xx + 6, y0 + 6, xe - 6, y1 - 6, lite); R(xx + 7, y0 + 7, xe - 6, y1 - 6, base)   # panel rehundido
            R(xx + 6, y1 - 7, xe - 6, y1 - 6, dark)
    R(x0, y0, x1, y0 + 2, lite); R(x0, y1 - 3, x1, y1, dark)

# bidon quimico gris verdoso del Muelle (MGS1) en la caja x0..x1, top..bot (px): cuerpo en sombra (mira hacia abajo), mas
# oscuro abajo, y tapa con luz; d: ImageDraw del lienzo, C: color con alfa
def drum(d, C, x0, x1, top, bot):
    eh = max(6, (x1 - x0) // 3)
    yb0, yb1 = top + eh // 2, bot - eh // 2
    d.ellipse((x0, bot - eh, x1, bot), fill=C("#38463f"))
    for yy in range(yb0, yb1 + 1):
        k = (yy - yb0) / max(1, yb1 - yb0); c = "#62786b" if k < 0.3 else "#55695e" if k < 0.65 else "#46574e"
        d.line((x0, yy, x1, yy), fill=C(c))
    d.rectangle((x0 + 2, yb0, x0 + 3, yb1 - 2), fill=C("#71877a")); d.rectangle((x1 - 4, yb0, x1, yb1), fill=C("#3f4d45"))   # luz izq., sombra der.
    for k in (1, 2):                                                                    # bandas (tambien en sombra)
        yy_ = yb0 + (bot - top - eh) * k // 3; d.arc((x0, yy_ - eh // 2, x1, yy_ + eh // 2), 0, 180, fill=C("#7a9083" if k == 1 else "#64796d"))
    d.line((x0, yb0, x0, yb1), fill=C("#26302b")); d.line((x1, yb0, x1, yb1), fill=C("#26302b"))
    d.arc((x0, bot - eh, x1, bot), 0, 180, fill=C("#26302b")); d.ellipse((x0, top, x1, top + eh), fill=C("#a9bdb1"), outline=C("#26302b"))
    d.ellipse((x0 + 5, top + 2, x0 + 11, top + eh - 2), fill=C("#7f9588")); d.ellipse((x1 - 9, top + 3, x1 - 5, top + eh - 3), fill=C("#d6ddd2"))

# techo de un bloque grande de hormigon (el del anexo del Helipuerto): losas con aspas de refuerzo y nieve en el canto de arriba;
# R(x0, y0, x1, y1, color) y L(x0, y0, x1, y1, color) del lienzo
def concrete_slab(R, L, X0, Y0, X1, Y1):
    R(X0, Y0, X1, Y1, "#6a7383")
    for xx in range(X0, X1, 24):
        xe = min(xx + 24, X1)
        for yy in range(Y0, Y1, 24):
            ye = min(yy + 24, Y1)
            R(xx, yy, xe, yy + 1, "#7d8796"); R(xx, yy, xx + 1, ye, "#7d8796"); R(xe - 1, yy, xe, ye, "#4f5866"); R(xx, ye - 1, xe, ye, "#4f5866")
            L(xx + 3, yy + 3, xe - 4, ye - 4, "#5d6676"); L(xe - 4, yy + 3, xx + 3, ye - 4, "#5d6676")
    R(X0, Y0, X1, Y0 + 4, "#e3eaf3"); R(X0, Y0 + 4, X1, Y0 + 5, "#b9c5d6")

# bloque de hormigon con techo nevado (los del Helipuerto; el edificio de la puerta 6 del Pasillo, las casetas y edificios del campo
# nevado): el techo (losas con nieve; mira hacia arriba: claro), su canto con luz y la pared, en sombra y mas oscura abajo, con juntas;
# su sombra al suelo y se bloquea entero. F: un sotano.Floor; x0..x1, y0..y1: sus casillas (incluidas); wall: las filas de pared, abajo
def snow_building(F, x0, y0, x1, y1, wall=4):
    R = F.R; X0, X1, YW, Y1 = x0 * 16, (x1 + 1) * 16, (y1 - wall + 1) * 16, (y1 + 1) * 16
    mix = lambda a, b, f: tuple(int(p * (1 - f) + q * f) for p, q in zip(hexc(a), hexc(b)))
    concrete_slab(R, lambda a, b, c, e, col: F.d.line((a, b, c, e), fill=hexc(col) + (255,)), X0, y0 * 16, X1, YW)
    R(X0, YW, X1, YW + 3, "#a3aebd")                                            # canto iluminado del techo
    for k, yy in enumerate(range(YW + 3, Y1)): R(X0, yy, X1, yy + 1, mix("#545d6b", "#363c47", k / (Y1 - YW - 4)))
    for xx in range(X0 + 24, X1, 24): R(xx, YW + 3, xx + 1, Y1 - 3, "#3a414d")   # juntas de la pared
    R(X0, Y1 - 3, X1, Y1, "#272c35"); R(X0, y0 * 16, X0 + 1, Y1, "#20252d")      # su pie y la arista de la izquierda
    for x in range(x0, x1 + 1): F.shadow(x * 16, Y1, (x + 1) * 16)
    F.blocked |= {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}

# muro bajo de hormigon con nieve encima (el patio del camion del campo nevado), que dobla esquinas: pts, sus casillas de vuelta en orden.
# De frente: su tapa con nieve y su cara, en sombra; de lado: su tapa (una franja de 8 px). En cada esquina las tapas se juntan (el tramo de
# frente llega hasta el borde de fuera del de lado) y la cara de frente se corta donde sigue el de lado; los extremos sueltos, su cara
def low_wall_path(F, pts):
    R, A = F.R, 16; mix = lambda a, b, f: tuple(int(p * (1 - f) + q * f) for p, q in zip(hexc(a), hexc(b)))
    segs = list(zip(pts, pts[1:])); sides = [((a, b) if a[1] < b[1] else (b, a)) for a, b in segs if a[0] == b[0]]
    side_x = lambda x: x * A + 1                                                 # (la franja de lado: x*A+1 .. +9)
    def front(a, b):
        (x0, y), (x1, _) = sorted((a, b)); Y = y * A
        j0 = any(x0 == s[0][0] and y in (s[0][1], s[1][1]) for s in sides); j1 = any(x1 == s[0][0] and y in (s[0][1], s[1][1]) for s in sides)
        X0 = side_x(x0) - 1 if j0 else x0 * A                                    # (en una esquina, hasta la arista de fuera del de lado)
        X1 = side_x(x1) + 9 if j1 else (x1 + 1) * A
        R(X0, Y + 2, X1, Y + 7, "#e3eaf3"); R(X0, Y + 7, X1, Y + 8, "#b9c5d6")
        for k, yy in enumerate(range(Y + 8, Y + A)): R(X0, yy, X1, yy + 1, mix("#7a8392", "#545d6b", k / (A - 9)))
        for xe, sg, j in ((X0, 1, j0), (X1, -1, j1)):                            # (sus extremos sueltos: la arista; en una esquina la pone
            if not j: R(min(xe, xe + sg), Y + 2, max(xe, xe + sg), Y + A, "#4b5462")   #   el de lado)
        F.shadow(X0, Y + A, X1, h=4); F.blocked |= {(x, y) for x in range(x0, x1 + 1)}
    def side(t, b):
        x, (y0, y1) = t[0], (t[1], b[1]); X = side_x(x)
        fronts_y = {p[1] for a, b2 in segs if a[1] == b2[1] for p in (a, b2) if p[0] == x}
        Ya = y0 * A + 2 if y0 in fronts_y else y0 * A                            # (desde la tapa del de frente, o desde arriba)
        Yb = y1 * A + 2 if y1 in fronts_y else (y1 + 1) * A - 7                  # (hasta su tapa, o su cara al sur)
        R(X, Ya, X + 8, Yb, "#e3eaf3"); R(X + 6, Ya, X + 8, Yb, "#b9c5d6"); R(X - 1, Ya, X, Yb, "#4b5462"); R(X + 8, Ya, X + 9, Yb, "#4b5462")
        if y1 not in fronts_y:                                                   # (el extremo suelto, al sur: su cara)
            for k, yy in enumerate(range(Yb, Yb + 7)): R(X - 1, yy, X + 9, yy + 1, mix("#7a8392", "#545d6b", k / 6))
            F.shadow(X - 1, Yb + 7, X + 9, h=4)
        F.blocked |= {(x, y) for y in range(y0, y1 + 1)}
    for a, b in segs:
        if a[1] == b[1]: front(a, b)
    for t, b in sides: side(t, b)

# ------------------------------- piezas sueltas de los exteriores (las del Canon, compartidas) -------------------------------
MGS_ROCK = ("#232c3e", "#3c4862", "#5c6a84", "#8290a8", "#aab6c8")             # la roca gris azulada de MGS
_KIT = None
def kit_sprite(box, stops=MGS_ROCK):
    """una roca del kit Essentials-BW (Outdoor_winter: la gris de montana con su base de escarcha, la pequena...), en sus pixeles reales, sin
    el agua de al lado ni su escarcha verdosa, y por su luz a los colores de stops (la roca de MGS; el basalto de la isla Akun...)"""
    global _KIT
    from PIL import Image
    if _KIT is None: _KIT = Image.open("referencias/essentials_bw/Outdoor_winter.png").convert("RGBA")
    a = np.asarray(_KIT.crop(box))[::2, ::2].copy(); rgb = a[..., :3].astype(int)
    a[(rgb[..., 2] > rgb[..., 0] + 60) & (rgb[..., 2] > 150)] = 0
    a[(rgb[..., 1] > rgb[..., 0] + 6) & (a[..., 3] > 0)] = 0
    st = np.array([hexc(h) for h in stops], float)
    l = np.clip((0.3 * rgb[..., 0] + 0.59 * rgb[..., 1] + 0.11 * rgb[..., 2] - 60) / 150, 0, 1) * (len(st) - 1)
    i = np.minimum(l.astype(int), len(st) - 2); f = (l - i)[..., None]
    a[..., :3] = (st[i] * (1 - f) + st[i + 1] * f).astype(np.uint8)
    return Image.fromarray(a)

def ground_shadow(F, ellipses):
    """sombra suave al suelo de varias piezas, de una vez (sin que se sumen donde se tocan): ovalos (x0, y0, x1, y1) en px de arte"""
    from PIL import Image, ImageDraw
    sh = Image.new("L", F.obj.size, 0); sd = ImageDraw.Draw(sh)
    for e in ellipses: sd.ellipse(e, fill=255)
    F.obj.alpha_composite(Image.merge("RGBA", (*[Image.new("L", sh.size, v) for v in (24, 34, 58)], sh.point(lambda v: v * 70 // 255))))

def drift(F, x0, x1, y, A=16):
    """loma: monticulo de nieve bajo y alargado en la fila y (columnas x0-x1), con el borde de arriba irregular y los extremos redondeados;
    tapa con luz que se oscurece hacia el frente. Es un salto de Pokemon: se baja saltando (F.ledges). Su sombra, con ground_shadow"""
    from sotano import lerp
    X0, X1, Y1 = x0 * A + 2, (x1 + 1) * A - 2, (y + 1) * A - 1
    r = rng(x0 * 7 + y); ph = r.random() * 6
    for xx in range(X0, X1):
        f = (xx - X0) / (X1 - X0 - 1)
        end = min(1.0, min(f, 1 - f) * 7) ** 0.7                                # los extremos, mas bajos y redondeados
        hh = min(15, int((13 + 2 * np.sin(xx * 0.06 + ph) + 1.2 * np.sin(xx * 0.23 + ph * 2)) * end))   # (sin salirse de su fila)
        if hh < 2: continue
        for k in range(hh):
            g = k / max(1, hh - 1)                                               # 0 arriba, 1 al pie
            col = lerp("#eef3f9", "#cdd7e6", g / 0.5) if g < 0.5 else lerp("#cdd7e6", "#9fadc4", (g - 0.5) / 0.5)
            F.obj.putpixel((xx, Y1 - hh + k), col + (255,))
    F.ledges |= {(x, y) for x in range(x0, x1 + 1)}
def drift_shadows(F, drifts, A=16): ground_shadow(F, [(x0 * A + 4, (y + 1) * A - 5, (x1 + 1) * A - 4, (y + 1) * A + 4) for x0, x1, y in drifts])

def snow_ledge(F, x0, x1, y, rocky=False, A=16, seed=0):
    """cornisa de nieve: un escalon de B/N que se baja saltando (F.ledges), en la fila y (columnas x0-x1). Arriba sigue la nieve del suelo, del
    mismo tono y sin separacion (el autor), hasta su borde irregular; debajo, la cara del escalon en sombra (de nieve; rocky: con una veta de la
    roca de MGS), que baja hasta el suelo de abajo, con su pie y su sombra; en los extremos, el escalon se rebaja hasta fundirse con la nieve"""
    lerp = lambda c0, c1, f: tuple(int(a * (1 - f) + b * f) for a, b in zip(*(hexc(c) if isinstance(c, str) else c for c in (c0, c1))))
    r = rng(seed + x0 * 7 + y * 13); ph = r.random() * 6
    X0, X1 = x0 * A + 1, (x1 + 1) * A - 1
    Yb = (y + 1) * A                                                             # (el pie: el suelo de abajo empieza en la fila de debajo)
    for xx in range(X0, X1):
        f = (xx - X0) / max(1, X1 - X0 - 1)
        end = min(1.0, min(f, 1 - f) * 6) ** 0.6                                 # (los extremos, mas bajos: se funde con la nieve)
        h = int(round((13 + 1.2 * np.sin(xx * 0.09 + ph) + 0.7 * np.sin(xx * 0.31 + ph * 2)) * end))   # (la cara: lo de encima, el suelo)
        if h < 2: continue
        top = Yb - h                                                              # (el canto de arriba)
        band = Yb - h * 0.55 + 1.5 * np.sin(xx * 0.17 + ph)                       # (la veta de roca, a media cara)
        for yy in range(top, Yb):
            k = yy - top; g = k / max(1, h - 1)                                   # 0 el canto, 1 el pie
            if k == 0: col = "#b9c5d7"                                             # (el borde: la nieve que se dobla hacia abajo)
            else:
                col = lerp("#a9b7cc", "#6f7f9c", g)                              # la cara, mas oscura hacia el pie
                if (xx + int(3 * np.sin(yy * 0.7 + ph))) % 4 == 0: col = lerp(col, "#5f6f8c", 0.35)   # (sus vetas)
                if rocky and abs(yy - band) < 2.2 + np.sin(xx * 0.5 + ph): col = lerp(col, "#4a5670", 0.75)   # (la roca)
            if yy == Yb - 1: col = lerp(col, "#4b5872", 0.7)                     # su pie
            F.obj.putpixel((xx, yy), col + (255,) if isinstance(col, tuple) else hexc(col) + (255,))
    F.ledges |= {(x, y) for x in range(x0, x1 + 1)}
def ledge_shadows(F, ledges, A=16):                                              # (la sombra de las cornisas, en el suelo de debajo)
    ground_shadow(F, [(x0 * A + 6, (y + 1) * A - 4, (x1 + 1) * A - 6, (y + 1) * A + 8) for x0, x1, y in ledges])
