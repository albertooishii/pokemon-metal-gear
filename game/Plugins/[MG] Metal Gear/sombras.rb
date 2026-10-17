#===============================================================================
# Pokemon Metal Gear: las sombras de los personajes. Una fija bajo los pies, siempre (como en Pokemon Añil: Pictures/sombra_suelo, de
# tools/sombra_suelo.py; no en la hierba ni en el agua), y otra dinamica (las del kit Essentials-BW, "Sprite_Shadow" de Genzai
# Kawakami, Rataime, Boushy y Peter O., adaptadas): cerca de una fuente de luz (los focos del helipuerto), su silueta tumbada y
# aplanada en el suelo, hacia fuera de la luz, mas oscura cuanto mas cerca; la fija se va borrando a la vez.
#===============================================================================
module MGShadows
  SOURCES = /^Foco/                                                     # (eventos que dan luz)
  RANGE = 120                                                           # px: mas lejos, sin sombra
  OPACITY = 100                                                         # la de la sombra pegada a la luz
  FLAT = 0.5                                                            # la silueta, aplanada a la mitad (pixeles enteros)
  CASTERS = /^(snake|genome|baker|otacon|meryl|anderson|johnny|raven|ocelot|ninja|mantis|liquid|trainer|NPC|girl|boy)/i   # (personajes)
  module_function

  def update(spriteset)
    reset if spriteset != @spriteset
    @spriteset = spriteset
    return if !spriteset
    sources = $game_map.events.values.select { |e| e.name =~ SOURCES }
    sprites = spriteset.instance_variable_get(:@character_sprites) || []
    player = $scene.spritesetGlobal&.playersprite rescue nil
    @shadows ||= {}; @ground ||= {}
    centers = sources.map do |src|                                      # (el centro de cada luz: la mitad de su dibujo)
      ss = sprites.find { |sp| sp.character == src }
      [src, src.screen_x, src.screen_y - (ss ? ss.src_rect.height / 2 : 16)]
    end
    (sprites + [player].compact).each do |spr|
      ch = spr.character
      next if !ch || ch.character_name !~ CASTERS
      light = centers.map { |src, cx, cy| shadow(spr, ch, src, cx, cy) }.max || 0
      ground(spr, ch, light)
    end
  end

  def ground(spr, ch, light)                                            # (la fija: bajo los pies, tambien al saltar; se borra con la luz)
    s = (@ground[ch.object_id] ||= Sprite.new(spr.viewport).tap { |g| g.bitmap = RPG::Cache.picture("sombra_suelo"); g.ox = g.bitmap.width / 2; g.oy = g.bitmap.height / 2 })
    s.visible = spr.visible && !ch.transparent && ch.bush_depth == 0 && spr.opacity > 0
    return if !s.visible
    s.x, s.y, s.z = spr.x, ch.screen_y_ground - 4, spr.z - 1
    s.opacity = spr.opacity * (1 - light)
  end

  def shadow(spr, ch, src, cx, cy)
    key = [ch.object_id, src.id]
    s = (@shadows[key] ||= Sprite.new(spr.viewport))
    dx = cx - ch.screen_x; dy = cy - (ch.screen_y - 4)
    d = Math.sqrt((dx * dx) + (dy * dy))
    if d > RANGE || ch.transparent || spr.bitmap.nil? || !spr.visible || ch.character_name == ""
      s.visible = false
      return 0
    end
    s.visible = true
    s.bitmap = spr.bitmap; s.src_rect = spr.src_rect
    s.ox, s.oy = spr.ox, spr.oy
    s.x, s.y, s.z = spr.x, spr.y - 4, spr.z - 1
    s.color = Color.new(20, 28, 34, 255)                                # (gris azulado oscuro, nada negro)
    s.opacity = OPACITY * (1 - (d / RANGE))
    s.angle = ((57.3 * Math.atan2(dx, dy)) / 90.0).round * 90            # (en las cuatro direcciones: girada sin emborronar)
    s.zoom_y = FLAT
    1 - (d / RANGE)                                                     # (lo fuerte que es la luz: borra la sombra fija)
  end

  def reset
    [@shadows, @ground].each { |h| h&.each_value(&:dispose) }
    @shadows = {}; @ground = {}
  end
end

class Scene_Map
  alias __mg_shadows_update_spritesets updateSpritesets unless method_defined?(:__mg_shadows_update_spritesets) || private_method_defined?(:__mg_shadows_update_spritesets)
  def updateSpritesets(*args)
    __mg_shadows_update_spritesets(*args)
    MGShadows.update(spriteset)
  end
end
