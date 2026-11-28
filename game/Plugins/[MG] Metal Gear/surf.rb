#===============================================================================
# Pokemon Metal Gear: el surf (el autor): sin MO ni medalla, con cualquier Pokemon de tipo Agua del equipo (no un huevo; debilitado tambien,
# como las MO, aunque antes uno en pie). Se surfea donde el agua lo deja (su etiqueta de terreno, Water: el mar de la costa, el rio del
# bosque y el arroyo de las laderas de la isla Akun; tools/blocks/orilla.water, tag=7). Debajo de Snake, el Pokemon que lo lleva, con su
# grafico de seguidor (Characters/Followers, MGScene.follower), en vez de la base de surf de serie
#===============================================================================
module MGSurf
  module_function

  def carrier = $player.party.select { |pk| !pk.egg? && pk.hasType?(:WATER) }.min_by { |pk| pk.fainted? ? 1 : 0 }
end

def pbSurf
  return false if !$game_player.can_ride_vehicle_with_follower?
  pk = MGSurf.carrier
  return false if !pk
  if pbConfirmMessage(_INTL("El agua es de un azul intenso... ¿Quieres que {1} te lleve por ella?", pk.name))
    pbMessage(_INTL("¡{1} lleva a {2} por el agua!", pk.name, $player.name))
    pbCancelVehicles
    pbHiddenMoveAnimation(pk)
    surfbgm = GameData::Metadata.get.surf_BGM
    pbCueBGM(surfbgm, 0.5) if surfbgm
    pbStartSurfing
    return true
  end
  false
end

class Sprite_SurfBase
  alias __mg_surf_update update unless method_defined?(:__mg_surf_update)
  def update
    if !disposed? && $PokemonGlobal&.surfing && (pk = MGSurf.carrier)
      f = "Graphics/Characters/" + MGScene.follower(pk)
      if f != @mg_surf_file && pbResolveBitmap(f)                     # (el grafico del que lo lleva, en vez de la base de serie)
        @mg_base ||= @surfbitmap                                         # (la de serie, que se libera al final)
        @mg_surf_bmp&.dispose
        @mg_surf_bmp = AnimatedBitmap.new(f); @mg_surf_file = f
        @surfbitmap = @mg_surf_bmp; @cws = @surfbitmap.width / 4; @chs = @surfbitmap.height / 4
      end
    end
    __mg_surf_update
  end

  alias __mg_surf_dispose dispose unless method_defined?(:__mg_surf_dispose)
  def dispose
    @surfbitmap = @mg_base if @mg_base && !disposed?                    # (la de serie: la que libera el)
    __mg_surf_dispose
    @mg_surf_bmp&.dispose; @mg_surf_bmp = nil
  end
end
