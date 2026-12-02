# El almacen frigorifico de Vulcan Raven (mapa 122; MGS1, tras el montacargas), hecho con bloques (PYTHONPATH=tools/pilfix python3
# tools/blocks/almacen_raven_blocks.py), y los fotogramas de su puerta 7 (MGGate). Uso: ruby tools/almacen_raven.rb (despues de
# ruby tools/montacargas.rb). Su musica, la del montacargas. Los contenedores que empuja Raven, en Data/mg_raven.rxdata (raven.rb)
require_relative "blocks/blocks_map"; require_relative "almacen_raven_events"
build_blocks_map(json: "work/blocks/almacen_raven_blocks.json", tileset_id: 66, map_id: ALMACEN_RAVEN, name: "Cold Storage", bgm: "Almacen sur", bgs: ["Viento helado", 20],
                 events: almacen_raven_events, switches: { SW_RAVEN_DONE => "Almacén: Raven, vencido",
                             SW_RAVEN_FLASH => "Raven: el recuerdo en el B1", SW_RAVEN_BACK => "Raven: de vuelta del recuerdo" })   # (sin nombre, Essentials los da por apagados en las paginas)
# los contenedores que empuja Raven (raven.rb): de cada uno, lo que tapa al caer, el hueco que deja y las baldosas de su monton con el hueco
extra = JSON.parse(File.read("work/blocks/almacen_raven_blocks.json"))["extra"]
spots = RP["spots"].map do |s|
  s.merge("tiles" => s["tiles"].map { |x, y| [x, y, nil, nil, extra["hole#{s["pile"]}_#{s["missing"]}_#{x}_#{y}"]] })
end
rx_save("game/Data/mg_raven.rxdata", { "spots" => spots, "piles" => RP["piles"] })
puts "almacen de Raven: #{spots.size} contenedores que puede empujar"
save_gate(ALMACEN_RAVEN, gate_frames("work/blocks/almacen_raven_blocks.json", RP["gate_cells"]))   # la puerta 7 (MGGate)
