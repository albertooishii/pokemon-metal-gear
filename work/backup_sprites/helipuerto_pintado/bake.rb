# Registra un mapa "horneado" (tools/baked/<zona>.json, de tools/paint_<zona>.py): tileset propio, mapa y nombre.
# Lee y reescribe game/Data (usar despues de tools/dock.rb, que parte de tools/orig/).
require "json"; require_relative "rxdata"
IVS = ->(o, h) { h.each { |k, v| o.instance_variable_set("@#{k}", v) }; o } unless defined?(IVS)

def bake_map(json:, tileset_id:, map_id:, name:, bgm:, events:, switches: {})
  o, d = "tools/orig", "game/Data"
  b = JSON.parse(File.read(json)); w, h, n = b["w"], b["h"], b["tiles"]
  tilesets = rx_load("#{d}/Tilesets.rxdata")
  ts = Marshal.load(Marshal.dump(rx_load("#{o}/Tilesets.rxdata")[1]))
  size = 384 + ((n + 7) / 8) * 8
  { passages: 0, priorities: 1, terrain_tags: 2 }.each do |key, i|
    vals = Array.new(size, 0); b["attrs"].each_with_index { |a, idx| vals[384 + idx] = a[i] }
    t = Table.new; t.raw = [1, size, 1, 1, size].pack("l5") + vals.pack("s*"); ts.instance_variable_set("@#{key}", t)
  end
  IVS.(ts, name: name, tileset_name: b["tileset"], autotile_names: [""] * 7, id: tileset_id)
  tilesets[tileset_id] = ts
  rx_save("#{d}/Tilesets.rxdata", tilesets)
  data = Array.new(w * h * 3, 0)
  h.times { |y| w.times { |x| data[x + y * w] = 384 + b["grid"][y][x] } }
  map = Marshal.load(Marshal.dump(rx_load("#{o}/Map002.rxdata")))
  tb = Table.new; tb.raw = [3, w, h, 3, w * h * 3].pack("l5") + data.pack("s*")
  IVS.(map, width: w, height: h, tileset_id: tileset_id, data: tb, events: events, encounter_list: [], encounter_step: 30)
  map.instance_variable_get(:@bgm).instance_variable_set(:@name, bgm)
  rx_save(format("#{d}/Map%03d.rxdata", map_id), map)
  infos = rx_load("#{d}/MapInfos.rxdata")
  i = Marshal.load(Marshal.dump(infos[76])); IVS.(i, name: name, order: map_id, parent_id: 0, expanded: false); infos[map_id] = i
  rx_save("#{d}/MapInfos.rxdata", infos)
  if !switches.empty?
    sys = rx_load("#{d}/System.rxdata"); switches.each { |id, nm| sys.instance_variable_get(:@switches)[id] = nm }
    rx_save("#{d}/System.rxdata", sys)
  end
  puts "#{name} listo #{w}x#{h}, #{n} tiles unicos"
end
