#!/usr/bin/env python3
"""Salpicadura al pisar charcos: game/Graphics/Animations/Overworld splash.png (celdas 192, patrones 0-2)
y game/Audio/SE/Puddle step.wav (sintetizado)."""
import wave, numpy as np
from PIL import Image, ImageDraw

def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
LT, MD, DK = hexc("#e6fbfb"), hexc("#8fd6dc"), hexc("#3f8f9c")
sheet = Image.new("RGBA", (384, 192), (0, 0, 0, 0))            # a escala de arte (x2 al final)
def cell(i): return (i % 5) * 96, (i // 5) * 96
STAGES = [  # (ancho anillo, alto anillo, gotas [(dx, dy)], anillo claro?)
    (8, 3, [(-3, -3), (3, -4)], True),
    (12, 4, [(-6, -6), (-2, -8), (3, -7), (6, -5)], True),
    (16, 5, [(-8, -3), (-3, -4), (4, -3), (8, -2)], False)]
for i, (w, h, drops, bright) in enumerate(STAGES):
    ox, oy = cell(i); cx, cy = ox + 48, oy + 52; d = ImageDraw.Draw(sheet)
    d.ellipse((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2), outline=LT if bright else MD)
    d.line((cx - w // 2 + 2, cy + h // 2, cx + w // 2 - 2, cy + h // 2), fill=DK)
    for dx, dy in drops:
        d.point((cx + dx, cy + dy), fill=LT); d.point((cx + dx, cy + dy + 1), fill=MD)
sheet.resize((768, 384), Image.NEAREST).save("game/Graphics/Animations/Overworld splash.png")

# sonido: ruido filtrado con envolvente rapida + dos "gotas" (senos descendentes)
sr = 22050; n = int(sr * 0.22); t = np.arange(n) / sr; r = np.random.default_rng(3)
noise = r.standard_normal(n); lp = np.zeros(n)
for k in range(1, n): lp[k] = lp[k - 1] + 0.35 * (noise[k] - lp[k - 1])           # paso bajo sencillo
hp = lp - np.convolve(lp, np.ones(40) / 40, mode="same")                             # quita graves
sig = hp * np.exp(-t * 28) * 1.6
for t0, f0 in ((0.03, 1400), (0.07, 1900)):
    m = t >= t0; tt = t[m] - t0; sig[m] += 0.25 * np.sin(2 * np.pi * (f0 * tt - 2500 * tt * tt)) * np.exp(-tt * 60)
sig = np.clip(sig / np.abs(sig).max() * 0.7, -1, 1)
with wave.open("game/Audio/SE/Puddle step.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((sig * 32767).astype("<i2").tobytes())
print("splash ok")
