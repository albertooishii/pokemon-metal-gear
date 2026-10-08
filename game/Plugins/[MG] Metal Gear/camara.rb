#===============================================================================
# Pokemon Metal Gear: camara de combate estilo B/N.
# Mientras eliges orden (menu de mando y de lucha) el escenario "respira": zoom y
# desplazamiento suaves del fondo, las bases y los Pokemon. La interfaz no se mueve.
# Al salir del menu todo vuelve a su sitio exacto (las animaciones no se ven afectadas).
#===============================================================================
class Battle::Scene
  MG_CAM_ZOOM  = 0.02    # amplitud del zoom (sobre una base de 1.03 para no ver bordes)
  MG_CAM_PAN_X = 5
  MG_CAM_PAN_Y = 2

  def mg_cam_sprites
    keys = ["battle_bg", "battle_bg2", "base_0", "base_1"]
    @battle.battlers.each_index { |i| keys.push("pokemon_#{i}", "shadow_#{i}") }
    keys.map { |k| @sprites[k] }.compact.reject(&:disposed?)
  end

  def mg_cam_start
    return if @mg_cam
    @mg_cam = { t0: System.uptime, base: mg_cam_sprites.map { |s| [s, s.x, s.y, s.zoom_x, s.zoom_y] } }
  end

  def mg_cam_stop
    return if !@mg_cam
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
    dy = MG_CAM_PAN_Y * Math.sin(t * 0.8)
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
