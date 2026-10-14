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
def bw_counter(F, cells, A=16):
    cells = set(cells); R = F.R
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
