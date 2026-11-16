#===============================================================================
# Pokemon Metal Gear: los dos montacargas (MGS1, tras el alto horno; tools/montacargas_events.rb, mapas 117-120). Cada ascensor tiene su
# plataforma en dos pisos (STOPS; el 1, del piso 1 al 2; el 2, del 2 al 3) y van en los dos sentidos (con la llave PAL se vuelve a subir).
#   - Su barandilla de delante y la de detras suben y bajan: baldosas de la capa de objetos (Data/mg_cargo.rxdata, tools/montacargas.rb).
#     Parada, esta bajada la del lado por donde se sube o se baja (arriba, la de delante; abajo, la de detras).
#   - El panel ("Activar"; depart): Snake va andando al centro de la plataforma (el autor), sube la barandilla, arranca (el motor suena una
#     vez) y, a negro, pasa a la bajada (el mapa 118: la misma plataforma en medio del pozo), donde la pared del pozo (Pictures/
#     montacargas_pozo, por debajo de las baldosas: su suelo alli es un autotile vacio; tambien alrededor de la plataforma) pasa hacia
#     arriba al bajar y hacia abajo al subir, con el temblor. El viaje dura TIME (sin contar escenas ni combates: la emboscada y la llamada
#     de Miller van en eventos de la bajada) y, a negro, llega al otro piso, donde baja la barandilla.
#   - En la bajada del ascensor 2, los cuervos (MGS1), tras la llamada de Miller: llegan volando desde arriba (crows), graznando, y se quedan
#     en la plataforma como salvajes que se ven (VOE: si tocan a Snake, combate, y se pueden atrapar); de vez en cuando se oyen otros por el
#     fondo (caws); sus especies, las del mapa 118 (encounters).
#   - La primera vez en el piso 1 el ascensor 1 no esta (MGS1: "No ha llegado aun... tendras que esperar"): el pozo, vacio (no se puede
#     pisar), y al rato (summon, tras la llamada de Otacon) sube desde el fondo (Pictures/montacargas_plataforma, acercandose).
#   - Si se cae en la bajada (GAME OVER), se vuelve al piso de donde salio, delante del panel.
#===============================================================================
module MGCargo
  P1, RIDE, P2, P3 = 117, 118, 119, 120
  STOPS = { P1 => { 1 => [5, 5] }, P2 => { 1 => [2, 9], 2 => [26, 5] }, P3 => { 2 => [4, 11] } }   # la esquina de cada plataforma en cada piso
  LINKS = { 1 => [P1, P2], 2 => [P2, P3] }                                     # cada ascensor: su piso de arriba y el de abajo
  RIDE_AT = [2, 5]                                                             # (la plataforma en la bajada)
  SIZE = [15, 10]
  SPEED = 150.0                                                                # lo que pasa la pared (px de pantalla por segundo)
  TIME = { 1 => 6.0, 2 => 36.0 }                                               # lo que dura cada viaje (s; el 2, con los cuervos: MGS1)
  SW_HERE = 235                                                                # el ascensor 1 ya ha subido al piso 1 (la primera vez no esta)
  SW_MILLER = 234                                                              # la llamada de Miller de la bajada del ascensor 2, hecha: hasta
  #                                                                              entonces no llegan los cuervos (el autor)
  WAIT, RISE = 8.0, 4.0                                                        # entonces: lo que tarda en llegar y lo que tarda en subir (s)
  LOWER = 0.6                                                                  # al llegar, lo que tarda en bajar la barandilla
  CENTER = [7, 5]                                                              # (el centro de la plataforma, desde su esquina: ahi va Snake)
  FADE = 0.35                                                                  # (lo que tarda en fundirse a negro al ir a la bajada y al llegar)
  CROWS, CROW_EVERY, CROW_FLY = 3, 4.5, 1.4                                    # cuervos: cuantos a la vez, cada cuanto llega uno y lo que tarda volando
  CAWS = [3.0, 7.0, 1..3, 30..50]                                              # y sus graznidos por el fondo (el autor): cada cuanto (de un tiempo a
  #                                                                              otro), cuantos seguidos y lo fuerte (el que llega, con su volumen)
  module_function

  def data = (@data ||= (File.exist?("Data/mg_cargo.rxdata") ? load_data("Data/mg_cargo.rxdata") : {}))
  def state = $PokemonGlobal&.mg_cargo                                         # en un viaje: [ascensor, :down/:up, dx, dy (Snake en la plataforma),
  def lift = state&.first                                                      #   tiempo, [mapa, x, y, dir] del panel]
  def down? = !!state && state[1] == :down
  def elapsed = state ? state[4] : 0
  def origin = state&.[](5)
  def clear = ($PokemonGlobal.mg_cargo = nil)
  def cancel = clear
  def rails(lift, s, map = $game_map) = (c = data.dig(map.map_id, "l#{lift}_#{s}")) && MGTiles.swap(c, map)
  def here? = $game_switches[SW_HERE]
  def absent?(x, y)                                                            # (el pozo vacio del piso 1, antes de que llegue)
    return false if $game_map.map_id != P1 || here?
    px, py = STOPS[P1][1]
    x.between?(px, px + SIZE[0] - 1) && y.between?(py, py + SIZE[1] - 1)
  end

  # el panel: sube su barandilla y arranca, Snake va al centro de la plataforma y (now) pasa a la bajada
  def depart(lift, now: true)
    here = $game_map.map_id; px, py = STOPS[here][lift]; p = $game_player
    $PokemonGlobal.mg_cargo = [lift, here == LINKS[lift][0] ? :down : :up, *CENTER, 0.0, [here, p.x, p.y, p.direction]]
    pbSEPlay("Door enter"); rails(lift, :up); pbWait(0.3)
    pbSEPlay("Elevator moving"); $game_screen.start_shake(1, 25, 400)        # (arranca; y Snake, mientras, al centro: el autor)
    walk_to(px + CENTER[0], py + CENTER[1])
    go if now
  end

  def walk_to(tx, ty)                                                          # (en la plataforma no hay nada en medio: arriba o abajo y
    p = $game_player                                                           #   luego a un lado; y de cara)
    codes = ([ty > p.y ? 1 : 4] * (ty - p.y).abs) + ([tx > p.x ? 3 : 2] * (tx - p.x).abs) + [16]
    route = RPG::MoveRoute.new; route.repeat = false; route.skippable = false
    route.list = codes.map { |c| RPG::MoveCommand.new(c) } + [RPG::MoveCommand.new(0)]
    p.force_move_route(route)
    while p.move_route_forcing
      Graphics.update; Input.update; pbUpdateSceneMap
    end
  end

  def go                                                                       # a la bajada (a negro), con Snake en el mismo sitio de la plataforma
    s = state or return
    $game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 8); pbWait(FADE)
    $game_screen.start_shake(1, 25, 1)                                       # (deja de temblar)
    transfer(RIDE, RIDE_AT[0] + s[2], RIDE_AT[1] + s[3]); @fade_at = System.uptime + 0.3
  end

  def arrive                                                                   # al otro piso (a negro: el autor; alli, la barandilla baja: setup)
    @leaving = System.uptime
    pbSEStop; pbSEPlay("Elevator end")
    $game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 8)
  end

  def land                                                                     # (en el mismo sitio de la plataforma en que este Snake: si se
    lift, dir = state                                                          #   ha movido en la bajada, no se le recoloca: el autor)
    dx, dy = $game_player.x - RIDE_AT[0], $game_player.y - RIDE_AT[1]
    dest = LINKS[lift][dir == :down ? 1 : 0]; px, py = STOPS[dest][lift]
    clear; $PokemonGlobal.mg_cargo_arrival = [dest, lift]
    transfer(dest, px + dx, py + dy); @fade_at = System.uptime + 0.3
  end

  def transfer(map, x, y)
    $game_temp.player_new_map_id = map; $game_temp.player_new_x = x; $game_temp.player_new_y = y
    $game_temp.player_new_direction = $game_player.direction; $game_temp.player_transferring = true
  end

  # al montar un piso al que llega: la barandilla, subida (luego baja)
  def setup(map)
    a = $PokemonGlobal&.mg_cargo_arrival
    return if !a || a[0] != map.map_id
    $PokemonGlobal.mg_cargo_arrival = nil
    rails(a[1], :up, map); @lower = [a[1], System.uptime + LOWER]
  end

  def summon = (@summon_t = System.uptime)                                     # (tras la llamada de Otacon: al rato, sube)

  def update
    return dispose if !$scene.is_a?(Scene_Map) || !$game_map
    now = System.uptime; dt = [now - (@last || now), 0.1].min; @last = now
    if @leaving && now - @leaving >= FADE then @leaving = nil; land end
    if @fade_at && now >= @fade_at && !$game_temp.player_transferring
      $game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 12); @fade_at = nil
    end
    if @lower && now >= @lower[1] && !$game_temp.player_transferring
      rails(@lower[0], :dn); pbSEPlay("Door exit"); @lower = nil
    end
    $game_map.map_id == RIDE ? ride(now, dt) : (dispose_ride; first_arrival(now))
  end

  def ride(now, dt)
    s = state
    vp = Spriteset_Map.viewport
    @plane ||= Plane.new(vp).tap { |pl| pl.bitmap = RPG::Cache.picture("montacargas_pozo"); pl.z = -1 }
    @scroll = (@scroll || 0) + (s ? (s[1] == :down ? 1 : -1) * SPEED * dt : 0)
    @plane.ox = $game_map.display_x / Game_Map::X_SUBPIXELS
    @plane.oy = ($game_map.display_y / Game_Map::Y_SUBPIXELS + @scroll).round % @plane.bitmap.height
    return if !s || @leaving
    if (k = (now * 2).to_i) != @shook then @shook = k; $game_screen.start_shake(1, 25, 2) end   # (el temblor del motor)
    free = !pbMapInterpreterRunning? && !$game_temp.in_battle && !$game_temp.player_transferring && !$game_temp.message_window_showing
    s[4] += dt if free
    crows(now, s) if s[0] == 2 && free && $game_switches[SW_MILLER]
    arrive if free && s[4] >= TIME[s[0]]
  end

  # los cuervos de la bajada del ascensor 2: cada rato llega uno volando desde arriba (por el pozo) a un sitio libre de la plataforma, lejos
  # de Snake, y alli se queda como un salvaje mas (VOE: se mueve por la plataforma y, si toca a Snake, combate)
  def crows(now, s)
    @crow_t ||= now - CROW_EVERY + 1.5
    @flights ||= []
    landed = $game_map.events.values.count { |e| e.is_a?(Game_PokeEvent) }
    if now - @crow_t >= CROW_EVERY && landed < CROWS && s[4] < TIME[2] - 4 && (spot = crow_spot)
      @crow_t = now
      sp, lv = $PokemonEncounters.choose_wild_pokemon(:Cave)
      if sp
        $game_temp.encounter_type = :Cave                                      # (el combate de VOE lo necesita: su tipo de encuentro)
        $game_map.spawnPokeEvent(*spot, Pokemon.new(sp, lv)); ev = $game_map.events[$game_map.events.keys.max]
        $game_temp.encounter_type = nil
        rx, ry = Game_Map::REAL_RES_X, Game_Map::REAL_RES_Y
        sx, sy = ev.real_x + (rand(-3..3) * rx), ev.real_y - (8 * ry)
        ev.mg_fly = true; ev.instance_variable_set(:@real_x, sx); ev.instance_variable_set(:@real_y, sy)
        $scene.spritesets[$game_map.map_id]&.character_sprites&.find { |c| c.character == ev }&.update   # (ya arriba en este mismo
        @flights << [ev, sx, sy, ev.x * rx, ev.y * ry, now]                                                #   fotograma: si no, se veia un instante posado)
        Pokemon.play_cry(sp, 0, 80)                                            # (grazna al llegar: el autor)
      end
    end
    caws(now)
    @flights.reject! do |ev, sx, sy, tx, ty, t0|
      k = [(now - t0) / CROW_FLY, 1].min; e = 1 - ((1 - k)**2)                   # (baja frenando hasta posarse)
      ev.instance_variable_set(:@real_x, sx + ((tx - sx) * e)); ev.instance_variable_set(:@real_y, sy + ((ty - sy) * e))
      ev.instance_variable_set(:@direction, (tx - sx).abs > (ty - sy).abs * 0.6 ? (tx > sx ? 6 : 4) : 2)
      next false if k < 1
      ev.mg_fly = false; ev.instance_variable_set(:@direction, 2); true
    end
  end

  def caws(now)                                                                # los que se oyen por el fondo del pozo, de vez en cuando: unos
    @caw_t ||= now + rand(CAWS[0]..CAWS[1])                                    #   cuantos seguidos, flojos y cada uno con su tono
    if now >= @caw_t
      @caw_t = now + rand(CAWS[0]..CAWS[1])
      @caw_q = (@caw_q || []) + Array.new(rand(CAWS[2])) { |i| [now + (i * rand(0.25..0.6)), $PokemonEncounters.choose_wild_pokemon(:Cave)&.first] }
    end
    (@caw_q || []).reject! { |t, sp| now >= t && (sp && Pokemon.play_cry(sp, 0, rand(CAWS[3]), rand(88..112)); true) }
  end

  def crow_spot                                                                # (un sitio libre de la plataforma, a 3 casillas de Snake o mas)
    rx, ry = RIDE_AT; p = $game_player
    10.times do
      x, y = rx + rand(SIZE[0]), ry + rand(SIZE[1])
      next if (x - p.x).abs + (y - p.y).abs < 3 || !$game_map.passable?(x, y, 0) || $game_map.events.values.any? { |e| e.x == x && e.y == y }
      return [x, y]
    end
    nil
  end

  def first_arrival(now)                                                       # la primera vez en el piso 1: el pozo vacio y, al rato, sube
    return dispose_rise if $game_map.map_id != P1 || here?
    vp = Spriteset_Map.viewport
    px, py = STOPS[P1][1]; bx, by = (px - 1) * 32, (py - 1) * 32                # (las imagenes: el pozo de su fila de arriba a la de abajo)
    ox, oy = $game_map.display_x / Game_Map::X_SUBPIXELS, $game_map.display_y / Game_Map::Y_SUBPIXELS
    if !@cover                                                                 # (lo suyo con prioridad, como lo alto del pupitre, se veria por
      orig = (@orig ||= load_data(format("Data/Map%03d.rxdata", P1)).data)     #   encima del pozo vacio: fuera hasta que llegue; las casillas,
      @hidden = (px...(px + SIZE[0])).flat_map { |x| ((py - 1)...(py + SIZE[1])).map { |y| [x, y] } }   #   del mapa tal cual: al rehacer
                  .select { |x, y| (id = orig[x, y, 2]) > 0 && $game_map.priorities[id] > 0 }   #   los sprites, ya estaban vacias)
      MGTiles.swap(@hidden.map { |x, y| [x, y, nil, nil, -1] })
      @cover = Sprite.new(vp).tap { |sp| sp.bitmap = RPG::Cache.picture("montacargas_vacio"); sp.z = 1 }
    end
    @cover.x, @cover.y = bx - ox, by - oy
    @summon_t ||= now if $game_self_switches[[P1, 10, "A"]]                    # (si se fue antes de que llegase: al volver, otra vez la espera)
    return if !@summon_t
    if !@rise && now - @summon_t >= WAIT && !pbMapInterpreterRunning?
      @rise = now; pbSEPlay("Elevator moving")
      @plat = Sprite.new(vp).tap { |sp| sp.bitmap = RPG::Cache.picture("montacargas_plataforma"); sp.z = 2; sp.ox = sp.bitmap.width / 2; sp.oy = sp.bitmap.height / 2 }
    end
    return if !@rise
    k = [(now - @rise) / RISE, 1].min; e = 1 - ((1 - k)**2)                    # (sube despacio al final)
    @plat.x, @plat.y = bx - ox + (@plat.bitmap.width / 2), by - oy + (@plat.bitmap.height / 2)
    @plat.zoom_x = @plat.zoom_y = 0.72 + (0.28 * e); @plat.opacity = 255 * [k * 2.5, 1].min
    t = -170 * (1 - e); @plat.tone = Tone.new(t, t, t * 0.9, 0)
    return if k < 1
    MGTiles.restore(@hidden); rails(1, :up); $game_switches[SW_HERE] = true; $game_map.need_refresh = true
    pbSEStop; pbSEPlay("Elevator end"); @lower = [1, now + LOWER]
    dispose_rise
  end

  def dispose_ride = (@plane&.dispose; @plane = nil; @scroll = 0; @crow_t = nil; @flights = nil; @caw_t = nil; @caw_q = nil)
  def dispose_rise = (@cover&.dispose; @plat&.dispose; @cover = @plat = nil; @rise = nil; @summon_t = nil)
  def dispose = (dispose_ride; dispose_rise)
end

class PokemonGlobalMetadata
  attr_accessor :mg_cargo, :mg_cargo_arrival
end

class Game_Map
  alias __mg_cargo_setup setup unless method_defined?(:__mg_cargo_setup) || private_method_defined?(:__mg_cargo_setup)
  def setup(*args)
    __mg_cargo_setup(*args)
    MGCargo.setup(self)
  end
end

class Game_Map                                                                   # (el pozo vacio no se pisa: como el casco del tanque)
  alias __mg_cargo_passable passable? unless method_defined?(:__mg_cargo_passable)
  def passable?(x, y, d, self_event = nil)
    return false if MGCargo.absent?(x, y)
    __mg_cargo_passable(x, y, d, self_event)
  end
end

class Scene_Map
  alias __mg_cargo_update_spritesets updateSpritesets unless method_defined?(:__mg_cargo_update_spritesets) || private_method_defined?(:__mg_cargo_update_spritesets)
  def updateSpritesets(*args)
    __mg_cargo_update_spritesets(*args)
    MGCargo.update
  end
  alias __mg_cargo_dispose_spritesets disposeSpritesets unless method_defined?(:__mg_cargo_dispose_spritesets) || private_method_defined?(:__mg_cargo_dispose_spritesets)
  def disposeSpritesets(*args)
    MGCargo.dispose
    __mg_cargo_dispose_spritesets(*args)
  end
end

# si se cae en la bajada: al piso de donde salio, delante del panel (no en medio del pozo)
class << MGZone
  alias __mg_cargo_restart restart unless method_defined?(:__mg_cargo_restart)
  def restart(map_id = $game_map.map_id)
    if map_id == MGCargo::RIDE && (o = MGCargo.origin)
      MGCargo.clear; $PokemonGlobal.mg_entrance = o
      return __mg_cargo_restart(o[0])
    end
    __mg_cargo_restart(map_id)
  end
end
