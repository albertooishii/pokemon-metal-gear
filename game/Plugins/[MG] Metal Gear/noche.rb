#===============================================================================
# Pokemon Metal Gear: Shadow Moses de noche (MGS1 transcurre de madrugada): fuera, de noche; dentro de los edificios, con luz, de dia.
# Los mapas exteriores (Outdoor = true, p. ej. el Helipuerto) llevan el tono nocturno; los fondos de combate
# ya estan pintados de noche. Los focos no se oscurecen: son luz.
# Con el juego completado (el autor: MGEscape::SW_CLEARED, al acabar los creditos), en todo el juego hay dia y noche con el reloj, como en
# Pokemon: fuera, de dia sin tono, amanecer y atardecer suaves y de noche la misma de antes; dentro y fuera, las evoluciones y los fondos de
# combate de cada hora (forest_eve, forest_night...).
# Y en el final, al bajar en el trineo con los creditos (MGSled), amanece poco a poco (PBDayNight.dawn, de 0 a 1), como en MGS1.
#===============================================================================
module PBDayNight
  NIGHT_TONE = Tone.new(-45, -40, 0, 35)               # noche fria y natural (la de Essentials tira a morado)
  DARKER = { 110 => Tone.new(-110, -100, -35, 55) }   # donde no hay focos ni nada que alumbre (el campo nevado): noche cerrada
  CLOCK_TONES = [[0, nil], [5, nil], [6.5, Tone.new(-25, -30, -15, 25)], [8, Tone.new(0, 0, 0, 0)],   # (hora, tono, y entre uno y otro se mezclan;
                 [17.5, Tone.new(0, 0, 0, 0)], [19, Tone.new(-5, -25, -30, 10)], [20.5, nil], [24, nil]]   #   nil: la noche de cada mapa)
  DAWN_TONES = [[0, nil], [0.45, Tone.new(-38, -36, -8, 30)], [1, Tone.new(-8, -18, -26, 12)]]   # (la hora azul y la primera luz)
  class << self
    attr_accessor :dawn                                                    # (el amanecer del final, de 0 a 1; nil: el tono de siempre)

    def blend(keys, x)                                                     # (el tono entre los dos de keys, [[x, tono]...], que rodean a x)
      (x0, t0), (x1, t1) = keys.each_cons(2).find { |(a, _), (b, _)| x >= a && x < b } || keys.last(2)
      t0 ||= dark_tone; t1 ||= dark_tone; k = [(x - x0) / (x1 - x0), 1.0].min
      Tone.new(*%i[red green blue gray].map { |c| t0.send(c) + ((t1.send(c) - t0.send(c)) * k) })
    end

    %i[isDay? isNight? isMorning? isAfternoon? isEvening?].each { |m| alias_method :"__clock_#{m}", m unless method_defined?(:"__clock_#{m}") }
    def clock? = !!($game_switches && $game_switches[MGEscape::SW_CLEARED])
    def dark_tone = DARKER[$game_map&.map_id] || NIGHT_TONE

    def clock_tone = (now = pbGetTimeNow; blend(CLOCK_TONES, now.hour + (now.min / 60.0)))

    # fuera (mapas Outdoor), de noche; dentro de los edificios cuenta como de dia (con luz): asi las evoluciones de dia y de noche
    # (Riolu, Eevee...) se pueden hacer, segun donde se suba de nivel
    def outdoor? = !!$game_map&.metadata&.outdoor_map
    def isNight?(time = nil) = clock? ? __clock_isNight?(time) : outdoor?
    def isDay?(time = nil) = clock? ? __clock_isDay?(time) : !outdoor?
    def isMorning?(time = nil) = clock? && __clock_isMorning?(time)
    def isAfternoon?(time = nil) = clock? ? __clock_isAfternoon?(time) : !outdoor?
    def isEvening?(time = nil) = clock? && __clock_isEvening?(time)
    def night_tone = dawn ? blend(DAWN_TONES, dawn) : clock? ? clock_tone : dark_tone
    def getToneInternal = (@cachedTone = night_tone)
    def getTone = night_tone
  end
end

# Los fondos de combate de los exteriores, pintados de noche, tienen su version de dia (<fondo>_dia_*, tools/battle/fondo_dia.py): con el
# reloj del posjuego, de dia y de tarde (sin tarde aparte: el autor) sale esa; de noche, la de siempre
module BattleCreationHelperMethods
  class << self
    alias __mg_day_prepare_battle prepare_battle unless method_defined?(:__mg_day_prepare_battle) || private_method_defined?(:__mg_day_prepare_battle)
    def prepare_battle(battle)
      __mg_day_prepare_battle(battle)
      day = "#{battle.backdrop}_dia"
      battle.backdrop = day if PBDayNight.clock? && battle.time != 2 && pbResolveBitmap("Graphics/Battlebacks/#{day}_bg")
    end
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

# Al entrar en un interior (sin tiempo propio en su ficha), la nevada se quita de golpe: Essentials la apaga con un fundido de segundos y
# dentro de las carpas seguian cayendo copos (el autor)
EventHandlers.add(:on_enter_map, :mg_indoor_weather,
  proc { |_old_map_id|
    md = $game_map.metadata
    next if md&.outdoor_map || md&.weather
    $game_screen.weather(:None, 0, 0)
    sg = $scene.is_a?(Scene_Map) && $scene.instance_variable_get(:@spritesetGlobal)
    w = sg && sg.instance_variable_get(:@weather)
    next if !w || (w.type == :None && !w.instance_variable_get(:@fading))
    w.dispose                                                                     # (uno nuevo, vacio: cambiarle el tipo dejaba copos de un
    sg.instance_variable_set(:@weather, RPG::Weather.new(Spriteset_Map.viewport))  #  fundido a medias y la bruma; tiene su propio viewport)
  }
)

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

# Gritos de fondo: de vez en cuando, a lo lejos, un Pokemon distinto cada vez (sus gritos, flojos y con su tono). El campo nevado, desde que
# se llega: los lobos de Sniper Wolf (como en MGS1), bajos de tono. El montacargas: los Pokemon cuervo (el autor), unos cuantos seguidos, en
# su piso 3 y en la bajada del ascensor 2 tras la llamada de Miller (cuando llegan los que se posan: MGCargo.crows)
module MGHowls
  WOLVES = %w[MIGHTYENA MIGHTYENA POOCHYENA LYCANROC LYCANROC_1 LYCANROC_2 ROCKRUFF HOUNDOUR HOUNDOOM ELECTRIKE MANECTRIC]
  CROWS = %w[MURKROW MURKROW MURKROW CORVISQUIRE CORVISQUIRE HONCHKROW]
  MAPS = { 110 => [7.0..16.0, WOLVES, 1..1, 25..49, 55..89, nil],    # mapa => cada cuanto (s), quienes, cuantos seguidos, volumen, tono y
           118 => [3.0..7.0, CROWS, 1..3, 30..50, 88..112, -> { MGCargo.lift == 2 && $game_switches[MGCargo::SW_MILLER] }],   #   cuando (si
           120 => [4.0..10.0, CROWS, 1..3, 25..45, 88..112, nil] }   #   no, siempre)
  module_function

  def update
    cfg = MAPS[$game_map&.map_id]
    return (@next = nil; @queue = nil) if !cfg
    gap, pool, n, vol, pitch, cond = cfg
    now = System.uptime
    @queue&.reject! { |t, sp| now >= t && (pbSEPlay("Cries/#{sp}", rand(vol), rand(pitch)); true) }
    return if cond && !cond.call
    return @next = now + rand(gap) if !@next
    return if now < @next
    @next = now + rand(gap)
    @queue = (@queue || []) + Array.new(rand(n)) { |i| [now + (i * rand(0.25..0.6)), pool.sample] }   # (los que van seguidos, uno tras otro)
  end
end

class Scene_Map
  alias __mg_howls_update_spritesets updateSpritesets unless method_defined?(:__mg_howls_update_spritesets) || private_method_defined?(:__mg_howls_update_spritesets)
  def updateSpritesets(*args)
    __mg_howls_update_spritesets(*args)
    MGHowls.update
  end
end
