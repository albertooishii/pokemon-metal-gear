#!/bin/bash
# Graba tomas del juego: bash tools/grabador/grabar.sh ejemplo [otra ...] (cada una, tools/grabador/tomas/<toma>.rb;
# deja work/capturas/tomas/<nombre>.raw y el resumen o el error en game/mg_test.log). Ver tools/grabador/rec.rb.
cd "$(dirname "$0")/../../game" || exit 1
tmp=$(mktemp --suffix=.rb)
for t in "$@"; do
  cat ../tools/grabador/rec.rb - "../tools/grabador/tomas/$t.rb" > "$tmp" <<'RB'
begin
RB
  printf '\nrescue Exception => ex\n  lg "ERROR #{ex.class}: #{ex.message}\\n#{ex.backtrace.first(6).join("\\n")}" unless ex.is_a?(SystemExit)\nensure\n  rec_stop\n  exit!\nend\n' >> "$tmp"
  MG_TEST="$tmp" timeout 600 ./mkxp-z.x86_64 >/dev/null 2>&1
  echo "== $t"; cat mg_test.log
done
rm -f "$tmp"
