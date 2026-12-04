#===============================================================================
# Pokemon Metal Gear: sigilo al estilo MGS (plugin: se carga despues de v21.1 Hotfixes,
# que redefine Game_Event#update).
#   Infiltracion -> un guardia te ve: "!", ALERTA (musica de alerta). Te persigue mas
#   despacio que tu. Si te alcanza: combate.
#   Si ningun guardia te ve: EVASION (cuenta atras, musica de evasion). Los guardias van
#   al ultimo sitio donde te vieron y miran alrededor; si te ven, vuelve la ALERTA.
#   Fin de la cuenta atras: "?", vuelven a su ronda y regresa la musica del mapa.
# Guardias = eventos con nombre "Guard(n)" (n = alcance de vision), pagina con disparador
# "Contacto evento" y ruta de patrulla personalizada.
#===============================================================================
module MGGuard
  # lo que grita un guardia Genoma al pillar a Snake, con su primer Pokemon (el de su combate: PBS trainers)
  SHOUTS = ["¿¡Quién anda ahí!? ¡Intruso! ¡Sal, {1}!", "¡Alto ahí! ¡{1}, a por él!", "¡Un intruso! ¡Vamos, {1}, que no escape!",
            "¡Te tengo! ¡{1}, adelante!", "¡Eh, tú! ¡{1}, detenlo!"]
  def self.shout(name)
    mon = GameData::Trainer.try_get(:GENOMESOLDIER, name, 0)&.pokemon&.first
    "\\b" + (mon ? _INTL(SHOUTS.sample, GameData::Species.get(mon[:species]).name) : _INTL("¿¡Quién anda ahí!? ¡Intruso!"))
  end
  CHASE_SPEED = 3        # el paso de Snake andando...
  STEP_DELAY  = 0.0      # ...sin pausa: te persigue a tu mismo paso
  LOOK_TIME   = 0.9      # en busqueda, segundos mirando en cada direccion
  LOSE_TIME   = 2.5      # en alerta, segundos sin verte antes de pasar a evasion
  QUESTION_ANIMATION_ID = 4
  DIRS = { 2 => [0, 1], 4 => [-1, 0], 6 => [1, 0], 8 => [0, -1] }

  # Ningun guardia del mapa en pie: todos derrotados o inconscientes (los aturdidos siguen contando como en pie)
  def self.all_down? = $game_map.events.each_value.none? { |e| e.mg_guard? && e.mg_guard_active? }

  # Un ruido en (x, y): los guardias que esten a menos de range casillas van a mirar (y despierta a los dormidos).
  # Lo usan los charcos (charcos.rb) y el C4 (c4.rb)
  def self.noise(x, y, range)
    $game_map.events.each_value do |g|
      next if !g.mg_guard? || (g.x - x).abs + (g.y - y).abs > range
      next wake(g, :hear) if sleeping?(g)
      next if !g.mg_guard_active?
      g.mg_guard_hear(x, y)
    end
  end

  # Escondido: los guardias no te ven (salvo pegados a ti).
  # Escondido en el agua (como al bucear en el muelle de MGS1): solo te ven si estan pegados a ti
  def self.player_hidden?
    return false if !$game_map || !$game_player
    return true if $game_player.respond_to?(:mg_boxed_still?) && $game_player.mg_boxed_still?   # caja de carton, quieto
    $game_map.terrain_tag($game_player.x, $game_player.y).id == :Puddle
  rescue
    false
  end

  # Linea de vision: se recorre la recta casilla a casilla y, cuando pasa entre dos casillas, han de estar
  # libres las dos (asi una esquina tapa la vista y no se ve "a la vuelta de la esquina")
  def self.clear_ray?(map, x0, y0, x1, y1)
    n = [(x1 - x0).abs, (y1 - y0).abs].max
    (1...n).all? do |i|
      fx = x0 + ((x1 - x0) * i.to_f / n); fy = y0 + ((y1 - y0) * i.to_f / n)
      [fx.floor, fx.ceil].uniq.product([fy.floor, fy.ceil].uniq).all? do |x, y|
        (x == x1 && y == y1) || (x == x0 && y == y0) || (see_through?(map, x, y) && !no_go?(x, y))   # el conducto tambien tapa
      end
    end
  end

  # Snake en un hueco (paredes o cajas a los dos lados, p. ej. entre dos torres de cajas): solo le ve quien esta en
  # la linea del hueco y mira hacia dentro; al pasar por delante, no
  def self.in_niche?(ev, px, py)
    pass = ->(x, y, d) { $game_map.valid?(x, y) && (MGLevel.map? ? $game_map.playerPassable?(x, y, d) : $game_map.passable?(x, y, d)) }   # (con dos
    #                                                                     pisos, en el de Snake: el passable? de Essentials, en una pasarela con
    #                                                                     prioridad, mira el suelo de debajo, y en la plataforma del alto horno eran
    #                                                                     los muros del laberinto; fuera del mapa, cerrado)
    open = ->(d) { fx, fy = DIRS[d]; pass.(px, py, d) && pass.(px + fx, py + fy, 10 - d) }
    if !open.(8) && !open.(2)                                 # hueco a lo ancho (se entra de lado)
      ev.y != py || DIRS[ev.direction][0] != (px <=> ev.x)
    elsif !open.(4) && !open.(6)                              # hueco a lo alto
      ev.x != px || DIRS[ev.direction][1] != (py <=> ev.y)
    else
      false
    end
  end

  SCREEN_REACH = [8, 6]    # casillas visibles en pantalla desde Snake (horizontal, vertical): fuera de ahi no te ven

  # ¿La casilla (dx, dy) relativa al guardia cae dentro de su cono (o de su radio de alerta)?
  def self.in_cone?(dir, dx, dy, range, alert)
    fx, fy = DIRS[dir]
    fwd = (dx * fx) + (dy * fy); lat = (fx != 0 ? dy : dx).abs
    depth = (2 * range) + (alert ? 2 : 0)
    (fwd >= 1 && fwd <= depth && lat <= (fwd + 1) / 2 && lat <= range) || (alert && dx.abs + dy.abs <= 2)   # (un triangulo: se abre poco
    #   a poco hasta el final; a los lados no ve)
  end

  WOLF_SCENT_SW = 177    # la caja de carton marcada por el cachorro de Meryl en la Cueva: dentro de ella, Snake huele como uno de los suyos
  GREET_TIME  = 1.6      # (el lobo que se le acerca carinoso: segundos junto a el, con su corazon)
  GREET_AGAIN = 10.0     # (y hasta que vuelve a acercarse)
  # (y con el Pañuelo de Wolf que le dio Otacon en la celda puesto, MGS1: huele a su dueña)
  def self.scarf? = $PokemonGlobal&.mg_scarf && $bag&.has?(:WOLFSCARF)
  def self.friend?(ev) = ev.name =~ /^Lobo/ && (($game_switches[WOLF_SCENT_SW] && $game_player.mg_boxed?) || scarf?) ? true : false
  ARRIVAL_GRACE = 2.0    # segundos tras cambiar de mapa en los que nadie te ve (no te pillan nada mas llegar)
  def self.grace! = (@grace_until = System.uptime + ARRIVAL_GRACE)
  def self.grace? = System.uptime < (@grace_until || 0)

  def self.sees?(ev, range, alert, greet: false)                        # (greet: si un lobo amigo le ve, para acercarse a el)
    return false if grace? || MGLocker.inside?                          # (en una taquilla: taquilla.rb)
    px, py = $game_player.x, $game_player.y; dx, dy = px - ev.x, py - ev.y
    return false if no_go?(px, py)                            # bajo el conducto no te ven ni pegados
    return false if in_niche?(ev, px, py)                     # en un hueco (entre cajas...), solo si miran dentro
    return false if !MGLevel.same?(ev, $game_player)          # en otro piso (pasarela / suelo) no te ven
    return false if MGTruck.loading?                          # en la caja junto al camion: ni pegado; la sube al camion (camiones.rb)
    if dx.abs + dy.abs <= 1                                   # pegado a el te nota, salvo justo a su espalda (para estrangularlo)
      fx, fy = DIRS[ev.direction]
      return (dx * fx) + (dy * fy) >= 0
    end
    return false if player_hidden?
    return false if MGCamo.on?                                # con el camuflaje optico no le ven (MGS1), salvo pegado a ellos (arriba)
    return false if !greet && friend?(ev)                     # (la caja que marco el cachorro: huele a ellos)
    return false if dx.abs > SCREEN_REACH[0] || dy.abs > SCREEN_REACH[1]   # fuera de la pantalla
    in_cone?(ev.direction, dx, dy, range, alert) && clear_ray?(ev.map, ev.x, ev.y, px, py)
  end

  # Casillas a las que un guardia no puede entrar (huecos donde solo se pasa tumbado)
  # se ve a traves de la casilla: en los mapas con pasarelas, en el piso de Snake (por debajo de una pasarela, su barandilla
  # no tapa; Game_Map#passable? la contaria)
  def self.see_through?(map, x, y)
    return true if rail?(map, x, y)
    return map.passable?(x, y, 0) if !MGLevel.map?
    MGLevel.with(MGLevel.upper?($game_player)) { map.playerPassable?(x, y, 0) }
  end
  # las barandillas paran a Snake pero no tapan la vista (Data/mg_rails.rxdata, de tools/blocks/barandilla.py). Con 2F (puentes.rb), la del
  # piso en el que esta Snake: la de una pasarela, desde abajo, va encima de su muro
  def self.rail?(map, x, y)
    @rails ||= (File.exist?("Data/mg_rails.rxdata") ? load_data("Data/mg_rails.rxdata") : {}).transform_values { |cs| cs.to_h { |c| [c, true] } }
    return false if !@rails[map.map_id]&.[]([x, y])
    !MGLevel.map? || !!MGLevel.deck?(x, y) == !!MGLevel.upper?($game_player)
  end
  # sin camino porque otros guardias le tapan el paso (p. ej. en una escalera de una casilla): el paso que daria si se
  # apartasen (nil si ni asi hay camino)
  def self.queue_step(ev, tx, ty, tlevel)
    others = ev.map.events.values.select { |e| e != ev && e.mg_guard? && e.mg_guard_active? && !e.through }
    others.each { |e| e.through = true }
    step_toward(ev, tx, ty, nil, tlevel)
  ensure
    others&.each { |e| e.through = false }
  end

  def self.no_go?(x, y) = ($game_map.terrain_tag(x, y).id == :Crawl rescue false)

  # Primer paso (direccion) del camino hacia (tx, ty) (A*: en los mapas grandes llega lejos sin mirar todo el mapa); nil
  # si no hay camino. tlevel: piso al que hay que llegar en los mapas con pasarelas (true arriba, false abajo, nil
  # cualquiera). closest: si no se llega, el paso hacia la casilla alcanzable mas cercana (el guardia va hasta donde puede)
  def self.step_toward(ev, tx, ty, limit = nil, tlevel = nil, closest: false)
    limit ||= ev.map.width * ev.map.height
    if MGLevel.map?                                                   # con dos pisos: sube y baja por las escaleras (el piso
      up0 = MGLevel.upper?(ev)                                        #   cambia al pisar su peldano de arriba o de abajo)
      return nil if ev.x == tx && ev.y == ty && (tlevel.nil? || tlevel == up0)
      return search([ev.x, ev.y, up0], tx, ty, limit * 2, closest) do |cx, cy, cu|
        DIRS.filter_map do |d, (ox, oy)|
          nx, ny = cx + ox, cy + oy; nu = MGLevel.level_after(nx, ny, cu)
          target = (nx == tx && ny == ty && (tlevel.nil? || tlevel == nu))
          ok = MGLevel.as(ev, cu) do
            target ? (ev.map.passable?(cx, cy, d, ev) && ev.map.passable?(nx, ny, 10 - d, ev) && !no_go?(nx, ny)) : ev.passable?(cx, cy, d)
          end
          [[nx, ny, nu], d, target] if ok
        end
      end
    end
    return nil if ev.x == tx && ev.y == ty
    if ev.through                                                     # alguien en una escena: por donde iria Snake (tambien el hielo),
      [true, false].each do |people|                                  #   rodeando a la gente; si no hay camino, atravesandola; y si ni
        d = search([ev.x, ev.y], tx, ty, limit, closest) do |cx, cy|  #   asi, como antes (todo pasable)
          DIRS.filter_map do |d, (ox, oy)|
            nx, ny = cx + ox, cy + oy; target = (nx == tx && ny == ty)
            ok = !no_go?(nx, ny) && (target || (ev.map.playerPassable?(cx, cy, d) && ev.map.playerPassable?(nx, ny, 10 - d) &&
                                                 !(people && someone_at?(ev, nx, ny))))
            [[nx, ny], d, target] if ok
          end
        end
        return d if d
      end
    end
    search([ev.x, ev.y], tx, ty, limit, closest) do |cx, cy|
      DIRS.filter_map do |d, (ox, oy)|
        nx, ny = cx + ox, cy + oy
        target = (nx == tx && ny == ty)
        ok = target ? ((ev.through || ev.map.passable?(cx, cy, d)) && !no_go?(nx, ny)) : ev.passable?(cx, cy, d)   # (quien atraviesa, tambien
        #                                                                           por el hielo: alguien en una escena)
        [[nx, ny], d, target] if ok
      end
    end
  end

  def self.someone_at?(ev, x, y)                                       # (alguien a la vista en esa casilla: un lobo, Snake...)
    ([$game_player] + ev.map.events.values).any? { |e| e != ev && e.x == x && e.y == y && !e.through && !e.transparent && !e.character_name.to_s.empty? }
  end

  # A* sobre la rejilla (la distancia en casillas como estimacion); el bloque da los vecinos de un nodo ([nodo, dir, meta?])
  def self.search(start, tx, ty, limit, closest)
    h = ->(n) { (n[0] - tx).abs + (n[1] - ty).abs }
    prev = { start => nil }; open = Hash.new { |q, k| q[k] = [] }; open[h.(start)] << [start, 0]; best = start
    until open.empty? || prev.size > limit
      f = open.keys.min; node, g = open[f].shift; open.delete(f) if open[f].empty?
      best = node if h.(node) < h.(best)
      yield(node).each do |nxt, d, target|
        next if prev.key?(nxt)
        prev[nxt] = [node, d]
        return first_dir(prev, nxt, start) if target
        open[g + 1 + h.(nxt)] << [nxt, g + 1]
      end
    end
    (closest && best != start) ? first_dir(prev, best, start) : nil
  end

  def self.first_dir(prev, n, start)
    n = prev[n][0] while prev[n][0] != start
    prev[n][1]
  end
end

module MGAlert
  EVASION_TIME = 12.0
  ALERT_TIME   = 20.0    # segundos sin que te vean hasta pasar a evasion (el contador baja de 99.99 a 0, como en MGS1)
  module_function
  # interiores que comparten la alerta con su mapa (el camion, con donde este aparcado: camiones.rb): dentro sigue, sin que nadie te
  # vea; al salir, si no se ha acabado, los guardias van a por Snake
  def inside(map_id) = (MGTruck.place(map_id) if map_id == MGTruck::TRUCK)

  def phase = (@phase ||= :normal)
  GROUPS = [[101, 102]]   # mapas que comparten la alerta (la planta baja de la Torre A y sus pisos: la persecucion por la escalera, torre.rb)
  def grouped?(a, b) = GROUPS.any? { |g| g.include?(a) && g.include?(b) }
  def linked?(map_id) = map_id == @map_id || inside(map_id) == @map_id || inside(@map_id) == map_id || grouped?(map_id, @map_id)   # (el de la
  #                                                                         alerta, su camion o su grupo)
  def music = (phase == :alert ? "Alerta" : "Evasion")
  def evasion_left = [(@until || 0) - System.uptime, 0].max
  def alert_left                                                        # lo que marca el radar: 99.99 fijo mientras te ven o en la alarma de una
    left = [(@alert_until || 0) - System.uptime, 0].max                 #   escena (el plazo se renueva cada fotograma: si no, baila en las centesimas)
    @scripted == :alert || left > ALERT_TIME - 0.2 ? 99.99 : left * 99.99 / ALERT_TIME
  end
  def guards = $game_map.events.values.select { |e| e.mg_guard? && e.mg_guard_active? }

  def alert!
    return if phase == :alert
    @saved_bgm = $game_system.getPlayingBGM if phase == :normal
    @map_id = $game_map.map_id
    @phase = :alert; @alert_until = System.uptime + ALERT_TIME; pbBGMPlay("Alerta")
  end

  # Alerta de escena (p. ej. los pesados que entran en el bloque de celdas): suena la alarma y el radar marca 99.99
  # aunque no haya guardias que te persigan, hasta MGAlert.release, que pasa a evasion y acaba sola (o hasta salir del mapa o de su
  # grupo: la de la Torre A, hasta el tejado). se: false, sin la alarma (al volver a ponerla, p. ej. al cargar la partida); track: todos los
  # guardias saben donde esta Snake en todo momento y van a por el (track?, mg_guard_think)
  def hold!(se: true, track: false)
    pbSEPlay("MGS alert") if se; alert!; @scripted = :alert; @track = track; @alert_until = System.uptime + ALERT_TIME
  end

  def track? = @track && @scripted == :alert

  def scripted? = !@scripted.nil?

  # ascensores y montacargas: solo sin alerta ni evasion (si no, Snake lo dice y no se usa). what: "el ascensor"...
  def lift_ok?(what)
    return true if phase == :normal
    pbMessage(_INTL("Snake: <fs=21>Me están buscando... Ahora no puedo usar {1}.</fs>", what))   # (para si: letra pequena)
    false
  end

  def release
    return if !@scripted
    @phase = :evasion; @until = System.uptime + EVASION_TIME; pbBGMPlay("Evasion"); @scripted = :evasion
  end

  def finish(give_up = true)
    return if phase == :normal
    @phase = :normal
    guards.each { |g| g.mg_guard_give_up if give_up && [:alert, :search].include?(g.mg_guard_state) }
    @saved_bgm ? pbBGMPlay(@saved_bgm) : $game_map.autoplay
    @saved_bgm = nil
  end

  def update
    return hud_hide if phase == :normal
    if @map_id != $game_map.map_id                                         # cambio de mapa: se acaba, salvo entre un camion y su mapa
      return (@phase = :normal; @saved_bgm = nil; @scripted = nil; hud_hide) if !linked?($game_map.map_id)
      back = inside(@map_id); group = grouped?(@map_id, $game_map.map_id); @map_id = $game_map.map_id
      guards.each(&:mg_guard_report) if back && phase == :alert             # (de vuelta del camion: a por el)
      @grace = System.uptime + 5 if group                                   # (otro mapa del grupo: aun no hay quien le persiga aqui;
    end                                                                     #   unos segundos de gracia hasta que suben detras: MGChase)
    if @grace
      return if System.uptime < @grace && guards.none? { |g| [:alert, :search].include?(g.mg_guard_state) }
      @grace = nil
    end
    if inside($game_map.map_id)                                             # dentro del camion: nadie le ve, el contador sigue bajando
      if phase == :alert && System.uptime >= (@alert_until || 0) then @phase = :evasion; @until = System.uptime + EVASION_TIME; pbBGMPlay("Evasion")
      elsif phase == :evasion && System.uptime >= @until then finish(false)
      end
      return
    end
    if @scripted                                                            # alerta de escena (hold!): sin guardias que la mantengan
      @alert_until = System.uptime + ALERT_TIME if @scripted == :alert
      (@scripted = nil; finish(false)) if @scripted == :evasion && System.uptime >= @until
      return
    end
    hunters = guards.select { |g| [:alert, :search].include?(g.mg_guard_state) }
    return finish(false) if hunters.empty?                                  # derrotados o sin guardias
    seeing = hunters.any?(&:mg_seeing)
    @alert_until = System.uptime + ALERT_TIME if seeing                     # mientras te ven, el contador sigue en 99.99
    if phase == :alert && !seeing && System.uptime >= (@alert_until || 0)
      @phase = :evasion; @until = System.uptime + EVASION_TIME; pbBGMPlay("Evasion")
    elsif phase == :evasion && seeing
      @phase = :alert; pbBGMPlay("Alerta")
    elsif phase == :evasion && System.uptime >= @until
      return finish
    end
  end

  def hud_hide
    return if !@hud
    @hud.bitmap&.dispose; @hud.dispose; @hud_vp.dispose; @hud = nil; @hud_text = nil
  end
end

class Game_Event
  attr_reader :mg_seeing
  def mg_skater? = @event.name.include?("patina")                      # (un guardia que patina: el del lago helado de las laderas de la isla Akun)

  def mg_guard?
    @mg_guard_range = (@event.name[/Guard\((\d+)\)/i] ? $~[1].to_i : false) if @mg_guard_range.nil?
    @mg_guard_range
  end
  def mg_guard_active? = (@trigger == 2 && @character_name != "")
  def mg_guard_state = (@mg_state || :patrol)

  alias __mg_guard_update update unless method_defined?(:__mg_guard_update) || private_method_defined?(:__mg_guard_update)
  def update
    codec = mg_guard? && MGCodec.busy?                                   # (en el codec, quietos y sin ver a nadie; pero acaban el paso que llevan y
    return if codec && !@move_route_forcing && !moving? && !jumping?     #   andan si los mueve una escena, sin vigilar: India en el radar de la
    __mg_guard_update                                                    #   llegada al Helipuerto se quedaba a medio paso y la llamada esperandole
                                                                         #   para siempre, el autor; igual cualquier escena que espere su paso)
    mg_guard_think if mg_guard? && !codec
  end

  # En su ronda, un guardia no se gira a mirar una pared o unas cajas que tiene pegadas (los vistazos de look_after)
  %i[turn_down turn_left turn_right turn_up].zip([2, 4, 6, 8]).each do |m, d|
    alias_method :"__mg_wall_#{m}", m unless method_defined?(:"__mg_wall_#{m}")
    define_method(m) do |*args|
      return if mg_guard? && mg_guard_state == :patrol && !passable?(x, y, d)   # (con su piso: la pasabilidad de el)
      send(:"__mg_wall_#{m}", *args)
    end
  end

  def mg_guard_think
    return if !mg_guard_active? || @starting || MGGuard.held? || MGTruck.busy?   # (mientras un guardia sube la caja al camion: camiones.rb)
    return if $game_system.map_interpreter.running? || $game_temp.message_window_showing || $game_player.move_route_forcing
    return if moving? || jumping?
    now = System.uptime
    if %i[alert search investigate].include?(mg_guard_state) && MGGuard.friend?(self)   # (un lobo que le buscaba y Snake se ha vuelto a meter
      @mg_seeing = false; mg_guard_greet                                              #   en la caja marcada: ya no le busca, va a saludarle)
    end
    mg_guard_alert if MGAlert.track? && %i[patrol search return investigate].include?(mg_guard_state)
    case mg_guard_state
    when :patrol
      if !MGGuard.friend?(self) then mg_guard_alert if MGGuard.sees?(self, @mg_guard_range, false)
      elsif now >= (@mg_greet_next || 0) && MGGuard.sees?(self, @mg_guard_range, false, greet: true) then mg_guard_greet
      end
    when :friend                                                      # el lobo amigo: va hasta Snake, le sale un corazon y vuelve a su ronda
      px, py = $game_player.x, $game_player.y
      if !MGGuard.friend?(self) || (@mg_greet_t && now - @mg_greet_t > MGGuard::GREET_TIME)   # (o se ha quitado la caja)
        @mg_greet_t = nil; @mg_greet_next = now + MGGuard::GREET_AGAIN; @mg_state = :return
      elsif @mg_greet_t then turn_toward_player
      elsif (px - x).abs + (py - y).abs <= 1
        turn_toward_player; MGScene.heart(@id); pbSEPlay("Cries/#{@character_name.split("/").last}", 60); @mg_greet_t = now
      elsif (d = MGGuard.step_toward(self, px, py, nil, MGLevel.upper?($game_player), closest: true))
        move_generic(d)
      else @mg_greet_next = now + MGGuard::GREET_AGAIN; @mg_state = :return   # (no llega hasta el)
      end
    when :alert
      if MGAlert.track? || MGGuard.sees?(self, @mg_guard_range, true)
        @mg_last_seen = now; @mg_target = [$game_player.x, $game_player.y]; @mg_target_up = MGLevel.upper?($game_player)
        @mg_stairs_followed = false
      end
      @mg_seeing = now - (@mg_last_seen || 0) < MGGuard::LOSE_TIME   # no te pierde de vista por un paso de lado
      return if now < (@mg_next_step || 0)
      d = MGGuard.step_toward(self, *@mg_target, nil, @mg_target_up, closest: true)
      if d
        move_generic(d); @mg_next_step = now + MGGuard::STEP_DELAY
      elsif (q = MGGuard.queue_step(self, *@mg_target, @mg_target_up))   # otro le tapa el paso: avanza hasta tenerlo delante
        move_generic(q) if passable?(x, y, q)                             #   y espera a que se aparte
        @mg_next_step = now + MGGuard::STEP_DELAY
      elsif !@mg_seeing && MGLevel.stairs?(*@mg_target) && !@mg_stairs_followed   # te perdio en una escalera (subiste o
        @mg_stairs_followed = true                                                  #   bajaste a otro piso): sigue por ella
        @mg_target = [$game_player.x, $game_player.y]; @mg_target_up = MGLevel.upper?($game_player)   #   hasta donde fuiste
      elsif !@mg_seeing                                       # llego al ultimo punto (o no puede llegar): a buscar
        @mg_state = :search; @mg_look_t = now
      else
        turn_toward_player; @mg_next_step = now + 0.4         # te ve pero no puede llegar: te vigila (sin buscar camino en cada fotograma)
      end
    when :search
      if MGGuard.sees?(self, @mg_guard_range, false)
        mg_guard_alert
      elsif now - @mg_look_t > MGGuard::LOOK_TIME
        @mg_look_t = now; turn_right_90
      end
    when :investigate                                               # oyo un ruido: va a mirar y, si no hay nada, vuelve
      if MGGuard.sees?(self, @mg_guard_range, false)
        mg_guard_alert
      elsif !@mg_look_t
        return if now < (@mg_next_step || 0)
        d = MGGuard.step_toward(self, *@mg_target, closest: true)
        if d then move_generic(d); @mg_next_step = now + MGGuard::STEP_DELAY
        else @mg_look_t = now; @mg_looks = 0
        end
      elsif now - @mg_look_t > MGGuard::LOOK_TIME
        @mg_look_t = now; turn_right_90; @mg_looks += 1
        if @mg_looks >= 4 then @mg_look_t = nil; mg_guard_give_up end
      end
    when :stunned
      if now - (@mg_spin_t || 0) > 0.6                               # tambaleo
        turn_right_90; @mg_spin_t = now
      end
      @mg_state = :return if now >= @mg_stun_until
    when :return
      d = MGGuard.step_toward(self, @event.x, @event.y, nil, false)
      if d.nil? || (x == @event.x && y == @event.y)
        @mg_state = :patrol; @move_type = @mg_saved_move_type || @move_type; @move_route_index = 0
        self.move_speed = @mg_saved_speed || @move_speed
      else
        move_generic(d)
      end
    end
  end

  # Granada aturdidora: el guardia se queda quieto, sin ver nada; al despertar vuelve a su ronda
  def mg_stun!(secs)
    if !@mg_saved_move_type
      @mg_saved_move_type = @move_type; @mg_saved_speed = @move_speed
    end
    @move_type = 0; @mg_state = :stunned; @mg_seeing = false; @mg_stun_until = System.uptime + secs
    clear_starting                                                   # (si al lanzarla ya iba a por Snake, se queda sin combate)
    $scene.spriteset(map_id)&.addUserAnimation(MGGuard::QUESTION_ANIMATION_ID, x, y, true, 3)
  end

  # aturdido no hace nada: ni empieza el combate si Snake le toca (se le puede estrangular)
  alias __mg_stun_start start unless method_defined?(:__mg_stun_start) || private_method_defined?(:__mg_stun_start)
  def start
    return if mg_guard? && mg_guard_state == :stunned && @trigger == 2
    __mg_stun_start
  end

  def mg_guard_greet                                                  # (un lobo amigo: deja su ronda para ir a saludar a Snake)
    if !@mg_saved_move_type
      @mg_saved_move_type = @move_type; @mg_saved_speed = @move_speed
    end
    @move_type = 0; @mg_state = :friend; @mg_greet_t = nil
    turn_toward_player
  end

  def mg_guard_alert
    @mg_state = :alert; @mg_seeing = true; @mg_last_seen = System.uptime; @mg_target = [$game_player.x, $game_player.y]
    @mg_target_up = MGLevel.upper?($game_player)
    if !@mg_saved_move_type
      @mg_saved_move_type = @move_type; @mg_saved_speed = @move_speed
    end
    @move_type = 0; self.move_speed = MGGuard::CHASE_SPEED; @mg_next_step = System.uptime + 0.4   # reaccion (con el setter: si no, el paso sigue al ritmo de la ronda)
    turn_toward_player
    $scene.spriteset(map_id)&.addUserAnimation(Settings::EXCLAMATION_ANIMATION_ID, x, y, true, 3)
    pbSEPlay("MGS alert")
    MGAlert.alert!
  end

  # Una camara o un foco ha visto a Snake: todos los guardias van a donde esta (los que ya le persiguen, tambien)
  def mg_guard_report
    case mg_guard_state
    when :alert then @mg_target = [$game_player.x, $game_player.y]; @mg_target_up = MGLevel.upper?($game_player)
    when :patrol, :search, :return, :investigate then mg_guard_alert
    end
  end

  # Ruido en (x, y): se gira, "?" y va a investigar (solo si esta de ronda)
  def mg_guard_hear(x, y)
    return if mg_guard_state != :patrol
    if !@mg_saved_move_type
      @mg_saved_move_type = @move_type; @mg_saved_speed = @move_speed
    end
    @move_type = 0; @mg_state = :investigate; @mg_target = [x, y]; @mg_look_t = nil
    @mg_next_step = System.uptime + 0.6                                  # se lo piensa un momento
    dx, dy = x - self.x, y - self.y
    (dx.abs > dy.abs) ? (dx > 0 ? turn_right : turn_left) : (dy > 0 ? turn_down : turn_up)
    $scene.spriteset(map_id)&.addUserAnimation(MGGuard::QUESTION_ANIMATION_ID, self.x, self.y, true, 3)
  end

  def mg_guard_give_up
    @mg_state = :return; @mg_seeing = false
    $scene.spriteset(map_id)&.addUserAnimation(MGGuard::QUESTION_ANIMATION_ID, x, y, true, 3)
  end
end

# Tambien se comprueba cuando el jugador se mueve (p. ej. se planta delante del guardia)
EventHandlers.add(:on_player_step_taken, :mg_guard_player_step,
  proc {
    $game_map.events.each_value do |ev|
      next if !ev.mg_guard? || !ev.mg_guard_active? || ![:patrol, :search].include?(ev.mg_guard_state)
      next if !MGGuard.sees?(ev, ev.mg_guard?, false)
      ev.mg_guard_alert
    end
  }
)

class Scene_Map
  alias __mg_alert_update_spritesets updateSpritesets unless method_defined?(:__mg_alert_update_spritesets) || private_method_defined?(:__mg_alert_update_spritesets)
  def updateSpritesets(*args)
    __mg_alert_update_spritesets(*args)
    MGAlert.update
  end
end

# al entrar o salir de un camion con la alerta puesta (o al pasar a otro mapa de su grupo: la escalera de la Torre A), sigue su musica, no la
# del mapa; y sin volver a empezarla si ya suena
class Game_Map
  alias __mg_alert_autoplay autoplay unless method_defined?(:__mg_alert_autoplay) || private_method_defined?(:__mg_alert_autoplay)
  def autoplay
    return __mg_alert_autoplay if MGAlert.phase == :normal || !MGAlert.linked?(map_id)
    pbBGMPlay(MGAlert.music) if $game_system.getPlayingBGM&.name != MGAlert.music
  end
end

class Scene_Map
  alias __mg_alert_autofade autofade unless method_defined?(:__mg_alert_autofade) || private_method_defined?(:__mg_alert_autofade)
  def autofade(map_id) = (__mg_alert_autofade(map_id) if MGAlert.phase == :normal || !MGAlert.linked?(map_id))   # (la musica de alerta no se apaga
  #                                                                         al pasar a un mapa que comparte la alerta)
  alias __mg_grace_transfer_player transfer_player unless method_defined?(:__mg_grace_transfer_player) || private_method_defined?(:__mg_grace_transfer_player)
  def transfer_player(*args)
    __mg_grace_transfer_player(*args)
    MGGuard.grace!
    # los guardias derrotados en una visita anterior ya no estan al volver (ni los soldados de la unidad de la isla Akun: tools/unidad_events.rb)
    $game_map.events.each_value do |e|
      next if !e.mg_guard? || !$game_self_switches[[$game_map.map_id, e.id, "A"]]
      $game_self_switches[[$game_map.map_id, e.id, "B"]] = true
    end
    $game_map.need_refresh = true
  end
end

# Un guardia que empieza su ronda en otro sitio que donde esta su evento (comentario "desde x,y" en su pagina: el dormido del Helipuerto,
# despierto, no delante del conducto por donde sale Snake): al entrar en el mapa se pone ahi
EventHandlers.add(:on_enter_map, :mg_guard_start, proc { |_old|
  $game_map.events.each_value do |e|
    c = e.list&.find { |cmd| cmd.code == 108 && cmd.parameters[0].to_s =~ /\Adesde (\d+),(\d+)/ } or next
    e.moveto($1.to_i, $2.to_i)
  end
})

# partidas en las que ya se llego al Hangar (tras el Jefe DARPA) antes de que el guardia dormido se despertara al salir alli por un
# conducto (tools/duct_events.rb): despierto
module Game
  class << self
    alias __mg_sleeper_load load unless method_defined?(:__mg_sleeper_load) || private_method_defined?(:__mg_sleeper_load)
    def load(save_data)
      __mg_sleeper_load(save_data)
      $game_self_switches[[77, 29, "C"]] = true if $game_switches[119]
    end
  end
end

#===============================================================================
# Con el juego completado (el autor) ya no hay soldados en Shadow Moses: los guardias (los eventos "Guard(n)") no salen en ningun mapa (salvo
# los de la unidad del Presidente en la isla Akun, que es del posjuego: "Guard(n) Unidad ...", tools/unidad_events.rb)
#===============================================================================
class Game_Map
  alias __mg_cleared_setup setup unless method_defined?(:__mg_cleared_setup) || private_method_defined?(:__mg_cleared_setup)
  def setup(map_id)
    __mg_cleared_setup(map_id)
    return if !$game_switches || !$game_switches[MGEscape::SW_CLEARED]
    @events.each_value { |e| e.erase if e.name.start_with?("Guard(") && !e.name.include?("Unidad") }
  end
end

# Essentials no deja a ningun evento pisar el hielo; el guardia que patina (mg_skater?) va por el como por el suelo (y sale de el si te persigue)
class Game_Map
  alias __mg_skate_passable? passable? unless method_defined?(:__mg_skate_passable?)
  def passable?(x, y, d, self_event = nil)
    return true if self_event.is_a?(Game_Event) && self_event.mg_skater? && valid?(x, y) && terrain_tag(x, y).ice
    __mg_skate_passable?(x, y, d, self_event)
  end
end
