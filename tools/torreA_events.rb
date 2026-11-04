# Eventos de la Torre de comunicaciones A (MGS1, cap. 18 "Ascension"): la planta baja (mapa 101), los pisos 1-5 (mapa 102, los cinco en
# un mapa: MGRoomMask, salas.rb, deja en negro lo que no es el piso de Snake) y el tejado (mapa 103). Las casillas salen de
# work/blocks/torrea_*_points.json (python3 tools/blocks/torreA_blocks.py).
#   - Se llega del Pasillo subterraneo por su puerta 6 (pasillo_events.rb) y se sale pulsando abajo desde el felpudo.
#   - La puerta de nivel 6 de la sala de la municion (MGS1: "otra puerta mas de nivel 6") baja a la base de la torre; en ella, la
#     caja de la Cuerda de escalada.
#   - Las escaleras se pisan para cambiar de piso, como en Pokemon (la que sube, a la llegada junto a la que baja del de encima, y al
#     reves); la escalerilla del piso 5, al tejado por su escotilla.
#   - La puerta helada del piso 3 (la de la pasarela entre las torres): no se abre ni con la tarjeta; la llamada de Otacon (guion).
require_relative "evlib"
require_relative "hangar_events"          # item_ball, card_door
require_relative "dock_events"            # guard, camera
require_relative "cueva_events"           # PASILLO
require "json"
TORRE_BASE, TORRE_PISOS, TORRE_TEJADO = 101, 102, 103
SW_TA_DOOR6 = 211                                                # la puerta de nivel 6 de la base, abierta
SW_TA_ALARM = 212                                                # la alarma de la cuerda (MGS1: la camara le ve al cogerla): soldados en la
                                                                 #   base (por el pasillo) y esperando en los pisos 2, 4 y 5
BASE_GUARDS = [[40, 18, 16, "Theta"], [41, 19, 15, "Iota"], [42, 18, 14, "Mu"]]   # (los que entran por el pasillo: id, x, y, nombre)
CHASERS = [[60, "Nu"], [61, "Xi"], [62, "Pi"]]                   # los que suben detras de Snake por la escalera (MGChase, torre.rb)
TAB = JSON.parse(File.read("work/blocks/torrea_base_points.json"))
TAP = JSON.parse(File.read("work/blocks/torrea_pisos_points.json"))
TAT = JSON.parse(File.read("work/blocks/torrea_tejado_points.json"))
PASILLO_DOOR6 = JSON.parse(File.read("work/blocks/pasillo_points.json"))["door6"]   # la puerta 6 del Pasillo (x, pie)
ICE_EV = [38, 39]                                                # la puerta helada (sus dos casillas)

def stairs_to(id, name, x, y, map, to, _dir = 2)                 # escalera (de frente): al pisarla, Snake sube (o baja) por ella unos
  event(id, name, x, y, [page(trigger: 1, list: cmds {           #   pasos mientras se funde a negro; llega dentro de la del otro piso y
    move_nowait(-1, [:through_on, :up, :up, :up])               #   baja por ella hasta quedar delante (to), mirando abajo
    wait 8; se "Door exit"
    script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 12)"; wait_moves; wait 4
    c(201, [0, map, to[0], to[1] - 2, 2, 1])
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 12)"
    move(-1, [:down, :down, :through_off])
    script "MGChase.arrive(#{to[0]}, #{to[1] - 1})"              # (en plena alerta, uno sube detras: torre.rb)
  })])
end
def climb(map, at, up, down)                                     # escalerilla: Snake sube (up) pasos por ella mientras se funde a negro y
  cmds {                                                         #   aparece en at (dentro de la del otro lado) y baja down pasos
    move(-1, [:through_on] + [:up] * up) if up > 0
    se "Door exit"; script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 10)"; wait 12
    c(201, [0, map, at[0], at[1], 2, 1])
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 10)"
    move(-1, [:through_on] + [:down] * down + [:through_off])
  }
end
def arrive_dir(_side) = 2                                       # (se llega delante de la escalera, mirando abajo)

def torrea_base_events
  ev = {}
  dx, dy = PASILLO_DOOR6
  TAB["entry"].each_with_index do |(x, y), i|                     # salida como en Pokemon: pulsando abajo desde el felpudo, a la puerta 6
    ev[1 + i] = event(1 + i, "Salida", x, y + 1, [page(trigger: 1, list: cmds { door_exit PASILLO, dx, dy + 1, 2 })])
  end
  card_door(ev, 3, *TAB["door6"], 6, SW_TA_DOOR6, 4)              # la puerta de nivel 6 (de la sala de la municion a la base)
  TAB["up"].each_with_index { |(x, y), i| ev[5 + i] = stairs_to(5 + i, "Escalera", x, y, TORRE_PISOS, TAP["1"]["from_down"], arrive_dir("l")) }
  ev[10] = item_ball(10, 17, 5, ":POKEBALL", 2)                  # municion (MGS1: "despues de recoger algo de municion"), en su sala
  ev[11] = item_ball(11, 16, 3, ":SUPERPOTION")
  rx, ry = TAB["rope"]                                           # la caja de la cuerda (MGS1: "una caja le llama la atencion por encima
  alarm = proc {                                                 #   de las demas"), contra la pared izquierda (dos casillas); al cogerla,
    se "MGS alert"                                               #   la camara le ve: alarma, y entran los soldados por el pasillo
    switch SW_TA_ALARM, true
    script "$game_map.refresh; MGAlert.alert!; #{BASE_GUARDS.map(&:first).inspect}.each { |i| $game_map.events[i].mg_guard_alert }"
  }
  ev[20] = chest(20, rx + 1, ry, TORRE_BASE, ":CLIMBROPE", "chest_rope", after: alarm)
  ev[21] = chest_side(21, rx, ry, TORRE_BASE, 20)
  ev[22] = camera(22, *TAB["camera"], 6, side: "este")          # la camara, en la pared izquierda, mirando a la base (y a la caja)
  BASE_GUARDS.each { |id, x, y, n| ev[id] = guard(id, x, y, n, 8, nil, switch: SW_TA_ALARM) }
  ev
end

def torrea_pisos_events
  ev = {}
  sides = { 1 => %w[l r], 2 => %w[r l], 3 => %w[l r], 4 => %w[r l], 5 => ["l", nil] }   # (como tools/blocks/torreA_blocks.py STAIRS)
  sides.each do |k, (dn, up)|
    pt = TAP[k.to_s]
    if up
      nxt = TAP[(k + 1).to_s]
      pt["up"].each_with_index { |(x, y), i| ev[k * 10 + 5 + i] = stairs_to(k * 10 + 5 + i, "Escalera", x, y, TORRE_PISOS, nxt["from_down"], arrive_dir(sides[k + 1][0])) }
    end
    to_map, to, dir = k == 1 ? [TORRE_BASE, TAB["from_up"], 2] : [TORRE_PISOS, TAP[(k - 1).to_s]["from_up"], arrive_dir(sides[k - 1][1])]
    pt["down"].each_with_index { |(x, y), i| ev[k * 10 + 2 + i] = stairs_to(k * 10 + 2 + i, "Escalera", x, y, to_map, to, dir) }
  end
  { 2 => "Rho", 4 => "Tau", 5 => "Phi" }.each_with_index do |(k, n), i|   # los que esperan en los pisos 2, 4 y 5 (con la alarma): de ronda
    ox, oy = TAP[k.to_s]["origin"]                               #   por la fila de abajo
    ev[70 + i] = guard(70 + i, ox + 2 + i * 2, oy + 16, n, 6, [:right] * 12 + look_after(:right) + [:left] * 12 + look_after(:left), switch: SW_TA_ALARM)
  end
  CHASERS.each_with_index { |(id, n), i| ev[id] = guard(id, 21, 2 + i * 2, n, 2, nil, wake: "D", tag: "Perseguidor") }   # (escondidos en lo
  #                                                                 oscuro, entre los pisos, hasta que suben detras de Snake)
  ix, iy = TAP["3"]["ice_door"]                                   # la puerta helada: la hoja (cerrada) y la casilla de arriba del hueco
  frozen = cmds {
    if_else("$game_self_switches[[#{TORRE_PISOS}, #{ICE_EV[0]}, 'A']]", proc {
      se "MGS doorbuzz"; say "La puerta está helada. No se abre ni con la tarjeta."
    }, proc {
      se "MGS doorbuzz"
      whisper "Snake", "...No se abre."
      script 'MGCodec.call(:otacon, "141.12")'
      say "Otacon: Snake, esa es la puerta de la pasarela."
      say "Snake: No se abre ni con la tarjeta."
      say "Otacon: ¿Eh? Ah, claro. Lo había olvidado..."
      say "Snake: ¿Es que sabes algo, Otacon?"
      say "Otacon: Esa puerta a veces se hiela, por el frío tan intenso que hace fuera."
      say "Snake: La próxima vez avísame antes. ¿Qué hago?"
      say "Otacon: Desde dentro es imposible abrirla. Ellos siempre usan C4 o algo así desde fuera..."
      say "Snake: ¿Desde fuera? ¿Y desde dentro no se puede?"
      say "Otacon: Lo siento, es imposible. Pero tranquilo, conseguirás salir. Hay dos pasarelas entre la torre A y la torre B, y la otra está en el tejado. Tendrás que usar la del tejado."
      script "MGCodec.close"
      script "$game_self_switches[[#{TORRE_PISOS}, #{ICE_EV[0]}, 'A']] = true"
    })
  }
  ev[ICE_EV[0]] = event(ICE_EV[0], "Puerta", ix, iy + 1, [page(graphic: "door_side_ice", dir: 2, list: frozen)])
  ev[ICE_EV[1]] = event(ICE_EV[1], "Puerta", ix, iy, [page(graphic: "door_block", dir: 2, list: frozen)])
  hx, hy = TAT["hatch"]; lx, ly = TAP["5"]["ladder"][0]           # la escalerilla del piso 5 (contra la pared): se sube pulsando arriba;
  ev[55] = event(55, "Escalerilla", lx, ly - 1, [page(trigger: 1, list: climb(TORRE_TEJADO, [hx, hy], 1, 1))])   #   por la escotilla
  ev
end

def torrea_tejado_events
  ev = {}
  lx, ly = TAP["5"]["ladder"][0]
  hx, hy = TAT["hatch"]                                           # la escotilla: se baja pisandola (llega por la escalerilla, a su pie)
  ev[1] = event(1, "Escotilla", hx, hy, [page(trigger: 1, list: climb(TORRE_PISOS, [lx, ly - 2], 0, 2))])
  ev
end
