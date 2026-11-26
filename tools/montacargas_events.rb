# Eventos del montacargas (MGS1, cap. 21 "El espiritu del cuervo"; boceto aprobado: work/planos/montacargas_plano.py), de
# tools/blocks/montacargas_blocks.py. Lo de los ascensores (la barandilla, el viaje, la llegada) lo hace montacargas.rb (MGCargo):
#   - Piso 1 (117): se entra por la puerta corredera del alto horno (abajo). La primera vez el ascensor 1 no esta (Otacon: "No ha llegado
#     aun... tendras que esperar") y sube por el pozo al rato. Con A en su panel arranca mientras Snake va al centro.
#   - La bajada (118): la primera vez, ya bajando, saltan a la plataforma cuatro soldados pesados (uno por la izquierda, otro por la derecha
#     y dos por abajo: el autor), dos combates dobles seguidos; en la del ascensor 2, los cuervos y la llamada de Miller.
#   - Piso 2 (119): llega el ascensor 1; el pasillo; la sala en U del ascensor 2, con Voltorb y Electrode enterrados (la Claymore del
#     original) y un objeto camuflado.
#   - Piso 3 (120): escarchado; la carpa medica del descanso de antes de Raven (dentro, el mapa 121: la de la Torre B) y la puerta 6 al
#     almacen de Raven (mapa 122): la corredera helada, de nivel 6 (MGGate).
# Los dos montacargas van en los dos sentidos (mas adelante, con la llave PAL, se vuelve a subir).
require_relative "evlib"
require_relative "hangar_events"          # item_ball, buried_voltorb, buried_item
require_relative "torreB_events"          # carpa_events
MONTA1, MONTA_BAJADA, MONTA2, MONTA3, MONTA_CARPA, ALMACEN_RAVEN = 117, 118, 119, 120, 121, 122
MP = JSON.parse(File.read("work/blocks/montacargas_points.json"))
SW_MONTA_AMBUSH = 233                     # los cuatro soldados del montacargas, vencidos
SW_MONTA_CROWS = 234                      # la bajada del ascensor 2, hecha (los cuervos y la llamada de Miller)
SW_MILLER_FOXDIE, SW_NAOMI_CALL = 267, 269  # las llamadas de FoxDie (Miller, al subir) y de Naomi (al bajar con la llave caliente), hechas

# el panel de un ascensor (sus dos casillas de abajo: se le da a A desde delante)
def cargo_panel(ev, id, x, y, list = nil, pages: nil)
  [x, x + 1].each_with_index { |cx, i| ev[id + i] = event(id + i, "Panel del montacargas", cx, y + 1, pages ? dup(pages) : [page(list: list)]) }
end

def monta1_events
  ev = {}
  MP["p1"]["exit"].each_with_index do |(x, y), i|                  # salida: la puerta corredera del alto horno (abierta: se cierra tras el)
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { script "MGGate.arrive(115)"; door_exit 115, 24 + x, 5, 2 })])
  end
  ev[10] = event(10, "Llegada", 0, 0, [page(trigger: 3, list: cmds {   # la primera vez: no ha llegado (MGS1, los textos del juego: cd1_radio.txt)
    wait 20
    script 'MGCodec.call(:otacon, "141.12")'
    say "Otacon: Si bajas en ese montacargas, acabarás llegando a la base subterránea de Metal Gear."
    say "Otacon: Está conectado para subir y bajar automáticamente entre el alto horno y la base subterránea de mantenimiento."
    say "Otacon: No ha llegado aún... tendrás que esperar."
    script "MGCodec.close; MGCargo.summon"                         # (sube por el pozo al rato: mientras, Snake se mueve)
    self_switch "A", true
  }), page(self_sw: "A")])
  ev[11] = item_ball(11, 2, 5, ":ULTRABALL", 2)                     # (MGS1: municion mientras se espera, a la izquierda)
  cargo_panel(ev, 30, *MP["p1"]["console"], cmds { script "MGCargo.depart(1)" })   # el ascensor 1 (la primera vez, en la bajada, la emboscada)
  ev
end

def bajada_events
  ev = {}
  foes = { 1 => [[-1, 10], [3, 10], 6], 2 => [[19, 10], [15, 10], 4],   # los cuatro soldados (el autor: ya bajando, saltan a la plataforma uno
           3 => [[5, 17], [5, 13], 8], 4 => [[13, 17], [13, 13], 8] }    #   por la izquierda, otro por la derecha y dos por abajo): de donde
  foes.each_key { |id| ev[id] = event(id, "Soldado", 0, 0, [page(through: true)]) }   #   saltan (fuera de la pantalla), donde caen y hacia
  #                                                                   donde miran
  near = { 1 => [:right] * 4 + [:up, :turn_right], 3 => [:up, :up, :right, :right, :turn_right],   # luego se acercan a Snake (en el centro,
           2 => [:left] * 4 + [:up, :turn_left], 4 => [:up, :up, :left, :left, :turn_left] }       #   9,10): primero los dos de la izquierda y
  nudge = { 1 => -8, 3 => -8, 2 => 8, 4 => 8 }                     #   luego los de la derecha (el autor); caidos, un poco hacia fuera
  battle = ->(a, b, na, nb, shout) {                                # un combate doble de pesados (si queda un Pokemon, 1 contra 2); perdido: GAME
    proc {                                                          #   OVER y otra vez desde el panel del piso 1
      script "MGTalkHop.hop(#{a})"; say "Soldado: #{shout}"
      script "MGTags.foes = [#{a}, #{b}].map { |i| $game_map.events[i] }; setBattleRule('1v2') if !pbCanDoubleBattle?"
      if_else("TrainerBattle.start(:GENOMESOLDIER, #{na.inspect}, :GENOMESOLDIER, #{nb.inspect})", proc {
        script [a, b].map { |i| "MGScene.down(#{i}, 'genome_down_pesado', #{nudge[i]})" }.join("; ")
        wait 30; script "MGScene.vanish([#{a}, #{b}], 0.8)"
      }, proc { script "MGGenome.battle = nil; MGTalkHop.reset; MGCargo.cancel"; exit_event })
    }
  }
  ev[10] = zone_call(10, "Emboscada", "MGCargo.lift == 1 && MGCargo.down? && !$game_switches[#{SW_MONTA_AMBUSH}]", cmds {
    wait 30                                                         # (ya se ve bajar; y saltan)
    script foes.map { |id, ((fx, fy), (x, y), d)|                   # (entran ya en el aire, desde fuera de la pantalla: si no, se veian un
      "MGScene.show(#{id}, 'trainer_GENOMESOLDIER_pesado', #{x}, #{y}, #{d}); $game_map.events[#{id}].instance_variable_set(:@real_x, #{fx * 128}); " \
      "$game_map.events[#{id}].instance_variable_set(:@real_y, #{fy * 128})" }.join("; ")   #   instante quietos sobre el pozo: el autor)
    script "MGFly.go({ #{foes.map { |id, (_, (x, y), _)| "#{id} => [#{x}, #{y}]" }.join(', ')} }, 1.0, arc: 1.3, face: false)"
    script "MGScene.alert(#{foes.keys.join(', ')})"; wait 16
    script "MGGenome.battle = 'pesado'"
    [[1, 3, 4, "Eco 2", "Foxtrot 2", "¡Ahí está! ¡No dejéis que llegue abajo!"], [2, 4, 6, "Golf 2", "Hotel 2", "¡Aún quedamos nosotros!"]].each do |a, b, look, na, nb, shout|
      [a, b].each { |i| move_nowait i, [:through_on, [:speed, 4]] + near[i] }   # (se acercan y Snake se vuelve hacia ellos)
      script "$game_player.turn_#{look == 4 ? 'left' : 'right'}"
      wait_moves; wait 6
      instance_exec(&battle.(a, b, na, nb, shout))
    end
    script "MGGenome.battle = nil; $game_switches[#{SW_MONTA_AMBUSH}] = true"
    self_switch "A", true
  })
  ev[11] = zone_call(11, "Llamada de Miller", "MGCargo.lift == 2 && MGCargo.down? && !$game_switches[#{SW_MONTA_CROWS}] && MGCargo.elapsed > 6", cmds {
    script 'MGCodec.call(:miller, "141.80")'                        # (MGS1, cap. 21: en la segunda bajada; los textos del juego: cd1_radio.txt,
    say "Miller: Hay muchos Pokémon cuervo por aquí... Los esquimales y otros pueblos nativos los veneraban como dioses creadores."   #   adaptados;
    say "Miller: Y hay quien dice que pueden predecir la muerte. Un poeta inglés escribió sobre ello hace cuatro siglos."   #   empieza por los cuervos)
    say "Snake: Master, eso es bastante lúgubre."
    say "Miller: Por cierto... Tengo algo que decirle acerca de Naomi Hunter."
    say "Snake: ¿Qué pasa con ella?"
    say "Miller: ¿Es segura esta conversación?"
    say "Snake: Tranquilo. El monitor está apagado."
    say "Snake: ¿Qué pasa?"
    say "Miller: Yo estaba en el FBI también."
    say "Snake: No lo sabía. ¿Qué pretende decirme?"
    say "Miller: La historia de la Dra. Hunter sobre su pasado... que su abuelo era un secretario auxiliar de Hoover en el FBI..."
    say "Miller: Y lo de que luego se dedicó a investigar a la Mafia en Nueva York..."
    say "Snake: ¿Sí, qué pasa con eso?"
    say "Miller: Era todo una mentira."
    say "Snake: ¿Qué está diciendo?"
    say "Miller: Es algo que me preocupa. ¿Por qué debe de estar mintiendo? ¡Quizás sea una espía!"
    say "Snake: Es ridículo."
    say "Miller: Venga. Incluso un estudiante de primaria se daría cuenta. El jefe del FBI en aquella época, Edgar Hoover... era un conocido racista."
    say "Miller: ¿Y no dijo Naomi que su padre era japonés? En aquel entonces no había un solo investigador asiático."
    say "Miller: Además, en los años 50 las operaciones secretas contra la Mafia todavía no habían empezado. Lo hicieron en 1960... en Chicago, no en Nueva York."
    say "Miller: Mejor que tenga cuidado. El jefe y el presidente han muerto misteriosamente, ese Ninja... ocurren demasiadas cosas extrañas."
    say "Snake: ¿Está diciendo que Naomi puede estar detrás?"
    say "Miller: No lo sé. O está detrás o trabaja para los terroristas."
    say "Snake: ...¿Será posible?"
    say "Miller: Si descubro algo, le llamaré. Mientras tanto... ¡Tenga cuidado!"
    script "MGCodec.close; $game_switches[#{SW_MONTA_CROWS}] = true"
    self_switch "A", true
  })
  # MGS1, cap. 23 (el guion en castellano, resumido): con la llave fria ya metida (la segunda terminal), al subir hacia el horno, Miller habla de
  # FoxDie y el Coronel confirma que ha arrestado a Naomi; y al volver a bajar con la llave caliente, la llamada de Naomi, que corta el Coronel
  ev[12] = zone_call(12, "Llamada de Miller: FoxDie", "!MGCargo.down? && MGCargo.elapsed > 3 && $game_switches[257] && !$game_switches[258] && !$game_switches[#{SW_MILLER_FOXDIE}]", cmds {
    script 'MGCodec.call(:miller, "141.80")'
    say "Miller: Snake, es sobre Naomi Hunter. Apague su monitor: no quiero que lo oiga el Coronel."
    say "Snake: Ya está. Adelante."
    say "Miller: Un amigo del Pentágono me ha hablado de una nueva arma para asesinar. ¿Le suena algo llamado FoxDie?"
    say "Snake: ...Liquid y los suyos hablaban de eso."
    say "Miller: Es un virus que ataca a personas concretas. Y mata simulando un ataque al corazón."
    say "Snake: Como el presidente de ArmsTech... y el Jefe DARPA."
    say "Miller: Exacto. Haga memoria, Snake: ¿Naomi le puso alguna inyección?"
    say "Snake: ...Las nanomáquinas."
    say "Miller: Pudo hacerlo. Lo que no sé es por qué."
    say "Snake: Se lo preguntaré al Coronel. Coronel, ¿hay noticias de Naomi?"
    say "Campbell: La he puesto bajo arresto. Enviaba mensajes codificados a la base. No quería creerlo, pero trabaja con los terroristas."
    say "Snake: ¿Está seguro?"
    say "Campbell: Lo siento, Snake. Ahora la están interrogando."
    say "Snake: Llámeme si descubre algo."
    say "Miller: Entonces es verdad... La vacuna de FoxDie tiene que estar por aquí. Y usted podría estar infectado."
    say "Snake: Ahora tengo cosas más importantes en las que pensar. Que se encargue el Coronel."
    script "MGCodec.close"
    switch SW_MILLER_FOXDIE, true; self_switch "A", true
  })
  ev[13] = zone_call(13, "Llamada de Naomi", "MGCargo.down? && MGCargo.elapsed > 3 && $game_switches[#{SW_MILLER_FOXDIE}] && !$game_switches[258] && !$game_switches[#{SW_NAOMI_CALL}]", cmds {
    script 'MGCodec.call(:naomi, "140.85")'
    say "Naomi: Snake, ¿me oyes? Soy Naomi."
    say "Snake: ¡Naomi! ¿Qué diablos...?"
    say "Naomi: Campbell y los demás están ocupados... Te llamo desde otro códec."
    say "Snake: Naomi... ¿es verdad lo que dice el Coronel?"
    say "Naomi: ...Sí. Pero no todo lo que te dije era mentira."
    say "Snake: ¿Quién eres?"
    script "pbMEPlay('Enclosure')"                                   # (aqui empieza "Enclosure", como en MGS1: el autor; una vez, sin
    #                                                                   bucle: si la llamada acaba antes, se corta, abajo)
    say "Naomi: No tengo ni idea. No sé mi nombre de verdad, ni cómo eran mis padres: compré mi identidad. Pero lo de la genética era cierto."
    say "Snake: Porque querías saber quién eras."
    say "Naomi: Exacto. De dónde venía, mi edad, mi raza... todo. Me encontraron en Rodesia, en los años ochenta. Una huerfanita cualquiera."
    say "Snake: ¿Rodesia? ¿Lo que ahora es Zimbabue?"
    say "Naomi: Sí. Fue de Inglaterra hasta 1965, y allí trabajaban muchos indios. Quizá de ahí venga el color de mi piel... ni de eso estoy segura."
    say "Snake: Te preocupa demasiado el pasado. ¿No te basta con saber quién eres ahora?"
    say "Naomi: ¿Y por qué debería? Nadie ha intentado entenderme. Estuve sola mucho tiempo... hasta que encontré a mi hermano. Y a él."
    say "Snake: ¿Tu hermano?"
    say "Naomi: Frank Jaeger. Era un soldado joven cuando me recogió, cerca del río Zambeze. Yo estaba medio muerta de hambre y compartió sus raciones conmigo."
    say "Naomi: Frank Jaeger, el hombre al que tú destrozaste, era mi hermano. Mi única familia."
    say "Snake: No... ¿Gray Fox?"
    say "Naomi: Sobrevivimos juntos a aquel infierno. Él me protegió. Es lo único que me une a mi pasado."
    say "Snake: ¿Y él te llevó a América?"
    say "Naomi: No. Yo estaba en Mozambique cuando llegó él."
    say "Snake: ¿Él? ...¿Big Boss?"
    say "Naomi: Sí. Él nos llevó a la «tierra de la libertad», a América. Luego volvieron a África a seguir luchando... y entonces pasó."
    say "Naomi: Tú mataste a mi benefactor y dejaste tullido a mi hermano. Juré vengarme y entré en FOX-HOUND: sabía que así te encontraría."
    say "Snake: Y tus plegarias fueron escuchadas."
    say "Naomi: Sí. Esperé dos largos años."
    say "Snake: ¿Para matarme? ¿Eso es todo lo que quieres?"
    say "Naomi: Exactamente. Durante dos años no pude pensar en otra cosa que en ti. Te convertiste en una obsesión retorcida."
    say "Snake: ¿Y sigues odiándome?"
    say "Naomi: ...No exactamente. En parte me equivocaba."
    say "Snake: ¿Y Liquid y los demás?"
    say "Naomi: ¡De ellos también me vengaré!"
    say "Snake: Naomi... no matarías también a aquel doctor, ¿verdad? El que usó a Gray Fox en sus experimentos."
    say "Naomi: ¿El Dr. Clark? No, fue mi hermano. Yo lo oculté todo y le ayudé a esconderse."
    say "Snake: Y ese Ninja... Gray Fox... ¿ha venido a matarme?"
    say "Naomi: No lo creo. Creo que ha venido a luchar contigo. Una última batalla contigo: solo vive para eso. Ahora lo entiendo."
    say "Snake: Fox... Naomi, dime una cosa."
    say "Naomi: ¿...Sobre FoxDie?"
    say "Naomi: Es un retrovirus que ataca y mata a personas concretas. Primero infecta los macrófagos de la víctima. Lleva enzimas «inteligentes», programadas para reconocer unos genes concretos."
    say "Snake: ¿Reconocen el ADN de la víctima?"
    say "Naomi: Así es. Entonces se activan y hacen que los macrófagos fabriquen épsilon TNF, un péptido que mata las células."
    say "Naomi: La sangre lo lleva hasta el corazón y allí se une a sus células."
    say "Snake: ¿Y eso provoca un ataque al corazón?"
    say "Naomi: Las células del corazón sufren una apoptosis extrema. Y la víctima muere."
    say "Snake: Apoptosis... que las células del corazón se suiciden. Naomi..."
    say "Naomi: ¿Qué?"
    say "Snake: ...Lo programaste para matarme a mí, ¿no?"
    say "Naomi: ..."
    say "Snake: ¿Me queda tiempo?"
    say "Naomi: ..."
    say "Snake: No te culpo por querer verme muerto. Pero no puedo morir aún: tengo una misión que cumplir."
    say "Naomi: Escucha, Snake. No fui yo quien decidió usar FoxDie."
    say "Snake: ¿No fuiste tú?"
    say "Naomi: No. Te lo inyectaron como parte de esta operación. Solo quería que lo supieras... No, eso no es toda la verdad."
    say "Snake: ¿Eh?"
    say "Naomi: Lo que de verdad quería decirte es que... Snake, yo..."
    script "MGCodec.jam"                                             # (se corta: interferencias en la cara de Naomi y, de fondo, por su
    say "Campbell: ¡Eh! ¿Qué estás haciendo?"                         #   auricular, el Coronel; MGS1)
    say "Naomi: ¡Snake!"
    say "Snake: ¡Naomi!"
    script "pbMEStop; MGCodec.close"; wait 10                        # (se acaba la conversacion con Naomi: la cancion, si sigue, se corta)
    script 'MGCodec.call(:campbell, "140.85")'
    say "Campbell: Snake, no puedo dejar que Naomi haga más transmisiones sin autorización. Ya no forma parte de esta operación."
    say "Snake: ¿¡Qué le ha pasado!? ¿¡Qué quería decir con que FoxDie era parte de la operación!? ¡Coronel, déjeme hablar con ella!"
    say "Campbell: Lo siento. Está arrestada."
    say "Snake: Coronel... ¡me ha traicionado!"
    say "Campbell: Snake, ¡no hay tiempo para esto! ¡Su misión ahora es detener a Metal Gear!"
    script "MGCodec.close"
    switch SW_NAOMI_CALL, true; self_switch "A", true
  })
  ev
end

def monta2_events
  ev = {}
  cargo_panel(ev, 1, *MP["p2"]["console1"], cmds { script "MGCargo.depart(1)" })   # el ascensor 1 (sube al piso 1)
  cargo_panel(ev, 3, *MP["p2"]["console2"], cmds { script "MGCargo.depart(2)" })   # el ascensor 2 (baja al piso 3)
  ev[10] = item_ball(10, 19, 6, ":ULTRABALL", 2)                   # (MGS1: municion en el pasillo, otra arriba a la derecha y una racion abajo)
  ev[11] = item_ball(11, 43, 4, ":ULTRABALL", 2)
  ev[12] = item_ball(12, 44, 17, ":HYPERPOTION")
  ev[20] = buried_voltorb(20, 23, 8)                                # la Claymore del original: Voltorb y Electrode enterrados camino del
  ev[21] = buried_voltorb(21, 22, 12, "Electrode")                  #   ascensor 2, con un objeto camuflado entre medias
  ev[22] = buried_voltorb(22, 24, 14)
  ev[23] = buried_voltorb(23, 28, 16)
  ev[24] = buried_item(24, 23, 10, ":FULLRESTORE")
  ev
end

def monta3_events
  ev = {}
  cargo_panel(ev, 1, *MP["p3"]["console"], cmds { script "MGCargo.depart(2)" })   # el ascensor 2 (sube al piso 2)
  # la puerta 6 (la corredera helada, de nivel 6): con A se abre (MGGate) y se pasa al almacen de Raven, abajo, por la misma columna;
  # desde su lector, por la de la derecha
  rp = JSON.parse(File.read("work/blocks/almacen_raven_points.json"))
  buzz = proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel 6." }
  to = door_cols(MP["p3"]["door"].map(&:first), rp["door6"].map(&:first))
  (dx, dy) = MP["p3"]["door"][-1]
  (MP["p3"]["door"] + [[dx + 1, dy]]).each_with_index do |(x, y), i|      # (y su lector, a la derecha: por la columna de al lado)
    ev[20 + i] = event(20 + i, "Puerta", x, y, [page(list: cmds { if_else("pbMGKeycardLevel >= 6", proc {
      script "MGGate.open"; door_exit ALMACEN_RAVEN, to[[x, dx].min], rp["arrive_y"], 8 }, buzz) })])
  end
  ev[13] = event(13, "Carpa medica", *MP["p3"]["tent"], [page(dir: 8, trigger: 1, list: cmds { door_enter MONTA_CARPA, 4, 7, 8 })])   # el descanso
  ev                                                                #   de antes de Raven (dentro: catre, PC y un Vial extra; mapa 121)
end
def monta_carpa_events = carpa_events(MONTA3, *MP["p3"]["tent"])
