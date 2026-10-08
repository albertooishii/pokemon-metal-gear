"""Utilidades de pintado procedural para mapas 'horneados' (una imagen por zona, cortada en tiles unicos)."""
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

T = 32
def rng(seed): return np.random.default_rng(seed)

def fbm(h, w, seed, base=64, octaves=4):
    """Ruido fractal suave en [0,1]."""
    r = rng(seed); out = np.zeros((h, w)); amp, tot = 1.0, 0.0
    for o in range(octaves):
        s = max(2, base >> o)
        g = r.random((h // s + 3, w // s + 3))
        im = Image.fromarray((g * 255).astype("uint8")).resize(((w // s + 3) * s, (h // s + 3) * s), Image.BICUBIC).crop((0, 0, w, h))
        out += np.asarray(im, dtype=float) / 255.0 * amp; tot += amp; amp *= 0.5
    out /= tot
    return (out - out.min()) / (out.max() - out.min() + 1e-9)

def blur(a, r):
    if a.ndim == 2: return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r)), dtype=float) / 255.0
    return np.stack([blur(a[..., i], r) for i in range(a.shape[2])], -1)

def voronoi(h, w, cell, seed):
    """(d1, d2, id): distancias a la semilla mas cercana y a la segunda; id de celda. Semillas en rejilla con jitter."""
    r = rng(seed); gh, gw = h // cell + 3, w // cell + 3
    sx = (np.arange(gw)[None, :] + r.random((gh, gw)) * 0.85 + 0.075) * cell
    sy = (np.arange(gh)[:, None] + r.random((gh, gw)) * 0.85 + 0.075) * cell
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    cy, cx = (yy // cell).astype(int), (xx // cell).astype(int)
    d1 = np.full((h, w), 1e9); d2 = np.full((h, w), 1e9); ident = np.zeros((h, w), int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            gy, gx = np.clip(cy + dy, 0, gh - 1), np.clip(cx + dx, 0, gw - 1)
            d = np.hypot(xx - sx[gy, gx], yy - sy[gy, gx])
            better = d < d1
            d2 = np.where(better, d1, np.minimum(d2, d)); ident = np.where(better, gy * gw + gx, ident); d1 = np.where(better, d, d1)
    return d1, d2, ident

def lit(height, lx=-0.6, ly=-0.8, k=6.0):
    gy, gx = np.gradient(height); return np.clip(1.0 + k * (-gx * lx - gy * ly), 0.5, 1.6)

def mix(a, b, m): m = m[..., None] if m.ndim == 2 else m; return a * (1 - m) + b * m
def col(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)

class Canvas:
    def __init__(self, wt, ht):
        self.W, self.H = wt * T, ht * T; self.img = np.zeros((self.H, self.W, 3)); self.over = np.zeros((self.H, self.W, 4))
    def cellmask(self, cells):
        m = np.zeros((self.H, self.W), bool)
        for x, y in cells: m[y * T:(y + 1) * T, x * T:(x + 1) * T] = True
        return m
    def paint(self, mask, color_img): self.img = np.where(mask[..., None], color_img, self.img)
    def shadow(self, alpha_mask, dx=7, dy=9, blur_r=6, strength=0.55, tint=(8, 14, 22)):
        """Sombra proyectada de una silueta (mascara 0/1) sobre lo ya pintado."""
        sh = np.roll(np.roll(alpha_mask.astype(float), dy, 0), dx, 1); sh = blur(sh, blur_r) * strength
        self.img = self.img * (1 - sh[..., None]) + np.array(tint, dtype=float) * sh[..., None]
    def glow(self, cx, cy, radius, color, strength):
        yy, xx = np.mgrid[0:self.H, 0:self.W]; d = np.hypot(xx - cx, yy - cy) / radius
        g = np.clip(1 - d, 0, 1) ** 2 * strength; self.img = self.img + np.array(color, dtype=float) * g[..., None]
    def save(self, path): Image.fromarray(np.clip(self.img, 0, 255).astype("uint8")).save(path)

def slice_unique(canvas_rgb, attr_grid, wt, ht):
    """Corta en tiles 32x32 unicos (clave: pixeles+atributos). Devuelve (atlas RGBA, grid de indices, lista de atributos)."""
    tiles, index, grid, attrs = [], {}, [[0] * wt for _ in range(ht)], []
    arr = np.clip(canvas_rgb, 0, 255).astype("uint8")
    for y in range(ht):
        for x in range(wt):
            t = arr[y * T:(y + 1) * T, x * T:(x + 1) * T]; a = attr_grid[y][x]; key = (t.tobytes(), a)
            if key not in index: index[key] = len(tiles); tiles.append(t); attrs.append(a)
            grid[y][x] = index[key]
    cols = 8; rows = (len(tiles) + cols - 1) // cols
    atlas = Image.new("RGBA", (cols * T, rows * T), (0, 0, 0, 0))
    for i, t in enumerate(tiles): atlas.paste(Image.fromarray(t, "RGB"), ((i % cols) * T, (i // cols) * T))
    return atlas, grid, attrs

def voronoi_full(h, w, cell, seed):
    """Como voronoi() pero devuelve tambien las coordenadas de la semilla mas cercana: (d1, d2, id, sx, sy)."""
    r = rng(seed); gh, gw = h // cell + 3, w // cell + 3
    sx = (np.arange(gw)[None, :] + r.random((gh, gw)) * 0.85 + 0.075) * cell
    sy = (np.arange(gh)[:, None] + r.random((gh, gw)) * 0.85 + 0.075) * cell
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    cy, cx = (yy // cell).astype(int), (xx // cell).astype(int)
    d1 = np.full((h, w), 1e9); d2 = np.full((h, w), 1e9); ident = np.zeros((h, w), int); bx = np.zeros((h, w)); by = np.zeros((h, w))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            gy, gx = np.clip(cy + dy, 0, gh - 1), np.clip(cx + dx, 0, gw - 1)
            d = np.hypot(xx - sx[gy, gx], yy - sy[gy, gx]); better = d < d1
            d2 = np.where(better, d1, np.minimum(d2, d)); ident = np.where(better, gy * gw + gx, ident)
            bx = np.where(better, sx[gy, gx], bx); by = np.where(better, sy[gy, gx], by); d1 = np.where(better, d, d1)
    return d1, d2, ident, bx, by

BAYER4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0
def dither_levels(v, levels, strength=0.9):
    """Cuantiza v en [0,1] a 'levels' tonos con dither ordenado (aspecto pixel art). Devuelve indices 0..levels-1."""
    h, w = v.shape; b = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    return np.clip(np.floor(v * levels + (b - 0.5) * strength), 0, levels - 1).astype(int)
