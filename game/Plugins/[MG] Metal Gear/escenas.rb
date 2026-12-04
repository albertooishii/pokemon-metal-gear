#===============================================================================
# Pokemon Metal Gear: utilidades de escenas.
#   La plataforma del montacargas (evento "Plataforma") se dibuja justo por debajo de quien va encima, y la hoja de una
#   puerta de celda por encima de quien esta en su casilla (por la mirilla se le ven los ojos); un "Charco", en el suelo. La
#   corredera de una salida lateral, abierta (metida en la pared), por debajo de quien cruza su hueco, tambien por su fila de arriba.
#   Con "offset(dx,dy)" en el nombre (como el size() de Essentials), se dibuja desplazado esos pixeles: el Jefe DARPA en la celda de
#   Snake, a media casilla, apoyado en el cristal.
#===============================================================================
class Game_Event
  alias __mg_offset_initialize initialize unless method_defined?(:__mg_offset_initialize) || private_method_defined?(:__mg_offset_initialize)
  def initialize(map_id, event, map = nil)
    __mg_offset_initialize(map_id, event, map)
    @x_offset, @y_offset = $~[1].to_i, $~[2].to_i if @event.name[/offset\((-?\d+),(-?\d+)\)/i]
  end

  alias __mg_platform_screen_z screen_z unless method_defined?(:__mg_platform_screen_z) || private_method_defined?(:__mg_platform_screen_z)
  def screen_z(height = 0)
    z = __mg_platform_screen_z(height)
    return z - 1 if @event.name == "Plataforma"
    return z + 3 if @event.name == "Puerta de celda"                         # la hoja tapa a quien esta detras (se le ve por la mirilla; tambien al Jefe, con su +2)
    return z + 1 if @event.name == "Respaldo"                                # el respaldo de una silla tapa a quien se sienta en ella
    return z + 3 if @mg_front                                               # por delante de quien esta tumbado a su lado (Raven, junto al Jefe DARPA:
    #                                                                         solo mientras, MGScene.front; si no, andando se le veia sobre los muros)
    return z + 2 if @character_name.start_with?("anderson", "octopus")      # el Jefe DARPA (y sin la mascara: octopus_down), por encima de su catre (sus baldosas, justo por encima
    #                                                                         de su fila: sentado, al levantarse y caido) y debajo de quien esta en la de abajo
    return z + ((@event.y * Game_Map::REAL_RES_Y - @real_y) * Game_Map::TILE_HEIGHT / Game_Map::REAL_RES_Y).round + 1 if @event.name.end_with?("(pared)")
    #                                                                         (un Pokemon que sube por una pared, living_pokemon: siempre a la altura de su pie, delante de las
    #                                                                         filas altas del muro, que tapan a quien pasa por detras, y detras de quien esta delante)
    return 1 if @event.name == "Charco"                                      # en el suelo, bajo los personajes (la mancha de Otacon)
    return 1 if @event.name == "Sombra"                                      # (la sombra de la grua del alto horno, en la cornisa: grua.rb)
    return z + 1 if @event.name == "Grua"                                    # (su caja, por delante de quien pasa por debajo)
    return z - Game_Map::TILE_HEIGHT - 1 if @direction == 8 && @character_name.start_with?("door_side")   # (tools/door_side.py)
    z
  end
end

#===============================================================================
# Subida en ascensor (como en MGS1, mientras Snake sube del Muelle aparece el titulo).
#   MGLift.ride(true)  -> con titulo (la primera vez);  MGLift.ride(false) -> solo el viaje
#   MGLift.ride(false, down: true) -> bajada (las paredes suben)
# Al terminar deja la pantalla en negro (sin enseñar el mapa de origen) hasta que el
# teletransporte ha montado el mapa de destino.
#===============================================================================
module MGLift
  UNMASK_T = 4.0          # en la primera subida (con titulo), segundo en que Snake se quita la capucha y el respirador
  module_function

  # Snake sube en la plataforma del montacargas (evento pid) hasta perderse por arriba; despues, ride (el viaje)
  def rise(pid, x, to_y = -4)
    pbSEPlay("Elevator moving")
    MGFly.go({ pid => [x, to_y], -1 => [x, to_y] }, 3.5, arc: 0, face: false)
  end

  def ride(title = false, down: false)
    dur = title ? 13.0 : 3.5                                                   # la primera subida va despacio, como en MGS1
    hooded = title && $game_switches[MGHood::SWITCH] && MGHood.available?("snake_hood")
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 6000
    black = Sprite.new(vp); black.bitmap = Bitmap.new(Graphics.width, Graphics.height); black.bitmap.fill_rect(0, 0, Graphics.width, Graphics.height, Color.black); black.z = 100
    shaft = Plane.new(vp); shaft.bitmap = RPG::Cache.picture("lift_shaft"); shaft.z = 0
    floor = Sprite.new(vp); floor.bitmap = RPG::Cache.picture("lift_floor"); floor.z = 1
    front = Sprite.new(vp); front.bitmap = RPG::Cache.picture("lift_front"); front.z = 3
    wind = Plane.new(vp); wind.bitmap = RPG::Cache.load_bitmap("Graphics/Weather/", "viento_helado"); wind.z = 3   # el viento helado (el del Helipuerto)
    snake = Sprite.new(vp); snake.bitmap = RPG::Cache.character(hooded ? "snake_hood" : "snake_walk", 0); snake.z = 2
    snake.src_rect.set(0, 0, snake.bitmap.width / 4, snake.bitmap.height / 4)   # mirando a camara
    snake.zoom_x = snake.zoom_y = 2
    snake.x = (Graphics.width - (snake.src_rect.width * 2)) / 2; snake.y = 350 - (snake.src_rect.height * 2)
    logo = Sprite.new(vp); logo.bitmap = Bitmap.new(Graphics.width, Graphics.height); logo.z = 4; logo.opacity = 0
    puff_bmp = puff_bitmap
    puffs = []; next_puff = hooded ? UNMASK_T + 0.8 : 0.6                     # con el respirador puesto no se ve el vaho
    mouth_x = snake.x + (16 * 4); mouth_y = snake.y + (17 * 4)                 # boca de Snake en el fotograma de frente
    MGIntro.draw_title(logo.bitmap, 60) if title
    t_logo = hooded ? UNMASK_T + 1.5 : 1.5
    pbSEPlay("Elevator moving")
    t0 = System.uptime
    loop do
      t = System.uptime - t0
      shaft.oy = ((down ? 1 : -1) * (t * (title ? 55 : 90)).to_i) % shaft.bitmap.height   # subiendo, las paredes bajan; bajando, suben
      wind.ox = (t * 117).to_i; wind.oy = ((down ? 1 : -1) * (t * (title ? 33 : 54)).to_i)   # (cruza de lado y pasa, mas despacio que las paredes)
      if hooded && t >= UNMASK_T                                               # se quita la capucha y el respirador: se le ve la cara
        hooded = false; r = snake.src_rect.clone; snake.bitmap = RPG::Cache.character("snake_walk", 0); snake.src_rect = r   # al cambiar el bitmap se reinicia src_rect
        $game_switches[MGHood::SWITCH] = false; pbSEPlay("GUI storage pick up")
      end
      lift = (t > UNMASK_T - 0.3 && t < UNMASK_T + 0.3 && title) ? -2 : 0       # tiron al quitarselo
      snake.y = 350 - (snake.src_rect.height * 2) + ((t * 6).to_i % 2) + lift   # leve vibracion
      black.opacity = 255 * [[1 - (t / 0.6), (t - (dur - 0.8)) / 0.8].max, 0].max.clamp(0, 1)
      logo.opacity = 255 * [[(t - t_logo) / 1.0, 1].min, (dur - 1.2 - t) / 0.8].min.clamp(0, 1) if title
      if t >= next_puff                                                        # Snake echa vaho por el frio
        p = Sprite.new(vp); p.bitmap = puff_bmp; p.z = 3; p.ox = 8; p.oy = 6
        puffs << [p, t, rand < 0.5 ? -1 : 1]; next_puff = t + 1.4 + (rand * 0.6)
      end
      puffs.reject! do |p, born, dir|
        k = (t - born) / 1.3
        if k >= 1 then p.dispose; next true end
        p.x = mouth_x + (dir * (14 + (30 * k))); p.y = mouth_y - (26 * k)          # sale de la boca hacia un lado y sube
        p.zoom_x = p.zoom_y = 2 + (3 * k); p.opacity = 240 * (1 - (k * k))
        false
      end
      Graphics.update; Input.update
      break if t >= dur || (t > 1.0 && !hooded && t > (title ? UNMASK_T + 1 : 0) && Input.trigger?(Input::USE))
    end
    black.opacity = 255
    pbSEStop
    puffs.each { |p, *| p.dispose }
    logo.bitmap.dispose                                                        # los demas bitmaps son de la cache
    [floor, front, snake, logo, wind].each(&:dispose)
    @cover = [black, vp]                                                       # el negro sigue hasta el teletransporte
    shaft.dispose
  end

  # el vaho de Snake en pixel art (bloques de 2 px): borde tenue y nucleo; tambien el de los mapas con frio (MGBreath, noche.rb)
  def puff_bitmap
    return @puff_bmp if @puff_bmp && !@puff_bmp.disposed?
    b = @puff_bmp = Bitmap.new(16, 12)
    [[4, 2], [6, 2], [8, 2], [2, 4], [10, 4], [2, 6], [10, 6], [4, 8], [6, 8], [8, 8], [12, 6]].each { |x, y| b.fill_rect(x, y, 2, 2, Color.new(225, 238, 245, 120)) }
    [[4, 4], [6, 4], [8, 4], [4, 6], [6, 6], [8, 6]].each { |x, y| b.fill_rect(x, y, 2, 2, Color.new(245, 250, 255, 230)) }
    b
  end

  # Deja un sprite negro (con su viewport) tapando la pantalla hasta el proximo teletransporte
  def hold_cover(black, vp)
    uncover
    @cover = [black, vp]
  end

  def uncover
    return if !@cover
    black, vp = @cover; black.bitmap.dispose; black.dispose; vp.dispose; @cover = nil
  end
end

# Quita el negro justo cuando el teletransporte ya ha congelado la pantalla (en negro) y va a montar el destino
class Scene_Map
  alias __mg_lift_transfer_player transfer_player unless method_defined?(:__mg_lift_transfer_player) || private_method_defined?(:__mg_lift_transfer_player)
  def transfer_player(*args)
    MGLift.uncover
    __mg_lift_transfer_player(*args)
  end
end

#===============================================================================
# Capucha y respirador: desde que Snake sale del submarino hasta que se los quita en el ascensor del muelle
# (MGLift.ride). Mientras el interruptor esta activo, sus graficos se cambian por los de la capucha; y, sin el traje (requisado: MGGear,
# tortura.rb), por los de sin camiseta.
#===============================================================================
module MGHood
  SWITCH = 110
  SPRITES = { "snake_walk" => "snake_hood", "snake_run" => "snake_hood", "snake_crouch" => "snake_hood_crouch" }
  def self.available?(name) = (@ok ||= {}).fetch(name) { @ok[name] = !pbResolveBitmap("Graphics/Characters/#{name}").nil? }   # hasta que se instalen
end

# La apariencia de Snake en el posjuego (el autor): la que se elige con el Petate (objetos.rb) entre las tres de la historia, con la capucha
# del Muelle, el traje de infiltracion o sin camiseta; manda en el mapa, el codec y los combates. Solo con el juego completado: en la historia
# (y al repetir el final de REX) mandan la capucha (MGHood) y el equipo requisado (MGGear)
module MGOutfit
  LOOKS = [[:hood, "Capucha del Muelle"], [:normal, "Traje de infiltración"], [:sin, "Sin camiseta"], [:camo, "Camuflaje óptico"]]   # (el camuflaje: MGCamo, objetos.rb)
  module_function
  def look = ($game_switches && $game_switches[MGEscape::SW_CLEARED] && $PokemonGlobal&.mg_outfit) || :normal
  def hood? = !!(($game_switches && $game_switches[MGHood::SWITCH]) || look == :hood)
  def bare? = MGGear.taken? || look == :sin
end
class PokemonGlobalMetadata
  attr_accessor :mg_outfit
end

class Game_Player
  def character_name
    n = super
    h = (MGOutfit.bare? && MGGear::SPRITES[n]) || (MGOutfit.hood? && MGHood::SPRITES[n])   # (sin el traje, sin camiseta; si no, con la capucha)
    (h && MGHood.available?(h)) ? h : n
  end
end

# En combate, su sprite de espalda segun como va: sin camiseta mientras no tiene su equipo (SNAKE_sin_back: tras la tortura y en el hangar
# de REX, MGGear) o con la capucha puesta (SNAKE_hood_back), si existen
module GameData
  class TrainerType
    class << self
      alias __mg_hood_player_back_sprite_filename player_back_sprite_filename unless method_defined?(:__mg_hood_player_back_sprite_filename) || private_method_defined?(:__mg_hood_player_back_sprite_filename)
      def player_back_sprite_filename(tr_type)
        if MGOutfit.bare?
          sin = pbResolveBitmap("Graphics/Trainers/#{tr_type}_sin_back")
          return sin if sin
        end
        if MGOutfit.hood?
          hood = pbResolveBitmap("Graphics/Trainers/#{tr_type}_hood_back")
          return hood if hood
        end
        __mg_hood_player_back_sprite_filename(tr_type)
      end
    end
  end
end

#===============================================================================
# Un guardia que deja su ronda en una escena (p. ej. el que toca en la celda del Jefe DARPA):
#   MGDetour.go(id, x, y, dir)  -> camina (por el camino mas corto) hasta (x, y) y se gira hacia dir (2/4/6/8)
#   MGDetour.back(id)           -> vuelve a la casilla donde dejo la ronda y la sigue donde iba
#===============================================================================
module MGDetour
  module_function

  # speed: otra velocidad mientras anda (p. ej. 2, Snake entrando sigiloso): una ruta forzada que solo la fija y espera (si no, al jugador
  # le vuelve la suya en cada paso), mientras los pasos se dan seguidos, con su animacion; al acabar, la de antes. follow: la camara le
  # sigue (alguien que se va corriendo hasta la puerta). timeout: segundos como mucho (si se atasca, lo deja: devuelve si ha llegado)
  def walk(ev, tx, ty, speed = nil, follow: false, timeout: nil)
    if speed
      old = ev.move_speed
      ev.force_move_route(route([RPG::MoveCommand.new(29, [speed]), RPG::MoveCommand.new(15, [30])], true))
    end
    t0 = System.uptime
    loop do
      Graphics.update; Input.update; pbUpdateSceneMap
      break if timeout && System.uptime - t0 > timeout
      if follow
        $game_map.display_x, $game_map.display_y = MGCam.target(ev.real_x.to_f / Game_Map::REAL_RES_X, ev.real_y.to_f / Game_Map::REAL_RES_Y).map(&:round)
      end
      next if ev.moving?
      d = (ev.x == tx && ev.y == ty) ? nil : MGGuard.step_toward(ev, tx, ty)
      break if !d
      ev.move_generic(d)
    end
    ev.x == tx && ev.y == ty
  ensure
    ev.force_move_route(route([RPG::MoveCommand.new(29, [old])], false)) if speed   # (fin de la ruta, con la velocidad de antes: una vacia
                                                                         #   no se acaba nunca)
  end

  # sin parar la partida (el jugador puede moverse mientras): el camino entero hasta (tx, ty) por el escenario y se va por el a esa
  # velocidad, atravesando a quien se cruce; en el evento, "esperar a que acaben los movimientos". face: al llegar, mira hacia ahi;
  # avoid: casillas por las que no pasa (quien esta parado en el camino: le rodea en vez de atravesarle); dry: sin meterse en el agua que
  # se pisa (charcos y pozas: la rodea)
  def run(ev, tx, ty, speed, face: nil, avoid: [], dry: false)
    dirs = path(ev, tx, ty, avoid, dry).map { |d| RPG::MoveCommand.new(d / 2) }
    back = RPG::MoveCommand.new(ev.through ? 37 : 38); ev.through = true   # (al llegar, como estaba: si no, Snake se quedaba atravesandolo todo)
    turn = face ? [RPG::MoveCommand.new(15 + (face / 2))] : []
    base = (ev.move_route_forcing && ev.instance_variable_get(:@mg_speed_before)) || ev.move_speed   # (y con su velocidad de antes: si no, se
    ev.instance_variable_set(:@mg_speed_before, base)                      #   quedaba con la del rodeo y, si iba detras de alguien, mas rapido
    speeds = [RPG::MoveCommand.new(29, [speed]), RPG::MoveCommand.new(29, [base])]   #   que el, le esperaba a cada paso: tirones, el autor)
    ev.force_move_route(route([speeds[0]] + dirs + turn + [speeds[1], back], false))
  end

  # su ruta de siempre (unos perros jugando...), en pausa mientras una escena le lleva a algun sitio; resume: vuelve a donde estaba y la
  # sigue por donde iba (si no, se descolocaria)
  def pause(ev) = ((@home ||= {})[ev] = [ev.x, ev.y]; ev.force_move_route(route([RPG::MoveCommand.new(15, [30])], true)))
  def resume(ev)
    walk(ev, *@home.delete(ev)) if @home&.key?(ev)
    ev.force_move_route(route([], false))
  end

  def path(ev, tx, ty, avoid = [], dry = false)                                         # (busqueda en anchura sobre el mapa: las direcciones)
    prev = { [ev.x, ev.y] => nil }; todo = [[ev.x, ev.y]]
    until todo.empty?
      x, y = c = todo.shift
      break if c == [tx, ty]
      [[2, 0, 1], [4, -1, 0], [6, 1, 0], [8, 0, -1]].each do |d, dx, dy|
        n = [x + dx, y + dy]
        next if prev.key?(n) || avoid.include?(n) || (dry && ev.map.terrain_tag(*n).id == :Puddle) || !ev.map.passable?(x, y, d, ev) || !ev.map.passable?(*n, 10 - d, ev)   # (solo el escenario: a la gente, la atraviesa)
        prev[n] = [c, d]; todo << n
      end
    end
    out = []; c = [tx, ty]
    while (pv = prev[c]) do out.unshift(pv[1]); c = pv[0] end
    out
  end

  def route(cmds, repeat)
    r = RPG::MoveRoute.new; r.repeat = repeat; r.skippable = true; r.list = cmds + [RPG::MoveCommand.new(0)]
    r
  end

  def go(id, tx, ty, dir = 8)
    ev = $game_map.events[id] or return
    loop { break if !ev.moving?; Graphics.update; Input.update; pbUpdateSceneMap }   # termina el paso que llevaba
    @home ||= {}; @home[id] = [ev.x, ev.y, ev.direction, ev.instance_variable_get(:@move_type)]
    ev.instance_variable_set(:@move_type, 0)
    walk(ev, tx, ty); ev.turn_generic(dir)
  end

  def back(id)
    ev = $game_map.events[id] or return
    x, y, dir, mt = @home.delete(id)
    walk(ev, x, y); ev.turn_generic(dir); ev.instance_variable_set(:@move_type, mt)
  end
end

#===============================================================================
# Actores de escena (eventos del mapa movidos desde un evento de historia):
#   MGScene.show(id, "grafico", x, y, dir)  -> aparece en (x, y)        MGScene.walk(id, x, y, dir)  -> camina hasta alli
#   MGScene.down(id, "genome_down_pesado"[, dx])  -> cae al suelo (sin bloquear)   MGScene.hide(id)  -> desaparece
#   MGScene.vanish(id)  -> se desvanece poco a poco y desaparece (o [ids], a la vez)           MGScene.question(id)  -> un "?" encima (sin id, Snake)
#   MGScene.send_out(id, MGScene.follower(pkmn), x, y, dir) / MGScene.recall(id)  -> saca / devuelve un Pokemon a su Poke Ball
#   MGScene.frame(id, k)  -> se queda en la columna k de su charset (otra cara: los ojos cerrados...)
#===============================================================================
module MGScene
  HEART_ANIMATION_ID = 12                                                     # (el globo con corazon: tools/emote_corazon.py)
  module_function

  def ev(id) = $game_map.events[id]
  # la pose de alguien (otro charset): inconsciente, con las estrellitas girando (el suyo, animado aunque este quieto); las demas, sin animar,
  # en su fotograma de quieto (si no, se quedaba a medio paso)
  def pose(e, g)
    e.instance_variable_set(:@character_name, g); anim = g.end_with?("desmayada")
    e.instance_variable_set(:@step_anime, anim); (e.instance_variable_set(:@pattern, e.instance_variable_get(:@original_pattern)); e.instance_variable_set(:@anime_count, 0)) if !anim
  end
  # un corazon sobre la cabeza, que le sigue si anda (con su sonido); seen: solo si esta en pantalla (los de vez en cuando)
  def heart(id, seen: false)
    e = ev(id) or return
    e.animation_id = HEART_ANIMATION_ID if !seen || (e.screen_x.between?(0, Graphics.width) && e.screen_y.between?(0, Graphics.height + 32))
  end
  def face(id)                                                                # (Snake mira hacia el)
    e = ev(id) or return
    p = $game_player; dx, dy = e.x - p.x, e.y - p.y
    p.turn_generic(dx.abs > dy.abs ? (dx > 0 ? 6 : 4) : (dy > 0 ? 2 : 8))
  end
  # le da una vuelta a Snake (un perro carinoso, con un corazon al llegar y otro a media vuelta): llega por arriba, pasa por las ocho
  # casillas de alrededor y vuelve a lo suyo
  # varios a la vez (ids), una vuelta entera a un circuito de casillas (cells, en orden y seguidas: cada una al lado de la anterior), cada
  # uno desde la suya, con un saltito al empezar y su corazon; espera a que acaben (la celebracion de los cachorros de la Cueva)
  def lap(ids, cells, speed: 4)
    dirs = { [0, 1] => PBMoveRoute::DOWN, [-1, 0] => PBMoveRoute::LEFT, [1, 0] => PBMoveRoute::RIGHT, [0, -1] => PBMoveRoute::UP }
    evs = ids.filter_map do |id|
      e = ev(id) or next; k = cells.index([e.x, e.y]) or next
      steps = (1..cells.size).map { |j| a, b = cells[(k + j - 1) % cells.size], cells[(k + j) % cells.size]; dirs[[b[0] - a[0], b[1] - a[1]]] }
      e.through = true; e.move_speed = speed; heart(id)
      pbMoveRoute(e, [PBMoveRoute::JUMP, 0, 0] + steps); e
    end
    (Graphics.update; Input.update; pbUpdateSceneMap) while evs.any? { |e| e.move_route_forcing }
    evs.each { |e| e.through = false; heart(e.id) }
  end
  def circle(id)
    e = ev(id) or return
    p = $game_player; through = e.through; e.through = true
    MGDetour.pause(e)                                                         # (deja lo que estuviera haciendo; despues vuelve a ello)
    MGDetour.walk(e, p.x, p.y - 1); heart(id)
    [[1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1]].each_with_index do |(dx, dy), i|
      MGDetour.walk(e, p.x + dx, p.y + dy); heart(id) if i == 3
    end
    MGDetour.resume(e); e.through = through
  end
  def show(id, graphic, x, y, dir = 2)
    e = ev(id) or return
    e.instance_variable_set(:@character_name, graphic); e.moveto(x, y); e.turn_generic(dir); e.transparent = false
  end
  def walk(id, x, y, dir = nil, first: nil)                                  # first: :v (vertical y luego horizontal) o :h (al reves)
    e = ev(id) or return
    MGDetour.walk(e, e.x, y) if first == :v
    MGDetour.walk(e, x, e.y) if first == :h
    MGDetour.walk(e, x, y); dir ? e.turn_generic(dir) : e.turn_toward_player
  end
  def down(id, graphic, dx = 0)                                               # (dx: px hacia un lado, si tumbado se saldria de donde cae)
    e = ev(id) or return
    e.instance_variable_set(:@character_name, graphic); e.through = true; e.instance_variable_set(:@step_anime, true)
    e.instance_variable_set(:@x_offset, dx) if dx != 0
    pbSEPlay("Battle damage normal")
  end
  def hide(id) = (e = ev(id)) && (e.instance_variable_set(:@character_name, ""); sprite_of(e)&.bitmap = nil)   # (el dibujo, ya: si no, un evento
  #                                                                             que no se actualiza seguia con el de antes)
  # anda hasta (tx, ty) buscando el camino (rodea al jugador, a los eventos y lo que no se pisa) y espera a llegar (id: un evento o un personaje)
  def path_to(id, tx, ty, speed: 4)
    e = (id.is_a?(Integer) ? ev(id) : id) or return
    prev = { [e.x, e.y] => nil }; q = [[e.x, e.y]]
    until q.empty? || prev.key?([tx, ty])
      x, y = q.shift
      { 2 => [0, 1], 4 => [-1, 0], 6 => [1, 0], 8 => [0, -1] }.each do |d, (dx, dy)|
        n = [x + dx, y + dy]
        next if prev.key?(n) || !e.passable?(x, y, d)
        prev[n] = [x, y, d]; q << n
      end
    end
    return if !prev.key?([tx, ty])
    steps = []; c = [tx, ty]
    while (p = prev[c]) do steps.unshift(p[2]); c = p[0, 2] end
    e.move_speed = speed
    steps.each { |d| e.move_generic(d); (Graphics.update; Input.update; pbUpdateSceneMap) while e.moving? }
  end
  # alguien (walker: un evento o $game_player) que va hasta otro (Snake hasta quien le llama): delante de el, adonde mira, a gap casillas;
  # si alli no se llega, a la casilla de su lado mas cercana. Y se miran
  def come(walker, other = $game_player, gap: 1, speed: 4)
    w = walker.is_a?(Integer) ? ev(walker) : walker; o = other.is_a?(Integer) ? ev(other) : other; return if !w || !o
    fx, fy = { 2 => [0, 1], 4 => [-1, 0], 6 => [1, 0], 8 => [0, -1] }[o.direction]
    goal = [o.x + fx * gap, o.y + fy * gap]
    path_to(w, *goal, speed: speed) if [w.x, w.y] != goal
    if [w.x, w.y] != goal
      [[0, -1], [-1, 0], [1, 0], [0, 1]].sort_by { |dx, dy| (o.x + dx - w.x).abs + (o.y + dy - w.y).abs }.each do |dx, dy|
        break if (w.x - o.x).abs + (w.y - o.y).abs <= 1
        path_to(w, o.x + dx, o.y + dy, speed: speed)
      end
    end
    face = ->(a, b) { dx, dy = b.x - a.x, b.y - a.y; dx.abs > dy.abs ? (dx > 0 ? a.turn_right : a.turn_left) : (dy > 0 ? a.turn_down : a.turn_up) }
    face.(w, o); face.(o, w)
  end
  def front(id, on) = ev(id)&.instance_variable_set(:@mg_front, on)      # (por delante de quien esta tumbado a su lado: screen_z)
  # alguien que arrastra un cuerpo andando de espaldas (Raven se lleva al falso Jefe DARPA de la celda), a tirones y con el sonido de
  # Fuerza de Pokemon: primero tira de el hasta tenerlo a su lado; luego va por path de cara al cuerpo, que le sigue pegado por la casilla
  # que el deja (tapado por el)
  def sprite_of(c) = $scene.spriteset&.instance_variable_get(:@character_sprites)&.find { |s| s.character == c }
  # alguien tumbado, girado angle grados (90: de lado a lo largo, con lo de la izquierda hacia abajo) y desplazado dx, dy px para quedar en
  # su casilla (el giro es sobre sus pies); 0, 0, 0: como estaba
  def rotate(id, angle, dx = 0, dy = 0)
    e = ev(id) or return
    sprite_of(e)&.angle = angle; e.x_offset = dx; e.y_offset = dy
  end
  def drag(id, body_id, path, speed = 4)
    e = ev(id); b = ev(body_id); return if !e || !b
    step = ->(c, (x, y)) { c.move_generic(x > c.x ? 6 : x < c.x ? 4 : y > c.y ? 2 : 8) }
    tug = lambda do                                                         # (un tiron: el paso, rapido, y un momento quietos)
      pbSEPlay("Strength push", 80, 95 + rand(11))
      (Graphics.update; Input.update; pbUpdateSceneMap) while e.moving? || b.moving?
      t0 = System.uptime; (Graphics.update; Input.update; pbUpdateSceneMap) while System.uptime - t0 < 0.22
    end
    fix = ->(v) { e.instance_variable_set(:@direction_fix, v) }
    old = [e.through, b.through, e.instance_variable_get(:@direction_fix), e.move_speed, b.move_speed]
    e.through = b.through = true; e.move_speed = b.move_speed = speed
    (step.(b, [b.x + (e.x <=> b.x), b.y + (e.y <=> b.y)]); tug.()) while (e.x - b.x).abs + (e.y - b.y).abs > 1   # (el tiron)
    path.each do |tx, ty|
      d = tx > e.x ? 6 : tx < e.x ? 4 : ty > e.y ? 2 : 8
      fix.(false); e.turn_generic(10 - d); fix.(true)                       # (de cara al cuerpo, de espaldas a donde va)
      prev = [e.x, e.y]; step.(e, [tx, ty]); step.(b, prev); tug.()
    end
  ensure
    (e.through, b.through, f, e.move_speed, b.move_speed = old; fix.(f)) if old
  end
  # alguien que se retuerce (el Jefe DARPA, al morir): tiembla secs segundos
  def tremble(id, secs = 1.6)
    e = ev(id) or return
    t0 = System.uptime
    (e.x_offset = rand(-2..2); Graphics.update; Input.update; pbUpdateSceneMap) while System.uptime - t0 < secs
  ensure
    e.x_offset = 0 if e
  end
  # el "!" de siempre sobre quien ve a Snake (el de los guardias: sigilo.rb), con el sonido de alerta
  def alert(*ids)
    ids.each { |id| (e = ev(id)) && $scene.spriteset($game_map.map_id)&.addUserAnimation(Settings::EXCLAMATION_ANIMATION_ID, e.x, e.y, true, 3) }
    pbSEPlay("MGS alert")
  end
  # el "?" de los guardias (sigilo.rb) sobre alguien (sin id, Snake), sin sonido: algo no cuadra (el ascensor de la Torre B)
  def question(id = nil) = (c = id ? ev(id) : $game_player) && $scene.spriteset($game_map.map_id)&.addUserAnimation(MGGuard::QUESTION_ANIMATION_ID, c.x, c.y, true, 3)
  # un fotograma fijo de su charset (la columna k: Snake atado con los ojos cerrados, 1, o abiertos, 0)
  def frame(id, k) = (e = ev(id)) && (e.instance_variable_set(:@original_pattern, k); e.instance_variable_set(:@pattern, k))
  # sacar un Pokemon de su Poke Ball delante de su entrenador (y devolverlo)
  def send_out(id, graphic, x, y, dir) = (pbSEPlay("Battle throw"); pbWait(0.2); show(id, graphic, x, y, dir); pbSEPlay("Battle recall"))
  def recall(id) = (pbSEPlay("Battle recall"); hide(id))
  # sprite de mapa de un Pokemon (Characters/Followers/<ESPECIE>[_forma])
  def follower(pkmn)
    f = "Followers/#{pkmn.species}_#{pkmn.form}"
    (pkmn.form > 0 && pbResolveBitmap("Graphics/Characters/#{f}")) ? f : "Followers/#{pkmn.species}"
  end
  # el Pokemon de Snake que quedo fuera al acabar el ultimo combate (el de la izquierda si sigue en pie; si no, el otro; si no, el primero
  # que pueda luchar): el que se ve en el mapa tras un combate de escena (la emboscada de la puerta 6)
  def last_out = (@last_out if @last_out && !@last_out.fainted? && $player.party.include?(@last_out)) || $player.first_able_pokemon
  def last_out=(pkmn); @last_out = pkmn; end
  def vanish(id, secs = 0.6)                                                  # se desvanece (los caidos, como en MGS1) y desaparece (id: uno o varios, a la vez)
    es = Array(id).filter_map { |i| ev(i) }
    return if es.empty?
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / secs, 1].min; es.each { |e| e.opacity = 255 * (1 - k) }
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    es.each { |e| hide(e.id); e.opacity = 255 }
  end
end

#===============================================================================
# Los personajes, en la misma rejilla de pixeles que las baldosas: Essentials pone el mapa en (display / 4) redondeado y cada personaje en
# ((real - display) / 4) redondeado; al desplazarse la pantalla, a medio pixel, quedaban uno desplazados de lo que tienen detras (la
# libreria del Comandante dejaba ver una raya del diploma blanco de la pared)
#===============================================================================
class Game_Character
  def screen_x
    ret = (@real_x.to_f / Game_Map::X_SUBPIXELS).round - (self.map.display_x.to_f / Game_Map::X_SUBPIXELS).round
    ret + (@width * Game_Map::TILE_WIDTH / 2) + self.x_offset
  end

  def screen_y_ground
    (@real_y.to_f / Game_Map::Y_SUBPIXELS).round - (self.map.display_y.to_f / Game_Map::Y_SUBPIXELS).round + Game_Map::TILE_HEIGHT
  end
end

# y la profundidad de las baldosas con prioridad, por pixeles como la de los personajes: el TilemapRenderer la pone por filas enteras de la
# pantalla, sin lo que esta se ha movido dentro de la casilla; al desplazarse en vertical, durante un par de pixeles de cada casilla una
# baldosa tapaba lo que tenia delante (el diploma de la pared, en el dintel, se ponia encima de la libreria del Comandante)
class TilemapRenderer
  alias __mg_px_refresh_tile_z refresh_tile_z unless method_defined?(:__mg_px_refresh_tile_z) || private_method_defined?(:__mg_px_refresh_tile_z)
  def refresh_tile_z(tile, map, y, layer, tile_id)
    __mg_px_refresh_tile_z(tile, map, y, layer, tile_id)
    tile.z -= @pixel_offset_y if tile.z > 0
  end
end

#===============================================================================
# Animacion de un movimiento de combate (Data/PkmnAnimations, la misma que en los combates) reproducida en el mapa:
#   MGMoveAnim.play(:FLAMEWHEEL, id_del_que_ataca, x, y, 0..7)   (x, y: casilla del objetivo; rango: fotogramas; sin nadie
# que ataque, nil: toda en el objetivo, como una bomba)
# Cada celda se coloca junto al que ataca o junto al objetivo (la que tenga mas cerca en el combate), a mitad de tamano
# (escala del mapa). Espera a que termine.
#===============================================================================
module MGMoveAnim
  ZOOM = 0.5
  USER_B, TARGET_B = [128, 224], [384, 96]                                   # donde estan en el combate (coordenadas de la animacion)
  module_function

  def tile_screen(x, y)                                                     # (como las baldosas: Game_Character#screen_x, abajo)
    m = $game_map
    [(x * Game_Map::TILE_WIDTH).round - (m.display_x.to_f / Game_Map::X_SUBPIXELS).round + 16,
     (y * Game_Map::TILE_HEIGHT).round - (m.display_y.to_f / Game_Map::Y_SUBPIXELS).round + 32]
  end

  def play(move, user_id, tx, ty, range = nil, fps: nil, path: false)   # path: lo que va de uno a otro sigue el camino
    anim = pbLoadBattleAnimations&.get_from_name("Move:#{move}") or return
    user = user_id && ($game_map.events[user_id] or return)
    MGRumble.pulse(700) if move == :EXPLOSION                                 # (las explosiones, en el mando: mando.rb)
    frames = (0...anim.length).map { |i| anim[i] }
    first = range ? range.first : 0
    frames = frames[range] if range
    sounds = anim.timing.select { |t| t.timingType == 0 && t.name && !t.name.empty? }   # sus sonidos, como en el combate
    played = -1
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 99
    bmp = RPG::Cache.load_bitmap("Graphics/Animations/", anim.graphic)
    sprites = []
    t0 = System.uptime
    loop do
      k = ((System.uptime - t0) * (fps || anim.speed)).to_i
      break if k >= frames.length
      (played + 1..k).each { |f| sounds.each { |t| pbSEPlay("Anim/" + t.name, t.volume, t.pitch) if t.frame == f + first } }   # (Audio/SE/Anim, como en combate)
      played = k
      cels = (frames[k] || []).compact.select { |c| c[AnimFrame::PATTERN] >= 0 && c[AnimFrame::VISIBLE] == 1 }
      sprites << Sprite.new(vp) while sprites.length < cels.length
      txp, typ = tile_screen(tx, ty); typ -= 20
      ux, uy = user ? [user.screen_x, user.screen_y - 18] : [txp, typ + 2]
      sprites.each_with_index do |s, i|
        c = cels[i]
        next s.visible = false if !c
        if path && c[AnimFrame::FOCUS] == 3 && (txp != ux || typ != uy)                 # de uno a otro (monedas, proyectiles): por el camino,
          v = Complex(TARGET_B[0] - USER_B[0], TARGET_B[1] - USER_B[1])          #   girando el recorrido del combate hacia el objetivo
          k = Complex(txp - ux, typ - uy) / v                                    #   (si no, saltan de golpe a mitad de vuelo)
          q = Complex(ux, uy) + (k * Complex(c[AnimFrame::X] - USER_B[0], c[AnimFrame::Y] - USER_B[1]))
          s.x = q.real.round; s.y = q.imaginary.round
        else                                                                     # sobre uno de los dos: el que este mas cerca
          near_user = ((c[AnimFrame::X] - USER_B[0])**2) + ((c[AnimFrame::Y] - USER_B[1])**2) <
                      ((c[AnimFrame::X] - TARGET_B[0])**2) + ((c[AnimFrame::Y] - TARGET_B[1])**2)
          bx, by = near_user ? USER_B : TARGET_B
          ax, ay = near_user ? [ux, uy] : [txp, typ]
          s.x = ax + ((c[AnimFrame::X] - bx) * ZOOM); s.y = ay + ((c[AnimFrame::Y] - by) * ZOOM)
        end
        pat = c[AnimFrame::PATTERN]
        s.bitmap = bmp; s.src_rect.set((pat % 5) * 192, (pat / 5) * 192, 192, 192); s.ox = s.oy = 96
        s.zoom_x = ZOOM * c[AnimFrame::ZOOMX] / 100.0; s.zoom_y = ZOOM * (c[AnimFrame::ZOOMY] || c[AnimFrame::ZOOMX]) / 100.0
        s.opacity = c[AnimFrame::OPACITY]; s.angle = c[AnimFrame::ANGLE]; s.mirror = c[AnimFrame::MIRROR] > 0
        s.blend_type = c[AnimFrame::BLENDTYPE]; s.visible = true
      end
      Graphics.update; Input.update; pbUpdateSceneMap
    end
    sprites.each(&:dispose); vp.dispose
  end
end

#===============================================================================
# Sangre (escenas): un chorro de gotas que salta de un personaje (p. ej. la mano de Ocelot, cortada por el Ninja), cae
# y deja algunas manchas en el suelo hasta que se cambia de mapa. MGBlood.burst(id_evento, hacia: 6) (hacia donde salta)
#===============================================================================
module MGBlood
  DROPS, GRAVITY = 30, 520.0                                                     # gotas; px/s^2
  module_function

  def bitmap(c, w = 4, h = 4)
    @bmps ||= {}
    @bmps[[c, w, h]] ||= (b = Bitmap.new(w, h); b.fill_rect(0, 0, w, h, c); b)    # (gotas de 2x2 de arte, a x2)
  end

  def burst(event_id, toward: 6)
    ev = $game_map.events[event_id] or return
    clear if @map != $game_map.map_id
    @map = $game_map.map_id; @drops ||= []
    sub = Game_Map::X_SUBPIXELS
    x0 = (ev.real_x / sub) + 16; floor = (ev.real_y / sub) + 30; y0 = floor - 22   # (a la altura de la mano; el suelo, a sus pies)
    dir = toward == 4 ? -1 : 1
    DROPS.times do
      c = [Color.new(150, 18, 22), Color.new(186, 30, 30), Color.new(110, 12, 16)].sample
      s = Sprite.new(Spriteset_Map.viewport); s.bitmap = bitmap(c); s.z = 3000
      @drops << { spr: s, c: c, x: x0 + rand(-3..3), y: y0 + rand(-3..3), vx: (dir * rand(10..90)) + rand(-20..20), vy: -rand(50..170),
                  ground: floor - rand(0..12), stain: rand < 0.5, done: false }   # (las manchas, en el suelo de su casilla)
    end
    @last = System.uptime
  end

  def update
    return if !@drops
    return clear if @map != $game_map.map_id
    now = System.uptime; dt = [now - @last, 0.05].min; @last = now
    sub = Game_Map::X_SUBPIXELS
    @drops.each do |d|
      if !d[:done]
        d[:vy] += GRAVITY * dt; d[:x] += d[:vx] * dt; d[:y] += d[:vy] * dt
        if d[:y] >= d[:ground] && d[:vy] > 0                                       # en el suelo: mancha o desaparece
          d[:y] = d[:ground]; d[:done] = true
          d[:spr].visible = false if !d[:stain]
          (d[:spr].z = 1; d[:spr].bitmap = bitmap(d[:c], [4, 6, 8].sample, [2, 4].sample)) if d[:stain]   # (la mancha, mas ancha y por debajo
                                                                                                          #   de los personajes)
        end
      end
      d[:spr].x = (d[:x] - ($game_map.display_x / sub)).round; d[:spr].y = (d[:y] - ($game_map.display_y / sub)).round
    end
  end

  def clear
    @drops&.each { |d| d[:spr].dispose }
    @drops = nil
  end
end

class Scene_Map
  alias __mg_blood_update_spritesets updateSpritesets unless method_defined?(:__mg_blood_update_spritesets) || private_method_defined?(:__mg_blood_update_spritesets)
  def updateSpritesets(*args)
    __mg_blood_update_spritesets(*args)
    MGBlood.update
  end
end

#===============================================================================
# Casillas que cambian con la historia (el tanque que se lleva Raven, la compuerta abierta, los cables cortados): [x, y,
# capa1, capa2, capa3] con los indices del tileset del mapa (-1 = vacia, nil = esa capa no cambia). Las que dependen de un
# interruptor estan en Data/mg_swaps.rxdata ({mapa => [[interruptor, casillas, hasta], ...]}, tools/blocks/blocks_map.rb; hasta: opcional) y se
# ponen al montar el mapa, antes de dibujarlo (con un evento paralelo se veia un momento el mapa sin cambiar)
#===============================================================================
module MGTiles
  def self.swap(cells, map = $game_map)
    d = map.data
    cells.each { |x, y, *ids| ids.each_with_index { |id, l| d[x, y, l] = id >= 0 ? 384 + id : 0 if id } }
  end

  def self.story = (@story ||= (File.exist?("Data/mg_swaps.rxdata") ? load_data("Data/mg_swaps.rxdata") : {}))
  def self.apply_story(map) = (story[map.map_id] || []).each { |sw, cells, gone| swap(cells, map) if $game_switches && $game_switches[sw] && !(gone && $game_switches[gone]) }   # (gone: desde ese interruptor ya no, p. ej. la sangre del pasillo del Ninja con el juego completado)
  def self.cells(sw, map = $game_map) = (story[map.map_id] || []).select { |s, _| s == sw }.flat_map { |_, c| c }   # (las de ese interruptor)
  def self.restore(cells, map = $game_map)                                    # esas casillas, como en el mapa (sin lo de la historia: un recuerdo)
    orig = load_data(format("Data/Map%03d.rxdata", map.map_id)).data
    cells.each { |x, y| 3.times { |l| map.data[x, y, l] = orig[x, y, l] } }
  end
end

#===============================================================================
# Compuertas (la del Canon en el Hangar y en la puerta de carga, la del almacen): cerradas; se abren al pasar Snake
# (MGGate.open desde su evento, antes del traslado) y se cierran tras el. Si llega por una, esta abierta y se cierra en
# cuanto se aleja (MGGate.arrive(mapa) en el evento de la salida del otro lado). Sus fotogramas: Data/mg_gates.rxdata
# (save_gate de tools/blocks/blocks_map.rb)
#===============================================================================
module MGGate
  module_function
  def data = (@data ||= (File.exist?("Data/mg_gates.rxdata") ? load_data("Data/mg_gates.rxdata") : {}))
  def frames = data[$game_map.map_id]
  def arrive(map_id) = ($PokemonGlobal.mg_gate_arrival = map_id)

  # al montar el mapa: como esta cerrada (para volver a cerrarla) y, si Snake llega por ella, abierta
  def setup(map)
    f = data[map.map_id] or return
    cells = f.flatten(1).map { |x, y, *| [x, y] }.uniq
    @closed = cells.map { |x, y| [x, y] + (0..2).map { |l| (id = map.data[x, y, l]) > 0 ? id - 384 : -1 } }
    @open = false; @closing = nil
    return if $PokemonGlobal&.mg_gate_arrival != map.map_id
    $PokemonGlobal.mg_gate_arrival = nil
    MGTiles.swap(f[-1], map); @open = true; @near = true
  end

  def open
    return if @open || !frames
    pbSEPlay("Door enter")
    frames.each { |c| MGTiles.swap(c); pbWait(0.1) }
    @open = true; @near = false
  end

  # abierta y Snake ya lejos (mas de una casilla de su fila de abajo) tras haber estado delante: se cierra, sin pararle (un
  # fotograma cada 0,1 s). (Abierta desde lejos, como la que abre Meryl, espera a que llegue.)
  def update
    return if !@open || !frames || !$game_map || pbMapInterpreterRunning?
    if !@closing
      xs, ys = frames[-1].map { |x, y, *| x }, frames[-1].map { |x, y, *| y }
      p = $game_player
      return @near = true if p.y <= ys.max + 1 && p.x.between?(xs.min - 1, xs.max + 1)
      return if !@near
      pbSEPlay("Door exit"); @closing = [frames[0..-2].reverse + [@closed], 0.0]
    end
    list, t = @closing
    return if System.uptime < t
    MGTiles.swap(list.shift); @closing = [list, System.uptime + 0.1]
    (@closing = nil; @open = false) if list.empty?
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_gate_arrival                                       # mapa en el que Snake llega por su compuerta
end

class Game_Map
  alias __mg_tiles_setup setup unless method_defined?(:__mg_tiles_setup) || private_method_defined?(:__mg_tiles_setup)
  def setup(*args)
    __mg_tiles_setup(*args)
    MGTiles.apply_story(self)
    MGGate.setup(self)
  end
end

class Scene_Map
  alias __mg_gate_update_spritesets updateSpritesets unless method_defined?(:__mg_gate_update_spritesets) || private_method_defined?(:__mg_gate_update_spritesets)
  def updateSpritesets(*args)
    __mg_gate_update_spritesets(*args)
    MGGate.update
  end
end

# lo que pierden los Pokemon de Snake por una trampa (cables de Ocelot, Voltorb enterrados): nunca por debajo de la mitad;
# con lethal (el tanque de Raven), hasta debilitarse
# el boton A es para el mapa (los minijuegos de los jefes): no con una escena, un mensaje o el menu abierto (el menu actualiza el mapa
# por debajo y su A, al elegir, llegaba al minijuego: el autor, Raven enviaba al Pokemon electrico al entrar en "Pokemon"), ni en los
# refrescos del mapa de una animacion (in_mini_update: la de enviar un Pokemon, la de MO, refresca el mapa y cada A volvia a enviarlo)
def pbMGFieldUse? = Input.trigger?(Input::USE) && !pbMapInterpreterRunning? && !$game_temp.in_menu && !$game_temp.message_window_showing && !$game_temp.in_mini_update

def pbMGHurtParty(frac, lethal = false, mons: $player.party)            # (mons: solo esos)
  mons.each do |pk|
    next if pk.fainted?
    floor = lethal ? 0 : (pk.totalhp / 2.0).ceil
    hp = [pk.hp - [(pk.totalhp * frac).floor, 1].max, floor].max
    hp = 0 if lethal && hp < pk.totalhp * frac                                 # (si no aguanta otro golpe, cae: 1/6 son seis, no siete por el redondeo)
    pk.hp = hp if hp < pk.hp
  end
  pbSEPlay("Battle damage normal")
  $game_screen.start_flash(Color.new(255, 80, 60, 140), 8)
  MGRumble.pulse(300, 0.8)                                                    # (el golpe, en el mando: mando.rb)
end

#===============================================================================
# Vuelos de escena: eventos que van volando hasta un sitio, en curva y sin ir casilla a casilla (los cuervos de Raven).
#   MGFly.go({ id => [x, y], ... }, segundos, arc: casillas que se eleva a mitad de camino)   (x, y pueden caer fuera del mapa)
#===============================================================================
module MGFly
  module_function

  # id -1: Snake. face: false = no se gira hacia donde va (p. ej. subiendo en el montacargas, de cara a camara)
  def go(targets, secs = 1.6, arc: 1.0, face: true)
    fl = targets.map do |id, (x, y)|
      ev = id == -1 ? $game_player : $game_map.events[id]; ev.mg_fly = true
      [ev, ev.real_x, ev.real_y, x * Game_Map::REAL_RES_X, y * Game_Map::REAL_RES_Y, x, y]
    end
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / secs, 1].min; e = k * k * (3 - (2 * k))
      fl.each do |ev, x0, y0, x1, y1, _, _|
        ev.instance_variable_set(:@real_x, x0 + ((x1 - x0) * e))
        ev.instance_variable_set(:@real_y, y0 + ((y1 - y0) * e) - (Math.sin(k * Math::PI) * arc * Game_Map::REAL_RES_Y))
        dx, dy = x1 - x0, y1 - y0
        ev.instance_variable_set(:@direction, dx.abs >= dy.abs ? (dx >= 0 ? 6 : 4) : (dy > 0 ? 2 : 8)) if face && (dx != 0 || dy != 0)
      end
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    fl.each do |ev, _, _, rx, ry, x, y|                                   # (sin moveto: puede acabar fuera del mapa, perdido de vista)
      %i[x y real_x real_y].zip([x, y, rx, ry]).each { |k, v| ev.instance_variable_set(:"@#{k}", v) }
      ev.mg_fly = false
    end
  end
end

class Game_Character
  attr_accessor :mg_fly                                                # (volando con MGFly: su sitio lo pone el vuelo)
  alias __mg_fly_update_move update_move unless method_defined?(:__mg_fly_update_move) || private_method_defined?(:__mg_fly_update_move)
  def update_move(*args)
    return if @mg_fly
    __mg_fly_update_move(*args)
  end

  # al teletransportarse (moveto) a medio paso, el paso se corta: si no, el motor seguia el paso desde la casilla de antes y, en el mapa
  # nuevo, se le veia andar desde alli hasta su sitio (al llegar el montacargas con Snake andando: el autor). Cruzar a un mapa conectado
  # no se ve afectado: el motor solo lo hace parado (Game_MapFactory#setCurrentMap)
  alias __mg_stop_moveto moveto unless method_defined?(:__mg_stop_moveto)
  def moveto(*args)
    @move_timer = nil
    __mg_stop_moveto(*args)
  end
end

# Cambios que se ven al volver a un mapa (como en Pokemon, no delante del jugador): al salir del mapa, si esta encendido
# el primer interruptor, se enciende el segundo. B1: se llevan el cuerpo del Jefe DARPA y Johnny se encierra en el lavabo;
# Canon: tras vencer a Raven, el artillero inconsciente ya no esta; Sala del Comandante: el cuerpo de Mantis. Tambien al entrar:
# si el primero ya estaba encendido, es que ya se salio despues (por si al salir no se apunto: p. ej. un traslado por script)
MG_ON_LEAVE = { 86 => { 119 => 140, 122 => 141 }, 91 => { 133 => 143 }, 97 => { 172 => 176 } }
MG_ON_EXIT = { 100 => { 209 => 210 } }                                  # (estas, solo al salir de verdad a otro mapa: no al cargar ni al
                                                                         #   moverse dentro de el; Johnny, del suelo de la celda al vater)
EventHandlers.add(:on_enter_map, :mg_on_leave, proc { |old|
  [old, $game_map&.map_id].uniq.each { |m| (MG_ON_LEAVE[m] || {}).each { |on, sw| $game_switches[sw] = true if $game_switches[on] } }
  (MG_ON_EXIT[old] || {}).each { |on, sw| $game_switches[sw] = true if $game_switches[on] } if old && old != $game_map&.map_id
  $game_map.need_refresh = true if $game_map
})

#===============================================================================
# Puertas que se cierran solas (como el ascensor): las de hoja de tools/hangar_events.rb (leaf_door / card_door con closes:, comentario
# "se cierra" en su pagina abierta). En cuanto Snake (o el Pokemon que se maneja) se aleja de ella, la hoja vuelve y su interruptor se apaga
#===============================================================================
module MGDoorClose
  module_function

  def open_doors = $game_map.events.each_value.select { |e| e.mg_camera_tag?("se cierra") }
  def near?(e)                                                          # (Snake, quien le sigue o un guardia en pie: no se le cierra encima)
    guards = $game_map.events.values.select { |g| g.mg_guard? && g.mg_guard_active? }
    [$game_player, MGFollow.ev, *guards].compact.any? { |p| p.x.between?(e.x - 1, e.x + 2) && p.y.between?(e.y - 4, e.y + 2) }   # (el hueco, una casilla a cada lado y las de delante y detras;
    #                                                                     hasta 4 por encima: las paredes de 4 filas del alto horno)
  end

  def update
    return if !$game_map || $game_system.map_interpreter.running? || $game_temp.message_window_showing
    @closing ||= {}; now = System.uptime
    open_doors.each do |e|
      key = [$game_map.map_id, e.id]
      if (t = @closing[key])
        next if now < t
        @closing.delete(key)
        sw = e.instance_variable_get(:@page).condition.switch1_id
        $game_switches[sw] = false; $game_map.need_refresh = true
      elsif !near?(e)
        pbSEPlay("Door exit", 60)
        pbMoveRoute(e, [PBMoveRoute::TURN_RIGHT, PBMoveRoute::WAIT, 2, PBMoveRoute::TURN_LEFT, PBMoveRoute::WAIT, 2, PBMoveRoute::TURN_DOWN])
        @closing[key] = now + 0.25
      end
    end
  end
end

class Scene_Map
  alias __mg_doorclose_update_spritesets updateSpritesets unless method_defined?(:__mg_doorclose_update_spritesets) || private_method_defined?(:__mg_doorclose_update_spritesets)
  def updateSpritesets(*args)
    __mg_doorclose_update_spritesets(*args)
    MGDoorClose.update
  end
end

#===============================================================================
# Menu de depuracion, "Teletransportarse a un mapa": en vez de una casilla al azar, por donde se entra de verdad: si tiene ascensor,
# delante de su puerta (ascensor.rb); si no, donde deja el primer traslado de otro mapa (puerta, salida...) que lleva a ese; si no hay
# ninguno, al azar como en Essentials
#===============================================================================
module MGWarp
  module_function

  def entrance(mapid)
    return [MGElevator::CABINS[mapid][1] + 2, MGElevator::CABINS[mapid][2] + 5] if MGElevator::CABINS[mapid]   # (con ascensor: su puerta)
    infos = pbLoadMapInfos
    infos.keys.sort.each do |src|
      next if src == mapid
      map = load_data(sprintf("Data/Map%03d.rxdata", src)) rescue next
      map.events.keys.sort.each do |k|
        map.events[k].pages.each do |pg|
          pg.list.each do |c|
            next if c.code != 201 || c.parameters[0] != 0 || c.parameters[1] != mapid
            return [c.parameters[2], c.parameters[3]]
          end
        end
      end
    end
    nil
  end
end

alias __mg_pbWarpToMap pbWarpToMap unless defined?(__mg_pbWarpToMap)
def pbWarpToMap
  mapid = pbListScreen(_INTL("WARP TO MAP"), MapLister.new(pbDefaultMap))
  return nil if mapid <= 0
  xy = MGWarp.entrance(mapid)
  return [mapid, *xy] if xy
  map = Game_Map.new; map.setup(mapid)                                   # (sin entrada conocida: una casilla libre al azar)
  100.times do
    x, y = rand(map.width), rand(map.height)
    return [mapid, x, y] if map.passableStrict?(x, y, 0, $game_player)
  end
  [mapid, rand(map.width), rand(map.height)]
end

# Mapas que se quedan sin musica desde un momento de la historia (mapa => interruptor): el B1 de las oficinas tras encontrar a Meryl (MGS1:
# "¿Y que ha pasado con la musica?"), la base de REX y su hangar desde la tercera llave PAL... Solo la del mapa: la de alerta o la de un
# combate suenan igual
MG_SILENT_MAPS = { 94 => 168,
                   86 => 237, 122 => 238,                              # (la muerte de Raven: el recuerdo en el B1 y, de vuelta, el almacen: raven.rb)
                   125 => 258, 126 => 258, 127 => 258, 128 => 258, 130 => 258 }   # (desde la tercera llave PAL, MGPal::SW_DONE: la base de REX
#                                                                                   y su hangar, en silencio: el autor)
class Game_Map
  alias __mg_silent_autoplay autoplay unless method_defined?(:__mg_silent_autoplay) || private_method_defined?(:__mg_silent_autoplay)
  def autoplay
    sw = MG_SILENT_MAPS[map_id]
    return __mg_silent_autoplay if !sw || !$game_switches[sw] || MGAlert.phase != :normal
    $game_system.bgm_stop if $game_system.playing_bgm
    play_bgs
  end
end

# La musica de un mapa segun el momento de la historia (mapa => [[condicion, cancion], ...]: la primera que se cumpla): el hilo musical del B1
# de las oficinas, la del control mental de Psycho Mantis, mientras Meryl va disfrazada (166, la vuelta tras el Ninja) hasta encontrarla (168:
# luego, en silencio, MG_SILENT_MAPS); el autor
MG_STORY_BGM = { 94 => [[-> { $game_switches[166] && !$game_switches[168] }, "Mantis"]] }
class Game_Map
  alias __mg_story_bgm_name bgm_name unless method_defined?(:__mg_story_bgm_name) || private_method_defined?(:__mg_story_bgm_name)
  def bgm_name = (MG_STORY_BGM[map_id]&.find { |cond, _| cond.call }&.last || __mg_story_bgm_name)
end
# una cancion de la carpeta BGM que suena una sola vez, sin bucle (como un ME: la de Meryl en el aseo del B1, el autor); la de antes, parada.
# Se apaga con pbMEFade
def mg_song_once(name, vol = 100)
  pbBGMStop
  Audio.me_play("Audio/BGM/" + name, (vol * $PokemonSystem.bgmvolume / 100.0).to_i, 100)
end

# El sonido de fondo de un mapa (su BGS: el viento helado del Helipuerto y del Pasillo subterraneo, tools/viento_helado.py): RMXP no lo
# para al llegar a un mapa que no tiene, y se quedaba sonando
MG_AMBIENT_BGS = ["Viento helado", "MGS hind rotor", "Horno"]   # (el Horno: tambien el de los tuneles de lava de la isla Akun)
class Game_Map
  alias __mg_ambient_autoplay autoplay unless method_defined?(:__mg_ambient_autoplay) || private_method_defined?(:__mg_ambient_autoplay)
  def play_bgs = (pbBGSPlay(@map.bgs) if @map.autoplay_bgs)                 # (solo su sonido de fondo, sin volver a empezar la musica)
  def autoplay
    __mg_ambient_autoplay
    pbBGSFade(1.0) if !@map.autoplay_bgs && MG_AMBIENT_BGS.include?($game_system.playing_bgs&.name)
  end
end

# El sonido de un sitio del mapa (la cascada del Pasaje subterraneo: tools/sfx_synth.py cascada): suena mas cuanto mas cerca esta Snake y,
# lejos, nada. Por mapa: [BGS, x, y (casillas), volumen maximo, alcance (casillas)]
MG_SOUND_SPOTS = { 124 => ["Cascada", 2, 6, 85, 16] }
module MGSoundSpot
  module_function

  def update
    return if (@t || 0) > System.uptime
    @t = System.uptime + 0.2
    spot = MG_SOUND_SPOTS[$game_map&.map_id]
    name, x, y, vmax, r = spot
    v = spot ? (vmax * (1 - (Math.hypot($game_player.x - x, $game_player.y - y) / r))).round : 0
    if v >= 5 then (pbBGSPlay(name, v); @on = name) if @on != name || @v != v
    elsif @on
      pbBGSStop if $game_system.playing_bgs&.name == @on
      @on = nil
    end
    @v = v
  end
end

class Scene_Map
  alias __mg_spot_update update unless method_defined?(:__mg_spot_update)
  def update
    __mg_spot_update
    MGSoundSpot.update
  end
end

#===============================================================================
# En los minijuegos de los jefes (Ocelot, el tanque de Raven, el Ninja, Mantis...) las puertas se bloquean: no arranca ningun evento que
# lleve a otro mapa ni ninguna puerta ("Puerta"; suena el zumbido de puerta cerrada), y las del mismo mapa, aunque esten abiertas, no se cruzan
#===============================================================================
module MGBossLock
  BOSSES = %w[MGOcelot MGTank MGNinja MGMantis MGWolfDuel MGWolfHunt MGRaven MGEscape]    # (los minijuegos, con su active?)
  module_function

  def on? = BOSSES.any? { |m| Object.const_defined?(m) && Object.const_get(m).active? }
  def buzz
    return if (@buzz_t || 0) > System.uptime - 0.8
    @buzz_t = System.uptime
    pbSEPlay("MGS doorbuzz")
  end
end

class Game_Event
  alias __mg_lock_start start unless method_defined?(:__mg_lock_start) || private_method_defined?(:__mg_lock_start)
  def start
    return MGBossLock.buzz if @trigger < 3 && (@event.name == "Puerta" || @list&.any? { |c| c.code == 201 }) && MGBossLock.on?
    __mg_lock_start
  end

  def through
    return false if @event.name == "Puerta" && @character_name != "" && MGBossLock.on?
    super
  end
end

#===============================================================================
# Los objetos cuyo dibujo depende de su direccion (puertas, cajas, taquillas, muros de cemento) no se giran hacia Snake al usarlos:
# Essentials gira el evento hacia el jugador (Game_Character#lock) y, desde dentro, la hoja de una puerta se veia abierta
#===============================================================================
class Game_Event
  NO_TURN = /\A(door_|chest_|taquilla|c4_wall)/
  alias __mg_noturn_lock lock unless method_defined?(:__mg_noturn_lock) || private_method_defined?(:__mg_noturn_lock)
  def lock
    return minilock if @character_name =~ NO_TURN
    __mg_noturn_lock
  end
end

class Battle
  alias __mg_last_out_pbEndOfBattle pbEndOfBattle unless method_defined?(:__mg_last_out_pbEndOfBattle) || private_method_defined?(:__mg_last_out_pbEndOfBattle)
  def pbEndOfBattle
    MGScene.last_out = [0, 2].map { |i| @battlers[i] }.find { |b| b && !b.fainted? }&.pokemon   # (los de Snake: 0 y, en dobles, 2)
    __mg_last_out_pbEndOfBattle
  end
end

#===============================================================================
# Los globos de encima de la cabeza (el "!" de quien ve a Snake y el "?"), por encima de lo que tapa el mapa: la cabina del ascensor y las
# salas en negro (ascensor.rb, salas.rb: z 100). Van en su propia capa (z 150, por debajo de las imagenes), que se mueve y se tine con la
# del mapa (el temblor y los fundidos)
#===============================================================================
class Spriteset_Map
  def self.balloons
    @@mg_balloons = nil if !defined?(@@mg_balloons) || @@mg_balloons&.disposed?
    @@mg_balloons ||= Viewport.new(0, 0, Graphics.width, Graphics.height).tap { |v| v.z = 150 }
  end

  alias __mg_balloon_add addUserAnimation unless method_defined?(:__mg_balloon_add) || private_method_defined?(:__mg_balloon_add)
  def addUserAnimation(anim_id, x, y, tinting = false, height = 3)
    return __mg_balloon_add(anim_id, x, y, tinting, height) if ![Settings::EXCLAMATION_ANIMATION_ID, MGGuard::QUESTION_ANIMATION_ID].include?(anim_id)
    sprite = AnimationSprite.new(anim_id, self.map, x, y, Spriteset_Map.balloons, tinting, height)
    addUserSprite(sprite)
    sprite
  end

  alias __mg_balloon_update update unless method_defined?(:__mg_balloon_update) || private_method_defined?(:__mg_balloon_update)
  def update
    __mg_balloon_update
    v = Spriteset_Map.balloons; v1 = @@viewport1
    v.ox = v1.ox; v.oy = v1.oy; v.tone = v1.tone; v.color = v1.color
  end
end

#===============================================================================
# Cortes de espada en el mapa (tools/corte.py, la version A aprobada: corte_h, horizontal; corte_d, diagonal de arriba a la izquierda abajo a
# la derecha; :d2, la otra diagonal, en espejo): un tajo que se abre y se apaga, con el sonido de la espada. MGSlash.cut(x, y, :h), x e y en
# casillas (el centro del tajo; con decimales para afinar)
#===============================================================================
module MGSlash
  module_function
  STEP = 0.045                                                             # (por fotograma: el tajo entero, unas tres decimas)
  # wait: false, sin parar el juego (en un minijuego: lo anima update); sound: false, sin el de la espada (si ya ha sonado)
  def cut(x, y, kind = :h, wait: true, sound: true)
    bmp = RPG::Cache.picture(kind == :h ? "corte_h" : "corte_d"); s = bmp.height
    spr = Sprite.new(Spriteset_Map.viewport); spr.bitmap = bmp; spr.z = 5000; spr.ox = spr.oy = s / 2; spr.mirror = kind == :d2
    pbSEPlay("Vs sword") if sound
    (@live ||= []) << (c = { spr: spr, x: x, y: y, n: bmp.width / s, s: s, t0: System.uptime, map: $game_map.map_id })
    draw(c)
    pbWait(STEP * c[:n]) if wait
  end

  def draw(c)                                                              # su fotograma y su sitio; false si ya ha acabado
    f = ((System.uptime - c[:t0]) / STEP).floor
    return false if f >= c[:n] || c[:map] != $game_map.map_id
    c[:spr].src_rect.set(f * c[:s], 0, c[:s], c[:s])
    c[:spr].x = (c[:x] * 32) + 16 - ($game_map.display_x / Game_Map::X_SUBPIXELS)
    c[:spr].y = (c[:y] * 32) + 16 - ($game_map.display_y / Game_Map::Y_SUBPIXELS)
    true
  end

  def update = @live&.reject! { |c| draw(c) ? false : (c[:spr].dispose; true) }
end

class Scene_Map
  alias __mg_slash_update_spritesets updateSpritesets unless method_defined?(:__mg_slash_update_spritesets) || private_method_defined?(:__mg_slash_update_spritesets)
  def updateSpritesets(*args)
    __mg_slash_update_spritesets(*args)
    MGSlash.update                                                         # (los cortes que siguen abiertos)
  end
end

#===============================================================================
# Un Pokemon que se une fuera de combate (Mew, en el hangar de REX): con el equipo lleno y «Enviar a la caja» en Manual (Opciones), pregunta
# como al capturar uno en combate: añadirlo al equipo (otro, a elegir, va a la caja), enviarlo a la caja o ver su ficha. Si no, pbAddPokemon
#===============================================================================
module MGParty
  module_function

  def add(pkmn)
    ask(pkmn) if $player.party_full? && $PokemonSystem.sendtoboxes == 0 && !pbBoxesFull?
    pbAddPokemon(pkmn)
  end

  def ask(pkmn)
    cmds = [_INTL("Add to your party"), _INTL("Send to a Box"), _INTL("See {1}'s summary", pkmn.name)]
    loop do
      cmd = pbMessage(_INTL("Where do you want to send {1} to?", pkmn.name), cmds, -1)
      return if cmd < 0 || cmd == 1                                         # (a la caja: pbAddPokemon, con el equipo lleno)
      if cmd == 2
        pbFadeOutIn { PokemonSummaryScreen.new(PokemonSummary_Scene.new).pbStartScreen([pkmn], 0) }
        next
      end
      pbMessage(_INTL("Choose a Pokémon in your party to send to your Boxes."))
      idx = -1
      pbFadeOutIn do
        screen = PokemonPartyScreen.new(PokemonParty_Scene.new, $player.party)
        screen.pbStartScene(_INTL("Choose a Pokémon."), false)
        idx = screen.pbChoosePokemon
        screen.pbEndScene
      end
      next if idx.nil? || idx < 0
      sent = $player.party.delete_at(idx)
      box = $PokemonStorage.pbStoreCaught(sent)
      pbMessage(_INTL("{1} has been sent to Box \"{2}\".", sent.name, $PokemonStorage[box].name))
      return
    end
  end
end

#===============================================================================
# Con "girado(N)" en el nombre, un evento se dibuja girado N grados sobre sus pies (como MGScene.rotate, pero fijo: se queda asi al volver
# al mapa): un cuerpo tendido sin dibujo nuevo (Liquid, fulminado por FoxDie a la salida del tunel). Con "offset(dx,dy)", en su casilla
#===============================================================================
class Game_Event
  def mg_angle = (@mg_angle ||= (@event.name[/girado\((-?\d+)\)/i] ? $1.to_i : 0))
end
class Sprite_Character
  alias __mg_angle_update update unless method_defined?(:__mg_angle_update)
  def update
    __mg_angle_update
    self.angle = @character.mg_angle if @character.is_a?(Game_Event) && @character.mg_angle != 0
  end
end

#===============================================================================
# Pokemon de adorno (living_pokemon de tools/evlib.rb): el aviso de que no son salvajes sale solo la primera vez
class PokemonGlobalMetadata; attr_accessor :mg_living_hint; end

# Pokemon de adorno timidos (living_pokemon shy: N, "timido(N)" en el nombre): si Snake se acerca a N casillas se esconden (se
# apagan deprisa: el Krabby se mete entre las rocas, el Shellder se cierra) y, cuando se aleja, vuelven a salir despacio (el autor)
#===============================================================================
class Game_Event
  alias __mg_shy_update update unless method_defined?(:__mg_shy_update) || private_method_defined?(:__mg_shy_update)
  def update
    __mg_shy_update
    @mg_shy = (@event.name[/timido\((\d+)\)/, 1]&.to_i || 0) if @mg_shy.nil?
    return if @mg_shy == 0
    near = ($game_player.x - @x).abs + ($game_player.y - @y).abs <= @mg_shy
    @opacity = (@opacity + (near ? -40 : 12)).clamp(0, 255)
  end
end
