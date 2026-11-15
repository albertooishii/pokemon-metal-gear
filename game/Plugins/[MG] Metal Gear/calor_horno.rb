#===============================================================================
# Pokemon Metal Gear: el calor del alto horno (el autor: "que de sensacion de que irradia calor el escenario"; la D de las pruebas de
# tools/calor_horno.py, con mucha menos distorsion, las ascuas mucho mas pequenas y tenues y mas resplandor):
#   - un tono algo calido (su tiempo, :MGHeat en los metadatos del mapa: como el frio del viento helado del Pasillo, al reves)
#   - el resplandor: la luz del metal fundido en lo de alrededor (Pictures/horno_resplandor, sumada), que respira despacio; en el
#     escenario, no en los personajes
#   - ascuas: puntitos que salen del metal a la vista, suben con un leve vaiven y se enfrian hasta apagarse
#   - el aire caliente: el mapa ondula muy poco (MGWarp con under: solo el mapa, de un pixel)
# Y su sonido de fondo, el BGS "Horno" (tools/horno.rb).
#===============================================================================
GameData::Weather.register({
  :id        => :MGHeat,
  :id_number => 22,
  :category  => :None,
  :tone_proc => proc { |_strength| Tone.new(12, 2, -10, 0) }
})

module MGHeat
  MAP = 115
  PULSE, GLOW = 2.6, 115..190                                             # el resplandor: cada cuanto respira y entre que opacidades
  RATE, LIFE, RISE, SWAY = 9.0, 1.4..2.6, 30..56, 2..6                    # ascuas: por segundo (en pantalla), vida (s), lo que suben (px/s) y su vaiven (px)
  COLORS = [[255, 236, 170], [250, 176, 80], [214, 100, 40], [150, 56, 26]]   # (del amarillo al rojo, al enfriarse)
  module_function

  def update
    return dispose if $game_map&.map_id != MAP || !$scene.is_a?(Scene_Map)
    vp = Spriteset_Map.viewport; now = System.uptime; dt = [now - (@last || now), 0.1].min; @last = now
    ox, oy = $game_map.display_x / Game_Map::X_SUBPIXELS, $game_map.display_y / Game_Map::Y_SUBPIXELS
    @glow ||= Sprite.new(vp).tap { |s| s.bitmap = RPG::Cache.picture("horno_resplandor"); s.zoom_x = s.zoom_y = 2; s.blend_type = 1; s.z = 1 }   # (sobre el suelo y las
    #                                                                       pasarelas, bajo los personajes: la luz es del escenario; encima, los lavaba)
    @glow.x, @glow.y = -ox, -oy
    k = (Math.sin(2 * Math::PI * now / PULSE) + 1) / 2; @glow.opacity = GLOW.begin + ((GLOW.end - GLOW.begin) * k)
    embers(vp, dt, ox, oy)
    MGWarp.on(amp: 1, length: 180, speed: 180, color: nil, under: true) if !MGWarp.on?
  end

  def lava                                                                # (el metal a la vista: su autotile, el primero, sin nada encima)
    @lava ||= {}
    @lava[$game_map.map_id] ||= begin
      d = $game_map.data
      (0...d.ysize).flat_map { |y| (0...d.xsize).select { |x| d[x, y, 0].between?(48, 95) && d[x, y, 1] == 0 && d[x, y, 2] == 0 }.map { |x| [x, y] } }
    end
  end

  def dots                                                                # (un pixel de arte, de cada color)
    @dots = nil if @dots&.first&.disposed?
    @dots ||= COLORS.map { |c| Bitmap.new(2, 2).tap { |b| b.fill_rect(0, 0, 2, 2, Color.new(*c)) } }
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
      s.visible = true; s.bitmap = dots[[(u * COLORS.size).floor, COLORS.size - 1].min]
      s.x = (e[:x] + (Math.sin(e[:ph] + (e[:t] * 3.2)) * e[:sway])).round / 2 * 2 - ox
      s.y = (e[:y] - (e[:rise] * e[:t])).round / 2 * 2 - oy
      s.opacity = 150 * ((1 - u)**0.8)                                    # (tenues)
    end
  end

  def dispose
    MGWarp.off if @glow && MGWarp.on?
    @glow&.dispose; @glow = nil
    @embers&.each { |e| e[:s].dispose }; @embers = nil; @last = nil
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
