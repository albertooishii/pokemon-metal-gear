# Eventos de la sala de tortura (mapa 100; MGS1, cap. 14 "Los hijos de Big Boss", guion 3335-3480). Bloques: tools/blocks/tortura_blocks.py.
#   - Snake llega capturado tras la emboscada de la puerta 6 (pasillo_events.rb), atado a la maquina. Medio inconsciente (la sala,
#     desenfocada y en el tono de los recuerdos: MGFlash.wake), abre los ojos pestaneando y ve hablar delante de el a Liquid (aun "Voz"),
#     Wolf y Ocelot; va enfocando con cada frase hasta que Ocelot se da cuenta de que se ha despertado: enfoca del todo y vuelve el color
#     (MGFlash.focus). Ya como Liquid: al decir "¿O debo decir hermano mayor?" se vuelve hacia la camara y sale su presentacion; al
#     "Somos los ultimos hijos supervivientes de Big Boss", Ocelot y Wolf se dan la vuelta y bajan a su lado, mirandole.
#     Despues, la llamada de Raven; al "Te quedaras al mando, Ocelot" Liquid se vuelve hacia Snake y se le acerca; al hablar de Baker y
#     Octopus se da la vuelta y baja, y sale por la puerta. Wolf va ante Snake y se va por la derecha (al "a veces se enamora"); Ocelot se
#     pone ante Snake, y al "Si no, da igual" va despacio al ordenador; tras explicar su juego se vuelve hacia el y a negro.
#     Wolf sale por la salida de la derecha (como en B/N, con su corredera de nivel 6: Floor.side_exit, tools/door_side.py) y Liquid, por la
#     puerta doble de abajo, a la sala de la celda (el ala entera: tools/blocks/tortura_blocks.py, plano work/planos/ala_plano.py).
#   - Despues, la tortura (tortura.rb): cuatro descargas; aguanta (Ocelot le deja, se lo llevan) o se rinde (Meryl morira); si muere,
#     GAME OVER y otra vez.
#   - El maletin con su equipo (sus Pokemon y su mochila, requisados al capturarle: MGGear, tortura.rb): al abrirlo, lo recupera.
#   - En la celda: despierta en el catre, Johnny estornuda y llama al Coronel; Johnny, de ronda. Al rato, la segunda tortura (Johnny le
#     avisa: Ocelot le llama), otra vez a la celda y la llamada del Coronel con Naomi (Big Boss, Gray Fox, los genes). Pendiente: la fuga.
require_relative "evlib"
require_relative "b1_events"              # B1, B1P (su puerta 6 da a la salida de la derecha)
TORTURA = 100
TP = JSON.parse(File.read("work/blocks/tortura_points.json"))
WOLF_X = 12                                          # (Wolf, ante el armario de la derecha: tortura_blocks.py, armarios en 11 y 12)
SNAKE_T, LIQUID_T, WOLF_T, OCELOT_T, WAKE_T, CASE_T, DOOR_T = 1, 2, 3, 4, 5, 6, 7   # (8: el resto del hueco de la puerta 6)
LEAF_L, LEAF_R, BATH_T, CELL_T, BIN_T = 9, 12, 15, 17, 18        # la puerta doble, la del aseo (y su hueco, 16), la de la celda y la papelera
                                                                   #   del aseo
DRAG_T, CASE_SIDE_T, ITEM_T, CORPSE_T = 19, 20, 21, 23           # (Snake arrastrado tras la tortura: actor, MGScene; la otra mitad del maletin;
                                                                   #   los objetos de la sala de la celda, 21-22; el Jefe DARPA muerto, 23-24)
SW_ALA_DOOR, SW_BATH_DOOR, SW_CELL_DOOR = 200, 201, 202            # (abiertas)
JOHNNY_T, SW_CELL_CALL = 26, 203                                   # Johnny, el guardia de la celda; la llamada al Coronel desde ella, hecha
TORT2_T, SW_TORTURE2, SW_TORTURE2_DONE = 27, 204, 205              # la segunda tortura (MGS1, cap. 16): su escena; Snake en la maquina otra vez;
                                                                   #   acabada (las llamadas de despues: pausa.rb)
TORT2_WAIT = 1200                                                  # (en la celda, un minuto despues de la llamada: Johnny recibe el aviso)
OTA_T, VISIT_T, SW_OTACON_VISIT, SW_JOHNNY_OUT = 28, 29, 206, 207  # la visita de Otacon (MGS1, cap. 17): el, su escena; hecha; Johnny, en el aseo
VISIT_WAIT = 600                                                   # (medio minuto despues de la llamada de Naomi: a Johnny le duele el estomago)
KETCH_T, HIDE_T, NINJA_T, STAIN_T, NINJA_ACT = 30, 31, 32, 33, 34  # la fuga (MGS1, cap. 17): con el Ketchup, escondido bajo el catre o el Ninja;
SW_KETCHUP, SW_JOHNNY_KO = 208, 209                                #   la mancha del ketchup; Johnny en el suelo (noqueado o el Ninja)
SW_JOHNNY_SHOP, WC_JOHNNY_T, JOHNNY_MEET = 210, 37, 38           # tras la fuga, Johnny en el aseo, sentado en el vater: ahi atiende la tienda
                                                                   #   de placas (tienda.rb; y en el aseo de caballeros del almacen B1). Si se
                                                                   #   va corriendo, enseguida; si se queda en el suelo, al salir del mapa
                                                                   #   (MG_ON_EXIT, escenas.rb)
GEARMON_T, MACHINE_T = 35, 36                                      # (el primer Pokemon de Snake, que sale a saludarle al recuperar el equipo;
                                                                   #   la maquina por delante, mientras Snake se viste detras de ella)
NINJA_WAIT = 3600                                                  # (tres minutos en la celda tras la visita de Otacon: llega el Ninja)
WOLF_EXIT = TP["side_exit"][1]                       # (Wolf se va por la salida de la derecha: su felpudo y su corredera de nivel 6)
MGTORTURE_SUBMIT = 198                              # (Snake se rindio en la tortura: Meryl muere; MGTorture::SW_SUBMIT, tortura.rb)
SW_TORTURE_DONE = 199                               # (acabada la tortura: se lo llevan a la celda y la sala se queda sin nadie)
BLINK = [[0, 3], [1, 6], [0, 2], [1, 3], [0, 10]]   # (Snake pestanea: columna de su charset, ojos abiertos 0 o cerrados 1, y espera)
STRAP_Y = -42                                       # (Snake, subido al centro de la maquina, con las munecas en sus abrazaderas: como el Jefe
                                                    #   DARPA en el recuerdo de la fuga, tortura_blocks.py)
LIE_X = -18                                         # (Snake tumbado en el catre de la celda, snake_tumbado: la cabeza, en la almohada)
CORPSE_SEE = [TP["cell"][0] + 1, TP["cell"][1] + 1]  # (donde se pone Snake a ver de cerca al Jefe DARPA: justo debajo de el, mirandole)
# la llamada al Coronel desde la celda (MGS1, cap. 15), con Naomi: el texto del juego (capturas del autor, referencias/codec_llamadas/celda/;
# hasta "¿Quizás para retardar la descomposición?"; lo que aun no tiene captura, del guion, 3540-3620), resumido (sin doblaje, en Pokemon se hace largo): juntas las frases seguidas de cada
# uno y fuera las replicas de relleno, sin perder nada de lo que se cuenta ni las frases fuertes
CELL_CALL = ["Campbell: ¿Snake, cómo está?",
             "Snake: He estado mejor...",
             "Naomi: ¿Y Meryl?",
             "Snake: ...La han cogido.",
             "Campbell: Mierda... Snake, el gobierno ha decidido no ceder ante las demandas. Estamos tratando de ganar más tiempo.",
             "Snake: Vamos Coronel, ¿por qué no deja de hacerse el tonto? Lo siento por Meryl. Pero ya estoy harto de mentiras.",
             "Campbell: ¿De qué diablos está hablando?",
             "Snake: Metal Gear fue diseñado para lanzar un nuevo tipo de cabeza nuclear, ¿no?",
             "Campbell: !",
             "Snake: Usted lo sabía perfectamente, ¿verdad? ¿Por qué intentaba ocultarlo?",
             "Campbell: ...Lo siento...",
             "Snake: No quería contarlo, eh... veo que ha cambiado mucho. Metal Gear... avanzada investigación secreta de armas nucleares... ¿Está enterada la Casa Blanca?",
             "Campbell: ...Por lo que yo sé, ayer mismo, el Presidente no había sido informado acerca del Proyecto Rex.",
             "Snake: \"Saber sólo lo básico\", ¿esa es la idea, no?",
             "Campbell: Son tiempos muy sensibles. Incluso las pruebas nucleares menores causan agitación.",
             "Snake: Rechazo convincente, eh.",
             "Campbell: Sí. Y mañana, el Presidente y su colega ruso tienen previsto reunirse para firmar el Acuerdo Start Tres.",
             "Snake: Ya veo. Esa es la razón de la fecha límite.",
             "Naomi: Exacto, Snake. Por eso es importante que el ataque terrorista no se haga público.",
             "Campbell: Ni siquiera hemos ratificado todavía el Start Dos o tratado la cuestión de los TDM. Es algo que afecta a la reputación del Presidente y América como superpotencia dominante.",
             "Snake: ¿O sea, que el patriotismo es su excusa para ignorar la Constitución?",
             "Campbell: Por favor, Snake, deténgalos...",
             "Snake: ¿Y por qué?",
             "Campbell: Porque sólo usted puede hacerlo.",
             "Snake: En ese caso, dígame toda la verdad sobre ese tipo de cabeza nuclear.",
             "Campbell: Ya se lo dije antes. No conozco los detalles.",
             "Snake: No creo lo que dice. Si la situación es tan grave, ¿por qué no se aceptan sus exigencias? Entreguémosles los restos de Big Boss... ¿O es que existe alguna razón para no hacerlo? Alguna cosa que todavía no me ha dicho...",
             "Naomi: Públicamente, el Presidente ha expresado su rechazo a los experimentos eugenésicos. Y no queremos que la existencia del ejército genoma se haga pública.",
             "Snake: ¿Y esa es la única razón?",
             "Campbell: ..........",
             "Snake: ¡Uh! ¡Váyase al infierno!",
             "Campbell: Lo siento...",
             "Snake: El cadáver del Jefe DARPA está aquí, yace justo a mi lado. Pero es extraño. Por su aspecto y olor parece que lleva muerto varios días. Y también le han extraído toda la sangre.",
             "Naomi: ¿Quizás para retardar la descomposición? Pero el Jefe murió hace sólo unas horas, ¿no?",
             "Snake: Sí, pero ya ha empezado a descomponerse. ¿Había algo en su sangre que ellos querían?",
             "Naomi: Lo dudo. Sólo las nanomáquinas y el transmisor.",
             "Campbell: ¿Les dijo el Jefe cuál era su código detonador?",
             "Snake: Creo que sí. Parece ser que tienen ambos códigos y están casi listos para lanzar.",
             "Campbell: Mierda. ¿Hay alguna manera de evitarlo?",
             "Snake: Existe un dispositivo anulador de emergencia que cancela el código detonador; ArmsTech lo instaló en secreto. Hay que desbloquearlo con tres llaves especiales. Yo tengo una, pero no sé dónde están las otras dos. Además, estoy encerrado aquí.",
             "Campbell: No tenemos elección. Olvídese de las llaves. Lo más importante ahora es destruir Metal Gear. Siento dejarlo todo en sus manos. Salga de ahí, y diríjase a la Torre de Comunicaciones. Además...",
             "Snake: ...Meryl, ¿no?",
             "Campbell: Sí...",
             "Snake: La salvaré.",
             "Campbell: Gracias."]

# el masaje de Naomi con la vibracion del mando (MGS1; solo con un mando que vibre: MGRumble), dentro de su llamada: el texto del juego
# (capturas del autor, referencias/codec_llamadas/celda/naomi_masaje_*)
MASSAGE = ["Naomi: Snake, ponte el controlador pegado al brazo.", "Snake: ¿Qué?", "Naomi: Tranquilo. Te sentirás mejor.", "Snake: ¿Eh?",
           "Naomi: Okay, allá voy.", :rumble, "Snake: Ooooh."]

# la llamada del Coronel tras la segunda tortura (MGS1, cap. 16, guion 3725-3880): Naomi le alivia el dolor del brazo y hablan de Big
# Boss, de Gray Fox y de los genes; resumida (juntas las frases seguidas de cada uno, fuera las replicas de relleno), a falta de las
# capturas del autor
SUBMITTED = ["Snake: No soy el tipo adecuado. No puedo salvar el mundo.",   # (la llamada de Naomi si Snake se rindio en la tortura: el texto
             "Campbell: ¿Qué ocurre?",                                   #   del juego, referencias/mgs_textos_es/cd1_radio.txt 3025-3034)
             "Snake: He cedido ante el dolor... Lo siento, Coronel. Sacrifiqué a Meryl para salvarme...",
             "Naomi: Ella era un soldado. Conocía los riesgos. Las bajas de guerra son siempre trágicas, pero son parte inevitable de la guerra. No te sientas culpable. Tienes una misión que cumplir."]
NAOMI_CALL = ["Campbell: ¿Está bien, Snake?",
              "Snake: Sí... nada de qué informar.",
              "Naomi: Snake, ¿hay algo que pueda hacer?",
              "Snake: Sí, me duele el brazo.",
              "Naomi: ...Pobre Snake. Incrementaré el nivel de analgésicos en tu sangre.",
              "Snake: Bien, pero no me metas más benzedrina. Esa mierda me pone frenético.",
              "Naomi: Supongo que no te sientes tan mal entonces.",
              :massage,                                     # (MGS1: le da un masaje con la vibracion del mando, si vibra: MGRumble; capturas del autor)
              "Naomi: ¿Cómo te sientes, Snake? ¿Un poco mejor?",
              "Snake: ¿Cómo lo has hecho?",
              "Naomi: He estimulado las fibras musculares con la nanomáquina. Y eso es casi todo lo que puedo hacer por ti.",
              :submitted,                                   # (si se rindio en la tortura: SUBMITTED)
              "Snake: Naomi, por favor, háblame. Dime algo que me haga olvidar este dolor.",
              "Naomi: ¿Qué puedo decir? Yo... no soy muy habladora.",
              "Snake: Por favor. Háblame de ti misma. De tu familia.",
              "Naomi: ...No es un tema que me divierta.",
              "Snake: Yo no tengo familia. Bueno, espera, hubo un hombre que dijo que era mi padre...",
              "Naomi: ¿Y dónde está?",
              "Snake: Murió... y yo lo maté.",
              "Campbell: Big Boss.",
              "Naomi: ¿¡Qué!? ¡¡Big Boss!! No lo sabía.",
              "Campbell: Tú no podías saberlo. Ocurrió en Zanzíbar hace ya seis años. Sólo Snake y yo sabemos la verdad auténtica de lo que ocurrió allí.",
              "Naomi: ¿Es... es cierto? ¿Era Big Boss de verdad tu padre?",
              "Snake: Eso es lo que dijo... y eso es todo lo que sé.",
              "Naomi: ¿Y sabiéndolo tuviste el valor de matarle?",
              "Snake: Sí. Él lo deseaba. Además, algunos necesitamos matar...",
              "Naomi: ¡Es un parricidio!",
              "Snake: Sí. Ese era el trauma al que se refería Mantis. El trauma que ambos compartimos.",
              "Naomi: ¿Y por eso dejaste FOX-HOUND?",
              "Snake: Mejor digamos que necesitaba estar solo un tiempo. Y Alaska era el lugar perfecto.",
              "Naomi: ...Snake. Yo no tuve tampoco una familia. Sólo un hermano mayor que me envió al colegio. Ni siquiera teníamos vínculos de sangre, y era mucho mayor que yo.",
              "Snake: ¿Y dónde está ahora?",
              "Naomi: ...Está muerto...",
              "Snake: Lo siento...",
              "Naomi: Snake... ¿hay alguna mujer en tu vida?",
              "Snake: Cuando has estado en tantas guerras como yo, es difícil confiar en nadie.",
              "Naomi: ¿Amigos?",
              "Snake: Roy Campbell.",
              "Campbell: Ja, ja, ja... ¿Eh? ¿Sigues llamándome amigo?",
              "Naomi: ¿Sólo él?",
              "Snake: No, tenía otro amigo... Frank Jaeger.",
              "Naomi: ¿¡Eh!?",
              "Campbell: El teniente más fiel a Big Boss, y el único miembro de FOX-HOUND que haya recibido el nombre clave de Fox: Gray Fox.",
              "Snake: Yo aprendí mucho de él.",
              "Naomi: Pero... ¡quisisteis mataros el uno al otro!",
              "Snake: Sí, es cierto. Lo recuerdo... en Zanzíbar. Pero no fue nada personal... Éramos sólo profesionales en bandos opuestos, nada más.",
              "Naomi: ¿Y sigues llamándole amigo?",
              "Snake: Cuesta creerlo, ¿eh? La guerra no debería matar la amistad.",
              "Naomi: Es una locura.",
              "Snake: Le conocí en el campo de batalla. Había caído prisionero en Outer Heaven. Pero a mí no me parecía un prisionero. Siempre se mostraba frío y preciso. Yo sólo era un novato y él me enseñó el oficio.",
              "Naomi: ¿Y le conocías bien?",
              "Snake: No. Nunca hablamos de nuestra vida personal. Era una norma no escrita. Cuando volví a verlo en el campo de batalla, ya éramos enemigos. Luchábamos sin armas en un campo de minas.",
              "Snake: Sé que a muchos les puede parecer extraño. Éramos sólo dos soldados cumpliendo órdenes. Era como un deporte.",
              "Naomi: ¡Los hombres y sus juegos! ¡Sois Pokémon salvajes!",
              "Snake: Tienes razón, somos Pokémon salvajes.",
              "Naomi: Y si erais amigos, ¿entonces cómo explicarías la actitud del Ninja?",
              "Snake: No lo sé.",
              "Naomi: Son tus genes, ellos son los que te predisponen a la violencia.",
              "Snake: Veo que te gusta hablar de genes, Naomi. ¿Por qué te metiste en todo esto de la investigación genética?",
              "Naomi: Nunca supe quiénes eran mis padres ni tampoco qué aspecto tenían. Supongo que me metí en genética porque quería descubrir por qué soy como soy.",
              "Snake: ¿Y estudiaste sobre el ADN?",
              "Naomi: Sí. Pensé que si estudiaba mi estructura genética, sabría quién era realmente. Pensaba que analizando la información genética de una persona, se podrían desvelar los puntos negros de la memoria.",
              "Snake: ¿Almacena memoria el ADN?",
              "Naomi: No estoy segura. Pero sabemos que el destino genético de una persona lo determina la secuencia de las cuatro bases en su ADN.",
              "Snake: ¿Y cuál será mi destino? Tú conoces mi secuencia de ADN, ¿no?",
              :enclosure,                                   # (aqui empieza "Enclosure", como en MGS1: el autor)
              "Naomi: ¿Tu destino? Lo siento... no tengo ni idea.",
              "Snake: Claro que no. Tú eres un científico, no una pitonisa.",
              "Naomi: ..."]

# acabada una tortura, se lo llevan a rastras a la celda (MGS1: "solo siente como le liberan de la maquina y alguien le arrastra fuera
# de la sala de tortura"), como en la emboscada del Pasillo: tumbado boca abajo, en primer plano y pegado abajo, sin que se vea quien le
# lleva (MGZoom), en el tono de los recuerdos. Ocelot se queda arriba, ante la maquina, viendo como se lo llevan por la puerta doble de
# abajo (la de Liquid). Acaba en negro (dentro de cmds { }: self, la lista de comandos)
def drag_to_cell(mx, my)
  script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 30)"; wait 34   # (le sueltan de la maquina)
  dy0, ly = my + 4, TP["liquid_door"][1]                           # (Snake, dos casillas por debajo de Ocelot, en la columna de la puerta)
  script "MGScene.hide(#{SNAKE_T}); #{ev_(OCELOT_T)}.turn_down"
  script "p = $game_player; p.moveto(#{mx}, #{dy0}); p.center(#{mx}, #{dy0}); MGScene.show(#{DRAG_T}, 'snake_arrastrado', #{mx}, #{dy0}, 2)"
  script "MGZoom.on(#{DRAG_T}); MGFlash.wash(true, 40)"; wait 50      # (del negro, a la sala en el tono de los recuerdos: Ocelot arriba, mirandole)
  drag = [:through_on, :walk_anim_off]                 # (a tirones)
  move_nowait DRAG_T, drag + tugs(ly - dy0 - 2); move -1, [:through_on] + tugs(ly - dy0 - 2, sound: false)
  se "Door enter"; move_nowait LEAF_L, OPEN_LEAF; move_nowait LEAF_R, OPEN_LEAF   # (a dos casillas, se abre la puerta doble)
  move_nowait DRAG_T, drag + tugs(4); move_nowait -1, tugs(4, sound: false)   # (y la cruza)
  wait 40; script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 40)"
  wait_moves; wait 44                                              # (ya en negro del todo: si no, la celda asomaba en penumbra)
  script "MGZoom.off; MGScene.hide(#{DRAG_T})"; move -1, [:through_off]
  se "Door exit"; move_nowait LEAF_L, CLOSE_LEAF; move LEAF_R, CLOSE_LEAF
end

# y despierta en la celda, tumbado en el catre: como en la tortura, del negro a la celda desenfocada y en el tono de los recuerdos,
# pestanea, enfoca (y vuelve a pestanear) y se levanta de un salto, detras del catre (en su casilla izquierda), mirando hacia arriba. Al
# cargar partida, ahi de pie (la celda, cerrada con llave: la abre el guardia)
def wake_on_cot
  cx_, cy_ = TP["cot"]                                             # (el catre, 2x1: la almohada a la derecha)
  sx_, sy_ = cx_, cy_ - 1
  script "p = $game_player; p.moveto(#{sx_}, #{sy_}); p.center(#{sx_}, #{sy_}); p.turn_up; $PokemonGlobal.mg_entrance = [#{TORTURA}, #{sx_}, #{sy_}, 8]"
  script "MGScene.show(#{DRAG_T}, 'snake_tumbado', #{cx_ + 1}, #{cy_}); e = #{ev_(DRAG_T)}; e.x_offset = #{LIE_X}; " \
         "e.instance_variable_set(:@always_on_top, true); MGScene.frame(#{DRAG_T}, 1)"   # (los ojos cerrados; encima del catre, que tapa a quien
  wait 30                                                          #   esta debajo)
  script "MGFlash.wake(3.0)"; wait 10
  BLINK.each { |k, w| script "MGScene.frame(#{DRAG_T}, #{k})"; wait w }
  wait 20; script "MGFlash.focus"
  BLINK.each { |k, w| script "MGScene.frame(#{DRAG_T}, #{k})"; wait w }
  script "MGScene.hide(#{DRAG_T}); e = #{ev_(DRAG_T)}; e.x_offset = 0; e.instance_variable_set(:@always_on_top, false); $game_player.transparent = false"
  move -1, [[:jump, 0, 0]]; wait 16                                # (se levanta)
end

# Johnny da un saltito (si iba andando, al acabar el paso: MGTalkHop.hop no salta a quien anda)
def johnny_hop = script("e = #{ev_(JOHNNY_T)}; (Graphics.update; Input.update; pbUpdateSceneMap) while e.moving?; MGTalkHop.hop(e)")

# la fuga: Johnny entra en la celda (corre a su puerta, la abre y va a "x, y": codigo de Ruby, junto a Snake por defecto)
def johnny_into_cell(to = "*MGCell.beside")
  dx, dy = TP["cell_door"]
  script "e = MGCell.johnny; e.lock; e.through = true; MGDetour.walk(e, #{dx}, #{dy - 1}, 5); e.turn_down"
  se "Door enter"; move CELL_T, OPEN_LEAF
  script "MGDetour.walk(MGCell.johnny, #{to}, 4)"
end

# y, cara a cara con Snake: si le noquea a tiempo (MGCell.knockout?, tortura.rb), al suelo; si no, le vuelve el dolor de estomago (MGS1):
# se va corriendo al aseo, por la puerta doble. Las dos, la celda abierta
def johnny_ko_or_runs = if_else("MGCell.knockout?", proc { johnny_knocked }, proc { johnny_runs_off })

def johnny_knocked
  script "$game_screen.start_flash(Color.new(255, 255, 255, 160), 6); MGCell.johnny.unlock"
  switch SW_JOHNNY_KO, true; wait 20                              # (cae inconsciente)
  switch SW_CELL_DOOR, true
end

def johnny_runs_off
  gx, gy = TP["liquid_door"][0] + 1, TP["liquid_door"][1]
  johnny_hop
  say "Soldado: ¡Agh! ¡Otra vez no...! ¡Mi estómago! ¡Mierda!"
  script "e = MGCell.johnny; MGDetour.walk(e, #{gx}, #{gy + 1}, 5); e.turn_up"
  se "Door enter"; move_nowait LEAF_L, OPEN_LEAF; move LEAF_R, OPEN_LEAF
  move JOHNNY_T, [:through_on, [:speed, 5], :up, :up]
  switch SW_JOHNNY_OUT, true; switch SW_JOHNNY_SHOP, true; script "MGCell.johnny.unlock"
  se "Door exit"; move_nowait LEAF_L, CLOSE_LEAF; move LEAF_R, CLOSE_LEAF
  switch SW_CELL_DOOR, true                                        # (la celda, abierta: ya puede salir)
end

def tortura_events
  ev = {}
  mx, my = TP["machine"]
  gone = page(switch: SW_TORTURE_DONE, through: true)                         # (acabada la tortura, ya no estan)
  again = ->(g, **o) { page(graphic: g, switch: SW_TORTURE2, **o) }                # (y en la segunda tortura, otra vez)
  ev[SNAKE_T] = event(SNAKE_T, "Snake", mx, my, [page(graphic: "snake_atado", through: true), gone, again.("snake_atado", through: true)])   # (sin la parte de arriba
  #                                                                       del traje: tools/snake_atado.py)
  cx, cy = TP["console"]                                                       # Liquid, delante de la maquina, mirandole; Ocelot, ante la consola de
  { LIQUID_T => ["Liquid", "liquid", mx, my + 2, 8], OCELOT_T => ["Ocelot", "ocelot_sin_mano", cx, cy + 1, 8],   #   arriba a la izquierda, y Wolf,
    WOLF_T => ["Wolf", "sniper_wolf", WOLF_X, cy + 1, 4] }.each do |id, (name, g, x, y, dir)|        #   ante los armarios de arriba a la derecha,
    ev[id] = event(id, name, x, y, [page(graphic: g, dir: dir), gone] + (id == OCELOT_T ? [again.(g, dir: 8)] : []))   #   mirando hacia la maquina
  end
  # al llegar (la pantalla, aun en negro: las voces de la oscuridad, en el Pasillo): Snake no se ve ni se mueve (esta dentro de la
  # maquina, que no se pisa); se le ve atado. Del negro a la sala desenfocada, en el tono de los recuerdos (MGFlash.wake)
  tied = "$game_player.transparent = true; $game_map.events[#{SNAKE_T}].y_offset = #{STRAP_Y}"   # (Snake atado, subido a la maquina)
  to_snake = "MGScene.frame(#{SNAKE_T}, 1); MGDetour.walk(#{ev_(OCELOT_T)}, #{mx}, #{my + 2}, 2); #{ev_(OCELOT_T)}.turn_up"   # (acabada la tortura,
  #                                                                       Snake cierra los ojos y Ocelot va del ordenador a delante de la maquina)
  ev[WAKE_T] = event(WAKE_T, "Despierta", 0, 0, [page(trigger: 3, list: cmds {
    script "#{tied}; MGScene.frame(#{SNAKE_T}, 1)"                 # (los ojos cerrados)
    wait 30
    script "MGFlash.wake(3.0, lines: 15)"                         # (va enfocando con cada frase, hasta la de Ocelot)
    wait 10                                                        # (abre los ojos: pestanea)
    BLINK.each { |k, w| script "MGScene.frame(#{SNAKE_T}, #{k})"; wait w }
    script "MGTalkHop.cast({ 'Ocelot' => #{OCELOT_T}, 'Wolf' => #{WOLF_T}, 'Liquid' => #{LIQUID_T}, 'Voz' => #{LIQUID_T} }, snake: false, quiet: true)"   # (el
    #                                                                       que interrumpe, su saltito, una vez; sin sonido: escena seria)
    say "Voz: ¿Puedes oírme Solid Snake?"
    say "Wolf: Es más duro de lo que pensaba..."
    say "Voz: ¿No sabes quién soy yo? Siempre supe que un día u otro te encontraría. El hombre que me robó lo que me pertenecía... El que me robó el nacimiento."
    say "Voz: ¿Yo? Soy al que le robaste todo lo bueno que tenía. Y ahora, tras el sacrificio de nuestros hermanos... después de 30 largos años, finalmente nos encontramos."
    say "Voz: El hermano de la luz, y el de la oscuridad."
    say "Wolf: ¿Necesita también su ADN?"
    say "Voz: Sí, necesito una muestra mientras sigue vivo. Es para corregir las mutaciones de los Soldados Genoma."
    say "Wolf: ¿Y entonces podremos curarlos?"
    say "Voz: No. Aún deberemos hacernos con el ADN de Big Boss."
    say "Wolf: ¿Ya han aceptado nuestras exigencias?"
    say "Voz: Aún no."
    say "Wolf: No las aceptarán. Son todos unos hipócritas. Todos y cada uno."
    say "Voz: ¿Esa es tu opinión como kurda?"
    say "Wolf: Siempre anteponen la política."
    say "Voz: Exacto. Por eso quieren evitar cualquier filtración acerca de su querida nueva arma nuclear."
    say "Ocelot: Jefe, parece que nuestro amigo se ha despertado."
    script "MGFlash.focus"                                        # (ya despierto: enfoca y vuelve el color)
    BLINK.each { |k, w| script "MGScene.frame(#{SNAKE_T}, #{k})"; wait w }   # (y Snake, ya enfocado, pestanea otra vez)
    say "Liquid: Definitivamente sí nos parecemos. ¿No opinas así, hermanito?"
    move LIQUID_T, [:turn_down]; wait 6                            # (se vuelve hacia la camara: su presentacion)
    say "Liquid: ¿O debo decir hermano mayor?"
    script 'MGIntro.location("LIQUID SNAKE", "Operaciones Especiales FOX-HOUND")'
    say "Liquid: No estoy seguro. Pero en fin, no importa. Somos los últimos hijos supervivientes de Big Boss."
    # Ocelot y Wolf se dan la vuelta y bajan a ponerse a dos casillas de el, Ocelot a la izquierda y Wolf a la derecha (MGS1), mirandole
    # (Liquid sigue mirando a la camara)
    move_nowait OCELOT_T, [:turn_down]; move_nowait WOLF_T, [:turn_down]; wait_moves; wait 8
    script "MGDetour.run($game_map.events[#{OCELOT_T}], #{mx - 2}, #{my + 2}, 2, face: 6); MGDetour.run($game_map.events[#{WOLF_T}], #{mx + 2}, #{my + 2}, 2, face: 4)"
    wait_moves                                                     # (despacio)
    # la llamada de Raven (guion 3357-3408)
    say "Liquid: Soy yo... ¿Ah, sí...? ¿Q... qué? ¡Esos idiotas! Bueno, Raven. Iré enseguida."
    say "Liquid: No van a aceptar nuestras exigencias. Así que lanzaremos el primer ataque dentro de 10 horas."
    say "Wolf: ¡¡¡Malditos yanquis!!!"
    say "Ocelot: Parece ser que nos equivocamos."
    say "Liquid: Algo no cuadra. Normalmente los americanos son los primeros en sentarse a negociar. Deben creer que tienen un as escondido en la manga..."
    say "Ocelot: O sea, que ha llegado la hora. Vamos a lanzar ese pepino nuclear y poner punto final a la historia."
    say "Liquid: Debo encargarme de los detalles del lanzamiento. Te quedarás al mando, Ocelot."
    script "#{ev_(LIQUID_T)}.turn_up"; wait 6; move LIQUID_T, [[:speed, 2], :up]   # (se vuelve hacia Snake y se le acerca un paso)
    say "Ocelot: ¿Y tú qué dices? ¿Te quedas al espectáculo?"
    say "Wolf: No me interesa. Iré a alimentar a la familia."
    say "Ocelot: Prefieres tus Mightyena a mi espectáculo, ¿eh?"
    say "Liquid: Ocelot, no la cagues como con el Jefe."
    say "Ocelot: Tranquilo, solo fue un accidente. No creía que un chupatintas como él fuese un tipo duro."
    say "Liquid: Pero sus defensas mentales se reforzaron con hipnoterapia."
    say "Ocelot: Jefe... ¿qué pasa con el ninja?"
    say "Liquid: Ya ha matado a 12. Quienquiera que sea, es un lunático."
    say "Ocelot: ...Que me cortó la mano. ¿Pero cómo ha podido entrar aquí?"
    say "Liquid: Quizás hay un espía aquí dentro. Mantis murió. Además hay que descubrir qué mató a Baker y a Octopus. Y no tenemos tiempo, así que date prisa con tu espectáculo de tortura."
    script "#{ev_(LIQUID_T)}.turn_down"; wait 6; move LIQUID_T, [[:speed, 2], :down, :down]   # (se da la vuelta y baja)
    say "Ocelot: ¿Tortura? Esto es un interrogatorio."
    say "Liquid: Lo que tú digas. Hasta luego, hermano."
    move LIQUID_T, [[:speed, 2]] + [:down] * 4                     # (sale por la puerta doble de abajo, ya fuera de la vista)
    se "Door enter"; move_nowait LEAF_L, OPEN_LEAF; move LEAF_R, OPEN_LEAF
    move LIQUID_T, [:through_on, [:speed, 2]] + [:down] * 4; script "MGScene.hide(#{LIQUID_T})"
    se "Door exit"; move_nowait LEAF_L, CLOSE_LEAF; move LEAF_R, CLOSE_LEAF
    script "MGTalkHop.new_talk"                                    # (ido Liquid, otra conversacion: Wolf con Snake)
    # Wolf, ante Snake: dos casillas a la izquierda y arriba hasta el
    script "MGDetour.walk(#{ev_(WOLF_T)}, #{mx}, #{my + 2}, 2); MGDetour.walk(#{ev_(WOLF_T)}, #{mx}, #{my + 1}, 2); #{ev_(WOLF_T)}.turn_up"
    say "Wolf: Tu chica sigue viva en este mundo..."
    say "Snake: ¿Meryl?"
    say "Wolf: Ya nos veremos... guaperas."
    script "MGDetour.walk(#{ev_(WOLF_T)}, #{WOLF_EXIT[0]}, #{WOLF_EXIT[1]}, 2); #{ev_(WOLF_T)}.turn_right"   # (al felpudo de la salida de la derecha)
    say "Ocelot: Oh... una vez elige víctima ya no piensa en ninguna cosa más."
    se "Door enter"; move DOOR_T, OPEN_LEAF                       # (abre la corredera y se va)
    move_nowait WOLF_T, [:through_on, [:speed, 2], :right]; script "MGScene.vanish(#{WOLF_T}, 0.5)"
    se "Door exit"; move DOOR_T, CLOSE_LEAF
    say "Ocelot: Y a veces incluso se enamora de ellas antes de acabar con su vida."
    script "MGDetour.walk(#{ev_(OCELOT_T)}, #{mx}, #{my + 2}, 2); #{ev_(OCELOT_T)}.turn_up"   # (a donde estaba Liquid, ante Snake)
    say "Ocelot: Por fin los dos solos. ¿Cómo te sientes, eh?"
    say "Snake: Tirando. Me he echado una siestecita en esta asquerosa cama. Lástima que durmiese solo."
    say "Ocelot: Me alegro por ti. Es una buena cama, ¿no? Y te voy a mostrar algunas de sus características..."
    say "Snake: ¿Dónde están mis Pokémon?"
    say "Ocelot: Ah, tranquilo. Están todos ahí."
    say "Ocelot: Washington se arriesgó bastante al enviarte aquí, ¿sabes? Alguien debe de confiar mucho en tus capacidades. ¿Eh, mensajero?"
    say "Snake: ¿Eh? Entonces, Metal Gear va armado con un nuevo tipo de cabeza nuclear, ¿no?"
    say "Ocelot: ¿Por qué no le pides a Campbell que te lo cuente todo?"
    say "Snake: ¿El Coronel?"
    say "Ocelot: Por cierto, obtuviste un disco óptico del presidente Baker, ¿no es así?"
    say "Snake: ¿Y qué si lo hice?"
    say "Ocelot: ¿Es el único disco? ¿No hay otros datos?"
    say "Snake: ¿Qué quieres decir?"
    say "Ocelot: ¿No hay una copia? Si no, da igual."
    script "#{ev_(OCELOT_T)}.turn_down; MGDetour.walk(#{ev_(OCELOT_T)}, #{cx}, #{cy + 1}, 2); #{ev_(OCELOT_T)}.turn_up"   # (despacio, al ordenador)
    say "Snake: ¿Meryl está bien?"
    say "Ocelot: No ha muerto aún. Wolf debe de estar sintiéndose generosa. Pero si quieres que siga viva, será mejor que comiences a responder a mis preguntas ahora."
    script "#{ev_(OCELOT_T)}.turn_right"; wait 6                    # (se vuelve hacia Snake: lo de la llave, mirandole)
    say "Ocelot: Tenías en tu poder una llave, ¿dónde están las otras dos? ¿¡Qué truco encierran esas llaves!?"
    say "Snake: ¿Truco?"
    say "Ocelot: Ese maldito Rattata de presidente dijo que había algún truco para usar la llave."
    say "Snake: No tengo ni idea."
    say "Ocelot: Ya veo. No hay problema. Vamos a jugar a un juego, Snake. Y descubriremos qué tipo de hombre eres realmente."
    say "Ocelot: Cuando el dolor se haga insoportable, date por vencido y acabará tu sufrimiento. Pero si lo haces, la chica será para mí."
    say "Ocelot: Si pulsas el botón A repetidamente, puedes restaurar tu vida."   # (las reglas: la traduccion oficial, que el guion se
    say "Ocelot: Si quieres rendirte, pulsa el botón B."                          #   salta; el circulo y "seleccionar" de MGS1, A y B)
    say "Ocelot: Cuando tu vida llegue a cero, la partida se acabó."
    say "Ocelot: Y no hay continuación, amigo."
    say "Ocelot: Ni se te pase por la cabeza usar auto-disparo o lo sabré."
    say "Ocelot: Voy a aplicarte en el cuerpo una corriente de alto voltaje. Si es solo durante un tiempo breve, no te matará. Eres un tipo duro, Snake."
    say "Ocelot: Pero tengo malas noticias para ti. No eres un prisionero de guerra. Tú eres un rehén. No existe convención de Ginebra, y nadie acudirá a salvarte."
    say "Ocelot: ¿Empiezas a asustarte un poco? Bien... así me gusta. Ok, empecemos pues."
    script "#{ev_(OCELOT_T)}.turn_up"; wait 10                      # (al ordenador: la tortura)
    self_switch "T", true
  }),
  # la tortura (tortura.rb): Ocelot teclea y cuatro descargas. Si Snake muere, GAME OVER (G): al continuar, la tortura otra vez,
  # con todo como estaba (el mapa se monta de nuevo: Liquid y Wolf ya se han ido)
  page(self_sw: "T", trigger: 3, list: cmds {
    script "#{tied}; MGScene.frame(#{SNAKE_T}, 0); [#{LIQUID_T}, #{WOLF_T}].each { |i| MGScene.hide(i); #{ev_('i')}.through = true }"   # (tras un GAME
    #                                                                       OVER vuelven a su sitio: ocultos y sin cortarle el paso a Ocelot)
    wait 30
    say "Ocelot: Okay. Allá vamos."
    script "MGTorture.session"
    if_else("MGTorture.result == :dead", proc { self_switch "G", true }, proc {
      if_else("MGTorture.result == :submitted", proc {          # (se rinde: Meryl morira, MGTorture::SW_SUBMIT; el final con Otacon)
        say "Snake: Has... has vencido..."
        script to_snake
        say "Ocelot: ¿Tienes bastante? Eres humano después de todo."
        say "Ocelot: La tortura acabará como te prometí. Pero a cambio me quedaré con la mujer."
      }, proc {
        script "MGFlash.wash(true, 40)"                          # (Snake ya casi no oye ni ve nada)
        script to_snake
        say "Ocelot: Eres un tipo muy fuerte. Bien, creo que has tenido bastante. Se nota que eres el hermano del jefe."
        say "Ocelot: Tu hermano... es un hombre increíble. Quién si no podía derribar dos F-16 con un helicóptero Hind."
        say "Ocelot: El proyecto 'Enfant Terrible' no fue un fracaso total. Él es el hombre que podría convertir mi sueño en realidad."
      })
      drag_to_cell(mx, my)
      switch SW_TORTURE_DONE, true; self_switch "A", true
      # despierta en la celda (MGS1, cap. 15: "recupera la consciencia en el interior de una celda con las paredes de vidrio... no esta
      # solo: en una de las esquinas hay un cadaver"), tumbado en el catre, y ve al Jefe DARPA muerto en la esquina de arriba a la izquierda
      wake_on_cot
      say "Snake: Mmm... creo que tengo un compañero..."
      script "MGDetour.walk($game_player, #{CORPSE_SEE[0]}, #{CORPSE_SEE[1]}, 3); $game_player.turn_up"; wait 16   # (va a verle de cerca)
      say "Snake: ¡El Jefe DARPA!... Uhhh... ¡Vaya hedor!"
      # el guardia estornuda (MGS1: es Johnny, el resfriado del B1, al que Meryl dejo sin uniforme); Snake se vuelve hacia el y llama al
      # Coronel (MGS1, cap. 15; Naomi interviene). Despues, Johnny hace su ronda
      script "MGTalkHop.reset"; wait 20                            # (en el codec, nadie salta)
      script "MGTalkHop.hop(#{JOHNNY_T})"
      say "Soldado: ¡¡Aaattchís!! ¡Joder! Me he resfriado. ¡Esa Zorua! ¡Se llevó mi ropa!"
      move -1, [:turn_right]; wait 20
      script 'MGCodec.open(:campbell, "140.85")'
      CELL_CALL.each { |l| say l }
      script "MGCodec.close"
      switch SW_CELL_CALL, true
    })
  }),
  page(self_sw: "G", trigger: 3, list: cmds { self_switch "G", false; script "pbStartOver(true)" }),   # (T sigue: la tortura otra vez)
  page(self_sw: "A")])
  # el maletin con el equipo de Snake (MGS1: "todo su equipo se encuentra en una caja en un rincon de la sala de tortura"; aqui, de tapa
  # roja), al fondo a la izquierda, contra la pared, entre la consola y la maquina: al abrirlo, lo recupera todo (MGGear, tortura.rb)
  ev[CASE_T] = event(CASE_T, "Maletin de Snake", *TP["case"], [
    page(graphic: "chest_snake", dir: 2, list: cmds {
      if_else("MGGear.taken?", proc {
        se "Door enter"; move(CASE_T, [:turn_left, [:wait, 3], :turn_right, [:wait, 3], :turn_up])
        # (como en MGS1: coge sus cosas y se mete detras de la maquina de tortura a vestirse, asomando la cabeza por encima, y sale ya
        # vestido por el otro lado. La maquina, pegada al muro: por detras, la fila de su respaldo; la tapa su dibujo, un evento en su
        # casilla: maquina_delante, de tools/blocks/tortura_blocks.py)
        mx, my = TP["machine"]; cx, cy = TP["case"]
        script "MGDetour.walk($game_player, #{cx}, #{cy + 1}, 3); $game_player.turn_up"; wait 10
        script "MGScene.show(#{MACHINE_T}, 'maquina_delante', #{mx}, #{my}, 2)"
        move -1, [[:speed, 3], :through_on, :turn_right, :right, :up] + [:right] * (mx - cx - 1) + [:turn_down]   # (detras, en medio)
        wait 20; se "MGS item equip"; wait 25; se "MGS item equip"; wait 15
        script "MGGear.give_back"; wait 20                                                  # (vestido: MGGear)
        move -1, [:turn_right] + [:right] * 3 + [:through_off, :turn_down, :down]           # (y sale por la derecha)
        script "MGScene.hide(#{MACHINE_T})"
        script "MGKeyItem.show('Graphics/UI/Bag/bag_1', 0.75) { pbMessage(_INTL('¡Has recuperado todo tu equipo: tu ropa, tus Pokémon y tu mochila!')) }"   # (la animacion
                                                                                                                                                    #   de objeto clave, con la mochila)
        self_switch "A", true
        # (su primer Pokemon sale de la Poke Ball de un salto, contento de verle; Snake, a su manera)
        script "p = $game_player; MGScene.send_out(#{GEARMON_T}, MGScene.follower($player.first_able_pokemon), p.x, p.y + 1, 8); p.turn_down"
        script "pk = $player.first_able_pokemon; pk.play_cry; #{ev_(GEARMON_T)}.jump(0, 0)"; wait 16
        script "MGScene.heart(#{GEARMON_T})"; wait 20
        script "pbMessage(_INTL('¡{1} ha salido de su Poké Ball de un salto! Se alegra mucho de volver a verte.', $player.first_able_pokemon.name))"
        whisper "Snake", "...Tranquilo. Ya estoy aquí."
        script "MGScene.recall(#{GEARMON_T})"; wait 10
      }, proc { say "Está vacío." })
    }),
    page(graphic: "chest_snake_empty", dir: 8, dir_fix: true, self_sw: "A", list: cmds { say "Está vacío." })])   # (ya cogido: vacio)
  # (ocupa dos casillas, como las cajas de los objetos clave: la de la izquierda no se pisa y abre el mismo)
  ev[WC_JOHNNY_T] = event(WC_JOHNNY_T, "Johnny", 17, 10, [page, page(graphic: "johnny_wc_frente", dir: 2, switch: SW_JOHNNY_SHOP,   # (el vater
                                                                    list: cmds { script "MGTags.shop" })])          #   del aseo: tortura_blocks)
  # la primera vez que Snake abre la puerta del aseo tras la fuga, salta el "!" y Johnny viene corriendo, le cuenta su trato y luego se sienta
  # en el vater (su tienda: WC_JOHNNY_T). Si se fue corriendo al aseo (o Snake salio del ala y ha vuelto), se levanta del vater y viene hasta
  # la puerta; si Snake o el Ninja le dejaron en el suelo de la celda y Snake no ha salido del ala, se despierta y viene corriendo desde alli.
  # Escrita para nuestro juego con lo que se sabe de el en la saga: el estomago, el uniforme que le quito Meryl en el B1 (de ahi el
  # resfriado), el panico a las agujas (sin nanomaquinas) y su Pokemon, un Gulpin
  talk = ["Johnny: ¡Eh, eh, eh! ¡Quieto, que no voy armado! ...Ah. Eres tú. El de la celda.",
          "Snake: ¿Tú no eras el que me vigilaba?",
          "Johnny: Era. Ahora estoy de baja. Primero una tía me deja en calzoncillos en el B1, con el frío que hace... y desde entonces mi estómago va por libre.",
          "Johnny: Y en la enfermería querían pincharme las nanomáquinas, como a todos. ¡Ni loco! A mí las agujas, ni de lejos.",
          "Snake: ¿Y piensas quedarte aquí metido?",
          "Johnny: Aquí no viene nadie a buscarme. Y tengo material: cosas que los demás han ido perdiendo... o que yo me he ido encontrando.",
          "Johnny: Lo guarda mi Gulpin. Se lo traga todo y me lo devuelve cuando hace falta. Somos tal para cual.",
          "Johnny: Así que hagamos un trato. Cada compañero que tumbes lleva su placa. Tráemelas y te cambio lo que tengo.",
          "Snake: ¿Y para qué quieres tú placas?",
          "Johnny: Con una placa, lo que falta del almacén se apunta como perdido en combate y nadie hace preguntas. Contabilidad militar, amigo.",
          "Johnny: Estaré aquí. Tampoco es que pueda alejarme mucho del váter... ¡Ugh! ¡Otra vez...!"]
  wc_x, wc_y = 17, 10                                                    # (su vater: tortura_blocks)
  bx, by = TP["bath_door"]
  gx, gy = TP["liquid_door"][0] + 1, TP["liquid_door"][1]               # (la puerta doble, la hoja de la derecha: por ahi sube a la sala de tortura)
  meet = cmds {                                                           # (empieza al abrir Snake la puerta del aseo, delante de ella: BATH_T)
    if_else("$game_switches[#{SW_JOHNNY_SHOP}]", proc {                   # (ya en el aseo: le ve, se levanta del vater y viene corriendo)
      script "MGTalkHop.cast({ 'Johnny' => #{WC_JOHNNY_T} })"
      script "e = #{ev_(WC_JOHNNY_T)}; e.lock; MGScene.alert(#{WC_JOHNNY_T}); MGScene.pose(e, 'trainer_GENOMESOLDIER_interior'); e.through = true"; wait 16
      script "e = #{ev_(WC_JOHNNY_T)}; p = $game_player; MGDetour.walk(e, p.x + 2, p.y, 5); e.turn_left; p.turn_right"
    }, proc {                                                             # (en el suelo de la celda: le despierta el ruido, se levanta y viene
      script "MGTalkHop.cast({ 'Johnny' => #{JOHNNY_T} })"                #   corriendo de verdad por la puerta doble y la sala de tortura)
      script "e = #{ev_(JOHNNY_T)}; e.lock; MGScene.alert(#{JOHNNY_T}); MGScene.pose(e, 'trainer_GENOMESOLDIER_interior'); " \
             "e.instance_variable_set(:@direction_fix, false); e.instance_variable_set(:@step_anime, false); e.through = true; e.jump(0, 0)"
      wait 12
      script "e = #{ev_(JOHNNY_T)}; MGDetour.walk(e, #{gx}, #{gy + 1}, 5); e.turn_up"
      se "Door enter"; move_nowait LEAF_L, OPEN_LEAF; move LEAF_R, OPEN_LEAF
      move JOHNNY_T, [:through_on, [:speed, 5], :up, :up]
      se "Door exit"; move_nowait LEAF_L, CLOSE_LEAF; move LEAF_R, CLOSE_LEAF
      script "e = #{ev_(JOHNNY_T)}; p = $game_player; MGDetour.walk(e, p.x - 1, p.y, 5); e.turn_right; p.turn_left"
      say "Johnny: ¡Ay, ay, ay...! ¡Mi estómago! ¡Paso, paso, que no llego...!"
    })
    talk.each { |l| say l }
    if_else("$game_switches[#{SW_JOHNNY_SHOP}]", proc {                   # (y al vater: el mismo de antes, o el de la celda, que al sentarse
      script "e = #{ev_(WC_JOHNNY_T)}; MGDetour.walk(e, #{wc_x}, #{wc_y + 1}, 5); e.moveto(#{wc_x}, #{wc_y}); e.through = false; e.turn_down; " \
             "MGScene.pose(e, 'johnny_wc_frente'); e.unlock"            #   pasa a ser el de la tienda: su pagina)
    }, proc {
      script "e = #{ev_(JOHNNY_T)}; MGDetour.walk(e, #{wc_x}, #{wc_y + 1}, 5); e.moveto(#{wc_x}, #{wc_y}); e.turn_down; e.unlock"
      switch SW_JOHNNY_SHOP, true; wait 2
    })
    self_switch "A", true                                                 # (vista: una vez)
  }
  ev[JOHNNY_MEET] = event(JOHNNY_MEET, "Johnny se presenta", 0, 0, [page, page(trigger: 3, self_sw: "B", list: meet), page(self_sw: "A")])
  ev[GEARMON_T] = event(GEARMON_T, "Pokemon de Snake", 0, 0, [page(through: true)])   # (actor: MGScene)
  ev[MACHINE_T] = event(MACHINE_T, "Maquina delante", 0, 0, [page(through: true)])   # (actor: MGScene)
  ev[CASE_SIDE_T] = event(CASE_SIDE_T, "Maletin de Snake", TP["case"][0] - 1, TP["case"][1],
                          [page(graphic: "door_block", dir: 2, list: cmds { script "$game_map.events[#{CASE_T}].start" })])
  # la corredera (tools/door_side.py), de nivel 6, al B1 (su puerta 6, en el muro izquierdo junto al ascensor: MGS1): se sale andando hacia
  # ella desde el felpudo (como en B/N); la otra casilla del hueco, transparente, hace lo mismo. Sin el equipo (el maletin), no sale
  use = cmds {
    if_else("MGGear.taken?", proc { whisper "Snake", "Sin mi equipo no voy a ninguna parte. Tiene que estar por aquí..." }, proc {
      if_else("pbMGKeycardLevel >= 6", proc { door_open(DOOR_T) },
        proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel 6." })
    })
  }
  dx, dy = TP["side_door"]
  ev[DOOR_T] = event(DOOR_T, "Puerta", dx, dy, door_pages("door_side", use, cmds { door_pass(DOOR_T, [B1, *B1P["side_exit"][1], 6], step: :right) }))
  ev[DOOR_T + 1] = event(DOOR_T + 1, "Puerta", dx, dy - 1, [page(graphic: "door_block", dir: 2, list: cmds { if_script(door_closed?(DOOR_T)) { script "$game_map.events[#{DOOR_T}].start" } })])
  # la puerta doble de acero entre la sala de tortura y la de la celda (MGS1: por ella sale Liquid y entra Otacon): las dos hojas a la vez,
  # sin cerrar su hueco por arriba (se pasa por detras del muro, pegado a el, y desde ahi se abre);
  # la del aseo, bajo la puerta 6 (su misma corredera); se cierran solas al alejarse (MGDoorClose). La de la celda, con llave (MGS1: la
  # del guardia)
  lx, ly = TP["liquid_door"]
  both = cmds { se "Door enter"; move_nowait(LEAF_L, OPEN_LEAF); move(LEAF_R, OPEN_LEAF); switch SW_ALA_DOOR, true }
  leaf_door(ev, LEAF_L, lx, ly, "door_b1_l", SW_ALA_DOOR, "Puerta", both, block_gap: false)
  leaf_door(ev, LEAF_R, lx + 1, ly, "door_b1_r", SW_ALA_DOOR, "Puerta", both, block_gap: false)
  bx, by = TP["bath_door"]
  # la del aseo: sin llave (la primera vez tras la fuga, Johnny se presenta)
  leaf_door(ev, BATH_T, bx, by, "door_side", SW_BATH_DOOR, "Puerta", cmds {
    se "Door enter"; move(BATH_T, OPEN_LEAF); switch SW_BATH_DOOR, true
    if_script("!$game_self_switches[[#{TORTURA}, #{JOHNNY_MEET}, 'A']] && ($game_switches[#{SW_JOHNNY_SHOP}] || $game_switches[#{SW_JOHNNY_KO}])") {
      script "$game_self_switches[[#{TORTURA}, #{JOHNNY_MEET}, 'B']] = true; $game_map.need_refresh = true"   # (Johnny se presenta)
    }
  }, block_gap: 1)
  ev[39] = item_ball(39, 14, 10, ":TM60")                                # MT60 Puno Drenaje, en la esquina del aseo, a la izquierda del lavabo
  ev[BIN_T] = trash_can(BIN_T, *TP["bin"], ":SUPERPOTION")                # (la Racion Doble, escondida en la papelera del aseo)
  # los objetos de la sala de la celda (docs/objetos.md; en la sala de tortura, nada), al acabar la tortura: la Cura Total, junto a los
  # armarios de Johnny (resfriado y con el estomago revuelto, MGS1), y la MT58 Aguante, abajo a la izquierda (lo que hace Snake en la
  # tortura). El ketchup y el panuelo de Wolf (en la celda del mapa de MGS1) los trae Otacon en su visita
  ev[ITEM_T] = item_ball(ITEM_T, *TP["items"]["servidores"], ":FULLHEAL", switch: SW_TORTURE_DONE)
  ev[ITEM_T + 1] = item_ball(ITEM_T + 1, *TP["items"]["esquina"], ":TM58", switch: SW_TORTURE_DONE)
  ev[DRAG_T] = event(DRAG_T, "Snake", 0, 0, [page])
  # el Jefe DARPA, muerto, en la esquina de arriba a la izquierda de la celda, a media casilla, apoyado en el cristal (MGS1: "en una de
  # las esquinas hay un cadaver en avanzado estado de descomposicion": su mancha y sus gusanos, tools/jefe_cadaver.py; en el B1 ya no
  # esta: SW_CUERPO_FUERA), desde que meten ahi a Snake; tumbado ocupa dos casillas, la suya y la de su cabeza (a la izquierda: se dibuja
  # desplazado); la de su derecha se pisa
  # (al examinarle, Snake, para si: el hedor, y lo que le dira al Coronel)
  kx, ky = TP["cell"][0] + 1, TP["cell"][1]
  worms = route((0...16).flat_map { |k| [[:script, "@direction = #{[2, 4, 6, 8][k / 4]}; @pattern = @original_pattern = #{k % 4}"], [:wait, 10]] })   # (medio
  #                                                                       segundo cada uno: una vuelta de 8 s; tools/jefe_cadaver.py)
  look = cmds { whisper "Snake", "Uhhh... ¡Qué hedor! Por su aspecto, parece como si llevara muerto varios días..." }
  ev[CORPSE_T] = event(CORPSE_T, "Jefe DARPA offset(-12,0)", kx, ky, [page(through: true),
                                                                       page(graphic: "anderson_gusanos", dir: 2, switch: SW_TORTURE_DONE, freq: 6, list: look,
                                                                            route: worms)])   # (los gusanos: sus 16 fotogramas, en orden)
  [-1].each_with_index { |d, i| ev[CORPSE_T + 1 + i] = event(CORPSE_T + 1 + i, "Jefe DARPA", kx + d, ky, [page(through: true), page(graphic: "door_block", dir: 2, switch: SW_TORTURE_DONE, list: look)]) }
  # Johnny (MGS1: el guardia resfriado), de guardia en la sala de la celda desde que meten ahi a Snake: quieto junto a la celda, mirandole,
  # hasta que estornuda y Snake llama al Coronel; despues, de ronda sin perderle de vista, despacio (como los guardias: dock_events guard),
  # alrededor de la celda en una U invertida: sube por su derecha, la cruza por encima y baja por su izquierda hasta abajo, donde mira a
  # Snake por el cristal; y vuelta por el mismo camino, hasta abajo a la derecha. En cada parada, a veces, estornuda (sin parar el juego:
  # MGPop, golpes.rb). Si Snake golpea la pared cerca de el (golpes.rb: "Golpes(5,30)"), le manda callar (MGS1), como mucho cada 30 s
  jx, jy = TP["cell"][2] + 2, TP["cell"][1] + 1                    # (a la derecha de la celda; la izquierda, 3 casillas mas alla de la suya)
  top, bottom, lx = 17, TP["cell"][3] - 1, TP["cell"][0] - 3       # (por encima del paso de detras del frente de cristal; abajo, una fila
  across = jx - lx                                                 #   por encima del muro)
  sneeze = [:script, "MGPop.say(self, '¡Atchú!', hop: true) if rand < 0.5"]
  stop = ->(face) { [face, [:wait, 30], sneeze, [:wait, 30]] }
  patrol = route([:up] * (jy - top) + [:left] * across + [:down] * (bottom - top) + stop.(:turn_right) +
                 [:up] * (bottom - top) + [:right] * across + [:down] * (bottom - top) + stop.(:turn_left) + [:up] * (bottom - jy))
  hush = cmds { johnny_hop; say "Soldado: ¡Cállate de una vez!" }
  ev[JOHNNY_T] = event(JOHNNY_T, "Johnny Golpes(5,30)", jx, jy, [page, page(graphic: "trainer_GENOMESOLDIER", dir: 4, switch: SW_TORTURE_DONE),
                                                                page(graphic: "trainer_GENOMESOLDIER", dir: 4, switch: SW_CELL_CALL, route: patrol, speed: 2, freq: 6, list: hush),
                                                             page(graphic: "trainer_GENOMESOLDIER", dir: 4, switch: SW_TORTURE2),   # (en la segunda tortura, quieto en
                                                             page(graphic: "genome_down", dir: 2, switch: SW_JOHNNY_KO, step_anime: true, dir_fix: true, through: true),   # (en el suelo,
                                                             page(switch: SW_JOHNNY_OUT, through: true),
                                                             page(switch: SW_JOHNNY_SHOP, through: true)])   #   vestido: el Ninja; tras la fuga, en el aseo) (en la segunda tortura, quieto en su puesto: ni se cuela en el arrastre ni salta al
  #                                                                       despertar Snake, con la foto desenfocada fija; en el aseo, no esta)
  # la segunda tortura (MGS1, cap. 16): un minuto despues de la llamada (en el menu no cuenta), Johnny recibe el aviso por radio: se para,
  # se vuelve hacia Snake y se lo dice. A negro: Snake, atado otra vez a la maquina (SW_TORTURE2), y Ocelot delante de el, mirandole, como
  # acabo la primera. Como entonces, despierta del negro a la sala desenfocada y en el tono de los recuerdos, pestaneando, pero enseguida
  # enfoca; Ocelot le repite las reglas (hasta "no hay continuacion") y le cuenta sus batallitas, y va a su ordenador. La tortura (si
  # muere, GAME OVER y otra vez); lo que le cuenta de Rusia y a rastras a la celda; despierta en el catre y le llama el Coronel: Naomi y
  # la charla de Big Boss, Gray Fox y los genes
  ev[TORT2_T] = event(TORT2_T, "Segunda tortura", 0, 0, [page,
    page(switch: SW_CELL_CALL, trigger: 4, list: cmds { wait TORT2_WAIT; self_switch "C", true }),
    page(self_sw: "C", trigger: 3, list: cmds {
      script "#{ev_(JOHNNY_T)}.lock"                               # (para la ronda y se vuelve hacia Snake)
      wait 10; script "MGTalkHop.reset"; johnny_hop
      say "Soldado: ¡Snake! Llegó el momento. Ocelot te llama."
      script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 30)"; wait 34
      # (en negro: Johnny, quieto en su puesto hasta acabar; Snake, a la maquina, y Ocelot, delante. Si muere ahi, vuelve a ella)
      script "e = #{ev_(JOHNNY_T)}; e.unlock; e.moveto(#{jx}, #{jy}); e.turn_left"
      switch SW_TORTURE2, true; wait 2                              # (el mapa se refresca al fotograma siguiente: su pagina, y despues, a su sitio)
      script "o = #{ev_(OCELOT_T)}; o.moveto(#{mx}, #{my + 2}); o.turn_up; p = $game_player; p.moveto(#{mx}, #{my}); p.center(#{mx}, #{my}); " \
             "#{tied}; MGScene.frame(#{SNAKE_T}, 1); $PokemonGlobal.mg_entrance = [#{TORTURA}, #{mx}, #{my}, 2]"   # (los ojos cerrados)
      wait 10; script "MGFlash.wake(2.0)"; wait 10                 # (del negro, desenfocado: pestanea y enseguida enfoca)
      BLINK.each { |k, w| script "MGScene.frame(#{SNAKE_T}, #{k})"; wait w }
      wait 10; script "MGFlash.focus(1.0)"
      BLINK.each { |k, w| script "MGScene.frame(#{SNAKE_T}, #{k})"; wait w }
      # (guion 3700-3706: Ocelot le vuelve a explicar el interrogatorio, con sus batallitas; las reglas, las de la primera: MGS1)
      say "Ocelot: Okay. Te lo diré una vez más."
      say "Ocelot: Si pulsas el botón A repetidamente, puedes restaurar tu vida."
      say "Ocelot: Si quieres rendirte, pulsa el botón B."
      say "Ocelot: Cuando tu vida llegue a cero, la partida se acabó."
      say "Ocelot: Y no hay continuación, amigo."
      say "Ocelot: Yo he luchado en Afganistán, Mozambique, Eritrea y el Chad. Entre las guerrillas muyahidines me conocían y temían como Shalashaska."
      say "Ocelot: Fui entrenado por la GRU rusa. No soy un Caterpie de la KGB. Para mí esto no es tortura, es un deporte."
      say "Snake: Sois todos un montón de sádicos."
      say "Ocelot: No me confundas con esos idiotas en uniforme. ¿Qué... empezamos ya?"
      script "#{ev_(OCELOT_T)}.turn_down; MGDetour.walk(#{ev_(OCELOT_T)}, #{cx}, #{cy + 1}, 2); #{ev_(OCELOT_T)}.turn_up"; wait 10   # (despacio, al ordenador)
      self_switch "T", true
    }),
    page(self_sw: "T", trigger: 3, list: cmds {
      script "#{tied}; MGScene.frame(#{SNAKE_T}, 0); o = #{ev_(OCELOT_T)}; o.moveto(#{cx}, #{cy + 1}); o.turn_up"   # (tambien tras un GAME OVER)
      wait 30
      say "Ocelot: Okay. Allá vamos."
      script "MGTorture.session"
      if_else("MGTorture.result == :dead", proc { self_switch "G", true }, proc {
        if_else("MGTorture.result == :submitted", proc {
          say "Snake: Has... has vencido..."
          script to_snake
          say "Ocelot: ¿Tienes bastante? Eres humano después de todo. La tortura acabará como te prometí. Pero a cambio me quedaré con la mujer."
        }, proc {
          script to_snake
          say "Ocelot: Eres un tipo muy fuerte. Bien, creo que has tenido bastante."
        })
        # (guion 3712-3725)
        say "Ocelot: Vivimos en una época triste. Imperialismo, totalitarismo, perestroika... La Rusia del siglo XX tuvo muchos problemas, pero al menos tenía una ideología. Rusia hoy no tiene nada."
        say "Snake: Se debaten entre la libertad y el orden. Y con ese tipo de lucha, ha nacido un nuevo espíritu de nacionalismo."
        say "Ocelot: El jefe tiene un buen y poderoso amigo en el gobierno ruso. Actualmente ese hombre es el jefe de la Spetsnaz. Y ha aceptado adquirir este nuevo sistema de armas nucleares. El Hind fue sólo una entrega inicial."
        say "Snake: O sea, ¿estás ahí por dinero?"
        say "Ocelot: No necesito dinero. Quiero que Rusia renazca... Para liderar un nuevo orden mundial."
        drag_to_cell(mx, my)
        self_switch "A", true
        wake_on_cot                                                # (MGS1: "despierta mucho despues, en el mismo lugar")
        wait 20; script "MGTalkHop.reset"
        script 'MGCodec.call(:campbell, "140.85")'
        NAOMI_CALL.each do |l|
          next if_script("$game_switches[#{MGTORTURE_SUBMIT}]") { SUBMITTED.each { |m| say m } } if l == :submitted
          next script("pbBGMPlay('Enclosure')") if l == :enclosure
          l == :massage ? if_script("MGRumble.available?") { MASSAGE.each { |m| m == :rumble ? script("MGRumble.massage") : say(m) } } : say(l)
        end
        script "MGCodec.close"
        switch SW_TORTURE2, false; switch SW_TORTURE2_DONE, true   # (y Johnny, otra vez de ronda)
      })
    }),
    page(self_sw: "G", trigger: 3, list: cmds { self_switch "G", false; script "pbStartOver(true)" }),   # (T sigue: la tortura otra vez)
    page(self_sw: "A")])
  # la visita de Otacon (MGS1, cap. 17, guion 3895-3950): medio minuto despues de la llamada de Naomi, a Johnny le duele el estomago y se va
  # corriendo al aseo (por la puerta doble, a la sala de tortura). La puerta doble se abre sola: Otacon, con el camuflaje optico, llega
  # a la celda, junto a su puerta; Snake va hacia el. Otacon se hace visible: Snake le agarra; le da el Ketchup, unas
  # raciones, la tarjeta de nivel 6 y el pañuelo de Wolf. Se oye la puerta del aseo: Otacon se pone el camuflaje y se va, y Johnny vuelve
  # despacio a su ronda. Del guion, a falta de las capturas del autor
  ota = ->(on) { "#{ev_(OTA_T)}.opacity = #{on ? 50 : 255}" }      # (el camuflaje optico: casi transparente, como en el laboratorio)
  dx, dy = TP["cell_door"]; ox, oy = dx, dy                         # (Otacon, pegado a la puerta de la celda: se le ve por la mirilla; Snake,
                                                                    #   dentro, frente a el)
  gx, gy = TP["liquid_door"][0] + 1, TP["liquid_door"][1]           # (la hoja derecha de la puerta doble: por ella van y vienen)
  ev[OTA_T] = event(OTA_T, "Otacon", 0, 0, [page])
  ev[VISIT_T] = event(VISIT_T, "Visita de Otacon", 0, 0, [page,
    page(switch: SW_TORTURE2_DONE, trigger: 4, list: cmds { wait VISIT_WAIT; self_switch "C", true }),
    page(self_sw: "C", trigger: 3, list: cmds {
      script "MGTalkHop.cast({ 'Otacon' => #{OTA_T}, 'Voz' => #{OTA_T}, 'Soldado' => #{JOHNNY_T} })"
      script "#{ev_(JOHNNY_T)}.lock"; wait 10; johnny_hop
      say "Soldado: ¡Agh! ¡¡¡Oooooohhhh!!! ¡Mi estómago! ¡Mierda!"
      # (sale corriendo, con las manos en la barriga, por la puerta doble; Snake se queda mirando)
      script "e = #{ev_(JOHNNY_T)}; MGDetour.walk(e, #{gx}, #{gy + 1}, 5); e.turn_up"
      se "Door enter"; move_nowait LEAF_L, OPEN_LEAF; move LEAF_R, OPEN_LEAF
      move JOHNNY_T, [:through_on, [:speed, 5], :up, :up]
      switch SW_JOHNNY_OUT, true; script "#{ev_(JOHNNY_T)}.unlock"
      se "Door exit"; move_nowait LEAF_L, CLOSE_LEAF; move LEAF_R, CLOSE_LEAF
      wait 50
      # (la puerta doble se abre sola: Otacon, invisible, va a la puerta de la celda)
      se "Door enter"; move_nowait LEAF_L, OPEN_LEAF; move LEAF_R, OPEN_LEAF
      script "MGScene.show(#{OTA_T}, 'otacon', #{gx}, #{gy - 1}, 2); e = #{ev_(OTA_T)}; e.through = true; #{ota.(true)}"
      script "MGDetour.walk(#{ev_(OTA_T)}, #{ox}, #{oy}, 3); #{ev_(OTA_T)}.turn_down"
      se "Door exit"; move_nowait LEAF_L, CLOSE_LEAF; move LEAF_R, CLOSE_LEAF
      script "MGTalkHop.hop(#{OTA_T})"
      say "Voz: ¡Ey! ¡Ey, aquí!"
      script "p = $game_player; MGDetour.walk(p, #{ox}, #{dy + 1}, 4); p.mg_set_crouch(false); p.turn_up"   # (Snake, a la puerta; si estaba gateando, de pie)
      say "Snake: ¿Qué pasa?"
      se "Vs flash"; move OTA_T, [[:opacity, 130], [:wait, 4], [:opacity, 200], [:wait, 4], [:opacity, 255]]   # (se quita el camuflaje)
      say "Otacon: ¡Soy yo!"
      say "Snake: ¡Otacon!"
      say "Otacon: ¡Uau! ¡Te han capturado!"
      script "$game_player.jump(0, 0); $game_screen.start_shake(3, 16, 8)"   # (le agarra)
      say "Snake: ¡Venga! ¡Sácame de aquí!"
      say "Otacon: ¡Suéltame! ¡Me duele!"
      say "Snake: ¡Rápido!"
      say "Otacon: ¿Es así como sueles pedir un favor? ¡Suéltame! ...¡Agh! Es como una jaula sucia. ¡Vaya peste!"
      move -1, [:turn_left]; wait 10
      say "Snake: Mira a ese hombre."
      move OTA_T, [:left, :left, :turn_down]                           # (se aparta dos casillas a la izquierda por el pie del cristal, tapado
      say "Otacon: ¡Eh! ¡Es el Jefe DARPA!"                                 #   por el: glass_base, tortura_blocks.py), a mirar el rincon
      move OTA_T, [:right, :right, :turn_down]; wait 4                 # (y vuelve a la puerta)
      move -1, [:turn_up]; wait 6
      say "Snake: Si no te das prisa y me sacas de aquí ahora, acabaré tendido junto a él."
      say "Otacon: ¡Esos bastardos! Este cerrojo no se abrirá con una tarjeta. Abre con la llave que llevan los soldados."
      say "Snake: ¿Qué haces tú aquí entonces?"
      say "Otacon: Eh... Pensaba que tendrías hambre."
      script "pbReceiveItem(:KETCHUP); pbReceiveItem(:SUPERPOTION, 3)"
      say "Otacon: Si necesitas comida, te traeré más más tarde. También tengo esta tarjeta de nivel 6. Con ella podrás salir de esta sala de tortura."
      script "pbReceiveItem(:KEYCARD6)"
      say "Otacon: Toma, coge esto."
      script "pbReceiveItem(:WOLFSCARF)"
      say "Snake: ¿Qué es esto?"
      say "Otacon: Es un pañuelo. Me lo dio la misma Sniper Wolf."
      say "Snake: ¿Por qué?"
      say "Otacon: No sé por qué, pero ella me trata bien."
      say "Snake: Eso me suena al síndrome de Estocolmo."
      say "Otacon: Me encargaba aquí de los Mightyena. Cuando llegaron los terroristas, pensaban acabar con todos. Pero Sniper Wolf lo impidió. Incluso me dejaba alimentarlos a veces. A ella le gustan. Debe de ser una buena persona. No le hagas daño."
      say "Snake: ¡Despierta, idiota! ¡Ella es la que le disparó a Meryl!"
      say "Otacon: Bien, no puedo hacer más."
      say "Snake: ¡Piensan lanzar una bomba nuclear! ¡Y debo impedírselo!"
      say "Otacon: Para eso tendrás que pasar por la Torre de Comunicaciones."
      say "Snake: Primero tienes que sacarme de aquí."
      say "Otacon: ¡Hago... todo lo que puedo!"
      say "Snake: El guarda tiene la llave. Tendrás que deshacerte de él."
      say "Otacon: ¡Tú bromeas! ¡No soy un soldado! ¡Yo no sé cargarme a nadie!"
      say "Snake: ¡Pues debes!"
      say "Otacon: ¡Me matarán!"
      script "pbSEPlay('Door exit', 60)"; wait 10                   # (la puerta del aseo, a lo lejos)
      say "Otacon: ¡Cielos!... Está regresando."
      se "Vs flash"; script ota.(true)                               # (el camuflaje, y se va corriendo)
      say "Snake: ¡Espera!"
      se "Door enter"; move_nowait LEAF_L, OPEN_LEAF; move LEAF_R, OPEN_LEAF
      script "MGDetour.walk(#{ev_(OTA_T)}, #{gx}, #{gy - 1}, 5); MGScene.hide(#{OTA_T})"
      # (y Johnny vuelve despacio a su puesto, junto a la celda)
      script "e = #{ev_(JOHNNY_T)}; e.moveto(#{gx}, #{gy - 1})"; switch SW_JOHNNY_OUT, false; wait 2   # (su pagina de ronda, ya puesta: si
      script "e = #{ev_(JOHNNY_T)}; e.lock; e.through = true; MGDetour.walk(e, #{gx}, #{gy + 1}, 2)"   #   no, le quitaba el paso por la puerta)
      se "Door exit"; move_nowait LEAF_L, CLOSE_LEAF; move LEAF_R, CLOSE_LEAF
      script "e = #{ev_(JOHNNY_T)}; MGDetour.walk(e, #{jx}, #{jy}, 2); e.through = false; e.turn_left; e.unlock; e.instance_variable_set(:@move_route_index, 0)"
      switch SW_OTACON_VISIT, true; self_switch "A", true
    }),
    page(self_sw: "A")])

  # la fuga de la celda (MGS1, cap. 17), tras la visita de Otacon (MGCell, tortura.rb), de tres maneras:
  #   - el Ketchup (usado en la celda): Snake se tumba en su "charco de sangre"; Johnny lo ve, entra, Snake se levanta de un salto y,
  #     cara a cara, Snake puede noquearle a golpes en unos segundos; si no, a Johnny le vuelve el dolor de estomago y se va corriendo al
  #     aseo. Las dos, la celda abierta
  #   - escondido bajo el catre un rato (la pista de Naomi: "¿Por que no intentas desaparecer?"): Johnny no le ve, entra a buscarle,
  #     Snake sale y lo mismo
  #   - tres minutos en la celda: el Ninja deja a Johnny en el suelo y abre la celda
  done = page(switch: SW_CELL_DOOR)                                 # (ya fuera: nada)
  ketchup_g = File.exist?("game/Graphics/Characters/mancha_ketchup.png") ? "mancha_ketchup" : ""   # (tools/otacon_mancha.py)
  ev[STAIN_T] = event(STAIN_T, "Charco", 0, 0, [page, page(graphic: ketchup_g, dir: 2, switch: SW_KETCHUP, through: true)])
  ev[KETCH_T] = event(KETCH_T, "Fuga con ketchup", 0, 0, [page,
    page(self_sw: "K", trigger: 3, list: cmds {
      script "MGTalkHop.cast({ 'Soldado' => #{JOHNNY_T} })"
      script "p = $game_player; p.mg_set_crouch(true); p.turn_down; #{ev_(STAIN_T)}.moveto(p.x, p.y + 1)"   # (se tumba; el charco, debajo)
      script "pbSEPlay('Anim/PRSFX- Sludge Bomb1', 50, 130)"; switch SW_KETCHUP, true; wait 2   # (su pagina, ya puesta: si no, la
                                                                   #   devolvia al tamano pequeno)
      move STAIN_T, [[:wait, 4], :turn_left, [:wait, 5], :turn_right, [:wait, 6], :turn_up]   # (y crece)
      wait 30
      script "e = MGCell.johnny; e.lock; e.turn_toward_player; MGScene.alert(#{JOHNNY_T})"; wait 10
      say "Soldado: ¡¡¡Qué demonios!!!"
      johnny_into_cell
      script "MGCell.face_off"; wait 10
      say "Soldado: ¡Eh! ¡Eh, tú! ¿Estás...?"
      script "p = $game_player; p.mg_set_crouch(false); p.jump(0, 0); MGCell.face_off"; wait 16   # (se levanta de un salto)
      say "Soldado: ¡¿Qué...?! ¡Era un truco!"
      johnny_ko_or_runs
      self_switch "K", false
    }), done])
  ev[HIDE_T] = event(HIDE_T, "Fuga escondido", 0, 0, [page,
    page(switch: SW_OTACON_VISIT, trigger: 4, list: cmds { wait 10; if_script("MGCell.hidden_long?") { self_switch "H", true } }),
    page(self_sw: "H", trigger: 3, list: cmds {
      script "MGTalkHop.cast({ 'Soldado' => #{JOHNNY_T} })"
      script "e = MGCell.johnny; e.lock; $scene.spriteset.addUserAnimation(MGGuard::QUESTION_ANIMATION_ID, e.x, e.y, true, 3)"; wait 20
      say "Soldado: ¿Eh? ¿Dónde se ha metido...?"
      cx, cy = TP["cell"][0] + 3, TP["cell"][1] + 2                  # (al centro de la celda, a buscarle)
      johnny_into_cell("#{cx}, #{cy}")
      move JOHNNY_T, [:turn_left, [:wait, 12], :turn_right, [:wait, 12], :turn_down, [:wait, 8]]
      say "Soldado: ¡No puede ser! ¿Se ha escapado?"
      # (Snake sale de debajo del catre, hacia el lado de la celda, y se levanta)
      script "p = $game_player; MGDetour.walk(p, #{TP["cot"][0] - 1}, #{TP["cot"][1]}, 3); p.mg_set_crouch(false); MGCell.face_off"
      script "MGScene.alert(#{JOHNNY_T})"; wait 16
      script "MGDetour.walk(MGCell.johnny, *MGCell.beside, 4); MGCell.face_off"   # (va a por el)
      say "Soldado: ¡Ahí estás! ¡Quieto!"
      johnny_ko_or_runs
      self_switch "H", false
    }), done])
  ev[NINJA_ACT] = event(NINJA_ACT, "Ninja", 0, 0, [page])
  ev[NINJA_T] = event(NINJA_T, "Fuga Ninja", 0, 0, [page,
    page(switch: SW_OTACON_VISIT, trigger: 4, list: cmds { wait NINJA_WAIT; self_switch "N", true }),
    page(self_sw: "N", trigger: 3, list: cmds {
      script "MGTalkHop.cast({ 'Soldado' => #{JOHNNY_T} })"
      script "e = MGCell.johnny; e.lock; MGDetour.walk(e, #{jx}, #{jy}, 3); e.turn_left"   # (en su puesto, mirando a la celda)
      script "MGScene.show(#{NINJA_ACT}, 'ninja', #{jx}, #{jy + 1}, 8); n = #{ev_(NINJA_ACT)}; n.through = true; n.opacity = 10"   # (detras)
      wait 30; se "Vs flash"; move NINJA_ACT, [[:opacity, 120], [:wait, 4], [:opacity, 200], [:wait, 4], [:opacity, 255]]   # (se hace visible)
      script "#{ev_(JOHNNY_T)}.turn_down"; johnny_hop
      say "Soldado: ¿Q-quién anda ahí...?"
      script "pbSEPlay('Vs sword'); $game_screen.start_flash(Color.new(255, 255, 255, 200), 6); $game_screen.start_shake(5, 20, 8); MGRumble.pulse(300, 0.8)"
      switch SW_JOHNNY_KO, true; wait 30                           # (y cae)
      dx, dy = TP["cell_door"]
      script "n = #{ev_(NINJA_ACT)}; MGDetour.walk(n, #{dx}, #{dy - 1}, 4); n.turn_down"
      se "Door enter"; move CELL_T, OPEN_LEAF                      # (abre la celda)
      wait 20; whisper "Snake", "...¿El Ninja?"
      se "Vs flash"; script "#{ev_(NINJA_ACT)}.opacity = 10"          # (el camuflaje, y se va)
      gx, gy = TP["liquid_door"][0] + 1, TP["liquid_door"][1]
      script "MGDetour.walk(#{ev_(NINJA_ACT)}, #{gx}, #{gy + 1}, 5)"
      se "Door enter"; move_nowait LEAF_L, OPEN_LEAF; move LEAF_R, OPEN_LEAF
      script "MGDetour.walk(#{ev_(NINJA_ACT)}, #{gx}, #{gy - 1}, 5); MGScene.hide(#{NINJA_ACT})"
      se "Door exit"; move_nowait LEAF_L, CLOSE_LEAF; move LEAF_R, CLOSE_LEAF
      switch SW_CELL_DOOR, true
      self_switch "N", false; self_switch "D", true                 # (D: ha sido el Ninja: las llamadas de despues, pausa.rb)
    }), done])
  ev[CELL_T] = event(CELL_T, "Puerta de celda", *TP["cell_door"], [page(graphic: "door_cell", dir: 2, list: cmds { se "MGS doorbuzz"; say "Está cerrada con llave." }),
                                                         page(graphic: "door_cell", dir: 8, switch: SW_CELL_DOOR, through: true)])
  # el catre de la celda: punto de descanso (docs/descansos.md; sin Vial extra), pero solo con el equipo recuperado (sin el, Snake no descansa)
  rest = cmds { if_else("MGGear.taken?", proc { whisper "Snake", "Ahora no es momento de descansar... Primero, mi equipo." }, proc { script "MGVial.rest" }) }
  [10, 11].each_with_index { |id, k| ev[id] = event(id, "Catre", TP["cot"][0] + k, TP["cot"][1], [page(list: rest)]) }
  ev
end
def ev_(id) = "$game_map.events[#{id}]"
