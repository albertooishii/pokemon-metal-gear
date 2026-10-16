#===============================================================================
# Pokemon Metal Gear: salas cerradas como la cabina del ascensor (ascensor.rb): con Snake dentro, lo de fuera queda en negro; desde fuera,
# lo de dentro (por encima de su muro de delante) tampoco se ve. ROOMS: mapa => salas [x0, y0, x1, y1 (casillas de dentro), vista (lo que
# se ve desde dentro), tapa (lo que se tapa desde fuera)], las dos ultimas en casillas [x0, y0, x1, y1] (x1, y1 incluidas).
#===============================================================================
module MGRoomMask
  ROOMS = { 94 => [[2, 2, 11, 12, [2, 0, 11, 13], [2, 2, 11, 10]],          # los aseos del B1 (oficinas): caballeros y senoras
                   [26, 2, 35, 12, [26, 0, 35, 13], [26, 2, 35, 10]]] }
  module_function

  def room = (ROOMS[$game_map&.map_id] || []).find { |x0, y0, x1, y1, *| $game_player.x.between?(x0, x1) && $game_player.y.between?(y0, y1) }
  def px(x0, y0, x1, y1)                                                  # (casillas -> rectangulo en pantalla)
    sx, sy = MGMoveAnim.tile_screen(x0, y0)
    [sx - 16, sy - 32, (x1 - x0 + 1) * 32, (y1 - y0 + 1) * 32]
  end

  def update
    rooms = ROOMS[$game_map&.map_id]
    return dispose if !rooms || MGElevator.inside?
    if !@spr
      @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 100
      @spr = Sprite.new(@vp); @spr.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    end
    key = [$game_map.display_x, $game_map.display_y, room]
    return if key == @key
    @key = key; b = @spr.bitmap
    if (r = room)                                                           # dentro: todo negro menos su sala
      b.fill_rect(0, 0, b.width, b.height, Color.black); b.clear_rect(*px(*r[4]))
    else                                                                    # fuera: lo de dentro de cada sala, en negro
      b.clear; rooms.each { |rr| b.fill_rect(*px(*rr[5]), Color.black) }
    end
  end

  def dispose
    return if !@spr
    @spr.bitmap.dispose; @spr.dispose; @vp.dispose; @spr = @vp = @key = nil
  end
end

class Scene_Map
  alias __mg_roommask_update_spritesets updateSpritesets unless method_defined?(:__mg_roommask_update_spritesets) || private_method_defined?(:__mg_roommask_update_spritesets)
  def updateSpritesets(*args)
    __mg_roommask_update_spritesets(*args)
    MGRoomMask.update
  end
end
