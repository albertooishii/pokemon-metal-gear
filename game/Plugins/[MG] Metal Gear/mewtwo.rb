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

  # la onda expansiva (el autor: en el crater, contra la unidad del Presidente): un anillo lila que sale de Mewtwo (evento id), crece y se
  # desvanece, con un destello, el temblor de la pantalla, la vibracion del mando y su sonido. El anillo, dibujado aqui (sin imagen aparte)
  def ring_bitmap(r = 120, w = 9)
    b = Bitmap.new(2 * r + 2, 2 * r + 2); c = r + 1
    (0..(2 * r + 1)).each do |y|
      dy = y - c
      next if dy.abs > r
      xo = Math.sqrt((r * r) - (dy * dy)); xi = dy.abs < r - w ? Math.sqrt(((r - w)**2) - (dy * dy)) : 0
      [[-xo, -xi], [xi, xo]].each do |a, z|
        next if z - a < 1
        b.fill_rect((c + a).round, y, (z - a).round, 1, Color.new(214, 196, 255, 230))
        b.fill_rect((c + a).round, y, 1, 1, Color.new(250, 244, 255)) if a < 0                      # (el canto de fuera, mas claro)
        b.fill_rect((c + z).round - 1, y, 1, 1, Color.new(250, 244, 255)) if a >= 0
      end
    end
    b
  end
  def wave(id)
    e = $game_map.events[id] or return
    pbSEPlay("PRSFX- Psycho Boost", 90)
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 99_000
    s = Sprite.new(vp); s.bitmap = ring_bitmap; s.ox = s.bitmap.width / 2; s.oy = s.bitmap.height / 2
    s.x = e.screen_x; s.y = e.screen_y - 24
    $game_screen.start_flash(Color.new(236, 226, 255, 200), 14); $game_screen.start_shake(7, 9, 24)
    MGRumble.pulse(600, 1.0) if defined?(MGRumble)
    t0 = System.uptime
    loop do
      k = [(System.uptime - t0) / 0.8, 1].min
      s.zoom_x = s.zoom_y = 0.05 + (3.2 * k); s.opacity = (255 * (1 - (k * k))).round
      Graphics.update; Input.update; pbUpdateSceneMap
      break if k >= 1
    end
    s.bitmap.dispose; s.dispose; vp.dispose
  end
end

