#===============================================================================
# Pokemon Metal Gear: camara de combate estilo B/N.
# Mientras eliges orden (menu de mando y de lucha) el escenario "respira": zoom y
# desplazamiento suaves del fondo, las bases y los Pokemon. La interfaz no se mueve.
# Al salir del menu todo vuelve a su sitio exacto (las animaciones no se ven afectadas).
# Con un jefe grande que se sale de la pantalla por arriba (los agrandados de MGBattleLook: REX, los dominantes), de vez en cuando la
# camara sube a verle entero, como en los Gigamax de Espada y Escudo: baja la escena lo que se sale (con un margen; MG_CAM_RISE, como
# mucho), se queda un momento y vuelve. El hueco que deja el fondo arriba, con su franja de arriba en espejo (techo, cielo oscuro...)
#===============================================================================
class Battle::Scene
  MG_CAM_ZOOM  = 0.02    # amplitud del zoom (sobre una base de 1.03 para no ver bordes)
  MG_CAM_PAN_X = 5
  MG_CAM_PAN_Y = 2
  MG_CAM_RISE = 110                                     # (la subida, como mucho, en px; con su margen de 16)
  MG_CAM_RISE_T = [2.0, 1.5, 2.0, 1.5, 2.0]            # (espera, sube, se queda, vuelve, espera: el ciclo, en segundos)

  def mg_cam_sprites
    keys = ["battle_bg", "battle_bg2", "base_0", "base_1"]
    @battle.battlers.each_index { |i| keys.push("pokemon_#{i}", "shadow_#{i}") }
    keys.map { |k| @sprites[k] }.compact.reject(&:disposed?)
  end

  def mg_cam_start
    return if @mg_cam
    @mg_cam = { t0: System.uptime, base: mg_cam_sprites.map { |s| [s, s.x, s.y, s.zoom_x, s.zoom_y] } }
    mg_cam_rise_setup
  end

  def mg_cam_rise_setup                                  # (cuanto se sale el jefe por arriba y el relleno del fondo)
    z = MGBattleLook.zoom
    boss = @sprites["pokemon_1"]
    return if !z || z == 1 || !boss || boss.disposed? || !boss.visible || !boss.bitmap
    out = -(boss.y - (boss.oy * boss.zoom_y)).round
    return if out <= 0
    rise = [out + 16, MG_CAM_RISE].min
    bg = @sprites["battle_bg"]
    if bg&.bitmap
      h = [rise + 8, bg.bitmap.height].min; b = Bitmap.new(bg.bitmap.width, h)
      h.times { |i| b.blt(0, i, bg.bitmap, Rect.new(0, h - 1 - i, bg.bitmap.width, 1)) }   # (su franja de arriba, en espejo)
      top = Sprite.new(@viewport); top.bitmap = b; top.z = bg.z
      top.x, top.y, top.zoom_x, top.zoom_y = bg.x, bg.y - h, bg.zoom_x, bg.zoom_y
      @mg_cam[:top] = top; @mg_cam[:base] << [top, top.x, top.y, top.zoom_x, top.zoom_y]
    end
    @mg_cam[:rise] = rise
  end

  def mg_cam_rise(t)                                     # (lo que sube ahora: 0..rise, suave)
    r = @mg_cam[:rise] or return 0
    w, up, hold, down, rest = MG_CAM_RISE_T; c = (t % MG_CAM_RISE_T.sum)
    u = if c < w then 0
        elsif c < w + up then (c - w) / up
        elsif c < w + up + hold then 1
        elsif c < w + up + hold + down then 1 - ((c - w - up - hold) / down)
        else 0
        end
    r * u * u * (3 - (2 * u))
  end

  def mg_cam_stop
    return if !@mg_cam
    (top = @mg_cam[:top]) && (top.bitmap.dispose; top.dispose)
    @mg_cam[:base].each do |s, x, y, zx, zy|
      next if s.disposed?
      s.x = x; s.y = y; s.zoom_x = zx; s.zoom_y = zy
    end
    @mg_cam = nil
  end

  def mg_cam_apply
    return if !@mg_cam
    t = System.uptime - @mg_cam[:t0]
    k  = 1.03 + MG_CAM_ZOOM * Math.sin(t * 0.9)
    dx = MG_CAM_PAN_X * Math.sin(t * 0.55)
    dy = (MG_CAM_PAN_Y * Math.sin(t * 0.8)) + mg_cam_rise(t)
    cx, cy = Graphics.width / 2, 160
    @mg_cam[:base].each do |s, x, y, zx, zy|
      next if s.disposed?
      s.x = (cx + ((x - cx) * k) + dx).round
      s.y = (cy + ((y - cy) * k) + dy).round
      s.zoom_x = zx * k; s.zoom_y = zy * k
    end
  end

  alias __mg_cam_frame pbFrameUpdate unless method_defined?(:__mg_cam_frame) || private_method_defined?(:__mg_cam_frame)
  def pbFrameUpdate(cw = nil)
    __mg_cam_frame(cw)
    mg_cam_apply
  end

  alias __mg_cam_cmd pbCommandMenuEx unless method_defined?(:__mg_cam_cmd) || private_method_defined?(:__mg_cam_cmd)
  def pbCommandMenuEx(*args, &block)
    mg_cam_start
    __mg_cam_cmd(*args, &block)
  ensure
    mg_cam_stop
  end

  alias __mg_cam_fight pbFightMenu unless method_defined?(:__mg_cam_fight) || private_method_defined?(:__mg_cam_fight)
  def pbFightMenu(*args, &block)
    mg_cam_start
    __mg_cam_fight(*args, &block)
  ensure
    mg_cam_stop
  end
end
