"""La caja metalica grande del escenario (como las del Muelle; la de los interiores del Helipuerto, sin nieve), en px de arte: tapa con
luz, canto iluminado y frente en sombra (mas oscuro abajo), con costillas y su placa. La usan los interiores (interiors.py) y la carga de la
grua del alto horno (grua_horno.py). R(x0, y0, x1, y1, color) pinta un rectangulo; O(x0, y0, x1, y1, color), su contorno."""
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def metal_crate(R, O, px, py, pw, ph):
    top = int((ph - py) * 0.45); fr = py + top
    R(px, py, pw, fr, "#98a4a2"); R(px + 2, py + 2, pw - 2, py + 3, "#b9c4c2")
    R(px, fr, pw, fr + 2, "#c7d1cf")
    for k, yy in enumerate(range(fr + 2, ph)):
        f = k / max(1, ph - fr - 3); R(px, yy, pw, yy + 1, tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc("#6b7674"), hexc("#454e4c"))))
    for xx in range(px + 3, pw - 2, 4): R(xx, fr + 3, xx + 1, ph - 3, (30, 36, 35, 70))
    cx = (px + pw) // 2; R(cx - 4, fr + 4, cx + 4, fr + 7, "#9aa5a3")
    R(px, ph - 2, pw, ph, "#2e3534"); O(px, py, pw, ph, "#252b2a")
