# Interiores del Helipuerto: el camion (mapa 79) y el almacen (mapa 80: granadas aturdidoras). El camion es el mismo en el Helipuerto y
# en el almacen de cabezas nucleares (camiones.rb): se baja donde este aparcado y lleva la carga del sitio donde se subio Snake
require_relative "evlib"
TRUCK_STOPS = { 77 => [21, 16], 92 => [31, 20], 110 => [19, 30] }   # donde puede estar (MGTruck::PLACES): al bajar, detras, al pie de su rampa, mirando al sur

TRUCK_CARGO = 196                         # subido en el almacen: su carga (MGTruck::CARGO); si no, la del Helipuerto
TRUCK_CARGO_C = 231                       # subido en el campo nevado: su carga (MGTruck::CARGO_C)

# la carga de cada sitio (al subir por su rampa): la del Helipuerto, sin interruptor; la del almacen y la del campo nevado, con el suyo
def cargo(id, x, y, item, qty, sw = nil)
  ball = page(graphic: "Object ball", switch: sw, list: cmds { if_script("pbItemBall(:#{item}, #{qty})") { self_switch "A", true } })
  event(id, "Item", x, y, (sw ? [page, ball] : [ball, page(switch: TRUCK_CARGO), page(switch: TRUCK_CARGO_C)]) + [page(self_sw: "A")])
end

def truck_events
  out = cmds { TRUCK_STOPS.each { |m, (x, y)| if_script("MGTruck.at == #{m}") { door_exit m, x, y, 2 } } }
  {
    1 => cargo(1, 4, 2, :POKEBALL, 5),                              # la del Helipuerto (MGS1: la SOCOM)
    5 => cargo(5, 4, 2, :POKEBALL, 3, TRUCK_CARGO), 4 => cargo(4, 7, 5, :GREATBALL, 2, TRUCK_CARGO),   # la del almacen (MGS1: la municion)
    6 => cargo(6, 4, 2, :MOONSTONE, 1, TRUCK_CARGO_C),              # la del campo nevado: la Piedra Lunar (de noche; docs/objetos.md)
    2 => event(2, "Salida", 4, 10, [page(trigger: 1, list: out)]),  # salida de dos de ancho: pulsando abajo
    3 => event(3, "Salida", 5, 10, [page(trigger: 1, list: out)])   # desde el borde del suelo (4-5, 9)
  }
end

STORE_OUT = [77, 7, 33, 2]                # al salir del almacen: delante de su puerta

def store_events
  m, x, y, d = STORE_OUT
  {
    1 => event(1, "Item", 6, 2, [page(graphic: "Object ball", list: cmds { if_script("pbItemBall(:STUNGRENADE, 3)") { self_switch "A", true } }),
                                 page(self_sw: "A")]),
    2 => event(2, "Salida", 4, 8, [page(trigger: 1, list: cmds { door_exit m, x, y, d })]),   # salida de dos de ancho: pulsando abajo
    3 => event(3, "Salida", 5, 8, [page(trigger: 1, list: cmds { door_exit m, x, y, d })]),   # desde el felpudo (4-5, 7)
    4 => trash_can(4, 3, 2)                                                                  # papelera, contra el fondo (vacia)
  }
end

TENT = 81
TENT_OUT = [77, 13, 20, 2]                # al salir de la carpa medica: delante de su entrada

def tent_events
  m, x, y, d = TENT_OUT
  {
    1 => chest(1, 4, 5, TENT, ":VIAL", "chest_vial", empty: "chest_empty_c", after: proc {   # en medio de la sala (el autor)
           script "MGVial.fill"
           # Naomi (jefa del equipo medico de FOX-HOUND) explica el Vial por el Codec
           script "MGCodec.call(:campbell, \"140.85\")"
           say "Naomi: Snake, ¿has cogido algo en esa carpa médica? Déjame ver... Es un Vial."
           say "Snake: ¿Un Vial?"
           say "Naomi: Una jeringa de primeros auxilios del equipo médico. Recupera del todo a tus Pokémon: heridas, estados alterados, todo."
           say "Snake: Suena demasiado bien."
           say "Naomi: Tiene truco. Solo lleva una carga. Cuando la gastes, tendrás que rellenarlo descansando en el catre de una carpa médica como esta."
           say "Naomi: Si encuentras más carpas por la instalación, podrás llevar más cargas."
           say "Snake: ¿Y tú cómo sabes tanto de esto?"
           say "Naomi: Te recuerdo que soy la jefa del equipo médico de FOX-HOUND."
           script "MGCodec.close"
         }),
    6 => chest_side(6, 3, 5, TENT, 1), 8 => chest_side(8, 5, 5, TENT, 1),        # (la caja, centrada en su casilla, asoma a las dos de los lados)
    2 => event(2, "Salida", 4, 8, [page(trigger: 1, list: cmds { door_exit m, x, y, d })]),   # salida de dos de ancho: pulsando abajo
    7 => event(7, "Salida", 5, 8, [page(trigger: 1, list: cmds { door_exit m, x, y, d })]),   # desde el felpudo (4-5, 7)
    3 => event(3, "Catre", 1, 2, [page(list: cmds { script "MGVial.rest" })]),          # catre (x1-2, fila 2): se cura al equipo y se
    5 => event(5, "Catre", 2, 2, [page(list: cmds { script "MGVial.rest" })]),          # rellena el Vial; desde abajo
    4 => event(4, "PC", 6, 2, [page(dir: 8, list: cmds { script "pbPokeCenterPC" })]),
    9 => living_pokemon(9, "CHANSEY", 4, 2, "Chansey cuida de la enfermería, con un huevo listo por si alguien llega herido.",
                         route: [[:wait, 150], :turn_left, [:wait, 70], :turn_down, [:wait, 150], :turn_right, [:wait, 70], :turn_down])   # (arriba en el centro,
    #                                                                                                                         pegada a la pared, como en las demas: el autor)
  }
end
