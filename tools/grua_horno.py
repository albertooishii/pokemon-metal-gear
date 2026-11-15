#!/usr/bin/env python3
"""La grua del alto horno (MGS1: "pegate a la pared para cruzar esta cornisa alta sobre el foso; agachate cuando se acerque la grua"):
dos cables que bajan a un gancho a la altura de la cabeza de Snake de pie (de pie lo tira al metal: GAME OVER; agachado, pasa por debajo).
Un evento en la fila de la cornisa: fotograma de (ancho de la caja)x96 de arte (de la cornisa a la viga carril, que va justo por encima
de lo alto de la pared), a x2. La C del autor (frente a solo el gancho, como en el mapa del original, y el carro sin carga): el carro en la
viga carril de oxido, el bloque de poleas y el gancho y, colgando de el, una caja metalica grande del escenario (caja.py, la del Muelle);
su sombra, aparte (bajo los personajes: sombra()). La caja, de 3x2 casillas (la 2 del autor, frente a la de 2x2), baja hasta tapar el
pelo de Snake agachado (el autor): de pie se ve que no cabe.
Uso: python3 tools/grua_horno.py -> work/capturas/grua_horno.png (en la cornisa, con Snake de pie y agachado)
     python3 tools/grua_horno.py --install -> game/Graphics/Characters/grua.png y grua_sombra.png (los eventos de la grua: grua.rb)"""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import caja

FH = 96                                                                 # alto del fotograma (arte): el pie, en el fondo de la casilla de la cornisa
HIT = FH - 14                                                           # lo mas bajo de la caja: 14 px sobre el suelo (Snake de pie llega a
                                                                        #   31: le tapa la cabeza y los hombros; agachado, de lado, a 22: la caja,
                                                                        #   delante, le tapa la cabeza al pasar: se ve que de pie no cabe; el autor)
def hx(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
OCHRE = [hx(c) for c in ("#4e3a1e", "#7a5c2c", "#a07c3e", "#c09a52", "#d8b86c")]   # el bloque del gancho: amarillo de maquinaria, apagado
STEEL = [hx(c) for c in ("#3c3936", "#5e5a54", "#8a857d", "#b4afa6")]              # gancho, cables y eslingas
RUSTB = [hx(c) for c in ("#352b26", "#4a3c35", "#6e5a4e", "#86705f", "#a08672")]   # la viga carril (la pared de la nave)

class Canvas:                                                           # (lo de dentro se dibuja centrado en 16 px y se corre dx)
    def __init__(self, w): self.a = np.zeros((FH, w, 4), np.uint8); self.dx = w // 2 - 16
    def R(self, x0, y0, x1, y1, c, raw=False):
        c = c if len(c) == 4 else (hx(c) if isinstance(c, str) else tuple(c) + (255,))
        if not raw: x0, x1 = x0 + self.dx, x1 + self.dx
        sl = self.a[max(0, y0):y1, max(0, x0):x1]
        if c[3] == 255: sl[:] = c
        else: sl[..., :3] = (sl[..., :3] * (1 - c[3] / 255) + np.array(c[:3]) * c[3] / 255).astype(np.uint8); sl[..., 3] = np.maximum(sl[..., 3], c[3])
    def P(self, x, y, c): self.a[y, x + self.dx] = c

def cables(c, top, bot, xs=(11, 19)):                                   # dos cables de 2 px (luz a la izquierda)
    for x in xs: c.R(x, top, x + 1, bot, STEEL[2]); c.R(x + 1, top, x + 2, bot, STEEL[0])

def block(c, y):                                                        # el bloque de poleas (14x8, redondeado) con su eje
    x0, x1 = 9, 23
    c.R(x0, y, x1, y + 8, OCHRE[0])
    c.R(x0 + 1, y + 1, x1 - 1, y + 7, OCHRE[2]); c.R(x0 + 1, y + 1, x1 - 1, y + 3, OCHRE[3]); c.R(x0 + 2, y + 1, x1 - 2, y + 2, OCHRE[4])
    c.R(x0 + 1, y + 6, x1 - 1, y + 7, OCHRE[1]); c.R(x1 - 2, y + 2, x1 - 1, y + 6, OCHRE[1])
    for (px, py) in ((x0, y), (x1 - 1, y), (x0, y + 7), (x1 - 1, y + 7)): c.a[py, px] = 0   # (esquinas redondas)
    c.R(15, y + 3, 17, y + 5, OCHRE[0]); c.P(15, y + 3, OCHRE[1])       # el eje
    return y + 8

HOOK = ["...ab...",                                                    # el gancho (8x9, de x 12 a 19): cana, collar y la curva en J con su
        "...ab...",                                                    #   punta a la izquierda (a, luz; b, medio; c, sombra)
        "..aabc..",
        "....bc..",
        "a....bc.",
        "a....bc.",
        "ab..abc.",
        ".abbbc..",
        "..cc...."]
def hook(c, y):
    for j, row in enumerate(HOOK):
        for i, ch in enumerate(row):
            if ch != ".": c.P(12 + i, y + j, STEEL[{"a": 3, "b": 2, "c": 0}[ch]])
    return y + len(HOOK)

def trolley(c, y):                                                      # el carro sobre la viga: caja con su motor y las ruedas a los lados
    c.R(8, y, 24, y + 7, OCHRE[0]); c.R(9, y + 1, 23, y + 6, OCHRE[2]); c.R(9, y + 1, 23, y + 2, OCHRE[4]); c.R(9, y + 5, 23, y + 6, OCHRE[1])
    c.R(12, y - 3, 20, y, OCHRE[0]); c.R(13, y - 2, 19, y, OCHRE[3])   # el motor, encima
    for x in (8, 22): c.R(x, y + 6, x + 2, y + 9, STEEL[0]); c.P(x, y + 6, STEEL[2])
    for (px, py) in ((8, y), (23, y)): c.a[py, px] = 0

def load(c, y):                                                         # la carga: la caja metalica del escenario (caja.py), de lado a lado del
    W = c.a.shape[1]; cx = W // 2                                       #   fotograma, con dos eslingas del gancho a sus esquinas de arriba
    for xe in (4, W - 5):
        n = abs(xe - cx)
        for i in range(n + 1): c.a[y - 5 + 5 * i // n, cx + (xe - cx) * i // n] = STEEL[2]
    caja.metal_crate(lambda *a: c.R(*a, raw=True), lambda x0, y0, x1, y1, col: [c.R(x0, y0, x1, y0 + 1, col, True), c.R(x0, y1 - 1, x1, y1, col, True),
                     c.R(x0, y0, x0 + 1, y1, col, True), c.R(x1 - 1, y0, x1, y1, col, True)], 1, y, W - 1, HIT)

def crane(w):                                                           # w: la caja, en casillas de ancho
    c = Canvas(w * 16); py = HIT - 30; hy = py - 12; by = hy - 8        # caja de 30 px; gancho de 9 (su curva, 5 por encima de la caja); bloque de 8
    load(c, py); hook(c, hy); block(c, by); cables(c, 13, by); trolley(c, 6)
    return Image.fromarray(c.a)

def sombra(w):                                                          # su sombra en la cornisa, justo debajo (bajo los personajes)
    c = Canvas(w * 16); W = c.a.shape[1]
    c.R(2, FH - 12, W - 1, FH - 4, (8, 12, 22, 70), True); c.R(3, FH - 11, W - 2, FH - 5, (8, 12, 22, 60), True)
    return Image.fromarray(c.a)

def rail_beam(R, x0, x1, y):                                            # la viga carril (I) a lo largo de lo alto de la pared: ala de arriba con
    R(x0, y, x1, y + 2, RUSTB[4]); R(x0, y + 2, x1, y + 3, RUSTB[3])    #   luz, el alma en sombra y el ala de abajo, con remaches cada 3 casillas
    R(x0, y + 3, x1, y + 8, RUSTB[1]); R(x0, y + 8, x1, y + 10, RUSTB[2]); R(x0, y + 10, x1, y + 11, RUSTB[0])
    for xx in range(x0 + 24, x1, 48): R(xx, y + 4, xx + 2, y + 6, RUSTB[3])

if __name__ == "__main__" and "--install" in sys.argv:                          # los charsets del evento (4x4, el mismo fotograma: no anda), a x2:
    for name, im in (("grua", crane(3)), ("grua_sombra", sombra(3))):           #   la grua y su sombra (otro evento, bajo los personajes)
        big = im.resize((im.width * 2, im.height * 2), Image.NEAREST); sheet = Image.new("RGBA", (big.width * 4, big.height * 4), (0, 0, 0, 0))
        for i in range(4):
            for j in range(4): sheet.paste(big, (i * big.width, j * big.height))
        sheet.save(f"game/Graphics/Characters/{name}.png"); print(f"game/Graphics/Characters/{name}.png", sheet.size)
    sys.exit()
if __name__ == "__main__":
    import horno as hn, foso_metal as fm
    from sotano import Floor, A, cells
    from PIL import ImageDraw
    snake = np.array(Image.open("game/Graphics/Characters/snake_walk.png").convert("RGBA"))[::2, ::2]
    crouch = np.array(Image.open("game/Graphics/Characters/snake_crouch.png").convert("RGBA"))[::2, ::2]
    W, H, Y = 13, 12, 5                                                 # (una fila de oscuro encima de la pared: por ella va la viga)
    def scene(w):
        F = Floor(W, H); hn.wall(F, 0, W - 1, Y - 1); hn.vents(F, 0, W - 1, Y - 1, panels=(1,)); hn.ledge(F, 0, W - 1, Y)
        Yt = (Y + 1) * A; rail_beam(F.R, 0, W * A, Yt - FH + 6)
        pit = {(x + 1, y) for x in range(-1, W + 1) for y in range(Y + 4, H)}
        im = Image.fromarray(F.G).convert("RGBA")
        im.alpha_composite(Image.fromarray(fm.compose(pit, fm.FRAMES[0], W + 2, H)[:, A:(W + 1) * A].copy())); im.alpha_composite(F.obj)
        for x in (3 * A, 9 * A): im.alpha_composite(sombra(w), (x - (w - 2) * 8, Yt - FH))
        im.alpha_composite(Image.fromarray(snake[64:96, 0:32].copy()), (3 * A, Yt - 32))           # de pie, mirando a la derecha
        im.alpha_composite(Image.fromarray(crouch[64:96, 0:32].copy()), (9 * A, Yt - 32))          # agachado, bajo la grua
        for x in (3 * A, 9 * A): im.alpha_composite(crane(w), (x - (w - 2) * 8, Yt - FH))
        return im
    im = scene(3)
    im.resize((im.width * 3, im.height * 3), Image.NEAREST).save("work/capturas/grua_horno.png")
    im.crop((1 * A, 0, 12 * A, 7 * A)).resize((11 * A * 4, 7 * A * 4), Image.NEAREST).save("work/capturas/grua_horno_cerca.png")
    print("work/capturas/grua_horno.png y _cerca.png")
