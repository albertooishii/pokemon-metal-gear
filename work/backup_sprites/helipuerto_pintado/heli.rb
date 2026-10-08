# Helipuerto (mapa 77, tileset 22) e interiores: camion (mapa 79, tileset 23) y almacen (mapa 80, tileset 24). Uso: ruby tools/heli.rb (despues de tools/dock.rb)
require_relative "bake"; require_relative "heli_events"; require_relative "truck_events"
bake_map(json: "tools/baked/heli.json", tileset_id: 22, map_id: 77, name: "Shadow Moses Heliport", bgm: "Muelle", events: heli_events,
         switches: { SW_HELI_INTRO => "MG: escena del helipuerto", SW_LIFT_TITLE => "MG: titulo del ascensor visto" })
bake_map(json: "tools/baked/truck.json", tileset_id: 23, map_id: 79, name: "Heliport Truck", bgm: "Muelle", events: truck_events)
bake_map(json: "tools/baked/store.json", tileset_id: 24, map_id: 80, name: "Heliport Store", bgm: "Muelle", events: store_events,
         switches: { 109 => "MG: Nastasha presentada" })
