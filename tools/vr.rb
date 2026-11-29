# Las VR Missions (posjuego, MGVR de vr.rb): la recepcion (mapa 150) y la sala de combate (151), de tools/blocks/vr_blocks.py (boceto
# aprobado: work/planos/vr_plano.py). Se llega por la capsula del laboratorio de Otacon (tools/lab_events.rb, MGVR.enter_sim).
#   Recepcion: Otacon, holograma, tras el mostrador (se le habla desde delante: la modalidad); la pantalla de las marcas; el PC; la
#   plataforma ambar a la sala (se enciende al elegir modalidad: subiendo a ella); la de conexion (se llega a su centro; bajando por ella,
#   al laboratorio). Plataformas, no puertas (el autor).
#   Sala: el evento de los combates (autorun con su A, que pone la plataforma: MGVR.arena) y el rival, que baja en la suya. Sin salida:
#   se vuelve sola a la recepcion.
# Uso: ruby tools/vr.rb (despues de PYTHONPATH=tools/pilfix python3 tools/blocks/vr_blocks.py)
require_relative "blocks/blocks_map"
require "json"

VP = JSON.parse(File.read("work/blocks/vr_points.json"))
LOBBY, ROOM = 150, 151
SW_VR_CLEARED = 274                                                      # (VR Missions superadas: el diploma, MGVR::SW_CLEARED)

def vr_lobby_events
  p = VP["recepcion"]; ev = {}
  ox, oy = p["otacon"]
  ev[1] = event(1, "Otacon holograma", ox, oy, [page(graphic: "otacon", dir: 2, through: true)])   # (holograma: su efecto, vr.rb)
  id = 2
  p["counter_talk"].each { |x, y| ev[id] = event(id, "Mostrador", x, y - 1, [page(list: cmds { script "MGVR.lobby" })]); id += 1 }   # (se le habla
  p["screen"].each { |x, y| ev[id] = event(id, "Marcas", x, y - 1, [page(list: cmds { script "MGVR.show_records" })]); id += 1 }    #   por encima)
  p["to_room"].each do |x, y|                                                  # (la plataforma a la sala: al subir a su fila de arriba)
    ev[id] = event(id, "A la sala", x, y, [page(trigger: 1, list: cmds { script "MGVR.to_room" })]); id += 1
  end
  p["pc"].each { |x, y| ev[id] = event(id, "PC", x, y + 1, [page(dir: 8, list: cmds { script "pbPokeCenterPC" })]); id += 1 }
  ev[id] = event(id, "Diploma offset(0,-8)", ox, oy - 1, [page, page(graphic: "diploma_vr", through: true, switch: SW_VR_CLEARED)]); id += 1   # (el
  #                                                                         trofeo: en la pared, detras de Otacon (el autor), a la vista desde el mostrador; tools/diploma_vr.py)
  p["pad"].select { |_x, y| y == p["pad"].map(&:last).max }.each do |x, y|   # (salida: bajando por la plataforma, al laboratorio)
    ev[id] = event(id, "Desconectar", x, y, [page(trigger: 1, list: cmds { script "MGVR.leave" })]); id += 1
  end
  ev
end

def vr_room_events
  s = VP["sala"]; ev = {}
  ev[1] = event(1, "Combates", 0, 0, [page, page(trigger: 3, self_sw: "A", list: cmds { script "MGVR.arena" })])
  ev[2] = event(2, "Rival", *s["rival"], [page(dir: 2, through: true)])           # (su grafico lo pone MGVR.descend)
  ev
end

VR_BGM = ->(name) { File.exist?("game/Audio/BGM/#{name}.ogg") ? name : "Battle Frontier" }   # (las de Pokemon Anil, en cuanto esten)
build_blocks_map(json: "work/blocks/vr_recepcion_blocks.json", tileset_id: 90, map_id: LOBBY, name: "VR Missions", bgm: VR_BGM.("Torre Batalla"),
                 events: vr_lobby_events, switches: { SW_VR_CLEARED => "VR Missions superadas" })
build_blocks_map(json: "work/blocks/vr_sala_blocks.json", tileset_id: 91, map_id: ROOM, name: "VR Missions Sala", bgm: VR_BGM.("Batalla Jefe Torre"),
                 events: vr_room_events)
