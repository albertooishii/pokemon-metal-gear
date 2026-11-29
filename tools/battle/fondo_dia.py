#!/usr/bin/env python3
"""Fondos de combate de dia (el posjuego: con el juego completado hay dia y noche con el reloj, noche.rb). Los de los exteriores de Shadow
Moses estan pintados de noche; su version de dia, <zona>_dia_* (la que elige batalla_dia.rb de dia), sale de:
- el fondo: Gemini repinta de dia el de noche instalado (work/gemini/<zona>_dia/N.png, tools/gemini/variantes.sh), llevado a los pixeles de
  arte del juego (256x192, color mayoritario por bloque, sin emborronar) y ampliado x2;
- las bases (base0 del jugador, base1 del rival): las de noche, pixel a pixel con su misma forma, con la luz del dia: cada pixel, por su luz
  dentro de la base, al color de la nieve del suelo del fondo de dia con esa luz (lo amarillo, la linea del helipuerto, solo mas claro);
- la franja de mensajes: la de noche (la tapa la interfaz).
Uso: PYTHONPATH=tools/pilfix python3 tools/battle/fondo_dia.py zona:N [zona:N...] [--install]
     -> work/fondo_dia/<zona>_dia_*.png y work/capturas/fondo_dia_<zona>.png (con las bases puestas, de noche y de dia); --install, al juego"""
import os, shutil, sys
import numpy as np
from PIL import Image
sys.path.insert(0, "tools/battle")
from backdrop_gemini import art

BB, OUT = "game/Graphics/Battlebacks", "work/fondo_dia"
LUM = np.array([0.3, 0.59, 0.11])

def day_base(night, ground):
    """la base de noche (RGBA) con los colores del suelo de dia (ground: sus pixeles, N x 3), por la luz de cada pixel"""
    a = np.asarray(night).astype(float); vis = a[..., 3] > 0
    L = a[..., :3] @ LUM; lo, hi = np.percentile(L[vis], 2), np.percentile(L[vis], 98)
    ramp = np.sort(ground @ LUM); gcol = ground[np.argsort(ground @ LUM)]
    q = np.clip((L - lo) / max(1, hi - lo), 0, 1)                                    # (su luz, de 0 a 1, dentro de la base)
    lo_g, hi_g = np.percentile(ramp, 0.5), np.percentile(ramp, 99.5)                 # (y la del suelo de dia, de su sombra mas honda a lo
    #                                                                                   mas claro: que la base conserve su relieve)
    idx = np.searchsorted(ramp, lo_g + q * (hi_g - lo_g)).clip(0, len(ramp) - 1)
    out = a.copy(); out[..., :3] = gcol[idx]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    yellow = vis & (r > b + 40) & (g > b + 25)                                       # (la linea pintada: algo mas clara y apagada, como la del
    grey = (a[yellow, :3] @ LUM)[:, None] * 1.1                                      #   suelo del fondo de dia)
    out[yellow, :3] = (a[yellow, :3] * 0.55 + grey * 0.45).clip(0, 255)
    out[~vis] = a[~vis]
    return Image.fromarray(out.astype(np.uint8))

# los suelos con textura (arena, hierba): la base de noche, la misma, con la luz del dia (cada canal por lo que cambia el suelo de su fondo
# de noche al de dia); el reparto por la luz de day_base es para la nieve, lisa
TINT = {"costa", "bosque", "crater"}
GREY = {"crater"}                                                                # (la ceniza: solo mas luz, sin cambiarle el tono)
def tint_base(night, day_bg, night_bg, grey=False):
    a = np.asarray(night).astype(float); vis = a[..., 3] > 0
    low = lambda im: np.asarray(im.convert("RGB").resize((256, 192))).astype(float)[int(192 * 0.62):].reshape(-1, 3).mean(0)
    k = low(day_bg) / np.maximum(low(night_bg), 1); k = k / k.max() * min(k.max(), 1.3)   # (como mucho, un 30% mas de luz: la arena
    #                                                                                        negra de dia se aclara mucho, la plataforma no tanto)
    if grey: k = np.full(3, k.mean())                                                # (la ceniza: la misma luz en los tres canales, sin tono)
    out = a.copy(); out[..., :3] = (a[..., :3] * k).clip(0, 255); out[~vis] = a[~vis]
    return Image.fromarray(out.astype(np.uint8))

def make(zone, n):
    os.makedirs(OUT, exist_ok=True)
    bg = art(Image.open(f"work/gemini/{zone}_dia/{n}.png").convert("RGB"), 256, 192).convert("RGB")
    bg.save(f"{OUT}/{zone}_dia_bg.png")
    g = np.asarray(bg).reshape(-1, 3)[int(len(np.asarray(bg).reshape(-1, 3)) * 0.62):].astype(float)   # (el suelo: la parte de abajo,
    g = g[(g.max(1) - g.min(1) < 28) & (g[:, 2] >= g[:, 0])]                          #   sin lo que tiene color: la linea amarilla y los grises calidos)
    for b in ("base0", "base1"):
        night = Image.open(f"{BB}/{zone}_{b}.png").convert("RGBA")
        (tint_base(night, bg, Image.open(f"{BB}/{zone}_bg.png"), zone in GREY) if zone in TINT else day_base(night, g)).save(f"{OUT}/{zone}_dia_{b}.png")
    shutil.copy(f"{BB}/{zone}_message.png", f"{OUT}/{zone}_dia_message.png")
    prev = []                                                                      # (de noche y de dia, con sus bases donde van en combate)
    for pre in (f"{BB}/{zone}", f"{OUT}/{zone}_dia"):
        im = Image.open(f"{pre}_bg.png").convert("RGBA")
        b1 = Image.open(f"{pre}_base1.png").convert("RGBA"); b0 = Image.open(f"{pre}_base0.png").convert("RGBA")
        im.alpha_composite(b1, (384 - b1.width // 2, 176 - b1.height // 2)); im.alpha_composite(b0, (128 - b0.width // 4, 304 - b0.height // 2))   # (a ojo, como en combate)
        prev.append(im.convert("RGB"))
    s = Image.new("RGB", (512 * 2 + 8, 384), (40, 40, 40)); s.paste(prev[0], (0, 0)); s.paste(prev[1], (520, 0))
    s.save(f"work/capturas/fondo_dia_{zone}.png"); print(f"{zone}: work/capturas/fondo_dia_{zone}.png")

def install(zone):
    for p in ("bg", "base0", "base1", "message"):
        shutil.copy(f"{OUT}/{zone}_dia_{p}.png", f"{BB}/{zone}_dia_{p}.png")
    print(f"{zone}_dia instalado")

if __name__ == "__main__":
    for z in (a for a in sys.argv[1:] if not a.startswith("--")):
        zone, n = z.split(":")
        make(zone, n)
        if "--install" in sys.argv: install(zone)
