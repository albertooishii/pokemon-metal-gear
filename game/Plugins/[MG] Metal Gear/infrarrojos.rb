#===============================================================================
# Pokemon Metal Gear: los rayos infrarrojos de la puerta de carga (MGS1, cap. 7) y de dos armerias del B2 (MGS1: la del PSG-1, la del
# Telescopio, y la de nivel 2: dos rayos fijos a media altura, que se pasan gateando; si saltan, alarma y entra un guardia desde el pasillo,
# abriendo la puerta: MGBeams.alarm!; vencido, Snake vuelve a la entrada de la sala y, al tercero, los rayos se apagan para siempre; en un
# mapa con varias salas, MAPS lleva una por sala y vale la de Snake). Cada rayo cruza el pasillo de lado a
# lado y, a su ritmo, se apaga o se enciende a una de tres alturas: ALTO (se pasa de pie), MEDIO (hay que gatear) o BAJO
# (no se pasa). Sus postes-emisores, a los dos lados, tienen un piloto por altura: se enciende el de la altura del rayo y,
# medio segundo antes de encenderse o de cambiar de altura, parpadea el de la que viene. El rayo se ve solo con las gafas termicas o con humo;
# el conducto del sensor en el suelo, siempre oscuro, esta en el mapa (tools/blocks/carga_blocks.py). Todo va en la capa del mapa: el rayo tapa a Snake si esta en su fila o
# detras, y Snake lo tapa si esta delante; los postes, sobre los muros. El barredor va ademas por unos railes: avanza por el pasillo hacia la
# entrada y vuelve (si te pilla de pie, a retroceder o a tumbarse).
# Si un rayo detecta a Snake: las compuertas se bloquean y sale gas toxico, que envenena a sus Pokemon (salvo los de tipo
# Veneno y Acero); despues, Snake vuelve a la entrada. Al abrir la compuerta del otro lado, se apagan para siempre (como si
# fuera su interruptor): al volver no hay que esquivarlos otra vez (los postes se quedan, con los pilotos apagados).
# Las filas y los railes salen de tools/blocks/carga_blocks.py (work/blocks/carga_points.json).
#===============================================================================
module MGBeams
  HEIGHTS = { low: 5, mid: 15, high: 27 }   # alto de cada rayo sobre el suelo (px de arte)
  WARN = 0.45                               # segundos de aviso (parpadeo) antes de encenderse
  # cada rayo: filas entre las que se mueve y su programa (se repite): [estado, segundos, de, a] (de/a: 0 = la primera
  # fila, 1 = la ultima; estado :off o una altura)
  # el barredor: apagado (avisa de la altura que viene), aparece, avanza hacia la entrada, se para y vuelve; alterna sus
  # pasadas a media altura (gatear), baja (hay que retroceder: la fila de detras, la 8, esta a salvo) y alta (de pie)
  SWEEP = %i[mid low high].flat_map { |h| [[:off, 1.2], [h, 0.8, 0, 0], [h, 1.0, 0, 1], [h, 0.6, 1, 1], [h, 1.0, 1, 0]] }
  MAPS = { 90 => { x: [2, 9], entry: [5, 16], posts: [27, 165], off: 136,                                          # (off: el que los apaga, la compuerta del Canon)
                   beams: [{ rows: [15, 15], prog: [[:high, 1.6], [:off, 0.9], [:low, 1.4], [:off, 0.9]] },          # las 5 trampas de MGS1
                           { rows: [13, 13], prog: [[:mid, 2.0], [:off, 1.1], [:low, 1.1], [:off, 1.0]] },
                           { rows: [11, 11], prog: [[:low, 1.2], [:off, 1.0], [:high, 1.4], [:off, 0.8]] },
                           { rows: [9, 9], prog: [[:mid, 1.4], [:low, 1.0], [:off, 1.2], [:high, 1.2]] },
                           { rows: [5, 7], prog: SWEEP } ] },
           88 => [{ x: [6, 11], posts: [88, 200], room: [6, 16, 11, 21], guards: [121, 122, 123], guard_sws: [188, 190, 191],   # la del
                    door: 5, door_sw: 123, retry: [8, 19], off: 189,                                                    #   Telescopio (nivel 5; room:
                    beams: [{ rows: [17, 17], prog: [[:mid, 9.0]] }, { rows: [18, 18], prog: [[:mid, 9.0]] }] },       #   solo se ven con Snake dentro)
                  { x: [28, 33], posts: [440, 552], room: [28, 28, 33, 33], guards: [124, 125, 126], guard_sws: [193, 194, 195],   # la de nivel 2
                    door: 20, door_sw: 128, retry: [30, 31], off: 192,                                                  #   (la del detector de minas)
                    beams: [{ rows: [29, 29], prog: [[:mid, 9.0]] }, { rows: [30, 30], prog: [[:mid, 9.0]] }] }] }
  module_function

  def conf                                                              # (con varias salas: la de Snake; en plena alarma, la suya)
    v = $game_map && MAPS[$game_map.map_id] or return nil
    return v if !v.is_a?(Array)
    (@alarm_conf if v.include?(@alarm_conf)) || v.find { |c| in_room?(c[:room]) }
  end
  def in_room?(r) = $game_player.x.between?(r[0], r[2]) && $game_player.y.between?(r[1], r[3])
  def off? = (c = conf) && c[:off] && $game_switches[c[:off]]
  def seen? = MGMines.goggles? || MGCigarettes.active?

  # estado de un rayo ahora: [altura o :off, fila (con decimales), altura que avisa (o nil)]
  def state(b)
    return [:off, b[:rows][0], nil] if off?
    total = b[:prog].sum { |s| s[1] }; c = System.uptime % total
    b[:prog].each_with_index do |(st, secs, from, to), i|
      if c < secs
        r0, r1 = b[:rows]; f = (from || 0) + (((to || from || 0) - (from || 0)) * (c / secs))
        nxt = b[:prog][(i + 1) % b[:prog].length][0]
        return [st, r0 + ((r1 - r0) * f), (nxt != st && nxt != :off && secs - c < WARN) ? nxt : nil]   # (aviso: tambien al cambiar de altura)
      end
      c -= secs
    end
  end

  # le toca: en su fila y encendido; a media altura, salvo gateando; alto, nunca
  def touching?
    c = conf; p = $game_player
    return false if !c || @gas || @alarm || !p.x.between?(*c[:x]) || $game_system.map_interpreter.running? || $game_temp.message_window_showing
    row = p.real_y / Game_Map::REAL_RES_Y.to_f
    c[:beams].any? do |b|
      st, r, = state(b)
      (row - r).abs < 0.5 && (st == :low || (st == :mid && !p.mg_crouching?))
    end
  end

  def trip = conf[:guards] ? alarm! : gas!
  def alarm? = @alarm

  # en la armeria: salta la alarma y entra el siguiente guardia (cada vez otro) desde el pasillo; si la puerta se ha cerrado, la abre
  # con su tarjeta. Mientras esta en pie, los rayos no vuelven a saltar
  def alarms                                                            # (guardias vencidos en cada sala, por su interruptor de apagados)
    h = $PokemonGlobal.mg_beam_alarms
    h = $PokemonGlobal.mg_beam_alarms = (h.is_a?(Integer) ? { 189 => h } : {}) if !h.is_a?(Hash)   # (partidas de cuando solo habia una sala)
    h
  end
  def guard = (c = conf) && c[:guards] && $game_map.events[c[:guards][(alarms[c[:off]] || 0).clamp(0, c[:guards].size - 1)]]
  def alarm!
    c = conf; g = guard or return
    @alarm = true; @alarm_conf = c
    $game_switches[c[:guard_sws][c[:guards].index(g.id)]] = true; $game_map.refresh
    g.turn_up
    if !$game_switches[c[:door_sw]]                                       # (la abre, como Snake: tools/hangar_events.rb OPEN_LEAF)
      pbSEPlay("Door enter")
      pbMoveRoute($game_map.events[c[:door]], [PBMoveRoute::TURN_LEFT, PBMoveRoute::WAIT, 2, PBMoveRoute::TURN_RIGHT, PBMoveRoute::WAIT, 2, PBMoveRoute::TURN_UP])
      $game_switches[c[:door_sw]] = true; $game_map.need_refresh = true
    end
    g.mg_guard_alert
  end

  # vencido el guardia: Snake vuelve a la entrada de la sala (fuera de los rayos) y, al tercero, los rayos se apagan para siempre
  def after_alarm
    c = conf
    return @alarm = @alarm_conf = nil if !c || !c[:guards]               # (se ha ido del mapa)
    g = guard
    return if pbMapInterpreterRunning? || $game_temp.in_battle || !$game_self_switches[[$game_map.map_id, g.id, "A"]]
    @alarm = @alarm_conf = nil
    n = alarms[c[:off]] = (alarms[c[:off]] || 0) + 1
    return $game_switches[c[:off]] = true if n >= c[:guards].size
    pbFadeOutIn do
      x, y = c[:retry]; $game_player.moveto(x, y); $game_player.turn_up; $game_player.center(x, y)
    end
  end

  def gas!
    @gas = true
    pbSEPlay("MGS alert")
    pbMessage(_INTL("¡Los sensores infrarrojos han detectado a Snake! ¡Las compuertas se bloquean!"))
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 5100
    fog = Sprite.new(vp); fog.bitmap = Bitmap.new(Graphics.width, Graphics.height)
    fog.bitmap.fill_rect(fog.bitmap.rect, Color.new(110, 150, 70)); fog.opacity = 0
    t0 = System.uptime
    while (k = (System.uptime - t0) / 1.5) < 1
      fog.opacity = 170 * k; Graphics.update; Input.update; pbUpdateSceneMap
    end
    MGGas.poison!(_INTL("¡La sala se llena de gas tóxico!"))                     # (almacen.rb)
    pbFadeOutIn do
      fog.bitmap.dispose; fog.dispose; vp.dispose
      x, y = conf[:entry]; $game_player.moveto(x, y); $game_player.turn_up; $game_player.center(x, y)
    end
    @gas = false
  end

  # Bitmaps: el poste (acero con luz arriba, sus tres pilotos apagados, base y sombra), el piloto encendido y el rayo. El poste se dibuja con la base en su origen (oy)
  POST_TOP = (HEIGHTS[:high] * 2) + 8
  def bitmaps(width)
    post = Bitmap.new(18, POST_TOP + 6)
    b = POST_TOP
    post.fill_rect(1, b - 1, 16, 4, Color.new(8, 12, 22, 90))
    post.fill_rect(3, 0, 12, b, Color.new(60, 70, 78)); post.fill_rect(3, 0, 12, 3, Color.new(150, 162, 172))
    post.fill_rect(3, 0, 2, b, Color.new(105, 118, 128)); post.fill_rect(13, 0, 2, b, Color.new(40, 47, 53))
    HEIGHTS.each_value { |h| post.fill_rect(6, b - (h * 2) - 3, 6, 6, Color.new(55, 36, 36)) }
    post.fill_rect(1, b - 2, 16, 4, Color.new(70, 80, 88)); post.fill_rect(1, b - 2, 16, 1, Color.new(110, 122, 130))
    led = Bitmap.new(6, 6); led.fill_rect(0, 0, 6, 6, Color.new(255, 95, 75)); led.fill_rect(1, 1, 2, 2, Color.new(255, 200, 180))
    beam = Bitmap.new(width, 6); beam.fill_rect(0, 1, width, 4, Color.new(255, 60, 50, 90)); beam.fill_rect(0, 2, width, 2, Color.new(255, 120, 100, 230))
    [post, led, beam]
  end

  def draw
    c = conf
    return dispose if !c || (c[:room] && !in_room?(c[:room]))
    l, r = c[:posts]
    if !@sprites                                                       # en la capa del mapa (la de los personajes), con su profundidad
      @bmps = bitmaps((r - l) * 2)
      post, led, beam = @bmps
      spr = ->(bmp, oy, z) { Sprite.new(Spriteset_Map.viewport).tap { |s| s.bitmap = bmp; s.oy = oy; s.z = z } }
      @sprites = c[:beams].map do
        { posts: [spr.(post, POST_TOP, 999), spr.(post, POST_TOP, 999)], leds: [spr.(led, 0, 1001), spr.(led, 0, 1001)], warns: [spr.(led, 0, 1001), spr.(led, 0, 1001)],   # (sobre los
          beam: spr.(beam, 0, 0), ends: [spr.(beam, 0, 1000), spr.(beam, 0, 1000)] }                 # muros; el
      end                                                                                                                       # rayo sale del
    end                                                                                                                         # piloto)
    to_x = ->(art) { ((art * 2 * Game_Map::X_SUBPIXELS) - $game_map.display_x) / Game_Map::X_SUBPIXELS }
    c[:beams].zip(@sprites).each do |b, s|
      st, row, warn = state(b)
      base = ((((row + 1) * 16) - 3) * 2 * Game_Map::Y_SUBPIXELS - $game_map.display_y) / Game_Map::Y_SUBPIXELS   # el suelo de su fila
      lit = HEIGHTS[st]                                                # el piloto de su altura, fijo; el de la que viene, parpadeando
      blink = warn && (System.uptime * 12).to_i.even? ? HEIGHTS[warn] : nil
      s[:posts].zip([l, r]).each { |p, px| p.x = to_x.(px) - 9; p.y = base.round + 2 }
      [[s[:leds], lit], [s[:warns], blink]].each do |sprs, h|
        sprs.zip([l, r]).each { |p, px| p.visible = !h.nil?; p.x = to_x.(px) - 3; p.y = (base - (h || 0) * 2).round - 1 }
      end
      # el rayo, del piloto de un poste al del otro (a la altura de sus ventanillas): el tramo del pasillo, con la profundidad
      # de su fila (por delante de Snake si esta en su fila o detras: z de un personaje alto, fila*32 + 63; por detras si esta
      # en la de delante, fila*32 + 95); los dos trocitos de encima de los muros, sobre ellos (si no, los tapan)
      x0, x1 = c[:x][0] * 16, (c[:x][1] + 1) * 16                     # bordes del pasillo (px de arte)
      y = (base - (HEIGHTS[st] || 0) * 2).round - 1
      [[s[:beam], x0, x1], [s[:ends][0], l, x0], [s[:ends][1], x1, r]].each do |sp, from, to|   # (del mismo dibujo, que va de l a r)
        sp.visible = st != :off && seen?; sp.x = to_x.(from); sp.y = y; sp.src_rect.set((from - l) * 2, 0, (to - from) * 2, 6)
      end
      s[:beam].z = (((row * Game_Map::REAL_RES_Y) - $game_map.display_y) / Game_Map::Y_SUBPIXELS).round + 72
    end
  end

  def dispose
    return if !@sprites
    @sprites.each { |s| s.values.flatten.each(&:dispose) }; @bmps.each(&:dispose)
    @sprites = @bmps = nil
  end
end

class Scene_Map
  alias __mg_beams_update_spritesets updateSpritesets unless method_defined?(:__mg_beams_update_spritesets) || private_method_defined?(:__mg_beams_update_spritesets)
  def updateSpritesets(*args)
    __mg_beams_update_spritesets(*args)
    MGBeams.draw
  end

  alias __mg_beams_update update unless method_defined?(:__mg_beams_update) || private_method_defined?(:__mg_beams_update)
  def update(*args)
    __mg_beams_update(*args)
    MGBeams.trip if MGBeams.touching?
    MGBeams.after_alarm if MGBeams.alarm?
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_beam_alarms                                          # guardias vencidos tras saltar los rayos de cada armeria
end
