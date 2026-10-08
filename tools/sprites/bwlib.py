"""Charsets estilo Pokemon B/N: fotograma 32x32 de arte (cabeza grande ~15 filas, cuerpo y piernas cortos), x2 = 64x64.
Cada vista es una lista de filas de 32 caracteres (se rellenan por la derecha). Filas del charset: abajo, izq, der, arriba."""
from PIL import Image

def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def norm(rows, top=3):
    g = [["."] * 32 for _ in range(32)]
    for y, r in enumerate(rows):
        assert len(r) <= 32, (len(r), r)
        for x, ch in enumerate(r): g[top + y][x] = ch
    return g

def shift(g, cols, dy, r0, r1):
    out = [row[:] for row in g]
    for c in cols:
        seg = [g[r][c] for r in range(r0, r1)]
        for r in range(r0, r1):
            s = r - dy; out[r][c] = seg[s - r0] if r0 <= s < r1 else "."
    return out

def bob(g, dy):   # sube/baja todo el sprite salvo los pies
    return shift(g, range(32), dy, 0, 29)

def render(pal, g, flip=False):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); px = img.load()
    for y in range(32):
        for x in range(32):
            ch = g[y][x]
            if ch != ".": px[31 - x if flip else x, y] = hexc(pal[ch])
    for x in range(11, 21):                     # sombra en el suelo
        for y in (29, 30):
            if px[x, y][3] == 0 and not (y == 30 and x in (11, 20)): px[x, y] = (0, 0, 0, 60)
    return img

def sheet(pal, down, up, left, left_step, down_a, down_b, up_a, up_b, out, preview):
    frames = [[down, down_a, down, down_b],
              [left, left_step, left, bob(left_step, 0)],
              None,
              [up, up_a, up, up_b]]
    s = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    for r in range(4):
        for c in range(4):
            g = frames[1][c] if r == 2 else frames[r][c]
            s.paste(render(pal, g, flip=(r == 2)), (c * 32, r * 32))
    s.resize((256, 256), Image.NEAREST).save(out)
    bg = Image.new("RGBA", (128, 128), (104, 168, 136, 255)); bg.alpha_composite(s); bg.resize((512, 512), Image.NEAREST).save(preview)
