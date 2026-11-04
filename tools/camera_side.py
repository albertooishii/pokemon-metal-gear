"""Camara de un muro lateral (camaras.rb, comentario "oeste"/"este"): la de camera.png (tools/camera_sprite.py) girada 90 grados, con el soporte
en su muro, cabeceando arriba y abajo segun su barrido (sus posturas izquierda y derecha, giradas). Filas: abajo (2), de frente (4), igual (6),
arriba (8); columnas, el piloto como en camera.png.
La del muro de abajo (comentario "norte"), la misma girada 180 grados: camera_norte.png.
Uso: python3 tools/camera_side.py [--install] -> work/capturas/camara_lateral.gif (y Graphics/Characters/camera_oeste.png, camera_este.png,
camera_norte.png)"""
import sys, numpy as np
from PIL import Image
SRC = np.asarray(Image.open("game/Graphics/Characters/camera.png").convert("RGBA"))[::2, ::2]   # (en pixeles de arte)
FW, FH, CY, OW = 32, 48, 14, 48                                                    # (CY: a la altura de la camara de camera.png; OW: fotogramas mas anchos)
def frame(row, col, k):                                                            # k: 1 gira a la izquierda (mira al este), -1 a la derecha (al oeste)
    f = SRC[row*FH:(row+1)*FH, col*FW:(col+1)*FW]
    ys, xs = np.where(f[..., 3] > 0); c = np.rot90(f[ys.min():ys.max()+1, xs.min():xs.max()+1], k)
    out = np.zeros((FH, OW, 4), np.uint8); h, w = c.shape[:2]
    x0 = (OW + FW) // 2 - w - 10 if k < 0 else (OW - FW) // 2                      # (el soporte, sobre su muro: el de la derecha es fino y la camara asoma a la sala)
    out[CY - h//2:CY - h//2 + h, x0:x0 + w] = c
    return out
def sheet(k):                                                                      # filas de camera.png: 0 de frente, 1 izquierda, 2 derecha
    down, up = (2, 1) if k < 0 else (1, 2)                                         # (girada a la derecha, la de la derecha mira abajo)
    s = np.zeros((FH*4, OW*4, 4), np.uint8)
    for r, src in enumerate([down, 0, 0, up]):
        for c in range(4): s[r*FH:(r+1)*FH, c*OW:(c+1)*OW] = frame(src, c, k)
    return Image.fromarray(s).resize((OW*8, FH*8), Image.NEAREST)
west, east = sheet(-1), sheet(1)
def sheet_north():                                                                 # la del muro de abajo (comentario "norte"): la de camera.png
    s = np.zeros((FH*4, FW*4, 4), np.uint8)                                        #   girada 180 grados, colgada del muro de abajo y mirando
    for r, src in enumerate([0, 2, 1, 0]):                                         #   arriba (izquierda y derecha, cambiadas al girarla)
        for c in range(4): s[r*FH:(r+1)*FH, c*FW:(c+1)*FW] = np.rot90(SRC[src*FH:(src+1)*FH, c*FW:(c+1)*FW], 2)
    return Image.fromarray(s).resize((FW*8, FH*8), Image.NEAREST)
north = sheet_north()
if "--install" in sys.argv:
    west.save("game/Graphics/Characters/camera_oeste.png"); east.save("game/Graphics/Characters/camera_este.png")
    north.save("game/Graphics/Characters/camera_norte.png")
# vista previa sobre el mapa: las del muro derecho de la sala (miran al oeste) y las del izquierdo (al este), a contrafase
S = 32; base = Image.open("work/blocks/almacen_b2_preview.png").convert("RGBA")
def put(img, sh, x, y, row):
    fw, fh = sh.width // 4, sh.height // 4
    img.alpha_composite(sh.crop((0, row*fh, fw, (row+1)*fh)), (x*S + 16 - fw//2, (y+1)*S - fh))
seq = [1, 1, 0, 0, 0, 1, 1, 3, 3, 3]
fr = []
for i, r in enumerate(seq):
    im = base.copy()
    for y in (20, 31, 42): put(im, west, 13, y, r)
    for y in (37, 45): put(im, east, 1, y, seq[(i + 5) % len(seq)])
    fr.append(im.crop((0, 17*S, 16*S, 48*S)).convert("RGB"))
fr[0].save("work/capturas/camara_lateral.gif", save_all=True, append_images=fr[1:], duration=350, loop=0)
z = Image.new("RGB", (3*6*S*2, 4*S*2))                                              # (de cerca: abajo, de frente y arriba, de las dos)
for i, r in enumerate((0, 1, 3)):
    im = base.copy(); put(im, west, 13, 20, r); put(im, east, 1, 37, r)
    z.paste(im.crop((10*S, 18*S, 16*S, 22*S)).resize((6*S*2, 4*S*2), Image.NEAREST).convert("RGB"), (i*6*S*2, 0))
z.save("work/capturas/camara_lateral_zoom.png")
z2 = Image.new("RGB", (3*6*S*2, 4*S*2))
for i, r in enumerate((0, 1, 3)):
    im = base.copy(); put(im, east, 1, 37, r)
    z2.paste(im.crop((0, 35*S, 6*S, 39*S)).resize((6*S*2, 4*S*2), Image.NEAREST).convert("RGB"), (i*6*S*2, 0))
z2.save("work/capturas/camara_lateral_zoom_este.png")
