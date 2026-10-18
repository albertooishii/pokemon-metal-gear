#!/usr/bin/env python3
"""La entrada de los Pokemon Oscuros en combate (Common:Shadow; de serie, las estrellitas de los shiny): la niebla de Niebla (Move:HAZE, de
BES/Reborn) en morado oscuro, que envuelve al Pokemon y se disipa, con su velo de la pantalla tambien morado. Recolorea sus dos graficos
(PRAS- Smokescreen y PRAS- Haze FG -> MG Shadow mist / MG Shadow mist FG) y, con --install, los copia a Graphics/Animations y cambia la
animacion en Data/PkmnAnimations.rxdata (tools/aura_oscura_anim.rb, dentro del juego con MG_TEST; copia antes en work/backup_data).
Uso: python3 tools/aura_oscura.py [--install]"""
import colorsys, os, shutil, subprocess, sys
from PIL import Image
A = "game/Graphics/Animations/"
OUT = A if "--install" in sys.argv else "work/aura/"
def purple(src, dst, sat, lo, span):                                            # (los grises de la niebla, a una rampa de morado)
    im = Image.open(A + src).convert("RGBA"); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a: rr, gg, bb = colorsys.hsv_to_rgb(0.77, sat, lo + span * max(r, g, b) / 255); px[x, y] = (int(rr * 255), int(gg * 255), int(bb * 255), a)
    im.save(OUT + dst); print(OUT + dst)
purple("PRAS- Smokescreen.png", "MG Shadow mist.png", 0.72, 0.22, 0.62)
purple("PRAS- Haze FG.png", "MG Shadow mist FG.png", 0.6, 0.15, 0.55)
if "--install" in sys.argv:
    os.makedirs("work/backup_data", exist_ok=True)
    shutil.copy("game/Data/PkmnAnimations.rxdata", "work/backup_data/PkmnAnimations_antes_aura_oscura.rxdata")
    subprocess.run("cd game && MG_TEST=../tools/aura_oscura_anim.rb timeout 60 ./mkxp-z.x86_64 >/dev/null 2>&1; cat mg_test.log", shell=True)
