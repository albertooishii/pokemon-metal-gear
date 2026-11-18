# Eventos del laboratorio secreto (mapa 123; zona nuestra, tras la puerta de nivel 7 de la Cueva). Plano: work/planos/lab_secreto_plano.py;
# bloques: tools/blocks/lab_secreto_blocks.py. De momento, el escenario: la salida a la Cueva y las puertas (la blindada y la de las
# megapiedras, cerradas).
require_relative "evlib"
require "json"
LAB_SECRETO = 123
LSP = JSON.parse(File.read("work/blocks/lab_secreto_points.json"))
CUEVA_ID = 98
CVP_LAB = JSON.parse(File.read("work/blocks/cueva_points.json"))["lab_door"]   # (la puerta de nivel 7 de la Cueva: se vuelve delante de ella)

def lab_secreto_events
  ev = {}
  lx, ly = CVP_LAB
  LSP["exit"].each_with_index do |(x, y), i|                         # la salida, por abajo: a la Cueva, delante de la puerta de nivel 7
    ev[1 + i] = event(1 + i, "Salida", x, y, [page(trigger: 1, list: cmds { door_exit CUEVA_ID, lx, ly + 1, 2 })])
  end
  { "cont" => [3, "La puerta blindada no se abre."], "mega" => [5, "La puerta está cerrada."] }.each do |k, (id, msg)|
    x, yb = LSP["doors"][k]
    shut = cmds { se "MGS doorbuzz"; say msg }
    %w[door_b1_l door_b1_r].each_with_index { |g, i| ev[id + i] = event(id + i, "Puerta", x + i, yb, [page(graphic: g, dir: 2, list: shut)]) }
  end
  ev
end
