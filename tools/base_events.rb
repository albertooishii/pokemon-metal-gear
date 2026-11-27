# Eventos del pasillo largo (mapa 125) y de la planta baja de la base subterranea de mantenimiento de REX (mapa 126; MGS1, cap. 22), de
# tools/blocks/base_blocks.py (boceto work/planos/base_plano.py). Los dos mapas, unidos sin carga (PBS/map_connections.txt, de tools/base.rb).
#   - El pasillo: abajo, la puerta 7 del Pasaje (su hueco): se sale pulsando abajo, delante de la puerta 7 del Pasaje.
#   - La base: el puente (2F de puentes.rb: Data/mg_bridges.rxdata, de tools/base.rb), los objetos del original (chaff, racion -> Hiperpocion,
#     municion -> Ultra Ball), salvajes que se ven en vez de su camara (el autor) y, al pie de la escalerilla al nivel medio, la llamada de
#     Otacon (MGS1, la primera de la base; los textos del juego, cd1_radio.txt, resumidos); la escalerilla sube al nivel medio.
#   - El nivel medio (127): el anillo de pasarelas alrededor de REX; la escalerilla del brazo baja a la planta baja; la segunda llamada de Otacon
#     al pie de la escalerilla de arriba a la derecha; la municion (Ultra Ball) en la mitad de la izquierda. Las de arriba suben al nivel
#     de arriba (128): su anillo, el paso por encima de REX (la tercera llamada de Otacon, la del Railgun) y el techo de la sala de control.
require_relative "pasaje_events"
BASE_PASILLO, BASE, BASE_MEDIO, BASE_ARRIBA, HANGAR_REX = 125, 126, 127, 128, 130
SW_BASE_CAMS_OFF = 252                                               # (las camaras del nivel de arriba, apagadas: sus tres soldados, vencidos)
SW_CTRL_SHUT = 253                                                   # (la puerta de la sala de control, cerrada: la escena de Liquid y Ocelot)
SW_CTRL_SCENE, SW_PAL_BACK = 254, 255                                # (la escena de la sala de control, vista; la llave PAL, recuperada del Raticate)
SW_PAL3 = 258                                                        # (la tercera terminal PAL, con su codigo: pal.rb, MGPal::SW_DONE)
SW_REX_ARRIVED = 260                                                 # (la plataforma de REX sube al hangar principal)
LIQUID_C, OCELOT_C = 29, 30                                          # (Liquid y Ocelot, en la sala de control)
# los soldados de la zona de la sala de control (el autor): S1 baja por la pasarela de la izquierda y recorre la de abajo hasta la escalera de
# la sala; S2, la de arriba a la izquierda; S3, la de junto a la cristalera grande. Las camaras los llaman (camaras.rb) y, con los tres
# vencidos, se apagan
UPPER_GUARDS = [[20, "India 2", [4, 4], 2, [:down] * 14 + [:right] * 6 + [:left] * 6 + [:up] * 14],
                [21, "Juliett 2", [6, 3], 6, [:right] * 10 + [:left] * 10],
                [22, "Kilo 2", [14, 15], 6, [:right] * 15 + [:left] * 15]]   # (por la pasarela de encima de la sala de control, por su medio)
BP = JSON.parse(File.read("work/blocks/base_points.json"))
SW_BASE_OTACON, SW_BASE_OTACON2, SW_BASE_OTACON3 = 239, 240, 241       # las llamadas de Otacon en la base (1.a, 2.a y la del Railgun), hechas

def base_pasillo_events
  ev = {}
  px, py = PSP["door"]
  BP["corridor"]["exit"].each_with_index do |(x, y), i|               # la salida, por abajo: al Pasaje, delante de su puerta 7 (la columna de al lado)
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { door_exit PASAJE, px + i, py + 1, 2 })])
  end
  ev
end

def base_events
  b = BP["base"]
  ev = {}
  # la llave PAL, en el foso (cayo de la sala de control, arriba): un Raticate de Alola se la lleva y corretea por el canal de la izquierda. Si se le
  # pilla y se le vence (o se le atrapa), suelta la llave; si Snake huye, sigue con ella (el autor: como la rata de MGS1)
  rx, ry = b["pal"]
  rat = cmds {
    script "pbSEPlay('Cries/RATICATE'); pbNoticePlayer(get_self)"
    say "¡El Raticate lleva la llave PAL entre los dientes!"
    script "$game_switches[#{SW_PAL_BACK}] = [1, 4].include?(WildBattle.start_core((pk = Pokemon.new(:RATICATE, 42); pk.form = 1; pk)))   # (start_core: el resultado, 1 ganado y 4 capturado; start solo dice si no se perdio)"
    if_else("$game_switches[#{SW_PAL_BACK}]", proc {
      script "pbReceiveItem(:PALKEY)"
      switch SW_CTRL_SHUT, false                                    # (arriba, la sala se queda abierta y sin Liquid ni Ocelot)
    }, proc { say "El Raticate se escabulle por el agua con la llave..." })
  }
  ev[30] = event(30, "Raticate", rx, ry, [page, page(graphic: "Followers/RATICATE_1", dir: 2, trigger: 2, switch: SW_CTRL_SCENE, list: rat, step_anime: true,
                                                     route: route([:down] * 5 + [[:wait, 20]] + [:up] * 8 + [[:wait, 30]] + [:down] * 3), speed: 4, freq: 5),
                                          page(switch: SW_PAL_BACK)])
  ev[31] = zone_call(31, "La llave, en el foso", "$game_switches[#{SW_CTRL_SCENE}] && !$game_switches[#{SW_PAL_BACK}] && $game_player.x <= 6", cmds {
    whisper "Snake", "Ahí está la llave... ¡Un Raticate se la lleva por el agua!"
    self_switch "A", true
  })
  ev[1] = item_ball(1, *b["chaff"], ":CHAFFGRENADE", 2)
  ev[2] = item_ball(2, *b["ration"], ":HYPERPOTION")
  b["ammo"].each_with_index { |(x, y), i| ev[3 + i] = item_ball(3 + i, x, y, ":ULTRABALL", 2) }
  ox, oy = b["otacon"]
  ev[10] = zone_call(10, "Llamada de Otacon", "!$game_switches[#{SW_BASE_OTACON}] && $game_player.y <= #{oy} && $game_player.x.between?(#{ox - 1}, #{ox + 2})", cmds {
    script 'MGCodec.call(:otacon, "141.12")'
    say "Otacon: Snake... soy yo."
    say "Snake: ¿Qué pasa? ¿Has dado con un buen escondite?"
    say "Otacon: Sí, gracias al camuflaje óptico. Por lo visto ya han terminado de preparar a Metal Gear: les he oído hablar."
    say "Snake: Estoy justo delante de él... pero es raro. Aquí no hay nadie: ni guardias ni patrullas. Demasiado tranquilo."
    say "Otacon: Quizá porque ya está todo listo. Dicen que ya han introducido los códigos PAL."
    say "Snake: ¿Y qué hago?"
    say "Otacon: Solo nos queda el sistema de anulación del que habló el presidente Baker."
    say "Snake: Pero solo tengo una de las tres llaves. Y, como dijo Ocelot, hay algún truco para usarlas."
    say "Otacon: Déjamelo a mí. Estoy en la sala de ordenadores, intentando entrar en los archivos privados de Baker."
    say "Snake: ¿No hace falta una contraseña?"
    say "Otacon: Claro. Pero hay maneras..."
    say "Snake: ¿Eres un pirata?"
    say "Otacon: Sí, todo un pirata informático. Aún no sé si podré entrar, pero lo intentaré."
    say "Snake: Confío en ti."
    script "MGCodec.close"
    switch SW_BASE_OTACON, true; self_switch "A", true
  })
  la = BP["medio"]["arrive"]
  b["ladder"].each_with_index do |(x, y), i|                         # la escalerilla del muro del fondo: sube al nivel medio, al final del brazo
    ev[11 + i] = event(11 + i, "Escalerilla", x, y - 1, [page(list: cmds { script "MGLadder.climb"; transfer BASE_MEDIO, *la, 8 })])
  end
  ev
end

def base_medio_events
  m = BP["medio"]
  lx, ly = BP["base"]["ladder"][0]
  ev = {}
  m["down"].each_with_index do |(x, y), i|                           # la escalerilla del brazo: baja a la planta baja, al pie de la del muro
    ev[1 + i] = event(1 + i, "Escalerilla", x, y, [page(list: cmds { script "$game_temp.mg_ladder = true"; transfer BASE, lx + i, ly, 8 })])
  end
  ev[3] = item_ball(3, *m["ammo"], ":ULTRABALL", 2)
  up = BP["arriba"]
  m["up"].each_with_index do |(x, y), i|                             # las de arriba: al nivel de arriba, al pie de la suya (la izquierda o la derecha)
    side = x < 20 ? "l" : "r"; ax, ay = up["arrive"][side]
    ev[20 + i] = event(20 + i, "Escalerilla", x, y, [page(list: cmds { script "MGLadder.climb"; transfer BASE_ARRIBA, ax, ay, 8 })])
  end
  ox, oy = m["otacon"]
  ev[10] = zone_call(10, "Llamada de Otacon", "!$game_switches[#{SW_BASE_OTACON2}] && $game_player.y == #{oy} && $game_player.x.between?(#{ox - 1}, #{ox})", cmds {
    script 'MGCodec.call(:otacon, "141.12")'                          # (MGS1: la segunda de la base, al subir; cd1_radio.txt, resumida)
    say "Otacon: Snake... soy yo otra vez."
    say "Snake: ¿Cómo va eso?"
    say "Otacon: Tirando. Acabo de pasar el tercer nivel de seguridad. Baker era un tipo muy cuidadoso."
    say "Snake: ¿Crees que entrarás pronto?"
    say "Otacon: Para mí no hay sistema impenetrable."
    say "Snake: Bien. Sigue intentándolo."
    script "MGCodec.close"
    switch SW_BASE_OTACON2, true; self_switch "A", true
  })
  ev
end

def base_arriba_events
  u = BP["arriba"]
  med = BP["medio"]["up"]
  ev = {}
  { "l" => med[0..0], "r" => med[1..1] }.each_with_index do |(side, to), k|   # las escalerillas: bajan al nivel medio, al pie de la suya
    u["down"][side].each_with_index do |(x, y), i|
      tx, ty = to[i]
      ev[1 + k * 2 + i] = event(1 + k * 2 + i, "Escalerilla", x, y, [page(list: cmds { script "$game_temp.mg_ladder = true"; transfer BASE_MEDIO, tx, ty + 1, 8 })])
    end
  end
  ev[5] = item_ball(5, *u["ration"], ":HYPERPOTION")
  ev[6] = item_ball(6, *u["ammo"], ":ULTRABALL", 2)
  ev[7] = item_ball(7, *u["chaff"], ":CHAFFGRENADE", 2)
  cx, cy = u["cross"]
  ev[10] = zone_call(10, "Llamada de Otacon", "!$game_switches[#{SW_BASE_OTACON3}] && $game_player.y.between?(#{cy}, #{cy + 1}) && $game_player.x.between?(#{cx - 1}, #{cx + 2})", cmds {
    script 'MGCodec.call(:otacon, "141.12")'                          # (MGS1: encima de REX; el guion, resumido)
    say "Otacon: ¡Snake, lo conseguí! He entrado en el archivo confidencial de Metal Gear."
    say "Snake: ¿Y el sistema de anulación PAL del que habló Baker?"
    say "Otacon: Aún no lo he encontrado. Pero he descubierto algo más: el secreto de la nueva arma nuclear."
    say "Otacon: La cabeza nuclear se dispara con el Railgun, como un proyectil. No usa combustible, así que no cuenta como misil: se salta todos los tratados internacionales."
    say "Snake: ¡Qué cabrones!"
    say "Otacon: Y eso no es lo peor. ¡Es un arma invisible! Un misil se detecta por su propulsión desde los satélites, pero el Railgun no quema combustible: ningún radar puede verla."
    say "Otacon: Imposible de interceptar, y con una cabeza penetrante pensada para destrozar bases subterráneas blindadas."
    say "Snake: Es el arma definitiva. Y, de paso, se salta las inspecciones y la reducción de armas nucleares. Coronel, ¿es cierto? ¿Está escuchando?"
    say "Campbell: Sí, escucho..."
    say "Snake: Si esto sale a la luz, puede retrasar la firma del START III y provocar un grave incidente internacional. ¿Lo sabía, Coronel?"
    say "Campbell: Lo siento..."
    say "Snake: Usted ha cambiado, Coronel."
    say "Campbell: No voy a buscar excusas."
    say "Otacon: Snake, escúchame: esa arma nunca se ha probado de verdad, solo en simulaciones. Para eso era este ejercicio: necesitaban datos reales."
    say "Snake: El presidente me dio un disco óptico con los datos de la prueba... pero Ocelot me lo quitó."
    say "Campbell: Mierda..."
    say "Otacon: Los terroristas han cambiado la cabeza nuclear de prueba por una de verdad. En cuanto metan los códigos detonadores, podrán lanzarla."
    say "Snake: ¿Y la anulación de los códigos?"
    say "Otacon: Aún no la tengo. Debe de estar en otro archivo: estoy repasando todos los archivos personales de Baker."
    say "Snake: Contamos contigo."
    script "MGCodec.close"
    switch SW_BASE_OTACON3, true; self_switch "A", true
  })
  # la sala de control: sus soldados, sus camaras (una fuera, en la pata del andamiaje de la izquierda, mirando a su pasarela, y otra dentro,
  # en la cristalera de arriba), que se
  # apagan con los tres soldados vencidos, y la racion de dentro (las terminales PAL y la escena de Liquid y Ocelot, despues)
  c = u["ctrl"]
  UPPER_GUARDS.each { |id, name, (x, y), dir, patrol| ev[id] = guard(id, x, y, name, dir, patrol) }
  ev[23] = camera(23, *c["cam_out"], 5, off_switch: SW_BASE_CAMS_OFF, offset: [16, 0])   # (centrada en su pata, de dos columnas)
  ev[25] = camera(25, *c["cam_in"], 6, off_switch: SW_BASE_CAMS_OFF)
  down = UPPER_GUARDS.map { |id, *| "$game_self_switches[[#{BASE_ARRIBA}, #{id}, 'A']]" }.join(" && ")
  ev[26] = event(26, "Camaras de la sala", 0, 0, [page(trigger: 4, list: cmds { if_script(down) { switch SW_BASE_CAMS_OFF, true } }),
                                                 page(switch: SW_BASE_CAMS_OFF)])
  ev[27] = item_ball(27, *c["ration"], ":HYPERPOTION")
  # la puerta de la sala: la corredera de las salidas laterales (door_side_l, la de la puerta 6 del B1), en la casilla de abajo del hueco:
  # abierta (metida en la pared) y, cerrada, la que pone la escena
  dx, dy = c["door"][1]
  ev[28] = event(28, "Puerta", dx, dy, [page(graphic: "door_side_l", dir: 8, through: true),
                                        page(graphic: "door_side_l", dir: 2, switch: SW_CTRL_SHUT, list: cmds { se "MGS doorbuzz"; whisper "Snake", "Cerrada..." })])
  ux, uy = c["door"][0]                                                # (y la casilla de arriba del hueco: cerrada, tampoco se pasa)
  ev[38] = event(38, "Puerta", ux, uy, [page, page(graphic: "door_block", dir: 2, switch: SW_CTRL_SHUT, list: cmds { se "MGS doorbuzz"; whisper "Snake", "Cerrada..." })])
  # Liquid y Ocelot, en la sala, junto a las terminales PAL (hasta que Snake recupera la llave: entonces ya no estan, MGS1)
  (p1x, p1y), (p2x, _), (p3x, _) = c["pal_use"]
  ev[LIQUID_C] = event(LIQUID_C, "Liquid", p3x - 1, p1y + 1, [page(graphic: "liquid", dir: 8), page(graphic: "liquid", dir: 4, switch: SW_CTRL_SCENE), page(switch: SW_PAL_BACK)])
  ev[OCELOT_C] = event(OCELOT_C, "Ocelot", p1x, p1y + 1, [page(graphic: "ocelot_sin_mano", dir: 6), page(switch: SW_PAL_BACK)])
  # las tres terminales PAL, en la mesa (de pie delante, mirando arriba): la llave, en orden y con su forma (pal.rb)
  c["pal_use"].each_with_index { |(x, y), i| ev[32 + i] = event(32 + i, "Terminal", x, y - 1, [page(list: cmds { script "MGPal.terminal(#{i})" })]) }
  # MGS1, cap. 23-24 (el guion en castellano, resumido): tras la tercera, Miller llama y resulta ser Liquid (su cara pasa a la de Liquid
  # entre interferencias: MGCodec.morph). Suena la alarma, la camara va a la puerta, que se cierra, y la sala se llena de gas; Snake queda
  # libre, encerrado (MGCtrlGas, pal.rb: el aire, las volutas, el tono): llama a Otacon (pausa.rb) y al rato Otacon entra en el sistema de
  # seguridad y abre (el interruptor B, que pone MGCtrlGas). Despues, Liquid en la cabeza de REX
  dx, dy = c["door"][0]
  ev[35] = event(35, "Sala de control: Miller", 0, 0, [page, page(trigger: 3, switch: SW_PAL3, list: cmds {
    wait 20
    script 'MGCodec.call(:miller, "141.80")'
    say "Miller: Gracias, Snake. El código detonador ya está completo. Ya nada puede detener a Metal Gear."
    say "Snake: Máster, ¿qué está pasando?"
    say "Miller: Que ha encontrado la llave y ha activado la cabeza nuclear por nosotros. Siento haberle liado con lo de la aleación maleable de memoria."
    say "Snake: ¿De qué demonios habla?"
    say "Miller: El Jefe DARPA no soltó su código: ni Mantis pudo leerle la mente, y Ocelot se lo cargó en el interrogatorio. Sin la amenaza nuclear, la Casa Blanca nunca cedería."
    say "Miller: Así que pensé que usted nos sería útil. Decoy Octopus se hizo pasar por el Jefe DARPA para sacarle información... pero no sobrevivió. Gracias a FoxDie."
    say "Snake: ¿Lo planeó todo desde el principio? ¡Para que yo metiese el código!"
    say "Miller: ¿No pensaría que había llegado tan lejos usted solo?"
    say "Snake: ¿Quién demonios es usted?"
    say "Miller: Cuando el mundo vea de lo que es capaz esta arma, la Casa Blanca me dará la vacuna de FoxDie. Su as en la manga ya no sirve de nada."
    say "Miller: El plan del Pentágono para usarle funcionó... en la sala de torturas. Usted es el único que no sabe nada, Snake. Pobre imbécil."
    say "Snake: ¡¿Pero quién es usted?!"
    say "Miller: Se lo contaré todo si viene a donde estoy. Estoy muy cerca de usted."
    say "Campbell: ¡Snake, ese no es Máster Miller!"
    say "Miller: Campbell... llega usted tarde."
    say "Campbell: Han encontrado el cadáver de Máster en su casa: llevaba muerto al menos tres días. Me cortaron el enlace con él... y Mei Ling dice que la señal sale de dentro de la base."
    say "Snake: Entonces, ¿quién es?"
    say "Campbell: Snake, ha estado hablando con..."
    script "MGCodec.morph(:liquid, from: :miller)"                   # (vuelve la cara de Miller y pasa a la de Liquid, entre interferencias)
    say "Liquid: ...migo, querido hermano."
    say "Snake: Liquid..."
    say "Liquid: Nos has sido muy útil. ¡Ahora puedes morir!"
    script "MGCodec.close"
    script "pbBGSPlay('MGS sirena'); pbSEPlay('MGS alert'); MGCam.look(#{dx}, #{dy}, 0.8)"; wait 10   # (la alarma; la camara, a la puerta)
    se "Door exit"; move 28, CLOSE_LEAF; switch SW_CTRL_SHUT, true; wait 10
    script "pbSEPlay('Anim/PRSFX- Poison Gas', 80); MGPal.gas(MGCtrlGas::VENTS, 2.5, 1.0, 1.0); MGPal.gas_off; MGGasB2.update"   # (se llena de gas)
    script "MGGas.poison!(_INTL('El gas se ha colado en las Poké Balls.')) unless MGO2.mask?"
    script "MGCam.back(0.8)"
    self_switch "A", true
  }), page(self_sw: "A"),
  page(self_sw: "B", trigger: 3, list: cmds {                       # (Otacon abre: MGCtrlGas)
    script 'MGCodec.call(:otacon, "141.12")'
    say "Otacon: ¡Ya estoy dentro del sistema de seguridad! ¡Snake, voy a abrir la puerta!"
    script "MGCodec.close"
    se "Door exit"; move 28, OPEN_LEAF; switch SW_CTRL_SHUT, false
    script "pbBGSFade(1.0); MGGasB2.update"; wait 20
    self_switch "C", true
  }), page(self_sw: "C")])
  # MGS1, cap. 24 (el guion en castellano, resumido): tras el gas, Liquid (ya sin la gabardina: liquid_sin, hasta el final) espera de pie en
  # la cabeza de REX, en la columna de Snake; Snake, al subir por la pasarela de delante de la sala de control, va hasta su borde y lanza su Pokemon sobre
  # REX. Hablan de lejos (Miller, el Pentagono y FoxDie, Naomi, los gemelos; y Mewtwo, la copia de Mew hecha para superarlo); Liquid se mete en la
  # cabina y REX despierta: Snake recoge a su Pokemon, REX sube con su plataforma (rompiendo las L) y Snake salta a ella, al hangar (mapa 130: alli, la subida, MGRex.rise)
  gas_done = "$game_self_switches[[#{BASE_ARRIBA}, 35, 'C']]"
  ev[36] = event(36, "Liquid", cx + 1, cy, [page, page(graphic: "liquid_sin", dir: 2, switch: SW_PAL3, through: true), page(switch: SW_REX_ARRIVED)])
  ev[39] = event(39, "Pokémon", 0, 0, [page(through: true)])          # (el de Snake, en la escena)
  ev[40] = event(40, "Mewtwo", 0, 0, [page(through: true)])           # (el de Liquid, en la escena)
  # desde donde se le ve (el autor): de frente, al subir por la pasarela de delante de la sala (Snake se pone en la columna de Liquid y sube
  # recto hasta el borde), o de lado, al entrar por la izquierda o la derecha al paso sobre la cabeza de REX
  # (Snake se para en su entrada). En cada sitio, donde cae su Pokemon, donde saca Liquid a Mewtwo, la camara y el salto final
  tip_y = 11                                                         # (el borde de la pasarela de delante de la sala: base_blocks.py)
  spots = {
    37 => { zone: "$game_player.x.between?(21, 22) && $game_player.y.between?(13, 14)",
            go: "MGCargo.walk_to(#{cx + 1}, $game_player.y); MGCargo.walk_to(#{cx + 1}, #{tip_y}); $game_player.turn_up",   # (a su columna y recto arriba)
            cam: "#{cx + 1}, #{(tip_y + cy) / 2.0}", mon: "#{cx + 1}, #{tip_y - 2}, 8", mew: "#{cx + 1}, #{cy + 1}, 2",
            rcam: "#{cx + 1}, 6", jump: [0, -2] },
    41 => { zone: "$game_player.x.between?(16, 17) && $game_player.y.between?(5, 7)",
            go: "MGCargo.walk_to(16, #{cy}); $game_player.turn_right; $game_map.events[36].turn_left",
            cam: "19, #{cy}", mon: "18, #{cy}, 6", mew: "#{cx - 1}, #{cy}, 4",
            back: "MGCargo.walk_to(16, 4); MGCargo.walk_to(10, 4); $game_player.turn_right", rcam: "16, 6", jump: [2, 4] },
    42 => { zone: "$game_player.x.between?(26, 27) && $game_player.y.between?(5, 7)",
            go: "MGCargo.walk_to(27, #{cy}); $game_player.turn_left; $game_map.events[36].turn_right",
            cam: "24.5, #{cy}", mon: "25, #{cy}, 4", mew: "#{cx + 2}, #{cy}, 6",
            back: "MGCargo.walk_to(27, 4); MGCargo.walk_to(33, 4); $game_player.turn_left", rcam: "28, 6", jump: [-2, 4] } }
  rise = BP["arriba"]["rise"]                                       # (la subida: de base_blocks.py)
  spots.each do |id, at|
  ev[id] = zone_call(id, "Liquid sobre REX", "#{gas_done} && !$game_switches[#{SW_REX_ARRIVED}] && #{at[:zone]}", cmds {
    script at[:go]; wait 10
    script "MGCam.look(#{at[:cam]}, 1.2)"                           # (la camara, entre los dos: hablan de lejos)
    say "Snake: ¡¡Liquid!!"
    say "Liquid: Hermano... ¿echas de menos mis gafas de sol?"
    script "pk = $player.party.find(&:able?); MGScene.send_out(39, MGScene.follower(pk), #{at[:mon]}) if pk"; wait 10   # (sobre REX)
    say "Liquid: ¿Le lanzas un Pokémon a tu propio hermano?"
    say "Snake: ¿Por qué te hiciste pasar por Máster?"
    say "Liquid: Para manejarte a mi antojo. Y no lo he hecho peor que los del Pentágono: obedeces sin preguntar. Ya no eres un guerrero, Snake: eres un peón."
    say "Liquid: Parar el lanzamiento, rescatar a los rehenes... todo era una tapadera. Al Pentágono le bastaba con que te acercases a nosotros: así cayeron el presidente de ArmsTech y Decoy Octopus."
    say "Snake: ¿Quieres decir que...?"
    say "Liquid: Te mandaron aquí para matarnos y recuperar Metal Gear intacto, con los cuerpos de los Soldados Genoma. Tú eres el que lleva FoxDie."
    say "Snake: ¡FoxDie! ¿Naomi trabajaba para el Pentágono?"
    say "Liquid: Eso creían ellos. Pero nuestro espía en el Pentágono dice que alteró el programa de FoxDie antes de la misión... y nadie sabe cómo ni por qué."
    say "Snake: Por eso la han arrestado: para averiguarlo."
    say "Liquid: Seguro. No sabía que la movía una venganza tan mezquina. Da igual: he añadido la vacuna a mis exigencias a la Casa Blanca."
    say "Snake: ¿Hay vacuna?"
    say "Liquid: Tiene que haberla, pero solo ella lo sabe. Aunque quizá ni haga falta: al presidente y a Octopus los mató FoxDie... pero Ocelot, tú y yo seguimos vivos."
    say "Snake: ¿Un fallo del programa?"
    say "Liquid: Puede. Pero si a ti no te ha matado, a mí tampoco me preocupa: tenemos los mismos genes."
    say "Snake: Es verdad... somos..."
    say "Liquid: Gemelos, unidos por unos genes malditos: Les Enfants Terribles. A ti te dieron los dominantes del viejo; a mí, los recesivos. Yo solo existo para que tú fueras el mejor."
    say "Snake: El favorito, ¿eh?"
    say "Liquid: ¡Exacto! Y yo, lo que sobró. ¿Sabes lo que es saberte un desecho desde el día en que naces?"
    script "MGScene.send_out(40, 'Followers/MEWTWO', #{at[:mew]}); Pokemon.play_cry(:MEWTWO)"; wait 20   # (lo saca: delante de el, en la
    say "Liquid: Como este Mewtwo: una copia de Mew hecha para superarlo. Igual que yo superaré a nuestro padre."                       #   cabeza de REX)
    say "Snake: ..."
    say "Liquid: Pero nuestro padre me eligió a mí."
    say "Snake: Por eso estás obsesionado con Big Boss... Una forma retorcida de amor."
    say "Liquid: ¿Amor? ¡Es odio! Siempre me dijo que yo era inferior. ¡Y tú me robaste la venganza al matarlo con tus propias manos! Acabaré lo que él empezó: lo superaré... ¡y lo destruiré!"
    say "Snake: Eres igual que Naomi."
    say "Liquid: Pero no como tú. Yo estoy orgulloso del destino que llevan mis genes."
    script "MGScene.recall(40)"; wait 10                              # (lo guarda y salta a la cabina de REX)
    move 36, [[:jump, 0, -1]]; wait 14
    script "MGScene.hide(36); pbSEPlay('Door exit')"; wait 20
    script "pbSEPlay('MGS alert'); pbSEPlay('Elevator moving'); $game_screen.start_flash(Color.new(255, 80, 60, 120), 10); $game_screen.start_shake(4, 14, 9999); MGRumble.pulse(2500, 0.8)"   # (REX despierta)
    say "Snake: ¡Mierda!"
    say "Liquid: ¡Snake! Tu sangre será la primera que derrame esta arma. Considéralo un regalo de tu hermano. ¡Prueba el poder que nos llevará al siglo XXI!"
    script "MGScene.recall(39)"; wait 10                              # (REX empieza a subir: Snake guarda a su Pokemon y, si esta en una L,
    script at[:back] if at[:back]                                    #   retrocede a lo que quedara de ella)
    script "MGCam.look(#{at[:rcam]}, 0.8)"; wait 4
    script "MGRex.rise_base(#{SW_REX_ARRIVED}, #{rise["plat"]}, #{rise["shift"]}, #{rise["arms"]})"   # (sube entero con su plataforma y rompe las L)
    move -1, [:through_on, [:jump, *at[:jump]]]; wait 24            # (Snake salta a la plataforma, ya a ras)
    script "$game_screen.start_tone_change(Tone.new(255, 255, 255, 0), 16)"; wait 20   # (a blanco: el autor)
    script "MGRex.rise_base_done"
    move -1, [:through_off]
    switch SW_REX_ARRIVED, true
    transfer HANGAR_REX, 16, 18, 8, fade: false                      # (en blanco: alli, la subida)
  })
  end
  # MGS1, caps. 22-23 (el guion en castellano y las llamadas de cd1_radio.txt, resumidos): en el rellano de la puerta, Snake se pone de
  # espaldas al cristal, bajo la puerta, y escucha a Liquid y Ocelot (la camara, dentro de la sala): el blanco nuevo, el FoxDie, Gurlukovich y
  # Outer Heaven; Otacon le explica la llave; Ocelot le ve y dispara: la llave cae al foso de la planta baja (alli se la lleva un Raticate). La
  # puerta se cierra, Liquid se rie de el tras el cristal y salta la alarma: vienen los soldados de la zona
  lx, ly = c["landing"]
  sx, sy = c["listen"]
  room = "MGCam.look(#{(p1x + p3x - 1) / 2}, #{p1y + 1})"                    # (la camara, entre Ocelot y Liquid)
  ev[31] = zone_call(31, "Sala de control: Liquid y Ocelot", "!$game_switches[#{SW_CTRL_SCENE}] && $game_player.x.between?(#{lx - 1}, #{lx}) && $game_player.y.between?(#{ly}, #{ly + 1})", cmds {
    script "MGCargo.walk_to(#{sx}, #{sy}); $game_player.turn_left"; wait 10   # (de espaldas al cristal, escuchando)
    script room; wait 20
    say "Ocelot: Listo. He metido los códigos PAL y he quitado el seguro. Ya podemos lanzarla."
    say "Hombre: Washington sigue sin responder. Habrá que demostrarles que esto va en serio."
    say "Ocelot: ¿La dirijo hacia Chernoton, en Rusia?"
    say "Hombre: No, hay cambios. El nuevo objetivo es Lop Nor, en China."
    say "Ocelot: ¿Y eso por qué?"
    say "Hombre: Ni a ti ni a Gurlukovich os gustaría que una cabeza nuclear cayera en vuestra patria, ¿verdad?"
    script "$game_map.events[#{LIQUID_C}].turn_left"; wait 20
    whisper "Snake", "Es Liquid..."
    say "Ocelot: Pero allí no hay nada."
    say "Liquid: Te equivocas. Es un campo de pruebas nucleares."
    say "Liquid: Si arrasamos una gran ciudad, se acabó el juego. Una explosión en un campo de pruebas se le puede ocultar al público, y Washington temerá la represalia de China."
    say "Ocelot: Y los dos gobiernos tendrán que hablar en secreto..."
    say "Liquid: Eso es. El presidente tendrá que confesarles a los chinos que existe un arma nueva que rompe el equilibrio nuclear. Imagina cómo quedarán su país... y él."
    say "Ocelot: Y con el tratado de prohibición de pruebas, China e India... Ya veo."
    say "Liquid: Cuando el resto del mundo sepa de esta arma, todos querrán tratar con nosotros. Venderemos su propio sistema al mejor postor. El presidente cederá a nuestras exigencias."
    say "Ocelot: El ADN de Big Boss y mil millones de dólares..."
    say "Liquid: Con ese dinero curaremos a los Soldados Genoma. Y que se añada a las exigencias la vacuna del FoxDie."
    say "Ocelot: FoxDie... Mató a Octopus y al presidente de ArmsTech. Ataca primero a los viejos. A Mantis quizá le salvó su máscara."
    say "Liquid: Wolf tampoco se contagió. Puede que por los tranquilizantes que siempre tomaba."
    say "Ocelot: ¿Será cosa de la adrenalina? ¿O es que ese virus todavía es experimental...?"
    say "Liquid: Por cierto, ¿sabes algo de tu buen amigo, el coronel Gurlukovich, de los Spetsnaz?"
    say "Ocelot: Sigue dudando de Metal Gear. Dice que hablaremos cuando la prueba de lanzamiento salga bien."
    say "Liquid: Es un hombre prudente."
    say "Ocelot: No se preocupe. Desea tanto a Metal Gear que lo hará. Si Rusia quiere volver a ser una superpotencia, necesita un arma nuclear que no se pueda interceptar."
    say "Liquid: ¿Su ejército está hecho trizas y pretende recuperar el poder con armas nucleares? Ese Gurlukovich no es un soldado... es un político."
    say "Ocelot: Pero nos consiguió el Hind y casi todo el armamento pesado."
    say "Liquid: Y tiene a más de mil hombres a su mando. Juntos podríamos resistir aquí. Desde que murió Mantis, el lavado de cerebro de los Genoma falla, y la moral de los hombres me preocupa. Una alianza con los rusos la levantará."
    say "Ocelot: ¿Qué está diciendo?"
    say "Liquid: Que nos quedamos. Nos atrincheraremos aquí. Va a ser una guerra larga."
    say "Ocelot: Aún podemos escapar."
    say "Liquid: Tenemos el arma más poderosa que ha existido: lanza una cabeza nuclear a cualquier lugar del planeta, invisible al radar e imposible de interceptar. Y esta base está llena de cabezas nucleares."
    say "Liquid: En cuanto tengamos el ADN y el dinero, el mundo será nuestro."
    say "Ocelot: ¿Quiere enfrentarse al mundo entero?"
    say "Liquid: ¿Y qué hay de malo? Una guerra contra el mundo."
    say "Ocelot: Pero, Jefe, ¿y la promesa al coronel Gurlukovich?"
    say "Liquid: El renacer de la Madre Rusia no me interesa."
    say "Ocelot: ¿No pensará revivir el sueño de Big Boss?"
    say "Liquid: Desde hoy, este lugar se llamará... Outer Heaven."
    say "Ocelot: Jefe, ¿no le preocupa que anulen el PAL? Si se vuelve a marcar el código, quedará desactivado."
    say "Liquid: No hay de qué preocuparse. El Jefe DARPA y el presidente de ArmsTech ya están muertos."
    say "Ocelot: ¿Y Snake? ¿Sabrá cómo funciona la anulación?"
    say "Liquid: Tú lo interrogaste. ¿No lo sabes?"
    say "Ocelot: No llevaba ninguna llave encima."
    say "Liquid: Entonces nadie puede detener a Metal Gear."
    say "Ocelot: Por cierto, ¿qué hacemos con la mujer? ¿La mato?"
    say "Liquid: Déjala vivir. Es la sobrina de Campbell, y a Snake le gusta... Nos servirá de as en la manga."
    script "MGCam.back"; wait 10
    whisper "Snake", "Meryl... está viva."
    script 'MGCodec.call(:otacon, "141.12")'
    say "Otacon: ¡Snake, tengo los ficheros secretos de Baker!"
    say "Snake: Han terminado de introducir los códigos PAL. ¿Cómo los desactivo?"
    say "Otacon: Con el sistema de anulación del que habló Baker: si insertas las llaves con la cabeza nuclear activada, la desactivas. Pero las llaves solo sirven una vez."
    say "Snake: ¡Pero hacen falta tres llaves! ¡Y yo solo tengo una!"
    say "Otacon: Ese es el truco: ya tienes las tres. La llave es de una aleación maleable de memoria: cambia de forma con la temperatura."
    say "Snake: O sea, que esta llave son tres llaves en una... Buen truco."
    # Snake mira las tres terminales con los prismaticos, de cerca (como al llegar al Helipuerto), mientras Otacon se las explica
    pal = c["pal"]
    script "$game_player.turn_right; MGCodec.hide; MGBinoculars.show_view(#{pal[1][0]}, #{pal[1][1]}, 4); MGBinoculars.zoom"
    say "Otacon: ¿Ves las tres terminales portátiles en el centro de la sala? La llave se mete en las tres, de izquierda a derecha."
    say "Otacon: En la primera, la de la pantalla amarilla, la llave a temperatura ambiente."
    say "Otacon: En la segunda, la azul, fría."
    say "Otacon: Y en la tercera, la roja, caliente."
    script "MGBinoculars.hide_view; MGCodec.show"
    say "Otacon: Cada terminal lee la llave una sola vez. Ten cuidado, Snake: el mundo depende de esa llave."
    script "MGCodec.close"
    script room; wait 10
    script "e = $game_map.events[#{OCELOT_C}]; e.turn_left; MGScene.alert(#{OCELOT_C})"; wait 20
    say "Ocelot: ¿¡Quién anda ahí!?"
    script "MGCam.back(0.4)"; wait 10
    script "pbSEPlay('MGS disparo'); $game_screen.start_flash(Color.new(255, 255, 255, 200), 8); $game_screen.start_shake(4, 18, 12); $bag.remove(:PALKEY); $PokemonGlobal.mg_pal = false"
    script "MGPalDrop.fall_away"                                       # (la llave sale despedida, por encima de la barandilla, al vacio)
    # abajo, en la planta baja: la llave cae al agua del foso y un Raticate sale del canal, la coge con los dientes y se va con ella.
    # (El interprete sigue en el otro mapa: los eventos de aqui son los de alli; al volver, la escena ya se da por vista)
    rx, ry = BP["base"]["pal"]
    dark = ->(on) { script "$game_screen.start_tone_change(Tone.new(#{on ? '-255, -255, -255' : '0, 0, 0'}, 0), 12)"; wait 14 }
    dark.(true)
    script "$game_self_switches[[#{BASE_ARRIBA}, 31, 'A']] = true; $game_player.transparent = true"
    transfer BASE, rx + 2, ry, 2, fade: false; wait 4
    dark.(false); wait 10
    script "MGPalDrop.fall_into(#{rx}, #{ry})"; wait 30
    script "MGScene.show(30, 'Followers/RATICATE_1', #{rx}, #{ry - 5}, 2); pbSEPlay('Cries/RATICATE', 70)"
    move 30, [[:speed, 4], :down, :down, :down, :down]
    script "pbSEPlay('Cries/RATICATE'); MGPalDrop.pick"; wait 16
    move 30, [:down] * 6
    script "MGScene.hide(30)"; wait 10
    dark.(true)
    transfer BASE_ARRIBA, sx, sy, 4, fade: false; wait 4
    switch SW_CTRL_SCENE, true                                        # (despues de bajar: si no, abajo ya estaba el Raticate del canal)
    script "$game_player.transparent = false; $game_map.events[#{OCELOT_C}].turn_left"
    dark.(false)
    say "Snake: ¡¡Joder!! ¡La llave ha caído en la vía de desagüe!"
    se "Door exit"; move 28, CLOSE_LEAF; switch SW_CTRL_SHUT, true
    say "Liquid: ¡Snake! ¡Este cristal es antibalas! ¡No puedes entrar! ¡Disfrutaré viéndote morir!"
    script "pbSEPlay('MGS alert'); MGAlert.guards.each(&:mg_guard_report); MGAlert.alert!"
  })
  ev
end
