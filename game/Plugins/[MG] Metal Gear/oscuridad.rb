#===============================================================================
# Pokemon Metal Gear: la oscuridad de los mapas oscuros (DarkMap en los PBS: los conductos) con "Caruban's Dynamic Darkness": un
# circulo de luz alrededor de Snake, la que entra por las rejillas, las bocas y los huecos, y con las gafas de vision nocturna
# puestas se ve todo (en el verde de la vision nocturna, minas.rb).
#===============================================================================
[98, 108, 109].each { |m| Settings::OPACITY_DARK_MAP_BY_ID[m] = 238 }  # (la Cueva, mas oscura donde no hay luz, y la planta baja de la Torre B
                                                                        #   y su pasillo, igual; los conductos, como estaban)

class DarknessSprite
  LIGHTS = /^(Rejilla|Boca|Hueco|Linterna)/                              # (eventos por los que entra luz; las linternas de la Cueva)
  LIGHT = " glowstatic glowsize(%d)"                                    # (como las marca el plugin en el nombre del evento)
  # zonas con luz propia (mapa => rectangulos de casillas [x0, y0, x1, y1], incluidas): se pintan en las mismas pasadas que los circulos
  # de luz del plugin (del anillo mas oscuro al mas claro), asi se suman con ellos sin costuras; el borde, suave hacia dentro. En la
  # Cueva, la escalera de cemento de la entrada (la sala de arriba, a oscuras: la alumbra el Arcanine de Meryl al pasar) y el cemento de
  # la salida con su pasillo
  LIT_ZONES = { 98 => [[15, 61, 20, 72], [52, 7, 65, 19], [55, 18, 62, 24]] }
  ZONE_EDGE = 6                                                         # (px que se mete el borde en cada pasada)
  NUMFADES = 6                                                          # (las pasadas del plugin)

  # por encima del mapa y por debajo de lo de la pantalla (ayudas 4800, radar 5050, codec 5200, rejillas 9000...): el plugin la pone en
  # 99998 y el radar salia a oscuras
  alias __mg_dark_initialize initialize
  def initialize(*args)
    __mg_dark_initialize(*args)
    self.z = 4700
  end

  alias __mg_zone_draw_circle drawCircle
  def drawCircle(cx, cy, numfades, i, *args)
    zones_upto(numfades, i)
    __mg_zone_draw_circle(cx, cy, numfades, i, *args)
  end

  def zones_upto(numfades, i)
    zones = LIT_ZONES[$game_map.map_id] or return
    while @mg_zone_pass < i
      @mg_zone_pass += 1
      c = Color.new(0, 0, 0, pbGetDarknessOpacity.to_f * (numfades - @mg_zone_pass) / numfades); inset = (@mg_zone_pass - 1) * ZONE_EDGE
      zones.each do |x0, y0, x1, y1|
        sx, sy = MGMoveAnim.tile_screen(x0, y0)
        @darkness.fill_rect(sx - 16 + inset, sy - 32 + inset, ((x1 - x0 + 1) * 32) - (inset * 2), ((y1 - y0 + 1) * 32) - (inset * 2), c)
      end
    end
  end

  alias __mg_nvg_refresh refresh
  def refresh
    if MGMines.nvg?
      @darkness.clear
      return
    end
    $mg_darkness_refresh = true                                         # (mientras se dibuja, esos eventos se leen como luces)
    @mg_zone_pass = 0
    __mg_nvg_refresh
    zones_upto(NUMFADES, NUMFADES) if @radius < radiusMax               # (las pasadas que no haya hecho ya un circulo)
  ensure
    $mg_darkness_refresh = false
  end
end

class Game_Event
  alias __mg_light_name name
  def name
    n = __mg_light_name
    return n if !$mg_darkness_refresh
    lit = ($game_temp.mg_lit || []).find { |l| Array(l)[0] == @id }
    (n =~ DarknessSprite::LIGHTS || lit) ? n + format(DarknessSprite::LIGHT, lit.is_a?(Array) ? lit[1] : 72) : n
  end
end

class Game_Temp
  attr_accessor :mg_lit                                                 # eventos con luz durante una escena: su numero o [numero, radio en px]
end
