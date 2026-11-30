# Las grietas de las guaridas de los legendarios (posjuego, la isla Akun: el autor; su dibujo, tools/grieta.py): una en cada piso, donde
# estaban sus pasadizos (docs/isla_mewtwo.md), contra la pared o la roca, con los pies en la casilla de delante y la raja subiendo por la
# pared (offset: dx px a la derecha, para centrarla en un hueco de dos casillas, y dy, -18 por defecto; con dy positivo, el evento va en la
# pared y Snake la usa desde la casilla de debajo). Aparecen al acabar el juego (SW_CLEARED_GAME) y se cierran al capturar a su legendario
# (su A: MGGuarida, guarida.rb). Las anade build_blocks_map al montar cada mapa (with_grietas), desde el evento GRIETA_ID0. La de Celebi no
# es una grieta: es la puerta de las ruinas del bosque (tools/bosque.rb).
require_relative "evlib"
GRIETAS = {
  137 => [[61, 14, :LUGIA, 16, 14]],                                 # costa: en la cara del risco sobre la repisa, donde estaba la cueva marina (solo surfeando)
  138 => [[13, 10, :HOOH]],                                          # bosque: en el risco del claro de arriba a la izquierda (solo surfeando)
  139 => [[63, 26, :MOLTRES]],                                       # tuneles de lava: al fondo de la galeria del vapor, donde estaba la camara profunda
  140 => [[57, 20, :ARTICUNO, 16]],                                  # laderas altas: en el risco de la gruta de hielo, entre sus cristales
  141 => [[50, 12, :ZAPDOS]]                                         # crater: en la cara del borde del noreste, donde estaba la raja al corazon del volcan
}
GRIETA_ID0, SW_CLEARED_GAME = 280, 264

def with_grietas(map_id, events)
  (GRIETAS[map_id] || []).each_with_index do |(x, y, sp, dx, dy), i|
    id = GRIETA_ID0 + i
    raise "Grieta: el evento #{id} ya existe en el mapa #{map_id}" if events[id]
    events[id] = event(id, "Grieta offset(#{dx || 0},#{dy || -18})", x, y, [page, page(graphic: "grieta", step_anime: true, through: false, switch: SW_CLEARED_GAME,
                                                                     list: cmds { script "MGGuarida.enter(:#{sp}, #{id})" }), page(self_sw: "A")])
  end
  events
end
