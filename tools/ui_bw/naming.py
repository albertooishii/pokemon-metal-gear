#!/usr/bin/env python3
"""Pantalla de nombre (Naming) con el diseno B/N en verde: los fondos se pasan por summary.py (campo de texto
claro con renglones) y la zona de color se rellena con la trama de cruces de la mochila del kit (bag.py).
Las teclas (overlay_tab_*) se quedan en el verde del codec que ya tenian. Uso: python3 tools/ui_bw/naming.py"""
import os, subprocess, shutil, sys
import numpy as np
from PIL import Image
sys.argv = sys.argv[:1]
TMP_SRC, TMP_OUT, DEST = "work/ui_naming_src", "work/ui_naming", "game/Graphics/UI/Naming"
os.makedirs(TMP_SRC, exist_ok=True)
for f in ("bg.png", "bg_2.png"): shutil.copy(f"tools/orig/UI/Naming/{f}", f"{TMP_SRC}/{f}")
subprocess.run(["python3", "tools/ui_bw/summary.py", TMP_OUT, TMP_SRC], check=True, capture_output=True)
exec(open("tools/ui_bw/bag.py").read().split("def convert")[0].replace('OUT = (sys.argv[1] if len(sys.argv) > 1 else "game/Graphics/UI/Bag").rstrip("/") + "/"', 'OUT = "work/"'))
HEAD = np.array([22, 52, 38])
for f in ("bg.png", "bg_2.png"):
    a = np.asarray(Image.open(f"{TMP_OUT}/{f}").convert("RGBA")).copy()
    m = (a[..., :3] == HEAD).all(-1); a[m, :3] = tex(*a.shape[:2])[m].astype(np.uint8)
    Image.fromarray(a).save(f"{DEST}/{f}")
print("nombre B/N (verde) generado")
