#===============================================================================
# Pokemon Metal Gear: la cascada helada de las laderas de la isla Akun (el autor): quien baja resbalando por el arroyo helado, al llegar al
# borde del risco salta la cascada y cae al lago helado, donde sigue resbalando. FALLS: mapa => [columnas, fila del borde, fila donde cae]
# (las de tools/blocks/laderas_blocks.py, que las comprueba)
#===============================================================================
module MGIceFall
  FALLS = { 140 => [21..23, 9, 14] }
  module_function

  def check
    pl = $game_player
    cols, edge, land = FALLS[$game_map.map_id]
    return if !cols || pl.direction != 2 || pl.y != edge || !cols.include?(pl.x) || pl.jumping?
    pbSEPlay("Player jump")
    pl.jump(0, land - edge)
  end
end

EventHandlers.add(:on_step_taken, :mg_ice_fall,
  proc { |event| MGIceFall.check if event == $game_player && $scene.is_a?(Scene_Map) }
)
