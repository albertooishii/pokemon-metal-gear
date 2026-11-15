#!/usr/bin/env python3
"""Piezas del alto horno (MGS1, tras la puerta 6 del campo nevado): a partir de las de Pokemon Anil (su hoja Interior1, piezas al estilo de la
guarida Rocket de Oro HeartGold y Plata SoulSilver), recoloreadas a oxido apagado (MGS), y la pared del Hangar en oxido. A 1x (16 px de arte por
casilla), en un mapa de bloques (sotano.Floor). Aprobadas por el autor el 15-nov-2026:
  - FLOOR: el suelo de la nave, la chapa con tornillos (frente a la de refuerzo en X y la lisa)
  - GRATE: la rejilla de las pasarelas (por los agujeros de la malla, el hueco oscuro)
  - wall(F, ...): la pared de la nave, la del Hangar (columnas cada 3 casillas y paneles rebajados) en oxido; con pipes (dos tuberias a lo
    largo, con bridas), vents (rejillas de ventilacion de Anil, en medio de sus paneles) y arch (el arco de tubos de Anil, contra ella):
    las tres se reparten por la nave
  - ledge(F, ...): la cornisa alta sobre el foso (chapa y la pared bajando al metal, con su luz: molten_glow)
  - corridor(F, ...): el pasillo de la entrada (escalera de bajada a la puerta 6 entre los muros del pasillo de Mantis)
  - crawl_grate(F, ...): la rejilla grande por la que se pasa gateando por debajo, con su tubo de anillas
  - oxido(R): las piezas del 2F del Hangar (pasarela.py: rejilla de lineas, cara, escalera; barandilla.py), pintadas en oxido
El foso de metal fundido, aparte: tools/foso_metal.py (un autotile animado).
Uso: python3 tools/blocks/horno.py -> work/capturas/horno_piezas.png (las piezas en un trozo de nave, para verlas)
     python3 tools/blocks/horno.py --pasarela -> work/capturas/pasarela_horno.png (la pasarela, su escalera y su barandilla)
     python3 tools/blocks/horno.py --cornisa -> work/capturas/cornisa_horno.png
     python3 tools/blocks/horno.py --pasillo -> work/capturas/pasillo_horno.png
     python3 tools/blocks/horno.py --gatear -> work/capturas/gatear_horno.png"""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
from sotano import Floor, A, cells
from pasarela import flight_up, grating, deck_face
import barandilla

ANIL = "referencias/anil/Pokemon Anil v4.14/Graphics/Tilesets/Interior1.png"
_sheet = np.array(Image.open(ANIL).convert("RGBA"))
def anil(x, y, w=32, h=32): return _sheet[y:y + h, x:x + w][::2, ::2]   # una pieza de Interior1 (en px de su hoja: dobles), a 1x

def lum(t): return 0.3 * t[..., 0] + 0.59 * t[..., 1] + 0.11 * t[..., 2]
def rust(t, base=(112, 90, 76), spread=(64, 52, 42)):                  # a oxido apagado: cada pixel, por su luz, en una rampa de marron
    out = t.copy(); L = lum(t.astype(float)); on = t[..., 3] > 0
    k = (L - L[on].min()) / max(1, L[on].max() - L[on].min()) - 0.5
    for i in range(3): out[..., i] = np.clip(base[i] + spread[i] * k, 0, 255)
    return out

Y2, Y4 = 2 * 2560, 4 * 2560                                             # (los trozos de la hoja con el arco de tubos y con las chapas)
FLOOR = rust(anil(192, Y4 + 192))[..., :3].copy()                       # la chapa con tornillos
_g = rust(anil(64, Y4 + 192), base=(92, 80, 72), spread=(40, 34, 30))   # la rejilla (el tramo de en medio de su tira)
_g[_g[..., 3] < 128] = (34, 28, 26, 255)
GRATE = _g[..., :3].copy()
VENT = rust(anil(8, Y4 + 302, 48, 40), base=(96, 80, 70), spread=(70, 58, 50))          # rejilla de ventilacion (24x20)
ARCH = rust(anil(0, Y2 + 1765, 128, 96), base=(112, 92, 80), spread=(110, 92, 80))     # arco de tubos (4x3 casillas)

def hx(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def blue(t):                                                            # una pieza, en el acero azulado de la zona del montacargas (el autor; la
    L = lum(t.astype(float))                                            #   chapa del alto horno y las salas del montacargas)
    return np.dstack([np.clip(L * k + a, 0, 255) for k, a in ((0.78, 4), (0.86, 8), (0.96, 14))]).astype(np.uint8)
def mix(a, b, f): return tuple(int(x * (1 - f) + y * f) for x, y in zip(a, b))
W_BASE, W_LITE, W_DARK, W_COL = hx("#6e5a4e"), hx("#86705f"), hx("#4a3c35"), hx("#5c4a40")
EDGE_LITE, EDGE_DARK, FOOT = hx("#a08672"), hx("#4c3e36"), hx("#352b26")
PIPE = [hx(c) for c in ("#3e332d", "#8a7666", "#a48c78", "#7a6658", "#5e4e44", "#463a33", "#3a302a")]   # tubo: de su luz arriba a su sombra

def _box(F, x0, y0, x1, y1, c): F.R(x0, y0, x1 + 1, y1 + 1, c)         # (rectangulo con los extremos incluidos)

def wall(F, x0, x1, yb, rows=4):
    """la pared de la nave: filas yb-rows+1..yb, de x0 a x1 (casillas); mas oscura hacia abajo, su canto con luz, su pie y su sombra"""
    X0, X1, Y0, Y1 = x0 * A, (x1 + 1) * A, (yb - rows + 1) * A, (yb + 1) * A
    for k, yy in enumerate(range(Y0, Y1)): F.R(X0, yy, X1, yy + 1, mix(W_BASE, W_DARK, k / (Y1 - Y0 - 1) * 0.45))
    for xx in range(X0, X1, 48):                                        # columnas cada 3 casillas y un panel rebajado entre ellas
        xe = min(xx + 48, X1)
        _box(F, xx, Y0, xx + 4, Y1 - 1, W_COL); _box(F, xx, Y0, xx, Y1 - 1, W_LITE); _box(F, xx + 4, Y0, xx + 4, Y1 - 1, W_DARK)
        if xe - xx > 24:
            _box(F, xx + 11, Y0 + 14, xe - 7, Y0 + 30, mix(W_BASE, W_DARK, 0.35))
            _box(F, xx + 11, Y0 + 14, xe - 7, Y0 + 14, W_LITE); _box(F, xx + 11, Y0 + 30, xe - 7, Y0 + 30, W_DARK)
    _box(F, X0, Y0, X1 - 1, Y0 + 2, EDGE_LITE); _box(F, X0, Y0 + 3, X1 - 1, Y0 + 3, EDGE_DARK)
    _box(F, X0, Y1 - 3, X1 - 1, Y1 - 1, FOOT)
    F.shadow(X0, Y1, X1)
    F.blocked |= cells(x0, yb - rows + 1, x1, yb)

def _flange(F, xx, Y, w=4, out=1):                                      # brida de un tubo (out: lo que sobresale arriba y abajo)
    _box(F, xx, Y - out, xx + w - 1, Y + 6 + out, hx("#6a584c")); _box(F, xx, Y - out, xx + w - 1, Y - out, hx("#b29a86"))
    _box(F, xx, Y + 6 + out, xx + w - 1, Y + 6 + out, hx("#3a302a"))
def pipes(F, x0, x1, yb, rows=4):                                       # dos tuberias a lo largo de la pared, con bridas cada 2 casillas y,
    X0, X1, Y0 = x0 * A, (x1 + 1) * A, (yb - rows + 1) * A              #   en sus puntas, una brida mas grande que las remata
    for Y in (Y0 + 2 * A + 10, Y0 + 3 * A + 2):
        for k, c in enumerate(PIPE): _box(F, X0 + 2, Y + k, X1 - 3, Y + k, c)
        for xx in range(X0 + 12, X1 - 12, 32): _flange(F, xx, Y)
        _flange(F, X0 + 1, Y, 5, 2); _flange(F, X1 - 6, Y, 5, 2)

def vents(F, x0, x1, yb, rows=4, panels=(1, 3)):                        # rejillas de ventilacion en medio de esos paneles (0: el primero)
    Y0 = (yb - rows + 1) * A
    for k in panels: F.obj.alpha_composite(Image.fromarray(VENT), (x0 * A + 48 * k + 12, Y0 + 12))

def arch(F, x, yb):                                                     # el arco de tubos contra la pared (pie en yb): sus bases, enteras en la
    F.obj.alpha_composite(Image.fromarray(ARCH), (x * A, (yb - 1) * A))   #   fila de suelo de debajo de la pared (el autor) y los tubos subiendo
    F.blocked |= cells(x, yb + 1, x + 3, yb + 1)                        #   por ella; esa fila, sin paso (pegado a la pared: no se rodea)

STEEL_K, RAIL_K = ((1.0, 4), (0.83, 3), (0.71, 2)), ((1.02, 12), (0.80, 4), (0.64, 2))   # (la barandilla, mas viva: que se lea sobre la rejilla)
def oxido(R, rail=False):                                               # R que pinta en oxido lo que las piezas del Hangar pintan en acero:
    def W(x0, y0, x1, y1, c):                                           #   cada color, por su luz (lo semitransparente, las sombras, igual)
        c = Floor.C(c)
        if c[3] == 255:
            L = lum(np.array(c[:3], float)); c = tuple(int(np.clip(L * k + a, 0, 255)) for k, a in (RAIL_K if rail else STEEL_K)) + (255,)
        R(x0, y0, x1, y1, c)
    return W

GLOW = np.array((236, 150, 60), float)                                  # la luz del metal fundido
def molten_glow(F, X0, X1, Y0, Y1, k=0.42):                             # que sube por una cara junto al foso (MGS1: luz rojiza), mas fuerte abajo
    o = np.array(F.obj).astype(float)
    for i, yy in enumerate(range(Y0, Y1)):
        f = (i / max(1, Y1 - Y0 - 1)) ** 1.6 * k; o[yy, X0:X1, :3] = o[yy, X0:X1, :3] * (1 - f) + GLOW * f
    F.obj.paste(Image.fromarray(o.astype(np.uint8)), (0, 0))

LEDGE = np.clip(FLOOR.astype(int) * 1.06 + 4, 0, 255).astype(np.uint8)  # (la chapa, algo mas clara: mas cerca de la luz)
def ledge(F, x0, x1, y, rows=3):                                        # la cornisa alta sobre el foso (y: su fila), sin barandilla (MGS1: se cruza
    F.paint(cells(x0, y, x1, y), LEDGE)                                 #   pegado a la pared): chapa y, debajo, la pared de paneles bajando rows
    wall(F, x0, x1, y + rows, rows=rows)                                #   filas hasta el metal, con su luz (aprobada por el autor, la C)
    molten_glow(F, x0 * A, (x1 + 1) * A, (y + 1) * A, (y + rows + 1) * A)

def _pasarela():                                                        # la pasarela contra la pared: rejilla, cara, escalera y barandilla
    import foso_metal as fm
    from PIL import ImageDraw
    W, H = 20, 14; UP = cells(0, 4, W - 1, 5); SX0, SX1 = 12, 13
    F = Floor(W, H); F.paint(cells(0, 9, W - 1, H - 1), FLOOR)
    wall(F, 0, W - 1, 3); vents(F, 0, W - 1, 3, panels=(1, 4))
    def U(x0, y0, x1, y1, c, img=None):
        img = img or F.up; c = Floor.C(c)
        if c[3] == 255: ImageDraw.Draw(img).rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
        else: img.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
    grating(oxido(U), None, UP, UP)                                     # (maciza: debajo, la cara)
    deck_face(oxido(F.R), 0, 6 * A, SX0 * A, 9 * A); deck_face(oxido(F.R), (SX1 + 1) * A, 6 * A, W * A, 9 * A)
    flight_up(oxido(F.R), SX0 * A - 1, (SX1 + 1) * A, 6 * A, 9 * A); F.shadow(0, 9 * A, W * A)
    XL, XR = SX0 * A - 5, (SX1 + 1) * A - 1; RF = oxido(lambda *a: U(*a, img=F.front), True)
    barandilla.fence([(RF, 0, XL + 4, 6 * A), (RF, XR, W * A, 6 * A)],
                     [(oxido(F.R, True), XL, 6 * A, 9 * A, False), (oxido(F.R, True), XR, 6 * A, 9 * A, False)])
    ground = np.zeros((F.AH, F.AW), bool); ground[9 * A:] = True; barandilla.cast(lambda: F.obj, ground)
    im = Image.fromarray(F.G).convert("RGBA"); im.alpha_composite(Image.fromarray(fm.compose(cells(2, 10, 7, 12), fm.FRAMES[0], W, H)))
    for L in (F.obj, F.up, F.front, F.air): im.alpha_composite(L)
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save("work/capturas/pasarela_horno.png")
    im.crop((8 * A, 3 * A, 18 * A, 11 * A)).resize((10 * A * 4, 8 * A * 4), Image.NEAREST).save("work/capturas/pasarela_horno_cerca.png")
    print("work/capturas/pasarela_horno.png y _cerca.png")

def _cornisa():                                                         # la cornisa sobre el foso, para verla
    import foso_metal as fm
    W, H, Y = 16, 13, 4
    F = Floor(W, H); F.paint(cells(0, 11, W - 1, H - 1), FLOOR)
    wall(F, 0, W - 1, Y - 1); vents(F, 0, W - 1, Y - 1, panels=(1, 3)); ledge(F, 0, W - 1, Y)
    pit = {(x + 1, y) for x in range(-1, W + 1) for y in range(Y + 4, 11)}
    im = Image.fromarray(F.G).convert("RGBA")
    im.alpha_composite(Image.fromarray(fm.compose(pit, fm.FRAMES[0], W + 2, H)[:, A:(W + 1) * A].copy())); im.alpha_composite(F.obj)
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save("work/capturas/cornisa_horno.png"); print("work/capturas/cornisa_horno.png")

def corridor(F, xs, y0, y1, stairs=6, down=False):                     # el pasillo de la entrada (MGS1: escalera de bajada hasta la puerta 6, entre
    from hangar_rooms import GRATE as STEEL_GRATE                       #   muros de acero azulado; referencias/horno_pasillo_entrada_mgs1.webp; la
    import torre                                                        #   A del autor): xs, sus dos columnas; de la fila y0 (arriba, donde llega
    x0, x1 = xs                                                         #   la pasarela) a y1 (el muro de abajo, con la salida y su felpudo); los
    F.paint(cells(x0, y0, x1, y1 - 1), STEEL_GRATE)                     #   muros, los del pasillo de Mantis (caps); la escalera, de chapa y larga;
    if down:                                                            #   down: baja hacia arriba, hasta un rellano delante de la puerta del fondo
        from pasarela import flight_down                               #   (la del pasillo del alto horno: en MGS1 se baja a su puerta 6; el autor)
        flight_down(F.R, x0 * A, (x1 + 1) * A, (y0 + 1) * A, (y0 + 1 + stairs) * A); F.stairs |= cells(x0, y0 + 1, x1, y0 + stairs)
    else:
        flight_up(F.R, x0 * A, (x1 + 1) * A, y0 * A, (y0 + stairs) * A); F.stairs |= cells(x0, y0, x1, y0 + stairs - 1)
    F.caps([(x0 - 1, x0 - 1, y0, y1 - 1), (x1 + 1, x1 + 1, y0, y1 - 1)]); torre.exit_bottom(F, xs, y1)   # (los tabiques, hasta el suelo: el autor)

def _pasillo():                                                         # el pasillo de la entrada, para verlo (bajo la pasarela flotante)
    import foso_metal as fm
    from PIL import ImageDraw
    W, H = 10, 13
    F = Floor(W, H); F.paint(cells(0, 4, 2, H - 2) | cells(7, 4, 9, H - 2), FLOOR); corridor(F, (4, 5), 4, H - 1)
    for x in (0, 1, 2, 7, 8, 9): F.R(x * A, (H - 1) * A, (x + 1) * A, H * A, "#0b0e12")
    def U(x0, y0, x1, y1, c, img=None):
        img = img or F.up; c = Floor.C(c); x0, x1 = max(0, x0), min(F.AW, x1)
        if x1 <= x0: return
        if c[3] == 255: ImageDraw.Draw(img).rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
        else: img.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
    clear = lambda x0, y0, x1, y1: ImageDraw.Draw(F.up).rectangle((x0, y0, x1 - 1, y1 - 1), fill=(0, 0, 0, 0))
    grating(oxido(U), clear, cells(4, -1, 5, 3), set())                 # la pasarela flotante (puente: por la rejilla se ve el metal)
    RV = oxido(lambda *a: U(*a, img=F.front), True)
    barandilla.rail_v_px(RV, 4 * A - 3, 0, 4 * A, 4 * A, False, False); barandilla.rail_v_px(RV, 6 * A - 2, 0, 4 * A, 4 * A, False, False)
    im = Image.fromarray(F.G).convert("RGBA")
    im.alpha_composite(Image.fromarray(fm.compose({(x, y) for x in range(2, 9) for y in range(0, 4)}, fm.FRAMES[0], W, H)))
    for L in (F.obj, F.up, F.front, F.air): im.alpha_composite(L)
    im.resize((im.width * 3, im.height * 3), Image.NEAREST).save("work/capturas/pasillo_horno.png"); print("work/capturas/pasillo_horno.png")

SLOT = [hx(c) for c in ("#2e2926", "#4a433e", "#625a53", "#7c7268", "#9a8e82")]   # la rejilla de gatear: acero oscuro con la luz del horno
def _slots(w, h, hole):                                                 # chapa perforada con ranuras al tresbolillo (MGS1): huecos de 4x5 px,
    t = np.zeros((h, w, 4), np.uint8); t[...] = SLOT[2] + (255,)        #   barras de 2 en horizontal y de 3 en vertical
    for yy in range(1, h - 5, 8):
        off = 0 if (yy // 8) % 2 == 0 else 3
        for xx in range(-6 + off, w, 6):
            a, b = max(0, xx + 1), min(w, xx + 5)
            if b <= a: continue
            t[yy:yy + 5, a:b] = hole; t[yy, a:b] = (8, 8, 10, 235)                  # (el hueco; su canto de arriba, en sombra)
            t[yy - 1, a:b] = SLOT[3] + (255,); t[yy + 5, a:b] = SLOT[4] + (255,)    # (encima, la barra en sombra; debajo, su canto con luz)
    return t

def crawl_grate(F, x0, x1, y0, y1, skip=(), ht=10):                   # la rejilla grande por la que se pasa gateando por debajo (MGS1: referencias/
    """de x0 a x1, filas y0-y1, levantada ht px (la A del autor): chapa perforada de ranuras al tresbolillo (por los huecos se ve,       #   horno_gatear_
    oscurecido, a Snake gateando debajo), su marco y su frente (el canto y el hueco oscuro), el tubo de anillas detras, a lo largo, y su   #   rejilla_mgs1.webp)
    sombra; debajo, el suelo en sombra. skip: columnas que van por encima (el pasillo de la entrada, que la cruza). En la capa de objetos:
    la prioridad (que tape a Snake debajo), el paso gateando y lo que se bloquea, al montar el mapa"""
    X0, X1, T0, T1 = x0 * A, (x1 + 1) * A, y0 * A - ht, (y1 + 1) * A - ht
    G = F.G.astype(float); G[y0 * A:(y1 + 1) * A, X0:X1] *= 0.38
    for c in skip: G[:, c * A:(c + 1) * A] = F.G[:, c * A:(c + 1) * A]
    F.G[:] = G.astype(np.uint8)
    ta = np.zeros((F.AH, F.AW, 4), np.uint8)
    ta[T0:T1, X0:X1] = _slots(X1 - X0, T1 - T0, (14, 12, 12, 95))
    ta[T0:T0 + 2, X0:X1] = SLOT[4] + (255,); ta[T0 + 2, X0:X1] = SLOT[3] + (255,)          # su marco: el canto de arriba, con luz,
    ta[T0:T1, X0:X0 + 2] = SLOT[3] + (255,); ta[T0:T1, X1 - 2:X1] = SLOT[1] + (255,)       #   y los lados
    ta[T1:T1 + 3, X0:X1] = SLOT[3] + (255,); ta[T1, X0:X1] = SLOT[4] + (255,)              # el frente: el canto (3 px) y el hueco
    for k in range(ht - 3): ta[T1 + 3 + k, X0 + 2:X1 - 2] = (12, 10, 10, 255 - 9 * k)     #   por el que se gatea, oscuro
    ta[T1 + 3:T1 + ht, X0:X0 + 2] = SLOT[2] + (255,); ta[T1 + 3:T1 + ht, X1 - 2:X1] = SLOT[1] + (255,)   # (sus patas)
    PY = T0 - 12                                                        # el tubo de anillas, detras, a lo largo: un cilindro (luz arriba, sombra
    for i, c in enumerate((SLOT[1], SLOT[3], SLOT[4], SLOT[4], SLOT[3], SLOT[2], SLOT[2], SLOT[1], SLOT[1], SLOT[0], SLOT[0])):   #   abajo) con
        ta[PY + i, X0 + 2:X1 - 2] = c + (255,)                          #   sus anillas cada 4 px y las bocas
    for xx in range(X0 + 4, X1 - 4, 4):
        ta[PY + 1:PY + 10, xx] = SLOT[0] + (255,); ta[PY + 2:PY + 4, xx + 1] = SLOT[4] + (255,)
    for xx in (X0, X1 - 3): ta[PY - 1:PY + 12, xx:xx + 3] = SLOT[1] + (255,); ta[PY - 1, xx:xx + 3] = SLOT[4] + (255,)
    ta[PY + 11:PY + 13, X0:X1] = (8, 12, 22, 110)                       # (su sombra, en la rejilla)
    ta[(y1 + 1) * A:(y1 + 1) * A + 5, X0:X1] = (8, 12, 22, 90)          # (la de la rejilla, en el suelo)
    for c in skip: ta[:, c * A:(c + 1) * A] = 0                         # (bajo lo que la cruza por encima, no se ve)
    top = Image.fromarray(ta); top.alpha_composite(F.obj); F.obj.paste(top, (0, 0))   # (lo que ya hay, el pasillo, por encima)

def _gatear():                                                          # la rejilla de gatear bajo el pasillo de la entrada, para verla
    W, H, Y0, Y1 = 14, 10, 4, 5
    walk = np.array(Image.open("game/Graphics/Characters/snake_walk.png").convert("RGBA"))[::2, ::2]
    crawl = np.array(Image.open("game/Graphics/Characters/snake_crouch.png").convert("RGBA"))[::2, ::2]
    F = Floor(W, H); F.paint(cells(0, 0, W - 1, H - 2), FLOOR); corridor(F, (6, 7), 0, H - 1, stairs=3)
    for x in [x for x in range(W) if x not in (6, 7)]: F.R(x * A, (H - 1) * A, (x + 1) * A, H * A, "#0b0e12")
    crawl_grate(F, 1, 12, Y0, Y1, skip=range(5, 9))
    im = Image.fromarray(F.G).convert("RGBA")
    im.alpha_composite(Image.fromarray(crawl[64:96, 0:32].copy()), (2 * A, (Y0 + 1) * A - 32))   # Snake, gateando por debajo
    im.alpha_composite(F.obj)
    im.alpha_composite(Image.fromarray(walk[64:96, 0:32].copy()), (10 * A, (Y1 + 3) * A - 32))   # y de pie, delante, para la escala
    im.resize((im.width * 3, im.height * 3), Image.NEAREST).save("work/capturas/gatear_horno.png"); print("work/capturas/gatear_horno.png")

if __name__ == "__main__" and "--gatear" in sys.argv: _gatear()
elif __name__ == "__main__" and "--pasillo" in sys.argv: _pasillo()
elif __name__ == "__main__" and "--cornisa" in sys.argv: _cornisa()
elif __name__ == "__main__" and "--pasarela" in sys.argv: _pasarela()
elif __name__ == "__main__":
    import foso_metal as fm
    W, H, rows = 36, 9, 4
    F = Floor(W, H); F.paint(cells(0, 0, W - 1, H - 1), FLOOR); F.paint(cells(10, rows, 10, H - 1), GRATE)
    wall(F, 0, 11, rows - 1); wall(F, 12, 23, rows - 1); vents(F, 12, 23, rows - 1); pipes(F, 12, 23, rows - 1)
    wall(F, 24, 35, rows - 1); vents(F, 24, 35, rows - 1, panels=(0, 3)); arch(F, 28, rows - 1)
    im = Image.fromarray(F.G).convert("RGBA"); im.alpha_composite(F.obj)
    cells_pit = {(x, y) for x in range(1, 6) for y in range(5, 8)} | {(x, y) for x in range(4, 8) for y in range(7, 9)}
    im.alpha_composite(Image.fromarray(fm.compose(cells_pit, fm.FRAMES[0], W, H)))
    im.resize((im.width * 3, im.height * 3), Image.NEAREST).save("work/capturas/horno_piezas.png")
    print("work/capturas/horno_piezas.png", im.size)
