#!/usr/bin/env python3
"""Sniper Wolf tirada en la nieve (su muerte en el campo nevado, MGS1 cap. 20): boca arriba, con la cabeza a la izquierda, el pelo
extendido y la sangre en el chaleco, sin el rifle. La eligio el autor entre las de Gemini (la A, desde su fotograma de frente): sus
pixeles, tomados del centro de cada bloque de 32 px de Gemini (su rejilla exacta: grid_sample la desplazaba y se perdia el contorno del
pelo), sin la tierra que dibujo debajo y con los colores de la paleta de sniper_wolf.png (la sangre, aparte); fuente aprobada en
work/backup_sprites/wolf_tirada/A.png (32x32 de arte; A_gemini.png, la de Gemini tal cual). Y con el pañuelo que Snake le pone en la cara
(A_panuelo.png, aprobado: un pano claro, algo girado, con su pico y sus pliegues). Los 16 fotogramas de cada uno, iguales.
Salida: game/Graphics/Characters/sniper_wolf_tirada.png y sniper_wolf_panuelo.png. Uso: python3 tools/wolf_tirada.py"""
from PIL import Image

for src, out in (("A", "sniper_wolf_tirada"), ("A_panuelo", "sniper_wolf_panuelo")):
    fr = Image.open(f"work/backup_sprites/wolf_tirada/{src}.png").convert("RGBA").resize((64, 64), Image.NEAREST)
    sheet = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    for r in range(4):
        for c in range(4): sheet.alpha_composite(fr, (c * 64, r * 64))
    sheet.save(f"game/Graphics/Characters/{out}.png"); print(f"game/Graphics/Characters/{out}.png")
