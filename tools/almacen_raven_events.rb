# Eventos del almacen frigorifico de Vulcan Raven (mapa 122; MGS1, cap. 21), de tools/blocks/almacen_raven_blocks.py:
#   - Abajo, la puerta 6 desde dentro (su hueco): se sale pulsando abajo, al piso 3 del montacargas (su corredera, abierta, se cierra tras el).
#   - Arriba, la puerta 7 (la corredera helada, MGGate): de nivel 7, la tarjeta que da Raven al morir; con ella se abre y se pasa al Pasaje
#     subterraneo (mapa 124, pasaje_events.rb), por la misma columna.
#   - Los objetos del original (municion -> Ultra Ball, raciones -> Hiperpocion). La llegada de Raven (con los cuervos que rodean a Snake),
#     su minijuego (raven.rb), su combate y su muerte: abajo (boceto del mapa: work/planos/almacen_raven_plano.py).
require_relative "montacargas_events"
RP = JSON.parse(File.read("work/blocks/almacen_raven_points.json"))
RAVEN_EV, RAVEN_SCENE, RAVEN_STAND, RAVEN_MATE = 30, 31, 32, 33   # (los de raven.rb: MGRaven)
RAVEN_CROWS, RAVEN_SHOULDER = (34..39).to_a, 40               # (los cuervos de su llegada: MGRaven::CROWS y SHOULDER_EV)
SW_RAVEN_DONE = 236                                       # Raven, vencido
SW_RAVEN_FLASH, SW_RAVEN_BACK = 237, 238                  # su muerte: el recuerdo en la celda del Jefe DARPA del B1 (b1_events.rb) y, de
#                                                           vuelta, el resto (los dos mapas, sin musica: MG_SILENT_MAPS, escenas.rb)
RAVEN_FLASH_AT = [86, 15, 5, 4]                           # (el B1: Snake en la celda, junto al Jefe, como cuando murio)
RAVEN_BLOOD, RAVEN_PERCH = 9, 42                          # (los de MGRaven: BLOOD_EV, de numero mas bajo que el suyo para quedar debajo, y PERCH_EV)
RAVEN_TO_MONTA = door_cols(RP["door6"].map(&:first), MP["p3"]["door"].map(&:first))   # (cada columna de la puerta 6 con la del piso 3)
PASAJE = 124
RAVEN_TO_PASAJE = door_cols(RP["door7"].map(&:first), JSON.parse(File.read("work/blocks/pasaje_points.json"))["exit"].map(&:first))

def almacen_raven_events
  ev = {}
  RP["door6"].each_with_index do |(x, y), i|                     # la puerta 6: al piso 3, por la misma columna, delante de su corredera
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds {
      script "MGGate.arrive(#{MONTA3})"; door_exit MONTA3, RAVEN_TO_MONTA[x], MP["p3"]["door"][0][1] + 1, 2 })])
  end
  buzz = proc { se "MGS doorbuzz"; say "La compuerta está cerrada. Hace falta una tarjeta de nivel 7." }
  (RP["door7"] + [RP["reader7"]]).each_with_index do |(x, y), i|   # la puerta 7 y su lector (por la columna de su izquierda): con la tarjeta 7,
    col = RAVEN_TO_PASAJE[[x, RP["door7"][-1][0]].min]               #   se abre (MGGate) y al Pasaje subterraneo, al pie de su pasillo
    ev[20 + i] = event(20 + i, "Puerta", x, y, [page(list: cmds { if_else("pbMGKeycardLevel >= 7", proc {
      script "MGGate.open"; door_exit PASAJE, col, 32, 8 }, buzz) })])
  end
  [[10, 9, 4, ":ULTRABALL", 2], [11, 1, 12, ":ULTRABALL", 2], [12, 46, 12, ":ULTRABALL", 2],   # (MGS1: municion y raciones, donde
   [13, 1, 30, ":ULTRABALL", 2], [14, 46, 30, ":ULTRABALL", 2],                               #   estan alli)
   [15, 46, 4, ":HYPERPOTION", 1], [16, 46, 20, ":HYPERPOTION", 1]].each { |id, x, y, item, n| ev[id] = item_ball(id, x, y, item, n) }
  # Raven (MGRaven, raven.rb: el minijuego) y quien hace de Snake mientras se maneja al Pokemon electrico (MGPokeRun)
  ev[RAVEN_EV] = event(RAVEN_EV, "Raven", 24, 5, [page(graphic: "raven", dir: 2), page(switch: SW_RAVEN_DONE)])
  ev[RAVEN_STAND] = event(RAVEN_STAND, "Snake", 0, 0, [page(through: true)])
  ev[RAVEN_MATE] = event(RAVEN_MATE, "Mamoswine", 25, 5, [page(graphic: "Followers/MAMOSWINE", dir: 2, through: true), page(switch: SW_RAVEN_DONE)])   # (su ametralladora)
  RAVEN_CROWS.each { |id| ev[id] = event(id, "Cuervo", 0, 0, [page(through: true, on_top: true, step_anime: true)]) }   # (su grafico, en la escena)
  ev[RAVEN_SHOULDER] = event(RAVEN_SHOULDER, "Cuervo offset(10,-30)", 0, 0, [page(through: true, on_top: true, step_anime: true)])   # (en el hombro de Snake)
  ev[RAVEN_BLOOD] = event(RAVEN_BLOOD, "Sangre", 0, 0, [page(through: true)])                            # (su muerte: bajo el)
  ev[RAVEN_PERCH] = event(RAVEN_PERCH, "Cuervo offset(14,-36)", 0, 0, [page(through: true, on_top: true, step_anime: true)])   # (en su hombro)
  # la pelea. La llegada (la primera vez; su D: visto), la de MGS1 (cap. 21; todo lo que se cuenta, con nuestras palabras y alguna frase
  # mitica tal cual): los Pokemon cuervo rodean a Snake (de cerca) y se van; Raven, sobre el monton de delante de la puerta con su Mamoswine,
  # le da la bienvenida; lo del tanque del Canon; saltan al suelo; el cuervo en el hombro de Snake, la marca de la muerte y sus antepasados
  # comunes (la vista distorsionada); la Olimpiada Esquimal-India y el tiron de orejas; "la violencia no es deporte"; y se van por el pasillo:
  # el minijuego (MGRaven). Tras un GAME OVER, sin la charla. Sin vida (su B), en negro, arriba, delante de la puerta de salida
  # (MGRaven.stage_end), sus frases y el combate; ganado, sin musica, su muerte (MGS1, todo lo que cuenta, con
  # nuestras palabras): volvera a la Madre Tierra con los Pokemon cuervo, la tarjeta de nivel 7, Snake y Liquid son de otro mundo, la pista
  # (el Jefe DARPA era Decoy Octopus, y el Angel de la Muerte), el camino sin final de Snake; los Pokemon cuervo se lo llevan; queda la MT89
  # Ida y vuelta. Y la cura del equipo (MGS1)
  arrival = proc {
    script "MGRaven.stage_arrival"
    script "MGRaven.swarm"; wait 6; script "MGRaven.scatter"; wait 16
    say "Raven: ¡Bienvenido, kasak! Tu camino termina aquí. ¿Verdad que sí, amigos míos?"
    script "MGRaven.crow_cry"; wait 8; script "MGRaven.crow_cry"; wait 14
    say "Raven: ¿Los oyes? Están de acuerdo. Y tú te has atrevido a pelear contra ellos..."
    say "Raven: Todos creen que los Pokémon cuervo viven de la carroña, pero se equivocan. Lo que hacen es devolver a la naturaleza lo que al mundo ya le sobra."
    say "Raven: Y, de vez en cuando, se lanzan sobre algún Zorua malherido."
    say "Snake: Así que eras tú el del tanque del Cañón. Con ese tamaño, ahí dentro no debías de caber."
    say "Raven: ¡Ja, ja, ja, ja! Aquello no fue una batalla de verdad."
    script "MGRaven.leap"; wait 10
    say "Raven: Mis Pokémon cuervo y yo solo queríamos saber qué clase de hombre eres. Y ya tienen su respuesta: para ellos, eres un verdadero guerrero."
    script "MGRaven.shoulder"; wait 10
    whisper "Snake", "¿Estoy alucinando...? No... No puedo moverme..."
    script "MGRaven.peck"; wait 10
    say "Raven: El Murkrow te ha puesto la marca de la muerte."
    say "Raven: Por tus venas corre sangre de Oriente... Veo antepasados que llegaron de las llanuras secas de Mongolia."
    say "Raven: Los inuit y los japoneses somos de la misma familia. Tú y yo tenemos muchos abuelos en común."
    say "Snake: Puede ser, pero en mi familia no hay ningún Murkrow."
    say "Raven: Te lo tomas a broma, pero los Murkrow y los Ekans nunca se han llevado bien. No importa: serás un rival digno."
    script "MGRaven.unshoulder"; wait 10
    say "Raven: Tú también vives en Alaska. ¿Conoces la Olimpiada Mundial Esquimal-India?"
    say "Snake: La conozco. Seguro que en la prueba de comer muktuk no tienes rival."
    say "Raven: Ja, ja... Aciertas. Pero hay otra en la que también destaco: el tirón de orejas."
    say "Raven: Dos rivales se tiran de las orejas el uno al otro mientras aguantan un frío terrible. Pone a prueba el cuerpo... y el espíritu."
    say "Snake: ¿Y ahora quieres tirarme de las orejas?"
    say "Raven: De otra manera, pero con el mismo espíritu. ¡Alégrate, Snake! Será una batalla gloriosa."
    say "Snake: Esto no tiene nada de glorioso. Es un asesinato. ¡La violencia no es deporte!"
    say "Raven: ¡Ya veremos si hay hierro en tus palabras!"
    script "MGRaven.away"
  }
  death = proc {
    script "pbBGMStop"                                                    # (sin musica tras el combate: el autor)
    script "MGRaven.stage_death"; wait 30
    script "MGRaven.perch"; wait 16                                       # (un Murkrow, a su hombro)
    say "Raven: Ya lo dijo Liquid... En este mundo ya no queda sitio para alguien como yo."
    say "Raven: Pero mi cuerpo no se quedará aquí. Mi espíritu y mi carne se harán uno con los Pokémon cuervo... y así volveré a la Madre Tierra que me dio la vida."
    say "Raven: Te estaré vigilando, Snake... ¿Lo entiendes?"
    say "Raven: Toma esta tarjeta. Con ella abrirás esa puerta."
    script "pbReceiveItem(:KEYCARD7)"
    say "Snake: ¿Por qué me ayudas?"
    say "Raven: Porque eres un Ekans que no salió de la naturaleza. Tú y Liquid venís de otro mundo... un mundo que no quiero conocer."
    say "Raven: Ve y lucha contra él. Yo te miraré desde arriba."
    say "Raven: Pero antes, una pista. El hombre al que viste morir delante de tus ojos..."
    script "MGFade.fade_out(white: true, secs: 0.4)"                    # (a blanco, tapando tambien el cambio de mapa: el recuerdo, en el B1)
    switch SW_RAVEN_FLASH, true; transfer(*RAVEN_FLASH_AT, fade: false)
  }
  back = proc {                                                           # de vuelta del recuerdo (en blanco): todo en su sitio, y sigue
    script "MGRaven.no_signpost; MGRaven.stage_death(back: true); MGFlash.wash(false, 0)"; wait 24   # (y vuelve de blanco solo: fundido.rb)
    say "Snake: ¿El Ángel de la Muerte? ¿Y para qué tanto lío haciéndose pasar por el Jefe?"
    say "Raven: Ja, ja, ja... Hasta aquí llega mi pista. El resto del enigma tendrás que resolverlo tú."
    say "Raven: En la naturaleza, ninguna matanza dura para siempre: todas tienen un final. Pero tú eres diferente."
    script "MGRaven.gather(0)"; wait 8                                    # (se despide: le van tapando los Pokemon cuervo)
    say "Snake: ¿Qué quieres decir?"
    script "MGRaven.gather(1)"; wait 8
    say "Raven: Tu camino no tiene final. Está cubierto de enemigos caídos, y sus almas te perseguirán siempre. Nunca encontrarás la paz."
    script "MGRaven.gather(2)"; wait 8
    say "Raven: ¡Escucha, Snake! ¡Mi espíritu te estará observando!"
    script "MGRaven.crows_take"; wait 20
    say "En el suelo, donde estaba Raven, ha quedado algo."
    script "pbReceiveItem(:TM89)"
    switch SW_RAVEN_DONE, true; script "MGVial.boss_heal"
    wait 30                                                                # aun en el almacen, la llamada de Miller (MGS1, cap. 22; los textos
    script 'MGCodec.call(:miller, "141.80")'                              #   del juego, cd1_radio.txt, resumidos): Naomi no es Naomi Hunter
    say "Miller: Snake, soy yo... Es sobre Naomi. Apague el monitor."
    say "Campbell: ¿Qué ocurre con Naomi?"
    say "Snake: Coronel, ¿está ahí Naomi?"
    say "Campbell: No, se ha ido a echar un sueñecito. Pero, ¿qué pasa con ella?"
    say "Miller: Quizás sea mejor que el Coronel también lo oiga..."
    say "Snake: Adelante, Master."
    say "Miller: La Dra. Naomi Hunter no es Naomi Hunter. Su historia me olía rara y he investigado."
    say "Miller: La verdadera Naomi Hunter desapareció en algún lugar de Oriente Medio. La nuestra se ha quedado con sus papeles."
    say "Campbell: ¿Entonces quién es?"
    say "Miller: Una espía, seguramente. Quizás la enviaron a sabotear la operación."
    say "Campbell: ¿Está diciendo que está con los terroristas?"
    say "Snake: Yo tampoco quiero creerlo... pero ella trabaja para FOX-HOUND."
    say "Miller: O para otro grupo. Coronel, póngala bajo arresto: hay que interrogarla y averiguar para quién trabaja."
    say "Campbell: Si es una espía, entonces tenemos problemas..."
    say "Snake: ¿Qué quiere decir?"
    say "Campbell: Oh... nada."
    say "Miller: Coronel, ¿conoce ella algún secreto militar? Esto tiene que ver con las muertes del Jefe DARPA y del presidente de ArmsTech."
    say "Campbell: Eh... no tengo ni idea."
    say "Miller: Sea como sea, no puede seguir en esta misión ni un segundo más."
    say "Campbell: ¡Espere! Sin ella no podemos completar la misión."
    say "Snake: Lo sabía. Me están ocultando algo."
    say "Campbell: Deme algo de tiempo. Trataré de sonsacarle..."
    say "Miller: Dese prisa. Tenemos que saber quién es y qué hace aquí."
    say "Campbell: Snake, deme algo de tiempo."
    say "Snake: Ya no me queda tiempo para usted."
    script "MGCodec.close"
  }
  start = proc { script "MGRaven.start"; self_switch "A", true }
  ev[RAVEN_SCENE] = event(RAVEN_SCENE, "Pelea", 0, 0, [
    page(trigger: 3, list: cmds { instance_exec(&arrival); self_switch "D", true; instance_exec(&start) }),
    page(trigger: 3, self_sw: "D", list: cmds { instance_exec(&start) }),
    page(self_sw: "A"),
    page(trigger: 3, self_sw: "B", list: cmds {
      script "MGRaven.stage_end"; wait 12                                # (arriba, delante de la puerta de salida: el autor)
      script "r = MGRaven.raven; r.turn_toward_player; MGCam.look(r.x, r.y, 0.6)"   # (sin vida en el minijuego: en MGS1 caia y moria; aqui,
      say "Raven: ¡Ugh...! Hacía mucho que nadie me hería así... Tu espíritu es fuerte, Snake."   #   sus Pokemon: con nuestras palabras)
      say "Raven: Pero Mamoswine y yo seguimos en pie. ¡Que hablen nuestros Pokémon! El Murkrow decidirá a cuál de los dos se lleva hoy."
      script "MGCam.back(0.4)"
      if_else('TrainerBattle.start(:RAVEN, "Raven")', proc { instance_exec(&death) }, proc { self_switch "A", false; self_switch "B", false })
    }),
    page(self_sw: "C"),
    page(trigger: 3, switch: SW_RAVEN_BACK, list: cmds { instance_exec(&back) }),
    page(switch: SW_RAVEN_DONE)])
  ev
end
