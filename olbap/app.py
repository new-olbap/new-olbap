"""olbap — serveur web du terminal personnel.

Le navigateur envoie une ligne de texte (« /i ... »). Le serveur la découpe en
nom de commande + argument et appelle la fonction Python prévue. Le texte n'est
jamais exécuté : aucun shell, aucun eval.
"""
import hmac
import os
import socket
import sys

from flask import Flask, Response, jsonify, render_template, request

import notes

VAULT = os.environ.get("OLBAP_VAULT", "")
PASSWORD = os.environ.get("OLBAP_PASSWORD", "")
HOST = os.environ.get("OLBAP_HOST", "0.0.0.0")
PORT = int(os.environ.get("OLBAP_PORT", "8080"))

if not os.path.isdir(VAULT) or not PASSWORD:
    sys.exit("OLBAP_VAULT doit pointer vers un dossier existant et OLBAP_PASSWORD doit être défini.")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # une commande ne dépasse pas 16 Ko


def reply(ok, text, items=(), status=200):
    return jsonify(ok=ok, text=text, items=list(items)), status


def cmd_info(arg):
    items = [{"title": usage, "body": desc} for usage, desc in COMMANDS.values()]
    items.append({"title": "clavier", "body": "Tab complète · Entrée valide · Échap ferme · ↑ rappelle la commande précédente"})
    return reply(True, "commandes disponibles", items)


def cmd_i(arg):
    if arg:
        return reply(True, f"idée enregistrée dans {notes.IDEAS}", [notes.add_idea(VAULT, arg)])
    ideas = notes.last_ideas(VAULT)
    return reply(True, f"{len(ideas)} dernières idées" if ideas else "aucune idée pour l'instant", ideas)


def cmd_s(arg):
    items, total = notes.search(VAULT, arg)
    if not total:
        return reply(True, f"aucune note ne contient : {arg}")
    return reply(True, f"{total} note(s) trouvée(s)" + (f", {len(items)} affichées" if total > len(items) else ""), items)


# nom → (usage, description, fonction). Ajouter une commande = une ligne ici + une fonction.
HANDLERS = {
    "/i": ("/i [texte]", "ajoute une idée datée dans Idées.md · seule : tes 5 dernières idées", cmd_i),
    "/s": ("/s <mots>", "cherche dans les notes, même sans IA", cmd_s),
    "/info": ("/info", "affiche cette aide", cmd_info),
}
COMMANDS = {name: (usage, desc) for name, (usage, desc, _) in HANDLERS.items()}


@app.before_request
def require_password():
    auth = request.authorization
    given = (auth.password or "") if auth and auth.type == "basic" else ""
    if not hmac.compare_digest(given.encode(), PASSWORD.encode()):
        return Response("mot de passe requis", 401, {"WWW-Authenticate": 'Basic realm="olbap", charset="UTF-8"'})


@app.after_request
def security_headers(resp):
    resp.headers["Content-Security-Policy"] = "default-src 'self'"  # aucun script ni style venu d'ailleurs
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


@app.get("/")
def index():
    commands = [{"name": n, "usage": u, "help": d} for n, (u, d) in COMMANDS.items()]
    return render_template("index.html", commands=commands)


@app.post("/api/cmd")
def run_command():
    # get_json() refuse tout ce qui n'est pas application/json (erreur 415) :
    # un autre site ne peut donc pas poster ici à ta place (protection CSRF).
    data = request.get_json()
    line = data.get("line") if isinstance(data, dict) else None
    if not isinstance(line, str):
        return reply(False, "requête invalide", status=400)
    name, _, arg = line.strip().partition(" ")
    entry = HANDLERS.get(name.lower())
    if not entry:
        return reply(False, f"commande inconnue : {name} — tape /info")
    try:
        return entry[2](arg.strip())
    except ValueError as e:
        return reply(False, str(e))
    except OSError as e:
        app.logger.exception("erreur disque")
        return reply(False, f"erreur disque : {e.strerror} — rien n'est confirmé, la commande est remise dans le champ", status=500)


def lan_ip():
    """Adresse de cette machine sur le réseau local (celle à taper sur le téléphone)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))  # UDP : aucun paquet n'est envoyé, on demande juste quelle carte réseau servirait
            return s.getsockname()[0]
        except OSError:
            return "IP-DE-CETTE-MACHINE"


if __name__ == "__main__":
    from waitress import serve

    print(f"olbap prêt — coffre : {VAULT}")
    print(f"  sur cette machine : http://localhost:{PORT}")
    if HOST != "127.0.0.1":
        print(f"  depuis le téléphone (même Wi-Fi) : http://{lan_ip()}:{PORT}   ← bien « http », pas « https »")
    serve(app, host=HOST, port=PORT)
