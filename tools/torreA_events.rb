# Eventos de la Torre de comunicaciones A (MGS1, cap. 18 "Ascension"): la planta baja (mapa 101), los pisos 1-5 (mapa 102, los cinco en
# un mapa: MGRoomMask, salas.rb, deja en negro lo que no es el piso de Snake) y el tejado (mapa 103). Las casillas salen de
# work/blocks/torrea_*_points.json (python3 tools/blocks/torreA_blocks.py).
#   - Se llega del Pasillo subterraneo por su puerta 6 (pasillo_events.rb) y se sale pulsando abajo desde el felpudo.
#   - El pasillo de arriba (el de la sala de la municion), con la caja de la Cuerda de escalada, lleva a la puerta de nivel 6 (MGS1: "otra
#     puerta mas de nivel 6"), que baja a la base de la torre. Alli, la camara del muro le ve al salir: la alarma (roja hasta el tejado, con
#     los guardias sabiendo siempre donde esta), dos soldados que llegan del pasillo de la entrada por esa puerta y, en cada escalera que
#     sube, otros: uno detras de el y, si son dos, el otro por la salida del piso (combate doble si le pillan juntos: combate_doble.rb;
#     MGChase, torre.rb).
#   - En los rincones de cada piso, objetos (FLOOR_ITEMS): buscarlos con la alarma encima es lo que hace que le pillen.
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
SW_TA_ALARM = 212                                                # la alarma de la torre: la camara de la base le ha visto (MGS1: al coger la
                                                                 #   cuerda); roja hasta el tejado (MGChase, torre.rb)
CHASE = { 0 => %w[Rho Chi], 1 => %w[Theta], 2 => %w[Iota Mu], 3 => %w[Nu], 4 => %w[Xi Pi], 5 => %w[Tau Phi] }   # los de la alarma (MGChase): los de
                                                                 #   la planta baja (0), del pasillo de la entrada, y los que suben detras de Snake
                                                                 #   al llegar a cada piso; uno, o dos a la vez (combate doble)
FLOOR_ITEMS = { 1 => [[11, 3, ":PARALYZEHEAL", 2], [19, 16, ":HYPERPOTION", 1]],     # objetos de cada piso (x, y en el piso, objeto, cantidad), en
                2 => [[8, 3, ":STUNGRENADE", 2], [19, 16, ":ELIXIR", 1]],              #   rincones que no cortan el paso y lejos del camino de escalera
                3 => [[10, 10, ":TM73", 1], [13, 3, ":FULLHEAL", 1]],                   #   a escalera (docs/objetos.md); sin Poke Ball: aqui no hay zona de
                4 => [[12, 3, ":THUNDERSTONE", 1], [1, 16, ":REVIVE", 1]],            #   captura. La Municion, la de los pisos de MGS1
                5 => [[12, 3, ":TM24", 1], [8, 3, ":MAXPOTION", 1]] }
TAB = JSON.parse(File.read("work/blocks/torrea_base_points.json"))
TAP = JSON.parse(File.read("work/blocks/torrea_pisos_points.json"))
TAT = JSON.parse(File.read("work/blocks/torrea_tejado_points.json"))
PASILLO_DOOR6 = JSON.parse(File.read("work/blocks/pasillo_points.json"))["door6"]   # la puerta 6 del Pasillo (x, pie)
ICE_EV = [38, 39]                                                # la puerta helada (sus dos casillas)

def floor_exit(k) = (TAP[k.to_s]["up"]&.[](1) || TAP[k.to_s]["ladder"][0])   # por donde se sale de ese piso: su escalera que sube o la escalerilla
def stairs_to(id, name, x, y, map, to, chase = nil)              # escalera (de frente): al pisarla, Snake sube (o baja) por ella unos
  event(id, name, x, y, [page(trigger: 1, list: cmds {           #   pasos mientras se funde a negro; llega dentro de la del otro piso y
    move_nowait(-1, [:through_on, :up, :up, :up])               #   baja por ella hasta quedar delante (to), mirando abajo
    wait 8; se "Door exit"
    script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 12)"; wait_moves; wait 4
    c(201, [0, map, to[0], to[1] - 2, 2, 1])
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 12)"
    move(-1, [:down, :down, :through_off])
    script "MGChase.arrive(#{to[0]}, #{to[1] - 1}, #{chase}, #{floor_exit(chase).join(", ")})" if chase   # (subiendo, en plena alerta, los de ese piso: torre.rb)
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

def torrea_base_events
  ev = {}
  dx, dy = PASILLO_DOOR6
  TAB["entry"].each_with_index do |(x, y), i|                     # salida como en Pokemon: pulsando abajo desde el felpudo, a la puerta 6
    ev[1 + i] = event(1 + i, "Salida", x, y + 1, [page(trigger: 1, list: cmds { door_exit PASILLO, dx, dy + 1, 2 })])
  end
  card_door(ev, 3, *TAB["door6"], 6, SW_TA_DOOR6, 4, closes: false)   # la puerta de nivel 6 (del pasillo de arriba a la base; se queda abierta:
  #                                                                 por ella llegan los de la alarma)
  CHASE[0].each_with_index { |n, i| ev[40 + i] = guard(40 + i, 18 + i, 7, n, 8, nil, wake: "D", tag: "Perseguidor(0)") }   # (en lo alto del pasillo de la entrada)
  TAB["up"].each_with_index { |(x, y), i| ev[5 + i] = stairs_to(5 + i, "Escalera", x, y, TORRE_PISOS, TAP["1"]["from_down"], 1) }
  ev[10] = item_ball(10, 1, 16, ":POKEBALL", 2)                  # municion (MGS1: "despues de recoger algo de municion"), en la base, en su rincon
  ev[11] = item_ball(11, 16, 3, ":SUPERPOTION")
  rx, ry = TAB["rope"]                                           # la caja de la cuerda (MGS1: "una caja le llama la atencion por encima
  ev[20] = chest(20, rx + 1, ry, TORRE_BASE, ":CLIMBROPE", "chest_rope")   #   de las demas"), en el pasillo de arriba, de camino a la puerta
  ev[21] = chest_side(21, rx, ry, TORRE_BASE, 20)
  ev[22] = camera(22, *TAB["camera"], 5, only: "derecha", alarm: SW_TA_ALARM)   # la camara, en el muro, a la izquierda de la puerta: mira
  #                                                                 hacia ella (barre de frente a la derecha) y, al salir por ella, la alarma
  ev
end

def torrea_pisos_events
  ev = {}
  (1..5).each do |k|
    pt = TAP[k.to_s]
    pt["up"]&.each_with_index { |(x, y), i| ev[k * 10 + 5 + i] = stairs_to(k * 10 + 5 + i, "Escalera", x, y, TORRE_PISOS, TAP[(k + 1).to_s]["from_down"], k + 1) }
    to_map, to = k == 1 ? [TORRE_BASE, TAB["from_up"]] : [TORRE_PISOS, TAP[(k - 1).to_s]["from_up"]]
    pt["down"].each_with_index { |(x, y), i| ev[k * 10 + 2 + i] = stairs_to(k * 10 + 2 + i, "Escalera", x, y, to_map, to) }
  end
  CHASE.reject { |k, _| k == 0 }.flat_map { |k, ns| ns.map { |n| [k, n] } }.each_with_index do |(k, n), i|   # (escondidos en lo oscuro, entre los pisos, hasta que
    ev[60 + i] = guard(60 + i, 21, 1 + i * 2, n, 2, nil, wake: "D", tag: "Perseguidor(#{k})")   #   suben detras de Snake)
  end
  FLOOR_ITEMS.flat_map { |k, items| items.map { |x, y, *it| [x + TAP[k.to_s]["origin"][0], y + TAP[k.to_s]["origin"][1], *it] } }.each_with_index do |(x, y, it, n), i|
    ev[70 + i] = item_ball(70 + i, x, y, it, n)
  end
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
