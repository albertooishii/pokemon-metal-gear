#===============================================================================
# Pokemon Metal Gear: los rayos infrarrojos de la puerta de carga (MGS1, cap. 7). Cada rayo cruza el pasillo de lado a
# lado y sube y baja sin parar entre sus emisores (que si se ven, en los railes de los muros). El rayo solo se ve con las
# gafas termicas puestas o con el humo de un cigarrillo. Si toca a Snake: las compuertas se bloquean y sale gas toxico,
# que envenena a sus Pokemon (salvo los de tipo Veneno y Acero); despues, Snake vuelve a la entrada.
# Las casillas salen de tools/blocks/carga_blocks.py (work/blocks/carga_points.json).
#===============================================================================
module MGBeams
  MAPS = { 90 => { x: [2, 9], rows: [5, 14], entry: [5, 16], rails: [27, 160],
                   beams: [[5.0, 0.0], [3.6, 0.45], [4.4, 0.75]] } }   # cada rayo: [segundos de ida y vuelta, desfase]
  module_function

  def conf = $game_map && MAPS[$game_map.map_id]
  def seen? = MGMines.goggles? || MGCigarettes.active?

  # fila (con decimales) de cada rayo ahora: va y viene entre la primera y la ultima fila
  def rows
    c = conf; r0, r1 = c[:rows]
    c[:beams].map { |period, phase| r0 + ((r1 - r0) * (0.5 - (0.5 * Math.cos(2 * Math::PI * ((System.uptime / period) + phase))))) }
  end

  def touching?
    c = conf; p = $game_player
    return false if !c || @gas || !p.x.between?(*c[:x]) || $game_system.map_interpreter.running? || $game_temp.message_window_showing
    rows.any? { |r| (p.real_y / Game_Map::REAL_RES_Y.to_f - r).abs < 0.45 }
  end

  def gas!
    @gas = true
    pbSEPlay("MGS alert")
    pbMessage(_INTL("¡Los sensores infrarrojos han detectado a Snake! ¡Las compuertas se bloquean!"))
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 5100
    fog = Sprite.new(vp); fog.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    fog.bitmap.fill_rect(fog.bitmap.rect, Color.new(110, 150, 70)); fog.opacity = 0
    t0 = System.uptime
    while (k = (System.uptime - t0) / 1.5) < 1
      fog.opacity = 170 * k; Graphics.update; Input.update; pbUpdateSceneMap
    end
    hit = $player.party.select { |pk| !pk.fainted? && pk.status == :NONE && !pk.hasType?(:POISON) && !pk.hasType?(:STEEL) }
    hit.each { |pk| pk.status = :POISON; pk.statusCount = 0 }
    pbMessage(hit.empty? ? _INTL("¡La sala se llena de gas tóxico! Por suerte, a tus Pokémon no les ha afectado.")
                         : _INTL("¡La sala se llena de gas tóxico! Tus Pokémon han sido envenenados."))
    pbFadeOutIn do
      fog.bitmap.dispose; fog.dispose; vp.dispose
      x, y = conf[:entry]; $game_player.moveto(x, y); $game_player.turn_up; $game_player.center(x, y)
    end
    @gas = false
  end

  # dibujo: los emisores siempre; el rayo, solo si se ve
  def draw
    c = conf
    return dispose if !c
    if !@vp
      @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 4900
      w = c[:rails][1] - c[:rails][0] + 5
      @bmps = [beam = Bitmap.new(w * 2, 6), head = Bitmap.new(w * 2, 10)]
      beam.fill_rect(0, 1, w * 2, 4, Color.new(255, 60, 50, 90)); beam.fill_rect(0, 2, w * 2, 2, Color.new(255, 120, 100, 230))
      [0, (w * 2) - 10].each { |hx| head.fill_rect(hx, 0, 10, 10, Color.new(42, 49, 55)); head.fill_rect(hx + 3, 3, 4, 4, Color.new(227, 85, 72)) }
      @sprites = c[:beams].map { [Sprite.new(@vp).tap { |s| s.bitmap = beam }, Sprite.new(@vp).tap { |s| s.bitmap = head }] }
    end
    ox = ((c[:rails][0] * 2 * Game_Map::X_SUBPIXELS) - $game_map.display_x) / Game_Map::X_SUBPIXELS
    rows.zip(@sprites).each do |r, (beam, head)|
      sy = (((r + 0.5) * Game_Map::REAL_RES_Y) - $game_map.display_y) / Game_Map::Y_SUBPIXELS
      beam.x = ox; beam.y = sy - 3; beam.visible = seen?
      head.x = ox; head.y = sy - 5
    end
  end

  def dispose
    return if !@vp
    @sprites.flatten.each(&:dispose); @bmps.each(&:dispose)
    @vp.dispose; @vp = @sprites = @bmps = nil
  end
end

class Scene_Map
  alias __mg_beams_update_spritesets updateSpritesets unless method_defined?(:__mg_beams_update_spritesets) || private_method_defined?(:__mg_beams_update_spritesets)
  def updateSpritesets(*args)
    __mg_beams_update_spritesets(*args)
    MGBeams.draw
  end

  alias __mg_beams_update update unless method_defined?(:__mg_beams_update) || private_method_defined?(:__mg_beams_update)
  def update(*args)
    __mg_beams_update(*args)
    MGBeams.gas! if MGBeams.touching?
  end
end
