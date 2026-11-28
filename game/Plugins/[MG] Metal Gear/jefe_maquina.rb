#===============================================================================
# Pokemon Metal Gear: los jefes maquina (el Hind D, Metal Gear REX): un jefe unico, una especie propia de tools/pbs.rb (sin Pokedex:
# Flags = MGNoDex), contra 3 de tus Pokemon a la vez (o los que puedan luchar), con el DBK de jefe: PS multiplicados (hp_level), inmune a
# estados, retroceso, KO directo, perder PP o cambiar de tipo, y sin huida; las Poke Ball, desactivadas en su primer turno (su script).
#   MGMachineBoss.start(:ESPECIE, nivel, hp_level, backdrop:, bgm:, intro:, script:, zoom:, hide_bases:, hp:) -> true si se gana (como
#   WildBattle.start); zoom y hide_bases: su aspecto (MGBattleLook, dominante.rb: mas grande, sin plataformas); hp: con que parte de sus PS
#   empieza (REX, tocado por los tajos del Ninja)
#===============================================================================
module MGMachineBoss
  IMMUNE = [:ALLSTATUS, :FLINCH, :OHKO, :ESCAPE, :PPLOSS, :TYPECHANGE]   # (una maquina: ni estados, ni retroceso...)
  module_function

  def start(species, level, hp_level, backdrop:, bgm:, intro:, script:, zoom: 1.0, hide_bases: [], hp: 1.0)
    pk = Pokemon.new(species, level); pk.hp_level = hp_level; pk.immunities = IMMUNE.dup; pk.shiny = false; pk.calc_stats; pk.heal
    pk.hp = [(pk.totalhp * hp).round, 1].max
    n = [$player.able_pokemon_count, 3].min
    setBattleRule("#{n}v1") if n > 1
    setBattleRule("backdrop", backdrop); setBattleRule("battleBGM", bgm); setBattleRule("cannotRun")
    setBattleRule("battleIntroText", intro)
    setBattleRule("midbattleScript", script)
    MGBattleLook.during(zoom: zoom, hide_bases: hide_bases) { WildBattle.start(pk) }
  end

  # el jefe de esta especie en el combate (nil si no esta) y su estado de las fases (un hash del combate)
  def boss(battle, species) = battle.battlers.find { |b| b && b.opposes?(0) && b.species == species }
  def state(battle, key) = (battle.instance_variable_get(key) || battle.instance_variable_set(key, {}))
end
