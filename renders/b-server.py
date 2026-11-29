"""Renderserver voor de fotorealistische tool-renders in renders/b-*.html.

Gebruik (vanuit de projectmap):
    B_THREE=/pad/naar/three-0.160.0 python3 renders/b-server.py [poort]

- Serveert de repo; /vendor/three/... komt uit de map in B_THREE (een lokale
  kopie van het npm-pakket three@0.160.0 met build/ en examples/). Zo wordt er
  tijdens het renderen niets van internet gehaald.
- POST /save {name, data}: schrijft een base64-webp naar fotos/renders/<name>.
- POST /export {name, glb, meta}: GLB + JSON voor b-blender.py naar de map in B_EXPORT.
- POST /plate {name, data}: achtergrondplaat (alleen lucht) als PNG naar B_EXPORT.
- POST /log {msg}: drukt voortgang af in de terminal (en in het bestand uit B_LOG).

Renderen zonder venster, bijvoorbeeld:
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
      --remote-debugging-port=0 --window-size=1600,1100 \
      "http://127.0.0.1:8765/renders/b-offerte.html?auto=1&n=768"
De pagina meldt "KLAAR" via /log zodra de drie webp-bestanden zijn weggeschreven.
"""
import base64
import http.server
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOEL = os.path.join(ROOT, "fotos", "renders")
THREE = os.environ.get("B_THREE", "")
LOG = os.environ.get("B_LOG", "")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def translate_path(self, path):
        if path.startswith("/vendor/three/") and THREE:
            rel = path.split("?", 1)[0][len("/vendor/three/"):]
            return os.path.join(THREE, os.path.normpath(rel).lstrip("./"))
        return super().translate_path(path)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *a):
        pass

    def _json(self, obj):
        antwoord = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(antwoord)))
        self.end_headers()
        self.wfile.write(antwoord)

    def do_POST(self):
        lengte = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(lengte))
        if self.path == "/log":
            regel = str(body.get("msg", ""))
            print(regel, flush=True)
            if LOG:
                with open(LOG, "a") as f:
                    f.write(regel + "\n")
            return self._json({"ok": True})
        if self.path == "/export":
            # GLB + meta voor Blender naar de map uit B_EXPORT
            doel = os.environ.get("B_EXPORT", "")
            if not doel:
                self.send_error(400, "B_EXPORT niet gezet")
                return
            os.makedirs(doel, exist_ok=True)
            naam = os.path.basename(body["name"])
            with open(os.path.join(doel, naam + ".glb"), "wb") as f:
                f.write(base64.b64decode(body["glb"].split(",", 1)[-1]))
            with open(os.path.join(doel, naam + ".json"), "w") as f:
                json.dump(body["meta"], f, indent=1)
            return self._json({"ok": True})
        if self.path == "/plate":
            doel = os.environ.get("B_EXPORT", "")
            naam = os.path.basename(body["name"])
            with open(os.path.join(doel, naam + "-plaat.png"), "wb") as f:
                f.write(base64.b64decode(body["data"].split(",", 1)[-1]))
            return self._json({"ok": True})
        if self.path not in ("/save", "/"):
            self.send_error(404)
            return
        naam = os.path.basename(body["name"])
        if not naam.endswith(".webp"):
            self.send_error(400, "alleen .webp")
            return
        data = body["data"].split(",", 1)[-1]
        os.makedirs(DOEL, exist_ok=True)
        pad = os.path.join(DOEL, naam)
        with open(pad, "wb") as f:
            f.write(base64.b64decode(data))
        self._json({"ok": True, "bytes": os.path.getsize(pad)})


if __name__ == "__main__":
    poort = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    http.server.ThreadingHTTPServer(("127.0.0.1", poort), Handler).serve_forever()
