#===============================================================================
# Pokemon Metal Gear: escalerillas de mano (la del Hangar que sube al conducto). Snake sube y baja de pie, de espaldas,
# por la escalerilla: el sprite se desplaza hacia arriba o abajo sobre el muro mientras da pasos.
#   MGLadder.climb               sube hasta perderse arriba (luego el evento lo traslada)
#   $game_temp.mg_ladder = true  antes de trasladarlo: al llegar, baja la escalerilla solo hasta el suelo
#===============================================================================
class Game_Temp
  attr_accessor :mg_ladder
end

module MGLadder
  RISE = 80                                                                      # px de pantalla que recorre por la escalerilla
  module_function

  def animate(from, to, secs)
    pl = $game_player
    pl.mg_set_crouch(false) if pl.respond_to?(:mg_crouching?) && pl.mg_crouching?
    pl.turn_up; pl.instance_variable_set(:@step_anime, true)
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / secs, 1].min
      pl.instance_variable_set(:@mg_rise, (from + (to - from) * k).round)
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    pl.instance_variable_set(:@step_anime, false)
  end

  def climb = (animate(0, -RISE, 1.2); pbSEPlay("Door exit"))               # (el sonido de las de las torres, al cambiar de mapa: tras subir)

  # Se deja caer por un hueco del techo (la celda del Jefe DARPA): cae rapido desde arriba, golpe seco, aterriza
  # agachado y se levanta. Antes del traslado el evento lo deja invisible ($game_player.transparent).
  def drop
    pl = $game_player; pl.transparent = false
    t0 = System.uptime; from = -RISE * 2
    loop do
      k = [(System.uptime - t0) / 0.35, 1].min
      pl.instance_variable_set(:@mg_rise, (from * (1 - k * k)).round)      # acelera al caer
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    pl.instance_variable_set(:@mg_rise, nil)
    pbSEPlay("Door exit"); $game_screen.start_shake(5, 12, 10)
    pl.mg_set_crouch(true) if pl.respond_to?(:mg_set_crouch)
    pbWait(0.5)
    pl.mg_set_crouch(false) if pl.respond_to?(:mg_set_crouch)
  end

  def arrive
    $game_player.instance_variable_set(:@mg_rise, nil)                          # al subir se quedaba desplazado tras el traslado
    return if !$game_temp.mg_ladder
    $game_temp.mg_ladder = false
    pbSEPlay("Door exit"); animate(-RISE, 0, 1.4)                              # (al cambiar de mapa: ya en el nuevo)
    $game_player.instance_variable_set(:@mg_rise, nil)
  end
end
