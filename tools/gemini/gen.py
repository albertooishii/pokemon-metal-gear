#!/usr/bin/env python3
"""Genera una imagen con Gemini (API REST, igual que en Dolce Capriccio).
La clave se lee de la variable GEMINI_API_KEY o de tools/gemini/api_key.txt (no se imprime nunca).
Uso: python3 tools/gemini/gen.py --prompt "..." [--ref a.png --ref b.png] --out work/gemini/x.png [--aspect 1:1]"""
import argparse, base64, json, mimetypes, os, sys, time, urllib.request

MODEL = "gemini-3.1-flash-image"
HERE = os.path.dirname(os.path.abspath(__file__))

def api_key():
    k = os.environ.get("GEMINI_API_KEY")
    f = os.path.join(HERE, "api_key.txt")
    if not k and os.path.exists(f): k = open(f, encoding="utf-8").read().strip()
    if not k: sys.exit("Falta la clave: GEMINI_API_KEY o tools/gemini/api_key.txt")
    return k

def img_part(path):
    mime = mimetypes.guess_type(path)[0] or "image/png"
    return {"inlineData": {"mimeType": mime, "data": base64.b64encode(open(path, "rb").read()).decode()}}

def generate(prompt, refs=(), aspect="1:1", retries=3):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    body = {"contents": [{"parts": [*(img_part(r) for r in refs), {"text": prompt}]}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": aspect}}}
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": api_key()})
    for n in range(retries):
        try:
            data = json.load(urllib.request.urlopen(req, timeout=180))
            for part in data["candidates"][0]["content"]["parts"]:
                if "inlineData" in part: return base64.b64decode(part["inlineData"]["data"])
            raise RuntimeError("respuesta sin imagen: " + json.dumps(data)[:300])
        except Exception as e:
            if n == retries - 1: raise
            print("reintento:", str(e)[:200]); time.sleep(5 * (n + 1))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True); ap.add_argument("--ref", action="append", default=[])
    ap.add_argument("--out", required=True); ap.add_argument("--aspect", default="1:1")
    a = ap.parse_args()
    open(a.out, "wb").write(generate(a.prompt, a.ref, a.aspect)); print("guardado", a.out)
