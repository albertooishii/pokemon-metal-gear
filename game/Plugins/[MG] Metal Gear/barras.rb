#===============================================================================
# Pokemon Metal Gear: barras arriba a la izquierda, como las de MGS1 ("LIFE" y la del jefe, mas larga): cada una, su texto y lo que le
# queda (0..1). Una instancia por quien las usa: el aire del B2 (MGO2, almacen.rb) y la vida en el duelo con Wolf (duelo_wolf.rb).
#   bars = MGBars.new; bars.show([["LIFE", 0.8], ["WOLF", 0.5, 180, MGBars::BOSS]]); bars.hide
#===============================================================================
class MGBars
  ROW_H = 20
  LIFE = Color.new(80, 200, 210)                                        # (la nuestra, cian; la del rival, azul; con poca, roja)
  BOSS = Color.new(80, 150, 230)
  LOW = Color.new(230, 80, 70)

  def show(rows)                                                        # rows: [[texto, 0..1, ancho de la barra (120), color], ...]
    rows = rows.map { |t, v, w, c| [t, v.to_f.clamp(0.0, 1.0), w || 120, c || LIFE] }
    if !@spr || @spr.disposed?
      @vp = Viewport.new(0, 0, Graphics.width, Graphics.height); @vp.z = 99000
      @spr = Sprite.new(@vp); @spr.x = @spr.y = 8; @last = nil
    end
    @spr.visible = true
    key = rows.map { |t, v, w, _| [t, (v * w).round, w] }
    return if key == @last
    @last = key
    w0 = 46 + rows.map { |r| r[2] }.max; h = 4 + (rows.size * ROW_H)
    (@spr.bitmap&.dispose; @spr.bitmap = Bitmap.new(w0, h)) if !@spr.bitmap || @spr.bitmap.width != w0 || @spr.bitmap.height != h
    b = @spr.bitmap; b.clear
    b.fill_rect(0, 0, w0, h, Color.new(10, 14, 20, 170))
    pbSetSmallFont(b); b.font.color = Color.new(220, 235, 240)
    rows.each_with_index do |(t, v, w, c), i|
      y = 2 + (i * ROW_H)
      b.draw_text(6, y + 2, 40, ROW_H, t)
      b.fill_rect(42, y + 5, w + 2, 10, Color.new(30, 40, 50))
      b.fill_rect(43, y + 6, (v * w).round, 8, v <= 0.25 ? LOW : c)
    end
  end

  def hide = (@spr.visible = false if @spr && !@spr.disposed?)
end
