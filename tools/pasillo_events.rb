# Eventos del Pasillo subterraneo (mapa 99; MGS1, cap. 13 "Una loba y su presa", guion 3062-3175). Plano: work/planos/pasillo_plano.py;
# bloques: tools/blocks/pasillo_blocks.py.
#   - La salida a la Cueva por la puerta 5 (su compuerta, abierta, se cierra tras Snake: MGGate) y la puerta 6 de la Torre de
#     comunicaciones A, de tarjeta de nivel 6, cerrada.
#   - El campo de minas: las 4 Claymore del original, Voltorb enterrados que vigilan su cono (minas.rb); el radar no funciona (radar.rb).
#   - Al llegar con Meryl: ella cruza el campo por su camino (sus huellas se quedan en el suelo helado: huellas.rb) y espera arriba;
#     cuando Snake llega a su lado, el Inteleon de Sniper Wolf la abate con Disparo Certero desde la torre (wolf.rb), Snake se cubre
#     tras el saliente y llaman el Coronel y Naomi. Desde entonces Wolf vigila (MGWolf) y Snake tiene que volver a por un Periscopio.
require_relative "evlib"
require_relative "hangar_events"          # card_door, buried_voltorb
require_relative "cueva_events"           # CUEVA, CVP, PASILLO, PP, CAVE_TO_PASS, SW_PASS_SHOT
SW_PASS_DOOR6 = 182                       # la puerta 6 (Torre de comunicaciones A), abierta
SW_PASS_CROSS = 183                       # Meryl ha cruzado el campo de minas (espera arriba)
MERYL_PASS, WOLF_PASS = 20, 21            # (MGWolf::MERYL_EV, WOLF_EV; SW_PASS_SHOT, MGWolf::SW_SHOT)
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
  # las 4 Claymore: Voltorb enterrados que vigilan su cono (hacia donde miran)
  PP["mines"].each_with_index do |(x, y, mdx, mdy), i|
    ev[30 + i] = buried_voltorb(30 + i, x, y, cone: { [0, 1] => 2, [-1, 0] => 4, [1, 0] => 6, [0, -1] => 8 }[[mdx, mdy]])
  end
  # Meryl: llega detras de Snake, cruza el campo y espera arriba (MERYL_WAIT); herida, tendida en el suelo
  mx, my = PP["meryl_wait"]
  ev[MERYL_PASS] = event(MERYL_PASS, "Meryl", mx, my, [page, page(graphic: "meryl", switch: SW_PASS_CROSS),
                                                       page(graphic: HURT, switch: SW_PASS_SHOT)])
  ev[WOLF_PASS] = event(WOLF_PASS, "Wolf", *PP["wolf"], [page])  # (sin grafico: en su pasarela, de donde salen sus disparos)
  # al llegar (guion 3062-3076): Snake se aparta, Meryl sale por la compuerta, le dice que va delante y cruza el campo por su camino
  path = PP["path"]
  steps = path.each_cons(2).map { |(x0, y0), (x1, y1)| DIRS[[x1 - x0, y1 - y0]] }
  ev[22] = arrival_call(22, "Llegada", cmds {
    script "p = $game_player; MGDetour.walk(p, 14, p.y) if p.x == 13; p.turn_left"   # (Snake, a un lado de la compuerta)
    script "e = $game_map.events[#{MERYL_PASS}]; e.moveto(#{path[0][0]}, #{path[0][1] + 1}); e.turn_up"
    switch SW_PASS_CROSS, true
    move MERYL_PASS, [:up, :turn_right]
    say "Meryl: El lugar está minado. Yo iré delante, tú ve detrás, ¿ok?"
    say "Snake: Pero el radar no funciona. Y tampoco podemos usar el detector de minas."
    say "Meryl: Yo me encargo."
    script "MGCam.look(13, 43)"                                   # (el campo entero)
    script "$game_map.events[#{MERYL_PASS}].mg_prints = true"     # (sus huellas se quedan en el suelo helado)
    move MERYL_PASS, [:through_on] + steps + [:through_off, :turn_down]
    script "$game_map.events[#{MERYL_PASS}].mg_prints = false; MGCam.look(13, 40)"   # (ya en la carretera)
    say "Meryl: ¿Qué te ha parecido? No está mal, ¿eh?"
    say "Snake: ¿Cómo has sabido dónde estaban las minas?"
    say "Meryl: Es extraño, pero cuando Mantis entró en mi mente, yo podía saber dónde estaban colocadas las minas. ¿Impresionado?"
    say "Snake: Bueno... un poquito..."
    say "Meryl: ¿Un poquito?"
    script "MGCam.back"
    self_switch "A", true
  })
  # cuando Snake llega arriba, tras ella (guion 3078-3175): el punto rojo, tres disparos del Inteleon de Wolf, Snake se cubre, Meryl, el codec
  meryl = "$game_map.events[#{MERYL_PASS}]"
  cx, cy = PP["snake_cover"]
  ev[23] = zone_call(23, "Disparo", "$game_switches[#{SW_PASS_CROSS}] && !$game_switches[#{SW_PASS_SHOT}] && $game_player.y <= #{cy}", cmds {   # (al llegar a la fila de arriba de la sala)
    script "MGScene.face(#{MERYL_PASS}); #{meryl}.turn_toward_player"
    script "pbBGMPlay('Prologo'); MGCam.look(#{(mx + PP['snake_cover'][0]) / 2}, #{my + 1})"   # (empieza Wolf: la musica del submarino, el Prologue
                                                                  #   de MGS1; la camara, entre Meryl y el saliente)
    script "MGWolf.aim(#{meryl}, 1.8)"                             # (un punto rojo se desliza por el cuerpo de Meryl)
    say "Snake: ¡Meryl! ¡Agáchate!"
    script "MGWolf.shoot(#{meryl}); MGScene.pose(#{meryl}, 'meryl_rodillas')"   # (en la pierna: de rodillas)
    wait 8
    script "MGDetour.walk($game_player, #{cx}, #{cy}, 4); $game_player.turn_left"   # (Snake se esconde tras el saliente)
    script "MGWolf.aim(#{meryl}, 1.0); MGWolf.shoot(#{meryl})"     # (en el muslo)
    wait 24
    script "MGWolf.aim(#{meryl}, 1.0); MGWolf.shoot(#{meryl}); MGScene.pose(#{meryl}, '#{HURT}')"   # (en el brazo: tendida)
    switch SW_PASS_SHOT, true
    script "MGTiles.apply_story($game_map)"                     # (su sangre en el suelo)
    wait 30
    say "Meryl: ¡Snake, déjame y escapa!"
    say "Snake: Meryl..."
    say "Meryl: Tenías razón. Soy una novata..."
    say "Snake: Tranquila Meryl... me quieren a mí."
    say "Meryl: Ya lo sabía. Es el truco más viejo que existe... El francotirador me usa como cebo para hacerte salir."
    say "Snake: Mierda."
    say "Meryl: ¡Mátame, Snake!"
    say "Snake: ¡No!"
    say "Meryl: La pistola... Yo no puedo alcanzarla."
    say "Snake: Quieta ahí."
    say "Meryl: Te prometo... que no seré un estorbo. ¡Yo... puedo ayudar... quiero ayudarte!"
    say "Snake: ¡No te muevas, ahorra energías!"
    say "Meryl: Qué idiota. Quería ser un soldado. Y la guerra es fea. No hay nada glamoroso en ella."
    say "Meryl: ¡Snake, por favor sálvate tú! ¡Sigue viviendo y no pierdas la esperanza! No me olvides... Ahora... ¡lárgate de aquí!"
    script 'MGCodec.call(:campbell, "140.85")'
    say "Campbell: ¡Meryl! ¡Mierda! ¡Snake, es una trampa! Un truco de francotirador para hacerle salir. Está esperando que acuda a ayudar a Meryl para dispararle... ¡No lo haga!"
    say "Naomi: Debe ser Sniper Wolf... La mejor tiradora de FOX-HOUND."
    say "Snake: Sniper suele trabajar en pareja, pero ahora está sola..."
    say "Naomi: La conozco. Puede esperar horas, días o semanas. A ella le da igual. Se limita a observar y esperar a que uno salga del escondrijo."
    say "Snake: Puede ser, pero Meryl no aguantará tanto tiempo."
    say "Naomi: Snake, ¿puedes ver a Wolf desde donde estás?"
    say "Snake: No hay donde esconderse entre este lugar y la torre... Creo que debe estar en el segundo piso de la torre."
    say "Campbell: ¡Si Wolf está en la torre de comunicaciones puede verle perfectamente! ¡Es una posición perfecta! ¡Desde ahí sus Pokémon tampoco podrán alcanzarla con un ataque normal! ¡Necesita un Periscopio, para que uno de ellos dispare desde lejos!"
    say "Snake: ¡Coronel! Tranquilo."
    say "Campbell: ..."
    say "Snake: Le aseguro que voy a salvar a Meryl como sea."
    say "Campbell: Ok... gracias."
    say "Naomi: ..."
    say "Snake: ¿Qué ocurre, Naomi?"
    say "Naomi: Nada, estoy sorprendida de que estés dispuesto a sacrificarte... tienes los genes de un soldado, no de un salvador."
    say "Snake: ¿Estás intentando decir que solo me interesa salvar el pellejo?"
    say "Naomi: Yo no diría tanto, sin embargo..."
    say "Snake: No sé qué maldito aspecto tienen mis genes y no me importa. Funciono por instinto."
    say "Naomi: ¿Como un animal?"
    say "Snake: Voy a salvar a Meryl. No necesito ninguna excusa."
    say "Naomi: Ok..."
    say "Snake: Tampoco lo hago por ninguna otra persona. Voy a rescatar a Meryl por mí mismo. Coronel, no se preocupe."
    say "Campbell: Gracias, Snake."
    say "Naomi: Lo entiendo, lo siento."
    script "MGCodec.close"
    whisper "Snake", "Un Periscopio... En la armería del Hangar tiene que haber alguno."
    script "MGCam.back"
    self_switch "A", true
  })
  ev
end
