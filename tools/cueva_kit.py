#!/usr/bin/env python3
"""Graficos de la Cueva sacados del kit Essentials-BW (referencias/essentials_bw), en los colores apagados de MGS:
  - polvo_cueva: la nube de polvo de las cuevas de B/N (Pictures/cavePheno, 21 fotogramas de 25 px) como charset de 4x4 animado: asi se
    ven los salvajes de tierra de la Cueva (salvajes.rb, MGWild::DUST)
  - el fondo de combate de cueva de B/N (Battlebacks/battlebgCave, ya a pantalla completa: 1024x768 = 512x384 al doble) con sus bases
  - la roca de Fuerza de B/N (Characters/Object boulder), gris como la roca de la cueva (roca_fuerza: la B elegida; la A, del kit, solo
    en la vista previa)
Uso: python3 tools/cueva_kit.py [--install]   (sin --install, a work/cueva_kit/ y su vista previa en work/capturas/)"""
import os, shutil, sys
import numpy as np
from PIL import Image

KIT = "referencias/essentials_bw/repo/Graphics/"
OUT, G = "work/cueva_kit/", "game/Graphics/"
DESAT = 0.28                                                                  # (como el mapa de la Cueva)

def muted(im, k=DESAT, grey=None):
    a = np.asarray(im.convert("RGBA")).astype(float); g = a[..., :3].mean(2, keepdims=True)
    a[..., :3] = a[..., :3] * (1 - k) + g * k
    if grey is not None: a[..., :3] = g * np.array(grey)                         # (pasado a gris con ese tinte)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def dust():
    pheno = muted(Image.open(KIT + "Pictures/cavePheno.png"))
    fw = pheno.height; frames = [pheno.crop((i * fw, 0, (i + 1) * fw, fw)) for i in range(pheno.width // fw)]
    T = 32; sheet = Image.new("RGBA", (4 * T, 4 * T))
    for d in range(4):                                                         # (las cuatro filas: el mismo polvo, desfasado)
        for k in range(4):
            f = frames[(d * 5 + k * 5) % len(frames)]
            sheet.alpha_composite(f, (k * T + (T - fw) // 2, d * T + T - fw - 2))
    return sheet

def battleback():
    bg = muted(Image.open(KIT + "Battlebacks/battlebgCave.png")).resize((512, 384), Image.NEAREST)
    return bg, muted(Image.open(KIT + "Battlebacks/playerbaseCave.png")), muted(Image.open(KIT + "Battlebacks/enemybaseCave.png"))

def boulders():
    b = Image.open(KIT + "Characters/Object boulder.png")
    return {"A": muted(b), "B": muted(b, grey=(0.86, 0.92, 0.94))}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    d = dust(); bg, pb, eb = battleback(); bo = boulders()
    d.save(OUT + "polvo_cueva.png"); bg.save(OUT + "cueva_bg.png"); pb.save(OUT + "cueva_base0.png"); eb.save(OUT + "cueva_base1.png")
    for k, im in bo.items(): im.save(OUT + f"roca_fuerza_{k}.png")
    if "--install" in sys.argv:
        shutil.copy(OUT + "polvo_cueva.png", G + "Characters/polvo_cueva.png")
        for f in ("cueva_bg", "cueva_base0", "cueva_base1"): shutil.copy(OUT + f + ".png", G + f"Battlebacks/{f}.png")
        shutil.copy(G + "Battlebacks/comandante_message.png", G + "Battlebacks/cueva_message.png")   # (la barra de mensajes, la de siempre)
        shutil.copy(OUT + "roca_fuerza_B.png", G + "Characters/roca_fuerza.png")
        print("instalados el polvo, el fondo de combate y la roca de Fuerza de la Cueva")
