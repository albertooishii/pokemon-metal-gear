# Las salas del ultraespacio (posjuego, los ultraentes: el autor), de tools/blocks/ultra_blocks.py: una losa flotando en el vacio con el
# ultraente al fondo (evento 1: su dibujo lo pone MGUltra al llegar, ultra.rb; tras el combate, la grieta de salida). Se entra por las
# grietas de los escenarios del posjuego (tools/grietas.rb).
# Uso: ruby tools/ultra.rb (despues de PYTHONPATH=tools/pilfix python3 tools/blocks/ultra_blocks.py)
require_relative "blocks/blocks_map"
require "json"

ULTRA_ROOMS = { "cristales" => [153, 93], "roca" => [154, 94], "agua" => [155, 95], "natural" => [156, 96] }   # sala => mapa, tileset (las demas, por hacer)

def ultra_events(name)
  p = JSON.parse(File.read("work/blocks/ultra_#{name}_points.json"))
  { 1 => event(1, "Ultraente", *p["ub"], [page(through: false, list: cmds { script "MGUltra.use" })]) }   # (luego, la grieta de salida)
end

ULTRA_ROOMS.each do |name, (map, ts)|
  build_blocks_map(json: "work/blocks/ultra_#{name}_blocks.json", tileset_id: ts, map_id: map, name: "Ultraespacio", bgm: "", events: ultra_events(name))
end
