#!/bin/bash
# Variantes de una imagen con Gemini, a partir de las referencias y el prompt que se le pasen. Deja cada una en work/gemini/<nombre>/N.png
# (nunca pisa las que ya hay: sigue la numeracion), el prompt usado en prompt.txt y todas juntas y numeradas, para elegir, en
# work/capturas/<nombre>_variantes.png.
# Uso: tools/gemini/variantes.sh nombre "prompt"|prompt.txt ref1.png [ref2.png ...] [-n 3] [--aspect 1:1] [--model ...]
#      (-n 0: solo rehace la hoja de variantes)
cd "$(dirname "$0")/../.." || exit 1
[ $# -ge 2 ] || { sed -n 2,6p "$0"; exit 1; }
name=$1; prompt=$2; shift 2; n=3; refs=(); extra=()
while [ $# -gt 0 ]; do
  case $1 in
    -n) n=$2; shift 2;;
    --aspect|--model) extra+=("$1" "$2"); shift 2;;
    *) [ -f "$1" ] || { echo "No existe la referencia: $1"; exit 1; }; refs+=("$1"); shift;;
  esac
done
[ -f "$prompt" ] && prompt=$(cat "$prompt")
[ -n "$prompt" ] || [ "$n" = 0 ] || { echo "El prompt está vacío"; exit 1; }
dir=work/gemini/$name; mkdir -p "$dir" work/capturas
last=$(ls "$dir" | grep -oE '^[0-9]+\.png$' | sort -n | tail -1); last=${last%.png}; last=${last:-0}
for i in $(seq $((last + 1)) $((last + n))); do
  timeout 900 python3 tools/gemini/gemini_image.py "$dir/$i.png" "$prompt" "${refs[@]}" "${extra[@]}" 2>&1 | tail -1 &
done; wait
[ "$n" -gt 0 ] && echo "$prompt" > "$dir/prompt.txt"
PYTHONPATH=tools/pilfix python3 - "$dir" "work/capturas/${name}_variantes.png" <<'PY'
import glob, os, re, sys
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1:]; H = 384
fs = sorted((f for f in glob.glob(d + "/*.png") if re.fullmatch(r"\d+\.png", os.path.basename(f))), key=lambda f: int(os.path.basename(f)[:-4]))
if not fs: sys.exit("Sin variantes en " + d)
ims = [Image.open(f).convert("RGBA") for f in fs]
ims = [i.resize((max(1, i.width * H // i.height), H), Image.NEAREST) for i in ims]
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
sheet = Image.new("RGB", (sum(i.width + 8 for i in ims) + 8, H + 48), (96, 100, 104)); dr = ImageDraw.Draw(sheet); x = 8
for f, i in zip(fs, ims):
    bg = Image.new("RGBA", i.size, (150, 140, 120, 255)); bg.alpha_composite(i); sheet.paste(bg.convert("RGB"), (x, 40))
    dr.text((x + 4, 8), os.path.basename(f)[:-4], fill=(245, 245, 245), font=font); x += i.width + 8
sheet.save(out); print(out)
PY
