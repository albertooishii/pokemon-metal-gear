#===============================================================================
# Pokemon Metal Gear: camaras de vigilancia (eventos "Camara(n)", n = alcance).
# Miran al sur desde la pared y barren a izquierda y derecha (pegado a la pared no te ven). Si ven a Snake,
# todos los guardias del mapa pasan a ALERTA. La granada chaff las deja ciegas.
# Giran siguiendo el barrido (izquierda / de frente / derecha). En el radar: punto rojo y cono azul.
# Apagada (p. ej. en el Canon durante el combate con Raven): su pagina lleva el comentario "apagada" (camera de tools/evlib.rb). En el posjuego
# (interruptor 264), todas.
# Con "solo derecha" o "solo izquierda", barre de frente a ese lado y vuelve (la de la Torre A, junto a la puerta 6, mirando hacia ella).
# La primera camara que Snake ve en la partida (en pantalla) le hace decir "¿Una cámara de vigilancia?".
#===============================================================================
module MGCamera
  PERIOD = 9.0          # segundos por barrido completo (izquierda y derecha), con una pausa en cada extremo, como en MGS1
  module_function

  def cameras = $game_map.events.values.select { |e| e.mg_camera_range && e.character_name != "" && !e.mg_camera_off? }
  # -1 (izquierda) .. 1 (derecha); se para en los extremos. Las de los muros laterales que miran al este, a contrafase de las que miran al oeste
  # (unas suben mientras las de enfrente bajan)
  def raw_sweep(ev) = (Math.sin((clock + (ev.mg_camera_side == 1 ? PERIOD / 2 : 0)) * 2 * Math::PI / PERIOD) * 1.3).clamp(-1.0, 1.0)
  # el reloj del barrido: no corre en el codec (MGCodec.busy?), y la camara sigue desde donde se quedo
  def clock
    now = System.uptime
    @clock = (@clock || now) + (MGCodec.busy? ? 0 : [now - (@last || now), 0.1].min); @last = now   # (si no se ha mirado en un
    #   rato, p. ej. en el fundido del codec, sigue desde donde se quedo: como mucho un fotograma largo)
    @clock
  end

  # Donde cae la casilla a fwd casillas por delante y lat de lado: las de pared del fondo miran al sur (lat: a la derecha);
  # las de un muro lateral (comentario "oeste" o "este"), hacia ese lado (lat: hacia abajo)
  def pos(ev, fwd, lat)
    o = origin(ev); side = ev.mg_camera_side
    side ? [o + (side * fwd), ev.y + lat] : [ev.x + lat, o + fwd]
  end

  # Hacia que lados barre cada camara: solo hacia donde hay suelo (una camara en una esquina no mira a la pared)
  def sides(ev)
    return [false, true] if ev.mg_camera_tag?("solo derecha")
    return [true, false] if ev.mg_camera_tag?("solo izquierda")
    (@sides ||= {})[[ev.map_id, ev.id]] ||= [-1, 1].map do |dl|
      (1..3).any? { |k| (1..3).any? { |f| x, y = pos(ev, f, dl * k); $game_map.valid?(x, y) && $game_map.passable?(x, y, 0) } }
    end
  end

  # en los mapas con pasarelas, cada camara vigila su piso (la de una pasarela: comentario "arriba", camera de tools/evlib.rb)
  def level(ev, &b) = MGLevel.map? ? MGLevel.with(ev.mg_camera_upper?, &b) : b.call
  # la fila (o columna, en un muro lateral) desde la que mira: colgada en lo alto de un muro alto (sobre una puerta), desde
  # el pie del muro; en un muro lateral, desde su cara
  def origin(ev)
    (@origin ||= {})[[ev.map_id, ev.id]] ||= level(ev) do
      side = ev.mg_camera_side
      if side
        ox = ev.x
        ox += side while (ox - ev.x).abs < 3 && !MGGuard.see_through?($game_map, ox + side, ev.y)
        ox
      else
        oy = ev.y
        oy += 1 while oy < ev.y + 3 && !MGGuard.see_through?($game_map, ev.x, oy + 1)
        oy
      end
    end
  end

  def sweep(ev)
    l, r = sides(ev); s = raw_sweep(ev)
    return s if l == r
    l ? (s - 1) / 2 : (s + 1) / 2                                               # solo a un lado: de frente a ese lado y vuelta
  end

  # Casillas vigiladas ahora mismo: cono hacia delante cuyo eje oscila a un lado y a otro
  def cells(ev) = level(ev) { cone(ev) }
  def cone(ev)
    r = ev.mg_camera_range
    s = MGCamera.sweep(ev); sweep = s * r * 0.7
    x0, y0 = pos(ev, 1, 0)
    out = []
    (1..r).each do |fwd|
      c = (sweep * fwd / r).round; half = (fwd + 1) / 2
      (c - half..c + half).each do |lat|
        ax = ev.mg_camera_side ? 1 : 0                                          # girada a un lado: ni su eje ni el otro lado (la de un
        next if (s < -0.33 && lat >= ax) || (s > 0.33 && lat <= -ax)            #   muro lateral, entre cajas, su fila siempre la ve)
        x, y = pos(ev, fwd, lat)
        next if !$game_map.valid?(x, y) || !MGGuard.clear_ray?($game_map, x0, y0, x, y) || (against_wall?(ev, x, y) && !ev.mg_camera_tag?("torreta"))   # (las torretas, si)
        out << [x, y]
      end
    end
    out
  end

  # Pegado a la pared de la que cuelga la camara (no se puede seguir hacia ella: arriba, o hacia su lado en un muro
  # lateral): no te ve (MGS1); esas casillas no entran en su cono (ni en el del radar)
  def against_wall?(c, x, y)
    d = c.mg_camera_side ? (c.mg_camera_side < 0 ? 6 : 4) : 8; ox, oy = MGGuard::DIRS[d]
    !$game_map.passable?(x, y, d) || !$game_map.passable?(x + ox, y + oy, 10 - d)
  end

  def update
    return if !$game_map || MGCodec.busy? || MGChaff.active? || MGGuard.player_hidden? || MGGuard.grace?   # (recien llegado: nadie te ve)
    return if $game_system.map_interpreter.running? || $game_player.move_route_forcing || $game_temp.message_window_showing
    return if (@cool || 0) > System.uptime
    cameras.each do |c|
      next if (sw = c.mg_camera_alarm) && $game_switches[sw]                      # (la de la alarma, ya dada)
      next if MGLevel.map? && !c.mg_camera_tag?("ambos") && c.mg_camera_upper? != MGLevel.upper?($game_player)   # (otro piso)
      next if c.mg_camera_tag?("torreta") && !MGPokeRun.active?                    # (las torretas del pasillo electrificado: solo vigilan el
      next if !cells(c).include?([$game_player.x, $game_player.y])                #   recorrido del Pokemon; si lo ven, vuelve con Snake)
      next MGPokeRun.caught if c.mg_camera_tag?("torreta")
      @cool = System.uptime + 3
      $scene.spriteset(c.map_id)&.addUserAnimation(Settings::EXCLAMATION_ANIMATION_ID, c.x, c.y, true, 3)
      if sw                                                                        # la de la Torre A: su interruptor y la alerta, que se
        $game_switches[sw] = true; $game_map.need_refresh = true; MGAlert.hold!(track: true)   #   queda (torre.rb)
      else
        pbSEPlay("MGS alert")
        MGAlert.guards.each(&:mg_guard_report)
        MGAlert.alert!
      end
      break
    end
  end
end

class Game_Event
  def mg_camera_range = (@event.name[/\ACamara\((\d+)\)/i] ? $~[1].to_i : nil)
  def mg_camera_tag?(t) = !!@page&.list&.any? { |c| c.code == 108 && c.parameters[0] == t }
  def mg_camera_off? = mg_camera_tag?("apagada") || $game_switches[264]   # (en el posjuego, con la base vacia, todas apagadas: el autor)
  def mg_camera_upper? = mg_camera_tag?("arriba") || mg_camera_tag?("ambos")   # (ambos: mira desde lo alto y ve los dos pisos; la del Hangar)
  def mg_camera_side = mg_camera_tag?("oeste") ? -1 : mg_camera_tag?("este") ? 1 : nil   # (en un muro lateral: hacia donde mira)
  def mg_camera_alarm                                                # (la que da la alarma: su interruptor)
    c = @page&.list&.find { |cm| cm.code == 108 && cm.parameters[0].to_s.start_with?("alarma ") }
    c && c.parameters[0][/\d+/].to_i
  end

  # La camara mira hacia donde barre: fila del charset = postura (2 de frente, 4 izquierda, 6 derecha; en un muro lateral, 2 abajo, 4 de frente, 8 arriba)
  alias __mg_camera_ev_update update unless method_defined?(:__mg_camera_ev_update) || private_method_defined?(:__mg_camera_ev_update)
  def update
    __mg_camera_ev_update
    return if !mg_camera_range
    return (@step_anime = false; @pattern = @original_pattern; @direction = mg_camera_side ? 4 : 2) if $game_switches[264]   # (quieta, como la de pagina "apagada")
    return if mg_camera_off?
    s = MGCamera.sweep(self)
    return @direction = (s < -0.33) ? 8 : (s > 0.33) ? 2 : 4 if mg_camera_side   # (en un muro lateral, girada: cabecea arriba y abajo,
    @direction = (s < -0.33) ? 4 : (s > 0.33) ? 6 : 2                             #   camera_oeste / camera_este)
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
