"""Page /viseurs/ : générateur de codes de viseur, galerie à copier, partage avec un compte Discord.

Les viseurs du site sont dans data/viseurs.json (un code relevé en jeu, ou des réglages que `coder` transforme en code).
Le dessin et le générateur sont dans assets/viseurs.js, ceux des joueurs dans la base (viseurs_publies)."""
import base64
import html
import json

import wiki

FORMES = ["Cercle", "Deux traits", "Croix", "Cadre", "Triangle", "T"]
COULEURS = [("Blanc", "#eeebe5"), ("Vert-jaune", "#c6fb33"), ("Jaune", "#ffcb3d"), ("Rouge clair", "#ff4848"), ("Orange", "#ff9635"),
            ("Turquoise", "#75ffda"), ("Violet", "#e376ff"), ("Bleu", "#00a7ea"), ("Vert", "#69f836"), ("Rouge", "#e83330")]
ICONES = ['<circle cx="12" cy="12" r="7"/>', '<path d="M4 12h5M15 12h5"/>', '<path d="M4 12h5M15 12h5M12 4v5M12 15v5"/>', '<path d="M6 9v6M18 9v6M9 6h6M9 18h6"/>',
          '<path d="M12 15v5M5.1 8l4.3 2.5M18.9 8l-4.3 2.5"/>', '<path d="M4 12h5M15 12h5M12 15v5"/>']
BASE = [6, 100, 60, 20, 5, 20, 2, 0, 10, 100, 100, 7, 5, 0, 1, 1, 3, 100, 0, 3]


def fermer(o):
    v = 1
    for q in o:
        v = (v * 31 + q) & 255
    return "TPC1-" + base64.b64encode(bytes(o) + bytes([v])).decode()


def coder(v):
    """Les mêmes places que dans assets/viseurs.js."""
    if "code" in v:
        o = base64.b64decode(v["code"][5:])
        assert fermer(list(o[:20])) == v["code"], v["nom"]
        return v["code"]
    o = BASE[:]
    o[6], o[2], o[3], o[4], o[5], o[8] = v["forme"], round(v.get("long", 6) * 10), round(v["ep"] * 10), v["ecart"], round(v["point"] * 10), round(v.get("contour", 1) * 10)
    o[7], o[12] = v.get("trait", 0), v.get("couleur", 0)
    o[0] = 6 if v["point"] else 4  # 2 = point, 4 = contour
    o[5] = o[5] or 20
    return fermer(o)


def curseur(cle, nom, mini, maxi, pas):
    return f'<label class="vi-regle"><span>{nom}</span><output></output><input type="range" data-r="{cle}" min="{mini}" max="{maxi}" step="{pas}"></label>'


def couleurs(cle, nom):
    return f'<div class="vi-couleurs"><p id="vi-c-{cle}">{nom}</p><div role="radiogroup" aria-labelledby="vi-c-{cle}">' + "".join(
        f'<button type="button" role="radio" aria-checked="false" data-couleur="{cle}" value="{i}" aria-label="{n}" title="{n}" style="--c:{c}"></button>' for i, (n, c) in enumerate(COULEURS)) + "</div></div>"


def coche(cle, nom):
    return f'<label class="vi-coche"><input type="checkbox" data-c="{cle}"><span>{nom}</span></label>'


def page(liste, TETE, nav, liens_pied, discord):
    formes = "".join(f'<button type="button" class="vi-forme" data-forme="{i}" aria-pressed="false"><svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">{ICONES[i]}</svg>{n}</button>' for i, n in enumerate(FORMES))
    filtres = [("tous", "Tous"), ("joueurs", "Joueurs"), ("2", "Croix"), ("0", "Cercle"), ("3", "Cadre"), ("4", "Triangle"), ("5", "T"), ("1", "Deux traits"), ("point", "Point seul")]
    chips = "".join(f'<button type="button" class="chip" data-filtre="{k}" aria-pressed="{str(k == "tous").lower()}">{n}</button>' for k, n in filtres)
    cartes = "".join(f'<li class="vi-carte" data-code="{c}"><div class="vi-carte__vue"></div><div class="vi-carte__t"><b>{html.escape(n)}</b></div><div class="vi-carte__a"><button type="button" class="btn btn--secondary btn--sm" data-copie aria-label="Copier le code de {html.escape(n)}">Copier</button><button type="button" class="vi-lien" data-modif>Modifier</button></div></li>' for n, c in liste)
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / <a href="../wiki/armes.html">Armes</a> / Viseurs</p>
      <h1>Viseurs Rob Run</h1>
      <p class="t-lead">Crée ton viseur ou prends-en un tout fait, copie le code et colle-le dans le jeu.</p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap vi" id="viseurs">
      <section class="vi-gen" id="vi-gen" aria-labelledby="vi-t1">
        <h2 id="vi-t1">Crée ton viseur</h2>
        <div class="vi-gauche">
          <div class="vi-scene" data-clair="0"><div id="vi-apercu" role="img" aria-label="Aperçu de ton viseur"></div>
            <div class="vi-fonds" role="group" aria-label="Fond de l'aperçu"><button type="button" data-fond="0" aria-pressed="true">Sombre</button><button type="button" data-fond="1" aria-pressed="false">Clair</button></div></div>
          <div class="vi-bas">
          <label class="vi-codel" for="vi-code">Code du viseur</label>
          <div class="vi-code"><input id="vi-code" type="text" spellcheck="false" autocomplete="off" autocapitalize="off" maxlength="40" aria-describedby="vi-info vi-aide"><button type="button" class="btn btn--primary" id="vi-copier">Copier</button></div>
          <p class="vi-info" id="vi-info" role="status"></p>
          <p class="vi-aide" id="vi-aide">Tu as déjà un code&nbsp;? Colle-le ici pour le modifier.</p>
          <form id="vi-partage" class="vi-partage" novalidate>
            <label for="vi-nom">Le montrer aux autres joueurs</label>
            <div class="vi-code"><input id="vi-nom" type="text" maxlength="24" placeholder="Nom du viseur" autocomplete="off"><button type="submit" class="btn btn--secondary" id="vi-envoi">Se connecter avec Discord</button></div>
            <p class="vi-info" id="vi-etat" role="status"></p>
            <p class="vi-aide">Il s'affiche ici et sur notre Discord, avec ton pseudo.</p>
          </form>
          </div>
        </div>
        <div class="vi-droite">
          <div class="vi-formes" role="group" aria-label="Forme">{formes}</div>
          <div class="vi-regles">{curseur("long", "Longueur", 0, 20, 0.5)}{curseur("ep", "Épaisseur", 1, 6, 0.5)}{curseur("ecart", "Écart au centre", 1, 30, 1)}{curseur("taille", "Taille du point", 1, 8, 0.5)}{curseur("cEp", "Épaisseur du contour", 0.5, 3, 0.5)}</div>
          <div class="vi-cases">{coche("point", "Point au centre")}{coche("contour", "Contour noir")}{coche("dyn", "S'écarte quand tu bouges ou tires")}{coche("cible", "Change de couleur sur un ennemi")}</div>
          {couleurs("trait", "Couleur des traits")}
          <div id="vi-cp">{couleurs("point", "Couleur du point")}</div>
          <div id="vi-cc" class="vi-cc" hidden>{couleurs("ennemi", "Couleur sur un ennemi")}</div>
        </div>
      </section>
      <section aria-labelledby="vi-t2">
        <h2 id="vi-t2">Viseurs prêts à copier</h2>
        <div class="chips chips--wrap" role="group" aria-label="Trier par forme">{chips}</div>
        <ul class="vi-grille" id="vi-grille">{cartes}</ul>
        <p class="vi-vide" id="vi-vide" hidden></p>
      </section>
      <section class="du-note"><h2>Mettre un viseur dans Rob Run</h2>
        <p>Dans le jeu, ouvre Paramètres, onglet Crosshair, et descends tout en bas. Colle le code dans «&nbsp;Import Preset&nbsp;», valide avec la coche, puis clique sur «&nbsp;Confirmer&nbsp;». Copie d'abord ton «&nbsp;Current Code&nbsp;» si tu veux pouvoir revenir en arrière.</p>
        <p>Le même endroit te donne le code de ton viseur actuel. Tous les réglages sont expliqués dans <a class="link" href="../guides/objets-vehicules.html#personnaliser-son-viseur">le guide</a>, et les joueurs s'échangent leurs codes sur <a class="link" href="{discord}">le Discord</a>.</p>
      </section>
    </div>
  </div>
</main>

{wiki.pied(liens_pied)}
<script src="../assets/compte.js"></script>
<script src="../assets/viseurs.js"></script>'''
    corps = corps.replace("</body>\n</html>\n\n", "") + "\n</body>\n</html>\n"
    return wiki.tete(TETE, "Viseurs Rob Run : codes et générateur de crosshair",
                     "Crée ton viseur Rob Run avec l'aperçu en direct, ou copie un code de crosshair tout prêt : croix, cercle, point, cadre, triangle et T.", img="partage/viseurs-generateur") + corps


def generer(racine, TETE, nav, liens_pied, finaliser, discord):
    liste = [(v["nom"], coder(v)) for v in json.loads((racine / "data/viseurs.json").read_text(encoding="utf-8"))["viseurs"]]
    codes = [c for _, c in liste]
    assert len(set(codes)) == len(codes), "deux viseurs ont le même code"
    d = racine / "viseurs"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(liste, TETE, nav, liens_pied, discord), "../"), encoding="utf-8")
    return len(liste)
