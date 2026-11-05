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
