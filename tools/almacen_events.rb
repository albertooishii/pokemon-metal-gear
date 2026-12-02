# Eventos del almacen de cabezas nucleares 1F (mapa 92, MGS1 cap. 8; docs/almacen_1f.md). Las casillas salen de
# work/blocks/almacen_points.json (python3 tools/blocks/almacen_blocks.py). Sigilo y gas: los tres soldados (unidad
# NBC, con mascara de gas) te retan a un combate Pokemon, como en el resto del juego; en alerta, gas (almacen.rb).
require_relative "evlib"
require_relative "canon_events"           # CANON, ALMACEN, AP, CANON_TO_ALMACEN, item_ball
SW_NUKE_CALL = 142                                               # ya ha sido la llamada de Campbell y Naomi (no usar armas)
TRUCK = 79                                                       # el camion del pasillo derecho, por dentro: el mismo que el del helipuerto
NUKE_B1, NUKE_B2 = 94, 95                                        # los sotanos del almacen: B1 (oficinas) y B2 (laboratorio)
COMANDANTE = 97                                                  # la Sala del Comandante, tras la puerta 5 del B1 (comandante_events.rb)

def almacen_events
  ev = {}
  to_canon = CANON_TO_ALMACEN.invert
  AP["exit"].each_with_index do |(x, y), i|                      # salida al Canon: pulsando abajo desde el felpudo (por la misma
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds {   #   columna; su compuerta, abierta, se cierra tras Snake)
      script "MGGate.arrive(#{CANON})"; door_exit CANON, to_canon[x], NP["door"][0][1] + 1, 2
    })])
  end
  # al salir de debajo de la persiana, la primera vez: Campbell y Naomi (guion espanol de MGS1, cap. 8)
  call = cmds {
    script 'MGCodec.call(:campbell, "140.85")'
    say "Campbell: Cuidado. De ningún modo debe utilizar armas en esa área."
    say "Naomi: Ya he programado las nanomáquinas para que no pueda hacerlo, Coronel."
    say "Snake: ¿Qué? ¿¡De qué diablos están hablando!?"
    say "Naomi: ¿Te has olvidado? Ahí es donde guardan las cabezas nucleares. ¿O es que no las ves?"
    say "Snake: Sí. Aquí hay muchas cajas apiladas, pero... ¿son todas cabezas nucleares?"
    say "Campbell: Sí. Cabezas nucleares desactivadas."
    say "Snake: ¿Y las dejan aquí así? Es como dijo el presidente Baker... total descuido."
    say "Campbell: Tienen un presupuesto limitado. Intentan poner buena cara ante los medios, pero esta es la triste realidad. Nastasha sabe mucho más sobre esto que yo."
    say "Naomi: A todas las cabezas nucleares de esas cajas les han quitado el mecanismo detonador, por lo que no hay peligro de que exploten. Pero si se rompen, pueden soltar plutonio y eso sería un problema muy grave."
    say "Naomi: Y los soldados de ahí llevan máscaras de gas. Si te descubren, cerrarán la sala y la llenarán de gas: tus Pokémon no lo aguantarían."
    say "Campbell: Snake, no use armas en ese piso."
    script "MGCodec.close"
    switch SW_NUKE_CALL, true
  }
  AP["hall_side"].each_with_index do |(x, y), i|
    ev[10 + i] = event(10 + i, "Llamada", x, y, [page(trigger: 1, through: true, list: call), page(switch: SW_NUKE_CALL, through: true)])
  end
  # los tres soldados NBC, con sus rondas (el 2F, alrededor de los fosos y alrededor del camion)
  ev[20] = guard(20, 4, 15, "Victor", 6, [:right] * 20 + [:up] * 9 + [:right] * 8 + look_after(:right) + [:left] * 8 + [:down] * 9 +
                 [:left] * 20 + look_after(:left))              # (la pasarela del ascensor y la de la puerta norte)
  ev[21] = guard(21, 4, 21, "Whiskey", 6, [:right] * 19 + [:down] * 11 + look_after(:down) + [:left] * 19 + [:up] * 11 + look_after(:up))
  ev[22] = guard(22, 28, 11, "Yankee", 6, [:right] * 6 + [:down] * 12 + look_after(:down) + [:left] * 6 + [:up] * 12 + look_after(:up))
  # objetos (docs/almacen_1f.md; sin municion: aqui no hay armas)
  ev[30] = item_ball(30, 4, 19, ":CHAFFGRENADE")                 # a la izquierda, como en MGS1 (en el rincon del recoveco)
  # dos taquillas contra la pared, entre la escalera y el primer pilar (en MGS1, de lado; el autor): lo que Snake ve la primera vez
  ev[34] = locker_event(34, 6, 19, ["Un mono antirradiación colgado y un contador Geiger encendido. Alguien se lo dejó pitando."])
  ev[35] = locker_event(35, 7, 19, ["Raciones a medio comer y una foto de un Snorlax durmiendo encima de una cabeza nuclear.", "...Mejor no preguntar.",
                                    "Al fondo hay algo más..."], item: "ANTIDOTE")
  ev[31] = item_ball(31, 22, 34, ":GREATBALL")                   # abajo, donde estaba la granada (en un hueco entre cajas)
  ev[32] = item_ball(32, 29, 31, ":SUPERPOTION")                 # en el mirador del pasillo (la Racion)
  ev[33] = item_ball(33, 10, 34, ":ANTIDOTE")                    # en un hueco entre las cajas del muro sur (por el gas)
  # camaras de vigilancia (MGS1): una en la pasarela de arriba, en su esquina de arriba a la izquierda (antes de bajar), y
  # otra en el muro este, al pie de su escalera (antes de las cajas), mirando al oeste
  ev[50] = camera(50, 24, 4, 6, upper: true)
  ev[51] = camera(51, 37, 16, 5, side: "oeste")                  # (alcance 5: no llega a la trasera del camion)
  look = cmds { script "MGBinoculars.use(nil, from: [#{AP['truck_door'][0]}, #{AP['truck_door'][1] - 2}])" }   # la ventana del mirador
  AP["window"].each_with_index { |(wx, wy), i| ev[43 + i] = event(43 + i, "Ventana", wx, wy, [page(list: look)]) }   #   (las dos casillas
  # de la pasarela): con los prismaticos, el almacen desde el camion, sin verse a si mismo (objetos.rb)
  tx, ty = AP["truck_door"]                                      # el camion: se sube por su rampa (al chocar con ella, como en el helipuerto)
  ev[42] = event(42, "Camion", tx, ty, [page(dir: 8, trigger: 1, list: cmds { script "MGTruck.board(#{ALMACEN})"; door_enter TRUCK, 4, 9, 8 })])   # (camiones.rb)
  # ascensor (a B1 y B2; los sotanos aun no existen: el panel lo dice), el de siempre (hangar_events.rb: lift_events); la cabina,
  # detras del muro de la pasarela del ascensor (ascensor.rb: CABINS => x0, y0 = 8, 9)
  lx0, lx1 = AP["lift"]; ly = AP["lift_y"]
  lift_events(ev, [40, 41, 60, 61], lx0 - 2, ly - 4, [lx1 + 1, ly])
  # los Pokemon que viven en el almacen (el autor; living_pokemon y notice, evlib.rb), fuera de las rondas de Victor, Whiskey y Yankee
  # y de sus escondites (huecos entre cabezas nucleares, taquillas, columnas de la pasarela)
  ev[70] = living_pokemon(70, "KOFFING", 18, 30, "Koffing flota sobre la rejilla de ventilación. Dice que el aire está limpio... para él.",
                          route: [[:wait, 50], :left, :left, [:wait, 50], :right, :right])   # (de una rejilla a otra)
  ev[71] = living_pokemon(71, "GOLETT", 8, 27, "Golett vigila las cabezas nucleares. No pestañea nunca.",
                          route: [[:wait, 70], :turn_left, [:wait, 50], :turn_right, [:wait, 50], :turn_down])   # (de guardia, se gira)
  ev[72] = living_pokemon(72, "TRUBBISH", 14, 26, "Trubbish rebusca encima del contenedor. No hay nada que le dé asco.", offset: [0, -60],   # (sobre la
                          route: [[:wait, 50], :turn_left, [:wait, 40], :turn_right, [:wait, 40], :turn_down])                                  #   tapa, el autor)
  ev[73] = living_pokemon(73, "GURDURR", 33, 19, "Gurdurr baja cajas del camión con su viga al hombro.", dir: 4,
                          route: [[:wait, 60], :down, :down, [:wait, 40], :up, :up, :turn_left])   # (de la trasera del camion y vuelta)
  ev[74] = notice(74, 6, 26, "Cabeza nuclear desactivada. Un cartel: «Prohibidos los ataques de tipo Fuego y Eléctrico en esta sala».")
  ev[75] = notice(75, 15, 26, "Contenedor de residuos. Pone «Tóxico». Ni los Grimer se acercan.")
  ev
end

