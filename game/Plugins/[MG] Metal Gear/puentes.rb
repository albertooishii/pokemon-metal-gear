#===============================================================================
# Pokemon Metal Gear: mapas con dos niveles (Hangar de tanques). Todo el 2F son puentes de Essentials (etiqueta
# Bridge): con pbBridgeOn se pisa por arriba y, si no, se pasa por debajo. Al cambiar de mapa Essentials los apaga,
# asi que al llegar se encienden si se aparece en el 2F (conducto, puertas de los almacenes), y en las escaleras se
# encienden al pisar el peldano de arriba y se apagan en el de abajo. Datos: Data/mg_bridges.rxdata (tools/hangar.rb).
#===============================================================================
module MGBridge
  HEIGHT = 3
  module_function

  def data = (@data ||= (File.exist?("Data/mg_bridges.rxdata") ? load_data("Data/mg_bridges.rxdata") : {}))
  def here(key) = (data[$game_map.map_id] || {})[key]&.include?([$game_player.x, $game_player.y])

  def refresh(arriving = false)
    return if !data[$game_map&.map_id]
    if here(:top) || (arriving && (here(:arrive) || here(:upper))) then pbBridgeOn(HEIGHT)   # (se llega siempre por arriba)
    elsif here(:bottom) || arriving then pbBridgeOff
    end
  end
end

# Essentials llama a on_enter_map antes de colocar al jugador en el mapa nuevo: se comprueba despues del traslado
class Scene_Map
  alias __mg_bridge_transfer_player transfer_player unless method_defined?(:__mg_bridge_transfer_player) || private_method_defined?(:__mg_bridge_transfer_player)
  def transfer_player(*args)
    __mg_bridge_transfer_player(*args)
    MGBridge.refresh(true)
    MGLadder.arrive if defined?(MGLadder)
  end
end
EventHandlers.add(:on_player_step_taken, :mg_bridges, proc { MGBridge.refresh })

# Al cargar partida (empieza la escena del mapa): si se esta en el 2F, encenderlo (una partida guardada con el 2F
# apagado por error dejaba a Snake atrapado). En los puentes no se toca: alli no se sabe si va por encima o por debajo.
class Scene_Map
  alias __mg_bridge_main main unless method_defined?(:__mg_bridge_main) || private_method_defined?(:__mg_bridge_main)
  def main(*args)
    pbBridgeOn(MGBridge::HEIGHT) if MGBridge.data[$game_map&.map_id] && MGBridge.here(:upper)
    __mg_bridge_main(*args)
  end
end

#===============================================================================
# Niveles de los personajes (suelo / 2F) en los mapas con puentes. Snake va por arriba con pbBridgeOn; cada evento lleva
# su propio nivel (@mg_upper): empieza en el de su casilla y cambia al pisar el peldano de arriba o el de abajo de una
# escalera, como Snake. Con eso los guardias suben y bajan escaleras, pasan por debajo de las pasarelas aunque Snake
# este arriba, no chocan ni te pillan si estais en pisos distintos, y se dibujan encima (o, debajo, por los huecos de la rejilla).
#===============================================================================
module MGLevel
  module_function

  def map? = MGBridge.data[$game_map&.map_id]
  def upper?(ch)
    return $PokemonGlobal.bridge > 0 if ch.is_a?(Game_Player)
    f = ch.instance_variable_get(:@mg_as); return f if !f.nil?                    # (buscando camino: el piso que se prueba)
    return true if upper_only?(ch.x, ch.y)                                       # en una pasarela sin suelo debajo: arriba, seguro
    return false if !deck?(ch.x, ch.y) && !ch.moving?                            # fuera de las pasarelas: abajo, seguro
    v = ch.instance_variable_get(:@mg_upper)
    if v.nil?
      ev = ch.instance_variable_get(:@event)
      v = !!(ev && (MGBridge.data[ch.map_id] || {})[:arrive]&.include?([ev.x, ev.y]))
      ch.instance_variable_set(:@mg_upper, v)
    end
    v
  end
  # casillas del 2F sin nada que pisar debajo (las pasarelas pegadas a los muros): quien este ahi, esta arriba aunque su nivel
  # se haya perdido (al recargar el mapa, p. ej. al cargar partida, los eventos vuelven a calcularlo desde donde empezaron)
  def deck?(x, y)                                                                # casilla de pasarela (o del 2F) o de escalera
    d = map? or return false
    @deck ||= {}
    @deck[$game_map.map_id] ||= begin
      stairs = (d[:top] || []).zip(d[:bottom] || []).flat_map do |(tx, ty), b|   # (los peldanos de cada escalera, de arriba abajo:
        b ? (ty..b[1]).map { |yy| [tx, yy] } : []                                  #   ahi se puede estar en cualquiera de los dos pisos)
      end
      ((d[:upper] || []) | (d[:arrive] || []) | (d[:decks] || []) | stairs).to_h { |c| [c, true] }   # (decks: lo que se pisa por arriba
    end                                                                          #   y por debajo, como la plataforma del alto horno)
    @deck[$game_map.map_id][[x, y]]
  end
  # casilla de una escalera (o justo al pie o en lo alto de una)
  def stairs?(x, y)
    d = map? or return false
    (d[:top] || []).zip(d[:bottom] || []).any? { |(tx, ty), b| b && x == tx && (y + 1).between?(ty, b[1] + 2) }
  end
  def upper_only?(x, y)
    d = map? or return false
    @upper_only ||= {}
    @upper_only[$game_map.map_id] ||= ((d[:upper] || []) | (d[:arrive] || [])).select { |cx, cy| !with(false) { $game_map.playerPassable?(cx, cy, 0) } }.to_h { |c| [c, true] }   # (la del jugador: sin contar el puente)
    @upper_only[$game_map.map_id][[x, y]]
  end
  # un guardia vencido o estrangulado se queda en el piso donde ha caido, que es el de Snake (si no, al bajar Snake se le
  # podia dibujar en el otro: bajo la pasarela, visto solo por la rejilla)
  def stay(ev) = (ev.instance_variable_set(:@mg_upper, upper?($game_player)) if map? && ev.is_a?(Game_Event))
  def walker?(ch) = ch.is_a?(Game_Event) && ((ch.respond_to?(:mg_guard?) && ch.mg_guard?) || (defined?(Game_PokeEvent) && ch.is_a?(Game_PokeEvent)))
  def same?(a, b) = !map? || !(walker?(a) || walker?(b)) || upper?(a) == upper?(b)   # (solo cuenta para los guardias y los salvajes que
  #                                                                               se ven por el mapa: no chocan ni se tocan de un piso a otro)

  def with(upper)                                                                # pasabilidad como si se fuera por ese piso
    old = $PokemonGlobal.bridge; $PokemonGlobal.bridge = (upper ? MGBridge::HEIGHT : 0)
    yield
  ensure
    $PokemonGlobal.bridge = old
  end

  def as(ch, upper)                                                              # (para buscar caminos con otro piso: manda sobre
    old = ch.instance_variable_get(:@mg_as); ch.instance_variable_set(:@mg_as, upper)   #   donde este de verdad)
    yield
  ensure
    ch.instance_variable_set(:@mg_as, old)
  end

  def level_after(x, y, up)                                                      # el piso al pisar (x, y)
    d = map? or return up
    return true if d[:top]&.include?([x, y])
    return false if d[:bottom]&.include?([x, y])
    up
  end

  def under_deck?(x, y)                                                          # bajo una pasarela que tapa (puente con prioridad)
    return false if !$game_map.valid?(x, y)
    id = $game_map.data[x, y, 2] or return false
    id > 0 && GameData::TerrainTag.try_get($game_map.terrain_tags[id]).bridge && $game_map.priorities[id] >= 2
  end
end

class Game_Map
  alias __mg_level_passable passable? unless method_defined?(:__mg_level_passable)
  def passable?(x, y, d, self_event = nil)
    if self_event.is_a?(Game_Event) && MGLevel.map?
      return false if !valid?(x, y)
      return MGLevel.with(MGLevel.upper?(self_event)) { playerPassable?(x, y, d, self_event) }
    end
    __mg_level_passable(x, y, d, self_event)
  end
end

class Game_Character
  alias __mg_level_char_passable passable? unless method_defined?(:__mg_level_char_passable)
  def passable?(x, y, d, strict = false)
    return __mg_level_char_passable(x, y, d, strict) if !MGLevel.map?
    new_x = x + (d == 6 ? 1 : d == 4 ? -1 : 0)
    new_y = y + (d == 2 ? 1 : d == 8 ? -1 : 0)
    return false unless self.map.valid?(new_x, new_y)
    return true if @through
    m = strict ? :passableStrict? : :passable?
    return false unless self.map.send(m, x, y, d, self)
    return false unless self.map.send(m, new_x, new_y, 10 - d, self)
    self.map.events.each_value do |event|                                       # solo choca con quien esta en su mismo piso
      next if self == event || !event.at_coordinate?(new_x, new_y) || event.through || !MGLevel.same?(self, event)
      return false if self != $game_player || event.character_name != ""
    end
    return false if $game_player.x == new_x && $game_player.y == new_y && !$game_player.through &&
                    @character_name != "" && MGLevel.same?(self, $game_player)
    true
  end
end

class Game_Event                                                                 # (en Game_Event: focos.rb y escenas.rb ya la redefinen ahi)
  alias __mg_level_screen_z screen_z unless method_defined?(:__mg_level_screen_z)
  def screen_z(height = 0)
    z = __mg_level_screen_z(height)
    return z if z >= 999 || !MGLevel.map?
    return z if !MGLevel.upper?(self) || $PokemonGlobal.bridge > 0
    deck = self.map.priorities[self.map.data[x, y, 2]].to_i                    # arriba con Snake abajo: sobre la pasarela de su fila (baldosa:
    z = screen_y_ground + (32 * [deck, 2].max) + 2                              #   arriba de su fila + 32 por su prioridad + 33; la de un puente del
    rail = self.map.priorities[self.map.data[x, y, 1]].to_i == 1               #   alto horno crece hacia atras: sotano.Floor.deck_pri) y bajo su barandilla
    rail ? [z, screen_y_ground + 32].min : z                                    # delantera (+ 129; la de los mapas de bloques, sotano.Floor:
  end                                                                           # en su misma casilla, capa 2 con prioridad 1, + 65: justo debajo)
end

class Game_Event
  alias __mg_level_update update unless method_defined?(:__mg_level_update)
  def update
    __mg_level_update
    return if !MGLevel.map? || moving?
    @mg_upper = MGLevel.level_after(@x, @y, MGLevel.upper?(self))
  end

  alias __mg_level_touch check_event_trigger_touch unless method_defined?(:__mg_level_touch)
  def check_event_trigger_touch(dir)
    return if !MGLevel.same?(self, $game_player)
    __mg_level_touch(dir)
  end
end

class Game_Player
  alias __mg_level_player_touch check_event_trigger_touch unless method_defined?(:__mg_level_player_touch)
  def check_event_trigger_touch(dir)                                             # chocar contra un muro no despierta al guardia de otro piso
    return __mg_level_player_touch(dir) if !MGLevel.map?
    hidden = $game_map.events.values.reject { |e| MGLevel.same?(self, e) }
    hidden.each { |e| e.instance_variable_set(:@mg_saved_trigger, e.trigger); e.instance_variable_set(:@trigger, -1) }
    __mg_level_player_touch(dir)
  ensure
    hidden&.each { |e| e.instance_variable_set(:@trigger, e.instance_variable_get(:@mg_saved_trigger)) }
  end

  alias __mg_level_facing pbFacingEvent unless method_defined?(:__mg_level_facing)
  def pbFacingEvent(ignoreInterpreter = false)
    e = __mg_level_facing(ignoreInterpreter)
    e && MGLevel.same?(self, e) ? e : nil
  end
end

# Guardia (o salvaje) bajo una pasarela con Snake arriba: solo se le ve por los huecos de la rejilla (donde el tile del puente es
# transparente), igual que se ve a Snake desde abajo
module MGLevel
  def self.solid_mask(tile_id)                                                   # 32x32: true donde el tile del puente tapa
    @masks ||= {}
    key = [$game_map.tileset_name, tile_id]
    @masks[key] ||= begin
      bmp = RPG::Cache.tileset($game_map.tileset_name); i = tile_id - 384
      tx, ty = (i % 8) * 32, (i / 8) * 32
      Array.new(32) { |y| Array.new(32) { |x| bmp.get_pixel(tx + x, ty + y).alpha > 0 } }
    end
  end
end

class Sprite_Character
  alias __mg_level_sprite_update update unless method_defined?(:__mg_level_sprite_update)
  def update
    __mg_level_sprite_update
    mg_grate_mask
  end

  def mg_grate_mask
    ch = @character
    return if !self.bitmap || @tile_id != 0 || !ch.is_a?(Game_Event) || !MGLevel.map? || $PokemonGlobal.bridge == 0 ||
              MGLevel.upper?(ch) || !MGLevel.walker?(ch)
    w, h = self.src_rect.width, self.src_rect.height
    return if w <= 0 || h <= 0
    wx0 = ((self.x - self.ox) + ($game_map.display_x / Game_Map::X_SUBPIXELS)).round   # esquina del sprite en pixeles del mapa
    wy0 = ((self.y - self.oy) + ($game_map.display_y / Game_Map::Y_SUBPIXELS)).round   # (enteros: la camara puede ir en decimales)
    covered = false
    (wy0 / 32..(wy0 + h - 1) / 32).each { |cy| (wx0 / 32..(wx0 + w - 1) / 32).each { |cx| covered ||= MGLevel.under_deck?(cx, cy) } }
    return if !covered
    @mg_mask_bmp = Bitmap.new(w, h) if !@mg_mask_bmp || @mg_mask_bmp.disposed? || @mg_mask_bmp.width != w || @mg_mask_bmp.height != h
    m = @mg_mask_bmp; m.clear; cells = {}                                         # (mascara de cada casilla, una vez por fotograma)
    m.blt(0, 0, self.bitmap, self.src_rect)
    h.times do |py|
      wy = wy0 + py; cy = wy / 32
      run = nil
      (w + 1).times do |px|
        hide = false
        if px < w
          wx = wx0 + px; cx = wx / 32
          mk = cells.fetch([cx, cy]) { cells[[cx, cy]] = MGLevel.under_deck?(cx, cy) && MGLevel.solid_mask($game_map.data[cx, cy, 2]) }
          hide = mk && mk[wy % 32][wx % 32]
        end
        if hide then run ||= px
        elsif run then m.clear_rect(run, py, px - run, 1); run = nil
        end
      end
    end
    self.bitmap = m; self.src_rect.set(0, 0, w, h)
  end

  alias __mg_level_sprite_dispose dispose unless method_defined?(:__mg_level_sprite_dispose)
  def dispose
    @mg_mask_bmp&.dispose
    __mg_level_sprite_dispose
  end
end
