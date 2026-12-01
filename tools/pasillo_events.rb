# Eventos del Pasillo subterraneo (mapa 99; MGS1, cap. 13 "Una loba y su presa", guion 3062-3175). Plano: work/planos/pasillo_plano.py;
# bloques: tools/blocks/pasillo_blocks.py.
#   - La salida a la Cueva por la puerta 5 (su compuerta, abierta, se cierra tras Snake: MGGate) y la puerta 6 de la Torre de
#     comunicaciones A, de tarjeta de nivel 6, cerrada.
#   - El campo de minas: las 4 Claymore del original, Voltorb enterrados que vigilan su cono (minas.rb); el radar no funciona (radar.rb).
#   - Al llegar con Meryl: ella cruza el campo por su camino (sus huellas se quedan en el suelo helado: huellas.rb) y espera arriba;
#     cuando Snake llega a su lado, el Inteleon de Sniper Wolf la abate con Disparo Certero desde la torre (wolf.rb), Snake se cubre
#     tras el saliente y llaman el Coronel y Naomi. Desde entonces Wolf vigila (MGWolf) y Snake tiene que volver a por un Telescopio.
#   - Con el Telescopio (Armeria B2), Meryl ya no esta (solo su sangre, MGS1) y, al llegar al saliente, el duelo con Wolf y su Inteleon
#     desde la pasarela (duelo_wolf.rb); despues, la MT52 en la pasarela.
#   - Vencida Wolf, la emboscada de la puerta 6: Snake, capturado, despierta en la sala de tortura (tortura_events.rb).
#   - Tras la fuga, de vuelta: al pisar la fila de arriba de la sala de las minas, Snake va andando hasta la sangre de Meryl, el recuerdo
#     de cuando Wolf la abatio (en el tono de los recuerdos, MGFlash.wash) y, al acabar, la llamada del Coronel, Miller, Mei Ling y Naomi
#     (MERYL_CALL).
require_relative "evlib"
require_relative "hangar_events"          # card_door, buried_voltorb
require_relative "cueva_events"           # CUEVA, CVP, PASILLO, PP, CAVE_TO_PASS, SW_PASS_SHOT, PASS_ARRIVAL
require_relative "tortura_events"         # TORTURA, TP
require_relative "torreA_events"          # TORRE_BASE, TAB (la planta baja de la Torre A, tras la puerta 6)
SW_PASS_DOOR6 = 182                       # la puerta 6 (Torre de comunicaciones A), abierta
SW_PASS_CROSS = 183                       # Meryl ha cruzado el campo de minas (espera arriba)
SW_PASS_SCOPE = 185                       # el Telescopio, conseguido (en la Armeria B2, b2_events SW_TELESCOPE): arriba ya se ve (MGRoomMask::LIT) y se acaban sus llamadas
SW_PASS_STARTED = 186                     # el duelo con Wolf, empezado (MGWolf::SW_STARTED: para las llamadas de antes)
SW_PASS_DUEL = 187                        # el duelo con Wolf, ganado (MGWolf::SW_DUEL)
SW_PASS_CAPTURED = 197                    # la emboscada de la puerta 6: Snake, capturado (se acaban las llamadas del duelo: pausa.rb)
INTELEON_PASS, DUEL_PASS = 25, 26         # (MGWolfDuel::INTELEON_EV, SCENE_EV)
MERYL_PASS, WOLF_PASS, BALL_PASS = 20, 21, 24   # (MGWolf::MERYL_EV, WOLF_EV; SW_PASS_SHOT, MGWolf::SW_SHOT)
HURT = "meryl_herida"                     # Meryl tendida, herida (tools/meryl_mantis.py: la de desmayada, sin estrellitas)
DIRS = { [0, 1] => :down, [0, -1] => :up, [1, 0] => :right, [-1, 0] => :left }
AMBUSH_PASS, AMBUSH_GUARDS, AMBUSH_POKE, SNPOKE_PASS, DRAG_PASS = 40, [41, 42], [43, 44], 45, 46   # (la emboscada: los soldados, sus Pokemon, el
                                                                                                   #   de Snake y Snake arrastrado)
AMBUSH_MONS = %w[SNEASEL MACHOKE]          # (los de los soldados Gamma y Zeta: PBS, tools/pbs.rb)
MERYL_CALL_PASS = 48                      # tras la fuga, junto a la sangre de Meryl: el recuerdo y la llamada (MGS1, cap. 18 "Ascension"; cotejada con el juego
SW_CELL_OPEN = 202                        #   en castellano y en ingles, referencias/mgs_textos_es/), resumida sin perder nada de lo que se cuenta
MERYL_CALL = ["Campbell: Snake, sobre Meryl...",
              "Snake: Coronel, lo siento... Yo... no fui capaz de protegerla.",
              "Campbell: Tranquilo, Snake. Hizo todo lo que pudo. Ella es un soldado y sabe que en la guerra se hacen prisioneros. Se alistó por voluntad propia y sé que estaba preparada para esto.",
              "Snake: No, se equivoca... Meryl quería convertirse en soldado y pensó que esta era la única manera. Dijo que pensaba que la acercaría más a su padre muerto.",
              "Campbell: ¿Ella dijo eso?",
              "Snake: No estaba preparada para el combate. No debería haberla forzado tanto. Todo es culpa mía.",
              "Miller: No parece usted, Snake. Siento inmiscuirme, pero ya no podía seguir escuchando más.",
              "Miller: Puede arrepentirse si quiere... es algo natural. Pero no puede seguir acusándose a sí mismo por cosas que ocurrieron en el pasado. Ese camino conduce a la locura, créame.",
              "Mei Ling: Tiene razón, no te tortures más. No le sienta bien a una leyenda. Seguro que Meryl está bien.",
              "Campbell: Snake, olvídese de Meryl. Detenga a Liquid. Eso es lo que Meryl desearía.",
              "Snake: Sí, tiene razón. Es lo que hubiese dicho Meryl.",
              "Naomi: ...¿Snake? Meryl... es alguien especial para ti, ¿eh?",
              "Snake: Sí, ella es especial. No hay muchas mujeres como ella por ahí.",
              "Naomi: ...No es eso lo que decía...",
              "Snake: Es la sobrina del Coronel... y una compañera de armas.",
              "Naomi: ¿Solo eso? Venga...",
              "Snake: Esto parece ya un interrogatorio.",
              "Naomi: No... yo solo...",
              "Campbell: Supongo que está en los genes...",
              "Snake: ¿Los genes? ¿De qué está hablando ahora, Coronel?",
              "Campbell: Ja, ja, ja... no. Solo estaba recordando al abuelo de Naomi. Creo que Naomi dijo que llegó a secretario auxiliar en el FBI en la época de Edgar Hoover.",
              "Naomi: Sí... eh, sí. Era japonés y se convirtió en investigador especial para infiltrarse en la Mafia.",
              "Miller: ¿Cuándo fue eso?",
              "Naomi: Oh... en los años 50, creo recordar.",
              "Miller: ¿Dónde?",
              "Naomi: ...Nueva York, creo...",
              "Miller: Naomi, creía que usted no tenía familia.",
              "Naomi: Lo investigué cuando me hice adulta. Mi abuelo ya había muerto cuando me enteré de su existencia. Nunca llegué a conocerle...",
              "Naomi: Snake... buena suerte.",
              "Campbell: Ándese con cuidado, Snake."]

def pasillo_events
  ev = {}
  to_cave = CAVE_TO_PASS.invert
  PP["exit"].each_with_index do |(x, y), i|                      # a la Cueva: pulsando abajo desde el felpudo, por la misma columna
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds {
      script "MGGate.arrive(#{CUEVA})"; door_exit CUEVA, to_cave[x], CVP["north"][0][1] + 1, 2
    })])
  end
  dx, dy = PP["door6"]
  card_door(ev, 3, dx, dy, 6, SW_PASS_DOOR6, 4)                  # la puerta 6 (y su lector)
  ev[49] = event(49, "Torre A", dx, dy, [page(trigger: 1, list: cmds {   # y, al pisar su hueco (abierta), la planta baja de la Torre A (torreA_events.rb)
    se "Door enter"; script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 6)"; wait 6
    transfer TORRE_BASE, TAB["entry"][0][0], TAB["entry"][0][1], 8
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 6)"
  })])
  # las 4 Claymore: Voltorb enterrados que vigilan su cono (sus casillas: pasillo_blocks.py; con los cuatro, todo menos el camino de Meryl y la derecha)
  PP["mines"].each_with_index { |(x, y, cells), i| ev[30 + i] = buried_voltorb(30 + i, x, y, cone: cells) }
  # Meryl: llega detras de Snake, cruza el campo y espera arriba (MERYL_WAIT); herida, tendida en el suelo
  mx, my = PP["meryl_wait"]
  ev[MERYL_PASS] = event(MERYL_PASS, "Meryl", mx, my, [page, page(graphic: "meryl", switch: SW_PASS_CROSS),
                                                       page(graphic: HURT, switch: SW_PASS_SHOT), page(switch: SW_PASS_SCOPE)])   # (al volver, ya no esta)
  wx, wy = PP["wolf"]                                            # Wolf y su Inteleon en su pasarela (de ahi salen sus disparos); se ven
  ev[WOLF_PASS] = event(WOLF_PASS, "Wolf", wx, wy, [page, page(graphic: "sniper_wolf", switch: SW_PASS_SCOPE), page(switch: SW_PASS_DUEL)])   # desde el
  ev[INTELEON_PASS] = event(INTELEON_PASS, "Inteleon de Wolf", wx - 1, wy, [page, page(graphic: "Followers/INTELEON", switch: SW_PASS_SCOPE),   # duelo
                                                                             page(switch: SW_PASS_DUEL)])
  bx = ball_x = mx - 2                                           # la Poke Ball de Meryl: se le cae con el primer disparo y rueda fuera de su
  ev[BALL_PASS] = event(BALL_PASS, "Poke Ball de Meryl", bx, my, [page, page(graphic: "Object ball", switch: SW_PASS_SHOT),   #   alcance
                                                                  page(switch: SW_PASS_SCOPE)])
  # al llegar (guion 3062-3076): Snake se aparta, Meryl sale por la compuerta, le dice que va delante y cruza el campo por su camino
  path = PP["path"]
  steps = path.each_cons(2).map { |(x0, y0), (x1, y1)| DIRS[[x1 - x0, y1 - y0]] }
  ev[PASS_ARRIVAL] = arrival_call(PASS_ARRIVAL, "Llegada", cmds {   # (se llega a oscuras: door_exit dark, en cueva_events)
    script "MGCam.look(13, 6, 0.01)"                              # (antes de nada, el pasillo de arriba abajo, deprisa: arriba, a oscuras,
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 10)"; wait 10   #   MGRoomMask)
    script "MGCam.back(2.6)"
    script "p = $game_player; MGDetour.walk(p, 14, p.y) if p.x == 13; p.turn_left"   # (Snake, a un lado de la compuerta)
    script "e = $game_map.events[#{MERYL_PASS}]; e.moveto(#{path[0][0]}, #{path[0][1] + 1}); e.turn_up"
    switch SW_PASS_CROSS, true
    move MERYL_PASS, [:up, :turn_right]
    script "MGRadar.scene = true"                                 # (mientras hablan del radar, a la vista: JAMMING)
    say "Meryl: El lugar está minado. Yo iré delante, tú ve detrás, ¿ok?"
    say "Snake: Pero el radar no funciona. Y tampoco podemos usar el detector de minas."
    say "Meryl: Yo me encargo."
    script "MGRadar.scene = false"
    script "MGCam.look(13, 43)"                                   # (el campo entero)
    script "$game_map.events[#{MERYL_PASS}].mg_prints = true"     # (sus huellas se quedan en el suelo helado)
    move MERYL_PASS, [:through_on] + steps + [:through_off, :turn_down]
    script "$game_map.events[#{MERYL_PASS}].mg_prints = false; MGCam.look(#{mx}, #{my + 3})"   # (ya en la carretera: ella, arriba, y sus huellas)
    say "Meryl: ¿Qué te ha parecido? No está mal, ¿eh?"
    say "Snake: ¿Cómo has sabido dónde estaban las minas?"
    say "Meryl: Es extraño, pero cuando Mantis entró en mi mente, yo podía saber dónde estaban colocadas las minas. ¿Impresionado?"
    say "Snake: Bueno... un poquito..."
    say "Meryl: ¿Un poquito?"
    script "MGCam.back"
    self_switch "A", true
  })
  # cuando Snake llega arriba, tras ella (guion 3078-3175): fundido y Snake, asomado a la esquina; el punto rojo en el corazon de Meryl,
  # que la recorre; tres disparos del Inteleon de Wolf (de rodillas, en el suelo), uno junto a Snake, que se pega a la pared; Meryl, el codec
  meryl = "$game_map.events[#{MERYL_PASS}]"
  cx, cy = PP["snake_cover"]
  kx = 19                                                        # (la esquina del muro, junto a la carretera: desde ahi la ve)
  # el disparo (guion 3078-3120): la mira de Wolf, los tres disparos (de rodillas, en el suelo y uno junto a Snake, que se pega a la pared)
  # y lo que se dicen, hasta "No me olvides..." (tambien en el recuerdo de despues de la fuga: MERYL_CALL_PASS)
  shooting = proc {
    script "pbBGMPlay('The Best is Yet to Come'); MGWolf.target(#{meryl}, :heart)"   # (empieza Wolf: la musica de Meryl de MGS1, y el
    wait 30                                                          #   punto rojo de su mira, quieto en el corazon de Meryl)
    say "Snake: ¿¡Meryl!?"
    say "Meryl: ¿Qué ocurre?"
    script "MGWolf.target(#{meryl}, :sweep)"; wait 40               # (y se desliza por su cuerpo)
    say "Snake: ¡¡Agáchate!!"
    script "MGWolf.shoot(#{meryl}); MGScene.pose(#{meryl}, 'meryl_rodillas')"   # (en la pierna: de rodillas, y se le cae la Poke Ball,
    script "b = $game_map.events[#{BALL_PASS}]; b.moveto(#{mx}, #{my}); MGScene.pose(b, 'Object ball'); b.jump(#{ball_x - mx}, 0); pbSEPlay('Battle ball drop')"   #   que rueda lejos)
    say "Meryl: ¡¡Yaaaaaahhh!!"
    script "MGWolf.aim(#{meryl}, 0.8); MGWolf.shoot(#{meryl})"     # (en el muslo)
    say "Snake: ¡Meryl!"
    script "MGWolf.aim(#{meryl}, 0.8); MGWolf.shoot(#{meryl}); MGScene.pose(#{meryl}, '#{HURT}')"   # (en el brazo: tendida)
    switch SW_PASS_SHOT, true
    script "MGTiles.apply_story($game_map)"                     # (su sangre en el suelo)
    say "Meryl: ¡¡Aaaaaaahhh!!"
    script "MGWolf.shoot_at(#{kx - 1}, #{cy})"                   # (uno junto a Snake, que se pega a la pared, de espaldas)
    move -1, [:turn_down, :dir_fix_on, [:speed, 4], :right, [:speed, 3], :dir_fix_off]
    wait 20
    say "Meryl: Snake, déjame y escapa..."
    say "Snake: Meryl..."
    say "Meryl: Tenías razón. Soy una novata..."
    say "Snake: Tranquila Meryl... me quieren a mí."
    say "Meryl: Ya lo sabía. Es el truco más viejo que existe... El francotirador me usa como cebo para hacerte salir."
    say "Snake: Mierda."
    say "Meryl: ¡Mátame, Snake!"
    say "Snake: ¡No!"
    say "Meryl: Mi Poké Ball... No puedo alcanzarla."
    say "Snake: Quieta ahí."
    say "Meryl: Te prometo... que no seré un estorbo. ¡Yo... puedo ayudar... quiero ayudarte!"
    say "Snake: ¡No te muevas, ahorra energías!"
    say "Meryl: Qué idiota. Quería ser un soldado. Y la guerra es fea. No hay nada glamoroso en ella."
    say "Meryl: ¡Snake, por favor sálvate tú! ¡Sigue viviendo y no pierdas la esperanza! No me olvides..."
  }
  ev[23] = zone_call(23, "Disparo", "$game_switches[#{SW_PASS_CROSS}] && !$game_switches[#{SW_PASS_SHOT}] && $game_player.y <= #{cy}", cmds {   # (al llegar a la fila de arriba de la sala)
    script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 10)"; wait 12
    script "p = $game_player; p.moveto(#{kx}, #{cy}); p.turn_left; #{meryl}.turn_down; MGCam.look(#{(mx + kx) / 2}, #{my + 1}, 0.01)"
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 10)"; wait 12
    instance_exec(&shooting)
    say "Meryl: Ahora... ¡lárgate de aquí!"
    script 'MGCodec.call(:campbell, "140.85")'
    say "Campbell: ¡Meryl! ¡Mierda! ¡Snake, es una trampa! Un truco de francotirador: está esperando que acuda a ayudar a Meryl para dispararle... ¡No lo haga!"
    say "Naomi: Debe ser Sniper Wolf, la mejor tiradora de FOX-HOUND. La conozco: puede esperar horas, días o semanas a que uno salga del escondrijo."
    say "Snake: Suele trabajar en pareja, pero ahora está sola... Y Meryl no aguantará tanto tiempo."
    say "Snake: No hay donde esconderse entre este lugar y la torre. Debe estar en el segundo piso."
    say "Campbell: ¡Desde ahí puede verle perfectamente! ¡Y sus Pokémon tampoco podrán alcanzarla con un ataque normal! ¡Necesita un Telescopio, para que uno de ellos dispare desde lejos!"
    say "Snake: Tranquilo, Coronel. Le aseguro que voy a salvar a Meryl como sea."
    say "Naomi: Me sorprende que estés dispuesto a sacrificarte... Tienes los genes de un soldado, no de un salvador."
    say "Snake: ¿Estás intentando decir que solo me interesa salvar el pellejo?"
    say "Naomi: Yo no diría tanto, sin embargo..."
    say "Snake: No sé qué maldito aspecto tienen mis genes y no me importa. Funciono por instinto."
    say "Naomi: ¿Como un Pokémon salvaje?"
    say "Snake: Voy a salvar a Meryl. No necesito ninguna excusa. Tampoco lo hago por ninguna otra persona. Voy a rescatar a Meryl por mí mismo."
    say "Snake: Coronel, ¡no se preocupe!"
    say "Campbell: Gracias, Snake."
    say "Naomi: Lo entiendo."
    script "MGCodec.close"
    script "MGCam.back"
    self_switch "A", true
  })
  # el duelo (MGS1, cap. 14; duelo_wolf.rb): se envia al Pokemon desde el borde de la carretera y se le maneja (MGWolfDuel, sin evento).
  # Aqui, su final: Wolf herida (B) y GAME OVER (G: al continuar, otra vez); y Snake mientras espera a cubierto (MGPokeRun::STAND). Al
  # ganar no se cura (el autor: lo que viene despues, la emboscada de la puerta 6, le pilla asi)
  finale = cmds {                                                # (MGS1: "un grito inunda el desfiladero")
    say "Wolf: ¡¡Aaaaaaahhh!!"
    script "MGWolfDuel.close"
    script "pbBGMFade(1.5)"
    script "MGPokeRun.collect(*MGWolfDuel::OUT)"                 # (Snake va andando al centro de la carretera y recoge al Pokemon)
    switch SW_PASS_DUEL, true                                    # (se van Wolf y su Inteleon y queda la MT52 en la pasarela,
    script "MGTiles.apply_story($game_map)"                      #   con su sangre)
    self_switch "F", true
  }
  ev[DUEL_PASS] = event(DUEL_PASS, "Duelo", 0, 1, [
    page,
    page(self_sw: "G", trigger: 3, list: cmds {                  # Wolf ha acabado con Snake: GAME OVER; al continuar, otra vez
      self_switch "G", false
      script "MGPokeRun.finish; pbBGMFade(0.5); pbStartOver(true)"
    }),
    page(self_sw: "B", trigger: 3, list: finale),
    page(self_sw: "F")])
  ev[28] = event(28, "Snake", 0, 0, [page(through: true)])       # (Snake, a cubierto mientras se maneja al Pokemon: MGPokeRun::STAND)
  # la emboscada de la puerta 6 (MGS1, cap. 14, guion 3262-3334): vencida Wolf, al pisar la franja de delante del edificio (Snake se acerca
  # a la puerta). Suben corriendo por la carretera, desde fuera de la pantalla, dos soldados (de negro y verde oliva, como
  # en MGS1), que al llegar sacan a su Pokemon delante (alli, sus fusiles); Snake se gira y saca el suyo: combate doble contra los dos, un
  # Pokemon cada uno (si pierde, GAME OVER y otra vez delante de la puerta); vencidos, recogen a los suyos. A negro, y llega Wolf despacio por la
  # izquierda, con su Inteleon delante, hasta quedar entre los dos soldados: Snake recoge a su Pokemon (en MGS1 tira el arma); al decir quien
  # es, su presentacion. Recoge al suyo y se le acerca cara a cara: le araña. Un soldado le da con la culata en la nuca (MGS1) y Snake
  # cae; fundido a blanco, "Llevaoslo", y se le ve arrastrado a tirones por la carretera en primer plano, pegado abajo, sin que se vea
  # quien le lleva (MGZoom), con el tono de los recuerdos (MGFlash.wash). A negro, las voces, y despierta atado en la sala de
  # tortura (tortura_events.rb). Saltito solo del soldado, que interrumpe, sin sonido (escena seria)
  ax, ay = PP["door6"][0], PP["door6"][1] + 1
  (g1, g2), (p1, p2) = AMBUSH_GUARDS, AMBUSH_POKE
  gy, wy = ay + 5, ay + 4                                        # (la fila de los soldados, a los lados, con su Pokemon dos casillas por delante
  sx, sy = 14, ay + 10                                           #   (si no, el soldado lo tapa); Wolf llega por la de encima y baja entre los
  ambush = cmds {                                                #   dos, con su Inteleon delante. Ellos suben por la carretera desde sx, sy)
    script "MGTalkHop.cast({}, snake: false, quiet: true)"         # (sin el sonido del saltito: escena seria)
    script "MGDetour.walk($game_player, #{ax}, #{ay}, 3)"; move -1, [:turn_up]   # (se acerca a la puerta)
    script "MGCam.look(#{ax}, #{ay + 2}, 0.6)"                   # (la escena, encuadrada sin salirse del mapa)
    wait 10
    script "MGScene.show(#{g1}, 'trainer_GENOMESOLDIER_interior', #{sx}, #{sy - 1}, 8); MGScene.show(#{g2}, 'trainer_GENOMESOLDIER_interior', #{sx + 1}, #{sy - 1}, 8)"
    move_nowait g1, [:through_on, [:speed, 4]] + [:up] * 3; move_nowait g2, [:through_on, [:speed, 4]] + [:up] * 3; wait_moves   # (asoman y le
    script "MGScene.alert(#{g1}, #{g2})"; wait 20                  #   ven: su "!" y la alerta, como siempre)
    move_nowait g1, [:up] * (sy - 4 - gy) + [:right] * (ax - 2 - sx) + [:turn_up]
    move_nowait g2, [:up] * (sy - 4 - gy) + [:right] * (ax + 1 - sx) + [:turn_up]
    wait_moves                                                     # (y al llegar, sacan a su Pokemon, dos casillas por delante)
    script "MGScene.send_out(#{p1}, 'Followers/#{AMBUSH_MONS[0]}', #{ax - 2}, #{gy - 2}, 8); MGScene.send_out(#{p2}, 'Followers/#{AMBUSH_MONS[1]}', #{ax + 2}, #{gy - 2}, 8)"
    script "MGTalkHop.hop(#{g1})"; say "Soldado: ¡No se mueva!"  # (irrumpe: su saltito)
    wait 30; move -1, [:turn_down]; wait 20                       # (se gira despacio y saca al suyo)
    script "MGScene.send_out(#{SNPOKE_PASS}, MGScene.follower($player.first_able_pokemon), #{ax}, #{ay + 1}, 2)"
    wait 30
    script "MGTags.foes = [#{g1}, #{g2}].map { |i| $game_map.events[i] }"   # (sus placas, las dos: tienda.rb)
    script "MGGenome.battle = 'interior'; $PokemonGlobal.mg_entrance = [#{PASILLO}, #{ax}, #{ay + 2}, 8]; setBattleRule('backdrop', 'hangar'); " \
           "setBattleRule('1v2') if !pbCanDoubleBattle?"       # (el fondo del hangar: el portón, como la puerta 6)
    if_else('TrainerBattle.start(:GENOMESOLDIER, "Gamma", :GENOMESOLDIER, "Zeta")', proc {
      script "MGGenome.battle = nil; MGScene.show(#{SNPOKE_PASS}, MGScene.follower(MGScene.last_out), #{ax}, #{ay + 1}, 2)"; wait 10   # (fuera, el
      script "MGScene.recall(#{p1}); MGScene.recall(#{p2})"; wait 30  #   que acabo el combate; vencidos, ellos recogen a los suyos)
    }, proc { script "MGGenome.battle = nil; MGTalkHop.reset"; exit_event })   # (perdido: tras el GAME OVER, la emboscada otra vez)
    script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 20)"; wait 26
    script "MGScene.show(#{WOLF_PASS}, 'sniper_wolf', #{ax - 17}, #{wy}, 6); MGScene.show(#{INTELEON_PASS}, 'Followers/INTELEON', #{ax - 15}, #{wy}, 6)"
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 20)"; wait 20
    move_nowait WOLF_PASS, [[:speed, 2]] + [:right] * 17 + [:down]   # (despacio, desde fuera de la pantalla, con su Inteleon dos pasos por
    move_nowait INTELEON_PASS, [[:speed, 2]] + [:right] * 15 + [:up]  #   delante: ella, entre los dos soldados, y el, delante)
    wait_moves
    script "[#{WOLF_PASS}, #{INTELEON_PASS}].each { |i| $game_map.events[i].turn_up }"   # (los giros, aparte: su ruta a veces no acababa)
    say "Wolf: Es difícil fallar cuando estás tan cerca. ¡Recoge a tu Pokémon! ¡Despacio!"
    wait 20; script "MGScene.recall(#{SNPOKE_PASS})"; wait 20
    say "Wolf: Has sido un estúpido al volver aquí..."
    say "Snake: ¿Una francotiradora?"
    say "Wolf: ¿No sabías que dos tercios de los grandes asesinos del mundo son mujeres? ¿Quieres morir ahora, o después de tu amiguita? Como tú decidas."
    say "Snake: Moriré tras matarte."
    say "Wolf: ¿No me digas? Bueno, al menos tiene agallas."
    say "Wolf: Soy Sniper Wolf, y siempre doy en el blanco."
    script 'MGIntro.location("SNIPER WOLF", "Operaciones Especiales FOX-HOUND")'
    script "MGScene.recall(#{INTELEON_PASS})"; wait 20
    move WOLF_PASS, [[:speed, 2]] + [:up] * (gy - ay - 1)         # (cara a cara)
    say "Wolf: Tú eres... mi presa especial."
    script "pbSEPlay('Anim/PRSFX- Scratch'); $game_screen.start_flash(Color.new(255, 40, 40, 160), 8); $game_screen.start_shake(4, 20, 6)"
    wait 30
    say "Wolf: ¿Sabes...? He dejado mi marca en ti... no lo olvidaré. Hasta matarte, será en todo lo que piense."
    move WOLF_PASS, [:dir_fix_on, [:speed, 3], :down]             # (ella se aparta un paso, sin darle la espalda)
    script "$game_map.events[#{WOLF_PASS}].instance_variable_set(:@direction_fix, false)"
    move g2, [[:speed, 4]] + [:up] * (gy - ay) + [:left]             # (el soldado de la derecha, por detras: a su lado, y la culata)
    script "pbSEPlay('Anim/PRSFX- Karate Chop1'); MGRumble.pulse(300, 0.8); $game_screen.start_flash(Color.new(255, 255, 255, 200), 6); $game_screen.start_shake(6, 24, 8)"
    wait 6; script "$game_player.mg_set_crouch(true)"; se "Battle damage super"   # (cae al suelo)
    wait 40
    script "$game_screen.start_tone_change(Tone.new(255, 255, 255, 0), 30)"; wait 40
    say "Wolf: Lleváoslo."
    script "MGGear.take"                                           # (le requisan el equipo: sus Pokemon y su mochila, al maletin de la sala de tortura)
    # arrastrado a tirones por la carretera, tumbado boca abajo y sin mover brazos ni piernas, en primer plano y pegado abajo (quien le lleva queda
    # fuera): del blanco al tono de los recuerdos y, a medio camino, a negro. Es un actor (a Snake, una ruta le pone de pie: tumbarse.rb);
    # Snake, oculto, va con el (la camara)
    script "#{[g1, g2, p1, p2, WOLF_PASS, INTELEON_PASS]}.each { |i| MGScene.hide(i) }"
    script "p = $game_player; p.mg_set_crouch(false); p.transparent = true; p.moveto(13, 16); MGScene.show(#{DRAG_PASS}, 'snake_crouch', 13, 16, 2)"
    script "MGZoom.on(#{DRAG_PASS}); MGFlash.wash(true, 40)"
    move_nowait DRAG_PASS, [:walk_anim_off] + tugs(9)    # (a tirones)
    move_nowait -1, [:through_on] + tugs(9, sound: false)
    wait 50; script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 40)"
    wait_moves; wait 20
    script "MGZoom.off"
    say "Voz: No le matéis aún... Lo quiero vivito."
    say "Ocelot: Déjemelo a mí."
    say "Voz: No quiero más accidentes como el del Jefe DARPA."
    say "Wolf: Sí. Es mi objetivo. Solo para mí."
    move -1, [:through_off]; script "MGScene.hide(#{DRAG_PASS})"
    switch SW_PASS_CAPTURED, true; self_switch "A", true
    c(201, [0, TORTURA, TP["machine"][0], TP["machine"][1], 2, 1])  # (sin fundido: ya esta en negro; alli, del negro a la sala)
  }
  ev[AMBUSH_PASS] = zone_call(AMBUSH_PASS, "Emboscada", "$game_switches[#{SW_PASS_DUEL}] && !$game_switches[#{SW_PASS_CAPTURED}] && " \
                              "$game_player.y == #{ay} && $game_player.x.between?(#{PP["building"][0]}, #{PP["building"][1]})", ambush)
  (AMBUSH_GUARDS + AMBUSH_POKE + [SNPOKE_PASS, DRAG_PASS]).each { |i| ev[i] = event(i, "Emboscada", 0, 0, [page]) }   # (actores: MGScene)
  # tras la fuga, de vuelta (MGS1, cap. 18): al pisar la fila de arriba de la sala de las minas (la de la esquina con el pasillo), Snake va
  # andando por ella hasta el centro, donde cayo Meryl, y un paso hacia arriba, al borde de su sangre; el recuerdo del disparo, tal cual,
  # en el tono de los recuerdos y con Meryl en primer plano (MGZoom; sin la sangre hasta que la hieren; Snake, asomado a la esquina) y, al
  # acabar, el codec
  blood = PP["blood"].map { |x, y, *| [x, y] }
  ev[MERYL_CALL_PASS] = zone_call(MERYL_CALL_PASS, "Sangre de Meryl", "$game_switches[#{SW_CELL_OPEN}] && $game_player.y == #{cy}", cmds {   # (en esa fila: no
  #                                                                 desde la puerta de la torre, que esta mas arriba)
    script "p = $game_player; pbMoveRoute(p, [p.x > #{mx} ? 2 : 3] * (p.x - #{mx}).abs + [19, 4])"   # (acabado el paso con el que la pisa:
    wait_moves                                                   #   por esa fila, al centro, y uno arriba)
    wait 30
    script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 14)"; wait 16
    script "MGTiles.restore(#{blood.inspect}); MGScene.pose(#{meryl}, 'meryl'); #{meryl}.turn_down"   # (aun sin herir)
    script "p = $game_player; p.moveto(#{kx}, #{cy}); p.turn_left; MGCam.look(#{mx}, #{my}, 0.01); MGZoom.on(#{MERYL_PASS}, 2, center: true)"
    script "MGFlash.wash(true, 30)"; wait 34                     # (del negro, al recuerdo)
    instance_exec(&shooting)
    wait 20
    script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 20); pbBGMFade(1.2)"; wait 24
    script "MGZoom.off; MGFlash.wash(false, 0); $game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 0)"   # (de vuelta: Snake junto a la sangre)
    script "MGScene.pose(#{meryl}, ''); MGScene.pose($game_map.events[#{BALL_PASS}], ''); p = $game_player; p.moveto(#{mx}, #{cy - 1}); p.turn_up; MGCam.back(0.01)"
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 20)"; wait 24
    script 'MGCodec.call(:campbell, "140.85")'
    MERYL_CALL.each { |l| say l }
    script "MGCodec.close"
    self_switch "A", true
  })
  ev[27] = item_ball(27, 12, 4, ":TM52", switch: SW_PASS_DUEL)   # la MT52 de Wolf, en su pasarela (docs/objetos.md)
  # objetos, donde estaban los de MGS1: sus raciones, Raciones; su municion, curativos (Antiparalizador junto a los Voltorb, Antihielo por
  # el viento helado...). MT, solo la de Wolf (como mucho 1 o 2 por mapa: docs/objetos.md)
  [[50, 7, 49, ":PARALYZEHEAL", 2],                                               # junto a la puerta 5, al lado del bidon
   [51, 5, 37, ":ICEHEAL", 2],                                                    # en la esquina de arriba a la izquierda de la sala, fuera de la tierra helada
   [52, 7, 29, ":FULLHEAL", 1], [53, 20, 24, ":SUPERPOTION", 1],                  # en los entrantes de los muros
   [54, 1, 13, ":HYPERPOTION", 1],                                                # arriba a la izquierda, junto a la barandilla
   [55, 3, 8, ":AWAKENING", 2], [56, 10, 8, ":MAXPOTION", 1], [57, 18, 8, ":REVIVE", 1]   # bajo la pasarela de Wolf, entre sus pilares
  ].each { |id, x, y, it, q| ev[id] = item_ball(id, x, y, it, q) }
  ev
end
