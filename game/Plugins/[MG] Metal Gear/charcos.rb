#===============================================================================
# Pokemon Metal Gear: charcos. Pisarlos salpica y hace ruido: los guardias de ronda que esten cerca
# van a mirar (como en MGS1). Las casillas con charco las exporta tools/dock.rb a Data/mg_puddles.json.
#===============================================================================
module MGPuddles
  HEAR_RANGE = 6            # casillas
  module_function

  def cells(map_id)
    @cells ||= begin
      raw = File.exist?("Data/mg_puddles.json") ? File.read("Data/mg_puddles.json") : "{}"
      raw.scan(/"(\d+)":\s*\[(.*?)\]\]/).to_h { |id, list| [id.to_i, list.scan(/(\d+),\s*(\d+)/).map { |x, y| [x.to_i, y.to_i] }] }
    end
    @cells[map_id] || []
  end

  def puddle?(x, y) = cells($game_map.map_id).include?([x, y])

  def splash(x, y)                                                  # (lo que se ve: las ondas a los pies, MGRipple)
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
# Agua que envenena (las aguas residuales radiactivas del foso de la base de REX): al meterse, un Pokemon del equipo queda
# envenenado y, andando dentro, otro cada EVERY pasos (uno al azar de los que les puede afectar, MGGas.poisonable).
#-------------------------------------------------------------------------------
module MGToxicWater
  MAPS = [126]              # la planta baja de la base de REX (su foso)
  EVERY = 4                 # pasos dentro del agua entre un envenenamiento y el siguiente

  def self.step
    return @steps = nil unless MAPS.include?($game_map.map_id) && $game_map.terrain_tag($game_player.x, $game_player.y).id == :Puddle
    @steps = @steps ? @steps + 1 : 0
    return unless @steps % EVERY == 0 && (pk = MGGas.poisonable.sample)
    pk.status = :POISON; pk.statusCount = 0
    MGPop.say($game_player, _INTL("¡El agua radiactiva ha envenenado a {1}!", pk.name))
  end
end

EventHandlers.add(:on_player_step_taken, :mg_toxic_water, proc { MGToxicWater.step })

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
    return if !self.map.passable?(@x, @y, 0)                          # (solo en agua que se pisa: las rocas de la orilla tambien son charco,
    #                                                                    y el Krabby que anda por ellas se hundia: el autor)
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
    pbSEPlay("Puddle step")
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
    mg_water_line(ev.bush_depth.to_i) if @sprite.visible
  end

  # En el agua (el Muelle, las termas...) se le hunde la parte de abajo (bush_depth): Essentials refleja desde el borde de abajo del dibujo,
  # y el reflejo salia mas de una casilla por debajo (el doble de lo hundido; el autor). Se refleja desde la linea del agua, sin lo sumergido
  def mg_water_line(d)
    return if d <= 0
    ps = @parent_sprite; h = ps.src_rect.height; return if d >= h
    zy = TilemapRenderer::ZOOM_Y
    bottom = ps.y - (ps.oy * zy) + (h * zy)                               # (el borde de abajo del dibujo)
    @sprite.src_rect.set(ps.src_rect.x, ps.src_rect.y, ps.src_rect.width, h - d)
    @sprite.oy = -event.bob_height * 2
    @sprite.y = bottom + ((h - (2 * d) - 2) * zy)                         # (la fila r va a la altura del agua + (h - d - r): espejo en el agua)
  end
end

#-------------------------------------------------------------------------------
# Ondas en el agua (Klein Water Bubbles del kit Essentials-BW, en nuestros colores: Pictures/water_ripple, tools/agua_ondas.py): por el agua
# del Muelle (terrain tag Puddle), un charco, el agua de los conductos o una terma, en cada casilla de agua que Snake deja se queda una onda
# que se apaga, como las huellas en la nieve. A los pies, mientras anda, nada: era demasiado (el autor)
#-------------------------------------------------------------------------------
module MGRipple
  TRAIL = 0.9                                                           # segundos que dura la onda que se queda atras
  module_function

  def wet_at?(x, y) = $game_map.terrain_tag(x, y).id == :Puddle || MGPuddles.puddle?(x, y)

  def ripple_sprite
    s = Sprite.new(Spriteset_Map.viewport); s.bitmap = RPG::Cache.picture("water_ripple")
    w = s.bitmap.height; s.ox = w / 2; s.oy = w - 6; s.src_rect.set(0, 0, w, w)
    s
  end

  def leave(x, y)
    return if !$scene.is_a?(Scene_Map) || !wet_at?(x, y)
    (@trail ||= []) << [ripple_sprite, x, y, System.uptime, $game_map.map_id]
  end

  def update_trail                                                      # (pasa por sus fotogramas y se borra, en su casilla)
    return if !@trail
    @trail.reject! do |s, x, y, t, map|
      k = (System.uptime - t) / TRAIL
      if k >= 1 || map != $game_map&.map_id then s.dispose; next true end
      w = s.bitmap.height
      s.src_rect.x = [(k * 3).to_i, 2].min * w
      s.x, s.y = MGMoveAnim.tile_screen(x, y); s.z = 1
      s.opacity = 220 * (1 - k)
      false
    end
  end
end

class Scene_Map
  alias __mg_ripple_update_spritesets updateSpritesets unless method_defined?(:__mg_ripple_update_spritesets) || private_method_defined?(:__mg_ripple_update_spritesets)
  def updateSpritesets(*args)
    __mg_ripple_update_spritesets(*args)
    MGRipple.update_trail
  end
end

class Game_Player
  alias __mg_ripple_update update unless method_defined?(:__mg_ripple_update) || private_method_defined?(:__mg_ripple_update)
  def update
    ox, oy = @x, @y
    __mg_ripple_update
    MGRipple.leave(ox, oy) if [ox, oy] != [@x, @y] && !jumping? && !transparent
  end
end
