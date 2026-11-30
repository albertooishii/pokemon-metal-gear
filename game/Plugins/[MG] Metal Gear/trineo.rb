#===============================================================================
# Pokemon Metal Gear: el trineo del final (nuestro, en lugar de la motonieve de MGS1; su dibujo, tools/trineo.py): tirado por dos Sawsbuck de
# invierno, con Snake y su acompanante sentados. Espera en la llanura de la salida (mapa 133, sus eventos); al subir, pasa a sprites propios
# (MGSled.mount), que bajan juntos: Snake va en el, invisible, con la camara siguiendole, y al cruzar el borde de abajo Essentials pasa a la
# ladera (mapa 136, unida sin carga: tools/ladera.rb). En ella baja sin fin por un tramo que se repite (LOOP, el de ladera_blocks.py) mientras
# salen los creditos encima (MGCredits.play con over:). Ya en la ladera, la camara gira a un modo 7 (como la intro de FFVI): la ladera en
# perspectiva mirando cuesta arriba, con los pinos de pie, los surcos perdiendose hacia el horizonte y el cielo de noche (m7_*; sus dibujos,
# tools/modo7.py; los pinos, de Data/mg_ladera.rxdata, tools/ladera.rb). Mientras baja, amanece (DAWN_SECS, PBDayNight.dawn de noche.rb):
# el tono del mapa y, en el modo 7, el cielo, que se funde con el del amanecer (modo7_alba), y la bruma, que toma su color
#===============================================================================
module MGSled
  SALIDA, LADERA = 133, 136
  SALIDA_H = 44                                                          # (las filas de la salida: al pasar a la ladera, y - SALIDA_H)
  SALIDA_OX = 8                                                          # (y x - SALIDA_OX: la ladera empieza en esa columna de la salida, tras su
  #                                                                        margen de rocas: PBS/map_connections.txt, escape_blocks.py OX)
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
  SHADOW_Y = 88                                                          # (el centro de su sombra, sombra_trineo, desde su base: bajo sus patines;
  #                                                                       la misma que le pone sombras.rb mientras espera)
  Z = 950                                                                # (el trineo; los que van, los Sawsbuck y las sombras, alrededor: por
  #                                                                       debajo de la bruma del viento y de la nieve que cae (z 1000, del tiempo),
  #                                                                       como los personajes del mapa, que si no se ven de otro tono, y por
  #                                                                       encima del modo 7 (700-904))
  HOP, HOP_ARC = 0.45, 26                                                # (el salto de cada uno a su asiento: segundos y altura del arco, px)
  DAWN_SECS = 150                                                        # (lo que tarda en amanecer desde que arranca: casi los creditos)
  M7_DAWN_FOG = [150, 138, 146]                                          # (la bruma del horizonte, ya amanecido: la del pie de modo7_alba)
  TRAIL_MORE = 8                                                         # (los surcos, unas filas mas alla del borde del mapa: el trineo lo cruza
  #                                                                       antes de que Essentials pase al de al lado)
  module_function

  # sube a los que van (charsets) al trineo que esta en la casilla x, y (la de la punta de sus varas); from: los personajes que suben (el
  # jugador y su acompanante), de pie junto a el: sus sprites salen de donde estan y saltan a sus asientos con board
  # snap: la camara, ya en el trineo (sin ir hasta el: tras un fundido)
  def mount(x, y, riders, from: nil, snap: false)
    clear; @x, @y = x.to_f, y.to_f; @t = 0.0; @moving = false; vp = Spriteset_Map.viewport
    sb = RPG::Cache.character("$trineo", 0); @fw, @fh = sb.width / 4, sb.height / 4
    spr = ->(b, rect, ox, oy, z) { Sprite.new(vp).tap { |s| s.bitmap = b; s.src_rect = rect; s.ox, s.oy, s.z = ox, oy, z } }
    shadow = ->(name, z) { b = RPG::Cache.picture(name); spr.(b, Rect.new(0, 0, b.width, b.height), b.width / 2, b.height / 2, z) }
    @sled = spr.(sb, Rect.new(0, 0, @fw, @fh), @fw / 2, @fh, Z)
    @riders = riders.each_with_index.map do |name, i|
      cb = RPG::Cache.character(name, 0); cw, ch = cb.width / 4, cb.height / 4
      c = from&.[](i)
      st = c && { k: 0.0, at: [c.screen_x, c.screen_y], row: { 2 => 0, 4 => 1, 6 => 2, 8 => 3 }[c.direction] }   # (de pie donde estaba)
      sp = spr.(cb, Rect.new(0, (st ? st[:row] : 0) * ch, cw, ch), cw / 2, ch, Z + 2 - i)
      [sp, SEATS[i], st, shadow.("sombra_suelo", Z - 3)]
    end
    @shadow = shadow.("sombra_trineo", Z - 1)
    db = RPG::Cache.character("Followers/SAWSBUCK_3", 0); @dw, @dh = db.width / 4, db.height / 4
    @deer = [-DEER_DX, DEER_DX].map { |dx| [spr.(db, Rect.new(0, 0, @dw, @dh), @dw / 2, @dh, Z + 3), dx, shadow.("sombra_suelo", Z - 2)] }
    $game_player.transparent = true
    @cam0 = [$game_map.display_x / Game_Map::X_SUBPIXELS, $game_map.display_y / Game_Map::Y_SUBPIXELS]; @cam_t0 = System.uptime - (snap ? CAM_PAN : 0)
    @trails = []; new_trail; @last = nil
    place
    @riders.each { |r| r[2][:at] = [r[2][:at][0] - @sled.x, r[2][:at][1] - @sled.y] if r[2] }   # (de pie, respecto al trineo)
    place
  end

  # los surcos que va dejando: un dibujo del tamano del mapa (encima del suelo, debajo de lo demas); el del mapa de antes se queda donde
  # estaba (al pasar a la ladera, su origen sube SALIDA_H filas)
  def new_trail
    b = Bitmap.new($game_map.width * 32, ($game_map.height + TRAIL_MORE) * 32)
    @trails << [Sprite.new(Spriteset_Map.viewport).tap { |s| s.bitmap = b; s.z = 1 }, 0, 0]   # (el surco, y donde empieza en el mapa de ahora)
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

  def go = (@moving = true; PBDayNight.dawn = 0.0)                       # arranca hacia abajo (y empieza a amanecer)

  def board                                                              # suben de un salto, uno detras de otro, y miran hacia delante: primero
    order = @riders.select { |r| r[2] }.sort_by { |_, (dx, _), st| -(st[:at][0] - dx).abs }   # quien va al asiento del otro lado
    order.each do |s, _, st|
      pbSEPlay("Player jump"); t0 = System.uptime
      loop do
        st[:k] = [(System.uptime - t0) / HOP, 1.0].min
        Graphics.update; Input.update; pbUpdateSceneMap; place
        break if st[:k] >= 1
      end
      pbSEPlay("Player fall"); s.src_rect.y = 0
      @riders.find { |r| r[0] == s }[2] = nil
      wait(0.15)
    end
    wait(CAM_PAN)                                                        # (lo que le quede a la camara para llegar)
  end

  def wait(secs)                                                         # (una pausa que sigue llevando la camara, que va por tiempo)
    t0 = System.uptime
    (Graphics.update; Input.update; pbUpdateSceneMap; place) while System.uptime - t0 < secs
  end

  def update(dt)
    return if !@sled
    dt = [dt, 1.0 / 30].min                                              # (un fotograma lento, el primero de los creditos, no lo hace saltar)
    if @moving
      @y += SPEED * dt; @t += dt; PBDayNight.dawn = [@t / DAWN_SECS, 1.0].min
      @deer.each { |s, _| s.src_rect.x = ((@t * 8).to_i % 4) * @dw }     # (los Sawsbuck, al trote)
    end
    trail if @moving
    ride
    if $game_map.map_id == SALIDA && @y > SALIDA_H + 1                  # (cruza a la ladera: Snake, en el trineo, ya esta en ella)
      $map_factory.setCurrentMap
      if $game_map.map_id == LADERA
        @y -= SALIDA_H; @x -= SALIDA_OX; @last -= SALIDA_H * 32
        @trails.each { |t| t[1] -= SALIDA_H * 32; t[2] -= SALIDA_OX * 32 }; new_trail
      end
    elsif $game_map.map_id == LADERA && @y >= LOOP[1]                   # (el tramo que se repite: atras, sin costura, camara incluida)
      @y -= LOOP[1] - LOOP[0]; @last -= (LOOP[1] - LOOP[0]) * 32; ride   # (los surcos de
      #                                                                   esas filas ya estan: los dejo en la primera pasada)
    end
    m7_start if @moving && !@m7 && $game_map.map_id == LADERA && @y >= M7_START
    place
    m7_draw(dt) if @m7
  end

  def ride                                                               # (Snake, invisible, en medio del trineo: la camara le sigue)
    p = $game_player; ty = @y - RIDE_DY
    p.instance_variable_set(:@real_x, @x * Game_Map::REAL_RES_X); p.instance_variable_set(:@real_y, ty * Game_Map::REAL_RES_Y)
    p.instance_variable_set(:@x, @x.round); p.instance_variable_set(:@y, ty.round)
  end

  CAM_Y = 0.42                                                           # (el trineo, algo por encima de la mitad de la pantalla: se ve lo que viene)
  CAM_PAN = 0.9                                                          # (al subir, la camara va hasta el, poco a poco, desde donde estaba)
  def active? = !!@sled
  def camera                                                             # (la camara, con el: sin limite por abajo, que se ve el mapa unido)
    cx = (@x * 32) + 16 - (Graphics.width / 2); cy = ((@y + 1) * 32) - (@fh / 2) - (Graphics.height * CAM_Y)
    cx = cx.clamp(0, [($game_map.width * 32) - Graphics.width, 0].max)
    k = [(System.uptime - @cam_t0) / CAM_PAN, 1.0].min; k = k * k * (3 - (2 * k))
    cx, cy = @cam0[0] + ((cx - @cam0[0]) * k), @cam0[1] + ((cy - @cam0[1]) * k) if k < 1
    $game_map.display_x = cx.round * Game_Map::X_SUBPIXELS
    $game_map.display_y = cy.round * Game_Map::Y_SUBPIXELS              # (en px enteros: con medio px, Essentials redondea -128,5 a -129 y el
    #                                                                       mapa unido 1023,5 a 1024; quedan a 1 px y en el borde de una casilla
    #                                                                       una fila se queda sin pintar: la raya que parpadeaba en la costura)
  end

  # sentados, se miran cara a cara (el de la izquierda, a la derecha y al reves) o, con false, miran hacia delante
  def face_each_other(on = true)
    @riders&.each { |sp, (dx, _)| sp.src_rect.y = (on ? (dx < 0 ? 2 : 1) : 0) * sp.src_rect.height }
  end

  def place
    camera
    ox, oy = $game_map.display_x / Game_Map::X_SUBPIXELS, $game_map.display_y / Game_Map::Y_SUBPIXELS
    cx, by = (@x * 32) + 16 - ox, ((@y + 1) * 32) - oy                   # (el centro y la base del trineo, en pantalla)
    cx, by = Graphics.width / 2, m7_base if @m7                         # (en el modo 7, abajo en el centro)
    cx, by = cx.round, by.round                                          # (en px enteros: entre dos px, mkxp-z los emborrona)
    zy = @m7 ? m7_squash : 1.0                                           # (en el modo 7, el trineo algo aplastado; los que van, igual)
    @sled.x, @sled.y, @sled.zoom_y = cx, by, zy
    @shadow.x, @shadow.y, @shadow.zoom_y = cx, (by - (SHADOW_Y * zy)).round, zy
    @riders.each do |s, (dx, dy), st, sh|
      tx, ty = cx + dx, (by - ((@fh - dy) * zy)).round                   # (su asiento)
      if st                                                              # (de pie junto al trineo o saltando a el: el arco, y su
        k = st[:k]; fx, fy = cx + st[:at][0], by + st[:at][1]            #   sombra por el suelo, que se pierde bajo el trineo)
        s.x, s.y = (fx + ((tx - fx) * k)).round, (fy + ((ty - fy) * k) - (HOP_ARC * 4 * k * (1 - k))).round
        s.z = Z + 5 + (s.y / 16)                                         # (de pie, delante quien esta mas abajo; sentados, Snake)
        sh.x, sh.y, sh.opacity, sh.visible = (fx + ((tx - fx) * k)).round, (fy + ((ty - fy) * k)).round - 4, 255 * (1 - k), true
      else
        s.x, s.y = tx, ty; sh.visible = false; s.z = Z + 2 - @riders.index { |r| r[0] == s }
      end
    end
    @deer.each { |s, dx, sh| s.x, s.y = cx + dx, by + DEER_DY; sh.x, sh.y = cx + dx, by + DEER_DY - 4 }
    [@sled, *@riders.map(&:first), *@deer.map(&:first)].each { |sp| pbDayNightTint(sp) }   # (la noche, como los personajes del mapa:
    #                                                                       el trineo que esperaba la llevaba; las sombras, sin ella, como las de sombras.rb)
    @trails.each { |s, oy0, ox0| s.x, s.y = ox0 - ox, oy0 - oy }
  end

  def clear
    m7_clear; PBDayNight.dawn = nil
    (@trails || []).each { |s, _| s.bitmap.dispose; s.dispose }
    [@sled, @shadow, *(@riders || []).flat_map { |r| [r[0], r[3]] }, *(@deer || []).flat_map { |d| [d[0], d[2]] }].compact.each(&:dispose)
    @sled = @shadow = nil; @riders = @deer = @trails = nil
  end

  #-----------------------------------------------------------------------------
  # el modo 7: cada fila de pantalla, bajo el horizonte, es una fila del suelo de la ladera (modo7_suelo, sin pinos) a la distancia que le
  # toca; los pinos, sprites escalados con la suya; lo lejano, en la bruma (FOG). Gira desde la vista de arriba: al empezar (e = 0) dibuja lo
  # mismo que el mapa (escala 1, sin bruma) y el horizonte baja desde muy arriba hasta M7_H en M7_TILT segundos. Mira cuesta arriba, hacia
  # atras: lo de mas arriba de la ladera se repite con el tramo del bucle (todo en ella es periodico desde la fila 6)
  #-----------------------------------------------------------------------------
  M7_START, M7_TILT = 14, 2.5                                            # (en que fila de la ladera empieza a girar; cuanto tarda)
  M7_H, M7_YREF, M7_BASE = 72, 200, 348                                  # (el horizonte; la fila de detras de los patines, a escala 1; la base
  #                                                                       del trineo: con los Sawsbuck, abajo del todo)
  M7_REAR = 148                                                          # (de la base del trineo a lo de detras de sus patines)
  M7_SQUASH = 0.8                                                        # (el trineo, de alto, ya girado: casa con la perspectiva; el autor)
  M7_K = 2.0                                                             # (la distancia de la camara, en veces la del horizonte: cuanto mas, mas plano)
  M7_DMAX, M7_FAR = 5200.0, 3600                                         # (la bruma, total a esa distancia; los pinos, hasta esta: medidas como
  #                                                                       al terminar de girar, con lo que queda por detras del trineo, m7_far)
  M7_FOG = [30, 45, 52]                                                  # (la del horizonte del fondo de combate del campo nevado: tools/modo7.py)
  M7_SNOW = Color.new(207, 217, 232)                                     # (fuera del suelo dibujado, a lo lejos: nieve, en la bruma)
  M7_Z = 700                                                             # (sus capas: las baldosas no pasan de ~600 y los copos van a 1000)
  M7_SKY_Z = 1001                                                        # (el cielo, sobre la bruma del viento; los pinos que asoman por
  #                                                                       encima del horizonte, a 1002, y los copos, a 1003)

  def m7_start
    vp = Spriteset_Map.viewport; @m7 = { t: 0.0, done: false }
    @m7_data = load_data("Data/mg_ladera.rxdata")
    @m7_ground = RPG::Cache.picture("modo7_suelo")
    mk = ->(z, b = Bitmap.new(Graphics.width, Graphics.height)) { Sprite.new(vp).tap { |sp| sp.bitmap = b; sp.z = z } }
    @m7_floor, @m7_grooves, @m7_fog = mk.(M7_Z), mk.(M7_Z + 1), mk.(M7_Z + 2)   # (por encima de las baldosas y por debajo de la nieve
    @m7_sky = mk.(M7_SKY_Z, RPG::Cache.picture("modo7_cielo"))         #   que cae, que va a z 1000 en el mismo viewport); el cielo, encima
    @m7_dawn = mk.(M7_SKY_Z, RPG::Cache.picture("modo7_alba"))          #   (y el del amanecer, que lo va tapando)
    #                                                                       de la bruma del viento (sus baldosas, tambien a 1000), m7_weather
    @m7_pines = []
    @trails.each { |sp, _| sp.visible = false }                         # (los surcos, ya en el suelo del modo 7)
  end

  def m7_squash = 1 - ((1 - M7_SQUASH) * m7_ease)
  def m7_ease = (x = [@m7[:t] / M7_TILT, 1.0].min; x * x * (3 - (2 * x)))
  def m7_base                                                            # (de donde estaba en la vista de arriba, sin redondear: casa al px con el
    by0 = ((@y + 1) * 32) - ($game_map.display_y / Game_Map::Y_SUBPIXELS) #   mapa al empezar, a la suya del modo 7)
    by0 + ((M7_BASE - by0) * m7_ease)
  end

  def m7_fog_color = (k = PBDayNight.dawn || 0; M7_FOG.zip(M7_DAWN_FOG).map { |a, b| (a + ((b - a) * k)).round })
  def m7_far(behind) = (M7_K * (M7_YREF - M7_H)) + [behind, 0].max    # (la distancia de lo que queda a behind px por detras, ya girada)
  def m7_fog(behind, e) = [(m7_far(behind) / M7_DMAX)**1.4, 1.0].min * e

  def m7_wrap(wy)                                                        # (cuesta arriba, el tramo del bucle sin fin)
    l0, l1 = @m7_data["loop"].map { |r| r * 32 }
    wy < l0 ? l0 + ((wy - l0) % (l1 - l0)) : [wy, @m7_ground.height - 1].min
  end

  def m7_draw(dt)
    @m7[:t] += dt; e = [m7_ease, 0.0005].max
    by = m7_base; yref = by - (M7_REAR * m7_squash); ht = yref - ((yref - M7_H) / e)    # (el horizonte: con e = 0, al infinito por arriba)
    len = yref - ht; dref = (1 + ((M7_K - 1) * e)) * len
    wref = ((@y + 1) * 32) - M7_REAR; camx = (@x * 32) + 16; w = Graphics.width
    proj = ->(y) { s = (y - ht) / len; [s, dref / s] }                   # (su escala y su distancia)
    # el suelo: de 2 en 2 filas (la rejilla x2 del dibujo, alineada con el mapa al empezar)
    b = @m7_floor.bitmap; b.clear; g = @m7_ground
    y0 = [ht.floor + 1, 0].max; y0 += 1 if (y0 - yref + wref).floor.odd?
    y0.step(Graphics.height - 1, 2) do |y|
      s, d = proj.(y); wy = m7_wrap((wref + dref - d).floor)
      sx0, sx1 = camx - ((w / 2) / s), camx + ((w / 2) / s)
      cx0, cx1 = [sx0, 0].max, [sx1, g.width].min
      b.fill_rect(0, y, w, 2, M7_SNOW) if cx0 > sx0 || cx1 < sx1
      dx0 = ((w / 2) + ((cx0 - camx) * s)).round; dx1 = ((w / 2) + ((cx1 - camx) * s)).round
      b.stretch_blt(Rect.new(dx0, y, dx1 - dx0, 2), g, Rect.new(cx0.round, wy, (cx1 - cx0).round, 1)) if dx1 > dx0
    end
    m7_pines(e, ht, len, dref, wref, camx)
    [@m7_floor, @m7_grooves, *@m7_pines].each { |sp| pbDayNightTint(sp) }   # (la noche, como el mapa; el cielo y la bruma ya son de noche)
    @m7_sky.y = @m7_dawn.y = ht.round - M7_H
    @m7_dawn.opacity = 255 * (PBDayNight.dawn || 0)
    @m7_fog.tone.set(*m7_fog_color.zip(M7_FOG).map { |a, b| a - b }, 0)   # (la bruma, del color de la del cielo)
    m7_weather(M7_SKY_Z + 2)
    return if @m7[:done]
    # los surcos (detras del trineo, hacia el horizonte) y la bruma: no cambian al avanzar, solo mientras gira
    gb = @m7_grooves.bitmap; gb.clear; fb = @m7_fog.bitmap; fb.clear
    y0.step(Graphics.height - 1, 2) do |y|
      s, _d = proj.(y)
      next if y >= yref
      RUNNERS.each do |dx|
        GROOVE.each_with_index { |c, i| gb.fill_rect(((w / 2) + ((dx + (2 * i)) * s)).floor, y, [(2 * s).round, 1].max, 2, Color.new(*c)) }
      end
    end
    ([ht.floor + 1, 0].max...Graphics.height).each do |y|              # (la bruma, de fila en fila: el suelo cambia de paridad al avanzar y,
      _s, d = proj.(y)                                                   #   de 2 en 2, su primera fila quedaba a veces sin ella: una raya)
      f = m7_fog(d - dref, e)
      fb.fill_rect(0, y, w, 1, Color.new(*M7_FOG, (255 * f).round)) if f > 0.004
    end
    @m7[:done] = true if e >= 1
  end

  def m7_pines(e, ht, len, dref, wref, camx)                             # (de pie, escalados con su distancia; de lejos a cerca)
    per = @m7_data["period"]; pat = @m7_data["pines"]; w = Graphics.width; n = 0
    r_far = ((wref - (M7_FAR - m7_far(0))) / 32).floor                   # (de lo mas lejos que se ve a lo de abajo de la pantalla)
    r_near = ((wref + dref - (dref * len / (Graphics.height - ht))) / 32).ceil + 1
    (r_far..r_near).each do |r|
      pat.each do |px, pr|
        next if r % per != pr
        d = dref + wref - ((r + 1) * 32); next if d < 8
        s = dref / d; sx = (w / 2) + (((px * 32) + 32 - camx) * s); next if sx < -40 * s || sx > w + (40 * s)
        sp = (@m7_pines[n] ||= Sprite.new(Spriteset_Map.viewport).tap { |q| q.bitmap = RPG::Cache.picture("modo7_pino"); q.ox = q.bitmap.width / 2; q.oy = q.bitmap.height })
        sy = ht + (s * len); sp.visible = true
        top = sy - (sp.bitmap.height * s)                                  # (los de lejos que asoman por encima del horizonte, sobre el cielo)
        sp.x, sp.y, sp.zoom_x, sp.zoom_y = sx.round, sy.round, s, s
        sp.z = top < ht + 1 ? M7_SKY_Z + 1 : M7_Z + 4 + (sy / 2).round
        sp.color = Color.new(*m7_fog_color, (255 * m7_fog(wref - ((r + 1) * 32), e)).round)
        n += 1
      end
    end
    @m7_pines[n..]&.each { |q| q.visible = false }
  end

  def m7_weather(z)                                                      # (los copos que caen, por encima del cielo; sus baldosas de bruma no)
    wt = $scene.instance_variable_get(:@spritesetGlobal)&.instance_variable_get(:@weather)
    (wt&.instance_variable_get(:@sprites) || []).each { |q| q.z = z if q && !q.disposed? }
  end

  def m7_clear
    return if !@m7
    m7_weather(1000)                                                     # (como los deja Essentials)
    [@m7_floor, @m7_grooves, @m7_fog].each { |sp| sp.bitmap.dispose; sp.dispose }
    @m7_sky.dispose; @m7_dawn.dispose; @m7_pines.each(&:dispose); @m7 = nil
  end
end

# con el trineo, la camara es suya (MGSled.camera): Essentials no la mueve al llevar a Snake, invisible, con el (si no, al arrancar, la
# pantalla daba un salto)
class Game_Player
  alias __mg_sled_update_screen_position update_screen_position unless method_defined?(:__mg_sled_update_screen_position)
  def update_screen_position(*args)
    return if MGSled.active?
    __mg_sled_update_screen_position(*args)
  end
end
