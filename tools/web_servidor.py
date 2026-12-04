#!/usr/bin/env python3
"""Sirve la version web (dist/web, de tools/web.sh) en http://localhost:8080/ para probarla, con las cabeceras que pide el motor
(aislamiento entre origenes: SharedArrayBuffer). Uso: python3 tools/web_servidor.py [puerto] [--movil]
Con --movil se abre a la red de casa por HTTPS (el motor usa hilos y el navegador solo los deja en una pagina segura): certificado
propio en work/web/cert, el movil avisa de que no es de confianza y hay que aceptarlo una vez."""
import functools, http.server, os, socket, ssl, subprocess, sys

class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cache-Control", "no-cache")   # (que se vea siempre la ultima version)
        super().end_headers()

movil = "--movil" in sys.argv
args = [a for a in sys.argv[1:] if a != "--movil"]
port = int(args[0]) if args else 8080
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
srv = http.server.ThreadingHTTPServer(("0.0.0.0" if movil else "127.0.0.1", port),
                                      functools.partial(H, directory=os.path.join(base, "dist", "web")))
if movil:
    cert = os.path.join(base, "work", "web", "cert")
    os.makedirs(cert, exist_ok=True)
    crt, key = os.path.join(cert, "cert.pem"), os.path.join(cert, "key.pem")
    if not os.path.exists(crt):
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "3650", "-subj", "/CN=Pokemon Metal Gear",
                        "-keyout", key, "-out", crt], check=True, capture_output=True)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(crt, key)
    srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("10.255.255.255", 1)); ip = s.getsockname()[0]; s.close()
    print(f"Pokémon Metal Gear (web), en el movil (misma wifi): https://{ip}:{port}/")
else:
    print(f"Pokémon Metal Gear (web): http://localhost:{port}/")
srv.serve_forever()
