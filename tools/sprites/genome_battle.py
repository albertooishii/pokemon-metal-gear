#!/usr/bin/env python3
"""Sprite de combate del Soldado Genoma, estilo B/N: 64x64 arte (x2 = 128x128), piezas con sombreado cel de 3 tonos
(luz arriba-izquierda), contorno negro de silueta y lineas interiores oscuras."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 64
def hexc(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.uint8)
RAMPS = {  # claro, medio, sombra
  "white": ("#fbfcfd", "#d9e0e9", "#9ba7b8"), "camo": ("#c9d1dc", "#a9b4c3", "#7f8b9d"),
  "vest": ("#8e9aaa", "#6c788a", "#4b5566"), "mask": ("#4f5866", "#323844", "#1f242c"),
  "lens": ("#b6f0ff", "#58b8dc", "#2d6f93"), "gun": ("#5a6270", "#353b45", "#1d2128"),
  "boot": ("#4a505c", "#30353e", "#1c1f25"), "strap": ("#3a414d", "#2a2f38", "#1b1f25"),
}
canvas = np.zeros((S, S, 3), np.uint8); alpha = np.zeros((S, S), bool); lines = np.zeros((S, S), bool)
yy, xx = np.mgrid[0:S, 0:S]

class Filled:   # ImageDraw que rellena con 255 por defecto
    def __init__(self, d): self.d = d
    def __getattr__(self, n): return lambda *a, **k: getattr(self.d, n)(*a, **({"fill": 255} | k))

def part(draw_fn, ramp, light=(-0.7, -0.7), bands=(0.34, 0.72), line=True):
    m = Image.new("L", (S, S), 0); draw_fn(Filled(ImageDraw.Draw(m))); m = np.asarray(m) > 0
    if not m.any(): return
    ys, xs = np.where(m); cx, cy = xs.mean(), ys.mean(); w, h = np.ptp(xs) + 1, np.ptp(ys) + 1
    t = ((xx - cx) / w * -light[0] * -1 + (yy - cy) / h * -light[1] * -1) + 0.5     # 0 = zona iluminada
    tone = np.where(t < bands[0], 0, np.where(t < bands[1], 1, 2))
    col = np.stack([hexc(c) for c in RAMPS[ramp]])[tone]
    canvas[m] = col[m]; alpha[m] = True
    if line:  # borde de la pieza como linea interior
        er = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))) > 0
        lines[m & ~er] = True

# piernas y botas
part(lambda d: d.polygon([(22, 40), (31, 40), (30, 57), (22, 57)]), "camo")
part(lambda d: d.polygon([(33, 40), (42, 40), (44, 57), (35, 57)]), "camo")
part(lambda d: d.rectangle((20, 56, 31, 62)), "boot"); part(lambda d: d.rectangle((34, 56, 46, 62)), "boot")
# torso: parka + chaleco con bolsillos
part(lambda d: d.polygon([(18, 20), (44, 20), (46, 42), (17, 42)]), "white")
part(lambda d: d.polygon([(21, 24), (41, 24), (42, 40), (20, 40)]), "vest")
for bx in (22, 28, 35): part(lambda d, bx=bx: d.rectangle((bx, 33, bx + 5, 39)), "vest", line=True)
part(lambda d: d.rectangle((18, 40, 45, 43)), "strap")
# brazo trasero (izq. del soldado) hacia la empunadura
part(lambda d: d.polygon([(41, 21), (48, 24), (46, 36), (40, 37)]), "white")
# fusil FAMAS en diagonal (bullpup con asa de transporte)
part(lambda d: d.polygon([(6, 42), (9, 38), (52, 23), (55, 26), (12, 44)]), "gun")
part(lambda d: d.polygon([(22, 32), (38, 26), (39, 28), (23, 34)]), "gun")
part(lambda d: d.line((52, 24, 60, 21), width=2), "gun", line=False)
part(lambda d: d.polygon([(30, 36), (33, 35), (35, 41), (32, 42)]), "gun")
# brazo delantero (der. del soldado) sujetando el guardamanos
part(lambda d: d.polygon([(15, 22), (22, 21), (21, 34), (14, 36)]), "white")
part(lambda d: d.ellipse((12, 33, 19, 39)), "boot"); part(lambda d: d.ellipse((39, 34, 45, 39)), "boot")
# cabeza: capucha con camuflaje, pasamontanas, gafas, respirador
part(lambda d: d.ellipse((19, 3, 43, 24)), "white")
part(lambda d: d.ellipse((23, 9, 39, 23)), "mask")
part(lambda d: d.rectangle((22, 12, 40, 16)), "strap", line=False)
part(lambda d: d.ellipse((24, 11, 30, 17)), "lens"); part(lambda d: d.ellipse((32, 11, 38, 17)), "lens")
part(lambda d: d.rounded_rectangle((27, 18, 35, 23), 2), "vest")
part(lambda d: d.ellipse((29, 19, 33, 23)), "gun", line=False)
part(lambda d: d.rectangle((24, 23, 38, 25)), "camo")
# manchas de camuflaje en capucha y parka
rng = np.random.default_rng(5)
spots = np.zeros((S, S), bool)
for _ in range(16):
    x, y = int(rng.integers(17, 46)), int(rng.integers(3, 42)); w = int(rng.integers(2, 5))
    spots[y:y + 2, x:x + w] = True
white_px = (canvas == hexc(RAMPS["white"][0])).all(-1) | (canvas == hexc(RAMPS["white"][1])).all(-1)
canvas[spots & white_px] = hexc(RAMPS["camo"][1])
# brillos de las gafas
canvas[12, 25] = canvas[12, 33] = hexc("#ffffff")
# lineas interiores y contorno negro
canvas[lines & alpha] = (canvas[lines & alpha] * 0.45).astype(np.uint8)
dil = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
out = np.zeros((S, S, 4), np.uint8); out[alpha, :3] = canvas[alpha]; out[alpha, 3] = 255
out[dil & ~alpha] = (16, 16, 24, 255)
img = Image.fromarray(out).resize((128, 128), Image.NEAREST)
img.save("game/Graphics/Trainers/GENOMESOLDIER.png")
bg = Image.new("RGBA", (128, 128), (60, 80, 100, 255)); bg.alpha_composite(img); bg.resize((384, 384), Image.NEAREST).save("work/genome_battle_preview.png")
print("ok")
