#!/usr/bin/env python3
"""El mapa de la region de Shadow Moses (el del viaje rapido del posjuego y la Pokedex), al estilo del de B/N: la isla nevada en el mar de
Bering, con la cadena de zonas de MGS1 de sur a norte (el Muelle, abajo; la base de REX, arriba; de VGCartography, Full Game Overhead) y la
ruta de escape bajando por la derecha hasta la salida. Las zonas con viaje rapido, en cuadrados; las salas de dentro de una zona, en puntos.
Rejilla de Essentials: 30x20 casillas de 16 px (480x320); se dibuja a la mitad (arte, 8 px por casilla) y se amplia x2.
Uso: PYTHONPATH=tools/pilfix python3 tools/mapa_region.py [--install] -> work/capturas/mapa_region.png (con los nombres, la vista previa) y
work/blocks/region_points.json (las casillas: las lee tools/pbs.rb); --install, a Graphics/UI/Town Map/mapRegion0.png"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw

W, H, S = 30, 20, 8                                                             # casillas y px de arte por casilla
# las zonas (x, y en casillas; el nombre, el del juego) y por donde se va de una a otra
ZONES = {
    "muelle": (7, 18, "Muelle"), "heli": (7, 16, "Helipuerto"), "hangar": (7, 14, "Hangar de tanques"), "canon": (7, 12, "Cañón"),
    "almacen": (7, 10, "Almacén de cabezas nucleares"), "cueva": (7, 8, "Cueva"), "pasillo": (7, 6, "Pasillo subterráneo"),
    "torreA": (9, 4, "Torre de comunicaciones A"), "torreB": (12, 4, "Torre de comunicaciones B"), "campo": (15, 3, "Campo nevado"),
    "horno": (18, 3, "Alto horno"), "monta": (21, 3, "Montacargas"), "raven": (21, 6, "Almacén frigorífico"),
    "pasaje": (21, 8, "Pasaje subterráneo"), "base": (21, 10, "Base subterránea"), "rex": (21, 12, "Hangar de REX"),
    "escape": (25, 12, "Ruta de escape"), "salida": (25, 18, "Exterior"),
    "akun": (26, 2, "Isla Akun"),                                               # (la isla de Mewtwo, posjuego: aparte, al noreste)
}
AKUN = (27.5, 1.65, 2.25, 1.4)                                                  # la isla Akun: su centro y sus radios (casillas)
VOLCAN = (28.3, 1.35)                                                           # su volcan, con el crater en lo alto
ROOMS = {"celda": (4, 14, "Celda y armería"), "lab": (4, 10, "Laboratorio de Otacon"), "comandante": (4, 8, "Sala del Comandante"),
         "secreto": (10, 8, "Laboratorio secreto")}
LINKS = [("muelle", "heli"), ("heli", "hangar"), ("hangar", "canon"), ("canon", "almacen"), ("almacen", "cueva"), ("cueva", "pasillo"),
         ("pasillo", "torreA"), ("torreA", "torreB"), ("torreB", "campo"), ("campo", "horno"), ("horno", "monta"), ("monta", "raven"),
         ("raven", "pasaje"), ("pasaje", "base"), ("base", "rex"), ("rex", "escape"), ("escape", "salida"),
         ("hangar", "celda"), ("almacen", "lab"), ("almacen", "comandante"), ("cueva", "secreto")]
C = {"sea": "#1f2836", "sea2": "#273246", "shallow": "#34445c", "foam": "#6f7f96", "snow": "#d6dde5", "snow2": "#c3ccd6", "snow3": "#aab4c0",
     "rock": "#7d858d", "rock2": "#5f666e", "cliff": "#4a5058", "route": "#eef2f5", "route_o": "#3a4250", "zone": "#4f8fa3", "zone_l": "#8fc6d4",
     "zone_o": "#22303c", "room": "#b8935a", "room_l": "#e0c48a"}
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def noise(w, h, seed, scale):
    """ruido suave (suma de senos) en [0, 1]"""
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:w].astype(float); n = np.zeros((h, w))
    for k in range(6):
        fx, fy, ph = r.uniform(0.5, 2.5) / scale, r.uniform(0.5, 2.5) / scale, r.uniform(0, 6.3, 2)
        n += np.sin(xx * fx * (k + 1) + ph[0]) * np.cos(yy * fy * (k + 1) + ph[1]) / (k + 1)
    return (n - n.min()) / (n.max() - n.min())

def shift(a, k, ax, akun):
    """np.roll, pero lo de la isla Akun (en la esquina) no da la vuelta: lo suyo que sale por un borde no entra por el otro"""
    w = np.roll(a & akun, k, ax); idx = [slice(None)] * 2; idx[ax] = slice(0, k) if k > 0 else slice(k, None); w[tuple(idx)] = False
    return np.roll(a & ~akun, k, ax) | w

def cen(k):
    x, y, _ = ZONES[k] if k in ZONES else ROOMS[k]
    return x * S + S // 2, y * S + S // 2

def near_shore(land, k):
    """lo que esta a menos de k px de la costa"""
    inner = land.copy()
    for i in range(1, k + 1): inner &= np.roll(land, i, 0) & np.roll(land, -i, 0) & np.roll(land, i, 1) & np.roll(land, -i, 1)
    return land & ~inner

def build():
    AW, AH = W * S, H * S
    yy, xx = np.mgrid[0:AH, 0:AW].astype(float)
    d = np.full((AH, AW), 1e9)                                                  # (distancia a las rutas: lo de cerca queda despejado)
    for a, b in LINKS:
        (ax, ay), (bx, by) = cen(a), cen(b); vx, vy = bx - ax, by - ay; L = max(vx * vx + vy * vy, 1e-6)
        t = np.clip(((xx - ax) * vx + (yy - ay) * vy) / L, 0, 1)
        d = np.minimum(d, np.hypot(xx - (ax + t * vx), yy - (ay + t * vy)))
    # la isla: una sola, redondeada, con la costa irregular; el Muelle, en una ensenada al sur
    nx, ny = (xx - 15.2 * S) / (13.6 * S), (yy - 10.3 * S) / (10.2 * S)
    r = (np.abs(nx) ** 2.4 + np.abs(ny) ** 2.4) ** (1 / 2.4)
    n = noise(AW, AH, 7, 14)
    land = r < 0.97 + 0.16 * (n - 0.5)
    bay = (np.abs(xx - cen("muelle")[0]) < 2.6 * S + 4 * noise(AW, AH, 5, 4)) & (yy > cen("muelle")[1] + 3)
    land &= ~bay
    land |= d < 4                                                               # (las rutas, siempre en tierra)
    akun = np.hypot((xx - AKUN[0] * S) / (AKUN[2] * S), (yy - AKUN[1] * S) / (AKUN[3] * S)) < 1 + 0.22 * (noise(AW, AH, 13, 3) - 0.5)
    land |= akun
    img = np.zeros((AH, AW, 3))
    img[:] = hexc(C["sea"]); img[noise(AW, AH, 3, 9) > 0.55] = hexc(C["sea2"])
    near = np.zeros((AH, AW), bool)                                             # el agua de la orilla: menos honda y con espuma
    for k in range(1, 6): near |= shift(land, k, 0, akun) | shift(land, -k, 0, akun) | shift(land, k, 1, akun) | shift(land, -k, 1, akun)
    img[near & ~land] = hexc(C["shallow"])
    foam = (shift(land, 1, 0, akun) | shift(land, -1, 0, akun) | shift(land, 1, 1, akun) | shift(land, -1, 1, akun)) & ~land
    img[foam] = hexc(C["foam"])
    tone = noise(AW, AH, 11, 16)                                                # (la nieve, con manchas suaves y grandes: sin ruido)
    img[land] = hexc(C["snow"]); img[land & (tone > 0.68)] = hexc(C["snow2"])
    # el interior: montanas de roca (lejos de las rutas), con la cara de arriba con luz y la de abajo en sombra
    m = noise(AW, AH, 21, 22)                                                   # (pocas cordilleras grandes)
    mount = land & (m > 0.64) & (d > 11) & ~near_shore(land, 6) & ~akun
    top = mount & ~(np.roll(mount, 2, 0) & np.roll(mount, 3, 0))                # la cumbre, nevada y con luz; la cara de abajo, en sombra
    face = mount & ~(np.roll(mount, -3, 0) & np.roll(mount, -4, 0))
    img[mount] = hexc(C["rock"]); img[mount & (noise(AW, AH, 31, 4) > 0.6)] = hexc(C["rock2"])
    img[top] = hexc(C["snow2"]); img[top & ~np.roll(mount, 1, 0)] = hexc(C["snow"])
    img[face] = hexc(C["rock2"]); img[mount & ~np.roll(mount, -1, 0)] = hexc(C["cliff"])
    shore = land & ~(shift(land, -1, 0, akun) & shift(land, 1, 1, akun) & shift(land, -1, 1, akun))   # el borde de la isla: acantilado oscuro
    img[shore] = hexc(C["cliff"])
    # la isla Akun no es nieve: el bosque templado de abajo (verde apagado), la arena negra de su costa y, arriba, su volcan: un cono de
    # basalto, ancho abajo y estrecho arriba, con nieve en lo alto que baja en lenguas, el lado de la izquierda con luz y el de la derecha en
    # sombra, y el crater en la cima (dentro, oscuro, con su borde de atras en sombra)
    low = akun & ~shore
    img[low] = hexc("#69735c"); img[low & (noise(AW, AH, 19, 3) > 0.6)] = hexc("#5d6852")
    img[low & ~np.roll(low, -2, 0)] = hexc("#46403c")                           # (la arena negra, abajo)
    vcx, vtop, vbase = VOLCAN[0] * S, VOLCAN[1] * S - 5, VOLCAN[1] * S + 6
    t = np.clip((yy - vtop) / (vbase - vtop), 0, 1)
    hw = 3.5 + 7.5 * t ** 0.85 + 0.6 * (noise(AW, AH, 17, 2) - 0.5)
    cone = low & (yy >= vtop) & (np.abs(xx + 0.5 - vcx) < hw) & (yy <= vbase - 3 * ((xx + 0.5 - vcx) / 11) ** 2)
    lit = xx + 0.5 < vcx - 0.25 * hw
    tongue = t < 0.45 + 0.2 * np.sin((xx - vcx) * 1.4) * (np.abs(xx - vcx) > 1.5)
    img[cone] = hexc(C["rock2"]); img[cone & lit] = hexc(C["rock"])
    img[cone & tongue] = hexc(C["snow3"]); img[cone & tongue & lit] = hexc(C["snow"])
    img[cone & tongue & ~lit & (xx + 0.5 < vcx + 0.3 * hw)] = hexc(C["snow2"])
    img[cone & ~np.roll(cone, -1, 0)] = hexc(C["cliff"])                         # (su pie, en sombra)
    crater = np.hypot((xx + 0.5 - vcx) / 3.8, (yy + 0.5 - (vtop + 1.2)) / 1.7) < 1
    img[crater] = hexc(C["snow"]); inner = np.hypot((xx + 0.5 - vcx) / 2.7, (yy + 0.5 - (vtop + 1.3)) / 1.0) < 1
    img[inner] = hexc("#3b3533"); img[inner & ~np.roll(inner, 1, 0)] = hexc("#2a2526")
    cone |= crater
    im = Image.fromarray(img.astype(np.uint8)); dr = ImageDraw.Draw(im)
    # pinares nevados: alrededor del campo nevado y de las torres, y junto al Helipuerto
    rng = np.random.default_rng(4)
    for (cx, cy, rad) in ((15.5, 2.5, 4.2), (11, 3.5, 2.5), (9.5, 16.5, 2.6), (24.5, 8, 2.4), (26.6, 1.9, 0.9)):
        for _ in range(int(rad * rad * 9)):
            a, rr = rng.uniform(0, 6.28), rad * S * math.sqrt(rng.uniform(0, 1))
            px, py = int(cx * S + math.cos(a) * rr), int(cy * S + math.sin(a) * rr)
            if not (0 <= px < AW and 0 <= py < AH) or not land[py, px] or d[py, px] < 6 or mount[py, px] or cone[py, px] or (akun[py, px] and shore[py, px]): continue
            if akun[py, px] and abs(px - cen("akun")[0]) < 6 and abs(py - cen("akun")[1]) < 6: continue   # (no sobre su cuadrado)
            dr.polygon([(px, py - 3), (px - 2, py + 1), (px + 2, py + 1)], fill=hexc("#3c5248")); dr.point((px, py - 3), fill=hexc("#e8eef2"))
            dr.point((px - 1, py + 1), fill=hexc("#2c3d36")); dr.point((px, py + 2), fill=hexc("#4a3a2c"))
    for a, b in LINKS: dr.line([cen(a), cen(b)], fill=hexc(C["route_o"]), width=4)   # las rutas: blancas con su borde oscuro
    for a, b in LINKS: dr.line([cen(a), cen(b)], fill=hexc(C["route"]), width=2)
    for k in ROOMS:                                                             # las salas: puntos ambar
        x, y = cen(k); dr.rectangle((x - 2, y - 2, x + 1, y + 1), fill=hexc(C["zone_o"])); dr.rectangle((x - 1, y - 1, x, y), fill=hexc(C["room_l"]))
        dr.point((x - 1, y), fill=hexc(C["room"])); dr.point((x, y), fill=hexc(C["room"]))
    for k in ZONES:                                                             # las zonas: cuadrados azul acero con luz arriba
        x, y = cen(k); dr.rectangle((x - 4, y - 4, x + 3, y + 3), fill=hexc(C["zone_o"])); dr.rectangle((x - 3, y - 3, x + 2, y + 2), fill=hexc(C["zone"]))
        dr.rectangle((x - 3, y - 3, x + 2, y - 2), fill=hexc(C["zone_l"])); dr.point((x - 3, y - 1), fill=hexc(C["zone_l"]))
    return im.resize((AW * 2, AH * 2), Image.NEAREST)

if __name__ == "__main__":
    m = build()
    out = Image.new("RGB", (480 * 2 + 250, 320 * 2), (20, 20, 20)); out.paste(m.resize((960, 640), Image.NEAREST), (0, 0))
    d = ImageDraw.Draw(out)                                                     # vista previa (x2): un numero en cada sitio y la leyenda
    for i, (k, (x, y, name)) in enumerate(list(ZONES.items()) + list(ROOMS.items())):
        tx, ty = x * 32 + 26, y * 32 + 6
        d.rectangle((tx - 2, ty - 1, tx + 13, ty + 11), fill=(20, 20, 24)); d.text((tx, ty), str(i + 1), fill=(255, 255, 210))
        d.text((975, 12 + i * 24), f"{i + 1:2d}. {name}", fill=(235, 235, 235) if k in ZONES else (220, 196, 140))
    out.save("work/capturas/mapa_region.png"); print("-> work/capturas/mapa_region.png")
    import json                                                                 # las casillas de cada sitio, para el mapa de la region de Essentials
    json.dump({"zones": ZONES, "rooms": ROOMS, "road": [[25, y] for y in range(13, 18)]}, open("work/blocks/region_points.json", "w"),
              ensure_ascii=False)                                              #   (tools/pbs.rb: town_map.txt y MapPosition de cada mapa)
    if "--install" in sys.argv: m.save("game/Graphics/UI/Town Map/mapRegion0.png")
