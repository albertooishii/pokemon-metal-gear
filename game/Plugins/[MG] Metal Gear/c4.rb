#===============================================================================
# Pokemon Metal Gear: C4 (MGS1, la Armeria del B2). Objeto clave: los muros tapados hace poco con cemento (de otro color)
# se vuelan pulsando A delante con el C4 en la mochila. Snake lo pega, se aparta dos pasos sin darle la espalda y
# explota (la animacion de Explosion del combate, con temblor); el muro queda abierto para siempre. El ruido atrae a los
# guardias cercanos (MGGuard.noise, mas lejos que un charco).
# Cada muro es un evento "Muro de cemento" (el parche, con la pagina A vacia): desde un evento,  MGC4.blast([id])
# (tools/b2_events.rb: c4_wall).
#===============================================================================
module MGC4
  HEAR_RANGE = 14                                                            # casillas (el charco, 6)
  module_function

  def blast(ids, ice: nil)                                                   # (ice: la puerta helada de la Torre A: el C4 solo quita el hielo; su interruptor, que
  #                                                                             ya se abre, por los dos lados)
    what = ice ? _INTL("La puerta está cubierta de hielo") : _INTL("La pared es de otro color: la han tapado con cemento hace poco")
    if !$bag.has?(:C4)
      pbMessage(_INTL("{1}.", what))
      return
    end
    return if !pbConfirmMessage(_INTL("{1}. ¿Usar el C4?", what))
    pbSEPlay("MGS item equip")                                                # (el clic de colocar equipo de MGS1)
    pbMessage(_INTL("\\PN pega el C4 en {1} y se aparta.", ice ? _INTL("el hielo") : _INTL("la pared")))
    pbMoveRoute($game_player, [PBMoveRoute::DIRECTION_FIX_ON, PBMoveRoute::BACKWARD, PBMoveRoute::BACKWARD, PBMoveRoute::DIRECTION_FIX_OFF])
    loop { Graphics.update; Input.update; pbUpdateSceneMap; break if !$game_player.move_route_forcing }
    pbWait(0.6)
    wall = $game_map.events[ids.first]
    MGMoveAnim.play(:EXPLOSION, ids.first, wall.x, wall.y)
    $game_screen.start_shake(7, 14, 14)
    MGGuard.noise(wall.x, wall.y, HEAR_RANGE)                                # (como en MGS1: la explosion se oye y los guardias van a mirar)
    ids.each { |id| $game_self_switches[[$game_map.map_id, id, "A"]] = true }
    $game_switches[ice] = true if ice
    $game_map.refresh
    pbWait(0.5)
    pbMessage(_INTL("El hielo ha saltado en pedazos. La puerta ya se puede abrir.")) if ice
  end
end

#===============================================================================
# Cargas de C4 pegadas a un muro para detonarlas despues (las peleas con Ocelot, ocelot.rb, y con Raven, raven.rb): con el boton A
# delante de un muro (o de un monton de cajas) se pega una, con su luz parpadeando; quien las usa decide que pasa al estallar (blast: la
# explosion y el temblor).
#===============================================================================
module MGCharge
  module_function

  def wall?(x, y) = !$game_map.valid?(x, y) || !$game_map.passable?(x, y, 2)

  # una carga en el muro de delante de Snake (si lo hay y no hay nada dibujado en el): a list; true si la ha pegado
  def plant(list)
    p = $game_player
    fx = p.x + (p.direction == 6 ? 1 : p.direction == 4 ? -1 : 0)
    fy = p.y + (p.direction == 2 ? 1 : p.direction == 8 ? -1 : 0)
    return false if !wall?(fx, fy) || $game_map.events.values.any? { |e| e.x == fx && e.y == fy && e.character_name != "" }
    pbSEPlay("MGS item equip")
    spr = Sprite.new(Spriteset_Map.viewport)                               # (con el mapa: quien esta delante la tapa)
    spr.bitmap = RPG::Cache.picture("c4_charge"); spr.src_rect.set(0, 0, 32, 32)
    pri = (0..2).map { |l| $game_map.priorities[$game_map.data[fx, fy, l]] || 0 }.max   # (encima de su muro, aunque sea una tapa con prioridad)
    list << { x: fx, y: fy, at: [p.x, p.y], spr: spr, pri: pri }
    draw(list)
    true
  end

  def draw(list)
    blink = (System.uptime * 2).to_i.even? ? 0 : 32
    list.each do |c|
      sx, sy = MGMoveAnim.tile_screen(c[:x], c[:y])
      c[:spr].x = sx - 16; c[:spr].y = sy - 32; c[:spr].src_rect.x = blink
      c[:spr].z = c[:pri] == 0 ? sy : sy + (c[:pri] * 32) + 33         # (encima de su muro: una fila por encima de sus casillas con prioridad)
    end
  end

  def blast(c, ev_id)
    c[:spr].dispose
    MGMoveAnim.play(:EXPLOSION, ev_id, c[:x], c[:y])
    $game_screen.start_shake(7, 14, 12)
  end

  def clear(list) = (list.each { |c| c[:spr].dispose }; list.clear)
end
