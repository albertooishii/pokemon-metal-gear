#!/usr/bin/env python3
"""Trampilla de la Armeria (MGS1): plancha de w x h casillas (3x2 en los pasillos, 3x1 en el cuarto del C4) en el suelo, con la junta en medio (en el juego,
cerrada no se dibuja: queda camuflada con el suelo; este dibujo es solo de referencia);
al pisarla se abre por la mitad, las dos hojas giran hacia abajo (hacia los lados), y deja ver el foso. Tres estados (cerrada, abriendose,
abierta) de w*16 x h*16 de arte, que se parten en baldosas de 16x16 para los eventos de cada casilla (trampillas.rb).
Uso: from trapdoor import frames (lo usa tools/blocks/b2_blocks.py); python3 tools/trapdoor.py -> work/capturas/trampilla.png"""
from PIL import Image, ImageDraw
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def lerp(a, b, f): a, b = hexc(a), hexc(b); return tuple(int(p * (1 - f) + q * f) for p, q in zip(a, b))

def frame(stage, w=3, h=2):                                                     # 0 cerrada, 1 abriendose, 2 abierta
    W, H = w * 16, h * 16
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=c if isinstance(c, tuple) else hexc(c))
    R(0, 0, W, H, "#2c3236")                                                     # marco empotrado
    R(1, 1, W - 1, 2, "#566168"); R(1, H - 2, W - 1, H - 1, "#22282c")
    M = W // 2
    if stage == 0:
        for x0, x1 in ((2, M - 1), (M + 1, W - 2)):                              # dos hojas de chapa estriada (se abren hacia los lados)
            R(x0, 2, x1, H - 2, "#4d585e")
            for yy in range(4, H - 3, 3): R(x0 + 2, yy, x1 - 2, yy + 1, "#5c686e")
            R(x0, 2, x1, 3, "#66737a")
        R(M - 1, 2, M + 1, H - 2, "#1c2124")                                     # la junta del medio
        for y in (6, H - 8): R(3, y, 5, y + 3, "#3a4348"); R(W - 5, y, W - 3, y + 3, "#3a4348")   # bisagras, en los lados
        return im
    R(2, 2, W - 2, H - 2, "#0c0f12")                                             # el foso, oscuro
    n = min(10, H - 6)
    for k, yy in enumerate(range(2, 2 + n)): R(2, yy, W - 2, yy + 1, lerp("#262c30", "#0c0f12", k / max(1, n - 1)))   # cara de dentro de arriba, en sombra
    if stage == 1:                                                               # las hojas a medio caer: mas estrechas y mas oscuras
        L = W // 4
        R(2, 2, L, H - 2, "#3f494e"); R(2, 2, L, 3, "#55616a"); R(L - 1, 2, L, H - 2, "#2a3135")
        R(W - L, 2, W - 2, H - 2, "#363f44"); R(W - L, 2, W - 2, 3, "#4a555b"); R(W - L, 2, W - L + 1, H - 2, "#2a3135")
    else:                                                                        # abiertas: colgando de los lados, solo se ven sus cantos
        R(2, 2, 5, H - 2, "#3a4348"); R(2, 2, 3, H - 2, "#4f5a60")
        R(W - 5, 2, W - 2, H - 2, "#30383d")
    return im

def frames(w=3, h=2): return [frame(s, w, h) for s in range(3)]

if __name__ == "__main__":
    fs = frames(); W, H = fs[0].size
    out = Image.new("RGBA", (W * 3 + 8, H), (0, 0, 0, 0))
    for i, f in enumerate(fs): out.alpha_composite(f, (i * (W + 4), 0))
    out.resize((out.width * 4, out.height * 4), Image.NEAREST).save("work/capturas/trampilla.png")
