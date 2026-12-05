#!/bin/bash
# La version web del juego (mkxp-z para navegador con Nostalgist.js, de white-axe/mkxp-z-libretro-emscripten): carga el juego sola,
# lo guarda en el navegador para la siguiente vez y las partidas se quedan en el navegador. Deja la pagina en dist/web/.
#   bash tools/web.sh            (necesita: npm install en tools/web y el motor en work/web/core: mkxp-z_libretro.js y .wasm)
#   bash tools/web.sh --publicar (ademas, la sube a GitHub Pages: https://albertooishii.github.io/pokemon-metal-gear/)
# Para probarla en local: python3 tools/web_servidor.py y abrir http://localhost:8080/
set -e
cd "$(dirname "$0")/.."
W=tools/web; CORE=work/web/core
[ -f "$CORE/mkxp-z_libretro.wasm" ] || { echo "falta el motor web en $CORE (mkxp-z_libretro.js y .wasm)"; exit 1; }
[ -d "$W/node_modules" ] || { echo "falta npm install en $W"; exit 1; }

rm -f "$W"/public/PokemonMetalGear.mkxpz* "$W"/public/mkxp-z_libretro.*
cp "$CORE"/mkxp-z_libretro.js "$CORE"/mkxp-z_libretro.wasm "$W"/public/
# el juego, sin comprimir (si no, va a tirones), y en partes de 95 MB (GitHub no admite archivos de mas de 100 MB)
G="$PWD/$W/public/PokemonMetalGear.mkxpz"
# sin los sprites de los Pokemon que no salen en el juego (ni en la Pokedex ni en ningun entrenador: unos 85 MB): en el iPhone el juego
# entero va en memoria y no cabia
X=$(mktemp); python3 - "$X" <<'PY'
import glob, os, re, sys
keep = {"MISSINGNO", "HINDD", "REX"}
for l in open("game/PBS/regional_dexes.txt"):
    if l.strip() and l[0] not in "[#": keep.update(x.strip() for x in l.split(","))
for l in open("game/PBS/trainers.txt"):
    m = re.match(r"\s*Pokemon\s*=\s*(\w+)", l)
    if m: keep.add(m.group(1))
out = [f[5:] for d in ("Front", "Back", "Front shiny", "Back shiny", "Icons", "Icons shiny", "Footprints")
       for f in glob.glob(f"game/Graphics/Pokemon/{d}/*.png") if re.sub(r"(_\d+)?(_female)?$", "", os.path.basename(f)[:-4]) not in keep]
open(sys.argv[1], "w").write("\n".join(out) + "\n")
print(f"  web: fuera {len(out)} sprites de Pokemon que no salen en el juego")
PY
(cd game && zip -qr0 "$G" Game.ini Game.rxproj mkxp.json soundfont.sf2 Data Graphics Audio Fonts Plugins scripts stdlib -x "*.log" -x@"$X"); rm "$X"
# sin el indice de rutas de mkxp-z (pathCache: hace como Windows, que da igual mayusculas o minusculas): en el navegador tarda 16 s en el
# ordenador y en el movil no acaba nunca; los nombres de los archivos ya casan con los que pide el juego
T=$(mktemp -d); sed 's|// "pathCache": true,|"pathCache": false,|' game/mkxp.json > "$T/mkxp.json"
grep -q '^ *"pathCache": false' "$T/mkxp.json" || { echo "no se pudo quitar el pathCache de mkxp.json"; exit 1; }
touch -r game/mkxp.json "$T/mkxp.json"   # (misma fecha: si el juego no cambia, el zip es igual y no se vuelve a descargar)
(cd "$T" && zip -q0 "$G" mkxp.json); rm -r "$T"
SIZE=$(stat -c %s "$G"); HASH=$(sha256sum "$G" | cut -d' ' -f1)
split -b 95M -d -a 3 --numeric-suffixes=1 "$G" "$G."; rm "$G"
PARTS=$(ls "$G".* | wc -l)

cat > "$W/.env" <<EOF
VITE_CORE_JS_PATH=./mkxp-z_libretro.js
VITE_CORE_WASM_PATH=./mkxp-z_libretro.wasm
VITE_GAME_NAME=Pokémon Metal Gear
VITE_GAME_PATH=./PokemonMetalGear.mkxpz
VITE_GAME_PARTS=$PARTS
VITE_GAME_SIZE=$SIZE
VITE_GAME_HASH=$HASH
VITE_XP_CONTROLS=true
EOF
(cd "$W" && npm run build --silent)
rm -rf dist/web; mkdir -p dist; cp -r "$W/dist" dist/web
cp LICENSE.txt CREDITOS.md dist/web/; cp "$W/COPYING.white-axe" dist/web/
echo "version web en dist/web ($PARTS partes del juego, $(du -sh dist/web | cut -f1))"

# GitHub Pages: la rama gh-pages es dist/web tal cual, en un solo commit que sustituye al anterior (con historial, cada version del juego
# sumaria otros 400 MB al repositorio)
if [ "$1" = "--publicar" ]; then
  P=$(mktemp -d); cp -r dist/web/. "$P"
  V=$(git log -1 --format=%h)
  (cd "$P" && git init -q -b gh-pages && git add -A &&
    git commit -qm "Versión web ($V)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" &&
    git push -qf "$(git -C "$OLDPWD" remote get-url origin)" gh-pages)
  rm -rf "$P"
  echo "publicada en https://albertooishii.github.io/pokemon-metal-gear/ (tarda un par de minutos en verse)"
fi
