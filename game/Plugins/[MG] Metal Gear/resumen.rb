#===============================================================================
# Pokemon Metal Gear: el resumen de los Pokemon (SV Summary + Modular UI Scenes) en los colores del codec. Los graficos los recolorea
# tools/ui_resumen.py; los colores del texto y del hexagono de estadisticas, repartidos por el codigo de esos plugins, se cambian
# aqui al dibujar, solo mientras esta abierto el resumen.
#===============================================================================
module MGSummaryColors
  SHADOW = [24, 40, 32]
  MAP = { [74, 112, 175] => SHADOW, [32, 88, 165] => SHADOW, [74, 97, 103] => SHADOW,   # (sombras azules)
          [246, 198, 6] => [120, 224, 160],                                            # (rotulos amarillos: verde del codec)
          [108, 168, 216] => [150, 210, 185],                                          # (texto azul claro)
          [72, 204, 240] => [79, 209, 138] }                                           # (relleno del hexagono: cian -> verde)
  module_function

  def active? = $mg_summary_codec

  def fix(c)
    return c if !c.is_a?(Color) || !(m = MAP[[c.red.to_i, c.green.to_i, c.blue.to_i]])
    Color.new(*m, c.alpha)
  end
end

class PokemonSummary_Scene
  alias __mg_codec_pbStartScene pbStartScene
  def pbStartScene(*args)
    $mg_summary_codec = true
    __mg_codec_pbStartScene(*args)
  end

  alias __mg_codec_pbEndScene pbEndScene
  def pbEndScene(*args)
    __mg_codec_pbEndScene(*args)
  ensure
    $mg_summary_codec = false
  end
end

alias __mg_codec_pbDrawTextPositions pbDrawTextPositions
def pbDrawTextPositions(bitmap, textpos)
  textpos = textpos.map { |t| t.map { |v| MGSummaryColors.fix(v) } } if MGSummaryColors.active?
  __mg_codec_pbDrawTextPositions(bitmap, textpos)
end

class Bitmap
  alias __mg_codec_draw_hexagon_with_values draw_hexagon_with_values
  def draw_hexagon_with_values(*args)
    args = args.map { |v| MGSummaryColors.fix(v) } if MGSummaryColors.active?
    __mg_codec_draw_hexagon_with_values(*args)
  end
end
