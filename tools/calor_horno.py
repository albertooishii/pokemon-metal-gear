#!/usr/bin/env python3
"""El calor del alto horno (el autor: "que de sensacion de que irradia calor el escenario"; la D de las pruebas, con mucha menos
distorsion y las ascuas mucho mas pequenas). Lo que se ve lo mueve calor_horno.rb (MGHeat); aqui:
  - el resplandor, el de la D (el autor: "mas, no"): la luz del metal fundido en lo de alrededor, difuminada; no en el metal ni en lo que
    hay sobre el -> Graphics/Pictures/horno_resplandor.png (a 1x: el sprite va a x2, sumado)
  - el metal fundido, en su capa (no es un autotile del mapa: alli el foso esta vacio, solo para su paso), que ondula con el calor
    (calor_horno.rb): sus 4 fotogramas (tools/foso_metal.py) en todo el foso; fuera de el, el color de su borde de roca (al ondular, lo que
    asoma en la orilla; lo demas lo tapa el suelo) -> Graphics/Pictures/horno_metal_0..3.png (a x2)
  - lo que se oye (su sonido de fondo, el BGS del horno, con la musica del Muelle): el rumor grave del horno, el metal que borbotea de vez
    en cuando y algun chasquido, hecho aqui (ruido filtrado y burbujas), de 24 s, que se repite sin que se note el corte -> Audio/BGS/Horno.ogg
Uso: python3 tools/calor_horno.py [--install] (sin --install, en work/capturas y work/sonidos)"""
import sys, json, wave, subprocess, os
sys.path.insert(0, "tools")
import foso_metal as fm
import numpy as np
from PIL import Image, ImageFilter
from scipy import signal
INSTALL = "--install" in sys.argv
A = 16

# --- el resplandor ---
j = json.load(open("work/blocks/horno_blocks.json")); W, H = j["w"], j["h"]
lava = np.zeros((H * A, W * A))                                                               # el metal (tambien el de bajo las pasarelas,
for (x, y) in json.load(open("work/blocks/horno_points.json"))["lava"]:                       #   que no se iluminan: como en la D)
    lava[y * A:(y + 1) * A, x * A:(x + 1) * A] = 255
blur = np.array(Image.fromarray(lava.astype(np.uint8)).filter(ImageFilter.GaussianBlur(15)), float) / 255.0
glow = blur * (1 - lava / 255) * 0.42                                                         # (la fuerza de la D: el sprite respira de 72 a
                                                                                              #   100 % de esto)
out = np.zeros((H * A, W * A, 4), np.uint8); out[..., 0], out[..., 1], out[..., 2] = 255, 150, 60
out[..., 3] = (glow * 255).astype(np.uint8)
Image.fromarray(out).save("game/Graphics/Pictures/horno_resplandor.png" if INSTALL else "work/capturas/horno_resplandor.png")

# --- el metal fundido, en su capa ---
cells = {tuple(c) for c in json.load(open("work/blocks/horno_points.json"))["lava"]}
EDGE = np.array([60, 54, 52], float)
for k, fr in enumerate(fm.FRAMES):
    a = np.array(Image.fromarray(fm.compose(cells, fr, W, H)).resize((W * A * 2, H * A * 2), Image.NEAREST), float)
    al = a[..., 3:4] / 255.0; rgb = (a[..., :3] * al + EDGE * (1 - al)).astype(np.uint8)
    Image.fromarray(rgb).save(f"game/Graphics/Pictures/horno_metal_{k}.png" if INSTALL else f"work/capturas/horno_metal_{k}.png")

# --- el sonido de fondo ---
sr, secs = 22050, 25
n = sr * secs; r = np.random.default_rng(11); t = np.arange(n) / sr
def colored(alpha):                                                                           # ruido 1/f^alpha
    X = np.fft.rfft(r.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / sr); f[0] = 1
    return np.fft.irfft(X / f ** (alpha / 2), n)
rumble = colored(2.0); b, a_ = signal.butter(2, [30 / (sr / 2), 160 / (sr / 2)], "band"); rumble = signal.filtfilt(b, a_, rumble)
roar = colored(1.2); b, a_ = signal.butter(2, [180 / (sr / 2), 700 / (sr / 2)], "band"); roar = signal.filtfilt(b, a_, roar)
swell = 0.75 + 0.15 * np.sin(2 * np.pi * t / 6.25 + 0.3) + 0.1 * np.sin(2 * np.pi * t / 3.57 + 1.1)   # (el horno respira)
x = rumble / np.abs(rumble).max() * swell + 0.22 * roar / np.abs(roar).max() * swell
bub = np.zeros(n)                                                                             # el metal que borbotea: burbujas graves
k = int(sr * 0.6)
while k < n - sr:
    for _ in range(r.integers(1, 4)):                                                         # (a veces, dos o tres seguidas)
        d = int(sr * r.uniform(0.09, 0.2)); tt = np.arange(d) / sr; f0 = r.uniform(70, 140)
        ph = 2 * np.pi * np.cumsum(f0 * (1.6 - 0.8 * tt / tt[-1])) / sr
        env = np.sin(np.pi * np.minimum(1, tt / (tt[-1] * 0.25))) * np.exp(-tt * 18)
        bub[k:k + d] += np.sin(ph) * env * r.uniform(0.35, 0.7); k += int(d * r.uniform(0.6, 1.4))
    k += int(sr * r.uniform(1.2, 3.6))
b, a_ = signal.butter(2, 400 / (sr / 2)); bub = signal.filtfilt(b, a_, bub)
crack = np.zeros(n)                                                                           # algun chasquido suelto
for c in r.integers(0, n - 200, 14): crack[c:c + 60] += r.standard_normal(60) * np.exp(-np.arange(60) / 9) * r.uniform(0.1, 0.3)
b, a_ = signal.butter(2, [900 / (sr / 2), 4000 / (sr / 2)], "band"); crack = signal.filtfilt(b, a_, crack)
x = x + 0.55 * bub / np.abs(bub).max() + 0.25 * crack / max(1e-9, np.abs(crack).max())
fade = int(sr * 1.5)                                                                          # el final se funde con el principio
x[:fade] = x[:fade] * np.linspace(0, 1, fade) + x[-fade:] * np.linspace(1, 0, fade); x = x[:-fade]
x = x / np.abs(x).max() * 0.6
os.makedirs("work/sonidos", exist_ok=True)
with wave.open("work/sonidos/horno.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype(np.int16).tobytes())
dst = "game/Audio/BGS/Horno.ogg" if INSTALL else "work/sonidos/horno.ogg"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "work/sonidos/horno.wav", "-c:a", "libvorbis", "-q:a", "3", dst], check=True)
print("calor del horno:", "instalado" if INSTALL else "en work/")
