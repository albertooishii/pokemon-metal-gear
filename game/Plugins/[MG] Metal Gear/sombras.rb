#===============================================================================
# Pokemon Metal Gear: la sombra de los personajes. Una ovalada fija bajo los pies (tumbado, a lo largo del cuerpo; como en Pokemon Añil: Pictures/sombra_suelo, de
# tools/sombra_suelo.py), tambien al saltar; no en la hierba ni en el agua, ni si el personaje esta escondido, tapado o sin grafico; ni los
# charcos del suelo (eventos "Charco": la mancha de Otacon, otacon_mancha, empieza como su nombre), ni lo que flota dentro de un tanque (un evento
# desplazado 40 px o mas hacia arriba con offset(): los Pokemon de los tanques del laboratorio secreto; su sombra caia en el suelo de delante).
#===============================================================================
module MGShadows
  CASTERS = /^(snake|genome|baker|otacon|meryl|anderson|johnny|raven|ocelot|ninja|mantis|liquid|trainer|NPC|girl|boy|Followers|\$trineo)/i   # (personajes; y los objetos que lanza Mantis, mantis_objetos)
  STAND = ["sombra_suelo", 0, -4]                                 # (la imagen y su centro, desde los pies)
  SPECIAL = { "$trineo" => ["sombra_trineo", 0, -88] }            # (el trineo del final: bajo sus patines; MGSled la lleva igual al bajar)
  PRONE = { 2 => ["sombra_tumbado_largo", 0, -26], 8 => ["sombra_tumbado_largo", 0, -28], 4 => ["sombra_tumbado_lado", 2, -9], 6 => ["sombra_tumbado_lado", -2, -9] }
  module_function

  def update(spriteset)
    reset if spriteset != @spriteset
    @spriteset = spriteset
    return if !spriteset
    @ground ||= {}; @shape ||= {}
    seen = {}
    characters(spriteset).each do |spr|
      ch = spr.character
      next if !ch
      seen[ch.object_id] = true
      s = (@ground[ch.object_id] ||= Sprite.new(spr.viewport))
      s.visible = ch.character_name =~ CASTERS && !(ch.is_a?(Game_Event) && (ch.name == "Charco" || ch.y_offset.to_i <= -40)) && spr.visible && !ch.transparent && ch.bush_depth == 0 && spr.opacity > 0 && !MGBehind.covered?(ch) &&
                  !ch.instance_variable_get(:@always_on_top) ? true : false   # (ni lo que va por encima de todo: los Pokemon cuervo posados sobre Raven)
      next if !s.visible
      shape = SPECIAL[ch.character_name] || (ch.character_name.include?("crouch") ? PRONE[ch.direction] : STAND)
      if !shape.equal?(@shape[ch.object_id])                         # (al tumbarse o al girarse)
        @shape[ch.object_id] = shape
        s.bitmap = RPG::Cache.picture(shape[0]); s.ox = s.bitmap.width / 2; s.oy = s.bitmap.height / 2
      end
      s.x, s.y, s.z = ch.screen_x + shape[1], ch.screen_y_ground + shape[2], spr.z - 1   # (del personaje: su sprite puede ir recortado, MGBehind)
      MGBehind.trim_shadow(s, ch)
      s.opacity = spr.opacity
    end
    @ground.reject! { |id, s| seen[id] ? false : (s.dispose; @shape.delete(id); true) }   # (la de quien ya no esta: un salvaje vencido, VOE, que se quita del mapa)
  end

  def characters(spriteset)                                              # (los sprites de los personajes del mapa, Snake incluido: tambien su
    sprites = spriteset&.instance_variable_get(:@character_sprites) || []   #   sombra en el metal del alto horno, calor_horno.rb)
    player = $scene.spritesetGlobal&.playersprite rescue nil
    sprites + [player].compact
  end

  def reset
    @ground&.each_value(&:dispose)
    @ground = {}; @shape = {}
  end
end

class Scene_Map
  alias __mg_shadows_update_spritesets updateSpritesets unless method_defined?(:__mg_shadows_update_spritesets) || private_method_defined?(:__mg_shadows_update_spritesets)
  def updateSpritesets(*args)
    __mg_shadows_update_spritesets(*args)
    MGShadows.update(spriteset)
  end
end
