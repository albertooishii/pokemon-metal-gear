#!/usr/bin/env python3
"""Sonidos sintetizados para el juego (originales del proyecto), a game/Audio en OGG:
  BGS/MGS tank engine   motor diesel del tanque de Raven al ralenti con el traqueteo de las cadenas (bucle)
  BGS/MGS hind rotor    rotor del Hind D (el "fup-fup" de las palas y la turbina) (bucle)
  SE/MGS tank cannon    canonazo del tanque
  SE/MGS arrastre       un tiron de Snake arrastrado (la ropa contra el suelo: un roce sordo y aspero, sin golpe; evlib tugs)
  SE/MGS disparo        un disparo de pistola a lo lejos, con su eco en el campo nevado (la muerte de Sniper Wolf, fuera de plano)
  BGS/Cascada           el agua de una cascada que cae a un rio: el rumor grave del golpe, el siseo del chorro y salpicaduras (bucle)
Los bucles (4 s) se cierran sin corte: lo periodico cabe entero en ellos y el ruido se funde con su principio.
Uso: python3 tools/sfx_synth.py [nombre...] (solo esos: tank_engine, hind_rotor, tank_cannon, arrastre, disparo, cascada)"""
import os, subprocess, sys, tempfile, wave
import numpy as np

SR = 44100
rng = np.random.default_rng(7)

def lowpass(x, hz):                                                     # filtro paso bajo de un polo (aplicado dos veces)
    a = np.exp(-2 * np.pi * hz / SR)
    for _ in range(2):
        y = np.empty_like(x); acc = 0.0
        for i, v in enumerate(x): acc = (1 - a) * v + a * acc; y[i] = acc
        x = y
    return x

def loopable(x, fade=0.25):                                             # funde el final con el principio: el bucle no se nota
    n = int(fade * SR); w = np.linspace(0, 1, n)
    x = x.copy(); x[:n] = x[:n] * w + x[-n:] * (1 - w)
    return x[:-n]

def save(x, path, vol=0.9):
    x = x / np.max(np.abs(x)) * vol
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f: tmp = f.name
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-c:a", "libvorbis", "-q:a", "5", path], check=True)
    os.remove(tmp); print("hecho:", path)

def tank_engine(secs=4.25):
    t = np.arange(int(secs * SR)) / SR
    fire = 32.0                                                         # explosiones del diesel (por segundo): cabe entero en el bucle
    pulses = (0.5 + 0.5 * np.cos(2 * np.pi * fire * t)) ** 6            # golpes del motor
    rumble = lowpass(rng.standard_normal(len(t)), 160) * (0.35 + pulses)
    tone = 0.5 * np.sin(2 * np.pi * fire * t) + 0.25 * np.sin(2 * np.pi * fire * 2 * t)
    clank = np.zeros(len(t))                                            # cadenas: chasquidos metalicos con algo de desorden
    ks = np.arange(0.08, secs - 0.3, 0.16); ks = ks + rng.uniform(-0.015, 0.015, len(ks))   # (cada 0,16 s: 25 en el bucle de 4 s)
    for k in ks:
        i = int(k * SR); n = int(0.06 * SR)
        if i + n >= len(t): break
        tt = np.arange(n) / SR
        clank[i:i + n] += np.exp(-tt * 70) * (np.sin(2 * np.pi * 1700 * tt) + 0.6 * np.sin(2 * np.pi * 2630 * tt)) * rng.uniform(0.5, 1)
    x = 1.0 * rumble + 0.6 * tone + 0.12 * lowpass(clank, 3000)
    return loopable(x)

def hind_rotor(secs=4.25):
    t = np.arange(int(secs * SR)) / SR
    blade = 5.0                                                         # pasadas de pala (por segundo): enteras en el bucle (4 s)
    whup = (0.5 + 0.5 * np.cos(2 * np.pi * blade * t)) ** 8              # el "fup" de cada pala
    air = lowpass(rng.standard_normal(len(t)), 500) * (0.15 + 1.2 * whup)
    thump = np.sin(2 * np.pi * 55 * t) * whup * 0.8
    turbine = 0.04 * np.sin(2 * np.pi * (1760 + 6 * np.sin(2 * np.pi * 0.25 * t)) * t)   # silbido de la turbina
    hiss = lowpass(rng.standard_normal(len(t)), 4000) * 0.05
    return loopable(air + thump + turbine + hiss)

def tank_cannon(secs=1.8):
    t = np.arange(int(secs * SR)) / SR
    env = np.exp(-t * 3.2) * np.minimum(1, t * 400)
    boom = lowpass(rng.standard_normal(len(t)), 700) * env
    thump = np.sin(2 * np.pi * (60 * np.exp(-t * 2) + 30) * t) * np.exp(-t * 4) * 1.4
    crack = rng.standard_normal(len(t)) * np.exp(-t * 40) * 0.5           # el chasquido del disparo
    ring = np.sin(2 * np.pi * 410 * t) * np.exp(-t * 9) * 0.08            # algo de eco metalico
    return boom + thump + crack + ring

def body_drag(secs=0.42):
    r = np.random.default_rng(11); t = np.arange(int(secs * SR)) / SR  # (su propio azar: sale igual aunque no se hagan los demas)
    n = r.standard_normal(len(t))
    band = lowpass(n, 1400) - lowpass(n, 180)                          # (sin graves ni agudos: tela, no piedra)
    g = np.abs(lowpass(r.standard_normal(len(t)), 35)); g /= np.max(g)  # (el suelo, a trompicones)
    env = np.sin(np.pi * t / secs) ** 1.5                               # (sube y se apaga con el tiron)
    return band * (0.5 + 0.8 * g) * env

def gunshot(secs=2.2):
    r = np.random.default_rng(13); t = np.arange(int(secs * SR)) / SR
    shot = lambda d, g: np.roll(r.standard_normal(len(t)) * np.exp(-t * 55) * np.minimum(1, t * 3000)                    # el chasquido
                                + np.sin(2 * np.pi * (90 * np.exp(-t * 12) + 45) * t) * np.exp(-t * 18) * 1.6, int(d * SR)) * g   #   y el golpe
    x = shot(0, 1.0) + lowpass(shot(0.32, 0.35), 1800) + lowpass(shot(0.71, 0.16), 1100) + lowpass(shot(1.15, 0.07), 700)   # (su eco, cada vez
    return x * np.minimum(1, (secs - t) * 6)                                                                                 #   mas apagado)

def waterfall(secs=4.25):
    n = int((secs + 0.25) * SR)
    rumble = lowpass(np.cumsum(rng.normal(0, 1, n)) * 0.02, 220)                  # el golpe del agua en el rio: grave y continuo
    rumble -= lowpass(rumble, 25)                                                 # (sin la deriva lenta del ruido marron)
    white = rng.normal(0, 1, n)
    hiss = lowpass(white, 3800) - lowpass(white, 700)                             # el chorro: un siseo de banda media
    t = np.arange(n) / SR
    swell = 1 + 0.18 * np.sin(2 * np.pi * t / (secs + 0.25) * 3) + 0.1 * np.sin(2 * np.pi * t / (secs + 0.25) * 7)   # (el caudal, que va y viene)
    drops = np.zeros(n)                                                           # salpicaduras: golpecitos de ruido brillante
    for _ in range(int(secs * 22)):
        i = rng.integers(0, n - 4000); L = rng.integers(600, 3500)
        drops[i:i + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 5)) * rng.uniform(0.3, 1.0)
    drops = drops - lowpass(drops, 1500)
    x = rumble / np.abs(rumble).max() * 0.9 + hiss / np.abs(hiss).max() * 0.55 * swell + drops / np.abs(drops).max() * 0.25
    return loopable(x)

SOUNDS = {"tank_engine": (tank_engine, "game/Audio/BGS/MGS tank engine.ogg", 0.8), "hind_rotor": (hind_rotor, "game/Audio/BGS/MGS hind rotor.ogg", 0.8),
          "tank_cannon": (tank_cannon, "game/Audio/SE/MGS tank cannon.ogg", 0.95), "arrastre": (body_drag, "game/Audio/SE/MGS arrastre.ogg", 0.7),
          "disparo": (gunshot, "game/Audio/SE/MGS disparo.ogg", 0.85), "cascada": (waterfall, "game/Audio/BGS/Cascada.ogg", 0.85)}

if __name__ == "__main__":
    for k in (sys.argv[1:] or SOUNDS):
        f, path, vol = SOUNDS[k]; save(f(), path, vol)
