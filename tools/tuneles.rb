# Los tuneles de lava de la isla Akun (posjuego, isla de Mewtwo, piso 3 de 5: docs/isla_mewtwo.md), mapa 139, tileset 82, hechos con bloques
# (PYTHONPATH=tools/pilfix python3 tools/blocks/tuneles_blocks.py; boceto work/planos/tuneles_plano.py, rehecho en grande: el autor). Musica, salvajes (fuego, roca y tierra)
# y fondo de combate, del autor; su ficha y sus salvajes, en tools/pbs.rb. Por abajo, la boca del acantilado del bosque (tools/bosque.rb).
# Por arriba, su boca de luz, a las laderas altas (tools/laderas.rb). Los soldados de la unidad (tools/unidad_events.rb). Por hacer
# (docs/isla_mewtwo.md): la camara profunda (el pasadizo, deep), al fondo de la galeria del vapor.
# Uso: ruby tools/tuneles.rb
require_relative "unidad_events"
require_relative "blocks/blocks_map"
require_relative "hangar_events"                                    # item_ball

TUNELES = 139
TUNELES_PTS = JSON.parse(File.read("work/blocks/tuneles_points.json"))

def tuneles_events
  ev = {}
  { 1 => ":HEATROCK", 2 => ":FIRESTONE", 3 => ":MAGMARIZER", 10 => ":DUSKSTONE", 11 => ":CHARCOAL" }.each_with_index do |(id, item), i|
    ev[id] = item_ball(id, *TUNELES_PTS["items"][i], item)            # (la sala de arriba, el ala oeste, la pasarela del lago, la gruta de
  end                                                                 #  obsidiana y la galeria del vapor)
  mouth = JSON.parse(File.read("work/blocks/bosque_points.json"))["tunnel"]
  TUNELES_PTS["south"].each_with_index do |(x, y), i|                 # (la boca de abajo: sale al bosque, delante de la boca del acantilado)
    ev[4 + i] = event(4 + i, "Al bosque", x, y, [page(trigger: 1, list: cmds { transfer 138, mouth[i][0], mouth[i][1] + 1, 2 })])
  end
  arrive = JSON.parse(File.read("work/blocks/laderas_points.json"))["arrive"]
  TUNELES_PTS["north"].each_with_index do |(x, y), i|                 # (la boca de luz de arriba: sale a las laderas, delante de la boca de su risco)
    ev[6 + i] = event(6 + i, "A las laderas", x, y, [page(trigger: 1, list: cmds { transfer 140, arrive[i][0], arrive[i][1], 2 })])
  end
  ev.merge!(unit_soldiers(139, TUNELES_PTS["soldiers"], TUNELES_PTS["arrive"]))   # (los soldados de la unidad del Presidente: tools/unidad_events.rb)
  ev
end

# el vapor de las fumarolas (fumarolas.rb): en Data/mg_vents.rxdata ({mapa => [[x, y, rx, ry] en px]}, con los de otros mapas)
vents = File.exist?("game/Data/mg_vents.rxdata") ? rx_load("game/Data/mg_vents.rxdata") : {}
vents[TUNELES] = TUNELES_PTS["vents"]; rx_save("game/Data/mg_vents.rxdata", vents)

# el calor (calor_horno.rb): la lava en su capa, que ondula, y su resplandor, de tuneles_blocks.py
require "fileutils"
(["tuneles_resplandor"] + (0..3).map { |k| "tuneles_lava_#{k}" }).each { |n| FileUtils.cp("work/blocks/#{n}.png", "game/Graphics/Pictures/#{n}.png") }

build_blocks_map(json: "work/blocks/tuneles_blocks.json", tileset_id: 82, map_id: TUNELES, name: "Akun Island Lava Tunnels", bgm: "Cave",
                 bgs: ["Horno", 35], events: tuneles_events)
