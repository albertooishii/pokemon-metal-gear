# Las guaridas de los legendarios (posjuego, la isla Akun: el autor), de tools/blocks/guaridas_blocks.py: una losa flotando en el vacio con
# el legendario al fondo (evento 1: su dibujo lo pone MGGuarida al llegar, guarida.rb; tras el combate, la grieta de salida). Se entra por
# las grietas de cada piso de la isla (tools/grietas.rb) y, la de Celebi, por la puerta de las ruinas del bosque (tools/bosque.rb).
# Uso: ruby tools/guaridas.rb [sala ...] (despues de PYTHONPATH=tools/pilfix python3 tools/blocks/guaridas_blocks.py)
require_relative "blocks/blocks_map"
require "json"

GUARIDAS = { "cristales" => [153, 93, "Zapdos"], "santuario" => [154, 94, "Ho-Oh"], "agua" => [155, 95, "Lugia"], "natural" => [156, 96, "Celebi"],
             "lava" => [157, 97, "Moltres"], "hielo" => [158, 98, "Articuno"] }   # sala => mapa, tileset, su legendario

def guarida_events(name)
  p = JSON.parse(File.read("work/blocks/guarida_#{name}_points.json"))
  { 1 => event(1, "Legendario", *p["legend"], [page(through: false, list: cmds { script "MGGuarida.use" })]) }   # (luego, la grieta de salida)
end

vents = File.exist?("game/Data/mg_vents.rxdata") ? rx_load("game/Data/mg_vents.rxdata") : {}   # (el vapor de la de lava: fumarolas.rb; en
GUARIDAS.each do |name, (map, _)|                                                                 #   Data/mg_vents.rxdata, con los de otros mapas)
  v = JSON.parse(File.read("work/blocks/guarida_#{name}_points.json"))["vents"] || []
  v.empty? ? vents.delete(map) : vents[map] = v
end
rx_save("game/Data/mg_vents.rxdata", vents)

GUARIDAS.each do |name, (map, ts, legend)|
  next if !ARGV.empty? && !ARGV.include?(name)
  build_blocks_map(json: "work/blocks/guarida_#{name}_blocks.json", tileset_id: ts, map_id: map, name: "#{legend} Lair", bgm: "", events: guarida_events(name))
end
