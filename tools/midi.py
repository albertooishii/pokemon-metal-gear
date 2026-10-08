"""Escritor MIDI minimo (formato 1) para componer los temas originales del juego."""
import struct
TPQ = 480; BAR = TPQ * 4
N = {"C": 0, "C#": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
def m(name, octave): return 12 * (octave + 1) + N[name]
def vlq(n):
    out = [n & 0x7F]; n >>= 7
    while n: out.insert(0, (n & 0x7F) | 0x80); n >>= 7
    return bytes(out)
class Track:
    def __init__(self, ch=0, program=None, volume=100):
        self.ch, self.ev = ch, []
        if program is not None: self.ev.append((0, bytes([0xC0 | ch, program])))
        self.ev.append((0, bytes([0xB0 | ch, 7, volume])))
    def note(self, t, dur, n, vel=80):
        self.ev.append((t, bytes([0x90 | self.ch, n, vel]))); self.ev.append((t + dur, bytes([0x80 | self.ch, n, 0])))
    def chunk(self):
        ev = sorted(self.ev, key=lambda e: (e[0], (e[1][0] & 0xF0) == 0x90)); out = b""; last = 0
        for t, d in ev: out += vlq(t - last) + d; last = t
        out += vlq(0) + b"\xFF\x2F\x00"
        return b"MTrk" + struct.pack(">I", len(out)) + out
def save(path, bpm, tracks):
    tempo = b"MTrk" + struct.pack(">I", 11) + b"\x00\xFF\x51\x03" + struct.pack(">I", 60000000 // bpm)[1:] + b"\x00\xFF\x2F\x00"
    with open(path, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks) + 1, TPQ) + tempo + b"".join(t.chunk() for t in tracks))
