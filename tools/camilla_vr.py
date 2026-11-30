#!/usr/bin/env python3
"""La camilla de la VR del laboratorio de Otacon (posjuego: el autor): donde se tumba Snake para entrar en el simulador (MGVR.bed). Es el
catre de acero de las celdas del B1 (Floor.cot, tools/blocks/sotano.py), en vertical y a la medida de Snake (cabe entero, sin sobrar casi
nada: el autor), con la manta turquesa del laboratorio (la B que eligio el autor) y las gafas de la VR en la almohada, con su cable hacia las
consolas de detras y su luz, que late. Va a la derecha de Otacon (tools/lab_events.rb).
Las gafas (el autor: anchas, con forma de gafas de VR, en nuestros colores): el visor curvado, oscuro, con el canto con luz, una franja
turquesa, la muesca de la nariz abajo y las correas a los lados. Con Snake tumbado (vr.rb), la camilla sin ellas (camilla_vr_ocupada) y el
con ellas puestas sobre los ojos (Graphics/Pictures/visor_vr).
Salida: work/capturas/camilla_vr.png; --install: Graphics/Characters/camilla_vr.png y camilla_vr_ocupada.png (charsets de 4x4: la luz,
latiendo) y Graphics/Pictures/visor_vr.png.
Uso: PYTHONPATH=tools/pilfix python3 tools/camilla_vr.py [--install]"""
import sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "tools/blocks")
from sotano import Floor, A

C = {"dark": (40, 52, 52), "body": (56, 70, 70), "frame_d": (84, 98, 96), "frame_l": (150, 166, 162), "teal": (64, 208, 192),
     "teal_l": (170, 248, 236), "teal_d": (36, 128, 122)}
OLIVE = ["#5f6648", "#858c69", "#4a503a", "#545a41", "#4f553c"]       # (la manta del catre: sus tonos, de su dibujo)
TEAL = ["#4a6a68", "#6e908c", "#3a5654", "#42605e", "#3e5a58"]        # (la manta turquesa)
W_T, H_T = 22 / 16, 2.5                                               # (su tamano, en casillas: Snake mide 18x27 px de arte)
CROP = (A - 3, A - 4, A + int(W_T * A) + 3, 4 * A)                    # (el recorte: x0, y0, x1, y1; su pie, en el borde de abajo)


def visor(k=0):                                                       # las gafas de la VR, 18x5 px de arte (con sus correas)
    im = Image.new("RGBA", (18, 5)); d = ImageDraw.Draw(im)
    d.rectangle((1, 0, 16, 4), fill=C["dark"])                        # (el visor, de canto a canto)
    d.rectangle((2, 1, 15, 3), fill=C["body"]); d.line((2, 0, 15, 0), fill=C["frame_l"])   # (su cara curvada y el canto con luz)
    d.line((3, 2, 14, 2), fill=C["teal"] if k in (0, 3) else C["teal_l"]); d.point((4, 2), fill=C["teal_l"])   # (la franja de luz)
    for x, y in ((1, 0), (16, 0), (1, 4), (16, 4)): d.point((x, y), fill=(0, 0, 0, 0))   # (las esquinas, redondeadas)
    d.rectangle((7, 4, 10, 4), fill=(0, 0, 0, 0)); d.point((7, 3), fill=C["dark"]); d.point((10, 3), fill=C["dark"])   # (la muesca de la nariz)
    d.point((0, 2), fill=C["dark"]); d.point((17, 2), fill=C["dark"]); d.point((0, 1), fill=C["frame_d"]); d.point((17, 1), fill=C["frame_d"])   # (las correas)
    return im


def cot_vr(k=0, helmet=True):                                         # (sin las gafas ni su cable: con Snake tumbado, que las lleva puestas; el
  #                                                                       cable va entonces con ellas, encima de el: vr.rb)
    F = Floor(4, 5); F.cot(1, 1, w=W_T, h=H_T)
    a = np.asarray(F.obj).copy()[CROP[1]:CROP[3], CROP[0]:CROP[2]]
    hx = lambda c: tuple(int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    for o, n in zip(OLIVE, TEAL): a[(a[..., :3] == hx(o)).all(2)] = hx(n) + (255,)
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    cx = im.width // 2                                                # (en medio de la almohada)
    if not helmet: return im
    d.line((cx - 1, 5, cx - 1, 0), fill=C["dark"]); d.line((cx, 5, cx, 0), fill=C["teal_d"])   # (el cable, a las consolas: centrado)
    im.alpha_composite(visor(k), (cx - 9, 5))
    return im


def sheet(helmet):
    w, h = cot_vr().size
    out = Image.new("RGBA", (w * 2 * 4, h * 2 * 4))
    for r in range(4):
        for c in range(4): out.alpha_composite(cot_vr(c, helmet).resize((w * 2, h * 2), Image.NEAREST), (c * w * 2, r * h * 2))
    return out


if __name__ == "__main__":
    im = cot_vr(); w, h = im.size
    view = Image.new("RGBA", (w * 4 + 18 * 4 + 20, h * 4), (40, 60, 56, 255))
    view.alpha_composite(im.resize((w * 4, h * 4), Image.NEAREST)); view.alpha_composite(visor().resize((72, 20), Image.NEAREST), (w * 4 + 10, 10))
    view.save("work/capturas/camilla_vr.png")
    if "--install" in sys.argv:
        sheet(True).save("game/Graphics/Characters/camilla_vr.png"); sheet(False).save("game/Graphics/Characters/camilla_vr_ocupada.png")
        visor().resize((36, 10), Image.NEAREST).save("game/Graphics/Pictures/visor_vr.png")
        print("camilla_vr, camilla_vr_ocupada y visor_vr instalados", (w * 2, h * 2))
