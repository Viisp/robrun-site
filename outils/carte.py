"""Carte interactive de Looty Bay : données MetaForge (cache quotidien), tuiles hébergées chez nous, Leaflet."""
import html
import json

import wiki

GROUPES = [
    ("butin", "Butin", "#E0A526", [
        ("weapons", "Armes"), ("jewellery", "Bijoux"), ("art", "Art"), ("electronics", "Électronique"),
        ("alcohol", "Alcool"), ("medicine", "Médicaments"), ("drugs", "Drogue"), ("gear", "Équipement"),
        ("car_parts", "Pièces auto"), ("cash_register", "Caisses enregistreuses"), ("safe", "Coffres-forts"),
        ("bank_vault", "Coffres de banque"), ("deposit_box", "Coffres de dépôt"), ("container", "Conteneurs"),
        ("trash", "Poubelles")]),
    ("securite", "Sécurité", "#D9604A", [
        ("camera", "Caméras"), ("alarm", "Alarmes"), ("door", "Portes verrouillées"), ("metal_detector", "Détecteurs de métaux")]),
    ("services", "Services", "#5B8FD0", [
        ("atm", "Distributeurs"), ("buyer", "Receleurs"), ("cargo_exchange", "Échange de cargaisons"), ("vehicle", "Bornes de parking")]),
    ("lieux", "Lieux", "#F2EDE4", [
        ("buildings", "Bâtiments"), ("conquest", "Conquêtes de clan"), ("event_cargo", "Cargaisons d'événement")]),
]
ACTIFS = {"buildings", "weapons", "jewellery", "safe", "bank_vault", "atm", "buyer"}
SANS_NOM = {"Cottage": "Cottage", "Noble's Mansion": "Manoir du noble", "Elite Cottage": "Cottage d'élite"}


def _nom(n):
    return SANS_NOM.get(n, wiki._batiment(n or ""))


def donnees(racine):
    d = json.loads((racine / "data/mf-carte-brut.json").read_text(encoding="utf-8"))
    objets = {o["slug"]: o for o in json.loads((racine / "data/mf-objets.json").read_text(encoding="utf-8"))["items"]}
    sous = {}
    for gi, (_, _, _, subs) in enumerate(GROUPES):
        for k, _ in subs:
            sous[k] = len(sous)
    O, oi = [], {}

    def obj(slug, nom_mf):
        if slug not in oi:
            o = objets.get(slug)
            oi[slug] = len(O)
            O.append([slug, o["name"] if o else nom_mf, o["icon"] if o else "", 1 if o else 0])
        return oi[slug]

    bat_ids = list(d["buildings"].keys())
    B = []
    for bid in bat_ids:
        b = d["buildings"][bid]
        B.append({
            "n": _nom(b["name"]), "t": b.get("total", 0), "s": __import__("batiments").slug(_nom(b["name"])),
            "cam": b.get("security", {}).get("cameras", 0), "al": b.get("security", {}).get("alarms", 0),
            "k": [obj(g["slug"], g["name"]) for g in b.get("gear", [])],
            "f": [obj(i["slug"], i["name"]) for i in b.get("found", [])][:16],
            "h": (b.get("haul") or {}).get("total") or 0,
        })
    bi = {bid: i for i, bid in enumerate(bat_ids)}
    P = []
    for m in d["markers"]:
        k = "buildings" if m["category"] == "buildings" else m["subcategory"]
        if k not in sous:
            continue
        rr = m.get("robrun") or {}
        b = bi.get(m["id"], bi.get(rr.get("home"), -1))
        nom = _nom(m["instanceName"]) if m["category"] == "buildings" else ""
        if k == "conquest":
            nom = _nom((rr.get("conquest") or {}).get("name") or m["instanceName"])
        f = [obj(i["slug"], i["name"]) for i in rr.get("found", [])] if m["category"] == "buildings" else []
        P.append([round(m["lat"], 1), round(m["lng"], 1), sous[k], b, nom, f])
    T = {sous[k]: [obj(s, s) for s in [i["slug"] for i in L]] for k, L in d["lootTypes"].items() if k in sous}
    G = [[g, lbl, col, [[sous[k], l, k in ACTIFS] for k, l in subs]] for g, lbl, col, subs in GROUPES]
    return {"g": G, "p": P, "b": B, "o": O, "t": T}


def page(TETE, nav, liens_pied, n):
    corps = f'''{nav("../")}

<main id="top" class="carte-page">
  <header class="guide-head carte-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Carte</p>
      <h1>Carte de Looty Bay</h1>
      <p class="t-lead">Les {n} points de la ville : butin, coffres, caméras, alarmes, distributeurs et receleurs. Cherche un objet pour voir où il apparaît.</p>
    </div>
  </header>
  <div class="wrap carte-wrap">
    <aside class="carte-side" aria-label="Filtres de la carte">
      <label class="carte-search"><span class="sr-only">Chercher un objet</span>
        <input id="c-objet" type="search" list="c-objets" placeholder="Chercher un objet" autocomplete="off"></label>
      <datalist id="c-objets"></datalist>
      <p id="c-info" class="t-small carte-info" hidden></p>
      <details class="carte-filtres" open><summary>Filtres</summary><div id="c-filtres"></div></details>
    </aside>
    <div class="carte-map"><div id="carte" role="application" aria-label="Carte interactive de Looty Bay"></div></div>
  </div>
  <div class="wrap"><p class="wiki-credit">Données et fond de carte : {wiki.CREDIT}, mis à jour chaque jour. Le butin est tiré au hasard : un emplacement peut être vide.</p></div>
</main>

{wiki.pied(liens_pied)}
<script src="../assets/leaflet/leaflet.js"></script>
<script src="../assets/carte.js"></script>'''
    t = wiki.tete(TETE, "Carte interactive de Looty Bay", "Carte interactive Rob Run de Looty Bay : où trouver chaque objet, coffres, caméras, alarmes, distributeurs et receleurs.") + corps
    return t.replace("</head>", '<link rel="stylesheet" href="../assets/leaflet/leaflet.css">\n</head>', 1)


def generer(racine, TETE, nav, liens_pied, finaliser):
    data = donnees(racine)
    (racine / "assets/carte.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    d = racine / "carte"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(TETE, nav, liens_pied, len(data["p"])), "../"), encoding="utf-8")
    return len(data["p"])
