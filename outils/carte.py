"""Carte interactive de Looty Bay : données MetaForge (cache quotidien), tuiles hébergées chez nous, Leaflet."""
import html
import json

import wiki

QUARTIERS = {"Loraine Hills": "Loraine Hills", "Sunny Beach": "Sunny Beach", "Palmside": "Palmside", "Downtown": "Centre-ville"}
# un logo par type de lieu, dessiné au trait (24 × 24)
LOGOS = {
    "bank": '<path d="M3 9.5 12 4l9 5.5zM5 20h14M4 17h16M7 10v7M12 10v7M17 10v7"/>',
    "cafe": '<path d="M4 10h12v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5zM16 11.500h1.500a2.500 2.500 0 0 1 0 5H16M8 3.500c-1 1.200 1 2 0 3.500M12 3.500c-1 1.200 1 2 0 3.500"/>',
    "house": '<path d="M3 11.500 12 4l9 7.500M5.500 10v10h13V10M10 20v-6h4v6"/>',
    "drug_house": '<path d="M3 11.500 12 4l9 7.500M5.500 10v10h13V10M12 18v-5M12 15.500c-2.500 0-3-1.500-3-2.500 1.800 0 3 .8 3 2.500zM12 14c0-1.700 1.200-2.500 3-2.500 0 1.200-.6 2.500-3 2.500z"/>',
    "mansion": '<path d="M3 20V10l4-3 4 3M13 10l4-3 4 3v10M3 20h18M11 10l1-6 1 6M10 20v-4a2 2 0 0 1 4 0v4M7 12.500v2M17 12.500v2"/>',
    "electronics_store": '<path d="M3 5h13v9H3zM7 18h5M9.500 14v4M18 9h3v10h-5v-2"/>',
    "equipment_store": '<path d="M6 10a6 6 0 0 1 12 0v10H6zM9 4.500V3h6v1.500M9 20v-6h6v6M9 10h6M6 13H4v5h2M18 13h2v5h-2"/>',
    "gallery": '<path d="M4 7h16v13H4zM12 3 8 7M12 3l4 4M7 17l3.500-4 2.500 2.500 1.500-1.500 2.500 3"/><circle cx="15.500" cy="10.500" r="1"/>',
    "gas_station": '<path d="M4 20V5a1.500 1.500 0 0 1 1.500-1.500h6A1.500 1.500 0 0 1 13 5v15M3 20h11M6.500 6.500h4V10h-4zM13 12h1.500A1.500 1.500 0 0 1 16 13.500V16a1.500 1.500 0 0 0 3 0V8.500L16 5.500"/>',
    "gun_shop": '<path d="M3 7h18v4h-8.500l-1 3H8.500L7 19H3.500L5 11H3zM12.500 11c0 1.500-.5 3-1 3"/>',
    "hotel": '<path d="M6 20V4h12v16M4 20h16M10 20v-3.500h4V20M9.500 7.500h.01M14.500 7.500h.01M9.500 10.500h.01M14.500 10.500h.01M9.500 13.500h.01M14.500 13.500h.01"/>',
    "jewellery_store": '<path d="M7 5h10l4 5-9 10-9-10zM3 10h18M9.500 10 12 20l2.500-10L12 5z"/>',
    "mini_market": '<path d="M4 10h16l-1.500 10h-13zM8 10l3-6M16 10l-3-6M9.500 13.500v3M14.500 13.500v3"/>',
    "pharmacy": '<path d="M9.500 4h5v5.500H20v5h-5.500V20h-5v-5.500H4v-5h5.500z"/>',
    "police": '<path d="M12 3.500 19.500 6v6c0 4.500-3.200 7.300-7.500 8.500C7.700 19.300 4.500 16.500 4.500 12V6z"/><path d="m12 8.500 1.100 2.300 2.500.3-1.800 1.700.4 2.500-2.200-1.200-2.200 1.200.4-2.500-1.800-1.700 2.500-.3z"/>',
    "strip_club": '<path d="M4 5h16l-8 8.500zM12 13.500V20M8 20h8M7 8h10"/>',
}
SANS_NOM = {"Cottage": "Cottage", "Noble's Mansion": "Manoir du noble", "Elite Cottage": "Cottage d'élite"}


def _nom(n):
    return SANS_NOM.get(n, wiki._batiment(n or ""))


def donnees(racine):
    d = json.loads((racine / "data/mf-carte-brut.json").read_text(encoding="utf-8"))
    objets = {o["slug"]: o for o in json.loads((racine / "data/mf-objets.json").read_text(encoding="utf-8"))["items"]}
    O, oi = [], {}

    def obj(slug, nom_mf):
        if slug not in oi:
            o = objets.get(slug)
            oi[slug] = len(O)
            O.append([slug, o["name"] if o else nom_mf, o["icon"] if o else "", 1 if o else 0, (o or {}).get("rarity") or 1, (o or {}).get("sell") or 0])
        return oi[slug]

    import batiments
    lieu = {m["id"]: m for m in d["markers"] if m["category"] == "buildings"}

    def quartier(m):
        # une île par quartier : on coupe sur l'eau, pas à la distance de l'étiquette
        q = "Downtown" if m["lng"] > 150 else "Palmside" if m["lng"] > -150 else "Loraine Hills" if m["lat"] > 400 else "Sunny Beach"
        return QUARTIERS.get(q, q)

    bat_ids = list(d["buildings"].keys())
    B = []
    for bid in bat_ids:
        b = d["buildings"][bid]
        nom = _nom(b["name"])
        s = batiments.slug(nom)
        found = b.get("found") or []
        if not found:  # maisons : ce qu'on y trouve n'est décrit que dans le détail des emplacements
            found = list({r["item"]["slug"]: r["item"] for r in (b.get("haul") or {}).get("rows", []) if r.get("item")}.values())
        B.append({
            "n": nom, "s": s, "c": [round(lieu[bid]["lat"], 1), round(lieu[bid]["lng"], 1)], "q": quartier(lieu[bid]), "i": lieu[bid]["subcategory"],
            "p": sum(x["count"] for x in b.get("spots", [])), "d": batiments.duree(b.get("openSeconds")), "u": 1 if b.get("untimed") else 0,
            "cam": b.get("security", {}).get("cameras", 0), "al": b.get("security", {}).get("alarms", 0),
            "k": [[obj(g["slug"], g["name"]), batiments.role({**b, "s": s}, g)] for g in b.get("gear", [])],
            "f": [obj(i["slug"], i["name"]) for i in found][:16],
        })
    bi = {bid: i for i, bid in enumerate(bat_ids)}
    # où se trouve chaque objet : les lieux qui en ont, et le nombre d'emplacements ailleurs en ville
    U = {}

    def note(slug, nom, b):
        ici, dehors = U.setdefault(obj(slug, nom), [set(), 0])
        if b >= 0:
            ici.add(b)
        else:
            U[obj(slug, nom)][1] = dehors + 1

    for m in d["markers"]:
        rr = m.get("robrun") or {}
        b = bi.get(m["id"], bi.get(rr.get("home"), -1))
        if m["category"] == "buildings":
            for i in rr.get("found", []):
                note(i["slug"], i["name"], b)
        else:
            for i in d["lootTypes"].get(m["subcategory"], []):
                note(i["slug"], i["name"], b)
    U = {i: [sorted(x), n] for i, (x, n) in U.items()}
    place = {"Loraine Hills": (592, -310), "Downtown": (165, 330)}  # étiquettes déplacées pour ne pas passer sur les logos
    Q = [[QUARTIERS.get(l["text"], l["text"]), *place.get(l["text"], (l["lat"], l["lng"]))] for l in d["labels"]]
    return {"b": B, "o": O, "u": U, "q": Q, "i": LOGOS}


def logo(k):
    return f'<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true">{LOGOS.get(k, LOGOS["house"])}</svg>'


def page(TETE, nav, liens_pied, data):
    blocs = []
    for q, _, _ in data["q"]:
        lis = "".join(f'<li><a href="../batiments/{b["s"]}.html" data-bat="{b["s"]}">{logo(b["i"])}<span>{html.escape(b["n"])}</span></a></li>'
                      for b in sorted(data["b"], key=lambda b: b["n"]) if b["q"] == q)
        if lis:
            blocs.append(f'<section><h2>{html.escape(q)}</h2><ul>{lis}</ul></section>')
    corps = f'''{nav("../")}

<main id="top" class="cm">
  <div class="cm-map">
    <div id="carte" role="application" aria-label="Carte interactive de Looty Bay"></div>
    <aside class="cm-fiche" id="c-fiche" aria-label="Lieu choisi" hidden></aside>
  </div>
  <div class="cm-side">
    <h1>Carte de Looty Bay</h1>
    <p class="cm-intro">Clique sur un lieu pour voir ses loots, ses clés et sa sécurité.</p>
    <label class="search cm-search"><span class="sr-only">Chercher un lieu ou un objet</span>
      <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><circle cx="7" cy="7" r="4.500" fill="none" stroke="currentColor" stroke-width="1.500"/><path d="M10.500 10.500 14 14" stroke="currentColor" stroke-width="1.500" stroke-linecap="round"/></svg>
      <input id="c-objet" type="search" placeholder="Un lieu ou un objet" autocomplete="off"></label>
    <div id="c-info" class="cm-info" aria-live="polite" hidden></div>
    <ul id="c-res" class="cm-res" hidden></ul>
    <nav class="cm-lieux" id="c-lieux" aria-label="Les {len(data["b"])} lieux">{"".join(blocs)}</nav>
    <p class="cm-note">Données et fond de carte : {wiki.CREDIT}, {wiki.fraicheur("carte")}. Le butin est tiré au hasard : un emplacement peut être vide.</p>
  </div>
</main>

{wiki.pied(liens_pied)}
<script src="../assets/leaflet/leaflet.js"></script>
<script src="../assets/carte.js?v={wiki.version("carte.js")}"></script>'''
    t = wiki.tete(TETE, "Carte Rob Run interactive de Looty Bay", f"Carte interactive Rob Run de Looty Bay : les {len(data["b"])} lieux à braquer, leurs loots, les clés et outils à prévoir, les caméras et les alarmes.") + corps
    return t.replace("</head>", '<link rel="stylesheet" href="../assets/leaflet/leaflet.css">\n</head>', 1)


def generer(racine, TETE, nav, liens_pied, finaliser):
    data = donnees(racine)
    (racine / "assets/carte.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    d = racine / "carte"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(TETE, nav, liens_pied, data), "../"), encoding="utf-8")
    return len(data["b"])
