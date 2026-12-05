# Eventos del Muelle (mapa 76), fieles a MGS1: codec de Campbell, 3 guardias Genoma (uno baja en el ascensor), 3 raciones, ascensor.
require_relative "evlib"
SW_ELEVATOR_GUARD = 101
SW_ELEVATOR_SCENE = 102
SW_ELEVATOR_CALLED = 104
SW_DOCK_INTRO = 105       # escena inicial (Liquid sube) terminada: aparece el guardia Bravo
SW_ELEVATOR_UP = 106      # el montacargas esta arriba: se ve el foso
SW_LIFT_TITLE = 108       # ya se vio el titulo en la subida del ascensor
LIQUID, SOLDIER, PLATFORM = 11, 12, 26
PIT_IDS = (20...26).to_a
HELIPORT = [77, 19, 46, 8]   # mapa, x, y, direccion: plataforma del ascensor en el Helipuerto

# en cada parada de una ronda, el guardia se queda quieto 2 s y mira 8 s a cada lado de su camino (nunca hacia atras:
# la espalda queda libre para acercarse y estrangularlo). Esperas en veinteavos de segundo.
def look_after(d) = [[:wait, 40]] + (%i[up down].include?(d) ? [:turn_left, [:wait, 160], :turn_right, [:wait, 160]] : [:turn_up, [:wait, 160], :turn_down, [:wait, 160]])

def guard(id, x, y, n, dir, patrol, switch: nil, wake: nil, tag: nil,   # (wake: se activa con ese interruptor local, p. ej. los que suben
          type: :GENOMESOLDIER, line: nil, down: "genome_down")    #   detras de Snake en la Torre A, MGChase; tag: anadido al nombre; type, line y
  battle = cmds {                                                  #   down: los soldados de la unidad de la isla Akun, con su frase: unidad_events.rb)
    script "pbTrainerIntro(:#{type})"
    script "pbNoticePlayer(get_self)"
    line ? say(line) : script("pbMessage(MGGuard.shout(#{n.inspect}))")   # (su grito, con el nombre de su Pokemon: sigilo.rb)
    script "pbMGGuardPartner"                               # si otro guardia te persigue pegado a ti: combate doble
    if_script("TrainerBattle.start(:#{type}, \"#{n}\")") { self_switch "A", true; script "MGLevel.stay(get_self); MGTags.take(get_self); MGDrops.drop" }   # (su placa y lo que suelte: tienda.rb, objetos.rb)
    script "pbTrainerEnd"
  }
  # derrotado: se queda "fuera de combate"; al salir del mapa y volver ya no esta (pagina B, la pone sigilo.rb).
  # Sin mensaje: se le puede pasar por encima y, si estorbaba (p. ej. delante de un conducto), A usa lo de delante.
  after = cmds {}
  pages = [page(graphic: "trainer_#{type}", dir: dir, trigger: 2, list: battle, route: patrol && route(patrol), switch: switch, self_sw: wake, speed: 2, freq: 6),   # ronda a paso tranquilo (0,5 s por casilla)
           page(graphic: down, dir: 2, list: after, self_sw: "A", switch: switch, through: true, step_anime: true, dir_fix: true),   # KO en el suelo; no tapa el paso
           page(self_sw: "B")]
  pages.unshift(page) if switch || wake    # pagina 0 vacia: invisible hasta que se active el interruptor
  event(id, tag ? "Guard(4) #{tag}" : "Guard(4)", x, y, pages)
end

def ration(id, x, y, item = ":POTION", qty = 1)
  event(id, "Item", x, y, [page(graphic: "Object ball", list: cmds { if_script("pbItemBall(#{item}, #{qty})") { self_switch "A", true } }),
                           page(self_sw: "A")])
end

def dock_events
  ev = {}
  # 1: llegada. Snake asoma en el agua; Liquid habla con un soldado en el montacargas y sube; Snake sale y llama al Coronel
  ev[1] = event(1, "Llegada al muelle", 0, 0, [
    page(trigger: 3, list: cmds {
      # Snake ha salido buceando del VOA (16,57) por la cueva: emerge en el agua clara (16,54) y nada hasta (16,52)
      wait 20
      script "MGPuddles.emerge($game_player)"                # la cabeza asoma y el agua le baja hasta la cintura
      wait 10
      move -1, [:up, :up]
      wait_moves
      wait 10
      script "MGBinoculars.show_view(16, 6, 4)"               # desde el agua, Snake recorre el muelle con los prismaticos
      wait 20
      script "MGTalkHop.cast('Hombre con gabardina' => #{LIQUID}, 'Soldado Genoma' => #{SOLDIER})"   # (saltito al hablar: saltito.rb)
      say "Hombre con gabardina: ¡Esté alerta! Llegará por aquí... estoy seguro."
      say "Soldado Genoma: ¡Sí, señor!"
      say "Hombre con gabardina: Voy a liquidar un par de malditos y pesados Beedrill."
      se "Elevator moving"                                    # la plataforma sube por la torre con Liquid encima, quieto
      move_nowait PLATFORM, [:through_on, [:speed, 2], [:wait, 6]] + [:up] * 5 + [[:opacity, 0]]   # sube hasta salir de plano
      move_nowait LIQUID, [:dir_fix_on, :walk_anim_off, :through_on, [:speed, 2], [:wait, 6]] + [:up] * 5 + [[:opacity, 0]]
      wait_moves
      switch SW_ELEVATOR_UP, true
      script "pbSEStop; pbSetSelfSwitch(#{LIQUID}, \"A\", true)"
      wait 20
      move_nowait SOLDIER, [:turn_down, [:wait, 10]] + [:down] * 4 + [:left] * 9
      script "MGBinoculars.hide_view"                         # corte directo a Snake
      move -1, [:up] * 4 + [:left] * 4 + [:up] * 4 + [:left] * 4   # del canal (16,52) sube por la escalera a la cornisa baja (8,44)
      wait_moves
      script "pbSetSelfSwitch(#{SOLDIER}, \"A\", true)"
      switch SW_DOCK_INTRO, true
      wait 10
      # Snake llama al Coronel
      script "MGCodec.open(:campbell, \"140.85\")"
      say "Snake: Al habla Snake. Coronel, ¿puede oírme?"
      say "Campbell: Alto y claro. ¿Cuál es la situación, Snake?"
      say "Snake: Parece que el ascensor que hay detrás es el único camino."
      say "Campbell: Como yo esperaba. Use el ascensor para subir a la superficie. Y asegúrese de que nadie le vea."
      say "Campbell: Si es necesario, contácteme por Códec. La frecuencia es 140.85. Puede llamarme desde el menú."
      say "Campbell: Pulse [el menu] para abrir el menú. Ahí tiene el Códec, sus Pokémon y la mochila."
      say "Campbell: Cuando contactemos con usted, el Códec emitirá un pitido."
      say "Campbell: El receptor del Códec estimula directamente los huesecillos de su oreja. Solo usted podrá escucharlo."
      say "Campbell: Y tenga cuidado: los soldados Genoma llevan Pokémon. Si le descubren, no dudarán en usarlos contra usted."
      say "Campbell: Necesitará un buen equipo para hacerles frente. Busque en el agua: muchos Pokémon salvajes se esconden ahí."
      say "Snake: Bien, estoy listo para ir."
      script "MGCodec.close"
      self_switch "A", true
    }),
    page(self_sw: "A")])
  # 13: consejo de Campbell al acercarse por primera vez al paso bajo el conducto
  rx, ry, rw, rh = 6, 37, 3, 3                           # RACK de tools/layout_dock.py
  # (la deteccion va en paralelo, pero la llamada en autorun: abrir el codec desde un proceso paralelo lo re-ejecuta en bucle)
  ev[13] = event(13, "Codec arrastrarse", 3, 0, [
    page(trigger: 4, switch: SW_DOCK_INTRO, list: cmds {
      # (justo una casilla antes de las de gatear: debajo, y = 40, x 4-8; o encima, y = 36, x 6-8)
      if_script("p = $game_player; (p.y == #{ry + rh} && p.x.between?(#{rx - 2}, #{rx + rw - 1})) || (p.y == #{ry - 1} && p.x.between?(#{rx}, #{rx + rw - 1}))") { self_switch "A", true }
    }),
    page(trigger: 3, self_sw: "A", list: cmds {
      script "MGCodec.call(:campbell, \"140.85\")"
      say "Campbell: Snake, tendrá que gatear para pasar por ahí."
      if_else("$PokemonSystem.mg_crouch_mode == 0",                 # (segun la opcion de Agacharse: mantener o alternar)
        proc { say "Campbell: Agáchese manteniendo pulsado [el B] y use [la cruceta] para gatear en la dirección que quiera." },
        proc { say "Campbell: Primero agáchese pulsando [el B] y luego use [la cruceta] para gatear en la dirección que quiera." })
      say "Naomi: Ten mucho cuidado. Gateando avanzarás despacio... aunque a los guardias les costará más verte."
      if_else("$PokemonSystem.mg_crouch_mode == 0",
        proc { say "Campbell: Para ponerse de pie, suelte [el B]. Bajo algo, no podrá levantarse hasta salir: fuera, púlselo otra vez." },
        proc { say "Campbell: Para ponerse de pie, pulse otra vez [el B]." })
      script "MGCodec.close"
      self_switch "B", true
    }),
    page(self_sw: "B")])
  # 14: al volver del Helipuerto, Alfa (que se quedo en el muelle) aparece haciendo su ronda, no encima del montacargas
  ev[14] = event(14, "Alfa vuelve", 4, 0, [
    page(trigger: 4, switch: SW_ELEVATOR_GUARD, list: cmds {
      script "a = $game_map.events[3]; (a.moveto(18, 18); a.instance_variable_set(:@move_route_index, 20)) if a && a.x == 16 && a.y == 5 && $game_player.y <= 7 && !$game_switches[#{SW_ELEVATOR_SCENE}]"   # en su ronda: la primera parada (tras mirar a los lados al bajar, 2 a la derecha y 13 abajo)
      c(116)                                           # borrar evento hasta que se recargue el mapa
    })])
  # 27: el VOA posado en el fondo del agua honda, de donde sale Snake buceando
  ev[27] = event(27, "VOA", 16, 57, [page(graphic: "voa_shadow", dir: 2, through: true, dir_fix: true, opacity: 120)])
  # 11: Liquid en el montacargas (solo en la escena inicial)
  ev[LIQUID] = event(LIQUID, "Liquid", 16, 5, [page(graphic: "liquid", dir: 2), page(self_sw: "A", through: true)])   # (se ha ido: no estorba)
  # 12: soldado que habla con Liquid; despues se va a su puesto (7,11), donde aparece Bravo
  ev[SOLDIER] = event(SOLDIER, "Soldado escena", 16, 7, [page(graphic: "trainer_GENOMESOLDIER", dir: 8), page(self_sw: "A", through: true)])   # (ido: no estorba la ronda de Alfa)
  # 20-25: foso del montacargas (tiles extra del tileset), siempre ahi; 26: la plataforma (evento que sube y baja), encima
  B["pit"].each_with_index do |(x, y, t), i|
    ev[PIT_IDS[i]] = event(PIT_IDS[i], "Foso", x, y, [page(tile: 384 + t, through: true),             # plataforma abajo: se pisa
                                                       page(tile: 384 + t, switch: SW_ELEVATOR_UP)])     # arriba: no se pasa
  end
  # 28-29: a los lados de la plataforma no se entra (se cruzaria el marco del foso): se sube por delante, por la franja amarilla.
  # door_block (sin dibujo): para a Snake pero no tapa la vista de los guardias
  [15, 17].each_with_index { |x, k| ev[28 + k] = event(28 + k, "Borde del foso", x, 5, [page(graphic: "door_block", dir: 2)]) }
  ev[PLATFORM] = event(PLATFORM, "Plataforma", 16, 5, [page(graphic: "lift_platform", dir: 2, through: true, dir_fix: true),
                                                     page(switch: SW_ELEVATOR_UP)])
  # 2: tras llamar al ascensor, tarda unos segundos en bajar (tiempo para esconderse) y lanza la cinematica
  ev[2] = event(2, "Ascensor baja", 1, 0, [
    page(trigger: 4, switch: SW_ELEVATOR_CALLED, list: cmds {
      wait 160                                            # ~8 s
      switch SW_ELEVATOR_SCENE, true
      self_switch "A", true
    }),
    page(self_sw: "A")])
  # 3-5: guardias
  ev[3] = guard(3, 16, 5, "Alfa", 2, look_after(:down) + [:down] * 7 + [:right] * 2 + [:down] * 6 + look_after(:down) + [:right] * 11 + look_after(:right) + [:down] * 10 + look_after(:down) +
                              [:left] * 11 + look_after(:left) + [:up] * 16 + [:left] * 2 + [:up] * 7 + look_after(:up), switch: SW_ELEVATOR_GUARD)   # baja del montacargas, rodea los contenedores de la derecha y vuelve
  ev[4] = guard(4, 7, 11, "Bravo", 2, [:down] * 17 + look_after(:down) + [:right] * 10 + look_after(:right) + [:up] * 17 + look_after(:up) + [:left] * 10 + look_after(:left), switch: SW_DOCK_INTRO)   # rodea los contenedores de la izquierda
  ev[5] = guard(5, 6, 32, "Charlie", 6, [:right] * 24 + look_after(:right) + [:up] * 3 + [:left] * 11 + look_after(:left) + [:down] * 4 + [:left] * 13 + look_after(:left) + [:up])   # sobre el agua, con un bucle a la derecha (no baja a la cornisa de llegada)
  # 6-8: raciones (noreste tras los palés, este junto a la balsa, suroeste en la cornisa)
  ev[6] = ration(6, 30, 6, ":POKEBALL"); ev[7] = ration(7, 29, 37); ev[8] = ration(8, 7, 48, ":POKEBALL", 5)   # Poke Balls: esquina tras las cajas (pegada a las vallas) y, al empezar
  ev[31] = ration(31, 1, 33)                                         # Racion: en el rincon del fondo a la izquierda
                                                                                                    #   (en la cornisa, antes del conducto), cinco; una sola racion
  # 10: cinematica: la camara va al montacargas, la plataforma baja con el guardia encima y la camara vuelve a Snake
  ev[10] = event(10, "Escena ascensor", 2, 0, [
    page(trigger: 3, switch: SW_ELEVATOR_SCENE, list: cmds {
      script "pbScrollMapTo(16, 10, 4)"
      switch SW_ELEVATOR_GUARD, true                      # el guardia baja montado en la plataforma
      script "$game_map.events[#{PLATFORM}].moveto(16, 0); $game_map.events[3].moveto(16, 0)"   # desde lo alto (fuera de plano)
      switch SW_ELEVATOR_UP, false
      script "$game_map.refresh"                          # cambiar de pagina ahora: si no, el refresco del siguiente fotograma cancela las rutas
      move_nowait 3, [:dir_fix_on, :walk_anim_off, :through_on, [:speed, 2]] + [:down] * 5 + [:through_off, :walk_anim_on, :dir_fix_off, [:speed, 3]]
      move PLATFORM, [:through_on, [:speed, 2]] + [:down] * 5
      wait_moves
      script "pbSEStop"                                   # para el sonido del ascensor al llegar
      wait 30
      script "pbScrollMapToPlayer(4)"
      switch SW_ELEVATOR_SCENE, false
      self_switch "A", true
    }),
    page(self_sw: "A")])
  # 9: panel del ascensor: 1) llamarlo (baja con un guardia); 2) cuando ya ha bajado, subir al helipuerto
  m, x, y, d = HELIPORT
  ev[9] = event(9, "Ascensor", 18, 4, [
    page(dir: 8, list: cmds {
      if_script("MGAlert.lift_ok?('el ascensor')") {                # (ni en alerta ni en evasion)
      say "Es el panel de llamada del ascensor. ¿Llamarlo?"
      if_yes {
      se "Elevator moving"
      whisper "Snake", "El ascensor está bajando... Será mejor que no me vean aquí."
      switch SW_ELEVATOR_CALLED, true
      }
      }
    }),
    page(dir: 8, switch: SW_ELEVATOR_CALLED, list: cmds { say "El ascensor está bajando." }),
    page(dir: 8, switch: SW_ELEVATOR_GUARD, list: cmds {
      if_script("MGAlert.lift_ok?('el ascensor')") {
      say "El ascensor está aquí. ¿Subir al helipuerto?"
      if_yes {
      move -1, [:down, :left, :left, :up, :turn_down, [:wait, 6]]     # al centro de la plataforma, entrando por delante (la franja amarilla; por el
      #                                                                   lado cruzaba el marco del foso), de cara a camara
      script "pbBGMFade(1.0); MGLift.rise(#{PLATFORM}, 16)"            # sube con ella hasta perderse por arriba
      script "MGLift.ride(!$game_switches[#{SW_LIFT_TITLE}]); $game_switches[#{SW_LIFT_TITLE}] = true"
      transfer m, x, y, d
      }
      }
    })])
  # los Pokemon que viven en el muelle (el autor) y lo que se puede examinar
  ev[40] = living_pokemon(40, "MACHOKE", 26, 11, "Machoke carga cajas de suministros sin parar. Se nota que le gusta su trabajo.",
                          route: [[:wait, 40], :left, :up, :turn_up, [:wait, 40], :down, :right, :turn_down])   # (va y viene con la caja)
  ev[41] = living_pokemon(41, "MAGNEMITE", 31, 36, "Magnemite está pegado a la tubería del cuadro eléctrico, chupando corriente. Zumba contento.", dir: 4,
                          route: [[:wait, 90], :turn_up, [:wait, 50], :turn_left, [:wait, 120], :turn_down, [:wait, 40], :turn_left])   # (en la curva de la tuberia, que no
  #                                                                       se pisa: en el paso de al lado del cuadro estorbaba; el autor)
  ev[42] = living_pokemon(42, "WINGULL", 3, 28, "Wingull da saltitos por el tejado del cobertizo.", through: true,   # (de casilla en casilla
                          route: [[:wait, 50], :turn_right, [:jump, 1, 0], [:wait, 30], [:jump, 1, 0], [:wait, 70], :turn_down, [:jump, 0, 1],   #   por el tejado,
                                  [:wait, 40], :turn_left, [:jump, -1, 0], [:wait, 25], [:jump, -1, 0], [:wait, 60], :turn_up, [:jump, 0, -1],    #   x 3-5, filas 28-29,
                                  [:wait, 40], :turn_down])                                                                                        #   y vuelta: el autor)
  ev[43] = living_pokemon(43, "KRABBY", 31, 41, "Krabby choca las pinzas entre las rocas.", through: true, shy: 4,   # (de lado por las rocas, de la
                          route: [:dir_fix_on, [:wait, 40], :left, :left, [:wait, 25], :left, [:wait, 50], :right, [:wait, 15], :right, :right,   #   x 28 a la 33;
                                  [:wait, 35], :right, :right, [:wait, 45], :left, :left])                                                         #   si Snake se acerca,
  #                                                                       se mete entre ellas: el autor)
  # (Slowpoke y Shellder, en las rocas de la escalera, donde no se llega: en el suelo, junto al agua con salvajes, parecian capturables; el autor)
  ev[44] = living_pokemon(44, "SLOWPOKE", 3, 46, "Slowpoke se ha quedado mirando el agua. Parece que piensa en pescar... o en nada.", dir: 6,
                          route: [[:wait, 160], :turn_down, [:wait, 80], :turn_right, [:wait, 220], :turn_down, [:wait, 60], :turn_right])   # (gira la cabeza, despacio)
  ev[45] = living_pokemon(45, "SHELLDER", 5, 50, "Shellder se cierra de golpe al verte acercarte.", shy: 2)
  ev[46] = notice(46, 5, 16, "Una caja de suministros: «Pokécomida para los Pokémon de la unidad. Dos raciones al día; los de tipo Agua, aparte».")
  ev[47] = notice(47, 16, 30, "Una caja de suministros: «Repuestos de Poké Ball. Firmado: intendencia».")
  ev[48] = notice(48, 9, 37, "Un aviso en los bidones: «Combustible. Prohibido sacar Pokémon de tipo Fuego a menos de 5 metros».")
  ev[49] = notice(49, 10, 9, "Un tablón en la pared del cobertizo: «Turnos de guardia del muelle, cada uno con su Pokémon: Zubat de noche, Magnemite en los generadores».")
  ev[50] = notice(50, 27, 10, "La hoja de carga del camión: «Raciones, Pokécomida y Poké Ball para el helipuerto».")
  # las tres taquillas de la pared del cobertizo (Twin Snakes; el autor), con lo que ve Snake dentro la primera vez (como en la Armeria)
  ev[51] = locker_event(51, 7, 10, ["Un chaleco salvavidas y un termo de café... congelado. En este muelle se hiela hasta el café.",
                                    "En un bolsillo del chaleco hay algo..."], item: "POKEBALL", count: 2)
  ev[52] = locker_event(52, 8, 10, ["Una hoja de turnos pegada por dentro: «Guardia del muelle: dos hombres. Y que NADIE vuelva a dar de comer a los Wingull».",
                                    "...Ya decía yo que había muchos.", "Debajo de la hoja, alguien dejó algo..."], item: "ANTIDOTE")
  ev[53] = locker_event(53, 9, 10, ["Entre unas botas de agua hay algo guardado..."], item: "POTION")
  ev
end
