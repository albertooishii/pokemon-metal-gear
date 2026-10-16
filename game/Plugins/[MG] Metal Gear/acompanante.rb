#===============================================================================
# Pokemon Metal Gear: acompanante. El evento del mapa llamado "Acompanante" (Meryl tras el aseo del almacen B1) va detras de Snake,
# con una casilla libre entre los dos (GAP: si no, la cinta de Snake le tapa): a cada paso suyo, a la casilla que dejo hace dos pasos,
# a su mismo paso. No bloquea (through). Si se ha quedado lejos (una escena, al volver al mapa...), aparece en esa casilla.
#===============================================================================
module MGFollow
  GAP = 1
  module_function

  def ev = $game_map&.events&.each_value&.find { |e| e.name == "Acompanante" && !e.character_name.to_s.empty? }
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

# Si Snake se queda quieto mirandola (de frente, a dos casillas o menos) unos segundos, Meryl se vuelve hacia el y lo dice (MGS1); una vez
# por mirada (hasta que Snake se mueve o deja de mirarla)
module MGFollowStare
  SECS = 5.0
  module_function

  def update
    e = MGFollow.ev
    p = $game_player
    return @t = nil if !e || p.moving? || pbMapInterpreterRunning? || $game_temp.message_window_showing || !looking?(p, e)
    @t ||= System.uptime
    return if @said || System.uptime - @t < SECS
    @said = true
    e.turn_toward_player
    pbMessage(_INTL("Meryl: ¿Qu... qué ocurre?"))
  end

  def looking?(p, e)
    dx, dy = e.x - p.x, e.y - p.y
    ok = case p.direction
         when 2 then dx == 0 && dy.between?(1, 2)
         when 8 then dx == 0 && dy.between?(-2, -1)
         when 4 then dy == 0 && dx.between?(-2, -1)
         when 6 then dy == 0 && dx.between?(1, 2)
         end
    @said = false if !ok
    ok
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
