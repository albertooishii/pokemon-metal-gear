# El crater de la isla Akun, la cima (posjuego, isla de Mewtwo, piso 5 de 5: docs/isla_mewtwo.md), mapa 141, tileset 84, hecho con bloques
# (PYTHONPATH=tools/pilfix python3 tools/blocks/crater_blocks.py; boceto work/planos/crater_plano.py). Su ficha y sus salvajes (los Ditto, a la
# vista), en tools/pbs.rb. Por abajo, el paso del borde: baja a las laderas altas (tools/laderas.rb, su camino a la cima). El manantial y las
# pozas tibias curan poco a poco donde humean (MGHotSpring); su vapor y el de las fumarolas, fumarolas.rb.
# Por hacer (docs/isla_mewtwo.md): la escena de Mewtwo en su roca (mewtwo: la telepatia, el combate y su captura) y la grieta al corazon del
# volcan (grieta: el pasadizo del legendario).
# Uso: ruby tools/crater.rb (despues de los bloques del crater y de las laderas: cada uno lleva a la llegada del otro)
require_relative "blocks/blocks_map"
require_relative "hangar_events"                                    # item_ball

CRATER = 141
CRATER_PTS = JSON.parse(File.read("work/blocks/crater_points.json"))

def crater_events
  ev = {}
  { 1 => ":MAXELIXIR", 2 => ":PPMAX", 3 => ":FULLRESTORE" }.each_with_index do |(id, item), i|   # (junto a la poza del oeste, a la del sureste
    ev[id] = item_ball(id, *CRATER_PTS["items"][i], item)                                         #  y al pie de la roca de Mewtwo)
  end
  north = JSON.parse(File.read("work/blocks/laderas_points.json"))["north"]
  CRATER_PTS["south"].each_with_index do |(x, y), i|                 # (el paso del borde: baja a las laderas, a lo alto de su camino)
    n = north[i * north.size / CRATER_PTS["south"].size]
    ev[4 + i] = event(4 + i, "A las laderas", x, y, [page(trigger: 1, list: cmds { transfer 140, n[0], n[1] + 1, 2 })])
  end
  ev
end

# el vapor del manantial, de las pozas y de las fumarolas (fumarolas.rb): en Data/mg_vents.rxdata ({mapa => [[x, y, rx, ry] en px]})
vents = File.exist?("game/Data/mg_vents.rxdata") ? rx_load("game/Data/mg_vents.rxdata") : {}
vents[CRATER] = CRATER_PTS["vents"]; rx_save("game/Data/mg_vents.rxdata", vents)

build_blocks_map(json: "work/blocks/crater_blocks.json", tileset_id: 84, map_id: CRATER, name: "Akun Island Crater", bgm: "Islands",
                 events: crater_events)
