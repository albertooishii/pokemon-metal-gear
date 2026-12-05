# Eventos del Sotano B2, la Armeria (mapa 88), segun el plano work/capturas/plano_b2.png y MGS1. Las casillas salen de
# work/blocks/b2_points.json (python3 tools/blocks/b2_blocks.py).
require_relative "evlib"
require_relative "dock_events"            # guard(), look_after()
require_relative "hangar_events"          # item_ball(), lift_events(), card_door()
require "json"
B2, B2S = 88, 89                                                # la Armeria y su zona sur (mapa aparte)
B2P = JSON.parse(File.read("work/blocks/b2_points.json"))
SY = B2P["south_top"]
# sin cables (para MGTiles.swap): la capa de los cables tendidos, vacia, y las casillas de las cargas, con su baldosa sin cable
B2SJ = JSON.parse(File.read("work/blocks/b2s_blocks.json"))
CUT = begin
  c = {}
  B2SJ["layers"][1].each_with_index { |row, y| row.each_with_index { |v, x| c[[x, y]] = [x, y, nil, -1, nil] if v >= 0 } }
  B2P["wire_cells"].each { |x, y| (c[[x, y - SY]] ||= [x, y - SY, nil, nil, nil])[4] = B2SJ["extra"]["nowire_#{x}_#{y}"] }
  c.values
end                                           # fila del plano completo donde empieza el mapa de la zona sur
SW_B2_ROOMS = [123, 124, 139, 126, 127, 128]                   # puertas de las armerias abiertas (la 125 es SW_HELI_GUARDS)
SW_B2_DOOR4 = 129                                               # puerta de nivel 2 (a la sala de Ocelot; en MGS1, de nivel 4)
SW_OCELOT = 130                                                 # ya ha sido la escena de Ocelot (y el Ninja)
SW_BAKER = 131                                                  # Baker ha muerto (cap. 5)
SW_TELESCOPE = 185                                              # el Telescopio, conseguido (pasillo_events SW_PASS_SCOPE)
SW_B2_SIDE = [213, 214]                                         # las armerias de detras del muro de la derecha de la zona sur, abiertas
SW_B2_LASERS = [188, 190, 191]                                  # los rayos de la armeria del Telescopio han saltado: entra un guardia, cada vez
LASER_GUARDS = { 121 => "Zulu", 122 => "November", 123 => "Omega" }   #   otro (MGBeams); vencidos los tres, se apagan (189)
SW_B2_LASERS2 = [193, 194, 195]                                 # lo mismo en la armeria de nivel 2 (se puede entrar mucho antes: sus guardias,
LASER_GUARDS2 = { 124 => "Kappa", 125 => "Lambda", 126 => "Sigma" }   #   de nivel 12-14); vencidos los tres, se apagan (192)
BAKER_EV, OCELOT_EV, NINJA_EV = 54, 55, 56
BAKER_WALL = [B2P["baker"][0] + 2, B2P["ocelot_room"][1] - SY]               # (donde Snake lo deja, apoyado en la pared del fondo)

# Muro tapado con cemento (MGS1): el parche (charset c4_wall, las dos filas del hueco); con el C4, MGC4.blast lo quita y
# el hueco queda abierto. Como las puertas con tarjeta, desde el otro lado del muro se llega hasta el mismo parche.
# exit: [mapa, x, y, dir] si por el hueco se pasa a otro mapa
# graphic/blocks: en un muro grueso, el cemento alto (c4_wall_tall) y eventos que bloquean el resto del hueco ([id, fila]),
# que se vuelan a la vez
def c4_wall(ev, id, x, yb, exit: nil, graphic: "c4_wall", blocks: [])
  use = cmds { script "MGC4.blast(#{[id, *blocks.map(&:first)].inspect})" }
  ev[id] = event(id, "Muro de cemento", x, yb, [page(graphic: graphic, dir: 2, list: use),
                                                page(self_sw: "A", trigger: exit ? 1 : 0, list: cmds { transfer(*exit) if exit })])
  blocks.each { |bid, y| ev[bid] = event(bid, "Muro de cemento", x, y, [page(graphic: "door_block", dir: 2, list: use), page(self_sw: "A", through: true)]) }
end

# paso a otro mapa al pisar la casilla (por un hueco o una puerta abierta: switch)
def map_exit(ev, id, x, y, dest, switch: nil)
  ev[id] = event(id, "Salida", x, y, [page(switch: switch, trigger: 1, through: true, list: cmds { transfer(*dest) })])
end

def b2_events
  ev = {}
  lift_events(ev, [1, 2, 3, 4], 17, 5, [B2P["lift"][1][0] + 1, 9])             # cabina detras del muro del fondo
  B2P["rooms"].each_with_index { |(x, yb, lv), i| card_door(ev, 5 + i * 3, x, yb, lv, SW_B2_ROOMS[i], 60 + i) }   # 5..22: armerias (lectores 60..65)
  dx, dy = B2P["door4"]; sx, sy = B2P["south_c4"]                              # el muro sur del pasillo: a la zona sur
  card_door(ev, 23, dx, dy, 2, SW_B2_DOOR4, 66)                                 # 23: a la sala de Ocelot (lector 66)
  map_exit(ev, 96, dx, dy, [B2S, dx, dy - SY + 1, 2], switch: SW_B2_DOOR4)
  B2P["c4"].each_with_index { |(x, yb), i| c4_wall(ev, 26 + i * 3, x, yb) }     # 26, 29: muros cementados de los cuartos del fondo
  c4_wall(ev, 32, sx, sy, exit: [B2S, sx, sy - SY + 1, 2])                      # 32: el del pasillo de la izquierda, a la zona sur
  # objetos (MGS1: C4 en la armeria de nivel 1 de arriba; granadas, municion... adaptados a Pokemon)
  ev[44] = chest(44, 18, 17, B2, ":C4", "chest_c4"); ev[59] = chest_side(59, 17, 17, B2, 44)   # el C4, en su caja-cofre (como los objetos clave del Hangar)
  # sus tres taquillas (Twin Snakes; el autor), entre la estanteria y la madera: lo que Snake ve dentro la primera vez que se mete
  ev[130] = locker_event(130, 19, 16, ["Un uniforme de repuesto. Por dentro de la puerta, un póster de una campeona de la Liga con su Milotic.", "...Bonito Milotic."])
  ev[131] = locker_event(131, 20, 16, ["Una lista de inventario: «Granadas, C4, Poké Ball... y el Grimer que alguien dejó en la caja de la munición. Que no se repita».",
                                       "Eso explica el olor."])
  ev[132] = locker_event(132, 21, 16, ["Detrás de unas botas hay una granada olvidada..."], item: "STUNGRENADE")
  ev[45] = item_ball(45, 9, 28, ":STUNGRENADE")                                 # (los objetos, contra las paredes o los muebles)
  ev[133] = locker_event(133, 17, 28, ["Entre la ropa, alguien guardaba su propia reserva de Poké Ball..."], item: "GREATBALL", count: 2)   # (MGS1: municion;
                                                                              #   la taquilla de la armeria de nivel 1 de abajo, en la esquina; el autor)
  ev[47] = item_ball(47, 11, 5, ":CHAFFGRENADE")                              # cuartos de detras del muro del fondo (con C4)
  ev[48] = small_chest(48, 29, 3, ":MAGNET")                                     # cuarto del C4 (MGS1: municion y C4): objetos para llevar,
  ev[95] = small_chest(95, 28, 3, ":SILKSCARF")                             #   en medio y al fondo, pegado a la estanteria
  ev[58] = small_chest(58, 33, 28, ":TM34")                                      # armeria de nivel 2 (MGS1: el FA-MAS; con la tarjeta de Baker): las armas son MT
  ev[112] = small_chest(112, 28, 28, ":TM23")                                    #   (como en Pokemon, ninguna MT antes de la de Ocelot), al fondo con el detector
  [[113, 28, 17, :TM47], [114, 31, 16, :TM74], [115, 30, 16, :TM91],          # armeria de nivel 3 (MT de Acero) y de nivel 5 (de tipo Normal):
   [116, 10, 16, :TM17], [117, 11, 16, :TM90], [118, 11, 18, :TM75]].each { |i, x, y, it| ev[i] = small_chest(i, x, y, ":#{it}") }   # (en cajitas: almacen)   #   premio por volver con la tarjeta
  ev[110] = chest(110, 31, 28, B2, ":MINEDETECTOR", "chest_detector"); ev[111] = chest_side(111, 30, 28, B2, 110)   #   y el detector de minas (MGS1, cap. 7)
  ev[119] = chest(119, 9, 16, B2, ":ZOOMLENS", "chest_telescope", after: proc {   # el Telescopio (MGS1: el PSG1, en la armeria de nivel 5),
    switch SW_TELESCOPE, true                                                   #   al fondo: para el Pasillo subterraneo. Al cogerlo llama el
    script 'MGCodec.call(:campbell, "140.85")'                                  #   Coronel (MGS1)
    say "Campbell: ¿Tiene un Telescopio? Con él, uno de sus Pokémon puede enfrentarse a Sniper Wolf. ¡Dese prisa y salve a Meryl!"
    script "MGCodec.close"
  })
  ev[120] = chest_side(120, 8, 16, B2, 119)
  LASER_GUARDS.each_with_index { |(id, n), i| ev[id] = guard(id, 8, 22, n, 8, nil, switch: SW_B2_LASERS[i]) }   # los que entran si saltan sus
  LASER_GUARDS2.each_with_index { |(id, n), i| ev[id] = guard(id, 30, 34, n, 8, nil, switch: SW_B2_LASERS2[i]) }
  #                                                                             rayos: desde el pasillo, abriendo la puerta (infrarrojos.rb, MGBeams.alarm!)
  # guardias de la Armeria: uno sube y baja por el pasillo del centro; el otro cruza el de en medio
  ev[51] = guard(51, 14, 11, "Romeo", 2, [:down] * 24 + look_after(:down) + [:up] * 24 + look_after(:up))
  ev[52] = guard(52, 3, 23, "Sierra", 6, [:right] * 33 + look_after(:right) + [:left] * 33 + look_after(:left))
  extra = JSON.parse(File.read("work/blocks/b2_blocks.json"))["extra"]
  id = 67                                                                       # 67..: trampillas
  B2P["traps"].each_with_index { |(tx, ty, tw, th), i| trapdoor(ev, id, tx, ty, tw, th, i, extra); id += tw * th }
  ev
end

# Zona sur de la Armeria (mapa aparte; MGS1: la parte abandonada, con interferencias): pasillos a los lados, la sala de
# Ocelot en medio y el muro de abajo con tres muros cementados. Se entra por el hueco del C4 o por la puerta de nivel 2
# (los mismos numeros de evento que tenian en la Armeria)
def b2s_events
  ev = {}
  dx, dy = B2P["door4"]; sx, sy = B2P["south_c4"]
  card_door(ev, 23, dx, dy - SY, 2, SW_B2_DOOR4, 66)                            # la puerta de nivel 2, desde abajo
  map_exit(ev, 96, dx, dy - SY, [B2, dx, dy - 1, 8], switch: SW_B2_DOOR4)
  map_exit(ev, 97, sx, sy - SY, [B2, sx, sy - 1, 8])                            # el hueco del C4 (de aqui solo se llega por el)
  B2P["band_c4"].each_with_index do |(x, yb), i|                               # 35, 38, 41: el muro de abajo (grueso: el cemento llena
    c4_wall(ev, 35 + i * 3, x, yb - SY, graphic: "c4_wall_tall",                #   el hueco de arriba abajo; 100..108, el resto del hueco)
            blocks: (1..3).map { |k| [100 + (i * 3) + k - 1, yb - SY - k] })
  end
  # las dos armerias de detras del muro de la derecha (MGS1: la B2-I, con la camara, de nivel 4; la B2-J, de nivel 6): puertas laterales
  # (la corredera de la sala de tortura, en el hueco del tabique), con tarjeta
  B2P["side_doors"].each_with_index do |(x, yb, lv), i|
    card_door(ev, 110 + i * 2, x, yb - SY, lv, SW_B2_SIDE[i], nil, graphic: "door_side", gap: 1)
  end
  ev[114] = chest(114, 40, 41 - SY, B2S, ":CAMERA", "chest_camera"); ev[115] = chest_side(115, 39, 41 - SY, B2S, 114)   # la camara, en su maletin
  [[116, 46, 46, ":GREATBALL", 2],                                              # B2-I: municion -> Poke Balls
   [117, 44, 52, ":POKEBALL", 3], [118, 43, 52, ":GREATBALL", 2], [119, 40, 56, ":ULTRABALL", 1],   # B2-J: su municion, las aturdidoras
   [120, 40, 52, ":STUNGRENADE", 2], [121, 45, 56, ":CHAFFGRENADE", 2]].each { |id, x, y, it, n| ev[id] = item_ball(id, x, y - SY, it, n) }   #   y la chaff
  ev[49] = item_ball(49, 37, 47 - SY, ":SUPERPOTION")                          # al fondo del pasillo de la derecha (MGS1: la racion; desde el B2, la Doble)
  ev[50] = item_ball(50, 33, 40 - SY, ":REPEL", 2)                            # (zona de salvajes)
  # al entrar: el radar deja de funcionar (MGS1: el Jefe le avisó de las interferencias)
  ev[53] = event(53, "Interferencias", sx, sy - SY + 1, [page(trigger: 3, list: cmds {
    say "Snake: El radar no funciona... Interferencias electromagnéticas. El Jefe ya me lo advirtió."
    self_switch "A", true
  }), page(self_sw: "A")])
  ocelot_events(ev)
  ev
end

# Sala de Ocelot (MGS1, cap. 4): Baker atado y rodeado de C4; Ocelot sale de detras de una columna, combate, y aparece el
# Ninja con el camuflaje optico: le corta la mano a Ocelot (fuera de plano), libera a Baker y se va gritando
def ocelot_events(ev)
  bx, by = B2P["baker"]; by -= SY
  ev[BAKER_EV] = event(BAKER_EV, "Baker", bx, by, [page(graphic: "baker", dir: 2, list: cmds { say "Baker: Ughhh..." }), page(switch: SW_BAKER, through: true)])
  ev[99] = event(99, "Baker muerto", *BAKER_WALL, [page(through: true), page(graphic: "baker_down", dir: 2, switch: SW_BAKER,   # (muere apoyado en la pared; al
                                                   list: cmds { whisper "Snake", "Ya no respira... El corazón, igual que el Jefe DARPA..." })])   #   examinarlo, Snake, para si)
  ev[OCELOT_EV] = event(OCELOT_EV, "Ocelot", 26, 40 - SY, [page(dir: 4), page(switch: SW_OCELOT)])   # (detras de la columna, sin dibujo hasta que sale: no asoma)
  ev[NINJA_EV] = event(NINJA_EV, "Ninja", 9, 46 - SY, [page(through: true)])
  rx0, ry0, rx1, ry1 = B2P["ocelot_room"]
  trip, room = B2P["trip"].map { |x, y| [x, y - SY] }, [rx0, ry0 - SY, rx1, ry1 - SY]   # (los cables del suelo)
  ev[57] = event(57, "Ocelot y Baker", bx, ry1 - SY, [page(trigger: 1, list: cmds {   # (nada mas entrar por el hueco del C4)
    # como en MGS1, si cae contra Ocelot, CONTINUAR le deja a la puerta de la sala (un paso y vuelve el duelo: gameover.rb)
    script "$PokemonGlobal.mg_entrance = [#{B2S}, #{bx}, #{ry1 - SY + 1}, 8]"
    if_else("$game_self_switches[[#{B2S}, 57, 'D']]", proc {                # reintento (perdio el combate): directo al duelo
      script "$game_map.events[#{OCELOT_EV}].instance_variable_set(:@character_name, 'ocelot'); MGOcelot.stage(22, #{by + 3}, #{bx}, #{ry1 - SY})"
      say "Ocelot: ¡Desenfunde!"
    }, proc {
      script "MGTalkHop.cast('Baker' => #{BAKER_EV}, 'Ocelot' => #{OCELOT_EV}, 'Ninja' => #{NINJA_EV})"   # (saltito al hablar: saltito.rb)
      move -1, [:up] * (ry1 - SY - by - 2) + [:turn_up]                 # hasta el cable de alrededor de Baker
      say "Snake: ¿Llego muy tarde?"
      say "Baker: Ughhh..."
      say "Snake: ¡Está vivo! Usted es el presidente de ArmsTech, Kenneth Baker, ¿no? Tranquilo, he venido a salvarle."
      script 'MGIntro.location("KENNETH BAKER", "Presidente de ArmsTech")'      # su nombre en pantalla, como el Jefe DARPA
      say "Baker: ¡Nooo! No lo toque..."
      say "Snake: ¡C4!"
      # desde detras de la columna, el Meowth de Ocelot le lanza Dia de Pago a los pies (en MGS1, un disparo) y Snake salta atras
      script "MGMoveAnim.play(:PAYDAY, #{OCELOT_EV}, #{bx}, #{by + 1}, fps: 12, path: true)"
      script "$game_player.instance_variable_set(:@direction_fix, true); $game_player.jump(0, 1)"
      wait 16; script "$game_player.instance_variable_set(:@direction_fix, false)"
      say "???: Sí. Toque ese cable y el C4 explotará y acabará con el maldito viejo."
      script "$game_map.events[#{OCELOT_EV}].instance_variable_set(:@character_name, 'ocelot')"
      move OCELOT_EV, [:left, :left] + [:down] * 7 + [:left, :left, :turn_left]   # sale de detras de la torre, hasta ponerse frente a Snake (en su fila)
      move -1, [:turn_right]
      say "???: Usted debe de ser ese del que el Jefe no para de hablar."
      say "Snake: ¿Y usted quién es?"
      say "Ocelot: Operaciones Especiales FOX-HOUND... Revolver Ocelot. Le he estado esperando, Solid Snake. ¡Ahora veremos si está a la altura de su leyenda!"
      script 'MGIntro.location("REVOLVER OCELOT", "Operaciones Especiales FOX-HOUND")'   # su nombre en pantalla, como Baker
      say "Ocelot: Este es el mejor revólver que existe. El Colt Single Action Army. Pero aquí abajo luchamos con Pokémon: seis Pokémon. Más que suficientes para acabar con cualquier cosa."
      say "Ocelot: Ahora le mostraré por qué me llaman... ¡Revolver!"
      say "Ocelot: ¡Desenfunde!"
      # no se queda quieto: echa a correr por la sala (ocelot.rb)
      script 'MGIntro.instructions(["Revolver Ocelot te dispara mientras se mueve por la sala.", "Debilítalo con el C4 ([el A] ante una pared: pegarlo; otra vez: detonarlo) y llega hasta él para enfrentarte."])'
    })
    script "MGOcelot.start(#{trip.inspect}, #{room.inspect})"
    self_switch "A", true
  }), page(self_sw: "A"),
  # le ha atrapado: el combate
  page(self_sw: "B", trigger: 3, list: cmds {
    script "MGOcelot.stage(22, #{by + 3}, #{bx}, #{by + 3})"           # (fundido a negro: cada uno a su sitio, donde sigue la escena)
    if_script("MGOcelot.caught?") { say "Ocelot: ¡Vaya! Así que me ha alcanzado... ¡Pero no se lo pondré tan fácil!" }
    script 'setBattleRule("midbattleScript", { "RoundStartCommand_2_foe" => "Tiene que darse prisa. No creo que el viejo vaya a durar mucho.", "AfterSendOut_foe" => "Me encanta el olor de la cordita... ¡Será el olor de tu propia muerte!", "AfterLastSendOut_foe" => "¡Esconderse es inútil!" })'
    if_else('TrainerBattle.start(:OCELOT, "Ocelot")', proc { self_switch "E", true },   # ganado: sigue la escena (pagina E)
            proc { self_switch "B", false; self_switch "A", false; self_switch "D", true })   # (si pierde: la pelea vuelve a empezar al volver
                                                                      #   a entrar, ya sin la presentacion)
  }),
  # despues del combate (tambien al cargar una partida guardada justo ahi): el Ninja, Baker...
  page(self_sw: "E", trigger: 3, list: cmds {
    script "$game_map.autoplay"                                       # (acaba "Duel": vuelve la musica del mapa)
    script "MGOcelot.stage(22, #{by + 3}, #{bx}, #{by + 3})"           # (si ya estan en su sitio, sin fundido)
    say "Ocelot: Mmm, no está nada mal. Justo lo que esperaba del hombre con el mismo código que el Jefe. Hace mucho que no me enfrentaba a nadie tan bueno..."
    # como un lider de gimnasio, la primera MT: Golpe Aereo, que nunca falla ("¡Esconderse es inutil!")
    say "Ocelot: Tome. Un pistolero sabe reconocer a otro. Con esto, sus Pokémon no fallarán ni un tiro... como yo."
    script "pbReceiveItem(:TM40)"
    # una sombra translucida pasa por delante de el: un tajo (fuera de plano) y Ocelot se lleva la mano
    script "$game_map.events[#{NINJA_EV}].instance_variable_set(:@character_name, 'ninja')"
    move NINJA_EV, [:through_on, [:opacity, 70], [:speed, 6], :right, :right, :right, :right, :right, :right, :right, :right, :right, :right, :right, :right, :right, :right]
    script "o = $game_map.events[#{OCELOT_EV}]; MGSlash.cut(o.x + 0.3, o.y - 0.4, :h)"   # (el tajo, horizontal, a la mano: MGSlash, escenas.rb)
    script "$game_screen.start_flash(Color.new(220, 30, 30, 160), 8); MGBlood.burst(#{OCELOT_EV}, toward: 6)"; se "Battle damage super"   # (la mano: sangre)
    script "$game_screen.start_shake(5, 12, 8)"
    say "Ocelot: ¿¡Qué!? ¡¡La mano!!"
    # MGS1: corta los cables y estalla todo: Baker, atado a la torre, cae hacia delante, y la onda lanza a Ocelot contra la
    # pared que tiene detras (la de la derecha)
    move NINJA_EV, [:up, :up, :left, :left, :left, :turn_down]   # (pasa por detras de los dos, hasta Baker)
    script "MGCam.look(#{(bx + rx1) / 2}, #{by + 2}, 0.8)"             # (la camara, entre Baker y la pared de detras de Ocelot)
    w1, w2 = CUT.select { |c| c[4] }.min_by(2) { |c| (c[0] - bx).abs + (c[1] - by).abs }   # (corta los cables: dos tajos sobre los de junto a Baker)
    script "MGSlash.cut(#{w1[0]}, #{w1[1]} - 0.3, :h); MGSlash.cut(#{w2[0]}, #{w2[1]} - 0.3, :d2)"
    se "Battle damage normal"; script "MGOcelot.clear_cables(#{CUT})"
    script "MGMoveAnim.play(:EXPLOSION, #{OCELOT_EV}, #{bx}, #{by})"
    script "$game_screen.start_shake(7, 14, 12)"
    script "b = $game_map.events[#{BAKER_EV}]; b.instance_variable_set(:@character_name, 'baker_fallen'); b.through = true; b.jump(0, 1)"
    move OCELOT_EV, [:through_on, :dir_fix_on, :walk_anim_off, [:speed, 6]] + [:right] * (rx1 - 22) + [:dir_fix_off, :walk_anim_on]   # de espaldas, recto, a toda velocidad
    script "$game_screen.start_shake(4, 10, 8)"; se "Battle damage normal"   # (el golpe contra la pared)
    # el Ninja se hace visible
    move NINJA_EV, [[:opacity, 140], [:wait, 4], [:opacity, 90], [:wait, 4], [:opacity, 255]]
    say "Ocelot: ¡Camuflaje óptico! ¡Ni siquiera sabe morir!"
    say "Ocelot: Ha tenido suerte. ¡Volveremos a vernos!"
    # Ocelot se va por la puerta de nivel 2
    move OCELOT_EV, [[:speed, 5]] + [:up] * 7 + [:left] * (rx1 - bx)   # (desde la pared, por el borde de la sala, a la puerta)
    se "Door enter"; move(23, OPEN_LEAF)
    move OCELOT_EV, [:through_on, :up, :up, :up]
    switch SW_OCELOT, true
    move(23, [:turn_right, [:wait, 2], :turn_left, [:wait, 2], :turn_down])
    script "MGCam.back(0.8)"
    move -1, [:turn_up]
    say "Snake: ¿Quién eres?"
    say "Ninja: Soy como tú. No tengo nombre."
    move BAKER_EV, [:turn_left]
    say "Baker: ¡Ughhhhhh...! ¡Este... exoesqueleto...!"
    script "$game_screen.start_shake(3, 20, 20)"
    say "Ninja: ¡¡Aaaaaaagh!!"
    hx = B2P["band_c4"][1][0]                                         # (se va por el hueco del C4 por el que entro Snake, justo debajo de el:
    move NINJA_EV, [[:speed, 6], :down, :down, [:jump, hx - (bx + 1), 2]] + [:down] * 7 + [[:opacity, 0]]   #   le salta por encima, baja por
    #                                                                     el hueco hasta salir de plano y, ya fuera, desaparece)
    say "Snake: Pero, ¿qué coño?"
    baker_talk
    self_switch "C", true
  }), page(self_sw: "C")])
end

# MGS1, cap. 5 (Baker) y principio del 6: Baker, ya suelto, en el suelo; le da el disco optico y su tarjeta de nivel 2 y
# muere como el Jefe DARPA. Snake llama al Coronel (Naomi; Mei Ling, por las interferencias de la zona)
class Cmds
  def baker_talk
    # (MGS1: fundido a negro; Snake levanta a Baker y lo lleva a la pared del fondo para que se apoye, y ahi hablan)
    script "MGFade.fade_out; b = $game_map.events[#{BAKER_EV}]; b.moveto(#{BAKER_WALL[0]}, #{BAKER_WALL[1]}); b.turn_down; " \
           "b.instance_variable_set(:@character_name, 'baker_sit'); $game_player.moveto(#{BAKER_WALL[0]}, #{BAKER_WALL[1] + 1}); $game_player.turn_up"
    wait 20
    say "Snake: ¿Puede hablar?"
    say "Baker: ¿Quién es usted?"
    say "Snake: No soy uno de ellos. El Jefe DARPA me dijo que les dio su código detonador. ¿Y el suyo?"
    say "Baker: Oh... entiendo. Jim le envió. Usted es del Pentágono."
    say "Snake: ¡Responda a mi pregunta! ¿¡Y de su código qué!? ¡No tenemos tiempo!"
    say "Baker: ... Yo... confesé."
    say "Snake: ¿¡Qué!? ¡Ahora los terroristas tienen los dos códigos y pueden lanzar la bomba!"
    say "Baker: Yo opuse resistencia. Conseguí resistir la sonda mental de Psycho Mantis."
    say "Snake: ¿Y no pudo leerle? ¿Cómo lo hizo?"
    say "Baker: Implantes quirúrgicos cerebrales. Un tipo de aislamiento psíquico. Todo el que conoce los códigos secretos los tiene."
    say "Snake: ¿Incluso el Jefe DARPA?"
    say "Baker: Él también."
    say "Snake: Pero el Jefe DARPA dijo que Mantis obtuvo su código leyendo su mente..."
    say "Baker: ¿Está seguro de que entendió bien?"
    say "Snake: Sí, seguro... En ese caso, ¿cómo consiguieron su código?"
    say "Baker: Nunca me entrenaron para resistir la tortura..."
    say "Snake: Parece que se ha divertido con usted, ¿no?"
    say "Baker: No es humano. Y sé que ha disfrutado de cada segundo..."
    say "Snake: ¿Qué le ha pasado en el brazo?"
    say "Baker: Me lo rompió."
    say "Snake: Parece que ahora están en paz. El suyo se lo han cortado."
    say "Baker: Ja. Es usted divertido. Y... el Jefe DARPA... ¿está bien?"
    say "Snake: Ha muerto."
    script "$game_map.events[#{BAKER_EV}].instance_variable_set(:@character_name, 'baker_hit')"   # le golpea con el baston
    script "$game_screen.start_shake(3, 14, 6)"; se "Battle damage normal"
    say "Baker: ¿¡Qué!? ¡No es posible! ¡Eso no es lo que prometió, Jim! ¡Ahora quiere silenciarme!"
    script "$game_map.events[#{BAKER_EV}].instance_variable_set(:@character_name, 'baker_sit')"
    say "Snake: ¡Cálmese! ¿Qué demonios le pasa? ¡Le he dicho que he venido a salvarle! Yo no maté al Jefe DARPA. Tuvo un ataque al corazón o algo parecido..."
    say "Baker: ¿Un infarto? No sea estúpido..."
    say "Snake: En fin, los terroristas ya tienen ambos códigos."
    say "Baker: Esos tipos están muy locos. Y no dudarían en lanzar la bomba..."
    say "Snake: Lo sé. Pero, ¿qué quieren realmente?"
    say "Baker: Quién sabe. Quizá sean como nosotros en la industria de las armas... Siempre esperando que estalle otra guerra..."
    say "Snake: No voy a dejar que esos maníacos inicien hoy una guerra. ¿Tiene todavía las llaves?"
    say "Baker: ¿Llaves?"
    say "Snake: ¡Para anular el código detonador! Oí que usted las tenía..."
    say "Baker: No, ya no es así..."
    say "Snake: ¿¡Qué!? ¿Quién las tiene? ¿¡Los terroristas!?"
    say "Baker: No, esa mujer. Una soldado a la que metieron en prisión conmigo. Dijo que acababa de alistarse como nueva recluta. Y la metieron en prisión al negarse a participar en la rebelión."
    say "Snake: ¿Nueva recluta? ¿¡Podría ser la sobrina del Coronel!?"
    say "Baker: Le di a ella la llave. Sin embargo, parece que logró escapar de aquí. Espero que esté bien."
    say "Snake: Seguro que sí. Es novata... pero dura como la piedra. Pero ¿cómo ha sabido que se escapó?"
    say "Baker: Mantenía contacto con ella por Códec. Hasta que me ataron aquí, claro. Se lo robó al vigilante. Si todavía lo tiene, podrá ponerse en contacto con ella."
    say "Snake: ... Seguro que lo tiene. ¿En qué frecuencia estaba?"
    say "Baker: Ah, sí. Espere un momento. Es... Ugh... No consigo recordarla. Ella decía que la tenía bien escondida: tras el código más famoso de Konami. Lo marcaba con [la cruceta] y los botones... y terminaba pulsando el botón de menú."
    say "Snake: ¿Un código...?"
    say "Snake: Contactaré enseguida. Pero dígame... si esto no funciona, ¿hay algún otro modo de impedir el lanzamiento del misil?"
    say "Baker: Umm... tiene que hallar a Hal Emmerich, uno de mis empleados. El líder del equipo del proyecto Metal Gear REX. Un genio de la ingeniería, pero un poco excéntrico. Si hay alguien capaz de descubrir cómo impedir el lanzamiento de Metal Gear, es él."
    say "Snake: ¿Y si no es capaz de hallar una solución?"
    say "Baker: Tendrá que destruirlo. Y Emmerich sabe cómo destruir Metal Gear."
    say "Snake: ¿Dónde está ese Emmerich?"
    say "Baker: Bien... creo que está preso en alguna parte del Almacén de cabezas nucleares. Al norte. Ahí es donde trabajaba."
    say "Snake: Comprendo, pero... ¿por qué Metal Gear? La era nuclear acabó al final del milenio."
    # (MGS1 pone aqui imagenes reales mientras habla, sin cortar la conversacion: MGReel, tools/clips.py)
    say "Baker: Se equivoca. La amenaza de una guerra nuclear sigue ahí... y de hecho es aún mayor que nunca."
    script 'MGReel.play("misil1")'                                     # un misil saliendo de su silo
    say "Baker: La cantidad de combustible y plutonio nuclear usado aumenta incluso hoy. Escuche, ¿ha visto alguna vez un almacén lleno de material nuclear?"
    say "Snake: ... No."
    script 'MGReel.play(%w[bidones bidones2 operarios bidones3 bidones4], loop: true)'   # bidones y operarios, como diapositivas, sin parar
    say "Baker: Bidones y bidones de residuos nucleares apilados, hasta donde alcanza la vista... porque todavía no hay modo de deshacerse del material."
    say "Snake: O sea, que cierran la tapa y se limitan a esperar que desaparezca."
    say "Baker: Más o menos, sí. Y ni siquiera saben cómo almacenarlos bien. Muchos de los bidones están oxidados, y el residuo nuclear se filtra."
    say "Snake: ¡Es increíble!"
    say "Baker: No solo eso, además cada año se registran varios kilos de MASA."
    say "Snake: ¿MASA?"
    say "Baker: Significa material sin aparecer. Demuestra que existe un gran y bien organizado mercado negro en material nuclear."
    script 'MGReel.play(%w[misil2 bomba])'                             # otro misil, desde un submarino, y una prueba nuclear
    say "Baker: Y además, desde el final de la Guerra Fría, ingenieros nucleares rusos sobre todo, están sin trabajo y sin posibilidad ninguna."
    script "MGReel.stop"                                               # de vuelta a Baker
    say "Baker: En resumen, que existe mucho material nuclear disponible y científicos para crear una bomba. Vivimos en una era en la que cualquier país pequeño puede tener un programa de armas nucleares."
    say "Snake: ¿Y qué me dice de las otras superpotencias?"
    say "Baker: Rusia y China mantienen aún una importante presencia nuclear. El desarme nuclear completo es una imposibilidad... Para mantener nuestra política de disuasión, necesitamos un arma de extraordinario poder."
    script 'MGFlash.open("flash_rex_medio")'                           # Metal Gear REX, en el recuerdo amarillento: el piso del medio
    say "Snake: Se refiere a Metal Gear."
    say "Baker: Sí. Cuando perdimos la opción de producir la nueva serie de cazas de la Fuerza Aérea de EE. UU., el sistema Metal Gear fue nuestra última oportunidad. Por eso insistimos en desarrollar Metal Gear como un proyecto negro."
    script "MGFlash.close"
    say "Snake: ¿Proyecto negro?"
    say "Baker: Proyectos secretos con fondos reservados del Pentágono. Así se evita mucho papeleo... y nadie te molesta."
    say "Snake: Sobornos..."
    say "Baker: Prefiero considerarlo como un buen negocio... En fin, que Metal Gear iba a aprobarse formalmente después de analizar los resultados de este ejercicio..."
    say "Snake: Me importan una mierda usted y su compañía."
    say "Baker: Sí, eso es lo que esperaba de un tipejo como usted... Mire. Esto es lo que quería, ¿no es así?"
    say "Snake: ¿Qué es eso?"
    say "Baker: Un disco óptico. Todo está aquí. La unidad principal fue destruida en el ataque. Esta es la única copia que queda de los datos."
    say "Snake: ¿Qué tipo de datos?"
    script "pbReceiveItem(:OPTICALDISC)"
    say "Baker: Todos los datos obtenidos en el ejercicio. No se haga el tonto. Sé que vino en busca de esto. Lo oculté a la vista de ese sádico maníaco mientras me torturaba. Asegúrese de informarle de esto a Jim... a su jefe. Y también le daré mi tarjeta. Abre todas las puertas de nivel 2."
    script "pbReceiveItem(:KEYCARD2)"
    say "Snake: ¿Puede andar?"
    say "Baker: No. Pero usted siga sin mí. Tienen mi contraseña... y ya no les interesa nada más de mí."
    say "Snake: Tengo una pregunta más. ¿Quién o qué era esa cosa ninja? Parecía como si usted supiera algo."
    say "Baker: ¿Ese ninja? Eso era el secreto oculto de FOX-HOUND..."
    say "Snake: ¿El secreto oculto?"
    say "Baker: Un soldado... genoma... experimental..."
    say "Snake: ¿Y le conoce?"
    say "Baker: Pregúntele a la Dra. Naomi Hunter de FOX-HOUND. Ella lo sabe todo."
    say "Snake: ¿Naomi?"
    say "Baker: Tiene que detenerlos... Si se descubre, mi compañía y yo estamos... acabados..."
    say "Snake: ¿Qué? ¿No usa Metal Gear tecnología actualmente existente?"
    say "Baker: Metal Gear sí lo hace, pero... ¡¡Ughh!!"
    script "$game_screen.start_shake(5, 12, 20)"                       # convulsiones (como el Jefe DARPA)
    say "Baker: ¿¡Qué... qué ha hecho conmigo!? Uh... Ooooh ¡No! Ooh... ¡No es posible!... bastardos del Pentágono... ¡Ellos han... han... han acabado haciéndolo...!"
    say "Snake: ¡Pero de qué está hablando!"
    say "Baker: ¡Ellos le han... le han... usado... pa... para... uhhhh...!"
    switch SW_BAKER, true                                             # se desploma
    wait 40
    say "Snake: ¿Qué demonios?"
    script "MGVial.boss_heal"                                          # (como en MGS1, al acabar la escena del jefe Snake recupera la vida)
    # Snake llama al Coronel (MGS1, cap. 6)
    script 'MGCodec.open(:campbell, "140.85")'
    say "Snake: ¡Coronel! ¿Me escucha? ¡Él también ha muerto!"
    say "Campbell: ... No sé nada."
    say "Snake: ¡No me mienta!"
    say "Naomi: Parecía otro ataque al corazón, pero..."
    say "Snake: ¿¡Algún tipo de veneno!?"
    say "Naomi: Bueno, hay drogas que en grandes dosis pueden causar un ataque al corazón. Por ejemplo el cloruro potásico o los dióxidos... pero no lo sabremos hasta hacer la autopsia."
    say "Snake: ¡Mierda!"
    say "Campbell: Snake, ¡quiero que usted y Meryl trabajen juntos!"
    say "Snake: ¿Es de fiar?"
    say "Campbell: Puede fiarse de ella más que de mí."
    say "Snake: ..."
    say "Campbell: Póngase en contacto con ella."
    say "Mei Ling: ... Snake, desde allí llegan muchas interferencias eléctricas. Debería funcionar si estableces transmisión a ráfagas como nosotros, pero la transmisión normal es imposible. Intenta alejarte de esa área."
    say "Campbell: Snake, trate de concentrarse..."
    say "Snake: Naomi, ¿qué demonios era esa cosa ninja?"
    say "Naomi: ..."
    say "Snake: ¿Un miembro de FOX-HOUND?"
    say "Naomi: No..."
    say "Snake: ¿Estás segura?"
    say "Naomi: Sí, no tenemos nada así en nuestra unidad."
    say "Snake: ... ¿Es eso cierto?"
    say "Campbell: Snake, confío en usted."
    script "MGCodec.close"
  end
end
