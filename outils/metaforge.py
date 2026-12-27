"""Récupère objets, armes et livraisons de Rob Run depuis l'API publique de MetaForge.

Règles de MetaForge : lien visible vers metaforge.app partout où les données
apparaissent, cache de notre côté (ce script tourne une fois par jour, pas à
chaque visite), un User-Agent qui nomme le projet.
"""
import json
import time
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
UA = "RobRunExeFanSite/1.0 (https://robrun-exe.fr)"
API = "https://metaforge.app/api/rob-run"
STATIQUE = "https://static.metaforge.app/rob-run"
ICONES = RACINE / "img/objets"


def lire(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def ecrire_si_change(chemin, donnees):
    texte = json.dumps(donnees, ensure_ascii=False, indent=1)
    if chemin.exists() and chemin.read_text(encoding="utf-8") == texte:
        return False
    chemin.write_text(texte, encoding="utf-8")
    return True


def icone(nom, dossier="items"):
    cible = ICONES / f"{nom}.webp"
    if cible.exists() or not nom:
        return 0
    try:
        cible.write_bytes(lire(f"{STATIQUE}/{dossier}/{nom}.webp"))
        time.sleep(0.05)
        return 1
    except Exception as e:  # une icône manquante ne bloque pas le reste
        print("icône absente :", nom, e)
        return 0


# Corrections vues en jeu par Tom (14/12/2026). Cottage No. 3 : la chambre forte (billets) s'ouvre comme une porte,
# sans Foret ; les deux coffres se font au mini-foret.
# La carte d'accès en or (keycard-3, « pièce verrouillée d'un cottage de Loraine Hills ») est la clé du cottage.
CORRECTIONS = {"Cottage No. 3": {"sans_outils": {"drill"}, "sans_emplacements": set(),
                                 "cles": [{"id": "vip_key_3", "slug": "keycard-3", "name": "Keycard", "icon": "vip_key_3",
                                           "rarity": 5, "role": "key", "opens": {"door": 1}}]}}


# Le Foret (grand foret en or) ne sert qu'à la banque (Tom, 14/12/2026) : retiré partout ailleurs.
FORET_SEULEMENT = "Looty Bay Bank"


def corriger(d):
    for b in d.get("buildings", {}).values():
        if b.get("name") != FORET_SEULEMENT:
            b["gear"] = [g for g in b.get("gear", []) if g.get("slug") != "drill"]
        c = CORRECTIONS.get(b.get("name"))
        if not c:
            continue
        b["gear"] = [g for g in b.get("gear", []) if g.get("slug") not in c["sans_outils"]]
        b["spots"] = [x for x in b.get("spots", []) if x.get("type") not in c["sans_emplacements"]]
        for k in c.get("cles", []):
            if not any(g.get("slug") == k["slug"] for g in b["gear"]):
                b["gear"].insert(0, k)


def carte():
    """Points de la carte de Looty Bay (butin, bâtiments) et image de fond assemblée une fois."""
    d = json.loads(lire(f"{API}/map/looty-bay"))
    corriger(d)
    brut = ecrire_si_change(RACINE / "data/mf-carte-brut.json", d)
    points = []
    for m in d["markers"]:
        rr = m.get("robrun") or {}
        found = [i["slug"] for i in rr.get("found", [])]
        if m["category"] != "loot" and not found:
            continue
        points.append({"lat": m["lat"], "lng": m["lng"], "sub": m["subcategory"],
                       "b": rr.get("building") or (m["instanceName"] if m["category"] == "buildings" else ""), "found": found})
    types = {c: [i["slug"] for i in L] for c, L in d["lootTypes"].items()}
    chg = ecrire_si_change(RACINE / "data/mf-carte.json", {"points": points, "types": types, "zones": d["labels"]})
    fond = RACINE / "img/carte/looty-bay.webp"
    if not fond.exists():
        from io import BytesIO
        from PIL import Image
        fond.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGB", (2048, 2048))
        for x in range(4):
            for y in range(4):
                t = lire(f"{STATIQUE}/maptiles-game/looty-bay/tiles/2/{x}/{y}.webp")
                im.paste(Image.open(BytesIO(t)).convert("RGB"), (x * 512, y * 512))
                time.sleep(0.05)
        # recadrée sur les îles : x 80-1010, y 160-900 sur 1024 (CADRE dans wiki.py)
        im.resize((1024, 1024), Image.LANCZOS).crop((80, 160, 1010, 900)).save(fond, "WEBP", quality=82, method=6)
    return chg or brut


# Objets listés par MetaForge mais pas encore dans le jeu : retirés du site (Tom, 17/12/2026)
PAS_ENCORE = {"mansion"}

# Livraisons arrivées en jeu mais pas encore chez MetaForge (captures de Tom, 18/12/2026, mise à jour de Noël).
# Ajoutées seulement si MetaForge ne les a pas : dès qu'il les liste, ses données prennent le relais.
def _barbele(id_, nom, rarete, niveau, cout, req, deb, x, y, texte):
    return ({"id": id_, "item": id_, "name": nom, "rarity": rarete, "category": "custom_node_houses", "requires": req,
             "unlocks": deb, "cost": cout, "years": 0, "tier": niveau, "buy": 0, "isNew": True, "x": x, "y": y},
            {"id": id_, "slug": None, "name": nom, "icon": id_, "rarity": rarete},
            {"type": "Security & Raids", "size": "", "description": [{"t": "Se pose dans l'emplacement "}, {"t": "Système de sécurité", "hl": True},
                                                                   {"t": " de la clôture. " + texte}]})


SUPPLEMENT = [
    _barbele("barbed_wire_1", "Fil barbelé", 2, 1, 60000, [], ["barbed_wire_electric_1"], 60, -360,
             "Blesse et ralentit quiconque escalade la clôture ou le portail. Colonie de niveau 1 ou plus."),
    _barbele("barbed_wire_electric_1", "Fil barbelé électrifié", 4, 2, 180000, ["barbed_wire_1"], [], 60, -720,
             "Blesse plus fort et ralentit quiconque escalade la clôture ou le portail. Colonie de niveau 2 ou plus."),
]


def completer(livraisons):
    ids = {n["id"] for n in livraisons["nodes"]}
    for noeud, item, tip in SUPPLEMENT:
        if noeud["id"] not in ids:
            livraisons["nodes"].append(noeud)
            livraisons["items"][noeud["item"]] = item
            livraisons.setdefault("tips", {})[noeud["id"]] = tip
    return livraisons


def main():
    ICONES.mkdir(parents=True, exist_ok=True)
    objets = json.loads(lire(f"{API}/items?locale=fr"))
    objets["items"] = [o for o in objets["items"] if o["slug"] not in PAS_ENCORE]
    armes = json.loads(lire(f"{API}/weapons"))
    livraisons = completer(json.loads(lire(f"{API}/shipments?locale=fr")))
    changes = {
        "objets": ecrire_si_change(RACINE / "data/mf-objets.json", objets),
        "armes": ecrire_si_change(RACINE / "data/mf-armes.json", armes),
        "livraisons": ecrire_si_change(RACINE / "data/mf-livraisons.json", livraisons),
        "carte": carte(),
    }
    if any(changes.values()):  # date du dernier changement, par catégorie et pour le pied de page
        import datetime
        from seo import en_francais
        jour = datetime.date.today().isoformat()
        f = RACINE / "data/maj.json"
        dates = json.loads(f.read_text(encoding="utf-8")) | {c: jour for c, oui in changes.items() if oui}
        f.write_text(json.dumps(dates, indent=1) + "\n", encoding="utf-8")
        (RACINE / "data/maj.txt").write_text(en_francais(jour) + "\n", encoding="utf-8")
    noms = {o["icon"] for o in objets["items"]} | {i["icon"] for i in livraisons["items"].values()}
    neuves = sum(icone(n) for n in sorted(noms))
    print(f"{len(objets['items'])} objets, {len(armes['weapons'])} armes, {len(livraisons['nodes'])} livraisons ;"
          f" {sum(changes.values())} fichiers changés, {neuves} icônes ajoutées")


if __name__ == "__main__":
    main()
