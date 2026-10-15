#!/usr/bin/env python3
"""Clips reales para las conversaciones con Baker y con Otacon (MGS1 mete ahi imagenes reales: misiles, bidones de residuos
nucleares, pruebas nucleares, Hiroshima).
Fuentes de dominio publico (gobierno de EE. UU., Wikimedia Commons) en work/clips/: se recortan a 4:3, se bajan a
256x192 (en el juego, x2: la escala de los mapas) y se pixelan con una paleta corta (32 colores, sin tramado), a 15
fotogramas por segundo. Salen como fotogramas sueltos (Graphics/Pictures/clips/<clip>/NNNN.png) que el plugin MGReel
anima detras del cuadro de dialogo, sin parar la conversacion (flashback.rb).
Uso: python3 tools/clips.py [--install] [clip...]   (sin --install: vistas previas en work/capturas; sin clips: todos)"""
import os, shutil, subprocess, sys, tempfile
from PIL import Image, ImageChops

SRC, GAME = "work/clips/", "game/Graphics/Pictures/clips/"
W, H, FPS = 256, 192, 15
CLIPS = {                                                                   # nombre: (fuente, desde, hasta); de una foto, un plano
    "misil1": ("minuteman.webm", 15.3, 19.3),                               #   con movimiento: (foto, segundos, paneo o zoom)
    "bidones": ("bidones_nts.jpg", 6.0, "paneo"),                           # Minuteman III saliendo de su silo (Vandenberg, 2023)
    "operarios": ("hanford_bidon.jpg", 5.0, "zoom"),                        # fosa de residuos del Nevada Test Site / operarios
    "misil2": ("trident.webm", 15.0, 21.0),                                 #   de Hanford con un bidon / Trident II desde el USS Wyoming
    "bomba": ("upshot.ogv", 4.5, 12.8, 0.1),                                # prueba nuclear Upshot-Knothole "Grable" (1953; encuadre a la
                                                                            #   izquierda: el hongo)
    "bidones2": ("hanford_inspeccion.jpg", 3.5, "zoom"),                    # diapositivas de bidones: inspeccion en Hanford,
    "bidones3": ("berkeley_bidones.jpg", 3.5, "paneo"),                     #   bidones en Berkeley Lab y bidones embalados
    "bidones4": ("bidones_wipp.jpeg", 3.5, "zoom"),                         #   para el WIPP
    "casas": ("doorstep_cue.webm", 364.0, 373.0),                          # casas arrasadas por la onda de una prueba nuclear (Operation
    "casas2": ("doorstep_cue.webm", 1287.5, 1292.5),                       #   Doorstep, 1953, y Operation Cue, 1955: NNSA, dominio publico)
    "avion": ("two_cities.webm", 558.5, 565.0),                            # un B-29 en vuelo sobre las nubes, la bola de fuego desde el
    "hiroshima": ("two_cities.webm", 592.3, 598.0),                        #   aire y el hongo ("Tale of Two Cities", War Department, 1946,
    "hongo": ("two_cities.webm", 598.3, 605.5),                            #   dominio publico; la toma aerea es la de Nagasaki)
    "japan1": ("policenauts_1.webp", 2.5, "paneo"),                         # la japanimacion de la charla de Otacon: escenas de Policenauts
    "japan2": ("policenauts_2.webp", 2.5, "zoom_arriba"),                   #   (el juego de Kojima) tal como salen en MGS1, capturas que
    "japan3": ("policenauts_3.webp", 2.5, "zoom"),                          #   aporto el autor (referencias/otacon/)
    "japan4": ("policenauts_4.webp", 2.5, "paneo"),
    "japan5": ("policenauts_5.webp", 2.5, "paneo"),
    "japan6": ("policenauts_6.webp", 2.5, "zoom"),
    "japan7": ("policenauts_7.webp", 2.5, "paneo"),
}

def photo(src, secs, move):
    im = Image.open(SRC + src).convert("RGB"); n = int(secs * FPS)
    im = im.crop(ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).point(lambda v: 255 if v > 24 else 0).getbbox())   # (sin bordes blancos)
    for k in range(n):
        f = k / max(1, n - 1)
        if move == "paneo":                                                 # de izquierda a derecha, acercandose un poco
            ch = im.height * (1.0 - 0.12 * f) * 0.92; cw = min(ch * 4 / 3, im.width); ch = cw * 3 / 4
            x0 = (im.width - cw) * (0.15 + 0.7 * f); y0 = (im.height - ch) * 0.55
        else:                                                               # acercamiento lento al centro (zoom_arriba: a la parte de
            cw = min(im.width, im.height * 4 / 3) * (1.0 - 0.3 * f); ch = cw * 3 / 4   #   arriba, para no cortar una cabeza)
            x0 = (im.width - cw) / 2; y0 = (im.height - ch) * (0.05 if move == "zoom_arriba" else 0.45)
        yield im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))

def video(src, t0, t1, xpos=0.5):                                         # xpos: donde se recorta el 4:3 (0 izquierda, 1 derecha)
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-to", str(t1), "-i", SRC + src, "-an",
                        "-vf", f"fps={FPS},crop=ih*4/3:ih:(iw-ih*4/3)*{xpos}:0,scale={W}:{H}:flags=lanczos", f"{d}/%04d.png"], check=True)
        for f in sorted(os.listdir(d)): yield Image.open(f"{d}/{f}").convert("RGB")

def pixel(im): return im.quantize(colors=32, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")

if __name__ == "__main__":
    install = "--install" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    for name, (src, a, b, *more) in CLIPS.items():
        if only and name not in only: continue
        fr = [pixel(im) for im in (photo(src, a, b) if isinstance(b, str) else video(src, a, b, *more))]
        if install:
            d = GAME + name; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
            for k, f in enumerate(fr): f.save(f"{d}/{k:04d}.png")
        else:
            big = [f.resize((W * 2, H * 2), Image.NEAREST) for f in fr]
            big[0].save(f"work/capturas/clip_{name}.gif", save_all=True, append_images=big[1:], duration=int(1000 / FPS), loop=0)
        print(name, len(fr), "fotogramas")
