# Eventos del Canon (mapa 91, MGS1 cap. 7). Las casillas salen de work/blocks/canon_points.json
# (python3 tools/blocks/canon_blocks.py): llegada desde la puerta de carga, camaras (apagadas hasta que se vuelve despues
# de vencer a Raven), la llamada de Garganta Profunda, los Voltorb enterrados (minas.rb) y los objetos.
require_relative "evlib"
require_relative "hangar_events"          # CARGA, CP, item_ball, buried_voltorb, buried_item
CANON = 91
SW_RAVEN = 133                                                   # Raven (el tanque) derrotado
SW_CANON_CAMS = 134                                              # las camaras del Canon funcionan (al volver tras Raven)
SW_WH_DOOR = 137                                                 # la puerta del almacen, abierta con la tarjeta de nivel 3
SW_MERYL_SHOT, SW_WOLF_DUEL = 184, 187                           # Wolf ha herido a Meryl / el duelo del Pasillo, ganado (cueva_events
                                                                 #   SW_PASS_SHOT, pasillo_events SW_PASS_DUEL)
SW_GUNNER_GONE = 143                                             # el artillero ya no esta (al salir del Canon tras Raven: MG_ON_LEAVE)
NP = JSON.parse(File.read("work/blocks/canon_points.json"))
OX = NP["ox"]                                                    # (columnas anadidas a la izquierda: la zona de captura)
WH_FRAMES = gate_frames("work/blocks/canon_blocks.json", NP["door_cells"])   # (la puerta del almacen abriendose)
CARGA_TO_CANON = NP["gate"].map(&:first).zip(CP["gate"].map(&:first)).to_h   # columna del Canon => la de la puerta de carga
ALMACEN = 92                                                     # el almacen de cabezas nucleares 1F (tools/almacen_events.rb)
AP = JSON.parse(File.read("work/blocks/almacen_points.json"))
CANON_TO_ALMACEN = NP["door"].map(&:first).zip(AP["arrive"].map(&:first)).to_h   # columna de la puerta del almacen => la de su pasillo

def canon_events
  ev = {}
  NP["gate"].each_with_index do |(x, y), i|                      # salida a la puerta de carga: pulsando abajo desde el felpudo; si
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds {   #   Raven ya cayo, al volver las camaras funcionan
      script "$game_switches[#{SW_CANON_CAMS}] = true if $game_switches[#{SW_RAVEN}]; $game_switches[#{SW_CARGA_GATE}] = true; MGGate.arrive(#{CARGA})"   # (y la compuerta, abierta: se ha pasado por ella)
      door_exit CARGA, CARGA_TO_CANON[x], CP["gate"][0][1] + 1, 2
    })])
  end
  # la puerta del Almacen de Cabezas Nucleares: la compuerta, que se abre con la tarjeta de nivel 3; abierta, al entrar
  # (la primera vez, tras el tanque) la charla por radio de Raven
  open = cmds { if_else("pbMGKeycardLevel >= 3", gate_unlock(SW_WH_DOOR), proc { se "MGS doorbuzz"; say "La compuerta está cerrada. Hace falta una tarjeta de nivel 3." }) }
  NP["door"].each_with_index do |(x, y), i|
    ev[5 + i] = event(5 + i, "Puerta", x, y, [page(list: open),
                                              page(trigger: 1, switch: SW_WH_DOOR, list: cmds { script "MGGate.open"; if_else("!$game_switches[#{SW_RADIO}]", proc { instance_exec(&RAVEN_RADIO) },
                                                                                                                      proc { door_exit ALMACEN, CANON_TO_ALMACEN[x], AP["arrive"][0][1], 8 }) })])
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
  [[8, 52], [12, 50], [15, 47], [21, 51], [25, 49], [19, 44], [23, 39], [8, 38], [16, 42], [27, 52]].map { |x, y| [OX + x, y] }.each_with_index do |(x, y), i|
    ev[20 + i] = buried_voltorb(20 + i, x, y, i == 8 ? "Electrode" : "Voltorb")   # el campo de minas, entre las rocas (uno, un Electrode)
  end
  raven_events(ev)
  ev[30] = buried_item(30, OX + 11, 53, ":SUPERPOTION")
  ev[31] = buried_item(31, OX + 20, 48, ":CHAFFGRENADE")
  ev[32] = buried_item(32, OX + 7, 44, ":SUPERPOTION")
  ev[33] = item_ball(33, OX + 25, 8, ":SUPERPOTION")                  # detras del armario y a la derecha del deposito (MGS1: racion
  ev[34] = item_ball(34, OX + 29, 9, ":CHAFFGRENADE", 2)                #   y chaff)
  ev[35] = item_ball(35, 8, 46, ":ICEHEAL", 2)                    # (Antihielos, en el paso a la zona de captura)
  ev[60] = buried_item(60, 4, 49, ":TM07")                         # docs/objetos.md: Granizo enterrada en la zona de captura, Tumba Rocas entre las rocas
  ev[61] = item_ball(61, 35, 42, ":TM39")                          #   de la derecha; enterradas (detector de minas), las piedras y la arena
  ev[62] = buried_item(62, 3, 42, ":ICESTONE")
  ev[63] = buried_item(63, 33, 47, ":HARDSTONE")
  ev[64] = buried_item(64, 25, 54, ":SOFTSAND")
  ev[65] = buried_item(65, 31, 37, ":FULLHEAL")                   # (aqui, solo dos MT: las demas, en la tienda de Johnny)
  ev[66] = buried_item(66, 27, 45, ":REVIVE")                     # (entre los Voltorb)
  ev[67] = buried_item(67, 13, 47, ":POISONBARB")
  ev[68] = buried_item(68, 18, 45, ":GREATBALL", 2)               # (Super Ball entre los Voltorb: a estas alturas hay pocas)
  ev[69] = buried_item(69, 30, 53, ":GREATBALL", 2)
  # MGS1: al volver a la Armeria a por el fusil (el Telescopio), dos soldados de los blancos, con camuflaje de nieve, rondan el Canon: desde
  # que Wolf hiere a Meryl hasta el duelo del Pasillo (el autor). Uno por la explanada del almacen y otro bajo las lomas, de lado a lado
  { 50 => [12, 14, "Quebec 2", 6, 23], 51 => [34, 36, "Romeo 2", 4, 21] }.each do |id, (x, y, n, d, k)|
    back = d == 6 ? :left : :right; go = d == 6 ? :right : :left
    ev[id] = guard(id, x, y, n, d, [go] * k + look_after(go) + [back] * k + look_after(back), switch: SW_MERYL_SHOT, gone: SW_WOLF_DUEL)
  end
  ev
end

# Vulcan Raven y su tanque (MGS1, cap. 7; tanque.rb). La pelea es el propio tanque, sin combate Pokemon. Al llegar al campo
# nevado aparece el tanque y Raven, asomado por la escotilla, se presenta y le dispara un aviso; luego se mete y empieza el
# minijuego. Con tres granadas el tanque medio explota, el artillero sale despedido (a su lado queda su tarjeta, en una
# Poke Ball) y el tanque se va dando vueltas por la nieve hasta chocar a la derecha, bajo la torreta, dejando libre la puerta. Al ir a abrir la puerta del almacen, la charla de Raven con su Jefe y Ocelot por radio, con Raven y sus
# cuervos encima del acantilado. Si sale del mapa a media pelea, al volver empieza otra vez sin la presentacion (D).
TANK_EV, SCENE_EV, GUNNER_EV, CARD_EV = 40, 41, 43, 44
CROWS = { 45 => :ROOKIDEE, 46 => :MURKROW, 47 => :MURKROW, 48 => :HONCHKROW }   # los cuervos de Raven (su equipo)
DOOR_WALK = [OX + 17, 7]                                             # delante de la puerta del almacen (tras coger la tarjeta)
HATCH = [OX + 24, 23]                                                 # la escotilla del tanque siniestrado (MGTank::WRECK)
CROW_SPOTS = [[21, 22], [21, 24], [23, 20], [26, 20]].map { |x, y| [OX + x, y] }               # donde se pone cada cuervo al salir (alrededor del tanque)
CROW_DOOR = [[15, 4], [17, 3], [16, 5], [18, 4]].map { |x, y| [OX + x, y] }                # sobre la puerta del almacen
CROW_GONE = [[15, -3], [17, -4], [16, -3], [18, -4]].map { |x, y| [OX + x, y] }            # (por encima, fuera del mapa: perdidos de vista)
SW_RADIO = 135                                                   # ya ha sido la charla por radio de Raven
TRIGGER_ROW = 36                                                 # al llegar aqui (subiendo desde las rocas)
def raven_events(ev)
  ev[TANK_EV] = event(TANK_EV, "Tanque", OX + 16, 11, [page(through: true), page(self_sw: "A", through: true)])   # (lo dibuja tanque.rb)
  ev[GUNNER_EV] = event(GUNNER_EV, "Artillero", OX + 13, 12, [page(through: true),
                                                         page(self_sw: "A", graphic: "genome_down", dir: 2, step_anime: true, list: cmds { say "Está inconsciente." }),
                                                         page(switch: SW_GUNNER_GONE, through: true)])   # (al volver al Canon ya no esta)   # (con sus estrellitas)
  ev[CARD_EV] = item_ball(CARD_EV, OX + 12, 12, ":KEYCARD3", switch: SW_RAVEN, after: proc {   # (la tarjeta del artillero, a su lado; al
    script "MGDetour.walk($game_player, *#{DOOR_WALK.inspect}); $game_player.turn_up"   #   cogerla, Snake va solo a la puerta, la abre y, al
    instance_exec(&gate_unlock(SW_WH_DOOR)); wait 10       #   entrar, la charla por radio de Raven)
    instance_exec(&RAVEN_RADIO)
  })
  start = cmds {
    if_else("$game_self_switches[[#{CANON}, #{SCENE_EV}, 'D']]", proc {   # reintento: directo a la pelea
      say "Raven: ¡Vamos, luchemos!"; script "pbBGMPlay('Duel'); pbBGSPlay('MGS tank engine', 85)"
    }, proc {
      script "MGTank.tank.moveto(#{OX + 16}, 7); MGTank.who = :raven; $game_self_switches[[#{CANON}, #{TANK_EV}, 'A']] = true; $game_map.need_refresh = true"
      script "MGCam.look(#{OX + 16}, 12, 1.2)"
      script "pbBGSPlay('MGS tank engine', 85)"                       # (el motor, mientras dura la pelea)
      move_nowait TANK_EV, [[:speed, 2]] + [:down] * 4; wait_moves
      say "Raven: Este es territorio de Raven."
      say "Raven: Alaska no es sitio para un Ekans... Y no te dejaré pasar."
      say "Raven: ¡Enviadle un mensaje!"
      script "MGCam.back(0.8)"
      script "pbSEPlay('MGS tank cannon', 100); MGMoveAnim.play(:EXPLOSION, #{TANK_EV}, $game_player.x, $game_player.y - 1); $game_screen.start_shake(7, 14, 12)"
      script "$game_player.instance_variable_set(:@direction_fix, true); $game_player.jump(0, 1)"   # (salta atras en el ultimo segundo)
      wait 16; script "$game_player.instance_variable_set(:@direction_fix, false)"
      script "MGCam.look(#{OX + 16}, 10, 0.8)"                                 # (otra vez Raven: su nombre, como en MGS1, justo antes)
      script 'MGIntro.location("VULCAN RAVEN", "Operaciones Especiales FOX-HOUND")'
      say "Raven: ¡Ja, ja, ja! Muy bien, tu sitio es el suelo. ¡Debes gatear por el suelo como el Ekans que eres!"
      script "MGTank.who = nil"; se "Door exit"                      # (se mete en el tanque)
      say "Raven: ¡Vamos, luchemos!"; script "pbBGMPlay('Duel')"    # (MGS1: "Duel", toda la pelea)
      script "MGCam.back(0.8)"
      script 'MGIntro.instructions(["Vulcan Raven te ataca con su tanque.", "Para detenerlo, pégate a él y pulsa el botón A para meter una granada por la escotilla."])'
    })
    script "MGTank.start"
    self_switch "C", true
  }
  finale = cmds {
    script "MGTank.stage(#{OX + 11}, 14)"                                    # (el tanque en su sitio; Snake a la izquierda: el tanque se va a la derecha)
    3.times do |k|                                                    # el tanque medio explota...
      script "MGMoveAnim.play(:EXPLOSION, #{TANK_EV}, #{OX + [16, 15, 17][k]}, #{[9, 10, 8][k]}); $game_screen.start_shake(8, 16, 14)"
    end
    se "Battle damage super"                                         # ...y el artillero sale despedido
    script "g = $game_map.events[#{GUNNER_EV}]; g.moveto(#{OX + 15}, 9); $game_self_switches[[#{CANON}, #{GUNNER_EV}, 'A']] = true; $game_map.need_refresh = true"
    script "g = $game_map.events[#{GUNNER_EV}]; g.through = true; g.jump(-2, 3)"; wait 24   # (cae a la izquierda: el tanque se va a la derecha)
    script "MGTank.crash"                                            # (y el tanque, por la nieve, hasta chocar a la derecha)
    script "pbBGSFade(1.5); $game_map.autoplay"                      # (se para el motor y vuelve la musica del mapa)
    switch SW_RAVEN, true                                            # (aparece su tarjeta a su lado; se cura al entrar en el almacen)
    self_switch "F", true
  }
  ev[SCENE_EV] = event(SCENE_EV, "Raven y el tanque", 0, 1, [
    page(trigger: 4, list: cmds { if_script("$game_player.y <= #{TRIGGER_ROW}") { self_switch "A", true } }),
    page(self_sw: "A", trigger: 3, list: start),
    page(self_sw: "C"),                                              # (el minijuego, en tanque.rb)
    page(self_sw: "G", trigger: 3, list: cmds {                      # el tanque ha acabado con Snake: GAME OVER; al continuar,
      %w[A C G].each { |c| self_switch c, false }; self_switch "D", true   #   la pelea otra vez, sin la presentacion
      script "pbStartOver(true)"
    }),
    page(self_sw: "B", trigger: 3, list: finale),
    page(self_sw: "F")])
  # la charla por radio: Raven, en la escotilla del tanque siniestrado, saca sus cuervos (salen de ella)
  CROWS.each do |id, sp|
    ev[id] = event(id, "Cuervo", *HATCH, [page(through: true), page(self_sw: "A", graphic: "Followers/#{sp}", dir: 6, through: true, on_top: true, step_anime: true)])
  end
end

# la charla por radio de Raven con su Jefe y Ocelot (MGS1), mientras Snake entra en el almacen (la primera vez, tras el
# tanque): Raven, asomado al tanque siniestrado, saca sus cuervos, que vuelan hasta la puerta por la que se ha ido Snake;
# al terminar de hablar vuelven con el. Despues, fundido a negro y Snake ya dentro, donde se cura (fin de la escena del jefe)
RAVEN_RADIO = proc {
  sw = ->(on) { CROWS.keys.map { |id| "$game_self_switches[[#{CANON}, #{id}, 'A']] = #{on}" }.join("; ") + "; $game_map.need_refresh = true" }
  move -1, [:through_on, :up, :through_off]; script "$game_player.transparent = true"   # (Snake entra por la puerta)
  script "MGCam.look(#{HATCH[0]}, #{HATCH[1]}, 1.2)"               # (Raven, centrado mientras habla)
  script "MGTank.who = :raven"; se "Door exit"                     # (asoma por la escotilla)
  say "Raven: Bien, Jefe. Espero que esté contento: tiene la tarjeta."
  CROWS.keys.zip(CROW_SPOTS).each do |id, xy|                      # saca sus Pokemon, uno a uno, cada uno a su casilla
    se "Battle throw"; wait 8
    script "$game_self_switches[[#{CANON}, #{id}, 'A']] = true; $game_map.need_refresh = true; Pokemon.play_cry(:#{CROWS[id]})"; wait 2
    script "MGFly.go({ #{id} => #{xy.inspect} }, 0.6, arc: 0.6)"; wait 6
  end
  fly = ->(spots, secs, arc) { "MGFly.go({ #{CROWS.keys.zip(spots).map { |id, xy| "#{id} => #{xy.inspect}" }.join(", ")} }, #{secs}, arc: #{arc})" }
  script fly.(CROW_DOOR, 1.8, 1.0)                                 # vuelan hacia la puerta del almacen...
  script fly.(CROW_GONE, 1.4, 0.5)                                 # ...y por encima de ella, hasta perderse
  say "Liquid: Jugaremos con él un ratito más."
  say "Raven: Sería conveniente no subestimarlo."
  say "Liquid: ¿Qué te ha parecido?"
  say "Raven: Es justo como dijo. Al luchar, está como poseído por un demonio. Como usted."
  say "Ocelot: ¿Lo ve? Ya se lo dije... Pero le mataré."
  say "Raven: General Iván. Oí decir que le quitó una mano además de la dignidad."
  say "Ocelot: ¡Mide tus palabras, brujo!"
  say "Raven: En la lengua de los sioux, «sioux» significa Ekans. Un Pokémon al que hay que temer."
  say "Ocelot: Ahora es mío. Cuando vuelva a verlo, me encargaré de él."
  say "Liquid: ¡Aún no! No le mates todavía..."
  say "Raven: Él y yo volveremos a combatir."
  say "Ocelot: ¿La predicción de siempre?"
  say "Raven: Sí. El Murkrow de mi cabeza está sediento de su sangre."
  script fly.(CROW_SPOTS, 2.4, 1.5)                                # vuelven con el
  script fly.([HATCH] * CROWS.size, 0.6, 0.3)
  se "Battle recall"; script sw.(false)
  wait 10; script "MGTank.who = nil"; se "Door exit"
  script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 12)"; wait 14
  switch SW_RADIO, true
  script "$game_player.transparent = false; MGCam.back(0.1)"; script "MGVial.boss_heal"   # (como en MGS1: al entrar, Snake se recupera)
  CANON_TO_ALMACEN.each { |cx, ax| if_script("$game_player.x == #{cx}") { transfer ALMACEN, ax, AP["arrive"][0][1], 8 } }   # ya dentro: el pasillo
  script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 12)"; wait 14
}
