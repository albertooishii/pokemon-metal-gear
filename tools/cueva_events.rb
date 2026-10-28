# Eventos de la Cueva (mapa 98; MGS1, cap. 13 "Una loba y su presa"). Plano: work/planos/cueva_plano.py; bloques: tools/blocks/cueva_blocks.py.
# Tras Psycho Mantis, Meryl llega con Snake a la entrada, oye a los lobos (guion, lineas 3025-3029) y se va delante. La cueva esta a oscuras (DarkMap: solo dan luz las linternas; con las gafas de vision nocturna se ve todo) y la patrullan los
# lobos de Sniper Wolf (Mightyena: evlib wolf). Al otro lado espera Meryl con un lobo y un cachorro (lineas 3049-3052); el cachorro marca
# la caja de carton y con ella los lobos dejan en paz a Snake (como en MGS1). Puzles: el lago helado (resbala) y la roca de Fuerza entre la
# columna y la antesala (Meryl la deja tapando el hueco de abajo: a la vuelta se aparta). Arriba, la puerta 5 al pasillo subterraneo (aun por hacer).
require_relative "evlib"
require_relative "hangar_events"          # item_ball
require_relative "almacen_events"         # COMANDANTE
require "json"
CUEVA = 98
CVP = JSON.parse(File.read("work/blocks/cueva_points.json"))
CMD_CAVE = JSON.parse(File.read("work/blocks/comandante_points.json"))["cave"]   # (el final del pasillo oculto de la Sala del Comandante)
SW_MANTIS_DONE_CAVE = 172                 # (Mantis vencido: comandante_events SW_MANTIS_DONE)
SW_CAVE_SCENT = 177                       # la caja marcada por el cachorro (MGGuard::WOLF_SCENT_SW)
SW_CAVE_EXIT = 178                        # Snake ha llegado hasta Meryl, al otro lado de la cueva
SW_CAVE_IN = 179                          # la escena de la entrada ya vista (Meryl se ha metido por la grieta)
SC = CVP["scene"]                         # (los sitios de las escenas: cueva_blocks SCENE)
MERYL_IN = SC["meryl_in"]                 # Meryl al llegar, detras de Snake (que sube por las escaleras); el sube hasta SNAKE_IN y ella se le
SNAKE_IN = SC["snake_in"]                 #   pone dos casillas a la izquierda
MERYL_OUT, WOLF_OUT, PUP_OUT = SC["meryl_out"], SC["wolf_out"], SC["pup_out"]   # al otro lado, junto a la puerta 5 (con luz: oscuridad.rb)
TUNNEL_Y = SC["tunnel"][1]                # (la fila del tunel por la que se va Meryl)
EXIT_X, EXIT_Y = SC["exit"]               # (el pasillo por el que sale del puzle a la antesala, y donde llega a ella)

def cueva_events
  ev = {}
  CVP["south"].each_with_index do |(x, y), i|                      # bajando las escaleras (4 de ancho): al pasillo oculto (2), delante de su final
    cx, cy = CMD_CAVE[(i - 1).clamp(0, CMD_CAVE.size - 1)]
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { door_exit COMANDANTE, cx, cy + 1, 2 })])
  end
  CVP["north"].each_with_index do |(x, y), i|
    n = CVP["south"].size + 1 + i
    ev[n] = event(n, "Puerta", x, y, [page(graphic: "door_block", list: cmds { say "(Continuará: el pasillo subterráneo aún no está hecho.)" })])
  end
  # las linternas: lo unico que da luz en la cueva (oscuridad.rb)
  CVP["lamps"].each_with_index { |(x, y), i| ev[10 + i] = event(10 + i, "Linterna", x, y, [page])}
  # la entrada: Meryl llega detras de Snake (le venia siguiendo); el da unos pasos y ella se le pone a la izquierda; se oyen aullidos todo
  # el rato y, tras hablar, ella se le pone delante y se va andando (la camara la sigue): por el tunel y la columna
  # hasta el puzle de la roca, donde su Arcanine la empuja para apartarla y la roca resbala por el hielo hasta tapar el hueco por el que
  # ha subido (Snake tendra que dar toda la vuelta); despues sale a la antesala y espera con el lobo y el cachorro
  ev[30] = event(30, "Meryl", *MERYL_IN, [page, page(graphic: "meryl", dir: 8, switch: SW_MANTIS_DONE_CAVE), page(switch: SW_CAVE_IN)])
  ev[55] = event(55, "Arcanine", 0, 0, [page(through: true)])
  howl = "pbSEPlay(['Cries/MIGHTYENA', 'Cries/MIGHTYENA', 'Cries/POOCHYENA'].sample, 30 + rand(25), 55 + rand(35))"   # (a lo lejos, con eco)
  ev[32] = event(32, "Aullidos", 0, 0, [page, page(trigger: 4, switch: SW_MANTIS_DONE_CAVE, list: cmds {   # (los lobos, mientras dura la escena
    script howl; wait 50; script howl; wait 85; script howl; wait 35; script howl; wait 110   #  de la entrada)
  }), page(switch: SW_CAVE_IN)])
  bx, by = CVP["boulder"]; jx, = CVP["boulder_end"]
  ruta = ->(pts) { pts.map { |x, y| "MGDetour.walk(e, #{x}, #{y}, 3, follow: true)" }.join("; ") }
  ev[31] = arrival_call(31, "Entrada", cmds {
    if_else("$game_switches[#{SW_MANTIS_DONE_CAVE}] && !$game_switches[#{SW_CAVE_IN}]", proc {
      script "$game_temp.mg_lit = [30, 55, 64]"                     # (en la oscuridad, con luz: si no, no se veria nada)
      script "MGDetour.run($game_player, #{SNAKE_IN[0]}, #{SNAKE_IN[1]}, 3)"   # (Snake da unos pasos; Meryl, detras, se le pone a la izquierda)
      wait 6
      script "e = $game_map.events[30]; e.through = true; MGDetour.run(e, #{SNAKE_IN[0] - 2}, #{SNAKE_IN[1]}, 3)"
      wait_moves
      script "$game_map.events[30].turn_right; $game_player.turn_left"
      say "Meryl: ¿Podría haber lobos por aquí?"
      say "Snake: Mightyena. Evolucionan de Poochyena y cazan en manada."
      say "Meryl: ¿Cómo es que sabes tanto?"
      say "Snake: Yo llevo trineos de Mightyena. Soy un musher."
      script "e = $game_map.events[30]; MGDetour.walk(e, #{SNAKE_IN[0]}, #{SNAKE_IN[1] - 1}); e.turn_down; $game_player.turn_up"   # (se le pone delante)
      say "Meryl: Yo iré delante."
      say "Meryl: Snake, tú sígueme."
      script "e = $game_map.events[30]; #{ruta.([[SNAKE_IN[0], TUNNEL_Y], [jx, TUNNEL_Y], [jx, by], [jx + 1, by], [jx + 1, by - 2], [bx - 2, by - 2], [bx - 2, by]])}"   # (y ahi ya anda normal)
      script "MGScene.send_out(55, 'Followers/ARCANINE', #{bx - 1}, #{by}, 6); $game_map.events[30].turn_right"
      say "Meryl: ¡Arcanine, aparta esa roca!"
      script "MGRocks.push($game_map.events[64], 6)"                  # (resbala por el hielo hasta el otro lado: tapa el hueco de abajo)
      wait 20
      script "MGScene.recall(55)"
      script "e = $game_map.events[30]; #{ruta.([[bx, by], [bx, by + 2], [EXIT_X, by + 2], [EXIT_X, EXIT_Y], MERYL_OUT])}; e.turn_down"
      script "MGScene.hide(30); $game_temp.mg_lit = nil"
      switch SW_CAVE_IN, true                                       # (y ya es la Meryl que espera al otro lado)
      script "MGCam.back"
    }, nil)
    self_switch "A", true
  })
  # los lobos de Sniper Wolf: en la camara helada, en el paso de arriba, en la gruta y en la bolsa de abajo
  CVP["wolves"].each_with_index do |(x, y, n), i|                   # (de donde salen y cuantas casillas recorren: cueva_blocks WOLVES)
    ev[40 + i] = wolf(40 + i, x, y, [:right] * n + [[:wait, 40]] + [:left] * n + [[:wait, 40]], dir: 6)
  end
  # al otro lado, junto a la puerta 5: Meryl con un lobo y un cachorro, que parecen dociles a su lado (guion, 3049-3052; de vez en cuando,
  # un corazon). Al entrar Snake en la sala, el lobo le da una vuelta, carinoso, y Meryl le suelta lo de los perros; despues ella ya le
  # sigue (el acompanante) y los perros se quedan. Si saca la caja de carton en la sala, el cachorro va solo y la marca: la mancha (la de
  # Otacon, en cemento mojado) se queda en el suelo y con la caja los lobos ya no le hacen caso a Snake (MGGuard::WOLF_SCENT_SW)
  ox, oy = MERYL_OUT
  ev[50] = event(50, "Meryl", ox, oy, [page, page(graphic: "meryl", switch: SW_CAVE_IN), page(switch: SW_CAVE_EXIT)])
  ev[59] = event(59, "Acompanante", ox, oy, [page, page(graphic: "meryl", switch: SW_CAVE_EXIT, through: true)])
  [[51, "Mightyena", WOLF_OUT], [52, "Poochyena", PUP_OUT]].each do |id, sp, (x, y)|
    ev[id] = event(id, id == 51 ? "Mightyena" : "Cachorro", x, y, [page(graphic: "Followers/#{sp.upcase}", step_anime: true,
                                                                        list: cmds { script "pbSEPlay('Cries/#{sp.upcase}'); MGScene.heart(#{id})" })])
  end
  ev[56] = event(56, "Corazones", 0, 0, [page, page(trigger: 4, switch: SW_CAVE_IN, list: cmds {   # (de vez en cuando, a uno de los dos)
    wait 90; script "MGScene.heart(51)"; wait 140; script "MGScene.heart(52)"; wait 60; script "MGScene.heart([51, 52].sample)"
  })])
  room = "$game_player.x.between?(54, 63) && $game_player.y.between?(#{oy - 1}, 17)"   # (en la sala, sin pegarse a las paredes)
  ev[53] = zone_call(53, "Encuentro", "$game_switches[#{SW_CAVE_IN}] && !$game_switches[#{SW_CAVE_EXIT}] && $game_player.y <= #{oy + 4} && #{room}", cmds {
    script "MGScene.circle(51)"                                       # (el lobo le da una vuelta, con su corazon)
    script "e = $game_map.events[51]; MGDetour.walk(e, #{WOLF_OUT[0]}, #{WOLF_OUT[1]}); e.turn_down"
    script "MGScene.face(50); $game_map.events[50].turn_toward_player"
    say "Meryl: Snake, ¿qué ha pasado? Creía que eras bueno con los perros."
    script "e = $game_map.events[50]; p = $game_player; e.through = true; MGDetour.walk(e, p.x, p.y + 1); e.turn_up"   # (y se le pone detras
    script "MGFollow.take_over(50)"                                   #  para seguirle)
    switch SW_CAVE_EXIT, true
    self_switch "A", true
  })
  ev[58] = event(58, "Charco", 0, 0, [page(through: true), page(graphic: "mancha_cemento", dir: 8, through: true, self_sw: "A")])   # (MGRocks.remember)
  ev[57] = zone_call(57, "Caja", "$game_switches[#{SW_CAVE_EXIT}] && !$game_switches[#{SW_CAVE_SCENT}] && $game_player.mg_boxed? && !$game_player.moving? && #{room}", cmds {
    script "p = $game_player; e = $game_map.events[52]; e.through = true; MGDetour.walk(e, p.x + (e.x > p.x ? 1 : -1), p.y); e.turn_toward_player"
    wait 10
    script "s = $game_map.events[58]; s.moveto($game_player.x, $game_player.y + 1); MGRocks.remember(s); $game_self_switches[[#{CUEVA}, 58, 'A']] = true; $game_map.refresh"
    [2, 4, 6, 8].each { |d| script "$game_map.events[58].turn_generic(#{d})"; wait 6 }   # (la mancha crece: sus cuatro tamanos)
    script "MGScene.heart(52)"
    wait 10
    say "Meryl: ¡Qué estás haciendo!"
    switch SW_CAVE_SCENT, true
    script "e = $game_map.events[52]; MGDetour.walk(e, #{PUP_OUT[0]}, #{PUP_OUT[1]}); e.turn_down"
    self_switch "A", true
  })
  # los objetos (docs/objetos.md: de la Cueva) y la roca de Fuerza del callejon
  it = CVP["items"]
  ev[60] = item_ball(60, *it["ice"], ":DUSKSTONE")
  ev[61] = item_ball(61, *it["column1"], ":SILVERPOWDER")
  ev[62] = item_ball(62, *it["column2"], ":TM12")
  ev[63] = item_ball(63, *it["rincon"], ":TM79")
  ev[65] = item_ball(65, *it["ice2"], ":TM30")                     # (el segundo del lago helado: hay que desviarse resbalando)
  ev[64] = event(64, "StrengthBoulder", *CVP["boulder"], [page(graphic: "roca_fuerza", trigger: 1, list: cmds { script "pbPushThisBoulder" })])
  ev
end
