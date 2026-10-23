#===============================================================================
# Pokemon Metal Gear: la sombra de los personajes. Una ovalada fija bajo los pies (como en Pokemon Añil: Pictures/sombra_suelo, de
# tools/sombra_suelo.py), tambien al saltar; no en la hierba ni en el agua, ni en un hueco de gatear, ni si el personaje esta escondido
# o sin grafico.
#===============================================================================
module MGShadows
  CASTERS = /^(snake|genome|baker|otacon|meryl|anderson|johnny|raven|ocelot|ninja|mantis|liquid|trainer|NPC|girl|boy|Followers)/i   # (personajes; y los objetos que lanza Mantis, mantis_objetos)
  module_function

  def update(spriteset)
    reset if spriteset != @spriteset
    @spriteset = spriteset
    return if !spriteset
    sprites = spriteset.instance_variable_get(:@character_sprites) || []
    player = $scene.spritesetGlobal&.playersprite rescue nil
    @ground ||= {}
    (sprites + [player].compact).each do |spr|
      ch = spr.character
      next if !ch
      s = (@ground[ch.object_id] ||= Sprite.new(spr.viewport).tap { |g| g.bitmap = RPG::Cache.picture("sombra_suelo"); g.ox = g.bitmap.width / 2; g.oy = g.bitmap.height / 2 })
      s.visible = ch.character_name =~ CASTERS && spr.visible && !ch.transparent && ch.bush_depth == 0 && spr.opacity > 0 && !crawling?(ch) ? true : false
      next if !s.visible
      s.x, s.y, s.z = spr.x, ch.screen_y_ground - 4, spr.z - 1
      s.opacity = spr.opacity
    end
  end

  def crawling?(ch) = ($game_map.terrain_tag(ch.x, ch.y).id == :Crawl rescue false)   # (en un hueco de gatear: debajo de algo, sin sombra)

  def reset
    @ground&.each_value(&:dispose)
    @ground = {}
  end
end

class Scene_Map
  alias __mg_shadows_update_spritesets updateSpritesets unless method_defined?(:__mg_shadows_update_spritesets) || private_method_defined?(:__mg_shadows_update_spritesets)
  def updateSpritesets(*args)
    __mg_shadows_update_spritesets(*args)
    MGShadows.update(spriteset)
  end
end
