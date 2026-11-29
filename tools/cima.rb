# La cima del ultimo piso de las VR Missions (mapa 152, Rojo), de tools/blocks/cima_blocks.py: la montana volcanica nevada sobre el vacio
# de la VR, con Rojo de espaldas en la cima. Se llega desde la sala de combate en su piso (MGVR.summit, vr.rb: la sala se convierte en la
# cima, Snake sube solo hasta Rojo y al combate).
# Uso: ruby tools/cima.rb (despues de PYTHONPATH=tools/pilfix python3 tools/blocks/cima_blocks.py)
require_relative "blocks/blocks_map"
require "json"

CP = JSON.parse(File.read("work/blocks/cima_points.json"))
CIMA = 152

def cima_events
  { 1 => event(1, "Rojo", *CP["rojo"], [page(graphic: "trainer_VR_ROJO", dir: 8)]) }   # (de espaldas, mirando al vacio)
end

build_blocks_map(json: "work/blocks/cima_blocks.json", tileset_id: 92, map_id: CIMA, name: "VR Missions Cima", bgm: "",
                 bgs: ["Viento helado", 35], events: cima_events)
