"""Soldado NBC (trainer_GENOMESOLDIER_gas), de espaldas: Gemini dibujo el FAMAS a la espalda solo en dos de los cuatro
fotogramas y la Poke Ball del cinturon cambia de lado. En esos dos se quita el arma (sus pixeles de acero y su contorno
pasan a ser los del fotograma sin arma; los brazos de cada uno se quedan) y la Poke Ball va a la izquierda, como en
los otros. De frente, al reves: el arma en las manos en los cuatro pasos. Uso: python3 tools/gas_gun_fix.py [--install]   (original: work/backup_sprites/; vista: work/capturas/gas_gun_fix.png)"""
import sys, colorsys
from PIL import Image
im = Image.open("work/backup_sprites/trainer_GENOMESOLDIER_gas.png").convert("RGBA")
W, H = im.size; art = im.resize((W // 2, H // 2), Image.NEAREST)                  # (el charset va a x2: se trabaja a 1 px de arte)
F = 32; ROW = 3                                                                   # fila de espaldas
def fr(c): return art.crop((c * F, ROW * F, (c + 1) * F, (ROW + 1) * F))
def steel(p):
    r, g, b, a = p
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    return a > 200 and s < 0.25 and 0.12 < l < 0.6
def dark(p): return p[3] > 200 and sum(p[:3]) < 110
clean = fr(1).load()                                                              # el fotograma 1: sin arma
out = art.copy()
for c in (0, 2):
    f = fr(c); p = f.load()
    gun = {(x, y) for x in range(9, 25) for y in range(14, 24) if steel(p[x, y]) and not (x in (11, 12, 19, 20) and y >= 22)}   # (no la Poke Ball)
    edge = {(x + dx, y + dy) for x, y in gun for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    for x, y in gun | {(x, y) for x, y in edge if 9 <= x < 25 and 14 <= y < 23 and dark(p[x, y])}:
        p[x, y] = clean[x, y]
    for x in range(13, 17): p[x, 23] = clean[x, 23]                               # (la culata, bajo el cinturon)
    out.paste(f, (c * F, ROW * F))
BALL = {2: ((11, 22), (19, 22)), 3: ((12, 21), (19, 22))}                        # la otra cosa del cinturon y la Poke Ball (2x3):
for c, ((ox, oy), (bx, by)) in BALL.items():                                      #   se cambian de sitio
    f = out.crop((c * F, ROW * F, (c + 1) * F, (ROW + 1) * F))
    a = f.crop((ox, oy, ox + 2, oy + 3)); b = f.crop((bx, by, bx + 2, by + 3))
    f.paste(b, (ox, oy)); f.paste(a, (bx, by)); out.paste(f, (c * F, ROW * F))
# de frente, el arma en las manos en los cuatro pasos: los dos sin ella toman el torso (con el arma y los brazos que la
# sujetan) del fotograma 0; las piernas de cada paso se quedan (y la punta del canon, que baja junto a ellas)
src = out.crop((0, 0, F, F))
for c in (1, 3):
    f = out.crop((c * F, 0, (c + 1) * F, F))
    f.paste(Image.new("RGBA", (F, 9), (0, 0, 0, 0)), (0, 15)); f.alpha_composite(src.crop((0, 15, F, 24)), (0, 15))
    f.alpha_composite(src.crop((21, 24, F, 25)), (21, 24))
    out.paste(f, (c * F, 0))
out = out.resize((W, H), Image.NEAREST)
prev = Image.new("RGBA", (W, (H // 4) * 2 + 8), (255, 255, 255, 255))
prev.alpha_composite(im.crop((0, ROW * H // 4, W, H)), (0, 0)); prev.alpha_composite(out.crop((0, ROW * H // 4, W, H)), (0, H // 4 + 8))
prev.resize((prev.width * 3, prev.height * 3), Image.NEAREST).save("work/capturas/gas_gun_fix.png")
if "--install" in sys.argv:
    out.save("game/Graphics/Characters/trainer_GENOMESOLDIER_gas.png")
