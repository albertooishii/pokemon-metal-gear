#!/usr/bin/env python3
"""Genera/edita una imagen con Gemini directamente (API de Google, generateContent), como Dolce Capriccio.
Clave: GEMINI_API_KEY, tools/gemini/api_key.txt o, si no, la de Dolce Capriccio (nunca se imprime).
Uso: gemini_image.py salida.png "prompt" ref1.png [ref2.png ...] [--model gemini-3.1-flash-image] [--aspect 1:1]"""
import base64, json, os, sys, time, urllib.error, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
KEY_FILES = [os.path.join(HERE, "api_key.txt"), os.path.expanduser("~/Documentos/Dolce Capriccio/productos/generador/api_key.txt")]   # (la del proyecto, antes)

def api_key():
    k = os.environ.get("GEMINI_API_KEY", "").strip()
    for f in KEY_FILES:
        if not k and os.path.exists(f): k = open(f).read().strip()
    if not k: sys.exit("Falta GEMINI_API_KEY o tools/gemini/api_key.txt")
    return k

def generate(out, prompt, refs, model="gemini-3.1-flash-image", tries=8, aspect="1:1", timeout=120):
    parts = [{"inlineData": {"mimeType": "image/png", "data": base64.b64encode(open(r, "rb").read()).decode()}} for r in refs]
    parts.append({"text": prompt})
    body = {"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": aspect}}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    for i in range(tries):
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": api_key()})
        try:
            res = json.loads(urllib.request.urlopen(req, timeout=timeout).read())
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code in (429, 500, 503) and i < tries - 1:
                print(f"intento {i + 1}: HTTP {e.code}, reintento", file=sys.stderr); time.sleep(10 * (i + 1)); continue
            sys.exit(f"HTTP {e.code}: {msg}")
        except (urllib.error.URLError, TimeoutError, OSError) as e:      # cuelgues y cortes de red
            if i == tries - 1: sys.exit(f"Sin respuesta: {e}")
            print(f"intento {i + 1}: {e}, reintento", file=sys.stderr); time.sleep(5); continue
        for cand in res.get("candidates", []):
            for part in cand.get("content", {}).get("parts", []):
                if "inlineData" in part:
                    open(out, "wb").write(base64.b64decode(part["inlineData"]["data"]))
                    print("imagen guardada en", out); return
        if i == tries - 1: sys.exit("Sin imagen: " + json.dumps(res)[:300])
        reason = (res.get("candidates") or [{}])[0].get("finishReason", "?")   # IMAGE_OTHER es aleatorio: mismo prompt otra vez
        print(f"intento {i + 1}: sin imagen ({reason}), reintento", file=sys.stderr); time.sleep(3)

if __name__ == "__main__":
    args = sys.argv[1:]; model = "gemini-3.1-flash-image"
    if "--model" in args: i = args.index("--model"); model = args[i + 1]; del args[i:i + 2]
    aspect = "1:1"
    if "--aspect" in args: i = args.index("--aspect"); aspect = args[i + 1]; del args[i:i + 2]
    generate(args[0], args[1], args[2:], model, aspect=aspect)
