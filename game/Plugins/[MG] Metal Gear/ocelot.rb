#===============================================================================
# Pokemon Metal Gear: la pelea con Ocelot antes del combate (MGS1, la sala de Baker). Ocelot corre pegado a las paredes
# de la sala, mas rapido que Snake, y da media vuelta si le ve delante (y a veces en las esquinas, para despistar); si le ve (delante, cerca), le
# lanza un Dia de Pago (sus seis balas: luego se para a recargar). Snake pega una carga de C4 en una pared (boton A) y
# la detona (boton A otra vez): si Ocelot esta al lado, sus Pokemon pierden 1/6 de vida (hasta la mitad) y se queda aturdido. Parado
# (recargando o aturdido) basta con llegar a su lado: empieza el combate. Si Snake pisa un cable del suelo, salta una
# carga y le hace dano. Lo que pierde Snake nunca baja a sus Pokemon de la mitad.
# La escena es el evento "Ocelot y Baker" (tools/b2_events.rb): MGOcelot.start al acabar la presentacion; al terminar,
# su interruptor B (pagina del combate).
#===============================================================================
module MGOcelot
  MAP, SCENE_EV, OCELOT_EV = 89, 57, 55
  SPEED = 4.2                     # (Snake anda a 3; 4 = el doble, 5 = un 25 % mas que 4)
  SHOTS = 6                       # balas del revolver
  SHOT_RANGE = 4                  # casillas en linea recta, y solo hacia donde mira
  HIT = 1.0 / 6                   # lo que quita cada golpe (C4, cable)
  SHOT_HIT = 1.0 / 12             # lo que quita un Dia de Pago
  MAX_FOE_HITS = 3                # (3/6: la mitad)
  HIT_LINES = [_INTL("Ocelot: ¡Ugh! ¿C4? Buen truco..."),         # lo que dice con cada golpe (el ultimo: ya no se puede mas)
               _INTL("Ocelot: ¡Grrr! No volverá a pillarme así."),
               _INTL("Ocelot: ¡Basta! Se acabaron los juegos... ¡Desenfunde!")]
  RELOAD_TIME, STUN_TIME = 2.5, 2.5
  TURN_CHANCE, TURN_GAP = 0.35, 4.0  # media vuelta por sorpresa: solo en las esquinas (probabilidad) y segundos minimos entre dos
  TURN_PAUSE = 0.5                   # (antes se para un momento mirando atras: se ve venir)
  module_function

  class << self; attr_reader :foe_hits; end
  def caught? = @foe_hits.to_i < MAX_FOE_HITS                          # (el combate empieza por tocarle, no por el C4)

  def active? = @on && $game_map&.map_id == MAP
  def ocelot = $game_map.events[OCELOT_EV]
  def now = System.uptime

  # trip: casillas con cable en el suelo; room: [x0, y0, x1, y1] de la sala (Ocelot corre por su borde)
  def start(trip, room)
    pbBGMPlay("Duel")                                                     # (la de MGS1, como contra el tanque de Raven)
    @trip = trip; @on_trip = nil
    rx0, ry0, rx1, ry1 = room
    @loop = (rx0..rx1).map { |x| [x, ry0] } + ((ry0 + 1)..ry1).map { |y| [rx1, y] } +
            (rx0..(rx1 - 1)).to_a.reverse.map { |x| [x, ry1] } + ((ry0 + 1)..(ry1 - 1)).to_a.reverse.map { |y| [rx0, y] }
    @on = true; @busy = false; @foe_hits = 0
    @shots = SHOTS; @stop_until = 0; @next_turn = now + TURN_GAP; @stop_kind = nil; @next_shot = now + 2; @dir = 1; @i = nil
    @charges = []
    o = ocelot; o.through = true; o.move_speed = SPEED
  end

  def stop
    @on = false
    @charges&.each { |c| c[:spr].dispose }; @charges = []
  end

  def finish
    stop
    $game_self_switches[[MAP, SCENE_EV, "B"]] = true
    $game_map.need_refresh = true
  end

  # el Ninja corta los cables: fuera los del aire (la capa 1 del mapa: solo hay cables) y los del suelo (cells: [x, y, id de
  # la casilla sin cable, -1 si queda vacia], tools/blocks/b2_blocks.py). Tambien al volver al mapa (evento "Cables cortados")
  def clear_cables(cells) = (MGTiles.swap(cells); @trip = [])          # (cells: sin cables ni cargas tendidas, tools/b2_events.rb)

  # tras el combate: cada uno en su sitio para el final de la escena (donde estaban al presentarse), en negro
  def stage(ox, oy, px, py)
    o = ocelot
    placed = o.character_name == "ocelot" && [o.x, o.y, $game_player.x, $game_player.y] == [ox, oy, px, py]
    MGFade.fade_out if !placed                                         # (con un fundido a negro en medio: fundido.rb vuelve solo)
    o.instance_variable_set(:@character_name, "ocelot"); o.moveto(ox, oy); o.turn_left; o.through = false
    $game_player.moveto(px, py); $game_player.turn_right; $game_player.center(px, py)
  end

  def stopped? = now < @stop_until && %i[reload stun].include?(@stop_kind)
  def wall?(x, y) = !$game_map.valid?(x, y) || !$game_map.passable?(x, y, 2)
  def near?(a, b, r = 1) = (a[0] - b[0]).abs <= r && (a[1] - b[1]).abs <= r
  def player_xy = [$game_player.x, $game_player.y]

  def update
    (@bars ||= MGBars.new).boss(active?, "OCELOT", 1 - (@foe_hits.to_i / (MAX_FOE_HITS * 2.0)))   # (la vida: barras.rb; el minijuego le deja a
    return if @busy                                                  #   la mitad) (las animaciones vuelven a llamar aqui: fuera del begin)
    @busy = true
    begin
      tick
    ensure
      @busy = false
    end
  end

  def tick
    if @on && $game_map.map_id != MAP                                # (se ha ido del mapa: la escena vuelve a empezar)
      stop; $game_self_switches[[MAP, SCENE_EV, "A"]] = false
    end
    if !@on && $game_map&.map_id == MAP && $game_self_switches[[MAP, SCENE_EV, "A"]] && !$game_self_switches[[MAP, SCENE_EV, "B"]] &&
       !$game_self_switches[[MAP, SCENE_EV, "C"]]                     # (partida cargada a medias: se rearma la escena)
      $game_self_switches[[MAP, SCENE_EV, "A"]] = false; $game_map.need_refresh = true
    end
    return if !active? || pbMapInterpreterRunning?
    draw_charges
    if !$game_player.moving?                                         # el cable: salta una carga (una vez por pisada)
      on = @trip.include?(player_xy) ? player_xy : nil
      if on && on != @on_trip
        MGMoveAnim.play(:EXPLOSION, OCELOT_EV, *on)
        $game_screen.start_shake(7, 14, 12); pbMGHurtParty(HIT)
      end
      @on_trip = on
    end
    o = ocelot
    if stopped?
      catch_try(o)
    elsif !o.moving? && now >= @stop_until
      @stop_kind = nil
      shoot(o) || run(o)
    end
  end

  # tocarle mientras esta parado: basta con llegar a su lado
  def catch_try(o)
    finish if (o.x - $game_player.x).abs + (o.y - $game_player.y).abs <= 1
  end

  def shoot(o)
    return false if @shots <= 0 || now < @next_shot || !in_sight?(o)
    o.turn_toward_player
    @next_shot = now + 99                                             # (mientras dura el tiro, ninguno mas)
    MGMoveAnim.play(:PAYDAY, OCELOT_EV, $game_player.x, $game_player.y, fps: 12, path: true)
    pbMGHurtParty(SHOT_HIT)
    @shots -= 1; @next_shot = now + 1.6
    if @shots == 0                                                    # sin balas: recarga (se le puede tocar)
      pbSEPlay("MGS item equip"); @shots = SHOTS
      @stop_until = now + RELOAD_TIME; @stop_kind = :reload
    else
      @stop_until = now + 0.4; @stop_kind = :aim
    end
    true
  end

  # le ve si esta delante de el (hacia donde mira), a SHOT_RANGE casillas o menos, en su fila/columna o en la de al lado
  # (un cono estrecho), sin muro ni torre en medio
  def in_sight?(o)
    fx, fy = { 2 => [0, 1], 8 => [0, -1], 6 => [1, 0], 4 => [-1, 0] }[o.direction]
    dx, dy = $game_player.x - o.x, $game_player.y - o.y
    f = (dx * fx) + (dy * fy); side = (dx * fy.abs) + (dy * fx.abs)       # (adelante, y a un lado)
    return false if f < 1 || f > SHOT_RANGE || side.abs > 1
    (1...f).none? { |k| wall?(o.x + (fx * k) + (side * fy.abs), o.y + (fy * k) + (side * fx.abs)) }   # (por la fila/columna de Snake)
  end

  # su vuelta por el borde de la sala; si Snake esta delante (4 casillas), media vuelta
  def run(o)
    if @i.nil? || @loop[@i] != [o.x, o.y]
      @i = @loop.index([o.x, o.y])
      return step_to(o, @loop.min_by { |x, y| (x - o.x).abs + (y - o.y).abs }) if @i.nil?   # (aun no esta en su vuelta)
    end
    n = @loop.length
    if (1..4).any? { |k| @loop[(@i + (@dir * k)) % n] == player_xy }        # Snake delante: media vuelta
      @dir = -@dir; @next_turn = now + TURN_GAP
    elsif corner?(@i) && now >= @next_turn && rand < TURN_CHANCE           # en una esquina, a veces, para despistar: se
      @dir = -@dir; @next_turn = now + TURN_GAP                             #   para mirando atras y vuelve por donde vino
      step_dir = @loop[(@i + @dir) % n]; face(o, step_dir)
      @stop_until = now + TURN_PAUSE; @stop_kind = :aim
      return
    end
    @i = (@i + @dir) % n
    step_to(o, @loop[@i])
  end

  def corner?(i)
    n = @loop.length; (ax, ay), (bx, by) = @loop[(i - 1) % n], @loop[(i + 1) % n]
    ax != bx && ay != by
  end

  def face(o, (tx, ty))
    if tx > o.x then o.turn_right elsif tx < o.x then o.turn_left elsif ty > o.y then o.turn_down else o.turn_up end
  end

  def step_to(o, (tx, ty))
    if tx > o.x then o.move_right
    elsif tx < o.x then o.move_left
    elsif ty > o.y then o.move_down
    elsif ty < o.y then o.move_up
    end
  end

  # C4: con el boton A, pegar una carga en la pared de delante; con otra ya puesta, detonarla
  def use
    return false if !active? || @busy || $game_player.moving?
    p = $game_player
    return (detonate; true) if !@charges.empty?
    fx = p.x + (p.direction == 6 ? 1 : p.direction == 4 ? -1 : 0)
    fy = p.y + (p.direction == 2 ? 1 : p.direction == 8 ? -1 : 0)
    return false if !wall?(fx, fy) || $game_map.events.values.any? { |e| e.x == fx && e.y == fy && e.character_name != "" }
    pbSEPlay("MGS item equip")
    spr = Sprite.new(Spriteset_Map.viewport);   # (con el mapa: quien esta delante la tapa)
    spr.bitmap = RPG::Cache.picture("c4_charge"); spr.src_rect.set(0, 0, 32, 32)
    pri = (0..2).map { |l| $game_map.priorities[$game_map.data[fx, fy, l]] || 0 }.max   # (encima de su muro, aunque sea una tapa con prioridad)
    @charges << { x: fx, y: fy, at: [p.x, p.y], spr: spr, pri: pri }
    draw_charges
    true
  end

  def detonate
    return if @charges.empty? || @busy
    @busy = true
    begin
      blast_all
    ensure
      @busy = false
    end
  end

  def blast_all
    charges = @charges; @charges = []
    charges.each do |c|
      c[:spr].dispose
      MGMoveAnim.play(:EXPLOSION, OCELOT_EV, c[:x], c[:y])
      $game_screen.start_shake(7, 14, 12)
      o = ocelot
      if near?([o.x, o.y], c[:at])
        @foe_hits = [@foe_hits + 1, MAX_FOE_HITS].min
        @stop_until = now + STUN_TIME; @stop_kind = :stun
        o.jump(0, 0); pbSEPlay("Battle damage super")
        o.turn_toward_player
        pbMessage(HIT_LINES[@foe_hits - 1])
        return finish if @foe_hits == MAX_FOE_HITS                        # (se rinde a correr: el combate)
      end
      pbMGHurtParty(HIT) if near?(player_xy, c[:at])
    end
  end

  def draw_charges
    blink = (now * 2).to_i.even? ? 0 : 32
    @charges.each do |c|
      sx, sy = MGMoveAnim.tile_screen(c[:x], c[:y])
      c[:spr].x = sx - 16; c[:spr].y = sy - 32; c[:spr].src_rect.x = blink
      c[:spr].z = c[:pri] == 0 ? sy : sy + (c[:pri] * 32) + 33   # (encima de su muro: una fila por encima de sus casillas con prioridad)
    end
  end
end

class Scene_Map
  alias __mg_ocelot_update_spritesets updateSpritesets unless method_defined?(:__mg_ocelot_update_spritesets) || private_method_defined?(:__mg_ocelot_update_spritesets)
  def updateSpritesets(*args)
    __mg_ocelot_update_spritesets(*args)
    MGOcelot.update
  end
end

class Game_Player
  alias __mg_ocelot_update update unless method_defined?(:__mg_ocelot_update) || private_method_defined?(:__mg_ocelot_update)
  def update
    MGOcelot.use if Input.trigger?(Input::USE) && MGOcelot.active? && !pbMapInterpreterRunning?
    __mg_ocelot_update
  end
end

# lo que les ha quitado el C4 a sus Pokemon
EventHandlers.add(:on_trainer_load, :mg_ocelot_c4,
  proc { |tr|
    next if !tr || tr.trainer_type != :OCELOT || MGOcelot.foe_hits.to_i <= 0
    tr.party.each { |pk| pk.hp = pk.totalhp - (pk.totalhp * MGOcelot.foe_hits / 6) }
  }
)
