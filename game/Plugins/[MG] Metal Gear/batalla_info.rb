#===============================================================================
# Pokemon Metal Gear: los recuadros de vida de B/N con los tipos de cada Pokemon y, en combates contra salvajes, lanzar la ultima Poke Ball usada con el boton Select desde el menu de combate.
# (Va antes que camara.rb: este pbCommandMenuEx es el que envuelve la camara del combate.)
#===============================================================================
module MGBattleInfo
  module_function

  # la Ball del atajo: la ultima lanzada, si quedan; si no, la primera del bolsillo de las Ball
  def ball
    last = $PokemonGlobal.mg_last_ball
    return last if last && $bag.has?(last)
    $bag.pockets.each { |p| p.each { |item, _| return item if GameData::Item.get(item).is_poke_ball? } }
    nil
  end
end

class PokemonGlobalMetadata
  attr_accessor :mg_last_ball                                           # la ultima Poke Ball lanzada (atajo del combate)
end

#-------------------------------------------------------------------------------
# Los recuadros de vida al estilo de B/N (graficos de tools/battle/ui_mgs.py: los del kit, con 10 px arriba y 16 abajo): el nombre,
# el sexo y el "Nv." encima de la barra; la barra de PS y la de experiencia en los huecos del kit; los tipos (los iconos cuadrados del [SV] Summary
# Screen, Graphics/UI/types_mini, los mismos del resumen) a la izquierda de "PS" y el estado debajo; la Poke Ball de capturado al final de la barra; los PS
# en numero, con la fuente pequena, en la franja oscura del tuyo. En los dobles, recuadros finos (solo la barra): si tiene estado,
# se ve el estado en lugar de los tipos.
#-------------------------------------------------------------------------------
class Battle::Scene::PokemonDataBox
  TYPE_W = 24                                                         # (iconos de 24x24, en fila)
  # posiciones en el lienzo de cada recuadro: rival / tuyo
  LAYOUT = { foe:    { name: 8, gender: 120, nv: 162, lv: 190, hp: [88, 34], types_end: 56, status: [62, 43], owned: [200, 29] },
             player: { name: 28, gender: 138, nv: 154, lv: 182, hp: [112, 34], types_end: 80, status: [88, 42], exp: [64, 62],
                       hpnum: [100, 38] },
             boss:   { name: 8, gender: 120, nv: 162, lv: 190, hp: [6, 34], types_end: 56, status: [62, 47], owned: [200, 29] } }

  BOSS_TOP = 0                                                        # (el jefe: lo alto de su recuadro, con el nombre encima de la barra)

  def mg_layout = LAYOUT[@battler.index.even? ? :player : (mg_boss? ? :boss : :foe)]

  # el rival jefe (los del DBK, con los PS multiplicados: el Hind D, REX) no es un Pokemon: su barra, mas larga y gruesa, arriba del todo,
  # con su nombre encima ("Hind D"), sin nivel, tipos ni Poke Ball de capturado (graficos de tools/battle/ui_mgs.py)
  def mg_boss? = @battler.opposes?(0) && @battler.pokemon && @battler.pokemon.hp_level > 1

  def mg_thin? = @mg_side_size != 1                                   # (dobles: recuadros finos, el estado en lugar de los tipos)

  alias __mg_bw_initializeDataBoxGraphic initializeDataBoxGraphic
  def initializeDataBoxGraphic(sideSize)
    __mg_bw_initializeDataBoxGraphic(sideSize)
    @mg_side_size = sideSize
    @spriteX += @battler.index.even? ? 4 : 16                           # (pegados al borde; en los dobles, escalonados como en Essentials)
    @spriteY -= 14 if @battler.index.even?                              # (el tuyo, un poco mas arriba)
    return if !mg_boss?
    @databoxBitmap.dispose; @databoxBitmap = AnimatedBitmap.new("Graphics/UI/Battle/databox_boss_foe")
    @spriteY = BOSS_TOP
  end

  alias __mg_bw_initializeOtherGraphics initializeOtherGraphics
  def initializeOtherGraphics(viewport)
    __mg_bw_initializeOtherGraphics(viewport)
    @hpNumbers.bitmap = Bitmap.new(124, 24)                               # (los PS en numero, con la fuente pequena)
    pbSetSmallFont(@hpNumbers.bitmap)
    return if !mg_boss?
    @hpBarBitmap.dispose; @hpBarBitmap = AnimatedBitmap.new("Graphics/UI/Battle/overlay_hp_boss")
    @hpBar.bitmap = @hpBarBitmap.bitmap; @hpBar.src_rect.height = @hpBarBitmap.height / 3
  end

  # la barra sigue hasta el borde de la pantalla cuando el recuadro esta escalonado (dobles): su primera columna (la del rival) o
  # su ultima (la tuya), estirada por el hueco
  def mg_tail
    @mg_tail ||= begin
      t = Sprite.new(self.viewport); bm = @databoxBitmap.bitmap
      t.bitmap = Bitmap.new(1, bm.height)
      t.bitmap.blt(0, 0, bm, Rect.new(@battler.index.even? ? bm.width - 1 : 0, 0, 1, bm.height))
      t.z, t.visible = self.z, self.visible
      @sprites["mg_tail"] = t
    end
  end

  alias :__mg_bw_x= :x=
  def x=(value)
    self.__mg_bw_x = value
    l = mg_layout
    @hpBar.x = value + l[:hp][0]
    @expBar.x = value + l[:exp][0] if l[:exp]
    @hpNumbers.x = value + l[:hpnum][0] if l[:hpnum]
    gap = @battler.index.even? ? Graphics.width - (value + @databoxBitmap.width) : value
    mg_tail.x = @battler.index.even? ? value + @databoxBitmap.width : 0
    mg_tail.zoom_x = [gap, 0].max
  end

  alias :__mg_bw_y= :y=
  def y=(value)
    self.__mg_bw_y = value
    l = mg_layout
    @hpBar.y = value + l[:hp][1]
    @expBar.y = value + l[:exp][1] if l[:exp]
    @hpNumbers.y = value + l[:hpnum][1] if l[:hpnum]
    mg_tail.y = value
  end

  def mg_text(text, x, base = NAME_BASE_COLOR)
    pbDrawTextPositions(self.bitmap, [[text, x, 4, :left, base, NAME_SHADOW_COLOR, :outline]])
  end

  def draw_name = mg_text(@battler.name, mg_layout[:name])

  def draw_level
    return if mg_boss?
    pbDrawImagePositions(self.bitmap, [["Graphics/UI/Battle/overlay_lv", mg_layout[:nv], 10]])
    mg_text(@battler.level.to_s, mg_layout[:lv])
  end

  def draw_gender
    return if mg_boss?
    g = @battler.displayGender
    return if ![0, 1].include?(g)
    mg_text(g == 0 ? _INTL("♂") : _INTL("♀"), mg_layout[:gender], g == 0 ? MALE_BASE_COLOR : FEMALE_BASE_COLOR)
  end

  def draw_shiny_icon
    return if !@battler.shiny? || mg_boss?
    pbDrawImagePositions(self.bitmap, [["Graphics/UI/shiny", mg_layout[:gender] + 16, 8]])
  end

  def draw_status
    return if @battler.status == :NONE
    s = (@battler.status == :POISON && @battler.statusCount > 0) ? GameData::Status.count - 1 : GameData::Status.get(@battler.status).icon_position
    return if s < 0
    x, y = mg_thin? ? [mg_layout[:types_end] - 44, 31] : mg_layout[:status]
    pbDrawImagePositions(self.bitmap, [["Graphics/UI/Battle/icon_statuses", x, y, 0, s * STATUS_ICON_HEIGHT, -1, STATUS_ICON_HEIGHT]])
  end

  def draw_owned_icon
    return if !@battler.owned? || !@battler.opposes?(0) || mg_boss?
    pbDrawImagePositions(self.bitmap, [["Graphics/UI/Battle/icon_own", *mg_layout[:owned]]])
  end

  # el icono de Megaevolucion/Regresion (DBK) despues del nivel: se mueve su base para que caiga ahi
  alias __mg_bw_draw_special_form_icon draw_special_form_icon
  def draw_special_form_icon
    base = @spriteBaseX
    @spriteBaseX = @battler.opposes?(0) ? mg_layout[:lv] + 32 - 208 : mg_layout[:lv] + 32 + 28
    __mg_bw_draw_special_form_icon
  ensure
    @spriteBaseX = base
  end

  def mg_draw_types
    return if @style || mg_boss? || (mg_thin? && @battler.status != :NONE)
    types = @battler.pbTypes(true)
    types.each_with_index do |t, i|
      x = mg_layout[:types_end] - ((types.length - i) * (TYPE_W + 2)) + 2
      pbDrawImagePositions(self.bitmap, [["Graphics/UI/types_mini", x, 27, GameData::Type.get(t).icon_position * TYPE_W, 0, TYPE_W, TYPE_W]])
    end
    @mg_shown_types = types
  end

  alias __mg_types_refresh refresh
  def refresh
    __mg_types_refresh
    mg_draw_types if @battler&.pokemon
  end

  alias __mg_bw_refresh_hp refresh_hp
  def refresh_hp
    __mg_bw_refresh_hp
    return if !@show_hp_numbers || !@battler.pokemon
    b = @hpNumbers.bitmap; b.clear
    pbDrawTextPositions(b, [[sprintf("%d/ %d", self.hp, @battler.totalhp), b.width, 0, :right, NAME_BASE_COLOR, NAME_SHADOW_COLOR]])
  end

  alias __mg_types_update update
  def update
    __mg_types_update
    refresh if @battler && @mg_shown_types && @battler.pbTypes(true) != @mg_shown_types   # (si cambian sus tipos)
  end
end

# los botones de Megaevolucion (ACTION) y de pasar al centro en los triples (SHIFT SPECIAL: "MOVER", como en B/N) del menu de ataques, con
# la tecla o el boton de verdad (MGKeys)
class Battle::Scene::FightMenu
  alias __mg_keys_fm_initialize initialize
  def initialize(*args)
    __mg_keys_fm_initialize(*args)
    @shiftButton.bitmap = MGKeys.button(@shiftBitmap.bitmap, "Select", 12, 186, 86, @shiftBitmap.height, at: 136) { |b| MGKeys.shift_tag(b) } if @shiftButton
  end

  alias __mg_keys_refreshSpecialActionButton refreshSpecialActionButton
  def refreshSpecialActionButton
    __mg_keys_refreshSpecialActionButton
    src = USE_GRAPHICS && @actionButtonBitmap[@chosenButton]
    @actionButton.bitmap = MGKeys.button(src.bitmap, "menu", 56, 134, 52, src.height / 2) if src
  end
end


#-------------------------------------------------------------------------------
# Atajo a la ultima Poke Ball: su icono con su tecla (la de Select: MGKeys) en la esquina de abajo a la izquierda, sobre el campo (solo si se puede lanzar alguna) y, al pulsarlo,
# se lanza sin pasar por la Mochila.
#-------------------------------------------------------------------------------
class Battle::Scene
  def mg_ball_shortcut?
    !@battle.trainerBattle? && @battle.internalBattle && !pbInSafari? && MGBattleInfo.ball
  end

  def mg_show_ball(show)
    if !show
      @sprites["mg_ball"]&.visible = false
      return
    end
    if !@sprites["mg_ball"]
      s = @sprites["mg_ball"] = BitmapSprite.new(64, 72, @viewport)
      s.x, s.y, s.z = 4, Graphics.height - 96 - 72, 210
    end
    s = @sprites["mg_ball"]; b = s.bitmap; b.clear
    icon = AnimatedBitmap.new(GameData::Item.icon_filename(MGBattleInfo.ball))
    b.blt(8, 0, icon.bitmap, Rect.new(0, 0, 48, 48)); icon.dispose
    pbSetSmallFont(b)
    pbDrawTextPositions(b, [[MGKeys.label("Select"), 32, 48, :center, Color.new(248, 248, 248), Color.new(40, 40, 40)]])
    s.visible = true
  end

  # (el de Essentials, con el boton Select para lanzar la Ball del atajo; devuelve 1, la Mochila, que ya no se abre)
  def pbCommandMenuEx(idxBattler, texts, mode = 0)
    pbShowWindow(COMMAND_BOX)
    cw = @sprites["commandWindow"]
    cw.setTexts(texts)
    cw.setIndexAndMode(@lastCmd[idxBattler], mode)
    pbSelectBattler(idxBattler)
    mg_show_ball(mg_ball_shortcut?)
    ret = -1
    loop do
      oldIndex = cw.index
      pbUpdate(cw)
      if Input.trigger?(Input::LEFT)
        cw.index -= 1 if (cw.index & 1) == 1
      elsif Input.trigger?(Input::RIGHT)
        cw.index += 1 if (cw.index & 1) == 0
      elsif Input.trigger?(Input::UP)
        cw.index -= 2 if (cw.index & 2) == 2
      elsif Input.trigger?(Input::DOWN)
        cw.index += 2 if (cw.index & 2) == 0
      end
      pbPlayCursorSE if cw.index != oldIndex
      if Input.trigger?(Input::USE)
        pbPlayDecisionSE
        ret = cw.index
        @lastCmd[idxBattler] = ret
        break
      elsif Input.trigger?(Input::BACK) && mode == 1
        pbPlayCancelSE
        break
      elsif Input.trigger?(Input::F9) && $DEBUG
        pbPlayDecisionSE
        ret = -2
        break
      elsif Input.trigger?(Input::SPECIAL) && @battle.mg_mantis?           # (contra Mantis: cambia el mando de puerto, mantis.rb)
        MGPort.battle_select(self)
      elsif Input.trigger?(Input::SPECIAL) && mg_ball_shortcut? && mg_throw_ball(idxBattler)
        ret = 1
        break
      end
    end
    mg_show_ball(false)
    ret
  end

  def mg_throw_ball(idxBattler)
    ball = MGBattleInfo.ball
    foe = @battle.battlers[idxBattler].pbDirectOpposing(true)
    pbPlayDecisionSE
    return false if !ItemHandlers.triggerCanUseInBattle(ball, foe.pokemon, foe, nil, true, @battle, self)
    @battle.pbRegisterItem(idxBattler, ball, foe.index)
  end
end

class Battle
  alias __mg_ball_pbItemMenu pbItemMenu
  def pbItemMenu(idxBattler, firstAction)
    return true if @choices[idxBattler][0] == :UseItem                  # (ya elegida con el atajo)
    __mg_ball_pbItemMenu(idxBattler, firstAction)
  end

  alias __mg_ball_pbThrowPokeBall pbThrowPokeBall
  def pbThrowPokeBall(idxBattler, ball, *args)
    $PokemonGlobal.mg_last_ball = ball                                 # (idxBattler es el blanco: el rival; solo lanza el jugador)
    __mg_ball_pbThrowPokeBall(idxBattler, ball, *args)
  end
end
