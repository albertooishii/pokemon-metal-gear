#===============================================================================
# Pokemon Metal Gear: Mewtwo en la cima del crater de la isla Akun (posjuego; docs/isla_mewtwo.md; la escena, tools/crater.rb, el texto
# aprobado por el autor). El combate, como el de un legendario: Mewtwo a nivel 70, con la musica de los legendarios, y se puede capturar. Si
# se le debilita sin capturarlo o se huye, vuelve a su roca y se repite; si se pierde, GAME OVER, como con los jefes. Capturado, desaparece
# de su roca (el interruptor SW_CAUGHT)
#===============================================================================
module MGMewtwo
  SW_CAUGHT = 273                                                         # Mewtwo capturado
  LEVEL = 70
  BGM = "Combate legendario"
  module_function

  def caught? = $game_switches[SW_CAUGHT]

  # el combate: devuelve el resultado de Essentials (1 vencido, 2 perdido, 3 huido, 4 capturado) y lo deja en last
  def battle
    $PokemonGlobal.nextBattleBGM = BGM
    @last = WildBattle.start_core(Pokemon.new(:MEWTWO, LEVEL))
    ($game_switches[SW_CAUGHT] = true; $game_map.need_refresh = true) if @last == 4   # (se va de su roca)
    @last
  end

  def last = @last

  # la onda expansiva (el autor: en el crater, contra la unidad del Presidente; mas fuerte, que lance por los aires a sus Pokemon): dos
  # anillos lilas que salen de Mewtwo (evento id), uno tras otro, crecen hasta salirse de la pantalla y se desvanecen, con un destello, el
  # temblor de la pantalla, la vibracion del mando y su sonido. Y su escudo (shield): una burbuja lila que destella a su alrededor cuando le
  # golpean. Dibujados aqui (sin imagen aparte)
  def ring_bitmap(r = 120, w = 9, fill: nil)
    b = Bitmap.new(2 * r + 2, 2 * r + 2); c = r + 1
    (0..(2 * r + 1)).each do |y|
      dy = y - c
      next if dy.abs > r
      xo = Math.sqrt((r * r) - (dy * dy)); xi = dy.abs < r - w ? Math.sqrt(((r - w)**2) - (dy * dy)) : 0
      b.fill_rect((c - xi).round, y, (2 * xi).round, 1, fill) if fill && xi > 0                   # (dentro, la burbuja)
      [[-xo, -xi], [xi, xo]].each do |a, z|
        next if z - a < 1
        b.fill_rect((c + a).round, y, (z - a).round, 1, Color.new(214, 196, 255, 230))
        b.fill_rect((c + a).round, y, 1, 1, Color.new(250, 244, 255)) if a < 0                      # (el canto de fuera, mas claro)
        b.fill_rect((c + z).round - 1, y, 1, 1, Color.new(250, 244, 255)) if a >= 0
      end
    end
    b
  end
  def center(e) = [e.screen_x, e.screen_y - 26]
  def wave(id)
    e = $game_map.events[id] or return
    pbSEPlay("PRSFX- Psycho Boost", 100)
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 99_000
    bmp = ring_bitmap(120, 12)
    rings = Array.new(2) { s = Sprite.new(vp); s.bitmap = bmp; s.ox = s.oy = bmp.width / 2; s.x, s.y = center(e); s.zoom_x = s.zoom_y = 0; s }
    $game_screen.start_flash(Color.new(244, 236, 255, 255), 24); $game_screen.start_shake(9, 16, 40)
    MGRumble.pulse(1000, 1.0) if defined?(MGRumble)
    t0 = System.uptime
    loop do
      t = System.uptime - t0
      rings.each_with_index do |s, i|                                        # (el segundo, un poco despues)
        k = ((t - (0.22 * i)) / 0.75).clamp(0, 1)
        s.zoom_x = s.zoom_y = k.zero? ? 0 : 0.05 + (4.4 * k); s.opacity = (255 * (1 - (k * k))).round
      end
      Graphics.update; Input.update; pbUpdateSceneMap
      break if t >= 0.97
    end
    rings.each(&:dispose); bmp.dispose; vp.dispose
  end
  def shield(id)
    e = $game_map.events[id] or return
    pbSEPlay("Anim/PRSFX- Barrier", 90)
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 99_000
    s = Sprite.new(vp); s.bitmap = ring_bitmap(48, 4, fill: Color.new(214, 196, 255, 70)); s.ox = s.oy = s.bitmap.width / 2
    s.x, s.y = center(e)
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / 0.5, 1].min
      s.zoom_x = s.zoom_y = 0.85 + (0.2 * k); s.opacity = (255 * (1 - (k**3))).round   # (destella y se apaga)
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    s.bitmap.dispose; s.dispose; vp.dispose
  end
end

