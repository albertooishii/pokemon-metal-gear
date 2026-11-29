#!/usr/bin/env python3
"""El jefe de la unidad de recuperacion del Presidente (isla Akun, posjuego; personaje nuestro: un general de aire de dictador de los anos
30, la variante 3 que eligio el autor, work/gemini/jefe_unidad/3.png). Su charset: la hoja 3 de Gemini (work/gemini/jefe_unidad_hoja/3.png)
por grid_sample.py -> sheet_frames.py -> fix_facing.py (3_fx.png), con la cabeza del segundo paso de frente cogida del primero (Gemini la
ensancho). Su sprite de combate, la variante 4 (work/gemini/jefe_unidad_combate/4.png) y su busto, la 1 (work/gemini/jefe_unidad_busto/1.png),
los dos por grid_sample.py (el de combate, en su lienzo de 128x128). Elegidos por el autor.
Uso: PYTHONPATH=tools/pilfix python3 tools/jefe_unidad.py [--install] -> work/capturas/jefe_unidad_charset.png; --install, a
Graphics/Characters/trainer_JEFEUNIDAD.png, Graphics/Trainers/JEFEUNIDAD.png y Graphics/Trainers/busts/JEFEUNIDAD.png"""
import sys
import numpy as np
sys.path.insert(0, "tools/gemini")
import grid_sample
from PIL import Image

SRC = "work/gemini/jefe_unidad_hoja/3_fx.png"

def charset():
    a = np.array(Image.open(SRC).convert("RGBA").resize((128, 128), Image.NEAREST))   # (a arte: 32 px por vineta)
    a[0:16, 96:128] = a[0:16, 32:64]                                                    # (la cabeza del 2.o paso de frente, la del 1.o)
    return Image.fromarray(a).resize((256, 256), Image.NEAREST)                       # (x2, la escala del juego)

if __name__ == "__main__":
    cs = charset()
    bg = Image.new("RGBA", cs.size, (214, 221, 229, 255)); bg.alpha_composite(cs)
    bg.resize((cs.width * 3, cs.height * 3), Image.NEAREST).save("work/capturas/jefe_unidad_charset.png"); print("-> work/capturas/jefe_unidad_charset.png")
    if "--install" in sys.argv:
        cs.save("game/Graphics/Characters/trainer_JEFEUNIDAD.png")
        fight = Image.new("RGBA", (128, 128)); fight.alpha_composite(grid_sample.sample("work/gemini/jefe_unidad_combate/4.png")[0], (0, 1))
        fight.save("game/Graphics/Trainers/JEFEUNIDAD.png")
        grid_sample.sample("work/gemini/jefe_unidad_busto/1.png")[0].save("game/Graphics/Trainers/busts/JEFEUNIDAD.png")
        print("-> trainer_JEFEUNIDAD, Trainers/JEFEUNIDAD y busts/JEFEUNIDAD")
