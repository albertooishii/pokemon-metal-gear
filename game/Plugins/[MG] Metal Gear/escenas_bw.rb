#===============================================================================
# Pokemon Metal Gear: las escenas de Blanco/Negro del kit Essentials-BW (KleinStudio; referencias/essentials_bw/) en el verde del codec
# (graficos de tools/bw_escenas.py, en Graphics/UI/BW/): la franja animada de fondo de la evolucion y de la eclosion del Huevo, y el
# Salon de la Fama con cada Pokemon en el foco, su tipo detras y las barras con su nombre.
#===============================================================================
class MGBand < Sprite                              # (la franja: 9 fotogramas de 256, a x2 y centrada, como el GifAnim del kit)
  FRAME = 0.1
  def initialize(viewport, name)
    super(viewport)
    self.bitmap = RPG::Cache.load_bitmap("Graphics/UI/BW/", name)
    self.zoom_x = self.zoom_y = 2
    self.y = Graphics.height / 2 - 256
    src_rect.set(0, 0, 256, 256)
  end

  def update
    super
    src_rect.x = (System.uptime / FRAME).to_i % 9 * 256
  end
end

def mg_band(sprites, viewport, name)
  sprites["background"]&.dispose
  sprites["background"] = MGBand.new(viewport, name)
end

class PokemonEvolutionScene
  alias mg_bw_pbStartScreen pbStartScreen
  def pbStartScreen(pokemon, newspecies)
    mg_bw_pbStartScreen(pokemon, newspecies)
    mg_band(@sprites, @bgviewport, "evo_band")
  end

  def pbUpdateNarrowScreen(_timer_start); end      # (en B/N la franja no se estrecha)
  def pbUpdateExpandScreen(_timer_start); end
end

class PokemonEggHatch_Scene
  alias mg_bw_pbStartScene pbStartScene
  def pbStartScene(pokemon)
    mg_bw_pbStartScene(pokemon)
    mg_band(@sprites, @viewport, "hatch_band")
    @sprites["background"].z = -1
  end
end

class HallOfFame_Scene
  BW = "Graphics/UI/BW/"
  FLOOR = 300                                      # (los pies, en el foco)
  BASE, SHADOW = Color.new(248, 248, 248), Color.new(40, 72, 68)

  alias mg_bw_pbStartScene pbStartScene
  def pbStartScene
    mg_bw_pbStartScene
    @sprites["bg"].setBitmap(BW + "fame_BG")
    @sprites["hallbars"].setBitmap(BW + "fame_bars")
  end

  def pbStartSceneEntry
    pbStartScene
    @sprites["hallbars"].visible = false
    @useMusic = (HALL_OF_FAME_BGM && HALL_OF_FAME_BGM != "")
    pbBGMPlay(HALL_OF_FAME_BGM) if @useMusic
    saveHallEntry
    %w[typeback typebg].each do |k|
      @sprites[k] = Sprite.new(@viewport)          # (el dibujo de su tipo, a media escala detras del Pokemon: en el kit llenaba las dos pantallas)
      @sprites[k].zoom_x = @sprites[k].zoom_y = 0.5
      @sprites[k].y = Graphics.height + 60         # (su base, recta, por debajo de la pantalla)
      @sprites[k].z = 1
      @sprites[k].opacity = 0
    end
    @sprites["typeback"].tone = Tone.new(-60, -60, -60)
    @sprites["light"] = IconSprite.new(0, 0, @viewport)
    @sprites["light"].setBitmap(BW + "fame_light")
    @sprites["light"].z = 2
    @sprites["light"].blend_type = 1             # (se suma, como en el kit)
    @sprites["barup"] = bw_bar(0, 24)
    @sprites["bardown"] = bw_bar(48, 314)
    pbFadeInAndShow(@sprites) { pbUpdate }
  end

  def bw_bar(sy, y)                                # (las barras del kit: arriba entra por la izquierda y abajo por la derecha)
    bar = BitmapSprite.new(352, 47, @viewport)
    bar.bitmap.blt(0, 0, RPG::Cache.load_bitmap(BW, "fame_hallbars"), Rect.new(0, sy, 352, 47))
    pbSetSystemFont(bar.bitmap)
    bar.y, bar.z = y, 20
    bar
  end

  def bw_bars(t)                                   # (t: 0 fuera, 1 dentro)
    @sprites["barup"].x = (-352 * (1 - t)).round
    @sprites["bardown"].x = (Graphics.width - 352 * t).round
  end

  def bw_text(bar, text, *more)
    b = @sprites[bar].bitmap
    b.clear
    b.blt(0, 0, RPG::Cache.load_bitmap(BW, "fame_hallbars"), Rect.new(0, (bar == "barup") ? 0 : 48, 352, 47))
    pbDrawTextPositions(b, [[text, 34, 12, :left, BASE, SHADOW]] + more)
  end

  def bw_wait(time)
    t0 = System.uptime
    while (k = System.uptime - t0) < time
      yield [k / time, 1.0].min if block_given?
      Graphics.update
      Input.update
      pbUpdate
    end
    yield 1.0 if block_given?
  end

  def pbAnimationLoop
    @hallEntry.each { |pkmn| bw_show(pkmn) }
    bw_trainer
  end

  def bw_show(pkmn)
    type = pkmn.egg? ? "NORMAL" : pkmn.types[0].to_s
    type = "NORMAL" if !pbResolveBitmap(BW + "fame_type_" + type)
    %w[typeback typebg].each do |k|
      b = @sprites[k].bitmap = RPG::Cache.load_bitmap(BW, "fame_type_" + type)
      @sprites[k].ox, @sprites[k].oy, @sprites[k].x = b.width / 2, b.height, Graphics.width / 2
    end
    bw_text("barup", _INTL("¡Salón de la Fama!"))
    bw_text("bardown", pkmn.egg? ? _INTL("Huevo") : pkmn.name, [_INTL("Nv. {1}", pkmn.egg? ? "?" : pkmn.level), 240, 12, :left, BASE, SHADOW])
    spr = @sprites["pokemon"] = PokemonSprite.new(@viewport)
    spr.setOffset(PictureOrigin::BOTTOM)
    spr.setPokemonBitmap(pkmn)
    spr.y, spr.z = FLOOR, 10
    out = spr.bitmap.width / 2
    bw_wait(APPEAR_SPEED) do |t|                   # (entra por la izquierda y se encienden los simbolos de su tipo)
      spr.x = lerp(-out, Graphics.width / 2, 1, 0, t)
      %w[typeback typebg].each { |k| @sprites[k].opacity = 225 * t }
      bw_bars(t)
    end
    pkmn.play_cry
    shake = [5, 0, 3, 0, 1, 0]                     # (los simbolos tiemblan y su sombra se va apagando hacia la izquierda)
    bw_wait(ENTRY_WAIT_TIME) do |t|
      @sprites["typebg"].x = Graphics.width / 2 + shake[[(t * ENTRY_WAIT_TIME / 0.08).to_i, 5].min]
      @sprites["typeback"].x = Graphics.width / 2 - 45 * t * ENTRY_WAIT_TIME
      @sprites["typeback"].opacity = 225 - 210 * t * ENTRY_WAIT_TIME
    end
    bw_wait(APPEAR_SPEED) do |t|
      spr.x = lerp(Graphics.width / 2, Graphics.width + out, 1, 0, t)
      @sprites["typebg"].opacity = 225 * (1 - t)
      bw_bars(1 - t)
    end
    spr.dispose
  end

  def bw_trainer                                   # (el entrenador baja al foco; despues, sus datos, como en v21.1)
    tr = @sprites["trainer"] = IconSprite.new(0, 0, @viewport)
    tr.setBitmap(GameData::TrainerType.player_front_sprite_filename($player.trainer_type))
    tr.ox, tr.oy = tr.bitmap.width / 2, tr.bitmap.height
    tr.x, tr.z = Graphics.width / 2, 10
    bw_text("barup", _INTL("Welcome to the Hall of Fame!"))
    bw_wait(APPEAR_SPEED * 3) do |t|
      tr.y = lerp(0, FLOOR, 1, 0, t)
      @sprites["barup"].x = (-352 * (1 - t)).round
    end
    writeTrainerData
    bw_wait(ENTRY_WAIT_TIME)
    pbBGMFade(FINAL_FADE_DURATION) if @useMusic
    slowFadeOut(FINAL_FADE_DURATION)
    @alreadyFadedInEnd = true
  end
end
