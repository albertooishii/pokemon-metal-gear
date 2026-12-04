#!/usr/bin/env python3
"""Sirve la version web (dist/web, de tools/web.sh) en http://localhost:8080/ para probarla, con las cabeceras que pide el motor
(aislamiento entre origenes: SharedArrayBuffer). Uso: python3 tools/web_servidor.py [puerto]"""
import functools, http.server, os, sys

class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        super().end_headers()

port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dist", "web")
print(f"Pokémon Metal Gear (web): http://localhost:{port}/")
http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(H, directory=root)).serve_forever()
