#===============================================================================
# Pokemon Metal Gear: el calor del alto horno (el autor: "que de sensacion de que irradia calor el escenario"; la D de las pruebas de
# tools/calor_horno.py, con mucha menos distorsion y las ascuas mucho mas pequenas, pero que se vean):
#   - un tono algo calido (su tiempo, :MGHeat en los metadatos del mapa: como el frio del viento helado del Pasillo, al reves)
#   - el resplandor: la luz del metal fundido en lo de alrededor (Pictures/horno_resplandor, sumada), que respira despacio; en el
#     escenario, no en los personajes
#   - ascuas: puntitos que salen del metal a la vista, suben con un leve vaiven y se enfrian hasta apagarse
#   - el aire caliente sobre el metal: el metal fundido va en su capa (Pictures/horno_metal_0..3, de tools/calor_horno.py; en el mapa, su
#     foso es un autotile vacio, solo para su paso), justo debajo de las baldosas, y ondula despacio; las pasarelas, el suelo y los
#     personajes, quietos (el autor; por la rejilla, el metal de debajo tambien ondula)
#   - la sombra en el metal de quien va por arriba (Snake y los soldados, el autor): su silueta boca abajo (de los pies hacia abajo, la cabeza
#     lejos: el autor), aplastada y oscura; entre el metal y las baldosas, asi que solo se ve en el metal (tambien por la rejilla)
# Y su sonido de fondo, el BGS "Horno" (tools/horno.rb). En los tuneles de lava de la isla Akun (139), lo mismo menos la sombra en el
# metal (alli no hay pasarelas sobre la lava).
#===============================================================================
GameData::Weather.register({
  :id        => :MGHeat,
  :id_number => 22,
  :category  => :None,
  :tone_proc => proc { |_strength| Tone.new(12, 2, -10, 0) }
})

module MGHeat
  PICS = { 115 => %w[horno_resplandor horno_metal_],                     # el alto horno, y los tuneles de lava de la isla Akun (el autor): su
           139 => %w[tuneles_resplandor tuneles_lava_],                   #   resplandor y su lava, que ondula (tools/blocks/tuneles_blocks.py);
           157 => nil }                                                   #   la guarida de Moltres, solo las ascuas (su lava, la del mapa)
  MAPS = PICS.keys
  CAST_MAPS = [115]                                                       # (la sombra en el metal, de quien va por las pasarelas: solo el horno)
  PULSE, GLOW = 2.6, 184..255                                             # el resplandor: cada cuanto respira y entre que opacidades
  RATE, LIFE, RISE, SWAY = 24.0, 1.6..2.8, 30..56, 2..6                   # ascuas: por segundo (en pantalla), vida (s), lo que suben (px/s) y su vaiven (px)
  COLORS = [[255, 248, 220], [255, 150, 58], [218, 78, 30], [158, 44, 22]]  # (del blanco al rojo, al enfriarse; el blanco dura
  COOL = [0.12, 0.4, 0.7]                                                 #   poco: sobre el metal se ven el naranja y el rojo)
  RIM = [140, 44, 20, 120]                                                # (su borde)
  WAVE = [2, 240, 55]                                                     # el metal: 2 pixeles, ondas largas que suben despacio (55 grados por
                                                                          #   segundo, una cada 6,5 s: el motor no avanza la fase solo; el autor)
  FRAME = 0.25                                                            # (sus 4 fotogramas: como los autotiles de Essentials)
  CAST = [0, 0, 1.0, 55]                                                  # la sombra en el metal: desplazada (px a la derecha y abajo desde los pies:
  #                                                                         ninguno, sale de ellos; el autor),
  CAST_COLOR = Color.new(10, 14, 24, 255)                                 #   aplastada y su opacidad (la de las pasarelas en el metal, mas o menos)
  module_function

  def update
    return dispose if !MAPS.include?($game_map&.map_id) || !$scene.is_a?(Scene_Map)
    return dispose if @map && @map != $game_map.map_id                    # (de un mapa con calor a otro: lo suyo, de nuevo)
    @map = $game_map.map_id
    vp = Spriteset_Map.viewport; now = System.uptime; dt = [now - (@last || now), 0.1].min; @last = now
    ox, oy = $game_map.display_x / Game_Map::X_SUBPIXELS, $game_map.display_y / Game_Map::Y_SUBPIXELS
    glow_pic, lava_pic = PICS[@map]
    return embers(vp, dt, ox, oy) if !glow_pic                            # (sin resplandor ni capa de lava: solo las ascuas)
    @glow ||= Sprite.new(vp).tap { |s| s.bitmap = RPG::Cache.picture(glow_pic); s.zoom_x = s.zoom_y = 2; s.blend_type = 1; s.z = 1 }   # (sobre el suelo y las
    #                                                                       pasarelas, bajo los personajes: la luz es del escenario; encima, los lavaba)
    @glow.x, @glow.y = -ox, -oy
    k = (Math.sin(2 * Math::PI * now / PULSE) + 1) / 2; @glow.opacity = GLOW.begin + ((GLOW.end - GLOW.begin) * k)
    @metal ||= Sprite.new(vp).tap { |s| s.z = -2; s.wave_amp, s.wave_length = WAVE[0], WAVE[1] }   # (bajo las baldosas, z 0, y las sombras)
    @metal.bitmap = RPG::Cache.picture("#{lava_pic}#{(now / FRAME).floor % 4}")
    @metal.x, @metal.y = -ox, -oy; @metal.wave_phase = (now * WAVE[2]) % 360
    embers(vp, dt, ox, oy)
    cast(vp) if CAST_MAPS.include?(@map)
  end

  def cast(vp)                                                            # (la sombra en el metal de cada personaje de arriba)
    @cast ||= {}; seen = {}
    MGShadows.characters($scene.spriteset).each do |spr|
      ch = spr.character
      next if !ch || !spr.bitmap || !spr.visible || spr.opacity == 0 || ch.transparent || ch.character_name !~ MGShadows::CASTERS || !MGLevel.upper?(ch)
      seen[ch.object_id] = true
      s = (@cast[ch.object_id] ||= Sprite.new(vp).tap { |c| c.z = -1; c.color = CAST_COLOR; c.zoom_y = CAST[2] })
      r = spr.src_rect; fh = spr.bitmap.height / 4; band = r.y / fh * fh    # (su fotograma, boca abajo en la hoja volteada: los pies arriba)
      s.bitmap = flipped(spr.bitmap); s.src_rect.set(r.x, band + fh - (r.y - band) - r.height, r.width, r.height)
      s.ox, s.oy = spr.ox, r.height - spr.oy
      s.x, s.y = spr.x + CAST[0], spr.y + CAST[1]; s.opacity = CAST[3] * spr.opacity / 255
    end
    @cast.reject! { |id, s| seen[id] ? false : (s.dispose; true) }
  end

  def flipped(bmp)                                                        # (la hoja de un personaje con cada fotograma boca abajo, una vez por hoja: el
    @flip ||= {}                                                          #   motor no voltea un sprite en vertical; con zoom negativo no se dibuja)
    @flip.delete_if { |b, f| b.disposed? && (f.dispose; true) }
    @flip[bmp] ||= begin
      fh = bmp.height / 4; f = Bitmap.new(bmp.width, bmp.height)
      bmp.height.times { |y| f.blt(0, (y / fh * fh) + fh - 1 - (y % fh), bmp, Rect.new(0, y, bmp.width, 1)) }
      f
    end
  end

  def lava                                                                # (el metal a la vista: su autotile, el primero, sin nada encima)
    @lava ||= {}
    @lava[$game_map.map_id] ||= begin
      d = $game_map.data
      (0...d.ysize).flat_map { |y| (0...d.xsize).select { |x| d[x, y, 0].between?(48, 95) && d[x, y, 1] == 0 && d[x, y, 2] == 0 }.map { |x| [x, y] } }
    end
  end

  def dots                                                                # (un pixel de arte de cada color, con un borde suave en cruz,
    @dots = nil if @dots&.first&.disposed?                                #   rojo oscuro: sobre el metal hace de contorno; en lo oscuro,
    @dots ||= COLORS.map do |c|                                           #   casi no se nota)
      Bitmap.new(6, 6).tap do |b|
        [[2, 0], [0, 2], [4, 2], [2, 4]].each { |x, y| b.fill_rect(x, y, 2, 2, Color.new(*RIM)) }
        b.fill_rect(2, 2, 2, 2, Color.new(*c))
      end
    end
  end

  def embers(vp, dt, ox, oy)
    @embers ||= []
    x0, y0 = ox / 32, oy / 32; seen = lava.select { |x, y| x.between?(x0, x0 + 16) && y.between?(y0, y0 + 12) }
    @due = (@due || 0) + (RATE * dt)
    while @due >= 1
      @due -= 1
      next if seen.empty?
      x, y = seen.sample                                                  # (una apagada, si la hay; si no, otra)
      e = @embers.find { |o| o[:t] >= o[:life] } || (@embers << { s: Sprite.new(vp).tap { |sp| sp.z = 860 } }).last
      e.merge!(x: (x * 32) + rand(32), y: (y * 32) + rand(32), t: 0.0, life: rand(LIFE), rise: rand(RISE), sway: rand(SWAY), ph: rand * 6.3)
    end
    @embers.each do |e|
      s = e[:s]; e[:t] += dt; u = e[:t] / e[:life]
      next s.visible = false if u >= 1
      s.visible = true; s.bitmap = dots[COOL.count { |c| u >= c }]
      s.x = (e[:x] + (Math.sin(e[:ph] + (e[:t] * 3.2)) * e[:sway])).round / 2 * 2 - ox - 2
      s.y = (e[:y] - (e[:rise] * e[:t])).round / 2 * 2 - oy - 2
      s.opacity = (u < 0.65 ? 255 : 255 * (1 - u) / 0.35) * (0.8 + (0.2 * Math.sin(e[:ph] + (e[:t] * 17))))   # (enteras casi toda su vida,
      #                                                                     titilando; al final se apagan)
    end
  end

  def dispose
    @glow&.dispose; @metal&.dispose; @glow = @metal = nil
    @cast&.each_value(&:dispose); @cast = nil
    @embers&.each { |e| e[:s].dispose }; @embers = nil; @last = nil; @map = nil
  end
end

class Scene_Map
  alias __mg_heat_update_spritesets updateSpritesets unless method_defined?(:__mg_heat_update_spritesets) || private_method_defined?(:__mg_heat_update_spritesets)
  def updateSpritesets(*args)
    __mg_heat_update_spritesets(*args)
    MGHeat.update
  end
  alias __mg_heat_dispose_spritesets disposeSpritesets unless method_defined?(:__mg_heat_dispose_spritesets) || private_method_defined?(:__mg_heat_dispose_spritesets)
  def disposeSpritesets(*args)
    MGHeat.dispose
    __mg_heat_dispose_spritesets(*args)
  end
end
