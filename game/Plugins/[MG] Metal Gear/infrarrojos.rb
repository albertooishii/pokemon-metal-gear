#===============================================================================
# Pokemon Metal Gear: los rayos infrarrojos de la puerta de carga (MGS1, cap. 7). Cada rayo cruza el pasillo de lado a
# lado en una fila fija y sube y baja EN ALTURA, entre el suelo y lo alto de sus postes-emisores (la cabeza del emisor,
# que siempre se ve, va subiendo y bajando por la ranura del poste; el rayo solo se ve con las gafas termicas puestas o con
# el humo de un cigarrillo). En su fila, el rayo detecta a Snake si pasa por debajo de su cabeza (de pie) o casi a ras de
# suelo (gateando): se cruza cuando esta arriba, y gateando hay mas tiempo. Si le detecta: las compuertas se bloquean y
# sale gas toxico, que envenena a sus Pokemon (salvo los de tipo Veneno y Acero); despues, Snake vuelve a la entrada.
# Las casillas y medidas salen de tools/blocks/carga_blocks.py (work/blocks/carga_points.json).
#===============================================================================
module MGBeams
  MAPS = { 90 => { x: [2, 9], entry: [5, 16], posts: [27, 165], post_h: 36,                 # postes: centro (px de arte) y alto
                   beams: [[7, 4.4, 0.0], [10, 3.4, 0.35], [13, 5.0, 0.7]] } }   # cada rayo: [fila, segundos de bajada y subida, desfase]
  STAND, CRAWL = 26, 9          # alto de Snake (px de arte) de pie y gateando: un rayo mas bajo que eso le toca
  module_function

  def conf = $game_map && MAPS[$game_map.map_id]
  def seen? = MGMines.goggles? || MGCigarettes.active?

  # alto de cada rayo ahora (px de arte sobre el suelo): baja y sube entre casi el suelo y lo alto del poste
  def heights
    c = conf
    c[:beams].map { |_, period, phase| 2 + ((c[:post_h] - 2) * (0.5 - (0.5 * Math.cos(2 * Math::PI * ((System.uptime / period) + phase))))) }
  end

  def touching?
    c = conf; p = $game_player
    return false if !c || @gas || !p.x.between?(*c[:x]) || $game_system.map_interpreter.running? || $game_temp.message_window_showing
    row = p.real_y / Game_Map::REAL_RES_Y.to_f; limit = p.mg_crouching? ? CRAWL : STAND
    c[:beams].zip(heights).any? { |(r, *), h| (row - r).abs < 0.5 && h < limit }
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

  # dibujo: las cabezas de los emisores siempre (en la ranura de su poste); el rayo, solo si se ve
  def draw
    c = conf
    return dispose if !c
    l, r = c[:posts]
    if !@vp
      @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 4900
      w = (r - l) * 2
      @bmps = [beam = Bitmap.new(w, 6), head = Bitmap.new(10, 8)]
      beam.fill_rect(0, 1, w, 4, Color.new(255, 60, 50, 90)); beam.fill_rect(0, 2, w, 2, Color.new(255, 120, 100, 230))
      head.fill_rect(0, 0, 10, 8, Color.new(42, 49, 55)); head.fill_rect(1, 0, 8, 1, Color.new(110, 122, 130)); head.fill_rect(3, 2, 4, 4, Color.new(227, 85, 72))
      @sprites = c[:beams].map { [Sprite.new(@vp).tap { |s| s.bitmap = beam }, [l, r].map { Sprite.new(@vp).tap { |s| s.bitmap = head } }] }
    end
    to_x = ->(art) { ((art * 2 * Game_Map::X_SUBPIXELS) - $game_map.display_x) / Game_Map::X_SUBPIXELS }
    c[:beams].zip(heights, @sprites).each do |(row, *), h, (beam, heads)|
      base = ((((row + 1) * 16) - 3) * 2 * Game_Map::Y_SUBPIXELS - $game_map.display_y) / Game_Map::Y_SUBPIXELS   # el suelo de su fila
      y = base - (h * 2).round
      beam.x = to_x.(l); beam.y = y - 3; beam.visible = seen?
      heads.zip([l, r]).each { |s, px| s.x = to_x.(px) - 5; s.y = y - 4 }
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
