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


# Les stats qui disent ce que fait l'objet, dans l'ordre où on les montre (4 au plus).
CLES = {
    "arme": ["Damage", "Rate of fire", "Magazine", "Full damage range", "Reload"],
    "Armor": ["Armor segments", "Block rate"],
    "Bag": ["Pockets", "Slots", "Capacity"],
    "Car": ["Top speed", "Acceleration", "Inventory rows", "Cargo slots"],
    "Helicopter": ["Top speed", "Climb speed", "Ceiling (soft / hard)"],
    "Grenade": ["Fuse timer", "Max damage", "Damage", "Effect ticks"],
}
ARMES = {"Assault Rifle", "SMG", "Shotgun", "Pistol"}
CACHEES = {"Protected", "Segments", "Headshot", "Aiming", "Draw", "Mass", "Use", "After use", "Reuse delay", "Top speed (config)", "Descent speed"}


# « À quoi il sert », en une phrase simple par type (les types absents gardent seulement le texte du jeu).
SERT = {
    "Assault Rifle": "Tirer de loin et faire mal : l'arme des fusillades à distance.",
    "SMG": "Arroser de près : idéal en intérieur, pendant un braquage.",
    "Shotgun": "Faire très mal à bout portant, dans les couloirs et derrière les portes.",
    "Pistol": "L'arme de secours : petite, rapide à sortir.",
    "Armor": "Se porte sur toi pour encaisser des balles. Plus il a de segments, plus il tient.",
    "Bag": "Garder des objets à portée de main sur toi.",
    "Car": "Te déplacer vite et transporter ton butin dans le coffre.",
    "Helicopter": "Traverser la carte par les airs. Il faut une hélisurface dans ta base.",
}


def sert(o):
    if o["type"] == "Furniture":
        protege = dict(o.get("stats") or []).get("Protected") == "Yes"
        return "Ranger ton butin dans ta base." + (" Fermé : il faut une clé ou le pirater pour l'ouvrir." if protege else "")
    return SERT.get(o["type"])


def utilite(o):
    """Ce que fait l'objet, en lignes « Stat : valeur » (stats du jeu, traduites)."""
    stats = [(a, b) for a, b in o.get("stats") or [] if b not in ("", "0", None)]
    cles = CLES.get("arme" if o["type"] in ARMES else o["type"])
    if cles:
        par = dict(stats)
        choix = [(a, par[a]) for a in cles if a in par]
    else:
        choix = [(a, b) for a, b in stats if a not in CACHEES]
    return [f"{wiki.STATS.get(a, a)} : {wiki.valeur(b)}" for a, b in choix[:4]]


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
    champs = [{"name": "Type", "value": wiki.TYPES.get(o["type"], o["type"] or "—"), "inline": True},
              {"name": "Rareté", "value": wiki.RARETES.get(r, "—") or "—", "inline": True}]
    s, u = sert(o), utilite(o)
    if s or u:
        champs.append({"name": "À quoi il sert", "value": "\n".join(([s] if s else []) + u), "inline": False})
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
