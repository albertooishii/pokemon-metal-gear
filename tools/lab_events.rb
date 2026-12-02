# Eventos del laboratorio de Otacon (mapa 96; MGS1 cap. 9-10). Las casillas salen de work/blocks/lab_points.json (python3 tools/blocks/lab_blocks.py).
# La salida al pasillo de los muertos del B2, los objetos (como en MGS1: racion en la salita, municion -> Poke Ball) y la escena del Ninja (cap. 9:
# presentacion, minijuego (ninja.rb), combate y final, con la llamada de Naomi y Campbell). Y la de Otacon (cap. 10, LAB_OTA).
require_relative "evlib"
require_relative "hangar_events"          # item_ball
require_relative "almacen_events"         # NUKE_B2
require_relative "almacen_b1_events"      # SW_B1O_MERYL
require "json"
LAB = 96
SW_NINJA_DONE = 169                                              # el Ninja, vencido (huye): sigue la escena de Otacon
LAB_SC, LAB_NINJA, LAB_HAL = 20, 21, 22
LOCKERS_EV = [30, 31]
LAB_OTA = 23                                                     # la escena de Otacon                                # (los de ninja.rb: MGNinja::SCENE_EV, NINJA_EV)
LAB_CHAIR = 24                                                   # el respaldo de la silla de la derecha, por delante de Otacon sentado
LAB_PEE = 19                                                     # la mancha de Hal (tools/otacon_mancha.py), en la casilla de debajo de el
HIDE_SPOTS = [[2, 4], [6, 3], [8, 3], [11, 3], [13, 4], [27, 4], [12, 11], [23, 11], [27, 9], [22, 13], [28, 15], [1, 12]]   # recovecos donde se
                                                                 #   esconde el Ninja (el primero, el de MGS1: entre la mesa, hoy las maquinas, y los servidores)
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
  lab_otacon_vr(ev)
  { 2 => "MGFossil.use", 3 => "MGFossil.use", 4 => "MGForms.use", 5 => "MGForms.use" }.each_with_index do |(x, call), k|   # las maquinas
    ev[41 + k] = event(41 + k, call.start_with?("MGFossil") ? "Maquina de fosiles" : "Maquina de formas", x, 4, [page(list: cmds { script call })])   # (de
  end                                                                                       #   la salita: se usan desde delante, mirando hacia ellas)
  ev
end

# Posjuego (el autor): Otacon, en su laboratorio, junto a sus monitores. Con el final de Meryl se quedo en la base y Snake va a rescatarle:
# esperando, se entretuvo montando el simulador de VR; con el de Otacon, ha vuelto a por sus cosas y se lo ensena. A: ya hablado (MGPause
# deja de dar el aviso). Despues, las VR Missions (MGVR, vr.rb; docs/ideas.md): se entra tumbandose en la camilla del casco (MGVR.bed),
# pegada a la derecha de la L invertida; Otacon, donde estaba la silla de la izquierda (el autor)
SW_GAME_CLEARED, SW_OTACON_END = 264, 198                                # (el juego, completado; 198: Snake se rindio en la tortura: el final
LAB_OTA_VR = 40                                                         #   de Otacon)
LAB_BED = 46                                                            # (la camilla de la VR, de 2x3: 46 y, en las otras dos de arriba, 47-49)
def lab_otacon_vr(ev)
  cx, cy = LP["otacon_vr"]                                              # (Otacon, donde estaba la silla de la izquierda: el autor)
  bx, by = LP["bed"]                                                    # (la camilla, en vertical, a la derecha de Otacon: el autor)
  vr = [                                                                 # (la Liga que no hay en Shadow Moses: el autor)
    "Otacon: En una isla como esta no hay Liga, ni gimnasios, ni entrenadores de verdad. Solo soldados que combaten con Pokémon porque se lo ordenan.",
    "Otacon: Pero ArmsTech guardaba en sus servidores los combates de los mejores: los campeones de la Liga de cada región, movimiento a movimiento.",
    "Otacon: Los estudiaban para entrenar a los Genoma. Ya sabes: todo lo que toca ArmsTech acaba siendo un arma.",
    "Otacon: Con esos datos he montado un simulador de realidad virtual: las VR Missions. Cuatro ligas de cinco combates, con su campeón al final, como una Liga de verdad.",
    "Otacon: Con tu equipo tal cual. Y si ganas una, entras en el Salón de la Fama... Seguramente el único que hay en toda Alaska."]
  camo = proc {                                                          # (y le da su petate, con su camuflaje optico dentro, como al acabar MGS1:
    say "Otacon: Ah, y toma esto: tu petate, con tus trajes."   #   uno mas de sus trajes, MGOutfit; el autor)
    say "Otacon: Y te he metido dentro mi camuflaje óptico. Ahora que la base está vacía, ya no lo necesito. A ti te vendrá mejor."
    script "pbReceiveItem(:OUTFITBAG)"
  }
  ev[LAB_OTA_VR] = event(LAB_OTA_VR, "Otacon", cx, cy, [page, page(graphic: "otacon", dir: 2, switch: SW_GAME_CLEARED, list: cmds {
    if_else("!$game_self_switches[[#{LAB}, #{LAB_OTA_VR}, 'A']]", proc {
      script "$game_map.events[#{LAB_OTA_VR}].turn_toward_player"
      if_else("$game_switches[#{SW_OTACON_END}]", proc {
        say "Otacon: ¡Snake! Ahora que todo está a salvo, he vuelto a por mis cosas."
        say "Otacon: Y a terminar algo que dejé a medias... Mira esto."
        vr.each { |l| say l }
        say "Snake: ¿Un simulador? ¿Para qué?"
        say "Otacon: Para que no pierdas la forma ahora que se ha acabado todo. Cuando quieras, Snake: aquí lo tienes."
        instance_exec(&camo)
      }, proc {
        say "Otacon: ¡Snake! ¡Has venido! Sabía que no te olvidarías de mí..."
        say "Snake: El Coronel me dijo que seguías aquí. ¿Estás bien?"
        say "Otacon: Sí... Con la base vacía, nadie vino a por mí. Y, para no volverme loco esperando, me puse a trabajar."
        vr.each { |l| say l }
        say "Snake: Así que te has estado entreteniendo mientras venía a rescatarte."
        say "Otacon: ¡Eh! Alguien tenía que hacer algo útil... Cuando quieras, pruébalo, Snake."
        instance_exec(&camo)
      })
      say "Otacon: Para entrar, túmbate en la camilla de ahí, la de las gafas. Yo me encargo del resto."
      self_switch "A", true
    }, proc { script "$game_map.events[#{LAB_OTA_VR}].turn_toward_player"; say "Otacon: Cuando quieras, túmbate en la camilla, Snake. El simulador está listo." })
  })])
  # la camilla de la VR (tools/camilla_vr.py: el catre del B1, de 2x3, con la manta turquesa y el casco): tras acabar el juego; su dibujo,
  # en la casilla de abajo a la izquierda, centrado entre las dos; Snake se tumba y entra al simulador (MGVR.bed, vr.rb)
  # (bloquea sus dos filas de arriba; la de abajo, la de sus pies, se pisa con Snake delante, tapandola: el autor. Por eso su evento va en
  # la fila de en medio, con el dibujo 32 px mas abajo: asi Snake, en la de abajo, va por encima)
  ev[LAB_BED] = event(LAB_BED, "Camilla offset(16,32)", bx, by + 1, [page, page(graphic: "camilla_vr", step_anime: true, through: false, switch: SW_GAME_CLEARED,
                      list: cmds { script "MGVR.bed" })])
  [[1, 1], [0, 0], [1, 0]].each_with_index do |(dx, dy), k|             # (sus otras casillas bloqueadas: tambien se usa desde ellas)
    ev[LAB_BED + 1 + k] = event(LAB_BED + 1 + k, "Camilla", bx + dx, by + dy, [page, page(graphic: "door_block", switch: SW_GAME_CLEARED, through: false,   # (sin dibujo no
                                                                                          list: cmds { script "MGVR.bed" })])   #   bloquearian)
  end
end

# El Ninja (MGS1, cap. 9): al entrar Snake, el Ninja, con el camuflaje optico, se acerca a Hal, tirado en el suelo junto a la taquilla
def lab_ninja_scene(ev)
  hx, hy = LP["hal"]; nx, ny = LP["ninja"]; ex, ey = LP["exit"][0]
  ev[LAB_NINJA] = event(LAB_NINJA, "Ninja", nx, ny, [page, page(graphic: "ninja", dir: 8, opacity: 90, switch: SW_B2_NINJA_GONE), page(switch: SW_NINJA_DONE)])
  ev[LAB_HAL] = event(LAB_HAL, "Otacon", hx, hy, [page, page(graphic: "otacon_suelo", dir: 2, switch: SW_B2_NINJA_GONE), page(self_sw: "A"),   # (A: en la taquilla;
                                                  page(switch: SW_NINJA_DONE), page(switch: SW_B1O_MERYL)])   #   sale en su escena y se va con el camuflaje)
  ev[LAB_CHAIR] = event(LAB_CHAIR, "Respaldo", *LP["chair"], [page(graphic: "silla_lab", through: true)])
  ev[LAB_PEE] = event(LAB_PEE, "Charco", hx, hy - 1, [page(through: true), page(graphic: "otacon_mancha", dir: 8, through: true, self_sw: "A")])
  ev[LAB_SC] = event(LAB_SC, "Escena del Ninja", 0, 0, [page,
    page(trigger: 3, switch: SW_B2_NINJA_GONE, list: cmds {
      script "$PokemonGlobal.mg_entrance = [#{LAB}, #{ex}, #{ey}, 8]"   # (si cae contra el Ninja, CONTINUAR le deja en la entrada)
      script "pbBGMStop"                                              # (en silencio hasta la pelea, que va con "Duel": MGNinja.start; las voces del
                                                                      #   fantasma, «Voices of a Ghost», suenan antes, desde la camara estanca: almacen_b2_events.rb)
      if_else("$game_self_switches[[#{LAB}, #{LAB_SC}, 'D']]", proc {   # reintento (perdio el combate): directo a la pelea
        say "Ninja: ¡Ahora, dame el placer! ¡Hazme sentir vivo otra vez!"
      }, proc {
        # los tres en la columna pegada a la salita (x 8): Hal arriba, contra la pared; el Ninja debajo; Snake llega desde la esquina
        script "MGDetour.walk($game_player, $game_player.x, 12, 2); MGDetour.walk($game_player, #{hx - 1}, 12, 2); $game_player.turn_up"   # (sigiloso: recto hacia arriba y,
                                                                  #   rodeando la salita, hasta su esquina, mirando hacia arriba)
        script "MGCam.look(#{hx}, #{hy + 1}, 1.2)"
        move_nowait LAB_HAL, [:dir_fix_on, [:speed, 2], :up, [:wait, 10], :up]   # Hal, sentado en el suelo, se arrastra de espaldas hasta la pared
        move_nowait LAB_NINJA, [[:speed, 2], [:wait, 8], :up, :up]        #   y el Ninja, con el camuflaje, va a por el (le deja un paso)
        whisper "Hal", "Ah... aah... N-no... no, no, no..."               # (gimotea bajito mientras retrocede: letra pequena)
        wait_moves
        wait 20
        move LAB_NINJA, [[:opacity, 150], [:wait, 4], [:opacity, 210], [:wait, 4], [:opacity, 255]]   # (se hace visible delante de el)
        script "MGTalkHop.cast('Hal' => #{LAB_HAL}, 'Ninja' => #{LAB_NINJA})"   # (saltito al hablar: saltito.rb)
        say "Hal: ¿Camuflaje óptico? ¿Quién es usted?"
        move LAB_NINJA, [[:wait, 10], :up]                                # el ultimo paso: Hal, muerto de miedo, se mea encima
        whisper "Hal", "Hiii... hiii..."
        script "$game_map.events[#{LAB_PEE}].instance_variable_set(:@character_name, 'otacon_mancha')"   # (la mancha crece
        move LAB_PEE, [:through_on, :turn_down, [:wait, 10], :turn_left, [:wait, 10], :turn_right, [:wait, 10], :turn_up]   #   y ahi se queda)
        script "$game_self_switches[[#{LAB}, #{LAB_PEE}, 'A']] = true; $game_map.need_refresh = true"
        wait 20
        say "Ninja: ¿Dónde está mi amigo?"
        script "MGCam.back(1.0)"
        script "MGDetour.walk($game_player, #{hx}, #{hy + 2}); $game_player.turn_up"   # Snake se acerca por detras del Ninja (queda a una casilla)
        say "Hal: Pero... ¿de qué me está hablando?"
        say "Hal: ¿Y ahora?"
        move LAB_NINJA, [:turn_down]
        say "Ninja: ¡¡¡SNAKE!!!"
        say "Snake: ¡Tú eres ese Ninja!"
        say "Ninja: Te he estado esperando, Snake."
        say "Snake: Pero... ¿Quién eres?"
        script 'MGIntro.location("CYBORG NINJA")'                         # su nombre en pantalla, como Ocelot
        say "Ninja: Ni enemigo ni amigo. Vengo de un mundo donde dichas palabras no tienen sentido... He eliminado todos los obstáculos. Ahora tú y yo lucharemos a muerte."
        say "Snake: ¿Qué es lo que quieres?"
        say "Ninja: He esperado mucho tiempo este día. Ahora quiero disfrutar del momento."
        say "Hal: ¿Qué... qué les pasa a estos? Es como uno de mis cómics japoneses."
        say "Ninja: No tiene nada que ver con la venganza. Una lucha a muerte contigo. Solamente así hallará paz mi alma. Te mataré... o tendrás que matarme. Me da del todo igual."
        # Hal se levanta, da un paso despacito y sale corriendo, gritando, a la taquilla de la derecha
        script "$game_map.events[#{LAB_HAL}].instance_variable_set(:@character_name, 'otacon')"
        move LAB_HAL, [:dir_fix_off, :turn_down, [:wait, 12], [:speed, 2], :down, [:wait, 6]]
        move_nowait LAB_HAL, [[:speed, 5], :right, :right, :turn_up]
        say "Hal: ¡¡Waaaaaaaaahhh!!"
        wait_moves
        script "MGLocker.npc_enter(#{LAB_HAL}, #{LOCKERS_EV[1]}); $game_self_switches[[#{LAB}, #{LAB_HAL}, 'A']] = true; $game_map.need_refresh = true"
        say "Ninja: ¡Ja! Bien... Puede mirar desde ahí dentro."
        say "Snake: Le necesito. Ni se te ocurra tocarle."
        say "Ninja: ¡Ahora, dame el placer! ¡Hazme sentir vivo otra vez!"
        script 'MGIntro.instructions(["El Ninja te ataca.", "Golpéale con el botón A hasta que pare."])'
      })
      script "MGNinja.start(#{HIDE_SPOTS.inspect})"
      self_switch "A", true
    }),
    page(self_sw: "A", trigger: 4, list: cmds { if_script("!MGNinja.active?") { self_switch "A", false } }),   # (partida cargada a medias: se rearma)
    # le ha golpeado seis veces: el combate
    page(self_sw: "B", trigger: 3, list: cmds {
      script "$game_map.events[#{LAB_NINJA}].opacity = 255"
      script 'setBattleRule("midbattleScript", { "TargetWeakToMove_foe" => "Más... ¡Más! Eso es, lo recuerdo, ese golpe...", "LastTargetHPLow_foe" => "¿Lo recuerdas, Snake? ¿El sabor de la batalla? ¿El choque de huesos y nervios?" })'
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
      bang = proc { se "Player bump"; script "$game_screen.start_shake(6, 18, 30)" }   # (se golpea la cabeza contra el suelo: todo vibra
      bang.call; say "Ninja: La... la medicina..."                     #   cada vez que habla)
      bang.call; wait 10; bang.call
      say "Snake: ¿Qué está pasando?"
      bang.call; say "Ninja: Yo... yo... estoy... muriendo..."
      bang.call; wait 30
      whisper "Hal", "¿Ya se ha acabado?"
      script "$game_screen.start_shake(5, 14, 12)"; say "Ninja: ¡¡Aaaaaaaaagh!!"   # (y vuelve a reaccionar: sale corriendo entre gritos)
      run_out LAB_NINJA, ex, ey, speed: 6
      switch SW_NINJA_DONE, true
      wait 20
      say "Snake: Se le ha caído algo..."
      script "pbReceiveItem(:TM65)"                                     # (los Pokemon se curan al acabar la escena de Otacon, cuando se va)
      script 'MGCodec.open(:campbell, "140.85")'                      # (el Coronel; Naomi, cuando habla ella)
      say "Snake: Gray Fox... Coronel, ese Ninja es Gray Fox. No hay duda de ello. Usted mejor que nadie debería saber que murió en Zanzíbar..."
      say "Naomi: No, debería haber muerto, pero no fue así."
      say "Campbell: ¡¿Qué?!"
      say "Naomi: Ocurrió antes de unirme al personal médico de FOX-HOUND. Estaban usando un soldado para sus experimentos genéticos."
      say "Campbell: No sabía nada de eso."
      say "Naomi: Ocurrió justo al retirarse usted... Mi predecesor, el Dr. Clark, estaba al mando."
      say "Snake: ¿Dr. Clark?"
      say "Naomi: Sí. Él inició el proyecto de terapia genética."
      say "Snake: ¿Y dónde está ahora?"
      say "Naomi: Murió en una explosión en el laboratorio hace dos años."
      say "Snake: ¿Y qué hay de ese soldado?"
      say "Naomi: Por lo visto, para las pruebas, decidieron utilizar el cadáver de un soldado que fue recuperado tras la caída de Zanzíbar..."
      say "Snake: ¿Y ese era Gray Fox?"
      say "Campbell: ¡Pero ya estaba muerto!"
      say "Naomi: Sí, pero lo revivieron. Le colocaron un prototipo de exoesqueleto y le mantuvieron drogado durante cuatro años, mientras experimentaban con él. Los soldados Genoma actuales nacieron de esos experimentos."
      say "Campbell: Es lo más repugnante que he oído..."
      say "Naomi: Lo utilizaron para probar todo tipo de técnicas genéticas."
      say "Snake: Naomi, ¿por qué no nos hablaste de esto antes?"
      say "Naomi: ... Porque es información confidencial."
      say "Snake: ¿Es esa la única razón?"
      say "Campbell: Naomi, ¿y qué ocurrió después con Gray Fox?"
      say "Naomi: El informe dice que murió en la explosión."
      say "Snake: Por lo que sé, él no sabía en absoluto quién era. Pero parece que quiere luchar conmigo a muerte... y volverá a probar. Lo sé."
      say "Naomi: ¿Lucharás otra vez, hasta que lo mates?"
      say "Snake: Preferiría que no, pero quizás es lo que quiere..."
      say "Naomi: ..."
      script "MGCodec.close"
      self_switch "F", true
    }),
    page(self_sw: "F")])
  lab_otacon_scene(ev)
end

# Otacon (MGS1, cap. 10): sale de la taquilla; Metal Gear lleva cabezas nucleares; la llamada a Meryl (el hilo musical); la tarjeta de
# nivel 4; y, licencia nuestra, el aro de megaevolucion prototipo de ArmsTech y la megapiedra del inicial (megaevolucion.rb). Como en MGS1,
# la charla salta a imagenes: Rex en el recuerdo amarillento (MGFlash), pruebas nucleares e Hiroshima (MGReel, tools/clips.py), Meryl
# contoneandose camino del ascensor y la japanimacion; y, entre una y otra, Snake y Hal aparecen en otro rincon del laboratorio. Al final
# se pone el camuflaje optico y se va corriendo; deja su frecuencia (141.12): empieza la vuelta al B1 (SW_B1O_MERYL)
LAB_CLIPS = "game/Graphics/Pictures/clips/"
def lab_otacon_scene(ev)
  lx, ly = LP["lockers"][1]
  # donde se colocan en cada parte (Hal, Snake: x, y, direccion), mientras la pantalla esta en el recuerdo o en las imagenes (junto a los
  # monitores: Hal sentado en la silla, de espaldas, detras del respaldo; Snake a su derecha; tras Meryl, se levanta)
  spots = { locker: [[lx, ly + 1, 2], [lx, ly + 2, 8]], monitors: [[*LP["chair"], 8], [LP["chair"][0] + 1, LP["chair"][1], 4]], servers: [[3, 6, 4], [3, 8, 8]] }
  ota = ->(on) { "$game_map.events[#{LAB_HAL}].opacity = #{on ? 50 : 255}" }   # (el camuflaje optico: casi transparente, como el Ninja)
  ev[LAB_OTA] = event(LAB_OTA, "Escena de Otacon", 0, 1, [page,
    page(trigger: 3, switch: SW_NINJA_DONE, list: cmds {
      seat = ->(on) { "$game_map.events[#{LAB_HAL}].instance_variable_set(:@mg_rise, #{on ? -8 : 0})" }   # (sentado: un poco mas arriba, charcos.rb)
      place = proc { |k| (h, sn = spots[k]); script "e = $game_map.events[#{LAB_HAL}]; e.moveto(#{h[0]}, #{h[1]}); e.turn_generic(#{h[2]}); $game_player.moveto(#{sn[0]}, #{sn[1]}); $game_player.turn_generic(#{sn[2]})"; script seat.(k == :monitors) }
      reel = proc { |*clips| ok = clips.select { |c| Dir.exist?(LAB_CLIPS + c) }; script "MGReel.play(#{ok.inspect})" if ok.any? }   # (los que ya estan)
      script "MGDetour.walk($game_player, #{lx}, #{ly + 2}); $game_player.turn_up"
      say "Snake: ¿Cuánto tiempo se va a quedar ahí?"
      say "Hal: ¿Uh?... ¿Es usted uno de ellos?"
      say "Snake: No, no lo soy. Siempre trabajo solo."
      say "Hal: ¿Solo? ¿También es un Otaku?"
      say "Snake: Venga, salga. No podemos quedarnos aquí."
      script "MGLocker.npc_exit(#{LAB_HAL}, #{LOCKERS_EV[1]}, 'otacon')"
      say "Hal: Su uniforme es diferente al de ellos."
      say "Snake: Usted es el ingeniero jefe de Metal Gear, Hal Emmerich, ¿no?"
      say "Hal: ¿Me conoce?"
      script 'MGIntro.location("HAL EMMERICH", "Ingeniero jefe de Metal Gear")'   # su nombre en pantalla, como el de los demas
      say "Snake: Oí hablar de usted a Meryl."
      say "Hal: Ah, ¿y ha venido a rescatarme?"
      say "Snake: No, lo siento. Hay algo que tengo que hacer primero."
      say "Hal: Oh, bien... Al menos no es uno de ellos..."
      move LAB_HAL, [[:speed, 2], :left, [:wait, 6], :right, :turn_down]   # (da unos pasos: cojea)
      say "Snake: ¿Uh? ¿Está herido?"
      say "Hal: Estoy bien. Solo me torcí el tobillo cuando trataba de escapar."
      say "Snake: Bien, si solo es eso no hay de qué preocuparse. Necesito información sobre Metal Gear. ¿Para qué está diseñado realmente?"
      say "Hal: Es un EDM móvil, un equipo de defensa de misiles. Diseñado para derribar misiles nucleares... solo en misiones defensivas, claro."
      script "$game_screen.start_shake(4, 12, 10)"                      # (Snake le agarra de la bata)
      say "Snake: ¡Falso! ¡Ya sé que Metal Gear no es más que un mortífero artilugio móvil con capacidad nuclear!"
      say "Hal: ¿Nuclear? ¿De qué me está hablando?"
      say "Snake: Los terroristas piensan utilizar Metal Gear para lanzar un misil nuclear. ¿Acaso usted no sabía nada? Yo mismo se lo oí decir a su jefe, Baker."
      say "Hal: No... Todo el armamento lo construyó otro departamento. Y el presidente supervisó en persona el montaje final. Solo sé que está equipado con un cañón Vulcan, un láser y un Railgun..."
      say "Snake: ¿Un Railgun ha dicho?"
      script 'MGFlash.open("flash_rex_arriba")'                         # REX, en el recuerdo amarillento: el piso de arriba
      say "Hal: Sí, usa imanes para disparar balas a velocidades muy altas. Lo miniaturizamos en un proyecto conjunto entre ArmsTech y Rivermore National Labs. El Railgun está en el brazo derecho de REX."
      say "Snake: La principal función de Metal Gear es lanzar misiles nucleares. ¿Está seguro de que no se olvida de nada?"
      script "MGFlash.teal"                                            # (y pasa al verdoso)
      say "Hal: Es verdad que Metal Gear tiene un módulo en su espalda que puede llevar hasta 8 misiles. Pero... ¿está diciendo que originalmente era para misiles nucleares?"
      place.call(:monitors)                                            # (junto a las consolas de arriba a la derecha)
      script "MGFlash.close"
      say "Snake: Sí, pero creo que no es todo. Si Metal Gear lanzase solo misiles nucleares estándar, ellos ya deberían tener todos los datos necesarios."
      say "Hal: No... ¿Será posible? La co-promotora de Metal Gear, Rivermore National Labs, trabajaba en una nueva arma nuclear..."
      reel.call("bomba")                                               # una prueba nuclear
      say "Hal: Y utilizaban equipos de pruebas de fusión nuclear láser y superordenadores."
      say "Snake: ¿Y desarrollaron un nuevo tipo de arma nuclear en un laboratorio virtual?"
      say "Hal: Sí, pero no sirven datos virtuales en una guerra. Necesitan datos reales de lanzamiento..."
      place.call(:servers)                                             # (en la salita, ante el superordenador)
      script "MGReel.stop"
      say "Hal: Estos son algunos superordenadores. Si se vinculan, se puede probar todo en un entorno virtual. Pero solo son datos teóricos."
      say "Snake: ¿Y estas maniobras se hicieron para probar la cosa real?"
      say "Hal: ¿Qué hizo nuestro presidente? Si los terroristas lanzan esto..."
      script "e = $game_map.events[#{LAB_HAL}]; e.turn_down; e.instance_variable_set(:@character_name, 'otacon_rodillas')"   # (de rodillas, golpea
      se "Player bump"; script "$game_screen.start_shake(3, 10, 6)"    #   el suelo)
      say "Hal: ¡Mierda!... ¡¡Mierda!! ¡Soy un estúpido! Todo es por mi culpa..."
      reel.call("casas", "casas2", "bomba")                                      # una explosion nuclear arrasando casas y la prueba de antes
      say "Hal: La verdad es... que mi abuelo era parte del Proyecto Manhattan. Y se sintió culpable durante el resto de su vida."
      reel.call("avion", "hiroshima", "hongo")                                  # el avion, Hiroshima desde el aire y el hongo
      say "Hal: Y mi padre... nació el 6 de agosto de 1945..."
      say "Snake: El día de la bomba de Hiroshima... Dios tiene sentido del humor, ¿no?"
      say "Hal: Tres generaciones de Emmerich. Debemos de tener una maldición de armas nucleares escrita en nuestro ADN."
      script "$game_map.events[#{LAB_HAL}].instance_variable_set(:@character_name, 'otacon')"
      place.call(:locker)                                              # (de vuelta ante la taquilla, Snake enfrente)
      script "MGReel.stop"
      say "Hal: Creía que podría usar la ciencia para ayudar a la humanidad... Pero el que acabó siendo utilizado fui yo. Usar la ciencia para ayudar al hombre... eso solo pasa en el cine..."
      say "Snake: Basta ya de llantos. ¡Deje de lloriquear! ¿Dónde está Metal Gear?"
      script 'MGFlash.open("flash_rex_medio")'                          # (y el del medio)
      say "Hal: REX está en la base subterránea de mantenimiento, al norte de la Torre de comunicaciones. Pero queda muy lejos."
      say "Snake: ¿El sistema de urgencia que anula el código detonador está ahí también?"
      say "Hal: Sí, en la Sala de Control de la base. Debe darse prisa. Si planeaban un lanzamiento desde el principio, su programa balístico estará completo. Y como no me han llamado desde hace horas... deben estar listos para lanzarla."
      say "Snake: Meryl tiene las llaves para anular el código. Conectaremos con ella."
      say "Hal: Si no anulamos el lanzamiento, tendremos que destruir a REX."
      script "MGFlash.close"
      move -1, [:right, :turn_left]                                    # (Snake se aparta y Hal echa a andar, cojeando)
      move LAB_HAL, [[:speed, 1], :left, [:wait, 6], :down, [:wait, 10]]   # (hasta quedar a una casilla de Snake)
      say "Hal: Le mostraré el camino."
      say "Snake: ¿Con su pierna herida? Solo será un estorbo."
      move LAB_HAL, [:turn_right]                                      # (se ponen de frente)
      say "Hal: Me va a necesitar si piensa destruir a REX."
      say "Snake: No le necesito. Solo necesito su cerebro."
      say "Hal: Yo creé a REX. Tengo el derecho... el deber de destruirlo."
      say "Snake: Si tiene la oportunidad, escápese. En cuanto pueda conectaré con usted por códec."
      say "Hal: ¿Cómo demonios quiere que escape de una isla?"
      say "Snake: ... Ok. Escóndase en alguna parte y manténgame informado. Usted conoce bien este lugar, ¿no?"
      say "Hal: Por supuesto. No se preocupe, tengo esto."
      se "Vs flash"; script ota.(true)                                 # (un chasquido: el camuflaje optico)
      say "Hal: Es la misma tecnología de camuflaje del Ninja. FOX-HOUND iba a utilizarlos pero, con esto, estoy bien a pesar de la pierna."
      say "Snake: Bien, pero quiero que Meryl también le vigile."
      # la llamada a Meryl: un hilo musical de fondo, la descubren y se corta
      script 'MGCodec.open(:meryl, "140.15")'
      say "Snake: Meryl, el ingeniero está bien."
      say "Meryl: Es un consuelo."
      say "Snake: Quiero que se encargue de él. ¿Dónde está ahora?"
      say "Meryl: Muy cerca."
      say "Soldado: ¡Allí está! ¡Va por allí!"                         # (con interferencias: codec.rb; y la llamada se corta)
      say "Meryl: ¡Oh, no! Mierda... ¡Ya me han visto!"
      script "MGCodec.face(:noise)"; wait 40
      script "MGCodec.close"
      script ota.(false)                                               # (de vuelta de la llamada, sin el camuflaje)
      say "Snake: ¡Meryl! ¡¿Qué ha pasado?! ... Algo no anda bien."
      say "Hal: ¿Ha oído algo? ¿No era eso algún tipo de música?"
      say "Snake: ¿Qué aspecto tenía ella?"
      reel.call("meryl")                                               # Meryl camino del ascensor, contoneandose (tools/meryl_reel.py)
      say "Hal: Iba vestida con el mismo uniforme verde que los terroristas."
      say "Snake: ¿Un disfraz?"
      say "Hal: Ella andaba de un modo tan bello... Como contoneando el trasero..."
      say "Snake: Realmente se ha fijado."
      say "Hal: Bueno... tiene un trasero precioso..."
      say "Snake: Contoneándose, ¿eh?"
      place.call(:monitors)                                            # (otra vez junto a las consolas)
      script "MGReel.stop"
      say "Hal: Si se ha disfrazado como un enemigo, tendrá que contactar con ella cuando esté sola. Y solo hay un lugar del que podamos estar seguros de que está sola."
      script seat.(false)                                              # (se levanta de la silla y se ponen de frente, como luego)
      move_nowait LAB_HAL, [:through_on, :down, :left, :through_off, :turn_right]
      move -1, [:down, :turn_left]
      wait_moves
      say "Snake: ¿En qué lugar?"
      say "Hal: No sea tan Slowpoke... Tenga, una tarjeta de seguridad. Es seguridad nivel 4."
      script "pbReceiveItem(:KEYCARD4)"
      say "Snake: ¿No estará sufriendo, verdad? ¿Está bien? ¿No le molesta nada?"
      say "Hal: ¿Qué ocurre? ¿De repente es usted amable?"
      say "Snake: Oh, nada... Me alegro de que esté bien. Estoy algo nervioso. A todo el mundo que salvo muere de repente."
      say "Hal: Usted es gafe."
      say "Snake: Olvídelo, doctor."
      say "Hal: Llámeme Otacon."
      say "Snake: ¿Otacon?"
      say "Otacon: Viene de Otaku Convención. Un Otaku es un tipo al que le gusta la Japanimación."
      reel.call(*(1..7).map { |k| "japan#{k}" })                       # la japanimacion (Policenauts)
      say "Otacon: Japón fue el primer país en construir con éxito robots bípedos. Siguen siendo los mejores en cuanto a robótica."
      say "Snake: ¿Y los cómics japoneses han tenido algo que ver?"
      say "Otacon: Así es. Me hice científico porque quería fabricar robots como los de los cómics japoneses. De verdad, es cierto."
      script "MGReel.stop"
      say "Snake: Eso suena a excusa infantil."
      say "Otacon: Tiene razón. La ciencia se ha dedicado a la guerra. Pero se ha acabado. No tomaré parte en más asesinatos."
      say "Snake: Muy bien. Solo quiero que me dé información."
      # licencia nuestra: la megaevolucion (megaevolucion.rb)
      say "Otacon: Espere, Snake. Hay algo más. ArmsTech no solo construía a REX: en otro laboratorio investigaban la megaevolución, el vínculo entre un entrenador y su Pokémon convertido en poder."
      say "Otacon: Querían usarla como arma. Este es el prototipo de megaaro. Y esta megapiedra reacciona con su Pokémon: con los dos, en combate, puede megaevolucionarlo."
      script "pbReceiveItem(:MEGARING); pbReceiveItem(MGMega.starter_stone)"
      say "Snake: ¿Y por qué me lo da?"
      say "Otacon: Ya se lo he dicho: tengo el deber de destruir a REX. Y usted va a necesitar toda la ayuda posible."
      # licencia nuestra: las maquinas de la salita (maquinas.rb; el autor: que Otacon las explique en la historia)
      say "Otacon: Ah, y en la salita de cristal tengo dos máquinas mías. Una devuelve la vida a un Pokémon a partir de su fósil; la otra le cambia la forma, también a las de otras regiones."
      say "Otacon: Úselas cuando quiera: funcionan solas."
      say "Otacon: Conozco perfectamente toda esta base. Pregúnteme lo que sea sobre REX, o sobre este lugar... Y con el camuflaje óptico puedo moverme por la base sin que me vean. Si necesita algo, llámeme."
      se "Vs flash"; script ota.(true)                                 # (se pone el camuflaje)
      say "Otacon: Mi frecuencia es 141.12. Hasta luego."
      ex, ey = LP["exit"][0]
      run_out LAB_HAL, ex, ey, speed: 5                                # (se va corriendo hasta la puerta)
      script "MGVial.boss_heal"
      switch SW_B1O_MERYL, true                                         # (empieza la vuelta al B1; Otacon, en el codec)
      self_switch "A", true
    }),
    page(self_sw: "A")])
end
