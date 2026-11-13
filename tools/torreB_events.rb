# Eventos de la Torre de comunicaciones B (MGS1, cap. 19 "Soy tu sombra"): la planta de la pasarela (mapa 105) y los pisos (mapa 106: los seis en
# un mapa, como los de la A, con la caseta de la azotea; MGRoomMask, salas.rb). Las casillas salen de work/blocks/torreb_*_points.json
# (python3 tools/blocks/torreB_blocks.py).
#   - Se llega de la pasarela de abajo (la de la fachada de la A, fachada_events) a la sala pequena, por abajo, y se sale pulsando abajo
#     desde el felpudo. En ella, el maletin del Stinger (y su broma: estamos en un juego de Pokemon) y unas Super Ball (los misiles de
#     MGS1); de ella se sale por su puerta lateral, de nivel 6 (MGS1).
#   - La escalera que sube esta tapada por unas cajas (MGS1: "El camino a la parte alta esta bloqueado... ¿Por que no va a ver que ocurre
#     ahi abajo?"): no estan cuando Otacon se queda a arreglar el ascensor (fuera de la vista: la escalera queda lejos del ascensor).
#   - El ascensor no funciona (MGS1: el pitido y la luz roja): hasta despues del Hind.
#   - Bajando, en el -2, la escalera esta destrozada ("Mierda..."). Al volver a la planta de la pasarela, Otacon se quita el camuflaje
#     optico delante del ascensor (su escena de MGS1) y se queda a arreglarlo; Snake sube a por el Hind.
#   - Arriba, el +4 con la carpa medica del descanso (dentro: catre, PC y un Vial extra; mapa 107) y la escalerilla a la caseta de la
#     azotea, que da al tejado de la B
#     (en el mapa del tejado de la A, el 103).
#   - En los pisos, sin soldados: salvajes que se ven por el mapa (encounters.txt, salvajes.rb).
require_relative "torreA_events"          # stairs_to, climb, TORRE_TEJADO, FACHADA, TAT, TAF, TORRE_B, TORRE_B_PISOS, TBP, TBF
SW_TB_STAIRS = 221                                               # la escalera destrozada del -2, vista
SW_TB_OTACON = 222                                               # Otacon se ha quedado a arreglar el ascensor (y las cajas de la escalera que sube, fuera)
SW_TB_DOOR = 223                                                 # la puerta de la sala del Stinger, abierta (se cierra sola: MGDoorClose)
TORRE_B_CARPA = 107                                              # la carpa medica del +4 por dentro (la del Helipuerto: interiors.py)
TB_ITEMS = { -2 => [[19, 16, ":TM57", 1], [1, 16, ":REVIVE", 1]],   # objetos de cada piso (x, y en el piso, objeto, cantidad), en rincones que no
             -1 => [[1, 16, ":HYPERPOTION", 1]],                     #   cortan el paso (docs/objetos.md: la MT57 en lo hondo, la 43 en el +3); en el
             1 => [[19, 16, ":ETHER", 1]],                           #   +4, raciones y municion (MGS1), con el descanso
             2 => [[19, 16, ":FULLHEAL", 1]],
             3 => [[1, 16, ":TM43", 1]],
             4 => [[19, 16, ":HYPERPOTION", 2], [19, 12, ":GREATBALL", 3]] }
def tb_floor(k) = TBF[k.to_s]
def tb_at(k, x, y) = [x + tb_floor(k)["origin"][0], y + tb_floor(k)["origin"][1]]

def torreb_pasarela_events
  ev = {}
  fx, fy = TAF["door_b"]
  TBP["entry"].each_with_index do |(x, y), i|                     # salida como en Pokemon: pulsando abajo desde el felpudo, a la pasarela (delante de
    ev[1 + i] = event(1 + i, "Salida", x, y + 1, [page(trigger: 1, list: cmds { door_exit FACHADA, fx, fy + 1, 2 })])   #   la puerta, en su descansillo)
  end
  TBP["down"].each_with_index { |(x, y), i| ev[5 + i] = stairs_to(5 + i, "Escalera", x, y, TORRE_B_PISOS, tb_floor(-1)["from_up"]) }
  boxes = cmds { say "Hay cajas apiladas delante de la escalera. Por aquí no se puede subir." }   # la que sube, tapada por las cajas, en
  TBP["up"].each_with_index do |(x, y), i|                                                 #   el suelo de delante (tb_cajas en la de en medio,
    ev[8 + i] = stairs_to(8 + i, "Escalera", x, y, TORRE_B_PISOS, tb_floor(1)["from_down"], switch: SW_TB_OTACON)   #   bajada por su sombra; en
    ev[11 + i] = event(11 + i, i == 1 ? "Cajas offset(0,32)" : "Cajas", x, y + 1,                                  #   las otras, door_block)
                       [page(graphic: i == 1 ? "tb_cajas" : "door_block", dir: 2, list: boxes), page(switch: SW_TB_OTACON, through: true)])
  end
  cx, cy = TBP["case"]                                            # el Stinger, en su maletin (MGS1: "Derribar un helicoptero no estaba en sus
  ev[20] = chest(20, cx + 1, cy, TORRE_B, ":STINGER", "chest_stinger", after: proc {   #   planes")
    wait 10
    whisper "Snake", "¿Para qué quiero esto si estamos en un juego de Pokémon?"
  })
  ev[21] = chest_side(21, cx, cy, TORRE_B, 20)
  ev[22] = item_ball(22, *TBP["ball"], ":GREATBALL", 3)           # (los misiles del Stinger de MGS1, junto al maletin)
  card_door(ev, 27, *TBP["room_door"], 6, SW_TB_DOOR, nil, graphic: "door_side_l", gap: 1)   # la puerta de la sala (27 y 28), de nivel 6
  ev[23] = item_ball(23, 1, 16, ":HYPERPOTION")
  lx, ly = TBP["lift"][0], TBP["lift_y"]                          # el ascensor: sus hojas (las de siempre) y el boton, que no responde
  [[24, lx, "door_block"], [25, lx + 1, "door_lift"]].each { |id, x, g| ev[id] = event(id, "Puerta del ascensor", x, ly, [page(graphic: g, dir: 2)]) }
  bx, by = TBP["button"]
  ev[26] = event(26, "Boton del ascensor", bx, by, [page(list: cmds {
    se "MGS doorbuzz"
    say "Se enciende una luz roja. El ascensor no responde."
  })])
  # Otacon (MGS1): al volver de la escalera destrozada, de camino al ascensor, algo se mueve; se quita el camuflaje optico
  ox, oy = TBP["otacon"]
  ev[30] = event(30, "Otacon", ox, oy, [page(through: true), page(graphic: "otacon", dir: 2, opacity: 0, through: true, switch: SW_TB_STAIRS), page(through: true, switch: SW_TB_OTACON)])
  ev[31] = zone_call(31, "Otacon en el ascensor", "$game_switches[#{SW_TB_STAIRS}] && !$game_switches[#{SW_TB_OTACON}] && $game_player.x.between?(5, 16) && $game_player.y >= 6", cmds {
    script "$game_player.straighten"
    se "Player bump"                                              # (MGS1: "oye un ruido, como si hubiera una persona alli")
    wait 30
    script "MGCam.look(#{ox}, #{oy}, 0.6)"
    script "MGScene.appear(30, 0.8)"
    say "Otacon: ¡No dispares! ¡Soy yo! ¡No dispares! ¡Soy yo, Snake!"
    script "MGCam.back(0.5)"
    script "MGDetour.walk($game_player, #{ox}, #{oy + 2}, 4); $game_player.turn_up"
    say "Snake: ¿Otacon? ¿Cómo has llegado hasta aquí?"
    say "Otacon: No ha sido tan dramático como tu entrada, en serio. Yo tengo vértigo."
    say "Snake: ¿Estabas mirando?"
    say "Otacon: Sí, estaba mirando. Iba subido en la parte trasera del camión... gracias al camuflaje óptico."
    say "Snake: ¿Cómo has llegado arriba?"
    say "Otacon: En ascensor, por supuesto."
    say "Snake: El primer piso de la escalera de caracol fue destruido."
    say "Otacon: Por eso utilicé el ascensor..."
    say "Snake: ¿Funcionaba el ascensor?"
    say "Otacon: Sí, funcionaba."
    say "Otacon: Tú eres increíble... como un héroe de las películas."
    say "Snake: No... te equivocas. En las pelis el héroe siempre salva a la chica..."
    say "Otacon: ...¿Hablas de Meryl? Perdón... olvida lo que he dicho..."
    say "Otacon: Snake, hay algo que realmente quisiera preguntarte. Y por eso te he seguido hasta aquí... Dime... ¿has amado a alguien?"
    say "Snake: ¿Has venido para preguntarme eso?"
    say "Otacon: No... bueno. Yo... me preguntaba si los soldados se enamoran..."
    say "Snake: ¿Qué pretendes decirme?"
    say "Otacon: ¿Crees que el amor puede surgir incluso en la guerra?"
    say "Snake: Sí, lo creo. En cualquier momento, o lugar... la gente es capaz de enamorarse, sí."
    say "Snake: Pero, si amas a alguien, también debes ser capaz de protegerle..."
    say "Otacon: Lo mismo pienso."
    say "Snake: Te voy a pedir algo."
    say "Otacon: ¿Eh?"
    say "Snake: Tranquilo. Será muy fácil."
    say "Otacon: Umm... ya te lo dije antes, no quiero dañar a nadie."
    say "Snake: No quiero que lo hagas."
    say "Otacon: Vale."
    say "Snake: El ascensor está parado ahí abajo. Quiero que lo pongas en marcha. ¿Lo ves?"
    say "Otacon: Es muy raro. Antes funcionaba bien, pero ahora ya no. ¿Quizás el panel está roto?"
    say "Snake: ¿Lo arreglarás?"
    say "Otacon: Antes sí funcionaba. Y si es el mecanismo, yo lo arreglaré."
    script "$game_player.turn_up"                                 # (mirando hacia el techo)
    say "Snake: Tengo que ir a aplastar un Beedrill."
    say "Otacon: De acuerdo. Me quedaré aquí y te esperaré. Suerte."
    say "Snake: Tienes muy mal aspecto. ¿Estás bien?"
    say "Otacon: Si hago esto, todo irá muy bien. Hago como que no estoy aquí. Y ya no tengo miedo."
    script "MGScene.vanish(30, 0.8)"
    say "Snake: Extraña lógica. Pero confío en ti."
    script "$game_switches[#{SW_TB_OTACON}] = true; $game_map.need_refresh = true"
    self_switch "A", true
  })
  ev
end

def torreb_pisos_events
  ev = {}
  pas = [TORRE_B, TBP]
  links = { -2 => [nil, -1], -1 => [-2, :pas], 1 => [:pas, 2], 2 => [1, 3], 3 => [2, 4], 4 => [3, nil] }   # piso -> (a donde baja, a donde sube)
  links.each do |k, (dn, up)|
    base = (k + 3) * 10                                           # (ids: 10, 20... por piso)
    f = tb_floor(k)
    to = ->(d, key) { d == :pas ? [TORRE_B, TBP[key]] : [TORRE_B_PISOS, tb_floor(d)[key]] }   # (llega delante de la escalera del otro piso)
    f["up"]&.each_with_index { |(x, y), i| ev[base + i] = stairs_to(base + i, "Escalera", x, y, *to.(up, "from_down")) }
    f["down"]&.each_with_index { |(x, y), i| ev[base + 3 + i] = stairs_to(base + 3 + i, "Escalera", x, y, *to.(dn, "from_up")) }
    TB_ITEMS[k]&.each_with_index { |(x, y, it, n), i| ev[base + 6 + i] = item_ball(base + 6 + i, *tb_at(k, x, y), it, n) }
  end
  b = tb_floor(-2)["broken"]                                      # la escalera destrozada (MGS1: "Mierda...")
  ev[1] = zone_call(1, "La escalera rota", "$game_player.y == #{b[0][1]} && $game_player.x.between?(#{b[0][0]}, #{b[-1][0]})", cmds {
    script "$game_player.turn_up"
    wait 10
    say "Snake: Mierda..."
    whisper "Snake", "La escalera está destrozada. No hay forma de llegar más abajo a pie."
    script "$game_switches[#{SW_TB_STAIRS}] = true"
    self_switch "A", true
  })
  b.each_with_index { |(x, y), i| ev[2 + i] = event(2 + i, "Escalera rota", x, y - 1, [page(list: cmds { say "La escalera está destrozada. No se puede bajar más." })]) }
  f4 = tb_floor(4)                                                # el descanso del +4: la carpa medica (dentro, el catre, el PC y un Vial extra)
  ev[90] = event(90, "Carpa medica", *f4["tent"], [page(dir: 8, trigger: 1, list: cmds { door_enter TORRE_B_CARPA, 4, 7, 8 })])
  hx, hy = TBF["hut"]["hatch"]; lx, ly = f4["ladder"][0]          # la escalerilla del +4 (contra la pared) acaba dentro de la caseta, por su escotilla
  ev[95] = event(95, "Escalerilla", lx, ly - 1, [page(trigger: 1, list: climb(TORRE_B_PISOS, [hx, hy], 1, 1))])
  ev[96] = event(96, "Escotilla", hx, hy, [page(trigger: 1, list: climb(TORRE_B_PISOS, [lx, ly - 2], 0, 2))])
  dx, dy = TBF["hut"]["door"]; rx, ry = TAT["door_b"]             # la puerta de la caseta (sin tarjeta), a la azotea de la B
  ev[97] = event(97, "Puerta", dx, dy, [page(graphic: "door_b1", dir: 2, list: cmds { door_enter(TORRE_TEJADO, rx, ry + 1, 2, animated: true, step: :down) })])
  ev
end

# la carpa medica del +4 por dentro (la del Helipuerto, sin el maletin: el Vial extra va en una Poke Ball, como en los demas descansos)
def torreb_carpa_events
  x, y = tb_floor(4)["tent"]
  ev = {}
  [[1, 4], [2, 5]].each { |id, ex| ev[id] = event(id, "Salida", ex, 8, [page(trigger: 1, list: cmds { door_exit TORRE_B_PISOS, x, y + 1, 2 })]) }   # (desde el felpudo, abajo)
  [[3, 1], [4, 2]].each { |id, cx| ev[id] = event(id, "Catre", cx, 2, [page(list: cmds { script "MGVial.rest" })]) }   # se cura el equipo y se rellena el Vial
  ev[5] = event(5, "PC", 6, 2, [page(dir: 8, list: cmds { script "pbPokeCenterPC" })])
  ev[6] = event(6, "Item", 4, 2, [page(graphic: "Object ball", list: cmds { script "MGVial.extra"; self_switch "A", true }), page(self_sw: "A")])
  ev
end
