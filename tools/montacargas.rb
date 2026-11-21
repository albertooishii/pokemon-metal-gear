# El montacargas (MGS1, tras el alto horno): piso 1 (mapa 117), la bajada (118), piso 2 (119), piso 3 (120) y su carpa (121), hechos con bloques
# (python3 tools/blocks/montacargas_blocks.py --install), y las barandillas de sus ascensores en Data/mg_cargo.rxdata (montacargas.rb).
# Uso: ruby tools/montacargas.rb (y despues ruby tools/horno.rb: la puerta del alto horno lleva aqui). Su musica, la del Muelle (la del
# alto horno)
require_relative "blocks/blocks_map"; require_relative "montacargas_events"
sw = { SW_MONTA_AMBUSH => "Montacargas: los soldados pesados, vencidos", SW_MONTA_CROWS => "Montacargas: la segunda bajada (Miller)",
      SW_MILLER_FOXDIE => "Montacargas: Miller y FoxDie (subiendo)", SW_NAOMI_CALL => "Montacargas: la llamada de Naomi (bajando)" }
build_blocks_map(json: "work/blocks/montacargas1_blocks.json", tileset_id: 62, map_id: MONTA1, name: "Cargo Elevator", bgm: "Muelle",
                 events: monta1_events, switches: sw)
build_blocks_map(json: "work/blocks/montacargas_bajada_blocks.json", tileset_id: 63, map_id: MONTA_BAJADA, name: "Cargo Elevator Shaft", bgm: "Muelle",
                 events: bajada_events)
build_blocks_map(json: "work/blocks/montacargas2_blocks.json", tileset_id: 64, map_id: MONTA2, name: "Cargo Elevator Stop", bgm: "Muelle",
                 events: monta2_events)
build_blocks_map(json: "work/blocks/montacargas3_blocks.json", tileset_id: 65, map_id: MONTA3, name: "Cargo Elevator Bottom", bgm: "Muelle",
                 bgs: ["Viento helado", 20], events: monta3_events)   # (frio: el viento helado, flojo, y la bruma: map_metadata)
build_blocks_map(json: "work/blocks/torreb_carpa_blocks.json", tileset_id: 52, map_id: MONTA_CARPA, name: "Cargo Elevator Medical Tent", bgm: "Muelle",
                 events: monta_carpa_events)                    # (la carpa por dentro: la de la Torre B, con su mismo tileset)

# las barandillas de cada ascensor en cada piso: {mapa => {"l1_up" => casillas para MGTiles.swap (capa de objetos), "l1_dn" => ...}}
cargo = {}
{ MONTA1 => "montacargas1", MONTA2 => "montacargas2", MONTA3 => "montacargas3" }.each do |map, name|
  extra = JSON.parse(File.read("work/blocks/#{name}_blocks.json"))["extra"]
  cargo[map] = extra.select { |k, _| k =~ /^l\df?_(up|dn)_/ }.group_by { |k, _| k.sub(/^(l\d)f/, '\1')[/^l\d_(up|dn)/] }.transform_values do |kv|
    kv.map { |k, id| x, y = k.split("_")[2..].map(&:to_i); k =~ /^l\df/ ? [x, y, nil, id, nil] : [x, y, nil, nil, id] }   # (las de la capa delantera,
  end                                                                                                                    #   la 1)
end
rx_save("game/Data/mg_cargo.rxdata", cargo)
save_gate(MONTA3, gate_frames("work/blocks/montacargas3_blocks.json", MP["p3"]["gate_cells"]))   # la puerta 6 del piso 3 (MGGate)
puts "montacargas: barandillas de #{cargo.keys.join(', ')}"
