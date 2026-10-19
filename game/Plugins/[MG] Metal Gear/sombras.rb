#===============================================================================
# Pokemon Metal Gear: las sombras de los personajes. La de la luz de arriba, siempre: su silueta aplastada bajo los pies (no en la hierba
# ni en el agua), y otra dinamica (las del kit Essentials-BW, "Sprite_Shadow" de Genzai
# Kawakami, Rataime, Boushy y Peter O., adaptadas): cerca de una fuente de luz (focos, ventanas, PC, paneles de los ascensores, bocas de conducto...), su silueta tumbada en el
# suelo, hacia fuera de la luz, mas oscura cuanto mas cerca; la de arriba se va borrando a la vez.
#===============================================================================
module MGShadows
  # eventos que dan luz (por su nombre) => hasta donde llega, en px
  SOURCES = { /^Foco/ => 120, /^(Ventana|Chispas)/ => 128, /^(Boca|Rejilla)/ => 96, /^(PC|Panel del ascensor|Boton del ascensor)/ => 96,
              /^(Aplique|Lampara)/ => 176 }                       # (en lo alto de la pared: llegan hasta el suelo del pasillo)
  OPACITY = 150                                                         # la de la sombra pegada a la luz
  CASTERS = /^(snake|genome|baker|otacon|meryl|anderson|johnny|raven|ocelot|ninja|mantis|liquid|trainer|NPC|girl|boy|Followers)/i   # (personajes; y los objetos que lanza Mantis, mantis_objetos)
  module_function

  def update(spriteset)
    reset if spriteset != @spriteset
    @spriteset = spriteset
    return if !spriteset
    sources = $game_map.events.values.filter_map { |e| (r = SOURCES.find { |re, _| e.name =~ re }) && [e, r[1]] }
    sprites = spriteset.instance_variable_get(:@character_sprites) || []
    player = $scene.spritesetGlobal&.playersprite rescue nil
    @shadows ||= {}; @ground ||= {}
    centers = sources.map do |src, range|                               # (el centro de cada luz: la mitad de su dibujo)
      ss = sprites.find { |sp| sp.character == src }
      [src, src.screen_x, src.screen_y - (ss&.bitmap ? ss.src_rect.height / 2 : 16), range]
    end
    (sprites + [player].compact).each do |spr|
      ch = spr.character
      next if !ch
      if ch.character_name !~ CASTERS                                   # (sin grafico de personaje, p. ej. escondido en una escena:
        @ground[ch.object_id]&.visible = false                          #   fuera tambien sus sombras, que si no se quedan en el suelo)
        @shadows.each { |(oid, _), sh| sh.visible = false if oid == ch.object_id }
        next
      end
      lights = centers.map { |src, cx, cy, range| [shadow(spr, ch, src, cx, cy, range), src.id] }
      light, best = lights.max_by(&:first) || [0, nil]                  # (solo la de la luz mas cercana: con varias, salian dos o tres)
      lights.each { |_, id| (sh = @shadows[[ch.object_id, id]]) && id != best && (sh.visible = false) }
      ground(spr, ch, light)
    end
  end

  # la de la luz de arriba (siempre: la luz general): su propia silueta, aplastada bajo los pies (volteada hacia abajo); se borra con la luz
  def ground(spr, ch, light)
    s = (@ground[ch.object_id] ||= Sprite.new(spr.viewport))
    s.visible = spr.visible && !ch.transparent && ch.bush_depth == 0 && spr.opacity > 0 && !spr.bitmap.nil?
    return if !s.visible
    s.bitmap = spr.bitmap; s.src_rect = spr.src_rect; s.ox, s.oy = spr.ox, spr.oy - feet_gap(spr)
    s.angle = 180; s.mirror = !spr.mirror; s.zoom_y = 0.22                 # (girada y en espejo: la misma silueta, boca abajo y aplastada)
    s.color = Color.new(20, 28, 34, 255)
    s.x, s.y, s.z = spr.x, spr.y - feet_gap(spr) - 2, spr.z - 1        # (pegada a los pies)
    s.opacity = 90 * (spr.opacity / 255.0) * [1 - (light * 4), 0].max     # (en cuanto una luz proyecta la suya, se apaga: una sola sombra)
  end

  def shadow(spr, ch, src, cx, cy, range)
    key = [ch.object_id, src.id]
    s = (@shadows[key] ||= Sprite.new(spr.viewport))
    dx = cx - ch.screen_x; dy = cy - (ch.screen_y - 4)
    d = Math.sqrt((dx * dx) + (dy * dy))
    if d > range || ch.transparent || spr.bitmap.nil? || !spr.visible || ch.character_name == ""
      s.visible = false
      return 0
    end
    s.visible = true
    s.bitmap = spr.bitmap; s.src_rect = spr.src_rect
    s.ox, s.oy = spr.ox, spr.oy - feet_gap(spr)
    s.x, s.y, s.z = spr.x, spr.y - feet_gap(spr) - 2, spr.z - 1
    s.color = Color.new(20, 28, 34, 255)                                # (gris azulado oscuro, nada negro)
    s.opacity = OPACITY * (1 - (d / range))
    s.angle = ((57.3 * Math.atan2(dx, dy)) / 90.0).round * 90            # (en las cuatro direcciones: girada sin emborronar)
    s.mirror = s.angle.abs == 180 ? !spr.mirror : spr.mirror            # (hacia abajo, volteada solo en vertical: mira hacia el mismo lado)
    1 - (d / range)                                                     # (lo fuerte que es la luz: borra la sombra fija)
  end

  # las filas vacias que hay bajo los pies en su fotograma (las sombras giran desde los pies, no desde el borde del fotograma)
  def feet_gap(spr)
    r = spr.src_rect; key = [spr.bitmap.object_id, r.x, r.y, r.width, r.height]
    (@gaps ||= {})[key] ||= begin
      b = spr.bitmap; g = 0
      g += 1 while g < r.height - 1 && (0...r.width).step(2).none? { |x| b.get_pixel(r.x + x, r.y + r.height - 1 - g).alpha > 0 }
      g
    end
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
