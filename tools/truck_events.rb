# Interiores del Helipuerto: camion (mapa 79: las Poke Balls = la SOCOM de MGS1) y almacen (mapa 80: granadas aturdidoras).
require_relative "evlib"
TRUCK_OUT = [77, 21, 16, 2]               # al bajar: detras del camion, al pie de su rampa, mirando al sur

def truck_events
  m, x, y, d = TRUCK_OUT
  {
    1 => event(1, "Item", 4, 2, [page(graphic: "Object ball", list: cmds { if_script("pbItemBall(:POKEBALL, 5)") { self_switch "A", true } }),
                                 page(self_sw: "A")]),
    2 => event(2, "Salida", 4, 10, [page(trigger: 1, list: cmds { door_exit m, x, y, d })]),  # salida de dos de ancho: pulsando abajo
    3 => event(3, "Salida", 5, 10, [page(trigger: 1, list: cmds { door_exit m, x, y, d })])   # desde el borde del suelo (4-5, 9)
  }
end

STORE_OUT = [77, 7, 33, 2]                # al salir del almacen: delante de su puerta

def store_events
  m, x, y, d = STORE_OUT
  {
    1 => event(1, "Item", 5, 4, [page(graphic: "Object ball", list: cmds { if_script("pbItemBall(:STUNGRENADE, 3)") { self_switch "A", true } }),
                                 page(self_sw: "A")]),
    2 => event(2, "Salida", 4, 8, [page(trigger: 1, list: cmds { door_exit m, x, y, d })]),   # salida de dos de ancho: pulsando abajo
    3 => event(3, "Salida", 5, 8, [page(trigger: 1, list: cmds { door_exit m, x, y, d })]),   # desde el felpudo (4-5, 7)
    4 => trash_can(4, 3, 2)                                                                  # papelera, contra el fondo (vacia)
  }
end

TENT_OUT = [77, 13, 20, 2]                # al salir de la carpa medica: delante de su entrada

def tent_events
  m, x, y, d = TENT_OUT
  {
    1 => event(1, "Vial", 5, 4, [page(graphic: "Object ball", list: cmds { if_script("pbItemBall(:VIAL)") {
                                   script "MGVial.fill"; self_switch "A", true
                                   # Naomi (jefa del equipo medico de FOX-HOUND) explica el Vial por el Codec
                                   script "MGCodec.call(:campbell, \"140.85\")"
                                   say "Naomi: Snake, ¿has cogido algo en esa carpa médica? Déjame ver... Es un Vial."
                                   say "Snake: ¿Un Vial?"
                                   say "Naomi: Una jeringa de primeros auxilios del equipo médico. Recupera del todo a tus Pokémon: heridas, estados alterados, todo."
                                   say "Snake: Suena demasiado bien."
                                   say "Naomi: Tiene truco. Solo lleva una carga. Cuando la gastes, tendrás que rellenarlo descansando en el catre de una carpa médica como esta."
                                   say "Naomi: Si encuentras más carpas por la instalación, podrás llevar más cargas."
                                   say "Snake: ¿Y tú cómo sabes tanto de esto?"
                                   say "Naomi: Soy la jefa del equipo médico de FOX-HOUND, ¿recuerdas?"
                                   script "MGCodec.close"
                                 } }),
                                 page(self_sw: "A")]),
    2 => event(2, "Salida", 4, 8, [page(trigger: 1, list: cmds { door_exit m, x, y, d })]),   # salida de dos de ancho: pulsando abajo
    7 => event(7, "Salida", 5, 8, [page(trigger: 1, list: cmds { door_exit m, x, y, d })]),   # desde el felpudo (4-5, 7)
    3 => event(3, "Catre", 1, 2, [page(list: cmds { script "MGVial.rest" })]),          # catre (x1-2, fila 2): se cura al equipo y se
    5 => event(5, "Catre", 2, 2, [page(list: cmds { script "MGVial.rest" })]),          # rellena el Vial; desde abajo o desde la derecha
    4 => event(4, "PC", 6, 2, [page(dir: 8, list: cmds { script "pbPokeCenterPC" })])
  }
end
