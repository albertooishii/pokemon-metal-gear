#===============================================================================
# Pokemon Metal Gear: la oscuridad de los mapas oscuros (DarkMap en los PBS: los conductos) con "Caruban's Dynamic Darkness": un
# circulo de luz alrededor de Snake, la que entra por las rejillas, las bocas y los huecos, y con las gafas de vision nocturna
# puestas se ve todo (en el verde de la vision nocturna, minas.rb).
#===============================================================================
class DarknessSprite
  LIGHTS = /^(Rejilla|Boca|Hueco)/                                       # (eventos por los que entra luz)
  LIGHT_SIZE = 72

  alias __mg_light_get_event_properties get_event_properties
  def get_event_properties(event)
    props = __mg_light_get_event_properties(event)
    props.merge!(has_light: true, glow_size: LIGHT_SIZE, is_static: true) if event.name =~ LIGHTS
    props
  end

  alias __mg_nvg_refresh refresh
  def refresh(force = false)
    if MGMines.nvg?
      @darkness.clear if !@mg_nvg
      @mg_nvg = true
      return
    end
    force = true if @mg_nvg
    @mg_nvg = false
    __mg_nvg_refresh(force)
  end
end
