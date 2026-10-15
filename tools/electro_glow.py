"""El brillo azul de la corriente entre las lamas de la rejilla electrificada del almacen B2 (MGElectric::GLOW, electrico.rb): las rendijas de la
rejilla, en azul semitransparente, en una imagen que empieza en la casilla (15, 25). El plugin la enciende por tandas con un pulso y la apaga.
Uso: python3 tools/electro_glow.py (despues de almacen_b2_blocks.py) -> game/Graphics/Pictures/b2_electro.png"""
from PIL import Image
import numpy as np
S = 32
X0, Y0, X1, Y1 = 15, 25, 45, 50                                                  # la caja de las zonas (MGElectric::ZONES, sin el hueco bajo el muro)
ZONES = [(28, 25, 31, 47), (15, 48, 45, 50)]
a = np.asarray(Image.open("work/blocks/almacen_b2_preview.png").convert("L")).astype(int)
inz = np.zeros(a.shape, bool)
for x0, y0, x1, y1 in ZONES: inz[y0*S:(y1+1)*S, x0*S:(x1+1)*S] = True
gap = np.zeros(a.shape, bool)
for d in (1, 2): gap |= inz & (a < np.roll(a, d, 1) - 6) & (a < np.roll(a, -d, 1) - 6)   # las rendijas: mas oscuras que sus vecinas
out = np.zeros(a.shape + (4,), np.uint8)
out[gap] = (80, 140, 230, 191)
Image.fromarray(out[Y0*S:(Y1+1)*S, X0*S:(X1+1)*S]).save("game/Graphics/Pictures/b2_electro.png")
