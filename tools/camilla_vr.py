#!/usr/bin/env python3
"""La camilla de la VR del laboratorio de Otacon (posjuego: el autor): donde se tumba Snake para entrar en el simulador (MGVR.bed). Es el
catre de acero de las celdas del B1 (Floor.cot, tools/blocks/sotano.py), en vertical y de 2x3 (Snake, tumbado, cabe entero), con la manta turquesa del laboratorio (la B que eligio
el autor) y el casco de la VR en la almohada, con su cable hacia las consolas de detras y el visor que late. Va a la derecha de Otacon
(tools/lab_events.rb). Con Snake tumbado (vr.rb), la camilla sin el casco (camilla_vr_ocupada): el, entero encima, con el visor.
Salida: work/capturas/camilla_vr.png; --install: Graphics/Characters/camilla_vr.png (charset de 4x4: el visor, latiendo).
Uso: PYTHONPATH=tools/pilfix python3 tools/camilla_vr.py [--install]"""
import sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "tools/blocks")
from sotano import Floor, A

C = {"dark": (40, 52, 52), "frame_d": (84, 98, 96), "frame_l": (170, 184, 178), "teal": (64, 208, 192), "teal_l": (170, 248, 236),
     "teal_d": (36, 128, 122)}
OLIVE = ["#5f6648", "#858c69", "#4a503a", "#545a41", "#4f553c"]       # (la manta del catre: sus tonos, de su dibujo)
TEAL = ["#4a6a68", "#6e908c", "#3a5654", "#42605e", "#3e5a58"]        # (la manta turquesa)


def cot_vr(k=0, helmet=True):                                          # (sin el casco: con Snake tumbado, que lo lleva puesto; el cable, hasta el)
    F = Floor(4, 5); F.cot(1, 1, w=2, h=3)                            # (de 2x3: Snake, tumbado, cabe entero en ella: el autor)
    a = np.asarray(F.obj).copy()[A - 4:4 * A + 4, A - 2:3 * A + 2]   # (el catre, con su sombra: 36x56 px de arte)
    hx = lambda c: tuple(int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    for o, n in zip(OLIVE, TEAL): a[(a[..., :3] == hx(o)).all(2)] = hx(n) + (255,)
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    x0, y0 = 13, 3                                                    # (el casco, en medio de la almohada: su esquina, en el recorte)
    d.line((x0 + 5, y0 + 1, x0 + 5, 0), fill=C["dark"]); d.line((x0 + 6, y0 + 1, x0 + 6, 0), fill=C["teal_d"])   # (el cable, a las consolas)
    if not helmet: return im
    d.rectangle((x0, y0 + 1, x0 + 9, y0 + 7), fill=C["dark"])         # el casco: la carcasa, el visor que brilla y su canto con luz
    d.rectangle((x0 + 1, y0 + 2, x0 + 8, y0 + 6), fill=C["frame_d"]); d.line((x0 + 1, y0 + 2, x0 + 8, y0 + 2), fill=C["frame_l"])
    d.rectangle((x0 + 2, y0 + 4, x0 + 7, y0 + 5), fill=C["teal"] if k in (0, 3) else C["teal_l"]); d.point((x0 + 3, y0 + 4), fill=C["teal_l"])
    return im


if __name__ == "__main__":
    im = cot_vr(); w, h = im.size
    im.resize((w * 4, h * 4), Image.NEAREST).save("work/capturas/camilla_vr.png")
    if "--install" in sys.argv:
        sheet = Image.new("RGBA", (w * 2 * 4, h * 2 * 4))
        for r in range(4):
            for c in range(4): sheet.alpha_composite(cot_vr(c).resize((w * 2, h * 2), Image.NEAREST), (c * w * 2, r * h * 2))
        sheet.save("game/Graphics/Characters/camilla_vr.png")
        sheet = Image.new("RGBA", (w * 2 * 4, h * 2 * 4))
        for r in range(4):
            for c in range(4): sheet.alpha_composite(cot_vr(c, False).resize((w * 2, h * 2), Image.NEAREST), (c * w * 2, r * h * 2))
        sheet.save("game/Graphics/Characters/camilla_vr_ocupada.png"); print("camilla_vr y camilla_vr_ocupada instaladas")
