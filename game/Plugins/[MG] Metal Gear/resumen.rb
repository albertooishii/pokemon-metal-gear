#===============================================================================
# Pokemon Metal Gear: el resumen de los Pokemon (SV Summary + Modular UI Scenes) en los colores del codec. Los graficos los recolorea
# tools/ui_resumen.py; los colores del texto y del hexagono de estadisticas, repartidos por el codigo de esos plugins, se cambian
# aqui al dibujar, solo mientras esta abierto el resumen (o su recordador de movimientos).
#===============================================================================
module MGSummaryColors
  SHADOW = [24, 40, 32]
  MAP = { [74, 112, 175] => SHADOW, [32, 88, 165] => SHADOW, [74, 97, 103] => SHADOW,   # (sombras azules)
          [246, 198, 6] => [120, 224, 160],                                            # (rotulos amarillos: verde del codec)
          [108, 168, 216] => [150, 210, 185],                                          # (texto azul claro)
          [72, 204, 240] => [79, 209, 138],                                            # (relleno del hexagono: cian -> verde)
          [64, 64, 64] => [232, 244, 236], [162, 162, 162] => SHADOW }                 # (texto gris de los paneles claros: claro sobre el verde)
  module_function

  def active? = $mg_summary_codec

  def fix(c)
    return c if !c.is_a?(Color) || !(m = MAP[[c.red.to_i, c.green.to_i, c.blue.to_i]])
    Color.new(*m, c.alpha)
  end
end

[PokemonSummary_Scene, MoveRelearner_Scene].each do |klass|           # (el resumen y su recordador de movimientos)
  klass.class_eval do
    alias_method :__mg_codec_pbStartScene, :pbStartScene
    def pbStartScene(*args)
      $mg_summary_codec = true
      __mg_codec_pbStartScene(*args)
    end

    alias_method :__mg_codec_pbEndScene, :pbEndScene
    def pbEndScene(*args)
      __mg_codec_pbEndScene(*args)
    ensure
      $mg_summary_codec = false
    end
  end
end

alias __mg_codec_pbDrawTextPositions pbDrawTextPositions
def pbDrawTextPositions(bitmap, textpos)
  textpos = textpos.map { |t| t.map { |v| MGSummaryColors.fix(v) } } if MGSummaryColors.active?
  __mg_codec_pbDrawTextPositions(bitmap, textpos)
end

alias __mg_codec_drawTextEx drawTextEx
def drawTextEx(bitmap, x, y, width, numlines, text, base, shadow)
  base, shadow = MGSummaryColors.fix(base), MGSummaryColors.fix(shadow) if MGSummaryColors.active?
  __mg_codec_drawTextEx(bitmap, x, y, width, numlines, text, base, shadow)
end

class Bitmap
  alias __mg_codec_draw_hexagon_with_values draw_hexagon_with_values
  def draw_hexagon_with_values(*args)
    args = args.map { |v| MGSummaryColors.fix(v) } if MGSummaryColors.active?
    __mg_codec_draw_hexagon_with_values(*args)
  end
end

# los titulos de las paginas del resumen SV, en espanol (el plugin los pone sin traducir)
{ page_info: "Información", page_memo: "Notas del Entrenador", page_skills: "Estadísticas", page_moves: "Movimientos",
  page_ribbons: "Cintas", page_egg: "Notas del Entrenador" }.each { |page, name| UIHandlers.edit_hash(:summary, page, "name", name) }

class PokemonSummary_Scene
  alias __mg_es_drawButton drawButton
  def drawButton(overlay, x, y, text, *args)
    __mg_es_drawButton(overlay, x, y, text == "Details" ? "Detalles" : text, *args)   # (el boton de descripcion, sin traducir en el plugin)
  end

  alias __mg_nv_drawNumber drawNumber
  def drawNumber(number, btmp, x, y, *args)
    x += 4 if [x, y] == [36, 306]                                       # (el nivel, tras el "Nv." de tools/ui_resumen.py, algo mas ancho que "Lv.")
    __mg_nv_drawNumber(number, btmp, x, y, *args)
  end
end
