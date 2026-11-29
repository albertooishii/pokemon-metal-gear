#!/usr/bin/env python3
"""Animacion VS de entrenadores especiales (con su busto, aparte del sprite de cuerpo entero) (la de lider de gimnasio de Essentials, estilo HGSS): por cada uno, su retrato
(hgss_vs_TIPO.png, 192x128: de la cabeza a la cintura, 96x64 de arte a x2) y su barra (hgss_vsBar_TIPO.png: la de
ROCKETBOSS de Essentials, recoloreada con dos tonos). Essentials la pone sola si existen los dos archivos.
Uso: python3 tools/vs_trainer.py"""
from PIL import Image
import numpy as np

G = "game/Graphics/Transitions/"
# tipo: (imagen pixelada del retrato, esquina de arriba a la izquierda del recorte de 96x64, tono oscuro y claro de la barra)
# (los bustos: Graphics/Trainers/busts/, aparte del cuerpo; tambien los usa la ficha de entrenador)
VS = {"OCELOT": ("game/Graphics/Trainers/busts/OCELOT.png", (2, 2), (46, 30, 24), (226, 210, 196)),   # (el marron de su abrigo)
      "RAVEN": ("game/Graphics/Trainers/busts/RAVEN.png", (14, 0), (44, 52, 30), (214, 216, 190)),   # (el verde oliva de sus pantalones)
      "NINJA": ("game/Graphics/Trainers/busts/NINJA.png", (4, 3), (22, 34, 76), (226, 168, 112)),    # (el azul de su traje y el cobre de sus placas)
      "PSYCHOMANTIS": ("game/Graphics/Trainers/busts/MANTIS.png", (3, 0), (30, 38, 46), (214, 196, 180)),   # (el gris azulado de su traje y su piel palida)
      "SNIPERWOLF": ("game/Graphics/Trainers/busts/SNIPERWOLF.png", (6, 4), (46, 50, 36), (222, 228, 178)),   # (el oliva de su chaqueta y su pelo rubio)
      "LIQUID": ("game/Graphics/Trainers/busts/LIQUID.png", (26, 0), (52, 46, 28), (220, 198, 126)),   # (el tono caqui/dorado de Liquid)
      "JEFEUNIDAD": ("game/Graphics/Trainers/busts/JEFEUNIDAD.png", (4, 2), (44, 50, 30), (214, 206, 170))}   # (Hardwick: el oliva de su uniforme)   # (el tono caqui/dorado de Liquid)

base = np.array(Image.open(G + "hgss_vsBar_ROCKETBOSS.png").convert("RGBA")).astype(float)
lum = (0.3 * base[..., 0] + 0.59 * base[..., 1] + 0.11 * base[..., 2]) / 255
for tr, (src, (x, y), lo, hi) in VS.items():
    Image.open(src).convert("RGBA").crop((x, y, x + 96, y + 64)).resize((192, 128), Image.NEAREST).save(G + f"hgss_vs_{tr}.png")
    bar = base.copy(); bar[..., :3] = np.array(lo) + (np.array(hi) - np.array(lo)) * lum[..., None]
    Image.fromarray(bar.astype(np.uint8)).save(G + f"hgss_vsBar_{tr}.png")
    print(tr, "listo")
