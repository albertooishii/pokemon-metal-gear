# Anade la animacion 11 "Puddle splash" (clon de "Grass rustle" con el grafico Overworld splash). Parte de tools/orig/.
require_relative "rxdata"
anims = rx_load("tools/orig/Animations.rxdata")
a = Marshal.load(Marshal.dump(anims[1]))
a.instance_variable_set(:@id, 11); a.instance_variable_set(:@name, "Puddle splash"); a.instance_variable_set(:@animation_name, "Overworld splash")
pats = [0, 0, 0, 1, 1, 1, 2, 2, 2]
a.instance_variable_get(:@frames).each_with_index do |f, i|
  cd = f.instance_variable_get(:@cell_data); hdr = cd.raw[0, 20]; v = cd.raw[20..].unpack("s*"); v[0] = pats[i]; v[2] = -8
  cd.raw = hdr + v.pack("s*")
end
anims[11] = a
rx_save("game/Data/Animations.rxdata", anims)
puts "animacion 11 lista (#{anims.size - 1} animaciones)"
