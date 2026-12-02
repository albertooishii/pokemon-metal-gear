# Almacen de cabezas nucleares B2, el laboratorio (mapa 95, tileset 40), hecho con bloques (python3 tools/blocks/almacen_b2_blocks.py).
# Uso: ruby tools/almacen_b2.rb (despues de tools/almacen.rb y tools/hangar.rb: las hojas del ascensor)
require_relative "blocks/blocks_map"; require_relative "almacen_b2_events"
build_blocks_map(json: "work/blocks/almacen_b2_blocks.json", tileset_id: 40, map_id: NUKE_B2, name: "Nuke Storage B2", bgm: "Laboratorio", events: almacen_b2_events,
                 switches: { SW_B2_POWER_OFF => "B2: suelo sin corriente", SW_B2_GAS_DOOR => "B2: puerta del gas abierta", SW_B2_MASSACRE => "B2: Ninja, los gritos", SW_B2_DYING => "B2: Ninja, el moribundo", SW_B2_SMASH => "B2: Ninja, el golpe", SW_B2_NINJA_GONE => "B2: Ninja, en el laboratorio", SW_B2_PANEL => "B2: Ninja, el lector roto" }.merge((0...7).to_h { |i| [SW_B2_GLASS + i, "B2: puerta de cristal #{i + 1} abierta"] }))
# la sangre de la escena del Ninja, en tres tiempos (cada uno con su interruptor; MGTiles)
stages = { "matanza" => SW_B2_MASSACRE, "moribundo" => SW_B2_DYING, "golpe" => SW_B2_SMASH, "panel" => SW_B2_PANEL, "consola" => SW_B2_POWER_OFF }
clean = %w[matanza moribundo golpe]                                   # (la sangre: con el juego completado, 264, el pasillo ya esta limpio)
save_tile_swaps(NUKE_B2, AB2["story"].map { |name, cells| [stages.fetch(name), cells, (264 if clean.include?(name))] })
