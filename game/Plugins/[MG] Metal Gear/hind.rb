#===============================================================================
# Pokemon Metal Gear: el Hind D de la azotea de la Torre B (MGS1, cap. 19, "Soy tu sombra").
#   Liquid espera en su Hind sobre la azotea (tools/torreA_events.rb, la escena) y el combate es de 3 de tus Pokemon contra el propio
#   helicoptero (un jefe unico: la especie HINDD de tools/pbs.rb, con su sprite animado de tools/hind_combate.py), con el DBK de jefe (PS
#   multiplicados, inmune a estados, retroceso, KO directo, sin huida). Por su cuenta usa la ametralladora (Pin Misil), sus misiles (Bomba
#   Iman) y el viento del rotor (Tajo Aereo); y las fases de MGS1, solo en ellas: a media vida se aleja y lanza el misil izquierdo (Onda
#   Ignea, a los tres), luego baja por debajo de la azotea (Vuelo: no se le ve, solo se oye el rotor) y, al final, el misil derecho, y
#   Liquid se rie. Sin ayudas: los textos cuentan lo que hace, no que hacer. Al ganar, la azotea queda con los dos misiles (MGTiles: sus zonas
#   calcinadas) y en el mapa el Hind arde, gira sin control y cae por detras del edificio; abajo, la bola de fuego.
#   En el mapa (MGS1): sube de debajo, tapado por el edificio, hasta quedarse detras de la barandilla de arriba de la azotea, delante de
#   Snake; es un dibujo aparte (el Hind cenital, Characters/hind), recortado por el borde de la azotea (lo de debajo, tras el edificio) y con
#   la fila de la barandilla delante (sus baldosas del mapa, redibujadas encima: entre sus barrotes se le ve).
#   No se captura ni sale en la Pokedex (Flags = MGNoDex).
#===============================================================================
module MGHind
  NOSE_EV = 61                                                    # su morro (de ahi el zoom a la cabina), en el mapa del tejado
  RAIL_Y = 38                                                     # lo alto de la barandilla de arriba de la azotea de la B (px del mapa)
  ROOF_Y = 64                                                     # (y el borde de la azotea: por debajo, el edificio tapa al Hind; por encima, la
  #                                                                 barandilla, redibujada delante, deja verlo entre sus barrotes)
  HUB_DY = 202                                                    # (el rotor, sobre ella: la barandilla solo le tapa la punta del morro)
  SW_SCENE, SW_DONE = 226, 227                                     # Liquid ha llegado con el Hind; el Hind, derribado (la azotea, quemada)
  LEVEL, HP_LEVEL = 34, 3
  IMMUNE = [:ALLSTATUS, :FLINCH, :OHKO, :ESCAPE, :PPLOSS, :TYPECHANGE]   # (una maquina: ni estados, ni retroceso...)
  module_function

  def present? = $game_switches[SW_SCENE] && !$game_switches[SW_DONE]

  # el combate (true si se gana). En un combate de 3 contra 1 si hay tres que puedan luchar; si no, con los que haya
  def battle
    pk = Pokemon.new(:HINDD, LEVEL); pk.hp_level = HP_LEVEL; pk.immunities = IMMUNE.dup; pk.shiny = false; pk.calc_stats; pk.heal
    n = [$player.able_pokemon_count, 3].min
    setBattleRule("#{n}v1") if n > 1
    setBattleRule("backdrop", "azotea"); setBattleRule("battleBGM", MGRoof::MUSIC); setBattleRule("cannotRun")
    setBattleRule("battleIntroText", _INTL("¡Liquid ataca con el Hind D!"))
    setBattleRule("midbattleScript", :mg_hind)
    @battling = true                                                # (el del mapa sigue: la transicion y el combate van por encima)
    WildBattle.start(pk)
    $game_switches[SW_DONE]                                         # (lo pone ended al ganar)
  end

  # al acabar (aun con la pantalla del combate): si gana, la azotea ya esta quemada al volver; si pierde, Liquid se va (la escena empieza de
  # nuevo al continuar)
  def ended(outcome)
    return if !@battling
    @battling = false
    if outcome == 1
      $game_switches[SW_DONE] = true; MGTiles.apply_story($game_map)
    else
      $game_switches[SW_SCENE] = false; dispose
    end
    $game_map.need_refresh = true
  end

  def say(battle, text) = battle.pbDisplayPaused(text)

  # las fases (en su turno, antes de atacar): cada una una vez y en orden, aunque un golpe fuerte se salte algun umbral
  def midbattle(battle, trigger)
    hind = battle.battlers.find { |b| b && b.opposes?(0) && b.species == :HINDD } or return
    st = (battle.instance_variable_get(:@mg_hind) || battle.instance_variable_set(:@mg_hind, {}))
    case trigger
    when "RoundStartCommand_1_foe"
      battle.disablePokeBalls = true
    when "TurnStart_foe"
      return if hind.fainted?
      f = hind.hp.to_f / hind.totalhp
      phase = (!st[:m1] && f <= 0.5 && :m1) || (st[:m1] && !st[:fly] && f <= 0.34 && :fly) || (st[:fly] && !st[:m2] && f <= 0.2 && :m2)
      return if !phase
      move = phase == :fly ? :FLY : :HEATWAVE                         # (los de las fases no los tiene: se le dan solo para ese turno, y la IA
      hind.moves.pop if hind.moves.size > 3                              #   no los elige por su cuenta)
      hind.moves.push(Battle::Move.from_pokemon_move(battle, Pokemon::Move.new(move)))
      MidbattleHandlers.trigger(:midbattle_triggers, "useMove", battle, hind.index, nil, move)
      return hind.moves.pop if battle.choices[hind.index][2]&.id != move   # (no ha podido: lo intenta en su siguiente turno)
      st[phase] = true
      case phase
      when :m1 then say(battle, _INTL("¡El Hind D se aleja de la azotea y se pone de cara a la torre!"))
      when :m2 then say(battle, _INTL("¡El Hind D se aleja otra vez y apunta al otro lado de la azotea!")); st[:laugh] = true
      end
    when "AfterMove_foe"
      say(battle, _INTL("Liquid: ¡Ja, ja, ja, ja, ja!")) if st.delete(:laugh)
    when "RoundEnd_foe"                                                  # (el de la fase, usado: se le quita; Vuelo, tras su segundo turno)
      hind.moves.pop if hind.moves.size > 3 && !hind.effects[PBEffects::TwoTurnAttack]
    end
  end

  #-----------------------------------------------------------------------------
  # En el mapa: el Hind, un dibujo aparte (el charset cenital, con el morro hacia Snake y el rotor girando), en una ventana que acaba en el
  # borde de la azotea (lo que baja de ahi queda tras el edificio), con la barandilla delante (rail). rise: sube de debajo hasta su sitio (y espera); crash_start: arde y gira sin
  # control; crash_fall: cae tras el edificio (y espera a que se pierda); fireball: abajo, la bola de fuego y la columna de humo que sube
  #-----------------------------------------------------------------------------
  def now = System.uptime

  def rise(x, secs = 2.8)
    dispose
    $game_switches[SW_SCENE] = true
    bmp = RPG::Cache.character("hind", 0); @fw, fh = bmp.width / 4, bmp.height / 4
    @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 1           # (sobre el mapa: lo de encima de la barandilla es el vacio)
    @heli = Sprite.new(@vp); @heli.bitmap = bmp; @heli.src_rect.set(0, 0, @fw, fh); @heli.ox, @heli.oy = @fw / 2, fh / 2
    pbDayNightTint(@heli); rail
    top, @hub = ROOF_Y + (fh / 2) + 8, [x, RAIL_Y - HUB_DY]; @t0 = now; @crash = @fall = nil
    t0 = now
    loop do                                                                     # (de tapado del todo a su sitio, frenando)
      k = [(now - t0) / secs, 1].min; e = 1 - ((1 - k)**3)
      @y = top + ((@hub[1] - top) * e)
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
  end

  def crash_start
    @crash = now; @puff_at = 0; rail                                              # (la barandilla, ya con lo que arranco el misil)
    pbSEPlay("Anim/PRSFX- Explosion2", 80, 120); $game_screen.start_shake(4, 10, 16); MGRumble.pulse(400, 0.5)
  end

  def crash_fall
    @fall = now
    (Graphics.update; Input.update; pbUpdateSceneMap) while @heli
  end

  def fireball
    pbSEPlay("Anim/PRSFX- Explosion2", 90, 60); $game_screen.start_shake(6, 12, 30); MGRumble.pulse(700, 0.8)
    $game_screen.start_flash(Color.new(255, 150, 60, 150), 20)
    @smoke_until = now + 6
  end

  def dispose
    @rail&.bitmap&.dispose; @rail&.dispose; @heli&.dispose; @vp&.dispose; @heli = @vp = @rail = nil
  end

  # la fila de la barandilla (la de encima del borde de la azotea), con sus baldosas de ahora, delante del Hind
  def rail
    @rail&.bitmap&.dispose; @rail ||= Sprite.new(@vp); @rail.z = 10
    ts = RPG::Cache.tileset($game_map.tileset_name); row = (ROOF_Y / 32) - 1; b = Bitmap.new($game_map.width * 32, 32)
    $game_map.width.times do |x|
      [1, 2].each do |l|
        id = $game_map.data[x, row, l]
        b.blt(x * 32, 0, ts, Rect.new(((id - 384) % 8) * 32, ((id - 384) / 8) * 32, 32, 32)) if id && id >= 384
      end
    end
    @rail.bitmap = b; pbDayNightTint(@rail)
  end

  def update
    smoke if @smoke_until
    return if !@heli
    return dispose if $game_map&.map_id != MGRoof::MAP
    t = now - @t0; x = @hub[0]; y = @y || @hub[1]
    @heli.src_rect.x = @fw * ((t * 12).to_i % 4)                                 # (el rotor)
    if @crash                                                                   # (arde: gira cada vez mas deprisa, se ladea y, al caer, se hunde
      tc = now - @crash; tf = @fall ? now - @fall : 0                           #   tras el edificio)
      x += (tc * 8); y += (tf * tf * 260) - (tc * 3)
      @heli.angle = -((tc * 40) + (tc * tc * 22)); @heli.zoom_x = @heli.zoom_y = [1 - (tf * 0.15), 0.6].max
      smoke_trail(x, y)
    else
      y += Math.sin(t * 2.2) * 3                                                # (el vaiven)
    end
    @heli.x, @heli.y = MGRoof.screen(x, y); @rail.x, @rail.y = MGRoof.screen(0, ROOF_Y - 32)
    @vp.rect.height = [MGRoof.screen(0, ROOF_Y)[1], 0].max; @vp.tone.set($game_screen.tone)
    return if !@fall || @heli.y - (@heli.oy * @heli.zoom_y) < @vp.rect.height
    @smoke_x = x; dispose                                                       # (perdido del todo tras el edificio: por ahi subira el humo)
  end

  def smoke_trail(x, y)                                                         # (solo mientras se le ve: tras el edificio, no)
    return if now < @puff_at || MGRoof.screen(x, y)[1] > @vp.rect.height
    @puff_at = now + 0.05
    MGPuffs.add(x + rand(-20..20), y + rand(-16..16), rise: 20, life: 1.4, zoom: [2.0, 4.5], color: Color.new(52, 50, 54, 200))
    MGPuffs.add(x + rand(-10..10), y + rand(-8..8), rise: 8, life: 0.4, zoom: [1.0, 2.0], color: Color.new(255, 150, 60, 220)) if rand < 0.6
  end

  # la columna de humo y llamas que sube de la base de la torre (de detras del borde de arriba de la azotea)
  def smoke
    return @smoke_until = nil if now > @smoke_until
    return if now < (@smoke_at || 0)
    @smoke_at = now + 0.03
    x, y = (@smoke_x || (10 * 32)) + rand(-30..30), ROOF_Y - 4
    MGPuffs.add(x, y, rise: 160, life: 2.8, drift: 6, zoom: [2.5, 7.0], color: Color.new(46, 44, 48, 200))
    MGPuffs.add(x + rand(-16..16), y + 4, rise: 50, life: 0.7, zoom: [2.0, 4.0], color: Color.new(255, 140, 50, 210)) if rand < 0.6
  end
end

MidbattleHandlers.add(:midbattle_scripts, :mg_hind, proc { |battle, _idx, _target, trigger| MGHind.midbattle(battle, trigger) })
EventHandlers.add(:on_end_battle, :mg_hind, proc { |outcome, _can_lose| MGHind.ended(outcome) })

# en el combate es el Hind de Liquid, no uno "salvaje" (solo su nombre, como "{1} salvaje" o "{1} rival" en la traduccion); y al usar
# Vuelo, baja por debajo de la azotea (MGS1: se esconde, solo se oye)
class Battle::Battler
  alias __mg_hind_pbThis pbThis unless method_defined?(:__mg_hind_pbThis)
  def pbThis(lowerCase = false) = @species == :HINDD ? name : __mg_hind_pbThis(lowerCase)
end

class Battle::Move::TwoTurnAttackInvulnerableInSky
  alias __mg_hind_charging pbChargingTurnMessage unless method_defined?(:__mg_hind_charging)
  def pbChargingTurnMessage(user, targets)
    return __mg_hind_charging(user, targets) if user.species != :HINDD
    @battle.pbDisplay(_INTL("¡{1} baja por debajo de la azotea! Se oye el rotor, pero no se le ve...", user.pbThis))
  end
end

# las especies propias que no son Pokemon de verdad (Flags = MGNoDex: el Hind D) no salen en la Pokedex ni cuentan como vistas
module MGNoDex
  def self.hidden?(species) = GameData::Species.try_get(species)&.has_flag?("MGNoDex")
end

module GameData
  class Species
    class << self
      alias __mg_nodex_each_species each_species unless method_defined?(:__mg_nodex_each_species)
      def each_species(&block) = __mg_nodex_each_species { |s| block.call(s) if !s.has_flag?("MGNoDex") }
    end
  end
end

class Player::Pokedex
  %i[set_seen set_owned register].each do |m|
    alias_method :"__mg_nodex_#{m}", m unless method_defined?(:"__mg_nodex_#{m}")
    define_method(m) { |species, *args| send(:"__mg_nodex_#{m}", species, *args) if !MGNoDex.hidden?(species.is_a?(Pokemon) ? species.species : species) }
  end
  alias __mg_nodex_register_last_seen register_last_seen unless method_defined?(:__mg_nodex_register_last_seen)
  def register_last_seen(pkmn) = (__mg_nodex_register_last_seen(pkmn) if !MGNoDex.hidden?(pkmn.species))
end

class Scene_Map
  alias __mg_hind_update_spritesets updateSpritesets unless method_defined?(:__mg_hind_update_spritesets) || private_method_defined?(:__mg_hind_update_spritesets)
  def updateSpritesets(*args)
    __mg_hind_update_spritesets(*args)
    MGHind.update
  end
end
