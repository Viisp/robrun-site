"""Poste un « objet du jour » dans le salon #astuces du Discord (webhook en secret GitHub).

Usage : DISCORD_OBJET_WEBHOOK=... python outils/discord_objet.py [--essai]
--essai : affiche le message du jour sans rien envoyer.
Une seule fois par jour (data/discord-objet.json garde la date du dernier envoi).
L'ordre des objets est un mélange fixe : chaque objet passe une fois avant qu'on recommence.
"""
import datetime
import json
import os
import random
import sys
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).parent))
import wiki  # noqa: E402

wiki.RACINE = RACINE
SITE = "https://robrun-exe.fr"
ETAT = RACINE / "data/discord-objet.json"


# Seulement ce qui intéresse les joueurs : armes, armures, cargaison, défense et raids, structures (clôtures,
# garages…), meubles, sacs, véhicules. Pas de téléphones, bijoux, objets de collection, alcool, pièces de voiture
# ni petit matériel (réchauds, mousquetons…).
UTILES = {"Assault Rifle", "SMG", "Shotgun", "Pistol", "Grenade", "Armor", "Cargo Sheet", "Security & Raids",
          "Structure", "Furniture", "Bag", "Car", "Helicopter"}


def candidats():
    objets = json.loads((RACINE / "data/mf-objets.json").read_text(encoding="utf-8"))["items"]
    L = [o for o in objets if o.get("icon") and o.get("type") in UTILES]
    L.sort(key=lambda o: o["slug"])
    random.Random(2026).shuffle(L)
    return L


def lieux(o, n=3):
    c = wiki._carte()
    cats = {k for k, v in c["types"].items() if o["slug"] in v}
    compte = {}
    for p in c["points"]:
        if p["sub"] in cats or o["slug"] in p["found"]:
            nom = wiki._batiment(p["b"]) if p["b"] else "Dehors"
            compte[nom] = compte.get(nom, 0) + 1
    return sorted(compte.items(), key=lambda kv: -kv[1])[:n], sum(compte.values())


def message(o):
    fiche = f"{SITE}/wiki/{o['slug']}.html"
    r = o.get("rarity") or 1
    texte = wiki.html.unescape(wiki.re.sub("<[^>]+>", "", wiki.description(o)))
    champs = [{"name": "Revente au receleur", "value": wiki.prix(o["sell"]), "inline": True},
              {"name": "Prix d'achat", "value": wiki.prix(o["buy"]), "inline": True},
              {"name": "Rareté", "value": wiki.RARETES.get(r, "—") or "—", "inline": True}]
    top, total = lieux(o)
    if top:
        champs.append({"name": f"Où le trouver ({total} emplacements)",
                       "value": "\n".join(f"{n} · {k}" for n, k in top) + f"\n[Voir la carte]({fiche}#carte)", "inline": False})
    sh = o.get("shipment")
    if sh:
        champs.append({"name": "Livraison", "value": f"Recherche {wiki.prix(sh.get('price'))}, puis achat au marché noir, chez toi ou chez Lenny.", "inline": False})
    return {
        "username": "RobRun.exe",
        "allowed_mentions": {"parse": []},
        "embeds": [{
            "title": f"Objet du jour : {o['name']}",
            "url": fiche,
            "description": (texte[:400] + "\n\n" if texte else "") + f"**[Toute la fiche sur robrun-exe.fr]({fiche})**",
            "color": 0xE0A526,
            "thumbnail": {"url": f"{SITE}/img/objets/{o['icon']}.webp"},
            "fields": champs,
            "footer": {"text": "Objet du jour · robrun-exe.fr"},
        }],
    }


def main():
    jour = datetime.date.today()
    L = candidats()
    o = L[jour.toordinal() % len(L)]
    corps = message(o)
    if "--essai" in sys.argv:
        print(json.dumps(corps, ensure_ascii=False, indent=1))
        return
    deja = json.loads(ETAT.read_text(encoding="utf-8")) if ETAT.exists() else {}
    if deja.get("date") == jour.isoformat():
        print("objet du jour déjà posté :", deja.get("slug"))
        return
    url = os.environ.get("DISCORD_OBJET_WEBHOOK")
    if not url:
        print("pas de webhook, rien à poster")
        return
    req = urllib.request.Request(url, data=json.dumps(corps).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "User-Agent": "RobRunExeFanSite/1.0"})
    urllib.request.urlopen(req, timeout=20).read()
    ETAT.write_text(json.dumps({"date": jour.isoformat(), "slug": o["slug"]}, indent=1), encoding="utf-8")
    print("objet du jour posté :", o["name"])


if __name__ == "__main__":
    main()
