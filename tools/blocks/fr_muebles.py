"""Muebles de Pokemon Rojo Fuego/Verde Hoja (tileset 'Interior general' de Pokemon Essentials, game/Graphics/Tilesets) en px de arte (el tileset va x2)."""
from PIL import Image

_TS = None
def _spr(x0, y0, x1, y1):                                                       # recorte del tileset, bajado a px de arte
    global _TS
    if _TS is None: _TS = Image.open("game/Graphics/Tilesets/Interior general.png").convert("RGBA")
    c = _TS.crop((x0, y0, x1, y1)); return c.resize((c.width // 2, c.height // 2), Image.NEAREST)
def fr_pc(): return _spr(15, 5899, 65, 5937)                                    # ordenador de tubo con su torre (25x19)
def fr_clipboard(): return _spr(195, 6035, 221, 6065)                           # portapapeles (13x15)
def fr_crt_side(): return _spr(64, 5948, 96, 5996)                              # monitor de tubo visto de lado (mirando a la derecha)

def _mute(c, k=0.4):                                                            # naranjas y verdes apagados a la paleta de MGS
    import numpy as np, colorsys
    a = np.asarray(c).astype(float)
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            r, g, b, al = a[y, x]
            if al == 0: continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if 0.03 < h < 0.5: s *= k; v *= 0.93
            a[y, x, :3] = [q * 255 for q in colorsys.hsv_to_rgb(h, s, v)]
    return Image.fromarray(a.astype(np.uint8), "RGBA")
def fr_machine():                                                               # maquina blanca de laboratorio con tubos (41x39), apagada, sin las marcas del tileset
    import numpy as np
    c = _spr(0, 5700, 90, 5800).crop((0, 6, 41, 45)); a = np.asarray(c).copy()
    a[(a[..., 0] > 200) & (a[..., 1] < 80) & (a[..., 2] < 80)] = 0               # (marcas rojas de casilla vacia)
    a[:8, 32:] = 0                                                              # (y el recuadro blanco de arriba a la derecha)
    return _mute(Image.fromarray(a, "RGBA"))

def fr_generator():                                                             # generador cilindrico con su tubo (hacia la izquierda), apagado
    from PIL import ImageOps
    g = _spr(110, 5697, 180, 5787); p = _spr(176, 5712, 256, 5742)
    c = Image.new("RGBA", (g.width + p.width - 4, g.height), (0, 0, 0, 0)); c.alpha_composite(g, (0, 0)); c.alpha_composite(p, (g.width - 4, 14))
    return ImageOps.mirror(_mute(c.crop(c.getbbox())))

_BW = None
def _bw(x0, y0, x1, y1):                                                        # recorte del tileset de interiores de Blanco/Negro
    global _BW
    if _BW is None: _BW = Image.open("referencias/bw_tilesets/gen5_RriSFxo.png").convert("RGBA")
    c = _BW.crop((x0, y0, x1, y1)); c = c.resize((c.width // 2, c.height // 2), Image.NEAREST); return c.crop(c.getbbox())
def bw_pc(): return Image.fromarray(__import__("numpy").asarray(Image.open("referencias/bw_tilesets/bw_pc.png").convert("RGBA"))[::2, ::2].copy())   # el PC de los Centros Pokemon (16x37; el de la carpa)
def bw_laptop(k=0): return _bw(k * 32, 16216, (k + 1) * 32, 16256)                 # portatil abierto visto de lado (franja 11, filas 27-28): 0-1 gris, 2-3 azul; pares e impares, a cada lado
def _bwc(x0, y0, x1, y1):                                                       # (lo mismo, quitando las marcas rojas de casilla vacia que trae la hoja)
    a = __import__("numpy").asarray(_bw(x0, y0, x1, y1)).copy()
    a[(a[..., 0] > 200) & (a[..., 1] < 60) & (a[..., 2] < 60) | (a[..., :3] == 255).all(-1)] = 0
    c = Image.fromarray(a); return c.crop(c.getbbox())
def bw_cabinet(): return _bwc(98, 16704, 160, 16768)                            # armario gris de baldas con cajas (2 casillas)
def bw_bookshelf(): return _bwc(66, 17446, 96, 17504)                           # libreria negra (1 casilla)
def bw_paper(k=0):                                                               # papeles: 0-1 hoja suelta torcida (dos posturas), 2 hoja doblada en rombo,
    if k < 2: return _bwc(*((190, 12416, 222, 12446), (158, 12462, 188, 12498))[k])   #   3 hoja escrita (las de la mesa del tileset, blancas: sin _bwc)
    if k == 3: return _bw(242, 16110, 256, 16130)
    a = __import__("numpy").asarray(_bw(224, 16095, 248, 16120)).copy(); a[7:, 9:] = 0   # (sin la esquina de la hoja escrita, que la toca)
    c = Image.fromarray(a); return c.crop(c.getbbox())
def bw_chair(): return _bw(64, 15885, 96, 15935)                                # silla blanca vista de lado (mirando a la derecha)
def bw_console(): return _bw(196, 20257, 256, 20348)                            # consola con pantalla de ondas (30x45)
def bw_tube(): return _mute(_bw(16, 20257, 80, 20352), 0.25)                    # tubo de laboratorio (32x47), apagado

# mostrador de oficina de Blanco/Negro (el de los Centros y las oficinas: gen5_RriSFxo, y 14202), de cualquier forma (un conjunto de
# casillas): tapa clara con el canto mas claro donde acaba y, en la ultima fila de cada columna, el frente de panel con su labio
# oscuro y la sombra en el suelo. El panel, gris azulado apagado (en Blanco/Negro, morado)
BW_TOP, BW_EDGE, BW_LIP, BW_PANEL, BW_RIM = (214, 216, 210), (236, 238, 232), (128, 132, 136), (112, 118, 126), (84, 90, 98)
LAB_COUNTER = ((150, 168, 162), (180, 196, 190), (86, 102, 98), (72, 90, 86), (54, 68, 64))   # (gris verdoso: las mesas del laboratorio de MGS1)
def bw_counter(F, cells, A=16, colors=None, behind=False, skip=()):   # behind: su fila de arriba, si se llega a ella desde el suelo, se pisa
    cells = set(cells); R = F.R                                                 #   (por la perspectiva, detras de la mesa) y la mesa tapa a quien esta
    #                                                                             ahi (Floor.behind); skip: casillas con algo encima (un ordenador)
    BW_TOP, BW_EDGE, BW_LIP, BW_PANEL, BW_RIM = colors or (globals()["BW_TOP"], globals()["BW_EDGE"], globals()["BW_LIP"], globals()["BW_PANEL"], globals()["BW_RIM"])
    for x, y in cells:
        X0, Y0, X1, Y1 = x * A, y * A, (x + 1) * A, (y + 1) * A
        last = (x, y + 1) not in cells
        TB = Y1 - 9 if last else Y1                                             # (en la ultima fila, debajo, el frente)
        R(X0, Y0, X1, TB, BW_TOP)
        if (x, y - 1) not in cells: R(X0, Y0, X1, Y0 + 2, BW_EDGE)
        if (x - 1, y) not in cells: R(X0, Y0, X0 + 1, TB, BW_EDGE)
        if (x + 1, y) not in cells: R(X1 - 1, Y0, X1, TB, BW_EDGE); R(X1, Y0 + 2, X1 + 2, Y1, (8, 12, 22, 70))   # (su sombra, a la derecha)
        if last:
            R(X0, TB - 2, X1, TB, BW_EDGE)                                      # canto de la tapa, el labio y el panel con su marco
            R(X0, TB, X1, TB + 2, BW_LIP); R(X0, TB + 2, X1, Y1, BW_PANEL)
            R(X0, TB + 2, X1, TB + 3, BW_RIM); R(X0, Y1 - 1, X1, Y1, BW_RIM)
            if (x - 1, y) not in cells: R(X0, TB + 2, X0 + 1, Y1, BW_RIM)
            if (x + 1, y) not in cells: R(X1 - 1, TB + 2, X1, Y1, BW_RIM)
            F.shadow(X0, Y1, X1, 4)
    F.blocked |= cells
    if behind:
        top = {(x, y) for x, y in cells if (x, y - 1) not in cells and (x, y - 1) not in F.blocked and (x, y) not in skip}
        F.behind |= top; F.blocked -= top

def office_chair(F, x, y, A=16, facing=8):                                                     # silla giratoria de oficina, de espaldas (mira hacia arriba, a su mesa): la de
    R = F.R; cx = x * A + 8; Yb = (y + 1) * A - 2                                #   las celdas del B1 (el vigilante); facing=2, de cara (mira hacia abajo)
    if facing == 2: return _office_chair_front(F, x, y, R, cx, Yb)
    R(cx - 7, Yb - 1, cx + 8, Yb + 2, (8, 12, 22, 95))                          # sombra
    R(cx - 6, Yb - 3, cx + 6, Yb - 2, "#2f353a")                                # base de cinco patas con ruedas
    for wx in (cx - 7, cx - 1, cx + 5): R(wx, Yb - 2, wx + 2, Yb, "#1c2024")
    R(cx - 1, Yb - 7, cx + 1, Yb - 3, "#4a525a")                                # columna
    R(cx - 7, Yb - 11, cx + 7, Yb - 7, "#3a454d"); R(cx - 7, Yb - 11, cx + 7, Yb - 10, "#5d6a73")   # asiento (asoma por los lados)
    R(cx - 6, Yb - 7, cx + 6, Yb - 6, "#262d33")
    R(cx - 5, Yb - 22, cx + 5, Yb - 9, "#4a5660"); R(cx - 4, Yb - 23, cx + 4, Yb - 22, "#4a5660")   # respaldo redondeado, visto por detras
    R(cx - 4, Yb - 23, cx + 4, Yb - 22, "#76838d"); R(cx - 5, Yb - 21, cx - 4, Yb - 10, "#66737d")   # (luz arriba y a la izquierda)
    R(cx + 4, Yb - 21, cx + 5, Yb - 10, "#353f47"); R(cx - 3, Yb - 18, cx + 3, Yb - 13, "#414c55")   # sombra a la derecha y costura
    F.blocked.add((x, y)); F.high.add((x, y - 1))

def fr_pc_back():                                                               # el ordenador de Rojo Fuego (fr_pc) visto por detras, para las mesas que se ven
    import numpy as np                                                          #   desde el lado de la pantalla: sale del de frente (su tapa, su torre y su pie,
    f = np.asarray(fr_pc()).copy(); b = np.zeros((19, 25, 4), np.uint8)         #   tal cual), con la torre a la izquierda, la trasera lisa del monitor y, dentro
    OL, DK, MD, SH, LT, WH = [np.array(c + (255,), np.uint8) for c in ((80, 80, 104), (120, 120, 120), (150, 150, 140), (176, 176, 160), (216, 224, 224), (248, 248, 248))]
    b[:18, 0:8] = f[:18, 16:24]                                                 #   de ella, el culo del tubo en relieve (con el mismo margen arriba y abajo)
    b[8:17, 8] = f[8:17, 15]                                                    # (la sombra de la torre, a su derecha)
    b[8:16, 1:7] = SH; b[8:16, 1] = LT                                          # la torre por detras: lisa, con el ventilador y los conectores
    for y, xs in ((9, (3, 4)), (10, (2, 5)), (11, (2, 5)), (12, (3, 4))): b[y, list(xs)] = DK
    b[10:12, 3:5] = MD; b[14, 2:6] = DK
    b[3:18, 9:24] = f[3:18, 0:15]                                               # el monitor con su pie, tal cual
    b[6:14, 11:23] = SH; b[6:14, 10] = LT; b[13, 10:23] = LT                     # la trasera (sin la pantalla)
    b[6, 12:21] = OL; b[11, 12:21] = OL; b[6:12, 12] = OL; b[6:12, 20] = OL      # el culo del tubo: 3 por dentro arriba y abajo
    b[7, 13:20] = WH; b[8:10, 13:20] = LT; b[10, 13:20] = MD; b[7:11, 19] = MD; b[7:10, 13] = WH
    b[7:12, 21] = MD; b[12, 13:21] = MD                                         # (su sombra en la trasera)
    return Image.fromarray(b, "RGBA")
def _office_chair_front(F, x, y, R, cx, Yb):                                    # la misma silla de cara: el respaldo detras (se ve su cojin) y el asiento delante
    R(cx - 7, Yb - 1, cx + 8, Yb + 2, (8, 12, 22, 95))                          # sombra
    R(cx - 6, Yb - 3, cx + 6, Yb - 2, "#2f353a")                                # base de cinco patas con ruedas
    for wx in (cx - 7, cx - 1, cx + 5): R(wx, Yb - 2, wx + 2, Yb, "#1c2024")
    R(cx - 1, Yb - 6, cx + 1, Yb - 3, "#4a525a")                                # columna
    R(cx - 5, Yb - 23, cx + 5, Yb - 12, "#3a454d"); R(cx - 4, Yb - 24, cx + 4, Yb - 23, "#3a454d")   # respaldo redondeado (su cojin, de cara)
    R(cx - 4, Yb - 24, cx + 4, Yb - 23, "#66737d"); R(cx - 5, Yb - 22, cx - 4, Yb - 12, "#5d6a73"); R(cx + 4, Yb - 22, cx + 5, Yb - 12, "#2a3238")
    R(cx - 3, Yb - 21, cx + 3, Yb - 14, "#45515a")                              # (el cojin, un poco mas claro)
    R(cx - 7, Yb - 12, cx + 7, Yb - 6, "#4a5660"); R(cx - 7, Yb - 12, cx + 7, Yb - 11, "#76838d")   # asiento, visto desde arriba (luz delante)
    R(cx - 7, Yb - 7, cx + 7, Yb - 6, "#262d33"); R(cx + 6, Yb - 11, cx + 7, Yb - 7, "#353f47")
    F.blocked.add((x, y)); F.high.add((x, y - 1))
