#===============================================================================
# Pokemon Metal Gear: el trineo del final (nuestro, en lugar de la motonieve de MGS1; su dibujo, tools/trineo.py): tirado por dos Sawsbuck de
# invierno, con Snake y su acompanante sentados. Espera en la llanura de la salida (mapa 133, sus eventos); al subir, pasa a sprites propios
# (MGSled.mount), que bajan juntos: Snake va en el, invisible, con la camara siguiendole, y al cruzar el borde de abajo Essentials pasa a la
# ladera (mapa 136, unida sin carga: tools/ladera.rb). En ella baja sin fin por un tramo que se repite (LOOP, el de ladera_blocks.py) mientras
# salen los creditos encima (MGCredits.play con over:)
#===============================================================================
module MGSled
  SALIDA, LADERA = 133, 136
  SALIDA_H = 36                                                          # (las filas de la llanura: al pasar a la ladera, y - SALIDA_H)
  LOOP = [16, 28]                                                        # (en la ladera: al llegar a la fila 28, vuelve a la 16; tools/blocks/ladera_blocks.py)
  SEATS = [[-19, 84], [19, 84]]                                         # (donde van, enteros, cada uno en su asiento: sus pies, en px desde el centro
  #                                                                       y lo alto del trineo, con la cabeza asomando un poco por encima del
  #                                                                       cojin del respaldo (fila 30); el primero, Snake, por encima)
  DEER_DX, DEER_DY = 32, 32                                              # (los Sawsbuck: a cada lado y una fila por debajo de las varas)
  RUNNERS, RUNNER_DY = [-51, 45], 40                                    # (los patines: su borde izquierdo desde el centro, 6 px de ancho como en el
  #                                                                       dibujo, en su misma rejilla x2; donde tocan la nieve, sobre la base)
  GROOVE = [[88, 104, 134, 190], [124, 140, 168, 150], [236, 242, 250, 170]] # (el surco, de 2 en 2 px y con los colores de las huellas en
  #                                                                       la nieve, tools/huellas.py: la pared en sombra, el fondo y el borde con luz)
  SPEED, RIDE_DY = 3.0, 3                                                # (casillas por segundo; Snake, invisible, en medio del trineo: la camara)
  module_function

  # sube a los que van (charsets) al trineo que esta en la casilla x, y (la de la punta de sus varas)
  def mount(x, y, riders)
    clear; @x, @y = x.to_f, y.to_f; @t = 0.0; @moving = false; vp = Spriteset_Map.viewport
    sb = RPG::Cache.character("$trineo", 0); @fw, @fh = sb.width / 4, sb.height / 4
    spr = ->(b, rect, ox, oy, z) { Sprite.new(vp).tap { |s| s.bitmap = b; s.src_rect = rect; s.ox, s.oy, s.z = ox, oy, z } }
    @sled = spr.(sb, Rect.new(0, 0, @fw, @fh), @fw / 2, @fh, 3000)
    @riders = riders.each_with_index.map do |name, i|
      cb = RPG::Cache.character(name, 0); cw, ch = cb.width / 4, cb.height / 4
      [spr.(cb, Rect.new(0, 0, cw, ch), cw / 2, ch, 3002 - i), SEATS[i]]
    end
    db = RPG::Cache.character("Followers/SAWSBUCK_3", 0); @dw, @dh = db.width / 4, db.height / 4
    @deer = [-DEER_DX, DEER_DX].map { |dx| [spr.(db, Rect.new(0, 0, @dw, @dh), @dw / 2, @dh, 3003), dx] }
    $game_player.transparent = true
    @trails = []; new_trail; @last = nil
    place
  end

  # los surcos que va dejando: un dibujo del tamano del mapa (encima del suelo, debajo de lo demas); el del mapa de antes se queda donde
  # estaba (al pasar a la ladera, su origen sube SALIDA_H filas)
  def new_trail
    b = Bitmap.new($game_map.width * 32, $game_map.height * 32)
    @trails << [Sprite.new(Spriteset_Map.viewport).tap { |s| s.bitmap = b; s.z = 1 }, 0]
  end

  def trail
    y1 = (((@y + 1) * 32) - RUNNER_DY).to_i; y0 = (@last ||= y1)       # (en px enteros: cada fotograma baja menos de 1, se
    return if y1 <= y0                                                   #   acumula hasta el px siguiente)
    @last = y1
    b = @trails.last[0].bitmap
    RUNNERS.each do |dx|
      x = ((@x * 32) + 16 + dx).round
      GROOVE.each_with_index { |c, i| b.fill_rect(x + (2 * i), y0, 2, y1 - y0, Color.new(*c)) }
    end
  end

  def go = (@moving = true)                                              # arranca hacia abajo

  def update(dt)
    return if !@sled
    if @moving
      @y += SPEED * dt; @t += dt
      @deer.each { |s, _| s.src_rect.x = ((@t * 8).to_i % 4) * @dw }     # (los Sawsbuck, al trote)
    end
    trail if @moving
    ride
    if $game_map.map_id == SALIDA && @y > SALIDA_H + 1                  # (cruza a la ladera: Snake, en el trineo, ya esta en ella)
      $map_factory.setCurrentMap
      if $game_map.map_id == LADERA
        @y -= SALIDA_H; @last -= SALIDA_H * 32; @trails.each { |t| t[1] -= SALIDA_H * 32 }; new_trail
      end
    elsif $game_map.map_id == LADERA && @y >= LOOP[1]                   # (el tramo que se repite: atras, sin costura, camara incluida)
      @y -= LOOP[1] - LOOP[0]; @last -= (LOOP[1] - LOOP[0]) * 32; ride   # (los surcos de
      #                                                                   esas filas ya estan: los dejo en la primera pasada)
    end
    place
  end

  def ride                                                               # (Snake, invisible, en medio del trineo: la camara le sigue)
    p = $game_player; ty = @y - RIDE_DY
    p.instance_variable_set(:@real_x, @x * Game_Map::REAL_RES_X); p.instance_variable_set(:@real_y, ty * Game_Map::REAL_RES_Y)
    p.instance_variable_set(:@x, @x.round); p.instance_variable_set(:@y, ty.round)
  end

  CAM_Y = 0.42                                                           # (el trineo, algo por encima de la mitad de la pantalla: se ve lo que viene)
  def camera                                                             # (la camara, con el: sin limite por abajo, que se ve el mapa unido)
    cx = (@x * 32) + 16 - (Graphics.width / 2); cy = ((@y + 1) * 32) - (@fh / 2) - (Graphics.height * CAM_Y)
    $game_map.display_x = cx.clamp(0, [($game_map.width * 32) - Graphics.width, 0].max).round * Game_Map::X_SUBPIXELS
    $game_map.display_y = cy.round * Game_Map::Y_SUBPIXELS              # (en px enteros: con medio px, Essentials redondea -128,5 a -129 y el
    #                                                                       mapa unido 1023,5 a 1024; quedan a 1 px y en el borde de una casilla
    #                                                                       una fila se queda sin pintar: la raya que parpadeaba en la costura)
  end

  def place
    camera if @moving
    ox, oy = $game_map.display_x / Game_Map::X_SUBPIXELS, $game_map.display_y / Game_Map::Y_SUBPIXELS
    cx, by = (@x * 32) + 16 - ox, ((@y + 1) * 32) - oy                   # (el centro y la base del trineo, en pantalla)
    @sled.x, @sled.y = cx, by
    @riders.each { |s, (dx, dy)| s.x, s.y = cx + dx, by - @fh + dy }
    @deer.each { |s, dx| s.x, s.y = cx + dx, by + DEER_DY }
    @trails.each { |s, oy0| s.x, s.y = -ox, oy0 - oy }
  end

  def clear
    (@trails || []).each { |s, _| s.bitmap.dispose; s.dispose }
    [@sled, *(@riders || []).map(&:first), *(@deer || []).map(&:first)].compact.each(&:dispose)
    @sled = nil; @riders = @deer = @trails = nil
  end
end
