# Eventos del campo nevado (mapa 110; MGS1, cap. 20). Las casillas salen de work/blocks/campo_points.json (python3 tools/blocks/campo_blocks.py):
#   - Se llega del pasillo de la Torre B (su puerta de nivel 6) por la puerta de la torre, abajo, a su felpudo; se vuelve pulsando abajo
#     desde el.
#   - Las puertas de los edificios del norte: la del alto horno (nivel 6), a su pasillo de escaleras; la entrada a la base (nivel 6) y el
#     almacen (nivel 7), cerradas por ahora
#     (sus mapas aun no existen). Las de las casetas (A, C y D de nivel 6; B, de nivel 1), a cada una por dentro (mapas 111-114,
#     tools/blocks/casetas_blocks.py), con lo que guardan en MGS1 (CASETAS).
#   - El camion (camiones.rb): se sube por su rampa; la Caja de carton C (en la caseta B) lleva hasta aqui.
#   - Los objetos de MGS1 de fuera de las casetas (municion -> Super Ball, racion -> Hiperpocion, Diazepam -> Antiparalizador) y la MT14
#     Ventisca, enterrada en la nieve (docs/objetos.md).
#   - Sniper Wolf (MGS1, cap. 20): la escena de entrada (el disparo, Snake gateando tras una loma; la llamada de Otacon y Wolf, que se mete
#     en el codec), la caza (wolf_campo.rb: encontrarla tres veces) y, acorralada, el combate; su muerte. De fondo, aullidos (MGHowls).
#   - El paracaidas: despues del combate, al examinarlo (A, "Examinar"), Snake llama al Coronel (el autor: no al llegar).
require_relative "torreB_events"          # TORRE_B_PASILLO, TBPS, CAMPO, CPF, level, item_ball, buried_item
require_relative "truck_events"           # TRUCK_STOPS (el camion por dentro: mapa 79)
require_relative "horno_events"           # HORNO_FROM_CAMPO (la puerta 6 del alto horno: su pasillo de escaleras)
SW_HUNT, SW_WOLF_DONE = 229, 230                                   # la caza de Wolf (tras la escena de entrada); vencida y su muerte vista
WOLF_EV, HUNT_EV, OTA_EV, MATE_EV, BALL_EV = 40, 41, 42, 43, 44    # (wolf_campo.rb: MGWolfHunt; Otacon, en su muerte; su Inteleon y su Poke Ball)
MON_EV, BODY_EV = 45, 46                                          # (en su muerte, el primer Pokemon de Snake; despues, su cuerpo, con el 47)
PACK_EV = 50                                                      # sus lobos, del 50 al 54 (el autor: en su muerte, en fila encima de ella
PACK = %w[MIGHTYENA LYCANROC LYCANROC_2 LYCANROC_1 HOUNDOOM]       #   la lloran, como en Twin Snakes; se los deja a Otacon, que los quiere)

def campo_events
  ev = {}
  sx, sy = TBPS["snow"]                                            # la salida: delante de la puerta del pasillo, mirando abajo
  CPF["exit"].each_with_index { |(x, y), i| ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { door_exit TORRE_B_PASILLO, sx, sy + 1, 2 })]) }
  CPF["doors"].each_with_index do |(k, (x, y, lv)), i|            # (con la tarjeta: la del alto horno, a su pasillo de escaleras (horno_events.rb);
    next if HUT_DOORS.value?(k)                                    # (las de nivel 6 de la derecha y 7 de en medio: las casetas E y F, abajo)
    go = k == "horno" ? proc { door_enter(*HORNO_FROM_CAMPO, animated: true) } : proc { say "Todavía no hace falta entrar." }   #   las otras, aun
    ev[5 + i] = event(5 + i, "Puerta", x, y, [page(graphic: "door_b1", dir: 2, list: level(lv, go))])                            #   no hace falta; sin
  end                                                                                                                             #   ella, el zumbido)
  CASETAS.each_with_index do |(k, (map, *)), i|                     # las casetas: se abre, se entra y, dentro, el felpudo
    x, y, lv = hut_door(k)
    ev[8 + i] = event(8 + i, "Puerta", x, y, [page(graphic: "door_b1", dir: 2, list: level(lv, proc { door_enter(map, *CASETA_IN, 8, animated: true) }))])
  end
  tx, ty = TRUCK_STOPS[CAMPO]                                      # el camion: se sube por su rampa (al chocar con ella, como en el Helipuerto)
  ev[27] = event(27, "Camion", tx, ty - 1, [page(dir: 8, trigger: 1, list: cmds { script "MGTruck.board(#{CAMPO})"; door_enter 79, 4, 9, 8 })])
  ev[20] = item_ball(20, 26, 36, ":GREATBALL", 2)                 # (MGS1: municion, abajo a la izquierda, junto al pino)
  ev[21] = item_ball(21, 57, 36, ":GREATBALL", 2)                 # (MGS1: municion y una racion, abajo a la derecha)
  ev[22] = item_ball(22, 56, 36, ":HYPERPOTION")
  ev[23] = item_ball(23, 12, 21, ":PARALYZEHEAL")                 # (MGS1: Diazepam, entre las casetas de la izquierda)
  ev[24] = buried_item(24, 36, 30, ":TM14")                       # la MT14 Ventisca, enterrada en la nieve (gafas termicas, detector)
  # lo que no cabe en las casetas (el autor: dentro, solo algunos; el resto, por el campo, en esquinas y recovecos)
  [[3, 24, ":GREATBALL", 2], [4, 27, ":ULTRABALL", 1], [66, 12, ":HYPERPOTION", 1], [66, 16, ":GREATBALL", 4], [65, 30, ":ULTRABALL", 1]]
    .each_with_index { |(x, y, it, q), i| ev[28 + i] = item_ball(28 + i, x, y, it, q) }
  # en el fondo de algunos recovecos, objetos enterrados (el autor: como los ocultos de Pokemon; aqui, enterrados: se ven con las Gafas
  # termicas o el detector y se cogen con A encima): detras de la valla, pegado al alto horno; entre los pinos de la franja de la izquierda;
  # a la derecha de la caseta D; y junto a la explanada de la Torre B
  [[17, 12, ":RARECANDY"], [2, 18, ":ETHER"], [65, 22, ":REVIVE"], [56, 40, ":FULLHEAL"]]
    .each_with_index { |(x, y, it), i| ev[34 + i] = buried_item(34 + i, x, y, it) }
  campo_wolf(ev)
  ppx, ppy = CPF["parachute"]                                      # el paracaidas (su pino: el tronco, su casilla de abajo a la izquierda): despues
  ev[26] = event(26, "Paracaídas", ppx, ppy, [page(through: true),  #   del combate, se examina desde el campo y Snake llama al Coronel
    page(switch: SW_WOLF_DONE, through: true, list: cmds {
      script 'MGCodec.open(:campbell, "140.85")'
      say "Snake: Coronel, escúcheme. He encontrado un paracaídas cerca de los restos del Hind."
      say "Campbell: ¿Un paracaídas? ¿No pensará que Liquid sobrevivió...?"
      say "Snake: Imposible. En cuanto salió despedido del asiento del piloto, debió quedar cortado más rápido que una cebolla en un anuncio."
      say "Naomi: ...¿Y entonces, qué hace ahí ese paracaídas?"
      say "Snake: No tengo ni idea."
      say "Campbell: ¿Una trampa?"
      say "Snake: O eso o un mensaje... para mí."
      say "Campbell: ...Diciendo \"No he muerto\", supongo..."
      say "Snake: Quizás... pero creo que es más como \"Te voy a linchar\"."
      say "Naomi: ..."
      say "Campbell: Bueno, de todas formas, no baje la guardia."
      say "Snake: Tranquilo."
      script "MGCodec.close"
      self_switch "A", true
    }), page(self_sw: "A", through: true)])
  ev
end

# Wolf (un evento, en su escondite; lo mueve MGWolfHunt) y la Caza: la escena de entrada (la primera vez), el empiezo de la caza (al
# entrar con ella a medias: MGWolfHunt.reset), lo que pasa al encontrarla (huye o, acorralada, el combate) y, vencida, su muerte (E)
def campo_wolf(ev)
  wx, wy = CPF["wolf"][0]
  ev[WOLF_EV] = event(WOLF_EV, "Wolf", wx, wy, [page, page(graphic: "sniper_wolf", dir: 2, switch: SW_HUNT), page(switch: SW_WOLF_DONE)])
  ev[OTA_EV] = event(OTA_EV, "Otacon", 0, 0, [page(through: true)])
  ev[BALL_EV] = event(BALL_EV, "Poké Ball de Wolf", 0, 0, [page(through: true)])
  ev[MON_EV] = event(MON_EV, "Pokémon de Snake", 0, 0, [page(through: true)])
  bx, by = CPF["wolf"][2][0] + 1, CPF["wolf"][2][1] + 2               # su cuerpo, despues, donde cae (con el pañuelo; como el Jefe DARPA en la
  look = cmds { whisper "Snake", "Descansa, Wolf... Ya eres libre." }   #   celda: dibujado media casilla a la derecha, justo en sus dos casillas,
  ev[BODY_EV] = event(BODY_EV, "Wolf muerta offset(16,0)", bx, by, [page(through: true),   #   las dos sin paso; al examinarla, Snake, para si)
                      page(graphic: "sniper_wolf_panuelo", dir: 2, switch: SW_WOLF_DONE, list: look)])
  ev[BODY_EV + 1] = event(BODY_EV + 1, "Wolf muerta", bx + 1, by, [page(through: true), page(graphic: "door_block", dir: 2, switch: SW_WOLF_DONE, list: look)])
  PACK.each_with_index { |_, i| ev[PACK_EV + i] = event(PACK_EV + i, "Pokémon de Wolf", 0, 0, [page(through: true)]) }   # (solo en su muerte)
  ev[MATE_EV] = event(MATE_EV, "Inteleon de Wolf", wx + 1, wy, [page, page(graphic: "Followers/INTELEON", dir: 2, switch: SW_HUNT), page(switch: SW_WOLF_DONE)])   # (con ella,
                                                                   #   a su derecha: wolf_campo.rb SIDE)
  entry = cmds {                                                   # (a los pocos pasos por el campo: MGWolfHunt.step)
    script "MGWolfHunt.first_shot($game_player)"                   # (lo que ve Wolf por su mira, de cerca: el disparo, cae y se levanta)
    wait 20                                                         # (y, sin moverse de ahi, la llamada)
    script 'MGCodec.call(:otacon, "141.12")'
    say "Otacon: ¡¡Snake!! ¿¡Estás bien!?"
    say "Snake: ¡Otacon! ¿Había otros prototipos de camuflaje?"
    say "Otacon: No. Sólo había cinco."
    say "Snake: Entonces... esto no es camuflaje óptico..."
    say "Otacon: ¿De qué me estás hablando?"
    say "Snake: Alguien me está apuntando... incluso en medio de la tormenta..."
    say "Otacon: ¡Es ella!"
    say "Snake: ¿Wolf? ¿Sniper Wolf?"
    say "Otacon: ¡Sí, es ella!... ¡Sin ninguna duda!"
    say "Snake: Otacon... hablas como si fueras feliz."
    say "Otacon: No, no lo soy."
    say "Snake: ¿Entonces qué pasa?"
    say "Otacon: Snake... ¡por favor, no la mates!"
    say "Snake: ¿¡Estás loco o qué!?"
    say "Otacon: Por favor. ¡Es una buena persona! Te darías cuenta si hablases con ella..."
    say "Snake: Escúchame, chico. Es una asesina despiadada."
    say "Wolf: Puedo verte perfectamente desde aquí. Te lo dije... nunca abandono la caza. Ahora eres mío."   # (su señal se mete en el codec)
    say "Otacon: ¡Wolf! ¡No, no puedes!"
    say "Wolf: ¡No te metas entre un lobo y su presa!"
    say "Snake: Eres muy buena si logras darme con esta tormenta."
    say "Wolf: ¿Lo ves? Las mujeres suelen ser mejores soldados."
    say "Otacon: ¡Wolf! ¡No lo hagas!"
    say "Wolf: Snake, estoy cerca. ¿Puedes verme cerca de ti?"
    say "Snake: Es un error que un francotirador diga dónde está."
    say "Wolf: ¿Bromeas? En fin, te enviaré una carta de amor, querido. ¿Sabes qué tipo de carta será? Una bala de mi rifle directamente a tu corazón."
    say "Otacon: ¡Por favor, Wolf! ¡Snake, no!"
    say "Wolf: ¡No te metas en esto!"
    say "Snake: Ahora te pagaré por lo de Meryl..."
    say "Wolf: Los hombres sois débiles. Nunca acabáis lo que empezáis..."
    script "MGCodec.close"
    switch SW_HUNT, true                                           # (la caza: la pagina siguiente)
  }
  # donde queda cada uno (el autor, 16-nov-2026): Wolf cae dos filas por debajo de donde la acorralo (con sitio libre debajo de su cabeza,
  # entre los pinos); Snake, debajo de ella, a la altura de su cabeza (sube una casilla para ponerle el pañuelo); la Poke Ball de su
  # Inteleon, lejos a la derecha, donde se para Otacon (de pie); el corre hasta ella y acaba de rodillas encima, por detras de ella;
  # despues se aparta, de espaldas, y al final se va corriendo con el camuflaje
  fall = [CPF["wolf"][2][0] + 1, CPF["wolf"][2][1] + 2]; fx, fy = fall      # (su cabeza, en la columna de su casilla)
  snake_at, ball_at, ota_from, ota_stop = [fx, fy + 2], [fx + 6, fy - 1], [fx + 9, fy - 1], [fx + 7, fy - 1]
  ota_out = [fx + 3, fy + 9]                                       # (al final, corriendo hacia abajo: fuera de la pantalla)
  kneel, away, mate_at = [fx, fy - 1], [fx + 3, fy - 1], [fx - 2, fy]
  howl = proc { |v| script "pbSEPlay('Cries/MIGHTYENA', #{v}, 62); pbWait(0.5); pbSEPlay('Cries/LYCANROC_1', #{v - 10}, 74); pbWait(0.7); pbSEPlay('Cries/MIGHTYENA', #{v - 20}, 55)" }
  wolf_death = cmds {                                              # su muerte, como en MGS1 (cd1_demo.txt), resumida sin suavizar
    script "pbBGMFade(2.0); $game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 12)"; wait 14   # (cae boca arriba en la nieve; Snake, a
    script "MGScene.show(#{WOLF_EV}, 'sniper_wolf_tirada', #{fx}, #{fy}, 2); MGScene.hide(#{MATE_EV}); p = $game_player; p.moveto(#{snake_at.join(', ')}); p.turn_up"
    script "MGScene.show(#{BALL_EV}, 'Object ball', #{ball_at.join(', ')}, 2)"   #   sus pies; la Poke Ball de su Inteleon, lejos de ella)
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 12)"; wait 50
    say "Wolf: Yo... he esperado este momento... Soy asesina. Esperar es lo mío... Sin mover un músculo..."
    say "Wolf: Estoy herida. No puedes salvarme... Te pido... que acabes conmigo."
    say "Wolf: Soy kurda. Siempre he soñado con la paz de un sitio como este..."
    say "Snake: Entonces, por eso te llaman Wolf..."
    say "Wolf: Nací en medio de la guerra. Y crecí entre combates. Disparos, sirenas y aullidos... fueron mi infancia..."
    say "Wolf: Perseguidos como perros día tras día, sacados de los andrajosos cobijos... Esa fue mi vida."
    say "Wolf: Cada mañana me despertaba... y hallaba a varios de mis amigos y familiares muertos a mi lado."
    say "Wolf: Miraba el sol de la mañana y rezaba para llegar al final del día. Los gobiernos del mundo ignoraban totalmente nuestra miseria."
    say "Wolf: Y entonces... apareció él. Mi héroe... Saladino... que me sacó de todo eso..."
    say "Snake: ¿Saladino? ¿O sea, Big Boss?"
    say "Wolf: Me hice asesina... Oculta, lo veía todo a través de la mira telescópica. Ahora puedo ver la guerra, no desde dentro, sino por fuera, como observadora..."
    say "Wolf: Observé la brutalidad, la estupidez humana, en la mira telescópica de mi rifle. Me uní a este grupo para poder vengarme del mundo."
    say "Wolf: Pero... me he avergonzado a mí y a mi gente. Ya no soy la loba que nací para ser... En nombre de la venganza, he vendido el cuerpo y el alma. Ahora... no soy más que una perra."
    say "Snake: Los lobos son Pokémon nobles. No son como los perros. En yupik, la palabra lobo es Kegluneq, y los aleutas los veneran como honorables primos."
    say "Snake: Al mercenario le llaman \"Houndour de la Guerra\". Es cierto, todos nos vendemos por un precio u otro. Pero tú eres distinta... Tú no eres una perra... eres una loba."
    say "Wolf: ¿Quién eres tú? ¿Eres Saladino?"
    say "Snake: Wolf... tú no mataste a Meryl."
    say "Wolf: Ella... nu... nunca fue mi objetivo real... Y no mato por deporte."
    say "Snake: Descansa. Morirás como la loba orgullosa que eres."
    say "Wolf: Ahora comprendo. No esperaba para matar gente... Esperaba que alguien me matase... Alguien como tú... Eres un héroe. Snake... hazme libre..."
    wait 30                                                         # Otacon llega de lejos, con el camuflaje optico, hasta la Poke Ball; se lo
    script "MGScene.show(#{OTA_EV}, 'otacon', #{ota_from.join(', ')}, 4); $game_map.events[#{OTA_EV}].opacity = 40"   #   quita y, con su "Te
    move OTA_EV, [[:speed, 4]] + Array.new(ota_from[0] - ota_stop[0], :left) + [[:speed, 3]]   #   quiero", la musica de Meryl
    move OTA_EV, [[:opacity, 120], [:wait, 4], [:opacity, 70], [:wait, 4], [:opacity, 190], [:wait, 4], [:opacity, 255]]
    script "MGTalkHop.hop(#{OTA_EV})"
    say "Otacon: ¿Por qué? ¿Por qué?... Te quiero..."
    script "pbBGMPlay('The Best is Yet to Come')"; wait 20
    say "Snake: ¿Qué pasa?"
    say "Wolf: Mis Poké Ball... tráemelas."                         # (en MGS1, su rifle; aqui, sus Poke Ball: Otacon las recoge de la nieve, va
    wait 12                                                         #   corriendo hasta ella y se las da, de rodillas encima de ella; ella saca a
    script "MGScene.hide(#{BALL_EV}); pbSEPlay('Battle ball shake')"; wait 16          #   su Inteleon, el francotirador: a su lado)
    script "e = $game_map.events[#{OTA_EV}]; e.through = true; MGDetour.walk(e, #{kneel.join(', ')}, 5); MGScene.show(#{OTA_EV}, 'otacon_rodillas', #{kneel.join(', ')}, 2)"; wait 30
    script "MGScene.send_out(#{MATE_EV}, 'Followers/INTELEON', #{mate_at.join(', ')}, 6); pbSEPlay('Cries/INTELEON', 60, 95)"; wait 30
    PACK.each_with_index { |g, i| script "MGScene.send_out(#{PACK_EV + i}, 'Followers/#{g}', #{fx - 2 + i}, #{fy - 2}, 2)"; wait 8 }   # (y los demas, en
    wait 20                                                         #   fila encima de ella, detras de Otacon, mirandola: el autor)
    say "Wolf: Forma parte de mí..."
    say "Wolf: Él no es un lobo... Lo saqué de una guerra, como Saladino me sacó a mí. Cuídalo, Snake..."   # (era un Sobble que no paraba de llorar)
    say "Wolf: Y toma... Rayo Hielo. Mi último disparo... úsalo bien."   # (su premio, de su mano, antes de que la libere)
    script "pbReceiveItem(:TM13)"
    say "Snake: ..."
    say "Wolf: Y mis lobos... tú siempre cuidaste de ellos. Ahora son tuyos..."   # (a Otacon, que daba de comer a sus lobos en MGS1: se los
    say "Otacon: ..."                                               #   deja a el; el autor)
    wait 20; instance_exec(80, &howl); wait 30                     # (los lobos, a lo lejos, a la vez)
    say "Wolf: Ya están todos aquí... ¡Okay, héroe! ¡Libérame!"
    script "MGScene.show(#{OTA_EV}, 'otacon', #{kneel.join(', ')}, 6)"; move OTA_EV, Array.new(away[0] - kneel[0], :right); wait 20   # (se aparta, de
                                                                   #   espaldas: no quiere mirar)
    say "Otacon: Adiós..."
    # la libera el primer Pokemon de Snake (en MGS1, su pistola; aqui no lleva): lo saca delante de el, sobre ella (a un lado, lo tapaba
    # un pino; el autor: aunque la tape); se vuelve a mirarle y, despues, a ella; en negro, fuera de plano, su grito y el golpe; despues,
    # los lobos (y el Pokemon, ya guardado)
    script "$game_player.turn_up; MGScene.send_out(#{MON_EV}, MGScene.follower($player.first_able_pokemon), #{fx}, #{fy}, 8)"; wait 30
    script "$game_map.events[#{MON_EV}].turn_down"; wait 30
    script "$game_map.events[#{MON_EV}].turn_up"; wait 30
    script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 24)"; wait 40
    script "$player.first_able_pokemon.play_cry"; wait 40
    se "Battle damage super", 100; wait 60
    script "MGScene.hide(#{MON_EV})"
    instance_exec(70, &howl); wait 60
    script "$bag.remove(:WOLFSCARF) if $bag.has?(:WOLFSCARF); $PokemonGlobal.mg_scarf = false; $game_map.events[#{OTA_EV}].turn_left"
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 24)"; wait 30
    PACK.each { |g| script "pbSEPlay('Cries/#{g}', 70, 64)"; wait 16 }   # (sus Pokemon la lloran; su Inteleon, a su lado, el ultimo)
    script "pbSEPlay('Cries/INTELEON', 80, 70)"; wait 45; script "pbSEPlay('Cries/INTELEON', 60, 62)"; wait 40
    say "Otacon: Snake, dijiste que el amor podía surgir en una guerra... Pero no podía salvarla."
    move -1, [:up]; wait 12                                         # (Snake sube una casilla y le cubre la cara con el pañuelo)
    script "MGScene.show(#{WOLF_EV}, 'sniper_wolf_panuelo', #{fx}, #{fy}, 2)"; wait 30
    say "Otacon: ¿Qué estás haciendo?"
    say "Snake: Se lo devuelvo a su dueña. Yo no necesito ningún pañuelo."
    say "Otacon: ¿Por qué?"
    say "Snake: Nunca he derramado una lágrima."
    say "Otacon: ..."
    script "$game_player.turn_right"; wait 10                    # (deja de mirarla: a Otacon, que esta arriba a la derecha)
    say "Snake: Iré hacia la base subterránea. No queda tiempo."
    say "Otacon: Lo sé."
    say "Snake: Ahora deberás protegerte tú mismo. No confíes en nadie."
    say "Otacon: Sí..."
    say "Snake: Si no detengo a Metal Gear, todo este lugar será intensamente bombardeado."
    say "Otacon: Sí..."
    say "Snake: Quizá ya no nos veamos."
    say "Otacon: Me mantendré en contacto por códec. Y te ayudaré."
    say "Snake: Si quieres puedes irte. Y empezar de nuevo... iniciar una nueva vida."
    move -1, [:right, :right, :right]                               # (se va, hacia la base)
    wait 10; script "$game_map.events[#{MATE_EV}].turn_right"; wait 20   # (el Inteleon le mira irse)
    script "$game_map.events[#{OTA_EV}].turn_down"; wait 6         # (Otacon, justo encima de el: se miran)
    say "Otacon: ¡Snake! ¿Por qué luchaba ella? ¿Y por qué lucho yo? ¿Y tú por qué luchas, Snake?"
    script "$game_player.turn_up"; wait 10
    say "Snake: Si al final salimos de esta, te lo contaré."
    say "Otacon: De acuerdo. Yo también buscaré."
    PACK.each_index { |i| script "MGScene.recall(#{PACK_EV + i})"; wait 6 }   # (Otacon se lleva a sus lobos, en sus Poke Ball, como ella le pidio)
    wait 20
    move OTA_EV, [[:opacity, 160], [:wait, 4], [:opacity, 90], [:wait, 4], [:opacity, OTA_CAMO]]   # (vuelve a ponerse el camuflaje, medio transparente
    script "pbBGMFade(4.0); e = $game_map.events[#{OTA_EV}]; e.through = true; MGDetour.run(e, #{ota_out.join(', ')}, 5, avoid: [[$game_player.x, $game_player.y], #{[snake_at[0] + 2, fy + 1]}, #{[fx, fy]}, #{[fx + 1, fy]}])"   #   como otras veces, y se va
    wait 44                                                         #   corriendo hacia abajo, hasta salir de la pantalla)
    # su Inteleon mira a Wolf una ultima vez y se va con Snake, como ella le pidio: entra en su equipo
    script "e = $game_map.events[#{MATE_EV}]; e.turn_right; pbWait(0.8); MGDetour.walk(e, #{snake_at[0] + 2}, #{fy + 1}); e.turn_right; $game_player.turn_left"
    script "MGScene.hide(#{OTA_EV})"                               # (Otacon, ya fuera)
    wait 20; script "pbSEPlay('Cries/INTELEON', 70, 90)"; wait 20
    script "pk = Pokemon.new(:INTELEON, 38); pk.ability = :SNIPER; pk.item = :GIGANTAITE; pk.forget_all_moves; %i[SNIPESHOT ICEBEAM UTURN SUCKERPUNCH].each { |m| pk.learn_move(m) }; pk.owner = Pokemon::Owner.new_foreign('Wolf', 1); pbAddPokemon(pk)"
    script "MGScene.recall(#{MATE_EV})"; wait 20                   #   (el de su combate: Francotirador y la Gigamaxita; ella, su entrenadora)
    script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 20)"; wait 30
    script "MGVial.boss_heal"                                       # (como Snake en MGS1, tras el jefe)
    switch SW_WOLF_DONE, true                                       # (Otacon ya no esta; Wolf, su cuerpo con el pañuelo, en la nieve)
    script "$game_map.autoplay"; wait 10
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 20)"
  }
  found = cmds {                                                   # golpeada (o sin mas arboles): huye o, acorralada, el combate (perdido:
    if_else("MGWolfHunt.cornered?", proc {                         #   GAME OVER y otra vez)
      # sin vida (el ultimo golpe): herida, no se rinde (en MGS1 solo se queja; sus frases del Pasillo, "he dejado mi marca en ti", y de la
      # llamada, "nunca acabais lo que empezais", vueltas contra el); sin mas arboles, deja de esconderse
      script "MGWolfHunt.pair.each(&:turn_toward_player)"; wait 10
      if_else("MGWolfHunt.wounded?", proc {
        say "Wolf: ¡Agh...! Ahora soy yo la que lleva tu marca... Pero una loba herida es más peligrosa, Snake. ¡Y mis lobos y yo sí acabamos lo que empezamos!"
      }, proc { say "Wolf: Se acabó el escondite, Snake. ¡Ahora te las verás con mis lobos!" })
      script "MGWolfHunt.face_off"; wait 30
      script 'setBattleRule("midbattleScript", { "AfterSendOut_foe" => "Puedo verte perfectamente desde aquí.", "AfterLastSendOut_foe" => "Te lo dije... nunca abandono la caza." })'
      if_else('TrainerBattle.start(:SNIPERWOLF, "Wolf")', proc { script "MGWolfHunt.finish"; self_switch "E", true }, proc { self_switch "A", false })
    }, proc { script "MGWolfHunt.flee" })
  }
  ev[HUNT_EV] = event(HUNT_EV, "Caza", 0, 0, [
    page(list: entry),
    page(trigger: 3, switch: SW_HUNT, list: cmds { script "MGWolfHunt.start"; self_switch "A", true }),
    page(switch: SW_HUNT, self_sw: "A", list: found),
    page(trigger: 3, switch: SW_HUNT, self_sw: "E", list: wolf_death),
    page(switch: SW_WOLF_DONE)])
end

# Las casetas por dentro (mapas 111-114; tools/blocks/casetas_blocks.py): lo que guardan en MGS1 (municion -> Super Ball y Ultra Ball, racion ->
# Hiperpocion, granada -> aturdidora), y la Caja de carton C en su maletin; la MT72 Alud, en la C. Se entra al felpudo y se sale pulsando
# abajo desde el, delante de su puerta
CASETA_IN = [4, 6]
CASETAS = {                                                       # (dentro, solo algunos: el resto, por el campo, campo_events; cada uno
  "a" => [111, [[10, 4, 2, ":GREATBALL", 2], [13, 8, 6, ":ULTRABALL", 1]]],     #   (los objetos, en un hueco del fondo o en una esquina, no en medio)   #   con su numero de evento de siempre: lo ya cogido sigue cogido)
  "b" => [112, [[11, 1, 6, ":HYPERPOTION", 1]]],
  "c" => [113, [[14, 4, 2, ":TM72", 1, :box], [15, 5, 2, ":LUCKYEGG", 1, :box], [13, 8, 2, ":ULTRABALL", 1]]],   # (las cajitas, en el sitio de las de municion)
  "d" => [114, [[10, 4, 2, ":CHAFFGRENADE", 1], [11, 1, 6, ":STUNGRENADE", 2]]],
  "e" => [134, [[10, 4, 2, ":HYPERPOTION", 1], [11, 5, 2, ":STUNGRENADE", 2], [12, 8, 6, ":PARALYZEHEAL", 1]]],   # (MGS1: racion, aturdidoras, Diazepam)
  "f" => [135, [[10, 4, 2, ":ABILITYPATCH", 1, :box], [11, 5, 2, ":ABILITYCAPSULE", 1, :box]]]   # (en MGS1, municion: aqui, en cajitas)
}
HUT_DOORS = { "e" => "base", "f" => "almacen" }                    # (las casetas que son edificios del norte: su puerta, la de CPF["doors"])
def hut_door(k) = CPF["huts"][k] || CPF["doors"][HUT_DOORS[k]]
def caseta_events(k)
  map, items = CASETAS[k]; dx, dy, = hut_door(k)
  ev = {}
  [[1, 4], [2, 5]].each { |id, x| ev[id] = event(id, "Salida", x, 7, [page(trigger: 1, list: cmds { door_exit CAMPO, dx, dy + 1, 2 })]) }
  items.each { |id, x, y, it, q, box| ev[id] = box ? small_chest(id, x, y, it, q) : item_ball(id, x, y, it, q) }
  (ev[20] = chest(20, 5, 2, map, ":CARDBOARDBOXC"); ev[21] = chest_side(21, 4, 2, map, 20)) if k == "b"   # (MGS1: la C.BOX C)
  ev
end
