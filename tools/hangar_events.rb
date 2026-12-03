# Eventos del Hangar de tanques 1F (mapa 78) con sus almacenes en el mismo mapa (arriba, detras de las puertas del muro
# norte: oeste puerta 1, este puerta 2), segun el plano work/capturas/hangar_plano_v2.png y MGS1. Las casillas salen de
# work/blocks/hangar_full_points.json (tools/blocks/hangar_full.py: el hangar baja OY filas). El 2F son puentes de
# Essentials: los enciende/apaga puentes.rb; los almacenes cuentan como 2F.
require_relative "evlib"
require_relative "dock_events"            # guard(), look_after(), ration()
require "json"
HP = JSON.parse(File.read("work/blocks/hangar_full_points.json"))
CARGA, SW_CARGA = 90, 132                                        # la puerta de carga (camara estanca al Canon) / Meryl la ha abierto
SW_CARGA_GATE = 136                                              # su compuerta del Canon, abierta con la tarjeta de nivel 2 (y sus rayos
#                                                                  infrarrojos, apagados: MGBeams::MAPS off)
CP = JSON.parse(File.read("work/blocks/carga_points.json"))      # (tools/blocks/carga_blocks.py)
OY = HP["OY"]                                                    # (lo escrito a mano del hangar va + OY)
RW, RE = HP["rooms"]["w"], HP["rooms"]["e"]                      # esquina de cada almacen en el mapa
DPH = JSON.parse(File.read("work/blocks/ducts_points.json"))
HANGAR = 78
UP_DUCT = [82, DPH["up"]["hole"][0] + 1, DPH["up"]["hole"][1], 6]   # la escalerilla sube al conducto de arriba: a la derecha de la trampilla
LOW_DUCT = [83, DPH["low"]["exit"][0] + 1, DPH["low"]["exit"][1], 6]   # la boca del muro este vuelve al conducto de abajo


# MT y objetos especiales en una cajita verde (tools/chest_small.py: la caja pequena de municion de las salas), que se abre como los
# maletines (chest_open_cmds); dentro, la Poke Ball dorada de las MT o una normal; despues, abierta y vacia. Solo en los almacenes (fuera,
# las MT siguen en la Poke Ball dorada: item_ball), en el sitio de una de las cajitas de adorno si la habia. Como item_ball, con su A de cogido
def small_chest(id, x, y, item, qty = 1, switch: nil, after: nil)
  g = item.start_with?(":TM") ? "chest_small_tm" : "chest_small_item"
  shut = page(graphic: g, dir: 2, switch: switch, list: chest_open_cmds("$game_map.map_id", id, "#{item}, #{qty}", after))
  event(id, "Caja", x, y, (switch ? [page(through: true)] : []) + [shut, page(graphic: "chest_small_empty", dir: 8, dir_fix: true, self_sw: "A")])
end

# Canon (minas.rb): Voltorb enterrados y, entre ellos, objetos camuflados. Los dos parecen un objeto en el suelo (como los
# Voltorb que se hacen pasar por Poke Ball en Pokemon), medio enterrado en la nieve (Object ball buried, tools/ball_buried.py),
# se pasa por encima y solo se ven con las gafas termicas
# cone: las casillas que vigila, como una Claymore (las del Pasillo subterraneo: minas.rb), en un comentario "cono:x,y x,y..."
def buried_voltorb(id, x, y, species = "Voltorb", cone: nil)
  event(id, species, x, y, [page(graphic: "Object ball buried", through: true, list: cmds { comment "cono:" + cone.map { |c| c.join(",") }.join(" ") if cone }),
                            page(self_sw: "A")])
end

# Puerta del mismo mapa (hueco del alto de Snake, B1 y B2): la hoja (evento de abajo) y, con block_gap, dos casillas
# transparentes que cierran el resto del hueco (las celdas: no se entra en el hueco desde dentro); las tres abren igual.
# Sin block_gap, desde el otro lado del muro (pasando por detras de su cara) se llega hasta la misma hoja.
# Abierta (interruptor), el hueco queda libre.
def leaf_door(ev, first_id, x, yb, graphic, sw, name, use, block_gap: true, on_top: false, closes: true, needs: nil)   # (on_top: la hoja abierta, por encima de
  pages = [page(graphic: graphic, dir: 2, list: use, switch: needs),                                           #   todo, p. ej. si al abrir queda sobre el muro; closes: se
           page(graphic: graphic, dir: 8, switch: sw, through: true, on_top: on_top, list: cmds { comment "se cierra" if closes })]   #   cierra sola al pasar,
  pages.unshift(page(graphic: graphic, dir: 2)) if needs                                                       #   MGDoorClose, escenas.rb; needs: hasta ese
  ev[first_id] = event(first_id, name, x, yb, pages)                                                           #   interruptor, cerrada y sin nada que hacer)
  return if !block_gap
  (1..(block_gap == true ? 2 : block_gap)).each do |k|                                     # (block_gap: true = 2 casillas; un numero, esas)
    ev[first_id + k] = event(first_id + k, name, x, yb - k, [page(graphic: "door_block", dir: 2, list: use), page(switch: sw, through: true)])
  end
end

# la misma, con tarjeta (como en MGS1): sin la del nivel pedido, suena el zumbido de la puerta y no se abre. Se abre
# desde la puerta o desde su lector de tarjetas (a su derecha, en el muro: evento reader_id)
def card_door(ev, first_id, x, yb, level, sw, reader_id, graphic: "door_b1", gap: false, on_top: false, closes: true)
  use = cmds {
    if_else("pbMGKeycardLevel >= #{level}",
      proc { se "Door enter"; move(first_id, OPEN_LEAF); switch sw, true },
      proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel #{level}." })
  }
  leaf_door(ev, first_id, x, yb, graphic, sw, "Puerta", use, block_gap: gap, on_top: on_top, closes: closes)
  ev[reader_id] = event(reader_id, "Puerta", x + 1, yb, [page(list: use), page(switch: sw)]) if reader_id   # (abierta: el lector ya no hace nada)
end

# puerta corredera de los almacenes (hoja de una sola pieza que se mete en el muro hacia la derecha: door_slide)
# con tarjeta (como en MGS1): sin la del nivel pedido, suena el zumbido de la puerta y no se abre
def slide_door(id, x, y, dest, card: 1)                                  # (con A se abre; se entra andando hacia ella; solo desde la pasarela,
  open = cmds { if_script("$PokemonGlobal.bridge > 0") {                  #   no desde el suelo de debajo)
    if_else("pbMGKeycardLevel >= #{card}", proc { door_open(id) }, proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel #{card}." })
  } }
  event(id, "Puerta", x, y, door_pages("door_slide", open, cmds { if_script("$PokemonGlobal.bridge > 0") { door_pass(id, dest) } }))
end

# Ascensor con la cabina dentro del mapa (MGElevator, ascensor.rb; CABINS alli con los mismos x0, y0): las dos hojas
# (door_lift en la casilla derecha de la puerta), el boton del panel de fuera, que lo llama, y el panel de plantas de
# dentro (se pulsa A en la casilla de suelo de debajo: en el B1 la pared del fondo cae fuera del mapa)
def lift_events(ev, ids, x0, y0, button, door: "door_lift")    # (door: sus hojas; las de reja de la Torre B, door_lift_malla)
  dl, dr, bt, pn = ids
  call = cmds { script "MGElevator.call" }                      # (desde la puerta, cerrada, o desde el boton: llega y se abre)
  [[dl, x0 + 2, "door_block"], [dr, x0 + 3, door]].each { |id, x, g| ev[id] = event(id, "Puerta del ascensor", x, y0 + 4, [page(graphic: g, dir: 2, list: call)]) }   # (door_block:
  ev[bt] = event(bt, "Boton del ascensor", *button, [page(list: call)])                                                     #   transparente; sin grafico no bloquearia)
  ev[pn] = event(pn, "Panel del ascensor", x0 + 4, y0 + 1, [page(through: true, list: cmds { script "MGElevator.panel" })])
end

def hangar_events
  ev = {}
  # puerta 1 (almacen oeste): de nivel 1. La 2 (almacen este, el de las gafas termicas) esta abierta la primera vez (MGS1);
  # cuando falta el tanque (Baker ha muerto) se cierra con nivel 4: si no se cogieron las gafas, hasta mucho mas tarde nada
  ev[1] = store_door(1, HP["door1"][0], 1)
  ev[52] = store_door(52, HP["door2"][0], 4, closed_on: 131)
  # escalerilla de mano: sube al conducto de arriba (Snake se tumba al entrar)
  HP["ladder"].each_with_index do |(x, y), i|
    ev[3 + i] = event(3 + i, "Escalerilla", x, y, [page(list: cmds {
      script "MGLadder.climb"                                      # sube de espaldas hasta perderse arriba
      transfer(*UP_DUCT)
    })])
  end
  # ascensor: las dos hojas (evento de la casilla derecha, door_lift) se abren cada una hacia su lado; menu de plantas
  lift_events(ev, [5, 6, 19, 20], 12, 11, [16, 15])                          # cabina detras del muro norte (entre los almacenes)
  HP["canyon"].zip([7, 8, 54, 55], CP["exit"]).each do |(x, y), id, (cx, cy)|   # (abierta por Meryl: a la puerta de carga, la camara
    ev[id] = event(id, "Puerta al Cañón", x, y, [page(list: cmds { say "Es la compuerta que da al Cañón. Está cerrada." }),   # estanca,
                                                 page(switch: SW_CARGA, trigger: 1, list: cmds { script "MGGate.open"; door_exit CARGA, cx, cy - 1, 8 })])   # en la
  end                                                                                                   # misma columna; se entra andando)
  # Meryl llama cuando, despues de hablar con ella, no queda ningun guardia del Hangar en pie (MGS1, cap. 7: le dijo que con
  # guardias cerca no podia llegar al panel): ha abierto la puerta de carga
  # (el evento paralelo solo comprueba; la llamada va en una pagina automatica: el codec, al esperar, actualiza el mapa y
  # volveria a ejecutar el evento paralelo dentro de si mismo)
  ev[51] = event(51, "Meryl", 0, 0, [page(trigger: 4, switch: 131, list: cmds {
    if_script("$PokemonGlobal.mg_meryl_call && !$game_switches[#{SW_CARGA}] && MGGuard.all_down?") { self_switch "A", true }   # (en cuanto no
  }), page(trigger: 3, self_sw: "A", list: cmds {                                                                                  #   queda ningun guardia en pie)
      wait 20
      script 'MGCodec.call(:meryl, "140.15")'
      say "Meryl: Snake, le he abierto la puerta de carga."
      say "Snake: Gracias, ¿dónde está usted?"
      say "Meryl: Donde-pue-do-ver-le."
      say "Snake: No se mueva demasiado."
      script "MGCodec.face(:meryl_mask)"                                 # (se ha vuelto a poner el pasamontanas del uniforme)
      say "Meryl: Tranquilo, voy disfrazada con este uniforme enemigo."
      say "Snake: No lo estará mucho si sigue con esos andares."
      say "Meryl: ¿Qué me está diciendo?"
      say "Snake: Eh, no... nada."
      say "Meryl: La puerta de carga es como una cámara estanca. Está equipada con sensores infrarrojos. Cuidado. Si detecta a un intruso, expulsa gas."
      say "Snake: Gas..."
      say "Meryl: ¡Bien, nos veremos en el almacén de cabezas nucleares!"
      say "Snake: ¡Espere! ¡Antes dijo que iba a ser una buena chica!"
      say "Meryl: Cambié de opinión."
      say "Snake: No se descuide, o las cosas podrían ponerse muy feas."
      say "Meryl: Lo siento, pero solo así descubriré si estoy hecha para ser un verdadero soldado o no. Tengo que ponerme a prueba."
      say "Snake: Esos tipos son profesionales. Va a conseguir que la maten."
      say "Meryl: ¡... Nos veremos!"
      script "MGCodec.close"
      script "MGCam.look(#{HP['canyon'][1][0]}, #{HP['canyon'][0][1] + 2}, 0.8)"    # la compuerta se abre (la persiana sube)
      script "MGGate.open"; wait 20
      script "MGCam.back(0.8)"
      switch SW_CARGA, true
      self_switch "B", true
  }), page(self_sw: "B")])
  # boca del conducto de abajo en el muro este, abajo: vuelve al conducto
  x, y = HP["duct_exit_wall"]
  ev[9] = event(9, "Conducto", x, y, [page(list: cmds { if_script("MGAction.duct_enter?") { transfer(*LOW_DUCT) } })])
  # camaras (como las del Helipuerto)
  HP["cameras"].each_with_index { |(cx, cy), i| ev[10 + i] = camera(10 + i, cx, cy, 7, upper: :both) }   # (sobre las escaleras: desde lo alto, los dos pisos)
  # objetos (MGS1): racion y chaff en la pasarela norte, Poke Balls (la municion) junto al ascensor
  # objetos como en MGS1: el chaff en la pasarela norte y la municion (Poke Balls) abajo, junto a la escalera oeste
  # (la racion de esta zona es la del conducto de arriba)
  ev[13] = item_ball(13, 23, 5 + OY, ":CHAFFGRENADE", 2)
  ev[14] = item_ball(14, 6, 8 + OY, ":POKEBALL", 3)
  # nada mas llegar al Hangar (por la escalerilla o por el conducto de abajo), una sola vez: llamada del Coronel (MGS1)
  ev[18] = event(18, "Llamada del Coronel", 0, 0, [
    page(trigger: 3, list: cmds {
      script "MGCodec.call(:campbell, \"140.85\")"
      say "Campbell: Use el ascensor para ir de un piso a otro. Debería haber uno por aquí, en algún lugar. Encuéntrelo."
      script "MGCodec.close"
      self_switch "A", true
    }),
    page(self_sw: "A")])
  # guardias Genoma, como en MGS1: uno arriba y dos abajo. Kilo baja la pasarela oeste y sigue por la sur hasta el final
  # (una L, ida y vuelta). Lima y Mike dan vueltas en rectangulo a cada lado (columnas 13 y 15, con una casilla entre
  # medias) y van acompasados: salen juntos de delante del ascensor, se cruzan cara a cara abajo en (13,20)/(15,20)
  # (Lima espera 16 pasos, 8 s, lo que le saca Mike por el rodeo de la compuerta del Canon) y vuelven a juntarse arriba.
  # Llevan un Pokemon cada uno: si uno te alcanza con el otro cerca y tienes 2+ Pokemon, combate doble (combate_doble.rb).
  ev[15] = guard(15, 3, 6 + OY, "Kilo", 2, [:down] * 16 + [:right] * 29 + look_after(:right) + [:left] * 29 + [:up] * 16 + look_after(:up))
  ev[16] = guard(16, 13, 7 + OY, "Lima", 4, [:left] * 6 + [:down] * 13 + [[:wait, 160]] + [:right] * 6 + look_after(:right) +
                                       [:up] * 13 + look_after(:up))
  ev[17] = guard(17, 15, 7 + OY, "Mike", 6, [:right] * 6 + [:down] * 3 + [:right] * 8 + [:down] * 10 + [:left] * 14 + look_after(:left) +
                                       [:up] * 13 + look_after(:up))
  store_events(ev)
  # los Pokemon que viven en el Hangar (el autor; living_pokemon y notice, evlib.rb), fuera de las rondas de Kilo, Lima y Mike
  wx, wy = RW
  ev[60] = living_pokemon(60, "GRIMER", 12, 18 + OY, "Grimer lame el aceite que gotea del tanque. Le encanta.", dir: 8,
                          route: [[:wait, 120], :turn_left, [:wait, 50], :turn_up, [:wait, 160], :turn_right, [:wait, 50], :turn_up])   # (lame, mira y sigue)
  ev[61] = living_pokemon(61, "TIMBURR", 18, 14 + OY, "Timburr carga con una viga de acero. Dice que es para el tanque, pero no la suelta.", dir: 4,
                          route: [[:wait, 40], :right, :right, [:wait, 40], :left, :left, :turn_left])   # (la pasea a lo largo de las cajas)
  ev[62] = living_pokemon(62, "KLINK", 28, 15 + OY, "Klink da vueltas junto al motor del tanque. Clic, clac.", dir: 4,
                          route: [[:wait, 60], :turn_up, [:wait, 6], :turn_right, [:wait, 6], :turn_down, [:wait, 6], :turn_left, [:wait, 6], :turn_up, [:wait, 6], :turn_right, [:wait, 6], :turn_down, [:wait, 6], :turn_left])   # (sobre si mismo)
  ev[63] = living_pokemon(63, "JOLTIK", 10, 5 + OY, "Joltik chupa corriente de los cables del panel. Las luces parpadean.", wall: true,   # (anda por
                          route: [[:wait, 40], :up, [:wait, 20], :up, [:wait, 60], :down, [:wait, 20], :down])   #   la pared, de arriba abajo: el autor)
  ev[64] = living_pokemon(64, "RATTATA", wx + 3, wy + 5, "Rattata roe la esquina de una caja. Se para, te mira... y sigue.", dir: 4,
                          route: [[:wait, 80], :turn_down, [:wait, 30], :turn_left])   # (se gira a mirar)
  ev[66] = notice(66, 10, 17 + OY, "Carro de combate M1. Gotea aceite por debajo... y a algún Pokémon le encanta.")
  ev[67] = notice(67, 16, 15 + OY, "Munición y Poké Balls de repuesto. Pone «Frágil» en todas las caras.")
  ev[68] = notice(68, 29, 4 + OY, "Panel de los carros. Una nota: «Si el motor hace clic-clac, no es una avería: es un Klink».")
  ev[69] = notice(69, wx + 1, wy + 5, "Cajas de madera. Alguien ha roído una esquina.")
  ev
end

# puerta de un almacen del Hangar: hoja corredera de los sotanos (door_b1); con la tarjeta del nivel pedido se mete en el
# muro y queda abierta. closed_on: interruptor desde el que esta cerrada (antes, solo el hueco: se cruza andando)
def store_door(id, (x, y), level, closed_on: nil)
  shut = page(graphic: "door_b1", dir: 2, switch: closed_on, list: cmds {
    if_else("pbMGKeycardLevel >= #{level}",
      proc { se "Door enter"; move(0, OPEN_LEAF); self_switch "A", true },
      proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel #{level}." })
  })
  pages = [shut, page(graphic: "door_b1", dir: 8, self_sw: "A", through: true)]
  pages.unshift(page) if closed_on
  event(id, "Puerta", x, y, pages)
end



# Almacenes (en el mismo mapa, arriba, detras de sus puertas): caja-cofre del oeste (Caja A) y las chaff y, en el este, el
# cofre de las gafas termicas y la camara (si te ve, los guardias del hangar suben y entran a buscarte).
def store_events(ev)
  wx, wy = RW; ex, ey = RE
  ev[32] = chest(32, wx + 6, wy + 6, HANGAR, ":CARDBOARDBOXA"); ev[33] = chest_side(33, wx + 5, wy + 6, HANGAR, 32)   # (centrado en la sala)
  ev[34] = item_ball(34, wx + 4, wy + 2, ":CHAFFGRENADE", 2)                       # (consumible: en Poke Ball; al fondo, entre la madera y el acero)
  ev[38] = chest(38, ex + 7, ey + 2, HANGAR, ":THERMALGOGGLES", "chest_goggles"); ev[39] = chest_side(39, ex + 6, ey + 2, HANGAR, 38)   # entre las estanterias   # MGS1: SOCOM / gafas
  ev[40] = camera(40, ex + 6, ey + 1, 7)
end
