# Eventos de la Sala del Comandante (mapa 97; MGS1 cap. 12, docs/mantis.md). Las casillas salen de work/blocks/comandante_points.json
# (python3 tools/blocks/comandante_blocks.py): la salida al pasillo de la puerta 5 del B1, la puerta doble de madera de nivel 5, Meryl
# detras de Snake, la libreria que se aparta (tras vencer a Mantis), los objetos y la entrada de la Cueva (aun sin mapa).
require_relative "evlib"
require_relative "hangar_events"          # item_ball, OPEN_LEAF
require_relative "almacen_events"         # NUKE_B1, COMANDANTE
require_relative "almacen_b1_events"      # SW_B1O_MERYL_MET, AB1
require "json"
SW_CMD_DOOR = 171                                                # la puerta doble de madera, abierta
SW_MANTIS_DONE = 172                                             # Mantis, vencido: la libreria se ha apartado (y Meryl ya no le sigue: va delante, a la Cueva)
CMDP = JSON.parse(File.read("work/blocks/comandante_points.json"))
CMD_BOOK, CMD_BOOK_OPEN, CMD_BOOK_GAP = 20, 21, 22               # la libreria (en su sitio y apartada) y el hueco de su derecha

def comandante_events
  ev = {}
  b1x, b1y = AB1["doors"]["door5"]
  CMDP["exit"].each_with_index do |(x, y), i|                      # salida como en Pokemon: pulsando abajo desde el felpudo, a la puerta 5 del B1
    ev[1 + i] = event(1 + i, "Salida", x, y + 1, [page(trigger: 1, list: cmds { door_exit NUKE_B1, b1x + i, b1y + 1, 2 })])
  end
  # la puerta doble de madera (MGS1: dorada, de nivel 5): las dos hojas se abren a la vez, desde ellas o desde el lector de su derecha
  dx, dy, lv = CMDP["door5"]
  use = cmds {
    if_else("pbMGKeycardLevel >= #{lv}",
      proc { se "Door enter"; move_nowait(3, OPEN_LEAF); move(4, OPEN_LEAF); switch SW_CMD_DOOR, true },
      proc { se "MGS doorbuzz"; say "La puerta está cerrada. Hace falta una tarjeta de nivel #{lv}." })
  }
  leaf_door(ev, 3, dx, dy, "door_wood_l", SW_CMD_DOOR, "Puerta", use, block_gap: false)
  leaf_door(ev, 4, dx + 1, dy, "door_wood_r", SW_CMD_DOOR, "Puerta", use, block_gap: false)
  ev[5] = event(5, "Puerta", dx + 2, dy, [page(list: use), page(switch: SW_CMD_DOOR)])
  # Meryl, detras de Snake (acompanante.rb), desde el aseo del B1 hasta que vence a Mantis
  ev[6] = event(6, "Acompanante", CMDP["exit"][0][0], CMDP["exit"][0][1] - 1, [page, page(graphic: "meryl", switch: SW_B1O_MERYL_MET, through: true), page(switch: SW_MANTIS_DONE)])
  # la libreria que se aparta (charset libreria_mantis, de 3 de ancho: el evento en la casilla de la izquierda del hueco); el hueco de la
  # derecha, cerrado mientras esta en su sitio; apartada, otra igual dos casillas a la derecha (la escena de Mantis la desliza)
  bx, by = CMDP["bookcase"]
  ev[CMD_BOOK] = event(CMD_BOOK, "Libreria", bx, by, [page(graphic: "libreria_mantis", list: cmds { say "Una librería llena de libros." }), page(switch: SW_MANTIS_DONE)])
  ev[CMD_BOOK_GAP] = event(CMD_BOOK_GAP, "Libreria", bx + 1, by, [page(graphic: "door_block", list: cmds { say "Una librería llena de libros." }), page(switch: SW_MANTIS_DONE)])
  ev[CMD_BOOK_OPEN] = event(CMD_BOOK_OPEN, "Libreria", bx + 2, by, [page(through: true), page(graphic: "libreria_mantis", switch: SW_MANTIS_DONE, list: cmds { say "Una librería llena de libros." })])
  # la entrada de la Cueva, al fondo del pasillo oculto (mas adelante: la Cueva y Sniper Wolf)
  CMDP["cave"].each_with_index do |(x, y), i|
    ev[8 + i] = event(8 + i, "Cueva", x, y, [page(graphic: "door_block", list: cmds { say "(Continuará: la Cueva aún no está hecha.)" })])
  end
  # objetos (docs/objetos.md): las MT psiquicas, la Cuchara Torcida y la Piedra Alba por la sala; en el pasillo de la Cueva, como en MGS1,
  # la racion (Superpocion) y la municion (Poke Ball)
  items = { "RATION" => [":SUPERPOTION", 1], "AMMO1" => [":POKEBALL", 2], "AMMO2" => [":POKEBALL", 2] }
  CMDP["items"].each_with_index do |(k, (x, y)), i|
    it, q = items[k] || [":#{k}", 1]
    ev[30 + i] = item_ball(30 + i, x, y, it, q)
  end
  ev
end
