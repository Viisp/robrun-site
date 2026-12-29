"""Passe finale pour les moteurs de recherche : adresse canonique, image de partage absolue,
fil d'Ariane en données structurées, sitemap.xml et robots.txt."""
import datetime
import hashlib
import html
import json
import re

import cartes_discord
import pubs
import roulette

BASE = "https://robrun-exe.fr/"


MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()


def en_francais(iso):
    a, m, j = map(int, iso.split("-"))
    return f"{'1er' if j == 1 else j} {MOIS[m - 1]} {a}"


def url_de(racine, f):
    rel = f.relative_to(racine).as_posix()
    if rel == "index.html":
        return BASE
    if rel.endswith("/index.html"):
        return BASE + rel[: -len("index.html")]
    return BASE + rel


def ariane(s, url):
    m = re.search(r'<p class="crumb[^"]*">(.*?)</p>', s, re.S)
    if not m:
        return ""
    items, pos = [], 1
    for lien in re.finditer(r'<a href="([^"]+)">([^<]+)</a>|/\s*([^/<]+?)\s*(?=/|$)', m.group(1)):
        nom = (lien.group(2) or lien.group(3) or "").strip()
        if not nom:
            continue
        cible = url if lien.group(3) else re.sub(r"[^/]+/\.\./", "", url.rsplit("/", 1)[0] + "/" + lien.group(1)).replace("/./", "/")
        cible = re.sub(r"index\.html$", "", cible)
        items.append({"@type": "ListItem", "position": pos, "name": html.unescape(nom), "item": cible})
        pos += 1
    if len(items) < 2:
        return ""
    return json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}, ensure_ascii=False)


def article(s, url, date):
    """Données structurées des guides : titre, résumé, image et vraie date de mise à jour."""
    def meta(prop):
        m = re.search(r'<meta (?:property|name)="' + prop + r'" content="([^"]*)"', s)
        return html.unescape(m.group(1)) if m else ""
    titre = html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S).group(1)))
    qui = {"@type": "Organization", "name": "RobRun.exe", "url": BASE}
    return json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": f"{titre} : guide Rob Run", "description": meta("description"),
                       "image": BASE + re.sub(r"^(?:\.\./|https://robrun-exe\.fr/)", "", meta("og:image")), "dateModified": date, "inLanguage": "fr",
                       "mainEntityOfPage": url, "author": qui, "publisher": qui}, ensure_ascii=False)


def passer(racine):
    pages = [racine / "index.html", racine / "404.html"] + sorted(racine.glob("guides/*.html")) + sorted(racine.glob("wiki/*.html")) + sorted(racine.glob("batiments/*.html")) \
        + [racine / "patch-notes/index.html", racine / "livraisons/index.html", racine / "jeu-en-images/index.html", racine / "carte/index.html", racine / "revente/index.html", racine / "collections/index.html", racine / "planificateur/index.html", racine / "debuter/index.html", racine / "wipe/index.html", racine / "peine/index.html", racine / "decodeurs/index.html", racine / "duel/index.html", racine / "viseurs/index.html", racine / "live/index.html", *([racine / "roulette/index.html"] if roulette.ACTIVE else []), racine / "confidentialite/index.html"]
    aujourdhui = datetime.date.today().isoformat()
    vers = {n: hashlib.md5((racine / "assets" / n).read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:8] for n in ("site.css", "wiki.css", "wiki.js", "livraisons.js", "site.js", "carte.js", "revente.js", "wipe.js", "calculateurs.js", "duel.js", "viseurs.js", "live.js", "roulette.js", "roulette.css", "compte.js", "joueurs.js", "accueil.css")}
    reglages = pubs.reglages(racine)
    v_soutien = hashlib.md5((racine / "assets/soutien.js").read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:8]
    pubs.ads_txt(racine, reglages)
    plan = []
    # date de dernier vrai changement : seulement quand le contenu de la page bouge, pas à chaque construction
    f_dates = racine / "outils/dates.json"
    dates = json.loads(f_dates.read_text(encoding="utf-8")) if f_dates.exists() else {}
    for f in pages:
        if not f.exists():
            continue
        s = f.read_text(encoding="utf-8")
        if 'http-equiv="refresh"' in s:  # ancienne adresse redirigée
            continue
        url = url_de(racine, f)
        rel = f.relative_to(racine).as_posix()
        dossier = rel.split("/")[0]  # page ouverte marquée dans le menu
        for cls in ("nav__link", "mi"):
            s = s.replace(f'<a class="{cls}" href="../{dossier}/"', f'<a class="{cls}" aria-current="page" href="../{dossier}/"') if rel == f"{dossier}/index.html" else s
        s = pubs.poser(s, rel, {"client": ""}, "")  # la date de la page ne dépend pas des pubs
        corps = re.sub(r"\?v=[0-9a-f]+", "", s[s.find("<main"):s.find("</main>")] + re.search(r"<title>.*?</title>", s, re.S).group(0))
        if f.parent.name == "guides":  # un guide ne change de date que si son texte change
            corps = re.sub(r"<[^>]+>", "", re.search(r'<p class="t-lead">.*?</p>', s, re.S).group(0)
                           + s[s.find('<article class="guide-article'):s.find('<p class="guide-source">')])
        empreinte = hashlib.md5(corps.encode()).hexdigest()[:10]
        if dates.get(rel, [""])[0] != empreinte:
            dates[rel] = [empreinte, aujourdhui]
        s = re.sub(r"<!--DATE-->.*?<!--/DATE-->", lambda _: f'<!--DATE--><time datetime="{dates[rel][1]}">{en_francais(dates[rel][1])}</time><!--/DATE-->', s)
        s = re.sub(r'\n<link rel="canonical"[^>]*>|\n<meta property="og:url"[^>]*>|\n<script type="application/ld\+json" data-seo>.*?</script>|\n<script id="discord:component-embed"[^>]*>.*?</script>', "", s, flags=re.S)
        tete = f'\n<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">'
        if f.name == "index.html" and f.parent == racine:
            tete += '\n<script type="application/ld+json" data-seo>' + json.dumps({
                "@context": "https://schema.org", "@type": "WebSite", "name": "RobRun.exe", "url": BASE, "inLanguage": "fr",
                "description": "Le guide Rob Run en français : guides, objets, livraisons et patch notes."}, ensure_ascii=False) + "</script>"
        else:
            ld = ariane(s, url)
            if ld:
                tete += f'\n<script type="application/ld+json" data-seo>{ld}</script>'
            if f.parent.name == "guides":
                tete += f'\n<script type="application/ld+json" data-seo>{article(s, url, dates[rel][1])}</script>'
        s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + tete, 1)
        s = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")(?:\.\./)?(?!https?:)([^"]+)"', lambda m: m.group(1) + BASE + m.group(2) + '"', s)
        s = s.replace("</head>", cartes_discord.carte(s, rel, url) + "</head>", 1)
        for n, v in vers.items():
            s = re.sub(r'(assets/' + re.escape(n) + r')(\?v=[0-9a-f]+)?"', lambda m, v=v: m.group(1) + '?v=' + v + '"', s)
        s = pubs.poser(s, rel, reglages, v_soutien)
        f.write_text(s, encoding="utf-8")
        if f.name != "404.html":
            plan.append(f"  <url><loc>{url}</loc><lastmod>{dates[rel][1]}</lastmod></url>")
    f_dates.write_text(json.dumps(dates, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    (racine / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                        + "\n".join(plan) + "\n</urlset>\n", encoding="utf-8")
    (racine / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    return len(plan)
