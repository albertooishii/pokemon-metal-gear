#!/usr/bin/env python3
"""Camara de vigilancia (charset game/Graphics/Characters/camera.png): diseno de Gemini (work/gemini/camara_gemini.png,
pasado a pixeles exactos con grid_sample) limpiado a mano. Fotogramas de 32x48 de arte (la camara arriba: va alta en
la pared). Filas = postura (abajo: de frente, izquierda, derecha, arriba: de frente), la elige camaras.rb segun el
barrido; columnas = piloto rojo encendido, encendido, apagado, apagado. Uso: python3 tools/camera_sprite.py"""
import numpy as np
from PIL import Image
src = np.asarray(Image.open("work/gemini/camara_gemini_px.png").convert("RGBA")).astype(int).copy()
def clean(a):
    a = a.copy(); rgb = a[..., :3]; al = a[..., 3] > 0
    purple = al & (rgb[..., 0] > rgb[..., 1] + 25) & (rgb[..., 2] > rgb[..., 1] + 25)   # restos del fondo magenta
    a[purple, :3] = (28, 33, 40)
    return a
left = clean(src[0:30, 1:20]); center = clean(src[0:30, 25:37])
center = center[:23].copy(); center[22] = np.where(center[21][:, 3:4] > 0, [28, 33, 40, 255], 0)   # sin el resto del soporte de abajo
def trim(a):
    ys, xs = np.where(a[..., 3] > 0); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
left, center = trim(left), trim(center)
# paleta limpia: se agrupan los tonos casi iguales (Gemini mete ruido) y el contorno pasa a gris oscuro (nada negro)
def tidy(a):
    a = a.copy(); al = a[..., 3] > 0; rgb = a[..., :3]
    lum = rgb @ [0.3, 0.59, 0.11]
    red = al & (rgb[..., 0] > 150) & (rgb[..., 1] < 100)
    cyan = al & (rgb[..., 2] > 150) & (rgb[..., 0] < 120)
    grey = al & ~red & ~cyan
    levels = [(45, (40, 46, 56)), (75, (62, 69, 78)), (110, (92, 104, 110)), (150, (122, 137, 142)), (999, (150, 167, 171))]
    for y, x in zip(*np.where(grey)):
        for lim, col in levels:
            if lum[y, x] < lim: a[y, x, :3] = col; break
    for y, x in zip(*np.where(cyan)):
        a[y, x, :3] = (200, 245, 250) if lum[y, x] > 200 else ((63, 200, 215) if lum[y, x] > 120 else (40, 130, 150))
    a[red, :3] = (230, 60, 50)
    return a
left, center = tidy(left), tidy(center)
def plate_cx(a):                                      # centro de la placa (filas de arriba)
    xs = np.where(a[1, :, 3] > 0)[0]; return (xs.min() + xs.max()) / 2
def frame(pose, led):
    a = left if pose != 0 else center
    if pose > 0: a = a[:, ::-1]
    a = a.copy()
    red = (a[..., 0] > 170) & (a[..., 1] < 100) & (a[..., 3] > 0)
    if not led: a[red, :3] = (110, 50, 46)
    out = np.zeros((32, 32, 4), int)
    ox = int(round(16 - plate_cx(a) - 0.5)); oy = 1
    h, w = a.shape[:2]; out[oy:oy + h, ox:ox + w] = a
    # placa atornillada a la pared: no gira, asi que es la misma en las tres posturas (y el brazo hasta la carcasa)
    OLc, L, M, D = (40, 46, 56, 255), (150, 167, 171, 255), (122, 137, 142, 255), (92, 104, 110, 255)
    out[0:9] = 0
    out[1, 12:20] = OLc; out[7, 12:20] = OLc; out[1:8, 12] = OLc; out[1:8, 19] = OLc
    out[2:7, 13:19] = M; out[2, 13:19] = L; out[6, 13:19] = D
    for x, y in ((13, 2), (18, 2), (13, 6), (18, 6)): out[y, x] = (66, 74, 82, 255)   # tornillos
    arm_rows = (8,) if pose == 0 else (8, 9)
    for y in arm_rows: out[y, 14] = OLc; out[y, 17] = OLc; out[y, 15] = L; out[y, 16] = M
    im = Image.fromarray(out.astype(np.uint8), "RGBA")
    return im
sheet = Image.new("RGBA", (4 * 32, 4 * 48), (0, 0, 0, 0))
for row, pose in enumerate((0, -1, 1, 0)):
    for col in range(4): sheet.alpha_composite(frame(pose, col < 2), (col * 32, row * 48))
sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save("game/Graphics/Characters/camera.png")
print("camara lista")
