#===============================================================================
# Pokemon Metal Gear: ayudas de combate ligeras, como en los juegos nuevos, sin ventanas aparte: los tipos de cada Pokemon en su
# recuadro y, en combates contra salvajes, lanzar la ultima Poke Ball usada con el boton Select desde el menu de combate.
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
# Los tipos de cada Pokemon dentro de su recuadro, a la izquierda de la barra de PS (iconos cuadrados de La Base de Sky,
# Graphics/UI/Battle/types_ico; el recuadro del rival, alargado por tools/databox_tipos.py) y su estado debajo. En los recuadros
# finos (combates dobles) no cabe el estado debajo: si tiene uno, se ve el estado en lugar de los tipos.
#-------------------------------------------------------------------------------
class Battle::Scene::PokemonDataBox
  TYPE_W, TYPE_H, TYPE_Y = 24, 28, 30

  alias __mg_types_initializeDataBoxGraphic initializeDataBoxGraphic
  def initializeDataBoxGraphic(sideSize)
    __mg_types_initializeDataBoxGraphic(sideSize)
    @mg_side_size = sideSize
  end

  def mg_types_end = @battler.index.even? ? 106 : 88                   # (donde acaba el hueco, justo antes de "PS")
  def mg_thin? = @mg_side_size != 1

  def draw_status
    return if @battler.status == :NONE
    s = (@battler.status == :POISON && @battler.statusCount > 0) ? GameData::Status.count - 1 : GameData::Status.get(@battler.status).icon_position
    return if s < 0
    x, y = mg_thin? ? [@spriteBaseX + 24, 36] : [mg_types_end - (2 * TYPE_W) - 2, TYPE_Y + TYPE_H]
    pbDrawImagePositions(self.bitmap, [["Graphics/UI/Battle/icon_statuses", x, y, 0, s * STATUS_ICON_HEIGHT, -1, STATUS_ICON_HEIGHT]])
  end

  def draw_owned_icon
    return if !@battler.owned? || !@battler.opposes?(0)
    pbDrawImagePositions(self.bitmap, [["Graphics/UI/Battle/icon_own", mg_types_end - (2 * TYPE_W) - 18, 36]])
  end

  def mg_draw_types
    return if @style || (mg_thin? && @battler.status != :NONE)
    types = @battler.pbTypes(true)
    types.each_with_index do |t, i|
      x = mg_types_end - ((types.length - i) * (TYPE_W + 2)) + 2
      pbDrawImagePositions(self.bitmap, [["Graphics/UI/Battle/types_ico", x, mg_thin? ? 28 : TYPE_Y, 0, GameData::Type.get(t).icon_position * TYPE_H, TYPE_W, TYPE_H]])
    end
    @mg_shown_types = types
  end

  alias __mg_types_refresh refresh
  def refresh
    __mg_types_refresh
    mg_draw_types if @battler&.pokemon
  end

  alias __mg_types_update update
  def update
    __mg_types_update
    refresh if @battler && @mg_shown_types && @battler.pbTypes(true) != @mg_shown_types   # (si cambian sus tipos)
  end
end

#-------------------------------------------------------------------------------
# Atajo a la ultima Poke Ball: su icono con "SELECT" en la esquina de abajo a la izquierda, sobre el campo (solo si se puede lanzar alguna) y, al pulsarlo,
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
    pbDrawTextPositions(b, [["SELECT", 32, 48, :center, Color.new(248, 248, 248), Color.new(40, 40, 40)]])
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
    $PokemonGlobal.mg_last_ball = ball if !opposes?(idxBattler)
    __mg_ball_pbThrowPokeBall(idxBattler, ball, *args)
  end
end
