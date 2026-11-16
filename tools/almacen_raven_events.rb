# Eventos del almacen frigorifico de Vulcan Raven (mapa 122; MGS1, cap. 21), de tools/blocks/almacen_raven_blocks.py:
#   - Abajo, la puerta 6 desde dentro (su hueco): se sale pulsando abajo, al piso 3 del montacargas (su corredera, abierta, se cierra tras el).
#   - Arriba, la puerta 7 (la corredera helada, MGGate): de nivel 7, la tarjeta que da Raven al morir; cerrada hasta que exista lo de detras.
#   - Los objetos del original (municion -> Ultra Ball, raciones -> Hiperpocion). Los C4, la llegada de Raven, su minijuego y su combate,
#     por hacer (boceto: work/planos/almacen_raven_plano.py).
require_relative "montacargas_events"
RP = JSON.parse(File.read("work/blocks/almacen_raven_points.json"))
RAVEN_TO_MONTA = RP["door6"].map(&:first).zip(MP["p3"]["door"].map(&:first)).to_h   # (cada columna de la puerta 6 con la del piso 3)

def almacen_raven_events
  ev = {}
  RP["door6"].each_with_index do |(x, y), i|                     # la puerta 6: al piso 3, por la misma columna, delante de su corredera
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds {
      script "MGGate.arrive(#{MONTA3})"; door_exit MONTA3, RAVEN_TO_MONTA[x], MP["p3"]["door"][0][1] + 1, 2 })])
  end
  closed = cmds { se "MGS doorbuzz"; say "La compuerta está cerrada. Hace falta una tarjeta de nivel 7." }
  (RP["door7"] + [[RP["door7"][-1][0] + 1, RP["door7"][0][1]]]).each_with_index do |(x, y), i|   # la puerta 7 y su lector
    ev[5 + i] = event(5 + i, "Puerta", x, y, [page(list: closed)])
  end
  [[10, 9, 5, ":ULTRABALL", 2], [11, 3, 13, ":ULTRABALL", 2], [12, 44, 13, ":ULTRABALL", 2],   # (MGS1: municion y raciones, donde
   [13, 3, 29, ":ULTRABALL", 2], [14, 44, 29, ":ULTRABALL", 2],                               #   estan alli)
   [15, 44, 5, ":HYPERPOTION", 1], [16, 39, 21, ":HYPERPOTION", 1]].each { |id, x, y, item, n| ev[id] = item_ball(id, x, y, item, n) }
  ev
end
