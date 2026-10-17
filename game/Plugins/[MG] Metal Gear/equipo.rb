#===============================================================================
# Pokemon Metal Gear: "Evolucionar" en el menu del equipo (como en los juegos de Eric Lostie), para el Pokemon que ya cumple lo que
# pide su evolucion al subir de nivel (porque se cancelo con el boton B o porque la cumplio sin subir de nivel).
#===============================================================================
MenuHandlers.add(:party_menu, :mg_evolve, {
  "name"      => _INTL("Evolucionar"),
  "order"     => 15,
  "condition" => proc { |screen, party, party_idx| next !party[party_idx].egg? && party[party_idx].check_evolution_on_level_up },
  "effect"    => proc { |screen, party, party_idx|
    pkmn = party[party_idx]
    pbFadeOutInWithMusic do
      evo = PokemonEvolutionScene.new
      evo.pbStartScreen(pkmn, pkmn.check_evolution_on_level_up)
      evo.pbEvolution
      evo.pbEndScreen
      screen.pbRefresh
    end
  }
})
