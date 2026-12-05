#===============================================================================
# Pokemon Metal Gear: objetos de MGS1 con uso en el mapa.
#   Caja de carton: Snake se mete dentro y sale con el boton Select; quieto, los guardias no le ven (salvo pegados). Su letra es su
#   destino en los camiones (camiones.rb).
#   Granada chaff: 15 s de interferencias (camaras, puertas electronicas y el propio radar).
#   Granada aturdidora: fogonazo; los guardias cercanos que lo vean quedan aturdidos.
#   Prismaticos: camara libre con las teclas de direccion (salir: accion o cancelar).
#   Camara (MGS1): el mismo visor libre, con el boton A hace una foto (a la carpeta Fotos del juego); en ciertos sitios sale un Pokemon
#   fantasma en ella (como los fantasmas de las fotos de MGS1).
# Las tarjetas de acceso (KEYCARD1-7) no tienen uso directo: las comprueban las puertas. Una sola, como en MGS1: la nueva sustituye a la anterior.
#===============================================================================
[:CARDBOARDBOXA, :CARDBOARDBOXB, :CARDBOARDBOXC, :CHAFFGRENADE, :STUNGRENADE, :BINOCULARS, :CIGARETTES, :CAMERA, :OUTFITBAG].each do |item|
  ItemHandlers::UseFromBag.add(item, proc { |_item| next 2 })          # cierra la mochila y se usa en el mapa
end

ItemHandlers::UseInField.add(:CARDBOARDBOXA, proc { |item|
  if !$game_player.mg_boxed? && $game_player.mg_under_something?   # en un conducto o hueco no cabe
    pbMessage(_INTL("Aquí no hay sitio para meterse en la caja."))
    next false
  end
  $game_player.mg_box_toggle(item)
  next true
})
ItemHandlers::UseInField.copy(:CARDBOARDBOXA, :CARDBOARDBOXB, :CARDBOARDBOXC)   # (la B, la de las oficinas del almacen, y la C, la de las casetas
                                                                                 #   del campo nevado: igual que la A)

ItemHandlers::UseInField.add(:CHAFFGRENADE, proc { |_item|
  MGChaff.throw!
  next true
})

ItemHandlers::UseInField.add(:STUNGRENADE, proc { |_item|
  next false if !MGNuke.weapons_ok?                                     # (en el almacen de cabezas nucleares: almacen.rb)
  MGGuard.stun_grenade!
  MGMantis.stun!                                                        # (y a Mantis, en su minijuego: mantis.rb)
  next true
})

ItemHandlers::UseInField.add(:CIGARETTES, proc { |_item|
  MGCigarettes.smoke
  next true
})

ItemHandlers::UseInField.add(:BINOCULARS, proc { |_item|
  MGBinoculars.use
  next true
})

ItemHandlers::UseInField.add(:CAMERA, proc { |_item|
  MGPhoto.use
  next true
})

# Camuflaje optico (el de Otacon, que lo mete en el petate al regalarselo en el posjuego: tools/lab_events.rb): uno de los trajes del petate
# (MGOutfit, escenas.rb); puesto, Snake casi transparente y los salvajes no le ven (ni al andar ni los que salen por el mapa, que se van al
# ponerselo: salvajes.rb)
module MGCamo
  OPACITY = 90
  module_function
  def on? = MGOutfit.look == :camo
end

# Petate (posjuego): elegir la apariencia de Snake (MGOutfit, escenas.rb), con el camuflaje optico entre sus trajes
ItemHandlers::UseInField.add(:OUTFITBAG, proc { |_item|
  looks = MGOutfit::LOOKS
  cmd = pbMessage(_INTL("¿Qué te pones?"), looks.map { |_, n| _INTL(n) } + [_INTL("Cancelar")], looks.length)
  next false if cmd >= looks.length || looks[cmd][0] == MGOutfit.look
  was = MGCamo.on?; $PokemonGlobal.mg_outfit = looks[cmd][0]
  if MGCamo.on? || was                                                  # (el camuflaje: su sonido, y casi transparente o no)
    pbSEPlay("Anim/PRSFX- Teleport", 70, MGCamo.on? ? 120 : 90)
    $game_player.opacity = MGCamo.on? ? MGCamo::OPACITY : 255
  else
    pbSEPlay("MGS item equip")
  end
  pbMessage(MGCamo.on? ? _INTL("Snake se ha puesto el camuflaje óptico. Los soldados no le verán, y los Pokémon escondidos en la hierba no le saldrán.") : _INTL("Snake se ha cambiado de ropa."))
  next true
})
class Game_Player
  alias __mg_camo_update update unless method_defined?(:__mg_camo_update) || private_method_defined?(:__mg_camo_update)
  def update
    __mg_camo_update
    return if pbMapInterpreterRunning?
    @opacity = MGCamo::OPACITY if MGCamo.on? && @opacity == 255         # (si una escena se la devuelve, otra vez)
    @opacity = 255 if !MGCamo.on? && @opacity == MGCamo::OPACITY        # (y sin el: al repetir el final, sin el posjuego)
  end
end

# partidas de cuando el camuflaje era un objeto aparte: fuera de la mochila; a cambio, el petate (con el, dentro) y, si lo llevaba puesto,
# puesto
module Game
  class << self
    alias __mg_camo_load load unless method_defined?(:__mg_camo_load) || private_method_defined?(:__mg_camo_load)
    def load(save_data)
      __mg_camo_load(save_data)
      had = $bag.pockets.any? { |pk| pk.reject! { |it, _| it == :OPTICALCAMO } }
      $bag.registered_items.delete(:OPTICALCAMO)
      $bag.add(:OUTFITBAG) if had && !$bag.has?(:OUTFITBAG)
      g = $PokemonGlobal
      return if !g.instance_variable_defined?(:@mg_camo)
      g.mg_outfit = :camo if g.remove_instance_variable(:@mg_camo)
    end
  end
end

# Tarjeta de mayor nivel que lleva Snake (0 si ninguna). Como en MGS1, una sola tarjeta: la nueva sustituye a la de antes (PokemonBag#add)
def pbMGKeycardLevel = $bag.mg_card_level

#-------------------------------------------------------------------------------
# Caja de carton
#-------------------------------------------------------------------------------
class Game_Player
  BOX_STILL_TIME = 0.4   # segundos quieto para que la caja "desaparezca" para los guardias

  def mg_boxed? = (@mg_box == true)
  def mg_box_item = @mg_box_item || :CARDBOARDBOXA                  # (la caja en la que va: su destino, camiones.rb)
  def mg_box_charset = @mg_box_charset || "snake_box"
  def mg_since_move = (t = @mg_last_move) && t <= System.uptime ? System.uptime - t : 99   # (se guarda con la partida y el reloj vuelve a
  #                                                                                        #   empezar al arrancar: uno "del futuro" no vale)
  def mg_boxed_still? = mg_boxed? && !moving? && mg_since_move > BOX_STILL_TIME

  def mg_box_toggle(item = nil)
    @mg_box = !mg_boxed?
    @mg_box_charset = { CARDBOARDBOXB: "snake_box_b", CARDBOARDBOXC: "snake_box_c" }[item] || "snake_box" if item   # (la letra de la caja: item_icons.py)
    @mg_box_item = item if item
    @mg_crouch = false
    pbSEPlay(@mg_box ? "GUI storage pick up" : "GUI storage put down")
    @charsetData = nil                                                # (al salir, vuelve su charset: Essentials no lo cambia si
    set_movement_type(:walking_stopped)                               #   cree que ya lo lleva)
  end

  alias __mg_box_set_movement_type set_movement_type unless method_defined?(:__mg_box_set_movement_type) || private_method_defined?(:__mg_box_set_movement_type)
  def set_movement_type(type)
    __mg_box_set_movement_type(type)
    return if !mg_boxed? || ![:walking, :running, :walking_stopped].include?(type)
    @character_name = mg_box_charset
    self.move_speed = 2 if !@move_route_forcing                      # dentro de la caja se avanza despacio
  end

  alias __mg_box_update update unless method_defined?(:__mg_box_update) || private_method_defined?(:__mg_box_update)
  def update
    @mg_last_move = System.uptime if moving?
    __mg_box_update
    return if !mg_boxed? || @move_route_forcing                       # quieto, Snake se agacha: la caja en el suelo, sin los pies
    still = !moving? && mg_since_move > 0.1                           #   (item_icons.py); andando, levantada (con un respiro
    @character_name = still ? "#{mg_box_charset}_quieta" : mg_box_charset   #   entre paso y paso, para que no parpadee)
  end

  %i[check_event_trigger_here check_event_trigger_there].each do |m|
    alias_method :"__mg_box_#{m}", m unless method_defined?(:"__mg_box_#{m}") || private_method_defined?(:"__mg_box_#{m}")
    define_method(m) { |*args| $game_temp.mg_item_frame == Graphics.frame_count ? false : send(:"__mg_box_#{m}", *args) }
  end
end

# Dentro de la caja, el boton Select (con el que se pone) la quita, aunque haya otros objetos en el boton
alias __mg_box_pbUseKeyItem pbUseKeyItem unless defined?(__mg_box_pbUseKeyItem)
def pbUseKeyItem
  MGReady.sweep                                                         # (lo que falte en el boton Select: p. ej. de una partida de antes)
  return __mg_box_pbUseKeyItem if !$game_player.mg_boxed?
  $game_player.mg_box_toggle
  $game_temp.mg_item_frame = Graphics.frame_count                     # (esa pulsacion no hace nada mas)
end

#-------------------------------------------------------------------------------
# Granada chaff
#-------------------------------------------------------------------------------
module MGChaff
  DURATION = 15.0
  module_function

  def active? = (@until || 0) > System.uptime
  def throw!
    pbSEPlay("Battle throw"); @until = System.uptime + DURATION
  end

  # Destellos metalicos por la pantalla mientras dura
  def update
    if !active?
      @sprite&.bitmap&.dispose; @sprite&.dispose; @vp&.dispose; @sprite = @vp = nil
      return
    end
    if !@sprite
      @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 4900
      @sprite = Sprite.new(@vp); @sprite.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    end
    return if (@t || 0) > System.uptime - 0.08
    @t = System.uptime; b = @sprite.bitmap; b.clear
    left = (@until - System.uptime) / DURATION
    (60 * left).to_i.times do
      v = 170 + rand(85)
      b.fill_rect(rand(Graphics.width / 2) * 2, rand(Graphics.height / 2) * 2, 2, 2, Color.new(v, v, v + rand(20).clamp(0, 255 - v), 200))
    end
  end
end

#-------------------------------------------------------------------------------
# Granada aturdidora
#-------------------------------------------------------------------------------
module MGGuard
  STUN_REACH  = [Settings::SCREEN_WIDTH / 64, Settings::SCREEN_HEIGHT / 64]   # casillas a cada lado de Snake: lo que se ve en pantalla
  STUN_TIME   = 8.0

  # Fogonazo: toda la pantalla se queda blanca un instante y se apaga poco a poco (por encima de todo, tambien
  # del tono nocturno)
  def self.fogonazo(hold = 0.15, fade = 1.4)
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 99_000
    spr = Sprite.new(vp); spr.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    spr.bitmap.fill_rect(0, 0, Graphics.width, Graphics.height, Color.new(255, 255, 250))
    pbSEPlay("Voltorb Flip explosion", 100); MGRumble.pulse(400, 0.7)
    t0 = System.uptime
    loop do
      e = System.uptime - t0
      break if e >= hold + fade
      spr.opacity = (e < hold) ? 255 : (255 * (1 - ((e - hold) / fade))).to_i
      Graphics.update; Input.update; pbUpdateSceneMap
    end
    spr.bitmap.dispose; spr.dispose; vp.dispose
  end

  # Guardia dormido (pagina con el grafico genome_sleep): se despierta. how = :stun (aturdido), :hear (oyo ruido
  # y va a mirar) o :alert (te ve)
  def self.sleeping?(ev) = ev.character_name == "genome_sleep"
  def self.wake(ev, how)
    return if !sleeping?(ev)
    $game_self_switches[[ev.map_id, ev.id, "C"]] = true; $game_map.refresh                 # cambia ya de pagina (si no, el refresco pisa el estado)
    case how
    when :stun  then ev.mg_stun!(STUN_TIME)
    when :hear  then ev.mg_guard_hear($game_player.x, $game_player.y)
    when :alert then ev.turn_toward_player; ev.mg_guard_alert
    end
  end

  def self.stun_grenade!
    pbSEPlay("Battle throw")
    guards = $game_map.events.values.select { |g| g.mg_guard? && g.mg_guard_active? }
    held = guards.map { |g| [g, g.instance_variable_get(:@move_type)] }        # hasta el fogonazo no se mueve nadie
    held.each { |g, _| g.instance_variable_set(:@move_type, 0) }
    @held = true
    pbWait(0.25)
    held.each { |g, t| g.instance_variable_set(:@move_type, t) }
    @held = false
    $game_map.events.each_value { |g| wake(g, :stun) if sleeping?(g) && in_blast?(g) }   # el fogonazo despierta a los dormidos
    guards.each do |g|                                                  # y aturde a los que lo ven
      g.mg_stun!(STUN_TIME) if g.mg_guard_active? && in_blast?(g) && clear_ray?($game_map, g.x, g.y, $game_player.x, $game_player.y)
    end
    fogonazo
  ensure
    @held = false
  end
  def self.held? = @held
  def self.in_blast?(g) = (g.x - $game_player.x).abs <= STUN_REACH[0] && (g.y - $game_player.y).abs <= STUN_REACH[1]
end

#-------------------------------------------------------------------------------
# Prismaticos: camara libre
#-------------------------------------------------------------------------------
module MGBinoculars
  RADIUS, SEP = 150, 92                                              # los dos circulos del visor (radio y separacion de su centro), px
  module_function

  # Visor: negro salvo dos circulos (devuelve [viewport, sprite])
  def build_mask
    w, h = Graphics.width, Graphics.height
    vp = Viewport.new(0, 0, w, h); vp.z = 5300
    mask = Sprite.new(vp); mask.bitmap = Bitmap.new(w, h); pbSetSmallFont(mask.bitmap)
    r = RADIUS; cy = h / 2; cxs = [(w / 2) - SEP, (w / 2) + SEP]
    h.times do |y|
      spans = cxs.filter_map do |cx|
        dy = y - cy; next if dy.abs >= r
        dx = Math.sqrt((r * r) - (dy * dy)).to_i; [cx - dx, cx + dx]
      end.sort
      x = 0
      spans.each { |a, b| mask.bitmap.fill_rect(x, y, a - x, 1, Color.black) if a > x; x = [x, b].max }
      mask.bitmap.fill_rect(x, y, w - x, 1, Color.black) if x < w
    end
    pbDrawTextPositions(mask.bitmap, [[_INTL("PRISMÁTICOS"), w / 2, h - 30, :center, Color.new(140, 240, 170), Color.new(0, 30, 10)]])
    [vp, mask]
  end

  # lo que se ve por el visor (el borde de sus circulos), al menos AHEAD casillas por delante de Snake hacia donde mira
  def ahead(p, dx, dy, w, h)
    rx, ry = Game_Map::REAL_RES_X, Game_Map::REAL_RES_Y
    ox, oy = w / 2.0 / Game_Map::TILE_WIDTH, h / 2.0 / Game_Map::TILE_HEIGHT
    ex, ey = (SEP + RADIUS).to_f / Game_Map::TILE_WIDTH, RADIUS.to_f / Game_Map::TILE_HEIGHT   # (del centro del visor a su borde)
    lx = ((p.x + 0.5 + (dx * (AHEAD + 0.5 + ex)) - ox) * rx).round   # (de la mitad de su casilla: su borde, AHEAD mas alla)
    ly = ((p.y + 0.5 + (dy * (AHEAD + 0.5 + ey)) - oy) * ry).round
    $game_map.display_x = dx > 0 ? [$game_map.display_x, lx].max : [$game_map.display_x, lx].min if dx != 0
    $game_map.display_y = dy > 0 ? [$game_map.display_y, ly].max : [$game_map.display_y, ly].min if dy != 0
  end

  def centered?(x, y)                                                # (x, y) a menos de casilla y media del centro del visor
    cx = ($game_map.display_x.to_f / Game_Map::REAL_RES_X) + (Graphics.width / 2.0 / Game_Map::TILE_WIDTH)
    cy = ($game_map.display_y.to_f / Game_Map::REAL_RES_Y) + (Graphics.height / 2.0 / Game_Map::TILE_HEIGHT)
    (x + 0.5 - cx).abs < 1.5 && (y + 0.5 - cy).abs < 1.5
  end

  # Para escenas: Snake mira con los prismaticos hacia (x, y) hasta llamar a hide_view.
  # speed 0 = corte directo; 1-6 = recorre el mapa hasta alli (como pbScrollMapTo)
  def show_view(x, y, speed = 0)
    hide_view
    @view = build_mask
    pbSEPlay("GUI sel decision")
    pbScrollMapTo(x, y, speed)
  end

  # la camara, ya en la columna x (sin barrido): antes de quitar el codec, para que luego el visor solo suba o baje
  def snap_x(x)
    cy = ($game_map.display_y + ((Graphics.height - Game_Map::TILE_HEIGHT) * Game_Map::Y_SUBPIXELS / 2)) / Game_Map::REAL_RES_Y
    pbScrollMapTo(x, cy, 0)
  end

  # En escenas, con el visor puesto: acerca lo que se ve (x2, poco a poco) o, con false, vuelve a alejarlo (la vista acercada es una foto
  # del momento: para mirar otra cosa, se aleja antes)
  def zoom(on = true, secs = 0.4)
    return if !@view
    if on && !@zoom
      @view[1].visible = false; Graphics.update
      zv = Viewport.new(0, 0, Graphics.width, Graphics.height); zv.z = 5299
      @zoom = Sprite.new(zv); @zoom.bitmap = Graphics.snap_to_bitmap; @view[1].visible = true
      @zoom.ox, @zoom.x, @zoom.oy, @zoom.y = Graphics.width / 2, Graphics.width / 2, Graphics.height / 2, Graphics.height / 2
    end
    return if !@zoom
    a, b = on ? [1.0, 2.0] : [2.0, 1.0]; t0 = System.uptime
    loop do
      k = secs > 0 ? [(System.uptime - t0) / secs, 1.0].min : 1.0
      @zoom.zoom_x = @zoom.zoom_y = a + ((b - a) * k)
      Graphics.update; Input.update
      break if k >= 1
    end
    return if on
    zv = @zoom.viewport; @zoom.bitmap.dispose; @zoom.dispose; zv.dispose; @zoom = nil
  end

  def hide_view(speed = 0)
    return if !@view
    zoom(false, 0)
    pbScrollMapToPlayer(speed) if speed > 0                         # vuelve recorriendo el mapa, aun con el visor
    vp, mask = @view; mask.bitmap.dispose; mask.dispose; vp.dispose; @view = nil
    $game_player.center($game_player.x, $game_player.y)
  end

  # Uso libre desde la mochila: camara con la cruceta. Con target ([x, y], en escenas), no se sale hasta encontrar
  # ese punto (en el centro del visor; solo se avanza hacia donde mira Snake): el visor se queda puesto para la conversacion, hasta hide_view. from: donde
  # empieza a mirar (si no, desde Snake). En escenas se puede mirar un poco por encima del mapa (el cielo)
  # Libre (sin target), siempre hacia donde mira Snake: lo que se ve por el visor empieza dos casillas por delante de el (AHEAD)
  # y no se acerca mas ni mira hacia atras: Snake no se ve a si mismo
  AHEAD = 2
  def facing(p) = { 2 => [0, 1], 4 => [-1, 0], 6 => [1, 0], 8 => [0, -1] }[p.direction]
  def use(target = nil, from: nil)
    w, h = Graphics.width, Graphics.height
    p = $game_player; dx, dy = facing(p)
    $game_player.center(*(from || [p.x, p.y]))
    ahead(p, dx, dy, w, h) if !target
    vp, mask = build_mask
    pbSEPlay("GUI sel decision")
    loop do
      look(p, dx, dy, w, h, !target, target && [dx, dy])
      break if target ? centered?(*target) : (Input.trigger?(Input::BACK) || Input.trigger?(Input::USE))
    end
    return (@view = [vp, mask]; pbSEPlay("GUI sel decision"); pbWait(0.4)) if target
    pbSEPlay("GUI sel cancel")
    mask.bitmap.dispose; mask.dispose; vp.dispose
    $game_player.center($game_player.x, $game_player.y)
  end

  # un fotograma mirando con la cruceta; free: siempre por delante de Snake (si no, en escenas, se puede mirar un poco por encima del
  # mapa: el cielo). Sin salirse del mapa (aunque, mirando hacia un borde cercano, no se llegue a ver tan por delante)
  # only: [dx, dy], solo se avanza hacia alli (en escenas con objetivo, hacia donde mira Snake: ni atras ni a los lados, el autor)
  def look(p, dx, dy, w, h, free, only = nil)
    step = Game_Map::REAL_RES_X / 4
    Graphics.update; Input.update; pbUpdateSceneMap
    go = ->(k, d) { Input.press?(k) && (!only || only == d) }
    $game_map.scroll_up(step)    if go.(Input::UP, [0, -1])
    $game_map.scroll_down(step)  if go.(Input::DOWN, [0, 1])
    $game_map.scroll_left(step)  if go.(Input::LEFT, [-1, 0])
    $game_map.scroll_right(step) if go.(Input::RIGHT, [1, 0])
    ahead(p, dx, dy, w, h) if free
    mx = ($game_map.width - (w.to_f / Game_Map::TILE_WIDTH)) * Game_Map::REAL_RES_X
    my = ($game_map.height - (h.to_f / Game_Map::TILE_HEIGHT)) * Game_Map::REAL_RES_Y
    $game_map.display_x = $game_map.display_x.clamp(0, [mx, 0].max)
    $game_map.display_y = $game_map.display_y.clamp(free ? 0 : -3 * Game_Map::REAL_RES_Y, [my, 0].max)
  end
end

#-------------------------------------------------------------------------------
# Camara (MGS1): el visor de los prismaticos sin la mascara negra, con el encuadre; el boton A hace la foto (sin el visor ni el radar) y
# la guarda en la carpeta Fotos del juego. Donde hay un evento "Fantasma(ESPECIE)" a la vista, en la foto (y solo en ella) sale ese
# Pokemon, medio transparente (su miniatura, como en las visiones), como los fantasmas de las fotos de MGS1
#-------------------------------------------------------------------------------
module MGPhoto
  DIR = "Fotos"
  GHOST = /Fantasma\((\w+)\)/
  INK = Color.new(140, 240, 170)                                     # (el verde del visor de los prismaticos)
  module_function

  def on? = !!@on
  def use
    w, h = Graphics.width, Graphics.height
    p = $game_player; dx, dy = MGBinoculars.facing(p)
    p.center(p.x, p.y); MGBinoculars.ahead(p, dx, dy, w, h)
    @vp = Viewport.new(0, 0, w, h); @vp.z = 5300
    @frame = Sprite.new(@vp); @frame.bitmap = Bitmap.new(w, h); pbSetSmallFont(@frame.bitmap); draw_frame(_INTL("CÁMARA"))
    @flash = Sprite.new(@vp); @flash.bitmap = Bitmap.new(w, h); @flash.bitmap.fill_rect(0, 0, w, h, Color.white); @flash.opacity = 0
    @on = true; seen = p.transparent; p.transparent = true                # (en primera persona, como en MGS1: Snake no sale)
    pbSEPlay("GUI sel decision")
    loop do
      MGBinoculars.look(p, dx, dy, w, h, true)
      draw_frame(_INTL("CÁMARA")) if @saved && System.uptime > @saved
      @flash.opacity -= 24 if @flash.opacity > 0                       # (el fogonazo, apagandose)
      break if Input.trigger?(Input::BACK)
      shoot if Input.trigger?(Input::USE)
    end
    pbSEPlay("GUI sel cancel")
    @on = false; @saved = nil; [@frame, @flash].each { |s| s.bitmap.dispose; s.dispose }; @vp.dispose
    p.transparent = seen; p.center(p.x, p.y)
  end

  def draw_frame(label)                                              # las cuatro esquinas del encuadre y la cruz del centro
    b = @frame.bitmap; b.clear; w, h = b.width, b.height
    c = Color.new(230, 240, 235, 200); x0, y0, x1, y1, l = 56, 40, w - 56, h - 56, 26
    [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]].each do |x, y, sx, sy|
      b.fill_rect(sx > 0 ? x : x - l, sy > 0 ? y : y - 4, l, 4, c); b.fill_rect(sx > 0 ? x : x - 4, sy > 0 ? y : y - l, 4, l, c)
    end
    cx, cy = w / 2, (y0 + y1) / 2
    b.fill_rect(cx - 10, cy - 1, 7, 2, c); b.fill_rect(cx + 4, cy - 1, 7, 2, c); b.fill_rect(cx - 1, cy - 10, 2, 7, c); b.fill_rect(cx - 1, cy + 4, 2, 7, c)
    pbDrawTextPositions(b, [[label, w / 2, h - 30, :center, INK, Color.new(0, 30, 10)]])
  end

  def shoot
    @vp.visible = false; Graphics.update                              # (la foto, sin el visor ni el radar)
    b = Graphics.snap_to_bitmap; ghosts(b)
    Dir.mkdir(DIR) if !File.directory?(DIR)
    base = File.join(DIR, Time.now.strftime("foto_%Y%m%d_%H%M%S")); file = "#{base}.png"; k = 1
    file = "#{base}_#{k += 1}.png" while File.exist?(file)
    b.to_file(file); b.dispose
    @vp.visible = true
    pbSEPlay("Camara de fotos"); @flash.opacity = 230
    draw_frame(_INTL("FOTO GUARDADA")); @saved = System.uptime + 1.2
  end

  def seen?(x, y)                                                     # (no en lo que esta en negro: fuera de la sala o de la cabina del ascensor)
    if MGElevator.inside?
      _, x0, y0 = MGElevator::CABINS[$game_map.map_id]; return x.between?(x0, x0 + 5) && y.between?(y0, y0 + 4)
    end
    MGRoomMask.visible?(x, y)
  end

  def ghosts(b)
    $game_map.events.each_value do |e|
      next if !(m = e.name.match(GHOST)) || !seen?(e.x, e.y)
      bmp = RPG::Cache.character("Followers/#{m[1]}", 0) rescue next
      fw, fh = bmp.width / 4, bmp.height / 4; sx, sy = e.screen_x, e.screen_y
      next if sx + fw / 2 < 0 || sx - fw / 2 > b.width || sy < 0 || sy - fh > b.height
      g = spectre(bmp, fw, fh); b.blt(sx - fw / 2 - 2, sy - fh - 2, g, g.rect); g.dispose
      MGCard.ghost_photos[[$game_map.map_id, e.id]] = true               # (su estrella de la ficha: todos)
    end
  end

  def spectre(bmp, fw, fh)                                           # medio transparente y con un halo palido alrededor (que se vea
    s = Bitmap.new(fw, fh); s.blt(0, 0, bmp, Rect.new(0, 0, fw, fh)) #   tambien sobre lo oscuro)
    glow = Bitmap.new(fw, fh)
    fh.times { |y| fw.times { |x| a = s.get_pixel(x, y).alpha; glow.set_pixel(x, y, Color.new(215, 228, 255, a)) if a > 0 } }
    g = Bitmap.new(fw + 4, fh + 4)
    [[-2, 0], [2, 0], [0, -2], [0, 2], [-1, -1], [1, -1], [-1, 1], [1, 1]].each { |dx, dy| g.blt(2 + dx, 2 + dy, glow, glow.rect, 34) }
    g.blt(2, 2, s, s.rect, 135)
    s.dispose; glow.dispose; g
  end
end

#-------------------------------------------------------------------------------
# Cigarrillos: Snake fuma y sale humo; mientras dura (MGCigarettes.active?) el humo deja ver
# lo invisible (los laseres del Hangar, mas adelante)
#-------------------------------------------------------------------------------
module MGCigarettes
  DURATION = 12.0
  module_function

  def active? = (@until || 0) > System.uptime
  def smoke
    pbSEPlay("GUI sel decision"); @until = System.uptime + DURATION
    pbMessage(_INTL("Snake: <fs=21>Nada como un buen cigarrillo...</fs>"))   # (para si: letra pequena)
  end

  # Volutas de humo saliendo de Snake mientras fuma (MGPuffs)
  def update
    return if !active? || (@next || 0) > System.uptime
    @next = System.uptime + 0.5
    MGPuffs.add($game_player.real_x / Game_Map::X_SUBPIXELS + 24, $game_player.real_y / Game_Map::Y_SUBPIXELS - 8)
  end
end

#-------------------------------------------------------------------------------
# Volutas (humo, vapor): pixel art de bloques que sube, se ensancha y se desvanece. En coordenadas del mapa (en px de pantalla),
# para que sigan su sitio al moverse la camara. drift: px por segundo de lado (el vapor que sale de una maquina hacia un lado)
#-------------------------------------------------------------------------------
#-------------------------------------------------------------------------------
# El articulo de los mensajes de objeto («¡Has obtenido un/una...!», «¡Has encontrado...!»): la traduccion de Essentials pone siempre
# «un». MGArticle.indef(nombre) da un, una, unos o unas segun el genero y el numero del nombre (su primera palabra; tras Poke, Gran...,
# la siguiente); MGArticle.fix(mensaje) lo corrige en el mensaje (desde el pbMessage de objeto_clave.rb)
#-------------------------------------------------------------------------------
module MGArticle
  FEM = %w[llave leche nieve lente miel sal raíz nuez flor piel red cáps. car. def. luz fuente carne torre llama mente suerte voz cruz parte bici moto]
  MASC = %w[mapa día tema sistema programa planeta cometa aroma clima pijama más]
  UN_FEM = %w[agua ala arca ánfora arma hacha área alma águila]                  # (femeninas con a tonica: «un»)
  PREFIX = %w[poké gran súper super ultra hiper]                                # (manda la palabra de despues)
  SINGULAR_S = %w[buscaobjetos cubresuelos]                                    # (acaban en -os y son singulares)
  module_function

  def indef(name)
    w = name.to_s.split.map(&:downcase)
    w.shift while w.length > 1 && PREFIX.include?(w[0])
    first = w[0].to_s
    return "unos" if first == "pp"
    fem = w.include?("ball") || (!MASC.include?(first) && (FEM.include?(first) || first.match?(/(a|as|ción|sión|dad|tud|umbre|ez)\z/)))
    return (fem ? "unas" : "unos") if first.length > 3 && first.end_with?("os", "as") && !SINGULAR_S.include?(first)
    fem && !UN_FEM.include?(first) ? "una" : "un"
  end

  def fix(message)
    return message if !message.is_a?(String)
    message.gsub(/(obtenido|encontrado) (?:un|una|unos|unas) (\\c\[1\])(.+?)(\\c\[0\])/) { "#{$1} #{indef($3)} #{$2}#{$3}#{$4}" }
  end
end

module MGPuffs
  module_function

  def add(x, y, rise: 30, life: 2.0, drift: 0, color: Color.new(200, 205, 215, 170), bmp: nil, zoom: [1.5, 3.5])   # (bmp: otro dibujo; zoom: al salir y al
  #                                                                                                                   irse)
    if !@vp || @vp.disposed?
      @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 4950; @puffs = []; @bmps = {}
    end
    bmp ||= (@bmps[[color.red, color.green, color.blue]] ||= (b = Bitmap.new(12, 10); [[2, 4], [4, 2], [6, 2], [8, 4], [4, 6], [6, 6]].each { |px, py| b.fill_rect(px, py, 2, 2, color) }; b))
    p = Sprite.new(@vp); p.bitmap = bmp; p.ox = bmp.width / 2; p.oy = bmp.height / 2
    @puffs << [p, System.uptime, x, y, rise, life, drift, rand * 6, zoom]
  end

  def update
    return if !@puffs
    @vp.tone.set($game_screen.tone) if !@vp.disposed?                   # (con los fundidos de la pantalla: a negro, tambien ellas)
    now = System.uptime; dx = $game_map.display_x / Game_Map::X_SUBPIXELS; dy = $game_map.display_y / Game_Map::Y_SUBPIXELS
    @puffs.reject! do |p, born, x, y, rise, life, drift, ph, (z0, z1)|
      k = (now - born) / life
      if k >= 1 then p.dispose; next true end
      p.x = x - dx + drift * (now - born) + Math.sin(k * 6 + ph) * 4; p.y = y - dy - rise * k
      p.zoom_x = p.zoom_y = z0 + (z1 - z0) * k; p.opacity = 200 * (1 - k)
      false
    end
  end
end

class Scene_Map
  alias __mg_items_update_spritesets updateSpritesets unless method_defined?(:__mg_items_update_spritesets) || private_method_defined?(:__mg_items_update_spritesets)
  def updateSpritesets(*args)
    __mg_items_update_spritesets(*args)
    MGChaff.update
    MGCigarettes.update
    MGPuffs.update
  end
end

# Pasar andando junto a un guardia dormido lo despierta y va a mirar (gateando, no)
EventHandlers.add(:on_player_step_taken, :mg_wake_sleepers,
  proc {
    next if $game_player.respond_to?(:mg_crouching?) && $game_player.mg_crouching?
    $game_map.events.each_value do |g|
      next if !MGGuard.sleeping?(g) || (g.x - $game_player.x).abs + (g.y - $game_player.y).abs > 1
      MGGuard.wake(g, :hear)
    end
  }
)

#===============================================================================
# Objetos con uso en el mapa: se asignan solos al boton de objeto (Select), como el cambio de objeto de MGS1; si hay
# varios, al pulsarlo se elige cual. No se pueden desasignar (la mochila no ofrece "Deseleccionar"). Con el primero que
# Snake recoge, llama el Coronel y lo explica.
#===============================================================================
module MGReady
  SW_TIP = 114                                                                    # el Coronel ya lo ha explicado
  module_function
  def usable?(item) = ItemHandlers.hasUseInFieldHandler(item)
  def sweep = $bag.pockets.each { |p| p&.each { |it, _| $bag.__mg_sounds_register(it) if it && usable?(it) && !$bag.registered?(it) } }

  # Primer equipo que Snake recoge: llamada del Coronel (la de la primera arma de MGS1, adaptada al boton Select)
  def calling? = @calling                                                          # (focos.rb: los focos siguen parados, como al recogerlo)
  def tip(item)
    return if $game_switches[SW_TIP] || !usable?(item)
    $game_switches[SW_TIP] = true
    @calling = true
    MGCodec.call(:campbell, "140.85")
    [_INTL("Campbell: Bien, ha conseguido un objeto de equipo."),
     _INTL("Campbell: Para usarlo, pulse [el Select]."),
     _INTL("Campbell: Si lleva varios, elija el que quiera con [la cruceta] y confirme con [el A]."),
     _INTL("Campbell: No use el equipo sin necesidad o podrían descubrirle."),
     _INTL("Campbell: Si tiene alguna duda acerca del equipo, debería consultar con nuestra analista militar, Nastasha."),
     _INTL("Campbell: Su frecuencia es 141.52.")].each { |t| pbMessage(t) }
    MGCodec.close
    @calling = false
    $game_switches[MGPause::SW_NASTASHA] = true                                   # (desde ahora sale en el codec)
  end
end

class Object                                                                      # al recoger un objeto (bola o cofre)
  %i[pbItemBall pbReceiveItem].each do |m|
    alias_method :"__mg_ready_#{m}", m unless private_method_defined?(:"__mg_ready_#{m}") || method_defined?(:"__mg_ready_#{m}")
    define_method(m) do |item, quantity = 1|
      ret = send(:"__mg_ready_#{m}", item, quantity)
      if ret
        $PokemonGlobal.mg_last_item = GameData::Item.get(item).id                 # (Nastasha comenta el ultimo objeto recogido: pausa.rb)
        MGReady.tip($PokemonGlobal.mg_last_item)
      end
      ret
    end
    private m
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_last_item, :mg_nastasha_met                                   # ultimo objeto recogido (Nastasha); su primera llamada (pausa.rb)
end

class PokemonBag
  def mg_card_level = 7.downto(1).find { |n| has?(:"KEYCARD#{n}") } || 0
  # una sola tarjeta (MGS1): sin las de nivel inferior (tambien al cargar una partida de antes: gameover.rb)
  def mg_tidy_cards = (1...mg_card_level).each { |k| remove(:"KEYCARD#{k}", quantity(:"KEYCARD#{k}")) if has?(:"KEYCARD#{k}") }

  alias __mg_ready_replace_item replace_item unless method_defined?(:__mg_ready_replace_item) || private_method_defined?(:__mg_ready_replace_item)
  def replace_item(old_item, new_item)                                           # (un objeto que cambia por otro, como la Llave PAL al helarse
    ret = __mg_ready_replace_item(old_item, new_item)                            #   o calentarse: el nuevo, tambien al boton Select)
    __mg_sounds_register(new_item) if ret && MGReady.usable?(new_item) && !registered?(new_item)
    ret
  end

  alias __mg_ready_add add unless method_defined?(:__mg_ready_add) || private_method_defined?(:__mg_ready_add)
  def add(item, qty = 1)
    if (n = GameData::Item.get(item).id.to_s[/\AKEYCARD(\d)\z/, 1]&.to_i)   # (una tarjeta: si ya lleva una de ese nivel o mas, nada; si no,
      return true if mg_card_level >= n                                  #   sustituye a la que llevaba)
      ret = __mg_ready_add(item, 1); mg_tidy_cards
      return ret
    end
    ret = __mg_ready_add(item, qty)
    __mg_sounds_register(item) if ret && MGReady.usable?(item) && !registered?(item)   # sin el sonido de equipar
    ret
  end
  def unregister(_item) = nil
end

class PokemonBag_Scene
  alias __mg_ready_pbShowCommands pbShowCommands unless method_defined?(:__mg_ready_pbShowCommands) || private_method_defined?(:__mg_ready_pbShowCommands)
  def pbShowCommands(helptext, commands, index = 0)
    i = commands.index(_INTL("Deselect"))
    return __mg_ready_pbShowCommands(helptext, commands, index) if !i
    ret = __mg_ready_pbShowCommands(helptext, commands.reject.with_index { |_, k| k == i }, index)
    (ret >= i) ? ret + 1 : ret                                           # los indices de la mochila cuentan con la opcion quitada
  end
end

# Cordon Union (Leyendas: Arceus): usado en un Pokemon que evoluciona por intercambio llevando un objeto, lo hace si lo
# lleva equipado (y el objeto se gasta, como al intercambiarlo). Los que evolucionan por intercambio sin mas usan el metodo
# Item (tools/pbs_gen9_update.py)
GameData::Evolution.register({
  :id                   => :LinkingCordHoldItem,
  :parameter            => :Item,
  :use_item_proc        => proc { |pkmn, parameter, item| next item == :LINKINGCORD && pkmn.item_id == parameter },
  :after_evolution_proc => proc { |pkmn, new_species, parameter, evo_species|
    next false if evo_species != new_species
    pkmn.item = nil
    next true
  }
})

# Repartir Experiencia siempre activo (como en Escarlata/Purpura): los Pokemon del equipo que no combaten reciben la mitad
# de la experiencia (el efecto "Exp. All" de Essentials). Vale tambien para las partidas ya empezadas
class Player
  def has_exp_all = true
end

# Los Pokemon de los entrenadores dan x1,5 de experiencia, como hasta la 6.a generacion (el autor; docs/equilibrio.md): el juego es casi
# todo combates contra soldados, y con la experiencia de la 9.a se llegaba muy por debajo a los ultimos jefes y a la liga VR
module Settings
  remove_const(:MORE_EXP_FROM_TRAINER_POKEMON) if const_defined?(:MORE_EXP_FROM_TRAINER_POKEMON)
  MORE_EXP_FROM_TRAINER_POKEMON = true
end

#===============================================================================
# Los Soldados Genoma sueltan algo al vencerlos (como en MGS1, donde los enemigos sueltan raciones y municion): sin tiendas,
# es el goteo de objetos. Tabla por zona (el mapa donde se le vence): [objeto, peso]; CHANCE, que suelte algo
#===============================================================================
module MGDrops
  CHANCE = 0.7
  EARLY = [[:POTION, 40], [:POKEBALL, 30], [:ANTIDOTE, 12], [:PARALYZEHEAL, 10], [:ICEHEAL, 8]]   # Muelle y Helipuerto
  MID = [[:SUPERPOTION, 35], [:POKEBALL, 15], [:GREATBALL, 12], [:ANTIDOTE, 8], [:PARALYZEHEAL, 8], [:AWAKENING, 6],
         [:BURNHEAL, 4], [:ETHER, 6], [:REVIVE, 4], [:FULLHEAL, 2]]                                # del Hangar en adelante
  TABLES = { 76 => EARLY, 77 => EARLY, 79 => EARLY, 80 => EARLY, 81 => EARLY, 82 => EARLY, 83 => EARLY }
  module_function

  def drop
    return if rand >= CHANCE
    table = TABLES[$game_map.map_id] || MID
    r = rand(table.sum { |_, w| w })
    item = table.find { |_, w| (r -= w) < 0 }[0]
    pbMessage(_INTL("El soldado Genoma llevaba algo encima..."))
    pbReceiveItem(item)
  end
end
