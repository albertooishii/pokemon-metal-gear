#===============================================================================
# Pokemon Metal Gear: salas cerradas como la cabina del ascensor (ascensor.rb): con Snake dentro, lo de fuera queda en negro; desde fuera,
# lo de dentro (por encima de su muro de delante) tampoco se ve. ROOMS: mapa => salas [x0, y0, x1, y1 (casillas de dentro), vista (lo que
# se ve desde dentro), tapa (lo que se tapa desde fuera), y los eventos que van por delante de la tapa], vista y tapa en casillas
# [x0, y0, x1, y1] (x1, y1 incluidas), o varias.
#===============================================================================
module MGRoomMask
  ROOMS = { 94 => [[2, 2, 11, 12, [2, 0, 11, 13], [2, 2, 11, 10]],          # los aseos del B1 (oficinas): caballeros y senoras
                   [26, 2, 35, 12, [26, 0, 35, 13], [26, 2, 35, 10]]],
            97 => [[12, 2, 13, 9, [[11, 0, 14, 6], [12 - 3 / 16.0, 7, 13 + 3 / 16.0, 9]], [11, 0, 14, 6], [20, 21]]],   # el pasillo oculto de la Sala del
  #                                                                         Comandante, tras la libreria (que asoma por encima de la tapa); desde dentro, la
  #                                                                         puerta por la que se entra con su marco (3 px de arte a cada lado: sotano.wood_hole)
            88 => [[6, 16, 11, 21, [5, 13, 12, 22], [6, 13, 11, 18]],        # la Armeria (B2): sus seis armerias (de 8x9: el suelo, filas 3-7, y
                   [17, 16, 22, 21, [16, 13, 23, 22], [17, 13, 22, 18]],    #   su puerta, en el frente; desde fuera se ven sus muros y su frente:
                   [28, 16, 33, 21, [27, 13, 34, 22], [28, 13, 33, 18]],    #   tools/blocks/b2_blocks.py ROOMS)
                   [6, 28, 11, 33, [5, 25, 12, 34], [6, 25, 11, 30]],
                   [17, 28, 22, 33, [16, 25, 23, 34], [17, 25, 22, 30]],
                   [28, 28, 33, 33, [27, 25, 34, 34], [28, 25, 33, 30]],
                   [9, 3, 13, 9, [8, 0, 14, 10], [9, 2, 13, 6]],              #   y los dos cuartos de detras del muro del fondo (SIDE: los del C4,
                   [26, 3, 30, 9, [25, 0, 31, 10], [26, 2, 30, 6]]],          #   con su hueco en la fila 9)
            89 => [[39, 3, 46, 10, [38, 0, 47, 11], [39, 0, 47, 10]],         # la zona sur de la Armeria: sus dos armerias de detras del tabique de
                   [39, 15, 46, 19, [38, 11, 47, 20], [39, 11, 47, 20]]],     #   la derecha (tools/blocks/b2_blocks.py CAM_ROOM, J_ROOM; filas - 37)
            102 => [[0, 0, 20, 17, [0, 0, 20, 17], [0, 0, 20, 17]],
                    [23, 0, 43, 17, [23, 0, 43, 17], [23, 0, 43, 17]],
                    [46, 0, 66, 17, [46, 0, 66, 17], [46, 0, 66, 17]],
                    [0, 20, 20, 37, [0, 20, 20, 37], [0, 20, 20, 37]],
                    [23, 20, 43, 37, [23, 20, 43, 37], [23, 20, 43, 37]],
                    [46, 20, 66, 37, [46, 20, 66, 37], [46, 20, 66, 37]]],   # los pisos 1-5 de la Torre A y la caseta del tejado (en un mapa, como
  #                                                                         la Torre Pokemon de Anil): desde uno no se ven los de al lado (torreA_events.rb)
            106 => [[0, 0, 20, 17, [0, 0, 20, 17], [0, 0, 20, 17]],
                    [23, 0, 43, 17, [23, 0, 43, 17], [23, 0, 43, 17]],
                    [0, 20, 20, 37, [0, 20, 20, 37], [0, 20, 20, 37]],
                    [23, 20, 43, 37, [23, 20, 43, 37], [23, 20, 43, 37]],
                    [46, 20, 52, 37, [46, 20, 52, 37], [46, 20, 52, 37]]],   # los pisos 1, 2, 4 y 5 de la Torre B (el 3, la pasarela, es el 105) y la caseta
  #                                                                         de su azotea (torreB_events.rb)
            105 => [[9, 9, 12, 12, [7, 4, 14, 12], [7 + 6 / 16.0, 5 + 1 / 16.0, 13 + 10 / 16.0, 9 + 6 / 16.0]]],   # la jaula del ascensor de la Torre B, como
  #                                                                         con techo: desde fuera, su hueco en negro; dentro de la cabina, solo se ve la jaula
  #                                                                         (tools/blocks/torreB_blocks.py, cage: el techo, entre sus tubos de arriba y sus postes)
            115 => [[27, 15, 34, 25, [[26, 12, 35, 25], [21, 22, 35, 33]], [[27, 16, 35, 25], [21, 22, 35, 33]]],   # el vapor del alto horno, en L
                    [21, 26, 34, 32, [[26, 12, 35, 25], [21, 22, 35, 33]], [[27, 16, 35, 25], [21, 22, 35, 33]]]],  #   invertida (dos salas, una por brazo, desde la fila de su puerta: por detras de su pared se pasa; desde
  #                                                                         dentro solo se ve ella, con sus paredes; desde fuera, en negro, menos la pared de su puerta
  #                                                                         (para que se vea que la hay) y el tabique de su izquierda: el autor)
            99 => [[0, 0, 27, 13, [0, 0, 27, 13], [0, 0, 27, 13]]] }       # el Pasillo subterraneo: la torre, la pasarela de Wolf y la explanada,
  #                                                                         a oscuras desde abajo (MGS1: no se ve hasta el Telescopio)
  LIT = { 99 => 185 }                                                     # (el interruptor que lo ilumina: con el Telescopio, de golpe)
  VOID = { 97 => [11, 14, 18], 99 => [7, 9, 13], 102 => [11, 14, 18], 105 => [11, 14, 18], 106 => [11, 14, 18] }                                            # (el negro del vacio del mapa, si no es puro: que no se note la junta)
  class << self; attr_accessor :reveal, :focus; end                       # (reveal, true: se ve todo; una escena que lo ensena. focus: solo esas
  #                                                                         casillas a la vista, lo demas en negro, como desde dentro de una sala)
  module_function

  def room(x = $game_player.x, y = $game_player.y) = (ROOMS[$game_map&.map_id] || []).find { |x0, y0, x1, y1, *| x.between?(x0, x1) && y.between?(y0, y1) }
  def px(x0, y0, x1, y1)                                                  # (casillas -> rectangulo en pantalla; tiembla con el mapa; con decimales,
    sx, sy = MGMoveAnim.tile_screen(x0, y0); vp = Spriteset_Map.viewport   #   un trozo de casilla)
    [sx - 16 - vp.ox, sy - 32 - vp.oy, ((x1 - x0 + 1) * 32).round, ((y1 - y0 + 1) * 32).round]
  end

  def rects(v) = v[0].is_a?(Array) ? v : [v]
  def visible?(x, y)                                                      # (lo de esa casilla no esta en negro: para las fotos, objetos.rb)
    rooms = ROOMS[$game_map&.map_id] or return true
    on = ->(v) { rects(v).any? { |x0, y0, x1, y1| x.between?(x0, x1) && y.between?(y0, y1) } }
    (r = room) ? on.(r[4]) : rooms.none? { |rr| on.(rr[5]) }
  end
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
    @spr.opacity = @alpha || 255
    @vp.tone.set($game_screen.tone)                                         # (con el tono de la pantalla: en un fundido a negro, se funde con ella)
    sprs = front(rooms.flat_map { |rr| rr[6] || [] })
    key = [$game_map.display_x, $game_map.display_y, Spriteset_Map.viewport.ox, room, @focus, sprs.map { |s| [s.x - s.viewport.ox, s.y - s.viewport.oy, s.src_rect.x, s.src_rect.y] }]
    return if key == @key
    @key = key; b = @spr.bitmap; black = Color.new(*VOID.fetch($game_map.map_id, [0, 0, 0]))
    if (r = room) || @focus                                                 # dentro: todo negro menos su sala (o lo que ensena una escena)
      b.fill_rect(0, 0, b.width, b.height, black); rects(@focus || r[4]).each { |v| b.clear_rect(*px(*v)) }
    else                                                                    # fuera: lo de dentro de cada sala, en negro
      b.clear; rooms.each { |rr| rects(rr[5]).each { |v| b.fill_rect(*px(*v), black); sprs.each { |s| blt_in(b, s, *px(*v)) } } }
    end
  end

  # una escena: la mascara, mas clara (o mas oscura) poco a poco; nil, la de siempre (la camara de MGS1 dentro del hueco del ascensor, a
  # oscuras: Torre B)
  def fade(to, secs = 0.6)
    from = @alpha || 255; t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / secs, 1].min; @alpha = (from + ((to || 255) - from) * k).round
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    @alpha = to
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

#===============================================================================
# Detras del muro de delante de una sala (su casilla la tapa una baldosa con prioridad: Floor.behind), el personaje no asoma por los
# lados. Su sprite es mas ancho que la casilla y las esquinas del muro no tapan (para no cortar a quien pasa por fuera, a su lado):
# se le recorta lo que sobresale por donde al lado hay muro sin prioridad
#===============================================================================
module MGBehind
  module_function

  def prio(m, x, y) = (0..2).map { |l| m.priorities[m.data[x, y, l]] || 0 }.max
  # lo que la tapa desde el suelo: lo del aire (capa 2 con prioridad 5: cables, lo de abajo del marco de las puertas, sotano.lintel_air) pasa
  # por encima de quien esta debajo, no le esconde
  def cover(m, x, y) = (0..2).map { |l| (p = m.priorities[m.data[x, y, l]] || 0) == 5 && l == 1 ? 0 : p }.max
  # la columna de su casilla si algo la tapa (no en una pasarela del 2F: el suelo de los puentes tiene prioridad para pasar por debajo)
  def covered_x(ch)
    m = $game_map; cx = (ch.real_x.to_f / Game_Map::REAL_RES_X).round
    return nil if !m || !m.valid?(cx, ch.y) || cover(m, cx, ch.y) == 0 || (MGLevel.map? && MGLevel.upper?(ch))
    cx
  end
  def covered?(ch) = !covered_x(ch).nil?                                      # (tapado: tampoco su sombra)
  def clip(spr, ch)
    m = $game_map
    return if !m || !spr.bitmap || spr.src_rect.width <= Game_Map::TILE_WIDTH || !(cx = covered_x(ch))
    if (m.terrain_tag(cx, ch.y).id == :Crawl rescue false)                    # gateando bajo algo (un catre): por los lados que no se pisan (un
      trim(spr, cx, 2) { |nx| m.valid?(nx, ch.y) && !m.passable?(nx, ch.y, 0) } #   muro, aunque tape), y 2 px hacia dentro y 4 por abajo (lo que le
      spr.src_rect.height -= 4                                                  #   tapa no llega al borde de la casilla: se le veia entre medias)
    else
      trim(spr, cx) { |nx| solid?(m, nx, ch.y) }
    end
  end
  def solid?(m, x, y) = m.valid?(x, y) && !m.passable?(x, y, 0) && prio(m, x, y) == 0
  # la sombra, ovalada y algo mas ancha y mas baja que la casilla, no se sale sobre un muro o un mueble (sin prioridad) de al lado o de
  # debajo (pegado a una mesa por arriba, no le cae encima); en el 2F, sobre lo que no se pisa arriba
  def trim_shadow(s, ch)
    m = $game_map; cx = (ch.real_x.to_f / Game_Map::REAL_RES_X).round; cy = (ch.real_y.to_f / Game_Map::REAL_RES_Y).round
    s.src_rect.set(0, 0, s.bitmap.width, s.bitmap.height)
    up = MGLevel.map? && MGLevel.upper?(ch)
    trim(s, cx) { |nx| up ? deck_solid?(m, nx, cy) : solid?(m, nx, cy) }
    over = s.y - s.oy + s.src_rect.height - MGMoveAnim.tile_screen(cx, cy)[1]
    s.src_rect.height -= over if over > 0 && (up ? deck_solid?(m, cx, cy + 1) : solid?(m, cx, cy + 1))
  end
  # en el 2F, lo que no se pisa arriba (una caja de la plataforma del alto horno, el foso al borde de una pasarela): con el puente, se
  # dibuja al fondo y la sombra le caia encima
  def deck_solid?(m, x, y) = m.valid?(x, y) && !MGLevel.with(true) { m.playerPassable?(x, y, 0) }
  # (recorta a la columna cx lo que sobresale del sprite por cada lado en que el bloque lo pide, con la casilla de ese lado)
  def trim(spr, cx, inset = 0)                                                     # (inset: px hacia dentro de la casilla)
    left = MGMoveAnim.tile_screen(cx, 0)[0] - 16                                   # (la casilla, en pantalla)
    x0 = spr.x - spr.ox
    if (cut = left + inset - x0) > 0 && yield(cx - 1)
      spr.src_rect.x += cut; spr.src_rect.width -= cut; spr.x += cut
      x0 += cut
    end
    over = x0 + spr.src_rect.width - (left + Game_Map::TILE_WIDTH - inset)
    spr.src_rect.width -= over if over > 0 && yield(cx + 1)
  end
end

class Sprite_Character
  alias __mg_behind_update update unless method_defined?(:__mg_behind_update) || private_method_defined?(:__mg_behind_update)
  def update(*args)
    __mg_behind_update(*args)
    MGBehind.clip(self, @character) if @character && @tile_id == 0
  end
end
