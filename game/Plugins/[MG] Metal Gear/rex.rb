#===============================================================================
# Pokemon Metal Gear: el combate contra Metal Gear REX (MGS1, cap. 23). Un jefe maquina (jefe_maquina.rb): la especie REX de tools/pbs.rb,
# su sprite, tools/rex_combate.py; 3 de tus Pokemon contra el. Por su cuenta usa el canon de
# railes (Electrocanon), los misiles (Bomba Iman), los pisotones (Terremoto) y los canones de la cabina (Foco Resplandor).
# Antes del combate, en el mapa, Gray Fox pelea solo contra REX y muere aplastado (fox_*, vulcan, laser, stomp, y leg_up, leg_press y crush, la pata: la escena del hangar,
# tools/hangar_rex.rb); despues, tus tres Pokemon contra REX, que empieza tocado por sus tajos, sin fases (nadie le rompe el radar: el autor). Sin ayudas.
#   MGRex.battle -> true si se gana
#===============================================================================
module MGRex
  LEVEL, HP_LEVEL = 46, 4
  BACKDROP = "hangar_rex"                                           # (el del hangar de la batalla, fondo 1 + base_hangar_1)
  module_function

  # la llegada al hangar (MGS1): REX sube en su plataforma desde la base, con Snake a sus pies (la escena de la base lo deja en blanco:
  # base_events.rb, ev 37). Mientras sube, en el sitio de la plataforma, su foso (Pictures/rex_foso), y de el sube la plataforma con REX y
  # Snake encima (Pictures/rex_plataforma, de tools/rex_plataforma.py, con sus dos sprites), acercandose y saliendo de la sombra, como el
  # montacargas del piso 1 (MGCargo.first_arrival), todo temblando y sin sonido. Al llegar, el golpe; y Snake baja de la plataforma a su sitio (una casilla mas abajo)
  PLAT_PX = [8 * 32 - 1, 9 * 32 - 1]                                 # (la esquina de la imagen de la plataforma en el mapa, en px)
  def rise(id = 12, secs = 5.0)
    rex, pl = $game_map.events[id], $game_player
    MGCam.look(pl.x, rex.y - 1, 0.01)                                  # (la camara, a la plataforma)
    plat = RPG::Cache.picture("rex_plataforma")
    rb = RPG::Cache.character(rex.character_name, 0); rw, rh = rb.width / 4, rb.height / 4
    sb = RPG::Cache.character(pl.character_name, 0); sw, sh = sb.width / 4, sb.height / 4
    parts = [[plat, plat.rect, *PLAT_PX],                                                   # (la plataforma, REX de frente y Snake de
             [rb, Rect.new(0, 0, rw, rh), (rex.x * 32) + 16 - (rw / 2), ((rex.y + 1) * 32) - rh],   #   espaldas a la camara, mirando a REX,
             [sb, Rect.new(0, sh * 3, sw, sh), (pl.x * 32) + 16 - (sw / 2), (pl.y * 32) - sh]]      #   en la fila de abajo de la plataforma)
    bx, by = parts.map { |_, _, x, _| x }.min, parts.map { |_, _, _, y| y }.min
    bw = parts.map { |_, r, x, _| x + r.width }.max - bx; bh = parts.map { |_, r, _, y| y + r.height }.max - by
    comp = Bitmap.new(bw, bh); parts.each { |b, r, x, y| comp.blt(x - bx, y - by, b, r) }
    vp = Spriteset_Map.viewport
    cx, cy = PLAT_PX[0] + (plat.width / 2), PLAT_PX[1] + (plat.height / 2)                  # (crece desde el centro de la plataforma)
    pit = Sprite.new(vp).tap { |s| s.bitmap = RPG::Cache.picture("rex_foso"); s.z = 1 }
    up = Sprite.new(vp).tap { |s| s.bitmap = comp; s.z = 2; s.ox = cx - bx; s.oy = cy - by }
    place = lambda do
      ox, oy = $game_map.display_x / Game_Map::X_SUBPIXELS, $game_map.display_y / Game_Map::Y_SUBPIXELS
      pit.x, pit.y = PLAT_PX[0] - ox, PLAT_PX[1] - oy; up.x, up.y = cx - ox, cy - oy
    end
    rex.opacity = 0; pl.transparent = true; place.call
    $game_screen.start_shake(4, 16, (secs * 40).round); MGRumble.pulse((secs * 1000).round, 0.6)   # (todo temblando, sin sonido: el autor)
    $game_screen.start_tone_change(Tone.new(0, 0, 0, 0), (secs * 12).round)               # (del blanco)
    MGLab.tween(secs) do |k|
      e = k * k * (3 - (2 * k))                                                            # (despacio desde el fondo, y frena al llegar)
      up.zoom_x = up.zoom_y = 0.35 + (0.65 * e)                                           # (desde muy abajo: al principio, ni se ve)
      t = -255 * (1 - e); up.tone = Tone.new(t, t, t * 0.9, 0)
      place.call
    end
    up.dispose; pit.dispose; comp.dispose
    rex.opacity = 255; pl.transparent = false
    $game_screen.start_shake(5, 14, 12); MGRumble.pulse(400, 0.9)                           # (llega: el ultimo golpe, solo temblor)
    pl.y_offset = -32; pl.turn_down; pbWait(0.4)                                              # (y Snake baja de la plataforma)
    pl.instance_variable_set(:@step_anime, true)
    MGLab.tween(0.3) { |k| pl.y_offset = (-32 * (1 - k)).round }
    pl.instance_variable_set(:@step_anime, false); pl.y_offset = 0; pl.turn_up
    MGCam.back(1.0)
  end

  # REX se pone en marcha en la base (mapa 128, el nivel de arriba): sube entero con su plataforma (la del hangar a su escala) hasta quedar
  # a ras de la punta de la pasarela de en medio y, al empezar, arranca los brazos de las dos L (arms). El mapa pasa a como queda (las
  # baldosas del interruptor sw, MGTiles: sin REX y con las L rotas) y lo de delante (rex_delante; luego, rex_delante_rota) tapa lo que aun
  # sube por debajo de las pasarelas. plat, la plataforma arriba del todo, y shift (cuanto sube), en px del mapa: de base_blocks.py.
  # No se para: Snake salta a la plataforma cuando pasa a ras y sigue subiendo con el hasta el blanco
  FADE = 1.0                                                             # (el fundido a blanco del final, en s)
  JUMP_SECS = 0.45                                                       # (lo que tarda Snake en saltar dos casillas)
  def rise_base(sw, plat, shift, arms, secs = 5.5, over = 200, think: nil)   # think: lo que piensa Snake al caer en ella (sin parar)
    vp = Spriteset_Map.viewport
    mk = ->(name, z) { Sprite.new(vp).tap { |s| s.bitmap = RPG::Cache.picture(name); s.z = z } }
    @base = [mk.("rex_plataforma_base", 1), mk.("rex_arriba", 2), mk.("rex_delante", 3)]
    @lift = 0
    @base_place = lambda do
      ox, oy = $game_map.display_x / Game_Map::X_SUBPIXELS, $game_map.display_y / Game_Map::Y_SUBPIXELS
      pf, rx, fr = @base
      pf.x, pf.y = plat[0] - ox, plat[1] + shift - @lift - oy
      rx.x, rx.y = -ox, -@lift - oy
      fr.x, fr.y = -ox, -oy
    end
    @base_place.call; MGTiles.swap(MGTiles.cells(sw))
    $game_screen.start_shake(3, 16, 9999); MGRumble.pulse(60_000, 0.6)
    pbSEPlay("PRSFX- Earthquake"); pbWait(0.6)
    @base[2].bitmap = RPG::Cache.picture("rex_delante_rota")                 # (arranca las L: polvo, golpe y destello)
    pbSEPlay("Anim/PRSFX- Explosion2"); pbSEPlay("MGS tank cannon", 70, 70)
    $game_screen.start_flash(Color.new(255, 240, 220, 150), 8)
    arms.each do |x, y|
      MGPuffs.add((x * 32) + rand(4..28), (y * 32) + rand(4..28), rise: 16, life: 1.3, drift: rand(-16..16), color: Color.new(150, 152, 146, 210))
    end
    pbWait(0.4)
    pl, total = $game_player, shift + over
    ease = ->(k) { k * (1 + k) / 2 }                                        # (arranca y va cada vez mas deprisa: no frena ni se para nunca)
    k_flush = (0..1000).map { |i| i / 1000.0 }.find { |k| total * ease.(k) >= shift }
    jumped = land = white = said = fade = nil; t0 = System.uptime; v_end = total * 1.5 / secs   # (v_end: a lo que llega, en px/s)
    loop do                                                                  # (sube sin parar; pasado secs, a esa misma velocidad)
      t = System.uptime - t0; k = t / secs
      @lift = (k <= 1 ? total * ease.(k) : total + ((t - secs) * v_end)).round
      if !jumped && t >= (k_flush * secs) - JUMP_SECS                      # (salta para caer justo cuando pasa a ras)
        jumped = true; pl.through = true; pl.turn_up; pbSEPlay("Player jump"); pl.jump(0, -2)
      end
      (land = @lift; (MGPop.say(pl, think); said = System.uptime) if think) if jumped && !land && !pl.jumping?
      pl.y_offset = -(@lift - land) if land                                 # (ya en la plataforma: sube con ella)
      @base[2].visible = false if @lift >= shift                            # (por encima de las pasarelas: sin lo de delante)
      if !white && land                                                     # (a blanco desde que cae, poco a poco: llega al blanco cuando ya se
        fade = said ? MGPop::SECS + 0.3 : FADE                              #   ha ido lo que piensa, que nunca se queda solo; el autor)
        white = System.uptime
      end
      if white                                                              # (el blanco, de suave a deprisa: un tono que suma blanco a ritmo
        v = 255 * ([(System.uptime - white) / fade, 1].min**2.6)             #   constante parece blanco del todo a la mitad)
        $game_screen.start_tone_change(Tone.new(v, v, v, 0), 0)
      end
      @base_place.call
      Graphics.update; Input.update; pbUpdateSceneMap
      break if white && System.uptime - white >= fade + 0.1
    end
    @base.each(&:dispose); @base = @base_place = nil; pl.y_offset = 0; pl.through = false
    $game_screen.start_shake(1, 1, 1); MGRumble.stop                      # (para el temblor: con fuerza 0, el motor divide por cero)
  end

  # la pelea de Gray Fox contra REX (MGS1, cap. 24), antes de tu combate: el Ninja (el evento FOX) salta de aqui para alla intentando
  # cortarlo, con los sonidos de su minijuego (ninja.rb), y REX le dispara: rafagas del Vulcan (polvo y traqueteo) y el laser (destello
  # rojo). Al final REX lo aplasta con la pata: sin dibujo nuevo, REX se alza y pisa con temblor y destello, y el Ninja desaparece debajo
  FOX = 13
  def fox = $game_map.events[FOX]

  def fox_leap(x, y, top: false) = leap(fox, x, y, top: top)             # salto del Ninja hasta (x, y); top: por encima de REX

  def leap(e, x, y, top: false, speed: 5)                              # un salto rapido (5: 0,1 s por casilla; 4, 0,125) y sin patalear en el aire
    e.through = true; e.instance_variable_set(:@always_on_top, top)
    e.walk_anime = false; e.instance_variable_set(:@pattern, 0)
    pbSEPlay("Player jump"); e.jump(x - e.x, y - e.y); e.jump_speed = speed; t0 = System.uptime
    (Graphics.update; Input.update; pbUpdateSceneMap) while e.jumping? && System.uptime - t0 < 3
    (e.instance_variable_set(:@jump_timer, nil); e.moveto(x, y)) if e.jumping?   # (por si el motor no lo actualiza: aterriza igual)
    e.walk_anime = true; pbSEPlay("Player fall")
  end

  # Liquid, vencido (MGS1: Snake lo lanza al borde y se precipita al vacio gritando «¡Snaaaaake!»): liquid_hit, un ultimo golpe psiquico de
  # Mew le echa de espaldas al borde de la cabeza de REX, donde se tambalea (y grita); liquid_fall, cae con gravedad y se pierde abajo
  EDGE = 24                                                              # (px que retrocede hasta el borde)
  def liquid_hit(id)
    e = $game_map.events[id]; e.through = true; e.walk_anime = false; e.instance_variable_set(:@pattern, 0); e.turn_right   # (de cara a Snake)
    m = $game_map.events[MEW]; m&.turn_left
    pbSEPlay("Cries/MEW"); MGLab.tween(0.18) { |k| m.x_offset = -(28 * k * k).round } if m   # (Mew se lanza hacia el...)
    psy_ball(m, e) if m                                                  # (...y le lanza su energia rosa)
    pbSEPlay("Battle damage super"); $game_screen.start_shake(4, 16, 8)
    MGLab.tween(0.25) do |k|                                             # (Liquid sale despedido y Mew vuelve a su sitio)
      e.x_offset = -(EDGE * (1 - ((1 - k)**2))).round; m.x_offset = -(28 * (1 - k)).round if m
    end
    MGLab.tween(0.7) { |k| e.x_offset = -EDGE + (2 * Math.sin(k * Math::PI * 5)).round }   # (se tambalea en el borde)
  end

  # una bola de energia psiquica rosa (pixeles de arte x2, con su halo) que va de un personaje a otro y estalla al llegar; en su propia capa,
  # encima del tono de la escena (en la del mapa, el tono oscuro y calido la volvia naranja)
  PSY = [[2.2, Color.new(255, 248, 254)], [3.8, Color.new(255, 176, 230)], [5.4, Color.new(244, 120, 210, 200)], [7.0, Color.new(230, 100, 200, 90)]]
  def psy_ball(from, to)
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 99_999
    b = Bitmap.new(14, 14)
    14.times { |y| 14.times { |x| d = Math.hypot(x - 6.5, y - 6.5); c = PSY.find { |r, _| d < r } and b.set_pixel(x, y, c[1]) } }
    s = Sprite.new(vp); s.bitmap = b; s.ox = s.oy = 7
    at = ->(ch) { [ch.screen_x, ch.screen_y - 20] }
    pbSEPlay("Anim/PRSFX- Psybeam", 80)
    MGLab.tween(0.35) do |k|
      (x0, y0), (x1, y1) = at.(from), at.(to); q = k * k
      s.x = x0 + ((x1 - x0) * q); s.y = y0 + ((y1 - y0) * q) - (6 * Math.sin(k * Math::PI))
      s.zoom_x = s.zoom_y = 2 + (0.5 * Math.sin(k * Math::PI * 6)).round(1)   # (palpita mientras vuela)
    end
    $game_screen.start_flash(Color.new(255, 190, 235, 170), 10)
    MGLab.tween(0.25) { |k| s.zoom_x = s.zoom_y = 2 + (6 * k); s.opacity = (255 * (1 - k)).round }   # (estalla contra el)
  ensure
    s&.dispose; b&.dispose; vp&.dispose
  end

  def liquid_fall(id, x, y)
    e = $game_map.events[id]
    MGLab.tween(0.8) do |k|                                              # (de espaldas al vacio, cada vez mas deprisa)
      e.x_offset = -EDGE - (12 * k).round; e.y_offset = (260 * k * k).round; e.opacity = (255 * (1 - (k**3))).round
    end
    e.transparent = true; e.opacity = 255; e.x_offset = e.y_offset = 0; e.moveto(x, y); e.walk_anime = true
    pbSEPlay("Player fall"); $game_screen.start_shake(4, 14, 8)
  end

  def fox_slash(kinds = %i[d h d2])                                     # una tanda de tajos (MGSlash) donde esta, un poco por todo su alrededor
    $game_screen.start_flash(Color.new(255, 255, 255, 90), 4)
    kinds.each do |k|
      x, y = fox.x + rand(-0.6..0.6), fox.y - 0.5 + rand(-0.5..0.3)
      MGSlash.cut(x, y, k); scar(x, y, k)
    end
    pbWait(0.1)
  end

  # las marcas de sus cortes sobre REX: una capa encima de su dibujo, sin tocarlo (la version B de tools/marcas_corte.py, mas grande y algo
  # transparente: el autor). Cada tajo deja una raja que brilla al rojo y se enfria hasta quedar oscura con el borde de abajo brillante;
  # solo sobre la silueta de REX. Sigue a REX (en el pisoton, metidas en sus trozos: las de la pata suben con ella) y se quita cuando estalla
  SCAR_LEN, SCAR_COOL, SCAR_A = 32, 1.6, 205                              # (px de arte; s; opacidad ya fria)
  SCAR_HOT = [Color.new(255, 244, 200), Color.new(255, 170, 70), Color.new(190, 70, 30)]
  SCAR_DARK, SCAR_LIT = Color.new(34, 36, 28), Color.new(196, 200, 176)
  def scar(tx, ty, kind)
    r = $game_map.events[12]; rs = MGScene.sprite_of(r) or return
    sr = rs.src_rect
    @scars ||= { spr: Sprite.new(rs.viewport).tap { |o| o.bitmap = Bitmap.new(sr.width, sr.height) }, cuts: [], map: $game_map.map_id }
    fx, fy = (r.x * 32) + 16 - (sr.width / 2), ((r.y + 1) * 32) - sr.height   # (la esquina del fotograma de REX, en px del mapa)
    cx, cy = ((((tx * 32) + 16 - fx) / 2).round * 2), ((((ty * 32) + 16 - fy) / 2).round * 2)   # (en la rejilla de pixeles de arte)
    dx, dy = { h: [1, 0], d: [1, 1], d2: [1, -1] }[kind]
    half = SCAR_LEN / 2; pix = []
    (-half..half).each do |i|
      edge, mid = i.abs > half - 2, i.abs < half - 5                       # (afilada en las puntas; abierta hacia el medio: hasta tres pixeles)
      [[-2, :core], [-1, :core], [0, :core], [1, :lit]].each do |o, role|
        next if (edge && (role == :lit || o == -1)) || (o == -2 && !mid)
        x, y = cx + (i * dx * 2), cy + (i * dy * 2) + (o * 2)
        next unless x.between?(0, sr.width - 2) && y.between?(0, sr.height - 2)
        pix << [x, y, role] if rs.bitmap.get_pixel(sr.x + x, sr.y + y).alpha > 0
      end
    end
    @scars[:cuts] << { pix: pix, t0: System.uptime, done: false } unless pix.empty?
  end

  def scar_color(role, k)                                                # al rojo, enfriandose hasta su color (k: 0..1)
    st = role == :core ? [SCAR_HOT[0], SCAR_HOT[1], SCAR_HOT[2], SCAR_DARK] : [SCAR_HOT[1], SCAR_HOT[2], SCAR_LIT, SCAR_LIT]
    f = k * (st.size - 1); i = [f.floor, st.size - 2].min; t = f - i; a, b = st[i], st[i + 1]
    Color.new(a.red + ((b.red - a.red) * t), a.green + ((b.green - a.green) * t), a.blue + ((b.blue - a.blue) * t), SCAR_A + (40 * (1 - k)))
  end

  def update_scars
    return if !@scars
    return clear_scars if $game_map.map_id != @scars[:map]
    rs = MGScene.sprite_of($game_map.events[12]); spr = @scars[:spr]
    return (spr.visible = false) if !rs
    spr.visible = !@scars_in; spr.x, spr.y, spr.ox, spr.oy, spr.z = rs.x, rs.y, rs.ox, rs.oy, rs.z + 1   # (@scars_in: ya dentro del pisoton, crush)
    @scars[:cuts].each do |c|
      next if c[:done]
      k = [(System.uptime - c[:t0]) / SCAR_COOL, 1].min; c[:done] = k >= 1
      c[:pix].each { |x, y, role| spr.bitmap.fill_rect(x, y, 2, 2, scar_color(role, k)) }
    end
  end

  def clear_scars = (@scars && (@scars[:spr].bitmap.dispose; @scars[:spr].dispose); @scars = nil)

  def vulcan(x, y, n = 8)                                              # una rafaga del Vulcan: impactos alrededor de (x, y)
    n.times do
      MGPuffs.add((x * 32) + rand(-40..56), (y * 32) + rand(-24..40), rise: 14, life: 0.9, drift: rand(-10..10), color: Color.new(170, 170, 160, 190))
      pbSEPlay("PRSFX- Barrage", 70, rand(110..130)); $game_screen.start_shake(2, 20, 4); pbWait(0.07)
    end
  end

  def laser(x, y) = (pbSEPlay("PRSFX- Hyperspace Fury1", 80); $game_screen.start_flash(Color.new(255, 60, 40, 180), 10); vulcan(x, y, 3))

  def stomp                                                             # REX se alza y pisa (entero: sin el Ninja debajo)
    r = $game_map.events[12]
    MGLab.tween(0.5) { |k| r.y_offset = -(14 * Math.sin(k * Math::PI / 2)).round }
    MGLab.tween(0.12) { |k| r.y_offset = -(14 * (1 - k)).round }; r.y_offset = 0
    pbSEPlay("PRSFX- Earthquake", 90); $game_screen.start_shake(9, 20, 16); MGRumble.pulse(500, 1.0)
    pbWait(0.4)
  end

  # REX aplasta al Ninja, que esta bajo la garra de su pata izquierda (MGS1: la aguanta mientras habla): levanta solo esa pata sobre el (leg_up;
  # sin dibujo nuevo: su sprite partido en el cuerpo, con el hueco de la pata, y la pata, por encima del Ninja), la va bajando mientras el
  # habla, aplastandolo poco a poco (leg_press: el Ninja tiembla al aguantarla) y, tras su ultima frase, la baja de golpe (crush): el Ninja
  # desaparece y salta la sangre
  LEG = [Rect.new(40, 350, 152, 40), Rect.new(20, 390, 172, 140)]        # (la pata izquierda, en el fotograma de REX: de la rodilla a la punta de
  #                                                                        las garras, en dos trozos para no llevarse el pie del cañon de al lado)
  def leg_up(lift = 84)
    r = $game_map.events[12]; rs = MGScene.sprite_of(r); sr = rs.src_rect
    body = Bitmap.new(sr.width, sr.height); body.blt(0, 0, rs.bitmap, sr)
    sb = @scars && @scars[:spr].bitmap; body.blt(0, 0, sb, sb.rect) if sb      # (las marcas de los cortes, en sus trozos)
    legb = Bitmap.new(sr.width, sr.height)
    LEG.each do |q|
      legb.blt(q.x, q.y, rs.bitmap, Rect.new(sr.x + q.x, sr.y + q.y, q.width, q.height)); legb.blt(q.x, q.y, sb, q) if sb
      body.clear_rect(q)
    end
    @scars_in = true
    fz = MGScene.sprite_of(fox)&.z || 0
    @leg = { r: r, rs: rs, up: 0, bmps: [body, legb],
             b: Sprite.new(rs.viewport).tap { |o| o.bitmap = body; o.ox, o.oy, o.z = rs.ox, rs.oy, rs.z },
             leg: Sprite.new(rs.viewport).tap { |o| o.bitmap = legb; o.ox, o.oy, o.z = rs.ox, rs.oy, [rs.z, fz].max + 1 } }   # (sobre el Ninja)
    r.opacity = 0; update_leg
    MGRumble.pulse(900, 0.4); pbSEPlay("PRSFX- Earthquake", 50, 70)
    MGLab.tween(0.9) { |k| @leg[:up] = (lift * Math.sin(k * Math::PI / 2)).round; update_leg }   # (la levanta despacio)
  end
  def update_leg
    l = @leg or return
    l[:b].x, l[:b].y = l[:rs].x, l[:rs].y; l[:leg].x, l[:leg].y = l[:rs].x, l[:rs].y - l[:up]
    update_zaps
  end
  # al aguantar la pata, su traje echa rayitos (los de la tortura y el pasillo electrificado: MGCurrent.arc), mas cuanto mas le aplasta:
  # cada leg_press sube su nivel (:zap); siguen saliendo mientras habla, hasta que lo aplasta (crush)
  def update_zaps
    l = @leg; n = l[:zap] or return
    t = System.uptime; return if t < (l[:zap_t] || 0)
    l[:zap_t] = t + 0.09
    s = (l[:zs] ||= Sprite.new(l[:rs].viewport).tap { |o| o.bitmap = Bitmap.new(Graphics.width, Graphics.height) })
    s.z = l[:leg].z + 1; s.bitmap.clear
    return if rand < 0.3 / n                                             # (chisporrotea: a ratos nada, menos cuanto mas le aplasta)
    cx, cy = fox.screen_x, fox.screen_y - 18
    rand(n..(2 * n)).times do
      a = rand * 2 * Math::PI; r0 = rand(3..8); r1 = r0 + rand(8..(10 + (5 * n)))
      MGCurrent.arc(s.bitmap, cx + (Math.cos(a) * r0), cy + (Math.sin(a) * r0 * 0.8), cx + (Math.cos(a) * r1), cy + (Math.sin(a) * r1 * 0.8), 2 + n)
    end
  end
  def leg_press(to, secs = 0.9)                                          # la baja un poco, aplastandolo: el Ninja tiembla al aguantarla
    l = @leg or return; from = l[:up]
    pbSEPlay("PRSFX- Earthquake", 40, 55); MGRumble.pulse(500, 0.3)
    MGLab.tween(secs) { |k| l[:up] = (from + ((to - from) * k)).round; fox.x_offset = k < 1 ? rand(-1..1) : 0; update_leg }
    fox.x_offset = 0
    l[:zap] = (l[:zap] || 0) + 1                                         # (ya le toca: echa mas rayitos, no antes)
    pbSEPlay("Anim/PRSFX- Spark#{l[:zap].odd? ? 1 : 2}", 50 + (15 * l[:zap]))
  end
  def crush(lift = 84)
    (leg_up(lift); pbWait(0.35)) unless @leg                             # (si no la habia levantado ya)
    l = @leg; from = l[:up]
    MGLab.tween(0.07) { |k| l[:up] = (from * (1 - k)).round; update_leg }    # (la baja de golpe)
    l[:up] = 0; update_leg; fox.transparent = true; l[:zap] = nil; l[:zs]&.bitmap&.clear   # (ya sin rayitos: la sangre)
    pbSEPlay("PRSFX- Earthquake", 100); pbSEPlay("Anim/PRSFX- Explosion2", 60, 60)
    $game_screen.start_flash(Color.new(200, 40, 40, 100), 8); $game_screen.start_shake(9, 22, 18); MGRumble.pulse(600, 1.0)
    MGBlood.burst(FOX, toward: 4); MGBlood.burst(FOX, toward: 6)
    pbWait(0.6)
    l[:r].opacity = 255; l[:b].dispose; l[:leg].dispose; l[:bmps].each(&:dispose); @leg = nil; @scars_in = false
    (l[:zs].bitmap.dispose; l[:zs].dispose) if l[:zs]
  end

  # tras estallar REX (MGS1, cap. 25): la ultima explosion lanza a Snake contra la pared y lo deja sin sentido (lie: tendido, su sprite
  # girado, sin emborronar; false: como estaba)
  def lie(on, side = 4)                                                 # side: la pared, a la izquierda (4) o a la derecha (6): la cabeza, hacia ella
    s = MGScene.sprite_of($game_player) or return
    k = side == 6 ? -1 : 1
    s.angle = on ? 90 * k : 0; $game_player.x_offset = on ? 14 * k : 0; $game_player.y_offset = on ? -12 : 0
  end

  # Meryl en brazos de Snake (al saltar de REX: «Peso mucho, ¿eh?»): tumbada, con la cabeza a la izquierda, a la altura de su pecho y por
  # delante de el (su sprite girado, MGScene.rotate: sin arte nuevo); off, se baja
  CARRY = [33, -23]                                                     # (px: centrada sobre el, a la altura del pecho)
  def carry(e, on)
    e.turn_down; e.instance_variable_set(:@always_on_top, false); e.walk_anime = !on; e.instance_variable_set(:@pattern, 0)
    e.instance_variable_set(:@step_anime, false)                         # (sin patalear: venia de desmayada, con las estrellitas animadas)
    MGScene.front(e.id, on); MGScene.rotate(e.id, on ? 90 : 0, *(on ? CARRY : [0, 0]))
  end

  # vencido, estalla por todo el cuerpo (MGS1): la camara sube a el y, una tras otra, la Explosion del combate (MGMoveAnim, con su sonido), con
  # su temblor, como los misiles del Hind en la azotea (MGRoof.strike); luego vuelve abajo, a Snake (y su sprite, destrozado: el evento)
  BLASTS = [[13, 12], [19, 9], [16, 6], [21, 12], [12, 8]]               # (las patas, la cabina, el radomo, el cañon...)
  def explode(x, y) = ($game_screen.start_shake(7, 18, 18); MGMoveAnim.play(:EXPLOSION, nil, x, y))
  def blow_up
    clear_scars
    MGCam.look(16, 9, 0.8)
    BLASTS.each { |x, y| explode(x, y) }
    MGCam.look(16, 14, 0.6)
  end
  # la ultima (MGS1): estalla el pie de REX, a la izquierda de Snake, que sale despedido de espaldas, a toda velocidad, hasta la pared de la
  # derecha mientras explota
  def final_blast
    pbMoveRoute($game_player, [PBMoveRoute::THROUGH_ON, PBMoveRoute::TURN_LEFT, PBMoveRoute::DIRECTION_FIX_ON, PBMoveRoute::WALK_ANIME_OFF,
                               PBMoveRoute::CHANGE_SPEED, 6, PBMoveRoute::UPPER_RIGHT] + [PBMoveRoute::RIGHT] * 12 +
                              [PBMoveRoute::DIRECTION_FIX_OFF, PBMoveRoute::WALK_ANIME_ON])
    explode($game_player.x - 1, $game_player.y - 1)
    pbWait(0.05) while $game_player.move_route_forcing
  end

  def battle
    MGMachineBoss.start(:REX, LEVEL, HP_LEVEL, backdrop: BACKDROP, bgm: "Combate jefe",   # (true si se gana: antes comparaba con 1 y nunca
                        intro: _INTL("¡Liquid ataca con Metal Gear REX!"), script: :mg_rex,   #  lo daba por ganado)
                        zoom: 1.5, hide_bases: [0, 1], hp: 0.8)        # (x1,5 y sin plataformas: el autor; tocado por los tajos del Ninja)
  end

  # el combate final (el autor): 6 contra 6, tu equipo contra el de Liquid, con Mewtwo acorazado de as. Antes, el Mew que libero Snake en
  # el laboratorio acude y se une a el (join_mew: al equipo o a la caja). Liquid solo le ha quitado el traje y la mochila (MGGear, los
  # recupera abajo). Vencido, Mewtwo se va volando (mewtwo_flee) y Mew vuelve a su Poke Ball (mew_back)
  MEW = 15                                                               # (Mew, junto a Snake en la cabeza de REX: tools/hangar_rex.rb)
  MEWTWO = 28                                                            # (el Mewtwo de Liquid en el hangar: tools/hangar_rex.rb)
  def mew = (@mew ||= Pokemon.new(:MEW, 50).tap { |m| %i[PSYCHIC AURASPHERE SHADOWBALL DAZZLINGGLEAM].each { |mv| m.learn_move(mv) }; m.calc_stats })
  def liquid_battle                                                      # (true si se gana, como TrainerBattle.start)
    setBattleRule("backdrop", "hangar_rex")                              # (el fondo del hangar, como contra REX: el autor)
    TrainerBattle.start(:LIQUID, "Snake")                                # (su tipo, Liquid, y su nombre: «Liquid Snake»)
  end

  # vencido, Mewtwo sube un poco cargando energia psiquica, revienta la armadura en un estallido con fragmentos y onda expansiva
  # (pasando a Followers/MEWTWO) y sale disparado volando hacia arriba (sombras.rb oculta su sombra al elevarse)
  ARMOR_COLORS = [[182, 192, 204], [126, 136, 150], [74, 82, 94], [198, 120, 255]].freeze

  def mewtwo_ring_bmp(size, thick, col)
    b = Bitmap.new(size, size); c = size / 2.0
    size.times do |y|
      size.times do |x|
        d = Math.hypot(x + 0.5 - c, y + 0.5 - c)
        next unless (d - (c - thick)).abs <= thick
        a = (255 * (1.0 - (d - (c - thick)).abs / thick)).round.clamp(0, 255)
        b.set_pixel(x, y, Color.new(col[0], col[1], col[2], a))
      end
    end
    b
  end

  def mewtwo_flee
    e = $game_map.events[MEWTWO] or return
    vp = MGLab.overlay; sprites = []
    aura_b = mewtwo_ring_bmp(48, 8, [205, 145, 255])
    wave_b = mewtwo_ring_bmp(64, 5, [240, 220, 255])
    aura = Sprite.new(vp).tap { |s| s.bitmap = aura_b; s.ox = s.oy = 24; s.blend_type = 1; sprites << s }
    wave = Sprite.new(vp).tap { |s| s.bitmap = wave_b; s.ox = s.oy = 32; s.blend_type = 1; s.visible = false; sprites << s }

    Pokemon.play_cry(:MEWTWO)
    pbSEPlay("Anim/PRSFX- Psycho Boost1", 80)
    MGLab.tween(0.55) do |k|
      e.y_offset = (-30 * (1 - ((1 - k)**2))).round
      e.x_offset = (Math.sin(k * Math::PI * 10) * 1.6 * k).round
      MGScene.sprite_of(e)&.tone = Tone.new((100 * k).round, (55 * k).round, (130 * k).round)
      aura.x, aura.y = e.screen_x, e.screen_y - 22
      aura.zoom_x = aura.zoom_y = 0.65 + (0.65 * k)
      aura.opacity = (200 * Math.sin(k * Math::PI * 0.65)).round
    end

    # Estallido: rompe la armadura y cambia a Mewtwo sin armadura
    e.x_offset = 0; aura.visible = false
    cx, cy = e.screen_x, e.screen_y - 22
    e.character_name = "Followers/MEWTWO"
    pbSEPlay("PRSFX- Mirror Shatter", 90); pbSEPlay("Anim/PRSFX- Explosion2", 65, 125)
    $game_screen.start_flash(Color.new(235, 210, 255, 210), 10)
    $game_screen.start_shake(6, 16, 12); MGRumble.pulse(450, 0.85)

    shards = Array.new(20) do |i|
      col = ARMOR_COLORS[i % ARMOR_COLORS.length]
      w, h = (i % 3 == 0 ? [6, 4] : [4, 4])
      bm = Bitmap.new(w, h); bm.fill_rect(0, 0, w, h, Color.new(*col, 255))
      ang = (i * (2 * Math::PI / 20)) + rand(-0.22..0.22)
      spd = (i % 4 == 3 ? rand(95..150) : rand(65..135))
      spr = Sprite.new(vp).tap { |s| s.bitmap = bm; s.ox = w / 2; s.oy = h / 2; s.x = cx; s.y = cy; sprites << s }
      { spr: spr, vx: Math.cos(ang) * spd, vy: (Math.sin(ang) * spd) - 35, rot: rand(-420..420), x: cx.to_f, y: cy.to_f }
    end

    wave.visible = true; wave.x, wave.y = cx, cy
    step_shards = proc do |dt, age|
      shards.each do |p|
        p[:vy] += 260.0 * dt
        p[:x] += p[:vx] * dt; p[:y] += p[:vy] * dt
        p[:spr].x = p[:x].round; p[:spr].y = p[:y].round
        p[:spr].angle = (p[:rot] * age) % 360
        p[:spr].opacity = (255 * [1.0 - (age / 1.05), 0.0].max).round
      end
    end

    prev = 0.0
    MGLab.tween(0.45) do |k|
      t = k * 0.45; dt = t - prev; prev = t
      e.y_offset = -32 - (2 * Math.sin(k * Math::PI)).round
      MGScene.sprite_of(e)&.tone = Tone.new((90 * (1 - k)).round, (50 * (1 - k)).round, (120 * (1 - k)).round)
      wave.zoom_x = wave.zoom_y = 0.4 + (2.6 * k)
      wave.opacity = (220 * (1 - k)).round
      step_shards.call(dt, t)
    end
    wave.visible = false

    # Sale disparado hacia arriba mientras los ultimos restos caen
    pbSEPlay("Anim/PRSFX- Fly2", 95); $game_screen.start_flash(Color.new(200, 170, 255, 100), 8)
    h = e.screen_y + 120; prev_k = 0.0
    MGLab.tween(0.75) do |k|
      dt = (k - prev_k) * 0.75; prev_k = k
      e.y_offset = -32 - (h * k * k).round
      step_shards.call(dt, 0.45 + (k * 0.75))
    end
    MGScene.hide(MEWTWO); e.x_offset = e.y_offset = 0
  ensure
    MGScene.sprite_of(e)&.tone = Tone.new(0, 0, 0, 0) if e
    sprites&.each { |s| s.bitmap&.dispose; s.dispose }
    vp&.dispose
  end
  def join_mew                                                         # (la pantalla de siempre, al equipo o a la caja; repitiendo el final o tras
    return if MGRexReplay.active? || mew_owned?                          #   perder el combate, ya es tuyo)
    MGParty.add(mew); @mew = nil
  end
  def mew_owned?
    return true if $player.party.any? { |pk| pk.isSpecies?(:MEW) }
    $PokemonStorage.maxBoxes.times.any? { |b| $PokemonStorage.maxPokemon(b).times.any? { |i| $PokemonStorage[b, i]&.isSpecies?(:MEW) } }
  end
  def mew_back                                                         # (tras el combate: en el equipo, vuelve a su Poke Ball; si no, se va
    return MGScene.recall(MEW) if $player.party.any? { |pk| pk.isSpecies?(:MEW) }   #   como vino)
    MGLab.teleport($game_map.events[MEW]); MGScene.hide(MEW)
  end

  def say(battle, text) = battle.pbDisplayPaused(text)

  def midbattle(battle, trigger)
    MGMachineBoss.boss(battle, :REX) or return
    battle.disablePokeBalls = true if trigger == "RoundStartCommand_1_foe"
  end
end
MidbattleHandlers.add(:midbattle_scripts, :mg_rex, proc { |battle, _idx, _target, trigger| MGRex.midbattle(battle, trigger) })

class Scene_Map
  alias __mg_rex_scars_update_spritesets updateSpritesets unless method_defined?(:__mg_rex_scars_update_spritesets) || private_method_defined?(:__mg_rex_scars_update_spritesets)
  def updateSpritesets(*args)
    __mg_rex_scars_update_spritesets(*args)
    MGRex.update_scars; MGRex.update_leg                                 # (las marcas de los cortes sobre REX; su pata, levantada)
  end
end

#===============================================================================
# Posjuego (el autor): al llegar con el Fulton al hangar de REX, el Coronel ofrece repetir el final como la primera vez: la subida de REX,
# Gray Fox, el combate, Liquid sobre REX, la huida en jeep, el choque, el trineo y los creditos (al acabar, de vuelta al posjuego). Se deja
# todo como al llegar REX al hangar (sus interruptores y los de los mapas del hangar, el tunel y la salida) y sin el posjuego hasta los
# creditos; Mew pelea, pero no se une otra vez (MGRex.join_mew)
#===============================================================================
module MGRexReplay
  HANGAR, MAPS = 130, [130, 132, 133]                                   # (el hangar de REX, el tunel de la huida y la salida)
  SW_ARRIVED = 260                                                      # (REX llega al hangar: su escena, tools/hangar_rex.rb)
  RESET = [259, 261, 262, 265, 266, 270, 271, 272]                      # (la salida del hangar, REX y Liquid vencidos, la huida, FoxDie, el choque
  #                                                                       y Meryl esperando)
  module_function
  def active? = !!$PokemonGlobal&.mg_rex_replay
  def offer
    return if $game_map.map_id != HANGAR || !$game_switches[MGEscape::SW_CLEARED] || active?
    MGCodec.call(:campbell, "140.85")
    pbMessage(_INTL("Campbell: Snake, está en el hangar de Metal Gear REX..."))
    yes = pbConfirmMessage(_INTL("Campbell: ¿Quiere volver a vivir el final de la misión? Desde REX hasta la huida, como la primera vez."))
    pbMessage(yes ? _INTL("Campbell: Entendido. Buena suerte, Snake.") : _INTL("Campbell: Entonces no puede quedarse ahí: el hangar es zona restringida. Le sacamos con el globo."))
    MGCodec.close
    yes ? start : MGFulton.back                                         # (sin la mision final, el hangar no se explora: el autor)
  end
  def start
    $PokemonGlobal.mg_rex_replay = true
    RESET.each { |s| $game_switches[s] = false }
    $game_switches[MGEscape::SW_CLEARED] = false                        # (como la primera vez: sin el posjuego hasta los creditos)
    data = $game_self_switches.instance_variable_get(:@data)
    data.keys.each { |k| data.delete(k) if MAPS.include?(k[0]) }
    $game_player.moveto(16, 18); $game_player.turn_up                   # (donde llega con REX, como desde la base)
    $game_switches[SW_ARRIVED] = true; $game_map.need_refresh = true
  end
  def finish = ($PokemonGlobal.mg_rex_replay = nil)
  # de donde se viene al hangar (andando desde la base o con el globo): adonde le devuelve el globo si no repite el final
  def mark_back(to) = ($PokemonGlobal.mg_rex_back = [$game_map.map_id, $game_player.x, $game_player.y] if to == HANGAR && $game_map.map_id != HANGAR)                     # (al acabar los creditos: MGCredits.play)
end
class PokemonGlobalMetadata
  attr_accessor :mg_rex_replay
end

class Scene_Map                                                         # (antes de llegar al hangar de REX: de donde viene; MGRexReplay.mark_back)
  alias __mg_rex_back_transfer transfer_player unless method_defined?(:__mg_rex_back_transfer)
  def transfer_player(*args)
    MGRexReplay.mark_back($game_temp.player_new_map_id) if $game_temp.player_transferring
    __mg_rex_back_transfer(*args)
  end
end
