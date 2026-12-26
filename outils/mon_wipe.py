"""Page /mon-wipe/ : la partie du joueur (serveur, collections à cocher, livraisons du plan), enregistrée avec Discord.

Les données du joueur passent par assets/partie.js (fonctions partie_lire et partie_sauver de la base).
"""
import hashlib
import html
import json
import re

import ensembles
import wiki

TITRES = {"or": "Or", "violet": "Épique", "vert": "Normale"}


def cle(e):
    """Clé stable d'une collection : elle ne change pas si la liste est réordonnée."""
    return hashlib.md5("+".join(o["slug"] for _, o in e["lignes"]).encode()).hexdigest()[:6]


def carte(e):
    k = cle(e)
    objets = "".join(
        f'<li><label class="mw-obj"><input type="checkbox" data-i="{i}">{wiki.tuile(o)}'
        f'<span class="col__nom">{f"<b>{q}×</b> " if q > 1 else ""}{html.escape(o["name"])}</span></label></li>' for i, (q, o) in enumerate(e["lignes"]))
    return f'''<article class="col mw-col" data-col="{k}" data-rang="{e["rang"]}" hidden>
          <ul class="col__objs">{objets}</ul>
          <div class="mw-col__bas"><span data-etat></span><button type="button" class="btn btn--secondary btn--sm" data-vendre hidden><span>Caisse vendue</span></button></div>
        </article>'''


def page(TETE, nav, liens_pied, E, noeuds, bouton):
    r = {k: v[2] for k, v in ensembles.CAISSES.items()}
    onglets = '<button type="button" data-r="cours" aria-pressed="false">En cours <span data-ncours></span></button>' + "".join(
        f'<button type="button" data-r="{k}" aria-pressed="false"><span class="col-pastille col-pastille--r{r[k]}" aria-hidden="true"></span>{t}</button>' for k, t in TITRES.items())
    E = sorted(E, key=lambda e: (list(TITRES).index(e["rang"]), -e["gain"]))
    donnees = json.dumps(noeuds, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    corps = f'''{nav("../")}

<main id="top">
  <div class="col-page mw" id="mw">
    <div class="wrap">
      <h1>Mon wipe</h1>
      <section class="mw-entree" data-dehors>
        <p class="t-lead">Ta partie au même endroit, sur ton PC et ton téléphone.</p>
        <ul>
          <li><b>Ton serveur</b> avec son compte à rebours</li>
          <li><b>Tes collections</b> : coche les objets que tu as déjà</li>
          <li><b>Tes livraisons</b> : ce qu'il reste à débloquer, et pour combien</li>
        </ul>
        {bouton}
        <p class="t-small muted">Les autres joueurs ne voient pas ce que tu coches. <a class="link" href="../confidentialite/">Ce que le site garde</a></p>
      </section>
      <p class="mw-msg" data-msg role="status"></p>
      <div data-dedans hidden>
        <div class="mw-haut">
        <section class="mw-serveur" aria-label="Mon serveur"><div data-serveur></div>
          <form class="wp__form" data-form autocomplete="off" hidden>
            <label class="carte-search"><span class="sr-only">Numéro de ton serveur</span><input type="search" data-num placeholder="Ton serveur, ex. EU-0 2035" maxlength="24"></label>
            <button class="btn btn--primary" type="submit"><span>Suivre</span></button>
          </form>
          <div data-choix></div>
        </section>
        <section><div class="mw-tete"><h2>Mes livraisons</h2><a class="link" href="../livraisons/">Modifier mon plan</a></div>
          <p class="col-info" data-reste></p>
          <ol class="mw-liv" data-liv></ol>
        </section>
        </div>
        <section class="mw-part"><div class="mw-tete"><h2>Mes collections</h2><span class="muted" data-vendues></span></div>
          <div class="col-onglets mw-onglets" role="group" aria-label="Collections affichées">{onglets}</div>
          <p class="col-info" data-info></p>
          <div class="col-grille">
          {"".join(carte(e) for e in E)}
          </div>
        </section>
        <section class="mw-fin"><p class="muted">Connecté avec Discord : <b data-pseudo></b>. <span data-garde></span></p>
          <div data-actions><button type="button" class="link-btn" data-raz>Nouveau wipe, tout décocher</button><button type="button" class="link-btn" data-deconnecter>Se déconnecter</button></div>
          <div class="mw-sur" data-sur hidden><p>Ton serveur, tes objets cochés et tes livraisons débloquées seront effacés. Ton plan de livraisons reste.</p><button type="button" class="btn btn--primary btn--sm" data-oui><span>Oui, tout décocher</span></button><button type="button" class="btn btn--secondary btn--sm" data-non><span>Annuler</span></button></div>
        </section>
      </div>
      <p class="wiki-credit">Collections et livraisons : {wiki.CREDIT}. Serveurs : MetaForge et <a class="link" href="https://robrunstatus.com/">ROB RUN Status</a> (CC BY 4.0).</p>
    </div>
  </div>
</main>
<script type="application/json" id="mw-data">{donnees}</script>

{wiki.pied(liens_pied, "".join(f'<script src="../assets/{f}" defer></script>' + chr(10) for f in ("compte.js", "partie.js", "mon-wipe.js")))}'''
    return wiki.tete(TETE, "Mon wipe : suis ta partie de Rob Run",
                     "Suis ton wipe de Rob Run : compte à rebours de ton serveur, collections à cocher et livraisons à débloquer, enregistrés avec ton compte Discord.", img="partage/mon-wipe") + corps


def generer(racine, TETE, nav, liens_pied, finaliser):
    objets = json.loads((racine / "data/mf-objets.json").read_text(encoding="utf-8"))["items"]
    E = ensembles.ensembles(objets)
    assert len({cle(e) for e in E}) == len(E), "deux collections ont la même clé"
    livr = (racine / "livraisons/index.html").read_text(encoding="utf-8")
    N = json.loads(re.search(r'id="pl-data">(.*?)</script>', livr, re.S)[1])["noeuds"]
    noeuds = [[n["id"], n["nom"], n["ic"], n["r"], n["req"], n["cout"], n["niv"] or 0, n["ans"] or 0] for n in N]
    # même bouton que la roulette
    bouton = re.search(r'<button[^>]*data-connecter>.*?</button>', (racine / "roulette/index.html").read_text(encoding="utf-8"), re.S)[0]
    d = racine / "mon-wipe"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(TETE, nav, liens_pied, E, noeuds, bouton), "../"), encoding="utf-8")
    return len(E)
