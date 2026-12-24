"""Page /collections/ : les ensembles à emballer à la Table de collections, avec le gain par rapport à la revente à l'unité.

Liste relevée sur https://metaforge.app/rob-run/fr/collections (20/12/2026) ; prix des objets repris de data/mf-objets.json
(mêmes chiffres que MetaForge). La caisse se revend au receleur de Looty Bay (Tom, 20/12/2026).
"""
import html
import json
import re

import wiki

CAISSES = {  # rang : (nom de la caisse, valeur, rareté de tuile, titre de section)
    "or": ("Caisse de collection unique", 500000, 5, "Or"),
    "violet": ("Caisse de collection rare", 150000, 4, "Épique"),
    "vert": ("Caisse de collection", 50000, 2, "Normale"),
}

ENSEMBLES = [
    ("or", "Couteau de collection Nightfall, Briquet SkyDragon, Parfum DUCHEE"),
    ("or", "Réchaud de haute précision, Jeu de cartes Le choix du Joker, Kit de poudre noire raffiné"),
    ("or", "Bande dessinée MASK, Collier PENARAI, Emblème de Royal Motors"),
    ("or", "Compresseur automobile haut de gamme, Téléphone Tuver, Jumelles tactiques modernes"),
    ("or", "CollectiToy x TA, Caméra embarquée haut de gamme, Carte avec Eason McKinley"),
    ("or", "Bouteille Krystal Authority, Montre POLEX, Préservatifs Playgirl"),
    ("or", "Casque Beat Head, Mousqueton tactique, Télécommande de drone"),
    ("or", "Ordinateur portable PD STATION, Figurine à tête branlante Pitbull, Bague FIERTÉ"),
    ("or", "Loupes dentaires, Graisse synthétique pour armes, Outil multifonction de collection"),
    ("or", "Magazine OPALINE, Boucles d'oreilles AMINA, Ampoule cosmétique"),
    ("violet", "Statue de divinité, Parfum pour voiture, Porte-clés de pilote"),
    ("violet", "Kit professionnel de nettoyage d'armes, Graisse professionnelle pour armes, Chronographe balistique"),
    ("violet", "Bande dessinée DIGITAL SOUL, Parfum LACROCAS, Préservatifs Zipit"),
    ("violet", "Statue de divinité, Flacon contenant un liquide, Glucomètre"),
    ("violet", "Couteau de collection Cyber, Kit de poudre noire standard, Mousqueton renforcé"),
    ("violet", "Figurine CollectiToy n° 3, Cigares Old Huba, Jeu de cartes Chroniques des cartes mystiques"),
    ("violet", "Volant, Caméra embarquée, Ordinateur portable HUBRID"),
    ("violet", "Bouteille Eclipse, Montre PENARAI, Collier REFIER"),
    ("violet", "Console ZTX, Casque DS MAX, Bague MAFFI"),
    ("violet", "4× Bouteille Old Pocket, Outil multifonction haut de gamme, 2× Briquet RedOlive"),
    ("vert", "Flacon contenant des compléments alimentaires, Flacon contenant un vaccin, Ophtalmoscope, 10× Médicaments"),
    ("vert", "Thermomètre, Flacon contenant une drogue illégale, Préservatifs Burex, 10× Médicaments"),
    ("vert", "10× Électronique, Ordinateur portable AIR-P, Smartphone G-FLOW, Casque AIRHEADS"),
    ("vert", "Bougies d'allumage, Phare de voiture, DW-04, 10× Pièces automobiles"),
    ("vert", "Autoradio bon marché, Caméra embarquée abordable, Dés suspendus, 10× Pièces automobiles"),
    ("vert", "Bouteille Black Pirate, Bouteille Severka, Bouteille Happy Forester, 10× Alcool"),
    ("vert", "Bouteille Fine Wine, Bouteille Diamond Breeze, Bouteille Omega, 10× Alcool"),
    ("vert", "10× Set de mousquetons, Réchaud de camping, Briquet Snap-Snap, Mousqueton en acier"),
    ("vert", "10× Électronique, Console Key-Ten-Do, Casque MS MIC, Smartphone D-MAX"),
    ("vert", "Kit de nettoyage d'arme, Graisse pour armes, Kit de poudre noire basique, 10× Pièces d'arme"),
    ("vert", "Gyroscope, Boussole moderne, Couteau de collection Imperial, 10× Pièces d'arme"),
    ("vert", "Ration de campagne, Télémètre laser, Jumelles, 10× Set de mousquetons"),
    ("vert", "Boucles d'oreilles SUGI, Montre PEGIUET, Collier CHIPARDI, 10× Bijoux fantaisie"),
    ("vert", "Boucles d'oreilles MAFFI, Bague ALON GIA, Collier ALON GIA, 10× Bijoux fantaisie"),
]


def _cle(nom):
    return re.sub(r"\s+", " ", nom).strip().lower()


def ensembles(objets):
    par_nom = {}
    for o in objets:
        par_nom.setdefault(_cle(o["name"]), o)
    sortie = []
    for rang, texte in ENSEMBLES:
        lignes = []
        for part in texte.split(", "):
            m = re.match(r"(\d+)× (.*)", part)
            q, nom = (int(m[1]), m[2]) if m else (1, part)
            o = par_nom.get(_cle(nom))
            if not o:
                raise SystemExit(f"collections : objet inconnu « {nom} »")
            lignes.append((q, o))
        vente = sum(q * (o["sell"] or 0) for q, o in lignes)
        sortie.append({"rang": rang, "lignes": lignes, "vente": vente, "gain": CAISSES[rang][1] - vente})
    return sortie


def carte(e):
    caisse, valeur, _, _ = CAISSES[e["rang"]]
    objets = "".join(
        f'<li><a class="col__obj" href="../wiki/{o["slug"]}.html">{wiki.tuile(o)}'
        f'<span class="col__nom">{f"<b>{q}×</b> " if q > 1 else ""}{html.escape(o["name"])}</span>'
        f'<span class="col__prix">{wiki.prix(o["sell"])}{" pièce" if q > 1 else ""}</span></a></li>'
        for q, o in e["lignes"])
    return f'''<article class="col">
          <ul class="col__objs">{objets}</ul>
          <dl class="col__chiffres">
            <div><dt>Vendus un par un</dt><dd>{wiki.prix(e["vente"])}</dd></div>
            <div><dt>{caisse}</dt><dd>{wiki.prix(valeur)}</dd></div>
            <div class="col__gain"><dt>Gain</dt><dd>+{wiki.prix(e["gain"])}</dd></div>
          </dl>
        </article>'''


def page(TETE, nav, liens_pied, E):
    sections, onglets = [], []
    for rang, (caisse, valeur, r, titre) in CAISSES.items():
        L = sorted((e for e in E if e["rang"] == rang), key=lambda e: -e["gain"])
        ouvert = rang == "or"
        onglets.append(f'''<button type="button" role="tab" id="t-{rang}" aria-controls="{rang}" aria-selected="{str(ouvert).lower()}"{"" if ouvert else ' tabindex="-1"'}><span class="col-pastille col-pastille--r{r}" aria-hidden="true"></span>{titre}<small>{wiki.prix(valeur)}</small></button>''')
        sections.append(f'''      <section class="col-rang" id="{rang}" role="tabpanel" aria-labelledby="t-{rang}"{"" if ouvert else " hidden"}>
        <p class="muted">{len(L)} ensembles · la caisse se revend {wiki.prix(valeur)}</p>
        <div class="col-grille">
        {"".join(carte(e) for e in L)}
        </div>
      </section>''')
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Collections</p>
      <h1>Les collections de Rob Run</h1>
      <p class="t-lead">Réunis les objets d'un ensemble, emballe-les à la Table de collections et revends la caisse au receleur de Looty Bay. Elle vaut bien plus que les objets vendus un par un.</p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap">
      <h2 class="sr-only">Les ensembles par catégorie</h2>
      <div class="col-onglets" role="tablist" aria-label="Catégories de collections">{"".join(onglets)}</div>
{chr(10).join(sections)}
      <script>
      (function () {{
        var T = [].slice.call(document.querySelectorAll('.col-onglets [role=tab]'));
        function ouvrir(t, garder) {{
          T.forEach(function (x) {{ var on = x === t; x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1; document.getElementById(x.getAttribute('aria-controls')).hidden = !on; }});
          if (!garder) history.replaceState(null, '', '#' + t.getAttribute('aria-controls'));
        }}
        T.forEach(function (t, i) {{
          t.addEventListener('click', function () {{ ouvrir(t); }});
          t.addEventListener('keydown', function (e) {{
            var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
            if (d) {{ var n = T[(i + d + T.length) % T.length]; n.focus(); ouvrir(n); }}
          }});
        }});
        var h = document.getElementById('t-' + location.hash.slice(1)); if (T.indexOf(h) >= 0) ouvrir(h, true);
      }})();
      </script>
      <p class="wiki-credit">Ensembles et prix : {wiki.CREDIT}. Les chiffres bougent à chaque patch du jeu.</p>
    </div>
  </div>
</main>

{wiki.pied(liens_pied)}'''
    return wiki.tete(TETE, "Collections Rob Run : ensembles et prix des caisses",
                     f"Les {len(E)} collections de Rob Run : quels objets réunir, combien vaut la caisse (or, épique, normale) et ce que tu gagnes par rapport à la revente à l'unité.") + corps


def generer(racine, TETE, nav, liens_pied, finaliser):
    objets = json.loads((racine / "data/mf-objets.json").read_text(encoding="utf-8"))["items"]
    E = ensembles(objets)
    d = racine / "collections"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(TETE, nav, liens_pied, E), "../"), encoding="utf-8")
    return len(E)
