"""Camara de un muro lateral (camaras.rb, comentario "oeste"/"este"): de perfil, cabeceando arriba y abajo segun su barrido. Sale de la fila de
perfil de camera.png (tools/camera_sprite.py): el cuerpo cabeceando sobre su soporte (cizalla por columnas, sin emborronar). Filas: abajo (2), de frente (4), igual (6), arriba (8); columnas, el piloto como en camera.png.
Uso: python3 tools/camera_side.py [--install] -> work/capturas/camara_lateral.gif (y Graphics/Characters/camera_oeste.png, camera_este.png)"""
import sys, numpy as np
from PIL import Image
SRC = np.asarray(Image.open("game/Graphics/Characters/camera.png").convert("RGBA"))[::2, ::2]   # (en pixeles de arte)
FW, FH, PIVOT, CUT, ANG = 32, 48, (17, 10), 10, 0.2                               # el cabeceo, sobre el cuello (fila 10)
def rot(body, k):                                                                  # cabeceo: cada columna del cuerpo baja (o sube) segun lo lejos
    out = np.zeros_like(body)                                                      #   que esta del cuello (cizalla por columnas: no rompe el contorno)
    for x in range(FW):
        d = int(round((PIVOT[0] - x) * k)); col = body[:, x]
        if d > 0: out[d:, x] = col[:-d]
        elif d < 0: out[:d, x] = col[-d:]
        else: out[:, x] = col
    return out
def frame(col, ang):
    f = SRC[FH:2*FH, col*FW:(col+1)*FW].copy()
    if ang == 0: return f
    body = f.copy(); body[:CUT] = 0; mount = f.copy(); mount[CUT:] = 0
    r = rot(body, ang); r[mount[..., 3] > 0] = mount[mount[..., 3] > 0]
    return r
rows = [ANG, 0, 0, -0.13]                                                           # abajo, de frente, de frente, arriba (al oeste)
sheet = np.zeros((FH * 4, FW * 4, 4), np.uint8)
for r, ang in enumerate(rows):
    for c in range(4): sheet[r*FH:(r+1)*FH, c*FW:(c+1)*FW] = frame(c, ang)
west = Image.fromarray(sheet).resize((FW * 8, FH * 8), Image.NEAREST)
east = Image.fromarray(np.concatenate([sheet[:, c*FW:(c+1)*FW][:, ::-1] for c in range(4)], 1)).resize((FW * 8, FH * 8), Image.NEAREST)
if "--install" in sys.argv:
    west.save("game/Graphics/Characters/camera_oeste.png"); east.save("game/Graphics/Characters/camera_este.png")
# vista previa: la del muro izquierdo (mira al este) y la del derecho (al oeste), a contrafase, x4
seq = [1, 1, 0, 0, 0, 1, 1, 3, 3, 3]
fr = []
for i, r in enumerate(seq):
    bg = Image.new("RGBA", (FW * 2 * 2 + 40, FH * 2), (70, 78, 86, 255))
    e = east.crop((0, ((seq[(i + 5) % len(seq)]) * FH * 2), FW * 2, ((seq[(i + 5) % len(seq)]) + 1) * FH * 2))
    w = west.crop(((i % 4) * FW * 2 // 1 * 0, r * FH * 2, FW * 2, (r + 1) * FH * 2))
    bg.alpha_composite(e, (0, 0)); bg.alpha_composite(w, (FW * 2 + 40, 0))
    fr.append(bg.resize((bg.width * 2, bg.height * 2), Image.NEAREST).convert("RGB"))
fr[0].save("work/capturas/camara_lateral.gif", save_all=True, append_images=fr[1:], duration=350, loop=0)
Image.fromarray(sheet).resize((FW * 8, FH * 8), Image.NEAREST).save("work/capturas/camara_lateral_hoja.png")
