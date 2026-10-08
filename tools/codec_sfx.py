#!/usr/bin/env python3
"""Efectos ORIGINALES del codec (sintetizados): 'Codec ring.wav' (llamada entrante) y 'Codec open.wav' (apertura)."""
import wave, numpy as np
SR = 22050
def tone(freq, dur, vol=0.5, shape="square"):
    t = np.arange(int(SR * dur)) / SR; s = np.sin(2 * np.pi * freq * t)
    if shape == "square": s = np.sign(s) * 0.6
    env = np.minimum(1, np.minimum(t / 0.004, (dur - t) / 0.01)); return s * env * vol
def silence(d): return np.zeros(int(SR * d))
def save(path, sig):
    sig = np.clip(sig, -1, 1)
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((sig * 32767).astype("<i2").tobytes())
ring = np.concatenate([np.concatenate([tone(1760, 0.06), silence(0.02), tone(1320, 0.06), silence(0.02)]) for _ in range(3)] + [silence(0.25)])
save("game/Audio/SE/Codec ring.wav", np.concatenate([ring, ring]) * 0.55)
sweep_t = np.arange(int(SR * 0.18)) / SR; sweep = np.sin(2 * np.pi * (600 + 5000 * sweep_t) * sweep_t) * np.exp(-sweep_t * 8) * 0.4
save("game/Audio/SE/Codec open.wav", np.concatenate([sweep, tone(2093, 0.05, 0.3)]))
print("sonidos del codec listos")
