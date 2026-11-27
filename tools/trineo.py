#!/usr/bin/env python3
"""El trineo del final (nuestro, en lugar de la motonieve de MGS1): la variante 5 de Gemini (work/gemini/trineo/5.png, elegida por el
autor), con sus pixeles exactos (tools/gemini/grid_sample.py, sin emborronar) y sin el fondo, a la escala del mapa (x2). Tirado por dos
Sawsbuck de invierno (sus sprites de seguidor), con Snake y su acompanante sentados uno al lado del otro.
Salida: work/capturas/trineo_juego.png (con los Sawsbuck, sobre la nieve) y, con --install, Graphics/Characters/$trineo.png (una sola
figura, la misma en los 16 fotogramas). Uso: PYTHONPATH=tools/pilfix python3 tools/trineo.py [--install]"""
import subprocess, sys, tempfile
import numpy as np
from PIL import Image

SRC = "work/gemini/trineo/5.png"

def sled():
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([sys.executable, "tools/gemini/grid_sample.py", SRC, f"{t}/s.png"], check=True, capture_output=True)
        im = np.array(Image.open(f"{t}/s.png").convert("RGBA")).astype(int)
    near = np.abs(im[..., :3] - im[0, 0, :3]).sum(-1) <= 24                       # el fondo: lo parecido a la esquina, tambien lo encerrado
    im[near, 3] = 0                                                                 #   entre las varas (el trineo no tiene ese gris claro)
    a = Image.fromarray(im.astype(np.uint8))
    return a.crop(a.getbbox())

if __name__ == "__main__":
    s = sled(); s2 = s.resize((s.width * 2, s.height * 2), Image.NEAREST)
    deer = Image.open("game/Graphics/Characters/Followers/SAWSBUCK_3.png").convert("RGBA")
    deer = deer.crop((0, 0, deer.width // 4, deer.height // 4))
    p = Image.new("RGBA", (s2.width + 120, s2.height + 60), (228, 233, 239, 255)); x0 = 60
    p.alpha_composite(s2, (x0, 10))
    for j in range(2): p.alpha_composite(deer, (x0 + s2.width // 2 - 62 + j * 60, 10 + s2.height - 30))
    p.resize((p.width * 2, p.height * 2), Image.NEAREST).save("work/capturas/trineo_juego.png")
    print("trineo:", s.size, "px de arte")
    if "--install" in sys.argv:
        sheet = Image.new("RGBA", (s2.width * 4, s2.height * 4), (0, 0, 0, 0))
        for r in range(4):
            for c in range(4): sheet.alpha_composite(s2, (c * s2.width, r * s2.height))
        sheet.save("game/Graphics/Characters/$trineo.png")
