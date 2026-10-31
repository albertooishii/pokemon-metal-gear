#!/usr/bin/env python3
"""El viento helado del Pasillo subterraneo (tiempo :MGColdWind, noche.rb): la bruma alargada de Essentials (Graphics/Weather/fog_tile_2),
al 22 % (Essentials pinta las capas del tiempo opacas: la intensidad no las aclara). Uso: python3 tools/viento_helado.py [--install]"""
import sys
import numpy as np
from PIL import Image
a = np.asarray(Image.open("game/Graphics/Weather/fog_tile_2.png").convert("RGBA")).copy()
a[..., 3] = (a[..., 3] * 0.22).astype(np.uint8)
out = "game/Graphics/Weather/viento_helado.png" if "--install" in sys.argv else "work/capturas/viento_helado.png"
Image.fromarray(a).save(out); print(out)
