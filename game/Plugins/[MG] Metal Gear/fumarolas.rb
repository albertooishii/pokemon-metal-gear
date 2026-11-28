#===============================================================================
# Pokemon Metal Gear: vapor que sube de unas zonas del mapa (las termas del bosque de la isla Akun; mas adelante, las fumarolas del crater):
# bocanadas suaves de MGPuffs (objetos.rb), cada poco, en un punto al azar de cada zona, que suben despacio y se deshacen. Las zonas, de
# Data/mg_vents.rxdata ({mapa => [[x, y, rx, ry], ...]}: elipses en px del mapa), que escribe el .rb de cada mapa (tools/bosque.rb)
#===============================================================================
module MGVents
  EVERY = 0.25                                                            # (cada cuanto sale una bocanada, en cada zona)
  module_function

  def cloud                                                               # una nube blanda a pixel x2: mas densa en el centro, en 3 tonos
    return @cloud if @cloud && !@cloud.disposed?
    @cloud = Bitmap.new(28, 18)
    (0...14).each do |i|
      (0...9).each do |j|
        d = (((i - 6.5) / 7.0)**2) + (((j - 4.5) / 4.5)**2)
        next if d >= 1
        @cloud.fill_rect(i * 2, j * 2, 2, 2, Color.new(236, 240, 240, d < 0.3 ? 150 : d < 0.65 ? 100 : 50))
      end
    end
    @cloud
  end

  def zones = ((@data ||= (load_data("Data/mg_vents.rxdata") rescue {}))[$game_map&.map_id] || [])

  def update
    return if !$scene.is_a?(Scene_Map) || (z = zones).empty?
    now = System.uptime
    return if @next && now < @next
    @next = now + EVERY
    z.each do |x, y, rx, ry|
      a = rand * Math::PI * 2; r = Math.sqrt(rand) * 0.85
      MGPuffs.add(x + (Math.cos(a) * rx * r), y + (Math.sin(a) * ry * r), rise: 34, life: 3.0, drift: rand(-5..5), bmp: cloud, zoom: [0.8, 1.8])
    end
  end
end

class Scene_Map
  alias __mg_vents_update_spritesets updateSpritesets unless method_defined?(:__mg_vents_update_spritesets) || private_method_defined?(:__mg_vents_update_spritesets)
  def updateSpritesets(*args)
    __mg_vents_update_spritesets(*args)
    MGVents.update
  end
end
