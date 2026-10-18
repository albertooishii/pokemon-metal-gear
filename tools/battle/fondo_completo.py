#!/usr/bin/env python3
"""Fondos de combate a pantalla completa (512x384, como los de Pokemon Añil): el panel de abajo del combate es semitransparente
(batalla.rb) y debajo tiene que seguir la escena. El fondo de siempre se conserva tal cual (pixel a pixel) y solo se le añade el suelo que
falta abajo: Gemini lo continua (lienzo 4:3 con la franja de abajo en magenta) y de su imagen se toma solo esa franja, con sus pixeles de
arte exactos (grid_sample), pegada bajo el original.
Uso: python3 tools/battle/fondo_completo.py zona [zona...]   -> work/fondo_completo/<zona>_*.png (y su vista previa)
     python3 tools/battle/fondo_completo.py --install zona    -> game/Graphics/Battlebacks/<zona>_bg.png (copia del de antes en work/backup_sprites)"""
import os, shutil, subprocess, sys
from PIL import Image
sys.path.insert(0, "tools/gemini")
from grid_sample import sample

BB, OUT = "game/Graphics/Battlebacks", "work/fondo_completo"
AW, AH, FULL = 256, 144, 192                                                   # arte: el de siempre y el de pantalla completa
PROMPT = ("This is a pixel art battle background from a Pokemon Black and White style game. The bottom quarter is solid magenta: fill it "
          "by continuing the floor of the scene downwards, closer to the viewer, with exactly the same perspective, tiles, textures, colors, "
          "lighting and pixel size, so it joins seamlessly with the floor above. Keep everything above the magenta area exactly as it is. "
          "No battle platforms, no characters, no text.")

def make(zone, tries=3):
    os.makedirs(OUT, exist_ok=True)
    art = Image.open(f"{BB}/{zone}_bg.png").convert("RGB").resize((AW, AH), Image.NEAREST)
    canvas = Image.new("RGB", (AW, FULL), (255, 0, 255)); canvas.paste(art, (0, 0))
    canvas.resize((AW * 4, FULL * 4), Image.NEAREST).save(f"{OUT}/{zone}_in.png")
    for i in range(1, tries + 1):
        gen = f"{OUT}/{zone}_gemini{i}.png"
        subprocess.run([sys.executable, "tools/gemini/gemini_image.py", gen, PROMPT, f"{OUT}/{zone}_in.png", "--aspect", "4:3"], check=True)
        g = Image.open(gen).convert("RGB").resize((AW * 4, FULL * 4), Image.NEAREST)   # (por si no viene justo a 1024x768)
        g.save(gen); px, _ = sample(gen, 4.0)
        px = px.convert("RGB").resize((AW, FULL), Image.NEAREST)
        out = Image.new("RGB", (AW, FULL)); out.paste(art, (0, 0)); out.paste(px.crop((0, AH, AW, FULL)), (0, AH))
        out.resize((AW * 2, FULL * 2), Image.NEAREST).save(f"{OUT}/{zone}_bg{i}.png")
    print(zone, "listo")

def install(zone, i):
    os.makedirs("work/backup_sprites/battlebacks", exist_ok=True)
    dst = f"{BB}/{zone}_bg.png"
    if Image.open(dst).height < FULL * 2: shutil.copy(dst, f"work/backup_sprites/battlebacks/{zone}_bg_288.png")
    shutil.copy(f"{OUT}/{zone}_bg{i}.png", dst); print(zone, "instalado")

if __name__ == "__main__":
    if sys.argv[1] == "--install":
        for z in sys.argv[2:]: zone, i = z.split(":") if ":" in z else (z, "1"); install(zone, i)
    else:
        for z in sys.argv[1:]: make(z)
