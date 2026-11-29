#===============================================================================
# Las VR Missions (posjuego; docs/ideas.md, reglas tal cual: el autor): la torre de combates del simulador de Otacon, en su laboratorio.
# Un piso por combate, 6 contra 6 y todos a nivel 50: se lucha con copias del equipo (el tuyo no cambia ni gana experiencia), sin la
# mochila (noBag) y con el equipo curado en cada piso. Ganar: la marca del piso (turnos y Pokemon caidos) y su rango, y seguir o salir
# (se guarda el piso). Perder: GAME OVER y vuelta al piso 1. Superada la torre, queda marcada (cleared: la vuelta dificil, pendiente).
# Por ahora, pisos y equipos provisionales (tools/pbs.rb, [CHAMPION,VR n]) y sin sala propia: se juega desde el laboratorio.
#===============================================================================
module MGVR
  LEVEL = 50
  FLOORS = Array.new(10) { |i| [:CHAMPION, "VR #{i + 1}"] }           # ponytail: provisionales, hasta los equipos de cada campeon
  RANKS = [[8, "S"], [12, "A"], [17, "B"], [24, "C"], [nil, "D"]]       # ponytail: (puntos = turnos + 3 por caido) rangos provisionales
  module_function

  def state = ($PokemonGlobal.mg_vr ||= { floor: 0, best: {}, cleared: false })
  def score(turns, fainted) = turns + 3 * fainted
  def fallen(n) = n == 1 ? _INTL("1 Pokémon caído") : _INTL("{1} Pokémon caídos", n)
  def rank(turns, fainted) = RANKS.find { |lim, _| lim.nil? || score(turns, fainted) <= lim }[1]
  def fighting? = !!@fighting
  def last_turns=(n)
    @last_turns = n
  end

  # Otacon, en su laboratorio (tools/lab_events.rb): entrar, ver las marcas o nada
  def menu
    loop do
      c = pbMessage(_INTL("Otacon: ¿Entras en las VR Missions?"),
                    [_INTL("Entrar (piso {1})", state[:floor] + 1), _INTL("Ver las marcas"), _INTL("Ahora no")], 3)
      return enter if c == 0
      return if c != 1
      show_records
    end
  end

  def enter
    return pbMessage(_INTL("Otacon: Necesitas al menos un Pokémon, Snake.")) if team.empty?
    pbMessage(_INTL("Otacon: Todos a nivel {1}, sin la mochila. Entre combates, tu equipo se recupera. Si caes, vuelves al principio.", LEVEL))
    loop { break if !play_floor(state[:floor]) }
  end

  def play_floor(i)
    MGIntro.location(_INTL("VR MISSION {1}", format("%02d", i + 1)), nil, 1.5)
    won, turns, fainted = battle(i)
    return lose if !won
    best = state[:best][i]
    new_best = best.nil? || score(turns, fainted) < score(*best)
    state[:best][i] = [turns, fainted] if new_best
    pbMessage(_INTL("VR MISSION {1} superada: {2} turnos, {3}. Rango {4}.{5}", format("%02d", i + 1), turns, fallen(fainted),
                    rank(turns, fainted), new_best ? _INTL(" ¡Nueva marca!") : ""))
    if i + 1 >= FLOORS.length
      state[:floor] = 0; state[:cleared] = true
      pbMessage(_INTL("Otacon: ¡Increíble, Snake! Has superado todas las VR Missions."))
      return false
    end
    state[:floor] = i + 1
    pbConfirmMessage(_INTL("¿Sigues a la VR MISSION {1}?", format("%02d", i + 2)))
  end

  def lose
    state[:floor] = 0
    if !MGGameOver.show
      $scene = pbCallTitle                                              # (SALIR: a la pantalla de titulo, como en cualquier derrota)
      return false
    end
    pbMessage(_INTL("Otacon: Tranquilo, Snake: solo era una simulación. Vuelves al principio."))
    false
  end

  def team = $player.party.reject(&:egg?).first(6)

  def battle(i)
    keep = $player.party
    copies = team.map { |pk| c = Marshal.load(Marshal.dump(pk)); c.level = LEVEL; c.calc_stats; c.heal; c }
    $player.party = copies
    %w[canLose noBag noExp noMoney].each { |r| setBattleRule(r) }
    @fighting = true; @last_turns = 0
    won = TrainerBattle.start(*FLOORS[i])
    [won, @last_turns, copies.count(&:fainted?)]
  ensure
    @fighting = false; $player.party = keep if keep
  end

  def show_records
    lines = FLOORS.each_index.map do |i|
      b = state[:best][i]
      b ? _INTL("{1}: {2} turnos, {3} (rango {4})", format("%02d", i + 1), b[0], fallen(b[1]), rank(*b)) : _INTL("{1}: ---", format("%02d", i + 1))
    end
    lines.each_slice(4) { |s| pbMessage(s.join("\n")) }
    pbMessage(_INTL("Todas superadas.")) if state[:cleared]
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_vr                                                  # (las VR Missions: piso, marcas, superada)
end

class Battle
  alias __mg_vr_pbEndOfBattle pbEndOfBattle
  def pbEndOfBattle
    MGVR.last_turns = @turnCount if MGVR.fighting?                       # (la marca del piso: los turnos)
    __mg_vr_pbEndOfBattle
  end
end
