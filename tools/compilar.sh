#!/bin/bash
# Compila el juego para que el autor lo arranque normal (PBS, plugins) y comprueba que no haya errores: la sintaxis de cada
# plugin del [MG] (ruby -c) y lo que diga el compilador (el juego sale con codigo 0 aunque falle un plugin). Uso: tools/compilar.sh
cd "$(dirname "$0")/../game" || exit 1
fail=0
for f in "Plugins/[MG] Metal Gear/"*.rb; do
  ruby -c "$f" >/dev/null 2>/tmp/mg_sintaxis.$$ || { echo "ERROR de sintaxis en $f:"; cat /tmp/mg_sintaxis.$$; fail=1; }
done
rm -f /tmp/mg_sintaxis.$$
[ $fail = 1 ] && exit 1
ruby ../tools/test_pokedex.rb >/tmp/mg_dex.$$ || { cat /tmp/mg_dex.$$; rm -f /tmp/mg_dex.$$; exit 1; }   # (nada fuera de la Pokedex: el autor)
rm -f /tmp/mg_dex.$$
antes=$(stat -c %Y Data/PluginScripts.rxdata 2>/dev/null || echo 0)
out=$(MG_COMPILE=1 SDL_VIDEODRIVER=x11 timeout 300 ./mkxp-z.x86_64 debug 2>&1)
out=$(echo "$out" | grep -v fluidsynth)                                           # (avisos del sintetizador de MIDI: no cuentan)
if echo "$out" | grep -qE "Error in Plugin|Exception:|Plugin Error" || ! echo "$out" | grep -q "Successfully loaded"; then
  echo "ERROR al compilar:"; echo "$out" | grep -E -A10 "Error in Plugin|Exception:|Plugin Error" | head -40
  echo "$out" | grep -q "Successfully loaded" || echo "(no se cargaron los plugins)"; exit 1
fi
for f in species items moves trainers trainer_types encounters map_metadata metadata types abilities; do   # (si el compilador de PBS
  [ -s "Data/$f.dat" ] || { echo "ERROR al compilar: falta Data/$f.dat (el compilador de PBS se paro: mira el ultimo PBS)"; exit 1; }   #   se para, ya ha
done                                                                               #   borrado los .dat y el juego no arranca)
despues=$(stat -c %Y Data/PluginScripts.rxdata 2>/dev/null || echo 0)
echo "compilado bien (PluginScripts.rxdata: $( [ "$despues" -gt "$antes" ] && echo actualizado || echo sin cambios en los plugins))"
