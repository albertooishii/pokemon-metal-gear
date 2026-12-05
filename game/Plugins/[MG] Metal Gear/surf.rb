#===============================================================================
# Pokemon Metal Gear: el surf (el autor): sin MO ni medalla, con cualquier Pokemon de tipo Agua del equipo o que sepa Surf (no un huevo; debilitado tambien,
# como las MO, aunque antes uno en pie). Se surfea donde el agua lo deja (su etiqueta de terreno, Water: el mar de la costa, el rio del
# bosque y el arroyo de las laderas de la isla Akun; tools/blocks/orilla.water, tag=7). Debajo de Snake, el Pokemon que lo lleva, con su
# grafico de seguidor (Characters/Followers, MGScene.follower), en vez de la base de surf de serie
#===============================================================================
module MGSurf
  module_function

  def carrier = $player.party.select { |pk| !pk.egg? && (pk.hasType?(:WATER) || pk.hasMove?(:SURF)) }.min_by { |pk| pk.fainted? ? 1 : 0 }

  # el agua del margen del mapa (las 8 columnas y las 6 filas del borde, las que la camara, centrada en Snake, ensenaria fuera del mapa: el
  # negro) no se surfea: el mar y los rios siguen hasta el borde, como decorado (en los mapas con SnapEdges la camara no pasa del borde)
  def margin?(x, y)
    m = $game_map
    return false if m.metadata&.snap_edges
    x < 8 || x >= m.width - 8 || y < 6 || y >= m.height - 6
  end
end

class Game_Map
  alias __mg_surf_playerPassable? playerPassable? unless method_defined?(:__mg_surf_playerPassable?)
  def playerPassable?(x, y, d, self_event = nil)
    return false if $PokemonGlobal.surfing && MGSurf.margin?(x, y)
    __mg_surf_playerPassable?(x, y, d, self_event)
  end
end

def pbSurf
  return false if !$game_player.can_ride_vehicle_with_follower?
  t = pbFacingTile
  if MGSurf.margin?(t[1], t[2])                                            # (no se entra a surfear en el agua del margen)
    pbMessage(_INTL("El agua es de un azul intenso... Mar adentro no se ve nada más."))
    return false
  end
  pk = MGSurf.carrier
  if !pk                                                                   # (sin quien le lleve, como en Pokemon: solo se mira; el autor)
    pbMessage(_INTL("El agua es de un azul intenso... Con un Pokémon de tipo Agua, o que sepa Surf, podrías cruzarla."))
    return false
  end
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

# Combates haciendo surf: el fondo de la zona (no el de agua de serie, "water", que Essentials pone donde sea) y, en vez de las bases,
# los charcos del Muelle (puddle_base0/1, tools/battle/base_duct.py puddle): los Pokemon, metidos en el agua (el autor)
module BattleCreationHelperMethods
  class << self
    alias __mg_surf_prepare_battle prepare_battle unless method_defined?(:__mg_surf_prepare_battle) || private_method_defined?(:__mg_surf_prepare_battle)
    def prepare_battle(battle)
      rules = $game_temp.battle_rules
      back = $game_map.metadata&.battle_background
      if $PokemonGlobal.surfing && rules["backdrop"].nil? && !$PokemonGlobal.nextBattleBack && back && back != ""
        rules["backdrop"] = back
        rules["base"] ||= "puddle"
      end
      __mg_surf_prepare_battle(battle)
    end
  end
end
