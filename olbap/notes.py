"""Accès au coffre Obsidian : ajouter une idée, lire les dernières, chercher.

Ce module ne connaît que des chemins et du texte. Il ne sait rien du web :
on peut le tester et le réutiliser (plus tard pour /ia) sans Flask.
"""
import os
import threading
import unicodedata
from datetime import datetime

IDEAS = "Idées.md"
MAX_IDEA = 1000          # caractères par idée
MAX_FILE = 2_000_000     # on ignore les fichiers de plus de 2 Mo dans la recherche
SEP = " · "              # sépare la date du texte dans Idées.md

# shortcut: ce verrou ne protège qu'un seul processus (waitress = 1 processus, plusieurs threads).
# Passer à fcntl.flock si un jour plusieurs processus écrivent dans Idées.md.
_lock = threading.Lock()


def add_idea(vault, text, now=None):
    """Ajoute « - AAAA-MM-JJ HH:MM · texte » à la fin d'Idées.md et ne rend la main
    qu'une fois les octets écrits sur le disque (fsync)."""
    text = " ".join(text.split())  # une idée = une ligne : retours à la ligne et tabulations retirés
    if not text:
        raise ValueError("idée vide")
    if len(text) > MAX_IDEA:
        raise ValueError(f"idée trop longue ({len(text)} caractères, maximum {MAX_IDEA})")
    date = f"{now or datetime.now():%Y-%m-%d %H:%M}"
    path = os.path.join(vault, IDEAS)
    with _lock:
        prefix = ""
        if not os.path.exists(path):
            prefix = "# Idées\n\n"
        else:
            with open(path, "rb") as f:  # si la note a été éditée sans retour à la ligne final, on en ajoute un
                if os.path.getsize(path) > 0:
                    f.seek(-1, os.SEEK_END)
                    if f.read(1) != b"\n":
                        prefix = "\n"
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"{prefix}- {date}{SEP}{text}\n")
            f.flush()
            os.fsync(f.fileno())
    return {"title": date, "body": text}


def last_ideas(vault, n=5):
    """Les n dernières lignes « - ... » d'Idées.md, la plus récente en premier."""
    path = os.path.join(vault, IDEAS)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", errors="replace") as f:
        items = [line[2:].strip() for line in f if line.startswith("- ")]
    out = []
    for item in reversed(items[-n:]):
        date, sep, body = item.partition(SEP)
        out.append({"title": date, "body": body} if sep else {"title": "", "body": item})
    return out


def fold(s):
    """Minuscules sans accents : « Idées » et « idees » deviennent identiques."""
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))


def search(vault, query, limit=10):
    """Fichiers .md contenant TOUS les mots (dans le texte ou le chemin), les plus pertinents d'abord.
    Renvoie (résultats, nombre total de fichiers trouvés)."""
    words = fold(query).split()
    if not words:
        raise ValueError("usage : /s <mots>")
    found = []
    for root, dirs, files in os.walk(vault):  # ne suit pas les liens symboliques de dossiers
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))  # ignore .obsidian, .trash…
        for name in sorted(files):
            path = os.path.join(root, name)
            if not name.endswith(".md") or os.path.islink(path) or os.path.getsize(path) > MAX_FILE:
                continue
            with open(path, encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()
            rel = os.path.relpath(path, vault).replace(os.sep, "/")
            folded = [fold(line) for line in lines]
            hay = fold(rel) + "\n" + "\n".join(folded)
            if not all(w in hay for w in words):
                continue
            best = max(range(len(lines)), key=lambda i: sum(w in folded[i] for w in words), default=0)
            snippet = lines[best].strip()[:240] if lines else ""
            score = sum(hay.count(w) for w in words)
            found.append((-score, rel, {"title": f"{rel}:{best + 1}", "body": snippet}))
    found.sort(key=lambda t: t[:2])
    return [item for _, _, item in found[:limit]], len(found)
