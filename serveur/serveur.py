#!/usr/bin/env python3
"""Serveur local de l'appli Noël 2026, avec partage entre téléphones (réseau local seulement).

- Sert uniquement index.html (pas le reste du dossier, ni l'historique Git).
- /api/sync garde une copie commune de l'état : chaque téléphone envoie ce qui a changé
  et récupère les changements des autres. Le dernier changement gagne, clé par clé.
- L'état commun est enregistré dans serveur/etat-partage.json (non versionné).

Utilisation :
    python3 serveur/serveur.py                     # port 8000, toutes les interfaces du LXC
    python3 serveur/serveur.py --port 8000 --bind 172.16.0.52
Ne jamais ouvrir ce port vers internet (pas de redirection de port sur la box).
"""
import argparse
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

RACINE = Path(__file__).resolve().parent.parent
FICHIER_APPLI = RACINE / "index.html"
FICHIER_ETAT = Path(__file__).resolve().parent / "etat-partage.json"
TAILLE_MAX = 1_000_000        # octets acceptés par envoi
CLE_MAX, VALEUR_MAX = 200, 20_000

verrou = threading.Lock()
# etat = {"version": n, "cles": {chemin: {"v": valeur JSON en texte ou None, "ver": n}}}
etat = {"version": 0, "cles": {}}


def charger():
    global etat
    try:
        donnees = json.loads(FICHIER_ETAT.read_text(encoding="utf-8"))
        if isinstance(donnees.get("version"), int) and isinstance(donnees.get("cles"), dict):
            etat = donnees
    except (OSError, ValueError):
        pass


def enregistrer():
    tmp = FICHIER_ETAT.with_suffix(".tmp")
    tmp.write_text(json.dumps(etat, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, FICHIER_ETAT)


class Gestionnaire(BaseHTTPRequestHandler):
    server_version = "Noel2026"

    def log_message(self, fmt, *args):  # journal discret : seulement les erreurs
        pass

    def envoyer(self, code, corps, type_="application/json; charset=utf-8"):
        if isinstance(corps, (dict, list)):
            corps = json.dumps(corps, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", type_)
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(corps)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path in ("/", "/index.html"):
            try:
                self.envoyer(200, FICHIER_APPLI.read_bytes(), "text/html; charset=utf-8")
            except OSError:
                self.envoyer(500, {"erreur": "index.html introuvable"})
        elif url.path == "/api/sync":
            try:
                depuis = int(parse_qs(url.query).get("depuis", ["0"])[0])
            except ValueError:
                depuis = 0
            with verrou:
                changements = {k: c["v"] for k, c in etat["cles"].items() if c["ver"] > depuis}
                self.envoyer(200, {"version": etat["version"], "changements": changements})
        else:
            self.envoyer(404, {"erreur": "introuvable"})

    def do_POST(self):
        if urlparse(self.path).path != "/api/sync":
            return self.envoyer(404, {"erreur": "introuvable"})
        try:
            taille = int(self.headers.get("Content-Length", "0"))
            if not 0 < taille <= TAILLE_MAX:
                raise ValueError("taille")
            recu = json.loads(self.rfile.read(taille).decode("utf-8"))
            changements = recu["changements"]
            if not isinstance(changements, dict):
                raise ValueError("format")
            for k, v in changements.items():
                if not (isinstance(k, str) and 0 < len(k) <= CLE_MAX and "/" in k):
                    raise ValueError("clé")
                if not (v is None or (isinstance(v, str) and len(v) <= VALEUR_MAX)):
                    raise ValueError("valeur")
        except (ValueError, KeyError, TypeError, UnicodeDecodeError):
            return self.envoyer(400, {"erreur": "envoi refusé"})
        with verrou:
            for k, v in changements.items():
                etat["version"] += 1
                etat["cles"][k] = {"v": v, "ver": etat["version"]}
            if changements:
                enregistrer()
            self.envoyer(200, {"version": etat["version"]})


def main():
    p = argparse.ArgumentParser(description="Serveur local de l'appli Noël 2026")
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--bind", default="0.0.0.0", help="adresse d'écoute (défaut : toutes)")
    a = p.parse_args()
    charger()
    serveur = ThreadingHTTPServer((a.bind, a.port), Gestionnaire)
    print(f"Appli Noël 2026 servie sur le port {a.port} (Ctrl+C pour arrêter)")
    print(f"État partagé : {FICHIER_ETAT}")
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt.")


if __name__ == "__main__":
    main()
