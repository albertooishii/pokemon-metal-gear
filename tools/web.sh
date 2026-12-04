#!/bin/bash
# La version web del juego (mkxp-z para navegador con Nostalgist.js, de white-axe/mkxp-z-libretro-emscripten): carga el juego sola,
# lo guarda en el navegador para la siguiente vez y las partidas se quedan en el navegador. Deja la pagina en dist/web/.
#   bash tools/web.sh            (necesita: npm install en tools/web y el motor en work/web/core: mkxp-z_libretro.js y .wasm)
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
(cd game && zip -qr0 "$G" Game.ini Game.rxproj mkxp.json soundfont.sf2 Data Graphics Audio Fonts Plugins scripts stdlib -x "*.log")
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
