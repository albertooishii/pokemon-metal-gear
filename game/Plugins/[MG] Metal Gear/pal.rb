#===============================================================================
# Pokemon Metal Gear: la Llave PAL y las tres terminales de la sala de control (MGS1, cap. 23; el mapa 128, tools/base_events.rb).
#   La llave es de aleacion maleable de memoria: cambia de forma con la temperatura. Desde que Snake la recupera del Raticate (SW_BACK)
#   hasta que mete la tercera:
#   - en el almacen frigorifico de Raven (COLD) se enfria (:PALKEY_COLD, azul); en el alto horno (HOT) se calienta (:PALKEY_HOT, roja)
#   - fria, vuelve a la de antes al rato fuera del frio (enseguida en el horno); caliente, si se queda en el frio (MGS1: "si al regresar
#     pasas por un sitio frio...")
#   Snake lo nota (MGPop, sin parar el juego). Solo con la llave en la mano (se saca y se guarda desde la mochila, como la mascara de gas:
#   MGS1, solo equipada cambia de forma). El tiempo solo corre andando por el mapa (no en combates, menus ni escenas).
#   MGPal.terminal(i) -> la terminal i (0, 1, 2: de izquierda a derecha; ambiente, frio, calor), en orden
#===============================================================================
module MGPal
  SW_BACK = 255                                                              # (la llave, recuperada: base_events.rb)
  SW_DONE = [256, 257, 258]                                                  # cada terminal, con su codigo
  FORMS = %i[PALKEY PALKEY_COLD PALKEY_HOT]
  COLD, HOT = [122], [115]                                                   # (el almacen de Raven; la nave del alto horno)
  # [forma, sitio] => [segundos, forma nueva] (enfriarla y calentarla, 5 s: el autor; las vueltas atras, a ojo)
  RULES = { %i[PALKEY cold] => [5, :PALKEY_COLD], %i[PALKEY hot] => [5, :PALKEY_HOT],
            %i[PALKEY_COLD hot] => [4, :PALKEY], %i[PALKEY_COLD mild] => [30, :PALKEY],
            %i[PALKEY_HOT cold] => [30, :PALKEY], %i[PALKEY_HOT mild] => [30, :PALKEY] }   # (fria o caliente, fuera de su sitio: 30 s, el autor)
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
    return if !$game_switches || !$game_switches[SW_BACK] || done?(2) || !$PokemonGlobal.mg_pal   # (solo en la mano: minas.rb)
    return if $game_temp.in_menu || $game_temp.message_window_showing || pbMapInterpreterRunning?
    f = form or return
    k = [f, place]
    (@k = k; @t = 0) if @k != k
    secs, to = RULES[k]
    return if !secs || (@t += dt) < secs
    $bag.replace_item(f, to); @k = nil
    pbSEPlay("MGS item equip"); MGPop.say($game_player, SAY[to])
  end

  # la sala de control llenandose de gas (MGS1, tras la tercera terminal): el tono del gas (el del almacen, MGGas), volutas verdes que salen
  # de la rejilla (casillas gx, gy) y la barra O2 (la del B2, MGBars) bajando de o2a a o2b en secs; con la mascara de gas puesta, no baja
  def gas(cells, secs, o2a, o2b)
    $game_screen.start_tone_change(MGGas::TONE, 40) if o2a >= 1
    @bars ||= MGBars.new; nxt = 0
    mask = MGO2.mask?
    MGLab.tween(secs) do |k|
      @bars.show([["O2", mask ? 1 : o2a + ((o2b - o2a) * k), 120, Color.new(80, 170, 230)]])
      next if System.uptime < nxt
      nxt = System.uptime + 0.12
      gx, gy = cells.sample
      MGPuffs.add((gx * 32) + rand(4..28), (gy * 32) + rand(8..24), rise: 26, life: 2.2, drift: rand(-14..14), color: Color.new(150, 190, 110, 150))
    end
  end

  def gas_off
    @bars&.hide; @bars = nil
    $game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 30)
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
      else                                                                   # (al activarse, MGS1: el aviso grave de fondo y el mando
        pbBGMFade(1.5)                                                       #   vibrando, hasta la frase de Snake; la musica se apaga: desde
        pbBGSPlay("MGS latido"); MGRumble.pulse(12_000, 0.5); $game_screen.start_shake(1, 20, 600)   #   aqui, en silencio, MG_SILENT_MAPS)
        pbMessage(_INTL("Terminal: Código PAL número tres confirmado. Acceso código PAL completo. Código detonador activado. Listo para lanzar."))
        $bag.remove(form)
        pbMessage(_INTL("Snake: ¡No! ¿¡Por qué!? ¡Pero si quería desactivarlo!"))
        pbBGSFade(0.6); MGRumble.stop; $game_screen.start_shake(1, 20, 1)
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

#-------------------------------------------------------------------------------
# La llave cayendo (la escena de la sala de control, base_events.rb; su dibujo, Pictures/pal_suelo, de tools/llave_suelo.py):
#   MGPalDrop.fall_away -> sale despedida de la mano de Snake, pasa por encima de la barandilla y cae al vacio girando, hasta
#     perderse en lo oscuro
#   MGPalDrop.fall_into(x, y) -> cae desde lo alto de la pantalla en esa casilla (en el agua, con su chapoteo y sus ondas) y se queda
#     ahi; MGPalDrop.pick -> alguien la coge (deja de verse)
#   Gira a cuartos de vuelta (de 90 en 90: el pixel art, sin emborronar)
#-------------------------------------------------------------------------------
module MGPalDrop
  SPIN = 0.08                                                                # segundos por cuarto de vuelta
  module_function

  def sprite
    s = Sprite.new(Spriteset_Map.viewport); s.bitmap = RPG::Cache.picture("pal_suelo")
    s.ox, s.oy = s.bitmap.width / 2, s.bitmap.height / 2; s.z = 999
    s
  end

  def animate(secs)
    t0 = System.uptime
    loop do
      t = System.uptime - t0
      yield t, [t / secs, 1.0].min
      Graphics.update; Input.update; pbUpdateSceneMap
      break if t >= secs
    end
  end

  def fall_away(dx = -24, secs = 1.2)
    p = $game_player; s = sprite; x0, y0 = p.screen_x, p.screen_y - 34    # (de su mano)
    animate(secs) do |t, k|
      s.x = x0 + (dx * k); s.y = y0 - (90 * t) + (420 * t * t)            # sube un poco y cae, cada vez mas deprisa
      s.angle = 90 * ((t / SPIN).to_i % 4)
      s.opacity = 255 * (1 - [(k - 0.45) / 0.55, 0].max)                     # se pierde en lo oscuro
    end
    s.dispose
  end

  def fall_into(x, y, secs = 0.7)
    pick; s = sprite
    animate(secs) do |t, k|
      tx, ty = MGMoveAnim.tile_screen(x, y)
      s.x = tx; s.y = -20 + ((ty - 12 + 20) * k * k); s.angle = 90 * ((t / SPIN).to_i % 4)
    end
    s.angle = 0
    if MGRipple.wet_at?(x, y)
      pbSEPlay("Splash", 80); 3.times { MGRipple.leave(x, y) }
      s.src_rect.height = s.bitmap.height - 4; s.opacity = 220                  # (medio hundida)
      tx, ty = MGMoveAnim.tile_screen(x, y)
      4.times { |i| MGPuffs.add(tx - 10 + (i * 7), ty - 14, rise: 14, life: 0.6, drift: (i - 1.5) * 10, color: Color.new(170, 215, 190, 200), zoom: [1.0, 2.0]) }
    else
      pbSEPlay("Battle damage normal", 50, 150)
    end
    @lying = [s, x, y, $game_map.map_id]
  end

  def pick = (@lying&.first&.dispose; @lying = nil)

  def update                                                                 # (la que se queda en el suelo, en su casilla)
    return if !@lying
    s, x, y, map = @lying
    return pick if map != $game_map&.map_id || s.disposed?
    s.x, ty = MGMoveAnim.tile_screen(x, y); s.y = ty - 12
  end
end

class Scene_Map
  alias __mg_paldrop_update_spritesets updateSpritesets unless method_defined?(:__mg_paldrop_update_spritesets) || private_method_defined?(:__mg_paldrop_update_spritesets)
  def updateSpritesets(*args)
    __mg_paldrop_update_spritesets(*args)
    MGPalDrop.update
  end
end

# La sala de control llena de gas, con Snake libre (MGS1, tras la tercera terminal; base_events.rb, ev 35): mientras su puerta esta cerrada
# (SW_SHUT), el gas (el tono y el aire de MGO2, almacen.rb: con la mascara, no baja) y sus volutas por las rejillas. Snake llama a Otacon (el
# codec del menu: pausa.rb) y, al rato de llamarle (o, si no, al rato de cerrarse), Otacon entra en el sistema y abre: el evento 35, por su
# interruptor B. El aire dura mas que eso: no se ahoga
module MGCtrlGas
  MAP, SW_SHUT, EVENT = 128, 253, 35                                         # (SW_SHUT: la puerta, cerrada; tambien en la escena de antes, la
  #                                                                            de la llave: por eso, solo tras la tercera terminal, MGPal::SW_DONE)
  ROOM = [14, 19, 29, 27]                                                    # (el suelo de la sala: base_blocks.py, C_FLOOR)
  VENTS = [[14, 22], [15, 22], [14, 23], [15, 23]] + (19..27).flat_map { |y| [[14, y], [29, y]] }   # (la rejilla de la entrada y las de los lados)
  AFTER_CALL, AT_MOST = 12.0, 40.0                                           # (Otacon abre a los 12 s de llamarle, o a los 40 s; solo
  #                                                                            cuenta el tiempo andando por la sala: no el codec, los menus ni los mensajes)
  module_function

  def on? = $game_map&.map_id == MAP && $game_switches[SW_SHUT] && $game_switches[MGPal::SW_DONE[2]]
  def gas_at?(x, y) = on? && x.between?(ROOM[0], ROOM[2]) && y.between?(ROOM[1], ROOM[3])
  def called = (@called ||= 0.0)                                            # (pausa.rb: tras su llamada, desde ahi)

  def update
    now = System.uptime; dt = [now - (@last || now), 0.1].min; @last = now
    return (@t = @called = nil) if !on?
    return if pbMapInterpreterRunning? || MGCodec.busy? || $game_temp.message_window_showing || $game_temp.in_menu
    @t = (@t || 0.0) + dt; @called += dt if @called
    if (@puff || 0) < now                                                    # (las volutas de las rejillas)
      @puff = now + 0.18; gx, gy = VENTS.sample
      MGPuffs.add((gx * 32) + rand(4..28), (gy * 32) + rand(8..24), rise: 26, life: 2.2, drift: rand(-14..14), color: Color.new(150, 190, 110, 150))
    end
    return if @t < AT_MOST && !(@called && @called >= AFTER_CALL)
    key = [MAP, EVENT, "B"]
    return if $game_self_switches[key]
    $game_self_switches[key] = true; $game_map.need_refresh = true
  end
end

class Scene_Map
  alias __mg_ctrl_gas_update_spritesets updateSpritesets unless method_defined?(:__mg_ctrl_gas_update_spritesets) || private_method_defined?(:__mg_ctrl_gas_update_spritesets)
  def updateSpritesets(*args)
    __mg_ctrl_gas_update_spritesets(*args)
    MGCtrlGas.update
  end
end
