"""Montaje de charsets estilo B/N desde plantillas ASCII (cabeza 13 filas + cuerpo 7 + piernas 8 = 28 filas, 16 columnas).
Fotograma de arte 32x32 (x2 = 64x64). Filas del charset: abajo, izquierda, derecha, arriba. Columnas: quieto, paso A, quieto, paso B."""
import numpy as np
from PIL import Image

def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def grid(rows):
    for r in rows: assert len(r) == 16, (len(r), r)
    return [list(r) for r in rows]

def shift_cols(g, cols, dy, r0, r1):
    """Desplaza verticalmente (dy) las columnas 'cols' en el rango de filas [r0, r1)."""
    out = [row[:] for row in g]
    for c in cols:
        seg = [g[r][c] for r in range(r0, r1)]
        for r in range(r0, r1):
            src = r - dy
            out[r][c] = seg[src - r0] if r0 <= src < r1 else "."
    return out

def frame(pal, rows, flip=False, bob=0):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); px = img.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                xx = 8 + (15 - x if flip else x); yy = 4 + y + bob
                if 0 <= yy < 32: px[xx, yy] = hexc(pal[ch])
    # sombra suave en el suelo (como B/N)
    for x in range(10, 22):
        if px[x, 31][3] == 0: px[x, 31] = (0, 0, 0, 70)
    return img

def build_sheet(pal, hd, bd, ld, hu, bu, hl, bl, ll, lls, out, preview):
    down = grid(hd + bd + ld); up = grid(hu + bu + ld); left = grid(hl + bl + ll); left_step = grid(hl + bl + lls)
    L_LEG, R_LEG = range(3, 8), range(8, 13); L_ARM, R_ARM = range(1, 4), range(12, 15)
    def walk_front(g):
        a = shift_cols(shift_cols(g, R_LEG, -1, 21, 28), L_ARM, -1, 15, 20)
        b = shift_cols(shift_cols(g, L_LEG, -1, 21, 28), R_ARM, -1, 15, 20)
        return [g, a, g, b]
    rows = [walk_front(down), [left, left_step, left, left_step], None, walk_front(up)]
    sheet = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    for r, frames in enumerate(rows):
        for c in range(4):
            if r == 2: img = frame(pal, rows[1][c], flip=True, bob=(1 if c % 2 else 0))
            else: img = frame(pal, frames[c], bob=(1 if c % 2 else 0) if r == 1 else 0)
            sheet.paste(img, (c * 32, r * 32))
    sheet.resize((256, 256), Image.NEAREST).save(out)
    bg = Image.new("RGBA", (128, 128), (70, 90, 110, 255)); bg.alpha_composite(sheet); bg.resize((512, 512), Image.NEAREST).save(preview)
