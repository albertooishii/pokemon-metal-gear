#===============================================================================
# Las VR Missions (posjuego; docs/ideas.md, reglas tal cual: el autor): la torre de combates del simulador de Otacon. Se entra por la
# capsula de su laboratorio (tools/lab_events.rb) a la recepcion (LOBBY, tools/vr.rb): alli Otacon, en el mostrador, da a elegir la
# modalidad y enciende la plataforma a la sala de combate (ROOM), donde cada rival baja en la suya por el haz de luz (plataformas, no
# puertas: el autor).
# Un piso por combate, 6 contra 6 y todos a nivel 50: se lucha con copias del equipo (el tuyo no cambia ni gana experiencia), sin la
# mochila (noBag) y con el equipo curado en cada piso. Ganar: la marca del piso (turnos y Pokemon caidos) y su rango, y seguir o volver a
# la recepcion (se guarda el piso). Perder: GAME OVER y vuelta al piso 1. Superada la torre, queda marcada (la vuelta dificil, pendiente).
# Los pisos, los entrenadores VR_* de tools/pbs.rb (VR_FLOORS). El ultimo, Rojo, en su cima (summit: la sala se convierte en ella).
#===============================================================================
module MGVR
  LEVEL = 50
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
  RANKS = [[8, "S"], [12, "A"], [17, "B"], [24, "C"], [nil, "D"]]       # ponytail: (puntos = turnos + 3 por caido) rangos provisionales
  # los premios (el autor): placas por piso (las de la tienda de Johnny: 1 en los cinco primeros, una mas cada cinco pisos, y Rojo, 10);
  # superada la torre, el huevo de Phione y, en el mostrador, Pokemon especiales que cambia Otacon por placas (una vez cada uno; su lista
  # tambien cuenta para la estrella de la Pokedex de la ficha, ficha.rb)
  ROJO_TAGS = 10
  SHOP = [[:PORYGON, 15], [:TYPENULL, 25], [:MAGEARNA, 40],           # (los artificiales y digitales que no salen salvajes, y los
          *%i[IRONTREADS IRONBUNDLE IRONHANDS IRONJUGULIS IRONMOTH IRONTHORNS].map { |s| [s, 30] },   #   Paradoja del futuro, datos de
          *%i[IRONVALIANT IRONLEAVES IRONBOULDER IRONCROWN].map { |s| [s, 35] },   #   Pokemon que aun no existen: el autor; precios provisionales)
          *%i[GREATTUSK SCREAMTAIL BRUTEBONNET FLUTTERMANE SLITHERWING SANDYSHOCKS].map { |s| [s, 30] },   # (y los Paradoja del pasado, los
          *%i[ROARINGMOON WALKINGWAKE GOUGINGFIRE RAGINGBOLT].map { |s| [s, 35] }]   #   que vuelven de antes: el autor; Koraidon, legendario, no)
  SHOP_LEVEL = 50
  module_function

  def state                                                             # (el piso, acotado: si cambia el numero de pisos)
    st = ($PokemonGlobal.mg_vr ||= { floor: 0, best: {}, cleared: false })
    st[:floor] = 0 if st[:floor] >= floors.length
    st
  end
  def score(turns, fainted) = turns + 3 * fainted
  def fallen(n) = n == 1 ? _INTL("1 Pokémon caído") : _INTL("{1} Pokémon caídos", n)
  def rank(turns, fainted) = RANKS.find { |lim, _| lim.nil? || score(turns, fainted) <= lim }[1]
  def team = $player.party.reject(&:egg?).first(6)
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

  # el laboratorio de Otacon: la capsula, a la recepcion; al desconectar, se vuelve a donde estaba (back)
  def enter_sim(back)
    return if !pbConfirmMessage(_INTL("Otacon: ¿Entras en el simulador, Snake?"))
    pbMessage(_INTL("Otacon: Túmbate en la cápsula... Conectando."))
    state[:back] = back; state[:open] = false
    transfer(LOBBY, *ARRIVE, 8)
  end
  def leave
    return if !pbConfirmMessage(_INTL("¿Desconectar y volver al laboratorio?"))
    b = state[:back] || [96, 10, 10, 8]; state[:open] = false
    transfer(*b)
  end

  # la recepcion: Otacon, en el mostrador, da a elegir la modalidad (y, superada la torre, el huevo y sus Pokemon por placas)
  def lobby
    give_egg if state[:cleared] && !state[:egg]
    MGMissingno.warn                                                    # (el sujeto 000: missingno.rb)
    loop do
      opts = [_INTL("VR normal (piso {1})", state[:floor] + 1), _INTL("VR difícil")]
      opts << _INTL("Cambiar placas") if state[:cleared]
      opts += [_INTL("Las reglas"), _INTL("Nada")]
      c = pbMessage(_INTL("Otacon: ¿Qué modalidad quieres?"), opts, opts.length)
      c += 1 if !state[:cleared] && c >= 2                              # (sin el cambio, las de despues, en su sitio)
      case c
      when 2 then shop
      when 0
        return pbMessage(_INTL("Otacon: Necesitas al menos un Pokémon, Snake.")) if team.empty?
        state[:open] = true; pbSEPlay("Anim/PRSFX- Teleport", 60) rescue nil
        return pbMessage(_INTL("Otacon: He encendido la plataforma a la sala. ¡Suerte, Snake!"))
      when 1
        pbMessage(state[:cleared] ? _INTL("Otacon: La vuelta difícil aún no está lista. ¡Pronto!") :
                                    _INTL("Otacon: Primero tienes que superar las VR Missions normales."))
      when 3
        pbMessage(_INTL("Otacon: Todos a nivel {1}, seis contra seis y sin la mochila. Entre combates, tu equipo se recupera.", LEVEL))
        pbMessage(_INTL("Otacon: Si caes, vuelves al primer piso. Cada piso guarda tu mejor marca: está en la pantalla de la pared."))
      else return
      end
    end
  end
  def give_egg
    pbMessage(_INTL("Otacon: Esto lo encontré en el laboratorio... Creo que es un huevo de Pokémon. Cuídalo, Snake."))
    return pbMessage(_INTL("Otacon: Vaya, no te queda sitio en el equipo. Vuelve cuando tengas un hueco.")) if $player.party_full?
    pbGenerateEgg(:PHIONE, _INTL("Simulador de VR de Otacon"))
    pbMessage(_INTL("\\me[Egg get]Snake recibió el huevo."))
    state[:egg] = true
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
    return pbMessage(_INTL("La plataforma está apagada. Habla con Otacon.")) if !state[:open]
    $game_self_switches[[ROOM, ARENA, "A"]] = true                       # (al llegar, empiezan los combates)
    transfer(ROOM, *MARK, 8)
  end
  def back_to_lobby
    state[:open] = false
    transfer(LOBBY, *BACK, 2)
  end

  # la sala de combate (su evento ARENA, al entrar): un piso tras otro hasta perder, acabar o volver a la recepcion
  def arena
    $game_self_switches[[ROOM, ARENA, "A"]] = false; $game_map.need_refresh = true
    return (MGMissingno.encounter; back_to_lobby) if MGMissingno.here?  # (el sujeto 000, en vez de los combates: missingno.rb)
    loop do
      i = state[:floor]
      descend(i)
      MGIntro.location(_INTL("VR MISSION {1}", format("%02d", i + 1)), nil, 1.5)
      won, turns, fainted = floors[i][0] == :VR_ROJO ? summit(i) : battle(i)
      return lose if !won
      record(i, turns, fainted)
      ascend
      if i + 1 >= floors.length
        first = !state[:cleared]
        state[:floor] = 0; state[:cleared] = true; $game_switches[SW_CLEARED] = true
        pbMessage(_INTL("Otacon: ¡Increíble, Snake! Has superado todas las VR Missions."))
        pbMessage(_INTL("Otacon: Pásate por el mostrador: tengo algo para ti.")) if first
        return back_to_lobby
      end
      state[:floor] = i + 1
      return back_to_lobby if !pbConfirmMessage(_INTL("¿Sigues a la VR MISSION {1}?", format("%02d", i + 2)))
    end
  end

  def descend(i)                                                       # (baja en su plataforma por el haz, desde fuera de la pantalla)
    e = $game_map.events[RIVAL] or return
    e.character_name = floors[i][2]; e.direction = floors[i][0] == :VR_ROJO ? 8 : 2   # (Rojo, de espaldas: el autor)
    e.opacity = 255; e.transparent = false
    descend_sprite(e)
  end
  def descend_sprite(e)
    MGCam.look(MARK[0], MARK[1] - 4, 0.6)                               # (la camara, a Snake y al rival a la vez: la bajada se ve)
    h = e.screen_y + 32
    e.y_offset = -h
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
    best = state[:best][floors[i][0]]                                   # (las marcas, por entrenador: no cambian al anadir pisos)
    new_best = best.nil? || score(turns, fainted) < score(*best)
    state[:best][floors[i][0]] = [turns, fainted] if new_best
    pbMessage(_INTL("VR MISSION {1} superada: {2} turnos, {3}. Rango {4}.{5}", format("%02d", i + 1), turns, fallen(fainted),
                    rank(turns, fainted), new_best ? _INTL(" ¡Nueva marca!") : ""))
    MGTags.earn(tags(i)); pbSEPlay("MGS item equip")
    pbMessage(tags(i) == 1 ? _INTL("Has conseguido 1 placa. Placas: {1}.", MGTags.count) : _INTL("Has conseguido {1} placas. Placas: {2}.", tags(i), MGTags.count))
  end

  def lose
    state[:floor] = 0
    if !MGGameOver.show
      $scene = pbCallTitle                                              # (SALIR: a la pantalla de titulo, como en cualquier derrota)
      return
    end
    $game_map.events[RIVAL]&.character_name = ""
    pbMessage(_INTL("Otacon: Tranquilo, Snake: solo era una simulación. Vuelves al principio."))
    back_to_lobby
  end

  def battle(i)
    keep = $player.party
    copies = team.map { |pk| c = Marshal.load(Marshal.dump(pk)); c.level = LEVEL; c.calc_stats; c.heal; c }
    $player.party = copies
    %w[canLose noBag noExp noMoney].each { |r| setBattleRule(r) }
    @fighting = true; @last_turns = 0
    won = TrainerBattle.start(*floors[i][0, 2])
    [won, @last_turns, copies.count(&:fainted?)]
  ensure
    @fighting = false; $player.party = keep if keep
  end

  def show_records
    lines = floors.each_index.map do |i|
      b = state[:best][floors[i][0]]
      b ? _INTL("{1}: {2} turnos, {3} (rango {4})", format("%02d", i + 1), b[0], fallen(b[1]), rank(*b)) : _INTL("{1}: ---", format("%02d", i + 1))
    end
    lines.each_slice(4) { |s| pbMessage(s.join("\n")) }
    pbMessage(_INTL("Todas superadas.")) if state[:cleared]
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
