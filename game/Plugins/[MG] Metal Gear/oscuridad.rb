#===============================================================================
# Pokemon Metal Gear: la oscuridad de los mapas oscuros (DarkMap en los PBS: los conductos) con "Caruban's Dynamic Darkness": un
# circulo de luz alrededor de Snake, la que entra por las rejillas, las bocas y los huecos, y con las gafas de vision nocturna
# puestas se ve todo (en el verde de la vision nocturna, minas.rb).
#===============================================================================
class DarknessSprite
  LIGHTS = /^(Rejilla|Boca|Hueco|Linterna)/                              # (eventos por los que entra luz; las linternas de la Cueva)
  LIGHT = " glowstatic glowsize(72)"                                    # (como las marca el plugin en el nombre del evento)

  alias __mg_nvg_refresh refresh
  def refresh
    if MGMines.nvg?
      @darkness.clear
      return
    end
    $mg_darkness_refresh = true                                         # (mientras se dibuja, esos eventos se leen como luces)
    __mg_nvg_refresh
  ensure
    $mg_darkness_refresh = false
  end
end

class Game_Event
  alias __mg_light_name name
  def name
    n = __mg_light_name
    ($mg_darkness_refresh && (n =~ DarknessSprite::LIGHTS || $game_temp.mg_lit&.include?(@id))) ? n + DarknessSprite::LIGHT : n
  end
end

class Game_Temp
  attr_accessor :mg_lit                                                 # eventos con luz durante una escena (a quien sigue la camara)
end
