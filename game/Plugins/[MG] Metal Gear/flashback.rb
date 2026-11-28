#===============================================================================
# Pokemon Metal Gear: camara y recuerdos en las escenas.
#   MGCam.look(x, y)  -> la camara se desliza hasta la casilla (sin pasarse del borde del mapa; free: true, si: lo de mas alla, el vacio);
#   MGCam.back -> vuelve a Snake
#   MGFlash.open("flash_rex_bajo") ... mensajes ... MGFlash.teal ... MGFlash.close   (open(pic, teal: true, light: true))
#     Recuerdo a pantalla completa (Pictures/<nombre>.png con paneo vertical, o fotogramas animados en Pictures/clips/<nombre>/),
#     con el tono sepia lavado de MGS1 (o SEPIA_LIGHT con light: true en mapas claros); entra y cambia con fundido a blanco.
#   MGFlash.wash(true) ... MGFlash.wash(false)   -> ese mismo tono sepia lavado sobre el mapa (con su fundido)
#   MGFlash.wake ... MGFlash.focus   -> del negro a la pantalla desenfocada en ese tono (quien recupera la consciencia), y a enfocar
#   MGVision.open("mantis", x, y) ... mensajes ... MGVision.close
#     Vision (MGS1: Mantis en la mente de Snake): su sprite de mapa flotando sobre la casilla, en verdoso y vibrando.
#   MGVignette.set(true) ... MGVignette.set(false)   -> los bordes de la pantalla oscurecidos, con los colores de siempre (la vision de Mew en
#     el laboratorio secreto: el autor, que no sea como un recuerdo, con el sepia no se aprecian los colores). Sigue al cambiar de mapa.
#   En el mapa, el evento "Meryl" usa la version en ropa interior cuando ya toca el easter egg (rejillas.rb).
#===============================================================================
module MGCam
  module_function

  def target(x, y, free = false)
    m = $game_map
    tx = (x * Game_Map::REAL_RES_X) - Game_Player::SCREEN_CENTER_X
    ty = (y * Game_Map::REAL_RES_Y) - Game_Player::SCREEN_CENTER_Y
    max_x = (m.width - (Graphics.width.to_f / Game_Map::TILE_WIDTH)) * Game_Map::REAL_RES_X
    max_y = (m.height - (Graphics.height.to_f / Game_Map::TILE_HEIGHT)) * Game_Map::REAL_RES_Y
    free ? [tx, ty] : [tx.clamp(0, [max_x, 0].max), ty.clamp(0, [max_y, 0].max)]
  end

  def glide(tx, ty, secs)
    m = $game_map; x0, y0 = m.display_x, m.display_y; t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / secs, 1].min; e = k * k * (3 - (2 * k))       # suave al arrancar y al parar
      m.display_x = (x0 + ((tx - x0) * e)).round; m.display_y = (y0 + ((ty - y0) * e)).round
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
  end

  def look(x, y, secs = 1.6, free: false) = glide(*target(x, y, free), secs)
  def back(secs = 1.6) = glide(*target($game_player.x, $game_player.y), secs)
end

module MGFlash
  SEPIA = [Tone.new(110, 60, 20, 255), Color.new(255, 244, 228, 70)]
  TEAL  = [Tone.new(-15, 20, 25, 255), Color.new(30, 60, 62, 30)]
  PAN_SECS = 9.0                                                               # lo que tarda la camara en subir
  FPS = 15                                                                     # fotogramas por segundo en clips (Graphics/Pictures/clips/<pic>/)
  module_function

  def active? = !@vp.nil?

  def load_media(pic, teal, light)
    t, c = teal ? TEAL : [light ? SEPIA_LIGHT : SEPIA[0], SEPIA[1]]
    @vp.tone = t.clone; @vp.color = c.clone
    clips = Dir["Graphics/Pictures/clips/#{pic}/*.png"].sort.map { |f| f.sub(/\.png\z/, "") }
    if !clips.empty?
      @frames = clips; @shown = 0
      frame(0)
      @pic.x = (Graphics.width - @pic.bitmap.width) / 2; @pic.y = (Graphics.height - @pic.bitmap.height) / 2; @span = 0
    else
      drop_frame; @frames = nil; @shown = nil
      @pic.bitmap = RPG::Cache.picture(pic)
      @pic.x = -(@pic.bitmap.width - Graphics.width) / 2; @span = @pic.bitmap.height - Graphics.height
    end
    @t0 = System.uptime; @tone_from = nil
  end

  # los fotogramas de un clip, sueltos (no en la cache de imagenes: son muchos y grandes): el que se ve, y se suelta al pasar al siguiente
  def frame(k)
    old = @clip_bmp; @clip_bmp = Bitmap.new(@frames[k]); @pic.bitmap = @clip_bmp; @shown = k
    old&.dispose
  end
  def drop_frame = (@clip_bmp&.dispose; @clip_bmp = nil)

  def open(pic, teal: false, light: false)                                     # teal: todo en el tono verdoso; light: SEPIA_LIGHT en mapas claros
    if active?
      white(0, 255, 0.4)
      load_media(pic, teal, light)
      white(255, 0, 0.8)
      return
    end
    @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 9000
    @pic = Sprite.new(@vp)
    @white = Sprite.new(@vp); @white.bitmap = Bitmap.new(Graphics.width, Graphics.height); @white.z = 10
    @white.bitmap.fill_rect(0, 0, Graphics.width, Graphics.height, Color.white)
    white(0, 255, 0.4, keep_pic_hidden: true)
    load_media(pic, teal, light)
    white(255, 0, 0.8)
  end

  def white(from, to, secs, keep_pic_hidden: false)
    @pic.visible = !keep_pic_hidden
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / secs, 1].min; @white.opacity = from + ((to - from) * k)
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    @pic.visible = true
  end

  def teal(secs = 1.2) = (@tone_from = [@vp.tone.clone, @vp.color.clone, System.uptime, secs])

  # el mismo tono sobre el mapa (lo que se ve medio inconsciente: Snake tras la emboscada de Wolf): el tono, con $game_screen y su fundido
  # en frames; la capa crema, por encima del mapa, a la par (cuanto mas gris el tono, mas se ve: tambien al fundirse a negro y al quitarlo)
  # (tone: otro, en un mapa claro: con el de siempre, el B1 se quedaba casi en blanco)
  def wash(on, frames = 20, tone: SEPIA[0])
    @wash = on
    $game_screen.start_tone_change(on ? tone : Tone.new(0, 0, 0, 0), frames)
  end
  SEPIA_LIGHT = Tone.new(20, 0, -45, 255)                                      # (el de los mapas claros: el recuerdo de Raven en el B1)

  # despertar (MGS1: Snake recupera la consciencia): del negro a la pantalla desenfocada, en el tono de los recuerdos. Es una foto de la
  # pantalla emborronada, por encima del mapa y bajo los textos; se saca aun tapada, sin textos (llamarlo antes del primero), y se vuelve a
  # sacar mientras no hay texto en pantalla (lo que se mueve, como el saltito al hablar o el pestaneo, se ve tambien desenfocado). Va
  # enfocando poco a poco: con cada una de las lines frases que siguen, menos emborronada; focus la enfoca del todo y vuelve el color
  BLUR = 6                                                                     # (pasadas de Bitmap#blur, al principio)
  def wake(secs = 3.0, lines: 1)
    wash(true, 0); $scene.updateSpritesets                                     # (el mapa, ya en su tono: la foto)
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 160
    @blur_spr = Sprite.new(vp); @blur_k = 1.0; @passes = BLUR.to_f; @step = (BLUR - 1.0) / lines
    reblur; @waking = true                                                     # (tapada: sin otra foto hasta verse)
    black = Sprite.new(vp); black.z = 1; black.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    black.bitmap.fill_rect(black.bitmap.rect, Color.new(0, 0, 0))
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / secs, 1].min; black.opacity = 255 * (1 - k)
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    black.bitmap.dispose; black.dispose; @waking = false
  end

  def reblur
    @blur_spr.visible = false                                                  # (la foto, sin ella misma)
    b = Graphics.snap_to_bitmap; [@passes.round, 1].max.times { b.blur }
    @blur_spr.bitmap&.dispose; @blur_spr.bitmap = b; @blur_spr.visible = true
  end

  def focus(secs = 1.6)
    return if !@blur_spr
    wash(false, (secs * 20).round)                                             # (y el color, a la vez)
    t0 = System.uptime
    loop do
      @blur_k = 1 - [(System.uptime - t0) / secs, 1].min
      Graphics.update; Input.update; pbUpdateSceneMap
      break if @blur_k <= 0
    end
    vp = @blur_spr.viewport; @blur_spr.bitmap.dispose; @blur_spr.dispose; vp.dispose; @blur_spr = nil
  end

  def update_wash
    if @blur_spr
      talking = $game_temp.message_window_showing
      @passes = [@passes - @step, 1.0].max if @talking && !talking             # (acabada una frase, un poco mas enfocado)
      @talking = talking
      @blur_spr.opacity = 255 * @blur_k
      reblur if !@waking && !talking
    end
    return if !@wash && !@wash_spr
    if !@wash_spr
      @wash_spr = Sprite.new(Viewport.new(0, 0, Graphics.width, Graphics.height)); @wash_spr.viewport.z = 150   # (sobre el mapa y su mascara,
      @wash_spr.bitmap = Bitmap.new(Graphics.width, Graphics.height); @wash_spr.bitmap.fill_rect(@wash_spr.bitmap.rect, SEPIA[1])   #   bajo los textos)
    end
    @wash_spr.opacity = $game_screen.tone.gray
    return if @wash || $game_screen.tone.gray > 0
    vp = @wash_spr.viewport; @wash_spr.bitmap.dispose; @wash_spr.dispose; vp.dispose; @wash_spr = nil
  end

  def update
    return if !active? || (!@frames && !@span)
    if @frames
      k = [((System.uptime - @t0) * FPS).to_i, @frames.length - 1].min
      frame(k) if k != @shown
    else
      k = [(System.uptime - @t0) / PAN_SECS, 1].min
      @pic.y = -(@span * (1 - (k * k * (3 - (2 * k))))).round                   # de abajo (el suelo) hacia arriba (Rex)
    end
    return if !@tone_from
    t, c, s, secs = @tone_from; k = [(System.uptime - s) / secs, 1].min
    tt, tc = TEAL
    @vp.tone = Tone.new(t.red + ((tt.red - t.red) * k), t.green + ((tt.green - t.green) * k), t.blue + ((tt.blue - t.blue) * k), 255)
    @vp.color = Color.new(c.red + ((tc.red - c.red) * k), c.green + ((tc.green - c.green) * k), c.blue + ((tc.blue - c.blue) * k), c.alpha + ((tc.alpha - c.alpha) * k))
  end

  def close
    return if !active?
    white(0, 255, 0.5)
    @pic.visible = false
    t0 = System.uptime
    loop do                                                                    # del blanco, de vuelta a la celda
      k = [(System.uptime - t0) / 0.8, 1].min; @white.opacity = 255 * (1 - k)
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    drop_frame; @white.bitmap.dispose; @white.dispose; @pic.dispose; @vp.dispose
    @vp = nil; @tone_from = nil; @frames = nil; @shown = nil; @span = nil
  end
end

module MGVision
  # Vision (MGS1: Psycho Mantis en la cabeza de Snake): su miniatura de mapa flota sobre la casilla (tx, ty), todo pasa al
  # tono verdoso de los recuerdos y la imagen vibra; al cerrar, desaparece y vuelve el color normal.
  TONE = Tone.new(-15, 20, 25, 255)
  module_function

  def active? = !@vp.nil?

  def open(charset, tx, ty)
    close
    $game_screen.start_tone_change(TONE, 12)                                   # el mapa, en verdoso
    $game_screen.start_shake(2, 18, 20 * 600)                                  # y todo vibra un poco
    @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 99; @vp.tone = TONE.clone
    @spr = Sprite.new(@vp); @spr.bitmap = RPG::Cache.character(charset, 0)
    fw, fh = @spr.bitmap.width / 4, @spr.bitmap.height / 4
    @spr.src_rect.set(0, 0, fw, fh); @spr.ox = fw / 2; @spr.oy = fh
    @tx, @ty = tx, ty; @spr.opacity = 0
    pbSEPlay("MGS alert", 50, 60)                                              # (grave: un zumbido en la cabeza)
    fade(0, 1, 0.8)
  end

  def fade(from, to, secs)
    t0 = System.uptime
    loop do
      @k = from + ((to - from) * [(System.uptime - t0) / secs, 1].min)
      update; Graphics.update; Input.update; pbUpdateSceneMap
      break if System.uptime - t0 >= secs
    end
  end

  def update
    return if !active?
    t = System.uptime; k = @k || 0
    x, y = MGMoveAnim.tile_screen(@tx, @ty)
    @spr.x = x + $game_screen.shake; @spr.y = y - 10 + (3 * Math.sin(t * 2.5))  # flota sobre la casilla
    @spr.opacity = k * (190 + (40 * Math.sin(t * 9)) + (rand < 0.06 ? -90 : 0))   # parpadea, con cortes
  end

  def close
    return if !active?
    fade(1, 0, 0.6)
    $game_screen.instance_variable_set(:@shake_timer_start, nil); $game_screen.instance_variable_set(:@shake, 0)   # (para la vibracion; con fuerza 0, Game_Screen divide entre 0)
    $game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 12)
    @spr.dispose; @vp.dispose; @vp = nil
  end
end

module MGVignette
  DARK = Color.new(8, 10, 14)
  module_function

  def active? = !@spr.nil?

  def set(on, secs = 0.6)
    open if on
    return if !@spr
    from, to, t0 = @spr.opacity, (on ? 255 : 0), System.uptime
    loop do
      k = [(System.uptime - t0) / secs, 1].min
      @spr.opacity = from + ((to - from) * k)
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    close if !on
  end

  def open
    return if @spr
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 150      # (sobre el mapa, bajo los textos y los fundidos)
    @spr = Sprite.new(vp); @spr.bitmap = bitmap; @spr.opacity = 0
  end

  # la mascara: transparente en el centro y cada vez mas oscura hacia los bordes (una elipse del tamano de la pantalla); pequena, ampliada y
  # emborronada (sin escalones)
  def bitmap
    return @bmp if @bmp && !@bmp.disposed?
    w, h = 64, 48
    small = Bitmap.new(w, h)
    h.times do |y|
      w.times do |x|
        d = Math.sqrt(((((x + 0.5) / w) * 2) - 1)**2 + ((((y + 0.5) / h) * 2) - 1)**2)
        a = [[(d - 0.55) / 0.65, 0].max, 1].min
        small.set_pixel(x, y, Color.new(DARK.red, DARK.green, DARK.blue, 190 * (a**1.5)))
      end
    end
    @bmp = Bitmap.new(Graphics.width, Graphics.height)
    @bmp.stretch_blt(@bmp.rect, small, small.rect); small.dispose
    3.times { @bmp.blur }
    @bmp
  end

  def close
    return if !@spr
    vp = @spr.viewport; @spr.dispose; vp.dispose; @spr = nil
  end
end

# Clips de imagenes reales (MGS1: misiles, bidones... en la conversacion con Baker): fotogramas sueltos de
# Graphics/Pictures/clips/<clip>/ (tools/clips.py) a 15 por segundo, a pantalla completa por detras del cuadro de
# dialogo: la conversacion sigue mientras se ven. MGReel.play(["bidones", "operarios"], loop: true) los pone seguidos
# (con loop, en bucle; si no, se queda en el ultimo fotograma); otro play cambia de clip al momento; MGReel.stop vuelve al
# mapa con un fundido a negro.
module MGReel
  FPS = 15
  FADE = 0.3
  module_function

  def active? = !@vp.nil?

  def play(clips, loop: false)
    clips = Array(clips)
    if !active?
      @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 9000
      @spr = Sprite.new(@vp); @spr.zoom_x = @spr.zoom_y = 2
      @black = Sprite.new(@vp); @black.z = 10; @black.bitmap = Bitmap.new(Graphics.width, Graphics.height)
      @black.bitmap.fill_rect(0, 0, Graphics.width, Graphics.height, Color.new(0, 0, 0))
      fade(0, 255); start(clips, loop); draw; fade(255, 0)
    else
      start(clips, loop)
    end
  end

  def stop
    return if !active?
    fade(0, 255)
    @spr.visible = false
    fade(255, 0)
    @black.bitmap.dispose; @black.dispose; @spr.dispose; @vp.dispose
    @vp = nil
  end

  def start(clips, loop)
    @frames = clips.flat_map { |c| Dir["Graphics/Pictures/clips/#{c}/*.png"].sort.map { |f| f.sub(/\.png\z/, "") } }
    @loop = loop; @t0 = System.uptime; @shown = nil
  end

  def fade(from, to)
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / FADE, 1].min; @black.opacity = from + ((to - from) * k)
      draw; Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
  end

  def draw
    return if !active? || @frames.nil? || @frames.empty?                         # (aun sin clip: durante el primer fundido)
    k = ((System.uptime - @t0) * FPS).to_i
    k = @loop ? k % @frames.length : [k, @frames.length - 1].min
    return if k == @shown
    @spr.bitmap = RPG::Cache.load_bitmap("", @frames[k]); @shown = k
  end

  def update = draw
end

# Primer plano (MGS1: Snake arrastrado, sin que se vea quien le lleva): una foto de la pantalla en cada fotograma, ampliada k veces (pixel a
# pixel), con los pies del actor id pegados al borde de abajo (cut: los px que se quedan fuera), tambaleandose (medio inconsciente: se
# balancea, se va a los lados y se mece al paso). MGZoom.on(id) ... MGZoom.off. Con center: true, quieto y con el actor en el centro (un
# recuerdo: Meryl cuando la hiere Wolf). MGZoom.at(x, y, k): quieto, con ese punto del mapa en el centro (casillas, con decimales: lo que
# ve alguien que se asoma, como Otacon al hueco del ascensor de la Torre B)
module MGZoom
  module_function

  def glide(id, k, secs)                                                     # acercarse a ese evento poco a poco, desde la vista normal, y quedarse
    on(id, 1, center: true); @from = System.uptime; @secs = secs; @to = k
    t0 = System.uptime
    (Graphics.update; Input.update; pbUpdateSceneMap) while System.uptime - t0 < secs
  end

  def on(id, k = 2, cut: 16, center: false) = (@id, @k, @cut, @center = id, k, cut, center)   # (cut: lo que queda por debajo de la pantalla: las manos de
  #                                                                       quien arrastran, que no se vean libres en el vaiven)

  def at(x, y, k = 2) = (@id = nil; @at = [x, y]; @k = k)

  def off
    @id = @from = @at = nil
    return if !@spr
    vp = @spr.viewport; @spr.bitmap&.dispose; @spr.dispose; vp.dispose; @spr = nil
  end

  def update
    return if !@at && (!@id || !(e = $game_map&.events&.[](@id)))
    if !@spr
      vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 160      # (sobre el mapa y su tono, bajo los textos)
      @spr = Sprite.new(vp); @spr.zoom_x = @spr.zoom_y = @k
    end
    @spr.visible = false                                                        # (la foto, sin ella misma)
    b = Graphics.snap_to_bitmap; @spr.bitmap&.dispose; @spr.bitmap = b; @spr.visible = true
    if @at                                                                      # (un punto del mapa en el centro: su casilla, en pantalla)
      sx, sy = MGMoveAnim.tile_screen(@at[0] - 0.5, @at[1] - 0.5)
      @spr.zoom_x = @spr.zoom_y = @k; @spr.ox = sx; @spr.oy = sy - 16; @spr.x = Graphics.width / 2; @spr.y = Graphics.height / 2
      return
    end
    if @from                                                                    # (glide: del sitio en pantalla al centro, cada vez mas cerca)
      p = [(System.uptime - @from) / @secs, 1].min; p = p * p * (3 - (2 * p))
      @spr.ox = e.screen_x; @spr.oy = e.screen_y - 16; @spr.zoom_x = @spr.zoom_y = 1 + ((@to - 1) * p)
      @spr.x = e.screen_x + (((Graphics.width / 2) - e.screen_x) * p); @spr.y = (e.screen_y - 16) + (((Graphics.height / 2) - (e.screen_y - 16)) * p)
      return
    end
    return (@spr.ox = e.screen_x; @spr.oy = e.screen_y - 16; @spr.x = Graphics.width / 2; @spr.y = Graphics.height / 2) if @center
    t = System.uptime
    @spr.ox = e.screen_x; @spr.oy = e.screen_y; @spr.angle = 2.5 * Math.sin(t * 1.7)
    @spr.x = (Graphics.width / 2) + (8 * Math.sin(t * 1.1)).round; @spr.y = Graphics.height + @cut + (3 * Math.sin(t * 3.4)).round
  end
end

class Scene_Map
  alias __mg_flash_update_spritesets updateSpritesets unless method_defined?(:__mg_flash_update_spritesets) || private_method_defined?(:__mg_flash_update_spritesets)
  def updateSpritesets(*args)
    __mg_flash_update_spritesets(*args)
    MGFlash.update
    MGFlash.update_wash
    MGZoom.update
    MGVision.update
    MGReel.update
  end
end

class Game_Event
  alias __mg_meryl_character_name character_name unless method_defined?(:__mg_meryl_character_name) || private_method_defined?(:__mg_meryl_character_name)
  def character_name
    n = __mg_meryl_character_name
    return n if n != "meryl_situp" || ($PokemonGlobal&.mg_meryl_stage || 0) < MGGrate::MERYL.length - 1
    "meryl_egg_situp"
  end
end
