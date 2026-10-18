#!/usr/bin/env python3
"""El pitido de "sin señal" de las teles antiguas (un tono puro de 1 kHz), para la pantalla HIDEO de Psycho Mantis.
Salida: game/Audio/SE/MGS sin senal.ogg. Uso: python3 tools/pitido_tv.py"""
import math, struct, subprocess, tempfile, wave
RATE, SECS, FREQ, VOL = 44100, 2.8, 1000.0, 0.28
with tempfile.NamedTemporaryFile(suffix=".wav") as t:
    with wave.open(t.name, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        n = int(RATE * SECS); fade = int(RATE * 0.01)                          # (sin chasquidos al empezar y acabar)
        w.writeframes(b"".join(struct.pack("<h", int(32767 * VOL * min(1, i / fade, (n - i) / fade) * math.sin(2 * math.pi * FREQ * i / RATE))) for i in range(n)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", t.name, "-c:a", "libvorbis", "-q:a", "4", "game/Audio/SE/MGS sin senal.ogg"], check=True)
print("pitido listo")
