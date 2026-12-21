"""Page « Le jeu en images » : les fiches tutoriel du jeu, réécrites, avec leurs captures."""
import html
import json
import re
import unicodedata

import wiki


def ancre(t):
    t = unicodedata.normalize("NFD", t.lower())
    return re.sub(r"[^a-z0-9]+", "-", "".join(c for c in t if not unicodedata.combining(c))).strip("-")


def charger(racine):
    return json.loads((racine / "data/jeu-en-images.json").read_text(encoding="utf-8"))


def carte(c):
    imgs = "".join(
        f'<img src="../img/jeu/{c["slug"]}-{j}.webp?v=2" width="772" height="498" alt="{html.escape("Rob Run, " + c["titre"]) if i == 0 else ""}" loading="lazy" decoding="async">'
        for i, j in enumerate(c.get("imgs") or range(1, c.get("n", 3) + 1)))
    lien = f'<a class="jcard__more" href="../{c["lien"]}">En savoir plus<span class="sr-only"> : {html.escape(c["titre"])}</span></a>' if c.get("lien") else ""
    return f'''<article class="jcard" id="{c["slug"]}">
          <div class="jcard__imgs jcard__imgs--{len(c.get("imgs") or range(c.get("n", 3)))}">{imgs}</div>
          <div class="jcard__txt"><h3>{html.escape(c["titre"])}</h3><p>{html.escape(c["texte"])}</p>{lien}</div>
        </article>'''


def page(racine, TETE, nav, liens_pied):
    data = charger(racine)
    n = sum(len(s["cartes"]) for s in data)
    sommaire = "".join(f'<a class="chip" href="#{ancre(s["section"])}">{html.escape(s["section"])}<span>{len(s["cartes"])}</span></a>' for s in data)
    sections = "".join(f'''
      <section class="jsec" id="{ancre(s["section"])}">
        <h2>{html.escape(s["section"])}</h2>
        <div class="jcards">
        {"".join(carte(c) for c in s["cartes"])}
        </div>
      </section>''' for s in data)
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Le jeu en images</p>
      <h1>Rob Run expliqué en images</h1>
      <p class="t-lead">Les {n} règles que le jeu explique dans ses fiches, réécrites en clair, avec les captures qui vont avec.</p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap">
      <nav class="wiki-tools" aria-label="Thèmes"><div class="chips">{sommaire}</div></nav>
{sections}
      <p class="wiki-credit">Captures tirées des fiches d'aide du jeu Rob Run.</p>
    </div>
  </div>
</main>

{wiki.pied(liens_pied)}'''
    return wiki.tete(TETE, "Rob Run expliqué en images", f"Les règles de Rob Run en {n} fiches illustrées : rôles, police, notoriété, argent, base, véhicules.") + corps


def generer(racine, TETE, nav, liens_pied, finaliser):
    d = racine / "jeu-en-images"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(racine, TETE, nav, liens_pied), "../"), encoding="utf-8")
    return d / "index.html"
