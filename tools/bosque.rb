# El bosque templado de la isla Akun (posjuego, isla de Mewtwo, piso 2 de 5: docs/isla_mewtwo.md), mapa 138, tileset 81, hecho con bloques
# (PYTHONPATH=tools/pilfix python3 tools/blocks/bosque_blocks.py). La musica, la de la costa (el autor); su ficha y sus salvajes (las
# familias de planta, bicho, hada y dragon que no pegaban con Shadow Moses), en tools/pbs.rb. Por abajo, el sendero a la costa (tools/costa.rb).
# La terma (se mete Snake y cura poco a poco) y su vapor, fumarolas.rb; las ruinas antiguas. Arriba, la boca del acantilado, a los tuneles de
# lava (tools/tuneles.rb). Por hacer (docs/isla_mewtwo.md): lo que hay tras la puerta de las ruinas, los soldados de la unidad del Presidente
# y su fondo de combate propio.
# Uso: ruby tools/bosque.rb (despues de tools/costa.rb no hace falta: cada uno lleva su lado del sendero)
require_relative "unidad_events"
require_relative "blocks/blocks_map"
require_relative "hangar_events"                                    # item_ball

BOSQUE, COSTA_MAP = 138, 137
BOSQUE_PTS = JSON.parse(File.read("work/blocks/bosque_points.json"))
COSTA_EXIT = JSON.parse(File.read("work/blocks/costa_points.json"))["exit"]
TUNELES_SOUTH = JSON.parse(File.read("work/blocks/tuneles_points.json"))["south"]

def bosque_events
  ev = {}
  ev[1] = item_ball(1, *BOSQUE_PTS["item"], ":REVIVALHERB")         # (junto a las termas)
  ev[7] = item_ball(7, *BOSQUE_PTS["islet_item"], ":ABILITYPATCH")   # (en el islote del remanso del rio: solo se llega surfeando)
  ev[6] = item_ball(6, *BOSQUE_PTS["leaf_stone"], ":LEAFSTONE")    # (arriba a la izquierda, al pie del acantilado: Leafeon tambien evoluciona
                                                                    #  junto a la Roca Musgo del claro de abajo)
  bs, cs = map_size("work/blocks/bosque_blocks.json"), map_size("work/blocks/costa_blocks.json")
  ex = BOSQUE_PTS["exit_costa"].map(&:first); ey = edge_safe(ex[0], BOSQUE_PTS["exit_costa"][0][1], bs)[1]
  (ex.min - 1..ex.max + 1).each_with_index do |x, i|                # (el sendero: baja a la costa, al pie de su subida; los dos, lejos del
    cx, cy = edge_safe(*COSTA_EXIT[(i - 1).clamp(0, COSTA_EXIT.size - 1)], cs)   #  borde: edge_safe, evlib.rb; el sendero, alli de 4 de
    ev[20 + i] = event(20 + i, "A la costa", x, ey, [page(trigger: 1, list: cmds { transfer COSTA_MAP, cx, cy + 1, 2 })])   #  ancho: las 4)
  end
  BOSQUE_PTS["tunnel"].each_with_index do |(x, y), i|               # (la boca del acantilado: sube a los tuneles de lava, al pie de su boca de abajo)
    ev[4 + i] = event(4 + i, "A los tuneles", x, y, [page(trigger: 1, list: cmds { transfer 139, TUNELES_SOUTH[i][0], TUNELES_SOUTH[i][1] - 1, 8 })])
  end
  ev.merge!(unit_soldiers(138, BOSQUE_PTS["soldiers"], BOSQUE_PTS["arrive"]))   # (los soldados de la unidad del Presidente: tools/unidad_events.rb)
  ev
end

# el vapor de las termas (fumarolas.rb): sus pozas, en Data/mg_vents.rxdata ({mapa => [[x, y, rx, ry] en px]}, junto a las de otros mapas)
vents = File.exist?("game/Data/mg_vents.rxdata") ? rx_load("game/Data/mg_vents.rxdata") : {}
vents[BOSQUE] = BOSQUE_PTS["vents"]; rx_save("game/Data/mg_vents.rxdata", vents)

build_blocks_map(json: "work/blocks/bosque_blocks.json", tileset_id: 81, map_id: BOSQUE, name: "Akun Island Forest", bgm: "Islands",
                 events: bosque_events)
