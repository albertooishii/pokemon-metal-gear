#===============================================================================
# Pokemon Metal Gear: los chorros de vapor del alto horno (MGS1: de las paredes de la zona del vapor, cada pocos segundos; el autor: el del
# rapel, Pictures/vapor de tools/vapor_rapel.py, con su sonido y su dano). Cada boquilla (tools/blocks/horno_blocks.py NOZZLES) echa el
# suyo de la pared hasta lo de enfrente, alternandose; en el brazo de abajo, girado (de arriba abajo o de abajo arriba). Si pilla a
# Snake, quita al equipo (como en el rapel) y, si no queda nadie, GAME OVER. Se oyen con Snake en la zona (ZONE).
#===============================================================================
module MGSteamJets
  MAP = 115
  JETS = [[41, 17, :l, 6], [41, 19, :l, 6], [32, 21, :r, 8], [41, 24, :l, 6],   # boquilla (casilla), hacia donde echa y cuantas casillas cubre
          [37, 33, :u, 7], [32, 25, :d, 7], [23, 33, :u, 6], [22, 25, :d, 7], [30, 33, :u, 6]]   #   (en el brazo de abajo, desde la pared
  #                                                                         del arco o la de abajo; las de tools/blocks/horno_blocks.py NOZZLES)
  ZONE = [[33, 15, 40, 25], [22, 26, 40, 32]]                             # (la zona del vapor, en L: con Snake dentro, suenan)
  EVERY, ON, HIT = 3.0, 1.4, 0.2                                          # cada cuanto, cuanto dura y lo que quita (los del rapel)
  STEP = 0.75                                                             # (desfase entre una boquilla y la siguiente: se alternan)
  SPEED, H, FRAMES = 700.0, 36, 4                                         # (lo que avanza el chorro por segundo, en px de pantalla; la imagen)
  module_function

  def cells(x, y, dir, n)                                                 # (las casillas que cubre)
    case dir
    when :l then (1..n).map { |k| [x - k, y] }
    when :r then (1..n).map { |k| [x + k, y] }
    when :d then (1..n).map { |k| [x, y + k] }
    else (1..n).map { |k| [x, y - k] }
    end
  end
  def mouth(x, y, dir)                                                    # (la boca de la boquilla, en px del mapa: tools/blocks/horno_blocks.py nozzle)
    case dir
    when :l then [x * 32 - 14, y * 32 + 17]
    when :r then [(x + 1) * 32 + 14, y * 32 + 17]
    when :d then [x * 32 + 16, (y + 1) * 32 + 10]
    else [x * 32 + 16, y * 32 - 10]
    end
  end

  def update
    return dispose if $game_map&.map_id != MAP || !$scene.is_a?(Scene_Map)
    @sprites ||= JETS.map do |_x, _y, dir, _n|
      s = Sprite.new(Spriteset_Map.viewport); s.bitmap = RPG::Cache.picture("vapor"); s.oy = H / 2; s.z = 900
      s.angle = { l: 180, r: 0, d: -90, u: 90 }[dir]; s.visible = false; s
    end
    @hit ||= {}
    inside = ZONE.any? { |x0, y0, x1, y1| $game_player.x.between?(x0, x1) && $game_player.y.between?(y0, y1) }   # (fuera, no se oyen)
    now = System.uptime; p = $game_player
    JETS.each_with_index do |(x, y, dir, n), i|
      s = @sprites[i]; t = (now + (i * STEP)) % EVERY
      on = t < ON
      @hit[i] = false if !on
      s.visible = on
      next if !on
      if !@loud_at || now - @loud_at > 0.5
        pbSEPlay("Anim/PRSFX- Steam Eruption1", 35) if inside && t < 0.05; @loud_at = now if t < 0.05
      end
      reach = [t * SPEED, n * 32].min
      mx, my = mouth(x, y, dir)
      s.src_rect.set(0, ((now * 12).to_i % FRAMES) * H, reach.round, H)
      s.x = mx - ($game_map.display_x / Game_Map::X_SUBPIXELS); s.y = my - ($game_map.display_y / Game_Map::Y_SUBPIXELS)
      s.opacity = 255 * [(ON - t) / 0.15, 1].min
      covered = (reach / 32.0).ceil
      next if @hit[i] || !cells(x, y, dir, [covered, n].min).include?([p.x, p.y]) || $game_system.map_interpreter.running?
      @hit[i] = true                                                      # (una vez por chorro)
      pbSEPlay("Anim/PRSFX- Scald1", 50); $game_screen.start_shake(3, 12, 6)
      pbMGHurtParty(HIT, true)
      pbStartOver(true) if $player.able_pokemon_count == 0
    end
  end

  def dispose
    @sprites&.each { |s| s.dispose if !s.disposed? }
    @sprites = nil
  end
end

class Scene_Map
  alias __mg_steamjets_update_spritesets updateSpritesets unless method_defined?(:__mg_steamjets_update_spritesets) || private_method_defined?(:__mg_steamjets_update_spritesets)
  def updateSpritesets(*args)
    __mg_steamjets_update_spritesets(*args)
    MGSteamJets.update
  end
  alias __mg_steamjets_dispose_spritesets disposeSpritesets unless method_defined?(:__mg_steamjets_dispose_spritesets) || private_method_defined?(:__mg_steamjets_dispose_spritesets)
  def disposeSpritesets(*args)
    MGSteamJets.dispose
    __mg_steamjets_dispose_spritesets(*args)
  end
end
