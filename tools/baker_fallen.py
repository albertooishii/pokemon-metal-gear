#!/usr/bin/env python3
"""Baker tirado en el suelo (la explosion de la sala de Ocelot): su sprite sentado (aprobado, baker_sit) girado 90 grados,
de costado con la cabeza a la izquierda, apoyado en el suelo de su casilla. Charset baker_fallen (4x4 iguales).
Uso: python3 tools/baker_fallen.py"""
from PIL import Image
import numpy as np

C = "game/Graphics/Characters/"
fr = Image.open(C + "baker_sit.png").convert("RGBA").crop((0, 0, 64, 64)).resize((32, 32), Image.NEAREST)   # (arte 32x32)
r = fr.rotate(90); a = np.array(r); ys, xs = np.where(a[..., 3] > 0)
body = r.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
f = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); f.paste(body, ((32 - body.width) // 2, 32 - body.height - 1))
sheet = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
for i in range(4):
    for j in range(4): sheet.paste(f, (i * 32, j * 32))
sheet.resize((256, 256), Image.NEAREST).save(C + "baker_fallen.png")
print("baker_fallen.png")
