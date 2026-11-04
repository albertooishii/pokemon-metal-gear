#!/usr/bin/env python3
"""El viento helado (Helipuerto y Pasillo subterraneo):
  - lo que se ve (tiempo :MGColdWind, noche.rb: el del Pasillo; con la nieve, :MGColdSnow, el del Helipuerto; y en el viaje del
    montacargas, MGLift): la bruma alargada de Essentials (Graphics/Weather/fog_tile_2) al 22 %
    (Essentials pinta las capas del tiempo opacas: la intensidad no las aclara) -> Graphics/Weather/viento_helado.png
  - lo que se oye (su sonido de fondo: el BGS de los dos mapas, muy bajito): un soplido grave con rafagas lentas y algo de silbido, hecho
    aqui (ruido filtrado), de 22,5 s, que se repite sin que se note el corte -> Audio/BGS/Viento helado.ogg
Uso: python3 tools/viento_helado.py [--install] (sin --install, en work/capturas y work/sonidos)"""
import sys, wave, subprocess, os
import numpy as np
from PIL import Image
from scipy import signal
INSTALL = "--install" in sys.argv
a = np.asarray(Image.open("game/Graphics/Weather/fog_tile_2.png").convert("RGBA")).copy()
a[..., 3] = (a[..., 3] * 0.22).astype(np.uint8)
Image.fromarray(a).save("game/Graphics/Weather/viento_helado.png" if INSTALL else "work/capturas/viento_helado.png")

sr, secs = 22050, 24
n = sr * secs; r = np.random.default_rng(7)
def colored(alpha):                                                    # ruido 1/f^alpha
    X = np.fft.rfft(r.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / sr); f[0] = 1
    return np.fft.irfft(X / f ** (alpha / 2), n)
base = colored(1.6)                                                    # el soplido grave
b, a_ = signal.butter(2, [120 / (sr / 2), 900 / (sr / 2)], "band"); base = signal.filtfilt(b, a_, base)
hiss = r.standard_normal(n); b, a_ = signal.butter(2, [1400 / (sr / 2), 3200 / (sr / 2)], "band"); hiss = signal.filtfilt(b, a_, hiss)
t = np.arange(n) / sr                                                  # rafagas lentas
gust = 0.55 + 0.25 * np.sin(2 * np.pi * t / 8 + 0.4) + 0.12 * np.sin(2 * np.pi * t / 4.8 + 1.7) + 0.08 * np.sin(2 * np.pi * t / 3 + 2.9)
x = base / np.abs(base).max() * gust + 0.12 * hiss / np.abs(hiss).max() * gust ** 2
fade = int(sr * 1.5)                                                   # el final se funde con el principio: sin corte al repetir
x[:fade] = x[:fade] * np.linspace(0, 1, fade) + x[-fade:] * np.linspace(1, 0, fade); x = x[:-fade]
x = x / np.abs(x).max() * 0.6
os.makedirs("work/sonidos", exist_ok=True)
with wave.open("work/sonidos/viento_helado.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype(np.int16).tobytes())
out = "game/Audio/BGS/Viento helado.ogg" if INSTALL else "work/sonidos/viento_helado.ogg"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "work/sonidos/viento_helado.wav", "-c:a", "libvorbis", "-q:a", "3", out], check=True)
print("viento helado:", "instalado" if INSTALL else "en work/")
