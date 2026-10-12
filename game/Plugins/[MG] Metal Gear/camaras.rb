#===============================================================================
# Pokemon Metal Gear: camaras de vigilancia (eventos "Camara(n)", n = alcance).
# Miran al sur desde la pared y barren a izquierda y derecha (pegado a la pared no te ven). Si ven a Snake,
# todos los guardias del mapa pasan a ALERTA. La granada chaff las deja ciegas.
# Giran siguiendo el barrido (izquierda / de frente / derecha). En el radar: punto rojo y cono azul.
# Apagada (p. ej. en el Canon durante el combate con Raven): su pagina lleva el comentario "apagada" (camera de tools/evlib.rb).
# La primera camara que Snake ve en la partida (en pantalla) le hace decir "¿Una cámara de vigilancia?".
#===============================================================================
module MGCamera
  PERIOD = 9.0          # segundos por barrido completo (izquierda y derecha), con una pausa en cada extremo, como en MGS1
  module_function

  def cameras = $game_map.events.values.select { |e| e.mg_camera_range && e.character_name != "" && !e.mg_camera_off? }
  def raw_sweep = (Math.sin(clock * 2 * Math::PI / PERIOD) * 1.3).clamp(-1.0, 1.0)   # -1 (izquierda) .. 1 (derecha); se para en los extremos
  # el reloj del barrido: no corre en el codec (MGCodec.busy?), y la camara sigue desde donde se quedo
  def clock
    now = System.uptime
    @clock = (@clock || now) + (MGCodec.busy? ? 0 : [now - (@last || now), 0.1].min); @last = now   # (si no se ha mirado en un
    #   rato, p. ej. en el fundido del codec, sigue desde donde se quedo: como mucho un fotograma largo)
    @clock
  end

  # Hacia que lados barre cada camara: solo hacia donde hay suelo (una camara en una esquina no mira a la pared)
  def sides(ev)
    @sides ||= {}
    oy = origin(ev)
    @sides[[ev.map_id, ev.id]] ||= [-1, 1].map { |dx| (1..3).any? { |k| (1..3).any? { |f| $game_map.valid?(ev.x + dx * k, oy + f) && $game_map.passable?(ev.x + dx * k, oy + f, 0) } } }
  end

  # en los mapas con pasarelas, cada camara vigila su piso (la de una pasarela: comentario "arriba", camera de tools/evlib.rb)
  def level(ev, &b) = MGLevel.map? ? MGLevel.with(ev.mg_camera_upper?, &b) : b.call
  # la fila desde la que mira: colgada en lo alto de un muro alto (sobre una puerta), desde el pie del muro
  def origin(ev)
    (@origin ||= {})[[ev.map_id, ev.id]] ||= level(ev) do
      oy = ev.y
      oy += 1 while oy < ev.y + 3 && !MGGuard.see_through?($game_map, ev.x, oy + 1)
      oy
    end
  end

  def sweep(ev)
    l, r = sides(ev); s = raw_sweep
    return s if l == r
    l ? (s - 1) / 2 : (s + 1) / 2                                               # solo a un lado: de frente a ese lado y vuelta
  end

  # Casillas vigiladas ahora mismo: cono hacia el sur cuyo eje oscila a izquierda y derecha
  def cells(ev) = level(ev) { cone(ev) }
  def cone(ev)
    r = ev.mg_camera_range; oy = origin(ev)
    s = MGCamera.sweep(ev); sweep = s * r * 0.7
    out = []
    (1..r).each do |fwd|
      cx = ev.x + (sweep * fwd / r).round; half = (fwd + 1) / 2
      (cx - half..cx + half).each do |x|
        y = oy + fwd
        next if (s < -0.33 && x >= ev.x) || (s > 0.33 && x <= ev.x)               # girada a un lado: ni su columna ni el otro lado
        next if !$game_map.valid?(x, y) || !MGGuard.clear_ray?($game_map, ev.x, oy + 1, x, y)
        out << [x, y]
      end
    end
    out
  end

  # Pegado a la pared (no se puede seguir hacia arriba): las camaras, que miran hacia abajo desde ella, no te ven (MGS1)
  def against_wall?
    x, y = $game_player.x, $game_player.y
    !$game_map.passable?(x, y, 8, $game_player) || !$game_map.passable?(x, y - 1, 2, $game_player)
  end

  def update
    return if !$game_map || MGCodec.busy? || MGChaff.active? || MGGuard.player_hidden? || against_wall?
    return if $game_system.map_interpreter.running? || $game_player.move_route_forcing
    return if (@cool || 0) > System.uptime
    cameras.each do |c|
      next if MGLevel.map? && c.mg_camera_upper? != MGLevel.upper?($game_player)   # (otro piso)
      next if !cells(c).include?([$game_player.x, $game_player.y])
      @cool = System.uptime + 3
      $scene.spriteset(c.map_id)&.addUserAnimation(Settings::EXCLAMATION_ANIMATION_ID, c.x, c.y, true, 3)
      pbSEPlay("MGS alert")
      MGAlert.guards.each(&:mg_guard_report)
      MGAlert.alert!
      break
    end
  end
end

class Game_Event
  def mg_camera_range = (@event.name[/\ACamara\((\d+)\)/i] ? $~[1].to_i : nil)
  def mg_camera_off? = @page&.list&.any? { |c| c.code == 108 && c.parameters[0] == "apagada" }
  def mg_camera_upper? = !!@page&.list&.any? { |c| c.code == 108 && c.parameters[0] == "arriba" }

  # La camara mira hacia donde barre: fila del charset = postura (2 de frente, 4 izquierda, 6 derecha)
  alias __mg_camera_ev_update update unless method_defined?(:__mg_camera_ev_update) || private_method_defined?(:__mg_camera_ev_update)
  def update
    __mg_camera_ev_update
    return if !mg_camera_range || mg_camera_off?
    s = MGCamera.sweep(self)
    @direction = (s < -0.33) ? 4 : (s > 0.33) ? 6 : 2
  end

  # Colgada en lo alto del muro: siempre por encima de las tapas del muro (con prioridad, segun el desplazamiento de la
  # pantalla las dibujaria encima y no se veria); nadie pasa por delante de ella
  alias __mg_camera_screen_z screen_z unless method_defined?(:__mg_camera_screen_z) || private_method_defined?(:__mg_camera_screen_z)
  def screen_z(*args) = mg_camera_range ? 999 : __mg_camera_screen_z(*args)
end

class Scene_Map
  alias __mg_camera_update_spritesets updateSpritesets unless method_defined?(:__mg_camera_update_spritesets) || private_method_defined?(:__mg_camera_update_spritesets)
  def updateSpritesets(*args)
    __mg_camera_update_spritesets(*args)
    MGCamera.update
  end
end

# Primera camara vista en la partida: Snake lo comenta (una sola vez)
module MGCamera
  SW_SEEN = 112
  def self.first_sight
    return if $game_switches[SW_SEEN] || pbMapInterpreterRunning? || $game_player.move_route_forcing
    seen = cameras.any? { |c| c.screen_x.between?(16, Graphics.width - 16) && c.screen_y.between?(32, Graphics.height) }
    return if !seen
    $game_switches[SW_SEEN] = true
    pbMessage(_INTL("Snake: ¿Una cámara de vigilancia?"))
  end
end

EventHandlers.add(:on_player_step_taken, :mg_first_camera, proc { MGCamera.first_sight })
