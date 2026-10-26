# Sala del Comandante (mapa 97, tileset 42), con su pasillo corto y el de la Cueva, hecha con bloques (python3 tools/blocks/comandante_blocks.py).
# Uso: ruby tools/comandante.rb (despues de tools/door_full.py: las hojas de la puerta de madera)
require_relative "blocks/blocks_map"; require_relative "comandante_events"
require "fileutils"
%w[libreria_mantis door_wood_l door_wood_r].each { |f| FileUtils.cp("work/blocks/#{f}.png", "game/Graphics/Characters/#{f}.png") }
build_blocks_map(json: "work/blocks/comandante_blocks.json", tileset_id: 42, map_id: COMANDANTE, name: "Commander Room", bgm: "Sala del Comandante", events: comandante_events,
                 switches: { SW_CMD_DOOR => "Sala del Comandante: puerta de madera abierta", SW_MANTIS_DONE => "Sala del Comandante: Mantis vencido", SW_CMD_IN => "Sala del Comandante: Meryl entra con Snake", SW_MANTIS_GONE => "Sala del Comandante: el cuerpo de Mantis ya no está",
                             SW_CMD_HEAD => "Sala del Comandante: dolor de cabeza de Meryl (ya ha entrado)", SW_CMD_SCENE => "Sala del Comandante: escena de Mantis",
                             SW_CMD_FOLLOW => "Sala del Comandante: Meryl sigue a Snake tras Mantis" })
