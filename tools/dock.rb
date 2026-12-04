# Registra el Muelle (mapa 76, tileset 21) montado con bloques (tools/blocks/dock_blocks.py -> work/blocks/), sus eventos,
# los charcos que suenan y los nombres de interruptores. Idempotente: el mapa parte de tools/orig/; en Tilesets, MapInfos y System solo cambia lo suyo. Uso: ruby tools/dock.rb
require "json"; require "fileutils"; require_relative "rxdata"; require_relative "autotile"; require_relative "fantasmas"; require_relative "fosiles"
O = "tools/orig"; D = "game/Data"
J = JSON.parse(File.read("work/blocks/dock_blocks.json")); W, H, N = J["w"], J["h"], J["tiles"]
B = { "pit" => J["pit"] }                                            # lo usa dock_events (foso del ascensor)
require_relative "dock_events"
IVS = ->(o, h) { h.each { |k, v| o.instance_variable_set("@#{k}", v) }; o }
FileUtils.cp("work/blocks/#{J["tileset"]}.png", "game/Graphics/Tilesets/#{J["tileset"]}.png")

tilesets = rx_load("#{D}/Tilesets.rxdata")                          # (solo cambia el suyo: los demas mapas tienen los suyos)
ts = Marshal.load(Marshal.dump(rx_load("#{O}/Tilesets.rxdata")[1]))
size = 384 + ((N + 7) / 8) * 8
{ passages: 0, priorities: 1, terrain_tags: 2 }.each do |name, i|
  vals = Array.new(size, 0); J["attrs"].each_with_index { |a, idx| vals[384 + idx] = a[i] }
  (48...96).each { |t| vals[t] = 16 } if name == :terrain_tags      # autotile 1: agua poco profunda (Puddle)
  if name == :terrain_tags                                           # la piedra de la orilla sobre el agua honda (las esquinas de abajo), sin
    on = ->(kind) { J["layers"][1..].flat_map { |ly| ly.each_with_index.flat_map { |row, y| row.each_with_index.filter_map { |v, x| v if v.is_a?(Integer) && v >= 0 && J["layers"][0][y][x] == kind } } } }
    (on.("dw") - on.("w")).uniq.each { |idx| vals[384 + idx] = 0 }   #   charco: con el, el TilemapRenderer la pone debajo de todo (refleja) y el
  end                                                                #   agua honda la tapaba (no se pisa: no le hace falta; el autor)
  (96...144).each { |t| vals[t] = 15 } if name == :passages          # autotile 2: agua honda (no se pisa)
  t = Table.new; t.raw = [1, size, 1, 1, size].pack("l5") + vals.pack("s*"); ts.instance_variable_set("@#{name}", t)
end
IVS.(ts, name: "Shadow Moses Dock", tileset_name: J["tileset"], autotile_names: ["Mar MGS", "Mar MGS hondo", "", "", "", "", ""], id: 21)   # (el agua de B/N del kit en azules de MGS: orilla.mgs_water)
%w[Mar\ MGS Mar\ MGS\ hondo].each { |a| FileUtils.cp("work/blocks/#{a}.png", "game/Graphics/Autotiles/#{a}.png") }
tilesets[21] = ts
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
IVS.(map, width: W, height: H, tileset_id: 21, data: tb, events: with_fossils(76, with_ghosts(76, dock_events)), encounter_list: [], encounter_step: 30)   # (y su fantasma y sus fosiles: fantasmas.rb, fosiles.rb)
map.instance_variable_get(:@bgm).instance_variable_set(:@name, "Muelle")
rx_save(format("#{D}/Map%03d.rxdata", 76), map)
require_relative "blocks/blocks_map"; save_rails(76, J["rails"] || [])   # (por las barandillas se ve: sigilo.rb)

infos = rx_load("#{D}/MapInfos.rxdata")
i = Marshal.load(Marshal.dump(rx_load("#{O}/MapInfos.rxdata")[2])); IVS.(i, name: "Shadow Moses Dock", order: 76, parent_id: 0, expanded: false); infos[76] = i
rx_save("#{D}/MapInfos.rxdata", infos)
File.write("#{D}/mg_puddles.json", JSON.dump(JSON.parse(File.read("#{D}/mg_puddles.json")).merge("76" => J["puddles"])))   # charcos que suenan al pisarlos
puts "muelle listo #{W}x#{H}, #{N} tiles"

# nombre del interruptor en System.rxdata
sys = rx_load("#{D}/System.rxdata"); sw = sys.instance_variable_get(:@switches); sw[SW_ELEVATOR_GUARD] = "MG: guardia del ascensor"; sw[SW_ELEVATOR_SCENE] = "MG: escena del ascensor"; sw[103] = "MG: conoces a Mei Ling"; sw[SW_ELEVATOR_CALLED] = "MG: ascensor llamado"; sw[SW_DOCK_INTRO] = "MG: escena inicial del muelle"; sw[SW_ELEVATOR_UP] = "MG: montacargas arriba"; sys.instance_variable_get(:@variables)[101] = "MG: proverbio de Mei Ling"
sys.instance_variable_get(:@title_bgm).instance_variable_set(:@name, "")   # el titulo (PULSA START), sin BGM: suena "Main Menu" una vez, sin bucle (ME, intro.rb)
sys.instance_variable_set(:@magic_number, Time.now.to_i & 0x3fffffff)   # nuevo numero: al cargar partida se recargan los mapas cambiados
rx_save("#{D}/System.rxdata", sys)
