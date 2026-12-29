"""Index de la recherche du site : guides, objets, livraisons, fiches illustrées et pages."""
import html
import json
import re

import roulette
import wiki


def propre(t):
    return html.unescape(re.sub(r"<[^>]+>", "", t)).strip()


def generer(racine):
    E = []
    # pages
    for t, u, s in [("Planificateur de livraisons", "livraisons/", "Outil"), ("Comparer les armes", "wiki/armes.html", "Outil"),
                    ("Duel d'armes : laquelle gagne ?", "duel/", "Outil"), ("Viseurs : codes de crosshair et générateur", "viseurs/", "Outil"), ("Tous les objets", "wiki/", "Outil"), ("Patch notes en français", "patch-notes/", "Page"),
                    ("Le jeu en images", "jeu-en-images/", "Page"), ("Carte de Looty Bay", "carte/", "Page"), ("Calculateur de revente", "revente/", "Page"), ("Collections : caisses à 500 000 $", "collections/", "Outil"), ("Planificateur de braquage", "planificateur/", "Outil"), ("Débuter en 5 minutes", "debuter/", "Page"), ("Quand wipe mon serveur ?", "wipe/", "Outil"), ("Calculateur de peine de prison", "peine/", "Outil"), ("Calculateur de décodeurs", "decodeurs/", "Outil"), *([("Roulette : 100 000 $ fictifs", "roulette/", "Outil")] if roulette.ACTIVE else []), ("Live de Viisp", "live/", "Page")]:
        E.append({"k": "p", "t": t, "s": s, "u": u})
    for f in sorted((racine / "batiments").glob("*.html")):
        if f.name == "index.html":
            E.append({"k": "p", "t": "Bâtiments à braquer", "s": "Outil", "u": "batiments/"})
            continue
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", f.read_text(encoding="utf-8"), re.S)
        if not h1:  # page de redirection
            continue
        E.append({"k": "p", "t": propre(h1.group(1)), "s": "Bâtiment à braquer", "u": f"batiments/{f.name}"})
    # guides : chaque question
    for f in sorted((racine / "guides").glob("*.html")):
        s = f.read_text(encoding="utf-8")
        titre = propre(re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S).group(1))
        for m in re.finditer(r'id="([^"]+)"><h2>(.*?)</h2>', s, re.S):
            E.append({"k": "g", "t": propre(m.group(2)), "s": titre, "u": f"guides/{f.name}#{m.group(1)}"})
    # objets
    objets, _, livr = wiki.charger()
    for o in objets:
        E.append({"k": "o", "t": o["titre"], "s": wiki.CATEGORIES.get(o["category"], ""), "u": f"wiki/{o['slug']}.html",
                  "i": f"img/objets/{o['icon']}.webp", "r": o.get("rarity") or 1})
    # livraisons
    for n in livr["nodes"]:
        E.append({"k": "l", "t": n["name"], "s": f"Déblocage {wiki.prix(n['cost'])}".replace(" ", " "), "u": f"livraisons/#{n['id']}",
                  "i": f"img/objets/{livr['items'].get(n['item'], {}).get('icon', n['item'])}.webp", "r": n.get("rarity") or 1})
    # fiches illustrées
    for sec in json.loads((racine / "data/jeu-en-images.json").read_text(encoding="utf-8")):
        for c in sec["cartes"]:
            E.append({"k": "f", "t": c["titre"], "s": sec["section"], "u": f"jeu-en-images/#{c['slug']}", "x": c["texte"][:140],
                      "j": f"img/jeu/{c['slug']}-1.webp"})
    (racine / "assets/recherche.json").write_text(json.dumps(E, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return len(E)
