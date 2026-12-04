# Registra un mapa hecho con bloques (work/blocks/<x>_blocks.json, de tools/blocks/*.py): copia su tileset, crea el
# tileset con pasos/prioridades/etiquetas y el mapa de 3 capas. Lee y reescribe game/Data (despues de tools/dock.rb).
require "json"; require "fileutils"; require_relative "../rxdata"; require_relative "../autotile"; require_relative "../fantasmas"; require_relative "../fosiles"; require_relative "../grietas"
IVS = ->(o, h) { h.each { |k, v| o.instance_variable_set("@#{k}", v) }; o } unless defined?(IVS)

# dos mapas unidos sin carga, como una ruta y su ciudad (PBS/map_connections.txt): el borde ea del mapa a, en su casilla oa, con el borde eb del
# b, en su casilla ob (N, S, E, W). label: el comentario que la nombra (si ya estaba, se cambia)
def connect_maps(label, a, ea, oa, b, eb, ob)
  f = "game/PBS/map_connections.txt"
  line = "#{a},#{ea},#{oa},#{b},#{eb},#{ob}"
  txt = File.read(f, encoding: "UTF-8").gsub(/^#-+\r?\n# #{Regexp.escape(label)}\r?\n.*\r?\n/, "")
  File.binwrite(f, txt.sub(/\r?\n?\z/, "\r\n") + "#-------------------------------\r\n# #{label}\r\n#{line}\r\n")
  puts "union: #{line}"
end

def build_blocks_map(json:, tileset_id:, map_id:, name:, bgm:, events:, switches: {}, bgs: nil, panorama: "")   # bgs: [nombre, volumen], su sonido de fondo;
  # panorama: lo que se ve fuera del mapa (Graphics/Panoramas; un mapa sobre el vacio, sin que se note donde acaba)
  o, d = "tools/orig", "game/Data"
  j = JSON.parse(File.read(json)); w, h, n = j["w"], j["h"], j["tiles"]
  FileUtils.cp("work/blocks/#{j["tileset"]}.png", "game/Graphics/Tilesets/#{j["tileset"]}.png")
  autos = j["autotiles"] || []                                     # autotiles animados (en la capa: -2 = el 1, -3 = el 2...)
  autos.each { |a| FileUtils.cp("work/blocks/#{a}.png", "game/Graphics/Autotiles/#{a}.png") if File.exist?("work/blocks/#{a}.png") }
  tilesets = rx_load("#{d}/Tilesets.rxdata")
  ts = Marshal.load(Marshal.dump(rx_load("#{o}/Tilesets.rxdata")[1]))
  size = 384 + ((n + 7) / 8) * 8
  { passages: 0, priorities: 1, terrain_tags: 2 }.each do |key, i|
    vals = Array.new(size, 0); j["attrs"].each_with_index { |a, idx| vals[384 + idx] = a[i] }
    (j["autotile_attrs"] || []).each_with_index { |a, k| (48 * (k + 1)...48 * (k + 2)).each { |t| vals[t] = a[i] } }
    t = Table.new; t.raw = [1, size, 1, 1, size].pack("l5") + vals.pack("s*"); ts.instance_variable_set("@#{key}", t)
  end
  IVS.(ts, name: name, tileset_name: j["tileset"], autotile_names: (autos + [""] * 7).first(7), id: tileset_id, panorama_name: panorama)
  tilesets[tileset_id] = ts
  rx_save("#{d}/Tilesets.rxdata", tilesets)
  data = Array.new(w * h * 3, 0)
  joins = (j["autotile_join"] || {}).to_h { |a, bs| [-2 - autos.index(a), bs.map { |b| -2 - autos.index(b) }] }   # (un autotile que sigue sin borde
  #                                                                  junto a otros: el rio, bajo la cascada que cae en el)
  sames = (j["autotile_same"] || {}).to_h { |a, cs| [-2 - autos.index(a), cs.map { |x, y| [x, y] }] }   # (casillas sin el autotile que cuenta
  #                                                                  como suyas: la lava que sigue bajo la roca de los tuneles)
  j["layers"].each_with_index do |layer, l|
    h.times do |y|
      w.times do |x|
        v = layer[y][x]
        data[x + y * w + l * w * h] =
          if v >= 0 then 384 + v
          elsif v <= -2                                            # autotile: patron segun los vecinos con el mismo autotile
            same = lambda do |dx, dy|                                 # (fuera del mapa, sigue: el agua que sale del mapa, sin borde)
              next true unless (0...w).cover?(x + dx) && (0...h).cover?(y + dy)
              (sames[v] || []).include?([x + dx, y + dy]) ||
                j["layers"].any? { |ly| lv = ly[y + dy][x + dx]; lv == v || (joins[v] || []).include?(lv) }   # (en cualquier capa: la cascada, en la 1)
            end
            48 * (-1 - v) + autotile_pattern(same)
          else 0
          end
      end
    end
  end
  map = Marshal.load(Marshal.dump(rx_load("#{o}/Map002.rxdata")))
  tb = Table.new; tb.raw = [3, w, h, 3, w * h * 3].pack("l5") + data.pack("s*")
  IVS.(map, width: w, height: h, tileset_id: tileset_id, data: tb, events: with_grietas(map_id, with_fossils(map_id, with_ghosts(map_id, events))), encounter_list: [], encounter_step: 30)   # (y sus fantasmas, fosiles y grietas: fantasmas.rb, fosiles.rb, grietas.rb)
  map.instance_variable_get(:@bgm).instance_variable_set(:@name, bgm.to_s)
  map.instance_variable_set(:@autoplay_bgm, !bgm.nil?)                                       # (bgm: nil, sin musica propia: sigue la que suene)
  if bgs
    IVS.(map.instance_variable_get(:@bgs), name: bgs[0], volume: bgs[1]); map.instance_variable_set(:@autoplay_bgs, true)
  end
  rx_save(format("#{d}/Map%03d.rxdata", map_id), map)
  save_rails(map_id, j["rails"] || [])
  infos = rx_load("#{d}/MapInfos.rxdata")
  i = Marshal.load(Marshal.dump(infos[76])); IVS.(i, name: name, order: map_id, parent_id: 0, expanded: false); infos[map_id] = i
  rx_save("#{d}/MapInfos.rxdata", infos)
  unless switches.empty?
    sys = rx_load("#{d}/System.rxdata"); switches.each { |id, nm| sys.instance_variable_get(:@switches)[id] = nm }
    rx_save("#{d}/System.rxdata", sys)
  end
  puts "#{name} listo #{w}x#{h}, #{n} tiles"
end

# Casillas que cambian con la historia, segun un interruptor: [[interruptor, casillas], ...] para el mapa (las pone
# MGTiles al montarlo, escenas.rb). Se guardan en Data/mg_swaps.rxdata junto a las de los demas mapas
def save_tile_swaps(map_id, list)
  f = "game/Data/mg_swaps.rxdata"
  all = File.exist?(f) ? rx_load(f) : {}
  all[map_id] = list
  rx_save(f, all)
end

# Casillas con barandilla (tools/blocks/barandilla.py, "rails" del json): paran a Snake pero los guardias ven a traves
# (MGGuard.see_through?, sigilo.rb), en Data/mg_rails.rxdata ({mapa => casillas})
def save_rails(map_id, cells)
  f = "game/Data/mg_rails.rxdata"
  all = File.exist?(f) ? rx_load(f) : {}
  cells.empty? ? all.delete(map_id) : all[map_id] = cells.map { |x, y| [x, y] }
  rx_save(f, all)
end

# Compuertas que se abren al pasar Snake y se cierran tras el (MGGate, escenas.rb): sus fotogramas abriendose (casillas para
# MGTiles.swap, del primero al ultimo, abierta del todo), en Data/mg_gates.rxdata ({mapa => fotogramas})
def save_gate(map_id, frames)
  f = "game/Data/mg_gates.rxdata"
  all = File.exist?(f) ? rx_load(f) : {}
  all[map_id] = frames
  rx_save(f, all)
end

# Mapas con 2F (puentes.rb): que casillas son 2F, las llegadas por arriba y las escaleras (peldano de arriba y de abajo),
# en Data/mg_bridges.rxdata ({mapa => datos})
def save_bridges(map_id, h)
  f = "game/Data/mg_bridges.rxdata"
  all = File.exist?(f) ? rx_load(f) : {}
  all[map_id] = h
  rx_save(f, all)
end

# Salas con gas (almacen.rb): las casillas de la persiana de la entrada, abierta y cerrada ([x, y, capa 1, 2, 3]), y donde
# se vuelve si un soldado te alcanza, en Data/mg_gas.rxdata ({mapa => datos})
def save_gas(map_id, h)
  f = "game/Data/mg_gas.rxdata"
  all = File.exist?(f) ? rx_load(f) : {}
  all[map_id] = h
  rx_save(f, all)
end
