#!/usr/bin/env python3
"""Los recuerdos animados de la conversacion de Liquid sobre REX (MGS1, cap. 25, con nuestro lore: tools/hangar_rex.rb, Escena 2),
capturados directamente en el motor (MG_TEST, tools/recuerdos_lore_cap.rb) sobre los mapas reales para que salgan tal cual se ven en el
laboratorio secreto y en la vision de Mew (sin los papeles del diario tirados por el suelo):
  - flash_lore_bosque (mapa 129, 1968): Mew junto al lago acercandose a los dos investigadores con el corazon encima.
  - flash_lore_ditto  (mapa 123, 1970-1972): paneo por los cuatro tanques (clon de Mew, Ditto, Bulbasaur y Pikachu) con investigadores.
  - flash_lore_mewtwo (mapa 123, 2005): Mew en su tanque, Mewtwo en el suyo aun entero, investigadora y Liquid hablando con el antes de irse.
El tono (SEPIA o SEPIA_LIGHT) y los fundidos a blanco los aplica MGFlash en tiempo real (flashback.rb).
Salida: work/capturas/flash_lore_<nombre>.gif y, con --install, game/Graphics/Pictures/clips/flash_lore_<nombre>/NNNN.png.
Uso: PYTHONPATH=tools/pilfix python3 tools/recuerdos_lore.py [--install]"""
import glob, json, os, shutil, struct, subprocess, sys, tempfile
from PIL import Image

CLIPS = ("bosque", "ditto", "mewtwo")
FPS = 15

def build_lab_swaps_rb(path):
    pts = json.load(open("work/blocks/lab_secreto_points.json"))
    extra = json.load(open("work/blocks/lab_secreto_blocks.json"))["extra"]
    m2_whole = [[x, y, None, None, extra[f"m2_{x}_{y}"]] for x, y in pts["m2_cells"]]
    no_papers = [[x, y, None, None, -1] for x, y in pts["papers"]]
    def rb_val(v):
        return "nil" if v is None else str(v)
    def rb_arr(rows):
        return "[" + ", ".join("[" + ", ".join(rb_val(x) for x in r) + "]" for r in rows) + "]"
    with open(path, "w") as f:
        f.write(f"M2_WHOLE = {rb_arr(m2_whole)}\n")
        f.write(f"NO_PAPERS = {rb_arr(no_papers)}\n")

def read_rgba(path):
    data = open(path, "rb").read()
    w, h = struct.unpack("<II", data[:8])
    return Image.frombytes("RGBA", (w, h), data[8:8 + w * h * 4]).convert("RGB")

def apply_sepia(im, light=False):
    gray = im.convert("L")
    tr, tg, tb = (20, 0, -45) if light else (110, 60, 20)
    lut_r = [min(255, max(0, v + tr)) for v in range(256)]
    lut_g = [min(255, max(0, v + tg)) for v in range(256)]
    lut_b = [min(255, max(0, v + tb)) for v in range(256)]
    toned = Image.merge("RGB", (gray.point(lut_r), gray.point(lut_g), gray.point(lut_b)))
    return Image.blend(toned, Image.new("RGB", im.size, (255, 244, 228)), 70.0 / 255.0)

def main():
    install = "--install" in sys.argv
    dump_dir = os.environ.get("MG_DEBUG_FRAMES")
    with tempfile.TemporaryDirectory() as tmp:
        for name in CLIPS:
            os.makedirs(f"{tmp}/{name}", exist_ok=True)
        data_rb = f"{tmp}/lab_swaps.rb"
        build_lab_swaps_rb(data_rb)
        res = subprocess.run(
            f'cd game && MG_LORE_DATA="{data_rb}" MG_LORE_RAW="{tmp}" MG_TEST=../tools/recuerdos_lore_cap.rb timeout 90 ./mkxp-z.x86_64 >/dev/null 2>&1 && cat mg_test.log',
            shell=True, capture_output=True, text=True,
        )
        if "OK" not in res.stdout:
            raise RuntimeError(f"Fallo MG_TEST recuerdos_lore_cap.rb: {res.stdout} {res.stderr}")
        if os.path.exists("game/mg_test.log"):
            os.remove("game/mg_test.log")

        os.makedirs("work/capturas", exist_ok=True)
        for name in CLIPS:
            files = sorted(glob.glob(f"{tmp}/{name}/*.rgba"))
            frames = [read_rgba(f) for f in files]
            if dump_dir:
                os.makedirs(f"{dump_dir}/{name}", exist_ok=True)
                for idx, im in enumerate(frames):
                    im.save(f"{dump_dir}/{name}/{idx:04d}.png")
            sep = [apply_sepia(im, light=(name == "bosque")) for im in frames]
            sep[0].save(
                f"work/capturas/flash_lore_{name}.gif",
                save_all=True, append_images=sep[1:], duration=int(round(1000 / FPS)), loop=0,
            )
            if install:
                old_pic = f"game/Graphics/Pictures/flash_lore_{name}.png"
                if os.path.exists(old_pic):
                    os.remove(old_pic)
                out_dir = f"game/Graphics/Pictures/clips/flash_lore_{name}"
                shutil.rmtree(out_dir, ignore_errors=True)
                os.makedirs(out_dir, exist_ok=True)
                for idx, im in enumerate(frames):
                    im.save(f"{out_dir}/{idx:04d}.png")
            print(f"flash_lore_{name}: {len(frames)} fotogramas ({len(frames) / FPS:.1f} s)")

if __name__ == "__main__":
    main()
