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
require_relative "evlib"
require_relative "hangar_events"          # card_door, buried_voltorb
require_relative "cueva_events"           # CUEVA, CVP, PASILLO, PP, CAVE_TO_PASS, SW_PASS_SHOT, PASS_ARRIVAL
SW_PASS_DOOR6 = 182                       # la puerta 6 (Torre de comunicaciones A), abierta
SW_PASS_CROSS = 183                       # Meryl ha cruzado el campo de minas (espera arriba)
SW_PASS_SCOPE = 185                       # el Telescopio, conseguido (en la Armeria B2, b2_events SW_TELESCOPE): arriba ya se ve (MGRoomMask::LIT) y se acaban sus llamadas
SW_PASS_DUEL = 187                        # el duelo con Wolf, ganado (MGWolf::SW_DUEL)
INTELEON_PASS, DUEL_PASS = 25, 26         # (MGWolfDuel::INTELEON_EV, SCENE_EV)
MERYL_PASS, WOLF_PASS, BALL_PASS = 20, 21, 24   # (MGWolf::MERYL_EV, WOLF_EV; SW_PASS_SHOT, MGWolf::SW_SHOT)
HURT = "meryl_herida"                     # Meryl tendida, herida (tools/meryl_mantis.py: la de desmayada, sin estrellitas)
DIRS = { [0, 1] => :down, [0, -1] => :up, [1, 0] => :right, [-1, 0] => :left }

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
  bx = mx - 2                                                    # la Poke Ball de Meryl: se le cae con el primer disparo y rueda fuera de su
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
  ev[23] = zone_call(23, "Disparo", "$game_switches[#{SW_PASS_CROSS}] && !$game_switches[#{SW_PASS_SHOT}] && $game_player.y <= #{cy}", cmds {   # (al llegar a la fila de arriba de la sala)
    script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 10)"; wait 12
    script "p = $game_player; p.moveto(#{kx}, #{cy}); p.turn_left; #{meryl}.turn_down; MGCam.look(#{(mx + kx) / 2}, #{my + 1}, 0.01)"
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 10)"; wait 12
    script "pbBGMPlay('Prologo'); MGWolf.target(#{meryl}, :heart)"   # (empieza Wolf: la musica del submarino, el Prologue de MGS1, y el
    wait 30                                                          #   punto rojo de su mira, quieto en el corazon de Meryl)
    say "Snake: ¿¡Meryl!?"
    say "Meryl: ¿Qué ocurre?"
    script "MGWolf.target(#{meryl}, :sweep)"; wait 40               # (y se desliza por su cuerpo)
    say "Snake: ¡¡Agáchate!!"
    script "MGWolf.shoot(#{meryl}); MGScene.pose(#{meryl}, 'meryl_rodillas')"   # (en la pierna: de rodillas, y se le cae la Poke Ball,
    script "b = $game_map.events[#{BALL_PASS}]; b.moveto(#{mx}, #{my}); MGScene.pose(b, 'Object ball'); b.jump(#{bx - mx}, 0); pbSEPlay('Battle ball drop')"   #   que rueda lejos)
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
    say "Meryl: ¡Snake, por favor sálvate tú! ¡Sigue viviendo y no pierdas la esperanza! No me olvides... Ahora... ¡lárgate de aquí!"
    script 'MGCodec.call(:campbell, "140.85")'
    say "Campbell: ¡Meryl! ¡Mierda! ¡Snake, es una trampa! Un truco de francotirador: está esperando que acuda a ayudar a Meryl para dispararle... ¡No lo haga!"
    say "Naomi: Debe ser Sniper Wolf, la mejor tiradora de FOX-HOUND. La conozco: puede esperar horas, días o semanas a que uno salga del escondrijo."
    say "Snake: Suele trabajar en pareja, pero ahora está sola... Y Meryl no aguantará tanto tiempo."
    say "Snake: No hay donde esconderse entre este lugar y la torre. Debe estar en el segundo piso."
    say "Campbell: ¡Desde ahí puede verle perfectamente! ¡Y sus Pokémon tampoco podrán alcanzarla con un ataque normal! ¡Necesita un Telescopio, para que uno de ellos dispare desde lejos!"
    say "Snake: Tranquilo, Coronel. Le aseguro que voy a salvar a Meryl como sea."
    say "Campbell: Ok... gracias."
    say "Naomi: Me sorprende que estés dispuesto a sacrificarte... Tienes los genes de un soldado, no de un salvador."
    say "Snake: No sé qué maldito aspecto tienen mis genes y no me importa. Funciono por instinto."
    say "Naomi: ¿Como un animal?"
    say "Snake: Voy a salvar a Meryl. No necesito ninguna excusa, y no lo hago por nadie más que por mí mismo."
    say "Naomi: Lo entiendo, lo siento."
    script "MGCodec.close"
    script "MGCam.back"
    self_switch "A", true
  })
  # el duelo (MGS1, cap. 14; duelo_wolf.rb): con el Telescopio, al llegar al saliente. La primera vez, la camara sube hasta Wolf y su
  # Inteleon, su nombre (como Raven) y se meten tras la columna; al reintentar (D), directo. Sin nadie que pueda disparar tan lejos (el
  # Telescopio equipado o Francotirador), no empieza: Wolf le dispara, como en la carretera (MGWolf), y Snake da un paso atras; sin avisos
  start = cmds {
    if_else("MGWolfDuel.shooter", proc {
      if_else("$game_self_switches[[#{PASILLO}, #{DUEL_PASS}, 'D']]", proc { script "pbBGMPlay('Duel')" }, proc {
        script "MGWolfDuel.show(13, -1)"
        script "MGCam.look(12, 6, 1.4)"
        script "pbBGMPlay('Duel')"                                   # (MGS1: "Duel", todo el duelo)
        script 'MGIntro.location("SNIPER WOLF", "Operaciones Especiales FOX-HOUND")'
        script "MGWolfDuel.hide_walk"
        script "MGCam.back(0.8)"
        script 'MGIntro.instructions(["Sniper Wolf te dispara desde la torre.", "Apunta con la cruceta y dispara con el botón A."])'
        self_switch "D", true
      })
      script "MGWolfDuel.send_out"
      script "MGWolfDuel.start"
      self_switch "C", true
    }, proc {
      script "MGWolf.aim($game_player, MGWolf::QUICK); MGWolf.shoot($game_player); pbMGHurtParty(MGWolf::HIT)"
      move -1, [:down]
      self_switch "A", false
    })
  }
  finale = cmds {                                                # (MGS1: "un grito inunda el desfiladero")
    say "Wolf: ¡¡Aaaaaaahhh!!"
    script "MGWolfDuel.close"
    script "pbBGMFade(1.5)"
    switch SW_PASS_DUEL, true                                    # (se van Wolf y su Inteleon y queda la MT52 en la pasarela)
    script "MGVial.boss_heal"
    self_switch "F", true
  }
  ev[DUEL_PASS] = event(DUEL_PASS, "Duelo", 0, 1, [
    page(trigger: 4, list: cmds { if_script("$game_switches[#{SW_PASS_SCOPE}] && !$game_switches[#{SW_PASS_DUEL}] && $game_player.x == #{cx} && $game_player.y == #{cy}") { self_switch "A", true } }),
    page(self_sw: "A", trigger: 3, list: start),
    page(self_sw: "C"),                                          # (el duelo, en duelo_wolf.rb)
    page(self_sw: "G", trigger: 3, list: cmds {                  # Wolf ha acabado con Snake: GAME OVER; al continuar, otra vez (sin la
      %w[A C G].each { |c| self_switch c, false }; self_switch "D", true   #   presentacion)
      script "pbBGMFade(0.5); pbStartOver(true)"
    }),
    page(self_sw: "B", trigger: 3, list: finale),
    page(self_sw: "F")])
  ev[27] = item_ball(27, 12, 4, ":TM52", switch: SW_PASS_DUEL)   # la MT52 de Wolf, en su pasarela (docs/objetos.md)
  ev
end
