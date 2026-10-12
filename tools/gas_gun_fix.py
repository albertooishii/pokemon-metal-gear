"""Soldado NBC (trainer_GENOMESOLDIER_gas), de espaldas: Gemini dibujo el FAMAS a la espalda solo en dos de los cuatro
fotogramas. A esos se les pone el torso del fotograma sin arma; las piernas de cada paso se quedan.
Uso: python3 tools/gas_gun_fix.py [--install]   (original: work/backup_sprites/; vista previa: work/capturas/gas_gun_fix.png)"""
import sys
from PIL import Image
im = Image.open("work/backup_sprites/trainer_GENOMESOLDIER_gas.png").convert("RGBA"); W, H = im.size; FW, FH = W // 4, H // 4
T0, T1, ROW = FH * 9 // 20, FH * 3 // 4, 3                                      # el torso (del cuello a la cadera); fila de espaldas
out = im.copy(); band = im.crop((FW, ROW * FH + T0, 2 * FW, ROW * FH + T1))      # (el fotograma 1: sin arma)
for c in (0, 2):
    out.paste(Image.new("RGBA", band.size, (0, 0, 0, 0)), (c * FW, ROW * FH + T0)); out.alpha_composite(band, (c * FW, ROW * FH + T0))
prev = Image.new("RGBA", (W, FH * 2 + 8), (255, 255, 255, 255))
prev.alpha_composite(im.crop((0, ROW * FH, W, H)), (0, 0)); prev.alpha_composite(out.crop((0, ROW * FH, W, H)), (0, FH + 8))
prev.resize((W * 3, (FH * 2 + 8) * 3), Image.NEAREST).save("work/capturas/gas_gun_fix.png")
if "--install" in sys.argv: out.save("game/Graphics/Characters/trainer_GENOMESOLDIER_gas.png")
