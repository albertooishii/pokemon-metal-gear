# Eventos del almacen de cabezas nucleares 1F (mapa 92, MGS1 cap. 8; docs/almacen_1f.md). Las casillas salen de
# work/blocks/almacen_points.json (python3 tools/blocks/almacen_blocks.py). Todo es sigilo: los tres soldados (unidad
# NBC, con mascara de gas) no te retan; si te alcanzan, vuelves a la entrada (almacen.rb), y en alerta, gas.
require_relative "evlib"
require_relative "canon_events"           # CANON, ALMACEN, AP, CANON_TO_ALMACEN, item_ball
SW_NUKE_CALL = 142                                               # ya ha sido la llamada de Campbell y Naomi (no usar armas)
NUKE_TRUCK = 93                                                  # el camion del pasillo derecho, por dentro (el del helipuerto, con otra carga)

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
  caught = ->(n) { cmds { script "MGNuke.caught(:GENOMESOLDIER, \"#{n}\")" } }   # (el nombre, para su placa: MGTags.name_of)
  ev[20] = guard(20, 4, 15, "Victor", 6, [:right] * 20 + [:up] * 9 + [:right] * 8 + look_after(:right) + [:left] * 8 + [:down] * 9 +
                 [:left] * 20 + look_after(:left), touch: caught.("Victor"))              # (la pasarela del ascensor y la de la puerta norte)
  ev[21] = guard(21, 4, 21, "Whiskey", 6, [:right] * 19 + [:down] * 11 + look_after(:down) + [:left] * 19 + [:up] * 11 + look_after(:up),
                 touch: caught.("Whiskey"))
  ev[22] = guard(22, 28, 11, "Yankee", 6, [:right] * 6 + [:down] * 12 + look_after(:down) + [:left] * 6 + [:up] * 12 + look_after(:up),
                 touch: caught.("Yankee"))
  # objetos (docs/almacen_1f.md; sin municion: aqui no hay armas)
  ev[30] = item_ball(30, 4, 19, ":CHAFFGRENADE")                 # a la izquierda, como en MGS1 (en el rincon del recoveco)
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
  ev[42] = event(42, "Camion", tx, ty, [page(dir: 8, trigger: 1, list: cmds { door_enter NUKE_TRUCK, 4, 9, 8 })])
  # ascensor (a B1 y B2), en el muro de detras de la pasarela del medio (provisional: los sotanos aun no existen)
  lx0, lx1 = AP["lift"]; ly = AP["lift_y"]
  use = cmds { if_script("MGAlert.lift_ok?(\"el ascensor\")") { say "Aún no se puede bajar a los sótanos." } }
  ev[40] = event(40, "Puerta del ascensor", lx0, ly, [page(graphic: "door_block", dir: 2, list: use)])
  ev[41] = event(41, "Puerta del ascensor", lx1, ly, [page(graphic: "door_lift", dir: 2, list: use)])
  ev
end

# el camion por dentro (mapa 93; tools/blocks/interiors.py): la municion de MGS1, aqui Poke Balls y Super Balls; se baja por la
# trasera, pulsando abajo desde la rampa (dos de ancho)
def nuke_truck_events
  tx, ty = AP["truck_door"]
  { 1 => item_ball(1, 4, 2, ":POKEBALL", 3), 2 => item_ball(2, 7, 5, ":GREATBALL", 2),
    3 => event(3, "Salida", 4, 10, [page(trigger: 1, list: cmds { door_exit ALMACEN, tx, ty + 1, 2 })]),
    4 => event(4, "Salida", 5, 10, [page(trigger: 1, list: cmds { door_exit ALMACEN, tx, ty + 1, 2 })]) }
end
