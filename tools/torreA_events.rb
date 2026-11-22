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
#     reves); la escalerilla del piso 5 acaba en la caseta del tejado, y su puerta de nivel 6 da al tejado.
#   - La puerta helada del piso 3 (la de la pasarela entre las torres, en la pared de arriba): no se abre ni con la tarjeta; la llamada de Otacon (guion).
require_relative "evlib"
require_relative "hangar_events"          # item_ball, card_door
require_relative "dock_events"            # guard, camera
require_relative "cueva_events"           # PASILLO
require "json"
TORRE_BASE, TORRE_PISOS, TORRE_TEJADO, FACHADA = 101, 102, 103, 104
TORRE_B, TORRE_B_PISOS = 105, 106                                 # la Torre B: la planta de la pasarela y los pisos (torreB_events.rb)
SW_TA_DOOR6 = 211                                                # la puerta de nivel 6 de la base, abierta
SW_TAT_DOWN = 215                                                # el puente y la antena, destrozados (el Hind sigue ahi)
SW_TA_ICE, SW_TAF_HIND = 216, 217                                # la puerta helada, sin el hielo (C4); el Hind, en la pasarela
SW_TA_RAPPEL = 220                                               # el rapel, hecho (MGRappel::SW_DONE): Liquid sale como visto en la ficha
SW_HIND_B, SW_HIND_DONE = 226, 227                               # el Hind de Liquid en la azotea de la B; derribado (MGHind, hind.rb: la azotea, quemada)
SW_TA_ALARM = 212                                                # la alarma de la torre: la camara de la base le ha visto (MGS1: al coger la
                                                                 #   cuerda); roja hasta el tejado (MGChase, torre.rb)
CHASE = { 0 => %w[Rho Chi], 1 => %w[Theta Beta], 2 => %w[Iota Mu], 3 => %w[Nu Epsilon], 4 => %w[Xi Pi], 5 => %w[Tau Phi] }   # los de la alarma (MGChase): los de
                                                                 #   la planta baja (0), que bajan por la escalera, y los que suben detras de Snake
                                                                 #   al llegar a cada piso: dos a la vez, con un Pokemon cada uno (si se juntan, combate doble)
FLOOR_ITEMS = { 1 => [[11, 3, ":PARALYZEHEAL", 2], [19, 16, ":HYPERPOTION", 1]],     # objetos de cada piso (x, y en el piso, objeto, cantidad), en
                2 => [[8, 3, ":STUNGRENADE", 2], [19, 16, ":ELIXIR", 1]],              #   rincones que no cortan el paso y lejos del camino de escalera
                3 => [[10, 10, ":TM73", 1], [13, 3, ":FULLHEAL", 1]],                   #   a escalera (docs/objetos.md); sin Poke Ball: aqui no hay zona de
                4 => [[12, 3, ":THUNDERSTONE", 1], [1, 16, ":REVIVE", 1]],            #   captura. El Elixir, la municion de los pisos de MGS1
                5 => [[12, 3, ":TM24", 1], [8, 3, ":MAXPOTION", 1]] }
TAB = JSON.parse(File.read("work/blocks/torrea_base_points.json"))
TAP = JSON.parse(File.read("work/blocks/torrea_pisos_points.json"))
TAT = JSON.parse(File.read("work/blocks/torrea_tejado_points.json"))
TAH = JSON.parse(File.read("work/blocks/torrea_caseta_points.json"))
TAF = JSON.parse(File.read("work/blocks/fachada_points.json"))
TBP = JSON.parse(File.read("work/blocks/torreb_pasarela_points.json"))
TBF = JSON.parse(File.read("work/blocks/torreb_pisos_points.json"))
PASILLO_DOOR6 = JSON.parse(File.read("work/blocks/pasillo_points.json"))["door6"]   # la puerta 6 del Pasillo (x, pie)
ICE_EV = 38                                                      # la puerta helada

SOLDIERS_F = [["Upsilon", 5, 25], ["Psi", 7, 25]]               # los de la pasarela: nombre, x, fila desde el pie del muro
BRIDGE_X_F = 6                                                   # (la columna del medio de la pasarela de la fachada)
# La puerta helada, por cada lado (nivel 6): la hoja, con hielo (iced: lo que pasa al tocarla) y su lector; sin el hielo, una puerta de nivel 6
# como las demas, que se queda abierta y por la que se pasa al otro lado (to)
# puerta de nivel 6 que lleva a otro sitio (to) y se cruza como las demas: se abre, Snake pasa y se cierra (door_enter). Se usa desde ella o desde su lector, a su
# derecha (Snake se pone delante); step: hacia donde se cruza. Con iced, antes esta helada (lo que hace al usarla) y hay que quitarle el hielo (SW_TA_ICE)
def level6_door(ev, id, reader, x, y, to, step: :up, iced: nil, before: nil)   # (before: lo que pasa justo antes de cruzarla)
  buzz = proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel 6." }
  door = cmds { if_else("pbMGKeycardLevel >= 6", proc { instance_exec(&before) if before; door_enter(*to, animated: true, step: step) }, buzz) }
  card = cmds { if_else("pbMGKeycardLevel >= 6", proc { move(-1, [:left, :"turn_#{step}"]); instance_exec(&before) if before; door_enter(*to, animated: true, step: step, door: id) }, buzz) }
  ice = iced ? [[page(graphic: "door_b1_ice", dir: 2, list: iced)], [page(list: iced)]] : [[], []]
  thaw = iced ? SW_TA_ICE : nil
  ev[id] = event(id, "Puerta", x, y, ice[0] + [page(graphic: "door_b1", dir: 2, switch: thaw, list: door)])
  ev[reader] = event(reader, "Puerta", x + 1, y, ice[1] + [page(switch: thaw, list: card)])
end
def floor_exit(k) = (TAP[k.to_s]["up"]&.[](1) || TAP[k.to_s]["ladder"][0])   # por donde se sale de ese piso: su escalera que sube o la escalerilla
def stairs_to(id, name, x, y, map, to, chase = nil, switch: nil)   # escalera (de frente): al pisarla, Snake sube (o baja) por ella unos
  event(id, name, x, y, [page(trigger: 1, switch: switch, list: cmds {   #   pasos mientras se funde a negro; llega dentro de la del
                                                                #   otro piso y (switch: hasta que se encienda, no hace nada)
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
  ev[22] = camera(22, *TAB["camera"], 5, only: "derecha", alarm: SW_TA_ALARM, off_switch: SW_TA_ICE)   # la camara, en el muro, a la izquierda de la puerta: mira
  #                                                                 hacia ella (barre de frente a la derecha) y, al salir por ella, la alarma; tras el rapel,
  #                                                                 al volver por la puerta helada (SW_TA_ICE), apagada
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
  level6_door(ev, ICE_EV, ICE_EV + 1, ix, iy, [FACHADA, fx, fy + 1, 2], iced: frozen)
  hx, hy = TAH["hatch"]; lx, ly = TAP["5"]["ladder"][0]           # la escalerilla del piso 5 (contra la pared): se sube pulsando arriba y acaba
  ev[55] = event(55, "Escalerilla", lx, ly - 1, [page(trigger: 1, list: climb(TORRE_PISOS, [hx, hy], 1, 1))])   #   dentro de la caseta del tejado (MGS1),
  ev[56] = event(56, "Escotilla", hx, hy, [page(trigger: 1, list: climb(TORRE_PISOS, [lx, ly - 2], 0, 2))])       #   por su escotilla
  dx, dy = TAH["door"]; rx, ry = TAT["door"]
  level6_door(ev, 57, 58, dx, dy, [TORRE_TEJADO, rx, ry + 1, 2], step: :down)   # (la puerta de la caseta, de nivel 6)
  ev
end

# El tejado (MGS1, cap. 18): se llega por la puerta de la caseta. Al ir a cruzar el puente a la Torre B (en el mismo mapa), los misiles del Hind lo destrozan, con la antena,
# y Snake se aparta a tiempo; el Hind baja de detras de la Torre B, Liquid le corta el paso y Snake corre a la cornisa. Se baja haciendo rapel desde cualquier punto del borde de arriba, con la Cuerda de
# escalada (la de la planta baja: si no la cogio, tiene que volver a por ella). El Hind vuela sobre el tejado sin dispararle; lo hace al atar la cuerda: la mini
# escena de MGS1: Snake se tira y sus rafagas barren el tejado desde donde estaba (MGRoof, torre.rb). Campbell explica el rapel ya colgado (fachada_events)
def torrea_tejado_events
  ev = {}
  rx, ry = TAT["door"]; dx, dy = TAH["door"]                      # la puerta de la caseta, de nivel 6: dentro acaba la escalerilla del piso 5 (MGS1)
  ev[5] = item_ball(5, 2, TAT["north"] + 5, ":SUNSTONE")          # (detras de la caseta, pegada a la barandilla)
  ev[6] = item_ball(6, 14, TAT["north"] + 3, ":SHARPBEAK")
  ev[7] = item_ball(7, 16, TAT["north"] + 10, ":TM51")            # (en la esquina, junto a donde estaba la escotilla)
  level6_door(ev, 3, 4, rx, ry, [TORRE_PISOS, dx, dy - 3, 8])    # (dentro, por delante del muro: detras, no se le veria)
  ledge, north = TAT["ledge"], TAT["north"]; hind = [9, north - 5]   # (el Hind, centrado, mas alto que la antena: delante de la Torre B)
  ev[2] = zone_call(2, "Los misiles", "$game_player.y < #{north} && $game_player.x.between?(5, 7)", cmds {   # (al pisar el puente)
    script "MGCam.look(9, #{north - 4}, 0.8)"                     # (el puente y la antena, a la vista)
    script "MGRoof.attack"
    wait 24
    say "Snake: ¡Mierda!"
    script "pbBGSPlay('MGS hind rotor', 70)"
    wait 50
    script "MGCam.look(9, #{north - 7}, 1.2)"
    script "MGRoof.hind_arrives(0, -16)"                          # (baja de detras de la Torre B)
    say "Voz: ¡Snaaaaake!"
    script "MGRoof.cockpit_on"                                    # (el pequeno zoom: Liquid en la cabina)
    say "Liquid: ¡Siento no poder dejarte pasar de aquí!"
    say "Liquid: ¡No llegarás más lejos! ¡Muere!"
    script "MGRoof.cockpit_off"
    script "MGCam.look(9, #{north - 4}, 0.6)"
    script "MGDetour.walk($game_player, #{ledge.join(", ")}, 5); $game_player.turn_up"
    wait 20
    whisper "Snake", "Esto es demasiado alto."
    whisper "Snake", "Si tuviese una cuerda."
    if_script("$bag.has?(:CLIMBROPE)") { whisper "Snake", "Debería utilizar la cuerda que tengo..." }
    say "Liquid: ¿Qué es lo que vas a hacer? ¿Enfrentarte a un Hind con las manos? ¡Eres mío, Snake!"
    script "pbBGMPlay(MGRoof::MUSIC)"                             # (su tema, desde aqui: MGRoof.music)
    whisper "Snake", "Si me quedo, será el final."
    script "MGCam.back(0.8)"
    self_switch "A", true
  })
  TAT["rails"].each_with_index do |(x, y), i|                                        # el borde de arriba, entero: aqui se ata la cuerda
    ev[30 + i] = event(30 + i, "Barandilla", x, y, [page, page(switch: SW_TAT_DOWN, list: cmds {
      if_else("$bag.has?(:CLIMBROPE)", proc {
        se "MGS item equip"                                        # (ata la cuerda)
        wait 20
        script "MGRoof.jump_off"
        script "$game_self_switches[[#{FACHADA}, 1, 'A']] = false"  # (si ya bajo una vez y ha vuelto a subir, el rapel otra vez)
        c(201, [0, FACHADA, 19 - x, 2, 2, 1])                      # (por fuera, la camara mira al reves: lo de la derecha, a la izquierda)
        script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 16)"
      }, proc { whisper "Snake", "Si tuviese una cuerda..." })
    })])
  end
  ev[20] = event(20, "Hind D", *hind, [page, page(graphic: "hind", dir: 2, through: true, step_anime: true, dir_fix: true, speed: 4, on_top: true, switch: SW_TAT_DOWN),
                                       page(switch: SW_TA_RAPPEL)])   # (tras el rapel ya no esta: vuelve en la azotea de la B)
  ev[21] = event(21, "Morro", hind[0], hind[1] - 1, [page])       # (sin dibujo: a la altura de la cabina; de ahi salen los misiles)
  bx, by = TAT["door_b"]; hx, hy = TBF["hut"]["door"]             # la puerta de la caseta de la B (sin tarjeta): dentro, la escalerilla del +4
  ev[8] = event(8, "Puerta", bx, by, [page(graphic: "door_b1", dir: 2, list: cmds { door_enter(TORRE_B_PISOS, hx, hy - 3, 8, animated: true) })])
  hind_b_events(ev, bx, by)
  ev
end

# La azotea de la B (MGS1, cap. 19, "Soy tu sombra"): al salir de la caseta, tras dejar a Otacon con el ascensor, se oye el rotor; Snake va al
# medio y sube corriendo, entre la caseta y la maquina, hasta dos casillas de la barandilla de arriba, y el Hind sube de debajo, tapado por el
# edificio, hasta quedarse tras ella (MGHind.rise, hind.rb). Liquid habla en el mapa; en lo de "hermano", la cabina de cerca ("Yo soy tu
# sombra") y de vuelta a Snake, que saca a sus Pokemon (de izquierda a derecha, pegados a la barandilla), y al
# combate: 3 de tus Pokemon contra el Hind. Ganado: vuelven, Snake le apunta con el Stinger (la mira; con A, el golpe de gracia), el Hind arde,
# gira, dispara sin control a la azotea (lo quemado y la barandilla rota) y cae tras el edificio ("¡Venga, vuela!...");
# Snake se asoma a la barandilla, abajo la bola de fuego ("A eso se le llama una incineracion"), el equipo se cura y llama Otacon: el ascensor
# ya funciona. La azotea queda con las dos zonas de los misiles (MGTiles) y, en la del puente, la MT94 Vuelo que se le cayo. Si pierde, al
# continuar vuelve a la puerta de la caseta (MGRoof::B_ENTRANCE) y la escena empieza otra vez
def hind_b_events(ev, bx, by)
  col = 7                                                         # (la columna por la que sube Snake, entre la caseta y la maquina; el Hind, delante)
  snake = [col, 4]                                                # (dos casillas por debajo de la barandilla)
  mons = [[col - 2, 2], [col, 2], [col + 2, 2]]                   # (sus tres Pokemon, de izquierda a derecha, pegados a la barandilla)
  ev[61] = event(61, "Morro", col, 1, [page])                     # (sin dibujo: a la altura de la cabina del Hind, para el zoom)
  mons.each_index { |i| ev[64 + i] = event(64 + i, "Pokemon", 0, 0, [page(through: true)]) }
  ev[63] = item_ball(63, 6, 12, ":TM94", switch: SW_HIND_DONE)    # (entre lo quemado del misil izquierdo, donde daba el puente)
  out = mons.each_with_index.map { |(x, y), i| "(pk = $player.able_party[#{i}]) && (MGScene.send_out(#{64 + i}, MGScene.follower(pk), #{x}, #{y}, 8); pk.play_cry; pbWait(0.4))" }
  back = mons.each_index.map { |i| "MGScene.recall(#{64 + i}) if $game_map.events[#{64 + i}].character_name != ''" }
  ev[62] = zone_call(62, "Liquid", "$game_player.y < #{TAT["north"] - 10} && $game_switches[222] && !$game_switches[#{SW_HIND_DONE}]", cmds {   # (222: SW_TB_OTACON,
    script "$game_switches[#{SW_HIND_B}] = false; MGHind.dispose"                       #   torreB_events.rb; al volver de un GAME OVER, sin el Hind)
    script "pbBGMFade(1.0); pbBGSPlay('MGS hind rotor', 35)"      # (se oye, de abajo)
    script "MGDetour.walk($game_player, #{col}, 10, 4)"           # (al medio)
    script "MGDetour.walk($game_player, #{snake.join(", ")}, 5); $game_player.turn_up"   # (y sube corriendo hacia la barandilla)
    script "pbBGSPlay('MGS hind rotor', 80); MGCam.look(#{col}, -1, 1.0, free: true)"   # (lo de mas alla de la barandilla)
    script "MGHind.rise(#{col * 32 + 16})"                        # (sube de debajo, tapado por el edificio, hasta quedarse tras la barandilla)
    script "pbBGMPlay(MGRoof::MUSIC)"
    say "Liquid: ¿El Ekans salió por fin de su escondrijo? ¿Estás ya preparado... hermano?"
    say "Snake: ¿Y por qué me llamas hermano? ¿¡Quién demonios eres!?"
    script "MGRoof.cockpit_on(61)"                                # (la cabina de cerca: Liquid)
    say "Liquid: Yo soy tu sombra."
    script "MGRoof.cockpit_off; MGCam.back(0.6)"                  # (y de vuelta a Snake)
    say "Snake: ¿¡Qué!?"
    out.each { |o| script o }                                     # (saca a sus Pokemon)
    script "MGCam.look(#{col}, -1, 0.6, free: true)"           # (Snake, sus Pokemon y el Hind)
    say "Liquid: ¡Pregunta al padre que mataste! ¡Te enviaré al infierno junto a él!"
    if_script("MGHind.battle") {
      back.each { |b| script b }                                  # (vuelven a sus Poke Ball)
      script "MGHind.stinger"                                     # (Snake le apunta con la mira y, con A, el golpe de gracia)
      script "MGHind.crash_start"                                 # (arde y empieza a girar sin control)
      script "MGHind.rampage"                                     # (y dispara sin control a la azotea: lo quemado y la barandilla rota)
      wait 20
      say "Liquid: ¡Venga, vuela!..."
      say "Liquid: ¡Mierda! ¡Snaaaake!"
      script "MGHind.crash_fall"                                  # (cae tras el edificio)
      script "pbBGMFade(2.0); pbBGSFade(2.0)"
      wait 30
      script "MGDetour.walk($game_player, #{col}, 2, 4); $game_player.turn_up"   # (a la barandilla)
      wait 20
      script "MGHind.fireball"                                    # (abajo, en la base de la torre: Snake lo mira desde la barandilla)
      wait 70
      script "$game_player.turn_down"                             # (y se da la vuelta)
      wait 16
      say "Snake: Vete al infierno... Liquid."
      say "Snake: ...A eso se le llama una incineración."
      script "MGCam.back(0.8)"
      script "MGVial.boss_heal"
      script "$game_map.autoplay"
      wait 40
      script 'MGCodec.call(:otacon, "141.12")'                    # (MGS1, cap. 20)
      say "Otacon: Snake, el ascensor ya funciona."
      say "Snake: ¿Lo arreglaste?"
      say "Otacon: No, eso es lo más extraño. Se ha arreglado solo. Y ahora se dirige hacia ti."
      say "Snake: ¿Ah, sí? Muy bien."
      say "Otacon: La explosión de antes... ¿qué ha sido?"
      say "Snake: Ah... tuve que liquidar el helicóptero."
      say "Otacon: ¿Helicóptero? ¡Eso es increíble, Snake!"
      say "Snake: Escucha. Sólo quiero asegurarme bien. ¿Es este el camino que lleva adonde guardan Metal Gear?"
      say "Otacon: Sí. La entrada a la base subterránea de mantenimiento está en la parte de atrás del campo de nieve que hay delante."
      say "Snake: Ok. Busca un lugar seguro para esconderte un rato. Yo me voy bajo tierra."
      say "Otacon: Lo sé, lo sé. No tienes por qué decírmelo."
      say "Snake: Y déjame en paz un rato. No intentes convertirte en un héroe."
      say "Otacon: De acuerdo, llámame si me necesitas."
      script "MGCodec.close"
      self_switch "A", true
    }
  })
end

# La fachada y la pasarela (MGS1, cap. 19; tools/blocks/fachada_blocks.py): el rapel (MGRappel, rapel.rb), desde donde ata la cuerda hasta el balcon, con la
# explicacion de Campbell ya colgado (una vez: si cae, no la repite);
# delante, la puerta helada: el C4 le quita el hielo y queda una puerta normal; al pisar la pasarela, dos soldados pesados del otro lado vienen corriendo y hay combate
# doble (en MGS1 se quedan quietos al final, para el rifle de francotirador); la pasarela rodea la Torre B y, al llegar abajo, vuelve el Hind y le persigue,
# disparando a los talones, hasta la puerta de la Torre B
def fachada_events
  ev = {}
  foot = TAF["foot"]
  ev[1] = event(1, "Rápel", 0, 0, [page(trigger: 3, list: cmds {
    script "MGRappel.hang($game_player.x, 5, #{foot}, #{TAF["vents"].inspect}, #{TAF["rations"].inspect})"
    wait 30
    if_script("!$game_self_switches[[#{FACHADA}, 1, 'B']]") {
      self_switch "B", true
      script 'MGCodec.call(:campbell, "140.85")'                   # (MGS1: su llamada; aqui, con los botones)
      script "MGPause.say_lines(:campbell, MGPause::RAPPEL_CAMPBELL)"
      script "MGCodec.close"
    }
    script "MGRappel.run"
    if_script("MGRappel.landed?") { self_switch "A", true }
  }), page(self_sw: "A")])
  ev[5] = event(5, "GAME OVER", 0, 0, [page, page(self_sw: "A", trigger: 3, list: cmds {   # (el Hind ha acabado con el: al continuar, se ha ido y vuelve a
    self_switch "A", false                                                                     #   entrar cuando Snake baja otra vez)
    script "$game_switches[#{SW_TAF_HIND}] = false; $game_self_switches[[#{FACHADA}, 7, 'A']] = $game_self_switches[[#{FACHADA}, 7, 'B']] = false"
    script "pbStartOver(true)"
  })])
  dx, dy = TAF["door"]
  ix, iy = TAP["3"]["ice_door"]
  level6_door(ev, 2, 4, dx, dy, [TORRE_PISOS, ix, iy + 1, 2], iced: cmds { script "MGC4.blast([2], ice: #{SW_TA_ICE})" })
  SOLDIERS_F.each_with_index do |(n, x, y), i|
    ev[10 + i] = event(10 + i, "Soldado", x, foot + y, [page(graphic: "trainer_GENOMESOLDIER_pesado", dir: 8), page(self_sw: "A")])
  end
  (a, _, _), (b, _, _) = SOLDIERS_F
  ev[6] = zone_call(6, "Los soldados de la pasarela", "$game_player.y >= #{foot + 7}", cmds {   # (al pisar el puente: vienen corriendo los dos, a combate doble)
    script "$game_player.turn_down; MGCam.look(6, #{foot + 21}, 0.8)"
    script "MGScene.alert(10, 11)"
    wait 20
    say "Soldado: ¡Ahí está! ¡A por él!"
    script "e = $game_map.events[11]; e.through = true; MGDetour.run(e, e.x, $game_player.y + 2, 5)"   # (cada uno por su lado del puente: cabe vaya Snake por donde vaya)
    script "e = $game_map.events[10]; e.through = true; MGDetour.walk(e, e.x, $game_player.y + 2, 5, follow: true)"
    wait_moves
    script "MGCam.back(0.4); MGTags.foes = [10, 11].map { |i| $game_map.events[i] }; MGGenome.battle = \"pesado\"; setBattleRule('1v2') if !pbCanDoubleBattle?"
    if_else("TrainerBattle.start(:GENOMESOLDIER, \"#{a}\", :GENOMESOLDIER, \"#{b}\")", proc {
      script "MGGenome.battle = nil; MGScene.down(10, \"genome_down_pesado\"); MGScene.down(11, \"genome_down_pesado\")"
    }, proc { script "MGGenome.battle = nil"; self_switch "B", false; exit_event })   # (perdido: tras el GAME OVER, otra vez al pisar el puente)
    wait 30
    script "MGScene.vanish(10, 0.4); MGScene.vanish(11, 0.4)"
    script "$game_self_switches[[#{FACHADA}, 10, 'A']] = $game_self_switches[[#{FACHADA}, 11, 'A']] = true"
    self_switch "A", true
  })
  leg = TAF["leg"]                                                # al llegar abajo, el Hind entra por la izquierda, por debajo de la pasarela (mirando
  #                                                                 hacia ella; sin su sombra en el suelo: vuela sobre el vacio, hind_aire) y le
  hy = leg + 17                                                   # (el Hind: con el morro bajo la pasarela; el rotor, 7 filas por encima del evento)
  ev[7] = zone_call(7, "El Hind en la pasarela", "$game_player.y >= #{leg - 2}", cmds {   #   persigue por el tramo de abajo (MGRoof.chase, torre.rb)
    script "$game_player.straighten"
    script "pbBGMPlay(MGRoof::MUSIC); pbBGSPlay('MGS hind rotor', 70)"   # (su tema, mientras este: MGRoof.music)
    script "MGCam.look(#{BRIDGE_X_F + 3}, #{hy - 6}, 0.8)"
    script "MGRoof.hind_arrives(-16, 0)"
    wait 30
    script "MGCam.back(0.8)"
    self_switch "A", true
  })
  ev[20] = event(20, "Hind D", BRIDGE_X_F, hy, [page, page(graphic: "hind_aire", dir: 8, through: true, step_anime: true, dir_fix: true, speed: 4, on_top: true, switch: SW_TAF_HIND)])
  bx, by = TAF["door_b"]                                          # la puerta de la Torre B, de nivel 6 (al pie de su fachada, tras el descansillo); dentro,
  level6_door(ev, 8, 9, bx, by, [TORRE_B, *TBP["entry"][0], 8],   #   sin el viento ni el Hind (MGS1: "reina de nuevo el silencio")
              before: proc { script "$game_switches[#{SW_TAF_HIND}] = false; pbBGSFade(0.6)" })
  ev
end
