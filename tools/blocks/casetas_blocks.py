#!/usr/bin/env python3
"""Las cuatro casetas del campo nevado por dentro (MGS1, cap. 20: almacenes pequenos, con estanterias, cajas y lo que guardan), con las salas
de los almacenes del Hangar (hangar_rooms.Room): paredes de acero, suelo de rejilla y salida como en Pokemon (felpudo de dos de ancho,
abajo en medio, como la puerta de fuera). Una por mapa (tools/campo.rb), 10x8: suelo x1..8, filas 2..6.
  - a (nivel 6, arriba a la izquierda): municion (MGS1: cuatro) entre estanterias y taquillas.
  - b (nivel 1, abajo a la izquierda): la Caja de carton C, en su maletin, y dos raciones; cajas de carton al fondo.
  - c (nivel 6, arriba a la derecha): municion (MGS1: seis) entre cajas de madera; aqui, tambien la MT72 Alud.
  - d (nivel 6, abajo a la derecha): la chaff y dos granadas (las aturdidoras); estanteria de proyectiles y taquillas.
  - e (nivel 6, el edificio del norte a la derecha): una racion, aturdidoras y Diazepam; taquillas y estanteria.
  - f (nivel 7, el edificio del norte en medio; en MGS1, solo municion): dos cajitas, el Parche Habilidad y la Caps. Habilidad.
Estanterias y taquillas, contra el muro del fondo (su base, en la primera fila del suelo); lo demas, una fila por delante.
Lo que se coge (los objetos y el maletin) son eventos: tools/campo_events.rb (CASETAS).
Salida en work/blocks/: caseta_<x>_blocks.json, tileset y vista previa. Uso: python3 tools/blocks/casetas_blocks.py"""
import sys
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
from hangar_rooms import Room, A

def hut(name, furnish):
    r = Room(10, 8)
    r.floor(1, 2, 8, 6); r.shell(1, 2, 8, 6, mat=(4, 5))
    furnish(r)
    r.save(f"caseta_{name}", f"Shadow Moses Caseta {name.upper()}")

def a(r):
    r.shelf(1, 1, 3, goods="ammo"); r.steel_boxes(6, 1, 3)                   # estanteria de municion y taquillas (cajas de acero), contra el muro
                                                                             #   del fondo (su base, en la primera fila del suelo)
def b(r):
    r.cardboard(1, 2, 3); r.shelf(7, 1, 2, goods="ammo")                     # cajas de carton y una estanteria; el maletin, en medio (evento)
    r.block(4, 2, 2, 1); r.shadow(4 * A + 1, 3 * A - 1, 6 * A - 1)
def c(r):
    r.wood_crates(1, 2, 2, 2); r.wood_crates(6, 2, 2, 1, stack=1)            # cajas de madera (MGS1), al fondo (una fila por delante: pegadas al
    r.shadow(4 * A + 1, 3 * A - 1, 6 * A - 1)                                #   muro se saldrian del mapa por arriba); entre ellas, la sombra de las
                                                                             #   dos cajitas (eventos: la MT72 y el Huevo Suerte, campo_events.rb)
def d(r):
    r.shelf(1, 1, 3, goods="shells"); r.steel_boxes(6, 1, 3)                 # proyectiles y taquillas
def e(r):
    r.steel_boxes(1, 1, 3); r.shelf(6, 1, 3, goods="ammo")                   # taquillas y una estanteria de municion
def f(r):
    r.shelf(1, 1, 2, goods="shells"); r.steel_boxes(7, 1, 2)                 # proyectiles y taquillas; en medio, las dos cajitas (eventos)
    r.shadow(4 * A + 1, 3 * A - 1, 6 * A - 1)

for name, fn in (("a", a), ("b", b), ("c", c), ("d", d), ("e", e), ("f", f)): hut(name, fn)
