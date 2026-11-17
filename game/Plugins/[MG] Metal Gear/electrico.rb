#===============================================================================
# Pokemon Metal Gear: el suelo electrificado del laboratorio (almacen de cabezas nucleares B2, MGS1 cap. 8; docs/sotanos_almacen.md).
# Hasta que se apaga (interruptor SW_OFF: la llave de alto voltaje), no se puede pisar la rejilla: al hacerlo, una descarga hace
# vibrar la pantalla, paraliza a los Pokemon del equipo (salvo los de tipo Electrico o con el Electrizador, que la aguantan) y
# Snake da un paso atras, de vuelta a donde estaba. Las zonas son las rejillas de cada mapa (tools/blocks/almacen_b2_blocks.py).
# Con un Pokemon que la aguante en el equipo (el sustituto del Nikita, docs/sotanos_almacen.md), Snake puede mandarlo por el pasillo:
# se le maneja a el (MGPokeRun) hasta la llave de alto voltaje, que revienta, y se vuelve a Snake. Snake se queda esperando donde
# estaba, en el gas: su aire sigue bajando (MGO2) y, si se acaba, el Pokemon vuelve y hay que empezar el recorrido otra vez.
#===============================================================================
module MGElectric
  SW_OFF = 144                                                           # la llave de alto voltaje destruida: el suelo ya no tiene corriente
  ZONES = { 95 => [[28, 25, 31, 47], [15, 48, 45, 52]] }                  # mapa => rectangulos [x0, y0, x1, y1] (el pasillo, el de abajo y el hueco bajo su muro)
  module_function

  def zones = ZONES[$game_map&.map_id]
  def on? = !zones.nil? && !$game_switches[SW_OFF]
  def inside?(x, y) = zones.any? { |x0, y0, x1, y1| x.between?(x0, x1) && y.between?(y0, y1) }
  def immune?(pk) = pk.hasType?(:ELECTRIC) || pk.hasItem?(:ELECTIRIZER)
  def runner = $player.party.select { |pk| !pk.egg? && immune?(pk) }.min_by { |pk| pk.fainted? ? 1 : 0 }   # (el que puede cruzar; como con las
  #                                                                         MO, tambien debilitado, aunque antes uno en pie: el autor)

  # al acabar cada paso
  def stepped
    return if @busy || !on? || !inside?($game_player.x, $game_player.y) || MGPokeRun.active?   # (el Pokemon la aguanta)
    @busy = true
    pbSEPlay("Battle damage super")
    $game_screen.start_shake(7, 14, 12); $game_screen.start_flash(Color.new(255, 235, 120, 190), 10)
    hit = $player.party.select { |pk| !pk.fainted? && pk.status == :NONE && !immune?(pk) }
    hit.each { |pk| pk.status = :PARALYSIS; pk.statusCount = 0 }
    pbMoveRoute($game_player, [PBMoveRoute::DIRECTION_FIX_ON, PBMoveRoute::BACKWARD, PBMoveRoute::DIRECTION_FIX_OFF], true)   # el paso atras, a donde estaba
    pbMessage(hit.empty? ? _INTL("¡El suelo está electrificado!") : _INTL("¡El suelo está electrificado! Una descarga recorre a tu equipo: tus Pokémon quedan paralizados."))
    pbMessage(_INTL("Snake: <fs=21>No puedo pasar por aquí mientras haya corriente...</fs>"))   # (para si: letra pequena)
    MGPokeRun.offer                                                      # (y, si alguien la aguanta, mandarlo)
  ensure
    @busy = false
  end
end
EventHandlers.add(:on_player_step_taken, :mg_electric, proc { MGElectric.stepped })

# La corriente que se ve: el brillo azul entre las lamas (Graphics/Pictures/b2_electro, de tools/electro_glow.py, desde la casilla de GLOW), con
# un pulso que recorre el pasillo, y rayos que saltan por la rejilla. Va por tandas (STEPS, en el orden en que se apagan: la de abajo, desde
# sus extremos hacia la T, y el pasillo de abajo arriba, de 4 en 4 filas); al reventar la llave, shutdown las apaga con la camara subiendo hasta Snake
module MGCurrent
  GLOW = { 95 => ["b2_electro", 15, 25] }
  STEPS = { 95 => (0..3).map { |k| [[15 + (4 * k), 48, [18 + (4 * k), 27].min, 50], [[42 - (4 * k), 32].max, 48, 45 - (4 * k), 50]] } +
                  [[[28, 47, 31, 50]]] + 43.step(25, -4).map { |y| [[28, y, 31, y + 3]] } }
  HALO, CORE, SPARK = Color.new(90, 150, 255, 90), Color.new(205, 230, 255), Color.new(255, 245, 190)
  module_function

  def steps = STEPS[$game_map&.map_id]
  def cut = MGElectric.on? ? 0 : (@cut || steps.size)                    # tandas ya apagadas

  def hold = (@cut = 0)
  def shutdown
    st = steps; snake = $PokemonGlobal.mg_pokerun || { x: 29, y: 24 }
    strip = st.index { |r| r.size == 1 }                                  # (las de la de abajo, hasta la T; despues, el pasillo)
    m = $game_map; m.display_x, m.display_y = MGCam.target(29.5, 47).map(&:round)       # (directa al cruce)
    run = lambda do |secs, &blk|                                           # un tramo de camara, suave al arrancar y al parar
      t0 = System.uptime
      loop do
        k = [(System.uptime - t0) / secs, 1].min; blk.call(k, k * k * (3 - (2 * k)))
        Graphics.update; Input.update; pbUpdateSceneMap
        break if k >= 1
      end
    end
    run.call(1.0) do |k, _|                                                # en la T, mientras la de abajo se apaga desde sus extremos
      @cut = (k * (strip + 1)).floor.clamp(0, strip); @dying = @cut
    end
    run.call(3.0) do |_, e|                                                # y sin pararse, subiendo por el pasillo hasta Snake, apagandolo a su paso
      y = 47 + ((snake[:y] - 47) * e)
      m.display_x, m.display_y = MGCam.target(29.5, y).map(&:round)
      @cut = st.index { |r| y >= r[0][1] && y < r[0][3] + 1 } || st.size   # (la que pasa, parpadeando)
      @dying = @cut
    end
  ensure
    @cut = @dying = nil
  end

  def draw
    g = GLOW[$game_map&.map_id]
    return dispose if !g || cut >= steps.size
    name, gx, gy = g
    if !@glow
      @bmp = RPG::Cache.picture(name)
      @glow = steps.map { |rects| rects.map { |r| Sprite.new(Spriteset_Map.viewport).tap { |s| s.bitmap = @bmp; s.z = 0; s.src_rect.set((r[0] - gx) * 32, (r[1] - gy) * 32, (r[2] - r[0] + 1) * 32, (r[3] - r[1] + 1) * 32) } } }
      @bolts = Sprite.new(Spriteset_Map.viewport); @bolts.bitmap = Bitmap.new(@bmp.width, @bmp.height); @bolts.z = 1
      @next = 0
    end
    sx = ((gx * Game_Map::REAL_RES_X) - $game_map.display_x) / Game_Map::X_SUBPIXELS
    sy = ((gy * Game_Map::REAL_RES_Y) - $game_map.display_y) / Game_Map::Y_SUBPIXELS
    t, n = System.uptime, cut
    steps.each_with_index do |rects, k|
      @glow[k].each_with_index do |s, i|
        s.x = sx + ((rects[i][0] - gx) * 32); s.y = sy + ((rects[i][1] - gy) * 32)
        s.visible = k >= n && (k != @dying || (t * 15).to_i.even?)
        s.opacity = (255 * (0.45 + (0.35 * Math.sin((t * 10) - (k * 1.1))))).to_i
      end
    end
    @bolts.x, @bolts.y = sx, sy
    return if t < @next
    @next = t + 0.18; @bolts.bitmap.clear
    lit = steps.each_with_index.select { |_, k| k >= n && k != @dying }.flat_map(&:first)
    3.times { bolt(lit.sample, gx, gy) } if !lit.empty?
  end

  # un rayo en zigzag (en pixeles de arte, 2x2) a lo largo de su tramo, con su halo y chispas en la punta
  def bolt(r, gx, gy)
    x0, y0, x1, y1 = r
    vert = x0 >= 28 && x1 <= 31 && y1 <= 47
    zx0, zy0, zx1, zy1 = vert ? [28, 25, 31, 47] : [15, 48, 45, 50]
    x, y = (x0 + rand * (x1 - x0 + 1)) * 16, (y0 + rand * (y1 - y0 + 1)) * 16
    pts = [[x, y]]
    rand(8..16).times do
      w = [2, 3].sample; j = rand(-2..2); x += vert ? j : w; y += vert ? w : j
      x = x.clamp((zx0 * 16) + 3, ((zx1 + 1) * 16) - 4); y = y.clamp((zy0 * 16) + 2, ((zy1 + 1) * 16) - 4)
      pts << [x, y]
    end
    draw_bolt(@bolts.bitmap, pts.map { |px, py| [((px - (gx * 16)).to_i * 2), ((py - (gy * 16)).to_i * 2)] })
  end

  # un rayo por sus puntos (px de su bitmap, de 2 en 2 como el arte): su halo, el nucleo y chispas en la punta (tambien los de la
  # maquina de la tortura: tortura.rb)
  def draw_bolt(b, pts)
    [[HALO, 6, -2], [CORE, 2, 0]].each do |c, w, o|
      pts.each_cons(2) do |(ax, ay), (bx, by)|
        n = [(bx - ax).abs, (by - ay).abs, 1].max
        (0..n).each { |i| b.fill_rect((ax + ((bx - ax) * i / n)) / 2 * 2 + o, (ay + ((by - ay) * i / n)) / 2 * 2 + o, w, w, c) }
      end
    end
    ex, ey = pts.last
    6.times { b.fill_rect(ex + (rand(-5..5) * 2), ey + (rand(-5..5) * 2), 2, 2, SPARK) }
  end

  # un rayo en zigzag de (ax, ay) a (bx, by), px de su bitmap (los de la maquina de la tortura y la descarga de un personaje a otro)
  def arc(b, ax, ay, bx, by, j = 4)
    n = rand(5..8)
    pts = [[ax, ay]] + (1..n).map { |k| [ax + ((bx - ax) * k / n) + rand(-j..j), ay + ((by - ay) * k / n) + rand(-j..j)] }
    draw_bolt(b, pts.map { |x, y| [x.round / 2 * 2, y.round / 2 * 2] })
  end

  # una descarga de un personaje a otro (el Pokemon electrico sobre Raven: raven.rb): rayos de el al cuerpo del otro, que tiembla, con
  # destellos, su sonido y el mando a sacudidas (como la tortura). Espera a que acabe
  def discharge(from, to, secs = 1.2)
    spr = Sprite.new(Spriteset_Map.viewport); spr.bitmap = Bitmap.new(Graphics.width, Graphics.height); spr.z = 3000
    pbSEPlay("Anim/PRSFX- Discharge", 80); $game_screen.start_shake(2, 25, (secs * 20).round)
    t0 = System.uptime; nxt = 0
    while (t = System.uptime) - t0 < secs
      if t >= nxt
        nxt = t + 0.08; spr.bitmap.clear; to.x_offset = rand(-2..2)
        $game_screen.start_flash(Color.new(200, 225, 255, rand(60..140)), rand(2..4)); MGRumble.pulse(300, rand(0.6..1.0))
        rand(2..3).times { arc(spr.bitmap, from.screen_x + rand(-6..6), from.screen_y - 18 + rand(-6..6), to.screen_x + rand(-12..12), to.screen_y - 26 + rand(-14..14), 6) }
      end
      Graphics.update; Input.update; pbUpdateSceneMap
    end
  ensure
    to.x_offset = 0; MGRumble.stop; spr.bitmap.dispose; spr.dispose
  end

  def dispose
    return if !@glow
    @glow.flatten.each(&:dispose); @bolts.bitmap.dispose; @bolts.dispose
    @glow = @bolts = nil
  end
end

# El recorrido del Pokemon: se le maneja a el (el charset de Snake pasa a su seguidor, Followers/<especie>) y Snake se queda quieto donde
# estaba, o donde se le diga (el evento STAND, con su charset). En la llave de alto voltaje (sus eventos llaman a MGPokeRun.panel) la revienta
# y se vuelve a Snake. Tambien en el duelo con Sniper Wolf (duelo_wolf.rb, con sus propios botones)
module MGPokeRun
  STAND = { 95 => 106, 99 => 28, 122 => 32 }                           # mapa => evento que hace de Snake mientras espera
  BOUNDS = { 99 => [5, 14, 22, 37] }                                    # (hasta donde puede ir el Pokemon: en el Pasillo, la carretera
  #                                                                       hasta su final, sin subir a la torre ni bajar al campo de minas)
  module_function

  def active? = !$PokemonGlobal&.mg_pokerun.nil?
  def snake_pos = (r = $PokemonGlobal.mg_pokerun) && [r[:x], r[:y]]
  def stand = (id = STAND[$game_map.map_id]) && $game_map.events[id]
  def pokemon = (r = $PokemonGlobal&.mg_pokerun) && $player.party.find { |pk| pk.personalID == r[:pid] }   # (el que se maneja)

  # le dan al que se maneja (Raven, Wolf): como a Snake, todo el equipo pierde frac (el autor); si el cae (o ya estaba debilitado: puede ir
  # asi, como con las MO), se dice. true si ya no puede seguir (quien le da decide: que vuelva o el GAME OVER)
  def hurt(frac, pk = pokemon)
    return false if !pk
    was = pk.fainted?
    pbMGHurtParty(frac, true)
    return false if !pk.fainted?
    pbMessage(was ? _INTL("¡{1} no puede más y vuelve con Snake!", pk.name) : _INTL("¡{1} se ha debilitado!", pk.name))
    true
  end

  # desde la casilla de antes de la rejilla (mirando hacia ella), con el boton A; o despues de pisarla
  def offer
    pk = MGElectric.runner or return
    return if !pbConfirmMessage(_INTL("¿Quieres que {1} cruce el pasillo? Aguanta la electricidad.", pk.name))
    pbHiddenMoveAnimation(pk)                                            # (como una MO de Pokemon: el fondo de BW del kit, en el verde del codec)
    start(pk)
  end
  def at_edge?
    return false if !MGElectric.on? || active? || !MGElectric.runner || MGElectric.inside?($game_player.x, $game_player.y)
    MGElectric.inside?($game_player.x + { 4 => -1, 6 => 1 }.fetch($game_player.direction, 0), $game_player.y + { 8 => -1, 2 => 1 }.fetch($game_player.direction, 0))
  end

  # cada fotograma: los botones (A desde el borde de la rejilla, con su aviso sobre Snake: MGAction; B, volver) y el aviso de abajo, como el
  # de accion (el boton y el texto, sin fondo)
  def update
    return if MGWolfDuel.here?                                          # (el duelo con Wolf lleva sus botones y avisos: duelo_wolf.rb)
    free = !$game_system.map_interpreter.running? && !$game_temp.message_window_showing && !$game_temp.in_menu && !$game_temp.in_mini_update && !$game_player.moving? && !MGCodec.busy?
    panel = active? && MGAction.events_in_front.any? { |e| e.name == "Llave de alto voltaje" }
    hint(!active? || $game_temp.message_window_showing || $game_system.map_interpreter.running? ? nil : panel ? ["boton_a", _INTL("Destruir la llave de alto voltaje")] : MGRaven.close? ? ["boton_a", _INTL("Soltar una descarga")] : ["boton_b", _INTL("Volver con Snake")])
    return if !free
    if active? && Input.trigger?(Input::BACK)
      pbMessage(_INTL("{1} vuelve con Snake.", $PokemonGlobal.mg_pokerun[:name])); finish
    elsif !active? && at_edge? && Input.trigger?(Input::USE)
      offer
    end
  end

  def hint(h) = ((@hinted = !!h; MGHint.show(h)) if h || @hinted)     # (el aviso de abajo, accion.rb; solo quita el suyo, no el de otros: la tortura...)

  # una camara de vigilancia del recorrido lo ha visto (las torretas de MGS1: camaras.rb, sin hacer dano): vuelve con Snake y el recorrido, otra vez
  def caught
    pbSEPlay("MGS alert")
    pbMessage(_INTL("¡Una cámara de vigilancia ha visto a {1}!", $PokemonGlobal.mg_pokerun[:name]))
    pbMessage(_INTL("{1} vuelve con Snake.", $PokemonGlobal.mg_pokerun[:name])); finish
  end

  def start(pk, wait_at = nil, at: nil)                                 # (wait_at: [x, y, direccion] donde espera Snake, que va andando, sin
    p = $game_player                                                      #   parar la partida; si no, donde esta. at: donde sale el Pokemon)
    p.set_movement_type(:walking_stopped)                                 # (su charset de pie, el que se queda esperando)
    sx, sy, sd = wait_at || [p.x, p.y, p.direction]
    $PokemonGlobal.mg_pokerun = { x: sx, y: sy, dir: sd, charset: p.character_name, name: pk.name,
                                  species: pk.species, form: pk.form, pid: pk.personalID }
    if (e = stand)
      e.moveto(p.x, p.y); e.instance_variable_set(:@character_name, p.character_name); e.direction = p.direction
      e.through = false; e.opacity = 255
      MGDetour.run(e, sx, sy, 3, face: sd) if [sx, sy] != [p.x, p.y]      # (andando, como Snake: 3; 4 es correr)
    end
    p.instance_variable_set(:@charsetData, nil); p.mg_set_crouch(false)  # (el Pokemon, de pie)
    pbSEPlay("Battle recall"); pk.play_cry rescue nil                    # (sale de su Poke Ball ahi, o una casilla por delante de Snake, o al lado)
    return p.moveto(*at) if at
    d = [p.direction, 4, 6, 8, 2].find { |k| p.passable?(p.x, p.y, k) } or return   # (con su zona: MGPokeRun::BOUNDS)
    p.moveto(p.x + { 4 => -1, 6 => 1 }.fetch(d, 0), p.y + { 8 => -1, 2 => 1 }.fetch(d, 0))
  end

  def charset(r = $PokemonGlobal.mg_pokerun)                              # (r: su especie y forma; tambien el que dispara con Raven)
    name = "Followers/#{r[:species]}#{r[:form] > 0 ? "_#{r[:form]}" : ""}"
    pbResolveBitmap("Graphics/Characters/#{name}") ? name : "Followers/#{r[:species]}"
  end

  def finish
    r = $PokemonGlobal.mg_pokerun or return
    pbSEPlay("Battle recall")
    pbFadeOutIn do
      $PokemonGlobal.mg_pokerun = nil
      p = $game_player; p.moveto(r[:x], r[:y]); p.direction = r[:dir]
      p.instance_variable_set(:@charsetData, nil); p.set_movement_type(:walking_stopped)
      if (e = stand) then e.moveto(0, 0); e.instance_variable_set(:@character_name, ""); e.through = true; end
      $game_map.need_refresh = true
    end
  end

  # al acabar (una escena): Snake va andando hasta (x, y) (o al lado, si el Pokemon esta ahi), le mira y le devuelve a su Poke Ball; se
  # vuelve a manejar a Snake, sin fundido
  def collect(x, y)
    r = $PokemonGlobal.mg_pokerun or return
    e = stand or return finish
    p = $game_player
    y += 1 if [p.x, p.y] == [x, y]
    MGDetour.walk(e, x, y, 3)                                             # (andando, no corriendo)
    e.turn_toward_player
    pbSEPlay("Battle recall")
    $PokemonGlobal.mg_pokerun = nil
    p.moveto(e.x, e.y); p.direction = e.direction
    p.instance_variable_set(:@charsetData, nil); p.set_movement_type(:walking_stopped)
    e.moveto(0, 0); e.instance_variable_set(:@character_name, ""); e.through = true
    $game_map.need_refresh = true
  end

  # la llave de alto voltaje (sus eventos): el Pokemon la revienta; Snake, ya rota, la ve
  def panel
    if $game_switches[MGElectric::SW_OFF]
      pbMessage(_INTL("La llave de alto voltaje está destrozada. El suelo del pasillo ya no tiene corriente."))
    elsif active?
      name = $PokemonGlobal.mg_pokerun[:name]
      pbSEPlay("Battle damage super"); $game_screen.start_flash(Color.new(255, 235, 120, 220), 12); $game_screen.start_shake(5, 10, 10)
      MGCurrent.hold                                                       # (sigue encendida hasta el apagado)
      $game_switches[MGElectric::SW_OFF] = true                            # (primero se ve: la consola reventada y echando chispas)
      MGTiles.apply_story($game_map); $game_map.refresh
      pbWait(0.8)
      pbMessage(_INTL("¡{1} ha soltado una descarga sobre la llave de alto voltaje y la ha reventado!", name))
      MGCurrent.shutdown                                                   # (la corriente se va apagando, hasta donde espera Snake)
      pbMessage(_INTL("El suelo del pasillo ya no tiene corriente."))
      finish
    else
      pbMessage(_INTL("Es la llave de alto voltaje: da corriente al suelo del pasillo."))
    end
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_pokerun                                              # el recorrido del Pokemon por el pasillo electrificado (MGPokeRun)
end

# mientras se maneja al Pokemon, el veneno no cuenta sus pasos (Essentials: :poison_party)
_mg_poison = EventHandlers.class_variable_get(:@@events)[:on_player_step_taken_can_transfer]&.instance_variable_get(:@callbacks)&.[](:poison_party)
if _mg_poison
  EventHandlers.remove(:on_player_step_taken_can_transfer, :poison_party)
  EventHandlers.add(:on_player_step_taken_can_transfer, :poison_party, proc { |handled| _mg_poison.call(handled) if !MGPokeRun.active? })
end

# mientras se maneja al Pokemon, no recoge objetos (en el duelo con Wolf, el boton A saca la mira)
alias __mg_pokerun_pbItemBall pbItemBall unless defined?(__mg_pokerun_pbItemBall)
def pbItemBall(item, quantity = 1) = MGPokeRun.active? ? false : __mg_pokerun_pbItemBall(item, quantity)

class Scene_Map
  alias __mg_pokerun_update_spritesets updateSpritesets unless method_defined?(:__mg_pokerun_update_spritesets) || private_method_defined?(:__mg_pokerun_update_spritesets)
  def updateSpritesets(*args)
    __mg_pokerun_update_spritesets(*args)
    MGPokeRun.update
    MGCurrent.draw
  end
end

class Game_Player
  alias __mg_pokerun_passable? passable? unless method_defined?(:__mg_pokerun_passable?) || private_method_defined?(:__mg_pokerun_passable?)
  def passable?(x, y, d, strict = false)                                # (el Pokemon, dentro de su zona: MGPokeRun::BOUNDS)
    if MGPokeRun.active? && (b = MGPokeRun::BOUNDS[$game_map.map_id])
      nx = x + (d == 6 ? 1 : d == 4 ? -1 : 0); ny = y + (d == 2 ? 1 : d == 8 ? -1 : 0)
      return false if !nx.between?(b[0], b[2]) || !ny.between?(b[1], b[3])
    end
    __mg_pokerun_passable?(x, y, d, strict)
  end

  alias __mg_pokerun_set_movement_type set_movement_type unless method_defined?(:__mg_pokerun_set_movement_type) || private_method_defined?(:__mg_pokerun_set_movement_type)
  def set_movement_type(type)
    __mg_pokerun_set_movement_type(type)
    @character_name = MGPokeRun.charset if MGPokeRun.active?             # (se maneja al Pokemon: su charset, ande o este quieto)
  end
end
