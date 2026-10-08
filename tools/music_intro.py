#!/usr/bin/env python3
"""Tema ORIGINAL de la intro (submarino): re menor, 66 bpm, 16 compases en bucle. Salida: game/Audio/BGM/Intro submarino.mid
Pads sostenidos, bajo como latido, melodia lenta de cuerdas y 'ping' de sonar."""
import struct
TPQ = 480; BAR = TPQ * 4
def vlq(n):
    out = [n & 0x7F]; n >>= 7
    while n: out.insert(0, (n & 0x7F) | 0x80); n >>= 7
    return bytes(out)
def track(events):   # events: (tick, bytes)
    events.sort(key=lambda e: (e[0], e[1][0] & 0xF0 == 0x90)); out = b""; last = 0
    for t, data in events: out += vlq(t - last) + data; last = t
    out += vlq(0) + b"\xFF\x2F\x00"
    return b"MTrk" + struct.pack(">I", len(out)) + out
def note(ev, ch, t, dur, n, vel):
    ev.append((t, bytes([0x90 | ch, n, vel]))); ev.append((t + dur, bytes([0x80 | ch, n, 0])))
def prog(ev, ch, p): ev.append((0, bytes([0xC0 | ch, p])))
N = {"C": 0, "C#": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
def m(name, octave): return 12 * (octave + 1) + N[name]

tempo = [(0, b"\xFF\x51\x03" + struct.pack(">I", 60000000 // 66)[1:])]
CHORDS = [[("D", 3), ("F", 3), ("A", 3)], [("Bb", 2), ("D", 3), ("F", 3)], [("G", 2), ("Bb", 2), ("D", 3)], [("A", 2), ("C#", 3), ("E", 3)],
          [("D", 3), ("F", 3), ("A", 3)], [("F", 2), ("A", 2), ("C", 3)], [("C", 3), ("E", 3), ("G", 3)], [("A", 2), ("C#", 3), ("E", 3)]]
ROOTS = [("D", 2), ("Bb", 1), ("G", 1), ("A", 1), ("D", 2), ("F", 1), ("C", 2), ("A", 1)]
pad, bass, mel, sonar = [], [], [], []
prog(pad, 0, 89); prog(bass, 1, 38); prog(mel, 2, 49); prog(sonar, 3, 11)
pad.append((0, bytes([0xB0, 7, 90]))); mel.append((0, bytes([0xB2, 7, 70]))); bass.append((0, bytes([0xB1, 7, 100])))
for i, ch in enumerate(CHORDS):                       # 2 compases por acorde
    for nm, o in ch: note(pad, 0, i * 2 * BAR, 2 * BAR - 20, m(nm, o), 58)
    r = m(*ROOTS[i])
    for k in range(4): note(bass, 1, i * 2 * BAR + k * (BAR // 2), TPQ // 2, r, 70 if k % 2 == 0 else 50)   # latido
MELODY = [(8, "A", 4, 2), (10, "G", 4, 1), (11, "F", 4, 1), (12, "E", 4, 3), (15, "D", 4, 1),
          (16, "F", 4, 2), (18, "E", 4, 1), (19, "C", 4, 1), (20, "D", 4, 4),
          (24, "A", 4, 2), (26, "Bb", 4, 1), (27, "A", 4, 1), (28, "G", 4, 2), (30, "E", 4, 2)]
for beat2, nm, o, length in MELODY:                   # posicion y duracion en medias notas
    note(mel, 2, beat2 * (BAR // 2), length * (BAR // 2) - 30, m(nm, o), 62)
for b in range(0, 16, 4):                             # sonar: ping + eco
    note(sonar, 3, b * BAR, TPQ, m("A", 5), 70); note(sonar, 3, b * BAR + 2 * TPQ, TPQ, m("A", 5), 30)
tracks = [track(tempo), track(pad), track(bass), track(mel), track(sonar)]
with open("game/Audio/BGM/Intro submarino.mid", "wb") as f:
    f.write(b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), TPQ) + b"".join(tracks))
print("tema de la intro generado")
