#===============================================================================
# Pokemon Metal Gear: la ficha de entrenador ("Ficha de agente", en el menu del codec), al estilo de la de Blanco/Negro en
# el verde apagado del codec (graficos: tools/ficha.py, Graphics/UI/Ficha/). Dos caras, como la tarjeta de B/N: los datos de
# Snake (con las placas en vez del dinero) y los jefes vencidos (como las caras de los lideres). Boton A o cruceta: darle la
# vuelta; boton B: salir.
#===============================================================================
module MGCard
  # jefes en orden (los de FOX-HOUND de la presentacion, con el Ninja en vez de Decoy Octopus): nombre que se ve, su tira (Graphics/UI/Ficha/strip_<x>), cuando se le ha visto y cuando se le ha
  # vencido en combate (interruptores). Tres estados: sin ver ("?"), visto (en sombra, con su nombre) y vencido (en color)
  BOSSES = [["OCELOT", "OCELOT", 130, 131], ["NINJA", "NINJA", 157, 169], ["MANTIS", "MANTIS", 174, 172], ["WOLF", "WOLF", 186, 230],
            ["RAVEN", "RAVEN", 133, 236], ["LIQUID", "LIQUID", 220, 262]]
  # (Wolf: se la ve en su pasarela del Pasillo, en el duelo, y se la vence en el campo nevado: MGWolfHunt::SW_DONE; Raven: se le ve en el tanque y se le
  # vence en el almacen: SW_RAVEN_DONE de almacen_raven_events.rb; Liquid: se le ve tras el rapel bajo el Hind, MGRappel::SW_DONE, y se le vence sobre REX, SW_LIQUID_DONE de hangar_rex.rb)
  BASE, SHADOW = Color.new(232, 244, 240), Color.new(30, 60, 56)
  # las estrellas de los logros (como las de la tarjeta de B/N; el autor: la de las VR Missions es su trofeo), en fila entre las placas y la
  # Pokedex; las que faltan, en sombra: acabar la historia, la Pokedex de todo lo que se puede conseguir, Mewtwo, las fotos de los 42
  # fantasmas y las VR Missions
  GHOSTS = 20                                                          # (los de MGS1 que se quedan: tools/fantasmas.rb)
  GIFTS = %i[RIOLU LARVITAR LITWICK INTELEON MEW MEWTWO]       # (lo que no sale salvaje: los iniciales y los regalos, tools/intro.rb,
  #                                                                       campo_events.rb, rex.rb, vr.rb; y los de la tienda de Otacon y los
  #                                                                       fosiles, de sus listas: MGVR::SHOP, MGFossil)
  STARS = [-> { $game_switches[MGEscape::SW_CLEARED] }, -> { dex_complete? }, -> { $game_switches[273] },   # (273: Mewtwo capturado)
           -> { ghost_photos.size >= GHOSTS }, -> { !!$PokemonGlobal.mg_vr&.[](:cleared) }]
  ROW_Y = [86, 112, 144, 226, 258, 288]                                # centro de cada dato en la tarjeta (sus franjas: 100-124,
                                                                       #   132-156 y el recuadro de abajo, 242-302)
  module_function

  def show
    vp = Viewport.new(0, 0, Graphics.width, Graphics.height); vp.z = 100_000
    bg = Sprite.new(vp); bg.bitmap = RPG::Cache.load_bitmap("Graphics/UI/Ficha/", "bg")
    page = Sprite.new(vp); page.bitmap = Bitmap.new(Graphics.width, Graphics.height); pbSetSystemFont(page.bitmap)
    side = 0; draw(page.bitmap, side)
    loop do
      Graphics.update; Input.update
      if Input.trigger?(Input::LEFT) || Input.trigger?(Input::RIGHT) || Input.trigger?(Input::USE)
        pbSEPlay("GUI menu open"); side = 1 - side; draw(page.bitmap, side)
      end
      break if Input.trigger?(Input::BACK)
    end
    pbSEPlay("GUI menu close")
    page.bitmap.dispose; [bg, page].each(&:dispose); vp.dispose
  end

  def draw(b, side)
    b.clear
    side == 0 ? draw_card(b) : draw_bosses(b)
  end

  def draw_card(b)
    b.blt(8, 24, RPG::Cache.load_bitmap("Graphics/UI/Ficha/", "card"), Rect.new(0, 0, 496, 336))
    face = RPG::Cache.picture(MGCodec.snake_portrait)
    b.stretch_blt(Rect.new(338, 64, 120, 144), face, face.rect)
    secs = $stats.play_time.to_i
    time = secs >= 3600 ? _INTL("{1}h {2}m", secs / 3600, secs / 60 % 60) : _INTL("{1}m", secs / 60)
    st = ($PokemonGlobal.startTime ||= Time.now)
    rows = [[_INTL("Nombre"), $player.name], [_INTL("ID"), format("%05d", $player.public_ID)],
            [_INTL("Placas"), MGTags.count.to_s],
            [_INTL("Pokédex"), "#{$player.pokedex.owned_count}/#{$player.pokedex.seen_count}"],
            [_INTL("Tiempo"), time], [_INTL("Inicio"), _INTL("{1} {2}", pbGetAbbrevMonthName(st.mon), st.year)]]
    pos = []
    rows.zip(ROW_Y).each do |(k, v), cy|                               # (centradas en las franjas de la tarjeta)
      y = cy + 24 - 14
      pos << [k, 38, y, :left, BASE, SHADOW] << [v, 298, y, :right, BASE, SHADOW]
    end
    if $player.money > 0 || $game_switches[MGEscape::SW_CLEARED]         # el dinero (solo en el posjuego: los de la unidad y las VR Missions; el
      pos << [_INTL("{1} $", $player.money.to_s_formatted), 298, 192, :right, BASE, SHADOW]   #   autor), en la fila de las estrellas, a su derecha
    end
    pbDrawTextPositions(b, pos)
    star = RPG::Cache.load_bitmap("Graphics/UI/Ficha/", "star")
    STARS.each_with_index { |got, i| b.blt(40 + (i * 30), 190, star, star.rect, got.call ? 255 : 70) }
  end

  def ghost_photos = ($PokemonGlobal.mg_ghost_photos ||= {})          # (cada fantasma fotografiado: objetos.rb)
  def obtainable                                                       # (las especies que se pueden conseguir: las salvajes de cada mapa y los
    return @obtainable if @obtainable                                  #   regalos, con todas sus evoluciones y sus crias)
    todo = GIFTS + MGVR::SHOP.map(&:first) + MGFossil::FOSSILS.values +   # (y los fosiles: maquinas.rb; y los
           MGGuarida::LEGENDS.keys + MGGuarida::ROAMERS                 #   legendarios de la isla Akun: guarida.rb)
    GameData::Encounter.each { |enc| next if enc.map < 76; enc.types.each_value { |slots| slots.each { |sl| todo << sl[1] } } }   # (sin los mapas
    #                                                                     de ejemplo de Essentials, del 2 al 75: no se visitan)
    seen = {}
    until todo.empty?
      sp = GameData::Species.get(todo.pop).species
      next if seen[sp]
      seen[sp] = true; data = GameData::Species.get(sp)
      data.get_evolutions(true).each { |evo| todo << evo[0] }
      todo << data.get_baby_species
    end
    @obtainable = seen.keys
  end
  def dex_complete? = obtainable.all? { |sp| $player.owned?(sp) }

  def draw_bosses(b)
    pos = [[_INTL("JEFES"), 256, 40, :center, BASE, SHADOW]]
    BOSSES.each_with_index do |(name, key, seen, won), i|
      seen = seen && $game_switches[seen]; won = won && $game_switches[won]
      img = RPG::Cache.load_bitmap("Graphics/UI/Ficha/", won ? "strip_#{key}" : seen ? "strip_#{key}_off" : "strip_unknown")
      x = ((Graphics.width - (BOSSES.length * 64)) / 2) + (i * 64)   # (centradas)
      b.blt(x, 100, img, img.rect)
      pos << [seen || won ? name : "???", x + 32, 262, :center, BASE, SHADOW]
    end
    pos << [_INTL("Botón A: dar la vuelta a la ficha"), 256, 330, :center, BASE, SHADOW]
    pbDrawTextPositions(b, pos)
  end
end

# la entrada "Snake" del menu (la ficha de entrenador de Essentials) abre esta ficha
MenuHandlers.add(:pause_menu, :trainer_card, {
  "name"      => proc { next $player.name },
  "order"     => 50,
  "effect"    => proc { |menu|
    menu.pbHideMenu
    MGCard.show
    menu.pbRefresh
    menu.pbShowMenu
    next false
  }
})

class PokemonGlobalMetadata
  attr_accessor :mg_ghost_photos                                       # (los fantasmas ya fotografiados, [mapa, evento]: su estrella)
end

# La Pokedex de Shadow Moses (el autor, 30-nov-2026: docs/pokedex.md), la unica que se ve: la regional 0 (tools/pokedex.txt; sin la Nacional)
module Settings
  def self.pokedex_names = [[_INTL("Pokédex de Shadow Moses"), 0], _INTL("Pokédex Nacional")]
  remove_const(:DEXES_WITH_OFFSETS); DEXES_WITH_OFFSETS = [0]          # (empieza en el 000: Missingno, el sujeto 000 de las VR)
end

module MGDex
  module_function

  def fix(pd = $player&.pokedex)                                      # (las partidas de antes: la Nacional, cerrada; la de Shadow Moses, abierta)
    return if !pd
    n = pbLoadRegionalDexes.length + 1
    pd.instance_variable_set(:@unlocked_dexes, Array.new(n) { |i| i == 0 && $player.has_pokedex })
    pd.refresh_accessible_dexes
  end
end

module Game
  class << self
    alias __mg_dex_load load unless method_defined?(:__mg_dex_load) || private_method_defined?(:__mg_dex_load)
    def load(save_data)
      __mg_dex_load(save_data)
      MGDex.fix
    end
  end
end

# Medallas (el autor): no hay, pero por dentro se tienen siempre las 8 (que todo Pokemon obedezca); donde Essentials las enseña (la
# pantalla de continuar y la de guardar), los jefes vencidos de la ficha ("Jefes", tools/overrides.py)
module MGCard
  def self.beaten(sw = $game_switches) = sw ? BOSSES.count { |b| sw[b[3]] } : 0
  def self.showing_bosses(trainer, n) = trainer.dup.tap { |t| t.define_singleton_method(:badge_count) { n } }   # (solo para enseñarlo)
end
class Player
  def badge_count = 8
end
class PokemonLoadScreen                                                 # (solo para el panel: los datos de la partida, sin tocar, que con un
  alias __mg_bosses_start pbStartLoadScreen unless method_defined?(:__mg_bosses_start)   #   metodo anadido no se pueden volver a guardar)
  def pbStartLoadScreen
    MGCard.instance_variable_set(:@saved_bosses, MGCard.beaten(@save_data[:switches]))
    __mg_bosses_start
  end
end
class PokemonLoad_Scene
  alias __mg_bosses_scene pbStartScene unless method_defined?(:__mg_bosses_scene)
  def pbStartScene(commands, show_continue, trainer, *rest)
    trainer = MGCard.showing_bosses(trainer, MGCard.instance_variable_get(:@saved_bosses) || 0) if trainer
    __mg_bosses_scene(commands, show_continue, trainer, *rest)
  end
end
class PokemonSave_Scene
  alias __mg_bosses_screen pbStartScreen unless method_defined?(:__mg_bosses_screen)
  def pbStartScreen
    real = $player; $player = MGCard.showing_bosses(real, MGCard.beaten)
    __mg_bosses_screen
  ensure
    $player = real
  end
end

# Las opciones cambiadas desde la pantalla de continuar se guardan en la partida (Essentials solo lo hace con el idioma: si no,
# al reiniciar sin haber guardado jugando, volvian a las de antes)
class PokemonOptionScreen
  alias __mg_opt_start pbStartScreen unless method_defined?(:__mg_opt_start)
  def pbStartScreen(in_load_screen = false)
    ret = __mg_opt_start(in_load_screen)
    if in_load_screen && SaveData.exists?
      begin
        data = File.open(SaveData::FILE_PATH, "rb") { |f| Marshal.load(f) }
        if data.is_a?(Hash)
          data[:pokemon_system] = $PokemonSystem
          File.open(SaveData::FILE_PATH, "wb") { |f| Marshal.dump(data, f) }
        end
      rescue StandardError
      end
    end
    ret
  end
end
