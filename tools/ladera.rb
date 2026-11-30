# La ladera del final (mapa 136, tileset 79; nuestro: el trineo de los Sawsbuck baja por ella en bucle mientras salen los creditos, MGSled,
# trineo.rb), hecha con bloques (PYTHONPATH=tools/pilfix python3 tools/blocks/ladera_blocks.py) y unida sin carga por abajo a la llanura de
# la salida (mapa 133: PBS/map_connections.txt). Uso: ruby tools/ladera.rb (despues de ruby tools/escape.rb)
require_relative "blocks/blocks_map"
ESCAPE_SALIDA, LADERA = 133, 136
require "json"
LP = JSON.parse(File.read("work/blocks/ladera_points.json"))           # los pinos, para los de pie del modo 7 de los creditos (MGSled, trineo.rb)
rx_save("game/Data/mg_ladera.rxdata", { "pines" => LP["pines"], "period" => LP["period"], "first_pine" => LP["first_pine"], "loop" => LP["loop"] })
build_blocks_map(json: "work/blocks/ladera_blocks.json", tileset_id: 79, map_id: LADERA, name: "Snow Slope", bgm: nil, events: {})   # (sin musica: sigue la de los creditos)
f = "game/PBS/map_connections.txt"                                    # la union sin carga: el borde de abajo de la llanura con el de arriba
line = "#{ESCAPE_SALIDA},S,8,#{LADERA},N,0"                            #   de la ladera (33 de ancho: el camino, centrado en el trineo), bajo lo que se pisa de la llanura (tras sus 8 columnas de rocas: escape_blocks.py, OX)
txt = File.read(f, encoding: "UTF-8").gsub(/^#-+\r?\n# Llanura de la salida.*\r?\n#{ESCAPE_SALIDA},S,.*\r?\n/, "")
File.binwrite(f, txt.sub(/\r?\n?\z/, "\r\n") + "#-------------------------------\r\n# Llanura de la salida (#{ESCAPE_SALIDA}) - Ladera del trineo (#{LADERA})\r\n#{line}\r\n")
puts "union: #{line}"
