#===============================================================================
# Pokemon Metal Gear: salas cerradas como la cabina del ascensor (ascensor.rb): con Snake dentro, lo de fuera queda en negro; desde fuera,
# lo de dentro (por encima de su muro de delante) tampoco se ve. ROOMS: mapa => salas [x0, y0, x1, y1 (casillas de dentro), vista (lo que
# se ve desde dentro), tapa (lo que se tapa desde fuera), y los eventos que van por delante de la tapa], vista y tapa en casillas
# [x0, y0, x1, y1] (x1, y1 incluidas), o varias.
#===============================================================================
module MGRoomMask
  ROOMS = { 94 => [[2, 2, 11, 12, [2, 0, 11, 13], [2, 2, 11, 10]],          # los aseos del B1 (oficinas): caballeros y senoras
                   [26, 2, 35, 12, [26, 0, 35, 13], [26, 2, 35, 10]]],
            97 => [[12, 2, 13, 9, [[11, 0, 14, 6], [12, 7, 13, 9]], [11, 0, 14, 6], [20, 21]]],    # el pasillo oculto de la Sala del Comandante,
  #                                                                         tras la libreria (que asoma por encima de la tapa)
            99 => [[0, 0, 27, 13, [0, 0, 27, 13], [0, 0, 27, 13]]] }       # el Pasillo subterraneo: la torre, la pasarela de Wolf y la explanada,
  #                                                                         a oscuras desde abajo (MGS1: no se ve hasta el Periscopio)
  LIT = { 99 => 185 }                                                     # (el interruptor que lo ilumina: con el Periscopio, de golpe)
  VOID = { 97 => [11, 14, 18], 99 => [7, 9, 13] }                                            # (el negro del vacio del mapa, si no es puro: que no se note la junta)
  class << self; attr_accessor :reveal; end                               # (true: se ve todo; una escena que lo ensena)
  module_function

  def room = (ROOMS[$game_map&.map_id] || []).find { |x0, y0, x1, y1, *| $game_player.x.between?(x0, x1) && $game_player.y.between?(y0, y1) }
  def px(x0, y0, x1, y1)                                                  # (casillas -> rectangulo en pantalla; tiembla con el mapa)
    sx, sy = MGMoveAnim.tile_screen(x0, y0); vp = Spriteset_Map.viewport
    [sx - 16 - vp.ox, sy - 32 - vp.oy, (x1 - x0 + 1) * 32, (y1 - y0 + 1) * 32]
  end

  def rects(v) = v[0].is_a?(Array) ? v : [v]
  def front(ids)                                                          # (los sprites de esos eventos, a la vista)
    return [] if ids.empty?
    (($scene.spriteset.instance_variable_get(:@character_sprites) rescue nil) || []).select { |s| ids.include?(s.character&.id) && s.visible && s.bitmap && !s.bitmap.disposed? && s.opacity > 0 }
  end
  def blt_in(b, s, rx, ry, rw, rh)                                        # (lo de un sprite que cae dentro de la tapa, encima de ella; con el temblor)
    sx = s.x - s.ox - s.viewport.ox; sy = s.y - s.oy - s.viewport.oy; w, h = s.src_rect.width, s.src_rect.height
    x0, y0, x1, y1 = [sx, rx].max, [sy, ry].max, [sx + w, rx + rw].min, [sy + h, ry + rh].min
    b.blt(x0, y0, s.bitmap, Rect.new(s.src_rect.x + x0 - sx, s.src_rect.y + y0 - sy, x1 - x0, y1 - y0)) if x1 > x0 && y1 > y0
  end

  def update
    rooms = ROOMS[$game_map&.map_id]
    return dispose if !rooms || MGElevator.inside? || @reveal || ((s = LIT[$game_map.map_id]) && $game_switches[s])
    if !@spr
      @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 100
      @spr = Sprite.new(@vp); @spr.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    end
    sprs = front(rooms.flat_map { |rr| rr[6] || [] })
    key = [$game_map.display_x, $game_map.display_y, Spriteset_Map.viewport.ox, room, sprs.map { |s| [s.x - s.viewport.ox, s.y - s.viewport.oy, s.src_rect.x, s.src_rect.y] }]
    return if key == @key
    @key = key; b = @spr.bitmap; black = Color.new(*VOID.fetch($game_map.map_id, [0, 0, 0]))
    if (r = room)                                                           # dentro: todo negro menos su sala
      b.fill_rect(0, 0, b.width, b.height, black); rects(r[4]).each { |v| b.clear_rect(*px(*v)) }
    else                                                                    # fuera: lo de dentro de cada sala, en negro
      b.clear; rooms.each { |rr| rects(rr[5]).each { |v| b.fill_rect(*px(*v), black); sprs.each { |s| blt_in(b, s, *px(*v)) } } }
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
