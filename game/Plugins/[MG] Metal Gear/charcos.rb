#===============================================================================
# Pokemon Metal Gear: charcos. Pisarlos salpica y hace ruido: los guardias de ronda que esten cerca
# van a mirar (como en MGS1). Las casillas con charco las exporta tools/dock.rb a Data/mg_puddles.json.
#===============================================================================
module MGPuddles
  HEAR_RANGE = 6            # casillas
  SPLASH_ANIMATION_ID = 11  # "Puddle splash" (tools/animations.rb)
  module_function

  def cells(map_id)
    @cells ||= begin
      raw = File.exist?("Data/mg_puddles.json") ? File.read("Data/mg_puddles.json") : "{}"
      raw.scan(/"(\d+)":\s*\[(.*?)\]\]/).to_h { |id, list| [id.to_i, list.scan(/(\d+),\s*(\d+)/).map { |x, y| [x.to_i, y.to_i] }] }
    end
    @cells[map_id] || []
  end

  def puddle?(x, y) = cells($game_map.map_id).include?([x, y])

  def splash(x, y)
    if deep?($game_player)                                          # gateando en el agua: salpica la cabeza (media casilla por delante) y por encima
      ch = $game_player; d = ch.direction
      ox = (d == 6 ? 0.45 : d == 4 ? -0.45 : 0); oy = (d == 2 ? 0.45 : d == 8 ? -0.45 : 0)
      spr = $scene.spriteset($game_map.map_id)&.addUserAnimation(SPLASH_ANIMATION_ID, x + ox, y + oy, true, 3)
      spr&.define_singleton_method(:setCoords) do                   # va pegada a la cabeza mientras Snake sigue gateando
        self.x = (((ch.real_x + (ox * Game_Map::REAL_RES_X)) - $game_map.display_x) / Game_Map::X_SUBPIXELS).ceil + (Game_Map::TILE_WIDTH / 2)
        self.y = (((ch.real_y + (oy * Game_Map::REAL_RES_Y)) - $game_map.display_y) / Game_Map::Y_SUBPIXELS).ceil + Game_Map::TILE_HEIGHT
      end
    else
      $scene.spriteset($game_map.map_id)&.addUserAnimation(SPLASH_ANIMATION_ID, x, y, true, 1)
    end
    pbSEPlay("Puddle step")
    MGGuard.noise(x, y, HEAR_RANGE)
  end
end

EventHandlers.add(:on_player_step_taken, :mg_puddle_noise,
  proc {
    MGPuddles.splash($game_player.x, $game_player.y) if MGPuddles.puddle?($game_player.x, $game_player.y) || MGPuddles.deep?($game_player)
  }
)

#-------------------------------------------------------------------------------
# Agua del muelle (terrain tag Puddle): cubre la parte baja de quien esta dentro, quieto o moviendose,
# en vez de que parezca que camina por encima.
#-------------------------------------------------------------------------------
module MGPuddles
  WATER_DEPTH = 18          # px del sprite que quedan bajo el agua (el sprite mide 64)
  DEEP_DEPTH = 18           # agua de los conductos: gateando, queda el cuerpo bajo el agua y asoma la cabeza (ajustable)

  # Agua honda de los conductos (etiqueta Puddle en un mapa de gatear): chapotea a cada paso y cubre mas
  def self.deep?(char) = Game_Player::CRAWL_MAPS.include?(char.map.map_id) && char.map.terrain_tag(char.x, char.y).id == :Puddle
end

class Game_Character
  alias __mg_water_calculate_bush_depth calculate_bush_depth unless method_defined?(:__mg_water_calculate_bush_depth) || private_method_defined?(:__mg_water_calculate_bush_depth)
  def calculate_bush_depth
    __mg_water_calculate_bush_depth
    return if @tile_id > 0 || @always_on_top || jumping? || !self.map.valid?(@x, @y)
    @bush_depth = (MGPuddles.deep?(self) ? MGPuddles::DEEP_DEPTH : MGPuddles::WATER_DEPTH) if self.map.terrain_tag(@x, @y).id == :Puddle
  end
end

# Salir del agua (llegada al muelle): Snake sube desde debajo de la superficie. La linea del agua se queda fija:
# el sprite asciende (desplazamiento vertical) y lo que esta por debajo de la superficie no se ve, hasta quedar
# con el agua por la cintura (WATER_DEPTH). Antes del transporte, MGPuddles.submerge lo deja oculto bajo el agua.
module MGPuddles
  RISE = 48                                            # px que sube: con 48 + 18 = 66 empieza del todo bajo el agua

  def self.set_rise(char, r)
    char.instance_variable_set(:@mg_rise, r)
    char.instance_variable_set(:@mg_bush_override, r ? WATER_DEPTH + r : nil)
    char.calculate_bush_depth
  end

  def self.submerge(char = $game_player) = set_rise(char, RISE)

  def self.emerge(char = $game_player, secs = 1.3)
    set_rise(char, RISE)
    t0 = System.uptime                                 # burbujas que suben antes de asomar
    while System.uptime - t0 < 0.8
      Graphics.update; Input.update; pbUpdateSceneMap
    end
    $scene.spriteset.addUserAnimation(SPLASH_ANIMATION_ID, char.x, char.y, true, 1); pbSEPlay("Puddle step")
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / secs, 1].min
      e = 1 - ((1 - k)**3)                             # sale rapido y se asienta despacio
      set_rise(char, (RISE * (1 - e)).round)
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    set_rise(char, nil)
  end
end

class Game_Character
  alias __mg_emerge_calculate_bush_depth calculate_bush_depth unless method_defined?(:__mg_emerge_calculate_bush_depth) || private_method_defined?(:__mg_emerge_calculate_bush_depth)
  def calculate_bush_depth
    __mg_emerge_calculate_bush_depth
    @bush_depth = @mg_bush_override if @mg_bush_override
  end

  alias __mg_emerge_screen_y screen_y unless method_defined?(:__mg_emerge_screen_y) || private_method_defined?(:__mg_emerge_screen_y)
  def screen_y
    __mg_emerge_screen_y + (@mg_rise || 0)
  end
end

# El reflejo de los personajes solo se ve sobre agua (casilla de debajo con reflejos). Essentials lo dibuja debajo del
# mapa y asomaba por el negro de fuera de los mapas pequenos (interiores) como si fuera agua.
class Sprite_Reflection
  alias __mg_reflection_update update unless method_defined?(:__mg_reflection_update) || private_method_defined?(:__mg_reflection_update)
  def update
    __mg_reflection_update
    return if !@sprite || disposed?
    ev = event
    tag = ($game_map.terrain_tag(ev.x, ev.y + 1) rescue nil)
    @sprite.visible = false unless tag&.shows_reflections && $game_map.valid?(ev.x, ev.y + 1)
  end
end
