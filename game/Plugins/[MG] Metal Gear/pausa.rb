#===============================================================================
# Pokemon Metal Gear: el menu de pausa es el codec.
# Fondo del codec, lista de opciones en el panel inferior, Snake a la derecha y a la
# izquierda el contacto seleccionado (o estatica). Guardar = llamar a Mei Ling (140.96);
# el Coronel (140.85) recuerda el objetivo actual.
#===============================================================================
module MGPause
  CONTACTS = { "Mei Ling" => [:meiling, "140.96"], "Coronel" => [:campbell, "140.85"], "Nastasha" => [:nastasha, "141.52"], "Miller" => [:miller, "141.80"],
               "Naomi" => [:naomi, "140.85"], "Meryl" => [:meryl, "140.15"], "Otacon" => [:otacon, "141.12"] }   # Naomi interviene en las llamadas al Coronel (misma frecuencia)
  SW_NASTASHA = 109   # interruptor: el Coronel ya ha dado la frecuencia de Nastasha (sale en el codec)
  SW_MILLER = 111     # interruptor: Miller ya ha llamado (conductos)
  SW_JEFE_MUERTO, SW_MUJER = 119, 120   # el Jefe DARPA ha muerto / la mujer ya ha entrado en la celda (b1_events.rb)
  SW_FUGA_FIN, SW_OCELOT = 122, 130      # la mujer se fue en el ascensor (vision de Mantis) / ya se encontro a Baker (b2_events.rb)

  # Llamadas de MGS1 tras la muerte del Jefe DARPA, hasta que llega la mujer: [contacto, lineas] (sin prefijo = el contacto)
  AFTER_JEFE = {
    campbell: ["Snake, el rescate del Jefe DARPA ha fracasado... pero aún nos queda una esperanza.",
               "El presidente Baker está en el sótano del segundo piso. Rescátele antes de que los terroristas le saquen el otro código."],
    meiling: ["El Jefe DARPA. Pobre... sufrir un ataque cardíaco justo después de salvarle...",
              "Esto empieza a olerme muy mal, Snake. Quizás deberías dejar que guarde la partida."],
    miller: ["¿¡Dijo que el Jefe DARPA está muerto!?",
             "Snake: Sí... Según Naomi, a causa de un ataque cardiaco.",
             "No es posible...",
             "Bien... lo único que puede hacer es encontrar a Kenneth Baker, presidente de ArmsTech.",
             "Está en el sótano del segundo piso, ¿no?",
             "Snake: Sí, al otro lado del muro sobre el que pusieron cemento.",
             "Okay. Buena suerte, Snake. Y ánimo..."],
    nastasha: ["Estaban llevando a cabo pruebas con este nuevo prototipo de Metal Gear. ¿Es lo que dijo el Jefe DARPA, no?",
               "Snake: Sí.",
               "¿¡Qué demonios!?",
               "Snake: ¿O sea, sabes lo de Metal Gear?",
               "Solo rumores. Oí decir que era una especie de tanque andante que puede lanzar un ataque nuclear desde cualquier sitio... montañas, desiertos, marismas, etc.",
               "Dicen que lo prueban contra Pokémon de tipo Acero y Roca... y que ni se inmutan.",
               "¿Pero tú eres el verdadero experto en Metal Gear, no?",
               "Snake: Sí, supongo que sí. ¿Pero, qué hay del sistema PAL que mencionó el Jefe DARPA?",
               "Es un dispositivo montado en un sistema de armas nucleares para evitar que el misil se arme o sea lanzado.",
               "Y suele ser necesario un código secreto detonador o una combinación para lanzar el misil.",
               "Snake: Según el jefe, existen dos códigos y los terroristas de momento ya saben uno de ellos.",
               "El otro código... si los terroristas también lo descubren...",
               "Snake: Sí.... debo darme prisa y rescatar al Presidente Baker..."]
  }
  NAMES = { campbell: "Campbell", meiling: "Mei Ling", miller: "Miller", nastasha: "Nastasha", meryl: "Meryl", otacon: "Otacon" }

  # Llamadas de una zona tras algo que ha pasado alli (MGS1): mapa => [condicion, {contacto => lineas}] (sin prefijo = el
  # contacto; en las del Coronel puede intervenir otro, como Naomi o Mei Ling, en su misma frecuencia)
  ZONE_CALLS = {
    91 => [-> { $game_self_switches[[91, 9, "A"]] }, {                  # el Canon, tras la llamada de Garganta Profunda
      campbell: ["Snake: ¡Coronel, recibí una llamada de códec de alguien ajeno a esta operación!",
                 "Lo sé. Estábamos controlando la llamada.",
                 "Mei Ling lo sabe todo sobre el sistema de comunicaciones, así que ella se lo explicará.",
                 "Mei Ling: Verás, si alguien conoce tu frecuencia, puede llamarte.",
                 "Mei Ling: Pero la cuestión es cómo se enteró... Es información supersecreta...",
                 "Snake: ¿Insinúas que alguien ha filtrado la información?",
                 "Mei Ling: Es la única explicación que se me ocurre...",
                 "Snake: Mei Ling, ¿sabes desde dónde se originó esa transmisión?",
                 "Mei Ling: Lo siento. Las ondas de radio eran muy débiles para localizar la fuente.",
                 "Mei Ling: Pero debe de estar cerca de ti... en algún lugar de la base.",
                 "Snake, deberá cruzar el campo de Voltorb enterrados si quiere avanzar. Al norte está el almacén: el Dr. Emmerich debe de estar preso allí. Rescátele y averigüe cómo destruir Metal Gear."],
      miller: ["Snake: Master, ¿le dice algo el nombre de Garganta Profunda?",
               "¿Garganta Profunda? ¿Se refiere al tipo del Watergate?",
               "Snake: No. Pero usa el mismo nombre. Quienquiera que sea, no es parte de la operación, pero me ha estado aconsejando por códec.",
               "¿Qué?",
               "Snake: Y además, no utilizaba transmisión a ráfagas. Parece que estaba transmitiendo desde algún lugar de la base.",
               "¿Desde la misma base?",
               "Snake: Sí.",
               "... No sé quién puede ser ese tipo.",
               "Snake: Ya veo..."],
      meryl: ["¿Hay Voltorb enterrados? Bien, si usa el detector de minas, podrá verlos en la pantalla de su radar."] }],
    92 => [-> { true }, {                                                # el almacen de cabezas nucleares (MGS1, al volver a llamar)
      campbell: ["Snake, tiene que rescatar al Dr. Emmerich, el ingeniero de Metal Gear.",
                 "Naomi: Seguramente está preso en el sótano del segundo piso del Almacén de cabezas nucleares.",
                 "Snake, no dispare su arma en ese piso."],
      meryl: ["El Dr. Emmerich debe de estar en la zona del laboratorio en el sótano del 2.º piso.",
              "En esa zona disparar con armas pesadas está prohibido.",
              "Una explosión podría hacer que se filtrase material nuclear de una o más cabezas nucleares, y eso sería algo muy grave.",
              "Por favor, tenga cuidado.",
              "Por lo visto van equipados con máscaras antigás.",
              "Porque se supone que no pueden utilizar armas pesadas.",
              "Snake: ¿Quiere decir entonces que usan armas químicas?"] }]
  }
  # el laboratorio (B2): varias llamadas segun donde y cuando (la primera que toque). En el pasillo de los soldados muertos, tras la matanza
  # del Ninja y antes de vencerle (MGS1)
  B2_DEAD = ->(x, y) { (x.between?(36, 53) && y.between?(10, 13)) || (x.between?(48, 53) && y.between?(14, 30)) }
  ZONE_CALLS[96] = [[-> { !$game_switches[169] }, {                    # el laboratorio de Otacon, con el Ninja (hasta vencerle)
    campbell: ["Snake: Coronel, aquí hay un tipo con armadura y una espada... y con un camuflaje que lo vuelve invisible.",
               "¿Un ninja? ¿Quién... o qué es esa cosa?",
               "Naomi: No es de FOX-HOUND. Conozco a sus seis miembros, y ninguno lucha así.",
               "Naomi: Los guardias del pasillo ni siquiera llegaron a sacar a sus Pokémon de las Poké Ball...",
               "¡Emmerich corre peligro! Deténgalo, Snake."] }]]
  ZONE_CALLS[95] = [[-> { $game_switches[154] && !$game_switches[169] && B2_DEAD.call($game_player.x, $game_player.y) }, {
    campbell: ["Snake: ¡¿Qué es ese montón de muertos!? ...Parece que han sido víctimas de algún tipo de espada.",
               "Naomi: ¡No es posible...!",
               "Snake: ¡¿El qué?!",
               "Naomi: ...eh, nada...",
               "Snake, estoy preocupado por Emmerich. ¡Encuéntrelo rápido!"],
    meryl: ["Snake: Meryl, ese montón de cadáveres... ¿son cosa suya?",
            "¡Ni hablar!",
            "Snake: Me lo imaginaba.",
            "¿Quién puede haberlo hecho?",
            "Snake: No lo sé. Pero tiene que estar un poco más adelante.",
            "Entonces supongo que tendrá que descubrirlo."],
    meiling: ["Snake, no puedes usar el radar porque algo interfiere con él.",
              "Y sea lo que sea, está muy cerca de ti. ¡Ten mucho cuidado!",
              "Vamos, Snake."] }],
    [-> { $game_self_switches[[95, 120, "B"]] }, {                          # tras la llamada de Garganta Profunda (MGS1; el
    campbell: ["De momento, vamos a creer lo que nos dijo Garganta Profunda.",   #   misil por control remoto, aqui el Pokemon que aguante la electricidad)
               "Use un Pokémon que aguante la electricidad para destruir la centralita en la sección noroeste del sótano del segundo piso del Almacén de cabezas nucleares.",
               "Asegúrese de que su Pokémon no es visto por las cámaras."],
    meryl: ["¿Garganta Profunda? No, no conozco a nadie con ese nombre.",
            "Snake: Ya veo...",
            "Me pregunto por qué trata de ayudarte.",
            "Snake: No tengo ni idea.",
            "¿Una trampa?",
            "Snake: Podría ser. Pero de momento, tendré que confiar en él..."] }]]
  # la Torre de Comunicaciones A (planta baja, pisos y tejado): lo que dicen dentro (los textos del juego, referencias/mgs_textos_es/cd1_radio.txt),
  # antes que cualquier otra de la historia (van las primeras de STORY_CALLS). Con la alarma, que suba al tejado; tras la puerta helada (su
  # llamada de Otacon: torreA_events.rb), lo de la pasarela; si no, lo de la torre. En el tejado y la pasarela, las del juego para esa parte, con la
  # de Nastasha sobre el Hind
  TOWER_A = [101, 102, 103, 104]
  def self.tower? = TOWER_A.include?($game_map&.map_id)
  HIND_NASTASHA = ["Para vencer al Hind, necesitas un SAM, un misil tierra-aire.",
                   "No puedes dispararlo con pequeñas armas de fuego. Si tuvieses un Stinger...",
                   "Solo unos pocos pilotos en el mundo pueden operar un Hind en una tormenta así.",
                   "El infrarrojo y el equipo de visión nocturna serían inútiles. Debe estar pilotando en manual. Por lo que tu Chaff no funcionará."]
  WALKWAY_CAMPBELL = ["Snake, el Hind sigue dando vueltas sobre la Torre de comunicaciones.",
                      "Snake: Mierda. Aquí no hay ningún arma que pueda usar para atacar.",
                      "El Dr. Emmerich tal vez sepa dónde hay un arma que pueda utilizar contra el Hind. ¿Por qué no le pregunta?"]
  HIND_OTACON = ["Snake, ¿vas a enfrentarte a un Hind con las manos vacías?",
                 "Snake: No soy tan estúpido. ¿No hay por ahí ningún arma que pueda utilizar contra él?",
                 "Hay misiles Stinger en la Torre de comunicaciones B. Estoy casi seguro de que están cerca de la entrada a la pasarela."]
  RAPPEL_OTACON = ["Guau, Snake. ¡Eres como una estrella de cine!",
                   "Snake: Soy muy distinto.",
                   "Snake: Esto es real. No una acrobacia preparada. Si la cago, no habrá segunda toma.",
                   "Sí... creo que tienes razón.",
                   "Snake, hay algunos lugares en el muro de los que sale vapor del sistema de calefacción, o sea que ten cuidado.",
                   "Podrían causarte una quemadura.",
                   "¿Te están disparando? Pero para llegar adonde están los misiles Stinger, tienes que bajar por esa pasarela."]
  RAPPEL_CAMPBELL = ["Así se hace rápel.",                              # (la llamada al empezar a bajar, y la misma si se le llama)
                     "Pulse [el A] para impulsarse contra el muro y descender. Si lo mantiene pulsado, el salto será mayor al soltarlo.",
                     "Si salta mientras pulsa derecha o izquierda en [la cruceta], puede realizar un gran salto en esa dirección.",
                     "Pegado al muro, con [la cruceta] avanzará despacio de lado.",
                     "Si calcula bien el ritmo, debería ser capaz de evitar los disparos del Hind mientras desciende en rápel.",
                     "¡Si alguien puede hacerlo, es usted, Snake!"]
  STINGER_ROOM = "Los misiles Stinger están en una pequeña sala cerca de la entrada a la pasarela."
  # la Torre B (la planta de la pasarela, los pisos y la carpa), hasta la azotea (los textos del juego, cd1_radio.txt): sin el Stinger, que vaya a por
  # el; con el, que vea que pasa abajo; tras la escalera destrozada, que suba; y tras Otacon (que se queda con el ascensor), Liquid le espera arriba.
  # Nastasha, segun lleve el Stinger o no
  TOWER_B = [105, 106, 107, 108, 109]
  def self.campo? = [110, 111, 112, 113, 114, 134, 135].include?($game_map&.map_id)   # (el campo nevado y sus casetas)
  def self.tower_b? = TOWER_B.include?($game_map&.map_id) || (MGRoof::MAP == $game_map&.map_id && $game_player.y < MGRoof::B_EDGE)   # (y su azotea)
  NEED_SAM = ["El Hind sigue por ahí. Necesitas un misil tierra-aire para enfrentarte a él. Como un Stinger o algo parecido..."]
  STINGER_CHANCE = ["Tienes misiles Stinger. Ahora al menos tienes una oportunidad contra el Hind...",
                    "Snake: ¿Solo una dices?",
                    "Bueno, no es que estéis muy igualados.",
                    "El Hind es un monstruo. Y tú solo tienes una pequeña oportunidad, pero siempre es mejor que nada...",
                    "Snake: Qué análisis tan optimista, Nastasha."]
  OTACON_COMING = ["Snake, voy hacia donde estás.",
                   "Snake: ¿De qué me estás hablando?",
                   "Hay algo que tengo que preguntarte...",
                   "Snake: ¿De qué se trata?",
                   "Umm... bueno verás... eh... te lo digo cuando te vea... chao.",
                   "Snake: ¡Eh, un momento!"]
  TOWER_B_CALLS = [
    [-> { [108, 109].include?($game_map&.map_id) && $game_switches[MGWolfHunt::SW_DONE] }, {   # (y con Wolf ya muerta)
      nastasha: ["Snake, la base subterránea está más allá del campo de nieve. Ya no queda nadie que te corte el paso: date prisa."] }],
    [-> { [108, 109].include?($game_map&.map_id) }, {                   # (la planta baja y el pasillo, tras la emboscada del ascensor: el campo nevado)
      otacon: ["Snake: Otacon, ¿en qué dirección está la base subterránea?",
               "En el campo de nieve al norte de la Torre B. La puerta es Seguridad nivel 6.",
               "El tiempo es horrible. Cuidado, no vayas a perderte ahí fuera.",
               "Snake, no hace falta que te diga que ahí fuera el frío es intenso. Sería peligroso quedarse demasiado tiempo en el Campo de Nieve."],
      nastasha: ["Snake, para llegar a la base subterránea, tendrás que pasar el campo de nieve donde espera Sniper Wolf.",
                 "Tendrás que encargarte de ella antes de continuar."] }],
    [-> { tower_b? && $game_switches[MGHind::SW_DONE] }, {             # (tras derribar el Hind: el ascensor vuelve a funcionar)
      campbell: ["¡Lo consiguió, Snake! ¡Ha derribado el Hind!",
                 "Naomi: Estaba tan preocupada...",
                 "Snake: Liquid no puede haber sobrevivido.",
                 "Naomi: Me pregunto...",
                 "Pero en fin, el que hayamos acabado con su líder no significa que vayan a rendirse. Seguirán intentando lanzar esa bomba nuclear.",
                 "Snake: Tiene razón. No hay tiempo que perder.",
                 "Rápido. La base subterránea está pasada la Torre de comunicaciones. El ascensor vuelve a funcionar otra vez, ¿no?"],
      otacon: ["Snake, el ascensor ya funciona.",                       # (lo de su llamada tras el Hind; la de los trajes de camuflaje es la
               "La entrada a la base subterránea de mantenimiento está en la parte de atrás del campo de nieve que hay delante."],   #   del ascensor)
      nastasha: ["Dios santo, has conseguido derribar el Hind...",
                 "Snake: Tú eras la que me dijo que podría hacerlo con un Stinger... Pero no pensabas que realmente pudiese, ¿no?",
                 "Al fin y al cabo, el Hind derribó dos F-16. Es difícil creer que después de eso pudiera caer ante un solo hombre... y sus Pokémon.",
                 "Buen trabajo, Snake."] }],
    [-> { tower_b? && $game_switches[222] }, {                          # (tras Otacon, que se queda arreglando el ascensor: el Hind espera arriba)
      campbell: [["Por lo visto Liquid realmente quiere enfrentarse a usted.",
                  "Ahora estoy mirando las imágenes de satélite digitalmente ampliadas de Mei Ling.",
                  "Mei Ling: Snake, te está esperando. Está describiendo círculos como un águila.",
                  "Snake: Espero que todos disfruten con el espectáculo.",
                  "Lo siento, Snake. Ojalá pudiera hacer algo por ayudarle.",
                  "Naomi: Snake... esto no me gusta. Por favor, no subas al tejado.",
                  "Snake: Debo hacerlo. No hay más remedio."],
                 ["Liquid sigue dando vueltas sobre el tejado de la torre B. Le está esperando..."]],
      otacon: ["¿Piensas perseguir a ese Hind ahora?",
               "Sigo oyendo el ruido de los rotores. Está sobrevolando la torre. Debe estar esperándote.",
               "Snake: Lo sé; pronto dejarás de oír ese ruido, Otacon.",
               "...Bien. Mientras tanto, arreglaré el ascensor para que lo uses luego. Quizás tarde un poco, no tengas prisa."],
      nastasha: ["Para derribar el Hind, tendrás que buscar un lugar con buena visibilidad.",
                 "No trates de luchar en esa pasarela. Súbete al tejado, allí dispondrás de una buena visibilidad."] }],
    [-> { tower_b? && $game_switches[221] }, {                          # (la escalera destrozada: de vuelta arriba, al ascensor)
      campbell: ["La escalera está rota... mala suerte. Parece que el ascensor es el único medio para subir.",
                 "Okay, Snake, quiero que se dirija hacia arriba enseguida."],
      otacon: OTACON_COMING }],
    [-> { tower_b? && $bag.has?(:STINGER) }, {                          # (con el Stinger: el ascensor no va, que vea que pasa abajo)
      campbell: ["El camino a la parte alta está bloqueado, eh...",
                 "Bueno, ya lo solucionaremos. ¿Por qué no va a ver qué ocurre ahí abajo?"],
      otacon: OTACON_COMING, nastasha: STINGER_CHANCE }],
    [-> { tower_b? }, {                                                 # (nada mas entrar, sin el Stinger)
      campbell: ["Snake, dese prisa y hágase con esos misiles Stinger. ¿No dijo Emmerich que están cerca de la entrada a la pasarela en la torre B?"],
      otacon: [STINGER_ROOM], nastasha: NEED_SAM }]]
  TOWER_CALLS = TOWER_B_CALLS + [
    [-> { MGRappel.active? }, { campbell: RAPPEL_CAMPBELL, nastasha: HIND_NASTASHA, otacon: RAPPEL_OTACON }],   # (bajando: se puede llamar, como en MGS1)
    [-> { tower? && $game_switches[212] }, {
      campbell: ["Snake, tendrá que usar la pasarela sobre el tejado. ¡Suba allí ahora!",
                 "Snake: Para usted es fácil decirlo..."] }],
    [-> { [101, 102].include?($game_map&.map_id) && $game_switches[215] && !$game_switches[216] }, {   # (de vuelta, sin el puente del tejado)
      otacon: ["No funciona, Snake. Por lo visto esa puerta está congelada. La única manera de abrirla es hacerla explotar desde fuera.",
               "Y como la pasarela del tejado ha sido destruida, para ir a la Torre B tendrás que usar la pasarela que está al otro lado de esa puerta.",
               "Si tuvieses una cuerda, quizás podrías descender desde el tejado de la Torre A hasta el otro lado..."] }],
    [-> { $game_map&.map_id == 102 && $game_self_switches[[102, 38, "A"]] }, {   # (la puerta helada: ya la ha probado)
      campbell: ["¿La puerta de la pasarela no se abre, eh?",
                 "Snake: No. ¿Se le ocurre algo?",
                 "Por qué no le pregunta a Emmerich.",
                 "Un momento, Snake. Según estas fotos de satélite que consiguió Mei Ling, parece ser que también hay una pasarela en el tejado.",
                 "Puede usarla para llegar al otro lado.",
                 "Mei Ling: Ten cuidado, Snake."],
      otacon: ["No funciona, Snake. Por lo visto esa puerta está congelada. La única manera de abrirla es hacerla explotar desde fuera.",
               "Snake, también hay una pasarela en el tejado. Esa es la que deberías usar."] }],
    [-> { $game_map&.map_id == 104 && $game_switches[216] }, {                  # (la pasarela, tras el rapel, con la puerta ya sin hielo)
      campbell: WALKWAY_CAMPBELL, nastasha: NEED_SAM,
      otacon: [STINGER_ROOM] }],
    [-> { $game_map&.map_id == 104 }, {                                         # (la pasarela, nada mas bajar)
      campbell: WALKWAY_CAMPBELL, nastasha: NEED_SAM,
      otacon: ["Bien hecho. ¡Conseguiste bajar!",
               "Snake: No fue fácil.",
               "Snake, la entrada que conduce de la pasarela a la Torre A está congelada. Si utilizas algo de C4, deberías poder pasar por ella.",
               STINGER_ROOM] }],
    [-> { $game_map&.map_id == 103 && $game_switches[215] && !$bag.has?(:CLIMBROPE) }, {   # (el tejado sin la cuerda de la planta baja)
      otacon: HIND_OTACON + ["Si tuvieses una cuerda, seguramente podrías cogerlos descendiendo desde el tejado.",
                             "He visto una cuerda en la planta baja de la Torre A."] }],
    [-> { $game_map&.map_id == 103 && $game_switches[215] }, {                   # (el tejado: el puente, destrozado; el Hind, ahi)
      campbell: ["¿La pasarela en el tejado de la torre A fue destruida? ...Eso no significa que no haya otro camino.",
                 "¿No hay una cuerda o alguna cosa por ahí?",
                 "Si tuviese una cuerda podría hacer rápel desde el tejado de la torre A a la pasarela de abajo.",
                 "¿Es usted experto haciendo rápel, no?",
                 "Tendrá que ir hacia la parte norte de la torre A y usar esa cuerda para hacer rápel y bajar a la pasarela.",
                 "Naomi: ¡Es muy peligroso! ¡Ese Hind apunta hacia Snake! ¡Y tendrá que usar las dos manos para hacer rápel!",
                 "Es cierto, ¡pero no hay elección! El Hind no maniobra en espacios reducidos. ¡Es la única oportunidad!",
                 "Mei Ling: ¡Es una locura!",
                 "Naomi: El coronel tiene razón. No hay otra solución."],
      otacon: HIND_OTACON,
      nastasha: HIND_NASTASHA }],
    [-> { $game_map&.map_id == 103 }, {                                         # (el tejado, nada mas llegar)
      campbell: ["Snake: ... He llegado al tejado.",
                 "Naomi: Debes sentirte agotado, Snake.",
                 "Snake: No es para tanto.",
                 "Naomi: Snake, te controlo minuciosamente. Tu ritmo cardiaco es alto y tu respiración es poco profunda.",
                 "¿Qué le pasa, Snake? ¿Ha perdido la forma con tanta carrera de trineos?",
                 "¿Ve la pasarela? Crúcela para llegar a la Torre B.",
                 "Luego descienda y siga hacia el norte."],
      otacon: ["Snake: Otacon, estoy en el tejado.",
               "Ha sido una escalada rápida.",
               "Snake: Quería subir despacio. Pero alguien me ha obligado a ir más rápido.",
               "Umm. Bueno, tranquilo porque hay un ascensor en la Torre B.",
               "Esa pasarela te conducirá hasta la Torre B."] }],
    [-> { tower? }, {
      campbell: ["La ruta por tierra está bloqueada por un glaciar. Suba a la Torre de comunicaciones para sortearlo.",
                 "La Torre de comunicaciones consiste en la torre A y la torre B. Ahora está en la torre A. Para llegar a la torre B, deberá usar la pasarela exterior."],
      otacon: ["Ten cuidado. Siempre hay muchos soldados vigilando la Torre de comunicaciones.",
               "La pasarela está exactamente entre las Torres de Comunicaciones. Ve hacia allí."] }]]

  # las llamadas de un momento de la historia, en cualquier mapa ([condicion, {contacto => lineas}], la primera que toque). Tras la charla con
  # Otacon (se va con el camuflaje) y hasta encontrar a Meryl en el B1 (MGS1)
  # Otacon, desde la celda, ya en camino (MGS1: tras su primera llamada y despues de la segunda tortura)
  OTACON_ON_WAY = ["Snake: Otacon.",
                   "Me dirijo hacia tu posición. ¿Puedes tranquilizarte?",
                   "Snake: Estoy tranquilo. Pero no sé cómo matar el tiempo.",
                   "De acuerdo. Estaré ahí en cuanto pueda."]
  # El campo nevado (MGS1, los textos del juego: cd1_radio.txt): cazando a Sniper Wolf y, vencida, la charla de los kurdos y la de Miller
  # (wolf_campo.rb: MGWolfHunt). Delante de las demas: si no, el Coronel seguia mandando a escalar la Torre de Comunicaciones
  CAMPO_CALLS = [
    [-> { campo? && $game_switches[MGWolfHunt::SW_DONE] }, {
      campbell: [["Por lo visto Wolf ha caído. Ahora vaya corriendo a la base subterránea de Metal Gear.",
                  "Es una pena. No deberíamos haber abandonado a los kurdos tras la Guerra del Golfo...",
                  "Snake: Escuche. No somos responsables de sus actos. Cada uno decide su destino, al margen de donde haya nacido.",
                  "Snake: Palabras como destino, karma... son solo una triste excusa para renunciar...",
                  "Naomi: No estoy de acuerdo, Snake. Si ella no hubiese nacido en medio de la guerra, quizás hubiese sido mucho más feliz.",
                  "Naomi: Y no se hubiera convertido en una asesina..."],
                 ["Snake, ¡dese prisa y vaya a la base subterránea de Metal Gear! La entrada debe de estar en la parte de atrás del Campo de Nieve."]],
      miller: [["Así que venció a Wolf, eh. Fue una estúpida al usar las mismas tácticas que en su primer encuentro.",
                "Pero recuerde: no baje la guardia hasta que haya confirmado una muerte."],
               ["Snake: Master, usted y yo... no somos nada más que perros, ¿no?",
                "No hable así, Snake. No deje que Sniper Wolf le amargue con palabras.",
                "Mire. No hay ningún soldado vivo que no se cuestione a sí mismo. Y si lo hay, no es más que un simple asesino.",
                "Pero alguien como Wolf... un soldado que no busca nada más que su propia muerte tampoco es bueno para nadie.",
                "Una vez empezó a buscar la muerte, fue el fin.",
                "Así es como acabará usted, Snake..."]],
      otacon: ["La entrada a la base subterránea de mantenimiento está al norte del Campo de Nieve.", "...Estaré vigilando, Snake..."] }],
    [-> { campo? }, {
      campbell: [["Por lo visto el tiempo empeora por momentos. Utilice los prismáticos.",
                  "Snake, Wolf está escondida en ese Campo de Nieve. Primero tendrá que descubrir dónde está."],
                 ["Aquí el frío es intenso, Snake. Las bayas se congelan enseguida.",
                  "Llévelas pegadas al cuerpo, bien tapadas, y no se le congelarán."],
                 ["Naomi: El tranquilizante que utiliza Wolf es diazepán.",
                  "Naomi: Una droga contra la ansiedad. Tiene un gran efecto en el sistema nervioso central y se usa como droga psicotrópica.",
                  "Snake: ¿Y cómo consigue que paren de temblar las manos?",
                  "Naomi: Los ansiolíticos también sirven para relajar los músculos."]],
      miller: [["¿Está en el campo nevado? Esa hierba alta es de Snover: en invierno bajan de las montañas y se quedan tan quietos que parecen pinos pequeños.",   # (sus
                "Los Piloswine no ven nada con tanto pelo: se guían por el olfato. Y no deje nada a la vista: los Sneasel trepan a los pinos con sus garras para robar huevos de los nidos."],   #   salvajes)
               ["Cuando la temperatura baja a menos 30 o menos 40 grados, la niebla se congela. Y entonces la humedad del aire se congela también.",
                "Parece muy bonito, pero limitará severamente su visión. Tenga cuidado."],
               ["Kipling, un poeta inglés que obtuvo el premio Nobel, dijo que una vez se superan los 65 grados norte, se está más allá de la protección divina y la ley humana.",
                "Para sobrevivir en esos entornos, hay que ser lo bastante fuerte como para no confiar ni en Dios ni en nadie."],
               ["En este frío, más del 70% del calor del cuerpo se pierde por la cabeza. Use algún tipo de sombrero.",
                "Snake: Los odio. ¿Servirá un pañuelo?",
                "Bueno, supongo que es mejor que nada."],
               ["Es fácil deshidratarse a temperaturas bajo cero. Asegúrese de recuperar sus fluidos.",
                "Pero ni se le ocurra comer nieve. De esa manera congelaría el estómago, y su temperatura corporal descendería.",
                "Derrita siempre la nieve y luego hiérvala antes de beberla."]] }]]
  # El alto horno y su pasillo de escaleras (MGS1, los textos del juego: cd1_radio.txt; los ratones, Rattata). Delante de las del campo
  HORNO_CALLS = [
    [-> { [115, 116].include?($game_map&.map_id) }, {
      campbell: [["La entrada a la base subterránea está más abajo.",
                  "Cerca de donde está, debe de haber un montacargas con el que podrá bajar. Trate de encontrarlo."],
                 ["El ascensor que lleva a la base subterránea estaba en el noreste de la planta baja. ¿No es así, Snake?"]],
      otacon: [["Snake: El ascensor está parado en un piso inferior y no sube más. ¿Hay alguna manera de hallar un ascensor que me pueda llevar más abajo?",
                "Ehh... sí hay uno, pero...",
                "¿Puedes ver la parte oeste del alto horno?",
                "¿Ves esa grúa, Snake? Creo que si bajas esos peldaños, podrás llegar al otro lado.",
                "Snake: ¿Has visto a alguien bajar por ahí alguna vez?",
                "No, pero he visto entrar Rattata.",
                "Snake: ¿Y te parezco acaso un Rattata?",
                "Y ten cuidado con la grúa."],
               ["¿Estás en la sala de calderas? Esas cañerías son muy viejas. De vez en cuando lanzan vapor, ten cuidado."],
               ["Hay un montacargas en la zona noreste de la planta baja. Puedes usarlo para ir a la base subterránea de Metal Gear.",
                "Lo verás enseguida, tiene acoplada una enorme luz de patrulla.",
                "Si bajas en ese montacargas, acabarás llegando a la base subterránea de Metal Gear.",
                "Está conectado para subir y bajar automáticamente entre el alto horno y la base subterránea de mantenimiento.",
                "No ha llegado aún... tendrás que esperar."]] }]]
  MONTA_PERMAFROST = ["Esto está en pleno permafrost: el suelo no se deshiela nunca. Más del 85% de Alaska es así."]
  MONTA_CALLS = [                                                            # el montacargas (MGS1, cd1_radio.txt, adaptado; los cuervos,
    [-> { $game_map&.map_id == 117 && !MGCargo.here? }, {                    #   Pokemon cuervo; en la leyenda, Murkrow y Honchkrow). Mientras se
      nastasha: ["Snake, ¿ese no es el ascensor que baja a la base subterránea?",   #   espera al ascensor 1, Nastasha
                 "Snake: Sí, pero no hay ningún botón para llamarlo.",
                 "Puede que llegue si esperas. Si no, pregúntale a Emmerich."] }],
    [-> { $game_map&.map_id == 117 || ($game_map&.map_id == 118 && MGCargo.lift == 1) }, {
      campbell: ["Snake, suba a ese ascensor y baje directamente a la base subterránea."],
      otacon: ["El ascensor es para transportar vehículos y materiales de construcción a la base subterránea de mantenimiento.",
               "Snake: ¿Por eso es tan grande?",
               "El ascensor en el que estás ahora es el ascensor 1.",
               "Ese ascensor no te llevará hasta abajo del todo, tendrás que cambiar al ascensor 2 en el punto de parada.",
               "Snake, el ascensor no se moverá si no aprietas el interruptor.",
               "Hay un panel de control, ¿no? Acércate y pulsa [el A]."],
      miller: MONTA_PERMAFROST }],
    [-> { $game_map&.map_id == 119 }, {
      campbell: [["Parece que el ascensor que usaba ya no baja más. Cámbiese al otro."], ["Metal Gear está justo abajo. ¡Póngalo en marcha!"]],
      otacon: [["Snake, ese es el punto de parada entre el ascensor 1 y el ascensor 2.",
                "Snake: ¿Por qué lo conectaron así?",
                "Bueno, durante mucho tiempo sí se podía utilizar un ascensor para bajar hasta el final del todo,",
                "pero me enteré de que lo cambiaron debido a algo que tenía que ver con la integridad estructural de la roca.",
                "El ascensor 2 está junto a ti, ¿no? Pásate a ese ascensor."],
               ["Si bajas en ese ascensor, llegarás al almacén. La base subterránea de mantenimiento de Metal Gear está justo después del almacén."]],
      miller: MONTA_PERMAFROST }],
    [-> { [120, 121].include?($game_map&.map_id) || ($game_map&.map_id == 118 && MGCargo.lift == 2) }, {
      campbell: ["Metal Gear está justo abajo, Snake. Siga adelante."],
      otacon: ["Snake: Por aquí hay muchos Pokémon cuervo.",
               "Hace ya tiempo que hay Pokémon cuervo por aquí.",
               "Pero por algún motivo su número empezó a aumentar en esta zona coincidiendo más o menos con la llegada de FOX-HOUND a la base.",
               "Es muy extraño. ¿Me pregunto qué significará...?"],
      miller: [["Los Pokémon cuervo se comen casi de todo: bayas, carne, desperdicios... Por eso aguantan incluso en un clima como este."],
               ["Dicen que un Murkrow vive tres veces más que un hombre, y un Honchkrow, tres veces más que un Murkrow.",
                "Es un cuento de viejas, pero sí viven más que muchos otros Pokémon pájaro."],
               MONTA_PERMAFROST] }]]
  # Tras la tercera terminal PAL (258: Miller era Liquid) y el Hangar de REX (130), hasta abrir la salida tras Liquid (259)
  NO_ANSWER = ["Snake: ...No contesta nadie. Solo ruido."]                  # (Miller, desde que se sabe que era Liquid y Liquid ha caido)
  REX_CALLS = [
    [-> { [132, 133].include?($game_map&.map_id) && $game_switches[198] }, {    # (final de Otacon: va con Snake en el jeep; MGS1, cd1_radio)
      otacon: ["¿Para qué estás usando el códec? Estoy aquí."] }],
    [-> { $game_map&.map_id == 133 }, {                                         # la salida, al amanecer (la escena del final)
      campbell: ["Snake: Coronel... ¿Me oye?", "Snake: <fs=21>Nada...</fs>"],
      otacon: ["Snake, ya estáis fuera... Ahora, a salir de esta isla."],
      nastasha: ["Has salido, Snake. Ya está. Ahora vive."],
      meiling: ["Snake... ¡lo has conseguido! ¡Estás vivo!"],
      miller: NO_ANSWER }],
    [-> { $game_map&.map_id == 132 }, {                                         # el túnel de escape (MGS1, cd1_radio.txt: el Coronel, arrestado)
      campbell: ["Snake: Coronel... ¿Coronel?", "Snake: <fs=21>No contesta...</fs>"],
      meiling: ["Snake, han arrestado al Coronel. No sé qué hacer...", "Puede que esta sea la última vez que guardes la partida."],
      otacon: ["Las compuertas del túnel ya están abiertas. ¡Coged un jeep y salid de ahí, Snake!"],
      nastasha: ["Tienes que salir de esa base cuanto antes, Snake. ¡Corre!"],
      miller: NO_ANSWER }],
    [-> { $game_switches[259] }, {                                              # el hangar, con Liquid vencido y la salida abierta
      campbell: NO_ANSWER,                                                   # (ya arrestado: la llamada de los B-2 va antes, en la escena)
      otacon: ["¡La compuerta de salida al túnel está abierta! Corre hacia el aparcamiento para escapar de la base, Snake."],
      nastasha: ["Lo lograste... Metal Gear ha caído. Sal de ahí antes de que pase algo peor."],
      meiling: ["¡No te entretengas ahí dentro, Snake! ¡Sal con vida!"],
      miller: NO_ANSWER }],
    [-> { $game_map&.map_id == 130 && $game_switches[262] && $game_switches[198] }, {   # (final de Otacon: Snake, solo)
      otacon: ["¡Snake! La compuerta de la derecha del hangar da al túnel de carga, y el túnel, al aparcamiento. ¡Date prisa!"] }],
    [-> { $game_map&.map_id == 130 && $game_switches[262] }, {                 # (Liquid vencido y el Coronel arrestado; ya abajo, a la salida)
      campbell: NO_ANSWER,
      otacon: ["¡Snake! La compuerta de la derecha del hangar da al túnel de carga, y el túnel, al aparcamiento. ¡Daos prisa!"],
      nastasha: ["Snake, van a bombardear la isla. ¡Sal de ahí cuanto antes!"],
      meiling: ["Snake... han arrestado al Coronel. No sé qué hacer... Sal de ahí con vida, por favor."],
      miller: NO_ANSWER }],
    [-> { $game_map&.map_id == 130 && $game_switches[261] }, {                 # (REX destrozado: Liquid, encima)
      otacon: ["¡Lo has conseguido, Snake! Metal Gear está destrozado... Pero Liquid sigue ahí encima. ¡Ten cuidado!"],
      campbell: ["Snake, Liquid sigue vivo. ¡Acabe con esto!"],
      nastasha: ["Metal Gear ha caído... pero Liquid no se rinde. ¡Cuidado, Snake!"],
      meiling: ["¡Snake, lo has destruido! Ahora, Liquid..."],
      miller: ["Liquid: Aquí arriba, hermano. Aún no hemos terminado."] }],
    [-> { $game_map&.map_id == 130 && !$game_switches[259] }, {
      campbell: [["¡Santo cielo! Metal Gear se mueve...",
                  "Snake, todo depende de usted. ¡Tiene que detener a esa cosa!"],
                 ["¡Destruya Metal Gear! ¡No queda tiempo!",
                  "Si usted no puede, tendré que utilizar mi última opción.",
                  "Snake: ¿Su última opción?",
                  "Tenemos un submarino listo para lanzar un ataque nuclear sobre la base.",
                  "Snake: ¡Qué demonios!"]],
      otacon: [["Snake, la armadura de REX es impenetrable. ¡No puedes dañarla con un ataque normal!",
                "Lo vi en los archivos secretos de Baker: REX lleva el Railgun, un láser de electrón libre en el ombligo, misiles en las rodillas y unos pisotones capaces de hacer temblar todo el hangar.",
                "Es un prototipo, pero llevan años probándolo en simulaciones. ¡Ten cuidado y protege a tus Pokémon!"]],
      nastasha: ["Soy analista militar y experta en armas de alta tecnología, pero Metal Gear juega en otra liga...",
                 "Ningún Pokémon puede pararlo solo. ¡Confía en tus Pokémon y atacad juntos, Snake!"],
      miller: ["Liquid: Te estoy esperando dentro de Metal Gear, querido hermano.",
               "Liquid: ¡Veamos si tus Pokémon pueden hacerle un rasguño al arma definitiva!"],
      meiling: [["¡No te rindas, Snake! ¡Puedes hacerlo!"],
                ["Por favor, Snake... prométeme que volverás con vida."]] }],
    [-> { MGCtrlGas.on? }, {                                                   # (encerrado en la sala de control con el gas: MGS1, cap. 24)
      otacon: ["¡Snake! ¡Han cerrado la sala de control y la están llenando de gas venenoso!",
               "Y ese cristal es antibalas: ni el ataque de un Pokémon podrá romperlo.",
               "Snake: ¿Puedes abrir el cierre de seguridad?",
               "Lo intentaré. ¡Aguanta un momento!"],
      campbell: ["¡Snake, salga de ahí como sea! Llame a Otacon: él conoce el sistema de seguridad de la base."],
      miller: ["Liquid: ¿Qué tal se respira ahí dentro, hermano?"],
      nastasha: ["Snake, ese gas es letal. Si tienes la máscara, póntela. Y pide ayuda a Otacon."],
      meiling: ["¡Snake! ¡Tienes que salir de ahí! Otacon puede abrir la puerta desde el sistema de seguridad."] }],
    [-> { $game_switches[258] && !$game_switches[259] }, {
      otacon: ["¿Qué estás haciendo? La puerta está abierta, Snake. ¡Rápido, busca a Liquid!"],   # (captura del autor: codec_llamadas/sala_control)
      campbell: ["Snake, lo siento... No supe ver que Master no era él. ¡No se quede ahí quieto! Persiga a Liquid antes de que lance la cabeza nuclear."],
      miller: ["Liquid: Ven a buscarme, hermano. Estoy muy cerca."],
      nastasha: ["Snake, ¿qué estás haciendo? ¡Busca a Liquid!"],
      meiling: ["Por favor, Snake... prométeme que volverás con vida."] }]
  ]
  # Tras Raven (236): almacen frigorifico (122), laboratorio secreto (123), llave caida al foso (254..255), pasaje (124) y base (125..128)
  RAVEN_SIDE = {
    nastasha: ["Parece ser que Raven lleva una fuerza tremenda en ese almacén helado.",
               "Si te enfrentas a él de cara te hará picadillo. Mantente cubierto tras los contenedores y atácale desde los flancos o por detrás."],
    otacon: ["La base subterránea de Metal Gear está justo al norte de ese almacén frigorífico, Snake. ¡Ten cuidado con Raven!"],
    miller: ["Pobrecitos... Los Pokémon cuervo también son criaturas vivas, y en este almacén helado vigilan cada paso que das."]
  }
  RAVEN_CALLS = [
    [-> { $game_map&.map_id == 122 && !$game_switches[236] && MGRaven.active? }, RAVEN_SIDE.merge(
      campbell: ["El cañón Vulcan de Raven y la fuerza de su Mamoswine le harán picadillo si le ataca de frente.",   # (las formas de herirle:
                 "Use los contenedores: pegado a él, puede golpearle por sorpresa.",                                  #   por el codec, no en las
                 "Si pega C4 en las cajas, puede detonarlo cuando pase al lado.",                                     #   instrucciones; el autor)
                 "Un Pokémon eléctrico, o con el Electrizador, puede soltarle una descarga si se le acerca.",
                 "Y desde el principio de un pasillo, un Pokémon con el Telescopio o con Francotirador puede alcanzarle de lejos."])],
    [-> { $game_map&.map_id == 122 && !$game_switches[236] }, RAVEN_SIDE.merge(
      campbell: ["…Snake, los terroristas ya habrán finalizado los preparativos para el lanzamiento. ¡No pierda tiempo!",
                 "Vulcan Raven es mitad nativo americano y mitad inuit. Le criaron como a un chamán y entrenó en Rusia con las fuerzas especiales Vympel.",
                 "No solo es fuerte: también es inteligente. Tenga cuidado ahí dentro."])]
  ]
  MOAT_KEY_CALLS = [
    [-> { $game_switches[254] && !$game_switches[255] }, {
      campbell: [["¡Encuentre la llave PAL! Cayó al canal de desagüe de abajo.",
                  "Use el detector de minas: funciona como detector de metales y la posición de la llave aparecerá cerca del agua."],
                 ["Snake, saque la llave de ese maldito Raticate. Vigile su ruta por el canal de desagüe del foso y córtele el paso."]],
      otacon: ["¡Los terroristas han terminado de introducir los códigos!",
               "Ahora solo se puede impedir el lanzamiento encontrando esa llave PAL en el foso de la planta baja y reintroduciendo los códigos."],
      miller: [["Snake, saque la llave de ese maldito Raticate. Vigile su ruta por el canal y atrápelo antes de que se escape."],
               ["Snake, el agua del foso está contaminada con residuos nucleares. Tenga cuidado ahí abajo.",
                "Si quiere saber más sobre esos residuos, llame a Nastasha al 141.52."]],
      nastasha: ["Snake, detecto altos niveles de radiación en la cascada y el canal de desagüe de esa base.",
                 "No te quedes más tiempo del necesario junto al agua radiactiva. Recupera esa llave rápido."] }]
  ]
  LAB_SECRETO_CALLS = [
    [-> { $game_map&.map_id == 123 && $game_switches[245] }, {
      campbell: ["Así que ArmsTech guardaba ahí al Pokémon original del que nació todo aquel experimento genético...",
                 "Con Mew libre, al menos queda una chispa de esperanza. Ahora salga de ahí y céntrese en detener a Metal Gear, Snake."],
      otacon: ["¿Lo liberaste del tanque? ¡Bien hecho, Snake!",
               "Ojalá todos los proyectos secretos de ArmsTech hubieran acabado así en vez de crear armas."],
      miller: ["Los Ditto de la sala han roto los tanques al marcharse Mew... Vaya sitio se ocultaba bajo esa cueva."],
      nastasha: ["Experimentos genéticos sellados desde 1972 y reabiertos para el programa Genoma... Qué locura, Snake."] }],
    [-> { $game_map&.map_id == 123 }, {
      campbell: ["Snake: Coronel, tras esa puerta de nivel 7 hay un laboratorio secreto de ArmsTech sellado desde hace años.",
                 "¿Un laboratorio oculto bajo la cueva? Tenga cuidado: no tengo ningún dato oficial de esas instalaciones."],
      otacon: ["¿Un laboratorio antiguo debajo de la cueva? ArmsTech cerró varios expedientes secretos de los años setenta... Mira bien las terminales, seguro que cuentan qué hacían ahí."],
      miller: ["Esa esclusa de aire y los tanques rotos no traen nada bueno. Si hay clones sueltos, no baje la guardia."],
      nastasha: ["Ese proyecto es anterior incluso al programa Genoma. Ten mucho cuidado con lo que guardaran en esos tanques, Snake."] }]
  ]
  NAOMI_CALLS = [
    [-> { [125, 126, 127, 128].include?($game_map&.map_id) && $game_switches[236] }, {
      campbell: [["Snake, si es por Naomi, ya me estoy ocupando. Deme un poco más de tiempo.",
                  "Snake: ¿Dónde está?",
                  "Sigue durmiendo.",
                  "Snake: Primero resulta que el Jefe DARPA era un impostor y ahora Naomi... ¿Qué demonios está pasando?",
                  "Lo siento, Snake. Un loco amenaza al mundo con un arma nuclear: eso es lo primero.",
                  "Vaya a la Sala de Control en el tercer piso de esa base subterránea y llame al Dr. Emmerich."],
                 ["La Sala de Control está en el tercer piso de la base subterránea, encima de Metal Gear. ¡No hay tiempo!"]],
      otacon: [["¿Ves la escalerilla que sube por el muro junto a Metal Gear? Puedes subir por ahí hacia los pisos de arriba.",
                "La Sala de Control está en el tercer piso. Sigo buscando los archivos secretos de Baker para darte una salida."],
               ["De la Dra. Naomi no sé nada, así que poco te puedo decir... Eso déjaselo al Coronel y sube a la Sala de Control."]],
      miller: [["Snake, estoy convencido: la mujer que se hace llamar Naomi es una espía. Y empiezo a pensar que Campbell también esconde algo."],
               ["Snake, el agua del foso de esa base está contaminada con residuos nucleares.",
                "Fueron muy descuidados al deshacerse del material radiactivo. Nastasha sabe todo sobre ello en el 141.52."]],
      meiling: ["¿Así que Naomi se comportaba de forma extraña...? Me niego a creer que sea una espía del enemigo.",
                "Snake: Yo tampoco quiero creerlo, pero...",
                "No lo digas, Snake."],
      nastasha: [["¿¡Naomi, una espía del enemigo!? ¡No puede ser!",
                  "Snake, deja eso en manos del Coronel. Tú céntrate en detener a Metal Gear."],
                 ["Snake, detecto niveles altos de radiación en la cascada y el foso de desagüe. Todavía no existe un programa serio de tratamiento de residuos nucleares allí."]] }],
    [-> { $game_switches[236] && !$game_switches[245] && !$game_switches[258] && (122..128).include?($game_map&.map_id) }, {
      otacon: [["Con la tarjeta de nivel 7 que soltó Raven podrías abrir aquella puerta sellada de la Cueva, antes de salir al pasillo de Wolf.",
                "Si puedes volver atrás antes de enfrentarte a REX, merece la pena ver qué escondía ArmsTech allí abajo."],
               ["Ese camino lleva a la base subterránea donde tienen a Metal Gear. Ten cuidado con las trampillas del pasaje y las cámaras de la Sala de Control, Snake."]] }],
    [-> { $game_map&.map_id == 124 && $game_switches[236] }, {
      campbell: [["Snake, si es por Naomi, ya me estoy ocupando. Ahora cruce ese pasaje subterráneo hasta la base de Metal Gear."],
                 ["Al otro lado de ese pasaje de desagüe está la base subterránea. ¡Dese prisa!"]],
      otacon: ["Ese pasaje lleva directamente a la base subterránea donde tienen a Metal Gear. Cuidado con las trampillas del suelo, Snake."],
      miller: [["Snake, estoy convencido: la mujer que se hace llamar Naomi es una espía. No se fíe de Campbell tampoco."],
               ["El agua de ese pasaje está contaminada con residuos nucleares y llena de Pokémon de veneno. No baje la guardia en las pasarelas."]],
      meiling: ["¿Así que Naomi se comportaba de forma extraña...? No... no puedo creer que sea una espía."],
      nastasha: ["Ese canal transporta aguas residuales contaminadas de la planta. Todavía hace falta un programa serio de tratamiento de residuos..."] }],
    [-> { $game_switches[236] }, {                                       # (236: Raven, vencido; MGRaven::SW_DONE)
      campbell: [["Snake, si es por Naomi, ya me estoy ocupando. Deme un poco más de tiempo.",
                  "Snake: ¿Dónde está?",
                  "Sigue durmiendo.",
                  "Snake: Primero resulta que el Jefe DARPA era un impostor y ahora Naomi... ¿Qué demonios está pasando?",
                  "Snake: Y supongo que usted no sabe nada, ¿no?",
                  "Lo siento, Snake.",
                  "Un loco amenaza al mundo con un arma nuclear. Eso es lo que debería preocuparnos ahora.",
                  "Vaya a la Sala de Control de la base subterránea y evite el lanzamiento. Y llame al Dr. Emmerich.",
                  "Snake: La Sala de Control está en la base subterránea, ¿no?",
                  "¡No hay tiempo!"],
                 ["Snake, dese prisa y vaya a la base subterránea de Metal Gear. Está al norte del almacén donde luchó con Raven."]],
      miller: [["Snake, estoy convencido: la mujer que se hace llamar Naomi es una espía.",
                "Y empiezo a pensar que Campbell también esconde algo. No se fíe de él."],
               ["Snake: Master, quiero preguntarle por Naomi.",
                "Sigo mirando los detalles, pero la cosa pinta mal. ¿Nunca llegó a sospechar de ella, Snake?",
                "Snake: ...",
                "No baje la guardia, Snake."]],
      meiling: ["¿Así que Naomi se comportaba de forma extraña...?",
                "No... no puedo creer que Naomi sea una espía del enemigo. Me niego a creerlo.",
                "Snake: Yo tampoco quiero creerlo, pero...",
                "No lo digas, Snake."],
      nastasha: ["¿¡Naomi, una espía del enemigo!? ¡No puede ser!",
                 "Snake: Yo tampoco me lo creo, pero...",
                 "Snake, deja eso en manos del Coronel. Tú céntrate en detener a Metal Gear.",
                 "Snake: Tienes razón..."],
      otacon: ["De la Dra. Naomi no sé nada, así que poco te puedo decir...",
               "Pero eso mejor déjaselo al Coronel. ¿No deberías ir ya a la Sala de Control?"] }]]
  # La Llave PAL, desde que se recupera hasta la tercera terminal (MGS1, cd1_radio.txt, resumido; pal.rb): segun la terminal que toca y
  # la forma que tiene la llave. Delante de las de Naomi
  PAL_IC = ["Se trata de una llave IC. Sus clavijas y su cuerpo están hechos de una aleación maleable de memoria.",
            "Si no cambia a la forma correcta, la terminal de la Sala de Control no la reconocerá.",
            "Y ojo: solo le afecta la temperatura si la llevas en la mano. Sácala de la mochila donde quieras cambiarla y guárdala después."]
  def self.pal_at?(i, f) = $game_switches[MGPal::SW_BACK] && (i.zero? || $game_switches[MGPal::SW_DONE[i - 1]]) && !$game_switches[MGPal::SW_DONE[i]] &&
                           (f == true || (f == :other) == (MGPal.form != MGPal::FORMS[i]))
  PAL_CALLS = [
    [-> { pal_at?(0, :other) }, {
      otacon: ["Snake, la llave ha cambiado de forma. ¡Debes devolverla a la temperatura de la sala!"] + PAL_IC,
      campbell: ["Snake, la llave ha cambiado de forma. Eso no es bueno. Cámbiela otra vez."] }],
    [-> { pal_at?(0, true) }, {
      otacon: ["¿Has encontrado la llave? Primero va la llave a temperatura de la sala. Métela en la terminal de la izquierda."],
      campbell: ["Ya tiene la llave... bien. Ahora vuelva a la Sala de Control y use la llave para reintroducir los códigos PAL.", "¡Evite el lanzamiento!"] }],
    [-> { pal_at?(1, :other) }, {
      otacon: PAL_IC + ["Y ahora tienes que enfriar la llave.", "Snake: ¿Y dónde debería hacerlo?", "Esto es Alaska. Sal afuera, hace frío en todas partes.",
                        "Pero estás cerca del almacén donde te enfrentaste a Raven, ¿no? Está en pleno permafrost y no tiene calefacción."],
      campbell: ["Tiene que bajar la temperatura de esa llave. ¡Busque un lugar frío!"] }],
    [-> { pal_at?(1, true) }, {
      otacon: ["Parece que has cambiado bien la forma de la llave. Métela en la terminal de en medio de la Sala de Control.",
               "Antes de que vuelva a su forma original."],
      campbell: ["Bien. La llave ha cambiado de forma. ¡Vaya rápido a la Sala de Control, Snake!"] }],
    [-> { pal_at?(2, :other) }, {
      otacon: PAL_IC + ["¿Algún sitio caliente? ¿Qué tal el alto horno?",
                        "El problema es que, si al volver pasas por un sitio frío, la llave podría cambiar otra vez de forma. Tienes que volver deprisa."],
      campbell: ["Snake, ¿qué está haciendo? Tiene que calentar la llave. Busque un lugar caliente."] }],
    [-> { pal_at?(2, true) }, {
      otacon: ["Parece que has cambiado bien la forma. La última va en la terminal de la derecha de la Sala de Control.",
               "Pero cuidado: si estás mucho tiempo en un sitio frío, volverá a su forma original. Date prisa."],
      campbell: ["Bien. La llave ha cambiado de forma. ¡Vaya rápido a la Sala de Control, Snake!"] }]]
  # el posjuego (tras los creditos: no al repetir el final, que lo apaga hasta ellos): lo de cada uno ya con la mision acabada, no lo de la
  # huida (el autor). Otacon, hasta ir a su laboratorio, te llama alli; despues, la VR. Meryl, en el final de Otacon, no contesta
  POST = { campbell: [["La misión ha terminado, Snake. Si quiere echar un vistazo a la isla Akun, pida que le recojan: el globo le dejará en la costa."],
                      ["Cuando quiera ir a otra zona, elija «Pedir recogida». Le dejaremos en cualquier sitio por el que ya haya pasado."]],
           otacon: [["Cuando quieras, túmbate en la camilla de mi laboratorio y entra en las VR Missions."],
                    ["En el simulador no te curo entre combates, Snake: lleva la mochila bien surtida."]],
           meiling: ["Snake, ¡cuánto tiempo! Aquí sigo, por si quieres guardar la partida."],
           nastasha: ["Se acabó, Snake. Ahora te toca vivir. Y si vas a esa isla volcánica, ten cuidado: lo que no se conoce, no se subestima."],
           naomi: ["Snake... Gracias por lo de mi hermano. Y recuerda lo que te dije: vive."],
           meryl: ["¿Ya me echas de menos, Dave?"],
           miller: NO_ANSWER }
  POST_CALLS = [
    [-> { $game_switches[MGEscape::SW_CLEARED] && $game_switches[198] }, { meryl: ["Snake: <fs=21>...Meryl.</fs>"] }],   # (198: el final de Otacon)
    [-> { $game_switches[MGEscape::SW_CLEARED] && !$game_self_switches[[96, 40, "A"]] }, POST.merge(   # (aun sin ir a su laboratorio:
      otacon: ["Estoy en mi laboratorio, en el B2 del almacén. Pide que te recojan y vente: tengo algo que enseñarte."])],   #   tools/lab_events.rb)
    [-> { $game_switches[MGEscape::SW_CLEARED] }, POST]]
  STORY_CALLS = POST_CALLS + REX_CALLS + PAL_CALLS + MOAT_KEY_CALLS + LAB_SECRETO_CALLS + NAOMI_CALLS + RAVEN_CALLS + HORNO_CALLS + MONTA_CALLS + CAMPO_CALLS + TOWER_CALLS + [
    [-> { $game_switches[202] && !MGGear.taken? && $game_switches[208] }, {   # tras la fuga con el Ketchup (capturas del autor,
      otacon: ["Descubriste lo que yo estaba pensando, ¿eh?", "No puedo creer que haya funcionado."] }],   #   referencias/codec_llamadas/tras_fuga/)
    [-> { $game_switches[202] && MGGear.taken? && $game_self_switches[[100, 32, "D"]] && $game_map.map_id == 100 && MGCell.in_cell? }, {   # la celda, abierta por el Ninja
      campbell: ["Snake: Coronel, la puerta de la celda está abierta. Y el guardia, tirado en el suelo.",           #   (y Snake aun dentro)
                 "Snake: He visto una silueta... con un camuflaje como el de Otacon.",
                 "¿El Ninja? ¿Por qué iba a ayudarle? ...No pierda el tiempo con eso. ¡Salga de ahí!"],
      otacon: ["Snake: Otacon, ¿has sido tú el que ha abierto la puerta?",
               "¿La puerta? No... ¡yo no he sido!",
               "Snake: Entonces ha sido él...",
               "Sea quien sea, ¡sal de ahí ahora que puedes!"] }],
    [-> { $game_switches[202] && MGGear.taken? }, {                    # fuera de la celda, sin el equipo aun (el Coronel: los textos del juego,
      campbell: ["Snake, espere un momento. Olvidó coger sus cosas.",                                                                  #   referencias/mgs_textos_es/)
                 "Seguramente las tienen guardadas por ahí cerca."],
      otacon: ["¡Has salido! Perdona que no pudiera hacer más... ese guardia me daba pánico.",
               "Tus cosas tienen que estar cerca de la sala donde te torturaron. Busca por allí."] }],
    [-> { $game_switches[202] && !MGGear.taken? && !$game_switches[MGHind::SW_DONE] }, {   # tras la fuga y con el equipo recuperado, de camino a la Torre de Comunicaciones
      campbell: ["Para llegar a la base subterránea donde está Metal Gear, tendrá que escalar la Torre de comunicaciones por el lado norte de la cueva."],
      miller: ["Ahora que ya ha recuperado sus cosas, debería hacer un repaso de lo que tiene.",
               "Si es lento buscando un objeto en la batalla, podría morir."],
      otacon: ["Baja por el pasadizo subterráneo del norte de la Cueva y llegarás a las Torres de Comunicaciones. Su pasarela te dejará pasar por encima del glaciar."],   # (sin el Ketchup)
      nastasha: ["Snake, ve rápido a la Torre de comunicaciones."] }],
    [-> { $game_switches[MGHind::SW_DONE] }, {                         # (tras el Hind, donde no haya otra: a la base de REX; Miller, sus Pokemon de cada zona)
      campbell: ["Metal Gear está en la base subterránea de mantenimiento, más allá del campo de nieve. Dese prisa, Snake."],
      otacon: ["La base subterránea de mantenimiento está más allá del campo de nieve, al norte de la Torre B. Ten cuidado, Snake."] }],
    [-> { $game_switches[205] && MGGear.taken? }, {                    # en la celda, tras la segunda tortura (capturas del autor,
      miller: ["No diga nada para burlarse o enfadar a la persona que le tortura. Si la provoca mucho, será mucho peor para usted.",
               "Tiene que reservar sus fuerzas."],
      otacon: OTACON_ON_WAY }],                                         #   celda/tras_tortura2_*; el Coronel, Nastasha y Mei Ling, las de antes)
    [-> { $game_switches[203] && MGGear.taken? }, {                    # en la celda, tras la tortura y la llamada al Coronel (MGS1, cap. 15-16), hasta
      campbell: [CELL_CAMPBELL = ["Snake, eso es una celda. No puede abrir la puerta desde dentro. Tendrá que quitarle como sea la llave al guardián.",   #   recuperar el
                                  "Snake: Sí, ¿pero cómo?",               #   equipo: el texto del juego (capturas del autor, referencias/codec_llamadas/
                                  "Naomi: ¿Por qué no intentas desaparecer?"],   #   celda/; la del Coronel, la de tras la segunda tortura: de antes, no hay)
                 ["Naomi: Snake, ¿has oído estornudar al guardia?",     # (la segunda vez, el resfriado del guardia: MGS1, escrita a nuestra manera;
                  "Snake: Cada dos minutos. No hay quien pegue ojo.",   #   despues, otra vez la primera: next_call)
                  "Naomi: Tiene un buen resfriado. Con este frío, y sin un Pokémon de fuego que le caliente el puesto...",
                  "Si está enfermo, tendrá que ir al aseo más de una vez. Y también tiene que dormir, como todo el mundo.",
                  "Esa será su oportunidad, Snake. Espere."],
                 CELL_CAMPBELL],
      miller: ["Normalmente, cuando un soldado cae prisionero, solo debe confesar los 4 Grandes. O sea, nombre, graduación, número de serie y fecha de nacimiento. Pero usted ya lo sabe, Snake.",
               "No quiero que les cuente nada. Afortunadamente, usted es fuerte y sabe resistir."],
      otacon: [["Snake: Otacon, ¿te encuentras bien?",                # (dos llamadas seguidas: next_call)
                "Sí. Gracias al camuflaje óptico, sin duda.",
                "Snake: Quiero pedirte un favor. Te necesito.",
                "Esperaba que me lo pidieses. ¿Qué debería hacer?",
                "Snake: Me han capturado. Estoy encerrado en esta celda. Cerca hay una gran máquina de tortura.",
                "Okay. Ya lo sé. Está cerca. Llegaré ahí enseguida.",
                "Snake: Gracias."],
               OTACON_ON_WAY],
      nastasha: ["El que estés encerrado no significa que no tengas ocasión de escapar.",
                 "Mantén los ojos abiertos, escucha bien y, cuando puedas, escápate."] }],
    [-> { $game_switches[185] && !$game_switches[186] && !$game_switches[187] }, {   # con el Telescopio, hasta que empieza el duelo con Wolf (MGS1, con el PSG-1)
      otacon: ["............", "Snake: ¿Qué pasa?", "Wolf...", "Eh... yo...", "Olvídelo."] }],
    [-> { $game_switches[187] && !$game_switches[197] }, {              # Wolf vencida, hasta la emboscada (MGS1: el Coronel pregunta por Meryl)
      campbell: ["Buen trabajo con Wolf, Snake. ¿Y Meryl? ¿Está bien?",
                 "Snake: No lo sé. No la veo por ninguna parte.",
                 "¿Cree que se la han llevado? Encuéntrela, Snake. Cuento con usted."] }],
    [-> { $game_switches[185] && !$game_switches[197] }, {              # con el Telescopio: en el duelo con Wolf y tras vencerla, hasta la emboscada (MGS1, las mismas; el
      campbell: ["Naomi: El tranquilizante que utiliza Wolf es diazepán.",  #   diazepan, el de Wolf: aqui dispara el Pokemon)
                 "Snake: ¿Diazepán?",
                 "Naomi: Una droga contra la ansiedad que lleva benzodiazepán.",
                 "Naomi: Tiene un gran efecto en el sistema nervioso central y se usa como droga psicotrópica.",
                 "Snake: ¿Y cómo consigue que paren de temblar las manos?",
                 "Naomi: Los ansiolíticos también sirven para relajar los músculos.",
                 "Naomi: Se usan mucho para tratar males psicosomáticos como la ataxia automática o como pre-anestésico para calmar al paciente antes de operarle.",
                 "Snake: Ya veo.",
                 "Naomi: Pero ten cuidado. Si se usa el diazepán en grandes dosis durante mucho tiempo, se convierte en adictivo como el alcohol.",
                 "Naomi: Un adulto no debe tomar más de 4 dosis diarias, de entre 2,5 y 5 miligramos cada una. Y a un Pokémon, ni se te ocurra dárselo.",
                 "Snake: Vaya, hablas como un médico.",
                 "Naomi: Soy científica."],
      miller: ["No saque a sus Pokémon a menos que lo necesite. Si puede salir de un problema usando las manos y los pies, hágalo.",
               "Si no puede, saque a sus Pokémon."],
      otacon: ["............"],
      meiling: ["Snake, ¿no es un buen momento para guardar la partida?",
                "Snake: ¿Qué está pasando?",
                "No estoy segura... Algo me huele mal.",
                "Snake: ¿Te huele mal? ¿Algo se ha podrido?",
                "No, lo digo en serio... es como un presentimiento..."],
      meiling_end: ["Snake, todo depende de ti..."],                   # (con lo que acaba, tras preguntar si guarda: MGMeiLing.call)
      nastasha: ["¿Un tranquilizante?",
                 "Sí. Oí decir que Sniper Wolf los usa para evitar que sus manos le tiemblen.",
                 "Quizás deberías probarlo tú también. Mandar a un Pokémon a la mira de Wolf pone de los nervios a cualquiera."] }],
    [-> { $game_switches[184] && !$game_switches[185] }, {              # Meryl, herida por Sniper Wolf en el Pasillo subterraneo (MGS1; el
      meiling: ["Snake... si la dejas ahí, Meryl morirá.",                    # (MGS1: Mei Ling, con Meryl herida)
               "Pero no hagas ninguna tontería. Esto es la guerra, y lo primero es seguir con vida."],
      campbell: ["Naomi: Sniper Wolf es la mejor tiradora de FOX-HOUND.",                                   #   rifle con mira telescopica, el PSG-1: el
                 "Naomi: Todo el mundo sabe que la mujer es más paciente que el hombre, pero Sniper Wolf puede estar una semana sin dormir, ni comer... nunca pierde de vista el objetivo.",   #   Telescopio)
                 "Naomi: Y además de eso, toma diazepán, por lo que nunca le tiemblan las manos."],
      miller: ["La herramienta más importante que necesita para ser un buen francotirador son sus sentidos.",
               "Ninguna instrucción puede cambiarlos. Si uno nace con los sentidos dormidos, nunca será un buen francotirador.",
               "Como la habilidad Francotirador de algunos Pokémon: con eso se nace."],
      otacon: ["Snake: Otacon, ¿ha visto un Telescopio en alguna parte?",
               "¿Un Telescopio? ¿Para qué lo quiere?",
               "Snake: Han disparado a Meryl... ha sido un francotirador.",
               "Un Sniper...",
               "Snake: Necesito un Telescopio para que uno de mis Pokémon le devuelva el disparo desde lejos.",
               "He visto uno en la armería del sótano del 2.º piso del Hangar de Tanques.",
               "Snake: ¿El sótano del 2.º piso del Hangar de Tanques? ¿Tengo que volver otra vez allí?",
               "Emm... sí.",
               "Snake: ¿Qué demonios le pasa, Otacon?",
               "... Nada."],
      nastasha: ["Snake, no puedes ganar sin un Telescopio... ni salvar tampoco a la chica.",
                 "Busca uno. Solo así podrás salvar a Meryl."] }],
    [-> { $game_map&.map_id == 98 && $game_switches[172] && !$game_switches[184] && $bag.has?(:NIGHTVISIONGOGGLES) }, {   # en la Cueva, a oscuras (MGS1, cd1_radio):
      campbell: ["Cuidado. Los Mightyena tienen ventaja en la oscuridad: ven mejor que usted y además tienen muy buen olfato.",   #   con las gafas
                 "Mejor que use las gafas de visión nocturna."] }],
    [-> { $game_map&.map_id == 98 && $game_switches[172] && !$game_switches[184] }, {   # (y sin ellas)
      campbell: ["Cuidado. Los Mightyena tienen ventaja en la oscuridad: ven mejor que usted y además tienen muy buen olfato.",
                 "Pregúntele a Emmerich dónde están las gafas de visión nocturna."] }],
    [-> { $game_switches[172] && !$game_switches[184] }, {   # (hasta que Wolf hiere a Meryl: despues, lo de cada momento)                                      # tras la muerte de Psycho Mantis (MGS1)
      campbell: ["Parece que Meryl está bien. Gracias, Snake.",
                 "Naomi: ...",
                 "Snake, ya no queda tiempo. Tiene que darse prisa y llegar a la base subterránea.",
                 "Debería poder ir hacia el norte desde la Sala del Comandante.",
                 "Y use las gafas de visión nocturna en los sitios oscuros. Si las busca, están en el laboratorio del almacén de cabezas nucleares."],
      miller: ["Psycho Mantis... qué tipo tan patético. Nació con las herramientas adecuadas, pero nunca supo utilizarlas..."],
      otacon: [["Un soldado psíquico... menuda tristeza. Supongo que luchar era todo lo que sabía hacer...",   # (dos llamadas: next_call)
                "Snake: ¿Está sintiendo pena por él?",
                "Mantis tenía poderes increíbles... fantásticos. Quizás ese poder se podía haber usado para hacer feliz a la gente...",
                "Es muy triste ver que todo ese poder se ha usado solo para la guerra.",
                "Snake: ..."],
               ["Hay unas gafas de visión nocturna cerca de mi laboratorio, en el mismo piso. Úsalas en los sitios oscuros, Snake."]],
      nastasha: ["Es tan irónico. La gente trabaja como esclavos para pagar armas que nunca deben utilizarse... armas que apuntan a esa misma gente. ¡Una locura!"] }],
    [-> { $game_temp.mg_meryl_codec }, {                                # antes del combate contra Meryl, controlada por Mantis (mantis.rb)
      campbell: ["Snake, Meryl no es ella misma. ¡No le haga daño!",
                 "Naomi: Es Psycho Mantis, controlando a Meryl... y a sus Pokémon. Esa aura oscura es suya. La melodía es su música de control mental.",
                 "No le ponga la mano encima. Debilite a sus Pokémon: sin ellos, Mantis no podrá seguir usándola."],
      miller: ["Está utilizando a Meryl. Usted es un experto en combates Pokémon, ¿no? Deténgala sin hacerle daño, eso es todo."],
      otacon: ["Alguien debe de estar controlando a Meryl. Haga algo por ella, Snake... sálvela.",
               "Snake: ¿Y qué debería hacer? Ni siquiera sé dónde está ese tipo.",
               "Seguramente está muy cerca de ahí. Pero es invisible."],
      nastasha: ["Meryl no es la misma, se nota. ¿La habrán drogado?"] }],
    [-> { MGMantis.active? }, {                                         # en el minijuego de Mantis: lo que le falta a la de Otacon
      otacon: ["Seguramente está muy cerca de ahí. Pero es invisible.",
               "Snake: ¿Cómo?",
               "Camuflaje óptico. Tecnología que yo desarrollé...",
               "El camuflaje óptico funciona al combar la luz alrededor del usuario de manera que éste se hace casi invisible.",
               "Pero si tuviese unas Gafas Térmicas, entonces podría verlo.",
               "En fin, no puede verle únicamente con los ojos, pero debe de haber alguna manera de hacer que se muestre."] }],
    [-> { $game_switches[166] && !$game_switches[168] }, {
      otacon: [["¿Aún no ha encontrado a Meryl?",                         # (dos llamadas: next_call; la segunda, la pista de MGS1)
                "Snake, el Almacén de cabezas nucleares en el que está tiene un piso superior y dos sótanos.",
                "¿Por qué no busca ahí también?"],
               ["Snake: Meryl va disfrazada de soldado Genoma. ¿Cómo la distingo?",
                "Fíjese en cómo anda. Una mujer no camina igual que un hombre, por mucho uniforme que lleve.",
                "Y si la sigue hasta algún sitio al que solo vayan mujeres... ahí podrá hablar con ella a solas."]],
      campbell: ["Bien, parece ser que de momento ha rescatado a Emmerich.",
                 "Snake: Sí. Con ese camuflaje óptico, podrá esconderse y ponerse a salvo.",
                 "Snake: Gray Fox... No puedo creerlo... Pero el problema real es su sobrina.",
                 "El modo en que el códec se cortó me tiene preocupado. Debe de haberle pasado algo a ella...",
                 "Naomi: ¿Estás preocupado? ¿Por Meryl?",
                 "Snake: No exactamente. Pero ella tiene las llaves de anulación del código detonador.",
                 "Snake: Y son la última oportunidad para impedir el lanzamiento.",
                 "Naomi: Eres un tipo frío, Snake. ¿Tu misión es más importante que la vida de tus compañeros?",
                 "Snake: Es la guerra. Aquí se trata de sobrevivir. A veces hay que ser frío para poder sobrevivir.",
                 "Naomi: Sí, pero...",
                 "Snake, de todas formas quiero que encuentre a Meryl enseguida.",
                 "Snake: Lo entiendo."],
      nastasha: ["Snake: Otacon dijo que hoy se pueden diseñar y probar nuevas armas nucleares en un simulador virtual sin que haga falta explosionar un dispositivo nuclear, ¿es cierto?",
                 "Sí, es cierto. Desde que se fundó la DARHT y la NIF, se han recogido muchos datos referentes a la fisión y fusión nucleares.",
                 "También hay toneladas de datos acumulados de las pruebas nucleares realizadas en los últimos 40 años.",
                 "Con la rapidez de procesamiento de los superordenadores, pueden diseñar una nueva arma nuclear con simuladores de realidad virtual."],
      meiling_save: ["Un sabio que protege su propia comodidad no debe ser considerado un sabio.",   # (al llamarla: su proverbio de este momento)
                     "Einstein lo dijo de otro modo: solo vale la pena vivir una vida entregada a los demás.",
                     "Por eso estudié en el MIT en lugar de Princeton o Vassar como mis amigos.",
                     "Quería estudiar física aplicada, no solo teoría. Quería hacer cosas por la gente.",
                     "El Sistema de Radar Sóliton o el Sistema Códec... quería hacer algo que tuviese utilidad para la gente.",
                     "Y creo que el Dr. Emmerich pensaba lo mismo que yo.",
                     "Pero a él le utilizaron... lo usaron para crear una horrible máquina asesina.",
                     "Quizás fuese mejor que los ingenieros dejásemos de hacer cosas... no sé qué pensar.",
                     "Snake: .........."] }],
    # con Meryl ya contigo (te sigue, tras el aseo del B1)
    [-> { $game_switches[168] && !$game_switches[184] }, {   # (hasta que Wolf hiere a Meryl)
      campbell: ["Snake: Coronel, su sobrina está bien.",
                 "¡Gracias al cielo!",
                 "Snake: No podemos relajarnos... aún.",
                 "Lo sé, Snake...",
                 "Snake: Es toda una mujer.",
                 "Como jefe de esta operación, no puedo pedirle que vigile a Meryl, pero...",
                 "Snake: ¿El deber primero?",
                 "Quizás me equivoqué... al enviar a mi propia sobrina a la guerra.",
                 "Snake: Ella sabe lo que es el deber.",
                 "Ya lo sé, Snake...",
                 "Snake: Pero lo que quiero saber es ¿cuál es la intención real de estas maniobras militares?",
                 "No lo sé. Como le dije, no soy nada más que un intermediario.",
                 "Snake: ¿Están controlando los militares esta transmisión?",
                 "Por supuesto.",
                 "Snake: Entiendo. El mundo es el escenario y nosotros solo actores, ¿no?",
                 "Sí, pero incluso los actores influencian la obra.",
                 "Solo espero que seamos capaces de evitar un triste final."],
      miller: ["Consiguió comunicar con Meryl. Bien... Ahora ya debe tener las llaves que anularán el código de detonación.",
               "Debería darse prisa, cada vez nos queda menos tiempo."],
      nastasha: ["Encontraste a Meryl. Bien."],
      otacon: ["Menos mal que Meryl está bien. Es una mujer dura, ¿no? Aunque cuando la ves, es difícil darse cuenta de lo dura que es.",
               "Snake: Deben de ser los andares.",
               "Ja ja ja. Bueno, me alegro de que esté bien.",
               "Snake: Y me ha dado una llave. Creo que la puedo utilizar para impedir el lanzamiento.",
               "Vaya a la base subterránea de mantenimiento de Metal Gear. Ahí está el sistema de Input del código detonador."] }]
  ]
  ONCE = %i[nastasha meiling_save]                                       # (estas, una sola vez; despues, lo habitual)

  # una llamada de STORY_CALLS que se cuenta una sola vez (si toca y aun no se ha contado; se apunta por su primera linea, que no cambia
  # al meter llamadas nuevas delante)
  def self.once(who)
    STORY_CALLS.each do |cond, lines|
      next if !lines[who] || !cond.call
      told = ($PokemonGlobal.mg_nastasha_zone ||= {})
      calls = lines[who].first.is_a?(Array) ? lines[who] : [lines[who]]   # (varias llamadas: cada una, una vez y en orden)
      call = calls.find { |c| !told[c.first] } or return nil
      told[call.first] = true
      return call
    end
    nil
  end
  # (cada zona: [condicion, {contacto => lineas}], o una lista de ellas: la primera que se cumpla y tenga algo de ese contacto)
  # De una lista, una al azar que no haya salido aun; cuando ya han salido todas, vuelven a entrar (y la de la ultima vez no repite enseguida).
  # La bolsa de cada lista va en la partida ($PokemonGlobal.mg_bags)
  def self.pick(key, n)
    bags = ($PokemonGlobal.mg_bags ||= {}); bag = (bags[key] ||= [])
    bag.select! { |i| i < n }
    if bag.empty?
      bag.concat((0...n).to_a.shuffle)
      bag.push(bag.shift) if n > 1 && bag.first == (bags[:"#{key}_last"])
    end
    bags[:"#{key}_last"] = bag.shift
  end

  def self.zone_lines(who)
    z = ZONE_CALLS[MGTruck.place($game_map&.map_id)] or return nil        # (dentro del camion, las de donde este aparcado)
    (z[0].is_a?(Proc) ? [z] : z).each { |cond, lines| return lines[who].map { |l| _INTL(l) } if lines[who] && cond.call }
    nil
  end

  # Las charlas de Miller al llamarle (MGS1), una al azar (pick); :tip, el consejo de la zona
  MILLER_TALKS = [
    ["La voz interior que le avisa de un peligro cercano... no se aprende en las maniobras.",
     "Tiene que haber sobrevivido a algunos peligros... haber visto amigos saltar por los aires antes de aprender el truco."],
    ["También es importante poder controlar las funciones corporales.",
     "Nunca se sabe cuándo va a empezar una larga aventura, por lo que debe estar preparado para sentarse ante el monitor mucho rato si hace falta."],
    ["En la guerra, una fracción de segundo puede suponer la diferencia entre ganar y perder. No dude.",
     "Cuanto más despacio reaccione, más posibilidad tiene de ser derrotado."],
    ["Snake, divide y vencerás. Trate de enfrentarse al enemigo uno a uno."],
    ["Snake, tiene que pensar. Su mente es su arma más peligrosa. Si las cosas empiezan a complicarse mucho, trate de simplificar sus pensamientos.",
     :tip, "También puede pedirle consejo a Campbell."]
  ]

  # Consejo de supervivencia de Miller segun la zona: los tipos de Pokemon que llevan los Genoma de alli
  # lo que cuenta Miller de los Pokemon salvajes de una zona (como los Rattata de los conductos: duct_events.rb), la primera vez que se le
  # llama desde alli (PBS encounters: los de cada mapa)
  MILLER_HABITATS = {
    91 => ["Ese cañón es buen sitio para Pokémon de hielo. Los Cubchoo siempre llevan el moco colgando: si se les congela, saben que va a nevar fuerte.",
           "Y los Snover bajan cuando arrecia la ventisca. Si los ve, busque refugio... o aprovéchelo para esconderse entre ellos."],
    98 => ["¿Está en la cueva? Fíjese en el techo: los Woobat duermen ahí colgados, pegados a la roca con la nariz.",
           "Si ve marcas en forma de corazón en la pared, es que la cueva está habitada. Y no se fíe de las piedras que parecen tener orejas: son Roggenrola.",
           "Snake: ¿Y los Poochyena?",
           "Son crías de Mightyena. Donde hay cachorros, la manada no anda lejos. Vaya con cuidado."],
    89 => ["Esos pasillos estarán llenos de Aron, ¿verdad? Comen hierro: raíles, tornillos, lo que pillen.",
           "Si una armería está así de llena de ellos, es que hace mucho que nadie baja ahí. Y los Magnemite y los Klink se pegan a cualquier cosa con corriente."],
    106 => ["Las antenas de la Torre B atraen a Magnemite, Voltorb y Elekid como un imán.",
            "Y si ve algún aparato chisporroteando más de la cuenta, cuidado: a veces se cuela algún Rotom buscando corriente."],
    108 => ["Ahí abajo no entra ni un rayo de luz: Golbat, Sneasel y algún Absol aprovechan la oscuridad para cazar.",
            "Póngase las gafas de visión nocturna o lleve un Pokémon que aguante bien los golpes de tipo Siniestro."],
    110 => ["Ese campo nevado es pura tundra: los Bergmite parecen témpanos y los Piloswine solo se guían por el olfato bajo la ventisca.",
            "Cuidado con los Snom y los Rockruff entre la hierba alta; de noche hasta algún Lycanroc ronda la zona."],
    115 => ["Junto a la lava del alto horno viven Carkol, Slugma, Torkoal y algún Numel acostumbrado al calor.",
            "Si se cruza con un Magcargo o un Magmar, no se acerque sin un buen tipo Agua o Tierra."],
    123 => ["Si esos tanques están rotos, los Ditto sueltos copian al primer Pokémon que les planten delante.",
            "No dé nada por hecho contra un Ditto: en cuanto salga, tomará la forma y los movimientos de su propio Pokémon."],
    124 => ["En esas aguas residuales radiactivas sobreviven Muk, Garbodor, Weezing y hasta algún Toxicroak y Toxapex.",
            "Un Pokémon de tipo Tierra o Psíquico le quitará muchos problemas en las pasarelas."]
  }
  def self.miller_habitat
    id = { 109 => 108, 126 => 124 }.fetch($game_map.map_id, $game_map.map_id)
    told = (($PokemonGlobal.mg_bags ||= {})[:miller_habitats] ||= [])
    l = MILLER_HABITATS[id] or return nil
    return nil if told.include?(id)
    told << id
    l
  end

  def self.miller_tip
    case $game_map.map_id
    when 76, 77, 79, 80, 81 then _INTL("Aquí fuera los Genoma llevan Pokémon que aguantan el frío: de Hielo, como Snover o Sneasel. Los de tipo Fuego, Lucha o Acero les plantan cara.")
    when 78 then _INTL("En el hangar llevan Pokémon de tipo Lucha, Acero y Veneno. Uno de tipo Psíquico le vendrá muy bien ahí dentro.")
    when 82, 83, 87 then _INTL("En los conductos viven Pokémon salvajes; no se confíe. Y escuche a los guardias antes de bajar: sabrá qué Pokémon le esperan.")
    when 86 then _INTL("En el sótano llevan Pokémon de tipo Roca, Lucha, Eléctrico y Acero. Uno de tipo Tierra pone en apuros a casi todos.")
    when 98, 99 then _INTL("Con los lobos y guardias de esa zona abundan el tipo Siniestro y Roca. Un Pokémon de tipo Lucha le abrirá camino rápido.")
    when 101..109 then _INTL("En las torres y el tejado mandan el Acero, el Eléctrico y el Volador. Lleve un Pokémon de tipo Eléctrico o Roca para no quedarse vendido.")
    when 110..114, 134, 135 then _INTL("En el campo nevado el Hielo y la ventisca castigan duro. Lleve curativos y un Pokémon de Fuego o Acero en cabeza.")
    when 115..121 then _INTL("Entre el horno y el montacargas dominan Fuego, Roca, Acero y Volador: Agua y Eléctrico son oro puro aquí.")
    when 122 then _INTL("En el almacén helado Raven confía en el Hielo y sus Pokémon cuervo: Fuego, Lucha y Roca golpean justo donde más duele.")
    when 123 then _INTL("En ese laboratorio antiguo todos los clones son de tipo Normal o Psíquico. Tenga cuidado con lo que copien.")
    when 124..128 then _INTL("Entre el pasaje y la base abundan Veneno y Acero, además de las patrullas de élite. Tierra y Fuego cubren casi todo.")
    when 130 then _INTL("Metal Gear REX es pura coraza de tipo Acero con descargas de tipo Eléctrico: Agua, Fuego y Tierra serán sus mejores armas en ese triple combate.")
    else _INTL("Conozca los tipos de sus Pokémon, Snake. Un mal emparejamiento le puede costar la misión.")
    end
  end

  # Nastasha comenta el ultimo objeto recogido (en MGS1, la ultima arma): que es, como se usa y un consejo. {1} = su nombre
  NASTASHA_ITEMS = {
    STINGER: ["Encontraste misiles Stinger. ¡Perfecto!",                 # (la de MGS1; y un guino: aqui tus Pokemon pegan mas fuerte)
              "Van equipados con un dispositivo buscador termal, y una vez localizado el objetivo, lo perseguirán automáticamente.",
              "Los Stinger son muy potentes, de corto alcance, y SAMs de baja altitud.",
              "En Afganistán, los muyahidines derribaron cientos de aviones soviéticos con ellos. De hecho, tuvieron que cambiar de táctica.",
              "Uno de mis libros de terror favoritos se llama Stinger y mi cóctel favorito es el Stinger. Creo que tengo una debilidad por los Stingers.",
              "Aunque, con lo que pegan tus Pokémon, igual ni te hace falta..."],
    ZOOMLENS: ["¡Bien hecho! Hallaste un Telescopio. No dispara nada: es una mira para tu Pokémon.",
               "Dáselo a uno que ataque a distancia y podrá alcanzar a quien esté demasiado lejos para un ataque normal.",
               "Y un consejo de francotiradora: el que espera a que el rival se mueva primero casi nunca falla."],
    ELECTIRIZER: ["¡Bien hecho! Hallaste un Electrizador. Un acumulador de alta tensión que un Pokémon puede llevar encima.",
                  "Con él, aguanta las descargas como si fuera de tipo Eléctrico: el suelo electrificado ya no le paralizará.",
                  "Es lo más parecido que vas a tener a un misil teledirigido... solo que este te obedece por cariño."],
    C4: ["¡Bien hecho! Hallaste un C4. Un explosivo plástico de uso militar.",
         "Ponte delante de una pared tapada con cemento y pulsa [el A] para colocarlo.",
         "Apártate en cuanto lo pegues: la onda expansiva también te alcanzaría.",
         "Hay gente que lo encuentra delicado de manejar, pero tú no tendrás problemas."],
    CHAFFGRENADE: ["¡Bien hecho! Hallaste una granada chaff. Esparce láminas metálicas que bloquean los aparatos electrónicos.",
                   "Equípala y úsala con [el Select]: cámaras y puertas electrónicas quedarán ciegas un rato.",
                   "Pero ojo: tu radar también deja de funcionar mientras dura."],
    STUNGRENADE: ["¡Bien hecho! Hallaste una granada aturdidora. Un fogonazo cegador y un estruendo que dejan fuera de combate unos segundos.",
                  "Úsala con [el Select]: los guardias que la vean quedarán aturdidos.",
                  "Aprovecha ese momento para pasar sin que te vean... o para evitar un combate."],
    CARDBOARDBOXA: ["¡Bien hecho! Hallaste una caja de cartón. Parece una broma, pero es un equipo de infiltración excelente.",
                    "Métete dentro con [el Select]. Si no te mueves, los guardias no te verán.",
                    "Eso sí: no te muevas cuando te estén mirando. Una caja que anda llama bastante la atención."],
    CARDBOARDBOXB: ["¡Bien hecho! Hallaste otra caja de cartón. Esta lleva una B: es de las del almacén.",
                    "Se usa igual que la otra: métete dentro con [el Select] y no te muevas."],
    CARDBOARDBOXC: ["¡Bien hecho! Hallaste otra caja de cartón. Esta lleva una C: es de las casetas del campo nevado.",
                    "Se usa igual que las otras: métete dentro con [el Select] y no te muevas."],
    THERMALGOGGLES: ["¡Bien hecho! Hallaste unas gafas térmicas. Muestran el calor de lo que te rodea.",
                     "Póntelas y quítatelas con [el Select]. Con ellas verás rayos infrarrojos y trampas.",
                     "Los soldados Genoma no son los únicos que desprenden calor: los Pokémon también. Ni enterrados se te escaparán."],
    NIGHTVISIONGOGGLES: ["¡Bien hecho! Hallaste unas gafas de visión nocturna. Amplifican la poca luz que haya.",
                         "Póntelas y quítatelas con [el Select]. Con ellas verás en los sitios oscuros.",
                         "No las confundas con las térmicas: estas no ven el calor, solo la luz."],
    GASMASK: ["¡Bien hecho! Hallaste una máscara de gas.",
              "Póntela y quítatela con [el Select]. Con ella puesta no gastarás oxígeno en las zonas con gas.",
              "Eso sí, a tus Pokémon no los protege: el gas les sigue afectando."],
    MINEDETECTOR: ["¿Un detector de minas? En el Cañón lo vas a necesitar.",
                   "Dicen que los terroristas han enterrado Voltorb por todo el camino. Si pisas uno, explotará.",
                   "Con el detector aparecerán en tu radar. Pásales por encima gateando o ponte delante y pulsa [el A] para enfrentarte a ellos."],
    BINOCULARS: ["Los prismáticos te permiten mirar a lo lejos sin moverte de tu sitio.",
                 "Úsalos con [el Select] y mueve la vista con [la cruceta].",
                 "Estudia las rondas de los guardias antes de dar un paso."],
    CAMERA: ["¿Una cámara? Bueno, no todo van a ser armas.",
             "Úsala con [el Select]: apunta con [la cruceta] y pulsa [el A] para hacer la foto. Se guardan en la carpeta Fotos del juego.",
             "Por cierto, dicen que en esta base salen cosas raras en algunas fotos..."],
    OPTICALDISC: ["¿Un disco óptico? Eso no es material de combate, Snake.",
                  "Guárdalo bien. Si es lo que creo, el Coronel querrá saber lo que contiene."],
    POKEBALL: ["¡Bien hecho! Hallaste una Poké Ball. El equipo básico para capturar Pokémon salvajes.",
               "Úsala desde la Mochila durante un combate contra un Pokémon salvaje.",
               "Debilítalo antes de lanzarla: un Pokémon cansado se escapa menos."],
    GREATBALL: ["¡Bien hecho! Hallaste una Super Ball. Una Poké Ball de alta tecnología, con mejor índice de captura que la normal.",
                "Úsala desde la Mochila durante un combate contra un Pokémon salvaje.",
                "Debilítalo antes de lanzarla: un Pokémon cansado se escapa menos."],
    VIAL: ["¡Bien hecho! Hallaste un vial. Una jeringa de primeros auxilios que cura a todo tu equipo de una vez.",
           "Se rellena en las carpas médicas: aprovecha cada una que encuentres.",
           "En una misión larga, saber cuándo curarse es tan importante como saber luchar."],
    ULTRABALL: ["¡Bien hecho! Hallaste una Ultra Ball. Mucho mejor que una Poké Ball o Super Ball normal.",
                "Resérvala para Pokémon salvajes duros o raros en las zonas profundas de la isla."],
    CLIMBROPE: ["¿Una cuerda de escalada? Puede aguantar tu peso sin problemas.",
                "Acércate al borde de un muro o tejado desde el que puedas descender y úsala para bajar haciendo rápel."],
    CIGARETTES: ["¿Sigues llevando cigarrillos encima? El tabaco contiene benzopireno y te quita salud poco a poco.",
                 "Aunque supongo que el humo puede servirte para ver rayos láser infrarrojos en los pasillos... No abuses de ellos."],
    KETCHUP: ["¿Un bote de kétchup? Parece una broma, pero en una emergencia podría engañar incluso a un guardia poco atento.",
              "Úsalo en el momento justo si quieres que piensen que estás inconsciente."],
    WOLFSCARF: ["El pañuelo de Wolf... Aún conserva su olor. Los lobos de su manada lo reconocen al instante.",
                "Si te lo pones desde el equipo, puede que los Mightyena y los lobos de la cueva no te ataquen."],
    TIMEBOMB: ["¡Es una bomba con temporizador! Deshazte de ese paquete antes de que llegue a cero o te explotará encima."],
    PALKEY: ["Esa es la llave de anulación del sistema PAL. Sus clavijas están hechas de una aleación maleable de memoria.",
             "Cambia de forma con la temperatura: ambiente, fría o caliente. Cada terminal de la Sala de Control pide una distinta."]
  }
  RATION_LINES = ["¡Bien hecho! Hallaste una {1}. Comida concentrada de campaña: repone las fuerzas de tus Pokémon.",
                  "Úsala desde la Mochila, en combate o fuera de él.",
                  "No esperes a estar en las últimas para usarla."]
  KEYCARD_LINES = ["¡Bien hecho! Hallaste una {1}. Abre las puertas de su nivel y las de nivel inferior.",
                   "No hace falta que la elijas: las puertas la leen solas cuando te acercas y pulsas [el A].",
                   "Las puertas de más nivel tendrán que esperar a que encuentres otra tarjeta."]
  def self.nastasha_item_lines
    it = $PokemonGlobal&.mg_last_item or return nil
    it = :PALKEY if %i[PALKEY_COLD PALKEY_HOT].include?(it)
    lines = NASTASHA_ITEMS[it] || (%i[POTION SUPERPOTION HYPERPOTION MAXPOTION].include?(it) && RATION_LINES) ||
            (it.to_s.start_with?("KEYCARD") && KEYCARD_LINES) or return nil
    name = GameData::Item.get(it).name
    lines.map { |l| _INTL(l, name) }
  end

  # La primera vez que se la llama, se presenta (MGS1), con lo de las camaras si se esta en el Helipuerto
  NASTASHA_FIRST = ["Habla Nastasha Romanenko. Es un placer trabajar contigo, Solid Snake.",
                    "Snake: ¿Tú eres la especialista nuclear que mencionó el Coronel?",
                    "La misma. Puedes preguntar lo que quieras sobre bombas nucleares.",
                    "Y soy analista militar, por lo que tengo también amplios conocimientos de sistemas de armas... y de equipo: explosivos, granadas, Poké Balls...",
                    "Me pidieron que participase en esta operación como supervisora del Grupo de Investigación de Emergencia Nuclear.",
                    "Y acepté.",
                    "No debemos permitir que los terroristas accedan a ningún tipo de arma nuclear. Espero poder ayudarte a detenerlos.",
                    "Snake: Eres una chica dura.",
                    "¿Esos terroristas van en serio con lo de lanzar un arma nuclear?",
                    "El mundo no puede quedarse de brazos cruzados y permitirlo. Y yo tampoco.",
                    "Desgraciadamente, todo lo que puedo hacer desde aquí es informarte...",
                    "Snake: Espero que sea suficiente. Tener aquí a otro soldado no hubiera cambiado las cosas. Me alegro de trabajar contigo, Nastasha.",
                    "Lo mismo digo yo."]
  NASTASHA_FIRST_HELI = ["Atento: en la fachada hay cámaras de seguridad. Son inalámbricas: transmiten la imagen a una sala de seguridad central.",
                         "Si usas chaff, podrás desactivarlas un rato. Si te ven, todo el helipuerto sabrá que estás aquí."]

  # Llamadas de Nastasha propias de una zona (MGS1): mandan sobre el comentario del ultimo objeto
  NASTASHA_ZONE = {
    90 => ["Snake, en esa sala hay sensores infrarrojos. Deberías poder verlos si tuvieses algo de humo... humo de un pitillo o algo así.",
           "Snake: Lo siento, pero son cigarrillos especiales.",
           "¿Quieres decir de esos cigarrillos diseñados para reducir la cantidad de humo que echan?",
           "Bueno, no importa... si echas el humo en la dirección de los sensores infrarrojos, deberías ser capaz de verlos.",
           "Fue una buena idea que trajeses los cigarrillos. Pero no fumes demasiado.",
           "El tabaco te debilita, tanto la mente como el cuerpo. Es malo para ti."],
    91 => ["¿Hay Voltorb enterrados en la zona?",                     # (MGS1: su mensaje sobre las minas antipersona, con los
           "Una vez localizados en el radar, gatea hacia ellos y pasarás por encima sin que exploten.",   #   Voltorb enterrados en su lugar)
           "Los Voltorb enterrados como minas han matado a más de 20.000 civiles en los últimos 30 años.",
           "En países como Camboya y Nicaragua, la muerte y mutilación de víctimas inocentes sigue mucho después del final de las guerras.",
           "Y no es culpa suya. Son tremendamente sensibles: a la más mínima sacudida, explotan. La culpa es de quien los entierra.",
           "Es muy fácil enterrar Voltorb, sabes, pero sacarlos de ahí es otra historia muy distinta. Requiere más tiempo y esfuerzo del que nadie esté dispuesto a emplear.",
           "Las superpotencias deben donar más detectores y otros equipos para sacarlos. Es lo menos que podemos hacer tras enterrarlos."],
    92 => ["Snake, es un almacén de cabezas nucleares.",
           "Snake: ¿Están todos llenos de cabezas nucleares?",
           "Sí. Pero les han quitado los mecanismos detonadores.",
           "Snake: O sea, que no debo preocuparme de que la isla se convierta en puro humo, ¿no?",
           "Pero si las cajas están dañadas, pueden filtrar materiales nucleares.",
           "Por favor, asegúrate de que no utilizas armas por aquí."]
  }
  NASTASHA_MALETIN = ["Tras la caída de la Unión Soviética, el programa de gestión nuclear se hizo añicos.",   # (MGS1: las bombas maletin)
                      "A finales de los 90, corrió el rumor de que casi cien bombas nucleares del tamaño de un maletín desaparecieron misteriosamente del arsenal soviético.",
                      "Seguimos sin saber si es cierto o no, pero es posible que fueran a parar a manos de los terroristas..."]
  NASTASHA_ZONE[95] = [["Como dijo Baker, cada año hay más y más casos de MASA en las instalaciones de almacenamiento de material nuclear.",   # (el B2:
                        "MASA significa \"Material sin Aparecer\".",                                                                         #   la primera
                        "Y supone el que alguien esté robando material nuclear y vendiéndolo seguramente en el mercado negro."],               #   llamada y
                       NASTASHA_MALETIN]                                                                                                     #   la segunda)
  NASTASHA_ZONE[115] = ["Ese alto horno funde acero para el armazón de la base. Las cañerías viejas sueltan vapor ardiendo de vez en cuando.",
                        "Pasa entre los huecos cuando veas cortar el vapor o busca el camino por debajo de la rejilla."]
  NASTASHA_ZONE[122] = ["Es un almacén frigorífico conectado al permafrost. Conserva el material sin gasto de energía.",
                        "Con contenedores así de grandes es fácil perder la línea de tiro... o usarlos para cubrirte."]
  NASTASHA_ZONE[124] = ["El problema de los residuos nucleares en bases militares sigue sin un programa de tratamiento serio.",
                        "Detecto altos niveles de radiación en ese canal de aguas residuales. No te acerques al agua más de lo necesario."]
  NASTASHA_ZONE[126] = NASTASHA_ZONE[124]
  # lo que cuenta de cada zona, una vez cada charla y por orden (una lista de lineas, o varias charlas); despues, lo habitual
  def self.nastasha_zone_lines
    z = NASTASHA_ZONE[MGTruck.place($game_map.map_id)] or return nil
    talks = z[0].is_a?(Array) ? z : [z]
    seen = ($PokemonGlobal.mg_nastasha_zone ||= {}); k = seen[$game_map.map_id].to_i
    return nil if k >= talks.size
    seen[$game_map.map_id] = k + 1
    talks[k].map { |t| _INTL(t) }
  end

  # Consejo de Nastasha (equipo y objetos) segun la zona, si el ultimo objeto no tiene comentario
  def self.nastasha_tip
    case $game_map.map_id
    when 77 then _INTL("Las cámaras de la fachada son inalámbricas: mandan la imagen a una sala de seguridad. Una granada chaff las deja ciegas un rato... y tu radar también, ojo.")
    when 110..114, 134, 135 then _INTL("En el campo nevado los prismáticos y las gafas térmicas marcan la diferencia entre ver al tirador o caer en su mira.")
    when 115..121 then _INTL("Si hay cámaras o puertas electrónicas por el camino, una granada chaff sigue siendo tu mejor seguro.")
    when 124..128 then _INTL("En esas aguas viven Pokémon de tipo Veneno: lleva Antídotos, y la máscara de gas para no respirar sus toxinas.")
    when 130 then _INTL("Con Metal Gear frente a ti, solo tus mejores Pokémon y las curaciones de la mochila podrán resistir su potencia.")
    else _INTL("Cada objeto tiene su momento, Snake. Una granada aturdidora a tiempo vale más que diez combates.")
    end
  end
  module_function
  # la llamada de la historia de este contacto, si toca ahora (si no, nil): primero las del momento de la historia (STORY_CALLS, en cualquier
  # mapa), luego las de la zona
  def story_lines(who)
    return once(who)&.map { |l| _INTL(l) } || zone_lines_or_after(who) if ONCE.include?(who)
    STORY_CALLS.each { |cond, lines| return next_call(lines[who]).map { |l| _INTL(l) } if lines[who] && cond.call }
    zone_lines_or_after(who)
  end

  # una llamada en varias (una lista de listas): cada vez, la siguiente, y la ultima se repite (va en la partida: mg_bags, por su primera linea)
  def self.next_call(l)
    return l if !l.first.is_a?(Array)
    bags = ($PokemonGlobal.mg_bags ||= {}); i = bags[l.first.first] || 0
    bags[l.first.first] = i + 1
    l[[i, l.size - 1].min]
  end

  def zone_lines_or_after(who)
    return zone_lines(who) if !$game_switches[SW_JEFE_MUERTO] || $game_switches[SW_MUJER]
    AFTER_JEFE[who]
  end

  # dice las lineas (las de Snake o Liquid llevan su prefijo; el resto, el nombre del contacto)
  def say_lines(who, lines)
    lines.each { |l| pbMessage(l.start_with?("Snake:", "Liquid:") ? l : _INTL("{1}: {2}", NAMES[who], l)) }
  end

  def contact_for(name) = CONTACTS.find { |k, _| name.to_s.start_with?(k) }&.last
  # una llamada entrante en el codec del menu: al abrirse, ya llamando a ese contacto (como al meter el codigo Konami con Meryl)
  def ring(name) = @ring = name
  def take_ring = @ring.tap { @ring = nil }

  # Lo que dice el Coronel al llamarle (en los conductos, el Modo Intrusion, con Naomi; si no, el objetivo)
  def colonel_lines
    STORY_CALLS.each { |cond, lines| return next_call(lines[:campbell]).map { |l| _INTL(l) } if lines[:campbell] && cond.call }
    return after_mantis_lines if $game_switches[SW_FUGA_FIN] && !$game_switches[SW_OCELOT]
    return zone_lines(:campbell) if zone_lines(:campbell)
    return heliport_lines if [77, 79, 80, 81].include?($game_map.map_id)
    return [objective] if ![82, 83, 87].include?($game_map.map_id)
    [_INTL("Snake, cuando entre en un espacio reducido, se pondrá automáticamente en Modo Intrusión."),
     _INTL("Use [la cruceta] para avanzar o retroceder por el conducto. En las esquinas y los cruces, pulse hacia donde quiera girar."),
     _INTL("Avance mientras se esconde. Preste atención a las acciones del enemigo y asegúrese de que no le descubren."),
     _INTL("Naomi: Pero ten cuidado. Tampoco puedes atacar estando en Modo Intrusión."),
     _INTL("Snake, primero tiene que encontrar al Jefe DARPA. Busque pistas.")]
  end

  # MGS1: llamando al Coronel en el Helipuerto (si le han descubierto, se lo echa en cara)
  def heliport_lines
    l = [_INTL("Snake, su misión es infiltrarse, no combatir. No permita que el enemigo le vea.")]
    l += [_INTL("¿No ha perdido tiempo en dejarse ver, eh, Snake?"), _INTL("Lástima, su tapadera ha sido descubierta. Actúe con muchísima precaución.")] if MGAlert.phase != :normal
    l << _INTL("Primero tiene que rescatar al Jefe DARPA. Entre en el edificio de delante. Busque alguna manera de entrar.")
  end

  # MGS1: llamando al Coronel tras la vision de Mantis (hasta encontrar a Baker). Lo del sotano, solo si aun no esta en el B2
  def after_mantis_lines
    l = [_INTL("Naomi: Snake, Psycho Mantis tiene el poder de leer la mente humana. Leyó el código detonador del Jefe DARPA."),
         _INTL("Naomi: Date prisa o leerá también el de Baker..."),
         _INTL("Tiene razón. Si los terroristas consiguen el código de Baker, podrán lanzar la bomba cuando quieran."),
         _INTL("Snake: Sí, utilizarán a Metal Gear para hacerlo... Coronel, ¿sabía que aquí estaban realizando maniobras militares usando a Metal Gear?"),
         _INTL("... No lo sabía."),
         _INTL("Snake: ¿De veras?"),
         _INTL("Snake, tiene que entenderlo. Solo soy un intermediario en esta operación.")]
    l << _INTL("En fin, ¡dese prisa y vaya al sótano del segundo piso!") if ![88, 89].include?($game_map.map_id)
    l << _INTL("Debe salvar al presidente de ArmsTech antes de que los terroristas descubran su código.")
  end

  # Objetivo segun el mapa (se ampliara con la historia)
  def objective
    if $game_switches[MGEscape::SW_CLEARED] && !$game_self_switches[[96, 40, "A"]]   # (posjuego: Otacon, en su laboratorio; tools/lab_events.rb)
      return $game_switches[198] ? _INTL("El Dr. Emmerich ha vuelto a su laboratorio, en el B2 del almacén de cabezas nucleares, a por sus cosas. Dice que quiere enseñarle algo.") :
                                   _INTL("El Dr. Emmerich sigue en su laboratorio, en el B2 del almacén de cabezas nucleares. Vaya a por él, Snake.")
    end
    return _INTL("La misión ha terminado. Explore Shadow Moses a su aire: con «Pedir recogida» le llevamos a cualquier zona por la que ya haya pasado.") if $game_switches[MGEscape::SW_CLEARED]
    case $game_map.map_id
    when 76 then _INTL("Snake, use el ascensor del fondo del muelle para subir a la superficie. Y que nadie le vea.")
    when 90 then _INTL("Parece ser que el lugar está protegido por sensores infrarrojos. Tendrá que sortear de algún modo los rayos.")   # (MGS1)
    when 78                                                              # el Hangar, tras la muerte de Baker (b2_events, 131) y la puerta de carga (132)
      return _INTL("Snake, Meryl ha abierto la puerta de carga. Crúcela y siga hacia el norte.") if $game_switches[132]
      return _INTL("Snake, el Jefe DARPA y Baker han muerto, y los códigos con ellos. Contacte con Meryl: Baker le dijo cómo dar con su frecuencia.") if $game_switches[131]
      _INTL("Siga adelante, Snake. Manténgase fuera de la vista de los guardias.")
    when 88, 89                                                          # el B2 de la Armeria, hasta dar con Baker (130)
      return _INTL("Siga adelante, Snake. Manténgase fuera de la vista de los guardias.") if $game_switches[SW_OCELOT]
      _INTL("Baker tiene que estar en este sótano. Esos muros recién tapados con cemento son sospechosos: quizá con C4 pueda abrirse paso.")
    when 91 then _INTL("Cruce el Cañón hasta el almacén de cabezas nucleares, al norte. El Dr. Emmerich debe de estar preso allí. Cuidado con los Voltorb enterrados en la nieve.")
    when 98 then _INTL("Los Mightyena ven y huelen mejor que usted a oscuras: use las gafas de visión nocturna. Cruce la cueva; al otro lado, un pasadizo lleva a la Torre de comunicaciones.")
    when 99 then _INTL("Cruce el pasillo subterráneo hacia el norte para llegar a las Torres de Comunicaciones.")
    when 100 then _INTL("Recupere su equipo en la sala de tortura antes de salir hacia las Torres de Comunicaciones.")
    when 101..109 then _INTL("Suba por las Torres de Comunicaciones y cruce al Campo de Nieve al norte de la Torre B.")
    when 110..114, 134, 135 then _INTL("Cruce el Campo de Nieve hacia la puerta norte del fondo para entrar en la zona de los altos hornos.")
    when 115..121 then _INTL("Baje en el montacargas desde el alto horno hasta el almacén frigorífico de la base.")
    when 122 then _INTL("Cruce el almacén frigorífico y abra la puerta norte de nivel 7 hacia la base subterránea.")
    when 123 then _INTL("Investigue el laboratorio secreto de ArmsTech. Cuando esté listo, vuelva a la Cueva.")
    when 124 then _INTL("Atraviese el pasaje subterráneo hasta la puerta de la base de mantenimiento de Metal Gear.")
    when 125..128
      return _INTL("Liquid ha activado Metal Gear. Vaya tras él: está con REX, en la planta baja de la base.") if $game_switches[MGPal::SW_DONE[2]]
      _INTL("Suba hasta la Sala de Control en el tercer piso de la base e introduzca los tres códigos PAL para desactivar Metal Gear.")
    when 130
      return _INTL("Salga del hangar por la compuerta de la derecha y escape por el túnel.") if $game_switches[259]
      _INTL("Detenga a Metal Gear REX y a Liquid Snake antes de que lancen la cabeza nuclear.")
    when 132 then _INTL("Escape por el túnel en un jeep antes de que sea tarde.")
    when 133 then _INTL("Salga de Shadow Moses.")
    else _INTL("Siga adelante, Snake. Manténgase fuera de la vista de los guardias.")
    end
  end
end

class PokemonPauseMenu_Scene
  def pbStartScene
    @viewport = Viewport.new(0, 0, Graphics.width, Graphics.height); @viewport.z = 99999
    @sprites = {}
    @sprites["bg"] = IconSprite.new(0, 0, @viewport); @sprites["bg"].setBitmap("Graphics/Pictures/codec_bg")
    @sprites["left"] = Sprite.new(@viewport); @sprites["left"].x = 64; @sprites["left"].y = 70
    @sprites["right"] = IconSprite.new(368, 70, @viewport); @sprites["right"].setBitmap("Graphics/Pictures/#{MGCodec.snake_portrait}")
    @sprites["freq"] = Sprite.new(@viewport); @sprites["freq"].y = 84
    @sprites["cmdwindow"] = Window_CommandPokemon.new([])
    @sprites["cmdwindow"].viewport = @viewport; @sprites["cmdwindow"].visible = false
    @sprites["cmdwindow"].windowskin = nil
    @sprites["cmdwindow"].baseColor = Color.new(170, 255, 190); @sprites["cmdwindow"].shadowColor = Color.new(18, 60, 34)
    @sprites["infowindow"] = Window_UnformattedTextPokemon.newWithSize("", 0, 0, 32, 32, @viewport); @sprites["infowindow"].visible = false
    @sprites["helpwindow"] = Window_UnformattedTextPokemon.newWithSize("", 0, 0, 32, 32, @viewport); @sprites["helpwindow"].visible = false
    @infostate = false; @helpstate = false; @shown = nil
    @static = Bitmap.new(80, 96)
    @sprites["left"].z = @sprites["right"].z = 1
    MGCodecFX.attach(@viewport, @sprites["left"], @sprites["right"])   # verde y lineas del monitor, como en las llamadas
    MGCodec.menu = true                                                 # (mientras, los guardias no se mueven)
    pbSEPlay("MGS codec open")
  end

  def mg_show_contact(name, freq: nil)                                  # (freq: la de la llamada, si no es la suya)
    return if @shown == name
    @shown = name
    c = MGPause.contact_for(name)
    masked = !$PokemonGlobal.mg_meryl_call || MGKonami.disguised?                       # (con el pasamontanas hasta que se lo quita
    who = c&.first == :meryl && masked ? :meryl_mask : c&.first                          #   y otra vez, disfrazada, de la puerta de
                                                                                         #   carga al aseo del B1: MGKonami.disguised?)
    @sprites["left"].bitmap = who ? RPG::Cache.picture("codec_#{who}") : @static
    @sprites["freq"].bitmap&.dispose if @sprites["freq"].bitmap
    @sprites["freq"].bitmap = MGCodec.freq_bitmap(freq || (c ? c[1] : "---.--"))
    @sprites["freq"].x = 256 - (@sprites["freq"].bitmap.width / 2)
  end

  # retrato de la izquierda sin cambiar de contacto (Meryl quitandose el pasamontanas)
  def mg_face(who) = @sprites["left"].bitmap = RPG::Cache.picture("codec_#{who}")

  def mg_update_static
    return if @sprites["left"].bitmap != @static || (@static_t || 0) > System.uptime - 0.06
    @static_t = System.uptime; @static.clear
    200.times { @static.fill_rect(rand(40) * 2, rand(48) * 2, 2, 2, Color.new(40 + rand(60), 110 + rand(100), 70 + rand(50))) }
  end

  def pbShowCommands(commands)
    ret = -1
    ring = MGPause.take_ring || (MGKonami.take_pending && "Meryl")     # una llamada entrante (MGPause.ring); recien metido el codigo Konami, Meryl
    if ring && (i = commands.index { |c| c.to_s.start_with?(ring) })
      $game_temp.menu_last_choice = i; mg_show_contact(commands[i])
      return i
    end
    cmdwindow = @sprites["cmdwindow"]
    cmdwindow.commands = commands
    cmdwindow.index    = $game_temp.menu_last_choice
    cmdwindow.x = 40; cmdwindow.y = 186; cmdwindow.width = 432; cmdwindow.height = 196
    cmdwindow.visible = true
    loop do
      cmdwindow.update
      mg_show_contact(commands[cmdwindow.index])
      mg_update_static
      MGCodecFX.update
      Graphics.update
      Input.update
      pbUpdateSceneMap
      if Input.trigger?(Input::BACK) || Input.trigger?(Input::ACTION)
        ret = -1
        break
      elsif Input.trigger?(Input::USE)
        ret = cmdwindow.index
        $game_temp.menu_last_choice = ret
        break
      end
    end
    return ret
  end

  def pbEndScene
    MGCodec.menu = false
    MGCodecFX.detach
    @sprites["freq"].bitmap&.dispose
    @sprites.delete("freq").dispose; @sprites.delete("left").dispose
    pbDisposeSpriteHash(@sprites)
    @static.dispose
    @viewport.dispose
  end
end

# Guardar = llamar a Mei Ling (como en MGS1: se presenta la primera vez y tras guardar cuenta un proverbio)
module MGMeiLing
  SW_MET  = 103   # interruptor: ya conoces a Mei Ling
  PROVERBS = [
    ["Un viaje de mil li comienza con un solo paso.",
     "Lo dijo Laozi. No importa lo lejos que parezca el objetivo: lo único que cuenta ahora es el siguiente paso."],
    ["Si no entras en la cueva del Pyroar, no atraparás a su Litleo.",
     "Quiere decir que sin arriesgarse no se consigue nada. Aunque en tu caso... ¡no te metas en más cuevas de las necesarias!"],
    ["El Magikarp que salta la Puerta del Dragón se convierte en dragón.",
     "Es una leyenda muy antigua: el que no se rinde acaba transformándose. Por algo Magikarp evoluciona en Gyarados, ¿no?"],
    ["El Poliwag del fondo del pozo cree que el cielo es tan grande como la boca del pozo.",
     "Habla de quien no ve más allá de lo que conoce. Asómate antes de decidir, Snake... y no solo por las rejillas."],
    ["Dibujar un Ekans y ponerle patas.",
     "Un pintor ganó una apuesta dibujando una serpiente y, por presumir, le añadió patas... y perdió. A veces, lo que sobra estropea lo que ya estaba bien."],
    ["Esperar junto al tronco a que otro Buneary choque contra él.",
     "Un granjero vio a un Buneary chocar contra un tronco y se quedó esperando a que pasara otra vez, sin trabajar. No esperes a la suerte, Snake."],
    ["Conoce a tu enemigo y conócete a ti mismo, y en cien batallas no correrás peligro.",
     "Es de Sun Tzu, El arte de la guerra. Observa las rutas de los guardias antes de moverte, Snake."],
    ["El agua que corre no se pudre.",
     "Quien se mantiene en movimiento no se estanca. Pero ojo: moverse no es lo mismo que correr sin pensar."],
    ["Una gota de agua perfora la piedra.",
     "Con constancia se vence lo que parece imposible. Paciencia, Snake."],
    ["Cuando bebas agua, recuerda la fuente.",
     "Hay que ser agradecido con quien te ayuda. Por ejemplo... con la chica que te guarda los datos, ¿no?"],
    ["El que pregunta es tonto cinco minutos; el que no pregunta lo es para siempre.",
     "Si tienes dudas, llama al Coronel. Para eso está la radio."],
    ["Una chispa puede incendiar toda la pradera.",
     "Un pequeño descuido puede provocar una gran alerta. Muévete con cuidado."],
    ["Aprender es como remar contra corriente: si no avanzas, retrocedes.",
     "Tu Pokémon también necesita entrenar. No evites todos los combates."],
    ["Tres zapateros juntos valen más que un Zhuge Liang.",
     "Zhuge Liang fue un gran estratega. El proverbio dice que varias personas corrientes unidas superan a un genio. Tú no estás solo, Snake."],
    ["Mejor encender una vela que maldecir la oscuridad.",
     "Quejarse no arregla nada. Hay que hacer algo, aunque sea pequeño."],
    ["El bambú que se dobla es más fuerte que el roble que resiste.",
     "La flexibilidad también es fuerza. Si un camino está vigilado, busca otro."],
    ["El prudente rara vez se equivoca.",
     "Dicen que es de Confucio. Antes de cruzar un pasillo, mira bien dónde están los guardias... y sus Pokémon."],
    ["El sabio habla poco y hace mucho.",
     "También de Confucio. Como tú, Snake: pocas palabras y muchos hechos."],
    ["Quien sabe que tiene bastante, siempre tendrá bastante.",
     "Es de Laozi. No hace falta cargar con veinte Raciones si sabes cuándo usarlas."],
    ["Al cruzar un campo de melones, no te agaches a atarte las sandalias.",
     "Si te ven agachado entre los melones, pensarán que los robas. No hagas nada que parezca sospechoso delante de un guardia."],
    ["Cruza el río antes de decirle al Feraligatr que le huele el aliento.",
     "Primero ponte a salvo; las bravuconadas, para después."],
    ["Donde hay muchos Mightyena, alguien acaba devorado.",
     "El bando más numeroso suele ganar. Y ellos son muchos más que tú, Snake... no dejes que te rodeen."],
    ["El mejor nadador es el que más a menudo se ahoga.",
     "Porque confía demasiado en sí mismo y subestima la corriente. No te fíes ni de tu Pokémon más fuerte."],
    ["Los cementerios están llenos de gente imprescindible.",
     "Nadie es tan importante como para no poder caer. Cuídate, Snake."]
  ]
  # sus charlas (como en MGS1, de vez en cuando al guardar, en vez del proverbio: una cada dos veces, en orden, hasta que se acaban),
  # escritas para nuestro mundo: los combates de la tele, su primer Pokemon, de donde le vino la idea del radar
  TALKS = [
    ["Snake, ¿qué se siente en un combate de verdad?",
     "Snake: ¿A qué viene eso?",
     "Es que a mí me encantan los combates Pokémon. Los de la Liga, los de la tele... me sé los equipos de todos los campeones.",
     "Desde que trabajo en esto he visto caer a mucha gente. Pero siempre en un monitor... como si fuera una retransmisión más.",
     "Snake: Esto no es la Liga, Mei Ling. Aquí no hay ningún Centro Pokémon que te devuelva a nadie.",
     "Snake: Y luchar de verdad no tiene nada de bonito, por mucho que lo pinten así.",
     "...Tienes razón. Perdona, Snake.",
     "Snake: Cuando acabe todo esto, vuelve a la universidad. Ve a ver combates de los buenos, de esos en los que al final los dos Pokémon se dan la pata.",
     "Ji, ji... Trato hecho."],
    ["Snake: Mei Ling, háblame un poco de ti. ¿De dónde eres?",
     "Mis padres son de Cantón, en China, pero yo nací y crecí en América.",
     "De pequeña, mi abuela me contaba las leyendas de allí: el Magikarp que remonta la cascada, el Dragonite que guía a los barcos perdidos... Por eso me sé tantos proverbios.",
     "Snake: ¿Y tu primer Pokémon?",
     "¡Un Porygon! Me lo regalaron con mi primer ordenador. Fue él quien me enseñó que los datos también pueden estar vivos."],
    ["Snake: ¿Por qué inventaste el radar Sóliton?",
     "Quería que los soldados tomaran mejores decisiones. Que nadie tuviera que avanzar a ciegas sin saber dónde está el peligro.",
     "La idea me vino viendo a un Noctowl en el campus. Gira la cabeza y lo ve todo, hasta de noche. Pensé: ¿y si un soldado pudiera ver así?",
     "Snake: A veces se ve más de lo que uno quisiera.",
     "Ya... Y a nosotros también nos deja ver todo lo que haces. Así que pórtate bien, ¿eh?"]
  ]
  module_function

  # cada dos guardados, la siguiente charla (si quedan; si no, nil). Se decide (y se apunta) antes de guardar: si no, al cargar la partida se
  # repetia siempre la misma (el autor: "siempre pregunta por el radar Soliton")
  def next_talk
    b = ($PokemonGlobal.mg_bags ||= {}); b[:meiling_saves] = (b[:meiling_saves] || 0) + 1; n = b[:meiling_talks] || 0
    return nil if n >= TALKS.size || b[:meiling_saves].odd?
    b[:meiling_talks] = n + 1
    TALKS[n]
  end

  def call(menu)
    menu.pbHideMenu
    said = !$game_switches[SW_MET]                                       # (si ya ha dicho algo, no saluda: directa a lo de guardar)
    if !$game_switches[SW_MET]
      $game_switches[SW_MET] = true
      pbMessage(_INTL("Mei Ling: ¡Hola, Snake! Soy Mei Ling. Me encargo del radar y de las comunicaciones de la misión."))
      pbMessage(_INTL("Mei Ling: El códec también sirve para guardar tus datos. Llámame a la frecuencia 140.96 cuando quieras hacerlo."))
      pbMessage(_INTL("Snake: Entendido."))
    end
    if $game_map.map_id == 94 && $game_player.y < 13 && $game_player.x.between?(25, 32)   # en el aseo de senoras del B1 del almacen (MGS1:
      ["¡¿Snake?! ¿Qué haces en el aseo de señoras?", "¿Eres un pervertido o qué?",            #   se enfada y no guarda)
       "¡Así no pienso guardarte la partida! ¡Sal de ahí ahora mismo!"].each { |l| pbMessage(_INTL("Mei Ling: {1}", _INTL(l))) }
      menu.pbRefresh; menu.pbShowMenu
      return false
    end
    if (l = MGPause.story_lines(:meiling)) && !(b = ($PokemonGlobal.mg_bags ||= {}))[[:meiling_told, l.first]]   # lo de este momento (historia o
      b[[:meiling_told, l.first]] = true                                 #   zona), una sola vez: al guardar no se repite cada vez
      MGPause.say_lines(:meiling, l); said = true
    end
    last = MGPause::STORY_CALLS.find { |cond, l| l[:meiling] && cond.call }&.last&.[](:meiling_end)   # (con lo que acaba esa llamada de la
    #                                                                      historia, si acaba con algo: en vez del proverbio o del "Hablamos luego")
    if MGKonami.armed?                                                   # la frecuencia de Meryl: no la dice (MGS1: venia en la caja del CD)
      said = true
      pbMessage(_INTL("Snake: Mei Ling, Baker dijo que la frecuencia de Meryl estaba escondida tras el código más famoso de Konami."))
      pbMessage(_INTL("Mei Ling: ¿El código Konami? Snake... ¿no me digas que nunca has jugado al Contra con 30 vidas?"))
      pbMessage(_INTL("Snake: ..."))
      pbMessage(_INTL("Mei Ling: ¡Pues no pienso decírtelo! Hay cosas que un soldado tiene que saber por sí mismo."))
    end
    if (told = MGPause.once(:meiling_save))                              # el proverbio del momento de la historia, una vez (STORY_CALLS),
      pbMessage(_INTL("Mei Ling: Snake, hay un proverbio chino que dice: «{1}»", _INTL(told[0])))   #   al llamarla; luego, si quiere guardar
      told[1..].each { |l| pbMessage(l.start_with?("Snake:") ? _INTL(l) : _INTL("Mei Ling: {1}", _INTL(l))) }
      said = true
    end
    pbMessage(_INTL("Mei Ling: ¿Qué ocurre, Snake?")) if !said
    if pbConfirmMessage(_INTL("Mei Ling: ¿Quieres guardar tu progreso?"))
      after = last || (!told && next_talk)                               # (lo que dira despues, decidido antes de guardar: va en la partida)
      proverb = PROVERBS[MGPause.pick(:meiling, PROVERBS.length)] if !after && !told   # (si no, un proverbio al azar que no haya salido aun)
      if Game.save
        pbSEPlay("GUI save choice")
        pbMessage(_INTL("Mei Ling: Datos guardados."))
        if after
          MGPause.say_lines(:meiling, after.map { |l| _INTL(l) })
        elsif proverb
          pbMessage(_INTL("Mei Ling: Hay un proverbio chino que dice: «{1}»", proverb[0]))
          pbMessage(_INTL("Mei Ling: {1}", proverb[1]))
        end
      else
        pbMessage(_INTL("Mei Ling: Vaya... no he podido guardar los datos. Inténtalo de nuevo."))
      end
    elsif last
      MGPause.say_lines(:meiling, last.map { |l| _INTL(l) })
    else
      pbMessage(_INTL("Mei Ling: Hablamos luego, Snake."))
    end
    menu.pbRefresh
    menu.pbShowMenu
    false
  end
end

MenuHandlers.add(:pause_menu, :save, {
  "name"      => proc { next _INTL("Mei Ling  (Guardar)  140.96") },
  "order"     => 60,
  "condition" => proc { next $game_system && !$game_system.save_disabled && !pbInSafari? && !pbInBugContest? && $game_switches[MGMeiLing::SW_MET] },   # tras conocer a Mei Ling
  "effect"    => proc { |menu| next MGMeiLing.call(menu) }
})

# Nastasha Romanenko: armas y equipo
MenuHandlers.add(:pause_menu, :nastasha, {
  "name"      => proc { next _INTL("Nastasha  141.52") },
  "order"     => 57,
  "condition" => proc { next $game_switches[MGPause::SW_NASTASHA] },
  "effect"    => proc { |menu|
    menu.pbHideMenu
    if !$PokemonGlobal.mg_nastasha_met                                  # primera llamada: se presenta
      $PokemonGlobal.mg_nastasha_met = true
      MGPause.say_lines(:nastasha, (MGPause::NASTASHA_FIRST + ($game_map.map_id == 77 ? MGPause::NASTASHA_FIRST_HELI : [])).map { |t| _INTL(t) })
    elsif (l = MGPause.story_lines(:nastasha)) then MGPause.say_lines(:nastasha, l)
    elsif (l = MGPause.nastasha_zone_lines) then MGPause.say_lines(:nastasha, l)
    elsif (l = MGPause.nastasha_item_lines) then l.each { |t| pbMessage(_INTL("Nastasha: {1}", t)) }
    else pbMessage(_INTL("Nastasha: {1}", MGPause.nastasha_tip))
    end
    menu.pbRefresh
    menu.pbShowMenu
    next false
  }
})

# McDonell Miller: consejos de supervivencia (MGS1, al llamarle tras su presentacion)
MenuHandlers.add(:pause_menu, :miller, {
  "name"      => proc { next _INTL("Miller  141.80") },
  "order"     => 58,
  "condition" => proc { next $game_switches[MGPause::SW_MILLER] },
  "effect"    => proc { |menu|
    menu.pbHideMenu
    if (l = MGPause.story_lines(:miller))
      liq = l.any? { |s| s.start_with?("Liquid:") }
      menu.mg_face(:liquid) if liq
      MGPause.say_lines(:miller, l)
      menu.mg_face(:miller) if liq
    elsif (l = MGPause.miller_habitat) then MGPause.say_lines(:miller, l.map { |t| _INTL(t) })
    else                                                                # si no, una de sus charlas (MGS1), sin repetir hasta que salen todas;
      talk = MGPause::MILLER_TALKS[MGPause.pick(:miller, MGPause::MILLER_TALKS.size)]   #   una de ellas, el consejo de la zona
      talk = [talk[0], MGPause.miller_tip, talk[2]] if talk.include?(:tip)
      talk.each { |l| pbMessage(_INTL("Miller: {1}", _INTL(l))) }
    end
    menu.pbRefresh
    menu.pbShowMenu
    next false
  }
})

# Otacon (MGS1: 141.12, tras su charla del laboratorio): escondido con el camuflaje optico; la primera vez recuerda la megaevolucion
# (megaevolucion.rb) y luego, en las siguientes, sus charlas (una por llamada, en orden; acabadas, solo el saludo)
OTACON_TALKS = [
  ["Snake: Otacon, ¿por qué un tanque andante? Aquí todo el mundo combate con Pokémon.",
   "Por eso mismo. Entrenar a un ejército de Pokémon lleva años... y cada Pokémon decide si te hace caso o no.",
   "REX no decide nada. Lo fabricas, lo cargas y dispara. «Ningún Pokémon puede detenerlo»: ese era el argumento de venta.",
   "Snake: ¿Y tú te lo creías?",
   "Yo solo quería construir un robot como los de los dibujos animados... Qué tonto, ¿verdad?"],
  ["¿Sabes por qué me llamo Otacon? Por «otaku»... y por las convenciones de anime.",
   "Me pasé la infancia viendo dibujos de Pokémon y de robots gigantes. Un chico y su Pokémon contra el mundo... ¡los mejores!",
   "Snake: Y acabaste construyendo al malo de la película.",
   "...Sí. Eso es lo que más me duele."],
  ["Antes de todo esto, yo daba de comer a los Mightyena de la base.",
   "Al principio les asustaba el camuflaje. Ahora me huelen y vienen moviendo la cola.",
   "Son mejores que la gente, Snake. Si te quieren, te lo demuestran."],
  ["ArmsTech también estudiaba la megaevolución. Querían convertir el vínculo entre un entrenador y su Pokémon en un arma más.",
   "A mí siempre me pareció lo más bonito del mundo: que un Pokémon cambie porque confía en alguien.",
   "Snake: Pues que no se enteren de que lo sabes."]]
MenuHandlers.add(:pause_menu, :otacon, {
  "name"      => proc { next _INTL("Otacon  141.12") },
  "order"     => 59,
  "condition" => proc { next $game_switches[166] },
  "effect"    => proc { |menu|
    menu.pbHideMenu
    b = ($PokemonGlobal.mg_bags ||= {}); n = b[:otacon_talks]
    l = MGPause.story_lines(:otacon)
    rep = l && $game_switches[202] && l == b[:otacon_last]                # (si ya le habia dicho eso, tras la fuga: una charla suya)
    if l && (!rep || (n && n >= OTACON_TALKS.size))
      b[:otacon_last] = l; MGPause.say_lines(:otacon, l); MGCtrlGas.called if MGCtrlGas.on?
    elsif n && n < OTACON_TALKS.size
      b[:otacon_talks] = n + 1
      MGPause.say_lines(:otacon, OTACON_TALKS[n].map { |t| _INTL(t) })
    else
      pbMessage(_INTL("Otacon: Snake, aquí Otacon. Sigo escondido con el camuflaje óptico. Si necesitas algo de REX o de esta base, pregúntame."))
      if !n
        b[:otacon_talks] = 0
        pbMessage(_INTL("Otacon: Y no te olvides de la megaevolución: si tu Pokémon lleva su megapiedra, con el megaaro puedes megaevolucionarlo una vez en cada combate. Elige bien el momento."))
        pbMessage(_INTL("Otacon: Las otras megapiedras del laboratorio se las llevaron los soldados. Seguro que alguno te las cambia por algo..."))
      end
    end
    menu.pbRefresh
    menu.pbShowMenu
    next false
  }
})

# El Coronel recuerda el objetivo
MenuHandlers.add(:pause_menu, :colonel, {
  "name"      => proc { next _INTL("Coronel  140.85") },
  "order"     => 55,
  "effect"    => proc { |menu|
    menu.pbHideMenu
    MGPause.colonel_lines.each do |l|                                  # (menu es la escena del codec; quien interviene, en la
      other = ["Naomi", "Mei Ling"].find { |n| l.start_with?("#{n}:") }; snake = l.start_with?("Snake:")   #   frecuencia del Coronel)
      menu.mg_show_contact(other || "Coronel", freq: "140.85") if !snake
      pbMessage(other || snake ? l : _INTL("Campbell: {1}", l))
    end
    menu.mg_show_contact("Coronel")
    menu.pbRefresh
    menu.pbShowMenu
    next false
  }
})

# El viaje rapido del posjuego: el Coronel manda que le recojan con el globo (MGFulton). En el mapa de la region (tools/mapa_region.py;
# town_map.txt), las zonas ya visitadas; se llega a la entrada de la elegida, bajando del cielo
MenuHandlers.add(:pause_menu, :pickup, {
  "name"      => proc { next _INTL("Pedir recogida  140.85") },
  "order"     => 56,
  "condition" => proc { next $game_switches[MGEscape::SW_CLEARED] && !pbMapInterpreterRunning? },
  "effect"    => proc { |menu|
    menu.pbHideMenu
    menu.mg_show_contact("Coronel", freq: "140.85")
    if !$PokemonGlobal.mg_pickup_told                                   # (la explicacion, solo la primera vez; despues, la pregunta: el autor)
      $PokemonGlobal.mg_pickup_told = true
      pbMessage(_INTL("Snake: Coronel, necesito que me recojan."))
      pbMessage(_INTL("Campbell: Entendido, Snake. Active el sistema de recuperación Fulton: el globo le izará y le recogeremos desde el aire."))
    end
    pbMessage(_INTL("Campbell: ¿Adónde le llevamos?"))
    dest = nil
    pbFadeOutIn { dest = PokemonRegionMapScreen.new(PokemonRegionMap_Scene.new(-1, false)).pbStartFlyScreen }
    if !dest
      pbMessage(_INTL("Campbell: Cuando lo necesite, llámeme."))
      menu.pbRefresh; menu.pbShowMenu
      next false
    end
    menu.pbEndScene                                                     # (al devolver true, el menu no cierra el codec: se cierra aqui)
    MGFulton.up; MGFade.fade_out
    $game_temp.player_new_map_id, $game_temp.player_new_x, $game_temp.player_new_y = dest
    $game_temp.player_new_direction = 2; $game_temp.player_transferring = true
    MGFulton.land_next
    next true
  }
})

# El globo de recogida (tools/globo_recogida.py: Pictures/globo_recogida, 5 tamanos hinchandose en celdas de CW x CH, con la pinza abajo en
# medio): se hincha sobre la espalda de Snake y se lo lleva al cielo de un tiron; al llegar (tras el traslado), baja del cielo colgado de
# el, frenando, levanta polvo (o nieve) al tocar el suelo y el globo se suelta y se va. Snake se levanta del suelo con su y_offset (su sombra
# se queda abajo)
module MGFulton
  CW, CH, CABLE, HEAD, SKY = 56, 80, 14, 54, 460                        # (la celda; el cable y la cabeza de Snake, en px; lo que sube)
  module_function

  def land_next = (@land = true)
  def sprites
    vp = Spriteset_Map.viewport
    b = Sprite.new(vp); b.bitmap = RPG::Cache.picture("globo_recogida"); b.ox = CW / 2; b.oy = CH
    c = Sprite.new(vp); c.bitmap = Bitmap.new(2, CABLE); c.bitmap.fill_rect(0, 0, 2, CABLE, Color.new(46, 51, 58)); c.ox = 1; c.oy = CABLE
    [b, c]
  end
  def place(b, c, size)
    p = $game_player; top = p.screen_y - HEAD
    c.x, c.y = p.screen_x, top; b.x, b.y = p.screen_x, top - CABLE + 2; b.src_rect.set(size * CW, 0, CW, CH)
    b.z = c.z = p.screen_z + 2; c.visible = size == 4; pbDayNightTint(b); pbDayNightTint(c)   # (con el tono del mapa)
  end
  def run(secs)
    t0 = System.uptime
    loop { k = [(System.uptime - t0) / secs, 1].min; yield k; Graphics.update; Input.update; pbUpdateSceneMap; break if k >= 1 }
  end

  def up
    p = $game_player; b, c = sprites
    pbSEPlay("Anim/PRSFX- Gust", 70, 150)
    5.times { |k| place(b, c, k); run(0.08) { place(b, c, k) } }        # se hincha
    run(0.18) { |k| p.y_offset = -(4 * k).round; place(b, c, 4) }       # (el tiron)
    pbSEPlay("PRSFX- Fly1", 90, 125)                                     # ¡chiuuuf!
    run(0.45) { |k| p.y_offset = -4 - (k * k * SKY).round; place(b, c, 4) }
    [b, c].each { |s| s.bitmap.dispose if s == c; s.dispose }
  end

  def land
    @land = false; p = $game_player; b, c = sprites
    p.y_offset = -SKY; place(b, c, 4)
    pbSEPlay("PRSFX- Fly1", 90, 95)
    run(0.55) { |k| p.y_offset = -((1 - k) * (1 - k) * SKY).round; place(b, c, 4) }   # baja, frenando
    p.y_offset = 0; pbSEPlay("Player jump", 80, 80); $game_screen.start_shake(2, 12, 6)
    snow = GameData::MapMetadata.try_get($game_map.map_id)&.outdoor_map
    col = snow ? Color.new(236, 242, 250, 200) : Color.new(150, 150, 150, 170)
    mx, my = (p.real_x / Game_Map::X_SUBPIXELS) + 16, (p.real_y / Game_Map::Y_SUBPIXELS) + 30
    [-14, -6, 6, 14].each { |dx| MGPuffs.add(mx + dx, my, rise: 6, life: 0.6, drift: dx, color: col, zoom: [1.0, 2.2]) }   # el polvo (o la nieve)
    c.visible = false; y0 = b.y
    run(0.5) { |k| b.y = y0 - (k * k * 220).round; b.opacity = 255 * (1 - k) }   # el globo, suelto, se va
    [b, c].each { |s| s.bitmap.dispose if s == c; s.dispose }
  end
  # de vuelta adonde estaba antes de entrar en el hangar de REX (si no acepta repetir el final: rex.rb), colgado del globo
  def back
    m, x, y = $PokemonGlobal.mg_rex_back || [77, 13, 20]                # (si no se sabe, al helipuerto)
    up; MGFade.fade_out
    $game_temp.player_new_map_id, $game_temp.player_new_x, $game_temp.player_new_y = m, x, y
    $game_temp.player_new_direction = 2; $game_temp.player_transferring = true
    land_next
  end
  def update
    return if $game_temp.player_transferring || !$scene.is_a?(Scene_Map) || $game_temp.message_window_showing
    return land if @land
    explain if $game_switches[MGEscape::SW_CLEARED] && !$PokemonGlobal.mg_fulton_told && !pbMapInterpreterRunning? && !MGCodec.busy?
    MGRexReplay.offer if !pbMapInterpreterRunning? && !MGCodec.busy?   # (en el hangar de REX, por el globo o andando: repetir el final o
  end                                                                   #   salir de alli; rex.rb)

  # la primera vez que se juega tras acabar (al cargar la partida o nada mas pasar los creditos, en la carpa medica del helipuerto): una
  # sola llamada del Coronel (el autor): la isla Akun (la unidad del Presidente, a por Mewtwo), el globo de recogida para ir a ella o a
  # cualquier zona (el viaje rapido: «Pedir recogida» en el codec) y, al final, Otacon (el petate lo da el, en su laboratorio: lab_events.rb). Sin mas llamadas al cambiar de mapa: el
  # jugador elige adonde ir primero. Al colgar, la isla sale en «Pedir recogida» (su costa cuenta como visitada para el mapa de la region)
  AKUN = 137
  def explain
    $PokemonGlobal.mg_fulton_told = true; $PokemonGlobal.visitedMaps[AKUN] = true
    MGCodec.call(:campbell, "140.85")
    ["Campbell: Snake, ¿me recibe?", "Snake: Alto y claro, Coronel.",
     "Campbell: La misión ha terminado, pero tenemos noticias de las Aleutianas. Un satélite ha captado un helicóptero sin distintivos aterrizando en la isla Akun, al noreste de Shadow Moses.",
     "Snake: ¿Akun?",
     "Campbell: Una isla volcánica deshabitada: una costa de arena negra, bosque, fuentes termales... y un volcán dormido.",
     "Campbell: El helicóptero es de una unidad de recuperación que responde directamente ante el Presidente.",
     "Snake: ¿Y qué buscan allí?",
     "Campbell: Al Pokémon de Liquid. El clon de Mew: Mewtwo. Huyó del hangar de REX y todo indica que se esconde en esa isla.",
     "Snake: Otra arma que alguien quiere recuperar...",
     "Campbell: Oficialmente, no sé nada de esto. Pero le hemos dejado activado el sistema de recuperación Fulton: un globo le iza desde el suelo y un avión le recoge en el aire.",
     "Campbell: Llámeme y elija «Pedir recogida»: le dejaremos en la costa de Akun o en cualquier zona de Shadow Moses por la que ya haya pasado. Aún quedan Pokémon salvajes y rincones sin explorar.",
     "Snake: ¿Un globo? Espero que aguante mi peso...",
     "Campbell: Aguanta hasta a un Snorlax, Snake. Suerte."].each { |l| pbMessage(_INTL(l)) }
    (if $game_switches[198]                                              # (y Otacon, en su laboratorio: tools/lab_events.rb, el posjuego;
       ["Campbell: Por cierto, el Dr. Emmerich ha vuelto a su laboratorio, en el B2 del almacén, a por sus cosas. Quiere hablar con usted."]   #   y se mete
     else                                                                                                                                     #   en la llamada)
       ["Campbell: Y otra cosa: el Dr. Emmerich sigue en su laboratorio, en el B2 del almacén. Le prometí que le sacaríamos de ahí...",
        "Snake: Déjelo en mis manos, Coronel.", "Campbell: Le paso con él."]
     end).each { |l| pbMessage(_INTL(l)) }
    MGCodec.open(:otacon, "141.12")
    ($game_switches[198] ?
      ["Otacon: ¡Snake! Estoy en mi laboratorio, recogiendo mis cosas. Ahora que todo está a salvo, he vuelto a por ellas.",
       "Otacon: Y a terminar algo que dejé a medias... Aquí no hay Liga, Snake. Así que he montado una.",
       "Snake: ¿Una Liga? ¿En Shadow Moses?", "Otacon: Pásate por el laboratorio y te la enseño.", "Snake: Allí estaré, Otacon."] :
      ["Otacon: ¡Snake! ¿Me oyes? ¡Sigo aquí, en mi laboratorio! Creía que se habían olvidado de mí...",
       "Otacon: Mientras te esperaba he estado trabajando en algo. Aquí no hay Liga, Snake... así que he montado una.",
       "Snake: ¿Una Liga? ¿En Shadow Moses?", "Otacon: Ven a por mí y te la enseño.", "Snake: Aguanta, Otacon. Voy para allá."]).each { |l| pbMessage(_INTL(l)) }
    MGCodec.close
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_fulton_told                                         # (la llamada del Coronel sobre el Fulton, ya hecha)
  attr_accessor :mg_pickup_told, :mg_rex_back                           # (la explicacion de «Pedir recogida», ya oida; de donde se vino al hangar de REX)
end

class Scene_Map
  alias __mg_fulton_update update unless method_defined?(:__mg_fulton_update)
  def update
    __mg_fulton_update
    MGFulton.update
  end
end

# Salir del juego sin pasar por la pantalla de guardar de Essentials: aqui solo se guarda llamando a Mei Ling (MGS1)
MenuHandlers.add(:pause_menu, :quit_game, {
  "name"      => _INTL("Quit Game"),
  "order"     => 90,
  "effect"    => proc { |menu|
    menu.pbHideMenu
    if pbConfirmMessage(_INTL("¿Seguro que quieres salir del juego? Lo que no hayas guardado con Mei Ling se perderá."))
      menu.pbEndScene
      $scene = nil
      next true
    end
    menu.pbRefresh
    menu.pbShowMenu
    next false
  }
})

#===============================================================================
# El PC de Mei Ling (el almacenamiento de Essentials: StorageCreator = Mei Ling, tools/pbs.rb): con su nombre desde el principio (no
# "PC de Alguien") y, la primera vez que se enciende uno, ella llama para explicarlo
#===============================================================================
module MGMeiLing
  PC_INTRO = ["Mei Ling: ¿Snake? Veo en el radar que estás delante de uno de los PC de la base.",
              "Mei Ling: Lo he conectado a mi sistema. Desde cualquiera puedes dejarme los Pokémon que no lleves encima, y yo te los guardo junto a tus datos.",
              "Snake: ¿Como una guardería?",
              "Mei Ling: ¡Mejor! Te los cambio por los que tengas guardados cuando quieras. Solo puedes llevar seis contigo, así que elige bien.",
              "Mei Ling: Y tranquilo, que te los cuido muy bien."]
end
alias __mg_pc_center pbPokeCenterPC unless Object.private_method_defined?(:__mg_pc_center) || Object.method_defined?(:__mg_pc_center)
def pbPokeCenterPC
  $player.seen_storage_creator = true
  if !$PokemonGlobal.mg_pc_told
    $PokemonGlobal.mg_pc_told = true
    MGCodec.call(:meiling, "140.96")
    MGMeiLing::PC_INTRO.each { |l| pbMessage(_INTL(l)) }
    MGCodec.close
  end
  __mg_pc_center
end

class PokemonGlobalMetadata
  attr_accessor :mg_pc_told                                            # Mei Ling ya ha explicado su PC
  attr_accessor :mg_bags                                               # las frases al azar ya dichas (MGPause.pick)
  attr_accessor :mg_nastasha_zone                                      # cuantas charlas de cada zona ha contado ya Nastasha
end

# Guardar sin perder la partida (el autor perdio una al fallar el guardado a medias): primero se prepara entera en memoria y se escribe en un
# archivo aparte; solo si todo ha ido bien sustituye a la de antes. Si algo falla, la partida anterior queda intacta
module SaveData
  def self.save_to_file(file_path)
    validate file_path => String
    data = Marshal.dump(compile_save_hash)
    File.open(file_path + ".tmp", "wb") { |file| file.write(data) }
    File.rename(file_path + ".tmp", file_path)
  end
end
