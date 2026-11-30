#===============================================================================
# Pokemon Metal Gear: aguas termales. Vapor que sube de unas zonas del mapa (las termas del bosque de la isla Akun; mas adelante, las fumarolas del crater):
# bocanadas suaves de MGPuffs (objetos.rb), cada poco, en un punto al azar de cada zona, que suben despacio y se deshacen. Las zonas, de
# Data/mg_vents.rxdata ({mapa => [[x, y, rx, ry], ...]}: elipses en px del mapa), que escribe el .rb de cada mapa (tools/bosque.rb)
#===============================================================================
module MGVents
  EVERY = 0.25                                                            # (cada cuanto sale una bocanada, en cada zona)
  module_function

  def cloud(tint = nil)                                                   # una nube blanda a pixel x2: mas densa en el centro, en 3 tonos (tint: su
    r, g, b = tint || [236, 240, 240]                                     #   color, [r, g, b]; sin el, blanca: el vaho de las termas y del crater)
    c = (@clouds ||= {})[[r, g, b]]
    return c if c && !c.disposed?
    c = @clouds[[r, g, b]] = Bitmap.new(28, 18)
    (0...14).each do |i|
      (0...9).each do |j|
        d = (((i - 6.5) / 7.0)**2) + (((j - 4.5) / 4.5)**2)
        next if d >= 1
        c.fill_rect(i * 2, j * 2, 2, 2, Color.new(r, g, b, d < 0.3 ? 150 : d < 0.65 ? 100 : 50))
      end
    end
    c
  end

  def zones = ((@data ||= (load_data("Data/mg_vents.rxdata") rescue {}))[$game_map&.map_id] || [])

  def update
    return if !$scene.is_a?(Scene_Map) || (z = zones).empty?
    now = System.uptime
    return if @next && now < @next
    @next = now + EVERY
    z.each do |x, y, rx, ry, tint|
      a = rand * Math::PI * 2; r = Math.sqrt(rand) * 0.85
      MGPuffs.add(x + (Math.cos(a) * rx * r), y + (Math.sin(a) * ry * r), rise: 34, life: 3.0, drift: rand(-5..5), bmp: cloud(tint), zoom: [0.8, 1.8])
    end
  end
end

class Scene_Map
  alias __mg_vents_update_spritesets updateSpritesets unless method_defined?(:__mg_vents_update_spritesets) || private_method_defined?(:__mg_vents_update_spritesets)
  def updateSpritesets(*args)
    __mg_vents_update_spritesets(*args)
    MGVents.update
    MGHotSpring.update
  end
end

#-------------------------------------------------------------------------------
# Las termas en las que se mete Snake (el agua Puddle de un mapa con vapor, dentro de una de sus zonas): el agua le llega por el pecho y, mientras
# esta dentro, quieto o andando, cada segundo cura a cada Pokemon del equipo que no este debilitado 1/6 de sus PS. Sin salvajes dentro.
#-------------------------------------------------------------------------------
module MGHotSpring
  DEPTH = 30                                                              # px del sprite bajo el agua (en los charcos, 18)
  EVERY = 1.0                                                             # segundos entre curas
  module_function

  def in?(ch = $game_player)
    return false unless ch.map.terrain_tag(ch.x, ch.y).id == :Puddle
    px, py = (ch.x * 32) + 16, (ch.y * 32) + 16
    MGVents.zones.any? { |x, y, rx, ry| (((px - x) / (rx + 16.0))**2) + (((py - y) / (ry + 16.0))**2) < 1 }
  end

  def hurt = $player.party.select { |pk| !pk.egg? && !pk.fainted? && pk.hp < pk.totalhp }

  def update
    return (@t = nil) if !$scene.is_a?(Scene_Map) || !in?
    now = System.uptime
    if !@t                                                                # (al meterse)
      @t = now
      MGPop.say($game_player, _INTL("El agua termal reconforta a tu equipo.")) if hurt.any?
      return
    end
    return if now - @t < EVERY
    @t = now
    (h = hurt).each { |pk| pk.hp = [pk.hp + (pk.totalhp / 6.0).ceil, pk.totalhp].min }
    MGPop.say($game_player, _INTL("¡Tu equipo está como nuevo!")) if h.any? && hurt.empty?
  end
end

class Game_Character
  alias __mg_spring_calculate_bush_depth calculate_bush_depth unless method_defined?(:__mg_spring_calculate_bush_depth) || private_method_defined?(:__mg_spring_calculate_bush_depth)
  def calculate_bush_depth
    __mg_spring_calculate_bush_depth
    @bush_depth = MGHotSpring::DEPTH if !@mg_bush_override && @tile_id == 0 && !jumping? && self.map.valid?(@x, @y) && MGHotSpring.in?(self)
  end
end

class PokemonEncounters
  alias __mg_spring_encounter_possible_here? encounter_possible_here? unless method_defined?(:__mg_spring_encounter_possible_here?)
  def encounter_possible_here? = !MGHotSpring.in? && __mg_spring_encounter_possible_here?
end
