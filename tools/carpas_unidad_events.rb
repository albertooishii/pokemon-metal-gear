# Las carpas del campamento de la unidad del Presidente en las laderas de la isla Akun (posjuego; el autor): de izquierda a derecha, el
# barracon, la de mando del General Hardwick y la medica (la de la Torre B: torreB_events.rb, carpa_events). Por dentro, la misma carpa
# con otros muebles (tools/blocks/interiors.py: tent_mando y tent_barracon); aqui sus eventos, con lo que se lee (los textos, aprobados por
# el autor). Las taquillas del barracon son las del laboratorio de Otacon, en las que uno se esconde (taquilla.rb): la primera vez que Snake
# se mete en cada una, ve lo que guarda (en la entreabierta, un objeto).
require_relative "evlib"

def tent_exits(map, x, y) = [[1, 4], [2, 5]].to_h { |id, ex| [id, event(id, "Salida", ex, 8, [page(trigger: 1, list: cmds { door_exit map, x, y + 1, 2 })])] }
# un papel (o lo que sea) que se lee: en una o varias casillas (las de al lado llevan al primero); lines: [quien, texto] (quien nil: lo que
# se lee; "Snake": lo que piensa, en letra pequena)
def tent_read(ev, id, cells, name, lines, paper: true)
  list = cmds do
    se "MGS item open" if paper
    lines.each { |who, t| who ? whisper(who, t) : say(t) }
  end
  cells.each_with_index do |(x, y), k|
    ev[id + k] = k.zero? ? event(id, name, x, y, [page(list: list)]) : event(id + k, name, x, y, [page(list: cmds { script "$game_map.events[#{id}].start" })])
  end
end
def unit_locker(id, x, y, lines, item: nil)                     # (la primera vez que Snake se mete, lo que ve dentro; si item, se lo lleva)
  first = cmds do
    script "MGLocker.enter(#{id})"
    if_script("MGLocker.inside?") do
      lines.each { |t| whisper "Snake", t }
      script "pbReceiveItem(:#{item})" if item
      self_switch "A", true
    end
  end
  event(id, "Taquilla", x, y, [page(graphic: "taquilla", dir: 2, list: first),
                               page(graphic: "taquilla", dir: 2, self_sw: "A", list: cmds { script "MGLocker.enter(#{id})" })])
end

def mando_events(map, x, y)
  ev = tent_exits(map, x, y)
  tent_read(ev, 3, [[3, 1]], "Mapa", [
    ["Snake", "Un mapa de la isla..."],
    [nil, "Isla Akun. Cinco zonas, de la costa a la cima. En el cráter, una cruz roja: «OBJETIVO M2»."],
    [nil, "Debajo, a lápiz: «Patrullas en cada zona. Nadie sube a la cima sin orden del General.»"]])
  tent_read(ev, 4, [[4, 1], [5, 1]], "Ficha", [
    ["Snake", "Mi ficha..."],
    [nil, "EXPEDIENTE: SOLID SNAKE. Antiguo miembro de FOX-HOUND. Ha destruido tres Metal Gear."],
    [nil, "Recomendación: no subestimarlo. No dejar que se acerque. Revisar todas las cajas de cartón."],
    ["Snake", "Al menos se han leído el informe."]])
  tent_read(ev, 6, [[6, 2], [7, 2]], "Radio", [
    [nil, "La radio sigue encendida. Entre el ruido, una voz:"],
    [nil, "«Aquí Sierra, base. Sin rastro del activo en los túneles...»"],
    [nil, "«El General dice que si el clon se resiste, le enseñemos quién manda. ¿Alguien sabe cómo se le enseña algo a un Pokémon que te lee la mente?»"],
    [nil, "La transmisión se corta."]], paper: false)
  tent_read(ev, 8, [[3, 5]], "Orden", [
    ["Snake", "Una orden, con su sello..."],
    [nil, "ORDEN EJECUTIVA. CLASIFICADO. Recuperar con vida el activo M2, escapado de Shadow Moses."],
    [nil, "El activo es propiedad del gobierno de los Estados Unidos. No habrá testigos. El incidente de Shadow Moses no ha existido."],
    ["Snake", "Como siempre. Lo que no les conviene, no ha pasado."]])
  tent_read(ev, 9, [[4, 5]], "Informe", [
    ["Snake", "Un informe, en una carpeta roja..."],
    [nil, "ACTIVO M2 (SUJETO 150). Clonado a partir del sujeto 151, hallado en 1972 y custodiado en el laboratorio secreto de Shadow Moses."],
    [nil, "Liberado de su tanque por Liquid Snake. Tras la caída de FOX-HOUND, huyó del hangar de Metal Gear REX."],
    [nil, "Se aconseja emplear Pokémon de tipo Siniestro, Bicho y Fantasma. Valor estimado: incalculable. Un arma que no necesita que nadie la apunte."]])
  tent_read(ev, 10, [[5, 5]], "Taza", [
    [nil, "Una taza de café frío. Al lado, una lista: «Pedir al Presidente: más café, más mantas, menos volcanes.»"]], paper: false)
  tent_read(ev, 11, [[1, 2], [2, 2]], "Diario", [
    ["Snake", "El diario del General Hardwick..."],
    [nil, "«Día 1. La isla apesta a azufre. Les he recordado a los hombres que el frío no existe para un soldado del Presidente.»"],
    [nil, "«Día 3. El clon me miró desde el cráter. Juraría que sabía lo que yo pensaba. Que lo sepa: no le tengo miedo.»"],
    [nil, "«Día 4. Dicen que Solid Snake está en la isla. Mejor. Volveré a Washington con el clon... y con una historia que contar.»"]])
  tent_read(ev, 13, [[1, 5], [2, 5]], "Latas", [
    [nil, "Latas de munición. Dentro no hay balas: hay Poké Balls vacías."]], paper: false)
  ev
end

def barracon_events(map, x, y)
  ev = tent_exits(map, x, y)
  ev[3] = unit_locker(3, 1, 2, ["Huele a botas mojadas... Uniformes de invierno y una foto de una familia en una playa."])
  ev[4] = unit_locker(4, 2, 2, ["Raciones escondidas y una revista de Pokémon vieja. Alguien no quiere compartir."])
  ev[5] = unit_locker(5, 3, 2, ["Al fondo de la taquilla hay algo..."], item: "LEFTOVERS")
  tent_read(ev, 6, [[6, 2], [7, 2]], "Diario", [
    ["Snake", "El diario de un soldado..."],
    [nil, "«Nos dijeron que era una misión sencilla: subir, coger un Pokémon y volver. Nadie dijo nada de volcanes.»"],
    [nil, "«Un Ditto se convirtió en Sierra 4 y estuvo una hora haciendo la ronda conmigo. El de verdad estaba durmiendo.»"],
    [nil, "«Esta noche he soñado con un Pokémon blanco que me decía que me fuera a casa. Creo que voy a hacerle caso.»"]])
  tent_read(ev, 8, [[1, 5], [2, 5]], "Catre deshecho", [   # (no "Catre": ese es el de descansar de las carpas medicas)
    [nil, "El catre aún está caliente. Su dueño se fue con prisa: se dejó las botas debajo."],
    [nil, "Sobre la manta, una carta sin terminar: «Querida mamá: aquí todo bien. Hace un poco de fresco...»"]], paper: false)
  tent_read(ev, 10, [[4, 4]], "Estufa", [[nil, "La estufa aún está caliente. Lo único que calienta en toda la isla."]], paper: false)
  tent_read(ev, 11, [[6, 5], [7, 5]], "Manual", [
    [nil, "Sobre las cajas de raciones, un manual de la unidad: «Cómo enfrentarse a un Pokémon psíquico»."],
    [nil, "«1: el tipo Siniestro le planta cara. 2: Bicho y Fantasma le hacen mucho daño.»"],
    [nil, "«3: no pensar en nada. Si no es posible, pensar en el himno nacional. 4: el Acero aguanta sus ataques; por eso el General lleva un Kingambit.»"]])
  # Delibird, que vive en el barracon (el autor): rebusca en las cajas de raciones y las va metiendo en su saco (en el posjuego se queda)
  ev[13] = living_pokemon(13, "DELIBIRD", 7, 6, "Delibird rebusca entre las raciones y las va metiendo en su saco. Nadie le ha dicho nada... por si acaso.",
                          dir: 8, stays: true, route: [[:wait, 60], :turn_left, [:wait, 30], :turn_up, [:wait, 70], :turn_right, [:wait, 30], :turn_up])
  ev
end
