# Los fosiles (el autor: que haya que revivirlos en la maquina de Otacon, maquinas.rb, y no salgan salvajes, tools/pbs.rb FOSSIL_LINES):
# los de Kanto, los unicos de la Pokedex de Shadow Moses (docs/pokedex.md), uno por especie, en su Poke Ball en un recoveco de la zona
# (a la vista: sin nada por encima que lo tape); enterrado (:buried, con las Gafas termicas), solo en la zona de minas. Los anaden
# build_blocks_map y tools/dock.rb al montar cada mapa (with_fossils), desde el evento FOSSIL_ID0.
require_relative "evlib"
FOSSILS = {
  83  => [[4, 38, :DOMEFOSSIL]],                                                       # conducto inundado: Kabuto
  98  => [[3, 12, :OLDAMBER],                                                         # Cueva: Aerodactyl
          [3, 35, :HELIXFOSSIL]]                                                       #   y Omanyte, en la orilla del lago (antes en el Muelle)
}
FOSSIL_ID0 = 260

def with_fossils(map_id, events)
  (FOSSILS[map_id] || []).each_with_index do |(x, y, item, buried), i|
    id = FOSSIL_ID0 + i
    raise "Fosil: el evento #{id} ya existe en el mapa #{map_id}" if events[id]
    events[id] = buried ? buried_item(id, x, y, ":#{item}") : item_ball(id, x, y, ":#{item}")
  end
  events
end
