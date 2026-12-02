# Almacen de cabezas nucleares B1, las oficinas (mapa 94, tileset 39), hecho con bloques (python3 tools/blocks/almacen_b1_blocks.py).
# Uso: ruby tools/almacen_b1.rb (despues de tools/almacen.rb y tools/hangar.rb: las hojas del ascensor)
require_relative "blocks/blocks_map"; require_relative "almacen_b1_events"
build_blocks_map(json: "work/blocks/almacen_b1_blocks.json", tileset_id: 39, map_id: NUKE_B1, name: "Nuke Storage B1", bgm: "Laboratorio", events: almacen_b1_events,
                 switches: { SW_B1O_MEN => "B1 oficinas: aseo de caballeros abierto", SW_B1O_WOMEN => "B1 oficinas: aseo de senoras abierto",
                             SW_B1O_MERYL => "B1 oficinas: vuelta con Meryl (tras el Ninja)", SW_B1O_MERYL_RUN => "B1 oficinas: Meryl corre al aseo",
                             SW_B1O_MERYL_MET => "B1 oficinas: Meryl encontrada (te sigue)",
                             SW_B1O_MERYL_IN => "B1 oficinas: Meryl en el aseo" }
                   .merge((0...5).to_h { |i| [SW_B1O_GLASS + i, "B1 oficinas: puerta de cristal #{i + 1} abierta"] }))
