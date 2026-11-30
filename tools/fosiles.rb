# Los fosiles (el autor: que haya que revivirlos en la maquina de Otacon, maquinas.rb, y no salgan salvajes, tools/pbs.rb FOSSIL_LINES):
# uno por especie, en su Poke Ball en un recoveco de la zona donde antes salia salvaje (a la vista: sin nada por encima que lo tape);
# enterrado solo en la zona de minas (el autor: el campo de Voltorb del Canon, minas.rb, que se ve con las Gafas termicas: :buried); los de Galar (que se combinan de dos en dos), en los sitios
# donde salian Dracozolt, Arctozolt, Dracovish y Arctovish. Los anaden build_blocks_map y tools/dock.rb al montar cada mapa (with_fossils),
# desde el evento FOSSIL_ID0.
require_relative "evlib"
FOSSILS = {
  76  => [[5, 15, :HELIXFOSSIL], [2, 33, :COVERFOSSIL], [10, 40, :FOSSILIZEDFISH]],   # Muelle: Omanyte, Tirtouga y el pez (Dracovish)
  83  => [[4, 38, :DOMEFOSSIL], [54, 44, :FOSSILIZEDDRAKE]],                          # conducto inundado: Kabuto y el dragon (Arctovish)
  98  => [[3, 12, :OLDAMBER]],                                                          # Cueva: Aerodactyl
  91  => [[2, 41, :ROOTFOSSIL], [21, 43, :SKULLFOSSIL, :buried], [7, 49, :SAILFOSSIL]],     # Canon: Lileep, Cranidos (enterrado, entre las minas) y Amaura
  89  => [[46, 4, :CLAWFOSSIL], [39, 19, :JAWFOSSIL], [2, 10, :FOSSILIZEDBIRD]],     # B2 Sur: Anorith, Tyrunt y el pajaro (Dracozolt)
  126 => [[35, 3, :ARMORFOSSIL]],                                                       # base de REX: Shieldon
  117 => [[1, 17, :PLUMEFOSSIL]],                                                     # la sala del montacargas (en la plataforma, nada:
                                                                                       #   el autor): Archen
  106 => [[30, 28, :FOSSILIZEDDINO]]                                                    # Torre B: el dino (Arctozolt)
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
