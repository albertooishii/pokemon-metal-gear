# Eventos de la Cueva (mapa 98; MGS1, cap. 13 "Una loba y su presa"). Plano: work/planos/cueva_plano.py; bloques: tools/blocks/cueva_blocks.py.
# Tras Psycho Mantis, Meryl llega con Snake a la entrada, oye a los lobos (guion, lineas 3025-3029) y se va delante. La cueva esta a oscuras (DarkMap: dan luz las linternas y el cemento de la entrada y la salida; con las gafas de vision nocturna se ve todo) y la patrullan los
# lobos de Sniper Wolf (Mightyena: evlib wolf). Al otro lado espera Meryl con un lobo y un cachorro (lineas 3049-3052); el cachorro marca
# la caja de carton y con ella los lobos dejan en paz a Snake (como en MGS1). Puzles: el lago helado (resbala) y la roca de Fuerza entre la
# columna y la antesala (Meryl, fuera de camara, la deja tapando el hueco de abajo: a la vuelta se aparta). Arriba, la puerta 5 al pasillo
# subterraneo (pasillo_events.rb).
require_relative "evlib"
require_relative "hangar_events"          # item_ball, OPEN_LEAF
require_relative "almacen_events"         # COMANDANTE
require "json"
CUEVA = 98
CVP = JSON.parse(File.read("work/blocks/cueva_points.json"))
CMD_CAVE = JSON.parse(File.read("work/blocks/comandante_points.json"))["cave"]   # (el final del pasillo oculto de la Sala del Comandante)
CAVE_FRAMES = gate_frames("work/blocks/cueva_blocks.json", CVP["door_cells"])   # (la puerta 5 abriendose: MGGate)
SW_MANTIS_DONE_CAVE = 172                 # (Mantis vencido: comandante_events SW_MANTIS_DONE)
SW_CAVE_SCENT = 177                       # la caja marcada por el cachorro (MGGuard::WOLF_SCENT_SW)
SW_CAVE_EXIT = 178                        # Snake ha llegado hasta Meryl, al otro lado de la cueva
SW_CAVE_IN = 179                          # la escena de la entrada ya vista (Meryl se ha metido por la grieta)
SW_CAVE_DOOR5 = 181                       # la puerta 5, abierta
SW_CAVE_WOLVES = 189                      # el Lycanroc dominante y los suyos, vencidos (acosaban a Meryl y a los cachorros: MGTotem, dominante.rb)
WOLF_RING = [[57, 13], [58, 13], [59, 13], [60, 13], [61, 13], [61, 14], [61, 15], [60, 15], [59, 15], [58, 15], [57, 15], [57, 14]]
#                                                                       (la vuelta de los cachorros al celebrarlo, alrededor de Snake (58,14)
#                                                                       y Meryl (60,14), con una casilla entre los dos: el autor)
PASILLO = 99                              # el Pasillo subterraneo, tras la puerta 5 (pasillo_events.rb)
SW_PASS_SHOT = 184                        # alli, Meryl herida por Sniper Wolf (ya no sigue a Snake)
PASS_ARRIVAL = 22                         #   y su escena de llegada (se entra a oscuras hasta verla)
PP = JSON.parse(File.read("work/blocks/pasillo_points.json"))
CAVE_TO_PASS = CVP["north"].map(&:first).zip(PP["arrive"].map(&:first)).to_h   # columna de la puerta 5 => la de su llegada en el Pasillo
SC = CVP["scene"]                         # (los sitios de las escenas: cueva_blocks SCENE)
MERYL_IN = SC["meryl_in"]                 # Meryl al llegar, detras de Snake (que sube por las escaleras); el sube hasta SNAKE_IN y ella se le
SNAKE_IN = SC["snake_in"]                 #   pone dos casillas a la izquierda
MERYL_OUT, PLAY = SC["meryl_out"], SC["play"]   # al otro lado, junto a la puerta 5 (con luz: oscuridad.rb): Meryl y el corro de los Pokemon

def cueva_events
  ev = {}
  CVP["south"].each_with_index do |(x, y), i|                      # bajando las escaleras (4 de ancho): al pasillo oculto (2), delante de su final
    cx, cy = CMD_CAVE[(i - 1).clamp(0, CMD_CAVE.size - 1)]
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { door_exit COMANDANTE, cx, cy + 1, 2 })])
  end
  # la puerta 5: la compuerta (como la del almacen del Canon: MGGate), que se abre con la tarjeta de nivel 5, desde ella o desde su lector;
  # abierta, se sigue por ella
  n = CVP["south"].size + 1
  open5 = cmds { if_else("pbMGKeycardLevel >= 5", gate_unlock(SW_CAVE_DOOR5), proc { se "MGS doorbuzz"; say "La compuerta está cerrada. Hace falta una tarjeta de nivel 5." }) }
  CVP["north"].each_with_index do |(x, y), i|
    ev[n + i] = event(n + i, "Puerta", x, y, [page(list: open5), page(trigger: 1, switch: SW_CAVE_DOOR5, list: cmds {
      script "MGGate.open"; door_exit PASILLO, CAVE_TO_PASS[x], PP["arrive"][0][1], 8, dark: "!$game_self_switches[[#{PASILLO}, #{PASS_ARRIVAL}, 'A']]" })])
  end
  rx, ry = CVP["north"][-1]
  ev[n + 2] = event(n + 2, "Puerta", rx + 1, ry, [page(list: open5), page(switch: SW_CAVE_DOOR5)])   # (su lector)
  # la del laboratorio secreto (lab_secreto_events.rb): de tarjeta como las del B1, de nivel 7 (la de Raven): se abre y se entra (la hoja y su lector)
  ls = JSON.parse(File.read("work/blocks/lab_secreto_points.json"))["arrive"]
  lab = cmds { if_else("pbMGKeycardLevel >= 7", proc { se "Door enter"; move(n + 3, OPEN_LEAF); door_exit 123, ls[0], ls[1], 8 },
                       proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel 7." }) }
  lx, ly = CVP["lab_door"]
  ev[n + 3] = event(n + 3, "Puerta", lx, ly, [page(graphic: "door_b1", list: lab)])
  ev[n + 4] = event(n + 4, "Puerta", lx + 1, ly, [page(list: lab)])
  # las linternas: lo unico que da luz en la cueva (oscuridad.rb)
  CVP["lamps"].each_with_index { |(x, y), i| ev[10 + i] = event(10 + i, "Linterna", x, y, [page])}
  # la entrada: Meryl llega detras de Snake (le venia siguiendo); el da unos pasos y ella se le pone a la izquierda; se oyen aullidos todo
  # el rato y, tras hablar, ella se le pone delante, saca a su Arcanine (que les alumbra el camino) y se van, el delante y ella detras:
  # suben a la sala de cemento y salen de pantalla por el tunel de la derecha (como en MGS1, sin verles el recorrido). Ya espera al otro lado, con el
  # lobo y el cachorro, y la roca del puzle queda donde la deja su Arcanine al pasar, tapando el hueco por el que ella ha subido (Snake
  # tendra que dar toda la vuelta)
  ev[30] = event(30, "Meryl", *MERYL_IN, [page, page(graphic: "meryl", dir: 8, switch: SW_MANTIS_DONE_CAVE), page(switch: SW_CAVE_IN)])
  ev[55] = event(55, "Arcanine", 0, 0, [page(through: true)])         # (el de la escena; el que juega al otro lado, el 54)
  howl = "pbSEPlay(['Cries/MIGHTYENA', 'Cries/MIGHTYENA', 'Cries/POOCHYENA'].sample, 30 + rand(25), 55 + rand(35))"   # (a lo lejos, con eco)
  ev[32] = event(32, "Aullidos", 0, 0, [page, page(trigger: 4, switch: SW_MANTIS_DONE_CAVE, list: cmds {   # (los lobos, mientras dura la escena
    script howl; wait 50; script howl; wait 85; script howl; wait 35; script howl; wait 110   #  de la entrada)
  }), page(switch: SW_CAVE_IN)])
  ev[31] = arrival_call(31, "Entrada", cmds {
    if_else("$game_switches[#{SW_MANTIS_DONE_CAVE}] && !$game_switches[#{SW_CAVE_IN}]", proc {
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
      script "$game_map.events[30].turn_up"
      script "MGScene.send_out(55, 'Followers/ARCANINE', #{SNAKE_IN[0]}, #{SNAKE_IN[1] - 2}, 8); pbSEPlay('Cries/ARCANINE'); $game_temp.mg_lit = [[55, 120]]"   # (su
      wait 16                                                        #  Arcanine, delante de ella; con su fuego, luz)
      script "$game_map.events[30].turn_down"
      say "Meryl: Snake, tú sígueme."
      script "MGCam.look(#{SNAKE_IN[0] + 2}, #{SNAKE_IN[1] - 5})"     # (la camara sube un poco, sin que pasen bajo el radar)
      move_nowait 55, [:up] * 5 + [:right] * 12 + [:up] * 3 + [:right] * 5   # (el delante y ella detras, por su rastro: suben, cruzan la sala a
      move_nowait 30, [:up] * 6 + [:right] * 12 + [:up] * 3 + [:right] * 4   #  oscuras, que el alumbra, y salen por el tunel de la derecha)
      wait 30
      script "MGCam.look(#{SNAKE_IN[0] + 7}, #{SNAKE_IN[1] - 9}, 3.0)" # (y les acompana hacia la derecha, hasta el tunel: no por debajo del radar)
      wait_moves
      script "MGScene.hide(30); MGScene.hide(55); $game_temp.mg_lit = nil; r = $game_map.events[64]; r.moveto(#{CVP["boulder_end"].join(", ")}); MGRocks.remember(r)"   # (la roca, ya al otro lado)
      script "MGCam.back"
      switch SW_CAVE_IN, true                                       # (y ya es la Meryl que espera al otro lado)
    }, nil)
    self_switch "A", true
  })
  # los lobos de Sniper Wolf: en la camara helada, en el paso de arriba, en la gruta y en la bolsa de abajo
  CVP["wolves"].each_with_index do |(x, y, n), i|                   # (de donde salen y cuantas casillas recorren: cueva_blocks WOLVES)
    ev[40 + i] = wolf(40 + i, x, y, [:right] * n + [[:wait, 40]] + [:left] * n + [[:wait, 40]], dir: 6)
  end
  # al otro lado, junto a la puerta 5: Meryl mirando como juegan el lobo, el cachorro y su Arcanine, que se persiguen en corro, dociles
  # (guion, 3049-3052; de vez en cuando, un corazon). Al entrar Snake en la sala, el lobo deja el corro para darle una vuelta, carinoso, y
  # Meryl le suelta lo de los perros; despues guarda a su Arcanine y ya le sigue (el acompanante) y los perros se quedan jugando. Si saca
  # la caja de carton en la sala, el cachorro va solo y la marca: la mancha (la de Otacon, en cemento mojado) se queda en el suelo y con
  # la caja los lobos ya no le hacen caso a Snake (MGGuard::WOLF_SCENT_SW)
  ox, oy = MERYL_OUT
  my = oy + 2                                                         # (Meryl, acosada: abajo, mirando a los Lycanroc, que estan arriba; el autor)
  ev[50] = event(50, "Meryl", ox, my, [page, page(graphic: "meryl", dir: 8, switch: SW_CAVE_IN), page(switch: SW_CAVE_EXIT)])
  ev[59] = event(59, "Acompanante", ox, oy, [page, page(graphic: "meryl", switch: SW_CAVE_EXIT, through: true), page(switch: SW_PASS_SHOT)])
  # el corro: 3x2 casillas que recorren en el sentido de las agujas del reloj, cada uno en una de por medio (nunca se pisan), con algun
  # salto a la vez y un respiro entre vuelta y vuelta; si algo les corta el paso, esperan (asi no se descolocan)
  px, py = PLAY
  ring = [[px, py], [px + 1, py], [px + 2, py], [px + 2, py + 1], [px + 1, py + 1], [px, py + 1]]
  laps = ->(k) { st = %i[right right down left left up].rotate(k); st[0, 3] + [[:jump, 0, 0]] + st[3, 3] + [[:wait, 10]] + st + [[:wait, 30]] }
  [[51, 0], [52, 2]].each do |id, k|                                 # (dos Poochyena, los cachorros: el autor)
    scared = page(graphic: "Followers/POOCHYENA", dir: 8, switch: SW_CAVE_IN, step_anime: true)   # (acosados, detras de Meryl: el evento 67 los pone ahi)
    pg = page(graphic: "Followers/POOCHYENA", switch: SW_CAVE_IN, switch2: SW_CAVE_WOLVES, step_anime: true, speed: 3, freq: 6, route: route(laps.(k), skippable: false),
              list: cmds { script "pbSEPlay('Cries/POOCHYENA'); MGScene.heart(#{id})" })   # (a paso normal)
    ev[id] = event(id, "Cachorro", *ring[k], [page, scared, pg])
  end
  # mientras los acosan, los cachorros a los lados de Meryl (al cargar el mapa; vencidos los lobos, en su corro)
  ev[67] = event(67, "Acoso", 0, 0, [page, page(trigger: 4, switch: SW_CAVE_IN, list: cmds {
    script "[[51, #{ox - 2}], [52, #{ox}]].each { |i, x| e = $game_map.events[i]; e.moveto(x, #{my + 1}); e.turn_up }"   # (detras de Snake y de Meryl)
    script "$game_map.events[@event_id].erase"
  }), page(switch: SW_CAVE_WOLVES)])
  # los que los acosan: el Lycanroc nocturno, el dominante, y dos Rockruff, arriba, mirando hacia abajo, a Meryl y los cachorros
  # (todo centrado entre Snake y Meryl, una casilla a la izquierda de ella: el autor)
  [[68, "Lycanroc", "LYCANROC_1", ox - 1, oy - 1], [69, "Rockruff", "ROCKRUFF", ox - 3, oy], [70, "Rockruff", "ROCKRUFF", ox + 1, oy]].each do |id, name, g, x, y|
    ev[id] = event(id, name, x, y, [page, page(graphic: "Followers/#{g}", dir: 2, switch: SW_CAVE_IN, step_anime: true), page(switch: SW_CAVE_WOLVES)])
  end
  ev[56] = event(56, "Corazones", 0, 0, [page, page(trigger: 4, switch: SW_CAVE_IN, list: cmds {   # (de vez en cuando, a uno, si se le ve)
    wait 90; script "MGScene.heart(51, seen: true)"; wait 140; script "MGScene.heart(52, seen: true)"; wait 60; script "MGScene.heart([51, 52].sample, seen: true)"
  })])
  room = "$game_player.x.between?(54, 63) && $game_player.y.between?(#{oy - 1}, 17)"   # (en la sala, sin pegarse a las paredes)
  # al subir a la antesala tras el puzle de la roca (el autor): un gruñido del Lycanroc y el grito de Meryl, en la sala de arriba; la camara
  # sube a verla un momento y vuelve; Snake, para si. Una vez
  ev[71] = zone_call(71, "Grito de Meryl", "$game_switches[#{SW_CAVE_IN}] && !$game_switches[#{SW_CAVE_EXIT}] && $game_player.x.between?(53, 64) && $game_player.y.between?(24, 29)", cmds {
    script "pbSEPlay('Cries/LYCANROC_1', 90, 85); $game_screen.start_shake(2, 8, 12)"; wait 10
    script "MGCam.look(#{ox - 1}, #{oy + 1}, 0.7)"; wait 10          # (la sala de arriba: Meryl y los cachorros, acosados)
    say "Meryl: ¡Aaah! ¡Atrás! ¡Fuera de aquí!"
    script "pbSEPlay('Cries/ROCKRUFF', 80, 100)"; wait 10
    say "Meryl: ¡Snake! ¿Dónde estás?"
    script "MGCam.back(0.6); $game_player.turn_up"; wait 6
    whisper "Snake", "¡Meryl! Viene de ahí arriba..."
    self_switch "A", true
  })
  # al llegar Snake: el Lycanroc se vuelve hacia el, Meryl le pide ayuda y, los dos juntos, contra el dominante (MGTotem: llama a los Rockruff).
  # Vencido, los lobos huyen y los cachorros dan una vuelta alrededor de los dos, con sus corazones (el autor); luego, a su corro, y Meryl
  # ya le sigue. Si se pierde, el GAME OVER de siempre
  ev[53] = zone_call(53, "Encuentro", "$game_switches[#{SW_CAVE_IN}] && !$game_switches[#{SW_CAVE_EXIT}] && $game_player.y <= #{oy + 4} && #{room}", cmds {
    script "pbSEPlay('Cries/LYCANROC_1')"
    wait 20
    script "MGScene.path_to($game_player, #{ox - 2}, #{my}); MGScene.face(50); $game_map.events[50].turn_toward_player"   # (Snake, a su lado,
    #                                                                     con una casilla entre los dos)
    say "Meryl: ¡Snake! ¿Qué ha pasado? Creía que eras bueno con los Pokémon lobo."
    say "Meryl: Este Lycanroc no nos deja en paz, ni a mí ni a los cachorros. ¡Échame una mano!"
    script "$game_map.events[50].turn_up; $game_player.turn_up"      # (los dos, de cara a los Lycanroc)
    if_script("MGTotem.start(:LYCANROC, 27, form: 1, hp_level: 2, calls: :ROCKRUFF, partner: [:MERYLCUEVA, 'Silverburgh'])") {   # (true: ganado)
      script "[68, 69, 70].each { |i| $game_map.events[i].turn_up; $game_map.events[i].jump(0, 0) }"   # (huyen)
      wait 12
      script "MGLab.tween(0.4) { |k| [68, 69, 70].each { |i| $game_map.events[i].opacity = (255 * (1 - k)).round } }; [68, 69, 70].each { |i| MGScene.hide(i); $game_map.events[i].through = true; $game_map.events[i].opacity = 255 }"
      script "$game_map.events[50].turn_up; $game_player.turn_up"
      script "pbSEPlay('Cries/POOCHYENA'); MGScene.lap([51, 52], #{WOLF_RING.inspect})"   # (la celebracion: una vuelta alrededor de los dos)
      script "MGScene.face(50); $game_map.events[50].turn_toward_player"
      say "Meryl: Míralos... Parece que a ti también te han cogido cariño."
      script "[[51, #{ring[0].join(', ')}], [52, #{ring[2].join(', ')}]].each { |i, x, y| e = $game_map.events[i]; e.through = true; MGDetour.walk(e, x, y); e.through = false }"   # (a su corro)
      switch SW_CAVE_WOLVES, true
      script "e = $game_map.events[50]; p = $game_player; e.through = true; MGDetour.walk(e, p.x, p.y + 1); e.turn_up"   # (y se le pone
      script "MGFollow.take_over(50)"                                 #  detras para seguirle)
      switch SW_CAVE_EXIT, true
      self_switch "A", true
    }
  })
  ev[58] = event(58, "Charco", 0, 0, [page(through: true), page(graphic: "mancha_cemento", dir: 8, through: true, self_sw: "A")])   # (MGRocks.remember)
  ev[57] = zone_call(57, "Caja", "$game_switches[#{SW_CAVE_EXIT}] && !$game_switches[#{SW_CAVE_SCENT}] && $game_player.mg_boxed? && !$game_player.moving? && #{room}", cmds {
    script "p = $game_player; e = $game_map.events[52]; MGDetour.pause(e); e.through = true; MGDetour.walk(e, p.x + (e.x > p.x ? 1 : -1), p.y); e.turn_toward_player"
    wait 10
    script "s = $game_map.events[58]; s.moveto($game_player.x, $game_player.y + 1); MGRocks.remember(s); $game_self_switches[[#{CUEVA}, 58, 'A']] = true; $game_map.refresh"
    [2, 4, 6, 8].each { |d| script "$game_map.events[58].turn_generic(#{d})"; wait 6 }   # (la mancha crece: sus cuatro tamanos)
    script "MGScene.heart(52)"
    wait 10
    if_script("MGFollow.ev") { say "Meryl: ¡Qué estás haciendo!" }   # (si va con Snake: herida por Sniper Wolf, ya no)
    switch SW_CAVE_SCENT, true
    script "e = $game_map.events[52]; MGDetour.resume(e); e.through = false"   # (vuelve al corro)
    self_switch "A", true
  })
  # los objetos (docs/objetos.md: de la Cueva) y la roca de Fuerza del callejon
  it = CVP["items"]
  ev[60] = item_ball(60, *it["ice"], ":DUSKSTONE")
  ev[61] = item_ball(61, *it["column1"], ":SILVERPOWDER")
  ev[62] = item_ball(62, *it["column2"], ":TM12")
  ev[63] = item_ball(63, *it["rincon"], ":TM79")
  ev[65] = item_ball(65, *it["ice2"], ":TM30")                     # (el segundo del lago helado: hay que desviarse resbalando)
  # la bomba de Ocelot (MGS1, cap. 17, guion 4002-4004): tras la fuga, nada mas entrar con ella en la mochila, el aviso de Garganta
  # Profunda; desde ahi corre su temporizador (MGBomb, tortura.rb)
  ev[66] = zone_call(66, "Bomba de Ocelot", "$bag.has?(:TIMEBOMB)", cmds {
    wait 40
    script 'MGCodec.call(:noise, "140.48")'
    say "Garganta Profunda: Snake, ¡hay una bomba entre tus objetos! ¡Rápido! ¡Lánzala lejos!"
    say "Snake: ¿Quién demonios eres? ¿Uno de ellos?"
    say "Garganta Profunda: Lo sabrás a su debido tiempo."
    script "MGCodec.close; MGBomb.arm"
    self_switch "A", true
  })
  ev[64] = event(64, "StrengthBoulder", *CVP["boulder"], [page(graphic: "roca_fuerza", trigger: 1, list: cmds { script "pbPushThisBoulder" })])
  ev
end
