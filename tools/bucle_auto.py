#!/usr/bin/env python3
"""Pasa una pista de un rip (con su intro, dos vueltas y el fundido final) a un OGG de game/Audio/BGM con su bucle: busca por el sonido
donde se repite (la duracion de una vuelta, por la similitud del espectro, y desde donde empieza a repetirse), lo afina a la muestra con la
onda, corta lo de despues del bucle (el fundido) y le pone LOOPSTART/LOOPLENGTH con tools/midi_loops.py.
  python3 tools/bucle_auto.py "ruta/pista.mp3"                    # solo dice el bucle que encuentra
  python3 tools/bucle_auto.py "ruta/pista.mp3" --install Muelle   # y lo deja en game/Audio/BGM/Muelle.ogg
  python3 tools/bucle_auto.py "ruta/pista.mp3" --desde 40.2 --vuelta 62.4 --install Laboratorio   # (la vuelta, a mano: se afina sola)
Si el oido dice otra cosa, se corrige a mano con tools/midi_loops.py set."""
import subprocess, sys
import numpy as np

SR, HOP, N = 22050, 512, 2048

def decode(f):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)

def features(x):
    n = 1 + (len(x) - N) // HOP
    idx = np.arange(N)[None, :] + HOP * np.arange(n)[:, None]
    spec = np.abs(np.fft.rfft(x[idx] * np.hanning(N), axis=1))
    edges = np.unique(np.geomspace(2, spec.shape[1] - 1, 65).astype(int))          # bandas en escala logaritmica
    f = np.log1p(np.stack([spec[:, a:b].sum(1) for a, b in zip(edges[:-1], edges[1:])], 1))
    f -= f.mean(1, keepdims=True)
    return f / (np.linalg.norm(f, axis=1, keepdims=True) + 1e-9)

def find_loop(x, hint=None):                                                    # hint: (desde, vuelta) en segundos, dados a mano (las muy
    f = features(x); fps = SR / HOP; n = len(f)                                 #   repetitivas, con un motivo corto: la vuelta entera)
    tail = int(20 * fps)                                                           # (el fundido final, fuera)
    lo, hi = int(0.25 * n), int(0.7 * n)
    best = max(range(lo, hi), key=lambda L: np.mean(np.sum(f[:n - tail - L] * f[L:n - tail], 1)) if n - tail - L > fps * 10 else -1)
    sim = np.sum(f[:n - tail - best] * f[best:n - tail], 1)
    w = int(3 * fps)                                                               # desde donde se repite: 3 s seguidos casi iguales
    run = np.convolve(sim > 0.9, np.ones(w), "valid")
    s = int(np.argmax(run >= w * 0.95)) if (run >= w * 0.95).any() else 0
    S, L = s * HOP, best * HOP
    if hint: S, L = int(hint[0] * SR), int(hint[1] * SR)
    win = SR // 2                                                                   # afinar a la muestra: la onda de varios trozos de despues del
    def corr(d):                                                                    #   inicio contra la de una vuelta despues (la media; con el eco
        cs = []                                                                     #   de la PS1 no repite exacto, por eso no llega a 1)
        for k in (1, 4, 8):
            seg, o = x[S + k * SR: S + k * SR + win], x[S + k * SR + L + d: S + k * SR + L + d + win]
            if len(o) == win and len(seg) == win: cs.append(float(np.dot(seg, o) / (np.linalg.norm(seg) * np.linalg.norm(o) + 1e-9)))
        return np.mean(cs) if cs else -1
    coarse = max(range(-int(0.3 * SR), int(0.3 * SR), 16), key=corr)
    best_d = max(range(coarse - 16, coarse + 17), key=corr)
    return S / SR, (L + best_d) / SR, corr(best_d)

def main(a):
    src = a[0]; x = decode(src)
    hint = (float(a[a.index("--desde") + 1]), float(a[a.index("--vuelta") + 1])) if "--vuelta" in a else None
    s, l, c = find_loop(x, hint)
    print(f"{src}: bucle desde {s:.3f} s, de {l:.3f} s (hasta {s + l:.3f} de {len(x) / SR:.1f}); parecido de la onda {c:.3f}")
    if "--install" in a:
        name = a[a.index("--install") + 1]; out = f"game/Audio/BGM/{name}.ogg"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-t", f"{s + l + 0.5:.3f}", "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "5", out], check=True)
        subprocess.run([sys.executable, "tools/midi_loops.py", "set", name, f"{s:.5f}", f"{l:.5f}"], check=True)

if __name__ == "__main__":
    main(sys.argv[1:])
