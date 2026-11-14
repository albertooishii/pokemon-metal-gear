#===============================================================================
# Pokemon Metal Gear: la caza de Sniper Wolf en el campo nevado (MGS1, cap. 20; "Wolf utiliza los arboles para esconderse"). Al llegar se
# anda libre; a los FIRST_STEPS pasos (desde la altura de las vigas), el primer disparo (first_shot, por su mira, y la llamada de Otacon: tools/campo_events.rb). Wolf, escondida tras un pino con su Inteleon al lado (su francotirador, el del Pasillo),
# apunta con su mira laser y busca a Snake; si le tiene al descubierto (sin nada entre los dos que no se pise: un pino, una loma, una
# caseta, el camion...), el punto rojo se le queda encima (el de MGWolf, wolf.rb) y el Inteleon dispara (Disparo Certero): cada disparo
# quita 1/6 de los PS de todo el equipo; sin nadie en pie, GAME OVER y otra vez desde la puerta de la torre. Los dos se ven tras su pino
# (los tapa en parte) y, de cerca, su vaho; con las Gafas termicas, ademas, el haz de la mira y ellos, en rojo, a traves del pino (sin las
# gafas, del laser solo se ve el punto: sobre Snake o, a cubierto, buscandole por el suelo). Hay que llegar a su lado y golpearla con el boton A (como al Ninja: el aviso abajo, MGHint;
# le baja la vida); de cerca (CLOSE) ya no dispara. Golpeada, huye lejos, a otro escondite de la otra mitad del recinto (HIDES, tras los
# pinos: de arriba abajo y al reves), con el Inteleon corriendo detras, dejando huellas (sin parar la partida: se la puede seguir); tambien
# tras disparar (un disparo por arbol) y si Snake tarda en llegar (RELOCATE). Seis arboles como mucho (TREES): con los HITS golpes se queda
# sin vida y, si no, se le acaban los arboles; en negro, acorralada ante la puerta de la base (CORNER), Snake delante: el combate (el
# evento "Caza", su pagina A), con sus Pokemon tocados por los golpes que lleve (con los seis, a la mitad, como los del Ninja).
# Arriba, las barras de MGS1: la vida del equipo y la de Wolf. Duel; las puertas, bloqueadas (MGBossLock); sin salvajes (MGWild).
#===============================================================================
module MGWolfHunt
  MAP, WOLF_EV, HUNT_EV, MATE_EV = 110, 40, 41, 43     # (MATE: su Inteleon)
  SIDE = 1                                        # (el Inteleon, a su derecha)
  START, CORNER, FACE = [42, 15], [48, 13], [48, 15]   # el primer escondite (tras su pino, donde esta en MGS1); al final, acorralada ante
  #                                                   la puerta de la base, donde despues cae, y Snake delante, donde esta en su muerte
  #                                                   (tools/campo_events.rb: fall y snake_at)
  NORTH = 21                                      # (las filas de encima: la mitad de arriba del recinto; las demas, la de abajo)
  HIDES = [[13, 17], [16, 17], [19, 17], [24, 17], [27, 18], [30, 16], [46, 16], [49, 17], [52, 16], [50, 29], [52, 29], [24, 26], [27, 26],
           [30, 26], [33, 26], [39, 26], [42, 26], [45, 26], [48, 26], [51, 26], [34, 32], [41, 32], [44, 32], [47, 32], [50, 32]]
           .map { |x, y| [x, y - 1] }                   # los demas: tras los pinos del recinto (tools/blocks/campo_blocks.py PINES), en su copa
  HITS = 6                                        # golpes hasta dejarla sin vida (y, despues, el combate)
  TREES = 6                                       # arboles (escondites) como mucho: deja cada uno al golpearla, al disparar o si Snake tarda;
  #                                                 sin mas, acorralada (el combate, con sus Pokemon tocados por los golpes que lleve)
  RELOCATE = 20.0..30.0                           # si Snake no llega en ese rato, se cambia de escondite
  LONG_RUN = 20                                   # (segundos como mucho corriendo: si se atasca, aparece en su escondite)
  SW_ON, SW_DONE = 229, 230                       # la caza (desde la escena de entrada); Wolf, vencida y su muerte vista
  AIM = 1.1..1.5                                  # segundos con el punto encima antes del disparo (al azar: nunca igual; andando, al WALK_AIM
  WALK_AIM = 0.8                                  #   de rapido: le cuesta algo mas seguirle); un disparo por arbol
  RELOAD = 2.2..3.2                               # al empezar, sin apuntar
  SETTLE = 1.0..1.6                               # al llegar a un escondite, lo que tarda en ponerse a apuntar
  CLOSE = 2                                       # a esa distancia (casillas, la mayor de las dos), ya no dispara: se esconde
  NEAR = 5                                        # de cerca, se le ve el vaho
  HIT = 1.0 / 6
  FIRST_STEPS = 10                                # pasos por el campo hasta el primer disparo, contados desde la altura de las vigas para arriba
  FIRST_ROW = 33                                  #   (la de arriba de la estructura de la Torre B: tools/blocks/campo_blocks.py BEAMS)
  BEAM = Color.new(255, 50, 40, 110)              # el haz de la mira, en la ventisca
  module_function

  def now = System.uptime
  def here? = $game_map&.map_id == MAP
  def active? = here? && !@stage.nil? && $game_switches[SW_ON] && !$game_switches[SW_DONE]
  def stage = @stage || 0                                                    # (los golpes que lleva)
  def cornered? = wounded? || @trees.to_i >= TREES                        # (sin vida o sin mas arboles)
  def wounded? = stage >= HITS
  def wolf = $game_map.events[WOLF_EV]
  def mate = $game_map.events[MATE_EV]
  def pair = [wolf, mate]
  def mate_at(c) = [c[0] + SIDE, c[1]]

  # empieza (o vuelve a empezar, tras un GAME OVER): Wolf en su primer escondite
  def start
    @stage = 0; @trees = 1; @busy = false; @run = nil; @t0 = nil
    pair.zip([START, mate_at(START)]).each { |e, c| e.moveto(*c); e.turn_down; e.mg_prints = true }
    pbBGMPlay("Duel")
    bars
    MGIntro.instructions(["Sniper Wolf se esconde en el campo nevado y te dispara.", "Encuéntrala y golpéala con el botón A."])
    @next = now + rand(RELOAD); @leave = now + rand(RELOCATE)                # (desde que se cierran las instrucciones)
  end

  # otro escondite, lejos: en la otra mitad del recinto (de arriba abajo y al reves), libre y de los mas apartados de Snake
  def new_hide
    p = $game_player; w = wolf; north = w.y < NORTH
    ok = HIDES.select { |c| (c[1] < NORTH) != north &&
                            [c, mate_at(c)].all? { |x, y| $game_map.passable?(x, y, 0) && $game_map.events.values.none? { |e| e != w && e != mate && e.x == x && e.y == y && !e.through } } }
    ok = HIDES.reject { |c| c == [w.x, w.y] } if ok.empty?
    ok.max_by(4) { |x, y| Math.hypot(x - p.x, y - p.y) }.sample
  end

  # al montar el mapa (entrar, GAME OVER, cargar partida): si la caza sigue, vuelve a empezar (la pagina de la Caza que la empieza)
  def reset
    @stage = nil; @busy = false; @run = nil; @steps = 0; stop_fx
    k = [MAP, HUNT_EV]
    $game_self_switches[k + ["A"]] = false if $game_switches[SW_ON] && !$game_switches[SW_DONE] && !$game_self_switches[k + ["E"]]
  end

  def finish = (@stage = nil; stop_fx)                                       # (vencida: se acaba)

  def bars = (@bars ||= MGBars.new).boss(active?, "WOLF", 1 - (stage / HITS.to_f))   # (barras.rb)

  def stop_fx
    MGWolf.hide_dot; @beam.visible = false if @beam && !@beam.disposed?
    @bars&.hide; MGHint.show(nil) if @hint; @hint = false
  end

  # al lado de ella o de su Inteleon (y quieto): se la puede golpear con A (como al Ninja): le baja la vida y huye (o, sin vida, el combate)
  def target?
    p = $game_player
    !@run && !p.moving? && pair.any? { |e| (p.x - e.x).abs <= 1 && (p.y - e.y).abs <= 1 }
  end
  def catch
    return if @busy || !target?
    w = wolf; p = $game_player
    p.turn_generic(w.x > p.x ? 6 : w.x < p.x ? 4 : w.y > p.y ? 2 : 8)
    pbSEPlay("Battle damage super"); $game_screen.start_shake(4, 10, 6); MGRumble.pulse(200, 0.6)
    @stage += 1; bars
    found
  end

  # lo que tapa: lo que no se pisa en ninguna direccion (pinos, casetas, edificios, el camion, muros; no la hierba ni las vigas) y las lomas
  # (se saltan hacia abajo, como en Pokemon)
  def solid?(x, y) = [2, 4, 6, 8].none? { |d| $game_map.passable?(x, y, d) } || $game_map.terrain_tag(x, y).ledge
  # la primera casilla que tapa en la linea de Wolf a (x, y), sin contar su propio pino (lo de su lado); nil: al descubierto
  def cover(x, y)
    w = wolf; dx, dy = x - w.x, y - w.y; n = [dx.abs, dy.abs].max
    (1...n).each do |i|
      cx, cy = w.x + (dx * i / n.to_f).round, w.y + (dy * i / n.to_f).round
      next if (cx - w.x).abs <= 1 && (cy - w.y).abs <= 1
      return [cx, cy] if solid?(cx, cy)
    end
    nil
  end

  # el haz: de su mira (a la altura del pecho) hasta (sx, sy), en px de la pantalla
  def beam(sx, sy)
    if !@beam || @beam.disposed?
      vp = ($scene.spriteset.viewport1 rescue nil) || Spriteset_Map.viewport
      @beam = Sprite.new(vp); @beam.bitmap = Bitmap.new(1, 2); @beam.bitmap.fill_rect(0, 0, 1, 2, BEAM); @beam.oy = 1; @beam.z = 998
    end
    w = wolf; x0, y0 = w.screen_x + 4, w.screen_y - 22
    @beam.x, @beam.y = x0, y0; @beam.zoom_x = Math.hypot(sx - x0, sy - y0)
    @beam.angle = -Math.atan2(sy - y0, sx - x0) * 180 / Math::PI; @beam.visible = MGMines.goggles?   # (solo con las Gafas termicas)
  end

  def breath
    return if (@puff || 0) > now
    @puff = now + 1.2 + (rand * 0.8)
    w = wolf; dx, dy = MGBreath::MOUTH[w.direction]
    MGPuffs.add(w.screen_x + dx + ($game_map.display_x / Game_Map::X_SUBPIXELS), w.screen_y + dy + ($game_map.display_y / Game_Map::Y_SUBPIXELS),
                rise: 13, life: 1.3, drift: (rand < 0.5 ? -1 : 1) * 14, bmp: MGLift.puff_bitmap, zoom: [1.0, 2.5])
  end

  def update
    return if !here? || @stage.nil?
    return stop_fx if !active?
    w = wolf; p = $game_player
    goggles = MGMines.goggles?
    pair.each { |e| e.instance_variable_set(:@always_on_top, goggles) }     # (con las Gafas termicas, se los ve a traves del pino)
    bars
    idle = !@busy && !pbMapInterpreterRunning? && !$game_temp.message_window_showing && !$game_temp.in_menu
    (MGHint.show(idle && target? ? ["boton_a", _INTL("Golpear")] : nil); @hint = true)
    return running if @run
    return MGWolf.hide_dot if !idle
    pair.each { |e| e.turn_toward_player if !e.moving? }                   # (los dos, siempre mirando hacia Snake)
    return relocate if now >= (@leave || now + 1)                           # (si Snake no llega a tiempo, se cambia de sitio)
    dist = [(p.x - w.x).abs, (p.y - w.y).abs].max
    breath if dist <= NEAR
    return (@t0 = nil; MGWolf.hide_dot; @beam.visible = false if @beam && !@beam.disposed?) if dist <= CLOSE || now < (@next || 0)
    if (c = cover(p.x, p.y))                                                # a cubierto: el punto le busca por el suelo, al pie de lo que le
      @t0 = nil                                                             #   tapa (y el haz, con las gafas); no dispara
      sx, sy = MGMoveAnim.tile_screen(*c)
      tx, ty = sx + (Math.sin(now * 2.3) * 9).round, sy - 16 + (Math.cos(now * 1.7) * 5).round
      MGWolf.place_at(tx, ty)
      return beam(tx, ty)
    end
    @t0 ||= now; @aim ||= rand(AIM)                                         # al descubierto: el punto se le pone encima y, al rato, el disparo
    @t0 += Graphics.delta * (1 - WALK_AIM) if p.moving?                    # (andando, algo mas despacio)
    k = (now - @t0) / @aim
    MGWolf.place(p, (1 - Math.cos(k * Math::PI * 4)) / 2)
    beam(p.screen_x, p.screen_y - 18)
    shoot if k >= 1
  end

  # al llegar, se anda libre: a los FIRST_STEPS pasos desde la altura de las vigas para arriba, la escena del primer disparo (la pagina de
  # la Caza sin interruptor)
  def step
    return if !here? || $game_switches[SW_ON] || pbMapInterpreterRunning? || $game_player.y > FIRST_ROW
    @steps = (@steps || 0) + 1
    $game_map.events[HUNT_EV].start if @steps >= FIRST_STEPS
  end

  # el primer disparo (como en MGS1), todo por la mira de Wolf, de cerca (ZOOM): la mira busca a Snake y se le queda en el pecho, con el
  # punto rojo del laser; el disparo, Snake cae al suelo y se levanta. Cada fotograma, la pantalla sin la mira (snap_to_bitmap),
  # ampliada alrededor de el
  ZOOM = 2.5
  AIM_SECS, DOWN_SECS, UP_SECS = 2.6, 1.3, 0.9                             # (apunta; tirado; ya de pie, aun en la mira)
  def first_shot(ch)
    secs = AIM_SECS + DOWN_SECS + UP_SECS
    w, h = Graphics.width, Graphics.height
    vp = Viewport.new(0, 0, w, h); vp.z = 5058; view = Sprite.new(vp); view.zoom_x = view.zoom_y = ZOOM; view.x = w / 2; view.y = h / 2
    sv = Viewport.new(0, 0, w, h); sv.z = 5060; scope = Sprite.new(sv); scope.bitmap = MGWolfDuel.scope_bitmap; scope.x = -w / 2; scope.y = -h / 2
    dot = Sprite.new(sv); dot.bitmap = MGWolf.dot.bitmap; dot.ox = dot.oy = 4; dot.zoom_x = dot.zoom_y = 2
    MGWolf.hide_dot; dir0 = ch.direction; ch.turn_down                       # (por su mira, Wolf, que esta delante de el, le ve de frente)
    pbSEPlay("GUI sel cursor", 60, 60)                                      # (el clic de la mira)
    t0 = now; fired = up = false
    loop do
      e = now - t0; k = [e / AIM_SECS, 1].min
      break if e >= secs
      (fired = true; fire(false); ch.mg_set_crouch(true); pbSEPlay("Battle damage super")) if !fired && e >= AIM_SECS   # (el disparo: cae)
      (up = true; ch.mg_set_crouch(false); ch.turn_down) if !up && e >= AIM_SECS + DOWN_SECS                          # (y se levanta)
      drift = [1 - (k * 1.6), 0].max                                         # (la mira llega de arriba a la izquierda y se fija)
      tx = ch.screen_x + (-46 * drift) + (Math.sin(now * 3.1) * 2 * drift); ty = ch.screen_y - 24 + (-30 * drift) + (Math.cos(now * 2.3) * 2 * drift)
      vp.visible = sv.visible = false; snap = Graphics.snap_to_bitmap; vp.visible = sv.visible = true
      view.bitmap&.dispose; view.bitmap = snap; view.ox = tx; view.oy = ty
      bob = k < 0.6 ? (1 - Math.cos(k / 0.6 * Math::PI * 3)) / 2 : 0.55    # (el punto le recorre y se queda en el corazon)
      dot.visible = !fired
      dot.x = w / 2 + ((ch.screen_x - tx) * ZOOM) + rand(-1..1); dot.y = h / 2 + ((ch.screen_y - 30 + (14 * bob) - ty) * ZOOM) + rand(-1..1)
      Graphics.update; Input.update; pbUpdateSceneMap
    end
  ensure
    ch.send(:"turn_#{{ 2 => "down", 4 => "left", 6 => "right", 8 => "up" }[dir0]}") if dir0
    view&.bitmap&.dispose; [view, scope, dot].each { |s| s&.dispose }; scope&.bitmap&.dispose
    vp&.dispose; sv&.dispose
  end

  # un disparo (del Inteleon, sin la animacion del movimiento: el autor, se veia raro): su estampido con el eco del campo y el golpe en el equipo
  def fire(lethal) = (pbSEPlay("MGS disparo", 85); pbMGHurtParty(HIT, lethal))

  def shoot                                                                   # (y se va al siguiente arbol)
    @t0 = @aim = nil
    fire(true)
    return lost if $player.able_pokemon_count == 0
    move_on
  end

  def lost                                                                    # sin nadie en pie: GAME OVER (al continuar, otra vez la caza)
    @stage = nil; stop_fx
    pbStartOver(true)
  end

  # golpeada (o sin mas arboles): el evento de la Caza (huye o, acorralada, el combate)
  def found
    @busy = true; MGWolf.hide_dot; @beam.visible = false if @beam && !@beam.disposed?; MGHint.show(nil)
    $game_map.events[HUNT_EV].start
  end

  # golpeada, se deja ver, mira a Snake y se va corriendo, lejos, a otro escondite, el Inteleon detras
  def flee
    pair.each { |e| e.instance_variable_set(:@always_on_top, false); e.turn_toward_player }
    MGScene.alert(WOLF_EV, MATE_EV); pbWait(0.5)
    run_to(new_hide)
  ensure
    @busy = false
  end

  # tras disparar o si Snake no llega: al siguiente arbol o, sin mas, acorralada (el evento de la Caza: el combate)
  def move_on = cornered? ? found : run_to(new_hide)
  def relocate = move_on

  # a su escondite, por su ruta (MGDetour.run: asi dejan las huellas, huellas.rb), el Inteleon un momento despues; sin parar la partida
  def run_to(c)
    @run = [c, mate_at(c)]; @run_t = now; @mate_go = now + 0.3; @trees += 1
    MGWolf.hide_dot; @beam.visible = false if @beam && !@beam.disposed?
    pair.each { |e| e.instance_variable_set(:@always_on_top, false); MGFootprints.fade(e) }   # (su rastro de antes se va borrando)
    MGDetour.run(wolf, *@run[0], 5, face: 2)
  end

  # corriendo: se los ve (y no dispara); al llegar (o si se atasca, LONG_RUN), escondidos otra vez
  def running
    MGWolf.hide_dot
    (MGDetour.run(mate, *@run[1], 5, face: 2); @mate_go = nil) if @mate_go && now >= @mate_go
    return if (@mate_go || pair.any?(&:move_route_forcing)) && now - @run_t < LONG_RUN
    pair.zip(@run).each { |e, c| (e.force_move_route(MGDetour.route([RPG::MoveCommand.new(38)], false)); e.moveto(*c); e.turn_down) if [e.x, e.y] != c }
    @run = nil; @t0 = @aim = nil; @next = now + rand(SETTLE); @leave = now + rand(RELOCATE)
  end

  # sin vida: se acaba la caza y, en negro (fundido.rb vuelve solo), acorralada ante la puerta de la base con su Inteleon, y Snake delante;
  # se miran (despues, el combate)
  def face_off
    stop_fx; @run = nil
    MGFade.fade_out
    pair.zip([CORNER, mate_at(CORNER)]).each { |e, c| e.instance_variable_set(:@always_on_top, false); e.moveto(*c); e.turn_down }
    p = $game_player; p.moveto(*FACE); p.turn_up; p.center(*FACE)
  end
end

EventHandlers.add(:on_player_step_taken, :mg_wolf_first_shot, proc { MGWolfHunt.step })

# ganado el combate, se vuelve al mapa ya en negro (su muerte empieza en negro: sin verla de pie un momento)
EventHandlers.add(:on_end_battle, :mg_wolf_black,
  proc { |outcome, _can_lose|
    $game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 0) if outcome == 1 && MGWolfHunt.active? && MGWolfHunt.cornered?
  })

# sus Pokemon, tocados por los golpes de la caza (como los del Ninja, ninja.rb): sin vida ella, a la mitad
EventHandlers.add(:on_trainer_load, :mg_wolf_hits,
  proc { |tr|
    next if !tr || tr.trainer_type != :SNIPERWOLF || MGWolfHunt.stage <= 0
    tr.party.each { |pk| pk.hp = pk.totalhp - (pk.totalhp * MGWolfHunt.stage / (MGWolfHunt::HITS * 2)) }
  })

class Game_Map
  alias __mg_hunt_setup setup unless method_defined?(:__mg_hunt_setup) || private_method_defined?(:__mg_hunt_setup)
  def setup(map_id)
    MGWolfHunt.reset if map_id == MGWolfHunt::MAP
    __mg_hunt_setup(map_id)
  end
end

class Game_Player
  alias __mg_hunt_update update unless method_defined?(:__mg_hunt_update) || private_method_defined?(:__mg_hunt_update)
  def update
    MGWolfHunt.catch if Input.trigger?(Input::USE) && MGWolfHunt.active? && !pbMapInterpreterRunning?
    __mg_hunt_update
  end
end

class Scene_Map
  alias __mg_hunt_update_spritesets updateSpritesets unless method_defined?(:__mg_hunt_update_spritesets) || private_method_defined?(:__mg_hunt_update_spritesets)
  def updateSpritesets(*args)
    __mg_hunt_update_spritesets(*args)
    MGWolfHunt.update
  end
end
