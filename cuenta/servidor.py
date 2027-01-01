"""Pagina para dividir la cuenta: python -m cuenta.servidor [puerto]"""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from cuenta.reparto import por_persona


class Pagina(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/":
            self.responder(200, "text/html", Path(__file__).with_name("index.html").read_bytes())
        elif url.path == "/api/reparto":
            datos = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                valor = por_persona(float(datos["total"]), float(datos["propina"]), int(datos["personas"]))
                self.responder(200, "application/json", json.dumps({"valor": valor}).encode())
            except (KeyError, ValueError) as error:
                self.responder(200, "application/json", json.dumps({"error": str(error)}).encode())
        else:
            self.responder(404, "text/plain", b"No existe")

    def responder(self, estado, tipo, cuerpo):
        self.send_response(estado)
        self.send_header("Content-Type", f"{tipo}; charset=utf-8")
        self.end_headers()
        self.wfile.write(cuerpo)


if __name__ == "__main__":
    puerto = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    HTTPServer(("127.0.0.1", puerto), Pagina).serve_forever()
