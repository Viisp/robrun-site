"""Construit les pages du site à partir de data/guides.json.

- guides/<slug>.html : une page par guide
- index.html : remplace la barre de navigation et le pied de page entre les marqueurs <!--NAV--> et <!--FOOT-->

Lancer : python outils/build.py
"""
import html
import json
import re
from pathlib import Path

import roulette

RACINE = Path(__file__).resolve().parent.parent
DISCORD = "https://discord.gg/Tfgf46ymF5"
X = "https://x.com/RobRun_exe"
TIKTOK = "https://www.tiktok.com/@robrun_exe"
MAJ = (RACINE / "data/maj.txt").read_text(encoding="utf-8").strip()  # écrit par metaforge.py quand les données changent
CARTE_ROULETTE = '''            <a class="menu-card span-3" href="{p}roulette/">
              <div class="panel"><img class="frame__img" src="{p}img/s-casino.webp" alt="" loading="lazy"></div>
              <span class="t-card">Roulette</span>
              <span class="t-small muted">100 000 $ fictifs pour jouer</span>
            </a>'''
CARTE_DISCORD = f'''            <a class="menu-card span-3" href="{DISCORD}">
              <div class="panel"><img class="frame__img" src="{{p}}img/s-labo.webp" alt="" loading="lazy"></div>
              <span class="t-card">Trouver un groupe</span>
              <span class="t-small muted">Sur le Discord RobRun.exe</span>
            </a>'''
LIEN_ROULETTE = '''      <div class="nav__item"><a class="nav__link" href="{p}roulette/"><img class="nav__jeton" src="{p}img/objets/roulette_chip_50.webp" alt="" width="24" height="19">Roulette</a></div>
'''
ALTS = {
    "s-bijouterie": "Braquage d'une bijouterie, le vendeur tenu en joue",
    "s-fusillade": "Des policiers en fusillade derrière leurs voitures",
    "s-prison": "La cour de la prison, un détenu tatoué au premier plan",
    "s-labo": "Un groupe de trois joueurs dans un garage avec un laboratoire",
    "s-poursuite": "Course-poursuite entre la police et une voiture noire en ville",
    "s-casino": "Des joueurs autour de la roulette du casino",
    "s-maison": "Un joueur devant sa maison et le plan de parcelle",
    "s-carte": "La carte des États et des districts autour de Looty Bay",
    "looty-bay": "Une voiture garée dans une rue de Looty Bay, entre palmiers et immeubles",
    "nouveau-serveur": "Bandeau en jeu : nouveau serveur disponible, Hidden Creek",
    "colonie-abri": "Un joueur devant sa voiture sous l'abri d'une colonie dans le désert",
    "maison-base": "Un joueur dans la cuisine de sa maison, sa base dans une colonie",
    "coucher-soleil": "Deux voitures soulèvent la poussière dans le désert au coucher du soleil",
    "police-poursuite": "Une voiture de police bloque un suspect dans une avenue de Looty Bay",
    "braquage-burgers": "Un joueur masqué entre dans un fast-food pour le braquer",
    "banque-foret": "Un joueur pose le foret sur la porte de la chambre forte de la banque",
    "desert-mesas": "Une voiture roule dans le désert, entre de grandes mesas rouges",
}
GUIDES = json.loads((RACINE / "data/guides.json").read_text(encoding="utf-8"))
X_SVG = (RACINE / "assets/icons/x.svg").read_text(encoding="utf-8").strip()
TT_SVG = (RACINE / "assets/icons/tiktok.svg").read_text(encoding="utf-8").strip()
DC_SVG = (RACINE / "assets/icons/discord.svg").read_text(encoding="utf-8").strip()


def svg(code, label):
    code = re.sub(r"<\?xml[^>]*>", "", code)
    code = re.sub(r'fill="#[0-9a-fA-F]{3,6}"', 'fill="currentColor"', code)
    if "fill=" not in code.split(">", 1)[0]:
        code = code.replace("<svg", '<svg fill="currentColor"', 1)
    return re.sub(r"<svg", f'<svg aria-hidden="true" focusable="false"', code, count=1).replace(f'aria-label="{label}"', "")


def ancre(texte):
    t = texte.lower()
    for a, b in (("àâä", "a"), ("éèêë", "e"), ("îï", "i"), ("ôö", "o"), ("ùûü", "u"), ("ç", "c")):
        for c in a:
            t = t.replace(c, b)
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:48]


def nav(p):
    """p : préfixe vers la racine ('' ou '../')."""
    liens = "\n".join(
        f'              <a href="{p}guides/{g["slug"]}.html">{html.escape(g["titre"])}<span>{len(g["questions"])} questions</span></a>'
        for g in GUIDES[:3]
    )
    liens2 = "\n".join(
        f'              <a href="{p}guides/{g["slug"]}.html">{html.escape(g["titre"])}<span>{len(g["questions"])} questions</span></a>'
        for g in GUIDES[3:6]
    )
    liens3 = "\n".join(
        f'              <a href="{p}guides/{g["slug"]}.html">{html.escape(g["titre"])}<span>{len(g["questions"])} questions</span></a>'
        for g in GUIDES[6:]
    )
    accueil = "#top" if not p else f"{p}index.html"
    return f'''<header class="nav nav--centre">
  <div class="wrap nav__bar">
    <a class="skip-link" href="#top">Aller au contenu</a>
    <a class="nav__logo" href="{accueil}"><img class="logo-mask" src="{p}img/masque.png" width="40" height="14" alt="">RobRun.exe</a>
    <a class="nav__live" href="{p}wipe/" data-live-mini hidden title="Joueurs connectés sur Steam (ROB RUN Status)"><span class="live__point" aria-hidden="true"></span><b class="t-mono">0</b><span class="nav__live-l"> en jeu</span></a>
    <nav class="nav__links" aria-label="Principal">
      <div class="nav__item">
        <a class="nav__link" href="{p}index.html#guides">Guides <svg class="chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 4.5l3 3 3-3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></a>
        <div class="nav__menu">
          <div class="wrap grid">
            <div class="menu-col span-3">
              <p class="t-label">Bien démarrer</p>
              <a href="{p}debuter/">Débuter en 5 minutes<span>Les points clés, en images</span></a>
{liens}
            </div>
            <div class="menu-col span-3">
              <p class="t-label">Progresser</p>
{liens2}
            </div>
            <div class="menu-col span-3">
              <p class="t-label">Aller plus loin</p>
{liens3}
            </div>
            <a class="menu-card span-3 start-10" href="{p}jeu-en-images/">
              <div class="panel"><img class="frame__img" src="{p}img/jeu/trois-roles-3.webp" alt="" loading="lazy"></div>
              <span class="t-card">Le jeu en images</span>
              <span class="t-small muted">Toutes les règles, fiche par fiche</span>
            </a>
          </div>
        </div>
      </div>
      <div class="nav__item">
        <a class="nav__link" href="{p}wiki/">Outils <svg class="chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 4.5l3 3 3-3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></a>
        <div class="nav__menu">
          <div class="wrap grid">
            <div class="menu-col span-3">
              <p class="t-label">Préparer un braquage</p>
              <a class="mi" href="{p}carte/"><span class="tile tile--r5"><img src="{p}img/objets/vip_key_3.webp" alt="" width="36" height="36" loading="lazy"></span><b>Carte de Looty Bay</b><span>Les lieux et leurs loots</span></a>
              <a class="mi" href="{p}batiments/"><span class="tile tile--r5"><img src="{p}img/objets/home_3.webp" alt="" width="36" height="36" loading="lazy"></span><b>Bâtiments à braquer</b><span>Clés, alarmes, cachettes</span></a>
              <a class="mi" href="{p}planificateur/"><span class="tile tile--r5"><img src="{p}img/objets/backpack_4.webp" alt="" width="36" height="36" loading="lazy"></span><b>Planificateur de braquage</b><span>Ta session, ton sac</span></a>
              <a class="mi" href="{p}decodeurs/"><span class="tile tile--r5"><img src="{p}img/objets/decoder_3.webp" alt="" width="36" height="36" loading="lazy"></span><b>Décodeurs</b><span>Défense et fusibles</span></a>
            </div>
            <div class="menu-col span-3">
              <p class="t-label">Objets et argent</p>
              <a class="mi" href="{p}wiki/"><span class="tile tile--r4"><img src="{p}img/objets/phone_4.webp" alt="" width="36" height="36" loading="lazy"></span><b>Objets</b><span>481 fiches</span></a>
              <a class="mi" href="{p}wiki/armes.html"><span class="tile tile--r5"><img src="{p}img/objets/drm14_m1.webp" alt="" width="36" height="36" loading="lazy"></span><b>Armes</b><span>Dégâts, cadence, prix</span></a>
              <a class="mi" href="{p}duel/"><span class="tile tile--r4"><img src="{p}img/objets/rc556_m1.webp" alt="" width="36" height="36" loading="lazy"></span><b>Duel d'armes</b><span>Laquelle gagne, à quelle distance</span></a>
              <a class="mi" href="{p}viseurs/"><span class="tile tile--r5"><svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 12h6M15 12h6M12 3v6M12 15v6"/></svg></span><b>Viseurs</b><span>Crée le tien, copie un code</span></a>
              <a class="mi" href="{p}revente/"><span class="tile tile--r2"><img src="{p}img/objets/cash_1.webp" alt="" width="36" height="36" loading="lazy"></span><b>Revente</b><span>Avec ta notoriété</span></a>
              <a class="mi" href="{p}collections/"><span class="tile tile--r5"><img src="{p}img/objets/blade_5.webp" alt="" width="36" height="36" loading="lazy"></span><b>Collections</b><span>Jusqu'à 500 000 $ la caisse</span></a>
            </div>
            <div class="menu-col span-3">
              <p class="t-label">Suivre sa partie</p>
              <a class="mi" href="{p}wipe/"><span class="tile tile--r4"><img src="{p}img/objets/watch_4.webp" alt="" width="36" height="36" loading="lazy"></span><b>Quand wipe mon serveur ?</b><span>Compte à rebours</span></a>
              <a class="mi" href="{p}livraisons/"><span class="tile tile--r4"><img src="{p}img/objets/cargo_manifest_2_cumulative.webp" alt="" width="36" height="36" loading="lazy"></span><b>Livraisons</b><span>Ce qu'il faut débloquer</span></a>
              <a class="mi" href="{p}peine/"><span class="tile tile--r4"><img src="{p}img/objets/fluffy_cuffs_1.webp" alt="" width="36" height="36" loading="lazy"></span><b>Peine de prison</b><span>Tes années au wipe</span></a>
              <a class="mi" href="{p}patch-notes/"><span class="tile tile--r1"><img src="{p}img/objets/picture_fake_1.webp" alt="" width="36" height="36" loading="lazy"></span><b>Patch notes</b><span>Traduites en français</span></a>
            </div>
{CARTE_ROULETTE.format(p=p) if roulette.ACTIVE else CARTE_DISCORD.format(p=p)}
          </div>
        </div>
      </div>
      <div class="nav__item"><a class="nav__link" href="{p}carte/">Carte</a></div>
      <div class="nav__item"><a class="nav__link" href="{p}wipe/">Wipes</a></div>
{LIEN_ROULETTE.format(p=p) if roulette.ACTIVE else ""}      <div class="nav__item nav__item--large"><a class="nav__link" href="{p}patch-notes/">Patch notes</a></div>
      <div class="nav__item nav__item--large"><a class="nav__link" href="{p}live/">Live<span class="nav__stream" data-stream hidden><span class="nav__stream-p" aria-hidden="true"></span><span class="sr-only">, en direct</span></span></a></div>
    </nav>
    <div class="nav__actions">
      <button class="nav__search" type="button" data-search aria-label="Rechercher sur le site" aria-keyshortcuts="/"><svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M13 13l4 4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg><span class="nav__search-l">Rechercher</span><kbd>/</kbd></button>
      <a class="nav__link nav__x" href="{TIKTOK}" aria-label="RobRun.exe sur TikTok">{svg(TT_SVG, "TikTok")}</a>
      <a class="nav__link nav__x" href="{X}" aria-label="RobRun.exe sur X">{svg(X_SVG, "X")}</a>
      <a class="btn btn--primary" href="{DISCORD}"><span>Rejoindre<span class="nav-long"> le Discord</span></span></a>
    </div>
    <button class="nav__toggle" type="button" aria-expanded="false" aria-label="Menu">
      <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M2 5h14M2 13h14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
    </button>
  </div>
</header>'''


def liens_pied(p):
    a = "".join(f'<li><a href="{p}guides/{g["slug"]}.html">{html.escape(g["titre"])}</a></li>' for g in GUIDES[:4])
    b = "".join(f'<li><a href="{p}guides/{g["slug"]}.html">{html.escape(g["titre"])}</a></li>' for g in GUIDES[4:])
    return f'''    <div class="closing__links">
      <div class="grid">
        <div class="span-4 stack-4">
          <a class="nav__logo" href="{p}index.html"><img class="logo-mask" src="{p}img/masque.png" width="40" height="14" alt="">RobRun.exe</a>
          <p class="footer__lede">Le guide Rob Run des joueurs francophones. Site de fans, non officiel.</p>
        </div>
        <div class="span-2 footer__col"><h2>Bien démarrer</h2><ul>{a}</ul></div>
        <div class="span-2 footer__col"><h2>Progresser</h2><ul>{b}</ul></div>
        <div class="span-2 footer__col"><h2>Outils</h2><ul><li><a href="{p}wiki/">Objets</a></li><li><a href="{p}wiki/armes.html">Armes</a></li><li><a href="{p}duel/">Duel d'armes</a></li><li><a href="{p}viseurs/">Viseurs</a></li><li><a href="{p}carte/">Carte de Looty Bay</a></li><li><a href="{p}revente/">Calculateur de revente</a></li><li><a href="{p}collections/">Collections</a></li><li><a href="{p}jeu-en-images/">Le jeu en images</a></li><li><a href="{p}livraisons/">Livraisons</a></li><li><a href="{p}patch-notes/">Patch notes</a></li><li><a href="{p}wipe/">Quand wipe mon serveur ?</a></li>{f'<li><a href="{p}roulette/">Roulette</a></li>' if roulette.ACTIVE else ""}<li><a href="{p}live/">Live de Viisp</a></li><li><a href="{p}index.html#faq">FAQ</a></li></ul></div>
        <div class="span-2 footer__col"><h2>Communauté</h2><ul><li><a href="{DISCORD}">Discord</a></li><li><a href="{TIKTOK}">TikTok (@robrun_exe)</a></li><li><a href="{X}">X (@RobRun_exe)</a></li></ul></div>
      </div>
      <div class="footer__legal">
        <span>&copy; 2026 RobRun.exe · <a href="{p}confidentialite/">Confidentialité</a></span>
        <div class="socials"><a href="{DISCORD}" aria-label="Discord">{svg(DC_SVG, "Discord")}</a><a href="{TIKTOK}" aria-label="TikTok">{svg(TT_SVG, "TikTok")}</a><a href="{X}" aria-label="X">{svg(X_SVG, "X")}</a></div>
        <span class="credits">Captures officielles © Kefir (page Steam de ROB RUN) et de nos parties. Objets, armes et livraisons : <a href="https://metaforge.app/rob-run">MetaForge</a>. Données vérifiées chaque jour, dernier changement le {MAJ}.</span>
      </div>
    </div>'''


TETE = '''<!doctype html>
<html lang="fr" data-type="software" data-radius="soft" data-buttons="solid" data-motion>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{titre} : guide Rob Run en français | RobRun.exe</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="article">
<meta property="og:title" content="{titre} : guide Rob Run en français">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="../img/{img}.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@RobRun_exe">
<link rel="icon" href="../favicon.png" type="image/png">
<meta name="theme-color" content="#171513">
<meta name="site-kind" content="gaming">
<meta name="page-type" content="software">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Mona+Sans:wdth,wght@75..125,400..600&family=Geist+Mono:wght@400..500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/system.css?v=179762">
<link rel="stylesheet" href="../assets/ui/cards.css">
<link rel="stylesheet" href="../assets/motion/motion.css">
<link rel="stylesheet" href="../assets/layout/layout.css">
<link rel="stylesheet" href="../assets/icons/icon.css">
<link rel="stylesheet" href="../assets/palette.css">
<link rel="stylesheet" href="../assets/site.css">
<link rel="stylesheet" href="../assets/wiki.css">
</head>
<body>
'''


def etapes(t):
    """'1. A 2. B 3. C' devient une liste numérotée."""
    morceaux = re.split(r"(?:^|\s)(\d)\. ", t)
    if len(morceaux) < 5 or morceaux[1] != "1":
        return f"<p>{t}</p>"
    intro = morceaux[0].strip()
    items = "".join(f"<li>{morceaux[k + 1].strip()}</li>" for k in range(1, len(morceaux) - 1, 2))
    return (f"<p>{intro}</p>" if intro else "") + f"<ol class=\"steps\">{items}</ol>"


def page_guide(i, g):
    prev_g, next_g = GUIDES[i - 1], GUIDES[(i + 1) % len(GUIDES)]
    sommaire = "".join(f'<li><a href="#{ancre(q["q"])}">{html.escape(q["q"])}</a></li>' for q in g["questions"])
    sections = "\n".join(
        f'        <section id="{ancre(q["q"])}"><h2>{html.escape(q["q"])}</h2>{etapes(q["r"])}</section>'
        for q in g["questions"]
    )
    desc = f'{g["intro"]} {len(g["questions"])} réponses courtes, tenues à jour.'
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap grid grid--middle">
      <div class="span-6">
        <p class="crumb t-small"><a href="../index.html#guides">Guides</a> / {html.escape(g["titre"])}</p>
        <h1>{html.escape(g["titre"])}</h1>
        <p class="t-lead">{html.escape(g["intro"])}</p>
        <p class="meta">{len(g["questions"])} questions · mis à jour le <!--DATE--><!--/DATE--></p>
      </div>
      <div class="span-5 start-8">
        <div class="guide-photo"><img src="../img/{g["img"]}.jpg" alt="{html.escape(ALTS[g["img"]])}" fetchpriority="high"></div>
      </div>
    </div>
  </header>

  <div class="guide-body">
    <div class="wrap grid grid--top">
      <aside class="guide-aside span-3">
        <nav aria-label="Sur cette page"><p class="t-label muted">Sur cette page</p><ol>{sommaire}</ol></nav>
        <div class="ask">
          <p>Une question qui n'est pas ici&nbsp;? Pose-la dans le salon support du Discord, un joueur te répond.</p>
          <a class="btn btn--primary" href="{DISCORD}">Rejoindre le Discord</a>
          <p class="dc-live" data-discord-live hidden></p>
        </div>
      </aside>
      <article class="guide-article span-8 start-5">
{sections}
        <p class="guide-source">Le jeu est en accès anticipé&nbsp;: les chiffres peuvent changer à chaque mise à jour.{g.get("source", "")}</p>
        <nav class="pager" aria-label="Autres guides">
          <a href="{prev_g["slug"]}.html"><span>Guide précédent</span>{html.escape(prev_g["titre"])}</a>
          <a href="{next_g["slug"]}.html"><span>Guide suivant</span>{html.escape(next_g["titre"])}</a>
        </nav>
      </article>
    </div>
  </div>
</main>

<footer class="footer footer--dark" id="contact">
  <div class="wrap">
{liens_pied("../")}
  </div>
</footer>
<script type="module" src="../assets/system.js"></script>
<script src="../assets/joueurs.js" defer></script>
<script type="module" src="../assets/motion/motion.js"></script>
</body>
</html>
'''
    import wiki
    tete = TETE.format(titre=html.escape(g["titre"]), desc=html.escape(wiki.resumer(desc)), img=g["img"])
    # titre pour Google : propre à chaque guide (champ « seo »), avec le nom du site s'il reste de la place
    seo = g["seo"] + (" | RobRun.exe" if len(g["seo"]) <= 47 else "")
    tete = tete.replace(f'<title>{html.escape(g["titre"])} : guide Rob Run en français | RobRun.exe</title>', f"<title>{html.escape(seo, quote=False)}</title>")
    tete = tete.replace(f'content="{html.escape(g["titre"])} : guide Rob Run en français"', f'content="{html.escape(g["seo"])}"')
    return tete + corps


MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()


def date_fr(ts):
    import datetime
    d = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc)
    return f"{d.day} {MOIS[d.month - 1]} {d.year}"


def notes():
    brut = RACINE / "data/patchnotes.json"
    if not brut.exists():
        return []
    fr = json.loads((RACINE / "data/patchnotes-fr.json").read_text(encoding="utf-8"))
    sortie = []
    for n in json.loads(brut.read_text(encoding="utf-8")):
        t = fr.get(n["gid"])
        sortie.append({**n, "titre": t["titre"] if t else n["titre"], "html": t["html"] if t else n["html"], "fr": bool(t)})
    # Notes sorties sur le Discord du studio avant Steam, ajoutées à la main. Quand Steam publie la même annonce
    # (reconnue à son mot « repere »), on ne garde que son lien : même gid, donc même adresse et pas de second message du bot.
    avance = RACINE / "data/patchnotes-avance.json"
    for a in json.loads(avance.read_text(encoding="utf-8")) if avance.exists() else []:
        steam = next((n for n in sortie if a["repere"] in n["html"] and abs(n["date"] - a["date"]) < 7 * 86400), None)
        if steam:
            sortie.remove(steam)
        sortie.append({**a, "url": steam["url"] if steam else a["url"], "fr": True})
    return sorted(sortie, key=lambda n: n["date"], reverse=True)


def page_notes(liste):
    articles = "\n".join(f'''        <article class="note" id="maj-{n["gid"]}">
          <div class="note__date"><time datetime="{__import__("datetime").datetime.fromtimestamp(n["date"], __import__("datetime").timezone.utc).date()}">{date_fr(n["date"])}</time>{"" if i else '<span class="note__new">Dernière</span>'}</div>
          <div class="note__body">
            {"" if i else '<img class="note__img" src="../img/patch-notes/banniere.webp" width="1200" height="675" alt="Bannière de mise à jour de Rob Run">'}
            <h2>{html.escape(n["titre"])}</h2>
            {"" if n["fr"] else '<p class="note__lang">Texte original en anglais, traduction à venir.</p>'}
            {n["html"]}
            <p class="note__src">{f'<a class="link" href="{html.escape(n["url"])}">Annonce officielle sur Steam</a>' if n["url"] else "Annonce du studio sur Discord"}</p>
          </div>
        </article>''' for i, n in enumerate(liste))
    desc = "Les mises à jour officielles de Rob Run, traduites en français et ajoutées chaque jour."
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head notes-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Patch notes</p>
      <h1>Patch notes de Rob Run</h1>
      <p class="t-lead">Les mises à jour officielles du studio Kefir, traduites en français. La page se met à jour toute seule chaque jour.</p>
      <p class="meta">{len(liste)} mises à jour · dernière le {date_fr(liste[0]["date"]) if liste else "—"} · <a class="link" href="https://x.com/ROBRUNGame">@ROBRUNGame sur X</a></p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap notes">
        <article class="note" id="futures-saisons">
          <div class="note__date"><span>Annoncé en jeu</span><span class="note__new">À venir</span></div>
          <div class="note__body">
            <h2>Dans les futures saisons</h2>
            <p>Ce que les développeurs prévoient d'ajouter, d'après l'écran « Dans les futures saisons » du jeu (version 0.7.3). Aucune date n'est donnée.</p>
            <ul>
              <li>Table d'armes</li>
              <li>Investissements</li>
              <li>Gardes de transport de fonds</li>
              <li>Avion</li>
              <li>Métiers civils</li>
              <li>Journaliste</li>
              <li>Défense de la base</li>
              <li>Lance-grenades</li>
              <li>Laboratoire</li>
            </ul>
            <p>Les développeurs disent aussi vouloir ajouter des activités et des parcours de progression à chaque wipe, revoir l'équilibre et suivre les retours des joueurs.</p>
          </div>
        </article>
{articles}
    </div>
  </div>
</main>

<footer class="footer footer--dark" id="contact">
  <div class="wrap">
{liens_pied("../")}
  </div>
</footer>
<script type="module" src="../assets/system.js"></script>
<script src="../assets/joueurs.js" defer></script>
<script type="module" src="../assets/motion/motion.js"></script>
</body>
</html>
'''
    tete = TETE.replace("{titre} : guide Rob Run en français", "{titre}").format(titre="Patch notes de Rob Run en français", desc=desc, img="s-carte")
    return tete + corps


def finaliser(s, prefixe, slug=None):
    """Images en WebP avec leurs dimensions (pas de saut de mise en page), guide en cours marqué."""
    from PIL import Image

    def img(m):
        tag = m.group(0)
        src = re.search(r'src="([^"]+)"', tag).group(1)
        nom = src[len(prefixe):] if src.startswith(prefixe) else src
        if not nom.startswith("img/"):
            return tag
        webp = re.sub(r"\.(jpg|png)$", ".webp", nom)
        if (RACINE / webp).exists():
            tag = tag.replace(f'src="{src}"', f'src="{prefixe}{webp}"')
            nom = webp
        if "width=" not in tag:
            w, h = Image.open(RACINE / nom).size
            tag = tag.replace("<img ", f'<img width="{w}" height="{h}" ', 1)
        # grande image du haut : une version légère pour les téléphones
        petits = [(w, nom.replace(".webp", f"-{w}.webp")) for w in (800, 1200)]
        petits = [(w, n) for w, n in petits if n != nom and (RACINE / n).exists()]
        if petits and "srcset" not in tag and ("fetchpriority" in tag or "frame__img" in tag):
            jeu = ", ".join([f"{prefixe}{n} {w}w" for w, n in petits] + [f"{prefixe}{nom} {Image.open(RACINE / nom).width}w"])
            tag = tag.replace("<img ", f'<img srcset="{jeu}" sizes="(max-width: 1023px) 100vw, 50vw" ', 1)
        return tag

    s = re.sub(r"<img [^>]*>", img, s)
    if slug:
        s = s.replace(f'<a href="{prefixe}guides/{slug}.html"', f'<a aria-current="page" href="{prefixe}guides/{slug}.html"')
    if 'gc.zgo.at/count.js' not in s:
        s = s.replace('</body>', '<script data-goatcounter="https://viisp.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>\n</body>', 1)
    if f'src="{prefixe}assets/site.js' not in s:
        s = s.replace("</body>", f'<script src="{prefixe}assets/site.js" defer></script>' + "\n</body>", 1)
    return s


def main():
    (RACINE / "guides").mkdir(exist_ok=True)
    for i, g in enumerate(GUIDES):
        import wiki as _w
        (RACINE / "guides" / f'{g["slug"]}.html').write_text(finaliser(_w.lier_guide(page_guide(i, g), RACINE), "../", g["slug"]), encoding="utf-8")
    liste = notes()
    (RACINE / "patch-notes").mkdir(exist_ok=True)
    (RACINE / "patch-notes/index.html").write_text(finaliser(page_notes(liste), "../", None).replace('<a class="nav__link" href="../patch-notes/"', '<a class="nav__link" aria-current="page" href="../patch-notes/"'), encoding="utf-8")
    import wiki
    import partage
    wiki.RACINE = RACINE
    print(partage.tout(RACINE, wiki.charger()[0], wiki.RARETES, wiki.prix), "images de partage")
    nb = wiki.generer(RACINE, TETE, nav, liens_pied, finaliser)
    import jeu
    jeu.generer(RACINE, TETE, nav, liens_pied, finaliser)
    import batiments
    print(len(batiments.generer(RACINE, TETE, nav, liens_pied, finaliser)), "bâtiments")
    import debuter
    debuter.generer(RACINE, TETE, nav, liens_pied, finaliser)
    import wipe
    wipe.generer(RACINE, TETE, nav, liens_pied, finaliser)
    import live
    live.generer(RACINE, TETE, nav, liens_pied, finaliser, DISCORD, TIKTOK)
    import calculateurs
    calculateurs.generer(RACINE, TETE, nav, liens_pied, finaliser)
    import planificateur
    print(planificateur.generer(RACINE, TETE, nav, liens_pied, finaliser), "bâtiments dans le planificateur")
    import ensembles
    print(ensembles.generer(RACINE, TETE, nav, liens_pied, finaliser), "collections")
    import confidentialite
    confidentialite.generer(RACINE, TETE, nav, liens_pied, finaliser, DISCORD)
    roulette.generer(RACINE, TETE, nav, liens_pied, finaliser, DISCORD)
    import revente
    print(revente.generer(RACINE, TETE, nav, liens_pied, finaliser), "objets dans le calculateur")
    import duel
    print(duel.generer(RACINE, TETE, nav, liens_pied, finaliser), "armes dans le duel")
    import viseurs
    print(viseurs.generer(RACINE, TETE, nav, liens_pied, finaliser, DISCORD), "viseurs")
    import carte
    print(carte.generer(RACINE, TETE, nav, liens_pied, finaliser), "lieux sur la carte")
    for page, lien in (("wiki", "../wiki/"), ("livraisons", "../livraisons/")):
        f = RACINE / page / "index.html"
        f.write_text(f.read_text(encoding="utf-8").replace(f'<a class="nav__link" href="{lien}"', f'<a class="nav__link" aria-current="page" href="{lien}"'), encoding="utf-8")
    print(nb, "fiches d'objets")
    import verifier
    idx = RACINE / "index.html"
    s = idx.read_text(encoding="utf-8")
    s = re.sub(r"<!--NAV-->.*?<!--/NAV-->", lambda _: "<!--NAV-->\n" + nav("") + "\n<!--/NAV-->", s, flags=re.S)
    s = re.sub(r"<!--FOOT-->.*?<!--/FOOT-->", lambda _: "<!--FOOT-->\n" + liens_pied("") + "\n    <!--/FOOT-->", s, flags=re.S)
    if liste:
        s = re.sub(r"<!--NOTE-->.*?<!--/NOTE-->", lambda _: f"<!--NOTE-->{derniere_note(liste[0])}<!--/NOTE-->", s, flags=re.S)
        s = re.sub(r"<!--MAJ-->.*?<!--/MAJ-->", lambda _: f'<!--MAJ--><a class="link" href="patch-notes/">{date_fr(liste[0]["date"])}</a><!--/MAJ-->', s, flags=re.S)
        s = re.sub(r"<!--MAJD-->.*?<!--/MAJD-->", lambda _: f'<!--MAJD-->{date_fr(liste[0]["date"])}<!--/MAJD-->', s, flags=re.S)
    for g in GUIDES:  # liste des guides : le nombre de questions de chacun
        s = re.sub(rf'(<li><a href="guides/{g["slug"]}\.html"><b>.*?<i>)\d+ questions', rf'\g<1>{len(g["questions"])} questions', s)
    s = verifier.nombres(s)  # objets, lieux et guides : les vrais nombres, jamais écrits à la main
    idx.write_text(finaliser(s, ""), encoding="utf-8")
    page_404()
    import recherche
    print(recherche.generer(RACINE), "entrées dans la recherche")
    import bot_flux
    bot_flux.generer()  # objet du jour et patch notes pour le bot Discord
    import x_kit
    x_kit.cartes_du_jour()  # cartes du tweet : toujours le même objet que le bot
    import seo
    print(seo.passer(RACINE), "pages dans le sitemap")
    print(f"{len(GUIDES)} guides, index mis à jour")


def derniere_note(n):
    """Accueil : la dernière mise à jour, avec ses trois premiers points."""
    points = [" ".join(re.sub(r"<[^>]+>", "", x).split()) for x in re.findall(r"<li>(.*?)</li>", n["html"], re.S)]
    reste = len(points) - 3
    suite = f"Lire les {len(points)} changements" if reste > 0 else "Lire la mise à jour"
    return (f'<div class="ac-note__t"><p class="muted">{date_fr(n["date"])}</p><h2 id="note-h">{html.escape(n["titre"])}</h2>'
            f'<a class="link" href="patch-notes/">{suite}</a></div><ul class="ac-note__l">' + "".join(f"<li>{x}</li>" for x in points[:3]) + "</ul>")


def page_404():
    """Servie par GitHub Pages à n'importe quelle profondeur : chemins absolus."""
    corps = f'''{nav("/")}

<main id="top">
  <div class="wrap notfound">
    <p class="t-label">Erreur 404</p>
    <h1>Cette page s'est fait braquer</h1>
    <p class="t-lead">Elle n'existe pas ou plus. Reprends depuis l'accueil ou cherche un objet.</p>
    <div class="acts"><a class="btn btn--primary" href="/"><span>Retour à l'accueil</span></a><a class="btn btn--secondary" href="/wiki/"><span>Tous les objets</span></a></div>
  </div>
</main>

<footer class="footer footer--dark" id="contact">
  <div class="wrap">
{liens_pied("/")}
  </div>
</footer>
<script type="module" src="/assets/system.js"></script>
<script src="/assets/joueurs.js" defer></script>
<script type="module" src="/assets/motion/motion.js"></script>
<script src="/assets/site.js" defer></script>
</body>
</html>
'''
    t = TETE.replace("{titre} : guide Rob Run en français", "{titre}").format(titre="Page introuvable", desc="Cette page n'existe pas.", img="s-carte")
    t = t.replace('href="../', 'href="/').replace('content="../', 'content="/').replace('<meta name="description"', '<meta name="robots" content="noindex">' + chr(10) + '<meta name="description"')
    (RACINE / "404.html").write_text(t + corps, encoding="utf-8")


if __name__ == "__main__":
    main()
