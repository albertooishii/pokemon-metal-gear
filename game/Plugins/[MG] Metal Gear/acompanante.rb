#===============================================================================
# Pokemon Metal Gear: acompanante. El evento del mapa llamado "Acompanante" (Meryl tras el aseo del almacen B1) va detras de Snake,
# con una casilla libre entre los dos (GAP: si no, la cinta de Snake le tapa): a cada paso suyo, a la casilla que dejo hace dos pasos,
# a su mismo paso. No bloquea (through). Si se ha quedado lejos (una escena, al volver al mapa...), aparece en esa casilla.
#===============================================================================
module MGFollow
  GAP = 1
  NAMES = { "meryl" => "Meryl" }                                          # (nombre de quien sigue a Snake, por su grafico)
  module_function

  def ev = $game_map&.events&.each_value&.find { |e| e.name == "Acompanante" && !e.character_name.to_s.empty? }
  # Snake se va en el ascensor (ascensor.rb): quien le sigue se queda esperando en esta planta, lo dice y sale de la cabina; al volver a la
  # planta, el evento vuelve a aparecer junto al ascensor y sigue a Snake otra vez
  def wait_here
    e = ev or return
    e.turn_toward_player
    pbMessage(_INTL("{1}: Te espero aquí, Snake. No tardes.", NAMES.fetch(e.character_name, e.character_name.capitalize)))
    e.instance_variable_set(:@character_name, "")
  end

  # al llegar a un mapa (puerta, ascensor...): detras de Snake o, si ahi no se puede (la pared de la puerta), a su lado
  def arrive
    e = ev or return
    p = $game_player
    bx, by = { 2 => [0, -1], 8 => [0, 1], 4 => [1, 0], 6 => [-1, 0] }[p.direction]
    [[bx, by], [by, bx], [-by, -bx]].each do |dx, dy|
      x, y = p.x + dx, p.y + dy
      next if !$game_map.valid?(x, y) || !$game_map.passable?(x, y, 0, e)
      e.moveto(x, y); e.turn_generic(p.direction)
      return
    end
  end

  def step(tx, ty)
    e = ev or return
    dx, dy = tx - e.x, ty - e.y
    return if dx == 0 && dy == 0
    e.through = true
    return e.moveto(tx, ty) if dx.abs + dy.abs > 1
    e.move_speed = $game_player.move_speed
    e.move_generic(dx > 0 ? 6 : dx < 0 ? 4 : dy > 0 ? 2 : 8)
  end
end

# Si Snake se queda quieto mirandola (de frente, a dos casillas o menos), Meryl se vuelve hacia el y va diciendo cada poco (MGS1); en la
# ultima se pone colorada. Al moverse Snake o dejar de mirarla, vuelve a empezar
module MGFollowStare
  LINES = [[5.0, "¿Qu... qué ocurre?"], [7.0, "¿Por qué eh...?"], [11.0, "Venga, Snake..."], [13.0, "No me mires de esa forma...", true]]   # (segundos mirandola antes de cada una, contando desde que se cierra la anterior)
  BLUSH = Color.new(235, 60, 60, 110)
  module_function

  def update
    e = MGFollow.ev
    p = $game_player
    return reset(e) if !e || p.moving? || !looking?(p, e)
    return if pbMapInterpreterRunning? || $game_temp.message_window_showing
    @t ||= System.uptime; @k ||= 0
    secs, line, blush = LINES[@k]
    return if !line || System.uptime - @t < secs
    @k += 1
    e.turn_toward_player
    e.mg_color = BLUSH if blush                                          # (colorada)
    pbMessage(_INTL("Meryl: {1}", _INTL(line)))
    @t = System.uptime                                                   # (la siguiente, tras otro rato mirandola)
  end

  def reset(e)
    @t = nil; @k = 0
    e.mg_color = nil if e&.mg_color
  end

  def looking?(p, e)
    dx, dy = e.x - p.x, e.y - p.y
    case p.direction
    when 2 then dx == 0 && dy.between?(1, 2)
    when 8 then dx == 0 && dy.between?(-2, -1)
    when 4 then dy == 0 && dx.between?(-2, -1)
    when 6 then dy == 0 && dx.between?(1, 2)
    end
  end
end

class Game_Character
  attr_accessor :mg_color                                              # (un tinte en su sprite: Meryl colorada)
end

class Sprite_Character
  alias __mg_tint_update update unless method_defined?(:__mg_tint_update) || private_method_defined?(:__mg_tint_update)
  def update
    __mg_tint_update
    c = @character&.mg_color
    if c then self.color = c; @mg_tinted = true
    elsif @mg_tinted then self.color = Color.new(0, 0, 0, 0); @mg_tinted = false
    end
  end
end

class Scene_Map
  alias __mg_stare_update_spritesets updateSpritesets unless method_defined?(:__mg_stare_update_spritesets) || private_method_defined?(:__mg_stare_update_spritesets)
  def updateSpritesets(*args)
    __mg_stare_update_spritesets(*args)
    MGFollowStare.update
  end
end

class Game_Player
  alias __mg_follow_update update unless method_defined?(:__mg_follow_update) || private_method_defined?(:__mg_follow_update)
  def update
    __mg_follow_update
    last = @mg_follow_last
    @mg_follow_last = [@x, @y]
    return if !last || last == @mg_follow_last || @move_route_forcing
    return @mg_trail = [] if pbMapInterpreterRunning?                  # (en una escena, cada uno va a su sitio: no le sigue)
    return @mg_trail = [] if (last[0] - @x).abs + (last[1] - @y).abs > 1   # (un salto o un cambio de mapa: el rastro empieza de nuevo)
    (@mg_trail ||= []) << last                                         # (las casillas que ha ido dejando)
    MGFollow.step(*@mg_trail.shift) if @mg_trail.size > MGFollow::GAP
  end
end

class Scene_Map
  alias __mg_follow_transfer_player transfer_player unless method_defined?(:__mg_follow_transfer_player) || private_method_defined?(:__mg_follow_transfer_player)
  def transfer_player(*args)
    __mg_follow_transfer_player(*args)
    MGFollow.arrive
  end
end
