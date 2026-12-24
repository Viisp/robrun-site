"""Une page par bâtiment à braquer (données MetaForge) et l'index /batiments/."""
import html
import json
import re
import unicodedata

import wiki

LIGNES = {"Cashbox": "Caisse", "Alcohol Bottles": "Bouteilles d'alcool", "Cash Pile": "Tas de billets",
          "Substances": "Substances", "Munition": "Munitions", "Spare Parts Rack": "Étagère de pièces",
          "Grenades": "Grenades", "Powder": "Poudre", "Jewelry": "Bijoux", "Painting": "Tableau",
          "Figurines": "Figurines", "Electronics Display": "Présentoir d'électronique",
          "Medicine Cabinet": "Armoire à pharmacie", "Gold Pile": "Tas d'or", "Cash": "Billets",
          "Fragile Figurine": "Figurine fragile"}
SPOTS = {"weapons": "Caisses d'armes", "jewellery": "Bijoux", "art": "Œuvres d'art", "electronics": "Électronique",
         "alcohol": "Alcool", "medicine": "Médicaments", "drugs": "Drogue", "gear": "Équipement",
         "car_parts": "Pièces auto", "cash_register": "Caisses enregistreuses", "safe": "Coffres-forts",
         "bank_vault": "Coffres de banque", "deposit_box": "Coffres de dépôt", "container": "Conteneurs"}


# Ce qu'une clé ouvre, vu en jeu par Tom (16/12/2026) : prioritaire sur les données MetaForge.
# vu dans plusieurs braquages filmés : un seul foret ouvre la porte ronde, la carte ouvre la grille de l'or derrière
ROLES_VUS = {("banque-de-looty-bay", "drill"): "un seul, pour la grosse porte", ("banque-de-looty-bay", "id-card-5"): "ouvre la grille de l'or"}
VU_EN_JEU = {("Gas Station", "room-key-5"): "pièce en bas des escaliers : 1 coffre"}


ANCIENS = {"villa-n-3": "cottage-n-3", "villa-n-4": "cottage-n-4", "villa-n-5": "cottage-n-5", "villa-d-elite": "cottage-d-elite"}


def nom_fr(n):
    import carte
    return carte._nom(n)


def slug(s):
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def duree(s):
    if not s:
        return "—"
    m, s = divmod(int(s), 60)
    return f"{m} min {s:02d} s" if m else f"{s} s"


def charger(racine):
    d = json.loads((racine / "data/mf-carte-brut.json").read_text(encoding="utf-8"))
    objets = {o["slug"]: o for o in json.loads((racine / "data/mf-objets.json").read_text(encoding="utf-8"))["items"]}
    B = []
    for i, (bid, b) in enumerate(d["buildings"].items()):
        n = nom_fr(b["name"])
        B.append({**b, "i": i, "fr": n, "s": slug(n)})
    return B, objets


def cellule(it, objets):
    """Nom de l'objet avec sa petite icône, relié à sa fiche quand elle existe."""
    o = objets.get(it["slug"])
    icone = (o or {}).get("icon") or it.get("icon")
    nom = html.escape(o["name"] if o else it["name"])
    img = f'<span class="bat-ic tile--r{(o or it).get("rarity") or 1}"><img src="../img/objets/{icone}.webp" width="28" height="28" alt="" loading="lazy"></span>' if icone else ""
    return f'<a class="bat-obj" href="../wiki/{it["slug"]}.html">{img}{nom}</a>' if o else f'<span class="bat-obj">{img}{nom}</span>'


def lien_obj(o, objets, extra="", suffixe=""):
    x = objets.get(o["slug"])
    nom = html.escape((x["name"] if x else o["name"]) + suffixe)
    t = wiki.tuile(x) if x else ""
    corps = f'{t}<span class="item__name">{nom}</span>{extra}'
    return f'<a class="item item--sm" href="../wiki/{o["slug"]}.html">{corps}</a>' if x else f'<span class="item item--sm">{corps}</span>'


def role(b, g):
    """À quoi sert une clé ou un outil dans ce bâtiment."""
    vu = VU_EN_JEU.get((b["name"], g["slug"]))
    if vu:
        return vu
    if (b["s"], g["slug"]) in ROLES_VUS:
        return ROLES_VUS[b["s"], g["slug"]]
    if g["role"] == "key":
        o = g.get("opens") or {}
        return "ouvre une porte" if "door" in o else "ouvre un coffre" if "safe" in o else "clé"
    return f"pour {g['spots']} coffre{'s' if g['spots'] > 1 else ''}" if g.get("spots") else "outil"


def page(b, objets, TETE, nav, liens_pied, total):
    h = b.get("haul") or {}
    places = sum(s["count"] for s in b.get("spots", []))
    sec = b.get("security", {})
    faits = [("Emplacements de butin", str(places)),
             ("Temps pour tout ouvrir", (duree(b.get("openSeconds")) or "") + (" au moins" if b.get("untimed") else "")),
             ("Caméras", str(sec.get("cameras", 0))), ("Alarmes", str(sec.get("alarms", 0)))]
    dl = "".join(f"<div><dt>{a}</dt><dd>{v}</dd></div>" for a, v in faits)
    gear = b.get("gear", [])
    bloc_gear = ""
    if gear:
        noms = [(objets.get(g["slug"]) or g)["name"] for g in gear]
        def suffixe(g, n):  # deux clés du même nom se distinguent par leur rareté
            if noms.count(n) < 2:
                return ""
            return " " + wiki.RARETES.get((objets.get(g["slug"]) or g).get("rarity"), "").lower()
        lis = "".join(f'<li>{lien_obj(g, objets, f"<span class=item__price>{role(b, g)}</span>", suffixe(g, n))}</li>' for g, n in zip(gear, noms))
        bloc_gear = f'<section class="obj-sec"><h2>À prévoir</h2><p>Les clés se trouvent au hasard en fouillant, les outils s\'achètent ou se débloquent en livraison.</p><ul class="items items--sm">{lis}</ul><p class="t-small"><a class="link" href="../planificateur/?batiment={b["s"]}">L\'ajouter à ton plan de braquage</a></p></section>'
    else:
        bloc_gear = '<section class="obj-sec"><h2>À prévoir</h2><p>Aucune clé ni outil particulier : tout s\'ouvre à la main.</p></section>'
    rows = h.get("rows", [])
    bloc_butin = ""
    if rows:
        tr = "".join(
            f'<tr><th scope="row">{html.escape(LIGNES.get(r["name"], r["name"]))}</th>'
            f'<td>{cellule(r["item"], objets)}</td>'
            f'<td class="t-mono">{r["n"]}</td><td class="t-mono">{wiki.prix(r["each"])}</td><td class="t-mono">{round(r["chance"] * 100)} %</td></tr>'
            for r in rows)
        alea = f' Plus {h["random"]} emplacement{"s" if h["random"] > 1 else ""} au contenu tiré au hasard, non compté.' if h.get("random") else ""
        bloc_butin = f'''<section class="obj-sec"><h2>Butin garanti</h2><p>Ce que le bâtiment contient à coup sûr, estimé au prix du receleur.{alea}</p>
          <div class="table-scroll"><table class="bat-table"><thead><tr><th scope="col">Emplacement</th><th scope="col">Objet</th><th scope="col">Nombre</th><th scope="col">Valeur</th><th scope="col">Chance</th></tr></thead><tbody>{tr}</tbody></table></div></section>'''
    found = b.get("found", [])
    bloc_found = ""
    if found:
        lis = "".join(f"<li>{lien_obj(o, objets)}</li>" for o in found)
        bloc_found = f'<section class="obj-sec"><h2>On y trouve aussi</h2><ul class="items items--sm">{lis}</ul></section>'
    bloc_carte = f'''<section class="obj-sec"><h2>Sur la carte</h2>
          <div class="ocarte__map"><div id="carte" data-batiment="{b["i"]}" role="application" aria-label="Carte de Looty Bay : {html.escape(b["fr"])}"></div></div>
          <p class="t-small"><a class="link" href="../carte/#{b["s"]}">Ouvrir la carte complète</a></p></section>
          <link rel="stylesheet" href="../assets/leaflet/leaflet.css"><script src="../assets/leaflet/leaflet.js" defer></script><script src="../assets/carte.js?v={wiki.version("carte.js")}" defer></script>'''
    guide = ' <a class="link" href="../guides/braquer-banque.html">Lire le guide pour braquer la banque</a>' if b["s"] == "banque-de-looty-bay" else ""
    corps = f'''{nav("../")}

<main id="top">
  <div class="guide-head obj-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / <a href="index.html">Bâtiments</a> / {html.escape(b["fr"])}</p>
      <h1>{html.escape(b["fr"])}</h1>
      <p class="t-lead">Un des {total} bâtiments à braquer de Looty Bay. Le butin est tiré au hasard à chaque partie.{guide}</p>
      <dl class="facts">{dl}</dl>
    </div>
  </div>
  <div class="guide-body">
    <div class="wrap obj-body">
      <div class="btabs" role="tablist" aria-label="Sections">
        <button type="button" role="tab" id="t-prep" aria-controls="p-prep" aria-selected="true">Préparer</button>
        {'<button type="button" role="tab" id="t-obj" aria-controls="p-obj" aria-selected="false" tabindex="-1">Objets</button>' if bloc_found else ''}
      </div>
      <div class="btab" role="tabpanel" id="p-prep" aria-labelledby="t-prep">{bloc_gear}{bloc_carte}</div>
      {f'<div class="btab" role="tabpanel" id="p-obj" aria-labelledby="t-obj" hidden>{bloc_found}</div>' if bloc_found else ''}
      {wiki.credit()}
      <script>
      (function () {{
        var tabs = [].slice.call(document.querySelectorAll('.btabs [role=tab]'));
        function ouvrir(t) {{
          tabs.forEach(function (x) {{
            var on = x === t;
            x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1;
            document.getElementById(x.getAttribute('aria-controls')).hidden = !on;
          }});
          history.replaceState(null, '', '#' + t.id.slice(2));
        }}
        tabs.forEach(function (t, i) {{
          t.addEventListener('click', function () {{ ouvrir(t); }});
          t.addEventListener('keydown', function (e) {{
            var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
            if (d) {{ var n = tabs[(i + d + tabs.length) % tabs.length]; n.focus(); ouvrir(n); }}
          }});
        }});
        var h = document.getElementById('t-' + location.hash.slice(1));
        if (h) ouvrir(h);
      }})();
      </script>
    </div>
  </div>
</main>

{wiki.pied(liens_pied)}'''
    desc = f"Braquer {b['fr']} dans Rob Run : {places} emplacements de butin, clés et outils à prévoir, caméras et alarmes."
    return wiki.tete(TETE, f"{b['fr']} : " + ("carte et coffres Rob Run" if guide else "braquage Rob Run"), desc) + corps


def index(B, TETE, nav, liens_pied):
    lignes = "".join(
        f'<tr><th scope="row"><a class="link" href="{b["s"]}.html">{html.escape(b["fr"])}</a></th>'
        f'<td class="t-mono">{sum(s["count"] for s in b.get("spots", []))}</td>'
        f'<td class="t-mono">{b["security"].get("cameras", 0)} / {b["security"].get("alarms", 0)}</td>'
        f'<td>{"Oui" if any(g["role"] == "key" for g in b.get("gear", [])) else "Non"}</td></tr>'
        for b in sorted(B, key=lambda b: -sum(s["count"] for s in b.get("spots", []))))
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Bâtiments</p>
      <h1>Les {len(B)} bâtiments à braquer</h1>
      <p class="t-lead">Classés du plus grand nombre d'endroits à fouiller au plus petit. Le butin est tiré au hasard à chaque partie.</p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap">
      <div class="table-scroll"><table class="bat-table bat-index"><thead><tr><th scope="col">Bâtiment</th><th scope="col">Endroits à fouiller</th><th scope="col">Caméras / alarmes</th><th scope="col">Clé requise</th></tr></thead><tbody>{lignes}</tbody></table></div>
      <nav class="pager" aria-label="Pages de la liste" hidden></nav>
      {wiki.credit()}
      <script>
      (function () {{
        var PAR = 10, rows = [].slice.call(document.querySelectorAll('.bat-index tbody tr')), nav = document.querySelector('.pager');
        var n = Math.ceil(rows.length / PAR), cur = 1;
        if (n < 2) return;
        function aller(k, scroll) {{
          cur = k;
          rows.forEach(function (r, i) {{ r.hidden = Math.floor(i / PAR) + 1 !== k; }});
          var h = '<button type="button" data-p="' + (k - 1) + '"' + (k === 1 ? ' disabled' : '') + ' aria-label="Page précédente">←</button>';
          for (var i = 1; i <= n; i++) h += '<button type="button" data-p="' + i + '"' + (i === k ? ' aria-current="page"' : '') + '>' + i + '</button>';
          h += '<button type="button" data-p="' + (k + 1) + '"' + (k === n ? ' disabled' : '') + ' aria-label="Page suivante">→</button>';
          nav.innerHTML = h; nav.hidden = false;
          history.replaceState(null, '', k > 1 ? '#page-' + k : location.pathname);
          if (scroll) document.querySelector('.bat-index').scrollIntoView({{ block: 'start', behavior: 'smooth' }});
        }}
        nav.addEventListener('click', function (e) {{ var b = e.target.closest('button[data-p]'); if (b && !b.disabled) aller(+b.getAttribute('data-p'), true); }});
        var m = location.hash.match(/page-([0-9]+)/);
        aller(m ? Math.min(n, Math.max(1, +m[1])) : 1, false);
      }})();
      </script>
    </div>
  </div>
</main>

{wiki.pied(liens_pied)}'''
    return wiki.tete(TETE, "Bâtiments à braquer dans Rob Run", f"Les {len(B)} bâtiments de Looty Bay avec leurs endroits à fouiller : banque, commissariat, hôtels, bijouteries. Clés, outils, caméras et alarmes.") + corps


def generer(racine, TETE, nav, liens_pied, finaliser):
    B, objets = charger(racine)
    d = racine / "batiments"
    d.mkdir(exist_ok=True)
    for b in B:
        (d / f'{b["s"]}.html').write_text(finaliser(page(b, objets, TETE, nav, liens_pied, len(B)), "../"), encoding="utf-8")
    (d / "index.html").write_text(finaliser(index(B, TETE, nav, liens_pied), "../"), encoding="utf-8")
    # anciennes adresses (« Villa » au lieu de « Cottage », le nom du jeu en français) : redirection
    for vieux, neuf in ANCIENS.items():
        (d / f"{vieux}.html").write_text(f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="robots" content="noindex"><link rel="canonical" href="https://robrun-exe.fr/batiments/{neuf}.html"><meta http-equiv="refresh" content="0; url={neuf}.html"><title>Page déplacée</title></head><body><a href="{neuf}.html">Page déplacée</a></body></html>', encoding="utf-8")
    return B
