#===============================================================================
# Pokemon Metal Gear: Shadow Moses de noche (MGS1 transcurre de madrugada): fuera, de noche; dentro de los edificios, con luz, de dia.
# Los mapas exteriores (Outdoor = true, p. ej. el Helipuerto) llevan el tono nocturno; los fondos de combate
# ya estan pintados de noche. Los focos no se oscurecen: son luz.
#===============================================================================
module PBDayNight
  NIGHT_TONE = Tone.new(-45, -40, 0, 35)               # noche fria y natural (la de Essentials tira a morado)
  class << self
    # fuera (mapas Outdoor), de noche; dentro de los edificios cuenta como de dia (con luz): asi las evoluciones de dia y de noche
    # (Riolu, Eevee...) se pueden hacer, segun donde se suba de nivel
    def outdoor? = !!$game_map&.metadata&.outdoor_map
    def isNight?(_time = nil) = outdoor?
    def isDay?(_time = nil) = !outdoor?
    def isMorning?(_time = nil) = false
    def isAfternoon?(_time = nil) = !outdoor?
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

# El viento helado del Pasillo subterraneo (map_metadata: Weather = MGColdWind): la bruma de Essentials, casi transparente
# (tools/viento_helado.py), que se arrastra despacio de lado a lado, y un tono algo mas frio. Sin efecto en combate
GameData::Weather.register({
  :id           => :MGColdWind,
  :id_number    => 20,
  :category     => :None,
  :tile_delta_x => -117,
  :tile_delta_y => 7,
  :graphics     => [nil, ["viento_helado"]],
  :tone_proc    => proc { |_strength| Tone.new(-6, -3, 8, 0) }
})
