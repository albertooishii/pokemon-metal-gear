#===============================================================================
# Pokemon Metal Gear: la Llave PAL y las tres terminales de la sala de control (MGS1, cap. 23; el mapa 128, tools/base_events.rb).
#   La llave es de aleacion maleable de memoria: cambia de forma con la temperatura. Desde que Snake la recupera del Raticate (SW_BACK)
#   hasta que mete la tercera:
#   - en el almacen frigorifico de Raven (COLD) se enfria (:PALKEY_COLD, azul); en el alto horno (HOT) se calienta (:PALKEY_HOT, roja)
#   - fria, vuelve a la de antes al rato fuera del frio (enseguida en el horno); caliente, si se queda en el frio (MGS1: "si al regresar
#     pasas por un sitio frio...")
#   Snake lo nota (MGPop, sin parar el juego). El tiempo solo corre andando por el mapa (no en combates, menus ni escenas).
#   MGPal.terminal(i) -> la terminal i (0, 1, 2: de izquierda a derecha; ambiente, frio, calor), en orden
#===============================================================================
module MGPal
  SW_BACK = 255                                                              # (la llave, recuperada: base_events.rb)
  SW_DONE = [256, 257, 258]                                                  # cada terminal, con su codigo
  FORMS = %i[PALKEY PALKEY_COLD PALKEY_HOT]
  COLD, HOT = [122], [115]                                                   # (el almacen de Raven; la nave del alto horno)
  # [forma, sitio] => [segundos, forma nueva]. ponytail: tiempos a ojo, ajustarlos cuando el autor pruebe el camino de vuelta
  RULES = { %i[PALKEY cold] => [15, :PALKEY_COLD], %i[PALKEY hot] => [15, :PALKEY_HOT],
            %i[PALKEY_COLD hot] => [4, :PALKEY], %i[PALKEY_COLD mild] => [240, :PALKEY],
            %i[PALKEY_HOT cold] => [30, :PALKEY] }
  SAY = { PALKEY_COLD: "La llave se ha helado...", PALKEY_HOT: "La llave se ha calentado...", PALKEY: "La llave ha vuelto a cambiar..." }
  NUM = %w[uno dos tres]
  module_function

  def form = FORMS.find { |f| $bag.has?(f) }
  def done?(i) = $game_switches[SW_DONE[i]]
  def place
    id = $game_map.map_id
    COLD.include?(id) ? :cold : HOT.include?(id) ? :hot : :mild
  end

  def update
    now = System.uptime; dt = [now - (@last || now), 0.1].min; @last = now   # (tras un combate o un menu, no salta)
    return if !$game_switches || !$game_switches[SW_BACK] || done?(2)
    return if $game_temp.in_menu || $game_temp.message_window_showing || pbMapInterpreterRunning?
    f = form or return
    k = [f, place]
    (@k = k; @t = 0) if @k != k
    secs, to = RULES[k]
    return if !secs || (@t += dt) < secs
    $bag.replace_item(f, to); @k = nil
    pbSEPlay("MGS item equip"); MGPop.say($game_player, SAY[to])
  end

  def terminal(i)
    pbSEPlay("PC open")
    if done?(i)
      pbMessage(_INTL("Terminal: Código PAL número {1} confirmado.", NUM[i]))
    elsif (n = (0...i).find { |j| !done?(j) })
      pbMessage(_INTL("Terminal: Esperando código PAL número {1}.", NUM[n]))
    elsif !form
      pbMessage(_INTL("Snake: <fs=21>Sin la llave no puedo hacer nada...</fs>"))
    elsif form != FORMS[i]
      pbMessage(_INTL("Snake metió la Llave PAL en la terminal..."))
      pbSEPlay("MGS doorbuzz")
      pbMessage(_INTL("Snake: <fs=21>No la reconoce...</fs>"))
    else
      pbMessage(_INTL("Snake metió la Llave PAL en la terminal..."))
      pbSEPlay("PC access"); pbWait(0.6)
      if i < 2
        pbMessage(_INTL("Terminal: Código PAL número {1} confirmado. Esperando código PAL número {2}.", NUM[i], NUM[i + 1]))
        pbSEPlay("PC close"); pbMessage(_INTL("La terminal le devolvió la llave."))
      else
        pbMessage(_INTL("Terminal: Código PAL número tres confirmado. Acceso código PAL completo. Código detonador activado. Listo para lanzar."))
        $bag.remove(form)
        pbMessage(_INTL("Snake: ¡No! ¿¡Por qué!? ¡Pero si quería desactivarlo!"))
      end
      $game_switches[SW_DONE[i]] = true; $game_map.need_refresh = true
      return
    end
    pbSEPlay("PC close")
  end
end

class Scene_Map
  alias __mg_pal_update_spritesets updateSpritesets unless method_defined?(:__mg_pal_update_spritesets) || private_method_defined?(:__mg_pal_update_spritesets)
  def updateSpritesets(*args)
    __mg_pal_update_spritesets(*args)
    MGPal.update
  end
end
