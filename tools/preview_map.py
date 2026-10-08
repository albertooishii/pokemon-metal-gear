#!/usr/bin/env python3
"""Uso: preview_map.py baked.json autotile.png salida.png [fotograma] — compone el mapa horneado + agua animada (sin abrir el juego)."""
import json, sys
sys.path.insert(0, "tools")
from PIL import Image
B = json.load(open(sys.argv[1])); W, H = B["w"], B["h"]; f = int(sys.argv[4]) if len(sys.argv) > 4 else 0
atlas = Image.open(f"game/Graphics/Tilesets/{B['tileset']}.png").convert("RGBA")
auto = Image.open(sys.argv[2]).convert("RGBA").crop((f * 96, 0, f * 96 + 96, 128))
deep = Image.open("game/Graphics/Autotiles/Dock deep water.png").convert("RGBA").crop((f * 96, 0, f * 96 + 96, 128))   # filas >= 56
AT = json.load(open("/tmp/autotiles.json"))
out = Image.new("RGBA", (W * 32, H * 32))
for y in range(H):
    for x in range(W):
        i = B["grid"][y][x]; out.alpha_composite(atlas.crop(((i % 8) * 32, (i // 8) * 32, (i % 8) * 32 + 32, (i // 8) * 32 + 32)), (x * 32, y * 32))
        if B["water"][y][x]:
            p = B["pattern"][y][x]
            for k, q in enumerate(AT[p]):
                r, c = divmod(q - 1, 6); out.alpha_composite((deep if y >= 56 else auto).crop((c * 16, r * 16, c * 16 + 16, r * 16 + 16)), (x * 32 + (k % 2) * 16, y * 32 + (k // 2) * 16))
for y in range(H):
    for x in range(W):
        i = B.get("over", [[-1] * W] * H)[y][x]
        if i >= 0: out.alpha_composite(atlas.crop(((i % 8) * 32, (i // 8) * 32, (i % 8) * 32 + 32, (i // 8) * 32 + 32)), (x * 32, y * 32))
out.convert("RGB").save(sys.argv[3])
