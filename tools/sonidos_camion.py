#!/usr/bin/env python3
"""Los sonidos del camion de Pokemon Esmeralda (la mudanza del principio), sacados tal cual del banco de sonido "Pokemon Emerald
Soundfont" (Machopoliveira24, polyphone.io; referencias/): sus muestras en estereo (L y R) de los presets SFX Truck Door, Drive y
Slow Down. La puerta y el frenazo, efectos (Audio/SE); el motor, sonido de fondo (Audio/BGS) con su bucle (LOOPSTART/LOOPLENGTH,
los del banco). Para los camiones de las cajas de carton (camiones.rb). Uso: python3 tools/sonidos_camion.py [--install]"""
import struct, subprocess, sys, wave, tempfile, os
SF2 = "referencias/Pokemon Emerald Soundfont Updated August 29 2025.sf2"
OUT = {"RSE_Truck Door": ("SE", "Camion puerta"), "RSE_Truck Drive": ("BGS", "Camion motor"), "RSE_Truck Slow Down": ("SE", "Camion frenazo")}
data = open(SF2, "rb").read()
def chunks(buf, off, end):
    while off < end:
        cid, size = buf[off:off + 4], struct.unpack("<I", buf[off + 4:off + 8])[0]
        yield cid, off + 8, size
        off += 8 + size + (size & 1)
smpl, shdr = None, None
for cid, off, size in chunks(data, 12, len(data)):
    if cid == b"LIST":
        for c2, o2, s2 in chunks(data, off + 4, off + size):
            if c2 == b"smpl": smpl = data[o2:o2 + s2]
            if c2 == b"shdr": shdr = data[o2:o2 + s2]
samples = {}
for i in range(0, len(shdr), 46):
    r = shdr[i:i + 46]; name = r[:20].split(b"\0")[0].decode("latin-1")
    start, end, ls, le, rate = struct.unpack("<IIIII", r[20:40])
    samples[name] = (start, end, ls, le, rate)
for base, (kind, out) in OUT.items():
    (s0, e0, ls, le, rate), (s1, e1, _, _, _) = samples[base + "L"], samples[base + "R"]
    left, right = smpl[s0 * 2:e0 * 2], smpl[s1 * 2:e1 * 2]
    frames = bytearray()
    for k in range(0, min(len(left), len(right)), 2): frames += left[k:k + 2] + right[k:k + 2]   # (intercaladas: estereo)
    tmp = tempfile.mktemp(suffix=".wav")
    with wave.open(tmp, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate); w.writeframes(bytes(frames))
    dst = f"work/sonidos/{out}.ogg"; os.makedirs("work/sonidos", exist_ok=True)
    meta = ["-metadata", f"LOOPSTART={ls - s0}", "-metadata", f"LOOPLENGTH={le - ls}"] if kind == "BGS" else []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-c:a", "libvorbis", "-q:a", "6", *meta, dst], check=True)
    os.remove(tmp)
    if "--install" in sys.argv: subprocess.run(["cp", dst, f"game/Audio/{kind}/{out}.ogg"], check=True)
    print(f"{dst}: {(e0 - s0) / rate:.2f} s" + (f", bucle desde {(ls - s0) / rate:.2f} s" if kind == "BGS" else ""))
