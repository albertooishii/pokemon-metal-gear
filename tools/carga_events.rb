# Eventos de la puerta de carga (mapa 90): la camara estanca entre el Hangar y el Canon (MGS1, cap. 7). Las casillas
# salen de work/blocks/carga_points.json (python3 tools/blocks/carga_blocks.py); los rayos, de infrarrojos.rb.
require_relative "evlib"
require_relative "hangar_events"          # HANGAR, HP, CARGA, CP, SW_CARGA

def carga_events
  ev = {}
  CP["exit"].zip(HP["canyon"]).each_with_index do |((x, y), (hx, hy)), i|   # salida al Hangar: pulsando abajo desde el felpudo
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { door_exit HANGAR, hx, hy + 1, 2 })])   # (por la misma columna)
  end
  CP["gate"].each_with_index do |(x, y), i|                     # compuerta del Canon
    ev[11 + i] = event(11 + i, "Compuerta", x, y, [page(list: cmds { say "Es la compuerta que da al Cañón." })])
  end
  ev[7] = event(7, "Aviso", 0, 0, [page(trigger: 3, list: cmds {   # nada mas entrar, una vez: lo que dijo Meryl
    say "Snake: (Una cámara estanca... Meryl dijo que tiene sensores infrarrojos. A simple vista no se ven.)"
    self_switch "A", true
  }), page(self_sw: "A")])
  ev
end
