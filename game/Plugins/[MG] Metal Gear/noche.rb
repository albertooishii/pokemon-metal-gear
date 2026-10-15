#===============================================================================
# Pokemon Metal Gear: Shadow Moses siempre de noche (MGS1 transcurre de madrugada).
# Los mapas exteriores (Outdoor = true, p. ej. el Helipuerto) llevan el tono nocturno; los fondos de combate
# ya estan pintados de noche. Los focos no se oscurecen: son luz.
#===============================================================================
module PBDayNight
  NIGHT_TONE = Tone.new(-45, -40, 0, 35)               # noche fria y natural (la de Essentials tira a morado)
  class << self
    attr_accessor :mg_any_time                            # (comprobando una evolucion: cualquier hora vale, ver abajo)
    def isNight?(_time = nil) = true
    def isDay?(_time = nil) = !!@mg_any_time
    def isMorning?(_time = nil) = !!@mg_any_time
    def isAfternoon?(_time = nil) = !!@mg_any_time
    def isEvening?(_time = nil) = !!@mg_any_time
    def getToneInternal = (@cachedTone = NIGHT_TONE)
    def getTone = NIGHT_TONE
  end
end

class Sprite_Character
  alias __mg_night_update update unless method_defined?(:__mg_night_update) || private_method_defined?(:__mg_night_update)
  def update
    __mg_night_update
    self.tone.set(0, 0, 0, 0) if @character.is_a?(Game_Event) && @character.name.start_with?("Foco")
  end
end

# Como siempre es de noche, las evoluciones que piden una hora del dia (Riolu, de dia) no se bloquean: al comprobar una evolucion,
# cualquier hora vale (las evoluciones no cambian; solo se ignora el dia y la noche). Si un Pokemon tiene una de dia y otra de noche
# por el mismo motivo (Eevee con amistad), gana la primera de su lista
class Pokemon
  alias __mg_anytime_check_evolution_internal check_evolution_internal unless method_defined?(:__mg_anytime_check_evolution_internal) || private_method_defined?(:__mg_anytime_check_evolution_internal)
  def check_evolution_internal(*args, &blk)
    PBDayNight.mg_any_time = true
    __mg_anytime_check_evolution_internal(*args, &blk)
  ensure
    PBDayNight.mg_any_time = false
  end
end
