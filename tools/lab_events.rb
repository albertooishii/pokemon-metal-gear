# Eventos del laboratorio de Otacon (mapa 96; MGS1 cap. 9-10). Las casillas salen de work/blocks/lab_points.json (python3 tools/blocks/lab_blocks.py).
# La salida al pasillo de los muertos del B2, los objetos (como en MGS1: racion en la salita, municion -> Poke Ball) y la escena del Ninja (cap. 9:
# presentacion, minijuego (ninja.rb), combate y final, con la llamada de Naomi y Campbell). La de Otacon (cap. 10), mas adelante
require_relative "evlib"
require_relative "hangar_events"          # item_ball
require_relative "almacen_events"         # NUKE_B2
require "json"
LAB = 96
SW_NINJA_DONE = 169                                              # el Ninja, vencido (huye): sigue la escena de Otacon
LAB_SC, LAB_NINJA, LAB_HAL = 20, 21, 22
LOCKERS_EV = [30, 31]                                # (los de ninja.rb: MGNinja::SCENE_EV, NINJA_EV)
HIDE_SPOTS = [[2, 4], [6, 3], [8, 3], [11, 3], [13, 4], [27, 4], [12, 11], [23, 11], [27, 9], [22, 13], [28, 15], [1, 12]]   # recovecos donde se
                                                                 #   esconde el Ninja (el primero, el de MGS1: entre la mesa y los servidores)
LP = JSON.parse(File.read("work/blocks/lab_points.json"))
LAB_B2_DOOR = JSON.parse(File.read("work/blocks/almacen_b2_points.json"))["doors"]["lab"]   # la puerta del laboratorio en el B2 (x, pie)

def lab_events
  ev = {}
  LP["exit"].each_with_index do |(x, y), i|                      # salida como en Pokemon: pulsando abajo desde el felpudo, a la puerta del B2
    ev[1 + i] = event(1 + i, "Salida", x, y + 1, [page(trigger: 1, list: cmds { door_exit NUKE_B2, LAB_B2_DOOR[0], LAB_B2_DOOR[1] + 1, 2 })])
  end
  ev[10] = item_ball(10, *LP["items"]["ration"], ":SUPERPOTION", 1)              # racion, en la salita de cristal
  LP["items"]["ammo"].each_with_index { |(x, y), k| ev[11 + k] = item_ball(11 + k, x, y, ":POKEBALL", 2) }   # municion
  LP["lockers"].each_with_index { |(x, y), k| ev[LOCKERS_EV[k]] = locker_event(LOCKERS_EV[k], x, y) }   # las dos taquillas (Hal, en la de la derecha)
  lab_ninja_scene(ev)
  ev
end

# El Ninja (MGS1, cap. 9): al entrar Snake, el Ninja, con el camuflaje optico, se acerca a Hal, tirado en el suelo junto a la taquilla
def lab_ninja_scene(ev)
  hx, hy = LP["hal"]; nx, ny = LP["ninja"]; ex, ey = LP["exit"][0]
  ev[LAB_NINJA] = event(LAB_NINJA, "Ninja", nx, ny, [page, page(graphic: "ninja", dir: 4, opacity: 90, switch: SW_B2_NINJA_GONE), page(switch: SW_NINJA_DONE)])
  ev[LAB_HAL] = event(LAB_HAL, "Otacon", hx, hy, [page, page(graphic: "otacon_suelo", dir: 2, switch: SW_B2_NINJA_GONE), page(self_sw: "A")])   # (A: en la taquilla)
  ev[LAB_SC] = event(LAB_SC, "Escena del Ninja", 0, 0, [page,
    page(trigger: 3, switch: SW_B2_NINJA_GONE, list: cmds {
      script "$PokemonGlobal.mg_entrance = [#{LAB}, #{ex}, #{ey}, 8]"   # (si cae contra el Ninja, CONTINUAR le deja en la entrada)
      if_else("$game_self_switches[[#{LAB}, #{LAB_SC}, 'D']]", proc {   # reintento (perdio el combate): directo a la pelea
        say "Ninja: ¡Ahora, dame el placer! ¡Hazme sentir vivo otra vez!"
      }, proc {
        script "MGDetour.walk($game_player, #{ex}, #{ey - 3}); $game_player.turn_up"   # (por el camino mas corto: venga de donde venga)
        script "MGCam.look(#{hx + 1}, #{hy + 1}, 1.2)"
        say "Hal: ¿Camuflaje óptico? ¿Quién es usted?"
        move LAB_NINJA, [[:opacity, 150], [:wait, 4], [:opacity, 210], [:wait, 4], [:opacity, 255]]   # (se hace visible delante de el)
        say "Ninja: ¿Dónde está mi amigo?"
        say "Hal: Pero... ¿de qué me está hablando?"
        script "MGCam.back(1.0)"
        script "MGDetour.walk($game_player, #{nx - 4}, #{ny + 2}); $game_player.turn_up"   # Snake entra por detras del Ninja
        say "Hal: ¿Y ahora?"
        move LAB_NINJA, [:turn_down]
        say "Ninja: ¡¡¡SNAKE!!!"
        say "Snake: ¡Tú eres ese Ninja!"
        say "Ninja: Te he estado esperando, Snake."
        say "Snake: Pero... ¿Quién eres?"
        say "Ninja: Ni enemigo ni amigo. Vengo de un mundo donde dichas palabras no tienen sentido... He eliminado todos los obstáculos. Ahora tú y yo lucharemos a muerte."
        say "Snake: ¿Qué es lo que quieres?"
        say "Ninja: He esperado mucho tiempo este día. Ahora quiero disfrutar del momento."
        say "Hal: ¿Qué... qué les pasa a estos? Es como uno de mis cómics japoneses."
        say "Ninja: No tiene nada que ver con la venganza. Una lucha a muerte contigo. Solamente así hallará paz mi alma. Te mataré... o tendrás que matarme. Me da del todo igual."
        script "$game_map.events[#{LAB_HAL}].instance_variable_set(:@character_name, 'otacon')"   # Hal, de un salto, a la taquilla
        move LAB_HAL, [[:speed, 5], :up, :turn_up]
        script "MGLocker.npc_enter(#{LAB_HAL}, #{LOCKERS_EV[1]}); $game_self_switches[[#{LAB}, #{LAB_HAL}, 'A']] = true; $game_map.need_refresh = true"   # (en la de la derecha)
        say "Ninja: ¡Ja! Bien... Puede mirar desde ahí dentro."
        say "Snake: Le necesito. Ni se te ocurra tocarle."
        say "Ninja: ¡Ahora, dame el placer! ¡Hazme sentir vivo otra vez!"
        script 'MGIntro.instructions(["El Ninja salta sobre ti: la casilla donde va a caer se marca en rojo. ¡Apártate!", "Cuando cae, se queda un momento quieto: ponte a su lado, mírale y pulsa el botón A para golpearle.", "Después se hará invisible y se esconderá. Las gafas térmicas te ayudarán a encontrarlo.", "Tres golpes en cada parte y empezará el combate Pokémon."])'
      })
      script "MGNinja.start(#{HIDE_SPOTS.inspect})"
      self_switch "A", true
    }),
    page(self_sw: "A", trigger: 4, list: cmds { if_script("!MGNinja.active?") { self_switch "A", false } }),   # (partida cargada a medias: se rearma)
    # le ha golpeado seis veces: el combate
    page(self_sw: "B", trigger: 3, list: cmds {
      script "$game_map.events[#{LAB_NINJA}].opacity = 255"
      script 'setBattleRule("midbattleScript", { "AfterSendOut_foe" => "Más... ¡Más! Eso es, lo recuerdo, ese golpe... ¿Lo recuerdas, Snake? ¿El sabor de la batalla?", "AfterLastSendOut_foe" => "¡Dame más fuerte!" })'
      if_else('TrainerBattle.start(:NINJA, "Ninja")', proc { self_switch "E", true },
              proc { self_switch "B", false; self_switch "A", false; self_switch "D", true })   # (si pierde: la pelea vuelve a empezar)
    }),
    # despues del combate: el Ninja enloquece y huye; la llamada de Naomi y Campbell (Gray Fox)
    page(self_sw: "E", trigger: 3, list: cmds {
      script "$game_map.autoplay"
      script "$game_map.events[#{LAB_NINJA}].opacity = 255"
      say "Ninja: Eres fuerte, Snake... ¿Ya me recuerdas ahora?"
      say "Snake: ¡No es posible! Te mataron en Zanzíbar."
      script "$game_screen.start_shake(6, 14, 30)"
      say "Ninja: ¡¡Aaaaaaagh!!"
      say "Snake: ¡¿Qué?! ¡Otra vez no!"
      say "Ninja: La... la medicina..."
      3.times { se "Player bump"; script "$game_screen.start_shake(4, 16, 6)"; wait 10 }   # (se golpea la cabeza contra el suelo)
      say "Snake: ¿Qué está pasando?"
      say "Ninja: Yo... yo... estoy... muriendo..."
      wait 40
      whisper "Hal", "¿Ya se ha acabado?"
      script "$game_screen.start_shake(5, 14, 12)"; say "Ninja: ¡¡Aaaaaaaaagh!!"   # (y vuelve a reaccionar: sale corriendo entre gritos)
      script "MGScene.vanish(#{LAB_NINJA}, 0.8)"
      switch SW_NINJA_DONE, true
      wait 20
      say "Snake: Se le ha caído algo..."
      script "pbReceiveItem(:TM65)"
      script "MGVial.boss_heal"
      script 'MGCodec.open(:naomi, "140.85")'
      say "Snake: Gray Fox... Coronel, ese Ninja es Gray Fox. No hay duda de ello. Usted mejor que nadie debería saber que murió en Zanzíbar..."
      say "Naomi: No, debería haber muerto, pero no fue así."
      say "Campbell: ¡¿Qué?!"
      say "Naomi: Ocurrió antes de unirme al personal médico de FOX-HOUND. Estaban usando un soldado para sus experimentos genéticos. Mi predecesor, el Dr. Clark, estaba al mando."
      say "Naomi: Para las pruebas, decidieron utilizar el cadáver de un soldado que fue recuperado tras la caída de Zanzíbar..."
      say "Snake: ¿Y ese era Gray Fox?"
      say "Campbell: ¡Pero ya estaba muerto!"
      say "Naomi: Sí, pero lo revivieron. Le colocaron un prototipo de exoesqueleto y le mantuvieron drogado durante cuatro años, mientras experimentaban con él. Los soldados Genoma actuales nacieron de esos experimentos."
      say "Campbell: Es lo más repugnante que he oído..."
      say "Snake: Naomi, ¿por qué no nos hablaste de esto antes?"
      say "Naomi: ... Porque es información confidencial."
      say "Campbell: Naomi, ¿y qué ocurrió después con Gray Fox?"
      say "Naomi: El informe dice que murió en una explosión en el laboratorio, hace dos años."
      say "Snake: Por lo que sé, él no sabía en absoluto quién era. Pero parece que quiere luchar conmigo a muerte... y volverá a probar. Lo sé."
      say "Naomi: ¿Lucharás otra vez, hasta que lo mates?"
      say "Snake: Preferiría que no, pero quizás es lo que quiere..."
      say "Naomi: ..."
      script "MGCodec.close"
      self_switch "F", true
    }),
    page(self_sw: "F")])
end
