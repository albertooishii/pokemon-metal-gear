#===============================================================================
# Pokemon Metal Gear: los movimientos de campo sin medallas ni MO. En Shadow Moses no hay gimnasios, y las rocas grandes (las de la
# Cueva) las mueve un Pokemon fuerte del equipo: uno de tipo Lucha o Roca (o que sepa Fuerza), como el suelo electrico con un Pokemon
# Electrico (electrico.rb): con la animacion de los movimientos de campo, en el verde del codec.
#===============================================================================
def pbCheckHiddenMoveBadge(_badge = -1, _showmsg = true) = true

def mg_strong_pokemon
  $player.pokemon_party.find { |pk| !pk.fainted? && (pk.hasType?(:FIGHTING) || pk.hasType?(:ROCK) || pk.hasMove?(:STRENGTH)) }
end

def pbStrength
  return false if $PokemonMap.strengthUsed                                # (ya empuja: la roca se mueve al andar contra ella)
  pk = mg_strong_pokemon
  if !pk
    pbMessage(_INTL("Es una roca enorme. Un Pokémon fuerte, de tipo Lucha o Roca, podría moverla."))
    return false
  end
  pbMessage(_INTL("Es una roca enorme, pero {1} podría moverla.", pk.name) + "\1")
  return false if !pbConfirmMessage(_INTL("¿Quieres que {1} la empuje?", pk.name))
  pbHiddenMoveAnimation(pk)
  pbMessage(_INTL("¡{1} se pone a empujar! Ya se pueden mover las rocas grandes.", pk.name))
  $PokemonMap.strengthUsed = true
  true
end
