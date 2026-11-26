#===============================================================================
# Pokemon Metal Gear: llamadas de codec (estilo MGS1).
# Desde un evento: script  MGCodec.call(:campbell, "140.85")  ... mensajes ...  MGCodec.close
# Primer plano del retrato de la izquierda, temblando (desesperado): MGCodec.closeup(x, y, zoom) ... MGCodec.closeup(nil)
# Los mensajes que empiezan por "Campbell:", "Snake:", "Mei Ling:", "Naomi:", "Nastasha:" o "Miller:" iluminan el
# retrato de quien habla. Las barras de senal se animan mientras hay texto en pantalla.
# Interferencias sobre el retrato (cortan a Naomi): MGCodec.jam ... (y al colgar se quitan solas)
# :noise (Garganta Profunda, "Voz:"; y "Soldado:", las interferencias cuando a Meryl la descubren hablando): sin cara, solo ruido blanco que se mueve.
#===============================================================================
module MGCodec
  SPEAKERS = { "Campbell" => :campbell, "Coronel" => :campbell, "Mei Ling" => :meiling, "Naomi" => :naomi, "Nastasha" => :nastasha, "Miller" => :miller, "Meryl" => :meryl, "Otacon" => :otacon, "Voz" => :noise, "Soldado" => :noise, "Liquid" => :liquid, "Wolf" => :wolf }   # retrato que se ilumina
  module_function

  def active? = !@sprites.nil?
  # en una llamada, sonando o con el codec del menu abierto: los guardias se quedan quietos (sigilo.rb)
  def busy? = active? || @ringing || @menu
  def menu=(on); @menu = on; end

  def call(who, freq)
    pbSEPlay("MGS codec")                                       # te llaman: suena el codec
    @ringing = true
    t = System.uptime
    while System.uptime - t < 2.2
      Graphics.update; Input.update; pbUpdateSceneMap
    end
    open(who, freq, false)
  ensure
    @ringing = false
  end

  # outgoing = false cuando la llamada la recibe Snake (ya sono el aviso); si llama el, suena la apertura
  def open(who, freq, outgoing = true)
    close
    pbSEPlay("MGS codec open") if outgoing
    @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 5200
    @sprites = {}; @who = who; @speaker = nil; @t0 = System.uptime; @closeup = nil
    spr = lambda { |bmp, x, y, z| s = Sprite.new(@vp); s.bitmap = bmp; s.x = x; s.y = y; s.z = z; s }
    @sprites[:bg]    = spr.call(RPG::Cache.picture("codec_bg"), 0, 0, 0)
    @sprites[:left]  = spr.call(portrait(who), 64, 70, 1)
    @sprites[:right] = spr.call(RPG::Cache.picture(snake_portrait), 368, 70, 1)
    @scan = scan_bitmap                                                  # monitor: lineas de barrido que se desplazan
    @sprites[:left_scan]  = spr.call(@scan, 64, 70, 2)
    @sprites[:right_scan] = spr.call(@scan, 368, 70, 2)
    [:left_scan, :right_scan].each { |k| @sprites[k].src_rect.set(0, 0, SCAN_W, SCAN_H) }
    freq_bmp = freq_bitmap(freq)
    @sprites[:freq]  = spr.call(freq_bmp, 256 - (freq_bmp.width / 2), 84, 1)
    @sprites[:bars]  = spr.call(Bitmap.new(150, 14), 181, 140, 1)
    @sprites.each_value { |s| s.opacity = 0 }
    fade(0, 255)
  end

  # Con la capucha y el respirador puestos (muelle), su retrato con ellos; sin el traje (MGGear), sin camiseta
  def snake_portrait
    return "codec_snake_hood" if $game_switches[MGHood::SWITCH] && pbResolveBitmap("Graphics/Pictures/codec_snake_hood")
    return "codec_snake_sin" if MGGear.taken? && pbResolveBitmap("Graphics/Pictures/codec_snake_sin")
    "codec_snake"
  end

  # Bitmap con la frecuencia en digitos de 7 segmentos ("140.85"); "-" = digito apagado
  def freq_bitmap(freq)
    digits = RPG::Cache.picture("codec_digits")
    bmp = Bitmap.new(24 * freq.length, 40)
    freq.each_char.with_index do |ch, i|
      if ch == "-" then bmp.blt(i * 24, 0, digits, Rect.new(8 * 24, 0, 24, 40), 50)   # "8" tenue = apagado
      else bmp.blt(i * 24, 0, digits, Rect.new(((ch == ".") ? 10 : ch.to_i) * 24, 0, 24, 40))
      end
    end
    bmp
  end

  SCAN_W, SCAN_H, SCAN_LOOP = 80, 96, 48
  TONE_IDLE = Tone.new(-85, -15, -65, 255)         # monitor apagado: monocromo verde
  TONE_TALK = Tone.new(-60, 15, -40, 255)          # parpadeo de quien habla

  # Lineas oscuras cada 3 px y una franja clara cada SCAN_LOOP px; al desplazarlo, todo rueda hacia abajo
  def scan_bitmap
    b = Bitmap.new(SCAN_W, SCAN_H + SCAN_LOOP)
    b.fill_rect(0, 0, b.width, b.height, Color.new(60, 130, 95, 55))            # neblina verde: sombras lavadas
    (0...b.height).step(3) { |y| b.fill_rect(0, y, SCAN_W, 1, Color.new(0, 20, 8, 90)) }
    (0...b.height).step(SCAN_LOOP) do |y|
      6.times { |i| b.fill_rect(0, y + i, SCAN_W, 1, Color.new(140, 255, 170, 10 + (i * 6))) }
    end
    b
  end

  def fade(from, to)
    t = System.uptime
    loop do
      k = [(System.uptime - t) / 0.25, 1].min
      @sprites.each_value { |s| s.opacity = from + ((to - from) * k) }
      Graphics.update
      break if k >= 1
    end
  end

  def speaker_from(text)
    return if !active?
    name = text.to_s[/\A\s*(?:\\\w+(?:\[[^\]]*\])?)*\s*([^:]{1,12}):/, 1]
    return if !name
    @speaker = (name.strip == "Snake" || name.strip == $player&.name) ? :snake : (SPEAKERS[name.strip] || @speaker)
    face(@speaker) if @speaker && @speaker != :snake && !@jam && !@hold && !@who.to_s.start_with?(@speaker.to_s)   # varios interlocutores: cambia el retrato
  end                                                                       # (:meryl_mask sigue siendo Meryl)

  # primer plano (MGS1: Otacon, desesperado, al avisar de los soldados con camuflaje del ascensor de la Torre B): el retrato de la izquierda,
  # de cerca (zoom veces, en bloques: el trozo con la esquina en x, y) y temblando; closeup(nil), el retrato entero. El trozo, un pixel mas
  # por cada lado, para el temblor sin salirse del recuadro
  def closeup(x, y = nil, zoom = 2)
    s = @sprites&.[](:left) or return
    @closeup_bmp&.dispose; @closeup_bmp = nil; @closeup = nil
    return (s.bitmap = portrait(@who); s.src_rect.set(0, 0, SCAN_W, SCAN_H)) if !x
    src = portrait(@who); w, h = (SCAN_W / zoom.to_f).ceil + 2, (SCAN_H / zoom.to_f).ceil + 2
    @closeup_bmp = Bitmap.new(w * zoom, h * zoom)
    h.times { |j| w.times { |i| @closeup_bmp.fill_rect(i * zoom, j * zoom, zoom, zoom, src.get_pixel(x - 1 + i, y - 1 + j)) } }
    @closeup = zoom; s.bitmap = @closeup_bmp; s.src_rect.set(zoom, zoom, SCAN_W, SCAN_H)
  end

  # retrato de la izquierda (p. ej. face(:meryl) cuando se quita el pasamontanas)
  def face(who) = (@who = who; @sprites[:left].bitmap = portrait(who))
  def portrait(who) = who == :noise ? (@noise ||= Bitmap.new(SCAN_W, SCAN_H)) : RPG::Cache.picture("codec_#{who}")

  # ruido blanco en bloques de 2 px (la escala del codec), nuevo cada pocos fotogramas
  def noise_frame
    return if (@last_noise || 0) > System.uptime - 0.06
    @last_noise = System.uptime
    (0...SCAN_H).step(2) { |y| (0...SCAN_W).step(2) { |x| v = rand(256); @noise.fill_rect(x, y, 2, 2, Color.new(v, v, v)) } }
  end

  # interferencias sobre el retrato de la izquierda (MGS1: cortan a Naomi y se oye de fondo al Coronel por su auricular): su cara, con
  # lineas corridas y ruido que va y viene; mientras, quien hable no cambia el retrato. jam(false), limpio
  def jam(on = true)
    @jam = on
    return if !active?
    @jam_bmp&.dispose; @jam_bmp = nil
    @jam_bmp = Bitmap.new(SCAN_W, SCAN_H) if on
    @sprites[:left].bitmap = on ? @jam_bmp : portrait(@who)
  end

  # el retrato de la izquierda se queda aunque hable otro (MGS1: el Coronel irrumpe en la frecuencia de Miller); hold(false), como siempre
  def hold(on = true) = (@hold = on)

  # de una cara a otra entre interferencias (MGS1: Miller pasa a ser Liquid, "...migo, querido hermano")
  def morph(who, secs = 1.4)
    jam; t0 = System.uptime
    while (k = System.uptime - t0) < secs
      @who = who if k >= secs / 2                                        # (a media interferencia, la otra cara)
      Graphics.update; Input.update; pbUpdateSceneMap
    end
    @who = who; jam(false); @hold = false
  end

  def jam_frame
    return if (@last_jam || 0) > System.uptime - 0.06
    @last_jam = System.uptime
    src = portrait(@who); b = @jam_bmp; b.clear; @noise ||= Bitmap.new(SCAN_W, SCAN_H)
    @last_noise = nil; noise_frame
    (0...SCAN_H).step(2) { |y| b.blt(rand < 0.25 ? rand(-5..5) * 2 : 0, y, src, Rect.new(0, y, SCAN_W, 2)) }   # (lineas corridas)
    b.blt(0, 0, @noise, @noise.rect, rand < 0.15 ? 170 : 40 + rand(50))                                   # (y el ruido, a rafagas)
  end

  # Ocultar/mostrar el codec sin colgar (para ensenar el mapa mientras se habla)
  def hide = (fade(255, 0); @hidden = true)
  def show = (@hidden = false; fade(0, 255))

  def update
    return if !active? || @hidden
    noise_frame if @who == :noise
    jam_frame if @jam && @jam_bmp
    if @closeup && (@last_shake || 0) < System.uptime - 0.05                  # (el primer plano tiembla: un pixel del retrato)
      @last_shake = System.uptime; @sprites[:left].src_rect.set(@closeup * (1 + rand(-1..1)), @closeup * (1 + rand(-1..1)), SCAN_W, SCAN_H)
    end
    talking = $game_temp.message_window_showing
    roll = SCAN_LOOP - ((System.uptime * 24).to_i % SCAN_LOOP)
    { left: @speaker != :snake, right: @speaker == :snake }.each do |k, on|
      @sprites[k].opacity = on || @speaker.nil? ? 255 : 120
      @sprites[k].tone = (on && talking && (System.uptime * 8).to_i.even?) ? TONE_TALK : TONE_IDLE
      scan = @sprites[:"#{k}_scan"]
      scan.opacity = @sprites[k].opacity; scan.src_rect.set(0, roll, SCAN_W, SCAN_H)
    end
    b = @sprites[:bars].bitmap
    return if (@last_bars || 0) > System.uptime - 0.08
    @last_bars = System.uptime; b.clear
    10.times do |i|
      h = talking ? 3 + rand(11) : 2
      b.fill_rect(i * 15, 14 - h, 11, h, Color.new(90, 200, 120))
    end
  end

  def close
    return if !active?
    pbSEPlay("MGS codec close")
    fade(255, 0) if !@hidden
    @hidden = false
    @sprites.each_value { |s| s.bitmap.dispose if s.bitmap && [:freq, :bars].include?(@sprites.key(s)); s.dispose }
    @scan&.dispose; @scan = nil; @noise&.dispose; @noise = nil; @closeup_bmp&.dispose; @closeup_bmp = @closeup = nil
    @jam_bmp&.dispose; @jam_bmp = nil; @jam = false; @hold = false
    @vp.dispose; @sprites = nil; @vp = nil
  end
end

alias __mg_codec_pbMessage pbMessage unless Object.private_method_defined?(:__mg_codec_pbMessage) || Object.method_defined?(:__mg_codec_pbMessage)
def pbMessage(message, *args, **kwargs, &block)
  MGCodec.speaker_from(message) if MGCodec.active?
  __mg_codec_pbMessage(message, *args, **kwargs, &block)
end

# "Snake" a secas es el jugador: en los mensajes sale el nombre en clave que eligio en la intro ("Solid Snake" y
# "Liquid Snake" se quedan como estan)
def mg_player_name(text)
  name = $player&.name
  return text if nil_or_empty?(name) || name == "Snake"
  text.gsub(/(?<!Solid )(?<!Liquid )\bSnake\b/, name)
end
alias __mg_name_pbMessageDisplay pbMessageDisplay unless Object.private_method_defined?(:__mg_name_pbMessageDisplay) || Object.method_defined?(:__mg_name_pbMessageDisplay)
def pbMessageDisplay(msgwindow, message, *args) = __mg_name_pbMessageDisplay(msgwindow, mg_player_name(message), *args)

class Scene_Map
  alias __mg_codec_update update unless method_defined?(:__mg_codec_update) || private_method_defined?(:__mg_codec_update)
  def update(*args)
    MGCodec.menu = false                                                 # (el mapa sigue: el codec del menu ya se cerro)
    __mg_codec_update(*args)
  end

  alias __mg_codec_update_spritesets updateSpritesets unless method_defined?(:__mg_codec_update_spritesets) || private_method_defined?(:__mg_codec_update_spritesets)
  def updateSpritesets(*args)
    __mg_codec_update_spritesets(*args)
    MGCodec.update
  end
end

# Filtro del monitor del codec para retratos de otras pantallas (menu de pausa): tono verde y lineas que ruedan
module MGCodecFX
  module_function

  def attach(viewport, *portraits)
    detach
    @scan = MGCodec.scan_bitmap
    @pairs = portraits.map do |p|
      p.tone = MGCodec::TONE_IDLE
      s = Sprite.new(viewport); s.bitmap = @scan; s.x = p.x; s.y = p.y; s.z = p.z + 1
      s.src_rect.set(0, 0, MGCodec::SCAN_W, MGCodec::SCAN_H); [p, s]
    end
  end

  def update
    return if !@pairs
    roll = MGCodec::SCAN_LOOP - ((System.uptime * 24).to_i % MGCodec::SCAN_LOOP)
    @pairs.each { |p, s| s.src_rect.set(0, roll, MGCodec::SCAN_W, MGCodec::SCAN_H); s.visible = p.visible && !p.bitmap.nil? }
  end

  def detach
    @pairs&.each { |_, s| s.dispose }; @scan&.dispose; @pairs = @scan = nil
  end
end

class Scene_Map
  alias __mg_codecfx_update_spritesets updateSpritesets unless method_defined?(:__mg_codecfx_update_spritesets) || private_method_defined?(:__mg_codecfx_update_spritesets)
  def updateSpritesets(*args)
    __mg_codecfx_update_spritesets(*args)
    MGCodecFX.update
  end
end
