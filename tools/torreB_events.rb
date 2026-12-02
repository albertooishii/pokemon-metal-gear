# Eventos de la Torre de comunicaciones B (MGS1, cap. 19 "Soy tu sombra"), con los pisos de la A (planta baja y 1 a 5; la pasarela, en el 3):
# la planta de la pasarela (mapa 105) y los pisos 1, 2, 4 y 5 (mapa 106, en un mapa, con la caseta de la azotea; MGRoomMask, salas.rb). Las
# casillas salen de work/blocks/torreb_*_points.json (python3 tools/blocks/torreB_blocks.py --install).
#   - Se llega de la pasarela de abajo (la de la fachada de la A, fachada_events) a la sala pequena, por abajo, y se sale pulsando abajo
#     desde el felpudo. En ella, el maletin del Stinger (y su broma: estamos en un juego de Pokemon) y unas Super Ball (los misiles de
#     MGS1); de ella se sale por su puerta lateral, de nivel 6 (MGS1).
#   - La escalera que sube esta tapada por unas cajas (MGS1: "El camino a la parte alta esta bloqueado... ¿Por que no va a ver que ocurre
#     ahi abajo?"); Otacon, que se bajo del ascensor en esta planta (arriba no hay puertas), las corre a la izquierda para intentar subir,
#     y por la derecha se pasa (como en MGS1); la escalera, tras su escena.
#   - El ascensor esta ocupado (MGS1: la luz amarilla; despues, en la escena de Otacon, Liquid se lo lleva abajo: "el ascensor averiado
#     era parte de la trampa"; desde entonces, desde el piso 1 se ve la cabina, parada abajo): al llamarlo, la luz se pone roja y vuelve a
#     amarillo; Snake no lo entiende. Hasta despues del Hind.
#   - Bajando, en el 1, la escalera esta destrozada ("Mierda..."). Al volver a la planta de la pasarela: un arrastre (Otacon, invisible,
#     apartando las cajas), "Alguien: ¿Huh?" y el ascensor, que baja; Snake se acerca con su Pokemon delante; a oscuras, dos arrastres mas;
#     Otacon, con el camuflaje optico, se lo quita delante del ascensor (su escena de MGS1); al final se lo vuelve a poner y se queda a
#     arreglar el ascensor; Snake sube a por el Hind.
#   - Arriba, el 5 con la carpa medica del descanso (dentro: catre, PC y un Vial extra; mapa 107) y la escalerilla a la caseta de la
#     azotea, que da al tejado de la B (en el mapa del tejado de la A, el 103).
#   - En los pisos, sin soldados: salvajes que se ven por el mapa (encounters.txt, salvajes.rb).
#   - Tras el Hind (MGS1, cap. 20), el ascensor funciona (MGElevator, ascensor.rb: la cabina de reja). Al entrar, la alarma de sobrepeso
#     ("¿Eh?"); se baja a la planta baja y, en el viaje, Otacon llama (los cinco prototipos de camuflaje optico, faltan cuatro; el
#     ascensor, retenido; 300 kilos) y aparecen los cuatro soldados con camuflaje: dos combates dobles seguidos, sin curar entre uno y otro
#     (casi transparentes tambien en el combate: MGGenome.camo, variantes.rb). Caen y, como en MGS1, se desvanecen; abajo se abre la puerta.
#   - La planta baja (mapa 108, torreb_base): el ascensor, la escalera que sube destrozada y, abajo, el hueco al pasillo (mapa 109,
#     torreb_pasillo), en U como en MGS1, hasta la puerta del campo nevado (de nivel 6: campo_events.rb, mapa 110). Los dos,
#     sin luz (la oscuridad de la Cueva) y con salvajes que se ven por el mapa.
require_relative "torreA_events"          # stairs_to, climb, TORRE_TEJADO, FACHADA, TAT, TAF, TORRE_B, TORRE_B_PISOS, TBP, TBF
SW_TB_STAIRS = 221                                               # la escalera destrozada del 1, vista (al volver, la escena de Otacon)
SW_TB_OTACON = 222                                               # Otacon se ha quedado a arreglar el ascensor (ya se sube por la escalera)
SW_TB_DOOR = 223                                                 # la puerta de la sala del Stinger, abierta (se cierra sola: MGDoorClose)
SW_TB_BOXES = 224                                                # Otacon ha apartado las cajas de la escalera que sube (esta en el mapa) y Liquid
#                                                                  ha bajado el ascensor (desde el piso 1 se ve la cabina)
SW_TB_PEEK = 225                                                 # (en la escena de Otacon, mientras se asoma al hueco: la cabina, abajo)
LAMPS_EV = 33                                                    # las luces del ascensor (lift_luces: abajo amarillo, izquierda rojo)
OTA_CAMO = 50                                                    # Otacon con el camuflaje optico (casi transparente, como en el laboratorio)
TORRE_B_CARPA = 107                                              # la carpa medica del 5 por dentro (la del Helipuerto: interiors.py)
TORRE_B_BASE = 108                                               # la planta baja (tools/blocks/torreB_blocks.py: torreb_base)
SW_TB_AMBUSH = 228                                               # los cuatro soldados con camuflaje del ascensor, vencidos
TBB = JSON.parse(File.read("work/blocks/torreb_base_points.json"))
TORRE_B_PASILLO = 109                                            # el pasillo al campo nevado (torreb_pasillo)
TBPS = JSON.parse(File.read("work/blocks/torreb_pasillo_points.json"))
CAMPO = 110                                                      # el campo nevado (tools/campo_events.rb)
CPF = JSON.parse(File.read("work/blocks/campo_points.json"))
CAMO = 110                                                       # los soldados con camuflaje optico, en el mapa (medio transparentes)
TB_ITEMS = { 1 => [[19, 16, ":TM57", 1], [1, 16, ":REVIVE", 1]],     # objetos de cada piso (x, y en el piso, objeto, cantidad), en rincones que no
             2 => [[1, 16, ":HYPERPOTION", 1]],                      #   cortan el paso (docs/objetos.md: la MT57 en lo hondo, la 43 en el 4); en el
             4 => [[19, 16, ":ETHER", 1], [1, 16, ":TM43", 1]],      #   5, raciones y municion (MGS1), con el descanso
             5 => [[19, 16, ":HYPERPOTION", 2], [19, 12, ":GREATBALL", 3], [1, 16, ":FULLHEAL", 1]] }
def tb_floor(k) = TBF[k.to_s]
def tb_at(k, x, y) = [x + tb_floor(k)["origin"][0], y + tb_floor(k)["origin"][1]]

def torreb_pasarela_events
  ev = {}
  fx, fy = TAF["door_b"]
  TBP["entry"].each_with_index do |(x, y), i|                     # salida como en Pokemon: pulsando abajo desde el felpudo, a la pasarela (delante de
    ev[1 + i] = event(1 + i, "Salida", x, y + 1, [page(trigger: 1, list: cmds { door_exit FACHADA, fx, fy + 1, 2 })])   #   la puerta, en su descansillo)
  end
  TBP["down"].each_with_index { |(x, y), i| ev[5 + i] = stairs_to(5 + i, "Escalera", x, y, TORRE_B_PISOS, tb_floor(2)["from_up"]) }
  TBP["up"].each_with_index { |(x, y), i| ev[8 + i] = stairs_to(8 + i, "Escalera", x, y, TORRE_B_PISOS, tb_floor(4)["from_down"], switch: SW_TB_OTACON) }
  # la que sube, tapada por las cajas en el suelo de delante (tb_cajas, bajada por su sombra, en la de en medio; en las otras, door_block);
  # desde que Otacon las aparta (SW_TB_BOXES), corridas una casilla a la izquierda: por la derecha se pasa (MGS1). Eventos 11-14,
  # de izquierda a derecha
  boxes = cmds { say "Hay cajas apiladas delante de la escalera. Por aquí no se puede subir." }
  ux, uy = TBP["up"][0]
  ["", "door_block", "tb_cajas", "door_block"].zip(["door_block", "tb_cajas", "door_block", ""]).each_with_index do |(before, after), i|
    pg = ->(g, **k) { g.empty? ? page(through: true, **k) : page(graphic: g, dir: 2, **k) }
    ev[11 + i] = event(11 + i, i.between?(1, 2) ? "Cajas offset(0,32)" : "Cajas", ux - 1 + i, uy + 1,
                       [pg.(before, list: boxes), pg.(after, switch: SW_TB_BOXES)])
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
  lx, ly = TBP["lift"][0], TBP["lift_y"]                          # el ascensor: sus hojas (las de siempre), sus luces, en amarillo (ocupado: la
  call = cmds {                                                   #   cabina esta abajo); la puerta y el boton, con su aviso, no lo abren: las
    se "MGS doorbuzz"                                             #   luces se ponen en rojo y vuelven a amarillo (MGS1)
    move LAMPS_EV, [:turn_left, [:wait, 6], :turn_down, [:wait, 6], :turn_left, [:wait, 6], :turn_down]
    wait 10
    script "MGScene.question"                                     # (el "?" sigue mientras lo dice)
    wait 6
    say "Snake: ¡¿Eh?!"
  }
  works = cmds { script "MGElevator.call" }                      # (tras el Hind ya funciona: MGElevator, la cabina de reja; las luces, las del mapa)
  [[24, lx, "door_block"], [25, lx + 1, "door_lift_malla"]].each do |id, x, g|   # (de reja)
    ev[id] = event(id, "Puerta del ascensor", x, ly, [page(graphic: g, dir: 2, list: call), page(graphic: g, dir: 2, list: works, switch: SW_HIND_DONE)])
  end
  ev[LAMPS_EV] = event(LAMPS_EV, "Luces offset(16,0)", *TBP["lamps"], [page(graphic: "lift_luces", dir: 2, through: true), page(through: true, switch: SW_HIND_DONE)])
  ev[26] = event(26, "Boton del ascensor", *TBP["button"], [page(list: call), page(list: works, switch: SW_HIND_DONE)])
  lift_ambush(ev, lx, ly)
  # Otacon (MGS1): al volver de la escalera destrozada, un arrastre a lo lejos (Otacon, invisible, apartando las cajas para subir) y el
  # ascensor, que baja; Snake se pega a la jaula y saca a su Pokemon; a oscuras, dos arrastres mas. Otacon, delante de los botones del
  # ascensor con el camuflaje optico (como en el laboratorio: casi transparente), se lo quita; al final se lo vuelve a poner y se queda ahi
  ox, oy = TBP["otacon"]
  ev[30] = event(30, "Otacon", ox, oy, [page(through: true), page(graphic: "otacon", dir: 4, opacity: OTA_CAMO, through: true, switch: SW_TB_BOXES),   # (con el camuflaje)
                                        page(through: true, switch: SW_TB_OTACON)])   # (al acabar se va corriendo, con el camuflaje)
  ev[32] = event(32, "Pokemon", 0, 0, [page(through: true)])     # (el Pokemon de Snake: MGScene.send_out)
  ev[31] = zone_call(31, "Otacon en el ascensor", "$game_switches[#{SW_TB_STAIRS}] && !$game_switches[#{SW_TB_OTACON}] && $game_player.x < 17 && " \
                     "$game_player.y >= 6 && !$game_player.moving?", cmds {   # (fuera de la sala del Stinger, ya fuera de la escalera)
    script "$game_player.straighten; pbBGMFade(1.5)"             # (se apaga la musica de fondo: vuelve al cambiar de piso)
    wait 20
    se "Strength push", 50                                        # (un arrastre, a lo lejos: Otacon, invisible, aparta las cajas para subir)
    wait 24
    say "Alguien: ¿Huh?"                                          # (Otacon, al oir llegar a Snake; Snake no sabe quien es)
    script "MGScene.question"
    se "Elevator moving", 70                                      # (y el ascensor, que baja: Liquid se lo lleva abajo)
    sx, sy = TBP["cabin"][0] - 2, TBP["from_down"][1]             # (la columna de la izquierda de la jaula, en la fila de la llegada de la escalera)
    script "MGDetour.walk($game_player, #{sx}, #{sy}, 2); $game_player.turn_down"   # (sigiloso, a la derecha hasta la jaula; al tocarla,
    script "pk = $player.first_able_pokemon; MGScene.send_out(32, MGScene.follower(pk), #{sx}, #{sy + 2}, 2); pk.play_cry"   #   saca a su
    wait 20                                                       #   Pokemon, en guardia a dos casillas)
    move_nowait 32, [[:speed, 2]] + [:down] * (oy - 3 - sy)       # (bajan pegados a la jaula, el Pokemon delante, hasta que el llega a la
    script "MGDetour.walk($game_player, #{sx}, #{oy - 3}, 2); $game_player.turn_down"   #   esquina de abajo, sin pasarla)
    wait_moves
    wait 20
    script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 20)"; wait 22   # a oscuras, dos arrastres mas (se ve siempre a Snake:
    2.times { se "Strength push", 80; wait 20 }                   #   ni a Otacon ni las cajas)
    script "$game_switches[#{SW_TB_BOXES}] = true; $game_map.need_refresh = true"
    wait 10
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 20)"; wait 30
    move_nowait 32, [[:speed, 2], :down] + [:right] * (ox - 1 - sx) + [:turn_right]   # (se acercan a la puerta del ascensor por su fila, el
    script "MGDetour.walk($game_player, #{ox - 3}, #{oy}, 2); $game_player.turn_right"   #   Pokemon delante, a dos casillas: Snake, a la izquierda de la puerta)
    wait_moves
    wait 10
    script "$game_map.events[30].turn_toward_player"
    say "Otacon: ¡No me ataques!"                                 # (Otacon, con el camuflaje: transparente, a la altura de los botones del
    say "Otacon: ¡Soy yo! ¡No me ataques! ¡Soy yo, Snake!"       #   ascensor, ante el Pokemon)
    se "Vs flash"                                                 # (se quita el camuflaje: el chasquido y el parpadeo, como el Ninja)
    move 30, [[:opacity, 140], [:wait, 4], [:opacity, 90], [:wait, 4], [:opacity, 200], [:wait, 4], [:opacity, 255]]
    wait 10
    script "MGScene.recall(32)"                                   # (Snake lo devuelve a su Poke Ball)
    wait 16
    say "Snake: ¿Otacon? ¿Cómo has llegado hasta aquí?"
    say "Otacon: No ha sido tan dramático como tu entrada, en serio. Yo tengo vértigo."
    say "Snake: ¿Estabas mirando?"
    say "Otacon: Sí, estaba mirando. Iba subido en la parte trasera del camión... gracias al camuflaje óptico."
    say "Snake: ¿Cómo has llegado arriba?"
    say "Otacon: En ascensor, por supuesto."
    say "Snake: El primer piso de la escalera de caracol fue destruido."
    shaft = "#{TBP["cabin"][0] + 2}.5, #{TBP["cabin"][1] + 1}"      # (MGS1: la camara, dentro del hueco del ascensor, a oscuras: la mascara de
    script "MGCam.look(#{shaft}, 0.8); MGRoomMask.fade(110, 0.8)"   #   la jaula, mas clara)
    say "Otacon: Por eso utilicé el ascensor..."
    say "Snake: ¿Funcionaba el ascensor?"
    say "Otacon: Sí, funcionaba."
    script "MGCam.back(0.6)"
    move -1, [:right, :turn_up]                                   # (Snake da un paso y se asoma al hueco)
    say "Otacon: Tú eres increíble... como un héroe de las películas."
    script "pbBGMPlay('The Best is Yet to Come')"                 # (MGS1: la de Meryl, desde aqui)
    say "Snake: No... te equivocas. En las pelis el héroe siempre salva a la chica..."
    say "Otacon: ...¿Hablas de Meryl? Perdón... olvida lo que he dicho..."
    say "Otacon: Snake, hay algo que realmente quisiera preguntarte. Y por eso te he seguido hasta aquí..."
    say "Otacon: ..."                                             # (la pausa)
    script "$game_player.turn_right; MGRoomMask.fade(nil, 0.6)"  # (Snake se vuelve hacia el)
    say "Otacon: Dime... ¿has amado a alguien?"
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
    script "pbBGMFade(1.5)"; wait 30                              # (la de Meryl se acaba antes de que Otacon se asome)
    move 30, [:right, :turn_up]                                   # (Otacon da un paso y se asoma por la jaula; a oscuras, lo que ve: el hueco,
    black = ->(on) { script "$game_screen.start_tone_change(Tone.new(#{on ? '-255, -255, -255' : '0, 0, 0'}, 0), 12)"; wait 14 }   #   con la cabina
    black.(true)                                                  #   parada abajo, lo demas en negro, de cerca; ni el ni Snake)
    script "$game_switches[#{SW_TB_PEEK}] = true; MGTiles.apply_story($game_map); MGRoomMask.focus = [[8, 7.25, 13, 9 + 7 / 16.0]]; MGZoom.at(11, 8.85, 2)"   # (hasta la reja de delante)
    black.(false)
    say "Otacon: Es muy raro."
    say "Snake: Antes funcionaba bien, pero ahora ya no."
    black.(true)
    script "MGZoom.off; MGRoomMask.focus = nil; MGTiles.restore(MGTiles.cells(#{SW_TB_PEEK})); $game_switches[#{SW_TB_PEEK}] = false"
    move 30, [:left, :turn_left]                                  # (ya en su sitio)
    black.(false)
    say "Otacon: ¿Quizás el panel está roto?"
    say "Snake: ¿Lo arreglarás?"
    say "Otacon: Antes sí funcionaba. Y si es el mecanismo, yo lo arreglaré."
    script "pbBGSPlay('MGS hind rotor', 35)"                      # (a lo lejos, el helicoptero: lo que queda de escena)
    wait 30
    script "$game_player.turn_up"                                 # (mirando hacia el techo)
    say "Snake: Tengo que ir a aplastar un Beedrill."
    say "Otacon: De acuerdo. Me quedaré aquí y te esperaré. Suerte."
    move 30, [:down] + [:left] * 4 + [:up, :turn_right]           # (Otacon pasa por detras de Snake y se le pone a la izquierda)
    script "$game_player.turn_left"
    say "Snake: Tienes muy mal aspecto. ¿Estás bien?"
    say "Otacon: Tranquilo. Si hago esto, todo irá muy bien."
    se "Vs flash"                                                 # (se pone el camuflaje)
    move 30, [[:opacity, 200], [:wait, 4], [:opacity, 120], [:wait, 4], [:opacity, 160], [:wait, 4], [:opacity, OTA_CAMO]]
    say "Otacon: Hago como que no estoy aquí. Y ya no tengo miedo."
    say "Snake: Extraña lógica. Pero confío en ti."
    script "MGDetour.walk($game_map.events[30], #{TBP["from_down"][0]}, #{TBP["from_down"][1] + 1}, 5)"   # (se va corriendo, hacia la escalera)
    script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 20)"; wait 24
    script "pbBGSFade(1.0)"                                       # (en esta planta, ya sin musica hasta cambiar de piso)
    script "$game_switches[#{SW_TB_OTACON}] = true; $game_map.need_refresh = true"   # (ya no esta)
    wait 20
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 20)"; wait 10
    self_switch "A", true
  })
  ev
end

# La emboscada del ascensor (MGS1, cap. 20 "Saladino"): el panel de dentro (34) y los cuatro soldados con camuflaje (35-38, en la cabina:
# x0, y0 de TBP["cabin"]), y la alarma de sobrepeso al entrar (39). lx, ly: la puerta del ascensor (si se cae, se vuelve delante de ella)
def lift_ambush(ev, lx, ly)
  cx, cy = TBP["cabin"]
  foes = [[35, cx + 1, cy + 1, 2], [36, cx + 4, cy + 1, 2], [37, cx + 1, cy + 3, 6], [38, cx + 4, cy + 3, 4]]   # (en las esquinas, los de abajo una
                                                                 #   fila mas arriba y de lado, mirando a Snake, en cx + 3, cy + 2)
  foes.each { |id, *| ev[id] = event(id, "Soldado", 0, 0, [page(through: true)]) }
  nudge = { 35 => 12, 36 => -12, 37 => -12, 38 => 12 }          # (tumbados ocupan casi dos casillas: los de arriba, hacia dentro, sin pisar las
                                                                 #   paredes; los de abajo, hacia fuera, tras la malla, sin asomar a la puerta)
  ambush = cmds {
    battle = ->(a, b, na, nb, after) {                           # un combate doble (si queda un Pokemon, 1 contra 2); perdido: GAME OVER y otra vez
      script "MGTags.foes = [#{a}, #{b}].map { |i| $game_map.events[i] }; setBattleRule('1v2') if !pbCanDoubleBattle?"   # (sus placas: tienda.rb)
      if_else("TrainerBattle.start(:GENOMESOLDIER, #{na.inspect}, :GENOMESOLDIER, #{nb.inspect})", proc {
        script [a, b].map { |i| "MGScene.down(#{i}, 'genome_down_interior', #{nudge[i] || 0}); $game_map.events[#{i}].opacity = 255" }.join("; ")   # (vencidos, caen: el
        wait 30                                                   #   camuflaje ya no los tapa; y, como los caidos en MGS1, se desvanecen)
        script "MGScene.vanish([#{a}, #{b}], 0.8)"
        instance_exec(&after)
      }, proc { script "MGGenome.battle = nil; MGTalkHop.reset"; exit_event })
    }
    if_script("MGElevator.depart") {                              # (la planta baja: se cierra la puerta)
      script "$PokemonGlobal.mg_entrance = [#{TORRE_B}, #{lx + 1}, #{ly + 1}, 8]"   # (si cae, delante del ascensor)
      move -1, [:left, :down, :turn_down]                         # (del panel al medio de los cuatro: un paso a la izquierda y otro abajo)
      script "pbSEPlay('Elevator moving'); MGElevator.hum(3.0)"   # (baja unos segundos y Otacon llama)
      script 'MGCodec.call(:otacon, "141.12")'                     # (MGS1: en el viaje)
      say "Otacon: Snake, antes me he olvidado de decirte una cosa."
      say "Snake: ¿Qué?"
      say "Otacon: Había cinco prototipos de camuflaje óptico en mi laboratorio."
      say "Snake: ¿Y qué?"
      say "Otacon: Si cuentas el que llevo puesto yo ahora, quedarán cuatro."
      say "Snake: ¡Eh! ¡Esto no es una clase de matemáticas!"
      say "Otacon: Pensé en coger uno para ti, por lo que volví al laboratorio y..."
      say "Snake: ¿Y...?"
      say "Otacon: Faltaban los cuatro trajes."
      say "Snake: Mmm..."
      say "Otacon: Además... en cuanto al ascensor que revisé... Es muy extraño. Es como si alguien lo retuviese intencionadamente."
      say "Snake: Cuando lo utilizaste... ¿te saltó la alarma de límite de sobrepeso?"
      say "Otacon: Esa es otra cosa que también resulta muy extraña... La alarma saltó, y es imposible que excediese el límite de peso."
      say "Snake: Otacon, ¿tú cuánto pesas?"
      say "Otacon: Unos 62 kilos. Y el ascensor tiene un límite de peso de 300 kilos."
      say "Snake: Harían falta al menos cinco personas para superarlo."
      script "MGCodec.closeup(27, 35, 3)"                          # (MGS1: muy de cerca, los ojos y la boca, desesperado)
      say "Otacon: ¡C... cuidado, Snake! ¡¡¡Los tipos que me robaron los prototipos de camuflaje están ahí!!!"
      script "MGCodec.closeup(nil); MGCodec.close"
      wait 10
      se "Vs flash"                                               # (estaban ahi: un temblor en el aire y se dejan ver, casi transparentes)
      foes.each { |id, x, y, d| script "MGScene.show(#{id}, 'trainer_GENOMESOLDIER_interior', #{x}, #{y}, #{d}); $game_map.events[#{id}].opacity = 0" }
      foes.each { |id, *| move_nowait id, [[:opacity, 120], [:wait, 3], [:opacity, 20], [:wait, 3], [:opacity, 150], [:wait, 3], [:opacity, CAMO]] }
      wait_moves
      script "MGScene.alert(#{foes.map(&:first).join(', ')})"; wait 20
      script "MGTalkHop.hop(35)"                                  # (irrumpe: su saltito)
      say "Soldado: ¡Demasiado tarde, Snake! ¡Muere!"
      script "$game_player.turn_up"                               # (hacia el que ha hablado, arriba a la izquierda)
      wait 10
      script "pbSEStop; MGGenome.battle = 'interior'; MGGenome.camo = true"   # (de interior y, en el combate, casi transparentes)
      battle.(35, 36, "Alfa 2", "Bravo 2", proc {
        wait 10
        script "$game_map.events[37].turn_up; $game_map.events[38].turn_up"   # (los de abajo se vuelven hacia Snake)
        wait 12
        script "MGTalkHop.hop(37)"
        say "Soldado: ¡Aún quedamos nosotros!"                    # (los de abajo; y el otro combate, seguido: sin curar)
        script "$game_player.turn_down"; wait 16                  # (Snake se da la vuelta y se enfrenta a ellos)
      })
      battle.(37, 38, "Charlie 2", "Delta 2", proc {})
      script "MGGenome.battle = nil; $game_switches[#{SW_TB_AMBUSH}] = true"
      wait 20
      script "MGElevator.ride; MGElevator.arrive"                 # (y sigue bajando)
    }
  }
  ev[34] = event(34, "Panel del ascensor", cx + 4, cy + 1, [page(through: true), page(through: true, switch: SW_HIND_DONE, list: ambush),
                                                            page(through: true, switch: SW_TB_AMBUSH, list: cmds { script "MGElevator.panel" })])
  ev[39] = zone_call(39, "Alarma de sobrepeso", "$game_switches[#{SW_HIND_DONE}] && !$game_switches[#{SW_TB_AMBUSH}] && MGElevator.inside? && " \
                     "!$game_player.moving?", cmds {             # (MGS1: al entrar, el pitido de emergencia por limite de peso)
    2.times { se "MGS doorbuzz"; wait 10 }
    script "MGScene.question"
    say "Snake: ¿Eh?"
    self_switch "A", true
  })
end

def torreb_pisos_events
  ev = {}
  pas = [TORRE_B, TBP]
  links = { 1 => [nil, 2], 2 => [1, :pas], 4 => [:pas, 5], 5 => [4, nil] }   # piso -> (a donde baja, a donde sube; :pas, la planta de la pasarela, el 3)
  links.each do |k, (dn, up)|
    base = (k + 2) * 10                                           # (ids: 30, 40... por piso)
    f = tb_floor(k)
    to = ->(d, key) { d == :pas ? [TORRE_B, TBP[key]] : [TORRE_B_PISOS, tb_floor(d)[key]] }   # (llega delante de la escalera del otro piso)
    f["up"]&.each_with_index { |(x, y), i| ev[base + i] = stairs_to(base + i, "Escalera", x, y, *to.(up, "from_down")) }
    f["down"]&.each_with_index { |(x, y), i| ev[base + 3 + i] = stairs_to(base + 3 + i, "Escalera", x, y, *to.(dn, "from_up")) }
    TB_ITEMS[k]&.each_with_index { |(x, y, it, n), i| ev[base + 6 + i] = item_ball(base + 6 + i, *tb_at(k, x, y), it, n) }
  end
  b = tb_floor(1)["broken"]                                      # la escalera destrozada (MGS1: "Mierda...")
  ev[1] = zone_call(1, "La escalera rota", "$game_player.y == #{b[0][1]} && $game_player.x.between?(#{b[0][0]}, #{b[-1][0]})", cmds {
    script "$game_player.turn_up"
    wait 10
    say "Snake: Mierda..."
    whisper "Snake", "La escalera está destrozada. No hay forma de llegar más abajo a pie."
    script "$game_switches[#{SW_TB_STAIRS}] = true"
    self_switch "A", true
  })
  b.each_with_index { |(x, y), i| ev[2 + i] = event(2 + i, "Escalera rota", x, y - 1, [page(list: cmds { say "La escalera está destrozada. No se puede bajar más." })]) }
  f5 = tb_floor(5)                                                # el descanso del 5: la carpa medica (dentro, el catre, el PC y un Vial extra)
  ev[90] = event(90, "Carpa medica", *f5["tent"], [page(dir: 8, trigger: 1, list: cmds { door_enter TORRE_B_CARPA, 4, 7, 8 })])
  hx, hy = TBF["hut"]["hatch"]; lx, ly = f5["ladder"][0]          # la escalerilla del 5 (contra la pared) acaba dentro de la caseta, por su escotilla
  ev[95] = event(95, "Escalerilla", lx, ly - 1, [page(trigger: 1, list: climb(TORRE_B_PISOS, [hx, hy], 1, 1))])
  ev[96] = event(96, "Escotilla", hx, hy, [page(trigger: 1, list: climb(TORRE_B_PISOS, [lx, ly - 2], 0, 2))])
  dx, dy = TBF["hut"]["door"]; rx, ry = TAT["door_b"]             # la puerta de la caseta (sin tarjeta), a la azotea de la B
  ev[97] = event(97, "Puerta", dx, dy, door_pages("door_b1", cmds { door_open(97) }, cmds { door_pass(97, [TORRE_TEJADO, rx, ry + 1, 2], step: :down) }))
  ev
end

# la carpa medica por dentro (la del Helipuerto, sin el maletin: el Vial extra va en una Poke Ball, como en los demas descansos), la de un
# descanso: la del 5 de la Torre B y la del piso 3 del montacargas (map, x, y: su entrada por fuera)
def torreb_carpa_events = carpa_events(TORRE_B_PISOS, *tb_floor(5)["tent"])
def carpa_events(map, x, y, vial: true)                           # (vial: false, sin el Vial extra: la de la isla Akun, en el posjuego)
  ev = {}
  [[1, 4], [2, 5]].each { |id, ex| ev[id] = event(id, "Salida", ex, 8, [page(trigger: 1, list: cmds { door_exit map, x, y + 1, 2 })]) }   # (desde el felpudo, abajo)
  [[3, 1], [4, 2]].each { |id, cx| ev[id] = event(id, "Catre", cx, 2, [page(list: cmds { script "MGVial.rest" })]) }   # se cura el equipo y se rellena el Vial
  ev[5] = event(5, "PC", 6, 2, [page(dir: 8, list: cmds { script "pbPokeCenterPC" })])
  ev[6] = event(6, "Item", 3, 2, [page(graphic: "Object ball", list: cmds { script "MGVial.extra"; self_switch "A", true }), page(self_sw: "A")]) if vial   # (a la
  #   izquierda de la Chansey, junto al catre: el autor)
  ev[7] = living_pokemon(7, "CHANSEY", 4, 2, "Chansey cuida de la enfermería, con un huevo listo por si alguien llega herido.", stays: !vial,
                          route: [[:wait, 150], :turn_left, [:wait, 70], :turn_down, [:wait, 150], :turn_right, [:wait, 70], :turn_down])   # (arriba en
  #   el centro, pegada a la pared: el autor)
  ev
end

# La planta baja (mapa 108; MGS1: aqui baja el ascensor tras la emboscada): el ascensor (el de la cabina de reja), la escalera que sube,
# destrozada, y abajo, el hueco al pasillo del campo nevado. Sin luz (la oscuridad de la Cueva) y con salvajes
def torreb_base_events
  ev = {}
  cx, cy = TBB["cabin"]
  lift_events(ev, [1, 2, 3, 4], cx, cy, TBB["button"], door: "door_lift_malla")
  ex, ey = TBPS["entry"]                                          # (se sale pulsando abajo desde el felpudo: por fuera, la puerta de nivel 6 del
  TBB["exit"].each_with_index do |(x, y), i|                      #   pasillo; se llega delante de ella)
    ev[5 + i] = event(5 + i, "Salida", x, y + 1, [page(trigger: 1, list: level6(proc { door_exit TORRE_B_PASILLO, ex, ey + 1, 2 }))])
  end
  TBB["up"].each_with_index { |(x, y), i| ev[7 + i] = event(7 + i, "Escalera rota", x, y, [page(list: cmds { say "La escalera está destrozada. Por aquí no se puede subir." })]) }
  TBB["balls"].each_with_index { |(x, y, it), i| ev[10 + i] = item_ball(10 + i, x, y, it) }   # (MGS1: municion y raciones)
  ev
end

# las puertas de tarjeta (la planta baja y su pasillo, de nivel 6; las del campo nevado): con la tarjeta, lo que hagan; sin ella, el zumbido
def level(n, ok) = cmds { if_else("pbMGKeycardLevel >= #{n}", ok, proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel #{n}." }) }
def level6(ok) = level(6, ok)

# El pasillo al campo nevado (mapa 109; MGS1): de la planta baja, por la puerta de nivel 6 de arriba del ramal de la derecha; la del campo
# nevado, tambien de nivel 6, arriba a la izquierda (se llega delante de la puerta de la torre, en su felpudo). Sin luz y con salvajes
def torreb_pasillo_events
  ev = {}
  bx, by = TBB["exit"][0]                                          # la de la planta baja: se abre, entra y, al otro lado, el felpudo
  ev[1] = event(1, "Puerta", *TBPS["entry"], door_pages("door_b1", level6(proc { door_open(1) }), cmds { door_pass(1, [TORRE_B_BASE, bx, by, 8]) }))
  ev[3] = event(3, "Puerta", *TBPS["snow"], door_pages("door_b1", level6(proc { door_open(3) }), cmds { door_pass(3, [CAMPO, *CPF["entry"], 8]) }))
  TBPS["balls"].each_with_index { |(x, y, it), i| ev[10 + i] = item_ball(10 + i, x, y, it) }
  ev
end
