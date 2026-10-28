# Eventos de la Sala del Comandante (mapa 97; MGS1 cap. 12, docs/mantis.md). Las casillas salen de work/blocks/comandante_points.json
# (python3 tools/blocks/comandante_blocks.py): la salida al pasillo de la puerta 5 del B1, la puerta doble de madera de nivel 5, Meryl
# detras de Snake, la libreria que se aparta (tras vencer a Mantis), los objetos y la entrada de la Cueva (aun sin mapa).
require_relative "evlib"
require_relative "hangar_events"          # item_ball, OPEN_LEAF
require_relative "almacen_events"         # NUKE_B1, COMANDANTE
require_relative "almacen_b1_events"      # SW_B1O_MERYL_MET, AB1
require_relative "almacen_b2_events"      # CLOSE_LEAF
require "json"
SW_CMD_DOOR = 171                                                # la puerta doble de madera, abierta
SW_MANTIS_DONE = 172                                             # Mantis, vencido: la libreria se ha apartado (y Meryl ya no le sigue: va delante, a la Cueva)
CMDP = JSON.parse(File.read("work/blocks/comandante_points.json"))
CMD_BOOK, CMD_BOOK_OPEN, CMD_BOOK_GAP = 20, 21, 22               # la libreria (en su sitio y apartada) y el hueco de su derecha
SW_CMD_HEAD = 173                                                # el dolor de cabeza de Meryl en el pasillo corto (ya ha entrado en la sala)
SW_MANTIS_GONE = 176                                             # su cuerpo ya no esta (al salir de la sala tras su muerte: MG_ON_LEAVE)
SW_CMD_IN = 175                                                  # Snake ha abierto la puerta de madera: Meryl entra con el
SW_CMD_SCENE = 174                                               # Snake ha entrado en la sala: la escena de Mantis
SW_CMD_FOLLOW = 180                                              # tras Mantis, Meryl sigue otra vez a Snake (hasta la entrada de la Cueva)
MANTIS_SC, MANTIS_EV, MERYL_EV = 60, 61, 62                      # (los de mantis.rb: MGMantis::SCENE_EV...)
MANTIS_OBJS = [63, 64, 65, 66]
MANTIS_AREA = [1, 10, 16, 22]                                    # (la sala: por donde se mueve en el minijuego)

def comandante_events
  ev = {}
  b1x, b1y = AB1["doors"]["door5"]
  CMDP["exit"].each_with_index do |(x, y), i|                      # salida como en Pokemon: pulsando abajo desde el felpudo, a la puerta 5 del B1
    ev[1 + i] = event(1 + i, "Salida", x, y + 1, [page(trigger: 1, list: cmds { door_exit NUKE_B1, b1x + i, b1y + 1, 2 })])
  end
  # la puerta doble de madera (MGS1: dorada, de nivel 5): las dos hojas se abren a la vez, desde ellas o desde el lector de su derecha
  dx, dy, lv = CMDP["door5"]
  use = cmds {
    if_else("pbMGKeycardLevel >= #{lv}",
      proc { se "Door enter"; move_nowait(3, OPEN_LEAF); move(4, OPEN_LEAF); switch SW_CMD_DOOR, true; switch SW_CMD_IN, true; script "$game_map.events[6].moveto(#{dx}, #{dy + 1})" },   # (Meryl, que esperaba al lado, le sigue)
      proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel #{lv}." })
  }
  leaf_door(ev, 3, dx, dy, "door_wood_l", SW_CMD_DOOR, "Puerta", use, block_gap: false)   # (se cierra sola tras pasar Snake y Meryl)
  leaf_door(ev, 4, dx + 1, dy, "door_wood_r", SW_CMD_DOOR, "Puerta", use, block_gap: false)
  ev[5] = event(5, "Puerta", dx + 2, dy, [page(list: use), page(switch: SW_CMD_DOOR)])
  # Meryl, detras de Snake (acompanante.rb), desde el aseo del B1 hasta la escena de Mantis; de la puerta abierta a la escena; y tras Mantis,
  # hasta la entrada de la Cueva (cueva_events SW_CAVE_IN, 179)
  ev[6] = event(6, "Acompanante", CMDP["exit"][0][0], CMDP["exit"][0][1] - 1, [page, page(graphic: "meryl", switch: SW_B1O_MERYL_MET, through: true), page(switch: SW_CMD_HEAD),
    page(graphic: "meryl", switch: SW_CMD_IN, through: true), page(switch: SW_CMD_SCENE),
    page(graphic: "meryl", switch: SW_CMD_FOLLOW, through: true), page(switch: 179)])
  # la libreria que se aparta (charset libreria_mantis, de 3 de ancho: el evento en la casilla de la izquierda del hueco); el hueco de la
  # derecha, cerrado mientras esta en su sitio; apartada, otra igual dos casillas a la derecha (la escena de Mantis la desliza)
  bx, by = CMDP["bookcase"]
  ev[CMD_BOOK] = event(CMD_BOOK, "Libreria", bx, by, [page(graphic: "libreria_mantis", list: cmds { say "Una librería llena de libros." }), page(switch: SW_MANTIS_DONE)])
  ev[CMD_BOOK_GAP] = event(CMD_BOOK_GAP, "Libreria", bx + 1, by, [page(graphic: "door_block", list: cmds { say "Una librería llena de libros." }), page(switch: SW_MANTIS_DONE)])
  ev[CMD_BOOK_OPEN] = event(CMD_BOOK_OPEN, "Libreria", bx + 2, by, [page(through: true), page(graphic: "libreria_mantis", switch: SW_MANTIS_DONE, list: cmds { say "Una librería llena de libros." })])
  # la entrada de la Cueva, al fondo del pasillo oculto: subiendo, a lo alto de sus escaleras (cueva_events.rb)
  cave_in = JSON.parse(File.read("work/blocks/cueva_points.json"))["south"]
  CMDP["cave"].each_with_index do |(x, y), i|
    cx, cy = cave_in[(i + (cave_in.size - CMDP["cave"].size) / 2).clamp(0, cave_in.size - 1)]   # (las del medio de las escaleras de la Cueva)
    ev[8 + i] = event(8 + i, "Cueva", x, y, [page(trigger: 1, list: cmds { door_exit 98, cx, cy - 1, 8 })])
  end
  # objetos (docs/objetos.md): las MT psiquicas, la Cuchara Torcida y la Piedra Alba por la sala; en el pasillo de la Cueva, como en MGS1,
  # la racion (Superpocion) y la municion (Poke Ball)
  items = { "RATION" => [":SUPERPOTION", 1], "AMMO1" => [":POKEBALL", 2], "AMMO2" => [":POKEBALL", 2] }
  CMDP["items"].each_with_index do |(k, (x, y)), i|
    it, q = items[k] || [":#{k}", 1]
    ev[30 + i] = item_ball(30 + i, x, y, it, q)
  end
  comandante_mantis(ev)
  ev
end

# Psycho Mantis (MGS1, cap. 12; docs/mantis.md): el dolor de cabeza de Meryl en el pasillo corto, Meryl controlada, el combate contra ella
# (sus Pokemon, Oscuros), la presentacion de Mantis con su lectura de mente, el minijuego (mantis.rb), el combate de jefe y el final.
# Textos del guion espanol, resumidos sin suavizar.
def comandante_mantis(ev)
  mx, my = CMDP["mantis"]; rx, ry = CMDP["meryl"]; sx, sy = CMDP["snake"]; hx, hy = CMDP["headache"]
  dx, dy, = CMDP["door5"]; bx, by = CMDP["bookcase"]; cx, cy = CMDP["cave"][0]
  meryl = ->(g) { "MGMantis.pose($game_map.events[#{MERYL_EV}], '#{g}')" }   # (inconsciente, con sus estrellitas animadas)
  # 1. el pasillo corto: a dos pasos de la puerta del B1, con Meryl detras, la melodia de Mantis; ella se adelanta y le empieza a doler la
  #    cabeza, aun de pie; la presencia de Mantis (la camara, desde dentro de la sala) baja hasta ella y se arrodilla. Despues se va junto a
  #    la puerta de madera y espera a que Snake la abra
  wx, wy = dx, dy + 1                                                # (donde espera: delante de la hoja izquierda de la puerta)
  (7..10).each_with_index do |x, i|
    ev[50 + i] = event(50 + i, "Dolor de cabeza", x, hy, [page, page(trigger: 1, through: true, switch: SW_B1O_MERYL_MET, list: cmds {
      script "pbBGMPlay('Mantis')"
      script "f = MGFollow.ev; MGScene.show(#{MERYL_EV}, 'meryl', f.x, f.y, f.direction); f.instance_variable_set(:@character_name, '')"
      script "e = $game_map.events[#{MERYL_EV}]; e.through = false; MGDetour.walk(e, $game_player.x, $game_player.y - 2); e.turn_down"   # (le adelanta por un lado y se vuelve hacia el)
      move -1, [:turn_up]
      wait 10
      script "MGMantis.presence(#{MERYL_EV}, #{mx}, #{my + 2}, 'meryl')"   # (la presencia de Mantis llega hasta ella)
      say "Meryl: ¡La cabeza!... Ooh. ¡Me duele!"
      script meryl.("meryl_rodillas"); script "$game_map.events[#{MERYL_EV}].turn_down"   # (y se echa al suelo)
      say "Snake: ¿Qué te pasa?"
      say "Meryl: ¡No te acerques, Snake!"
      say "Snake: ¿Estás bien? ¿Qué ha pasado?"
      wait 20
      script meryl.("meryl")
      whisper "Meryl", "Todo bien."                                       # (con la voz distorsionada: letra pequena)
      whisper "Meryl", "Ok. Vamos, Mister FOX-HOUND. El Comandante nos espera."
      script "e = $game_map.events[#{MERYL_EV}]; MGDetour.walk(e, #{wx}, #{wy}); e.turn_down"
      script meryl.("")
      switch SW_CMD_HEAD, true                                           # (la que espera junto a la puerta: el evento de abajo)
    }), page(switch: SW_CMD_HEAD)])
  end
  ev[56] = event(56, "Meryl", wx, wy, [page, page(graphic: "meryl", switch: SW_CMD_HEAD, list: cmds {
    whisper "Meryl", "Vamos, Mister FOX-HOUND. El Comandante nos espera."
  }), page(switch: SW_CMD_IN)])
  # (Snake abre la puerta: Meryl vuelve a seguirle. Cuando, tras adentrarse en la sala, vuelve hacia la puerta como para salir (aun lejos
  #  de ella), empieza la escena: Meryl echa a correr hacia la mesa)
  armed = "$game_temp.instance_variable_get(:@mg_cmd_armed)"
  ev[54] = event(54, "Escena de la sala", 0, 2, [page, page(trigger: 4, switch: SW_CMD_IN, list: cmds {
    if_script("!#{armed} && $game_player.y <= #{sy - 3}") { script "$game_temp.instance_variable_set(:@mg_cmd_armed, true)" }
    if_script("#{armed} && $game_player.y >= #{sy} && $game_player.direction == 2") {
      script "$game_temp.instance_variable_set(:@mg_cmd_armed, nil)"
      script "f = $game_map.events[6]; MGScene.show(#{MERYL_EV}, 'meryl', f.x, f.y, f.direction); f.instance_variable_set(:@character_name, '')"
      switch SW_CMD_SCENE, true
    }
  }), page(switch: SW_CMD_SCENE)])
  ev[57] = event(57, "Arcanine", rx, ry + 1, [page])
  # su cuerpo, tirado con la mascara, donde muere, hasta que se sale de la sala (y se vuelve)
  ev[58] = event(58, "Mantis", rx - 2, ry, [page, page(graphic: "mantis_tirado", switch: SW_MANTIS_DONE, dir_fix: true, list: cmds { say "Psycho Mantis... Ya no respira." }), page(switch: SW_MANTIS_GONE)])                    # (el Arcanine oscuro de Meryl, que saca en la escena)
  ev[MERYL_EV] = event(MERYL_EV, "Meryl", rx, ry, [page, page(graphic: "meryl", switch: SW_CMD_SCENE), page(graphic: "meryl_desmayada", self_sw: "A", step_anime: true), page(graphic: "meryl", switch: SW_MANTIS_DONE), page(self_sw: "B")])   # (B: ya le sigue, el acompanante)
  ev[MANTIS_EV] = event(MANTIS_EV, "Mantis", mx, my, [page, page(graphic: "mantis", switch: SW_CMD_SCENE, through: true, opacity: 0), page(switch: SW_MANTIS_DONE)])   # (sin sprite tumbado: al morir se desvanece)
  MANTIS_OBJS.each { |id| ev[id] = event(id, "Objeto", 0, 0, [page(graphic: "mantis_objetos", through: true, opacity: 0)]) }
  face = ->(id) { "e = $game_map.events[#{id}]; p = $game_player; dx = e.x - p.x; dy = e.y - p.y; p.turn_generic(dx.abs > dy.abs ? (dx > 0 ? 6 : 4) : (dy > 0 ? 2 : 8))" }   # (Snake mira hacia el)
  float = ->(on) { "$game_map.events[#{MANTIS_EV}].instance_variable_set(:@mg_rise, #{on ? -18 : 0})" }   # (levita: charcos.rb)
  arcanine = "$game_map.events[57]"
  mask = ->(g) { proc {                                              # (Snake se agacha junto a Mantis y le quita o le pone la mascara)
    move -1, [:up, [:wait, 8]]
    script "MGMantis.pose($game_map.events[#{MANTIS_EV}], '#{g}')"; se "MGS item equip"; wait 12
    move -1, [:dir_fix_on, :down, :dir_fix_off]
  } }
  ex, ey = rx - 2, ry                                                # (Mantis, vencido, en el final: a la izquierda de Meryl)
  intro = proc {                                                     # Meryl controlada y la aparicion de Mantis
    script "$PokemonGlobal.mg_entrance = [#{COMANDANTE}, #{dx}, #{dy - 3}, 8]"   # (si cae, CONTINUAR le deja a la entrada de la sala)
    script "pbBGMPlay('Mantis')"
    # echa a correr hasta la mesa grande, grita y Mantis la vuelve a poseer (la vista, distorsionada hasta que llama el Coronel)
    script "MGDetour.run($game_map.events[#{MERYL_EV}], #{rx}, #{ry - 2}, 5)"   # (corre; Snake, tras ella)
    script "MGDetour.walk($game_player, #{sx}, #{sy - 2}); $game_player.turn_up"
    wait_moves
    script "e = $game_map.events[#{MERYL_EV}]; e.through = false; e.move_speed = 3; e.turn_down"
    script "MGCam.look(#{rx}, #{ry}, 0.6)"                               # (que se vean Meryl, Mantis detras y Snake)
    say "Meryl: ¡Aaaaah!"
    script "MGMantis.possess(#{MERYL_EV}, 'meryl_ataca')"
    # saca una Poké Ball: su Arcanine, oscuro
    se "Battle throw"; wait 12; se "Open Pokeball"
    script "MGScene.show(57, 'Followers/ARCANINE', #{rx}, #{ry - 1}, 2); a = #{arcanine}; a.mg_color = Color.new(100, 40, 160, 55); a.instance_variable_set(:@step_anime, true)"
    script "$game_screen.start_flash(Color.new(255, 255, 255, 160), 8)"
    wait 16
    # avanza hacia Snake y el retrocede, dos veces (Mantis, flotando detras de ella)
    move_nowait 57, [:down]; move MERYL_EV, [:down]; move -1, [:dir_fix_on, :down, :dir_fix_off]   # (el Arcanine, delante de ella)
    say "Meryl: Snake, ¿yo te gusto?"
    script float.(true)
    move MANTIS_EV, [[:opacity, 60], [:wait, 6], [:opacity, 120], [:wait, 6], [:opacity, 170]]   # (detras de ella, el cuerpo levitando de Mantis)
    move_nowait 57, [:down]; move_nowait MANTIS_EV, [:down]; move MERYL_EV, [:down]; move -1, [:dir_fix_on, :down, :dir_fix_off]
    say "Snake: Pero... ¡Qué coño!"
    say "Meryl: ¿Yo te gusto? ¡Abrázame, Snake!"
    say "Snake: ¿¡Qué te pasa!?"
    say "Meryl: ¡Hazlo! ¡Hazme el amor! ¡Snake, te deseo!"
    say "Snake: ¿Quién eres?"
    say "Mantis: ¿Uh? ¿¡No te gustan las chicas!?"
    move MANTIS_EV, [[:opacity, 0]]
    script "MGWarp.off"
    script "MGMantis.codec_menu"                                       # (llama el Coronel, en el codec del menu; despues, a quien quiera)
  }
  ev[MANTIS_SC] = event(MANTIS_SC, "Escena de Mantis", 0, 1, [page,
    page(trigger: 3, switch: SW_CMD_SCENE, list: cmds {
      if_else("$game_self_switches[[#{COMANDANTE}, #{MANTIS_SC}, 'D']]", proc {   # reintento (perdio contra Mantis): directo al minijuego
        script "MGDetour.walk($game_player, #{sx}, #{sy}); $game_player.turn_up"
        script float.(true); move MANTIS_EV, [[:opacity, 255]]
        say "Mantis: ¿Otra vez? Puedo leer todos tus pensamientos..."
      }, proc {
        if_script("!$game_self_switches[[#{COMANDANTE}, #{MANTIS_SC}, 'C']]") {   # (el combate contra Meryl, una vez ganado, no se repite)
          instance_exec(&intro)
          if_else('TrainerBattle.start(:MERYLMANTIS, "controlada")', proc { self_switch "C", true },
                  proc { exit_event })                               # (si pierde: game over, gameover.rb; vuelve a la entrada de la sala)
        }
        script meryl.("meryl_desmayada"); script "#{arcanine}.instance_variable_set(:@character_name, '')"
        script "$game_self_switches[[#{COMANDANTE}, #{MERYL_EV}, 'A']] = true"
        script "MGDetour.walk($game_player, #{rx}, #{ry - 1}); $game_player.turn_down"   # (Snake va a tomarle el pulso a Meryl, encima de ella)
        script "e = $game_map.events[#{MANTIS_EV}]; e.moveto(#{mx}, #{my - 2}); e.turn_down"   # (flota sobre la mesa grande, en medio)
        wait 20; script face.(MANTIS_EV)                                 # (Snake se vuelve hacia la voz)
        say "Mantis: ¡Mujer inútil!"
        move MANTIS_EV, [[:opacity, 60]]
        say "Snake: Camuflaje óptico, ¿eh? Espero que no sea tu único truco."
        move MANTIS_EV, [[:opacity, 140], [:wait, 4], [:opacity, 200], [:wait, 4], [:opacity, 255]]   # (se hace visible)
        script 'MGIntro.location("PSYCHO MANTIS", "Operaciones Especiales FOX-HOUND")'
        say "Mantis: ¡Tú! ¿Dudas de mis poderes?"
        say "Mantis: Ahora te mostraré por qué soy el más poderoso maestro de psicokinesis y telepatía que hay en el mundo. No... no hacen falta palabras, Snake. Soy Psycho Mantis. Cierto, aquí no hay truco. Es poder real."
        say "Mantis: Es inútil, te lo dije... Puedo leer todos tus pensamientos. Ahora déjame leerte la mente. No... quizás debería decir el pasado."
        script "MGWarp.on; pbSEPlay('Saint6', 70, 60)"                  # (mientras te lee la mente, todo distorsionado)
        script "MGMantis.mind_read.each { |l| pbMessage(l) }"           # (la cuarta pared: lee la partida)
        script "$game_screen.start_shake(5, 20, 40) if Input::Controller.connected?"   # (mueve el mando con su voluntad: tiembla todo; solo con mando)
        wait 40
        say "Mantis: ¿Y ahora qué piensas? ¿¡Puedes sentir mi poder!?"
        say "Mantis: ¡¡Se acabó la demostración!!"
        script "MGWarp.off"
        script 'MGIntro.instructions(["Psycho Mantis te ataca con sus poderes psíquicos.", "Acércate a él y golpéale con el botón A."])'
        script "MGMantis.hideo"                                         # (te cambia el canal de la tele: HIDEO)
      })
      script "MGMantis.start(#{MANTIS_AREA.inspect})"
      self_switch "D", true
      self_switch "A", true
    }),
    page(self_sw: "A", trigger: 4, list: cmds { if_script("!MGMantis.active?") { self_switch "A", false } }),   # (partida cargada a medias: se rearma)
    # cinco golpes: el combate de jefe (con su presentacion VS); si pierde, el minijuego vuelve a empezar
    page(self_sw: "B", trigger: 3, list: cmds {
      script "$game_map.events[#{MANTIS_EV}].opacity = 255"
      script "pbMGTakeOffGoggles"                                       # (antes del combate, se quita las gafas)
      script 'setBattleRule("midbattleScript", { "TargetWeakToMove_foe" => "¡Imposible! ¡No he podido leer eso!", "LastTargetHPLow_foe" => "Mi poder... mi poder no puede fallar..." })'
      if_else('TrainerBattle.start(:PSYCHOMANTIS, "Mantis")', proc { self_switch "E", true },
              proc { self_switch "B", false; self_switch "A", false })
    }),
    # el final: Mantis, en el suelo; la llamada; sus ultimas palabras; la libreria que se aparta; Meryl
    page(self_sw: "E", trigger: 3, list: cmds {
      script "$game_temp.mg_other_pad ||= $PokemonSystem.mg_port == 2"   # (si acabo en el puerto 2, tambien: lo dice tirado)
      script "MGPort.stop"
      script "pbBGMStop(1.0)"
      script float.(false)
      script "e = $game_map.events[#{MANTIS_EV}]; e.moveto(#{ex}, #{ey}); MGMantis.pose(e, 'mantis_tirado'); e.opacity = 255; e.turn_down"   # (tirado en el suelo, a un lado de Meryl)
      script 'MGCodec.open(:campbell, "140.85")'
      script "e = $game_map.events[#{MERYL_EV}]; e.moveto(#{rx}, #{ry}); e.turn_down"   # (tapado por el codec: Meryl, inconsciente donde
      say "Snake: Coronel, su sobrina ya no corre peligro."                              #  la noqueara, pasa a su sitio, a la derecha de Mantis)
      say "Campbell: Gracias Snake. Le debo una."
      say "Snake: Ahora que Mantis ha perdido, el lavado de cerebro de Meryl desaparecerá, ¿no Naomi?"
      say "Naomi: Sí. Pero, ¿por qué te desviaste tanto de tu camino para salvarla? ¿Por Campbell? ¿O quizás porque ella te gusta?"
      say "Snake: No quiero ver a ninguna mujer morir delante de mí."
      say "Naomi: ¿De verdad? ¿Desde cuándo te ha molestado la muerte de alguien?"
      say "Campbell: ¡Naomi! Es verdad que Snake ha matado mucha gente, pero eso no significa que no tenga corazón."
      say "Snake: Está bien Coronel, tiene razón."
      say "Naomi: ..."
      script "MGCodec.close"
      script "MGDetour.walk($game_player, #{ex}, #{ey + 2}); $game_player.turn_up"   # (Snake se acerca a el: una casilla mas abajo, que no le tape)
      if_script("$game_temp.mg_other_pad") { say "Mantis: Ah..."; say "Mantis: Utilizaste el otro contr... dor..." }   # (MGS1, si le gano con el otro mando)
      say "Mantis: Yo... no fui capaz de leer el futuro..."
      say "Snake: Un hombre fuerte no necesita leer el futuro. Crea el suyo propio."
      say "Mantis: Tal vez sí... Pero yo leeré tu futuro..."
      script "MGCam.look(#{bx}, #{by})"                                  # (la camara, a la libreria; y mas alla del pasillo, a la puerta)
      say "Mantis: Para llegar a la base subterránea de mantenimiento de Metal Gear, tienes que pasar por esa puerta oculta. Hay una puerta oculta detrás de esa librería."
      script "MGRoomMask.reveal = true; MGCam.look(#{cx}, #{cy}, 2.2)"    # (el pasillo oculto, a la vista solo mientras lo ensena: salas.rb)
      say "Mantis: La ruta por tierra... está bloqueada por glaciares. Pasa las torres de comunicaciones... y luego utiliza el pasaje de la torre."
      script "MGCam.back; MGRoomMask.reveal = false"
      say "Snake: ¿Por qué me dices todo eso?"
      say "Mantis: Sé leer la mente de la gente. En mi vida, he leído los pasados, presentes y futuros de miles y miles y miles de hombres y mujeres..."
      script meryl.("meryl"); script "$game_self_switches[[#{COMANDANTE}, #{MERYL_EV}, 'A']] = false"
      script "$game_map.events[#{MERYL_EV}].turn_left"                # (Meryl se levanta en su sitio, a la derecha de Mantis)
      instance_exec(&mask.("mantis_tirado_cara"))                       # (Snake le quita la mascara)
      script "MGTalkHop.cast({ 'Meryl' => #{MERYL_EV} }, snake: false)"   # (saltito al hablar desde aqui, solo Meryl, que interrumpe: saltito.rb)
      say "Meryl: ¡Qué asco!"
      say "Mantis: Y toda mente que yo he leído estaba ocupada por el mismo objeto único de obsesión. Ese egoísta y atávico deseo de transmitir la propia semilla... algo que me pone enfermo. Todo ser viviente en este planeta existe solo para transmitir su ADN. Estamos diseñados así. Por esa razón existe la guerra."
      say "Mantis: Pero tú eres distinto... Eres como nosotros. No tienes pasado, ni futuro. Vivimos en el momento. Ese es nuestro único propósito. Los humanos no fueron creados para hacerse felices los unos a los otros. Desde el momento en que llegamos a este mundo, estamos destinados únicamente a provocar dolor y miseria."
      script "MGMantis.memory(true, [3, #{ry + 3}])"                     # (su recuerdo: solo en la sala, andando hasta irse por la derecha)
      say "Mantis: La primera persona en cuya mente entré fue la de mi padre. Y en su corazón solo hallé asco y odio hacia mi persona. Mi madre murió al dar a luz y él me despreció por eso... Y pensaba que mi padre iba a matarme. Fue cuando desapareció mi futuro. Perdí también mi pasado. Cuando llegué, el pueblo estaba envuelto en llamas."
      say "Snake: ¿Me estás diciendo que enterraste tu pueblo para enterrar así tu pasado?"
      say "Mantis: Veo que tú has padecido el mismo trauma. Somos realmente iguales... los dos."
      script "MGMantis.memory(false)"
      say "Mantis: El mundo es un lugar mucho más interesante con gente como tú... Nunca llegué a aceptar la revolución del Jefe... Sus sueños de conquistar el mundo no me interesan. Solo quería una excusa para matar la mayor cantidad de gente posible."
      say "Meryl: ¡Monstruo!"
      say "Snake: Déjale hablar. Ya no le queda mucho tiempo."
      say "Mantis: He visto la maldad. Tú, Snake. Tú eres como el Jefe. No, tú eres peor. Comparado a ti, yo no soy tan malo. Leí también su mente."
      say "Snake: ¿A Meryl?"
      say "Mantis: Tú estabas ahí... Ocupas un lugar importante en su corazón."
      say "Snake: ¿Un lugar importante?"
      say "Mantis: Sí, un lugar importante. Pero no sé si vuestros futuros van de la mano. Una última voluntad..."
      say "Snake: ¿Y cuál es?"
      say "Mantis: Mi máscara, colócamela."
      say "Snake: Ok..."
      instance_exec(&mask.("mantis_tirado"))                            # (se la vuelve a poner)
      say "Mantis: Así, los pensamientos de los demás se introducen en mi mente. Antes de morir... Quiero estar a solas. Que me dejen solo en mi propio mundo... Ahora os abriré la puerta. Si queréis hallar vuestro futuro, cruzad el umbral."
      script "MGCam.look(#{bx}, #{by})"                                  # (la camara, a la libreria que se aparta)
      se "Saint6"; script "$game_screen.start_shake(3, 10, 20)"
      move CMD_BOOK, [:through_on, [:speed, 2], :right, :right]          # (la libreria se aparta, como por arte de magia)
      say "Mantis: Es la primera vez... que uso mi poder... para ayudar a alguien. Es extraño... siento... algo... bonito."
      wait 40                                                           # (muere; su cuerpo se queda, el evento de abajo)
      switch SW_MANTIS_DONE, true
      script "MGTalkHop.cast"                                           # (muerto Mantis, ya sin saltitos: la charla es de los dos)
      script "MGCam.back"
      wait 30
      script "pbReceiveItem(:TM29)"
      script "$game_map.autoplay"
      # (Snake echa a andar hacia la libreria por la fila de Meryl, que se queda junto a Mantis: hablan cara a cara; cuando el sube a la
      #  libreria, ella se le acerca y se queda detras, ya para seguirle)
      script face.(MERYL_EV)
      say "Snake: ¡Vamos Meryl!"
      script "MGDetour.walk($game_player, #{rx + 3}, #{ry}); $game_player.turn_up"   # (a la derecha, a su altura)
      say "Meryl: Lo siento..."
      say "Snake: ¿Meryl?"
      script face.(MERYL_EV)
      say "Meryl: Cómo pude dejar que Mantis controlase mi mente..."
      say "Snake: Si vas a dudar de ti misma, te abandonaré aquí."
      say "Meryl: De acuerdo."
      say "Snake: Nunca dudes de ti. Deja que te haga más fuerte. Aprende algo de ello."
      script "$game_map.events[#{MERYL_EV}].turn_toward_player"
      say "Meryl: Tienes razón. Lo siento. Ya no lo haré más."
      script "MGDetour.run($game_player, #{bx}, #{by + 1}, 3)"           # (hasta la libreria apartada)
      wait_moves
      script "$game_player.turn_up"
      say "Meryl: Snake, ¿puedo preguntarte algo?"
      script "e = $game_map.events[#{MERYL_EV}]; MGDetour.walk(e, #{bx}, #{by + 3}); e.turn_up"   # (se le acerca: detras de el, con una casilla
                                                                         #  entre los dos, la del acompanante: acompanante.rb)
      script face.(MERYL_EV)
      say "Snake: ¿Qué?"
      say "Meryl: Sobre lo que dijo Mantis... Me estaba preguntando..."
      say "Snake: ¿Qué? ¿Cuál es el problema?"
      say "Meryl: ... Oh, no nada. Dime Snake, ¿cómo te llamas? Tu verdadero nombre."
      say "Snake: Un nombre no significa nada en la guerra."
      say "Meryl: ¿Qué edad tienes?"
      say "Snake: La suficiente para saber cómo es la muerte..."
      say "Meryl: ¿Y familia?"
      say "Snake: No, fui criado por muchas personas."
      say "Meryl: Y ¿hay alguien en tu vida?"
      say "Snake: Nunca me ha interesado la vida de nadie más..."
      say "Meryl: O sea, que estás solo. Como dijo Mantis."
      say "Snake: Los demás solo me complican la vida, y no quiero relacionarme."
      say "Meryl: Eres un tipo triste, solitario."
      say "Snake: Venga... vamos..."
      script "MGVial.boss_heal"                                         # (el equipo, curado del todo al acabar la escena)
      script "$game_player.turn_up"
      # desde aqui le sigue (el acompanante de la sala, en su sitio) hasta la entrada de la Cueva
      script "m = $game_map.events[#{MERYL_EV}]; $game_map.events[6].moveto(m.x, m.y); $game_map.events[6].direction = 8"
      script "$game_self_switches[[#{COMANDANTE}, #{MERYL_EV}, 'B']] = true"
      switch SW_CMD_FOLLOW, true
      self_switch "F", true
    }),
    page(self_sw: "F")])
end
