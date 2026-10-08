# Registra el Muelle hecho con bloques (work/blocks/, de tools/blocks/dock_blocks.py) como mapa 81 con tileset 25,
# los mismos eventos que el Muelle pintado (76). Va despues de tools/heli.rb (lee y reescribe game/Data).
# Uso: ruby tools/blocks/dock_blocks.rb
require "json"; require "fileutils"
require_relative "../rxdata"; require_relative "../autotile"
O, D = "tools/orig", "game/Data"
MAP_ID, TS_ID = 81, 25
J = JSON.parse(File.read("work/blocks/dock_blocks.json")); W, H, N = J["w"], J["h"], J["tiles"]
B = { "pit" => J["pit"] }                                            # lo usa dock_events (foso del ascensor)
require_relative "../dock_events"
IVS = ->(o, h) { h.each { |k, v| o.instance_variable_set("@#{k}", v) }; o } unless defined?(IVS)
FileUtils.cp("work/blocks/#{J["tileset"]}.png", "game/Graphics/Tilesets/#{J["tileset"]}.png")

tilesets = rx_load("#{D}/Tilesets.rxdata")
ts = Marshal.load(Marshal.dump(rx_load("#{O}/Tilesets.rxdata")[1]))
size = 384 + ((N + 7) / 8) * 8
{ passages: 0, priorities: 1, terrain_tags: 2 }.each do |name, i|
  vals = Array.new(size, 0); J["attrs"].each_with_index { |a, idx| vals[384 + idx] = a[i] }
  (48...96).each { |t| vals[t] = 16 } if name == :terrain_tags      # autotile 1: agua poco profunda (Puddle)
  (96...144).each { |t| vals[t] = 15 } if name == :passages          # autotile 2: agua honda (no se pisa)
  t = Table.new; t.raw = [1, size, 1, 1, size].pack("l5") + vals.pack("s*"); ts.instance_variable_set("@#{name}", t)
end
IVS.(ts, name: "Shadow Moses Dock (bloques)", tileset_name: J["tileset"], autotile_names: ["Dock water", "Dock deep water", "", "", "", "", ""], id: TS_ID)
tilesets[TS_ID] = ts
rx_save("#{D}/Tilesets.rxdata", tilesets)

wet = ->(v) { v == "w" || v == "dw" }
data = Array.new(W * H * 3, 0)
J["layers"].each_with_index do |layer, l|
  H.times { |y| W.times { |x|
    v = layer[y][x]
    data[x + y * W + l * W * H] =
      if wet.(v)                                                     # agua: autotile; la piedra de la orilla va encima
        same = ->(dx, dy) { xx, yy = x + dx, y + dy; xx < 0 || yy < 0 || xx >= W || yy >= H || wet.(J["layers"][0][yy][xx]) }
        (v == "dw" ? 96 : 48) + autotile_pattern(same)
      elsif v.is_a?(Integer) && v >= 0 then 384 + v
      else 0 end } }
end
map = Marshal.load(Marshal.dump(rx_load("#{O}/Map002.rxdata")))
tb = Table.new; tb.raw = [3, W, H, 3, W * H * 3].pack("l5") + data.pack("s*")
IVS.(map, width: W, height: H, tileset_id: TS_ID, data: tb, events: dock_events, encounter_list: [], encounter_step: 30)
map.instance_variable_get(:@bgm).instance_variable_set(:@name, "Muelle")
rx_save(format("#{D}/Map%03d.rxdata", MAP_ID), map)

infos = rx_load("#{D}/MapInfos.rxdata")
i = Marshal.load(Marshal.dump(infos[76])); IVS.(i, name: "Shadow Moses Dock (bloques)", order: MAP_ID, parent_id: 0, expanded: false); infos[MAP_ID] = i
rx_save("#{D}/MapInfos.rxdata", infos)

pud = File.exist?("#{D}/mg_puddles.json") ? JSON.parse(File.read("#{D}/mg_puddles.json")) : {}   # charcos que suenan al pisarlos
pud[MAP_ID.to_s] = J["puddles"]; File.write("#{D}/mg_puddles.json", JSON.dump(pud))
puts "muelle con bloques listo: mapa #{MAP_ID}, #{N} tiles"
