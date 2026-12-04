#===============================================================================
# Pokemon Metal Gear: escena del submarino durante la llamada de Campbell.
# Desde un evento: script "MGIntro.start" ... "MGIntro.stop". Se anima tambien
# mientras se muestran mensajes (Scene_Map#updateSpritesets se llama en ambos casos).
#===============================================================================
module MGIntro
  # [lineas, alineacion]; la primera linea va mas grande
  CREDITS = [
    [["Un fangame de", "Alberto Oishii"], :left],
    [["Basado en METAL GEAR SOLID", "de Hideo Kojima"], :right],
    [["Pokémon", "Nintendo  ·  Game Freak  ·  Creatures"], :left],
    [["Motor", "Pokémon Essentials v21.1  ·  mkxp-z"], :right]
  ]
  TITLE = "POKÉMON METAL GEAR"   # sale en la subida del ascensor del muelle (MGLift.ride), como en MGS1
  CARD_TIME = 8.0      # segundos que se ve cada tarjeta (1.5 de fundido de entrada y 1.5 de salida)
  CARD_GAP  = 6.0      # segundos sin creditos entre una tarjeta y la siguiente (se reparten a lo largo de la llamada)
  CREDITS_DELAY = 7.5  # despues del rotulo de lugar (MGIntro.location)
  SUB_Y = 70           # submarino (intro_sub.png, 460x172: casco de y 84 a 172): el casco y el VOA al soltarse quedan por encima del cuadro de texto (y 288)
  SUB_X = 12           # el submarino mira a la derecha (sprite en espejo)
  OCEAN_SPEED = 88     # px/s a los que pasa el fondo (intro_ocean_loop.png: el fondo y su espejo, 1024 de ancho)
  VOA_TUBE_X = 184     # compuerta de lanzamiento en la panza, hacia la mitad del casco (el VOA mide 96 de ancho)
  CAVE_LIGHT_X = 311   # columna de luz de intro_cave.png: por ahi sale Snake a la superficie
  VOA_TUBE_Y = 128     # (el VOA mide 26 de alto)
  LAUNCH_DROP = 1.4    # segundos que tarda el VOA en soltarse y bajar antes de arrancar
  module_function

  def active? = !@sprites.nil?

  def start
    return if active?
    @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 5000
    @t0 = System.uptime; @sprites = {}
    add = lambda do |key, file, x, y, z|
      s = Sprite.new(@vp); s.bitmap = RPG::Cache.picture(file); s.x = x; s.y = y; s.z = z; @sprites[key] = s
    end
    @ocean = Plane.new(@vp); @ocean.bitmap = RPG::Cache.picture("intro_ocean_loop"); @ocean.z = 0   # fondo en bucle (con su espejo: sin corte)
    3.times { |i| add.call("ray#{i}".to_sym, "intro_ray", 50 + (i * 150), 0, 1) }
    add.call(:sub, "intro_sub", SUB_X, SUB_Y, 3); @sprites[:sub].mirror = true        # mira a la derecha
    add.call(:sdv, "intro_sdv", 0, 0, 2); @sprites[:sdv].visible = false; @sprites[:sdv].mirror = true          # el VOA va dentro del submarino (detras del casco) hasta que lo lanzan
    @snow = Array.new(34) do |i|
      s = Sprite.new(@vp); s.bitmap = RPG::Cache.picture("intro_snow"); s.z = 2
      s.opacity = 90 + rand(120); [s, 6 + rand(14), rand * 6.28, rand(Graphics.width).to_f, rand(Graphics.height).to_f]
    end
    @credit = Sprite.new(@vp); @credit.z = 10; @credit.bitmap = Bitmap.new(Graphics.width, Graphics.height); @credit_idx = -1
    update
  end

  def draw_card(i)
    b = @credit.bitmap; b.clear; @credit_idx = i
    return if i < 0 || i >= CREDITS.length
    lines, align = CREDITS[i]
    title = (lines.length == 1)
    y0 = title ? 120 : (align == :left ? 60 : 180)   # siempre por encima del cuadro de texto (y >= 288)
    lines.each_with_index do |t, k|
      b.font.name = MessageConfig.pbGetSystemFontName
      b.font.size = (k == 0 && (title || lines.length > 1)) ? (title ? 44 : 30) : 24
      b.font.bold = title
      w = b.text_size(t).width; x = { left: 40, right: Graphics.width - 40 - w, center: (Graphics.width - w) / 2 }[align]
      col = (k == 0) ? Color.new(235, 240, 245) : Color.new(150, 200, 215)
      b.font.color = Color.new(0, 0, 0, 160); b.draw_text(x + 2, y0 + 2 + (k * 34), w + 8, 40, t)
      b.font.color = col; b.draw_text(x, y0 + (k * 34), w + 8, 40, t)
    end
  end

  # Rotulo de lugar al estilo MGS1: las letras aparecen una a una (maquina de escribir), se mantiene y se funde
  def location(line1, line2 = nil, hold = 2.5)
    vp = active? ? @vp : Viewport.new(0, 0, Graphics.width, Graphics.height)                 # (tambien en escenas del mapa)
    vp.z = 99_000 if !active?
    spr = Sprite.new(vp); spr.z = 11; spr.bitmap = Bitmap.new(Graphics.width, 120); spr.y = 298   # abajo, donde luego va el texto
    b = spr.bitmap; full = [line1, line2].compact
    draw = lambda do |n|
      b.clear; left = n
      full.each_with_index do |line, i|
        b.font.name = MessageConfig.pbGetSystemFontName; b.font.size = (i == 0) ? 32 : 24; b.font.bold = (i == 0)
        shown = line[0, [left, 0].max]; left -= line.length
        w = b.text_size(line).width; x = (Graphics.width - w) / 2; y = i * 44
        col = (i == 0) ? Color.new(235, 240, 245) : Color.new(150, 200, 215)
        b.font.color = Color.new(0, 0, 0, 160); b.draw_text(x + 2, y + 2, w + 8, 40, shown)
        b.font.color = col; b.draw_text(x, y, w + 8, 40, shown)
      end
    end
    total = full.sum(&:length); t0 = System.uptime; shown = -1
    loop do
      t = System.uptime - t0
      n = [(t / 0.06).floor, total].min
      if n != shown then draw.call(n); shown = n; pbSEPlay("GUI sel cursor", 40) if n > 0 && n < total end
      spr.opacity = (t < (total * 0.06) + hold) ? 255 : [255 - ((t - (total * 0.06) - hold) * 255 / 0.8), 0].max
      Graphics.update; Input.update; active? ? update : pbUpdateSceneMap
      break if spr.opacity <= 0
    end
    b.dispose; spr.dispose; vp.dispose if vp != @vp
  end

  # Instrucciones de juego (sin cuadro de dialogo): un panel en el centro de la pantalla con las lineas; se cierra con
  # el boton A (o B)
  def instructions(lines)
    lines = lines.map { |l| MGKeys.text(l) }                          # (los controles reales: teclas.rb)
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 99_000
    w = Graphics.width - 48
    tmp = Bitmap.new(1, 1); tmp.font.name = MessageConfig.pbGetSystemFontName; tmp.font.size = 24
    lines = lines.flat_map do |line|                                   # (cada linea, partida a lo ancho del panel)
      line.split(" ").each_with_object([""]) { |word, out| t = out[-1].empty? ? word : "#{out[-1]} #{word}"; tmp.text_size(t).width <= w - 40 ? out[-1] = t : out << word }
    end
    tmp.dispose
    h = 44 + (lines.length * 30)
    spr = Sprite.new(vp); spr.bitmap = Bitmap.new(w, h); spr.x = 24; spr.y = (Graphics.height - h) / 2
    b = spr.bitmap
    b.fill_rect(0, 0, w, h, Color.new(150, 200, 215, 200)); b.fill_rect(2, 2, w - 4, h - 4, Color.new(12, 22, 30, 225))
    b.font.name = MessageConfig.pbGetSystemFontName; b.font.size = 24
    lines.each_with_index do |line, i|
      b.font.color = Color.new(0, 0, 0, 160); b.draw_text(22, 24 + (i * 30), w - 40, 30, line)
      b.font.color = Color.new(235, 240, 245); b.draw_text(20, 22 + (i * 30), w - 40, 30, line)
    end
    pbSEPlay("GUI sel decision")
    spr.opacity = 0
    loop do
      spr.opacity += 32 if spr.opacity < 255
      Graphics.update; Input.update; pbUpdateSceneMap
      break if spr.opacity >= 255 && (Input.trigger?(Input::USE) || Input.trigger?(Input::BACK))
    end
    while spr.opacity > 0
      spr.opacity -= 32; Graphics.update; Input.update; pbUpdateSceneMap
    end
    b.dispose; spr.dispose; vp.dispose
  end

  # Logo del titulo, igual que la tarjeta final de los creditos (y la pantalla de PULSA START)
  def draw_title(b, y0 = 120, subtitle = nil)
    b.font.name = MessageConfig.pbGetSystemFontName
    if subtitle
      b.font.size = 24; b.font.bold = false; w = b.text_size(subtitle).width; x = (Graphics.width - w) / 2
      b.font.color = Color.new(0, 0, 0, 160); b.draw_text(x + 2, y0 - 26, w + 8, 40, subtitle)
      b.font.color = Color.new(150, 200, 215); b.draw_text(x, y0 - 28, w + 8, 40, subtitle)
    end
    t = TITLE
    b.font.size = 44; b.font.bold = true; w = b.text_size(t).width; x = (Graphics.width - w) / 2
    b.font.color = Color.new(0, 0, 0, 160); b.draw_text(x + 2, y0 + 2, w + 8, 40, t)
    b.font.color = Color.new(235, 240, 245); b.draw_text(x, y0, w + 8, 40, t)
  end

  # Sprite animado del Pokemon (eleccion del inicial), centrado con un halo detras
  def show_pokemon(species)
    return if !active?
    hide_pokemon
    @halo = Sprite.new(@vp); @halo.z = 19; @halo.bitmap = Bitmap.new(220, 220)
    110.downto(1) { |r| a = (70 * (1 - (r / 110.0))).to_i; @halo.bitmap.fill_rect(110 - r, 110 - (r * 0.55).to_i, r * 2, (r * 1.1).to_i, Color.new(90, 190, 210, a)) if r % 2 == 0 }
    @halo.x = (Graphics.width / 2) - 110; @halo.y = 150 - 60
    @poke = PokemonSprite.new(@vp); @poke.z = 20
    @poke.setSpeciesBitmap(species); @poke.setOffset(PictureOrigin::CENTER)
    @poke.x = Graphics.width / 2; @poke.y = 150
    Pokemon.play_cry(species)                                          # (su grito al ensenarlo, como en Pokemon; pbPlayCry ya no existe en v21)
  end

  def hide_pokemon
    @poke&.dispose; @poke = nil
    if @halo then @halo.bitmap.dispose; @halo.dispose; @halo = nil end
  end

  def update_credits(t)
    t -= CREDITS_DELAY
    cycle = CARD_TIME + CARD_GAP
    i = (t < 0) ? -1 : [(t / cycle).floor, CREDITS.length - 1].min     # tras el titulo ya no hay mas tarjetas
    local = t - (i * cycle)
    i = -1 if local > CARD_TIME && i < CREDITS.length - 1                 # hueco entre tarjetas
    draw_card(i) if i != @credit_idx
    @credit.opacity = (i < 0 || i >= CREDITS.length) ? 0 : (255 * [[local / 1.5, 1].min, [(CARD_TIME - local) / 1.5, 1].min].min).clamp(0, 255)
  end

  # La musica de la intro suena una sola vez: cuando acaba (la posicion vuelve al principio), se detiene
  def play_once(name, volume = 90)
    pbBGMPlay(name, volume); @bgm_last = 0.0; @bgm_elapsed = 0.0
  end

  def check_bgm_once
    return if !@bgm_last
    pos = Audio.bgm_pos
    @bgm_elapsed = (@bgm_elapsed || 0.0) + Graphics.delta
    if pos < @bgm_last - 1.0 || @bgm_elapsed >= 122.0
      pbBGMStop(0); @bgm_last = nil; @bgm_elapsed = nil
    else
      @bgm_last = pos
    end
  end

  def update
    check_bgm_once
    return if !active?
    t = System.uptime - @t0
    3.times do |i|
      r = @sprites["ray#{i}".to_sym]
      r.x = 50 + (i * 150) + (12 * Math.sin((t * 0.35) + (i * 1.7))).round
      r.opacity = 150 + (80 * Math.sin((t * 0.6) + (i * 2.1))).round
    end
    @sprites[:sub].y = SUB_Y + (2 * Math.sin(t * 0.5)).round
    @sprites[:sub].x = SUB_X + (14 * Math.sin(t * 0.08)).round + (@sub_dx || 0)   # se mece despacio sin salirse de plano; al lanzar el VOA avanza a la derecha
    update_credits(t)
    @poke&.update
    @ocean.ox = (t * OCEAN_SPEED).to_i % @ocean.bitmap.width   # el agua pasa hacia la izquierda: el submarino avanza
    @snow.each do |p|   # p = [sprite, velocidad (px/s), fase, x, y]
      p[4] = (p[4] - (p[1] * Graphics.delta)) % Graphics.height
      p[3] = (p[3] + ((Math.sin(t + p[2]) * 6) - OCEAN_SPEED) * Graphics.delta) % Graphics.width   # la nieve marina pasa con el agua
      p[0].x = p[3].round; p[0].y = p[4].round
    end
  end

  # "Lanzaremos un VOA monoplaza": sale disparado por el tubo de proa como un torpedo, dejando burbujas
  def launch_voa
    return if !active?
    sub = @sprites[:sub]; sdv = @sprites[:sdv]
    bub = Bitmap.new(4, 4); bub.fill_rect(1, 0, 2, 4, Color.new(170, 220, 235, 200)); bub.fill_rect(0, 1, 4, 2, Color.new(170, 220, 235, 200))
    bubbles = []
    add_bubble = lambda do |x, y, t|
      b = Sprite.new(@vp); b.bitmap = bub; b.z = 3; b.zoom_x = b.zoom_y = 1 + rand(2); bubbles << [b, x, y, t]
    end
    pbSEPlay("Battle throw", 100, 55)
    t0 = System.uptime; drop = LAUNCH_DROP
    loop do
      t = System.uptime - t0
      @sub_dx = -(18 * t).round                                 # el submarino sigue su rumbo hacia la izquierda
      update
      bx = sub.x + VOA_TUBE_X; by = sub.y + VOA_TUBE_Y           # compuerta en la panza, a mitad del casco
      if t < drop                                               # 1) se suelta y baja despacio, por debajo del casco
        k = t / drop
        sdv.x = bx; sdv.y = (by + (48 * k * k)).round
        12.times { add_bubble.call(bx + rand(sdv.bitmap.width), by + rand(30), t) } if bubbles.empty?   # golpe de burbujas al soltarse
      else                                                      # 2) arranca hacia la derecha, cada vez mas rapido
        u = t - drop
        sdv.x = (bx + (30 * u) + (34 * u * u)).round; sdv.y = (by + 48 + (6 * u) + (Math.sin(u * 4) * 1.5)).round
        add_bubble.call(sdv.x + 2 + rand(6), sdv.y + 8 + rand(10), t) if rand < 0.7   # estela desde la helice (detras, a la izquierda)
      end
      sdv.visible = true
      bubbles.each do |b, x, y, born|
        k = t - born; b.x = x + (Math.sin((k * 6) + y) * 2).round; b.y = (y - (40 * k)).round; b.opacity = 220 - (100 * k)
      end
      Graphics.update; Input.update
      break if sdv.x > Graphics.width + 20
    end
    sdv.visible = false
    bubbles.each { |b, *| b.dispose }; bub.dispose
  end

  # La cueva bajo el muelle: el VOA entra, se para bajo la luz y Snake sale buceando hacia la superficie.
  # Se queda en pantalla hasta el fundido a negro (finale); la quita stop.
  def cave_scene
    return if !active?
    w, h = Graphics.width, Graphics.height
    bg = Sprite.new(@vp); bg.z = 30; bg.bitmap = RPG::Cache.picture("intro_cave")
    voa = Sprite.new(@vp); voa.z = 31; voa.bitmap = RPG::Cache.picture("intro_sdv"); voa.mirror = true
    snake = Sprite.new(@vp); snake.z = 32; snake.bitmap = RPG::Cache.character("snake_hood", 0); snake.visible = false
    fw, fh = snake.bitmap.width / 4, snake.bitmap.height / 4
    bub = Bitmap.new(4, 4); bub.fill_rect(1, 0, 2, 4, Color.new(170, 220, 235, 200)); bub.fill_rect(0, 1, 4, 2, Color.new(170, 220, 235, 200))
    bubbles = []
    add_bubble = lambda { |x, y, t| b = Sprite.new(@vp); b.bitmap = bub; b.z = 33; bubbles << [b, x, y, t] }
    @cave = [bg, voa, snake, bub, bubbles]
    # fundido a negro desde el lanzamiento y fundido de entrada en la cueva (el VOA ha viajado hasta la isla)
    fade = Sprite.new(@vp); fade.z = 40; fade.bitmap = Bitmap.new(w, h); fade.bitmap.fill_rect(0, 0, w, h, Color.black)
    [bg, voa, snake].each { |sp| sp.visible = false }
    [[0, 255, 1.0, false], [255, 255, 0.4, true], [255, 0, 1.0, true]].each do |from, to, secs, show|
      [bg, voa].each { |sp| sp.visible = show }; voa.x = -200
      t0 = System.uptime
      loop do
        k = [(System.uptime - t0) / secs, 1].min
        fade.opacity = from + ((to - from) * k)
        Graphics.update; Input.update; update
        break if k >= 1
      end
    end
    fade.bitmap.dispose; fade.dispose
    stop_x = CAVE_LIGHT_X - (voa.bitmap.width / 2); arrive = 2.6; out = arrive + 0.6
    t0 = System.uptime
    loop do
      t = System.uptime - t0
      if t < arrive                                             # entra y frena (desaceleracion suave)
        k = t / arrive
        voa.x = (-110 + ((stop_x + 110) * (1 - ((1 - k)**3)))).round; voa.y = 250
        add_bubble.call(voa.x + 2, voa.y + 10 + rand(8), t) if rand < 0.6
      else
        voa.x = stop_x; voa.y = 250 + (1.5 * Math.sin(t * 3)).round
      end
      if t >= out                                               # Snake sale buceando por la columna de luz
        u = t - out; snake.visible = true
        snake.src_rect.set(((u * 6).to_i % 4) * fw, 3 * fh, fw, fh)   # de espaldas, nadando hacia arriba
        snake.x = CAVE_LIGHT_X - (fw / 2); snake.y = (222 - (70 * u)).round
        add_bubble.call(CAVE_LIGHT_X - 4 + rand(8), snake.y + 4, t) if rand < 0.5   # respirador
      end
      bubbles.each do |b, x, y, born|
        k = t - born; b.x = x + (Math.sin((k * 5) + y) * 2).round; b.y = (y - (45 * k)).round; b.opacity = 230 - (90 * k)
      end
      Graphics.update; Input.update; update
      break if snake.visible && snake.y < -fh
    end
  end

  # Final de la intro: la escena se funde a negro (el titulo sale despues, en el ascensor del muelle)
  def finale
    return if !active?
    w, h = Graphics.width, Graphics.height
    vp = Viewport.new(0, 0, w, h); vp.z = 6100
    black = Sprite.new(vp); black.bitmap = Bitmap.new(w, h); black.bitmap.fill_rect(0, 0, w, h, Color.black); black.opacity = 0
    title = Sprite.new(vp); title.bitmap = Bitmap.new(w, h); title.opacity = 0
    steps = @cave ? [[black, 255, 255, 0.01]] : [[black, 0, 255, 1.5], [nil, 0, 0, 0.8]]   # tras la cueva: corte directo al muelle
    steps.each do |spr, from, to, secs|
      t0 = System.uptime
      loop do
        k = [(System.uptime - t0) / secs, 1].min
        spr.opacity = from + ((to - from) * k) if spr
        Graphics.update; Input.update; update
        break if k >= 1
      end
    end
    @finale = [vp, black, title]                                       # el negro sigue hasta el teletransporte
  end

  def stop
    if @finale                                                         # el negro lo quita el teletransporte (MGLift.uncover)
      vp, black, title = @finale; title.bitmap.dispose; title.dispose; MGLift.hold_cover(black, vp); @finale = nil
    end
    return if !active?
    hide_pokemon
    if @cave
      bg, voa, snake, bub, bubbles = @cave; bubbles.each { |b, *| b.dispose }; bub.dispose
      [bg, voa, snake].each(&:dispose); @cave = nil
    end
    @ocean&.dispose; @ocean = nil
    @sprites.each_value(&:dispose); @snow.each { |p| p[0].dispose }; @credit.bitmap.dispose; @credit.dispose; @vp.dispose
    @sprites = nil; @snow = nil; @vp = nil
    @bgm_last = nil
  end
end

class Scene_Map
  alias __mg_intro_update_spritesets updateSpritesets unless method_defined?(:__mg_intro_update_spritesets) || private_method_defined?(:__mg_intro_update_spritesets)
  def updateSpritesets(*args)
    __mg_intro_update_spritesets(*args)
    MGIntro.update
  end
end

# Sin partida guardada, el juego empieza directamente con la historia (como MGS). Con partida guardada,
# pantalla de titulo y Continuar. (En modo depuracion se mantiene el menu de carga de Essentials.)
class Scene_MGNewGame
  def main = Game.start_new
end
alias __mg_pbCallTitle pbCallTitle unless Object.private_method_defined?(:__mg_pbCallTitle) || Object.method_defined?(:__mg_pbCallTitle)
def pbCallTitle
  return __mg_pbCallTitle if $DEBUG || SaveData.exists?
  Scene_MGNewGame.new
end

# Con partida guardada, antes del titulo (en vez de las pantallas de Essentials y mkxp-z, cuyos creditos estan en el submarino y en los
# finales): las nuestras, de unos 5 s cada una (en que se basa el juego y que es de fans, sin animo de lucro: tools/pantallas_inicio.rb),
# con la musica de la intro por debajo (Audio/ME/Intro, una vez; el autor); al acabar, o con A, el titulo
class IntroEventScene
  remove_const(:SPLASH_IMAGES); SPLASH_IMAGES = ["aviso1", "aviso2"]
  remove_const(:SECONDS_PER_SPLASH); SECONDS_PER_SPLASH = 5.0
  alias __mg_open_splash open_splash unless method_defined?(:__mg_open_splash) || private_method_defined?(:__mg_open_splash)
  def open_splash(scene, *args)
    pbMEPlay("Intro") if @index == 0
    __mg_open_splash(scene, *args)
  end
  alias __mg_close_splash close_splash unless method_defined?(:__mg_close_splash) || private_method_defined?(:__mg_close_splash)
  def close_splash(scene, args)
    Audio.me_stop if @index + 1 >= SPLASH_IMAGES.length                  # (al pasar al titulo; si se salta con A, tambien)
    __mg_close_splash(scene, args)
  end
end

# Pantalla de PULSA START: logo como en la intro, fondo animado (barrido de exploracion, lineas de datos
# que corren, pilotos que parpadean) y, al pulsar, sonido del codec en vez del grito de un Pokemon
class IntroEventScene
  MG_STRIPS = [[30, 1.1], [150, -0.7], [236, 1.6], [262, -1.2], [300, 0.9]]   # [y, px por frame]
  MG_LEDS   = [[40, 60], [470, 44], [58, 250], [446, 210], [400, 290], [96, 300]]

  alias __mg_open_title_screen open_title_screen unless method_defined?(:__mg_open_title_screen) || private_method_defined?(:__mg_open_title_screen)
  def open_title_screen(scene, *args)
    mg_title_start if !@mg_vp
    __mg_open_title_screen(scene, *args)
    pbMEPlay("Menu principal"); $mg_title_me = true                   # ("Main Menu" de MGS1, una vez y sin bucle: el autor; sin BGM de titulo)
  end

  def mg_title_start
    @mg_vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @mg_vp.z = 99999
    @mg_sprites = []; w = Graphics.width
    @mg_strips = MG_STRIPS.map do |y, v|
      b = Bitmap.new(w * 2, 4); x = 0
      while x < w
        n = 4 + rand(18); c = [Color.new(210, 110, 50, 170), Color.new(170, 60, 30, 170), Color.new(120, 30, 24, 200)].sample
        b.fill_rect(x, rand(2) * 2, n, 2, c) if rand < 0.75
        x += n + 2 + rand(6)
      end
      b.blt(w, 0, b, Rect.new(0, 0, w, 4))                               # repetida para que el desplazamiento no tenga costura
      s = Sprite.new(@mg_vp); s.bitmap = b; s.y = y; s.src_rect.set(0, 0, w, 4); @mg_sprites << s; [s, v, 0.0]
    end
    scan = Bitmap.new(w, 40)
    40.times { |i| scan.fill_rect(0, i, w, 1, Color.new(255, 70, 50, (60 * Math.sin(Math::PI * i / 40)).round)) }
    @mg_scan = Sprite.new(@mg_vp); @mg_scan.bitmap = scan; @mg_sprites << @mg_scan
    @mg_leds = MG_LEDS.map do |x, y|
      b = Bitmap.new(6, 6); b.fill_rect(0, 0, 6, 6, Color.new(255, 120, 60)); b.fill_rect(1, 1, 4, 4, Color.new(255, 210, 150))
      s = Sprite.new(@mg_vp); s.bitmap = b; s.x = x; s.y = y; @mg_sprites << s; [s, rand * 6.28, 1.5 + rand * 3]
    end
    @mg_logo = Sprite.new(@mg_vp); @mg_logo.bitmap = Bitmap.new(w, Graphics.height); @mg_logo.z = 10
    MGIntro.draw_title(@mg_logo.bitmap, 68); @mg_sprites << @mg_logo
    @mg_t0 = System.uptime
  end

  def mg_title_update
    return if !@mg_vp
    t = System.uptime - @mg_t0; w = Graphics.width
    @mg_strips.each { |st| st[2] = (st[2] + st[1]) % w; st[0].src_rect.x = st[2].round }
    @mg_scan.y = ((t * 60) % (Graphics.height + 80)) - 40
    @mg_leds.each { |s, ph, f| s.opacity = (Math.sin((t * f) + ph) > 0.2) ? 255 : 40 }
  end

  alias __mg_title_screen_update title_screen_update unless method_defined?(:__mg_title_screen_update) || private_method_defined?(:__mg_title_screen_update)
  def title_screen_update(scene, args)
    mg_title_update
    __mg_title_screen_update(scene, args)
  end

  def fade_out_title_screen(scene)
    onUpdate.clear
    onCTrigger.clear
    pbSEPlay("MGS codec open")
    @pic.moveXY(0, 20, 0, 0)   # 1 segundo de pausa
    pictureWait
    @pic.moveOpacity(0, FADE_TICKS, 0)
    @pic2.clearProcesses
    @pic2.moveOpacity(0, FADE_TICKS, 0)
    pbBGMStop(1.0)
    if @mg_vp
      t = System.uptime
      while (k = (System.uptime - t) / 0.4) < 1
        @mg_sprites.each { |s| s.opacity = 255 * (1 - k) }; Graphics.update
      end
      @mg_sprites.each { |s| s.bitmap.dispose; s.dispose }; @mg_vp.dispose; @mg_vp = nil
    end
    pictureWait
    scene.dispose
  end
end

# la musica del titulo (un ME, una vez) se corta al empezar o cargar partida: si no, tapa la del mapa hasta que acaba
module Game
  class << self
    alias __mg_title_me_start_new start_new unless method_defined?(:__mg_title_me_start_new) || private_method_defined?(:__mg_title_me_start_new)
    def start_new(*a)
      (Audio.me_stop; $mg_title_me = false) if $mg_title_me
      __mg_title_me_start_new(*a)
    end
    alias __mg_title_me_load load unless method_defined?(:__mg_title_me_load) || private_method_defined?(:__mg_title_me_load)
    def load(*a)
      (Audio.me_stop; $mg_title_me = false) if $mg_title_me
      __mg_title_me_load(*a)
    end
  end
end
