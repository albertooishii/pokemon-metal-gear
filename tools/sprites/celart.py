"""Arte de combate estilo B/N: piezas con sombreado cel de 3 tonos (luz arriba-izquierda), lineas interiores
oscuras y contorno negro de silueta. Uso: c = Cel(80, ramps); c.part(lambda d: d.ellipse(...), "pelo"); c.image(2)"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def hexc(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.uint8)

class _Filled:   # ImageDraw que rellena con 255 por defecto
    def __init__(self, d): self.d = d
    def __getattr__(self, n): return lambda *a, **k: getattr(self.d, n)(*a, **({"fill": 255} | k))

class Cel:
    def __init__(self, size, ramps):
        self.S = size; self.ramps = {k: np.stack([hexc(c) for c in v]) for k, v in ramps.items()}
        self.col = np.zeros((size, size, 3), np.uint8); self.alpha = np.zeros((size, size), bool); self.lines = np.zeros((size, size), bool)
        self.yy, self.xx = np.mgrid[0:size, 0:size]

    def part(self, draw_fn, ramp, bands=(0.34, 0.72), line=True):
        m = Image.new("L", (self.S, self.S), 0); draw_fn(_Filled(ImageDraw.Draw(m))); m = np.asarray(m) > 0
        if not m.any(): return
        ys, xs = np.where(m); cx, cy = xs.mean(), ys.mean(); w, h = np.ptp(xs) + 1, np.ptp(ys) + 1
        t = ((self.xx - cx) / w * 0.7 + (self.yy - cy) / h * 0.7) + 0.5
        tone = np.where(t < bands[0], 0, np.where(t < bands[1], 1, 2))
        self.col[m] = self.ramps[ramp][tone][m]; self.alpha[m] = True
        if line:
            er = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))) > 0
            self.lines[m & ~er] = True
        else:
            self.lines[m] = False

    def pixel(self, x, y, hexcol): self.col[y, x] = hexc(hexcol); self.alpha[y, x] = True; self.lines[y, x] = False

    def image(self, scale=2, cut_bottom=False):
        col = self.col.copy(); a = self.alpha
        col[self.lines & a] = (col[self.lines & a] * 0.45).astype(np.uint8)
        dil = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
        if cut_bottom: dil[-1, :] = a[-1, :]          # sin contorno en el borde inferior (figura cortada)
        out = np.zeros((self.S, self.S, 4), np.uint8); out[a, :3] = col[a]; out[a, 3] = 255
        out[dil & ~a] = (16, 16, 24, 255)
        return Image.fromarray(out).resize((self.S * scale, self.S * scale), Image.NEAREST)
