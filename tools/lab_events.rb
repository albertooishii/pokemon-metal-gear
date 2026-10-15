# Eventos del laboratorio de Otacon (mapa 96; MGS1 cap. 9-10). Las casillas salen de work/blocks/lab_points.json (python3 tools/blocks/lab_blocks.py).
# La salida al pasillo de los muertos del B2, los objetos (como en MGS1: racion en la salita, municion -> Poke Ball) y la escena del Ninja (cap. 9:
# presentacion, minijuego (ninja.rb), combate y final, con la llamada de Naomi y Campbell). La de Otacon (cap. 10), mas adelante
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
LAB_PEE = 19                                                     # la mancha de Hal (tools/otacon_mancha.py), en la casilla de debajo de el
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
  ev[LAB_NINJA] = event(LAB_NINJA, "Ninja", nx, ny, [page, page(graphic: "ninja", dir: 8, opacity: 90, switch: SW_B2_NINJA_GONE), page(switch: SW_NINJA_DONE)])
  ev[LAB_HAL] = event(LAB_HAL, "Otacon", hx, hy, [page, page(graphic: "otacon_suelo", dir: 2, switch: SW_B2_NINJA_GONE), page(self_sw: "A"),   # (A: en la taquilla;
                                                  page(switch: SW_NINJA_DONE), page(switch: SW_B1O_MERYL)])   #   sale en su escena y se va con el camuflaje)
  ev[LAB_PEE] = event(LAB_PEE, "Charco", hx, hy - 1, [page(through: true), page(graphic: "otacon_mancha", dir: 8, through: true, self_sw: "A")])
  ev[LAB_SC] = event(LAB_SC, "Escena del Ninja", 0, 0, [page,
    page(trigger: 3, switch: SW_B2_NINJA_GONE, list: cmds {
      script "$PokemonGlobal.mg_entrance = [#{LAB}, #{ex}, #{ey}, 8]"   # (si cae contra el Ninja, CONTINUAR le deja en la entrada)
      script "pbBGMStop"                                              # (en silencio hasta la pelea, que va con "Duel": en MGS1 la escena
                                                                      #   tiene su propio sonido, pendiente)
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
        script 'MGIntro.instructions(["El Ninja corre por la sala. Si te acercas, salta sobre ti: mientras está en el aire, su sombra marca dónde va a caer. ¡Apártate!", "Cuando cae, se queda un momento quieto: ponte a su lado y pulsa el botón A para golpearle. Si le atacas en otro momento, te parará el golpe.", "Una granada chaff le deja aturdido un rato, quieto en su sitio.", "Después se hará invisible y se esconderá. Las gafas térmicas te ayudarán a encontrarlo.", "Tres golpes en cada parte y empezará el combate Pokémon."])'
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
  lab_otacon_scene(ev)
end

# Otacon (MGS1, cap. 10): sale de la taquilla; Metal Gear lleva cabezas nucleares; la llamada a Meryl (el hilo musical); la tarjeta de
# nivel 4; y, licencia nuestra, el aro de megaevolucion prototipo de ArmsTech y la megapiedra del inicial (megaevolucion.rb). Al final se va
# con el camuflaje optico y deja su frecuencia (141.12): empieza la vuelta al B1 (SW_B1O_MERYL)
def lab_otacon_scene(ev)
  lx, ly = LP["lockers"][1]
  ev[LAB_OTA] = event(LAB_OTA, "Escena de Otacon", 0, 1, [page,
    page(trigger: 3, switch: SW_NINJA_DONE, list: cmds {
      script "MGDetour.walk($game_player, #{lx}, #{ly + 2}); $game_player.turn_up"
      say "Snake: ¿Cuánto tiempo se va a quedar ahí?"
      say "Hal: ¿Uh?... ¿Es usted uno de ellos?"
      say "Snake: No, no lo soy. Siempre trabajo solo."
      say "Hal: ¿Solo? ¿También es un Otaku?"
      say "Snake: Venga, salga. No podemos quedarnos aquí."
      script "MGLocker.npc_exit(#{LAB_HAL}, #{LOCKERS_EV[1]}, 'otacon')"
      say "Hal: Su uniforme es diferente al de ellos."
      say "Snake: Usted es el ingeniero jefe de Metal Gear, Hal Emmerich, ¿no?"
      script 'MGIntro.location("HAL EMMERICH", "Ingeniero jefe de ArmsTech")'
      say "Hal: ¿Me conoce?"
      say "Snake: Oí hablar de usted a Meryl."
      say "Hal: Ah, ¿y ha venido a rescatarme?"
      say "Snake: No, lo siento. Hay algo que tengo que hacer primero."
      move LAB_HAL, [[:speed, 2], :left, :turn_down]                    # (cojea)
      say "Snake: ¿Uh? ¿Está herido?"
      say "Hal: Estoy bien. Solo me torcí el tobillo cuando trataba de escapar."
      say "Snake: Necesito información sobre Metal Gear. ¿Para qué está diseñado realmente?"
      say "Hal: Es un EDM móvil, un equipo de defensa de misiles. Diseñado para derribar misiles nucleares... solo en misiones defensivas, claro."
      script "$game_screen.start_shake(4, 12, 10)"
      say "Snake: ¡Falso! ¡Ya sé que Metal Gear no es más que un mortífero artilugio móvil con capacidad nuclear!"
      say "Hal: ¿Nuclear? ¿De qué me está hablando?"
      say "Snake: Los terroristas piensan utilizar Metal Gear para lanzar un misil nuclear. ¿Acaso usted no sabía nada? Yo mismo se lo oí decir a su jefe, Baker."
      say "Hal: No... Todo el armamento lo construyó otro departamento. Y el presidente supervisó en persona el montaje final. Solo sé que está equipado con un cañón Vulcan, un láser y un rail gun..."
      say "Snake: ¿Un rail gun?"
      say "Hal: Usa imanes para disparar balas a velocidades muy altas. Está en el brazo derecho de Rex."
      say "Hal: Pero... ¿será posible? Rivermore trabajaba en un nuevo tipo de arma nuclear. Con superordenadores se puede probar todo en un entorno virtual, pero solo son datos teóricos. Necesitaban datos reales de lanzamiento..."
      script "$game_map.events[#{LAB_HAL}].instance_variable_set(:@character_name, 'otacon_rodillas')"   # (de rodillas, golpea el suelo)
      se "Player bump"; script "$game_screen.start_shake(3, 10, 6)"
      say "Hal: ¡Maldita sea!... ¡¡Maldita sea!! ¡Soy un estúpido! Todo es por mi culpa... Mi abuelo era parte del Proyecto Manhattan. Y mi padre... nació el 6 de agosto de 1945..."
      say "Snake: El día de la bomba de Hiroshima... Dios tiene sentido del humor, ¿no?"
      say "Hal: Tres generaciones de Emmerich. Debemos de tener una maldición de armas nucleares escrita en nuestro ADN. Creía que podría usar la ciencia para ayudar a la humanidad... Pero el que acabó siendo utilizado fui yo."
      say "Snake: Basta ya de llantos. ¿Dónde está Metal Gear?"
      script "$game_map.events[#{LAB_HAL}].instance_variable_set(:@character_name, 'otacon')"
      say "Hal: Rex está en la base subterránea de mantenimiento, al norte de la Torre de comunicaciones. Pero queda muy lejos."
      say "Snake: ¿El sistema de urgencia que anula el código detonador está ahí también?"
      say "Hal: Sí, en la Sala de Control de la base. Debe darse prisa. Si planeaban un lanzamiento desde el principio, su programa balístico estará completo."
      say "Snake: Meryl tiene las llaves para anular el código. Conectaremos con ella."
      # la llamada a Meryl: un hilo musical de fondo, la descubren y se corta
      script 'MGCodec.open(:meryl, "140.15")'
      say "Snake: Meryl, el ingeniero está bien."
      say "Meryl: Es un consuelo."
      say "Snake: Quiero que se encargue de él. ¿Dónde está ahora?"
      say "Meryl: Muy cerca."
      say "Soldado: ¡Allí está! ¡Va por allí!"
      say "Meryl: ¡Oh, no! ¡Ya me han visto!"
      script "MGCodec.close"
      say "Snake: ¡Meryl! ¡¿Qué ha pasado?!"
      say "Hal: ¿Ha oído algo? ¿No era eso algún tipo de música?"
      say "Snake: ¿Qué aspecto tenía ella?"
      say "Hal: Iba vestida con el mismo uniforme verde que los terroristas. Andaba de un modo tan bello... como contoneando el trasero..."
      say "Snake: Realmente se ha fijado."
      say "Hal: Si se ha disfrazado como un enemigo, tendrá que contactar con ella cuando esté sola. Y solo hay un lugar del que podamos estar seguros de que está sola."
      say "Snake: ¿En qué lugar?"
      say "Hal: No sea tan burro... Tenga, una tarjeta de seguridad. Es seguridad nivel 4."
      script "pbReceiveItem(:KEYCARD4)"
      say "Hal: Llámeme Otacon. Viene de Otaku Convención. Me hice científico porque quería fabricar robots como los de los cómics japoneses."
      # licencia nuestra: la megaevolucion (megaevolucion.rb)
      say "Otacon: Espere, Snake. Hay algo más. ArmsTech no solo construía a Rex: en otro laboratorio investigaban la megaevolución, el vínculo entre un entrenador y su Pokémon convertido en poder."
      say "Otacon: Querían usarla como arma. Este es el prototipo de megaaro. Y esta megapiedra reacciona con su Pokémon: con los dos, en combate, puede megaevolucionarlo."
      script "pbReceiveItem(:MEGARING); pbReceiveItem(MGMega.starter_stone)"
      say "Snake: ¿Y por qué me lo da?"
      say "Otacon: Yo creé a Rex. Tengo el derecho... el deber de destruirlo. Y usted va a necesitar toda la ayuda posible."
      say "Otacon: Si necesita munición o raciones, dígamelo. Con el camuflaje óptico puedo entrar y salir del arsenal sin que me vean. Mi frecuencia es 141.12. Hasta luego."
      script "MGScene.vanish(#{LAB_HAL}, 1.0)"                        # (el camuflaje optico, como el del Ninja)
      switch SW_B1O_MERYL, true                                         # (empieza la vuelta al B1; Otacon, en el codec)
      self_switch "A", true
    }),
    page(self_sw: "A")])
end
