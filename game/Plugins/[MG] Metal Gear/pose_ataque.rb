#===============================================================================
# Pose de ataque (el autor): si el Pokemon rival tiene su tira de ataque, Graphics/Pokemon/Front/<ESPECIE>[_<forma>]_attack.png (con el
# mismo tamano de fotograma que la normal, para que no salte), la lleva puesta mientras dura la animacion de su movimiento (como poco
# MIN segundos, para que se vea tambien en los que no tienen animacion) y vuelve a la suya. Solo de frente: el lado rival.
#===============================================================================
module MGAttackPose
  MIN = 0.4
  module_function
  def file(pkmn)
    return nil if !pkmn || pkmn.egg?
    f = GameData::Species.front_sprite_filename(pkmn.species, pkmn.form, pkmn.gender, pkmn.shiny?, pkmn.shadowPokemon?)
    f && pbResolveBitmap(f.sub(/\.png\z/i, "") + "_attack")
  end
end

class Battle::Scene::BattlerSprite
  def mg_attack_pose(file)
    w = DeluxeBitmapWrapper.new(file, GameData::SpeciesMetrics.get_species_form(@pkmn.species, @pkmn.form, @pkmn.gender == 1))
    w.compile_strip(@pkmn, false); w.setPokemon(@battler, false)
    @mg_pose_normal = @_iconBitmap; @_iconBitmap = w; self.bitmap = w.bitmap
  end
  def mg_attack_pose_end
    return if !@mg_pose_normal
    @_iconBitmap.dispose; @_iconBitmap = @mg_pose_normal; @mg_pose_normal = nil; self.bitmap = @_iconBitmap.bitmap
  end
end

class Battle::Scene
  alias __mg_pose_pbAnimation pbAnimation
  def pbAnimation(moveID, user, targets, hitNum = 0)
    spr = user&.index&.odd? && @sprites["pokemon_#{user.index}"]
    file = spr && !spr.substitute && MGAttackPose.file(spr.pkmn)
    return __mg_pose_pbAnimation(moveID, user, targets, hitNum) if !file
    spr.mg_attack_pose(file); t0 = System.uptime
    __mg_pose_pbAnimation(moveID, user, targets, hitNum)
    (Graphics.update; Input.update; pbUpdate) while System.uptime - t0 < MGAttackPose::MIN
  ensure
    spr.mg_attack_pose_end if file
  end
end
