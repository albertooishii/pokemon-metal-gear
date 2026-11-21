# El hangar de REX (mapa 130, tileset 74; MGS1, cap. 24-25), hecho con bloques (PYTHONPATH=tools/pilfix python3 tools/blocks/hangar_rex_blocks.py;
# boceto work/planos/hangar_rex_plano.py). Se llega subiendo con REX en su plataforma desde la base (la escena, aparte). Sus objetos (los del
# original, en Poke Ball), la salida a la ruta de escape (cerrada hasta despues de Liquid: SW_HANGAR_EXIT) y su fantasma (fantasmas.rb).
# REX no va en las baldosas: lo pondra su evento cuando este su diseno. Uso: ruby tools/hangar_rex.rb
require_relative "blocks/blocks_map"; require_relative "base_events"
HANGAR_REX = 130
SW_HANGAR_EXIT = 259                                                 # la salida del hangar, abierta (tras Liquid)
HRP = JSON.parse(File.read("work/blocks/hangar_rex_points.json"))

def hangar_rex_events
  it = HRP["items"]; ev = {}
  ev[1] = item_ball(1, *it["ration"], ":HYPERPOTION")
  ev[2] = item_ball(2, *it["ammo1"], ":ULTRABALL", 2)
  ev[3] = item_ball(3, *it["stun"], ":STUNGRENADE", 2)
  ev[4] = item_ball(4, *it["ammo2"], ":ULTRABALL", 2)
  ev[5] = item_ball(5, *it["ammo3"], ":ULTRABALL", 2)
  ev[6] = item_ball(6, *it["chaff"], ":CHAFFGRENADE", 2)
  # la salida (la corredera de las salidas laterales, tools/door_side.py): cerrada hasta despues de Liquid; la otra casilla del hueco, igual
  shut = cmds { se "MGS doorbuzz"; whisper "Snake", "Cerrada..." }
  dx, dy = HRP["door"]
  ev[10] = event(10, "Puerta", dx, dy, [page(graphic: "door_side", dir: 2, list: shut), page(graphic: "door_side", dir: 8, switch: SW_HANGAR_EXIT, through: true)])
  ev[11] = event(11, "Puerta", dx, dy - 1, [page(graphic: "door_block", dir: 2, list: shut), page(switch: SW_HANGAR_EXIT)])
  ev
end

build_blocks_map(json: "work/blocks/hangar_rex_blocks.json", tileset_id: 74, map_id: HANGAR_REX, name: "REX Hangar", bgm: "Muelle",
                 events: hangar_rex_events, switches: { SW_HANGAR_EXIT => "Hangar de REX: salida abierta" })
