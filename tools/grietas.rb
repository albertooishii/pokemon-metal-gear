# Las grietas de las guaridas de los legendarios (posjuego, la isla Akun: el autor; su dibujo, tools/grieta.py): una en cada piso, donde
# estaban sus pasadizos (docs/isla_mewtwo.md), contra la pared o la roca, con los pies en la casilla de delante y la raja subiendo por la
# pared (offset: dx px a la derecha, para centrarla en un hueco de dos casillas, y dy, -18 por defecto; con dy positivo, el evento va en la
# pared y Snake la usa desde la casilla de debajo). Aparecen al dejar su ofrenda en la piedra de al lado (OFRENDAS) y se cierran al capturar a su legendario
# (su A: MGGuarida, guarida.rb). Las anade build_blocks_map al montar cada mapa (with_grietas), desde el evento GRIETA_ID0. En el bosque no
# hay grieta: a Ho-Oh se entra por la puerta de las ruinas y a Celebi, por su santuario (tools/bosque.rb).
require_relative "evlib"
GRIETAS = {
  137 => [[61, 14, :LUGIA, 0, 14]],                                  # costa: en la cara del risco sobre la repisa, donde estaba la cueva marina (solo surfeando)
  139 => [[63, 26, :MOLTRES]],                                           # tuneles de lava: al fondo de la galeria del vapor, donde estaba la camara profunda
  140 => [[57, 20, :ARTICUNO]],                                      # laderas altas: en el risco de la gruta de hielo, entre sus cristales
  141 => [[50, 12, :ZAPDOS]]                                             # crater: en la cara del borde del noreste, donde estaba la raja al corazon del volcan
}
# la piedra de las ofrendas (tools/piedra_ofrenda.py) junto a cada portal: [x, y, :LEGENDARIO, [eventos que abre]]; sin su ofrenda, no hay
# portal (el autor: se consiguen en la torre VR); dejada, la piedra brilla y se abre (su B: MGGuarida.offer). Todas igual (el autor): la
# grieta, centrada en su casilla, y la piedra, dos casillas a su derecha; Snake se pone debajo de cada una; en las ruinas, fuera, abajo
OFRENDAS = {
  137 => [[63, 15, :LUGIA, [280]]],                                  # costa: en la punta derecha de la repisa (de 4)
  138 => [[19, 15, :HOOH, [290, 291]]],                              # bosque: fuera de las ruinas, contra el pie de su muro, a la derecha de la escalinata (tools/bosque.rb)
  139 => [[65, 26, :MOLTRES, [280]]],                                # tuneles
  140 => [[59, 20, :ARTICUNO, [280]]],                               # laderas
  141 => [[52, 12, :ZAPDOS, [280]]]                                  # crater
}
GRIETA_ID0, OFRENDA_ID, SW_CLEARED_GAME = 280, 295, 264
OFFERING_ITEM = { LUGIA: :SILVERWING, HOOH: :RAINBOWWING, ARTICUNO: :ICEFEATHER, ZAPDOS: :THUNDERFEATHER, MOLTRES: :FLAMEFEATHER }   # (guarida.rb)

def with_grietas(map_id, events)
  (GRIETAS[map_id] || []).each_with_index do |(x, y, sp, dx, dy), i|
    id = GRIETA_ID0 + i
    raise "Grieta: el evento #{id} ya existe en el mapa #{map_id}" if events[id]
    events[id] = event(id, "Grieta offset(#{dx || 0},#{dy || -18})", x, y, [page, page(graphic: "grieta", step_anime: true, through: false, switch: SW_CLEARED_GAME,
                                                                     self_sw: "B", list: cmds { script "MGGuarida.enter(:#{sp}, #{id})" }), page(self_sw: "A")])
  end
  (OFRENDAS[map_id] || []).each do |x, y, sp, opens|                 # (la piedra; con su ofrenda, brillando del color de ella)
    raise "Ofrenda: el evento #{OFRENDA_ID} ya existe en el mapa #{map_id}" if events[OFRENDA_ID]
    events[OFRENDA_ID] = event(OFRENDA_ID, "Ofrenda", x, y, [page(graphic: "piedra_ofrenda", through: false, list: cmds { script "MGGuarida.offer(:#{sp}, #{OFRENDA_ID}, #{opens})" }),
                                                             page(graphic: "piedra_ofrenda_#{OFFERING_ITEM[sp]}", step_anime: true, through: false, self_sw: "B")])
  end
  events
end
