# Rodeo para el Pillow del sistema (python3-pil 12.3.0-1ubuntu2, 13-11-2026): resize() en vecino mas cercano (NEAREST) falla con
# SystemError, y casi todos los generadores de tools/ lo usan. Hace lo mismo que Pillow por dentro (una transformacion afin en NEAREST:
# pixeles identicos) y solo si el de verdad falla: cuando Ubuntu lo arregle, no hace nada y se puede borrar esta carpeta.
# Uso: PYTHONPATH=tools/pilfix python3 tools/... (desde la raiz del proyecto; tapa el sitecustomize del sistema, el de apport)
from PIL import Image

def _broken():
    try: Image.new("L", (1, 1)).resize((2, 2), Image.Resampling.NEAREST); return False
    except SystemError: return True

if _broken():
    _orig = Image.Image.resize
    def _resize(self, size, resample=None, box=None, reducing_gap=None):
        if not (resample == Image.Resampling.NEAREST or (resample is None and self.mode in ("1", "P"))):
            return _orig(self, size, resample, box, reducing_gap)
        w, h = size; b = box or (0, 0) + self.size
        if (w, h) == self.size and tuple(b) == (0, 0) + self.size: return self.copy()
        return self.transform((w, h), Image.Transform.AFFINE, ((b[2] - b[0]) / w, 0, b[0], 0, (b[3] - b[1]) / h, b[1]), Image.Resampling.NEAREST)
    Image.Image.resize = _resize
