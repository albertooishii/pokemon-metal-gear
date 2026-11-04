#!/usr/bin/env python3
"""Icono de la Camara (objeto clave de MGS1: la de la armeria B2-I de la Armeria Sur), 24x24 de arte (x2) como los iconos de B/N: una
compacta en 3/4 (la tapa de arriba con luz y el frente, mas oscuro hacia abajo), con su empunadura a la izquierda, el disparador
arriba, el visor arriba a la derecha y el objetivo redondo con su cristal y su brillo. Contorno en un tono oscuro del cuerpo (nada
negro). Tres versiones:
  A: azul marino apagado, como la de MGS1
  B: plateada, con el objetivo negro
  C: verde oliva militar
Y lo de dentro de su maletin (chest_ammo.py "camera"), con los mismos colores (CAM[v]).
Salida: work/capturas/icono_camara.png (las tres, con el maletin abierto) y work/iconos/camara_<v>.png; --install <v>:
Graphics/Items/CAMERA.png (y el maletin: python3 tools/chest_ammo.py --install, con CAMERA_V = <v> alli)
Uso: python3 tools/icono_camara.py [--install A]"""
import sys, os, shutil
from PIL import Image, ImageDraw, ImageFont
# cuerpo: contorno, sombra, medio, luz, tapa; aro del objetivo (contorno, medio, luz); cristal (oscuro, medio, brillo)
CAM = {"A": [(34, 40, 58), (48, 58, 84), (66, 78, 108), (92, 104, 136), (124, 136, 164)],
       "B": [(64, 68, 74), (118, 124, 130), (152, 158, 164), (186, 192, 198), (214, 218, 222)],
       "C": [(44, 48, 30), (62, 72, 40), (90, 102, 58), (118, 130, 78), (150, 160, 104)]}
RING = [(52, 56, 62), (132, 140, 148), (196, 202, 208)]
GLASS = {"A": [(22, 30, 42), (48, 84, 108), (168, 214, 228)], "B": [(26, 28, 32), (56, 64, 76), (176, 196, 210)],
         "C": [(22, 30, 42), (48, 84, 108), (168, 214, 228)]}

# o contorno, d sombra, m medio, l luz, t tapa, r/R/W aro (contorno, medio, luz), g/G/H cristal (oscuro, medio, brillo), v visor
ICON = ["........................",
        "........................",
        "........................",
        "........................",
        "....ooo.................",
        "...otllo.......ooo......",
        "...ooooooooooooottoo....",
        "..otttttttttttttttttto..",
        "..olllllllllllllllllllo.",
        ".odmmmmrrrrrmmmmovvvmlo.",
        ".odmmmrRWWRRrmmmovvHmlo.",
        ".odmmrRrgggrRrmmooooolo.",
        ".odmmrWgGGggRrmmmmmmmlo.",
        ".odmmrRgGHggRrmmmmmmmlo.",
        ".odmmrRggggGRrmmmmmmmlo.",
        ".odmmrRrgggrRrmmmmmmmlo.",
        ".odmmmrRRRRRrmmmmmmmmlo.",
        ".odmmmmrrrrrmmmmmmmmmdo.",
        ".oddddddddddddddddddddo.",
        "..oooooooooooooooooooo..",
        "........................",
        "........................",
        "........................",
        "........................"]

def icon(v):
    o, dk, md, lt, tp = CAM[v]; r, R_, W = RING; g, G, H = GLASS[v]
    C = {"o": o, "d": dk, "m": md, "l": lt, "t": tp, "r": r, "R": R_, "W": W, "g": g, "G": G, "H": H, "v": g}
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    for y, row in enumerate(ICON):
        for x, ch in enumerate(row):
            if ch in C: im.putpixel((x, y), C[ch] + (255,))
    for y in range(9, 18): im.putpixel((5, y), dk + (255,))                    # (la empunadura: su junta con el cuerpo)
    return im

if __name__ == "__main__":
    os.makedirs("work/iconos", exist_ok=True)
    if "--install" in sys.argv:
        v = sys.argv[sys.argv.index("--install") + 1]
        icon(v).resize((48, 48), Image.NEAREST).save("game/Graphics/Items/CAMERA.png"); print(f"CAMERA.png ({v})"); sys.exit()
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    out = Image.new("RGBA", (3 * 300 + 20, 330), (200, 200, 200, 255)); d = ImageDraw.Draw(out)
    sys.path.insert(0, "tools"); import chest_ammo
    for i, v in enumerate("ABC"):
        im = icon(v); im.resize((48, 48), Image.NEAREST).save(f"work/iconos/camara_{v}.png")
        x = 20 + i * 300; d.text((x, 8), v, fill=(40, 40, 40), font=f)
        out.alpha_composite(im.resize((192, 192), Image.NEAREST), (x + 30, 30))
        out.alpha_composite(im.resize((48, 48), Image.NEAREST), (x + 230, 60))
        chest_ammo.CAMERA_V = v; case = chest_ammo.frame(3, "camera")
        bg = Image.new("RGBA", case.size, (82, 90, 87, 255)); bg.alpha_composite(case); out.alpha_composite(bg.resize((256, 128), Image.NEAREST), (x, 200))
    out.save("work/capturas/icono_camara.png"); print("work/capturas/icono_camara.png")
