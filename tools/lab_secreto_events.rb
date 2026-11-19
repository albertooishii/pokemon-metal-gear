# Eventos del laboratorio secreto (mapa 123; zona nuestra, tras la puerta de nivel 7 de la Cueva). Plano: work/planos/lab_secreto_plano.py;
# bloques: tools/blocks/lab_secreto_blocks.py; el diseno, docs/diseno_pendiente.md (seccion 4); lo de Ruby, laboratorio.rb (MGLab).
#   - Sala de investigacion: los diarios 1-3 en papeles por el suelo (al entrar, Snake va a leer el primero) y otros dos papeles con notas; en
#     las terminales, sus registros. Ditto salvajes (salvajes.rb, tras el puzle) y, en su tanque, un Ditto transformado en Mew: sale y te sigue
#     (acompanante.rb, MGFollow); si sales de la sala, vuelve a su tanque. Con el, en el escaner genetico de la puerta blindada, Snake se aparta,
#     el se acerca y le escanea (MGLab.scan); lo toma por Mew y la abre; ahi se descubre que era un Ditto, que vuelve botando a su tanque.
#   - Sala de contencion: el diario 4, en un papel; con A en el tanque de Mew, su vision (con los bordes de la pantalla oscurecidos, MGVignette: su captura en el bosque de
#     los lagos, mapa 129, bosque_mew.rb; de vuelta, el investigador tecleando el codigo, "uno, nueve, siete..."; Liquid entrando y Mewtwo rompiendo su tanque al acercarse, con el cristal entero antes (MGTiles.swap) y sus pedazos saltando (MGLab.shatter)); la consola del codigo (1972) abre el tanque y se combate con Mew (nivel 50).
#   - La puerta de las megapiedras: solo con Mewtwo en el equipo (posjuego); dentro, la Mewtwonita X y la Y.
require_relative "evlib"
require_relative "hangar_events"                                     # (item_ball)
require "json"
LAB_SECRETO = 123
LSP = JSON.parse(File.read("work/blocks/lab_secreto_points.json"))
CUEVA_ID = 98
CVP_LAB = JSON.parse(File.read("work/blocks/cueva_points.json"))["lab_door"]   # (la puerta de nivel 7 de la Cueva: se vuelve delante de ella)
SW_LAB_DITTO, SW_LAB_SCAN, SW_LAB_VISION, SW_LAB_MEGA = 242, 243, 244, 246   # (el de Mew atrapado, 245: MGLab::SW_MEW)
SW_LAB_MEW = 245
SW_LAB_FOREST, SW_LAB_BACK, SW_LAB_AIRLOCK, SW_LAB_FREE, SW_LAB_MEWSEEN = 247, 248, 249, 250, 251   # (FREE: tras lo de Mew, los Ditto
#                                                                       escapados; MEWSEEN: Mew ya se ha dejado ver, tras transformarse)                                # (la vision: en el bosque de los lagos, mapa 129 (bosque_mew.rb), y de vuelta)
BOSQUE_MEW = 129
DITTO_EV, MEW_EV, ACTOR, MEWTWO_ACTOR, MEWTWO_OUT, LIQUID_ACTOR, MEWTWO_SCAN, MEW_OUT = 11, 16, 18, 19, 34, 35, 36, 71
LSX = JSON.parse(File.read("work/blocks/lab_secreto_blocks.json"))["extra"]
M2_WHOLE = LSP["m2_cells"].map { |x, y| [x, y, nil, nil, LSX["m2_#{x}_#{y}"]] }
MEW_EMPTY = LSP["mew_empty"].map { |x, y| [x, y, nil, nil, LSX["mewe_#{x}_#{y}"]] }   # (el tanque de Mew, vaciado al meter el codigo)
INV_AIR = LSP["inv_air"].to_h { |c| [c, true] }
INV_BROKEN = LSP["inv_broken"].map { |x, y| [x, y, nil, INV_AIR[[x, y]] ? -1 : nil, LSX["invb_#{x}_#{y}"]] }   # (los tanques de la sala de
#                                                                       investigacion, rotos: los pone la historia con SW_LAB_FREE, MGTiles)   # (el tanque de Mewtwo entero: MGTiles.swap; MGTiles.restore, roto)
LAB_BACK_AT = [LSP["tanks"]["mew"][0], LSP["tanks"]["mew"][1] + 2, 8]   # (de vuelta de la vision: delante del tanque de Mew, mirandolo)

LAB_DIARIES = {                                                       # (el autor, 18-nov-2026: docs/diseno_pendiente.md, seccion 4)
  "diary1" => ["12 de mayo de 1968. Bosque de los Lagos, al norte de Canadá.",
               "Tres años buscándolo y hoy lo hemos tenido delante: un Pokémon diminuto y rosa que jugaba con nosotros y desaparecía en el aire.",
               "Lo llamamos Mew. Registrado como sujeto 151.",
               "Las muestras de su pelo no dejan lugar a dudas: en su ADN está el de todos los Pokémon conocidos.",
               "No es uno más. Es el origen de todos."],
  "diary2" => ["9 de enero de 1970. Mew duerme en su tanque casi todo el día. Ya no juega.",
               "Primer intento de clonarlo: un fracaso. Lo que sale del tanque es una masa rosa, sin forma, que solo sabe copiar lo que tiene delante.",
               "Van catorce intentos. Ninguno es Mew.",
               "Los técnicos los llaman Ditto. Se cuelan por los conductos y ya nadie sabe cuántos quedan en el laboratorio."],
  "diary3" => ["30 de octubre de 1972. El Gobierno cierra la línea Mew.",
               "No era el final: era el ensayo. Si se puede copiar al Pokémon del que vienen todos, se puede copiar al soldado más grande del siglo.",
               "El nuevo proyecto se llama Les Enfants Terribles. Dicen que ya hay dos bebés.",
               "A Mew lo dormimos y sellamos el laboratorio. Nadie debe volver a abrirlo."],
  "diary4" => ["21 de agosto de 2004. ArmsTech reabre el laboratorio para el programa Genoma. Mew sigue vivo, igual que hace treinta y dos años.",
               "Esta vez no queremos copiarlo, queremos mejorarlo. Le quitamos lo que lo hace jugar y le damos lo que lo hace luchar.",
               "2 de diciembre de 2004. Ha nacido. Lo llamamos Mewtwo.",
               "17 de enero de 2005. Crece demasiado deprisa. No come ni duerme: nos mira a través del cristal.",
               "Le hemos dado el poder de todos los Pokémon y ni una sola razón para vivir.",
               "3 de febrero de 2005. El de FOX-HOUND, el del pelo largo, baja a verlo cada noche. Le habla como si se entendieran.",
               "Dice que los dos son \"la copia que nadie quería\".",
               "4 de febrero de 2005. Hoy se ha roto el cristal."]
}

INK = "<c3=78B0F8,485058>"                                             # (lo escrito en los papeles: azul claro con la sombra del texto normal de
#                                                                       la caja oscura; el \b de Essentials lleva sombra clara, para cajas claras)
TORN_PAGE = "Una página arrancada del diario del laboratorio..."   # (lo primero de cada papel lo dice Snake para si: en pequeno)
LAB_PAPERS = [                                                        # (los papeles del suelo, en el orden de lab_secreto_blocks.PAPERS)
  ["Una nota a mano...", "«Uno de los Ditto ha copiado a Mew a través del cristal de su tanque. Nadie sabe cómo lo ha aprendido.»"],
  ["El diario del laboratorio... Le han arrancado páginas."] + LAB_DIARIES["diary1"] + LAB_DIARIES["diary2"],   # (el diario: lo lee Snake al
  ["Una nota a mano...", "«Turno de noche: el sujeto 151 juega con las burbujas de su tanque. A veces parece que se ríe.»"],   #   entrar; las demas
  [TORN_PAGE] + LAB_DIARIES["diary3"],                                                                                 #   paginas, arrancadas)
  ["Una nota a mano...", "«El escáner de la puerta blindada solo deja pasar el ADN del sujeto 151. Ni el director tiene acceso.»"],
  [TORN_PAGE] + LAB_DIARIES["diary4"]
]
FIRST_PAPER = 1                                                       # (el que Snake va a leer al entrar en la sala de investigacion: el diario 1)
LAB_TERMINALS = {                                                     # (las terminales, en las consolas de los diarios de antes)
  "diary1" => ["REGISTRO DE MUESTRAS. SUJETO 151.", "ADN analizado: coincide con el de todas las especies registradas.",
               "Conclusión: el sujeto 151 es el origen común de todos los Pokémon."],
  "diary2" => ["PROGRAMA DE CLONACIÓN. Intentos del 1 al 14: forma inestable. El clon copia lo que ve y olvida lo que era.",
               "Clones sueltos por los conductos: sin contar.",
               "Nota del turno de noche: «No dejar a los Ditto delante de un espejo. Se copian a sí mismos y luego no hay quien los distinga.»"],
  "diary3" => ["ESCÁNER GENÉTICO DE LA PUERTA BLINDADA.", "ADN autorizado: sujeto 151.", "Última apertura: 30 de octubre de 1972."],
  "diary4" => ["CONSTANTES DEL SUJETO 150.", "4 de febrero de 2005, 03:12. Actividad cerebral: fuera de escala.", "Cristal del tanque: roto.",
               "SEÑAL PERDIDA."]
}

# lo que hay en una casilla de al lado (la otra de una consola, de un tanque...) hace lo mismo que el evento target
def lab_forward(id, x, y, target, name) = event(id, name, x, y, [page(list: cmds { script "$game_map.events[#{target}].start" })])   # (name: el del evento
#                                                                                                                                       al que lleva, por su aviso del boton A)

def lab_secreto_events
  ev = {}
  lx, ly = CVP_LAB
  LSP["exit"].each_with_index do |(x, y), i|                         # la salida, por abajo: a la Cueva, delante de la puerta de nivel 7
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { door_exit CUEVA_ID, lx, ly + 1, 2 })])
  end
  # las puertas de dos hojas: la blindada (la abre su escaner genetico, con el Ditto) y la de las megapiedras (el suyo, con Mewtwo). Con A
  # en la puerta, Snake ve el escaner de al lado, va solo hasta el y lo usa (sus eventos: 14 y 22)
  { "cont" => [3, SW_LAB_SCAN, 14, "scanner"], "mega" => [5, SW_LAB_MEGA, 22, "scanner_mega"] }.each do |k, (id, sw, scan, use)|
    x, yb = LSP["doors"][k]; ux, uy = LSP["use"][use]
    shut = cmds {
      whisper "Snake", "Cerrada... Al lado hay un escáner genético."
      script "p = $game_player; MGDetour.walk(p, #{ux}, #{uy}, 3); p.turn_up"
      script "$game_map.events[#{scan}].start"
    }
    %w[door_b1_l door_b1_r].each_with_index do |g, i|
      ev[id + i] = event(id + i, "Puerta", x + i, yb, [page(graphic: g, dir: 2, list: shut), page(graphic: g, dir: 8, switch: sw, through: true)])
    end
  end
  # las terminales (de pie delante, mirando arriba)
  fid = 50                                                            # (las casillas de al lado de cada consola: lo mismo)
  side = lambda do |k, main, name|
    cx0, cy0, w = LSP["consoles"][k]; mx_, = LSP["use"][k]
    (0...w).each { |i| next if cx0 + i == mx_; ev[fid] = lab_forward(fid, cx0 + i, cy0 + 1, main, name); fid += 1 }
  end
  LAB_TERMINALS.each_with_index do |(k, lines), i|
    x, y = LSP["use"][k]
    ev[7 + i] = event(7 + i, "Terminal", x, y - 1, [page(list: cmds { se "PC open"; lines.each { |t| say t }; se "PC close" })])
    side.(k, 7 + i, "Terminal")
  end
  # el tanque del Ditto: dentro, un Pokemon rosa (el Ditto transformado en Mew). Sale y te sigue (13, "Acompanante"); en su tanque, cuando
  # vuelve, ya como Ditto
  dx, dy = LSP["tanks"]["ditto"]
  ev[DITTO_EV] = event(DITTO_EV, "Tanque offset(0,-56)", dx, dy + 1, [
    page(graphic: "Followers/MEW", dir: 2, step_anime: true, list: cmds {
      say "Dentro del tanque flota un Pokémon rosa, pequeño, con una cola larga."
      whisper "Snake", "¿Es el Pokémon del diario...? ¿Mew?"
      script "pbSEPlay('Cries/MEW'); $game_map.events[#{DITTO_EV}].jump(0, 0)"; wait 24   # (da un saltito en el agua)
      script "MGLab.teleport($game_map.events[#{DITTO_EV}])"           # (se teletransporta, como Mew, fuera del tanque...)
      switch SW_LAB_DITTO, true
      script "$game_map.refresh; MGFollow.arrive; e = MGFollow.ev; (e.opacity = 0; MGLab.teleport(e, false); e.jump(0, 0); MGScene.heart(13)) if e"; wait 30   # (...junto a Snake)
      say "Parece que quiere acompañarle."
    }),
    page(switch: SW_LAB_DITTO, list: cmds { say "El tanque está vacío." }),
    page(graphic: "Followers/DITTO", dir: 2, step_anime: true, switch: SW_LAB_SCAN, list: cmds { script "pbSEPlay('Cries/DITTO')"; say "Un Ditto flota tranquilo en su tanque." }),
    page(switch: SW_LAB_FREE, list: cmds { say "El tanque está roto y vacío." })])
  ev[12] = lab_forward(12, dx + 1, dy + 1, DITTO_EV, "Tanque"); ev[33] = lab_forward(33, dx - 1, dy + 1, DITTO_EV, "Tanque")
  ev[13] = event(13, "Acompanante", dx, dy + 2, [page, page(graphic: "Followers/MEW", dir: 2, switch: SW_LAB_DITTO, through: true, step_anime: true)])
  # el escaner genetico de la puerta blindada: con el Ditto, la abre (lo toma por Mew); ahi se descubre que era un Ditto
  sx, sy = LSP["use"]["scanner"]
  ev[14] = event(14, "Escáner", sx, sy - 1, [
    page(list: cmds {
      if_else("$game_switches[#{SW_LAB_DITTO}]", proc {
        se "MGS doorbuzz"; say "ESCÁNER GENÉTICO. Acceso restringido: solo muestras de ADN del sujeto 151."   # (lo dice el escaner: Snake no
        whisper "Snake", "Sujeto 151... como el Mew del diario. Vamos a ver si te reconoce."                     #   tiene por que haber leido la nota)
        move -1, [:backward, :backward]                                   # (Snake se aparta del escaner dos pasos, para que se vea al Pokemon...)
        script "e = MGFollow.ev; MGDetour.walk(e, #{sx}, #{sy}, 3); e.turn_up"; wait 10   # (...y el Pokemon rosa se pone delante)
        script "MGLab.scan(MGFollow.ev)"
        se "MGS item used"
        say "ESCÁNER GENÉTICO. Muestra: sujeto 151. Acceso autorizado."
        se "Door enter"; move_nowait 3, OPEN_LEAF; move 4, OPEN_LEAF
        script "MGScene.tremble(13, 1.0)"                                 # (se le escapa la forma...)
        script "e = MGFollow.ev; MGLab.transform(e, 'Followers/DITTO'); e.jump(0, 0); pbSEPlay('Cries/DITTO')"   # (...y vuelve a ser Ditto)
        wait 20
        whisper "Snake", "¿Un Ditto...? Una copia tan buena que engaña hasta a la máquina... Uno de los clones fallidos."
        script "e = MGFollow.ev; MGDetour.walk(e, #{dx}, #{dy + 2}, 4); e.turn_up; e.jump(0, 0)"; wait 24   # (botando: y de un salto, al tanque)
        script "MGScene.vanish(13, 0.3)"
        switch SW_LAB_DITTO, false; switch SW_LAB_SCAN, true
      }, proc { se "MGS doorbuzz"; say "ESCÁNER GENÉTICO. Acceso restringido: solo muestras de ADN del sujeto 151." })
    }),
    page(switch: SW_LAB_SCAN, list: cmds { say "ESCÁNER GENÉTICO. Acceso autorizado." })])
  # los otros tanques de la sala de investigacion: un Ditto en cada uno (los clones fallidos), flotando
  # (de izquierda a derecha, tras el del falso Mew: uno sin transformar y dos transformados, en Bulbasaur y en Pikachu: el autor)
  LSP["tanks"]["clones"].zip(%w[DITTO BULBASAUR PIKACHU]).each_with_index do |((tx, ty), sp), i|
    id = 60 + (3 * i)
    ev[id] = event(id, "Tanque offset(0,-56)", tx, ty + 1, [page(graphic: "Followers/#{sp}", dir: 2, step_anime: true, list: cmds {
      script "pbSEPlay('Cries/#{sp}'); $game_map.events[#{id}].jump(0, 0)"; wait 20
      whisper "Snake", "¿Un #{sp.capitalize}...?" if sp != "DITTO"
      say "En la placa del tanque pone: «SUJETO 132. INTENTO #{[3, 9, 14][i]}»."   # (el numero de Ditto, como el 151 de Mew y el 150 de Mewtwo)
      whisper "Snake", sp == "DITTO" ? "Uno de los clones fallidos..." : "Otro Ditto. Copia lo que tiene delante."
    }), page(switch: SW_LAB_FREE, list: cmds { say "El tanque está roto y vacío." })])
    ev[id + 1] = lab_forward(id + 1, tx - 1, ty + 1, id, "Tanque"); ev[id + 2] = lab_forward(id + 2, tx + 1, ty + 1, id, "Tanque")
  end
  # si Snake sale de la sala de investigacion con el, se vuelve a su tanque
  ev[15] = event(15, "Vuelta al tanque", 0, 0, [page,
    page(trigger: 4, switch: SW_LAB_DITTO, list: cmds { if_script("$game_player.y > #{LSP["zone"][3] + 1}") { self_switch "B", true } }),
    page(trigger: 3, switch: SW_LAB_DITTO, self_sw: "B", list: cmds {
      say "El Pokémon rosa se da la vuelta... y se teletransporta de vuelta a su tanque."
      script "MGLab.teleport(MGFollow.ev)"                              # (como al salir: con el efecto y el sonido de Teletransporte...)
      switch SW_LAB_DITTO, false; self_switch "B", false
      script "$game_map.refresh; e = $game_map.events[#{DITTO_EV}]; e.opacity = 0; MGLab.teleport(e, false)"   # (...y reaparece en el tanque)
    })])
  # el tanque de Mew (sala de contencion): Mew dentro, flotando (en su tanque, por encima de su base: offset)
  mx, my = LSP["tanks"]["mew"]
  # la vision (una vez), con los bordes de la pantalla oscurecidos (MGVignette), en sus colores: su captura, en el bosque de los lagos
  # (bosque_mew.rb); de vuelta (SW_LAB_BACK, aqui delante del tanque), lo que vio desde el tanque
  vision = proc {
    say "Dentro del tanque flota un Pokémon rosa. Se queda mirando a Snake."
    script "pbSEPlay('Cries/MEW')"; wait 20
    script "MGVignette.set(true)"
    script "MGFade.fade_out(white: true, secs: 0.4)"                    # (a blanco, tapando tambien el cambio de mapa)
    switch SW_LAB_FOREST, true; transfer(BOSQUE_MEW, 12, 12, 2, fade: false)
  }
  ev[MEW_EV] = event(MEW_EV, "Tanque offset(0,-56)", mx, my + 1, [
    # al examinarlo la primera vez: tiene la forma de Liquid (el ultimo que vio) y se transforma en el mismo, en Snake y otra vez en el
    # (MGLab.transform); despues, la vision
    page(graphic: "liquid", dir: 2, list: cmds {
      script "e = $game_map.events[#{MEW_EV}]; MGLab.transform(e, 'Followers/MEW'); e.instance_variable_set(:@step_anime, true)"; wait 40
      script "MGLab.transform($game_map.events[#{MEW_EV}], $game_player.character_name)"; wait 30
      script "MGLab.transform($game_map.events[#{MEW_EV}], 'Followers/MEW'); pbSEPlay('Cries/MEW')"; wait 30
      switch SW_LAB_MEWSEEN, true
      instance_exec(&vision)
    }),
    page(graphic: "Followers/MEW", dir: 2, step_anime: true, switch: SW_LAB_MEWSEEN, list: cmds {
      if_else("$game_switches[#{SW_LAB_VISION}]", proc {
        script "e = $game_map.events[#{MEW_EV}]; e.turn_down"; wait 20; script "$game_map.events[#{MEW_EV}].turn_right"; wait 20   # (mira a Snake y a la consola)
        whisper "Snake", "Me señala la consola..."
        script "$game_map.events[#{MEW_EV}].turn_down"
      }, vision)
    }),
    page(switch: SW_LAB_MEW, list: cmds { say "El tanque está vacío." })])
  ev[23] = lab_forward(23, mx - 1, my + 1, MEW_EV, "Tanque"); ev[24] = lab_forward(24, mx + 1, my + 1, MEW_EV, "Tanque")
  cx, cy = LSP["use"]["code"]
  m2x, m2y = LSP["tanks"]["mewtwo"]; m2y += 1                       # (la base del tanque de Mewtwo)
  ddx, ddy = LSP["doors"]["cont"]                                     # (la puerta blindada: por ella entra Liquid)
  ev[29] = event(29, "Vuelta de la vision", 0, 0, [page, page(trigger: 3, switch: SW_LAB_BACK, list: cmds {
    script "MGTiles.swap(#{M2_WHOLE.inspect})"                        # (en el recuerdo, el tanque de Mewtwo aun entero)
    wait 24                                                           # (vuelve de blanco solo, fundido.rb; la vineta sigue)
    script "MGScene.show(#{ACTOR}, 'cientifico_bw', #{cx}, #{cy}, 8)"; wait 20   # (delante de la consola, mirandola, donde se pone Snake)
    say "Investigador: Código de apertura del tanque del sujeto 151... Uno. Nueve. Siete..."
    script "$game_screen.start_flash(Color.new(255, 255, 255, 255), 16); MGScene.hide(#{ACTOR})"; wait 24
    # Mewtwo en su tanque, entero; entra Liquid por la puerta blindada y se le pone delante: el cristal salta en pedazos al acercarse el
    script "MGCam.look(#{m2x - 2}, #{m2y + 2})"                      # (la camara, entre su tanque y la puerta blindada: si no, no se ve)
    script "MGScene.show(#{MEWTWO_ACTOR}, 'Followers/MEWTWO', #{m2x}, #{m2y}, 2); MGScene.show(#{ACTOR}, 'cientifica_bw', #{m2x - 2}, #{m2y + 3}, 8)"
    wait 30
    se "Door enter"; script "MGScene.show(#{LIQUID_ACTOR}, 'liquid', #{ddx + 1}, #{ddy - 3}, 8)"; wait 10
    script "MGScene.walk(#{LIQUID_ACTOR}, #{m2x}, #{m2y + 2}, 8)"
    script "$game_map.events[#{ACTOR}].turn_right"
    say "Investigadora: ¿Quién es usted? ¡No puede estar aquí!"
    say "Liquid: Tranquila, doctora. Solo vengo a ver a mi hermano."
    say "Liquid: Tú también eres una copia, ¿verdad? Te hicieron para obedecer... igual que a mí."
    say "Liquid: Ninguno de los dos pidió nacer. Pero lo que hagamos con lo que somos, eso sí lo elegimos nosotros."
    say "Liquid: Sal de ahí."
    script "$game_screen.start_shake(4, 18, 40); pbSEPlay('Cries/MEWTWO'); MGScene.tremble(#{MEWTWO_ACTOR}, 1.2)"
    say "Investigadora: Las constantes del sujeto 150 se disparan... ¡No, espere!"
    script "MGTiles.restore(#{M2_WHOLE.map { |x, y, *| [x, y] }.inspect}); MGLab.shatter(#{m2x}, #{m2y})"   # (el cristal salta en pedazos)
    script "MGScene.hide(#{MEWTWO_ACTOR}); MGScene.show(#{MEWTWO_OUT}, 'Followers/MEWTWO', #{m2x}, #{m2y + 1}, 2); $game_map.events[#{MEWTWO_OUT}].jump(0, 0)"
    wait 24                                                           # (sale de un salto y se planta delante de Liquid)
    say "Liquid: Bienvenido al mundo, hermano."
    # se va por donde vino, por la puerta blindada, y Mewtwo detras, siguiendole a un paso; no desaparecen hasta haberla cruzado
    out = m2x - (ddx + 1); down = (ddy + 2) - (m2y + 2)
    move_nowait LIQUID_ACTOR, [:through_on] + [:left] * out + [:down] * down
    move MEWTWO_OUT, [:through_on, :down] + [:left] * out + [:down] * (down - 1)
    script "MGScene.vanish([#{LIQUID_ACTOR}, #{MEWTWO_OUT}], 0.3)"
    say "Investigadora: ¡Se lo lleva! ¡Que alguien avise a...!"
    script "MGScene.hide(#{ACTOR}); MGCam.back"
    script "MGVignette.set(false)"
    script "e = $game_map.events[#{MEW_EV}]; e.turn_down"; wait 20; script "$game_map.events[#{MEW_EV}].turn_right"; wait 30   # (Mew mira a Snake y
    script "$game_map.events[#{MEW_EV}].turn_down"                                                                         #   despues a la consola)
    whisper "Snake", "¿Eran sus recuerdos? Lo que vio desde ese tanque..."
    switch SW_LAB_BACK, false; switch SW_LAB_VISION, true
  })])
  ev[ACTOR] = event(ACTOR, "Investigador", 0, 0, [page(through: true)])
  ev[MEWTWO_ACTOR] = event(MEWTWO_ACTOR, "Mewtwo offset(0,-56)", 0, 0, [page(through: true, step_anime: true)])   # (en su tanque)
  ev[MEWTWO_OUT] = event(MEWTWO_OUT, "Mewtwo", 0, 0, [page(through: true, step_anime: true)])                       # (ya fuera)
  ev[LIQUID_ACTOR] = event(LIQUID_ACTOR, "Liquid", 0, 0, [page(through: true)])
  # la consola del tanque: con el codigo (1972), se abre y se combate con Mew (MGLab.battle)
  ev[20] = event(20, "Consola", cx, cy - 1, [page(list: cmds {
    if_else("$game_switches[#{SW_LAB_MEW}]", proc { say "La consola del tanque está apagada." }, proc {
      say "CONSOLA DEL TANQUE DEL SUJETO 151."
      if_else("MGLab.code?", proc {
        se "MGS item used"
        say "CÓDIGO CORRECTO. Apertura del tanque."
        # el tanque se vacia (vapor por la base; el tanque, ya vacio: MGTiles), Mew sale teletransportandose y reaparece delante de Snake, que
        # se vuelve hacia el; se le lanza (un salto, la exclamacion) y al combate
        script "MGLab.drain(#{mx}, #{my + 1}); MGTiles.swap(#{MEW_EMPTY.inspect})"; wait 10
        script "MGLab.teleport($game_map.events[#{MEW_EV}])"
        script "p = $game_player; p.turn_down; MGScene.show(#{MEW_OUT}, 'Followers/MEW', p.x, p.y + 2, 8); e = $game_map.events[#{MEW_OUT}]; e.opacity = 0; MGLab.teleport(e, false)"
        script "pbSEPlay('Cries/MEW'); MGScene.alert(#{MEW_OUT})"; wait 20
        move MEW_OUT, [[:jump, 0, -1]]
        script "MGScene.hide(#{MEW_OUT}); MGLab.battle"
        if_else("$game_switches[#{SW_LAB_MEW}]", proc { whisper "Snake", "El origen de todos los Pokémon... Ahora viene conmigo." }, proc {
          # sin atraparlo: se teletransporta de vuelta a su tanque, que se vuelve a llenar
          script "p = $game_player; MGScene.show(#{MEW_OUT}, 'Followers/MEW', p.x, p.y + 1, 8); MGLab.teleport($game_map.events[#{MEW_OUT}]); MGScene.hide(#{MEW_OUT})"
          script "MGTiles.restore(#{MEW_EMPTY.map { |x, y, *| [x, y] }.inspect}); e = $game_map.events[#{MEW_EV}]; e.opacity = 0; MGLab.teleport(e, false)"
        })
        if_script("!$game_switches[#{SW_LAB_FREE}]") {                  # (la primera vez: con el alboroto, los Ditto de la sala de al lado rompen
          wait 20                                                        #   sus tanques y se escapan)
          script "$game_screen.start_shake(4, 16, 36); pbSEPlay('Battle damage super', 70, 70)"; wait 12
          script "pbSEPlay('Battle damage super', 60, 85)"; wait 30
          whisper "Snake", "¿Cristales rompiéndose...? Viene de la sala de al lado."
          switch SW_LAB_FREE, true
          script "MGTiles.swap(#{INV_BROKEN.inspect}); $game_map.need_refresh = true"
        }
      }, proc { se "MGS doorbuzz"; say "CÓDIGO INCORRECTO." })
    })
  })])
  side.("code", 20, "Consola")
  # el escaner genetico de la puerta de las megapiedras: con Mewtwo en el equipo, como con el Ditto, Snake se aparta, saca a Mewtwo y el
  # escaner le lee (MGLab.scan)
  ev[22] = event(22, "Escáner", LSP["doors"]["mega"][0] + 2, LSP["doors"]["mega"][1], [page(list: cmds {
    se "MGS doorbuzz"; say "ESCÁNER GENÉTICO. Acceso restringido: solo muestras de ADN del sujeto 150."
    if_script("MGLab.mewtwo?") {
      whisper "Snake", "Sujeto 150... Mewtwo. A ver qué guardaban aquí."
      move -1, [:backward, :backward]
      script "p = $game_player; MGScene.send_out(#{MEWTWO_SCAN}, 'Followers/MEWTWO', p.x, p.y - 2, 8)"; wait 16
      script "MGLab.scan($game_map.events[#{MEWTWO_SCAN}])"
      se "MGS item used"; say "ESCÁNER GENÉTICO. Muestra: sujeto 150. Acceso autorizado."
      se "Door enter"; move_nowait 5, OPEN_LEAF; move 6, OPEN_LEAF
      script "MGScene.recall(#{MEWTWO_SCAN})"
      switch SW_LAB_MEGA, true
    }
  }), page(switch: SW_LAB_MEGA, list: cmds { say "ESCÁNER GENÉTICO. Acceso autorizado." })])
  ev[MEWTWO_SCAN] = event(MEWTWO_SCAN, "Mewtwo", 0, 0, [page(through: true, step_anime: true)])
  ev[MEW_OUT] = event(MEW_OUT, "Mew", 0, 0, [page(through: true, step_anime: true)])   # (Mew fuera de su tanque, delante de Snake)
  # las vitrinas, con sus megapiedras
  { "mega_x" => [25, ":MEWTWONITEX"], "mega_y" => [27, ":MEWTWONITEY"] }.each do |k, (id, item)|
    x, y = LSP["use"][k]
    ev[id] = event(id, "Vitrina offset(16,-20)", x, y - 1, [page(graphic: "megapiedra_#{item[-1]}", dir: 2, list: cmds {   # (la piedra, en su peana)
                                               say "En la vitrina brilla una megapiedra."; script "pbReceiveItem(#{item})"; self_switch "A", true }),
                                             page(self_sw: "A", list: cmds { say "La vitrina está vacía." })])
    ev[id + 1] = lab_forward(id + 1, x + 1, y - 1, id, "Vitrina")
  end
  # papeles por el suelo (los del tileset, en su casilla): los diarios y dos notas. Lo primero lo dice Snake para si; lo escrito, en azul
  # (INK). Con un grafico invisible: sin el, Essentials lo activa al pisarlo, no de frente con A
  LAB_PAPERS.zip(LSP["papers"]).each_with_index do |(lines, (x, y)), i|
    ev[40 + i] = event(40 + i, "Papel", x, y, [page(graphic: "door_block", dir: 2, list: cmds { se "MGS item open"; whisper "Snake", lines[0]; lines[1..].each { |t| say "#{INK}#{t}" } })])
  end
  # al entrar en la sala de investigacion, Snake ve el primero y va a leerlo (una vez)
  fx, fy = LSP["papers"][FIRST_PAPER]
  ev[17] = zone_call(17, "Primer papel", "$game_player.y.between?(#{LSP["zone"][1]}, #{LSP["zone"][3]})", cmds {
    whisper "Snake", "Hay un cuaderno abierto en el suelo..."
    script "p = $game_player; MGDetour.walk(p, #{fx}, #{fy + 1}, 3); p.turn_up"; wait 10
    se "MGS item open"; whisper "Snake", LAB_PAPERS[FIRST_PAPER][0]; LAB_PAPERS[FIRST_PAPER][1..].each { |t| say "#{INK}#{t}" }
    self_switch "A", true
  })
  # la esclusa del pasillo de entrada (como las camaras estancas del B2, MGDecon): la puerta de la sala de investigacion, cerrada; al pisar
  # la rejilla entre los postes, Snake se pone en medio, le echan vapor y se abre. Al volver hacia la Cueva, se cierra detras de el
  ix, iy = LSP["doors"]["inv"]
  %w[door_b1_l door_b1_r].each_with_index do |g, i|
    ev[37 + i] = event(37 + i, "Puerta", ix + i, iy, [page(graphic: g, dir: 2, list: cmds { whisper "Snake", "Cerrada... Primero, la esclusa." }),
                                                     page(graphic: g, dir: 8, switch: SW_LAB_AIRLOCK, through: true)])
  end
  gx0, gy = LSP["airlock"]
  ev[39] = event(39, "Esclusa", 0, 0, [
    page(trigger: 4, list: cmds { if_script("$game_player.x.between?(#{gx0}, #{gx0 + 3}) && $game_player.y == #{gy}") { self_switch "A", true } }),
    page(self_sw: "A", trigger: 3, list: cmds {
      script "MGDecon.center"; wait 10
      se "Door enter", 60; script "MGDecon.spray"
      wait 80
      se "Door enter"; move_nowait 37, OPEN_LEAF; move 38, OPEN_LEAF
      switch SW_LAB_AIRLOCK, true; self_switch "A", false
    }),
    page(switch: SW_LAB_AIRLOCK, trigger: 4, list: cmds {
      if_script("$game_player.y > #{gy + 1}") { se "Door exit"; move_nowait 37, CLOSE_LEAF; move 38, CLOSE_LEAF; switch SW_LAB_AIRLOCK, false }
    })])
  # al volver a la sala de investigacion despues: los tanques rotos y los Ditto sueltos (salvajes: salvajes.rb)
  ev[69] = zone_call(69, "Ditto escapados", "$game_switches[#{SW_LAB_FREE}] && $game_player.y.between?(#{LSP["zone"][1]}, #{LSP["zone"][3]})", cmds {
    whisper "Snake", "Los tanques, rotos... Los Ditto se han escapado."
    self_switch "A", true
  })
  # objetos (el plano: dos en la sala de investigacion y uno en la entrada)
  LSP["items"].each_with_index { |(x, y, item), i| ev[30 + i] = item_ball(30 + i, x, y, item) }
  ev
end
