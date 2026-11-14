#===============================================================================
# Pokemon Metal Gear: Snake deja huellas en la nieve (Klein Footprints del kit Essentials-BW, adaptado): al salir de una casilla de nieve,
# una huella hundida (Pictures/footprints, de tools/huellas.py) en la direccion en que anda, que se va borrando. La nieve se reconoce por
# su baldosa del suelo: clara y fria, sin nada encima (la cache por baldosa de cada tileset). Otros suelos que no son nieve tambien
# las dejan con la etiqueta de terreno :Prints (el suelo helado del campo de minas del Pasillo subterraneo). Tambien las deja quien
# lleve mg_prints (Meryl cruzando el campo de minas): las suyas no se borran hasta salir del mapa (MGS1), o hasta que deje otro rastro
# (fade: Sniper Wolf, que cambia de escondite: wolf_campo.rb); al volver a montar el mapa (un GAME OVER), se borran todas.
#===============================================================================
GameData::TerrainTag.register({
  :id        => :Prints,
  :id_number => 19
})

module MGFootprints
  LIFE = 6.0                                                            # segundos hasta borrarse
  FADE = 2.0                                                            # (las de un rastro anterior, al dejar otro)
  START = 230                                                           # opacidad al dejarla
  module_function

  def snow?(x, y)
    m = $game_map
    return false if !m.valid?(x, y)
    return true if m.terrain_tag(x, y).id == :Prints
    ids = [0, 1, 2].map { |l| m.data[x, y, l].to_i }
    return false if ids[0] < 384 || look(m.tileset_name, ids[0]) != :snow
    ids[1..].all? { |id| id.zero? || (id >= 384 && look(m.tileset_name, id) != :solid) }   # (encima, nada o algo casi transparente o nieve)
  end

  def look(name, id)
    key = [name, id]; @look ||= {}
    @look[key] = sample(name, id - 384) if !@look.key?(key)
    @look[key]
  end

  def sample(name, idx)                                                 # :snow (clara y algo azulada), :clear (casi vacia) o :solid
    bmp = RPG::Cache.tileset(name); ox = (idx % 8) * 32; oy = (idx / 8) * 32
    r = g = b = n = tot = 0
    (2...32).step(5) do |yy|
      (2...32).step(5) do |xx|
        tot += 1; c = bmp.get_pixel(ox + xx, oy + yy); next if c.alpha < 200
        r += c.red; g += c.green; b += c.blue; n += 1
      end
    end
    return :clear if n < tot * 0.3
    r /= n; g /= n; b /= n
    (r + g + b) / 3 > 175 && b >= r - 4 ? :snow : :solid
  end

  def leave(x, y, dir, life = LIFE, who = nil)                          # (life nil: hasta salir del mapa; who, de quien son)
    return if !snow?(x, y) || !$scene.is_a?(Scene_Map)
    vp = $scene.spriteset&.viewport1 rescue nil
    vp ||= Spriteset_Map.viewport
    s = Sprite.new(vp); s.bitmap = RPG::Cache.picture("footprints"); s.z = 1
    s.src_rect.set({ 2 => 0, 8 => 1, 6 => 2, 4 => 3 }.fetch(dir, 0) * 32, 0, 32, 32)
    (@prints ||= []) << [s, x, y, System.uptime, $game_map.map_id, life, who]
  end

  # su rastro de antes se va borrando (deja otro)
  def fade(who) = @prints&.each { |p| (p[3] = System.uptime; p[5] = FADE) if p[6].equal?(who) && p[5].nil? }
  def clear = (@prints&.each { |s, *| s.dispose if !s.disposed? }; @prints = [])

  def update
    return if !@prints
    @prints.reject! do |s, x, y, t, map, life, _who|
      k = life ? (System.uptime - t) / life : 0
      if k >= 1 || map != $game_map&.map_id || s.disposed? then s.dispose if !s.disposed?; next true end
      sx, sy = MGMoveAnim.tile_screen(x, y); s.x = sx - 16; s.y = sy - 32
      s.opacity = START * (1 - k)
      false
    end
  end
end

class Game_Player
  alias __mg_foot_update update unless method_defined?(:__mg_foot_update) || private_method_defined?(:__mg_foot_update)
  def update
    ox, oy, od = @x, @y, @direction
    __mg_foot_update
    MGFootprints.leave(ox, oy, @direction) if [ox, oy] != [@x, @y] && !jumping? && !transparent
  end
end

class Game_Character
  attr_accessor :mg_prints                                              # deja huellas que no se borran (Meryl en el campo de minas)
end

class Game_Event
  alias __mg_foot_ev_update update unless method_defined?(:__mg_foot_ev_update) || private_method_defined?(:__mg_foot_ev_update)
  def update
    ox, oy = @x, @y
    __mg_foot_ev_update
    MGFootprints.leave(ox, oy, @direction, nil, self) if @mg_prints && [ox, oy] != [@x, @y] && !jumping? && !transparent
  end
end

class Game_Map
  alias __mg_foot_setup setup unless method_defined?(:__mg_foot_setup) || private_method_defined?(:__mg_foot_setup)
  def setup(map_id)
    MGFootprints.clear
    __mg_foot_setup(map_id)
  end
end

class Scene_Map
  alias __mg_foot_update_spritesets updateSpritesets unless method_defined?(:__mg_foot_update_spritesets) || private_method_defined?(:__mg_foot_update_spritesets)
  def updateSpritesets(*args)
    __mg_foot_update_spritesets(*args)
    MGFootprints.update
  end
end
