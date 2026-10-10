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
  NP["door"].each_with_index do |(x, y), i|                      # la puerta del Almacen de Cabezas Nucleares (la zona siguiente)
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
  raven_events(ev)
  ev[30] = buried_item(30, 11, 53, ":SUPERPOTION")
  ev[31] = buried_item(31, 20, 48, ":CHAFFGRENADE")
  ev[32] = buried_item(32, 7, 44, ":SUPERPOTION")
  ev[33] = item_ball(33, 23, 9, ":SUPERPOTION")                  # junto al deposito (MGS1: racion y chaff)
  ev[34] = item_ball(34, 28, 13, ":CHAFFGRENADE", 2)
  ev
end

# Vulcan Raven y su tanque (MGS1, cap. 7; tanque.rb). Al llegar al campo nevado aparece el tanque, Raven se presenta y le
# dispara un aviso; despues, el minijuego del tanque; con tres granadas el artillero sale volando y empieza el combate.
# Ganado: Raven le da la MT89 (Ida y Vuelta) y Snake coge la tarjeta del artillero. Si pierde, al volver a entrar la
# pelea empieza otra vez sin la presentacion (interruptor D).
TANK_EV, RAVEN_EV, SCENE_EV, GUNNER_EV = 40, 42, 41, 43
TRIGGER_ROW = 36                                                 # al llegar aqui (subiendo desde las rocas)
def raven_on(on) = "e = $game_map.events[#{RAVEN_EV}]; $game_self_switches[[#{CANON}, #{RAVEN_EV}, 'A']] = #{on}; $game_map.need_refresh = true"
def raven_events(ev)
  ev[TANK_EV] = event(TANK_EV, "Tanque", 16, 11, [page(through: true), page(self_sw: "A", through: true)])   # (lo dibuja tanque.rb)
  ev[RAVEN_EV] = event(RAVEN_EV, "Raven", 16, 9, [page(through: true), page(self_sw: "A", graphic: "raven", dir: 2, through: true, on_top: true)])   # (de pie sobre la torreta)
  ev[GUNNER_EV] = event(GUNNER_EV, "Artillero", 19, 12, [page(through: true),
                                                         page(self_sw: "A", graphic: "genome_down", dir: 2, list: cmds { say "Está inconsciente." })])
  start = cmds {
    script "$PokemonGlobal.mg_entrance = [#{CANON}, 16, #{TRIGGER_ROW + 2}, 8]"   # (si cae, CONTINUAR le deja aqui)
    if_else("$game_self_switches[[#{CANON}, #{SCENE_EV}, 'D']]", proc {   # reintento: directo a la pelea
      say "Raven: ¡Vamos, luchemos!"
    }, proc {
      script "MGTank.tank.moveto(16, 7); $game_self_switches[[#{CANON}, #{TANK_EV}, 'A']] = true; $game_map.need_refresh = true"
      script "MGCam.look(16, 12, 1.2)"
      se "MGS alert"
      move_nowait TANK_EV, [[:speed, 2]] + [:down] * 4; wait_moves
      say "???: Este es territorio de Raven."
      script raven_on(true)
      wait 10
      script 'MGIntro.location("VULCAN RAVEN", "Operaciones Especiales FOX-HOUND")'
      say "Raven: Alaska no es sitio para un Ekans... Y no te dejaré pasar."
      say "Raven: ¡Enviadle un mensaje!"
      script "MGCam.back(0.8)"
      script "MGMoveAnim.play(:EXPLOSION, #{TANK_EV}, $game_player.x, $game_player.y - 1); $game_screen.start_shake(7, 14, 12)"
      script "$game_player.instance_variable_set(:@direction_fix, true); $game_player.jump(0, 1)"   # (salta atras en el ultimo segundo)
      wait 16; script "$game_player.instance_variable_set(:@direction_fix, false)"
      say "Raven: ¡Ja, ja, ja! Muy bien, tu sitio es el suelo. ¡Debes gatear por el suelo como el Ekans que eres!"
      script raven_on(false)
      say "Raven: ¡Vamos, luchemos!"
      script 'MGIntro.instructions(["Lejos del tanque, su cañón te apunta. Cuando veas el marcador, ¡apártate!", "Una granada chaff lo deja ciego un rato, y las rocas te cubren.", "Cerca del tanque el cañón no te alcanza, pero el artillero te dispara si estás delante.", "Ponte a un lado o detrás y pulsa el botón A para meter una granada por la escotilla. Con tres bastará."])'
    })
    script "MGTank.start"
    self_switch "C", true
  }
  battle = cmds {
    se "Battle damage super"                                        # el artillero sale volando y cae en la nieve
    script "t = MGTank.tank; g = $game_map.events[#{GUNNER_EV}]; g.moveto(t.x + 1, t.y - 2); g.through = true; $game_self_switches[[#{CANON}, #{GUNNER_EV}, 'A']] = true; $game_map.need_refresh = true"
    script "g = $game_map.events[#{GUNNER_EV}]; g.through = true; g.jump(2, 3)"; wait 24
    script raven_on(true) + "; e.moveto(MGTank.tank.x, MGTank.tank.y - 2)"
    say "Raven: ¡Ja, ja, ja! Eres bueno, Ekans. Pero aún no has visto a mis cuervos."
    script 'setBattleRule("weather", :Hail)'                         # (nieve: la de la 9.a generacion, no hace dano)
    if_else('TrainerBattle.start(:RAVEN, "Raven")', proc { self_switch "E", true },
            proc { script raven_on(false) + "; $game_self_switches[[#{CANON}, #{GUNNER_EV}, 'A']] = false"   # (todo como antes de la pelea)
                   %w[B A C].each { |c| self_switch c, false }; self_switch "D", true })
  }
  after = cmds {
    script "MGTank.stage(#{GUNNER_EV}, 19, 14)"                      # (cada uno en su sitio)
    script raven_on(true) + "; e.moveto(16, 9)"
    say "Raven: ¡Ja, ja, ja! Al luchar estás como poseído por un demonio. Los cuervos y yo lo hemos visto."
    say "Raven: Toma. Los cuervos van y vuelven... como esta técnica."
    script "pbReceiveItem(:TM89)"
    say "Raven: Tú y yo volveremos a combatir. El cuervo de mi frente lo ha visto."
    script raven_on(false); se "Door exit"                           # (vuelve a meterse en el tanque)
    move -1, [:up]                                                   # el artillero: la tarjeta
    say "Snake: El soldado llevaba una tarjeta..."
    script "pbReceiveItem(:KEYCARD3)"
    switch SW_RAVEN, true
    script "MGVial.boss_heal"                                        # (como en MGS1, al acabar la escena del jefe)
    self_switch "F", true
  }
  ev[SCENE_EV] = event(SCENE_EV, "Raven y el tanque", 0, 1, [
    page(trigger: 4, list: cmds { if_script("$game_player.y <= #{TRIGGER_ROW}") { self_switch "A", true } }),
    page(self_sw: "A", trigger: 3, list: start),
    page(self_sw: "C"),                                              # (el minijuego, en tanque.rb)
    page(self_sw: "B", trigger: 3, list: battle),
    page(self_sw: "E", trigger: 3, list: after),
    page(self_sw: "F")])
end
