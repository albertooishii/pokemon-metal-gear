# Registra el tileset "Shadow Moses Dock" (id 21) y el mapa 76 a partir de tools/baked/dock.json (tools/paint_dock.py).
# Idempotente: parte de tools/orig/. Uso: ruby tools/dock.rb
require "json"; require_relative "rxdata"; require_relative "autotile"; require_relative "dock_events"
O = "tools/orig"; D = "game/Data"
B = JSON.parse(File.read("tools/baked/dock.json")); W, H, N = B["w"], B["h"], B["tiles"]
DEEP_ROW = 56                                                        # filas 56-57: agua honda
IVS = ->(o, h) { h.each { |k, v| o.instance_variable_set("@#{k}", v) }; o }

tilesets = rx_load("#{O}/Tilesets.rxdata")
ts = Marshal.load(Marshal.dump(tilesets[1]))
size = 384 + ((N + 7) / 8) * 8
{ passages: 0, priorities: 1, terrain_tags: 2 }.each do |name, i|
  vals = Array.new(size, 0); B["attrs"].each_with_index { |a, idx| vals[384 + idx] = a[i] }
  (48...96).each { |t| vals[t] = 16 } if name == :terrain_tags   # autotile 1: agua poco profunda (Puddle)
  (96...144).each { |t| vals[t] = 15 } if name == :passages       # autotile 2: agua honda (no se pisa)
  t = Table.new; t.raw = [1, size, 1, 1, size].pack("l5") + vals.pack("s*"); ts.instance_variable_set("@#{name}", t)
end
IVS.(ts, name: "Shadow Moses Dock", tileset_name: B["tileset"], autotile_names: ["Dock water", "Dock deep water", "", "", "", "", ""], id: 21)
tilesets[21] = ts
rx_save("#{D}/Tilesets.rxdata", tilesets)

data = Array.new(W * H * 3, 0)
wat = B["water"]; pattern = Array.new(H) { Array.new(W, 0) }
H.times { |y| W.times { |x|
  if wat[y][x]
    deep = y >= DEEP_ROW                                             # franja honda al fondo del canal
    same = ->(dx, dy) { xx, yy = x + dx, y + dy; xx < 0 || yy < 0 || xx >= W || yy >= H || wat[yy][xx] }   # sin borde entre honda y normal
    pattern[y][x] = autotile_pattern(same); data[x + y * W] = (deep ? 96 : 48) + pattern[y][x]
  else data[x + y * W] = 384 + B["grid"][y][x] end
  data[x + y * W + W * H] = 384 + B["over"][y][x] if B["over"][y][x] >= 0 } }
File.write("tools/baked/dock.json", JSON.dump(B.merge("pattern" => pattern)))
File.write("/tmp/autotiles.json", JSON.dump(AUTOTILES))
map = Marshal.load(Marshal.dump(rx_load("#{O}/Map002.rxdata")))
tb = Table.new; tb.raw = [3, W, H, 3, W * H * 3].pack("l5") + data.pack("s*")
IVS.(map, width: W, height: H, tileset_id: 21, data: tb, events: dock_events, encounter_list: [], encounter_step: 30)
map.instance_variable_get(:@bgm).instance_variable_set(:@name, "Muelle")
rx_save(format("#{D}/Map%03d.rxdata", 76), map)

infos = rx_load("#{O}/MapInfos.rxdata")
i = Marshal.load(Marshal.dump(infos[2])); IVS.(i, name: "Shadow Moses Dock", order: 76, parent_id: 0, expanded: false); infos[76] = i
rx_save("#{D}/MapInfos.rxdata", infos)
puts "muelle listo #{W}x#{H}, #{N} tiles unicos"

# nombre del interruptor en System.rxdata
sys = rx_load("#{O}/System.rxdata"); sw = sys.instance_variable_get(:@switches); sw[SW_ELEVATOR_GUARD] = "MG: guardia del ascensor"; sw[SW_ELEVATOR_SCENE] = "MG: escena del ascensor"; sw[103] = "MG: conoces a Mei Ling"; sw[SW_ELEVATOR_CALLED] = "MG: ascensor llamado"; sw[SW_DOCK_INTRO] = "MG: escena inicial del muelle"; sw[SW_ELEVATOR_UP] = "MG: montacargas arriba"; sys.instance_variable_get(:@variables)[101] = "MG: proverbio de Mei Ling"
sys.instance_variable_get(:@title_bgm).instance_variable_set(:@name, "Intro submarino")   # tema del titulo (PULSA START)
sys.instance_variable_set(:@magic_number, Time.now.to_i & 0x3fffffff)   # nuevo numero: al cargar partida se recargan los mapas cambiados
rx_save("#{D}/System.rxdata", sys)
