"""Wiki des objets, tableau des armes et planificateur de livraisons, à partir des données MetaForge."""
import html
import json
import re

RACINE = None  # fixé par build.py
CREDIT = '<a class="link" href="https://metaforge.app/rob-run">MetaForge</a>'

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


def charger():
    objets = json.loads((RACINE / "data/mf-objets.json").read_text(encoding="utf-8"))["items"]
    armes = json.loads((RACINE / "data/mf-armes.json").read_text(encoding="utf-8"))
    livr = json.loads((RACINE / "data/mf-livraisons.json").read_text(encoding="utf-8"))
    return objets, armes, livr


def tuile(o, p="../", grand=False):
    r = o.get("rarity") or 1
    return (f'<span class="tile tile--r{r}{" tile--lg" if grand else ""}"><img src="{p}img/objets/{o["icon"]}.webp" '
            f'width="{256 if grand else 96}" height="{256 if grand else 96}" alt="" loading="lazy" decoding="async"></span>')


def tete(TETE, titre, desc):
    t = TETE.replace("{titre} : guide Rob Run en français", "{titre}").format(titre=html.escape(titre), desc=html.escape(desc), img="s-carte")
    return t.replace('<link rel="stylesheet" href="../assets/site.css">',
                     '<link rel="stylesheet" href="../assets/site.css">\n<link rel="stylesheet" href="../assets/wiki.css">')


def pied(liens_pied, scripts=""):
    return f'''<footer class="footer footer--dark" id="contact">
  <div class="wrap">
{liens_pied("../")}
  </div>
</footer>
<script type="module" src="../assets/system.js"></script>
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
      <h1>Tous les objets de Rob Run</h1>
      <p class="t-lead">{len(objets)} objets avec leur prix au receleur, leurs stats et la livraison qui les débloque.</p>
      <p class="meta"><a class="link" href="armes.html">Comparer les armes</a> · <a class="link" href="../livraisons/">Planificateur de livraisons</a> · Données : {CREDIT}</p>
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

{pied(liens_pied, '<script src="../assets/wiki.js" defer></script>' + chr(10))}'''
    return tete(TETE, "Objets de Rob Run : prix, stats et livraisons", "Les 482 objets de Rob Run en français : prix au receleur, stats, rareté et livraison qui les débloque.") + corps


# ---------- fiche d'un objet ----------

def page_objet(o, objets, noeuds, par_id, TETE, nav, liens_pied):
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
          <p>Se débloque chez Larry, puis s'achète {prix(n["buy"])} pièce.</p>
          <dl class="facts">{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in conds)}<div><dt>Débloquer avant</dt><dd>{req}</dd></div>{f"<div><dt>Débloque ensuite</dt><dd>{deb}</dd></div>" if deb else ""}</dl>
          <p><a class="link" href="../livraisons/#{n["id"]}">Voir dans le planificateur</a></p></section>'''
    proches = [x for x in objets if x["type"] == o["type"] and x["slug"] != o["slug"]][:8]
    bloc_proches = ""
    if proches:
        lis = "".join(f'<li><a class="item item--sm" href="{x["slug"]}.html">{tuile(x)}<span class="item__name">{html.escape(x["name"])}</span><span class="item__price">{prix(x["sell"])}</span></a></li>' for x in proches)
        bloc_proches = f'<section class="obj-sec obj-more"><h2>Autres objets : {html.escape(type_fr.lower())}</h2><ul class="items items--sm">{lis}</ul></section>'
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
          <h1>{html.escape(o["name"])}</h1>
          <p class="t-lead obj__desc">{description(o)}</p>
          <dl class="facts">{dl}</dl>
        </div>
      </div>
    </div>
  </div>
  <div class="guide-body">
    <div class="wrap obj-body">
      {bloc_stats}
      {bloc_livr}
      {bloc_proches}
      {credit()}
    </div>
  </div>
</main>

{pied(liens_pied)}'''
    desc = f"{o['name']} dans Rob Run : {type_fr.lower()}, revente {prix(o['sell'])}. " + re.sub("<[^>]+>", "", description(o))
    return tete(TETE, f"{o['name']} : objet Rob Run", desc[:155]) + corps


# ---------- tableau des armes ----------

def page_armes(objets, armes, TETE, nav, liens_pied):
    par_slug = {o["slug"]: o for o in objets}
    lignes = []
    for a in armes["weapons"]:
        o = par_slug.get(a["slug"], {})
        cad = round(60000 / a["cooldownMs"]) if a["cooldownMs"] else 0
        deg = a["damage"] * (a.get("pellets") or 1)
        cells = [
            (a["name"], f'<a class="wpn" href="{a["slug"]}.html">{tuile({"icon": a["icon"], "rarity": a["rarity"]})}<span>{html.escape(a["name"])}</span></a>'),
            (TYPES.get(a["type"], a["type"]), html.escape(TYPES.get(a["type"], a["type"]))),
            (deg, f'{deg}{f" <small>({a["pellets"]}×{a["damage"]})</small>" if (a.get("pellets") or 1) > 1 else ""}'),
            (cad, nombre(cad)), (a["magazine"], str(a["magazine"])), (a["fullRange"], str(a["fullRange"])),
            (a["reloadMs"], valeur(f'{a["reloadMs"] / 1000:g} s')), (o.get("buy") or 0, prix(o.get("buy"))),
            (o.get("sell") or 0, prix(o.get("sell"))),
        ]
        lignes.append("<tr>" + "".join(f'<td data-v="{html.escape(str(v))}">{h}</td>' for v, h in cells) + "</tr>")
    entetes = ["Arme", "Type", "Dégâts", "Cadence", "Chargeur", "Portée", "Rechargement", "Achat", "Revente"]
    th = "".join(f'<th scope="col"><button type="button" data-col="{i}">{t}</button></th>' for i, t in enumerate(entetes))
    gilets = "".join(f"<tr><td>{html.escape(n)}</td><td>{g['capacity']}</td><td>{int(g['resist'] * 100)}\u00a0%</td></tr>" for g, n in zip(
        armes["armor"], ["Gilet léger", "Gilet moyen", "Gilet d'assaut", "Gilet lourd", "Gilet « Bastion »"]))
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / <a href="index.html">Objets</a> / Armes</p>
      <h1>Comparer les armes de Rob Run</h1>
      <p class="t-lead">Les {len(armes["weapons"])} armes et leurs versions Mk1 à Mk3. Clique sur un titre de colonne pour trier.</p>
      <p class="meta">Dégâts par tir, cadence en coups par minute, portée à pleins dégâts en mètres · Données : {CREDIT}</p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap">
      <div class="table-wrap"><table class="wtable" id="wtable"><thead><tr>{th}</tr></thead><tbody>
{chr(10).join(lignes)}
      </tbody></table></div>
      <section class="obj-sec"><h2>Gilets pare-balles</h2>
        <div class="table-wrap"><table class="wtable wtable--small"><thead><tr><th scope="col">Gilet</th><th scope="col">Protection</th><th scope="col">Résistance</th></tr></thead><tbody>{gilets}</tbody></table></div>
      </section>
      {credit()}
    </div>
  </div>
</main>

{pied(liens_pied, '<script src="../assets/wiki.js" defer></script>' + chr(10))}'''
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
            "type": TYPES.get(tip.get("type"), tip.get("type") or ""),
            "desc": "".join(f'<strong>{html.escape(x["t"])}</strong>' if x.get("hl") else html.escape(x["t"]) for x in tip.get("description", [])),
        })
    total = sum(n["cout"] for n in noeuds)
    donnees = json.dumps({"cats": cats, "noeuds": noeuds, "larry": livr["larry"]["x"]}, ensure_ascii=False).replace("</", "<\\/")
    boutons = "".join(f'<button class="chip" type="button" data-go="{c["id"]}">{html.escape(c["nom"])}</button>' for c in cats)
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
      <p class="t-lead">L'arbre complet des {len(noeuds)} livraisons de Larry. Choisis ce que tu veux débloquer : le plan ajoute les étapes d'avant et compte le prix.</p>
      <p class="meta">{nombre(total)}\u00a0$ pour tout rechercher · Données : {CREDIT}</p>
    </div>
  </header>
  <section class="planner" aria-label="Arbre des livraisons">
    <div class="planner__side">
      <label class="search"><span class="sr-only">Chercher une livraison</span>
        <svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><circle cx="7" cy="7" r="5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M11 11l3.5 3.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
        <input type="search" id="pl-q" placeholder="Chercher une livraison" autocomplete="off"></label>
      <div class="chips chips--wrap">{boutons}</div>
      <div class="pl-card" id="pl-detail"><p class="muted t-small">Clique sur une case de l'arbre pour voir son prix et ce qu'il faut débloquer avant.</p></div>
      <div class="pl-card pl-plan">
        <div class="pl-plan__head"><h2>Mon plan</h2><button class="link-btn" type="button" id="pl-clear" hidden>Vider</button></div>
        <dl class="pl-sum">
          <div><dt>Recherche</dt><dd id="pl-cout">0\u00a0$</dd></div>
          <div><dt>Livraisons</dt><dd id="pl-nb">0</dd></div>
          <div><dt>Colonie</dt><dd id="pl-niv">—</dd></div>
          <div><dt>Peine</dt><dd id="pl-ans">0 an</dd></div>
        </dl>
        <ul class="pl-list" id="pl-list"></ul>
      </div>
    </div>
    <div class="planner__view" id="pl-view" tabindex="0" aria-label="Arbre : glisse pour te déplacer, molette ou boutons pour zoomer">
      <div class="planner__canvas" id="pl-canvas"></div>
      <div class="planner__zoom">
        <button type="button" id="pl-plus" aria-label="Zoomer">+</button>
        <button type="button" id="pl-moins" aria-label="Dézoomer">−</button>
        <button type="button" id="pl-tout" aria-label="Voir tout l'arbre"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></button>
      </div>
    </div>
  </section>
  <div class="guide-body">
    <div class="wrap">
      <details class="pl-all"><summary>Toutes les livraisons en liste</summary><div class="pl-cols">{"".join(liste)}</div></details>
      {credit()}
    </div>
  </div>
</main>
<script type="application/json" id="pl-data">{donnees}</script>

{pied(liens_pied, '<script src="../assets/livraisons.js" defer></script>' + chr(10))}'''
    return tete(TETE, "Planificateur de livraisons Rob Run", "L'arbre complet des livraisons de Larry dans Rob Run : prix de recherche, niveau de colonie, peine requise. Calcule le coût de ton plan.") + corps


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
