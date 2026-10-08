# Reescribe el evento "Intro" (Map001): briefing de Campbell, eleccion del trio, nombre.
require_relative "rxdata"
MAP = "game/Data/Map001.rxdata"
map = rx_load(File.exist?("tools/orig/Map001.rxdata") ? "tools/orig/Map001.rxdata" : MAP)
ev = map.instance_variable_get(:@events)[1]
page = ev.instance_variable_get(:@pages)[0]
old = page.instance_variable_get(:@list)
CMD = old.first.class

$out = []; $ind = 0
def c(code, params = [], ind = $ind)
  x = CMD.allocate
  x.instance_variable_set(:@code, code); x.instance_variable_set(:@indent, ind); x.instance_variable_set(:@parameters, params)
  $out << x
end
def say(t) = c(101, [t])
def script(s) = c(355, [s])
def wait(n) = c(106, [n])
def label(n) = c(118, [n])
def jump(n) = c(119, [n])
def choice(opts, branches)
  c(102, [opts, 0])
  branches.each_with_index do |b, i|
    c(402, [i, opts[i]]); $ind += 1; b.call; c(0, []); $ind -= 1
  end
  c(404, [])
end
def yesno(yes, no) = choice(["Sí", "No"], [yes, no])

TRIO = [
  ["Riolu",    ":RIOLU",    "Riolu, de tipo Lucha. Percibe el aura de los demás: nadie se le acerca sin que lo note."],
  ["Larvitar", ":LARVITAR", "Larvitar, de tipo Roca y Tierra. Ahora es pequeño, pero algún día será un auténtico tanque."],
  ["Litwick",  ":LITWICK",  "Litwick, de tipo Fantasma y Fuego. Una llama que se mueve entre las sombras. Inquietante, pero leal."]
]

c(104, [2, 0])
script("MGIntro.start")
bgm = Marshal.load(Marshal.dump(old.find { |o| o.instance_variable_get(:@code) == 241 }.instance_variable_get(:@parameters)[0]))
bgm.instance_variable_set(:@name, "Prologo"); bgm.instance_variable_set(:@volume, 90)
c(241, [bgm])                                 # "Prologue" de MGS1 (referencias/sounds, aportado por el autor)
wait(30)
script('MGIntro.location("MAR DE BERING, ALASKA", "Submarino Discovery")')   # rotulo de lugar, como en MGS1
wait(20)
say("Campbell: Volvemos a vernos. Siento sacarle de su retiro, pero le necesito.")   # hasta elegir el nombre, solo habla el Coronel
say("Campbell: Escuche. Hace cinco horas, las Fuerzas Especiales Nueva Generación, dirigidas por FOX-HOUND, tomaron Shadow Moses, una isla de Alaska con una instalación secreta de desactivación de armas nucleares.")
say("Campbell: Exigen los restos de Big Boss. Si no se cumple en 24 horas, lanzarán un arma nuclear.")
say("Campbell: Su misión tiene dos objetivos. Primero, rescatar al jefe DARPA, Donald Anderson, y al presidente de ArmsTech, Kenneth Baker.")
say("Campbell: Y segundo, averiguar si los terroristas pueden lanzar un ataque nuclear y, si es así, impedírselo.")
say("Campbell: Se enfrentará a seis miembros de FOX-HOUND. Psycho Mantis, con sus poderes psíquicos. Sniper Wolf, la bella y mortífera francotiradora. Decoy Octopus, maestro del camuflaje.")
say("Campbell: Vulcan Raven, gigante y brujo. Y Revolver Ocelot, especialista en interrogatorios y un formidable pistolero.")
say("Campbell: Y al mando de todos ellos, el líder de FOX-HOUND: Liquid Snake.")
say("Campbell: El hombre con su mismo nombre en código. Usted es el único que puede enfrentarse a él.")
say("Campbell: Como es habitual, es una infiltración individual. Pero aquí ningún soldado combate sin un Pokémon a su lado.")
label("Name")
say("Campbell: Por cierto, para esta misión necesitará un nombre en código. ¿Mantiene el de siempre?")
script("pbChangePlayer(1)")
choice(["Snake", "Otro nombre"], [
  proc { script('pbTrainerName("Snake")'); say("Campbell: Me alegra oírlo. Bienvenido de nuevo, Snake.") },
  proc {
    say("Campbell: Como quiera. ¿Cuál será?"); script("pbTrainerName"); wait(5)
    say("Campbell: ¿Así que \\PN? Entendido.")
    yesno(proc {}, proc { say("Campbell: Repítamelo, entonces."); jump("Name") })
  }
])
script("$player.has_running_shoes = true; $bag.add(:BINOCULARS); $bag.add(:CIGARETTES)")   # como en MGS1, Snake solo lleva los prismaticos   # "correr" = tumbarse (la Pokedex la da Mei Ling en el Helipuerto)
say("Campbell: Bien, \\PN. Le he preparado tres candidatos para acompañarle. Elija con cabeza.")

label("Starter")
say("¿Quién te acompañará en la misión?")
choice(TRIO.map(&:first), TRIO.map { |_, sp, desc|
  proc {
    script("MGIntro.show_pokemon(#{sp})")
    say("Campbell: #{desc}")
    say("¿Te quedas con este Pokémon?")
    yesno(proc { script("pbAddPokemon(#{sp}, 5)"); say("Campbell: Buena elección. Cuídelo: se van a necesitar el uno al otro."); script("MGIntro.hide_pokemon") },
          proc { script("MGIntro.hide_pokemon"); jump("Starter") })
  }
})

say("Campbell: Estamos a pocos kilómetros de la isla: más cerca, su sonar oiría nuestra hélice. Le lanzaremos en un VOA monoplaza.")
say("\\PN: ¿Lanzar?")
say("Campbell: Como un torpedo. Cuando esté lo más cerca posible, abandónelo. A partir de ahí tendrá que nadar.")
say("\\PN: ¿Quiere que nade a temperaturas bajo cero en Alaska?")
say("Campbell: No tema. Ese traje es lo más moderno que existe en tecnología politérmica. Le informaré por Códec una vez llegue al objetivo.")
say("Campbell: Buena suerte, \\PN.")
script("$game_switches[110] = true")          # capucha y respirador hasta el ascensor del muelle (MGHood)
script("MGIntro.launch_voa")                  # el VOA sale disparado del submarino
script("MGIntro.cave_scene")                  # entra en la cueva bajo el muelle y Snake sale buceando hacia la luz
script("MGIntro.finale")                      # fundido a negro (el titulo sale en el ascensor del muelle)
script("MGIntro.stop")

# final del original (desde el fundido de musica): variable, transicion y teletransporte
start = old.index { |o| o.instance_variable_get(:@code) == 242 }
tail = old[start..].reject { |o| [355, 655, 106].include?(o.instance_variable_get(:@code)) }   # sin el oscurecimiento de Essentials
script("MGPuddles.submerge($game_player)")    # bajo el agua desde que llega al muelle: emerge en el evento de llegada
$out.concat(tail)
# teletransporte al Muelle (mapa 76): Snake empieza bajo el agua en (16,54), junto al VOA, mirando al norte
$out.each { |x| x.instance_variable_set(:@parameters, [0, 76, 16, 54, 8, 0]) if x.instance_variable_get(:@code) == 201 }
page.instance_variable_set(:@list, $out)
rx_save(MAP, map)
puts "intro escrita: #{$out.size} comandos"
