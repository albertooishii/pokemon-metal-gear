# Eventos del Sotano B1 (mapa 86): pasillo y bloque de celdas, segun el plano work/capturas/b1_plano.png y MGS1. Las
# casillas salen de work/blocks/b1_points.json (python3 tools/blocks/b1_blocks.py).
require_relative "evlib"
require_relative "hangar_events"          # item_ball(), lift_events()
require "json"
B1 = 86
B1P = JSON.parse(File.read("work/blocks/b1_points.json"))
B1D = JSON.parse(File.read("work/blocks/duct_b1_points.json"))
B1_DUCT = 87                                                    # conducto del B1 (encima de las celdas)
SW_B1_DOOR1, SW_CELL_A, SW_CELL_M = 115, 116, 117               # puertas del bloque de celdas abiertas
SW_JEFE_ESCENA, SW_JEFE_MUERTO = 118, 119                       # Snake ha bajado a la celda del Jefe / el Jefe ha muerto
SW_WC = 138                                                     # la puerta del lavabo, abierta
SW_SOLDADOS, SW_FUGA_FIN = 121, 122                             # entran los soldados pesados / la mujer se ha ido en el ascensor
JOHNNY, MUJER, POKE, FUGA = 29, 30, 31, 38                      # Johnny en el suelo, la mujer (disfrazada), su Pokemon y la escena
SOLDADOS = (32..37).to_a                                        # los seis pesados (MGS1: entran por la puerta del bloque)
SPOKES = (39..44).to_a                                          # el primer Pokemon de cada pesado, fuera, delante de el
SNPOKE = 45                                                     # el primer Pokemon de Snake, fuera, delante de el
SOLDADO_POKE = %w[GEODUDE MAKUHITA KOFFING GRIMER ELEKID BRONZOR]   # (los de 1, 2, 5 y 6 son los de su equipo: pbs.rb)
SW_MUJER = 120                                                       # la mujer ha entrado en la celda (acaban las llamadas de tras la muerte: pausa.rb)
CELL_IN = [16, 6]                                                    # dentro de la celda de Snake, junto a la puerta (la fuga empieza al empujarla)
JEFE, CUERPO = 22, 24                                           # eventos del Jefe DARPA (sentado) y de su cuerpo
SW_CUERPO_FUERA, SW_JOHNNY_GONE = 140, 141                      # al salir del mapa (MG_ON_LEAVE, escenas.rb): ya no estan el cuerpo / Johnny
RAVEN_FLASH, RAVEN_ACTOR = 52, 53                               # el recuerdo de la muerte de Raven (almacen_raven_events.rb) y el en el
SW_RAVEN_FLASH, SW_RAVEN_BACK = 237, 238                        #   (sus interruptores: los de almacen_raven_events.rb)
RAVEN_FLASH_BACK = [122, 23, 6, 8]                              #   (de vuelta, al almacen: delante de el, MGRaven::SNAKE_END)

def b1_events
  ev = {}
  lift_events(ev, [1, 2, 47, 48], 5, -1, [9, 3])                             # cabina detras del muro del fondo (su pared, fuera del mapa)
  # la puerta 6 (nivel 6), en el muro izquierdo: a la sala de tortura (MGS1: la Medical Room), a su salida de la derecha; como en
  # B/N, se sale andando hacia ella desde el felpudo (la corredera, door_side_l, y la otra casilla del hueco, transparente)
  use6 = cmds { if_script(door_closed?(3)) {                       # (TORTURA y TP: tortura_events.rb, que carga b1.rb)
    if_else("pbMGKeycardLevel >= 6", proc { door_open(3) }, proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel 6." })
  } }
  dx, dy = B1P["side_door"]                                         # (con A se abre; se entra andando hacia ella, a la izquierda)
  ev[3] = event(3, "Puerta", dx, dy, door_pages("door_side_l", use6, cmds { door_pass(3, [TORTURA, *TP["side_exit"][1], 4], step: :left) }))
  ev[54] = event(54, "Puerta", dx, dy - 1, [page(graphic: "door_block", dir: 2, list: use6)])
  x, yb = B1P["door1"]
  card_door(ev, 4, x, yb, 1, SW_B1_DOOR1, 49)
  wx, wyb = B1P["wc_door"]                                         # la del lavabo, sin llave (se llega por detras de su muro)
  leaf_door(ev, 50, wx, wyb, "door_b1", SW_WC, "Puerta", cmds { se "Door enter"; move(50, OPEN_LEAF); switch SW_WC, true }, block_gap: false)
  B1P["cell_doors"].each_with_index do |(cx, cyb), i|              # puertas de las celdas (se abren con la historia)
    locked = proc { say "La puerta de la celda está cerrada a cal y canto." }
    leaf_door(ev, CELL_A_DOOR_ID + i * 3, cx, cyb, "door_cell", [SW_CELL_A, SW_CELL_M][i], "Puerta de celda", cmds {
      if i == 0                                                    # (la del Jefe: tras la fuga se abre desde dentro; si no, volviendo
        if_else("$game_switches[#{SW_FUGA_FIN}]",                  #   por el hueco del conducto, Snake se quedaba encerrado)
          proc { se "Door enter"; move(CELL_A_DOOR_ID, OPEN_LEAF); switch SW_CELL_A, true }, locked)
      else
        instance_eval(&locked)
      end
    })
  end
  B1P["beds"].each_with_index do |(bx, by), i|                     # catres: el equipo descansa
    [0, 1].each { |k| ev[13 + i * 2 + k] = event(13 + i * 2 + k, "Catre", bx, by + k, [page(list: cmds { script "MGVial.rest" })]) }
  end
  lx, ly = B1P["ladder"]                                            # escalerilla al conducto de las celdas
  ev[17] = event(17, "Escalerilla", lx, ly, [page(list: cmds {
    if_else("FileTest.exist?(\"Data/Map%03d.rxdata\")" % B1_DUCT,
      proc { script "MGLadder.climb"; transfer(B1_DUCT, *B1D["start"], 8) },
      proc { say "Snake: Por aquí se sube al conducto... pero todavía no." })
  })])
  # objetos: en MGS1 aqui no hay nada (la municion esta al fondo del conducto: una Racion Doble, duct_b1_events); por
  # nuestra cuenta, una Racion Doble en la papelera del Jefe y Cafeina en la otra
  ev[19] = trash_can(19, *B1P["bins"][0], ":SUPERPOTION")           # la Racion Doble, escondida en la papelera del Jefe
  ev[70] = item_ball(70, 12, 6, ":BLACKGLASSES")                    # Gafas de Sol: en la celda del Jefe DARPA, a los pies del catre (lejos de la puerta)
  ev[46] = trash_can(46, *B1P["bins"][1], ":AWAKENING")             # la de la celda de la mujer, con el Despertar
  ev[51] = trash_can(51, *B1P["bins"][2], ":SPELLTAG")              # la del lavabo, con el Hechizo (docs/objetos.md)
  # el Jefe DARPA, sentado en su catre (es la senal del radar: "Objetivo"); tras el ataque, su cuerpo en el suelo
  ev[JEFE] = event(JEFE, "Objetivo Jefe DARPA", 13, 5, [page(graphic: "anderson", dir: 2), page(switch: SW_JEFE_MUERTO)])   # de pie (se sienta en la escena)
  ev[CUERPO] = event(CUERPO, "Jefe DARPA", 13, 5, [page, page(graphic: "anderson_down", dir: 2, switch: SW_JEFE_MUERTO, through: false,   # (al examinarlo,
                                                     list: cmds { whisper "Snake", "Mmm... muerto. Un ataque al corazón o algo parecido..." }),   #   Snake, para si)
                                                     page(switch: SW_CUERPO_FUERA)])
  ev[25] = jefe_escena
  ev[RAVEN_FLASH] = raven_flash
  ev[RAVEN_ACTOR] = event(RAVEN_ACTOR, "Raven", 0, 0, [page])           # (sin atravesar: entra por la puerta de la celda)
  fuga_events(ev)
  ev[28] = event(28, "Meryl", MERYL_X, 5, [page(graphic: "meryl_situp", dir: 2, through: true, step_anime: true, speed: 2, on_top: true), page(switch: SW_MUJER)])   # (por encima del catre: su casilla de los pies tapa a quien se mete debajo)   # en su catre, haciendo abdominales (flashback.rb: en ropa interior en el easter egg)
  # el guardia del bloque de celdas (MGS1: Johnny, el resfriado del lavabo): de guardia, quieto delante de las celdas y sin combate
  # (Guard: sale en el radar con su cono; sin lista, no hay combate)
  ev[27] = event(27, "Guard(4)", 19, 11, [page(graphic: "trainer_GENOMESOLDIER", dir: 4, trigger: 2), page(switch: SW_MUJER, through: true)])   # (de interior: variantes.rb; la mujer le deja sin uniforme: en el suelo)
  bx = JSON.parse(File.read("work/blocks/b1_blocks.json"))["extra"]                # al bajar Snake, el conducto de fuera muestra el hueco
  ev[26] = event(26, "", bx["duct_hole_x"], 0, [page, page(tile: 384 + bx["duct_hole_jefe"], switch: SW_JEFE_ESCENA, through: true)])
  # nada mas bajar, una sola vez, al salir del ascensor: Mei Ling ha localizado al Jefe DARPA (MGS1)
  ev[23] = arrival_call(23, "Llamada de Mei Ling", cmds {           # (al salir del ascensor)
    wait 10
    script "MGCodec.call(:meiling, \"140.96\")"
    say "Mei Ling: ¡Mira el radar! Ha localizado al Jefe DARPA. Es el punto verde. Rápido, ve a rescatarlo."
    script "MGCodec.close"
    self_switch "A", true
  })
  ev
end

# Conducto del B1 (mapa 87): rejillas del suelo sobre el lavabo (el soldado resfriado, MGS1) y sobre la celda de la mujer,
# y el hueco a la celda del Jefe DARPA
def duct_b1_events
  ev = {}
  mx, my = B1D["mouth"]                                             # boca: baja por la escalerilla al fondo del pasillo
  lx, ly = B1P["ladder_foot"]
  ev[1] = event(1, "Boca", mx, my, [page(trigger: 1, list: cmds { script "$game_temp.mg_ladder = true"; transfer(B1, lx, ly, 2) })])
  wx, wy = B1D["wc"]
  ev[2] = event(2, "Lavabo", wx, wy + 1, [                          # al acercarse a la rejilla, una sola vez
    page(trigger: 1, list: cmds {
      move -1, [:turn_up, [:wait, 10]]
      script "MGGrate.open(:b1_wc) { MGGrate.place(469, 246, 2, 'johnny_wc'); MGGrate.door(412, 192) }"   # (Johnny, sentado en el vater con los pantalones bajados)
      say "Soldado: ...Este maldito resfriado."
      say "Soldado: Odio Alaska."
      say "Soldado: Cielo santo. Esa mujer tiene un tipazo."
      script "MGGrate.walk([[412, 246], [412, 224]])"                 # se levanta, va a la puerta del lavabo,
      script "MGGrate.open_door; MGGrate.walk([[412, 192]])"           #   la abre (como en el mapa) y sale
      script "MGGrate.close"
      self_switch "A", true
    }),
    page(self_sw: "A")])
  ev[3] = event(3, "Rejilla del suelo", wx, wy, [page(list: cmds { script "MGGrate.peek(:b1_wc) { MGGrate.door(412, 192) }" })])
  ev[4] = event(4, "Rejilla del suelo", *B1D["meryl"], [page(list: cmds { script "MGGrate.peek_meryl" })])   # la mujer, haciendo ejercicio
  # rejilla sobre la celda del Jefe DARPA (MGS1): Snake se asoma, la quita, se dicen sus primeras frases y baja.
  # Luego queda el hueco abierto (el tileset ya lo tiene debajo; la rejilla es la baldosa del evento)
  grate_tile = 384 + JSON.parse(File.read("work/blocks/duct_b1_blocks.json"))["extra"][0]
  drop = proc { script "$game_player.transparent = true"; transfer(B1, 15, 5, 4) }   # (MGLadder.drop lo hace caer al llegar)
  ev[5] = event(5, "Rejilla del suelo", *B1D["hole"], [
    page(tile: grate_tile, through: true, list: cmds {
      script "MGGrate.open(:b1_jefe) { MGGrate.place(237, 174, 2, 'anderson') }"   # (vista girada, como la de la mujer)
      wait 20
      script "MGGrate.remove_bars"
      say "Jefe DARPA: ¿Quién... quién es?"
      say "Snake: He venido a salvarle. Usted es el Jefe DARPA, Donald Anderson, ¿no?"
      script "MGGrate.close"
      self_switch "A", true
      switch SW_JEFE_ESCENA, true
      instance_eval(&drop)
    }),
    page(self_sw: "A", through: true)])                                  # quitada: se ve el hueco
  ev[6] = event(6, "Hueco", *B1D["hole"], [page(through: true), page(switch: SW_JEFE_ESCENA, through: true, list: cmds { instance_eval(&drop) })])
  ev[7] = item_ball(7, *B1D["end"], ":QUICKCLAW")                   # al fondo del conducto (MGS1: la municion del desvio): para llevar
  ev
end

# el recuerdo de Raven al morir (almacen_raven_events.rb; el autor), en el tono de los recuerdos (MGFlash.wash) y de cerca (MGZoom): Snake
# vuelve a ver morir al Jefe DARPA delante de el ("...no era el Jefe DARPA. Era Decoy Octopus"); luego ("Un maestro del disfraz"), la misma
# celda: entra Raven, le quita la mascara al cuerpo (Characters/octopus_down, si esta: su cara de verdad) y se lo lleva a rastras, saliendo
# de espaldas (MGScene.drag). Con el "Angel de la Muerte", de vuelta al almacen, en blanco (su pagina de SW_RAVEN_BACK sigue la escena)
def raven_flash
  event(RAVEN_FLASH, "Recuerdo de Raven", 0, 0, [page, page(trigger: 3, switch: SW_RAVEN_FLASH, list: cmds {
    # como en su escena (jefe_escena): el Jefe, sentado en el catre; Snake, donde cayo, mirandole; la celda, aun cerrada
    script "MGRaven.no_signpost; MGScene.show(#{JEFE}, 'anderson_sit', 12, 5, 2); MGScene.hide(#{CUERPO}); MGScene.hide(#{RAVEN_ACTOR})"
    script "p = $game_player; p.moveto(15, 5); p.turn_left"; move_nowait CELL_A_DOOR_ID, [:turn_down]
    script "MGZoom.at(13.5, 5, 2); MGFlash.wash(true, 0, tone: MGFlash::SEPIA_LIGHT)"; wait 40   # (y vuelve de blanco solo: fundido.rb)   # (de blanco, al tono de los recuerdos: el claro, el B1 es claro)
    script "e = $game_map.events[#{JEFE}]; e.instance_variable_set(:@character_name, 'anderson'); e.turn_right"   # se levanta
    move JEFE, [:right]
    script "$game_screen.start_shake(3, 12, 40); pbSEPlay('Battle damage normal', 50, 60); MGScene.tremble(#{JEFE}, 1.8)"   # (el ataque al corazon: se retuerce)
    script "MGScene.hide(#{JEFE}); MGScene.show(#{CUERPO}, 'anderson_down', 13, 5, 2); pbSEPlay('Battle damage normal')"; wait 40   # (se desploma)
    move -1, [:down, :left, :left, :turn_up]                            # Snake se acerca: debajo de el, mirandole
    wait 20
    say "Raven: ...no era el Jefe DARPA. Era Decoy Octopus, de FOX-HOUND."
    script "$game_screen.start_tone_change(Tone.new(255, 255, 255, 0), 16)"; wait 18   # (otra escena: la misma celda, despues, cerrada)
    # (despues, la misma celda: el cuerpo, donde cayo)
    script "p = $game_player; p.transparent = p.through = true; MGScene.show(#{RAVEN_ACTOR}, 'raven', 16, 10, 8); MGScene.show(#{CUERPO}, 'anderson_down', 13, 5, 2)"
    script "MGZoom.at(14.5, 7.5, 2); MGFlash.wash(true, 24, tone: MGFlash::SEPIA_LIGHT)"; wait 30
    se "Door enter"; move CELL_A_DOOR_ID, OPEN_LEAF                     # (llega Raven y se abre la celda)
    script "MGScene.walk(#{RAVEN_ACTOR}, 14, 5, 4); MGScene.front(#{RAVEN_ACTOR}, true)"   # (entra y se pone a su lado, mirandolo, por delante)
    script "MGZoom.at(13.5, 5.5, 3)"; wait 20
    script "$game_screen.start_flash(Color.new(255, 255, 255, 160), 10); e = $game_map.events[#{CUERPO}]; MGScene.pose(e, 'octopus_down') if pbResolveBitmap('Graphics/Characters/octopus_down')"
    wait 40                                                               # (le quita la mascara)
    say "Raven: Un maestro del disfraz. Se hacía pasar por los demás hasta en la sangre: se inyectó la del Jefe DARPA."
    # (corte: ya tirando de el, en la columna de la puerta, a lo largo y con la cabeza hacia ella: el giro, sobre sus pies, y centrado)
    script "$game_screen.start_tone_change(Tone.new(255, 255, 255, 0), 8)"; wait 10
    script "MGScene.front(#{RAVEN_ACTOR}, false); r = $game_map.events[#{RAVEN_ACTOR}]; r.moveto(16, 7); r.turn_up; MGScene.show(#{CUERPO}, pbResolveBitmap('Graphics/Characters/octopus_down') ? 'octopus_down' : 'anderson_down', 16, 6, 2); MGScene.rotate(#{CUERPO}, 90, 24, -16); MGZoom.at(16, 8, 2)"
    script "MGFlash.wash(true, 10, tone: MGFlash::SEPIA_LIGHT)"; wait 12
    script "MGScene.drag(#{RAVEN_ACTOR}, #{CUERPO}, #{(8..12).map { |y| [16, y] }.inspect})"   # (y se lo lleva a rastras, recto hacia la puerta, saliendo de espaldas)
    script "MGScene.rotate(#{CUERPO}, 0); MGScene.hide(#{RAVEN_ACTOR}); MGScene.hide(#{CUERPO})"
    se "Door exit"; move CELL_A_DOOR_ID, CLOSE_LEAF                     # (la celda, otra vez cerrada)
    say "Raven: Pero al Ángel de la Muerte no pudo engañarle."
    script "MGFade.fade_out(white: true, secs: 0.4)"                    # (a blanco, tapando tambien el cambio de mapa)
    script "MGZoom.off; p = $game_player; p.transparent = p.through = false; MGScene.hide(#{RAVEN_ACTOR})"
    switch SW_RAVEN_FLASH, false; switch SW_RAVEN_BACK, true
    transfer(*RAVEN_FLASH_BACK, fade: false)
  })])
end

# Snake cae en la celda del Jefe DARPA: la conversacion (guion espanol de MGS1, resumida con sus frases clave), la
# tarjeta de nivel 1 y el ataque al corazon. Al final se abre la puerta de la celda (luego, la fuga de Meryl: fuga_events).
GUARDIA, CELL_A_DOOR, CELL_A_DOOR_ID = 27, B1P["cell_doors"][0], 7                       # Johnny de guardia y la puerta de la celda del Jefe
MERYL_X = 19                                                         # el catre de la mujer (b1_blocks BEDS)
def jefe_escena
  event(25, "Escena del Jefe", 0, 0, [
    page(trigger: 3, switch: SW_JEFE_ESCENA, list: cmds {
      script "MGLadder.drop"                                          # cae del techo (la rejilla que ha quitado)
      move -1, [:turn_left]
      move JEFE, [:turn_right]
      script "MGTalkHop.cast('Jefe DARPA' => #{JEFE})"                  # (saltito al hablar, la primera vez que se le ve: saltito.rb)
      say "Jefe DARPA: ¿Ha venido a rescatarme? ¿Para quién trabaja?"
      say "Snake: Soy el peón que han enviado aquí para salvarle el pellejo."
      say "Jefe DARPA: ¿Ah, sí? Es verdad... usted no parece uno de ellos."
      move JEFE, [:through_on, :left, :through_off, :turn_down]          # se sienta en el borde del catre
      script "$game_map.events[#{JEFE}].instance_variable_set(:@character_name, 'anderson_sit')"
      script 'MGIntro.location("DONALD ANDERSON", "Jefe de DARPA")'     # su nombre en pantalla, como en MGS1
      say "Jefe DARPA: En ese caso, sáqueme de aquí en seguida."
      say "Snake: Tranquilo. Primero quiero información sobre los terroristas. ¿De verdad cree que son capaces de lanzar un arma nuclear?"
      say "Jefe DARPA: ... Es posible. Sí, creo que pueden lanzarla."
      script "MGCam.look(#{MERYL_X}, 5)"                              # la camara pasa a la celda de al lado: la mujer, entrenando
      say "Snake: ¿Cómo piensan lanzarla?"
      script "MGCam.back"
      say "Snake: Pensaba que este lugar era solo para guardar cabezas nucleares desarmadas. Y no deberían tener acceso a un misil..."
      say "Jefe DARPA: Lo que voy a decirle es información secreta. Estamos haciendo maniobras con un nuevo tipo de arma experimental. Un arma que cambiará el mundo."
      say "Snake: ¿Qué?"
      say "Jefe DARPA: Un arma capaz de lanzar un ataque nuclear desde cualquier lugar en la faz de la Tierra... Un tanque andante con capacidad nuclear. Ningún Pokémon podría detenerlo."
      script 'MGFlash.open("flash_rex_bajo")'                         # recuerdo: REX en la base, el piso de abajo (tools/rex_flash.py)
      say "Snake: ¿¡Metal Gear!? No es posible..."
      say "Jefe DARPA: ¿¡Lo sabía!? Metal Gear es uno de los proyectos negros más secretos. ¿Cómo pudo enterarse?"
      say "Snake: Nos llegó alguna noticia en el pasado. O sea que esta era la razón de que estuviese en este lugar."
      say "Snake: Creía que el proyecto Metal Gear se había abandonado."
      say "Jefe DARPA: Al contrario, se ha convertido en un enorme proyecto conjunto entre ArmsTech y nosotros."
      script "MGFlash.teal"
      say "Jefe DARPA: Vamos a usar este ejercicio como datos en bruto y luego iniciaremos la producción en masa."
      script "MGFlash.close"
      say "Jefe DARPA: Si no hubiera sido por la revolución..."
      say "Snake: ¿Revolución?"
      say "Jefe DARPA: REX ha caído en manos de los terroristas."
      say "Snake: ¿REX?"
      say "Jefe DARPA: Metal Gear REX. Nombre en clave para el nuevo prototipo Metal Gear."
      script "MGDetour.go(#{GUARDIA}, #{CELL_A_DOOR[0]}, #{CELL_A_DOOR[1] + 1}, 8)"   # el guardia deja su puesto y viene a la puerta
      script "$game_screen.start_shake(4, 9, 12)"; se "Door exit"     # toca
      say "Soldado: ¡Eh! ¡Cállate de una vez!"
      # se esconden: Snake se agacha y se mete gateando bajo el catre del Jefe (el autor); el Jefe, justo detras de la puerta
      script "$game_map.events[#{JEFE}].instance_variable_set(:@character_name, 'anderson')"   # se levanta
      move_nowait JEFE, [:through_on, :right, :down, :down, :right, :right, :down, :right, :down, :through_off, :turn_down]   # justo detras de la puerta: la hoja le tapa y se le ven los ojos por la mirilla
      move -1, [[:wait, 8], :left, :left]                              # (detras del Jefe, que ya ha dejado el catre)
      script "p = $game_player; p.mg_set_crouch(true); MGScene.path_to(p, 12, 5, speed: 2); p.turn_up"   # bajo el catre, la cabeza bajo la almohada
      wait_moves
      script "e = $game_map.events[#{JEFE}]; e.x_offset = 2; e.y_offset = 2"   # (los ojos, a la altura de los de Otacon en la mirilla, y entero tras la hoja, 4 px mas ancha que la casilla)
      wait 40
      script "MGDetour.back(#{GUARDIA})"                               # vuelve a su puesto
      script "e = $game_map.events[#{JEFE}]; e.x_offset = 0; e.y_offset = 0"
      script "MGScene.path_to($game_player, 13, 5, speed: 2)"          # sale gateando
      move_nowait JEFE, [:through_on, :up, :left, :up, :left, :left, :up, :up, :left, :through_off, :turn_down]   # cada uno a su sitio
      move -1, [:right, :right, :turn_left]                            # (de pie otra vez)
      wait_moves
      script "$game_map.events[#{JEFE}].instance_variable_set(:@character_name, 'anderson_sit')"   # se vuelve a sentar
      say "Snake: Uff... Creía que todas las cabezas nucleares tenían un código de seguridad que había que marcar..."
      say "Jefe DARPA: Se refiere al PAL. Es necesario introducir dos contraseñas distintas. Baker conoce una y yo la otra. Pero... descubrieron la mía."
      say "Snake: ¿Confesó?"
      say "Jefe DARPA: Psycho Mantis puede leer en las mentes, como un Pokémon psíquico. Sin resistencia."
      say "Jefe DARPA: Pero existe una forma de impedir el lanzamiento: las llaves. Incluso sin contraseñas se pueden insertar y activar el bloqueo de seguridad."
      # ella deja los abdominales: se levanta y se pone bajo su catre, pegada a la pared, escuchando (mirando a la puerta)
      script "e = $game_map.events[28]; e.instance_variable_set(:@step_anime, false); MGScene.show(28, ($PokemonGlobal.mg_meryl_stage || 0) >= 2 ? 'meryl_egg' : 'meryl', #{MERYL_X}, 5, 2)"
      move_nowait 28, [:through_on, :down, :through_off, :turn_down]
      script "MGCam.look(#{MERYL_X}, 5)"                              # la camara pasa a la celda de al lado: lo ha oido ella
      whisper "Mujer", "... Esa llave..."                            # (susurra para si misma)
      script "MGCam.back"
      say "Snake: ¿Y dónde están las llaves?"
      say "Jefe DARPA: Baker debería tenerlas. Está en algún lugar del sótano del segundo piso, en un área con un gran atasco electrónico."
      say "Jefe DARPA: Cerraron con cemento las entradas, pero no tuvieron tiempo de pintarlas. Busque los muros de un color diferente."
      say "Jefe DARPA: Tenga, coja esto. Es mi tarjeta. Abre las puertas de seguridad nivel 1."
      script "pbReceiveItem(:KEYCARD1)"
      say "Snake: Bien. Ahora pienso sacarle de aquí."
      say "Jefe DARPA: Un momento. ¿Ha oído hablar de otro modo de desarmar el PAL? ¿Y qué me dice del Pentágono?"
      say "Snake: ¿El Pentágono?"
      script "e = $game_map.events[#{JEFE}]; e.instance_variable_set(:@character_name, 'anderson'); e.turn_right"   # se levanta
      move JEFE, [:right]
      script "$game_screen.start_shake(5, 12, 20)"
      say "Jefe DARPA: ¡Aggg! ... ¿Por qué...?"
      script "MGCam.look(#{MERYL_X}, 5)"                              # la camara pasa a la celda de al lado: lo oye ella
      say "Mujer: ¿Qué ocurre? ¡Eh! ¿Qué está pasando?"
      script "MGCam.back"
      say "Jefe DARPA: ¡¡Uuuuuuugggghhhhh!!"
      switch SW_JEFE_MUERTO, true                                     # se desploma
      wait 40
      move -1, [:down, :left, :left, :turn_up]                        # Snake se acerca: debajo de el, mirandole
      wait 20
      say "Snake: Mmm... muerto."
      wait 20
      script 'MGCodec.open(:naomi, "140.85")'                         # Snake llama (suena la apertura): Naomi en pantalla y el Coronel
      say "Snake: ¡Naomi, el Jefe! ¿Qué ha pasado?"
      say "Naomi: No... no lo sé. Parecía un ataque al corazón, pero..."
      say "Campbell: ¿Un ataque al corazón? No..."
      say "Snake: Coronel, ¿me está ocultando algo?"
      say "Campbell: En absoluto, Snake. Debe entenderlo. Esta operación es nivel de seguridad Rojo. Se necesita la autorización más alta de seguridad para acceder a todo el archivo..."
      say "Snake: Quiere que crea que usted está al mando de esta operación, ¡pero no tiene acceso completo al archivo!"
      say "Campbell: Le avisé. El Ministro de Defensa tiene el control operativo. Yo solo estoy aquí para apoyarle."
      say "Snake: ..."
      say "Campbell: Snake, no tenemos tiempo para discutir. ¡Salga de ahí y encuentre al presidente Baker!"
      script "MGCodec.close"
      self_switch "A", true                                           # (encerrado: puede llamar por el codec; la fuga empieza en la puerta)
    }),
    page(self_sw: "A")])
end

# Combate de historia contra soldados pesados ya en su sitio: si ganas, caen (genome_down_pesado). Con la mujer de
# companera si partner (combate doble, MGS1). Si pierdes, GAME OVER y la fuga vuelve a empezar (gameover.rb).
class Cmds
  def pesado_battle(ids, names, partner: false, shout: "¡Ahí están! ¡Fuego!")   # (su Pokemon, fuera: el evento SPOKES del mismo indice)
    say "Soldado: #{shout}"                                           # (sin la musica de entrenador: suena la alarma)
    script "pbRegisterPartner(:MERYL, \"misteriosa\")" if partner
    script "MGGenome.battle = \"pesado\""
    if_else("TrainerBattle.start(#{names.map { |n| ":GENOMESOLDIER, \"#{n}\"" }.join(', ')})", proc {
      ids.each { |i| script "MGScene.down(#{i}, \"genome_down_pesado\"); MGScene.recall(#{SPOKES[SOLDADOS.index(i)]})" }
      wait 30; ids.each { |i| script "MGScene.vanish(#{i})" }               # (y se desvanecen: la sala queda despejada)
    }, proc {                                                          # perdido (tras el GAME OVER): la fuga, entera desde el
      [SW_MUJER, SW_SOLDADOS, SW_CELL_A, SW_CELL_M, SW_B1_DOOR1].each { |sw| switch sw, false }   #   principio: la celda cerrada, Johnny
      script "pbDeregisterPartner; MGGenome.battle = nil; $PokemonGlobal.mg_entrance = [#{B1}, #{CELL_IN.join(', ')}, 2]; " \
             "$game_player.moveto(#{CELL_IN.join(', ')}); $game_player.turn_down; $game_player.center(#{CELL_IN.join(', ')})"
      exit_event                                                       #   vestido... y Snake en su celda, junto a la puerta
    })
    script "MGGenome.battle = nil#{'; pbDeregisterPartner' if partner}"
  end
end

# La fuga de la mujer (MGS1, cap. 3 "Ojos de novata"): encerrado en la celda tras la muerte del Jefe, al acercarse Snake a
# la puerta se oye una pelea; pasa un guardia (la mujer disfrazada), abre la celda y fuera esta Johnny sin ropa.
# Luego los pesados: dos combates de Snake, dos de ella (en el mapa, con sus Pokemon), cura al equipo y combate doble.
# Al final ella huye en el ascensor, dispara a Snake, vision de Mantis y Naomi.
def fuga_events(ev)
  ev[JOHNNY] = event(JOHNNY, "Johnny", 18, 12, [page, page(graphic: "johnny_down", dir: 2, switch: SW_MUJER, step_anime: true, list: cmds {
    say "Está inconsciente... y le han dejado sin nada de ropa."
  }), page(switch: SW_JOHNNY_GONE)])
  ev[MUJER] = event(MUJER, "Mujer", 21, 10, [page, page(graphic: "trainer_GENOMESOLDIER_interior", dir: 4, switch: SW_MUJER), page(switch: SW_FUGA_FIN)])
  ev[POKE] = event(POKE, "Pokemon de la mujer", 18, 10, [page(through: true), page(switch: SW_SOLDADOS, through: true, step_anime: true)])
  (SPOKES + [SNPOKE]).each { |i| ev[i] = event(i, "Pokemon", 13, 22, [page, page(switch: SW_SOLDADOS, through: true, step_anime: true), page(switch: SW_FUGA_FIN)]) }
  SOLDADOS.each { |i| ev[i] = event(i, "Soldado", 13, 22, [page, page(graphic: "trainer_GENOMESOLDIER_pesado", dir: 8, switch: SW_SOLDADOS), page(switch: SW_FUGA_FIN)]) }
  s1, s2, s3, s4, s5, s6 = SOLDADOS
  black = "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 10)"; light = "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 10)"
  hit = proc { script "$game_screen.start_shake(5, 12, 8)"; se "Battle damage super" }
  # (salta al empujar la puerta de la celda desde dentro, ya metido en el hueco: muerto el Jefe, la primera casilla del hueco
  # se abre y el evento queda en la segunda, pegado a la hoja, con grafico transparente para que el toque cuente)
  ev[CELL_A_DOOR_ID + 2].instance_variable_get(:@pages).insert(1, page(switch: SW_JEFE_MUERTO, through: true))
  ev[FUGA] = event(FUGA, "Fuga", 16, 8, [page, page(graphic: "door_block", trigger: 1, switch: SW_JEFE_MUERTO, list: cmds {
    script "$game_map.events[#{FUGA}].through = true"                # (y deja pasar a Snake por el hueco)
    # (si se pierde un combate, GAME OVER: se vuelve a la celda y todo empieza de nuevo)
    [SW_MUJER, SW_SOLDADOS, SW_CELL_A, SW_CELL_M, SW_B1_DOOR1].each { |sw| switch sw, false }
    script "pbDeregisterPartner; MGGenome.battle = nil; MGAlert.reset"
    move -1, [:turn_down]
    # la pelea de fuera: no se ve, se oye
    script black; wait 12
    script "$game_player.moveto(16, 7); $game_player.turn_down"      # (a oscuras: en el hueco, pegado a la puerta, aunque la empujara de lado)
    instance_exec(&hit); wait 14; se "Battle damage normal"; wait 10; instance_exec(&hit)
    say "???: ¡Ugh...!"
    se "Battle damage normal"; wait 30
    switch SW_MUJER, true                                            # Johnny en el suelo; la mujer, con su uniforme
    script light; wait 12
    script "MGScene.walk(#{MUJER}, 17, 10, 4)"                      # pasa un guardia por delante y la puerta se abre
    se "Door enter"; move(7, OPEN_LEAF); switch SW_CELL_A, true
    script "MGScene.walk(#{MUJER}, 21, 10, 4)"                      # (se aparta a la derecha, a la espalda de Snake)
    move -1, [:down, :down, :down, :turn_down]                     # Snake se asoma: un hombre sin ropa en el suelo
    se "Door exit"; move(7, CLOSE_LEAF); switch SW_CELL_A, false      # (la celda se cierra detras de Snake; la de la mujer, que ya ha salido, sigue
    #                                                                     cerrada: si no, se cerraban las dos al acabar la escena, tras Mantis y Naomi)
    wait 30
    script "MGTalkHop.cast('Mujer' => #{MUJER})"                     # (saltito al hablar: saltito.rb)
    say "Mujer: ¡Quieto ahí!"
    script "MGScene.walk(#{MUJER}, 19, 10, 4)"
    se "Battle throw"; wait 10                                       # le planta su Growlithe delante (en MGS1, la pistola)
    script "MGScene.show(#{POKE}, \"Followers/GROWLITHE\", 18, 10, 4)"; se "Battle recall"
    say "Mujer: Ha matado al Jefe. ¡Bastardo!"
    move -1, [[:wait, 20], :turn_right]                              # se gira despacio
    say "Mujer: ¿¡Liquid!? No... no es usted. ¡¡¡Quieto!!!"
    say "Snake: ¿Es la primera vez que le echa un Pokémon encima a alguien? Su Growlithe no deja de mirarla, esperando una orden que no llega. ¿Piensa atacarme, novata?"
    say "Mujer: ¡Cuidado, no soy novata!"
    say "Snake: ¡Mentira! Esa mirada nerviosa... el miedo reflejado en sus ojos. Son ojos de novata, estoy seguro. Nunca había mandado a su Pokémon contra nadie, ¿no es así?"
    say "Mujer: Habla demasiado."
    say "Snake: Ni siquiera le ha dado una orden, novata."
    say "Mujer: ¡¡¡Le digo que no soy una novata!!!"
    say "Snake: Usted no es uno de ellos."
    say "Mujer: ¡Abra la puerta! Tiene una tarjeta, ¿verdad?"
    say "Snake: ¿Por qué?"
    say "Mujer: Para poder largarnos de aquí ahora."
    se "Battle recall"; script "MGScene.hide(#{POKE})"
    # van hacia la salida del bloque... y la puerta se abre desde fuera: entran los pesados y salta la alarma
    move_nowait -1, [:down, :down, :down, :down, :down]
    script "MGScene.walk(#{MUJER}, 17, 15, 2, first: :h)"   # (por fuera del muro del lavabo)
    wait_moves
    se "Door enter"; move(4, OPEN_LEAF); switch SW_B1_DOOR1, true; switch SW_SOLDADOS, true
    script "MGAlert.hold!"                                           # ¡alarma! (musica y radar, hasta que dejan de venir)
    script "MGScene.walk(#{s1}, 14, 18, 8, first: :v); MGScene.walk(#{s3}, 13, 18, 8, first: :v)"   # irrumpen unos pasos
    move -1, [:turn_down]; move MUJER, [:turn_down]
    say "Snake: Parece ser que vamos a retrasarnos."
    # los soldados avanzan (arriba) y les hacen retroceder un poco, sin darles la espalda (todo a la izquierda del lavabo)
    move_nowait MUJER, [:turn_left, :dir_fix_on, :down, :dir_fix_off]
    move_nowait -1, [:turn_left, :dir_fix_on, [:wait, 8], :right, :dir_fix_off]   # (despues de que ella deje su casilla)
    move_nowait s1, [:up, :up, :up]
    move_nowait s3, [[:wait, 4], :up, :up, :right]
    wait_moves
    script "MGScene.walk(#{s1}, 14, 15, 6); MGScene.walk(#{s3}, 14, 16, 6)"   # (ya estan; si algun paso se salto, lo completan)
    # cada uno saca su primer Pokemon delante: ellos primero; Snake, el primero de su equipo que pueda luchar
    script "MGScene.send_out(#{SPOKES[0]}, \"Followers/#{SOLDADO_POKE[0]}\", 15, 15, 6); MGScene.send_out(#{SPOKES[2]}, \"Followers/#{SOLDADO_POKE[2]}\", 15, 16, 6)"
    script "MGScene.send_out(#{SNPOKE}, MGScene.follower($player.first_able_pokemon), 16, 15, 4)"
    script "MGScene.send_out(#{POKE}, \"Followers/GROWLITHE\", 16, 16, 4)"
    # los que vienen despues entran ya a su sitio, con su Pokemon (ella no se atreve con el suyo)
    out = proc { |k, y| script "MGScene.walk(#{SOLDADOS[k]}, 14, #{y}, 6, first: :v); MGScene.send_out(#{SPOKES[k]}, \"Followers/#{SOLDADO_POKE[k]}\", 15, #{y}, 6)" }
    pesado_battle([s1], ["Papa"])
    # justo al acabar cada combate de Snake, ella acaba con el suyo (en el mapa, sin jugar)
    say "Snake: ¿Qué está haciendo? No piense, ¡ataque!"
    say "Mujer: ¡Te lo advertí! ¡No me hables como a una novata!"
    say "Mujer: ¡Growlithe, adelante!"
    instance_exec(&hit); script "MGScene.down(#{s3}, \"genome_down_pesado\"); MGScene.recall(#{SPOKES[2]})"; wait 20; script "MGScene.vanish(#{s3})"
    # entran dos mas: uno frente a cada uno
    instance_exec(1, 15, &out); instance_exec(3, 16, &out)
    script "MGScene.recall(#{POKE})"; wait 10
    script "MGScene.send_out(#{POKE}, \"Followers/PAWNIARD\", 16, 16, 4)"
    pesado_battle([s2], ["Quebec"], shout: "¡Está aquí! ¡Abatidle!")
    say "Snake: ¿¡No me oyes!? ¡Ataca!"
    say "Mujer: ¡Pawniard, a por él!"
    instance_exec(&hit); script "MGScene.down(#{s4}, \"genome_down_pesado\"); MGScene.recall(#{SPOKES[3]})"; wait 20; script "MGScene.vanish(#{s4})"
    script "MGScene.recall(#{POKE})"; wait 10
    script "MGScene.send_out(#{POKE}, \"Followers/GROWLITHE\", 16, 16, 4)"
    # vienen mas: ella cura al equipo y luchan juntos
    move MUJER, [:turn_up]; move -1, [:turn_down]
    say "Mujer: ¡Vienen más! Toma, cura a los tuyos. No pienso cargar contigo."
    script "MGVial.heal_party"
    say "¡El equipo de \\PN se ha recuperado por completo!"
    # los dos ultimos suben a la vez, uno detras del otro (desde la puerta: arriba y luego a la derecha)
    move_nowait s5, [:up] * 7 + [:right]
    move_nowait s6, [[:wait, 20]] + [:up] * 6 + [:right]
    wait_moves
    script "MGScene.walk(#{s5}, 14, 15, 6); MGScene.walk(#{s6}, 14, 16, 6)"   # (ya estan; si algun paso se salto, lo completan)
    script "MGScene.send_out(#{SPOKES[4]}, \"Followers/#{SOLDADO_POKE[4]}\", 15, 15, 6); MGScene.send_out(#{SPOKES[5]}, \"Followers/#{SOLDADO_POKE[5]}\", 15, 16, 6)"
    move -1, [:turn_left]; move MUJER, [:turn_left]
    pesado_battle([s5, s6], ["Tango", "Uniform"], partner: true, shout: "¡Son dos! ¡Acabad con ellos!")
    script "MGScene.recall(#{SNPOKE}); MGScene.recall(#{POKE})"              # cada uno guarda el suyo
    script "MGAlert.release"                                         # ya no vienen mas: evasion, y se acaba sola
    # ya no vienen mas: van juntos hacia la puerta; ella sale al pasillo a asegurarse de que no hay nadie
    move_nowait -1, [:left, :left, :left, :down, :down, :down, :turn_left]
    script "MGScene.walk(#{MUJER}, 13, 18, 2, first: :h)"
    wait_moves
    script "MGScene.walk(#{MUJER}, 13, 23, 2)"
    move -1, [:left, :turn_down]
    move MUJER, [:turn_left, [:wait, 14], :turn_right, [:wait, 14], :turn_up]
    say "Mujer: Gracias por ayudarme."
    move_nowait MUJER, [[:speed, 5], :left, :left, :left, :left, :left, :up, :up, :up]   # sale corriendo hacia el ascensor
    wait 6
    move -1, [:down]
    say "Snake: ¡Espere! ¿Quién es usted?"
    # mientras, en otro momento: Liquid, Ocelot y Mantis en la sala de tortura con el Jefe atado (recuerdo en verdoso:
    # Pictures/flash_tortura.png, tools/blocks/tortura_blocks.py)
    script 'MGFlash.open("flash_tortura", teal: true)'
    say "Liquid: ¡Idiota! ¡Le ha matado!"
    say "Ocelot: Lo siento, señor."
    say "Mantis: ... Su escudo mental era muy fuerte."
    say "Liquid: Ahora ya no sabremos el código detonador..."
    say "Mantis: Jefe, tengo una gran idea..."
    script black; wait 2
    script "MGFlash.close"
    # junto al ascensor: ella corre hacia el, Snake detras; se gira y le frena con su Growlithe (en MGS1, le dispara)
    script "$game_player.moveto(8, 11); $game_player.turn_up; $game_player.center(8, 9)"
    script "MGScene.show(#{MUJER}, \"trainer_GENOMESOLDIER_interior\", 8, 7, 8)"
    script light; wait 6
    move_nowait MUJER, [[:speed, 5], :up, :up, :up, :turn_down]
    move -1, [:up, :up, :up]
    wait_moves
    script "MGScene.send_out(#{POKE}, \"Followers/GROWLITHE\", 8, 5, 2)"
    say "Mujer: ¡Growlithe, Rueda Fuego!"
    script "MGMoveAnim.play(:FLAMEWHEEL, #{POKE}, 8, 8, 0..7)"       # la rueda de llamas se forma alrededor de Growlithe...
    script "$game_player.instance_variable_set(:@direction_fix, true); $game_player.jump(1, 0)"   # ...Snake se aparta de un salto a la derecha (sin dejar de mirarla)...
    script "MGMoveAnim.play(:FLAMEWHEEL, #{POKE}, 8, 8, 16..21)"     # ...y estalla donde estaba (el impacto, en los fotogramas 16-21 de la de BES)
    wait 10
    script "$game_player.instance_variable_set(:@direction_fix, false)"
    say "Snake: ¡Ufff! ¡Mierda!"
    script "MGScene.recall(#{POKE})"
    se "Door enter"; move(2, [:turn_left, [:wait, 2], :turn_right, [:wait, 2], :turn_up])   # el ascensor se abre
    move MUJER, [:through_on, :up]
    script "MGScene.hide(#{MUJER})"
    move(2, [:turn_right, [:wait, 2], :turn_left, [:wait, 2], :turn_down]); se "Elevator moving"
    wait 30
    script "MGCam.look(8, 6, 0.8)"                                   # la camara sube hasta la puerta (con Snake aun a la vista)
    script "MGVision.open(\"mantis\", 8, 3)"                         # Psycho Mantis, flotando sobre la puerta del ascensor
    say "???: <i>Buena chica... Así me gusta.</i>"                    # (en cursiva: la voz esta en su cabeza)
    script "MGVision.close"
    script "MGCam.back(0.8)"
    wait 20
    script 'MGCodec.open(:naomi, "140.85")'
    say "Snake: Naomi, acabo de sufrir una pequeña alucinación. ¿Es por las nanomáquinas?"
    say "Naomi: No, Snake. Las nanomáquinas funcionan perfectamente."
    say "Snake: ¿Y qué ha sido?"
    say "Naomi: Debe haber sido una interferencia psicométrica provocada por Psycho Mantis, el psíquico de FOX-HOUND. Considéralo una interferencia mental."
    say "Snake: Entonces fue Mantis..."
    script "MGCodec.close"
    switch SW_FUGA_FIN, true
    self_switch "A", true
  }), page(self_sw: "A")])
end
