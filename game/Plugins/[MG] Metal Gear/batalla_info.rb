#===============================================================================
# Pokemon Metal Gear: ayudas de combate ligeras, como en los juegos nuevos, sin ventanas aparte: los tipos de cada Pokemon bajo su
# recuadro y, en combates contra salvajes, lanzar la ultima Poke Ball usada con el boton Select desde el menu de combate.
# (Va antes que camara.rb: este pbCommandMenuEx es el que envuelve la camara del combate.)
#===============================================================================
module MGBattleInfo
  TYPES = "Graphics/UI/types"                                           # (las etiquetas de tipo del juego, de 64x28)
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
# Los tipos de cada Pokemon: los del rival bajo su recuadro y los tuyos a su izquierda, uno encima de otro (debajo los taparia el
# menu); con varios por lado, todos al lado de su recuadro. Se redibujan si cambian.
#-------------------------------------------------------------------------------
class Battle::Scene::PokemonDataBox
  alias __mg_types_initializeOtherGraphics initializeOtherGraphics
  def initializeOtherGraphics(viewport)
    __mg_types_initializeOtherGraphics(viewport)
    @mg_types = BitmapSprite.new(132, 58, viewport)
    @mg_types.z = self.z
    @sprites["mg_types"] = @mg_types
  end

  alias __mg_types_initializeDataBoxGraphic initializeDataBoxGraphic
  def initializeDataBoxGraphic(sideSize)
    __mg_types_initializeDataBoxGraphic(sideSize)
    @mg_side_size = sideSize
  end

  def mg_types_row? = !@battler.index.even? && @mg_side_size == 1   # (en fila: los del rival, solo)

  def mg_types_pos
    return [@spriteBaseX, @databoxBitmap.height] if mg_types_row?
    @battler.index.even? ? [@spriteBaseX - 66, 4] : [@databoxBitmap.width + 2, 4]
  end

  alias :__mg_types_x= :x=
  def x=(value)
    self.__mg_types_x = value
    @mg_types&.x = value + mg_types_pos[0]
  end

  alias :__mg_types_y= :y=
  def y=(value)
    self.__mg_types_y = value
    @mg_types&.y = value + mg_types_pos[1]
  end

  alias :__mg_types_z= :z=
  def z=(value)
    self.__mg_types_z = value
    @mg_types&.z = value
  end

  def mg_draw_types
    types = @battler.pbTypes(true)
    return if types == @mg_shown_types
    @mg_shown_types = types
    b = @mg_types.bitmap; b.clear
    icons = AnimatedBitmap.new(MGBattleInfo::TYPES)
    types.each_with_index do |t, i|
      x, y = mg_types_row? ? [i * 68, 0] : [0, i * 30]
      b.blt(x, y, icons.bitmap, Rect.new(0, GameData::Type.get(t).icon_position * 28, 64, 28))
    end
    icons.dispose
  end

  alias __mg_types_refresh refresh
  def refresh
    __mg_types_refresh
    mg_draw_types if @battler
  end

  alias __mg_types_update update
  def update
    __mg_types_update
    mg_draw_types if @battler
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
