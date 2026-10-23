# Eventos de la Cueva (mapa 98; MGS1, cap. 13). De momento, solo las salidas: abajo, las escaleras al pasillo de la Sala del Comandante;
# arriba, la puerta 5 al pasillo subterraneo (aun por hacer). Plano: work/planos/cueva_plano.py; bloques: tools/blocks/cueva_blocks.py
require_relative "evlib"
require_relative "almacen_events"         # COMANDANTE
require "json"
CUEVA = 98
CVP = JSON.parse(File.read("work/blocks/cueva_points.json"))
CMD_CAVE = JSON.parse(File.read("work/blocks/comandante_points.json"))["cave"]   # (el final del pasillo oculto de la Sala del Comandante)

def cueva_events
  ev = {}
  CVP["south"].each_with_index do |(x, y), i|                      # bajando las escaleras (4 de ancho): al pasillo oculto (2), delante de su final
    cx, cy = CMD_CAVE[(i - 1).clamp(0, CMD_CAVE.size - 1)]
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { door_exit COMANDANTE, cx, cy + 1, 2 })])
  end
  CVP["north"].each_with_index do |(x, y), i|
    n = CVP["south"].size + 1 + i
    ev[n] = event(n, "Puerta", x, y, [page(graphic: "door_block", list: cmds { say "(Continuará: el pasillo subterráneo aún no está hecho.)" })])
  end
  ev
end
