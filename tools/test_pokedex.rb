# Que el juego no use Pokémon fuera de la Pokédex de Shadow Moses (los 351 y MissingNo., game/PBS/regional_dexes.txt): salvajes
# (encounters.txt), entrenadores (trainers.txt) y los que se dan o se crean desde los plugins y los eventos (pbAddPokemon, Pokemon.new,
# ...). Fuera de ella, solo los que no tienen Pokédex a propósito (Flags = MGNoDex: el Hind D, REX) y los rivales de las VR Missions.
# Lo lanza tools/compilar.sh; a mano: ruby tools/test_pokedex.rb
Dir.chdir(File.join(__dir__, ".."))
pbs = ->(f) { File.read("game/PBS/#{f}", encoding: "bom|utf-8") }
dex = pbs.("regional_dexes.txt").lines.reject { |l| l.start_with?("#", "[") }.flat_map { |l| l.strip.split(",") }.to_h { |s| [s, true] }
nodex = Dir["game/PBS/pokemon*.txt"].flat_map { |f| pbs.(File.basename(f)).split(/^\[/).select { |b| b =~ /^Flags = .*MGNoDex/ }.map { |b| b[/\A([A-Za-z0-9_]+)\]/, 1] } }
species = Dir["game/PBS/pokemon*.txt"].flat_map { |f| pbs.(File.basename(f)).scan(/^\[([A-Za-z0-9_]+)\]/).flatten }.to_h { |s| [s, true] }
ok = ->(sp) { sp = sp.sub(/_\d+\z/, ""); dex[sp] || nodex.include?(sp) }     # (las formas, por su especie: MEOWTH_2...)
bad = []
pbs.("encounters.txt").split(/^(?=\[)/).each do |blk|
  head = blk.lines.first.strip
  next if head[/\A\[(\d+)/, 1].to_i < 76                                       # (los mapas de ejemplo de Essentials: no se usan)
  blk.scan(/^\s+\d+,([A-Za-z0-9_]+),/).flatten.uniq.each { |sp| bad << "salvaje #{sp} en #{head}" if !ok.(sp) }
end
sample = File.read("tools/orig/trainers.txt", encoding: "bom|utf-8").scan(/^\[.*\]/).to_h { |h| [h, true] }   # (los de ejemplo de Essentials: no salen)
pbs.("trainers.txt").split(/^(?=\[)/).each do |blk|
  head = blk.lines.first.strip
  next if sample[head] || head.start_with?("[VR_")                             # (las VR Missions del posjuego: rivales de otras regiones, a proposito)
  blk.scan(/^\s*Pokemon = ([A-Za-z0-9_]+)/).flatten.uniq.each { |sp| bad << "entrenador #{head}: #{sp}" if !ok.(sp) }
end
(Dir["game/Plugins/[[]MG[]] Metal Gear/*.rb"] + Dir["tools/*events*.rb"] + Dir["tools/*.rb"]).uniq.each do |f|
  next if f.end_with?("test_pokedex.rb", "pbs.rb")
  File.read(f, encoding: "utf-8").scan(/(?:pbAddPokemon(?:Silent)?|Pokemon\.new|pbAddForeignPokemon|pbWildBattle|WildBattle\.start|pbRegisterPartner[^)]*?)\(\s*:([A-Za-z0-9_]+)/).flatten.uniq.each do |sp|
    bad << "#{File.basename(f)}: #{sp}" if species[sp] && !ok.(sp)
  end
end
if bad.empty?
  puts "Pokédex: todo dentro (#{dex.size - 1} y MissingNo.)"
else
  puts "ERROR: Pokémon fuera de la Pokédex de Shadow Moses:"; bad.uniq.each { |b| puts "  #{b}" }; exit 1
end
