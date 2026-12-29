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


THEMES = (  # premier mot trouvé dans le titre : son repère sur Discord (le site n'en met pas)
    ("contrat", "📜"), ("courrier", "📬"), ("polic", "👮"), ("prison", "👮"), ("horaire", "🕒"), ("serveur", "🖥️"), ("wipe", "⏳"),
    ("arme", "🔫"), ("viseur", "🎯"), ("véhicule", "🚗"), ("économie", "💰"), ("argent", "💰"), ("braquage", "💰"), ("colonie", "🏠"),
    ("parcelle", "🏠"), ("base", "🏠"), ("triche", "🛡️"), ("solo", "👤"), ("noël", "🎄"), ("objet", "📦"), ("bug", "🐛"), ("correct", "🐛"),
    ("technique", "🐛"), ("changement", "🛠️"))


def repere(titre):
    bas = titre.lower()
    return next((e for mot, e in THEMES if mot in bas), "🔹")


def texte(h, limite=3600):
    """Le HTML de la note en mise en forme Discord : titres par thème, gras, listes. Un embed accepte 4 096 caractères."""
    h = re.sub(r"<h[23]>(.*?)</h[23]>", lambda m: f"\n\n### {repere(m.group(1))} {m.group(1)}\n", h, flags=re.S)
    h = re.sub(r"</?strong>", "**", h)
    h = re.sub(r'<a [^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>', r"[\2](\1)", h, flags=re.S)
    h = re.sub(r"<ul>|</ul>|</p>", "\n", h)
    h = re.sub(r"<li>", "\n- ", h)
    t = html.unescape(re.sub(r"<[^>]+>", "", h))
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n{2,}(?=- )", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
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
