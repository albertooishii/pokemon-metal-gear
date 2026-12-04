require "json"
# Constructor de eventos RMXP a partir de plantillas reales de Essentials (para obtener las clases RPG::*).
require_relative "rxdata"
TPL = rx_load("tools/orig/Map005.rxdata").instance_variable_get(:@events)[11]   # evento "Item" (2 paginas)
PAGE_TPL = TPL.instance_variable_get(:@pages)[0]
CMD_CLASS = PAGE_TPL.instance_variable_get(:@list)[0].class
MR = PAGE_TPL.instance_variable_get(:@move_route)
MC_CLASS = MR.instance_variable_get(:@list)[0].class
def dup(o) = Marshal.load(Marshal.dump(o))
def set(o, h) = (h.each { |k, v| o.instance_variable_set("@#{k}", v) }; o)

class Cmds
  attr_reader :list
  def initialize = (@list = []; @ind = 0)
  def c(code, params = []) = @list << set(CMD_CLASS.allocate, code: code, indent: @ind, parameters: params)
  def say(t) = c(101, [t])
  # alguien que habla para si (susurra): su frase en letra mas pequena; "Nombre:" normal. (Con la misma fuente del juego,
  # Power Clear: Power Green Small se dibuja 8 px mas arriba, sin el ajuste de interfaz.rb, y quedaba subida)
  def whisper(who, t) = say("#{who}: <fs=21>#{t}</fs>")
  # alguien de la escena se va corriendo hasta (x, y) (la salida), con la camara siguiendole, y sale por ella (un paso abajo y desaparece);
  # despues, la camara vuelve a Snake
  def run_out(id, x, y, speed: 5)
    script "MGDetour.walk($game_map.events[#{id}], #{x}, #{y}, #{speed}, follow: true)"
    move id, [:through_on, [:speed, speed], :down]
    script "MGScene.vanish(#{id}, 0.3); MGCam.back(0.8)"
  end
  def script(s) = c(355, [s])
  def wait(n) = c(106, [n])
  def exit_event = c(115, [])                                         # terminar ya el evento
  def se(name, vol = 80) = c(250, [audio(name, vol)])
  def comment(t) = c(108, [t])
  def erase = c(116, [])                                              # borrar el evento (hasta volver a entrar en el mapa)
  def audio(name, vol) = (a = dup(rx_load("tools/orig/Map002.rxdata").instance_variable_get(:@bgm)); set(a, name: name, volume: vol, pitch: 100))
  def switch(id, on) = c(121, [id, id, on ? 0 : 1])
  def self_switch(ch, on) = c(123, [ch, on ? 0 : 1])
  def transfer(map, x, y, dir, fade: true) = c(201, [0, map, x, y, dir, fade ? 0 : 1])   # (fade: false, sin fundido: un recuerdo, en blanco)
  def move(char_id, steps) = (c(209, [char_id, route(steps, repeat: false)]); c(210))   # -1 = jugador; espera a que termine
  def move_nowait(char_id, steps) = c(209, [char_id, route(steps, repeat: false)])
  def wait_moves = c(210)
  def if_script(s, &then_blk) = if_else(s, then_blk, nil)
  def if_else(s, then_blk, else_blk)                                  # (la condicion, a true/false: si da nil, Essentials se salta tambien el "si no")
    c(111, [12, "!!(#{s})"]); @ind += 1; instance_eval(&then_blk); c(0); @ind -= 1
    if else_blk then c(411); @ind += 1; instance_eval(&else_blk); c(0); @ind -= 1 end
    c(412)
  end
  def if_yes(&blk)                                    # Si/No (cancelar = No); el bloque solo se ejecuta con "Si"
    c(102, [["Sí", "No"], 2]); c(402, [0, "Sí"]); @ind += 1; instance_eval(&blk); c(0); @ind -= 1
    c(402, [1, "No"]); @ind += 1; c(0); @ind -= 1; c(404)
  end
  # Puertas como en Essentials: al entrar, Snake camina hasta el umbral, desaparece y la pantalla se funde a negro;
  # al salir, sonido de puerta y fundido. El traslado va sin fundido propio (lo hace el tono de pantalla).
  # (step: hacia donde se cruza la puerta; door: el evento de la hoja animada, 0 = este)
  def door_enter(map, x, y, dir, animated: false, step: :up, door: 0)   # (al tocarla: se abre, Snake pasa solo y se cierra; las de A, door_open)
    se "Door enter"
    swing(door, [:turn_left, [:wait, 1], :turn_right, [:wait, 1], :turn_up, [:wait, 1]]) if animated   # se abre (fases)
    move(-1, [:through_on, step, :through_off])
    swing(door, [:turn_right, [:wait, 1], :turn_left, [:wait, 1], :turn_down]) if animated   # y se cierra
    script "$game_player.transparent = true"
    script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 6)"; wait 6
    script "$game_player.transparent = false"
    c(201, [0, map, x, y, dir, 1])
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 6)"
  end
  def swing(leaves, steps) = (l = Array(leaves); l[0..-2].each { |d| move_nowait(d, steps) }; move(l[-1], steps))   # (las hojas, a la vez)
  # puerta a otro mapa (como en Pokemon): con A, door_open la abre (sus hojas a la vez: leaves, sus eventos) y la deja abierta (su A); al andar
  # hacia ella (su pagina abierta, door_pages), door_pass: Snake da un paso dentro, se cierra tras el (al volver, cerrada) y cambia de mapa
  def door_open(leaves)
    se "Door enter"; swing(leaves, OPEN_LEAF); leaf_state(leaves, true)
  end
  def door_pass(leaves, to, step: :up)                                 # (to: [mapa, x, y, direccion])
    move(-1, [:through_on, step, :through_off]); swing(leaves, CLOSE_LEAF); leaf_state(leaves, false)
    script "$game_player.transparent = true"
    script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 6)"; wait 6
    script "$game_player.transparent = false"
    c(201, [0, *to, 1])
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 6)"
  end
  def leaf_state(leaves, open) = script(Array(leaves).map { |l| "$game_self_switches[[$game_map.map_id, #{l}, 'A']] = #{open}" }.join("; ") + "; $game_map.need_refresh = true")
  def door_closed?(leaf) = "!$game_self_switches[[$game_map.map_id, #{leaf}, 'A']]"
  def door_exit(map, x, y, dir, dark: nil)               # dark: condicion (Ruby) para llegar a oscuras (la luz la da su escena de llegada)
    se "Door exit"
    script "$game_screen.start_tone_change(Tone.new(-255, -255, -255, 0), 6)"; wait 6
    c(201, [0, map, x, y, dir, 1])
    script "$game_screen.start_tone_change(Tone.new(0, 0, 0, 0), 6)#{" unless #{dark}" if dark}"
  end
  def done = (c(0); @list)
end
def cmds(&b) = (x = Cmds.new; x.instance_eval(&b); x.done)

# ruta: [:down, :down, [:wait, 40], [:jump, 0, 0], ...]; skippable: false, si algo le corta el paso espera (no se descoloca)
MOVES = { down: 1, left: 2, right: 3, up: 4, lower_left: 5, lower_right: 6, upper_left: 7, upper_right: 8, backward: 13, turn_down: 16, turn_left: 17, turn_right: 18, turn_up: 19, through_on: 37, through_off: 38, dir_fix_on: 35, dir_fix_off: 36, walk_anim_on: 31, walk_anim_off: 32, on_top_on: 39, on_top_off: 40 }
ARG_MOVES = { wait: 15, speed: 29, opacity: 42, jump: 14, script: 45 }   # [:wait, n], [:speed, n], [:opacity, n], [:jump, x, y], [:script, "ruby"] (self: quien anda)
# arrastrar a alguien a tirones (un paso rapido y una pausa), con su roce en cada tiron (tools/sfx_synth.py, cada vez algo distinto): la
# ruta del arrastrado, y la de quien va con el (el jugador, con la camara: sound: false), iguales
def tugs(n, dir = :down, sound: true) = [[:speed, 4]] + Array.new(n) { [[:script, sound ? "pbSEPlay('MGS arrastre', 80, 92 + rand(17))" : "nil"], dir, [:wait, 10]] }.flatten(1)
# puertas de hoja (sus 4 fases, una por fila del charset: door_b1, door_cell, door_side...): se abre (la hoja se mete en el muro) y se cierra
OPEN_LEAF, CLOSE_LEAF = [:turn_left, [:wait, 2], :turn_right, [:wait, 2], :turn_up], [:turn_right, [:wait, 2], :turn_left, [:wait, 2], :turn_down]
def route(steps, repeat: true, skippable: true)
  r = dup(MR)
  l = steps.map { |s| s.is_a?(Array) ? set(MC_CLASS.allocate, code: ARG_MOVES.fetch(s[0]), parameters: s[1..]) : set(MC_CLASS.allocate, code: MOVES.fetch(s), parameters: []) }
  set(r, repeat: repeat, skippable: skippable, list: l + [set(MC_CLASS.allocate, code: 0, parameters: [])])
end

# page(graphic:, tile:, dir:, trigger:, list:, self_sw:, switch:, route:, through:, step_anime:, blend:, opacity:, dir_fix:)
def page(graphic: "", tile: 0, dir: 2, trigger: 0, list: cmds {}, self_sw: nil, switch: nil, switch2: nil, route: nil, speed: 3, freq: 3, through: nil,
         step_anime: false, blend: 0, opacity: 255, dir_fix: false, on_top: false)   # (switch2: un segundo interruptor que tambien ha de estar encendido)
  through = graphic.empty? && tile == 0 if through.nil?                 # (sin grafico, de paso libre: a Snake no le para, pero a quien
  p = dup(PAGE_TPL)                                                     #   anda por una escena (Meryl...) si, y se quedaba atascado)
  cond = p.instance_variable_get(:@condition)
  set(cond, self_switch_valid: !self_sw.nil?, self_switch_ch: self_sw || "A", switch1_valid: !switch.nil?, switch1_id: switch || 1)
  set(cond, switch2_valid: true, switch2_id: switch2) if switch2
  set(p.instance_variable_get(:@graphic), character_name: graphic, direction: dir, pattern: 0, tile_id: tile, blend_type: blend, opacity: opacity)
  set(p, trigger: trigger, list: list, move_type: route ? 3 : 0, move_speed: speed, move_frequency: freq, through: through,
         walk_anime: true, step_anime: step_anime, direction_fix: dir_fix, always_on_top: on_top)
  p.instance_variable_set(:@move_route, route) if route
  p
end
def event(id, name, x, y, pages) = set(dup(TPL), id: id, name: name, x: x, y: y, pages: pages)

# los Pokemon que viven en un mapa (el autor: que el mundo se sienta vivo, haciendo sus tareas): su sprite de mapa (Followers/), moviendose en su
# sitio (o con su recorrido, route: pasos de route(), siempre fuera de las rondas; through: si anda por casillas que no se pisan (rocas,
# tejados...); wall: por una pared, desde su pie (x, y): se dibuja siempre delante de ella, escenas.rb; offset: [dx, dy] px, dibujado
# desplazado, p. ej. encima de un objeto alto desde la fila de su base, que es la que cuenta para quien pasa por delante o por detras);
# al examinarlo, su grito y una frase. En el posjuego desaparece con los soldados, salvo stays: true (los de la isla Akun, donde si hay gente)
# (shy: se esconde si Snake se acerca a esas casillas y vuelve a salir cuando se aleja: el Krabby entre las rocas, el Shellder; escenas.rb)
def living_pokemon(id, sp, x, y, text, dir: 2, route: nil, wall: false, through: wall, offset: nil, stays: false, shy: nil)
  event(id, "Pokemon #{sp}#{" timido(#{shy})" if shy}#{" (pared)" if wall}#{" offset(#{offset.join(",")})" if offset}", x, y, [page(graphic: "Followers/#{sp}", dir: dir, step_anime: true, route: route && route(route), through: through,
                                         list: cmds { script "GameData::Species.play_cry(:#{sp})"; say text
                                                      unless stays   # (la primera vez, que no son salvajes: un amigo del autor les tiraba Poké Balls)
                                                        if_script("!$PokemonGlobal.mg_living_hint") {
                                                          say "Es un Pokémon de la base: no se puede capturar. Solo se pueden capturar los Pokémon salvajes, cuando te enfrentes a ellos en combate."
                                                          script "$PokemonGlobal.mg_living_hint = true" }
                                                      end }),
                                    *(stays ? [] : [page(switch: 264)])])   # (en el posjuego ya no queda nadie trabajando en la base, ni sus Pokemon: el autor)
end
# algo que examinar con su mundo (un tablon, la etiqueta de una caja, un aviso...): sin dibujo, sobre el objeto ya pintado en el mapa
def notice(id, x, y, text) = event(id, "Cartel", x, y, [page(list: cmds { say text })])
# las dos paginas de una hoja de puerta a otro mapa (Cmds#door_open, door_pass): cerrada (con A, open: lo que la abre, con su tarjeta) y abierta
# (su A: se pasa andando hacia ella, pass). switch: hasta el, nada (la puerta helada de la Torre A)
def door_pages(graphic, open, pass, switch: nil) = [page(graphic: graphic, dir: 2, switch: switch, list: open),
                                                    page(graphic: graphic, dir: 8, switch: switch, self_sw: "A", through: true, trigger: 1, list: pass)]

# Fotogramas de una compuerta abriendose (tools/blocks/compuerta.py, gate_swaps): para MGTiles.swap, de cada uno las
# casillas con su baldosa de la capa de objetos (extra "gate<k>_<x>_<y>" del json de bloques del mapa)
# columnas de una puerta => las de otra de distinto ancho (cada una, a la que le cae en proporcion: las del centro, al centro)
def door_cols(from, to) = from.each_with_index.to_h { |x, i| [x, to[((i + 0.5) * to.size / from.size).floor]] }

def gate_frames(blocks_json, cells)
  extra = JSON.parse(File.read(blocks_json))["extra"]
  (1..4).map { |k| cells.map { |x, y| [x, y, nil, nil, extra["gate#{k}_#{x}_#{y}"]] } }
end
# los comandos que la desbloquean: se abre (MGGate, escenas.rb; se cierra sola cuando Snake se aleja) y su interruptor
def gate_unlock(sw) = proc { script "MGGate.open"; switch sw, true }

# Llamada (o escena) nada mas llegar a un mapa, una vez, pero ya fuera del ascensor (si se llega en el: MGElevator). Un
# evento paralelo espera a que Snake salga de la cabina (o lo esta ya) y la escena va en una pagina automatica (el codec,
# al esperar, actualiza el mapa: el paralelo no puede llevarla dentro)
def arrival_call(id, name, list) = zone_call(id, name, "!MGElevator.inside?", list)

# Escena que empieza al cumplirse una condicion (cond, en Ruby: p. ej. Snake en una zona, con $game_player.x/y): un evento en paralelo
# la vigila y la lanza una vez (como arrival_call, la lista acaba con self_switch "A", true)
def zone_call(id, name, cond, list)
  event(id, name, 0, 0, [page(trigger: 4, list: cmds { if_script(cond) { self_switch "B", true } }),
                         page(trigger: 3, self_sw: "B", list: list), page(self_sw: "A")])
end

# Lobo de Sniper Wolf (la Cueva): un Mightyena que patrulla como un guardia ("Guard(n)": sigilo.rb; te ve, te persigue) y, si te
# alcanza, combate salvaje; despues huye a la oscuridad (MGS1: no hay que matar a los perros). Con la caja de carton que ha marcado
# el cachorro de Meryl (MGGuard::WOLF_SCENT_SW), Snake dentro de ella huele como uno de los suyos: los lobos que le ven se le acercan
# carinosos, con un corazon, y vuelven a su ronda (MGGuard.friend?); si se tocan, otro corazon, sin luchar. patrol: pasos de route()
def wolf(id, x, y, patrol, level: 24, dir: 2, switch: nil)
  battle = cmds {
    if_else("MGGuard.friend?(get_self)", proc { script "pbSEPlay('Cries/MIGHTYENA', 60); MGScene.heart(get_self.id)" }, proc {
      script "pbSEPlay('Cries/MIGHTYENA'); pbNoticePlayer(get_self)"
      say "¡Un Mightyena se lanza a por Snake!"
      script "WildBattle.start(:MIGHTYENA, #{level})"
      say "El Mightyena huye a la oscuridad."
      self_switch "A", true
    })
  }
  pages = [page(graphic: "Followers/MIGHTYENA", dir: dir, trigger: 2, list: battle, route: route(patrol), switch: switch, speed: 3, freq: 6,
                step_anime: true), page(self_sw: "A")]
  pages.unshift(page) if switch
  event(id, "Lobo Guard(4)", x, y, pages)
end

# Camara de vigilancia (camaras.rb): "Camara(alcance)", mira al sur y barre. Con on_switch, apagada (quieta, no ve) hasta
# que se encienda ese interruptor; con off_switch, apagada desde que se enciende ese
def camera(id, x, y, range, on_switch: nil, off_switch: nil, upper: false, side: nil, turret: false, alarm: nil, only: nil, offset: nil)   # (offset: [dx, dy] px)   # (upper: en la pasarela de un mapa con 2F, vigila ese
  gfx = side ? "camera_#{side}" : "camera"                     # (en un muro lateral, girada: camera_side.py)
  live = page(graphic: gfx, dir: 2, step_anime: true, through: true, dir_fix: true, switch: on_switch,   #   piso; side: "oeste"
              list: cmds { comment(upper == :both ? "ambos" : "arriba") if upper; comment side if side; comment "torreta" if turret; comment "alarma #{alarm}" if alarm; comment "solo #{only}" if only })   #   o "este", en un muro lateral; turret: torreta, solo ve al Pokemon del recorrido, electrico.rb;
  #                                                                 alarm: al verle, enciende ese interruptor y la alerta se queda (MGAlert.hold!: la de la Torre A);
  #                                                                 only: "derecha" o "izquierda", barre solo hacia ese lado
  off = ->(sw) { page(graphic: gfx, dir: side ? 4 : 2, through: true, dir_fix: true, switch: sw, list: cmds { comment "apagada" }) }
  event(id, "Camara(#{range})#{" offset(#{offset.join(",")})" if offset}", x, y, (on_switch ? [off.(nil), live] : [live]) + (off_switch ? [off.(off_switch)] : []))
end

# Papelera (como en Pokemon): si guarda un objeto, lo da la primera vez; si no (o ya se cogio), solo hay basura
def trash_can(id, x, y, item = nil)                       # (item: uno o una lista)
  empty = cmds { say "No hay nada más que basura." }
  return event(id, "Papelera", x, y, [page(list: empty)]) if !item
  event(id, "Papelera", x, y, [page(list: cmds { say "¡Hay algo dentro de la papelera!"; Array(item).each { |it| script "pbReceiveItem(#{it})" }; self_switch "A", true }),
                               page(self_sw: "A", list: empty)])
end

# objeto clave dentro de una caja de municion (chest_ammo): se abre como un cofre y queda abierta. La caja ocupa dos
# casillas: el evento con el dibujo va en la de la derecha y la de la izquierda abre la misma caja
def chest_open_cmds(map, id, item, after = nil)
  cmds {
    se "Door enter"
    move(id, [:turn_left, [:wait, 3], :turn_right, [:wait, 3], :turn_up])
    script "pbReceiveItem(#{item})"
    script "$game_self_switches[[#{map}, #{id}, 'A']] = true; $game_map.need_refresh = true"
    instance_exec(&after) if after
  }
end
# taquilla en la que uno se esconde (MGS1; taquilla.rb): con el boton A delante de ella, Snake se mete
# Taquilla en la que Snake se esconde (taquilla.rb). Con lines, lo que ve dentro la primera vez que se mete (en letra pequena); con item,
# ademas se lo lleva (el barracon de las laderas de la isla Akun, la armeria de nivel 1 del B2...)
def locker_event(id, x, y, lines = nil, item: nil, count: 1)
  hide = cmds { script "MGLocker.enter(#{id})" }
  return event(id, "Taquilla", x, y, [page(graphic: "taquilla", dir: 2, list: hide)]) if !lines
  first = cmds do
    script "MGLocker.enter(#{id})"
    if_script("MGLocker.inside?") do
      lines.each { |t| whisper "Snake", t }
      script "pbReceiveItem(:#{item}, #{count})" if item
      self_switch "A", true
    end
  end
  event(id, "Taquilla", x, y, [page(graphic: "taquilla", dir: 2, list: first), page(graphic: "taquilla", dir: 2, self_sw: "A", list: hide)])
end
def chest(id, x, y, map, item, graphic = "chest_ammo", empty: "chest_empty", after: nil)
  event(id, "Caja", x, y, [page(graphic: graphic, dir: 2, list: chest_open_cmds(map, id, item, after)),
                           page(graphic: empty, dir: 8, dir_fix: true, self_sw: "A")])   # abierta y vacia
end
def chest_side(id, x, y, map, chest_id)                                           # (door_block: transparente, pero no se pasa por encima)
  event(id, "Caja", x, y, [page(graphic: "door_block", dir: 2, list: cmds { if_script("!$game_self_switches[[#{map}, #{chest_id}, 'A']]") { script "$game_map.events[#{chest_id}].start" } })])
end

# Trampilla de tw x th (trampillas.rb): una baldosa por casilla, con sus estados: cerrada (sin dibujo: camuflada, se ve el
# suelo del mapa), A abriendose y B abierta (la Armeria B2 y el Pasaje subterraneo)
def trapdoor(ev, first_id, tx, ty, tw, th, n, extra)
  (tw * th).times do |k|
    id = first_id + k; tile = ->(st) { 384 + extra["trap#{n}_#{st}_#{k}"] }
    ev[id] = event(id, "Trampilla #{n}", tx + k % tw, ty + k / tw, [page(through: true), page(tile: tile.(1), self_sw: "A", through: true),
                                                                    page(tile: tile.(2), self_sw: "B", through: true)])
  end
end

# Salidas al borde de un mapa exterior (el autor: en los exteriores nunca se ve el negro de fuera del mapa): la casilla que cambia de mapa
# va donde la camara, centrada en Snake, aun no ensena lo de fuera (fuera de las 8 columnas y las 6 filas del borde); el camino sigue de
# decorado hasta el borde. map_size: el ancho y el alto de un mapa de bloques (su json)
def map_size(json) = (require "json"; JSON.parse(File.read(json)).values_at("w", "h"))
def edge_safe(x, y, size) = [x.clamp(8, size[0] - 9), y.clamp(6, size[1] - 7)]

# un objeto enterrado (la Poke Ball medio hundida en el suelo): se coge con el boton A, una vez (el Canon, el campo nevado, los fosiles...)
def buried_item(id, x, y, item, qty = 1)
  event(id, "Objeto enterrado", x, y, [page(graphic: "Object ball buried", through: true, list: cmds { if_script("pbItemBall(#{item}, #{qty})") { self_switch "A", true } }),
                                       page(self_sw: "A")])
end

# objeto en el suelo, en su Poke Ball (las MT, en la dorada: Characters/Object ball tm, de tools/item_icons.py); con switch,
# no aparece hasta que se enciende; after: lo que pasa al cogerlo (comandos de evento)
def item_ball(id, x, y, item, qty = 1, switch: nil, after: nil)
  g = item.start_with?(":TM") && File.exist?("game/Graphics/Characters/Object ball tm.png") ? "Object ball tm" : "Object ball"
  ball = page(graphic: g, switch: switch, list: cmds { if_script("pbItemBall(#{item}, #{qty})") { self_switch "A", true; instance_exec(&after) if after } })
  event(id, "Item", x, y, (switch ? [page(through: true)] : []) + [ball, page(self_sw: "A")])
end
