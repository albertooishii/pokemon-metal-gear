# Eventos del Canon (mapa 91, MGS1 cap. 7). Las casillas salen de work/blocks/canon_points.json
# (python3 tools/blocks/canon_blocks.py): llegada desde la puerta de carga, camaras (apagadas hasta que se vuelve despues
# de vencer a Raven), la llamada de Garganta Profunda, los Voltorb enterrados (minas.rb) y los objetos.
require_relative "evlib"
require_relative "hangar_events"          # CARGA, CP, item_ball, buried_voltorb, buried_item
CANON = 91
SW_RAVEN = 133                                                   # Raven (el tanque) derrotado
SW_CANON_CAMS = 134                                              # las camaras del Canon funcionan (al volver tras Raven)
NP = JSON.parse(File.read("work/blocks/canon_points.json"))
CARGA_TO_CANON = NP["gate"].map(&:first).zip(CP["gate"].map(&:first)).to_h   # columna del Canon => la de la puerta de carga

def canon_events
  ev = {}
  NP["gate"].each_with_index do |(x, y), i|                      # salida a la puerta de carga: pulsando abajo desde el felpudo; si
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds {   #   Raven ya cayo, al volver las camaras funcionan
      script "$game_switches[#{SW_CANON_CAMS}] = true if $game_switches[#{SW_RAVEN}]"
      door_exit CARGA, CARGA_TO_CANON[x], CP["gate"][0][1] + 1, 2
    })])
  end
  NP["door"].each_with_index do |(x, y), i|                      # la puerta del Almacen de Cabezas Nucleares
    ev[5 + i] = event(5 + i, "Puerta", x, y, [page(trigger: 1, list: cmds { say "La puerta del almacén de cabezas nucleares. Está cerrada." })])
  end
  NP["cameras"].each_with_index do |(x, y), i|                   # (las de la puerta miran mas lejos)
    ev[10 + i] = camera(10 + i, x, y, i < 2 ? 7 : 6, on_switch: SW_CANON_CAMS)
  end
  ev[9] = event(9, "Garganta Profunda", 0, 0, [page(trigger: 3, list: cmds {   # nada mas llegar, una vez (MGS1): en el codec, solo
    wait 30                                                                      #   ruido; una voz que no conoce
    script 'MGCodec.call(:noise, "140.48")'
    say "Voz: ¡Cuidado, Snake! Por ahí hay Voltorb enterrados. ¡Usa el detector de minas!"
    say "Snake: ¿Quién eres?"
    say "Voz: Llámame Garganta Profunda."
    say "Snake: ¿Garganta Profunda? ¿El del escándalo Watergate?"
    say "Voz: Olvídate de eso."
    say "Snake: No usas transmisión a ráfagas. ¿Estás cerca?"
    say "Voz: Más adelante hay un tanque esperando para tenderte una emboscada."
    say "Snake: Pero ¿quién eres?"
    say "Voz: Un admirador tuyo."
    script "MGCodec.close"
    self_switch "A", true
  }), page(self_sw: "A")])
  [[8, 52], [12, 50], [15, 47], [21, 51], [25, 49], [19, 44], [23, 39], [8, 38], [16, 42], [27, 52]].each_with_index do |(x, y), i|
    ev[20 + i] = buried_voltorb(20 + i, x, y)                    # el campo de minas, entre las rocas
  end
  ev[30] = buried_item(30, 11, 53, ":SUPERPOTION")
  ev[31] = buried_item(31, 20, 48, ":CHAFFGRENADE")
  ev[32] = buried_item(32, 7, 44, ":SUPERPOTION")
  ev[33] = item_ball(33, 23, 9, ":SUPERPOTION")                  # junto al deposito (MGS1: racion y chaff)
  ev[34] = item_ball(34, 28, 13, ":CHAFFGRENADE", 2)
  ev
end
