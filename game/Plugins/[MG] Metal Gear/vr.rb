#===============================================================================
# Las VR Missions (posjuego; docs/ideas.md, reglas tal cual: el autor): la torre de combates del simulador de Otacon. Se entra por la
# capsula de su laboratorio (tools/lab_events.rb) a la recepcion (LOBBY, tools/vr.rb): alli Otacon, en el mostrador, da a elegir la
# modalidad y enciende la plataforma a la sala de combate (ROOM), donde cada rival baja en la suya por el haz de luz (plataformas, no
# puertas: el autor).
# Una mezcla de Liga y Torre Batalla (el autor, 30-nov-2026): 4 ligas de 5 combates (LEAGUE), con el campeon de cada una al final, que se
# van abriendo una tras otra; con el equipo de Snake tal cual (gana experiencia y dinero) y la mochila; entre combates no se cura: antes de
# cada uno, Otacon deja abrir la mochila. Ganar un combate: su marca (turnos y Pokemon caidos), su rango y sus placas, y seguir o volver a
# la recepcion (se guarda el combate). Perder: GAME OVER y la liga, desde el principio. Ganada una liga: el Salon de la Fama y una ofrenda
# de los legendarios de la isla Akun a elegir entre las que falten (MGGuarida.reward). Ganadas las cuatro, la torre queda superada.
# Los combates, los entrenadores VR_* de tools/pbs.rb (VR_FLOORS, en su orden; sus niveles, VR_LEVELS). El ultimo, Rojo, en su cima
# (summit: la sala se convierte en ella).
# La vuelta dificil (el autor), superadas las cuatro ligas: como la Torre Batalla, los 20 seguidos, con copias del equipo a nivel 100 (el
# tuyo no cambia ni gana experiencia), sin la mochila y curado entre combates; los rivales, a nivel 100 (su version 1 de trainers.txt).
# Perder: GAME OVER y vuelta al primero. Cada combate guarda su marca aparte (hbest).
#===============================================================================
module MGVR
  HARD_LEVEL = 100
  LEAGUE = 5                                                            # (combates por liga)
  LEAGUES = ["Kanto y Johto", "Hoenn y Sinnoh", "Teselia", "Los maestros"]
  def self.turns_s(t) = t == 1 ? _INTL("1 turno") : _INTL("{1} turnos", t)
  LOBBY, ROOM = 150, 151                                                # (tools/vr.rb)
  ARRIVE, BACK = [15, 15], [15, 7]                                      # (recepcion: la plataforma de conexion; la de la sala, abajo)
  MARK, RIVAL = [12, 16], 2                                             # (sala: la marca de Snake; el evento del rival, en su plataforma)
  ARENA = 1                                                             # (sala: el evento que lleva los combates, autorun con su A)
  RIVAL_AT = [12, 7]                                                    # (sala: la plataforma del rival, tools/vr.rb)
  SW_CLEARED = 274                                                      # (superadas: el diploma de la recepcion, tools/vr.rb)
  CIMA, ROJO_AT = 152, [22, 9]                                          # (la cima de Rojo, tools/cima.rb: su mapa y Rojo, su evento 1)
  def self.floors                                                       # (los pisos: los entrenadores VR_* de trainers.txt, en su orden, con
    return @floors if @floors                                           #   su sprite de mapa: tools/pbs.rb, VR_FLOORS)
    @floors = []
    GameData::Trainer.each do |t|                                       # (solo los que ya tienen sus dos sprites: los que faltan, al ponerlos)
      next if !t.trainer_type.to_s.start_with?("VR_") || t.version != 0
      next if !pbResolveBitmap("Graphics/Trainers/#{t.trainer_type}") || !pbResolveBitmap("Graphics/Characters/trainer_#{t.trainer_type}")
      @floors << [t.trainer_type, t.real_name, "trainer_#{t.trainer_type}"]
    end
    @floors
  end
  RANKS = [[8, "Big Boss"], [12, "Zoroark"], [17, "Lycanroc"], [24, "Houndoom"], [nil, "Torchic"]]   # los rangos (el autor: como los de
  #                                                                       animales del final de MGS1, con Pokemon; puntos = turnos + 3 por caido)
  # los premios (el autor): placas por piso (las de la tienda de Johnny: 1 en los cinco primeros, una mas cada cinco pisos, y Rojo, 10);
  # superada la torre, en el mostrador, Pokemon especiales que cambia Otacon por placas (sin huevo: el autor) (una vez cada uno; su lista
  # tambien cuenta para la estrella de la Pokedex de la ficha, ficha.rb)
  ROJO_TAGS = 10
  SHOP = [[:PORYGON, 15], [:TYPENULL, 30], [:IRONVALIANT, 50]]        # (los artificiales: Porygon y Tipo: Cero; y Ferropaladin, el del Ninja,
  #                                                                       datos de un Pokemon que aun no existe: los de la Pokedex de Shadow
  #                                                                       Moses que no salen salvajes, docs/pokedex.md. Precios (el autor): con
  #                                                                       una vuelta a la torre, 56 placas, Porygon y Tipo: Cero; Ferropaladin,
  #                                                                       casi otra vuelta)
  SHOP_LEVEL = 50
  # la tienda normal del posjuego (el autor): en el mostrador, lo de una tienda Pokemon, con el dinero de los combates de la isla y del
  # simulador (tienda.rb); en la historia no hay tienda: solo lo que se encuentra
  MART = %i[POKEBALL GREATBALL ULTRABALL POTION SUPERPOTION HYPERPOTION MAXPOTION FULLRESTORE REVIVE
            ANTIDOTE PARALYZEHEAL AWAKENING BURNHEAL ICEHEAL FULLHEAL REPEL SUPERREPEL MAXREPEL]
  module_function

  def state                                                             # (el piso, acotado: si cambia el numero de pisos)
    st = ($PokemonGlobal.mg_vr ||= { floor: 0, best: {}, cleared: false })
    st[:floor] = 0 if st[:floor] >= floors.length
    st[:won] ||= []                                                     # (las ligas ganadas)
    st[:hfloor] = 0 if !st[:hfloor] || st[:hfloor] >= floors.length     # (la vuelta dificil: su combate y sus marcas)
    st[:hbest] ||= {}
    st
  end
  def score(turns, fainted) = turns + 3 * fainted
  def fallen(n) = n == 1 ? _INTL("1 Pokémon caído") : _INTL("{1} Pokémon caídos", n)
  def rank(turns, fainted) = RANKS.find { |lim, _| lim.nil? || score(turns, fainted) <= lim }[1]
  def team = $player.party.reject(&:egg?).first(6)
  def league(i = state[:floor]) = i / LEAGUE
  def open_leagues = (0..[state[:won].max.to_i + (state[:won].empty? ? 0 : 1), floors.length / LEAGUE - 1].min).to_a   # (las ganadas y la
  #                                                                       siguiente)
  def fighting? = !!@fighting
  def last_turns=(n)
    @last_turns = n
  end
  def transfer(map, x, y, dir)                                          # (con el teletransporte de Mew, MGLab.teleport: Snake se va
    MGLab.teleport($game_player)                                        #   parpadeando y, al llegar, aparece igual: arrive)
    state[:tp] = true
    $game_temp.player_new_map_id = map; $game_temp.player_new_x = x; $game_temp.player_new_y = y
    $game_temp.player_new_direction = dir; $game_temp.player_transferring = true
  end
  def arrive
    return if !$PokemonGlobal&.mg_vr&.delete(:tp)
    MGLab.teleport($game_player, false)
  end

  # el laboratorio de Otacon: Snake se tumba en la camilla de la VR (en vertical, a la derecha de Otacon: tools/lab_events.rb) y la onda de
  # neon (morph, como con Rojo) le lleva a la recepcion, ya de pie en su plataforma; al desconectar, la onda le devuelve tumbado a la camilla
  # y se levanta delante de ella
  LAB, BED, OTACON_EV, BED_EV = 96, [16, 4], 40, 46                     # (la camilla, de 2x3: su casilla de arriba a la izquierda; su evento)
  def bed
    return pbMessage(_INTL("Una camilla con unas gafas de realidad virtual. Mejor hablar antes con Otacon.")) if !$game_self_switches[[LAB, OTACON_EV, "A"]]
    return if !pbConfirmMessage(_INTL("¿Te tumbas en la camilla y entras en el simulador?"))
    state[:open] = false
    lie_down(hop: true)                                                 # (de un salto, como al subir al trineo: el autor)
    pbMessage(_INTL("Otacon: Ponte las gafas... Conectando."))
    at = [@lying[0].x, @lying[0].y]
    morph(*@lying_at, LOBBY, *ARRIVE, 2) { get_up(false); aim_player(*at) }   # (en la recepcion, de pie en su plataforma, en el mismo
    MGCam.back(0.8)                                                     #   sitio de la pantalla: el autor; luego, la camara a el)
  end
  def leave
    return if !pbConfirmMessage(_INTL("¿Desconectar y volver al laboratorio?"))
    state[:open] = false
    lx, ly = lab_lying                                                  # (antes, la camara, para que Snake este donde va a estar tumbado)
    MGCam.glide(*player_display(lx, ly), 0.6)
    at = [$game_player.screen_x, $game_player.screen_y - 24]
    morph(*at, LAB, BED[0], BED[1] + 3, 8) { lie_down }                 # (de vuelta, tumbado en la camilla; se baja de un salto delante de
    get_up(hop: true)                                                   #   ella, como al subir: el autor)
  end
  # (el sprite de Snake, de 64x64 px, con su esquina en (sx, sy) de la pantalla: la camara que lo pone ahi, y ponerla)
  def player_display(sx, sy)
    p = $game_player
    [p.real_x - ((sx + 32 - 16) * Game_Map::X_SUBPIXELS), p.real_y - ((sy + 64 - 32) * Game_Map::Y_SUBPIXELS)]
  end
  def aim_player(sx, sy) = ($game_map.display_x, $game_map.display_y = player_display(sx, sy))
  def lab_lying                                                         # (donde se vera tumbado en el laboratorio, con su camara de siempre:
    tx = ((BED[0] * Game_Map::REAL_RES_X) - Game_Player::SCREEN_CENTER_X).clamp(0, (30 - 16) * Game_Map::REAL_RES_X)   #   la de Snake, de pie
    ty = (((BED[1] + 3) * Game_Map::REAL_RES_Y) - Game_Player::SCREEN_CENTER_Y).clamp(0, (18 - 12) * Game_Map::REAL_RES_Y)   #   ante la camilla)
    [((BED[0] + 1) * 32) - 32 - (tx / Game_Map::X_SUBPIXELS), ((BED[1] + 3) * 32) - BED_H + 4 - (ty / Game_Map::Y_SUBPIXELS)]
  end
  # Snake, tumbado boca arriba en la camilla: su grafico de ahora, de frente (el de siempre, mirando hacia arriba), entero encima de ella,
  # con la cabeza en la almohada, y las gafas de la VR solo sobre sus ojos (el autor: Pictures/visor_vr, tools/camilla_vr.py); en la
  # almohada ya no estan (camilla_vr_ocupada); mientras, Snake (el de verdad) no se ve
  BED_H, VISOR = 104, [14, 22]                                          # (la camilla: su alto en px; las gafas, en su fotograma de 64x64: todo en
  #                                                                       px pares, los de un pixel de arte, a la rejilla de la camilla y de Snake)
  # hop: sube de un salto desde donde esta, en arco (como al trineo: MGSled::HOP y HOP_ARC); si no, aparece ya tumbado (al volver de la VR)
  def lie_down(hop: false)
    get_up(false)
    e = $game_map.events[BED_EV] or return
    sx = e.screen_x; top = e.screen_y - BED_H                           # (la camilla en pantalla, con su offset)
    p = $game_player; src = RPG::Cache.character(p.character_name, 0); fw, fh = src.width / 4, src.height / 4
    vp = Spriteset_Map.viewport
    snake = Sprite.new(vp); snake.bitmap = src; snake.z = 2000
    tx, ty = sx - (fw / 2), top + 4                                     # (lo alto de su cabeza, en la almohada)
    if hop
      fx, fy = p.screen_x - (fw / 2), p.screen_y - fh; row = { 2 => 0, 4 => 1, 6 => 2, 8 => 3 }[p.direction]
      snake.src_rect.set(fw, row * fh, fw, fh); snake.x, snake.y = fx, fy; p.transparent = true
      pbSEPlay("Player jump"); t0 = System.uptime
      loop do
        k = [(System.uptime - t0) / MGSled::HOP, 1.0].min
        snake.x = (fx + ((tx - fx) * k)).round; snake.y = (fy + ((ty - fy) * k) - (MGSled::HOP_ARC * 4 * k * (1 - k))).round
        Graphics.update; Input.update; pbUpdateSceneMap
        break if k >= 1
      end
      pbSEPlay("Player fall")
    end
    e.character_name = "camilla_vr_ocupada"
    snake.src_rect.set(0, 0, fw, fh); snake.x, snake.y = tx, ty         # (de frente, quieto)
    visor = Sprite.new(vp); visor.bitmap = RPG::Cache.picture("visor_vr"); visor.z = 2002
    visor.x = snake.x + VISOR[0]; visor.y = snake.y + VISOR[1]
    cable = Sprite.new(vp); cable.bitmap = Bitmap.new(4, [visor.y - top, 2].max); cable.z = 2001   # (el cable, de la cabecera a las gafas,
    cable.bitmap.fill_rect(0, 0, 2, cable.bitmap.height, Color.new(40, 52, 52))                      #   encima de Snake, centrado)
    cable.bitmap.fill_rect(2, 0, 2, cable.bitmap.height, Color.new(36, 128, 122))
    cable.x = sx - 2; cable.y = top
    @lying = [snake, visor, cable]; @lying_at = [sx, top + 40]; @lying_bed = e
    $game_player.transparent = true
    MGLab.pause(0.4)
  end
  def get_up(wait = true, hop: false)
    MGLab.pause(0.5) if wait && @lying
    if hop && @lying                                                    # (de un salto, de la camilla a su casilla, mirando hacia delante)
      snake, *rest = @lying; rest.each { |sp| sp.visible = false }
      @lying_bed.character_name = "camilla_vr" if @lying_bed            # (las gafas, otra vez en la almohada)
      p = $game_player; p.direction = 2; fw, fh = snake.src_rect.width, snake.src_rect.height
      fx, fy = snake.x, snake.y; tx, ty = p.screen_x - (fw / 2), p.screen_y - fh
      snake.src_rect.x = fw; pbSEPlay("Player jump"); t0 = System.uptime
      loop do
        k = [(System.uptime - t0) / MGSled::HOP, 1.0].min
        snake.x = (fx + ((tx - fx) * k)).round; snake.y = (fy + ((ty - fy) * k) - (MGSled::HOP_ARC * 4 * k * (1 - k))).round
        Graphics.update; Input.update; pbUpdateSceneMap
        break if k >= 1
      end
      pbSEPlay("Player fall")
    end
    (@lying || []).each { |sp| sp.bitmap.dispose if sp.bitmap.width == 4; sp.dispose }; @lying = nil
    @lying_bed.character_name = "camilla_vr" if @lying_bed && !@lying_bed.instance_variable_get(:@erased); @lying_bed = nil
    $game_player.transparent = false
  end

  # la recepcion: Otacon, en el mostrador, da a elegir la modalidad (y, superada la torre, sus Pokemon por placas)
  def lobby
    MGMissingno.warn                                                    # (el sujeto 000: missingno.rb)
    loop do
      menu = [[:go, _INTL("Liga {1}: {2} (combate {3})", league + 1, LEAGUES[league], (state[:floor] % LEAGUE) + 1)]]
      menu << [:other, _INTL("Otra liga")] if open_leagues.length > 1 && state[:floor] % LEAGUE == 0   # (a mitad de una, no)
      menu << (state[:cleared] ? [:hard_go, _INTL("VR difícil (combate {1})", state[:hfloor] + 1)] : [:hard, _INTL("VR difícil")])
      menu << [:shop, _INTL("Cambiar placas")] if state[:cleared]
      menu << [:mart, _INTL("Comprar objetos")]
      menu += [[:rules, _INTL("Las reglas")], [:none, _INTL("Nada")]]
      case (c = menu[pbMessage(_INTL("Otacon: ¿Qué quieres hacer?"), menu.map(&:last), menu.length)][0])
      when :go, :hard_go
        return pbMessage(_INTL("Otacon: Necesitas al menos un Pokémon, Snake.")) if team.empty?
        state[:hard] = c == :hard_go
        state[:open] = true; pbSEPlay("Anim/PRSFX- Teleport", 60) rescue nil
        return pbMessage(_INTL("Otacon: He encendido la plataforma que lleva a la sala. ¡Suerte, Snake!"))
      when :other
        ls = open_leagues
        c = pbMessage(_INTL("Otacon: ¿Qué liga?"), ls.map { |l| _INTL("Liga {1}: {2}", l + 1, LEAGUES[l]) } + [_INTL("Nada")], ls.length + 1)
        state[:floor] = ls[c] * LEAGUE if c < ls.length
      when :hard
        pbMessage(_INTL("Otacon: Primero tienes que superar las cuatro ligas."))
      when :shop then shop
      when :mart then pbPokemonMart(MART.dup, _INTL("Otacon: Lo saco del almacén de la base. Cobro lo justo, que el simulador gasta mucha luz."))
      when :rules
        pbMessage(_INTL("Otacon: Son ligas de cinco combates, con el campeón al final. Luchas con tu equipo tal cual y puedes usar la mochila."))
        pbMessage(_INTL("Otacon: Entre combates tu equipo no se recupera: antes de cada uno te dejo abrir la mochila. Si caes, la liga vuelve a empezar."))
        pbMessage(_INTL("Otacon: Gana una liga y entrarás en el Salón de la Fama. Y tengo algo para ti cada vez: las ofrendas de la isla Akun."))
        pbMessage(_INTL("Otacon: Y la vuelta difícil, cuando superes las cuatro: los veinte seguidos, todos a nivel {1}, sin la mochila. Entre combates, tu equipo se recupera.", HARD_LEVEL)) if state[:cleared]
      else return
      end
    end
  end
  def shop                                                              # (los Pokemon de Otacon, por placas: una vez cada uno)
    loop do
      left = SHOP.reject { |sp, _| (state[:bought] ||= []).include?(sp) }
      return pbMessage(_INTL("Otacon: Ya te he dado todo lo que tenía, Snake.")) if left.empty?
      names = left.map { |sp, p| _INTL("{1} ({2} placas)", GameData::Species.get(sp).name, p) }
      c = pbMessage(_INTL("Otacon: Los he criado en el simulador. ¿Cuál quieres? Tienes {1} placas.", MGTags.count), names + [_INTL("Nada")], left.length + 1)
      return if c >= left.length
      sp, price = left[c]
      next pbMessage(_INTL("Otacon: Te faltan placas, Snake.")) if MGTags.count < price
      next if !pbConfirmMessage(_INTL("¿{1} por {2} placas?", GameData::Species.get(sp).name, price))
      next if !pbAddPokemon(sp, SHOP_LEVEL)
      MGTags.spend(price); state[:bought] << sp
    end
  end
  def tags(i) = i + 1 >= floors.length ? ROJO_TAGS : (i / 5) + 1

  def to_room
    return call_over if !state[:open]
    $game_self_switches[[ROOM, ARENA, "A"]] = true                       # (al llegar, empiezan los combates)
    transfer(ROOM, *MARK, 8)
  end
  def call_over                                                         # (la plataforma, apagada: Otacon, en el mostrador, se gira hacia ella y le
    e = $game_map.events[1] or return                                   #   llama; luego, otra vez de frente: el autor)
    e.direction = 6; MGLab.pause(0.2)
    pbMessage(_INTL("Otacon: ¡Snake! Ven al mostrador y habla conmigo antes de subir a la plataforma."))
    e.direction = 2
  end
  def back_to_lobby
    state[:open] = false
    transfer(LOBBY, *BACK, 2)
  end

  # la sala de combate (su evento ARENA, al entrar): un piso tras otro hasta perder, acabar o volver a la recepcion
  def arena
    $game_self_switches[[ROOM, ARENA, "A"]] = false; $game_map.need_refresh = true
    return (MGMissingno.encounter; back_to_lobby) if MGMissingno.here?  # (el sujeto 000, en vez de los combates: missingno.rb)
    return hard_arena if state[:hard]
    loop do
      i = state[:floor]
      descend(i)
      MGIntro.location(_INTL("LIGA {1} · COMBATE {2}", league(i) + 1, (i % LEAGUE) + 1), nil, 1.5)
      won, turns, fainted = floors[i][0] == :VR_ROJO ? summit(i) : battle(i)
      return lose if !won
      record(i, turns, fainted)
      ascend
      if (i + 1) % LEAGUE == 0 || i + 1 >= floors.length                # (ganada la liga: el Salon de la Fama y su ofrenda)
        league_won(league(i))
        return back_to_lobby
      end
      state[:floor] = i + 1
      return back_to_lobby if !between(i + 1)
    end
  end
  def hard_arena                                                       # la vuelta dificil: los 20 seguidos
    @hard = true
    loop do
      i = state[:hfloor]
      descend(i)
      MGIntro.location(_INTL("VR DIFÍCIL {1}", format("%02d", i + 1)), nil, 1.5)
      won, turns, fainted = floors[i][0] == :VR_ROJO ? summit(i) : battle(i)
      return lose if !won
      record(i, turns, fainted)
      ascend
      if i + 1 >= floors.length
        state[:hfloor] = 0; state[:hard_cleared] = true
        pbMessage(_INTL("Otacon: ¡No me lo puedo creer, Snake! Has superado la vuelta difícil: los veinte seguidos, a nivel {1}.", HARD_LEVEL))
        return back_to_lobby
      end
      state[:hfloor] = i + 1
      return back_to_lobby if !pbConfirmMessage(_INTL("¿Sigues a la VR DIFÍCIL {1}?", format("%02d", i + 2)))
    end
  ensure
    @hard = false
  end
  def between(n)                                                       # (antes del siguiente combate: la mochila o volver a la recepcion)
    loop do
      c = pbMessage(_INTL("Otacon: Siguiente: combate {1} de la liga.", (n % LEAGUE) + 1),
                    [_INTL("Seguir"), _INTL("Abrir la mochila"), _INTL("Volver a la recepción")], 3)
      return c == 0 if c != 1
      pbFadeOutIn { PokemonBagScreen.new(PokemonBag_Scene.new, $bag).pbStartScreen }
    end
  end
  def league_won(l)
    first = !state[:won].include?(l)
    state[:won] |= [l]; state[:floor] = l + 1 < floors.length / LEAGUE ? (l + 1) * LEAGUE : 0
    pbMessage(_INTL("Otacon: ¡Lo has conseguido, Snake! Has ganado la Liga {1}: {2}.", l + 1, LEAGUES[l]))
    pbMessage(_INTL("Otacon: Tu equipo entra en el Salón de la Fama del simulador."))
    pbHallOfFameEntry
    MGGuarida.reward
    return if state[:won].length < floors.length / LEAGUE || state[:cleared]
    state[:cleared] = true; $game_switches[SW_CLEARED] = true
    pbMessage(_INTL("Otacon: ¡Increíble! Has superado todas las VR Missions."))
    pbMessage(_INTL("Otacon: Pásate por el mostrador: tengo algo más para ti.")) if first
  end

  def descend(i)                                                       # (baja en su plataforma por el haz, desde fuera de la pantalla)
    e = $game_map.events[RIVAL] or return
    e.character_name = floors[i][2]; e.direction = floors[i][0] == :VR_ROJO ? 8 : 2   # (Rojo, de espaldas: el autor)
    e.opacity = 255; e.transparent = false
    descend_sprite(e)
  end
  def descend_sprite(e)
    op = e.opacity; e.opacity = 0                                       # (oculto mientras va la camara: si no, se le veia un momento en la
    MGCam.look(MARK[0], MARK[1] - 4, 0.6)                               #   plataforma antes de bajar; la camara, a Snake y al rival a la vez)
    h = e.screen_y + 32
    e.y_offset = -h; e.opacity = op
    pbSEPlay("Anim/PRSFX- Teleport", 70) rescue nil
    MGLab.tween(1.1) { |k| e.y_offset = -(h * (1 - k) ** 2).round }
    e.y_offset = 0; $game_screen.start_flash(Color.new(200, 245, 255, 120), 8); MGLab.pause(0.3)
  end
  def ascend
    e = $game_map.events[RIVAL] or return
    h = e.screen_y + 32
    pbSEPlay("Anim/PRSFX- Teleport", 70) rescue nil
    MGLab.tween(0.9) { |k| e.y_offset = -(h * k * k).round }
    e.character_name = ""; e.y_offset = 0
  end

  # el ultimo piso (el autor): Rojo baja como los demas y, al llegar, la sala de realidad mixta se convierte en su cima nevada (la onda
  # de neon que sale de su plataforma); Snake sube solo hasta el, Rojo se gira, «…» y al combate. Despues, la onda al reves: la sala
  def summit(i)
    e = $game_map.events[RIVAL]
    sy = ROJO_AT[1] + (MARK[1] - e.y)                                   # (Snake, a la misma distancia de Rojo que en la sala: nadie salta)
    morph(e.screen_x, e.screen_y - 24, CIMA, ROJO_AT[0], sy, 8) { aim(ROJO_AT[0], sy - 4) }
    MGLab.pause(0.5)
    while $game_player.y > ROJO_AT[1] + 1                               # (sube solo, por el camino y la escalera)
      y0 = $game_player.y; $game_player.move_up
      break if $game_player.y == y0 && !$game_player.moving?
      loop { Graphics.update; Input.update; pbUpdateSceneMap; break if !$game_player.moving? }
    end
    rojo = $game_map.events[1]
    MGLab.pause(0.6); rojo.turn_toward_player; MGLab.pause(0.4)
    pbMessage(_INTL("Rojo: …"))
    result = battle(i)
    morph(rojo.screen_x, rojo.screen_y - 24, ROOM, MARK[0], RIVAL_AT[1] + 1, 8) do   # (Snake, junto a la plataforma de Rojo, como en la
      r = $game_map.events[RIVAL]; r.character_name = floors[i][2]; r.direction = 2; r.opacity = 255; r.transparent = false   #   cima:
      aim(MARK[0], RIVAL_AT[1] + 1)                                     #   la camara en Snake, como alli: nadie salta)
    end
    result
  end
  def aim(x, y) = ($game_map.display_x, $game_map.display_y = MGCam.target(x, y))
  def jump(map, x, y, dir)                                              # (cambio de mapa al momento, sin fundido: lo tapa la onda)
    $game_temp.player_new_map_id = map; $game_temp.player_new_x = x; $game_temp.player_new_y = y
    $game_temp.player_new_direction = dir; $game_temp.player_transferring = true
    $scene.transfer_player
  end
  # la realidad mixta: la pantalla de ahora queda congelada encima; se cambia de mapa debajo (y el bloque coloca camara y eventos) y una onda
  # de neon se cierra de fuera hacia dentro sobre (cx, cy) (el autor): por fuera de ella ya se ve lo nuevo, hasta cubrirlo todo
  def morph(cx, cy, map, x, y, dir)
    w, h = Graphics.width, Graphics.height
    vp = Viewport.new(0, 0, w, h); vp.z = 99_990
    old = Sprite.new(vp); old.bitmap = Graphics.snap_to_bitmap
    ring = Sprite.new(vp); ring.bitmap = Bitmap.new(w, h); ring.blend_type = 1
    jump(map, x, y, dir)
    yield if block_given?
    rmax = Math.hypot([cx, w - cx].max, [cy, h - cy].max) + 30
    pbSEPlay("Anim/PRSFX- Teleport", 80); $game_screen.start_flash(Color.new(120, 235, 255, 80), 10)
    MGLab.tween(2.8) do |k|                                             # (despacio: el autor)
      r = rmax * (1 - (k * k * (3 - (2 * k))))
      (0...h).each do |yy|                                              # (lo de fuera del circulo, ya lo nuevo)
        q = (r * r) - ((yy - cy)**2)
        next old.bitmap.clear_rect(0, yy, w, 1) if q <= 0
        dx = Math.sqrt(q); l = (cx - dx).ceil; rr_ = (cx + dx).floor
        old.bitmap.clear_rect(0, yy, l, 1) if l > 0
        old.bitmap.clear_rect(rr_, yy, w - rr_, 1) if rr_ < w
      end
      ring.bitmap.clear
      [[r, 3, 240], [r + 9, 2, 130], [r + 20, 1, 70]].each do |rr, t, a|  # (el frente, brillante, y dos estelas por fuera)
        next if rr <= 1
        n = (rr * Math::PI).ceil; c = Color.new(110, 235, 255, a)
        n.times { |j| an = j * 2 * Math::PI / n; ring.bitmap.fill_rect((cx + (rr * Math.cos(an))).round - (t / 2), (cy + (rr * Math.sin(an))).round - (t / 2), t, t, c) }
      end
    end
  ensure
    [old, ring].each { |sp| sp&.bitmap&.dispose; sp&.dispose }; vp&.dispose
  end

  def record(i, turns, fainted)
    marks = @hard ? state[:hbest] : state[:best]                        # (las marcas, por entrenador: no cambian al anadir pisos)
    best = marks[floors[i][0]]
    new_best = best.nil? || score(turns, fainted) < score(*best)
    marks[floors[i][0]] = [turns, fainted] if new_best
    what = @hard ? _INTL("VR DIFÍCIL {1} superada", format("%02d", i + 1)) : _INTL("Combate {1} de la liga {2} superado", (i % LEAGUE) + 1, league(i) + 1)
    pbMessage(_INTL("{1}: {2}, {3}. Rango {4}.{5}", what, turns_s(turns), fallen(fainted), rank(turns, fainted), new_best ? _INTL(" ¡Nueva marca!") : ""))
    MGTags.earn(tags(i)); pbSEPlay("MGS item equip")
    pbMessage(tags(i) == 1 ? _INTL("Has conseguido 1 placa. Placas: {1}.", MGTags.count) : _INTL("Has conseguido {1} placas. Placas: {2}.", tags(i), MGTags.count))
  end

  def lose
    if @hard then state[:hfloor] = 0                                    # (la vuelta dificil, desde el primero: era con copias)
    else state[:floor] = league * LEAGUE; $player.heal_party            # (la liga, desde el principio; el equipo, curado: era una simulacion)
    end
    if !MGGameOver.show
      $scene = pbCallTitle                                              # (SALIR: a la pantalla de titulo, como en cualquier derrota)
      return
    end
    $game_map.events[RIVAL]&.character_name = ""
    pbMessage(_INTL("Otacon: Tranquilo, Snake: solo era una simulación. Vuelves al principio."))
    back_to_lobby
  end

  def battle(i)                                                        # (con el equipo tal cual: gana experiencia y dinero, con la mochila; en
    return hard_battle(i) if @hard                                      #   la vuelta dificil, con copias)
    alive = team.reject(&:fainted?).length
    setBattleRule("canLose")
    @fighting = true; @last_turns = 0
    won = TrainerBattle.start(*floors[i][0, 2])
    [won, @last_turns, alive - team.reject(&:fainted?).length]
  ensure
    @fighting = false
  end
  def hard_battle(i)                                                   # (copias del equipo a nivel 100, curadas; sin mochila ni experiencia; el
    keep = $player.party                                                #   rival, su version a nivel 100)
    copies = team.map { |pk| c = Marshal.load(Marshal.dump(pk)); c.level = HARD_LEVEL; c.calc_stats; c.heal; c }
    $player.party = copies
    %w[canLose noBag noExp noMoney].each { |r| setBattleRule(r) }
    @fighting = true; @last_turns = 0
    won = TrainerBattle.start(*floors[i][0, 2], 1)
    [won, @last_turns, copies.count(&:fainted?)]
  ensure
    @fighting = false; $player.party = keep if keep
  end

  def show_records
    lines = floors.each_index.map do |i|
      b = state[:best][floors[i][0]]
      n = _INTL("{1}-{2}", league(i) + 1, (i % LEAGUE) + 1)
      b ? _INTL("{1}: {2}, {3} (rango {4})", n, turns_s(b[0]), fallen(b[1]), rank(*b)) : _INTL("{1}: ---", n)
    end
    lines.each_slice(LEAGUE) { |s| pbMessage(s.join("\n")) }
    pbMessage(_INTL("Todas las ligas, superadas.")) if state[:cleared]
    return if state[:hbest].empty?
    lines = floors.each_index.map do |i|
      b = state[:hbest][floors[i][0]]
      b ? _INTL("Difícil {1}: {2}, {3} (rango {4})", format("%02d", i + 1), turns_s(b[0]), fallen(b[1]), rank(*b)) : _INTL("Difícil {1}: ---", format("%02d", i + 1))
    end
    lines.each_slice(LEAGUE) { |s| pbMessage(s.join("\n")) }
    pbMessage(_INTL("Vuelta difícil, superada.")) if state[:hard_cleared]
  end
end

class Scene_Map                                                         # (al llegar por el simulador: aparece teletransportandose)
  alias __mg_vr_transfer_player transfer_player
  def transfer_player(*args)
    tp = $PokemonGlobal&.mg_vr&.[](:tp)
    $game_player.opacity = 0 if tp
    __mg_vr_transfer_player(*args)
    MGVR.arrive if tp
  end
end

class Sprite_Character                                                  # el holograma (un evento con «holograma» en el nombre: Otacon en
  alias __mg_holo_update update                                         #   la recepcion): azulado y translucido, con un leve parpadeo y,
  def update                                                            #   de vez en cuando, un salto de interferencia
    __mg_holo_update
    return if !@character.is_a?(Game_Event) || !@character.name[/holograma/i] || !self.visible
    t = System.uptime
    self.tone.set(-70, 10, 70, 150)
    glitch = (t % 3.7) < 0.14
    self.opacity = (150 + 30 * Math.sin(t * 6.5) - (glitch ? 70 : 0)).round
    self.x += glitch ? ((t * 40).floor.even? ? 2 : -2) : 0
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_vr                                                  # (las VR Missions: piso, marcas, superada, plataforma encendida, vuelta)
end

class Battle
  alias __mg_vr_pbEndOfBattle pbEndOfBattle
  def pbEndOfBattle
    MGVR.last_turns = @turnCount if MGVR.fighting?                       # (la marca del piso: los turnos)
    __mg_vr_pbEndOfBattle
  end
end
