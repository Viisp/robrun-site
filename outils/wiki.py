"""Wiki des objets, tableau des armes et planificateur de livraisons, à partir des données MetaForge."""
import hashlib
import html
import json
import re
from pathlib import Path

RACINE = None  # fixé par build.py
_ASSETS = Path(__file__).resolve().parent.parent / "assets"


def version(nom):
    """Empreinte du fichier : le navigateur recharge le CSS/JS dès qu'il change."""
    return hashlib.md5((_ASSETS / nom).read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:8]

CREDIT = '<a class="link" href="https://metaforge.app/rob-run">MetaForge</a>'


def fraicheur(categorie):
    """« vérifiées chaque jour, dernier changement le 22 décembre 2026 » (dates écrites par metaforge.py)."""
    from seo import en_francais
    dates = json.loads((Path(__file__).resolve().parent.parent / "data/maj.json").read_text(encoding="utf-8"))
    return f"vérifiées chaque jour, dernier changement le {en_francais(dates[categorie])}"

CATEGORIES = {
    "weapons": "Armes", "ammo-grenades": "Munitions et grenades", "armor-bags": "Gilets et sacs",
    "medicine": "Soins", "keys-tools": "Clés et outils", "drugs": "Drogue", "valuables": "Objets de valeur",
    "vehicles": "Véhicules", "car-upgrades": "Pièces auto", "base": "Base",
}
ORDRE = ["weapons", "ammo-grenades", "armor-bags", "medicine", "keys-tools", "drugs", "vehicles", "car-upgrades", "base", "valuables"]
TYPES = {
    "Alcohol & Tobacco": "Alcool et tabac", "Ammo": "Munitions", "Armor": "Gilet pare-balles",
    "Assault Rifle": "Fusil d'assaut", "Bag": "Sac", "Car": "Voiture", "Car Parts": "Pièce auto",
    "Car Upgrade": "Amélioration de voiture", "Cargo Sheet": "Bon de livraison", "Cash": "Liquide",
    "Casino Chip": "Jeton de casino", "Collectible": "Objet de collection", "Drugs": "Drogue",
    "Electronics": "Électronique", "Evidence": "Preuve", "Furniture": "Meuble", "Gear": "Matériel",
    "Goods": "Marchandise", "Grenade": "Grenade", "Helicopter": "Hélicoptère", "Jewellery": "Bijou",
    "Key": "Clé", "Medical Goods": "Matériel médical", "Medicine": "Soin", "Pistol": "Pistolet",
    "SMG": "Pistolet-mitrailleur", "Submachine Gun": "Pistolet-mitrailleur", "Security & Raids": "Sécurité et raids", "Shotgun": "Fusil à pompe",
    "Structure": "Construction", "Tool": "Outil", "Workbench Upgrade": "Amélioration d'établi",
    "Sniper Rifle": "Fusil de précision", "Machine Gun": "Mitrailleuse", "Rifle": "Fusil",
}
RARETES = {1: "Commun", 2: "Peu commun", 3: "Rare", 4: "Épique", 5: "Légendaire", 6: "Exotique"}
STATS = {
    "Acceleration": "Accélération", "Affects": "Améliore", "After use": "Après usage", "Aiming": "Visée",
    "Armor segments": "Segments de gilet", "Base slots": "Emplacements de base", "Block rate": "Blocage",
    "Capacity": "Capacité", "Cargo slots": "Emplacements de cargaison", "Cargo upgrade slots": "Améliorations de cargaison",
    "Ceiling (soft / hard)": "Plafond (souple / max)", "Climb speed": "Vitesse de montée",
    "Collecting the result": "Récupération", "Cycle length": "Durée d'un cycle", "Cycles": "Cycles",
    "Damage": "Dégâts", "Decoders to cancel it": "Décodeurs pour l'annuler", "Defense points": "Points de défense",
    "Descent speed": "Vitesse de descente", "Dirty cash limit": "Limite d'argent sale", "Draw": "Dégainer",
    "Effect period": "Intervalle de l'effet", "Effect ticks": "Nombre d'effets", "Extra cargo slots": "Cargaison en plus",
    "Extra space slots": "Place en plus", "Extra trunk rows": "Rangées de coffre en plus", "Full damage range": "Portée pleine",
    "Fuse timer": "Retardateur", "Hacking time": "Temps de piratage", "Hacking without a key": "Piratage sans clé",
    "Handling": "Maniabilité", "Headshot": "Tir à la tête", "Healing amount": "Soin", "Interrupted by jumping": "Coupé par un saut",
    "Inventory rows": "Rangées d'inventaire", "Laundering speedup slots": "Accélérateurs de blanchiment", "Magazine": "Chargeur",
    "Mass": "Masse", "Max damage": "Dégâts max", "Pockets": "Poches", "Points needed to fill": "Points pour remplir",
    "Protected": "Protégé", "Rate of fire": "Cadence", "Reload": "Rechargement", "Reuse delay": "Délai de réutilisation",
    "Row upgrade slots": "Améliorations de rangée", "Segments": "Segments", "Slots": "Emplacements", "Speedup": "Accélération",
    "Speedup slots": "Accélérateurs", "Tick period": "Intervalle", "Top speed": "Vitesse max", "Top speed (config)": "Vitesse max (réglée)",
    "Usable on the move": "Utilisable en marchant", "Use": "Utilisation",
}
VALEURS = {"Yes": "Oui", "No": "Non", "Acceleration": "Accélération", "Top speed": "Vitesse max", "Handling": "Maniabilité"}
LIEUX = [
    ("all players in the location", "tous les joueurs du lieu"), ("their entire clan", "tout leur clan"),
    ("free of charge", "gratuite"), ("will not drop", "reste à la mort"), ("health recovery", "soins"),
    ("Contraband Workbench", "Établi de contrebande"), ("Laundering Desk", "Bureau de blanchiment"),
    ("Security System", "Système de sécurité"), ("Convenience Store", "Supérette"), ("Equipment Store", "Magasin d'équipement"),
    ("Electronics Store", "Magasin d'électronique"), ("Gun Shop", "Armurerie"), ("Gas Station", "Station-service"),
    ("Police Station", "Commissariat"), ("Grand Hotel", "Grand Hôtel"), ("Seasons Hotel", "Hôtel Seasons"),
    ("Reef Hotel", "Hôtel Reef"), ("Hotels", "Hôtels"), ("Pharmacy", "Pharmacie"), ("Mansion", "Manoir"),
    ("Gallery", "Galerie d'art"), ("Strip Club", "Strip-club"), ("Lenny's Motel", "Motel de Lenny"), ("Bank", "Banque"),
    ("land plot", "parcelle"), ("settlement", "colonie"), ("district", "quartier"), ("Filling", "en charge"),
    ("Full", "pleine"), ("Level", "Niveau"), ("level", "niveau"), ("bartered", "troc"), ("owner", "propriétaire"),
    ("left", "gauche"), ("right", "droite"),
]
TEXTES = {  # descriptions restées en anglais chez MetaForge
    "action-camera-1": "Se remplit en commettant certains crimes. Pleine, elle se revend à bon prix.",
    "action-camera-2": "Se remplit en commettant certains crimes. Pleine, elle se troque ou se revend à bon prix.",
    "action-camera-3": "Se remplit en commettant certains crimes. Pleine, elle se revend à bon prix.",
}
LIVRAISONS_CAT = {"Furnishings": "Ameublement"}
ROMAIN = {1: "I", 2: "II", 3: "III"}


def nombre(n):
    return f"{n:,}".replace(",", "\u00a0")


def prix(n):
    return f"{nombre(n)}\u00a0$" if n else "—"


def valeur(v):
    v = VALEURS.get(v, v)
    v = v.replace("rounds/min", "coups/min").replace(" rounds", " balles").replace(" cells", " cases")
    v = v.replace("Legendary", "légendaires").replace("Epic", "épiques").replace("Uncommon", "peu communs")
    while re.search(r"\d,\d{3}", v):
        v = re.sub(r"(\d),(\d{3})", "\\1\u00a0\\2", v)
    return re.sub(r"(\d)\.(\d)", r"\1,\2", v)


def lieu(note):
    for a, b in LIEUX:
        note = note.replace(a, b)
    return note[:1].upper() + note[1:]


def description(o):
    if o["slug"] in TEXTES:
        return html.escape(TEXTES[o["slug"]])
    return "".join(f'<strong>{html.escape(x["t"])}</strong>' if x.get("hl") else html.escape(x["t"]) for x in o["description"])


# Variantes d'un même objet : on précise laquelle (rareté, complète ou en cours, lieu) pour que chaque fiche ait un nom unique.
VARIANTES = {
    "painting-picture-fake-1": "fausse", "police-radio-police-radio-1": "portative",
    "police-radio-car-police-radio-1": "de voiture",
    "tool-box-cargo_exchange_workbench_additional_slot_upgrade": "1 emplacement",
    "tool-box-cargo_exchange_workbench_additional_double_slot_upgrade": "2 emplacements",
    "alarm-system-personal-alarm-1": "personnel", "alarm-system-location-alarm-1": "de lieu",
    "alarm-system-clan-alarm-1": "de clan",
}
COMPLET = {"Outil de piratage USB": ("plein", "à remplir"), "Clés de coffres bancaires": ("pleines", "à remplir")}


def nommer(objets):
    """Ajoute à chaque objet « variante » (texte ou "") et « titre » (nom unique)."""
    groupes = {}
    for o in objets:
        groupes.setdefault(o["name"], []).append(o)
    for nom, g in groupes.items():
        for o in g:
            o["variante"] = ""
        if len(g) < 2:
            continue
        plein = any(o["slug"].endswith("-full") for o in g)
        lieux = not plein and all(o["note"] and o["note"] != "will not drop" for o in g)
        rar = len({o["rarity"] for o in g}) > 1 and not lieux
        plein = any(o["slug"].endswith("-full") for o in g)
        for o in g:
            if o["slug"] in VARIANTES:
                o["variante"] = VARIANTES[o["slug"]]
                continue
            if o["slug"].startswith("poker-chips-"):
                o["variante"] = o["slug"].rsplit("-", 1)[1]
                continue
            parts = []
            if rar:
                parts.append(RARETES.get(o["rarity"], ""))
            if plein:
                oui, non = COMPLET.get(nom, ("pleine", "à remplir"))
                parts.append(oui if o["slug"].endswith("-full") else non)
            if lieux:
                parts.append(lieu(o["note"]).replace(" · ", ", "))
            o["variante"] = " · ".join(parts)
        vus = {}
        for o in g:
            vus.setdefault(o["variante"], []).append(o)
        for v, d in vus.items():
            if len(d) > 1:
                for i, o in enumerate(d, 1):
                    o["variante"] = f"{v} · n°{i}" if v else f"n°{i}"
    for o in objets:
        o["titre"] = f'{o["name"]} ({o["variante"].replace(" · ", ", ")})' if o["variante"] else o["name"]
    return objets


def charger():
    objets = nommer(json.loads((RACINE / "data/mf-objets.json").read_text(encoding="utf-8"))["items"])
    armes = json.loads((RACINE / "data/mf-armes.json").read_text(encoding="utf-8"))
    livr = json.loads((RACINE / "data/mf-livraisons.json").read_text(encoding="utf-8"))
    return objets, armes, livr


def tuile(o, p="../", grand=False):
    r = o.get("rarity") or 1
    # la grande image d'une fiche est décrite ; les vignettes sont déjà suivies de leur nom
    alt, charge = (html.escape(f'{o["titre"]}, objet de Rob Run'), 'fetchpriority="high"') if grand else ("", 'loading="lazy"')
    return (f'<span class="tile tile--r{r}{" tile--lg" if grand else ""}"><img src="{p}img/objets/{o["icon"]}.webp" '
            f'width="{256 if grand else 96}" height="{256 if grand else 96}" alt="{alt}" {charge} decoding="async"></span>')


def resumer(texte, limite=155):
    """Description pour Google : texte simple, coupé entre deux mots."""
    t = " ".join(html.unescape(re.sub(r"<[^>]+>", "", texte)).split())
    if len(t) <= limite:
        return t if t[-1:] in ".!?…" else t + "."
    return t[:limite].rsplit(" ", 1)[0].rstrip(" ,;:.(-") + "…"


def tete(TETE, titre, desc, img="s-carte"):
    t = TETE.replace("{titre} : guide Rob Run en français", "{titre}").format(titre=html.escape(titre), desc=html.escape(resumer(desc)), img=img)
    if len(titre) + len(" | RobRun.exe") > 65:  # Google coupe : le nom du site, qu'il affiche déjà au-dessus, saute en premier
        court = titre if len(titre) <= 65 else titre.replace(" : objet Rob Run", ", Rob Run").replace(" quartier, gratuite", ", gratuite")
        t = re.sub(r"<title>.*?</title>", lambda _: f"<title>{html.escape(court)}</title>", t, count=1)
    if "assets/wiki.css" in t:
        return t
    return t.replace('<link rel="stylesheet" href="../assets/site.css">',
                     '<link rel="stylesheet" href="../assets/site.css">\n<link rel="stylesheet" href="../assets/wiki.css?v=' + version("wiki.css") + '">')


def pied(liens_pied, scripts=""):
    return f'''<footer class="footer footer--dark" id="contact">
  <div class="wrap">
{liens_pied("../")}
  </div>
</footer>
<script type="module" src="../assets/system.js"></script>
<script src="../assets/joueurs.js" defer></script>
<script type="module" src="../assets/motion/motion.js"></script>
{scripts}</body>
</html>
'''


def credit():
    return f'<p class="wiki-credit">Données et icônes : {CREDIT}</p>'


# ---------- liste des objets ----------

def page_liste(objets, TETE, nav, liens_pied):
    par_cat = {c: [o for o in objets if o["category"] == c] for c in ORDRE}
    puces = "".join(
        f'<button class="chip" type="button" data-cat="{c}" aria-pressed="false">{CATEGORIES[c]}<span>{len(par_cat[c])}</span></button>'
        for c in ORDRE)
    cartes = []
    for c in ORDRE:
        for o in sorted(par_cat[c], key=lambda o: (o["type"] or "", -(o["rarity"] or 0), o["name"])):
            cherche = " ".join([o["name"], TYPES.get(o["type"], o["type"] or ""), o["note"] and lieu(o["note"]) or ""]).lower()
            cartes.append(
                f'<li data-cat="{c}" data-q="{html.escape(cherche)}"><a class="item" href="{o["slug"]}.html">{tuile(o)}'
                f'<span class="item__name">{html.escape(o["name"])}</span>'
                f'<span class="item__meta">{html.escape(TYPES.get(o["type"], o["type"] or ""))}'
                f'{" · " + html.escape(lieu(o["note"])) if o["note"] and o["type"] == "Key" else ""}</span>'
                f'<span class="item__price">{prix(o["sell"])}</span></a></li>')
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Objets</p>
      <h1>Wiki Rob Run : tous les objets</h1>
      <p class="t-lead">{len(objets)} objets avec leur prix au receleur, leurs stats et la livraison qui les débloque.</p>
      <p class="meta"><a class="link" href="armes.html">Comparer les armes</a> · <a class="link" href="../livraisons/">Planificateur de livraisons</a> · Données : {CREDIT}, {fraicheur("objets")}</p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap">
      <div class="wiki-tools">
        <label class="search"><span class="sr-only">Chercher un objet</span>
          <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><circle cx="7" cy="7" r="5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M11 11l3.5 3.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
          <input type="search" id="wiki-q" placeholder="Chercher un objet" autocomplete="off"></label>
        <div class="chips" role="group" aria-label="Catégories"><button class="chip" type="button" data-cat="" aria-pressed="true">Tout<span>{len(objets)}</span></button>{puces}</div>
      </div>
      <p class="wiki-count t-small muted" id="wiki-count" aria-live="polite">{len(objets)} objets</p>
      <ul class="items" id="wiki-items">
{chr(10).join(cartes)}
      </ul>
      <p class="wiki-empty" id="wiki-empty" hidden>Aucun objet ne correspond.</p>
      {credit()}
    </div>
  </div>
</main>

{pied(liens_pied, '<script src="../assets/wiki.js?v=' + version("wiki.js") + '" defer></script>' + chr(10))}'''
    return tete(TETE, "Wiki Rob Run en français : objets, prix et stats", f"Le wiki Rob Run en français : les {len(objets)} objets avec leur prix au receleur, leurs stats, leur rareté et la livraison qui les débloque.") + corps


# ---------- fiche d'un objet ----------

# ---------- emplacements sur la carte (données MetaForge) ----------

CADRE = (80, 160, 1010, 900)  # recadrage de l'image de 1024 px
SOUS = {"weapons": "caisses d'armes", "medicine": "armoires à pharmacie", "electronics": "électronique",
        "jewellery": "bijoux", "alcohol": "alcool", "art": "œuvres d'art", "cash_register": "caisses enregistreuses",
        "drugs": "drogue", "gear": "équipement", "car_parts": "pièces auto", "bank_vault": "coffres de banque",
        "safe": "coffres-forts", "deposit_box": "coffres de dépôt", "container": "conteneurs", "trash": "poubelles"}
BAT = [("Looty Bay Bank", "Banque de Looty Bay"), ("Art Gallery", "Galerie d'art"), ("Police Station", "Commissariat"),
       ("Gas Station", "Station-service"), ("Convenience Store", "Supérette"), ("Electronics Store", "Magasin d'électronique"),
       ("Equipment Store", "Magasin d'équipement"), ("Gun Shop", "Armurerie"), ("Jewelry Store", "Bijouterie"),
       ("Pharmacy", "Pharmacie"), ("Luxury Cottage", "Cottage de luxe"), ("Cottage No.", "Cottage n°"),
       ("Aristocrat's Mansion", "Manoir de l'aristocrate"), ("Strip Club", "Club de strip-tease"),
       (": East", " est"), (": West", " ouest"), ("Downtown", "centre-ville"), (" · Center", " centre"),
       (" · North", " nord"), ("Café", "café")]
ZONES = {"Downtown": "Centre-ville", "Sunny Beach": "Sunny Beach", "Palmside": "Palmside", "Loraine Hills": "Loraine Hills"}
_CARTE = None


def _carte():
    global _CARTE
    if _CARTE is None:
        f = RACINE / "data/mf-carte.json"
        _CARTE = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"points": [], "types": {}, "zones": []}
    return _CARTE


def _xy(p):
    x = (0.3657142857 * p["lng"] + 272.4571428) * 2
    y = (-0.3657142857 * p["lat"] + 340.1142857) * 2
    l, t, r, b = CADRE
    return round(100 * (x - l) / (r - l), 2), round(100 * (y - t) / (b - t), 2)


def _batiment(b):
    for a, c in BAT:
        b = b.replace(a, c)
    return b


def _zone(p, zones):
    z = min(zones, key=lambda z: (z["lat"] - p["lat"]) ** 2 + (z["lng"] - p["lng"]) ** 2)
    return ZONES.get(z["text"], z["text"])


def bloc_carte(o, prefixe="../"):
    c = _carte()
    cats = {k for k, v in c["types"].items() if o["slug"] in v}
    pts = [p for p in c["points"] if p["sub"] in cats or o["slug"] in p["found"]]
    if not pts:
        return ""
    lieux = {}
    for p in pts:
        nom = _batiment(p["b"]) if p["b"] else f"Dehors, {_zone(p, c['zones'])}" if c["zones"] else "Dehors"
        lieux[nom] = lieux.get(nom, 0) + 1
    tri = sorted(lieux.items(), key=lambda kv: -kv[1])
    lis = "".join(f"<li><span>{html.escape(n)}</span><span class=\"t-mono\">{k}</span></li>" for n, k in tri[:10])
    if len(tri) > 10:
        lis += f"<li><span>{len(tri) - 10} autres endroits</span><span></span></li>"
    sources = ", ".join(SOUS.get(k, k) for k in sorted(cats))
    texte = f"Il apparaît dans les {sources} : {len(pts)} emplacements à Looty Bay." if cats else f"On le trouve à {len(pts)} endroit{'s' if len(pts) > 1 else ''} de Looty Bay."
    return f'''<section class="obj-sec"><h2>Où le trouver</h2>
          <p>{texte} Les emplacements peuvent être vides : le butin est tiré au hasard.</p>
          <div class="ocarte"><div class="ocarte__map"><div id="carte" data-objet="{o["slug"]}" role="application" aria-label="Carte de Looty Bay avec les emplacements de {html.escape(o["name"])}"></div></div>
          <ul class="ocarte__list">{lis}</ul></div>
          <p class="t-small"><a class="link" href="{prefixe}carte/?objet={o["slug"]}">Ouvrir la carte en grand</a></p></section>
          <link rel="stylesheet" href="{prefixe}assets/leaflet/leaflet.css"><script src="{prefixe}assets/leaflet/leaflet.js" defer></script><script src="{prefixe}assets/carte.js?v={version("carte.js")}" defer></script>'''


def page_objet(o, objets, noeuds, par_id, TETE, nav, liens_pied):
    par_slug = {x["slug"]: x for x in objets}
    type_fr = TYPES.get(o["type"], o["type"] or "Objet")
    r = o.get("rarity") or 1
    faits = [("Revente au receleur", prix(o["sell"])), ("Prix d'achat", prix(o["buy"]))]
    if o["size"]:
        faits.append(("Place dans le sac", o["size"].replace(" × ", "\u00a0×\u00a0")))
    if o["stack"]:
        faits.append(("Pile max", str(o["stack"])))
    if o["note"]:
        faits.append(("Lieu" if o["category"] == "keys-tools" else "Note", lieu(o["note"])))
    dl = "".join(f"<div><dt>{a}</dt><dd>{html.escape(b)}</dd></div>" for a, b in faits)
    stats = "".join(f"<tr><th scope=\"row\">{STATS.get(a, a)}</th><td>{html.escape(valeur(b))}</td></tr>" for a, b in o["stats"])
    bloc_stats = f'<section class="obj-sec"><h2>Stats</h2><table class="stats">{stats}</table></section>' if stats else ""
    n = noeuds.get(o["icon"])
    bloc_livr = ""
    if n:
        def lien(i):
            x = par_id.get(i)
            return f'<a class="link" href="{x["slug"]}.html">{html.escape(x["name"])}</a>' if x else html.escape(i)
        conds = [("Recherche", prix(n["cost"])), ("Colonie", f"niveau {ROMAIN[n['tier']]} ou plus" if n["tier"] else "aucune")]
        if n["years"]:
            conds.append(("Peine requise", f"{n['years']} ans"))
        req = ", ".join(lien(i) for i in n["requires"]) or "aucune"
        deb = ", ".join(lien(i) for i in n["unlocks"])
        bloc_livr = f'''<section class="obj-sec"><h2>Livraison</h2>
          <p>Se débloque dans l'arbre des livraisons, puis s'achète {prix(n["buy"])} pièce au marché noir, chez toi ou chez Lenny.</p>
          <dl class="facts">{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in conds)}<div><dt>Débloquer avant</dt><dd>{req}</dd></div>{f"<div><dt>Débloque ensuite</dt><dd>{deb}</dd></div>" if deb else ""}</dl>
          <p><a class="link" href="../livraisons/#{n["id"]}">Voir dans le planificateur</a></p></section>'''
    proches = [x for x in objets if x["type"] == o["type"] and x["slug"] != o["slug"]][:8]
    bloc_proches = ""
    if proches:
        lis = "".join(f'<li><a class="item item--sm" href="{x["slug"]}.html">{tuile(x)}<span class="item__name">{html.escape(x["name"])}</span><span class="item__price">{prix(x["sell"])}</span></a></li>' for x in proches)
        bloc_proches = f'<section class="obj-sec obj-more"><h2>Autres objets : {html.escape(type_fr.lower())}</h2><ul class="items items--sm">{lis}</ul></section>'
    sous = " · ".join(x for x in o["variante"].split(" · ") if x != RARETES.get(r))
    bloc_jauge = ""
    autre = par_slug.get(o["slug"][:-5] if o["slug"].endswith("-full") else o["slug"] + "-full")
    if autre:
        if o["slug"].endswith("-full"):
            bloc_jauge = f'<p class="t-small obj__calc">S’obtient en remplissant la jauge de la <a class="link" href="{autre["slug"]}.html">version à remplir</a> (actions criminelles à ta notoriété). Elle se revend {prix(o["sell"])}, contre {prix(autre["sell"])} vide.</p>'
        else:
            bloc_jauge = f'<p class="t-small obj__calc">Remplis sa jauge en commettant des actions criminelles à ta notoriété : l’objet devient la <a class="link" href="{autre["slug"]}.html">version pleine</a>, qui se revend {prix(autre["sell"])}.</p>'
    cat = CATEGORIES[o["category"]]
    corps = f'''{nav("../")}

<main id="top">
  <div class="guide-head obj-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / <a href="index.html">Objets</a> / {cat}</p>
      <div class="obj">
        {tuile(o, grand=True)}
        <div class="obj__main">
          <p class="obj__kind"><span class="rar rar--{r}">{RARETES.get(r, "")}</span> · {html.escape(type_fr)}</p>
          <h1>{html.escape(o["name"])}{f' <span class="obj__var">{html.escape(sous)}</span>' if sous else ""}</h1>
          <p class="t-lead obj__desc">{description(o)}</p>
          <dl class="facts">{dl}</dl>
          {bloc_jauge}
          {f'<p class="t-small obj__calc"><a class="link" href="../duel/?a={o["slug"]}">Comparer en duel avec une autre arme</a></p>' if o["type"] in ("Assault Rifle", "Submachine Gun", "Shotgun", "Pistol") else ""}
          {f'<p class="t-small obj__calc"><a class="link" href="../revente/?objet={o["slug"]}">Calculer la revente avec ta notoriété</a></p>' if o["sell"] else ""}
        </div>
      </div>
    </div>
  </div>
  <div class="guide-body">
    <div class="wrap obj-body">
      {bloc_stats}
      {bloc_carte(o)}
      {bloc_livr}
      {bloc_proches}
      {credit()}
    </div>
  </div>
</main>

{pied(liens_pied)}'''
    desc = f"{o['titre']} dans Rob Run : {type_fr.lower()}, revente {prix(o['sell'])}. " + re.sub("<[^>]+>", "", description(o))
    return tete(TETE, f"{o['titre']} : objet Rob Run", desc, img=f"partage/{o['slug']}") + corps


# ---------- tableau des armes ----------

def page_armes(objets, armes, TETE, nav, liens_pied):
    par_slug = {o["slug"]: o for o in objets}
    W = armes["weapons"]
    def stats(a):
        o = par_slug.get(a["slug"], {})
        return {"deg": a["damage"] * (a.get("pellets") or 1), "cad": round(60000 / a["cooldownMs"]) if a["cooldownMs"] else 0,
                "char": a["magazine"], "port": a["fullRange"], "rech": a["reloadMs"] / 1000, "achat": o.get("buy") or 0, "rev": o.get("sell") or 0}
    S = {a["id"]: stats(a) for a in W}
    mx = {k: max(s[k] for s in S.values()) for k in ("deg", "cad", "char", "port", "rech")}
    familles = {}
    for a in W:
        familles.setdefault(a["family"], []).append(a)
    ORD_T = ["Assault Rifle", "Submachine Gun", "Shotgun", "Pistol"]
    types_fr = {t: TYPES.get(t, t) for t in ORD_T}
    def barre(lbl, v, k, txt, aide=""):
        pc = max(4, round(100 * v / mx[k])) if mx[k] else 0
        return f'<div class="bar"><span class="bar__l">{lbl}{aide}</span><span class="bar__t"><i style="width:{pc}%"></i></span><span class="bar__v">{txt}</span></div>'
    cartes = []
    for fam, vs in sorted(familles.items(), key=lambda kv: (ORD_T.index(kv[1][0]["type"]) if kv[1][0]["type"] in ORD_T else 9, S[kv[1][0]["id"]]["achat"])):
        vs = sorted(vs, key=lambda a: a["name"])
        t = vs[0]["type"]
        nom = re.sub(r"\s*Mk\s*\d+$", "", vs[0]["name"])
        onglets = "".join(f'<button type="button" role="tab" aria-selected="{str(i == 0).lower()}" data-v="{i}">{html.escape(a["name"][len(nom):].strip() or a["name"])}</button>' for i, a in enumerate(vs)) if len(vs) > 1 else ""
        panneaux = []
        for i, a in enumerate(vs):
            s = S[a["id"]]
            pel = (a.get("pellets") or 1)
            deg_txt = f'{s["deg"]}' + (f' <small>{pel}×{a["damage"]}</small>' if pel > 1 else "")
            panneaux.append(f'''<div class="wcard__p" data-p="{i}"{"" if i == 0 else " hidden"}>
            {barre("Dégâts", s["deg"], "deg", deg_txt)}
            {barre("Cadence", s["cad"], "cad", nombre(s["cad"]))}
            {barre("Chargeur", s["char"], "char", str(s["char"]))}
            {barre("Portée", s["port"], "port", f'{s["port"]} m')}
            {barre("Rechargement", s["rech"], "rech", valeur(f'{s["rech"]:g} s'))}
            <p class="wcard__prix"><span>Achat <b>{prix(s["achat"])}</b></span><span>Revente <b>{prix(s["rev"])}</b></span><a class="link" href="{a["slug"]}.html">Fiche</a></p>
          </div>''')
        s0 = S[vs[0]["id"]]
        cartes.append(f'''<article class="wcard" data-type="{t}" data-deg="{s0["deg"]}" data-cad="{s0["cad"]}" data-achat="{s0["achat"]}" data-port="{s0["port"]}">
          <div class="wcard__head">{tuile({"icon": vs[-1]["icon"], "rarity": vs[-1]["rarity"]})}<div><h2>{html.escape(nom)}</h2><p>{html.escape(types_fr.get(t, t))}{f" · {len(vs)} versions" if len(vs) > 1 else ""}</p></div></div>
          {f'<div class="wcard__tabs" role="tablist" aria-label="Versions de {html.escape(nom)}">{onglets}</div>' if onglets else ""}
          {"".join(panneaux)}
        </article>''')
    puces = '<button class="chip" type="button" data-t="" aria-pressed="true">Toutes</button>' + "".join(
        f'<button class="chip" type="button" data-t="{t}" aria-pressed="false">{types_fr[t]}</button>' for t in ORD_T)
    tri = '<label class="sort">Trier par <select id="w-tri"><option value="">Type</option><option value="deg">Dégâts</option><option value="cad">Cadence</option><option value="port">Portée</option><option value="achat">Prix</option></select></label>'
    gilets = "".join(f"<tr><td>{html.escape(n)}</td><td>{g['capacity']}</td><td>{int(g['resist'] * 100)}\u00a0%</td></tr>" for g, n in zip(
        armes["armor"], ["Gilet léger", "Gilet moyen", "Gilet d'assaut", "Gilet lourd", "Gilet « Bastion »"]))
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / <a href="index.html">Objets</a> / Armes</p>
      <h1>Comparer les armes de Rob Run</h1>
      <p class="t-lead">{len(familles)} armes et leurs {len(W)} versions. Choisis une version pour voir ses stats.</p>
      <p><a class="link" href="../duel/">Faire un duel entre deux armes</a></p>
      <p class="meta">Dégâts par tir, cadence en coups par minute, portée à pleins dégâts · Données : {CREDIT}, {fraicheur("armes")}</p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap">
      <div class="wiki-tools wiki-tools--row"><div class="chips" role="group" aria-label="Type d'arme">{puces}</div>{tri}</div>
      <div class="wcards" id="wcards">
{chr(10).join(cartes)}
      </div>
      <section class="obj-sec"><h2>Gilets pare-balles</h2>
        <div class="table-wrap"><table class="wtable wtable--small"><thead><tr><th scope="col">Gilet</th><th scope="col">Protection</th><th scope="col">Résistance</th></tr></thead><tbody>{gilets}</tbody></table></div>
      </section>
      {credit()}
    </div>
  </div>
</main>

{pied(liens_pied, '<script src="../assets/wiki.js?v=' + version("wiki.js") + '" defer></script>' + chr(10))}'''
    return tete(TETE, "Armes de Rob Run : dégâts, cadence et prix", "Toutes les armes de Rob Run comparées : dégâts, cadence, chargeur, portée, rechargement et prix.") + corps


# ---------- planificateur ----------

def page_livraisons(livr, objets, TETE, nav, liens_pied):
    slug_par_icone = {o["icon"]: o["slug"] for o in objets}
    cats = [{"id": c["id"], "nom": LIVRAISONS_CAT.get(c["label"], c["label"]), "x": c["x"], "up": c["up"]} for c in livr["categories"]]
    noeuds = []
    for n in livr["nodes"]:
        it = livr["items"].get(n["item"], {})
        tip = livr["tips"].get(n["id"], {})
        noeuds.append({
            "id": n["id"], "nom": n["name"], "r": n["rarity"] or 1, "cat": n["category"], "req": n["requires"],
            "deb": n["unlocks"], "cout": n["cost"], "achat": n["buy"], "niv": n["tier"], "ans": n["years"],
            "neuf": n["isNew"], "x": n["x"], "y": n["y"], "ic": it.get("icon", n["item"]),
            "slug": slug_par_icone.get(it.get("icon", n["item"])) or it.get("slug"),
            "type": TYPES.get(tip.get("type"), tip.get("type") or ""), "taille": (tip.get("size") or "").replace(" × ", "×"),
            "desc": "".join(f'<strong>{html.escape(x["t"])}</strong>' if x.get("hl") else html.escape(x["t"]) for x in tip.get("description", [])),
        })
    total = sum(n["cout"] for n in noeuds)
    donnees = json.dumps({"cats": cats, "noeuds": noeuds, "larry": livr["larry"]["x"]}, ensure_ascii=False).replace("</", "<\\/")
    def icone_cat(c):
        r = [n for n in noeuds if n["cat"] == c["id"] and not n["req"]]
        return (r or [n for n in noeuds if n["cat"] == c["id"]])[0]["ic"]
    boutons = "".join(
        f'<button type="button" role="tab" aria-selected="false" data-go="{c["id"]}"><img src="../img/objets/{icone_cat(c)}.webp" width="96" height="96" alt="">'
        f'<span>{html.escape(c["nom"])}</span><small>{sum(1 for n in noeuds if n["cat"] == c["id"])}</small></button>' for c in cats)
    boutons += '<button type="button" role="tab" aria-selected="false" data-go=""><svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true"><path d="M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg><span>Tout l&#39;arbre</span><small>' + str(len(noeuds)) + '</small></button>'
    liste = []
    for c in cats:
        lis = "".join(
            f'<li><a href="#{n["id"]}" data-pick="{n["id"]}">{html.escape(n["nom"])}</a> <span class="muted">{prix(n["cout"])}{" · colonie " + ROMAIN[n["niv"]] if n["niv"] else ""}{" · " + str(n["ans"]) + " ans" if n["ans"] else ""}</span></li>'
            for n in sorted((n for n in noeuds if n["cat"] == c["id"]), key=lambda n: (n["y"] if not c["up"] else -n["y"], n["x"])))
        liste.append(f'<section><h3>{html.escape(c["nom"])}</h3><ul>{lis}</ul></section>')
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head plan-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Livraisons</p>
      <h1>Planificateur de livraisons</h1>
      <p class="t-lead">L'arbre complet des {len(noeuds)} livraisons à débloquer, avant d'acheter au marché noir. Choisis ce que tu veux débloquer : le plan ajoute les étapes d'avant et compte le prix.</p>
      <p class="meta">{nombre(total)}\u00a0$ pour tout rechercher · Données : {CREDIT}, {fraicheur("livraisons")}</p>
    </div>
  </header>
  <section class="planner" aria-label="Arbre des livraisons">
    <div class="pl-bar">
      <div class="pl-tabs" role="tablist" aria-label="Catégories">{boutons}</div>
      <label class="search pl-search"><span class="sr-only">Chercher une livraison</span>
        <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><circle cx="7" cy="7" r="5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M11 11l3.5 3.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
        <input type="search" id="pl-q" placeholder="Chercher une livraison" autocomplete="off" list="pl-noms"></label>
      <datalist id="pl-noms">{"".join(f'<option value="{html.escape(n["nom"])}">' for n in noeuds)}</datalist>
    </div>
    <div class="planner__view" id="pl-view" tabindex="0" aria-label="Arbre : glisse pour te déplacer, molette ou boutons pour zoomer">
      <div class="planner__canvas" id="pl-canvas"></div>
      <aside class="pl-detail" id="pl-detail" hidden aria-live="polite"></aside>
      <div class="planner__zoom">
        <button type="button" id="pl-plus" aria-label="Zoomer">+</button>
        <button type="button" id="pl-moins" aria-label="Dézoomer">−</button>
        <button type="button" id="pl-tout" aria-label="Recadrer"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></button>
      </div>
      <p class="pl-hint">Clique sur une case pour voir son prix. Glisse pour te déplacer.</p>
    </div>
    <div class="pl-plan">
      <div class="pl-plan__sum">
        <span class="pl-plan__t">Mon plan</span>
        <span>Recherche <b id="pl-cout">0 $</b></span>
        <span>Achat <b id="pl-achat">0 $</b></span>
        <span>Livraisons <b id="pl-nb">0</b></span>
        <span>Colonie <b id="pl-niv">—</b></span>
        <span>Peine <b id="pl-ans">0 an</b></span>
        <span id="pl-actions" hidden><a class="link-btn" href="#ordre">Voir l'ordre</a><button class="link-btn" type="button" id="pl-lien">Copier le lien du plan</button><button class="link-btn" type="button" id="pl-garder" hidden>Garder ce plan</button><button class="link-btn" type="button" id="pl-clear">Vider</button></span>
      </div>
      <ul class="pl-list" id="pl-list"><li class="muted">Ajoute des livraisons depuis leur fiche : les étapes d'avant sont comptées toutes seules.</li></ul>
    </div>
  </section>
  <div class="guide-body">
    <div class="wrap">
      <section class="pl-ordre" id="ordre" hidden>
        <h2>Ordre à suivre</h2>
        <p class="muted" id="pl-reste"></p>
        <ol id="pl-etapes"></ol>
      </section>
      <p class="pl-avance"><span id="pl-fait">0 livraison débloquée sur {len(noeuds)}</span><button class="link-btn" type="button" id="pl-oublier" hidden>Tout remettre à zéro</button></p>
      <details class="pl-all"><summary>Toutes les livraisons en liste</summary><div class="pl-cols">{"".join(liste)}</div></details>
      {credit()}
    </div>
  </div>
</main>
<script type="application/json" id="pl-data">{donnees}</script>

{pied(liens_pied, '<script src="../assets/livraisons.js?v=' + version("livraisons.js") + '" defer></script>' + chr(10))}'''
    return tete(TETE, "Planificateur de livraisons Rob Run", "L'arbre complet des livraisons de Rob Run : prix de recherche, niveau de colonie, peine requise. Calcule le coût de ton plan.", img="partage/livraisons") + corps


def generer(racine, TETE, nav, liens_pied, finaliser):
    global RACINE
    RACINE = racine
    objets, armes, livr = charger()
    noeuds = {}
    for n in livr["nodes"]:
        icone = livr["items"].get(n["item"], {}).get("icon", n["item"])
        noeuds[icone] = n
    par_id = {}
    par_icone = {o["icon"]: o for o in objets}
    for i, it in livr["items"].items():
        o = par_icone.get(it.get("icon"))
        if o:
            par_id[i] = o
    d = RACINE / "wiki"
    d.mkdir(exist_ok=True)
    for o in objets:
        (d / f'{o["slug"]}.html').write_text(finaliser(page_objet(o, objets, noeuds, par_id, TETE, nav, liens_pied), "../"), encoding="utf-8")
    (d / "index.html").write_text(finaliser(page_liste(objets, TETE, nav, liens_pied), "../"), encoding="utf-8")
    (d / "armes.html").write_text(finaliser(page_armes(objets, armes, TETE, nav, liens_pied), "../"), encoding="utf-8")
    (RACINE / "livraisons").mkdir(exist_ok=True)
    (RACINE / "livraisons/index.html").write_text(finaliser(page_livraisons(livr, objets, TETE, nav, liens_pied), "../"), encoding="utf-8")
    return len(objets)


# ---------- liens des guides vers le wiki ----------
LIENS_GUIDES = {
    "mini-foret": "mini-drill", "mini-forets": "mini-drill", "passe-partout": "master-key", "crochet": "lockpick",
    "coupe-verre": "glass-cutter", "foret": "drill", "tablette de codes": "code-tablet-1", "tablettes de codes": "code-tablet-1",
    "outil de piratage usb": "usb-hacking-tool-1", "outils de piratage usb": "usb-hacking-tool-1",
    "caméra d'action": "action-camera-1", "décodeur": "decoder-1", "décodeurs": "decoder-1",
    "insigne de sergent": "sergeants-badge", "insignes de sergent": "sergeants-badge", "insigne de lieutenant": "lieutenants-badge",
    "radio de police": "police-radio-police-radio-1", "preuves": "evidence", "clés de coffres bancaires": "deposit-box-keys-1",
    "fusible électronique": "electronic-fuse-1", "fiche de cargaison": "cargo-sheet-1", "droit d'expulsion": "eviction-right",
    "lampe uv": "uv-lamp", "table de culture": "grow-table", "établi de cargaison": "cargo-workbench",
    "dp-9 mk1": "dp-9-mk1", "cb45 mk1": "cb45-mk1", "kl-545 mk1": "kl-545-mk1", "vulture 50 mk1": "vulture-50-mk1",
}


def lier_guide(s, racine, prefixe="../"):
    """Premier passage de chaque nom d'objet dans l'article : lien vers sa fiche (texte seul, hors titres et liens)."""
    existants = {p.stem for p in (racine / "wiki").glob("*.html")}
    noms = sorted((n for n, sl in LIENS_GUIDES.items() if sl in existants), key=len, reverse=True)
    if not noms:
        return s
    motif = re.compile(r"(?<![\w-])(" + "|".join(re.escape(n) for n in noms) + r")(?![\w-])", re.I)
    a, b = s.find('<article class="guide-article'), s.find("</article>")
    if a < 0 or b < 0:
        return s
    faits, sortie, bloque = set(), [], 0
    for morceau in re.split(r"(<[^>]+>)", s[a:b]):
        if morceau.startswith("<"):
            t = morceau.lower()
            if re.match(r"<(a|h1|h2|h3|nav)[\s>]", t):
                bloque += 1
            elif re.match(r"</(a|h1|h2|h3|nav)>", t):
                bloque = max(0, bloque - 1)
            sortie.append(morceau)
            continue
        if bloque:
            sortie.append(morceau)
            continue
        def rempl(m):
            sl = LIENS_GUIDES[m.group(1).lower()]
            if sl in faits:
                return m.group(1)
            faits.add(sl)
            return f'<a class="wlink" href="{prefixe}wiki/{sl}.html">{m.group(1)}</a>'
        sortie.append(motif.sub(rempl, morceau))
    return s[:a] + "".join(sortie) + s[b:]
