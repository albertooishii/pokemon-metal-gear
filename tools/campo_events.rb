# Eventos del campo nevado (mapa 110; MGS1, cap. 20). Las casillas salen de work/blocks/campo_points.json (python3 tools/blocks/campo_blocks.py):
#   - Se llega del pasillo de la Torre B (su puerta de nivel 6) por la puerta de la torre, abajo, a su felpudo; se vuelve pulsando abajo
#     desde el.
#   - Las puertas de los edificios del norte (el alto horno y la entrada a la base, de nivel 6; el almacen, de nivel 7) y de las casetas,
#     cerradas por ahora (sus mapas aun no existen).
#   - Los objetos de MGS1 de fuera de las casetas (municion -> Super Ball, racion -> Hiperpocion, Diazepam -> Antiparalizador) y la MT14
#     Ventisca, enterrada en la nieve (docs/objetos.md).
require_relative "torreB_events"          # TORRE_B_PASILLO, TBPS, CAMPO, CPF, level, item_ball, buried_item

def campo_events
  ev = {}
  sx, sy = TBPS["snow"]                                            # la salida: delante de la puerta del pasillo, mirando abajo
  CPF["exit"].each_with_index { |(x, y), i| ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { door_exit TORRE_B_PASILLO, sx, sy + 1, 2 })]) }
  (CPF["doors"].values + CPF["huts"].values).each_with_index do |(x, y, lv), i|   # (con la tarjeta: aun no hace falta; sin ella, el zumbido)
    ev[5 + i] = event(5 + i, "Puerta", x, y, [page(graphic: "door_b1", dir: 2, list: level(lv, proc { say "Todavía no hace falta entrar." }))])
  end
  ev[20] = item_ball(20, 26, 36, ":GREATBALL", 2)                 # (MGS1: municion, abajo a la izquierda, junto al pino)
  ev[21] = item_ball(21, 57, 36, ":GREATBALL", 2)                 # (MGS1: municion y una racion, abajo a la derecha)
  ev[22] = item_ball(22, 56, 36, ":HYPERPOTION")
  ev[23] = item_ball(23, 12, 21, ":PARALYZEHEAL")                 # (MGS1: Diazepam, entre las casetas de la izquierda)
  ev[24] = buried_item(24, 45, 31, ":TM14")                       # la MT14 Ventisca, enterrada en la nieve (gafas termicas, detector)
  ev
end
