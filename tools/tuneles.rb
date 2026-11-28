# Los tuneles de lava de la isla Akun (posjuego, isla de Mewtwo, piso 3 de 5: docs/isla_mewtwo.md), mapa 139, tileset 82, hechos con bloques
# (PYTHONPATH=tools/pilfix python3 tools/blocks/tuneles_blocks.py; boceto work/planos/tuneles_plano.py). Musica, salvajes (fuego, roca y tierra)
# y fondo de combate, del autor; su ficha y sus salvajes, en tools/pbs.rb. Por abajo, la boca del acantilado del bosque (tools/bosque.rb).
# Por hacer (docs/isla_mewtwo.md): la salida de arriba a las laderas (piso 4: su boca, north), la camara profunda (el pasadizo, deep), los
# soldados de la unidad del Presidente (soldiers).
# Uso: ruby tools/tuneles.rb
require_relative "blocks/blocks_map"
require_relative "hangar_events"                                    # item_ball

TUNELES = 139
TUNELES_PTS = JSON.parse(File.read("work/blocks/tuneles_points.json"))

def tuneles_events
  ev = {}
  { 1 => ":HEATROCK", 2 => ":FIRESTONE", 3 => ":MAGMARIZER" }.each_with_index do |(id, item), i|   # (arriba a la derecha, en el ala oeste
    ev[id] = item_ball(id, *TUNELES_PTS["items"][i], item)                                         #  y junto al lago)
  end
  mouth = JSON.parse(File.read("work/blocks/bosque_points.json"))["tunnel"]
  TUNELES_PTS["south"].each_with_index do |(x, y), i|                 # (la boca de abajo: sale al bosque, delante de la boca del acantilado)
    ev[4 + i] = event(4 + i, "Al bosque", x, y, [page(trigger: 1, list: cmds { transfer 138, mouth[i][0], mouth[i][1] + 1, 2 })])
  end
  ev
end

build_blocks_map(json: "work/blocks/tuneles_blocks.json", tileset_id: 82, map_id: TUNELES, name: "Akun Island Lava Tunnels", bgm: "Cave",
                 events: tuneles_events)
