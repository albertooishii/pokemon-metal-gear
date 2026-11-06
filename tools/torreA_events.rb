# Eventos de la Torre de comunicaciones A (MGS1, cap. 18 "Ascension"): la planta baja (mapa 101), los pisos 1-5 (mapa 102, los cinco en
# un mapa: MGRoomMask, salas.rb, deja en negro lo que no es el piso de Snake) y el tejado (mapa 103). Las casillas salen de
# work/blocks/torrea_*_points.json (python3 tools/blocks/torreA_blocks.py).
#   - Se llega del Pasillo subterraneo por su puerta 6 (pasillo_events.rb) y se sale pulsando abajo desde el felpudo.
#   - El pasillo de arriba (el de la sala de la municion), con la caja de la Cuerda de escalada, lleva a la puerta de nivel 6 (MGS1: "otra
#     puerta mas de nivel 6"), que baja a la base de la torre. Alli, la camara del muro le ve al salir: la alarma (roja hasta el tejado, con
#     los guardias sabiendo siempre donde esta), dos soldados que bajan por la escalera que hay que subir y, en cada escalera que
#     sube, otros: uno detras de el y, el otro por la salida del piso (combate doble si le pillan juntos: combate_doble.rb;
#     MGChase, torre.rb).
#   - En los rincones de cada piso, objetos (FLOOR_ITEMS): buscarlos con la alarma encima es lo que hace que le pillen.
#   - Las escaleras se pisan para cambiar de piso, como en Pokemon (la que sube, a la llegada junto a la que baja del de encima, y al
#     reves); la escalerilla del piso 5, al tejado por su escotilla.
#   - La puerta helada del piso 3 (la de la pasarela entre las torres, en la pared de arriba): no se abre ni con la tarjeta; la llamada de Otacon (guion).
require_relative "evlib"
require_relative "hangar_events"          # item_ball, card_door
require_relative "dock_events"            # guard, camera
require_relative "cueva_events"           # PASILLO
require "json"
TORRE_BASE, TORRE_PISOS, TORRE_TEJADO, FACHADA = 101, 102, 103, 104
SW_TA_DOOR6 = 211                                                # la puerta de nivel 6 de la base, abierta
SW_TAT_DOWN = 215                                                # el puente y la antena, destrozados (el Hind sigue ahi)
SW_TA_ICE, SW_TAF_HIND, SW_TA_ICE_OPEN = 216, 217, 218           # la puerta helada, sin el hielo (C4); el Hind, en la pasarela; la puerta, abierta
SW_TAT_SPARE = 219                                               # la otra cuerda, en el tejado (si llega sin la de la base)
SW_TA_ALARM = 212                                                # la alarma de la torre: la camara de la base le ha visto (MGS1: al coger la
                                                                 #   cuerda); roja hasta el tejado (MGChase, torre.rb)
CHASE = { 0 => %w[Rho Chi], 1 => %w[Theta Beta], 2 => %w[Iota Mu], 3 => %w[Nu Epsilon], 4 => %w[Xi Pi], 5 => %w[Tau Phi] }   # los de la alarma (MGChase): los de
                                                                 #   la planta baja (0), que bajan por la escalera, y los que suben detras de Snake
                                                                 #   al llegar a cada piso: dos a la vez, con un Pokemon cada uno (si se juntan, combate doble)
FLOOR_ITEMS = { 1 => [[11, 3, ":PARALYZEHEAL", 2], [19, 16, ":HYPERPOTION", 1]],     # objetos de cada piso (x, y en el piso, objeto, cantidad), en
                2 => [[8, 3, ":STUNGRENADE", 2], [19, 16, ":ELIXIR", 1]],              #   rincones que no cortan el paso y lejos del camino de escalera
                3 => [[10, 10, ":TM73", 1], [13, 3, ":FULLHEAL", 1]],                   #   a escalera (docs/objetos.md); sin Poke Ball: aqui no hay zona de
                4 => [[12, 3, ":THUNDERSTONE", 1], [1, 16, ":REVIVE", 1]],            #   captura. La Municion, la de los pisos de MGS1
                5 => [[12, 3, ":TM24", 1], [8, 3, ":MAXPOTION", 1]] }
TAB = JSON.parse(File.read("work/blocks/torrea_base_points.json"))
TAP = JSON.parse(File.read("work/blocks/torrea_pisos_points.json"))
TAT = JSON.parse(File.read("work/blocks/torrea_tejado_points.json"))
TAF = JSON.parse(File.read("work/blocks/fachada_points.json"))
PASILLO_DOOR6 = JSON.parse(File.read("work/blocks/pasillo_points.json"))["door6"]   # la puerta 6 del Pasillo (x, pie)
ICE_EV = 38                                                      # la puerta helada

SOLDIERS_F = [["Upsilon", 5, 25], ["Psi", 6, 24], ["Eta", 7, 25]]  # los de la pasarela: nombre, x, fila desde el pie del muro
# La puerta helada, por cada lado (nivel 6): la hoja, con hielo (iced: lo que pasa al tocarla) y su lector; sin el hielo, una puerta de nivel 6
# como las demas, que se queda abierta y por la que se pasa al otro lado (to)
def ice_door(ev, id, reader, x, y, iced, to)
  use = cmds {
    if_else("pbMGKeycardLevel >= 6", proc { se "Door enter"; move(id, OPEN_LEAF); switch SW_TA_ICE_OPEN, true },
            proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel 6." })
  }
  ev[id] = event(id, "Puerta", x, y, [page(graphic: "door_b1_ice", dir: 2, list: iced), page(graphic: "door_b1", dir: 2, switch: SW_TA_ICE, list: use),
                                      page(graphic: "door_b1", dir: 8, switch: SW_TA_ICE_OPEN, through: true, trigger: 1, list: cmds { transfer(*to) })])
  ev[reader] = event(reader, "Puerta", x + 1, y, [page(list: iced), page(switch: SW_TA_ICE, list: use), page(switch: SW_TA_ICE_OPEN)])
end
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
  card_door(ev, 3, *TAB["door6"], 6, SW_TA_DOOR6, 4)              # la puerta de nivel 6 (del pasillo de arriba a la base)
  CHASE[0].each_with_index { |n, i| ev[40 + i] = guard(40 + i, TAB["up"][i * 2][0], TAB["up"][0][1], n, 2, nil, wake: "D", tag: "Perseguidor(0)") }   # (bajan por la escalera que hay que subir)
  TAB["up"].each_with_index { |(x, y), i| ev[5 + i] = stairs_to(5 + i, "Escalera", x, y, TORRE_PISOS, TAP["1"]["from_down"], 1) }
  rx, ry = TAB["rope"]                                           # la caja de la cuerda (MGS1: "una caja le llama la atencion por encima
  ev[20] = chest(20, rx + 1, ry, TORRE_BASE, ":CLIMBROPE", "chest_rope")   #   de las demas"), en el pasillo de arriba, de camino a la puerta
  ev[21] = chest_side(21, rx, ry, TORRE_BASE, 20)
  ev[10] = item_ball(10, 1, 16, ":POKEBALL", 2)                  # municion (MGS1: "despues de recoger algo de municion"), en la base, en su rincon
  ev[11] = item_ball(11, 16, 3, ":SUPERPOTION")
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
  ix, iy = TAP["3"]["ice_door"]                                   # la puerta helada, en la pared de arriba
  frozen = cmds {
    if_else("$game_self_switches[[#{TORRE_PISOS}, #{ICE_EV}, 'A']]", proc {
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
      script "$game_self_switches[[#{TORRE_PISOS}, #{ICE_EV}, 'A']] = true"
    })
  }
  fx, fy = TAF["door"]
  ice_door(ev, ICE_EV, ICE_EV + 1, ix, iy, frozen, [FACHADA, fx, fy + 1, 2])
  hx, hy = TAT["hatch"]; lx, ly = TAP["5"]["ladder"][0]           # la escalerilla del piso 5 (contra la pared): se sube pulsando arriba;
  ev[55] = event(55, "Escalerilla", lx, ly - 1, [page(trigger: 1, list: climb(TORRE_TEJADO, [hx, hy], 1, 1))])   #   por la escotilla
  ev
end

# El tejado (MGS1, cap. 18): se llega por la escotilla. Yendo hacia el puente, los misiles del Hind lo destrozan, con la antena; sale el
# Hind, Liquid le corta el paso y le dispara mientras corre a la cornisa. Desde ahi, el Hind sigue disparando a donde este (MGRoof, torre.rb)
# y se baja haciendo rapel desde la barandilla del norte, a la derecha de la caja, con la Cuerda de escalada (si no cogio la de la base, hay otra aqui, junto a
# la caseta, que aparece entonces: MGS1, "Tiene que haber una cuerda por aqui cerca")
def torrea_tejado_events
  ev = {}
  lx, ly = TAP["5"]["ladder"][0]
  hx, hy = TAT["hatch"]                                           # la escotilla: se baja pisandola (llega por la escalerilla, a su pie)
  ev[1] = event(1, "Escotilla", hx, hy, [page(trigger: 1, list: climb(TORRE_PISOS, [lx, ly - 2], 0, 2))])
  ledge = TAT["ledge"]; sx, sy = TAT["rope"]
  ev[2] = zone_call(2, "Los misiles", "$game_player.y <= #{TAT["north"] + 2} && $game_player.x.between?(5, 11)", cmds {   # (yendo hacia el puente)
    script "MGCam.look(10, 4)"                                    # (el puente y la antena, a la vista)
    wait 16
    script "MGRoof.attack"
    wait 24
    say "Snake: ¡Mierda!"
    script "pbBGSPlay('MGS hind rotor', 70)"
    wait 50
    script "MGRoof.hind_arrives(6, -12)"                          # (viene por detras de la torre, volando mas alto que el tejado)
    say "Voz: ¡Snaaaaake!"
    script "MGRoof.cockpit_on"                                    # (el pequeno zoom: Liquid en la cabina)
    say "Liquid: ¡Siento no poder dejarte pasar de aquí!"
    say "Liquid: ¡No llegarás más lejos! ¡Muere!"
    script "MGRoof.cockpit_off"
    script "MGRoof.run_to_ledge(#{ledge.join(", ")})"
    wait 20
    whisper "Snake", "Esto es demasiado alto."
    whisper "Snake", "Si tuviese una cuerda."
    if_else("$bag.has?(:CLIMBROPE)", proc { whisper "Snake", "Debería utilizar la cuerda que tengo..." },
            proc { whisper "Snake", "Tiene que haber una cuerda por aquí cerca."; switch SW_TAT_SPARE, true })
    say "Liquid: ¿Qué es lo que vas a hacer? ¿Enfrentarte a un Hind con las manos? ¡Eres mío, Snake!"
    whisper "Snake", "Si me quedo, será el final."
    script "MGCam.back(0.8)"
    self_switch "A", true
  })
  ev[3] = chest(3, sx + 1, sy, TORRE_TEJADO, ":CLIMBROPE", "chest_rope", switch: SW_TAT_SPARE)
  ev[4] = chest_side(4, sx, sy, TORRE_TEJADO, 3, switch: SW_TAT_SPARE)
  ev[5] = event(5, "GAME OVER", 0, 0, [page, page(self_sw: "A", trigger: 3, list: cmds { self_switch "A", false; script "pbStartOver(true)" })])   # (el Hind ha acabado con el)
  TAT["rails"].each_with_index do |(x, y), i|                                        # la barandilla del norte, a la derecha de la caja: aqui se ata la cuerda
    ev[30 + i] = event(30 + i, "Barandilla", x, y, [page, page(switch: SW_TAT_DOWN, list: cmds {
      if_else("$bag.has?(:CLIMBROPE)", proc {
        script 'MGCodec.call(:campbell, "140.85")'                 # (MGS1: su llamada; aqui, con los botones)
        say "Campbell: Así se hace rápel."
        say "Campbell: Pulse el botón A para separarse del muro. Mientras está alejado del muro, pulse abajo en la cruceta para descender."
        say "Campbell: Si salta mientras pulsa derecha o izquierda en la cruceta, puede realizar un gran salto en esa dirección."
        say "Campbell: Pegado al muro, con la cruceta avanzará despacio de lado."
        say "Campbell: Si calcula bien el ritmo, debería ser capaz de evitar los disparos del Hind mientras desciende en rápel."
        say "Campbell: ¡Si alguien puede hacerlo, es usted, Snake!"
        script "MGCodec.close"
        se "MGS item equip"
        script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 16)"; wait 18
        script "$game_player.transparent = true"
        c(201, [0, FACHADA, 19 - x, 2, 2, 1])                      # (por fuera, la camara mira al reves: lo de la derecha, a la izquierda)
        script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 16)"
      }, proc { whisper "Snake", "Si tuviese una cuerda..." })
    })])
  end
  (ledge[0] - 1..ledge[0] + 1).each_with_index do |x, i|                             # el borde de la cornisa
    ev[9 + i] = event(9 + i, "Cornisa", x, ledge[1] - 1, [page(list: cmds { whisper "Snake", "Aquí no hay dónde atarla." })])
  end
  ev[20] = event(20, "Hind D", 14, 7, [page, page(graphic: "hind", dir: 2, through: true, step_anime: true, dir_fix: true, speed: 4, on_top: true, switch: SW_TAT_DOWN)])
  ev[21] = event(21, "Morro", 14, 7, [page])                      # (sin dibujo: de ahi salen las rafagas)
  ev
end

# La fachada y la pasarela (MGS1, cap. 19; tools/blocks/fachada_blocks.py): el rapel (MGRappel, rapel.rb), desde donde ata la cuerda hasta el balcon;
# delante, la puerta helada: el C4 le quita el hielo y queda una puerta normal; al pisar la pasarela, los tres soldados pesados del otro lado (MGS1: "solo de lejos":
# combate sin que se muevan de alli) y, a medio camino, vuelve el Hind y dispara a los talones hasta la Torre B
def fachada_events
  ev = {}
  foot = TAF["foot"]; things = TAF["items"].each_with_index.map { |(x, y, it, n), i| [80 + i, x, y, it, n] }
  ev[1] = event(1, "Rápel", 0, 0, [page(trigger: 3, list: cmds {
    script "MGRappel.run($game_player.x, 3, #{foot}, #{TAF["vents"].inspect}, #{things.map { |id, x, y, it, n| "[#{id}, #{x}, #{y}, #{it}, #{n}]" }.join(", ").then { |t| "[#{t}]" }})"
    if_script("MGRappel.landed?") { self_switch "A", true }
  }), page(self_sw: "A")])
  ev[5] = event(5, "GAME OVER", 0, 0, [page, page(self_sw: "A", trigger: 3, list: cmds { self_switch "A", false; script "pbStartOver(true)" })])   # (el Hind ha acabado con el)
  things.each { |id, x, y, *| ev[id] = event(id, "Objeto del muro", x, y, [page(graphic: "Object ball", dir: 2, through: true), page(self_sw: "A")]) }
  dx, dy = TAF["door"]
  ix, iy = TAP["3"]["ice_door"]
  ice_door(ev, 2, 4, dx, dy, cmds { script "MGC4.blast([2], ice: #{SW_TA_ICE})" }, [TORRE_PISOS, ix, iy + 1, 2])
  ev[3] = item_ball(3, 18, foot + 3, ":C4")                       # (MGS1: un C4 en el balcon, por si no le queda)
  SOLDIERS_F.each_with_index do |(n, x, y), i|
    ev[10 + i] = event(10 + i, "Soldado", x, foot + y, [page(graphic: "trainer_GENOMESOLDIER_pesado", dir: 8), page(self_sw: "A")])
  end
  ids = (0...SOLDIERS_F.size).map { |i| 10 + i }
  ev[6] = zone_call(6, "Los soldados de la pasarela", "$game_player.y >= #{foot + 7}", cmds {
    script "MGCam.look(6, #{foot + 21})"
    say "Soldado: ¡Ahí está! ¡Fuego!"
    script "MGGenome.battle = \"pesado\""
    SOLDIERS_F.each_with_index do |(n, *), i|
      if_script("TrainerBattle.start(:GENOMESOLDIER, \"#{n}\")") { script "MGScene.down(#{10 + i}, \"genome_down_pesado\")" }
    end
    script "MGGenome.battle = nil"
    wait 20
    script "MGCam.back(1.0)"
    self_switch "A", true
  })
  ev[7] = zone_call(7, "El Hind en la pasarela", "$game_player.y >= #{foot + 14}", cmds {
    script "pbBGSPlay('MGS hind rotor', 70)"
    wait 30
    script "MGRoof.hind_arrives(12, 0)"
    self_switch "A", true
  })
  ev[20] = event(20, "Hind D", 12, foot + 17, [page, page(graphic: "hind", dir: 2, through: true, step_anime: true, dir_fix: true, speed: 4, on_top: true, switch: SW_TAF_HIND)])
  ev[21] = event(21, "Morro", 12, foot + 17, [page])               # (sin dibujo: de ahi salen las rafagas)
  TAF["exit"].each_with_index { |(x, y), i| ev[8 + i] = event(8 + i, "Salida", x, y + 1, [page(list: cmds { say "(La Torre B, en la siguiente tanda.)" })]) }
  ev
end
