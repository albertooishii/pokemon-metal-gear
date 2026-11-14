#===============================================================================
# Pokemon Metal Gear: Shadow Moses de noche (MGS1 transcurre de madrugada): fuera, de noche; dentro de los edificios, con luz, de dia.
# Los mapas exteriores (Outdoor = true, p. ej. el Helipuerto) llevan el tono nocturno; los fondos de combate
# ya estan pintados de noche. Los focos no se oscurecen: son luz.
#===============================================================================
module PBDayNight
  NIGHT_TONE = Tone.new(-45, -40, 0, 35)               # noche fria y natural (la de Essentials tira a morado)
  DARKER = { 110 => Tone.new(-110, -100, -35, 55) }   # donde no hay focos ni nada que alumbre (el campo nevado): noche cerrada
  class << self
    # fuera (mapas Outdoor), de noche; dentro de los edificios cuenta como de dia (con luz): asi las evoluciones de dia y de noche
    # (Riolu, Eevee...) se pueden hacer, segun donde se suba de nivel
    def outdoor? = !!$game_map&.metadata&.outdoor_map
    def isNight?(_time = nil) = outdoor?
    def isDay?(_time = nil) = !outdoor?
    def isMorning?(_time = nil) = false
    def isAfternoon?(_time = nil) = !outdoor?
    def isEvening?(_time = nil) = false
    def night_tone = DARKER[$game_map&.map_id] || NIGHT_TONE
    def getToneInternal = (@cachedTone = night_tone)
    def getTone = night_tone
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

# El Helipuerto: la nevada de Essentials y, a la vez, esa misma bruma del viento helado
snow, wind = GameData::Weather.get(:Snow), GameData::Weather.get(:MGColdWind)
GameData::Weather.register({
  :id               => :MGColdSnow,
  :id_number        => 21,
  :category         => snow.category,
  :graphics         => [snow.graphics[0], wind.graphics[1]],
  :particle_delta_x => snow.particle_delta_x,
  :particle_delta_y => snow.particle_delta_y,
  :tile_delta_x     => wind.tile_delta_x,
  :tile_delta_y     => wind.tile_delta_y,
  :tone_proc        => snow.tone_proc
})

# Con ese frio, a Snake se le ve el vaho de vez en cuando, como en el ascensor (MGLift.puff_bitmap): le sale de la boca hacia donde mira
# (de frente o de espaldas, a un lado) y sube, creciendo y desvaneciendose (MGPuffs); tumbado, mas abajo y por delante. No con el
# respirador, en la caja ni si no se le ve
module MGBreath
  WEATHERS = %i[MGColdWind MGColdSnow]
  MOUTH = { 2 => [0, -28], 4 => [-11, -30], 6 => [11, -30], 8 => [0, -46] }  # (desde sus pies, en px; de espaldas, por encima de la cabeza)
  PRONE = { 2 => [0, -5], 4 => [-25, -9], 6 => [25, -9], 8 => [0, -34] }     # (tumbado: la cabeza, por delante)
  module_function

  def update
    p = $game_player
    return @next = nil if !WEATHERS.include?($game_screen.weather_type) || p.transparent || p.character_name.empty? ||
                          (p.respond_to?(:mg_boxed?) && p.mg_boxed?) || $game_switches[MGHood::SWITCH]
    now = System.uptime
    return @next = now + 1.0 + rand if !@next
    return if now < @next
    @next = now + 2.2 + (rand * 1.4)
    dx, dy = (p.mg_crouching? ? PRONE : MOUTH)[p.direction]; side = { 4 => -1, 6 => 1 }[p.direction] || (rand < 0.5 ? -1 : 1)
    MGPuffs.add(p.screen_x + dx + ($game_map.display_x / Game_Map::X_SUBPIXELS), p.screen_y + dy + ($game_map.display_y / Game_Map::Y_SUBPIXELS),
                rise: 13, life: 1.3, drift: side * 14, bmp: MGLift.puff_bitmap, zoom: [1.0, 2.5])
  end
end

class Scene_Map
  alias __mg_breath_update_spritesets updateSpritesets unless method_defined?(:__mg_breath_update_spritesets) || private_method_defined?(:__mg_breath_update_spritesets)
  def updateSpritesets(*args)
    __mg_breath_update_spritesets(*args)
    MGBreath.update
  end
end

# El panorama (lo que se ve fuera del mapa: el vacio alrededor del tejado de la Torre A), con el tono del mapa: si no, se notaba donde acaba
class Spriteset_Map
  alias __mg_panorama_update update unless method_defined?(:__mg_panorama_update)
  def update
    __mg_panorama_update
    pbDayNightTint(@panorama)
  end
end

# Aullidos de fondo (el campo nevado, desde que se llega: los lobos de Sniper Wolf, como en MGS1): de vez en cuando, a lo lejos (bajos de
# volumen y de tono), un Pokemon lobo o perro distinto cada vez
module MGHowls
  MAPS = { 110 => 7.0..16.0 }                                          # mapa => cada cuanto (segundos, al azar)
  POOL = %w[MIGHTYENA MIGHTYENA POOCHYENA LYCANROC LYCANROC_1 LYCANROC_2 ROCKRUFF HOUNDOUR HOUNDOOM ELECTRIKE MANECTRIC]
  module_function

  def update
    gap = MAPS[$game_map&.map_id] or return (@next = nil)
    now = System.uptime
    return @next = now + rand(gap) if !@next
    return if now < @next
    @next = now + rand(gap)
    pbSEPlay("Cries/#{POOL.sample}", 25 + rand(25), 55 + rand(35))
  end
end

class Scene_Map
  alias __mg_howls_update_spritesets updateSpritesets unless method_defined?(:__mg_howls_update_spritesets) || private_method_defined?(:__mg_howls_update_spritesets)
  def updateSpritesets(*args)
    __mg_howls_update_spritesets(*args)
    MGHowls.update
  end
end
