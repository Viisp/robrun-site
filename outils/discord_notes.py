"""Poste chaque nouvelle patch note dans le salon #patch-notes du Discord (webhook en secret GitHub).

Usage : DISCORD_PATCHNOTES_WEBHOOK=... python outils/discord_notes.py [--marquer]
--marquer : note toutes les patch notes actuelles comme déjà postées, sans rien envoyer.
"""
import html
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).parent))
import build  # noqa: E402

POSTES = RACINE / "data/discord-postes.json"
PAGE = "https://robrun-exe.fr/patch-notes/"


def texte(h, limite=1500):
    h = re.sub(r"<li>", "\n• ", h)
    h = re.sub(r"</(p|h2|h3|ul)>", "\n", h)
    t = html.unescape(re.sub(r"<[^>]+>", "", h))
    t = re.sub(r"\n\s*\n+", "\n", t).strip()
    if len(t) > limite:
        t = t[:limite].rsplit("\n", 1)[0].rstrip() + "\n…"
    return t


def corps_note(note):
    return {
        "username": "RobRun.exe",
        "allowed_mentions": {"parse": []},
        "embeds": [{
            "title": note["titre"][:250],
            "url": f"{PAGE}#maj-{note['gid']}",
            "description": texte(note["html"]) + f"\n\n**[Lire la mise à jour complète]({PAGE}#maj-{note['gid']})**"
                           + ("" if note["fr"] else "\n*Texte original en anglais, traduction à venir.*"),
            "color": 0xE0A526,
            "image": {"url": "https://robrun-exe.fr/img/patch-notes/banniere.jpg"},
            "footer": {"text": "Patch notes officielles de Rob Run · robrun-exe.fr"},
            "timestamp": __import__("datetime").datetime.fromtimestamp(note["date"], __import__("datetime").timezone.utc).isoformat(),
        }],
    }


def envoyer(url, note):
    corps = corps_note(note)
    req = urllib.request.Request(url, data=json.dumps(corps).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "User-Agent": "RobRunExeFanSite/1.0"})
    urllib.request.urlopen(req, timeout=20).read()


def main():
    notes = build.notes()
    deja = set(json.loads(POSTES.read_text(encoding="utf-8"))) if POSTES.exists() else set()
    if "--marquer" in sys.argv:
        POSTES.write_text(json.dumps(sorted({n["gid"] for n in notes}), indent=1), encoding="utf-8")
        print(len(notes), "notes marquées comme postées")
        return
    url = os.environ.get("DISCORD_PATCHNOTES_WEBHOOK")
    if not url:
        print("pas de webhook, rien à poster")
        return
    nouvelles = [n for n in reversed(notes) if n["gid"] not in deja]
    for n in nouvelles:
        envoyer(url, n)
        deja.add(n["gid"])
        POSTES.write_text(json.dumps(sorted(deja), indent=1), encoding="utf-8")
        print("posté :", n["titre"])
    if not nouvelles:
        print("rien de nouveau")


if __name__ == "__main__":
    main()
