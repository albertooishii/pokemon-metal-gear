# Eventos del Helipuerto (mapa 77), segun el guion de MGS1: llegada y llamada (Campbell, Naomi), el Hind D con Liquid
# despega, presentacion de Mei Ling, consejos de Campbell al mirar la entrada y el conducto, centinelas, focos, patrullas,
# objetos y los dos conductos de ventilacion (bajo y del 2F) hacia el Hangar.
require_relative "evlib"
require_relative "dock_events"            # guard(), ration()
SW_HELI_INTRO = 107                       # el Hind se ha ido: rondas de Golf y Hotel (y la chaff)
SW_HELI_RADAR = 113                       # India, solo mientras Mei Ling ensena el radar
SW_HELI_GUARDS = 125                      # fin de la llamada de llegada: India y Foxtrot (sus rondas pasan junto al paseo de Snake)
DOCK_LIFT = [76, 16, 6, 2]                # bajar al Muelle
HIND, LIQUID_H, SOLDIER_H = 20, 21, 22
INDIA = 19                                # el soldado de la escena del radar
INDIA_ROUTE = [:right] * 3 + look_after(:right) + [:up] * 13 + look_after(:up) + [:left] * 10 + look_after(:left) +
              [:down] * 13 + look_after(:down) + [:right] * 7     # (28,37) -> esquinas (31,37), (31,24), (21,24), (21,37) -> (28,37)

require "json"
DUCT_PTS = JSON.parse(File.read("work/blocks/ducts_points.json"))   # llegada a los conductos (python3 tools/blocks/ducts.py)
def duct(id, x, y, dest)
  # se entra con A (Snake se tumba y entra solo) o tumbado avanzando hacia la boca (lo lanza accion.rb)
  event(id, "Conducto", x, y, [page(list: cmds { if_script("MGAction.duct_enter?") { transfer(*dest) } })])
end

def heli_events
  ev = {}
  # 1: llegada en el ascensor y llamada (el codec se aparta para ver el Hind)
  ev[1] = event(1, "Llegada al helipuerto", 3, 0, [
    page(trigger: 3, list: cmds {
      script "pbBGSPlay('MGS hind rotor', 90)"                         # (el Hind, con el rotor en marcha)
      wait 20
      move -1, [:up, :up] + [:right] * 5 + [:turn_up, [:wait, 10]]   # como en MGS1: se esconde detras de las cajas (en la esquina de la L, 24,44)
      script "MGCodec.open(:campbell, \"140.85\")"
      say "Snake: Habla Snake. Estoy delante de la instalación."
      say "Campbell: Excelente, Snake. Con la edad no ha perdido rapidez."
      say "Naomi: ¿Qué tal funciona ese Traje Especial?"
      say "Snake: Estoy seco, aunque cuesta un poco moverse."
      say "Naomi: Llévalo. Está diseñado para evitar la hipotermia. Esto es Alaska, ¿sabes?"
      say "Snake: Tranquila, te lo agradezco. Si no fuese por el traje y la inyección, me habría convertido en un témpano."
      say "Naomi: Un péptido anticongelante, Snake. Los soldados Genoma tienen lo mismo."
      say "Snake: Ya veo. Me tranquiliza escucharlo. ¿Puesto a prueba, eh? Por cierto, ¿cómo va la operación de distracción?"
      say "Campbell: Dos F-16 han despegado de Galena y se dirigen hacia allí. El radar de los terroristas ya debería haberlos localizado."
      script "MGBinoculars.snap_x(23); MGCodec.hide; MGBinoculars.show_view(23, 30, 4)"   # Snake mira el helipuerto con los prismaticos (barrido hacia arriba; al quitarselos, corte)
      say "Snake: ¿Un Hind D? Coronel, ¿qué hace un cañonero ruso por aquí?"
      say "Campbell: No tengo ni idea, pero parece que nuestra estrategia ha dado resultado. Es su oportunidad para entrar sin ser visto."
      move LIQUID_H, [:through_on, :turn_right, [:wait, 6], :right, :right, [:opacity, 0]]   # camina hasta el Hind y sube
      script "pbSetSelfSwitch(#{LIQUID_H}, \"A\", true)"
      script "pbBGSPlay('MGS hind rotor', 100, 110)"                   # (despega: mas fuerte y mas agudo)
      move_nowait SOLDIER_H, [:turn_up, [:wait, 10], :right, :right] + [:up] * 9 + [:left] * 2   # sale por la abertura del helipuerto hasta (18, 22): alli aparece Golf
      move HIND, [[:wait, 30], [:speed, 2], :up, [:speed, 3], :up, :up, [:speed, 4]] + [:up] * 11 + [[:opacity, 0]]   # sube hasta salir de plano
      wait_moves
      script "pbBGSFade(2.0)"                                          # (se aleja)
      script "pbSetSelfSwitch(#{HIND}, \"A\", true); pbSetSelfSwitch(#{SOLDIER_H}, \"A\", true)"
      switch SW_HELI_INTRO, true                                   # (Golf releva al soldado de la escena; Hotel empieza su ronda)
      script "MGBinoculars.hide_view; MGCodec.show"
      say "Campbell: Ya solo quedan 18 horas hasta la hora límite. ¡Tiene que darse prisa!"
      say "Mei Ling: Vaya... debe de estar loco para pilotar un Hind con este tiempo."
      say "Snake: ¿Quién habla?"
      say "Campbell: Ah, lo siento. No les he presentado aún. Esta es Mei Ling, nuestra especialista visual y de procesamiento de datos. Ella ha diseñado su Códec además de su sistema de radar Soliton. Contacte con ella si tiene alguna duda sobre ambos aparatos."
      say "Mei Ling: Es un placer, Snake. Es todo un honor hablar con una leyenda viva como usted."
      say "Snake: ..."
      say "Mei Ling: ¿Qué ocurre?"
      say "Snake: Nada... No esperaba que una diseñadora de tecnología militar fuese tan guapa. Y tutéame."
      say "Mei Ling: Umm, te estás burlando de mí..."
      say "Snake: No, en serio. Bueno, sé que no me aburriré en las próximas 18 horas."
      say "Mei Ling: Vaya. No puedo creer que me esté vacilando el famoso Solid Snake. Pero me sorprende. Eres muy sincero para ser soldado."
      say "Snake: Creo que ambos tenemos mucho que descubrir uno del otro."
      say "Mei Ling: Sí. Estoy impaciente por descubrir al hombre que hay detrás de la leyenda, pero antes quiero hablarte del sistema de radar Soliton."
      # el radar: el Codec se aparta, aparece el radar y llega un soldado (India) que se para junto a las cajas
      switch SW_HELI_RADAR, true                                   # India sale solo para el radar (su ronda, al terminar la llamada)
      script "$game_map.refresh; MGCodec.hide; MGRadar.scene = true; $game_map.events[#{INDIA}].moveto(31, 33)"
      script "pbScrollMapTo(25, 41, 3)"                  # encuadre: las cajas, Snake detras y el soldado (fuera del radar)
      move_nowait INDIA, [:down] * 4 + [:left] * 3 + [:down] * 3 + [[:wait, 30], :turn_left, [:wait, 60], :turn_down]
      say "Mei Ling: El punto brillante en medio eres tú, Snake. Los puntos rojos son tus enemigos, y el cono azul es su campo de visión."
      say "Campbell: Primero quiero que se infiltre en la instalación y busque al Jefe DARPA."
      move_nowait INDIA, [:up] * 3 + [:turn_right]                   # se aleja: vuelve al principio de su ronda
      say "Naomi: El Jefe DARPA fue inyectado con las mismas nanomáquinas transmisoras GPS que tú."
      say "Mei Ling: Debe aparecer en el radar como un punto verde."
      say "Campbell: Pídale que le dé toda la información posible sobre los terroristas. Si está vivo, claro..."
      say "Mei Ling: Snake, a tu sistema de radar no le afecta el clima, pero si te descubre el enemigo no podrás utilizarlo."
      say "Campbell: Sí, se bloquea fácilmente, lo siento."
      say "Mei Ling: Sí, está fabricado con tecnología existente. Y no podrás utilizarlo en un área con fuerte resonancia armónica, o sea que ten cuidado."
      wait_moves
      script "$game_map.events[#{INDIA}].instance_variable_set(:@move_route_index, 0)"   # y la retoma desde el principio
      script "pbScrollMapToPlayer(3); MGRadar.scene = false; MGCodec.show"
      switch SW_HELI_RADAR, false                                  # (y se va, tras el codec)
      say "Campbell: Controlaremos sus movimientos por radar, de manera que contáctenos vía Códec cuando quiera."
      say "Snake: Bien. Llamaré si me siento solo."
      say "Naomi: En serio, Snake. Estamos aquí para apoyarte, o sea que llama si necesitas información o consejos."
      say "Mei Ling: Yo me encargo también de los datos de la misión. Si quieres que guarde tu progreso, llámame. Mi frecuencia es 140.96."
      say "Campbell: Recuerde, a excepción de los prismáticos y su Pokémon, está desnudo. Tendrá que armarse con lo que encuentre."
      say "Snake: Lo recuerdo. Primero la doctora Naomi me somete a un registro, y luego me quitan todo mi armamento. Imagínese usted en esta situación."
      say "Naomi: Si consigues volver en una sola pieza, quizás te deje que me registres tú a mí."
      say "Snake: Te tomo la palabra, Doctora. Por cierto, lamento desilusionarte, pero conseguí ocultar mis pitillos."
      say "Naomi: ¿Y cómo lo hiciste?"
      say "Snake: En el estómago. Gracias a que la inyección que me pusiste eliminó los ácidos del estómago."
      say "Mei Ling: ¿Cigarrillos? ¿Cómo va a ayudarte el tabaco?"
      say "Snake: Nunca se sabe."
      # (la Pokedex, tras el registro de Naomi: Mei Ling recoge la palabra; el autor)
      say "Mei Ling: Hablando de registrar, Snake... te he instalado una Pokédex en el Códec. Registrará los datos de cada Pokémon que veas."
      say "Snake: ¿Una enciclopedia de bichos? ¿Para qué la quiero?"
      say "Mei Ling: Conoce a tu enemigo y conócete a ti mismo... Aquí cada soldado lleva sus Pokémon. Te vendrá bien saber a qué te enfrentas."
      script "$player.has_pokedex = true; $player.pokedex.unlock(0)"
      say "\\me[Key item get]¡Snake ha recibido la Pokédex!\\wtnp[40]"
      # como en MGS1, sigue la misma llamada: Snake va por el borde del acantilado al extremo derecho y busca con los
      # prismaticos la entrada principal; despues, al izquierdo, el conducto; y vuelve detras de las cajas
      script "MGCodec.hide"
      move -1, [:through_on] + [:down] * 2 + [:right] * 3 + [:up] * 6 + [:right] * 11 + [:turn_up, :through_off]   # (por el paso bajo las cajas al extremo derecho, 38,40)
      say "Campbell: Si quiere entrar, ahí está la entrada principal."
      script "MGBinoculars.use([23, 6], from: [23, 23])"           # (empieza a media altura, sin verla; no se sale hasta encontrarla)
      say "Campbell: Es el camino más rápido, pero existe un gran riesgo de que le vea el enemigo."
      say "Snake: Puedo llamar a la puerta y pedir que me dejen entrar. Un centinela a la izquierda y uno a la derecha... y con sus Pokémon listos."
      script "MGBinoculars.hide_view"
      move -1, [:through_on] + [:left] * 11 + [:down] * 6 + [:left] * 3 + [:up] * 2 + [:left] * 2 + [:up] * 4 + [:left] * 14 + [:turn_up, :through_off]   # (al izquierdo, 8,40)
      say "Campbell: ¿Y el conducto de aire cerca de la puerta? Debería haber otro conducto en el segundo piso."
      script "MGBinoculars.use([12, 4], from: [12, 22])"           # (hay que subir por encima del conducto, al 2F... y alli no hay)
      say "Snake: No puedo verlo desde aquí."
      script "MGBinoculars.hide_view"
      move -1, [:through_on] + [:right] * 14 + [:down] * 4 + [:right] * 2 + [:turn_up, :through_off]   # (de vuelta a la esquina de la L, 24,44)
      script "MGCodec.show"
      say "Campbell: Le dejo decidir el mejor curso de acción. Confío en usted, Snake."
      switch SW_HELI_GUARDS, true                                  # ahora si: India y Foxtrot
      script "MGCodec.close; $game_map.play_bgs"                    # (vuelve el viento, que habia tapado el rotor del Hind)
      switch 103, true                                     # ya conoce a Mei Ling (guardar sin presentacion)
      self_switch "A", true
    }),
    page(self_sw: "A")])
  # 4-7: guardias (centinelas de la puerta; patrullas tras la escena)
  ev[4] = guard(4, 20, 9, "Delta", 2, nil)
  ev[5] = guard(5, 27, 9, "Eco", 2, nil)
  ev[6] = guard(6, 40, 10, "Foxtrot", 2, [:down] * 27 + look_after(:down) + [:left] * 6 + look_after(:left) + [:up] * 27 + look_after(:up) + [:right] * 6 + look_after(:right), switch: SW_HELI_GUARDS)   # la ladera: baja por un lado de la hierba y sube por el otro
  ev[7] = guard(7, 18, 22, "Golf", 8, [:up] * 12 + look_after(:up) + [:right] * 7 + look_after(:right) + [:down] * 12 + look_after(:down) + [:left] * 7 + look_after(:left), switch: SW_HELI_INTRO)   # rodea el camion
  # 8-9: los dos focos grandes de la H (MGS1): se cruzan en vertical. Cuando uno esta abajo y el otro arriba se paran
  # unos segundos y el centro de la H (la chaff) queda libre: ese es el momento de ir a por ella
  ev[8] = event(8, "Foco(8,4)", 24, 28, [page(graphic: "searchlight_big", through: true, blend: 1, speed: 2, freq: 6,
    route: route([[:wait, 60]] + [:down] * 7 + [[:wait, 60]] + [:up] * 7))])
  ev[9] = event(9, "Foco(8,4)", 21, 35, [page(graphic: "searchlight_big", through: true, blend: 1, speed: 2, freq: 6,
    route: route([[:wait, 60]] + [:up] * 7 + [[:wait, 60]] + [:down] * 7))])
  # 10-14: objetos (SOCOM en el camion, chaff en el helipuerto, granadas junto al almacen -> objetos Pokemon)
  ev[10] = ration(10, 18, 42)
  ev[11] = ration(11, 39, 20)
  ev[30] = ration(30, 42, 16, ":NEVERMELTICE")                      # Hielo Perpetuo: en la hierba nevada de la derecha (docs/objetos.md)
  ev[12] = event(12, "Camion", 21, 15, [page(dir: 8, trigger: 1, list: cmds {   # al chocar con ella, como las puertas de Pokemon            # se sube por la trasera abierta
    script "MGTruck.board(77)"                                       # (el camion, el mismo que el del almacen: camiones.rb)
    door_enter 79, 4, 9, 8
  })])
  ev[13] = event(13, "Item", 23, 30, [page, page(graphic: "Object ball", switch: SW_HELI_INTRO, list: cmds { if_script("pbItemBall(:CHAFFGRENADE, 3)") { self_switch "A", true } }),
                                      page(self_sw: "A")])
  ev[26] = event(26, "Carpa medica", 13, 19, [page(dir: 8, trigger: 1, list: cmds { door_enter 81, 4, 7, 8 })])   # curacion, PC y el Vial
  ev[14] = event(14, "Puerta", 7, 32, door_pages("door_b1", cmds { door_open(14) }, cmds { door_pass(14, [80, 4, 7, 8]) }))   # el almacen (granadas): la puerta de todo el
  #                                                                       juego, como las casetas del campo nevado; dentro, el felpudo (el autor)
  # 18-19: guardia de la pasarela del 2F y guardia junto a la subida del ascensor
  ev[18] = guard(18, 9, 3, "Hotel", 6, [:right] * 15 + look_after(:right) + [:right] * 14 + [:down] * 3 + look_after(:down) + [:up] * 3 + [:left] * 29 + look_after(:left), switch: SW_HELI_INTRO)   # la pasarela del 2F, mira sobre la puerta y baja al descanso
  # India (el de la escena del radar): ronda larga que atraviesa el helipuerto. Empieza en la franja de encima de las
  # cajas, sube por el lado derecho, cruza por arriba hacia la izquierda, baja por el centro del helipuerto y sus
  # escalones y vuelve por encima de las cajas (sin asomarse detras de ellas)
  ev[INDIA] = guard(INDIA, 28, 37, "India", 6, INDIA_ROUTE, switch: SW_HELI_GUARDS)
  ev[INDIA].instance_variable_get(:@pages).insert(1, page(graphic: "trainer_GENOMESOLDIER", dir: 6, trigger: 2, switch: SW_HELI_RADAR))   # (la del radar: sale en el radar con su cono; no hace nada)
  # 23-24: camaras de vigilancia (junto al conducto bajo y junto a la escalera)
  ev[23] = camera(23, 14, 8, 6)
  ev[24] = camera(24, 35, 7, 6)
  # camara del almacen (en MGS1 esta dentro, en la pared del fondo; aqui, como el interior es otro mapa, en la fachada,
  # a la izquierda de la puerta): barre la entrada solo parte del tiempo, asi que se puede esperar y colarse
  # 29: guardia dormido justo delante del conducto de abajo, tapando la entrada (MGS1). Dormido no ve nada.
  # Se despierta si pasas andando a su lado (va a mirar), con un chapoteo cerca, con la granada aturdidora (aturdido:
  # entonces si se le puede estrangular) o si le pulsas A (te ve). Gateando a su lado no se entera.
  # Despierto hace una ronda pequena delante del ala izquierda; tambien al salir Snake al Hangar por un conducto (duct_events.rb). Su
  # ronda empieza en la esquina de abajo a la derecha (comentario "desde": sigilo.rb), no delante del conducto, por donde sale Snake
  sleeper = guard(29, 12, 9, "Juliet", 2, [:left] * 8 + look_after(:left) + [:up] * 2 + [:right] * 4 + look_after(:right) + [:right] * 4 + look_after(:right) + [:down] * 2)
  pages = sleeper.instance_variable_get(:@pages)
  set(pages[0].instance_variable_get(:@condition), self_switch_valid: true, self_switch_ch: "C")       # despierto
  pages[0].instance_variable_get(:@list).unshift(set(CMD_CLASS.allocate, code: 108, indent: 0, parameters: ["desde 16,11"]))
  pages.unshift(page(graphic: "genome_sleep", dir: 2, step_anime: true, dir_fix: true, speed: 1,
                     list: cmds { script "MGGuard.wake(get_self, :alert)" }))                          # dormido
  ev[29] = sleeper
  # camara del almacen (la primera camara que Snake ve en la partida la comenta: camaras.rb)
  ev[27] = camera(27, 5, 32, 3)
  # 15-16: conductos de ventilacion (bajo y del 2F)
  ev[15] = duct(15, 12, 8, [83, *DUCT_PTS["low"]["start"], 8])     # conducto de abajo
  ev[16] = duct(16, 27, 1, [82, *DUCT_PTS["up"]["start"], 8])     # conducto del 2F
  # 17: panel del ascensor (bajar al Muelle)
  m, x, y, d = DOCK_LIFT
  ev[17] = event(17, "Ascensor", 22, 45, [page(dir: 8, list: cmds {
    if_script("MGAlert.lift_ok?('el montacargas')") {                 # (ni en alerta ni en evasion)
    say "Es el panel del ascensor. ¿Bajar al muelle?"
    if_yes {
    script "pbBGMFade(1.0); MGLift.ride(false, down: true)"; transfer m, x, y, d
    }
    }
  })])
  # 20-22: escena inicial: el Hind en el helipuerto, Liquid y un soldado
  ev[HIND] = event(HIND, "Hind D", 24, 36,                   # el rotor queda sobre la H (fila 30)
    [page(graphic: "hind", dir: 8, through: true, step_anime: true, dir_fix: true, speed: 4), page(self_sw: "A")])
  ev[LIQUID_H] = event(LIQUID_H, "Liquid", 20, 31, [page(graphic: "liquid", dir: 4), page(self_sw: "A")])
  ev[SOLDIER_H] = event(SOLDIER_H, "Soldado escena", 18, 31, [page(graphic: "trainer_GENOMESOLDIER", dir: 6), page(self_sw: "A")])
  # los Pokemon que viven en el helipuerto (el autor; living_pokemon y notice, evlib.rb), fuera de las rondas de los guardias
  ev[40] = living_pokemon(40, "MAGNEMITE", 17, 8, "Magnemite le da corriente a la lámpara del muro. Zumba contento.",
                          route: [[:wait, 100], :turn_left, [:wait, 40], :turn_down, [:wait, 140], :turn_right, [:wait, 40], :turn_down])   # (se gira, zumbando)
  ev[41] = living_pokemon(41, "MACHOKE", 23, 15, "Machoke descarga cajas del camión, una en cada brazo.", dir: 4,
                          route: [[:wait, 60], :down, :right, :turn_down, [:wait, 40], :left, :up, :turn_left])   # (del camión a dejar la caja y vuelta)
  ev[43] = living_pokemon(43, "SWINUB", 13, 31, "Swinub hoza en la nieve. Ha encontrado algo... y se lo ha comido.",
                          route: [[:wait, 50], :left, [:wait, 40], :right, :right, [:wait, 40], :left, :turn_down])
  ev[44] = living_pokemon(44, "STARLY", 17, 26, "Starly se ha posado en la barandilla del helipuerto. Ahueca las plumas por el frío.",
                          route: [[:wait, 60], [:jump, 1, 0], [:wait, 60], [:jump, -1, 0], :turn_down])   # (de un poste a otro)
  ev[45] = living_pokemon(45, "SNOVER", 31, 13, "Snover se ha plantado junto a la hierba nevada. Casi no se distingue de ella.", dir: 4,
                          route: [[:wait, 180], :turn_down, [:wait, 90], :turn_left, [:wait, 240], :turn_up, [:wait, 60], :turn_left])   # (mira a su alrededor, despacio)
  ev[46] = notice(46, 27, 10, "Una caja de suministros: «Pokécomida para el turno de noche. Que no se la coman los Swinub».")
  ev[47] = notice(47, 9, 32, "Un tablón en el almacén: «Almacén de material. Prohibido entrar con Pokémon de tipo Fuego».")
  ev[48] = notice(48, 23, 38, "Una etiqueta en las cajas: «Piezas de recambio del Hind D».")
  ev[49] = notice(49, 11, 19, "Un cartel en la carpa: «Enfermería de campaña. Los Pokémon heridos, también aquí».")
  ev
end
