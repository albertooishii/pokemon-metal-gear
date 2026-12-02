# Eventos del almacen de cabezas nucleares B1, las oficinas (mapa 94; MGS1 cap. 8, docs/sotanos_almacen.md). Las casillas salen de
# work/blocks/almacen_b1_points.json (python3 tools/blocks/almacen_b1_blocks.py): el ascensor (cabina en ascensor.rb, CABINS => x0, y0 = 18, 9),
# las puertas (aseos de acero sin llave, cristal con tarjeta en las salas y la 5, al Comandante), los dos soldados, los objetos, el
# Electrizador (donde el Nikita) y el punto de descanso (docs/descansos.md).
require_relative "evlib"
require_relative "hangar_events"          # lift_events, leaf_door, card_door, item_ball
require_relative "dock_events"            # guard, look_after
require_relative "almacen_events"         # NUKE_B1
require "json"
SW_B1O_GLASS = 159                                               # 159-163: las cinco puertas de cristal de las salas, abiertas
SW_B1O_MEN, SW_B1O_WOMEN = 164, 165                              # las puertas de los aseos, abiertas
SW_B1O_MERYL = 166                                               # la vuelta al B1 tras el Ninja (Meryl disfrazada; la enciende la escena de Otacon, lab_events.rb)
SW_B1O_MERYL_RUN, SW_B1O_MERYL_MET = 167, 168                    # Meryl ha visto a Snake y se ha metido en el aseo; ya se han encontrado (te sigue)
SW_B1O_MERYL_IN = 170                                            # Meryl ha entrado en el aseo (hasta entonces, su puerta no se abre: siempre llega antes)
SW_JOHNNY_SHOP = 210                                             # tras la fuga de la celda (tortura_events): Johnny, en el aseo de caballeros
JOHNNY_WC = [6, 5]                                               # (el vater de la derecha)
MERYL_EGG_SECS = 6                                               # si Snake entra en el aseo antes de esto, la pilla cambiandose (easter egg de MGS1)
AB1 = JSON.parse(File.read("work/blocks/almacen_b1_points.json"))

def almacen_b1_events
  ev = {}
  lift_events(ev, [1, 2, 3, 4], 18, 9, [AB1["lift"][1][0] + 1, AB1["lift"][1][1]])   # cabina detras del muro de madera del pasillo elegante
  # las puertas de cristal de las salas (como las del B2: card_door, con su lector a la derecha; vista desde el minipasillo, la hoja abierta
  # se queda sobre el muro; desde dentro, se mete en el)
  AB1["glass"].each_with_index do |(x, yb, lv, inside), i|
    card_door(ev, 10 + 4 * i, x, yb, lv, SW_B1O_GLASS + i, 13 + 4 * i, graphic: inside ? "door_glass_in_#{lv}" : "door_glass_#{lv}", on_top: !inside)   # (sin bloquear la fila de encima: se llega pegado al muro hasta la puerta)
  end
  # los aseos: puertas de acero de una hoja, sin llave (se cierran solas al pasar); el de senoras, cerrado del todo hasta que entra Meryl
  [[30, "men", SW_B1O_MEN, nil], [31, "women", SW_B1O_WOMEN, SW_B1O_MERYL_IN]].each do |id, k, sw, needs|
    x, yb = AB1["doors"][k]
    leaf_door(ev, id, x, yb, "door_b1", sw, "Puerta", cmds { se "Door enter"; move(id, OPEN_LEAF); switch sw, true }, block_gap: false, needs: needs)
  end
  # la puerta de nivel 5, al fondo de su pasillo: al pasillo corto de la Sala del Comandante (otro mapa: se llega a su felpudo)
  x5, y5, lv5 = AB1["doors"]["door5"]
  cmd_exit = JSON.parse(File.read("work/blocks/comandante_points.json"))["exit"]
  [x5, x5 + 1, x5 + 2].each_with_index do |x, k|                                   # (las dos hojas de madera, como por dentro, y el lector)
    ex, ey = cmd_exit[[k, 1].min]
    open = cmds { if_script(door_closed?(32)) {                    # (con A se abre; se entra andando hacia ella)
      if_else("pbMGKeycardLevel >= #{lv5}", proc { door_open([32, 33]) }, proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel #{lv5}." })
    } }
    ev[32 + k] = event(32 + k, "Puerta", x, y5, k < 2 ? door_pages("door_wood_#{'lr'[k]}", open, cmds { door_pass([32, 33], [COMANDANTE, ex, ey, 8]) }) :
                                                       [page(graphic: "door_block", dir: 2, list: open)])
  end
  # los soldados (combate Pokemon, como en la 1F; de interior: variantes.rb): uno de ronda alrededor de las mesas de las oficinas (MGS1: el
  # unico de la planta) y, a la vuelta con Meryl, otro en el aseo de caballeros, meando: quieto delante del urinario del medio, de espaldas a la sala
  ev[40] = guard(40, 11, 23, "Oscar", 2, [:down] * 18 + look_after(:down) + [:right] * 15 + look_after(:right) + [:up] * 18 + look_after(:up) +
                                         [:left] * 15 + look_after(:left))
  ev[41] = guard(41, 3, 9, "Xray", 4, nil, switch: SW_B1O_MERYL)
  [40, 41].each { |id| ev[id].instance_variable_get(:@pages) << page(switch: SW_B1O_MERYL_MET) }          # (al salir del aseo con Meryl: "No hay guardias")
  meryl_return_events(ev)
  # objetos (en Pokemon: municion -> Poke Balls, racion -> Superpocion, medicina -> Cura Total, Diazepam -> Antiparalizador, aturdidora, la
  # suya)
  [[50, 3, 22, ":SUPERPOTION", 1],                                               # (contra las paredes o los muebles, no en medio)                                               # nivel 4
   [51, 8, 31, ":FULLHEAL", 1],                                                  # nivel 6
   [52, 8, 41, ":POKEBALL", 3], [53, 8, 44, ":PARALYZEHEAL", 1],               # nivel 5 de la izquierda (el descanso)
   [54, 34, 27, ":POKEBALL", 2],                                                 # nivel 3
   [55, 29, 35, ":POKEBALL", 2], [56, 35, 38, ":SUPERPOTION", 1],             # nivel 5 de la derecha
   [57, 35, 21, ":STUNGRENADE", 1],                                              # junto a la libreria de encima de la sala de nivel 3 (MGS1)
   [58, 25, 35, ":POKEBALL", 2]                                                  # en las oficinas, junto a las mesas
  ].each { |id, x, y, it, q| ev[id] = item_ball(id, x, y, it, q) }
  # el Electrizador, en un maletin (donde la caja del Nikita, en la sala de nivel 3): con el, cualquier Pokemon aguanta el suelo electrificado
  # del B2 (electrico.rb)
  ev[62] = chest(62, 8, 22, NUKE_B1, ":CARDBOARDBOXB"); ev[63] = chest_side(63, 7, 22, NUKE_B1, 62)   # la Caja de carton B, en la de nivel 4 (MGS1)
  ev[60] = chest(60, 31, 26, NUKE_B1, ":ELECTIRIZER"); ev[61] = chest_side(61, 30, 26, NUKE_B1, 60)
  # punto de descanso (docs/descansos.md), en la sala de nivel 5 de la izquierda, antes del Comandante: el PC de los Centros, el catre y un
  # Vial extra en una Poke Ball (+1 carga: MGVial.extra)
  px, py = AB1["pc"]; cx, cy = AB1["cot"]
  ev[70] = event(70, "PC", px, py, [page(dir: 8, list: cmds { script "pbPokeCenterPC" })])
  [[71, cy], [72, cy + 1]].each { |id, y| ev[id] = event(id, "Catre", cx, y, [page(list: cmds { script "MGVial.rest" })]) }
  # cuatro taquillas contra el cristal de la fila 20 (el autor): lo que Snake ve dentro la primera vez que se mete
  ev[80] = locker_event(80, 23, 20, ["Trajes de oficina bien planchados y una corbata llena de Pikachu. Alguien tiene sentido del humor."])
  ev[81] = locker_event(81, 24, 20, ["Una nota pegada por dentro: «Recordatorio: el Grimer de Oscar NO cuenta como personal de limpieza»."])
  ev[82] = locker_event(82, 25, 20, ["Una revista de la Liga con una página doblada: «Cómo criar a tu Eevee en climas fríos».",
                                     "...En este ejército hay de todo."])
  ev[83] = locker_event(83, 26, 20, ["Detrás de un abrigo hay algo guardado..."], item: "SUPERPOTION")
  ev[73] = event(73, "Item", 4, 46, [page(graphic: "Object ball", list: cmds { script "MGVial.extra"; self_switch "A", true }), page(self_sw: "A")])
  ev
end

# La vuelta al B1 tras el Ninja (MGS1, cap. 11 y principio del 12; interruptor SW_B1O_MERYL, que pondra esa escena)
WX, WY = AB1["doors"]["women"]                                   # la puerta del aseo de senoras (x, pie)
UNIFORM = [35, 5]                                                # el vater del fondo, con el uniforme de Meryl (tools/uniforme_vater.py)
def meryl_return_events(ev)
  # Meryl, disfrazada de soldado Genoma de interior, de ronda entre las mesas de las oficinas. Cuando ve a Snake, corre al aseo de senoras
  ev[42] = event(42, "Meryl disfrazada", 12, 22, [page,
    page(graphic: "trainer_GENOMESOLDIER", dir: 6, trigger: 4, switch: SW_B1O_MERYL, speed: 2, freq: 6,
         route: route([:right] * 14 + look_after(:right) + [:left] * 14 + look_after(:left)),
         list: cmds { if_script("MGGuard.sees?(get_self, 4, false)") { switch SW_B1O_MERYL_RUN, true } }),
    page(graphic: "trainer_GENOMESOLDIER", dir: 2, trigger: 4, switch: SW_B1O_MERYL_RUN, list: cmds {   # (en paralelo: Snake puede ir tras ella)
      script "e = get_self; $scene.spriteset.addUserAnimation(Settings::EXCLAMATION_ANIMATION_ID, e.x, e.y, true, 3)"   # (la exclamacion, sin
      wait 16                                                          #   esperarla: pbExclaim en paralelo se llama a si mismo)
      script "MGDetour.run(get_self, #{WX}, #{WY + 1}, 4)"             # por los pasillos, corriendo todo el camino (le saca ventaja)
      wait_moves
      move 42, [:turn_up]
      se "Door enter"; move(31, OPEN_LEAF); switch SW_B1O_WOMEN, true
      move 42, [:through_on, [:speed, 4], :up]                         # (por el hueco de la puerta, corriendo aun: MGDetour.run, al acabar,
                                                                       #   le devuelve su velocidad)
      script "MGScene.hide(42); $game_temp.instance_variable_set(:@mg_meryl_t, System.uptime)"   # (desaparece al entrar; para el easter egg)
      switch SW_B1O_MERYL_IN, true
      self_switch "A", true
    }),
    page(self_sw: "A")])
  # Meryl de verdad (la de la escena del aseo; despues, la que va detras de Snake: acompanante.rb). Empieza junto a la salida del ascensor
  lx, ly = AB1["lift_arrive"][0]
  ev[46] = event(46, "Acompanante", lx - 1, ly, [page, page(graphic: "meryl", switch: SW_B1O_MERYL_MET, through: true),
                                                 page(switch: 179)])   # (hasta la entrada de la Cueva, donde se adelanta: cueva_events SW_CAVE_IN)
  # su uniforme, tirado en el vater del fondo, desde que entra a cambiarse (al abrir la puerta del aseo)
  # el aseo de senoras: Meryl, recien cambiada, sorprende a Snake por detras (o, si entra muy deprisa, la pilla en ropa interior)
  # el aseo de senoras: al entrar Snake (se apunta cuando, para el easter egg), Meryl no esta; solo su uniforme, en el vater del fondo. Al
  # mirarlo (boton A), fundido y Meryl a su espalda: en ropa interior si Snake ha entrado enseguida (MGS1), y asi toda la charla hasta
  # vestirse; si no, ya vestida
  egg = "$game_temp.instance_variable_get(:@mg_meryl_egg)"
  ev[44] = event(44, "Aseo de senoras", WX, WY - 1, [page,
    page(trigger: 1, through: true, switch: SW_B1O_MERYL_IN, list: cmds {
      script "$game_temp.instance_variable_set(:@mg_meryl_egg, System.uptime - ($game_temp.instance_variable_get(:@mg_meryl_t) || -99) < #{MERYL_EGG_SECS})"
      self_switch "A", true }),
    page(self_sw: "A")])
  # Johnny, sentado en el vater de la derecha del aseo de caballeros, atiende la tienda de placas (tienda.rb) desde la fuga de la celda,
  # como en el aseo del ala de tortura (tortura_events): asi esta en dos sitios, como el buhonero de Resident Evil 4
  ev[48] = event(48, "Johnny", *JOHNNY_WC, [page, page(graphic: "johnny_wc_frente", dir: 2, switch: SW_JOHNNY_SHOP, list: cmds { script "MGTags.shop" })])
  ev[47] = event(47, "Uniforme", *UNIFORM, [page,
    page(graphic: "uniforme_vater", switch: SW_B1O_MERYL_IN, list: cmds {
      whisper "Snake", "Un uniforme de soldado... tirado en el váter."
      script "$game_screen.start_tone_change(Tone.new(-255, -255, -255), 12)"; wait 24
      script "MGScene.show(46, #{egg} ? 'meryl_egg' : 'meryl', $game_player.x, $game_player.y + 1, 8)"   # (a su espalda)
      script "$game_screen.start_tone_change(Tone.new(0, 0, 0), 12)"; wait 16
      say "Meryl: ¡No se mueva!"
      move -1, [:turn_down]
      say "Meryl: Esta es la segunda vez que he sido capaz de sorprender al legendario Solid Snake."
      say "Snake: ¿Eres Meryl? No puedes hacerte pasar por un hombre mucho tiempo."
      say "Meryl: ¿Qué quieres decir? ¡Ey! Aquí no dejan entrar hombres."
      say "Snake: No imaginaba que fueras tan femenina."
      say "Meryl: No es el momento para intentar ligar, Snake. Cuando me alisté, me sometieron a psicoterapia para destruir mi interés por los hombres."
      say "Snake: Siempre tan mordaz... eres Meryl, sin duda. ¿Estás herida?"
      say "Meryl: Aún no. Será porque me disfracé de soldado Genoma. Pero estoy cansada de disfrazarme... El uniforme olía a sangre..."
      say "Snake: ¿Qué es esa marca?"
      say "Meryl: ¿Eh? Ah, ¿esto? Un tatuaje pintado, no es real. Era una fan de FOX-HOUND hace mucho. Cuando había allí tipos como tú y mi tío. Vosotros erais héroes reales."
      say "Snake: No hay héroes en la guerra. Todos los que conozco o están muertos... o en prisión."
      say "Meryl: Pero Snake. Eres un héroe. ¿No es así?"
      say "Snake: Soy un hombre que hace bien lo que sabe. Solo cuando burlo a la muerte en el campo de batalla me siento vivo."
      # van hacia los lavabos (ella delante, Snake detras, con una casilla entre los dos): lo del culo, con Snake detras de ella
      script "e = $game_map.events[46]; e.through = false; MGDetour.run(e, $game_player.x - 4, $game_player.y + 1, 2)"
      move_nowait -1, [[:speed, 2], [:wait, 16], :down, :left, :left, :turn_left]
      say "Meryl: ... En fin. ¿Cómo me has reconocido disfrazada?"
      say "Snake: Nunca olvido a una dama."
      wait_moves
      move 46, [:turn_left]
      say "Meryl: Hay algo de mí que te gusta, ¿no es cierto?"
      say "Snake: Sí, tienes un culo estupendo."
      move 46, [:turn_right]
      say "Meryl: ¿Culo? Ah, ya veo... primero mis ojos y ahora el culo. ¿Y luego qué?"
      say "Snake: En la batalla uno nunca piensa en lo que viene luego."
      if_script(egg) {                                                 # (en ropa interior: ahora se viste)
        script "$game_screen.start_tone_change(Tone.new(-255, -255, -255), 12)"; wait 30
        script "e = $game_map.events[46]; MGScene.show(46, 'meryl', e.x, e.y, e.direction)"
        script "$game_screen.start_tone_change(Tone.new(0, 0, 0), 12)"; wait 20
      }
      say "Meryl: Entonces... ¿cómo van las negociaciones?"
      say "Snake: No avanzan. Alguien tiene que impedirles que lancen un misil nuclear. ¿Conseguiste las llaves de Baker?"
      say "Meryl: ¿Llaves? ¿Como esta?"
      script "pbReceiveItem(:PALKEY)"
      say "Snake: ¿Dónde están las otras? Debería haber tres llaves."
      say "Meryl: Es todo lo que tengo. Si no las encontramos, estamos obligados a destruir Metal Gear."
      say "Snake: Metal Gear está en una base subterránea de mantenimiento al norte."
      say "Meryl: Llévame también. Conozco el lugar mejor que tú. No seré un estorbo, lo prometo."
      say "Snake: Y si lo eres, ¿qué?"
      say "Meryl: Entonces me disparas."
      say "Snake: No suelo desperdiciar balas."
      script "e = $game_map.events[46]; e.through = false; MGDetour.walk(e, #{WX - 1}, #{WY - 7}); e.turn_up"   # se va al espejo de los lavabos
      script "MGDetour.walk($game_player, #{WX + 1}, #{WY - 7}); $game_player.turn_left"   # (Snake, a su lado)
      script "mg_song_once('The Best is Yet to Come')"                   # (la de Meryl, desde aqui y sin bucle: el autor)
      say "Meryl: Sabes... casi nunca suelo mirarme en el espejo. Siempre he soñado con ser un soldado. Mi padre... murió en combate cuando yo era más joven."
      say "Snake: Y tú quisiste seguir los pasos de tu padre, ¿no?"
      say "Meryl: Pensé que si me convertía en soldado podría entenderle mejor. Pero ya no voy a engañarme nunca más. Quiero saber quién soy, y de lo que soy capaz."
      say "Snake: Recapacita bien. Esto no es un entrenamiento. No hay ni héroes ni heroínas. Si fracasas, eres un fiambre."
      say "Meryl: Sí..."
      move 46, [:turn_right]
      say "Meryl: Si vamos hacia el norte tendremos que pasar por la Sala del Comandante, en este piso. La puerta es de nivel de seguridad 5. Esta tarjeta la abre. Estaba en el bolsillo del uniforme."
      script "pbReceiveItem(:KEYCARD5)"
      say "Snake: Parece ser que él debía estar vigilando algún lugar importante."
      say "Meryl: Ok, vamos. Conozco este lugar mejor que tú, yo te guiaré. Sígueme..."
      # salen los dos del aseo (ella delante) y, ya fuera, ni guardias ni musica (MGS1, cap. 12); despues, Snake ya se maneja y ella le sigue
      script "$game_map.events[46].through = false; MGScene.walk(46, #{WX}, #{WY - 1}, 2, first: :h)"   # (a la columna de la puerta y recto hacia ella:
      se "Door enter"; move(31, OPEN_LEAF); switch SW_B1O_WOMEN, true                                         #   la abre y sale por ella)
      move 46, [:through_on, :down, :down, :down, :turn_up]
      script "MGDetour.walk($game_player, #{WX}, #{WY - 1})"                                                   # Snake, detras, tambien por la puerta
      move -1, [:down, :down, :turn_down]
      say "Meryl: Es muy extraño. No hay guardias."
      script "pbBGMFade(1.5); pbMEFade(1.5)"
      say "Snake: ¿Y qué ha pasado con la música?"
      say "Meryl: Asegúrate de que estás preparado. La Sala del Comandante está tras la puerta de nivel 5, junto al ascensor."
      script "e = $game_map.events[46]; e.moveto(#{WX}, #{WY}); e.through = true"   # (detras de Snake, para seguirle)
      switch SW_B1O_MERYL_MET, true
      self_switch "A", true
    }),
    page(self_sw: "A", graphic: "uniforme_vater")])   # (el uniforme se queda en el vater)
end
