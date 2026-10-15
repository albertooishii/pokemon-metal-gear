#===============================================================================
# Pokemon Metal Gear: Shadow Moses siempre de noche (MGS1 transcurre de madrugada).
# Los mapas exteriores (Outdoor = true, p. ej. el Helipuerto) llevan el tono nocturno; los fondos de combate
# ya estan pintados de noche. Los focos no se oscurecen: son luz.
#===============================================================================
module PBDayNight
  NIGHT_TONE = Tone.new(-45, -40, 0, 35)               # noche fria y natural (la de Essentials tira a morado)
  class << self
    def isNight?(_time = nil) = true
    def isDay?(_time = nil) = false
    def isMorning?(_time = nil) = false
    def isAfternoon?(_time = nil) = false
    def isEvening?(_time = nil) = false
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
