# Las VR Missions (posjuego, MGVR de vr.rb): la recepcion (mapa 150) y la sala de combate (151), de tools/blocks/vr_blocks.py (boceto
# aprobado: work/planos/vr_plano.py). Se llega por la capsula del laboratorio de Otacon (tools/lab_events.rb, MGVR.enter_sim).
#   Recepcion: Otacon, holograma, tras el mostrador (se le habla desde delante: la modalidad); la pantalla de las marcas; el PC; la puerta
#   de luz (se abre al elegir modalidad: a la sala); la plataforma de conexion (se llega a su centro; bajando por ella, al laboratorio).
#   Sala: el evento de los combates (autorun con su A, que pone la puerta: MGVR.arena) y el rival, que baja en su plataforma.
# Uso: ruby tools/vr.rb (despues de PYTHONPATH=tools/pilfix python3 tools/blocks/vr_blocks.py)
require_relative "blocks/blocks_map"
require "json"

VP = JSON.parse(File.read("work/blocks/vr_points.json"))
LOBBY, ROOM = 150, 151

def vr_lobby_events
  p = VP["recepcion"]; ev = {}
  ox, oy = p["otacon"]
  ev[1] = event(1, "Otacon", ox, oy, [page(graphic: "otacon", dir: 2, opacity: 190, through: true)])   # (holograma: algo transparente)
  id = 2
  p["counter_talk"].each { |x, y| ev[id] = event(id, "Mostrador", x, y - 1, [page(list: cmds { script "MGVR.lobby" })]); id += 1 }   # (se le habla
  p["screen"].each { |x, y| ev[id] = event(id, "Marcas", x, y - 1, [page(list: cmds { script "MGVR.show_records" })]); id += 1 }    #   por encima)
  p["gate"].each do |x, y|                                                     # (la puerta de luz: al ir hacia ella)
    ev[id] = event(id, "Puerta", x, y - 1, [page(trigger: 1, through: false, list: cmds { script "MGVR.gate" })]); id += 1
  end
  p["pc"].each { |x, y| ev[id] = event(id, "PC", x, y + 1, [page(dir: 8, list: cmds { script "pbPokeCenterPC" })]); id += 1 }
  p["pad"].select { |_x, y| y == p["pad"].map(&:last).max }.each do |x, y|   # (salida: bajando por la plataforma, al laboratorio)
    ev[id] = event(id, "Desconectar", x, y, [page(trigger: 1, list: cmds { script "MGVR.leave" })]); id += 1
  end
  ev
end

def vr_room_events
  s = VP["sala"]; ev = {}
  ev[1] = event(1, "Combates", 0, 0, [page, page(trigger: 3, self_sw: "A", list: cmds { script "MGVR.arena" })])
  ev[2] = event(2, "Rival", *s["rival"], [page(dir: 2, through: true)])           # (su grafico lo pone MGVR.descend)
  id = 3
  s["exit"].each { |x, y| ev[id] = event(id, "Salida", x, y, [page(trigger: 1, list: cmds { script "MGVR.back_to_lobby" })]); id += 1 }
  ev
end

build_blocks_map(json: "work/blocks/vr_recepcion_blocks.json", tileset_id: 90, map_id: LOBBY, name: "VR Missions", bgm: "Battle Frontier",
                 events: vr_lobby_events)
build_blocks_map(json: "work/blocks/vr_sala_blocks.json", tileset_id: 91, map_id: ROOM, name: "VR Missions Sala", bgm: "Battle Frontier",
                 events: vr_room_events)
