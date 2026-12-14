"""Débuter en 5 minutes : les points clés des guides, en six étapes illustrées."""
import wiki

ETAPES = [
    ("Pars du motel de Lenny", "carte-globale-1", "La carte globale : le motel de Lenny, Looty Bay et ta future base",
     ["L'ordinateur de Lenny vend l'<b>équipement de base</b> contre du liquide.",
      "Ensuite, direction <b>Looty Bay</b> depuis la carte globale.",
      "Ton premier but : mettre de côté pour ta <b>parcelle</b>."],
     ("Premiers pas", "premiers-pas")),
    ("Choisis ton rôle en entrant en ville", None, None,
     [], ("Les trois rôles", "premiers-pas")),
    ("Braque, puis sors vivant", "trois-roles-3", "Un criminel masqué remplit son sac dans une salle des coffres",
     ["Mets ton masque : tu passes <b>criminel</b> et tout le monde peut te tirer dessus.",
      "Vole un objet de valeur, puis <b>quitte la ville</b> par une sortie.",
      "Tu as <b>40 minutes</b> par passage. Après, les fédéraux arrivent et un criminel encore en ville perd tout."],
     ("Braquages", "braquages")),
    ("Revends au receleur", "receleur-1", "Le guichet du receleur, où l'on revend le butin",
     ["Le <b>receleur</b> rachète ton butin contre du liquide.",
      "Ramasse ton argent <b>sur le comptoir juste après la vente</b> : sinon on peut te le voler.",
      "Enchaîne les braquages : ta <b>notoriété</b> monte et le receleur paie plus."],
     ("Argent et revente", "argent-revente")),
    ("Sache ce que tu risques", "arrestation-1", "Le bouton pour se rendre, touche Q",
     ["Criminel tué : tu perds <b>ton équipement et ton sac</b>.",
      "Arrêté ou rendu (touche Q) : tu perds <b>le sac seulement</b>.",
      "Citoyen tué : <b>rien</b>. Et ne quitte jamais le jeu en criminel en ville : tu meurs et tu perds tout."],
     ("Police et prison", "police-prison")),
    ("Le wipe ne t'enlève pas tout", "duree-de-peine-1", "L'écran de la durée totale de peine",
     ["Chaque serveur est remis à zéro <b>7 jours après son ouverture</b>.",
      "Tes biens sont convertis en <b>années de peine</b>, c'est-à-dire en autorité.",
      "Tu gardes ta peine, tes tatouages, tes skins, tes B-coins et le premium."],
     ("Wipes et serveurs", "wipes-serveurs")),
]

ROLES = [("Citoyen", "civil-1", "Pas d'armes, soins gratuits, tu ne perds rien en mourant."),
         ("Criminel", "criminel-1", "Masqué, tu peux braquer. Tout le monde peut te tirer dessus."),
         ("Policier", "confiscation-1", "Équipement et voiture gratuits. Tu ne peux tuer que les criminels.")]


def page(TETE, nav, liens_pied):
    blocs = []
    for i, (titre, img, alt, points, (lien, slug)) in enumerate(ETAPES, 1):
        if img is None:
            roles = "".join(f'''<li class="db-role"><img src="../img/jeu/{im}.webp" width="772" height="498" alt="" loading="lazy">
              <h3>{r}</h3><p>{t}</p></li>''' for r, im, t in ROLES)
            corps = f'''<p class="db-p">Le rôle se choisit <b>à chaque entrée à Looty Bay</b>. Tu redeviens citoyen en quittant la ville : enlever ton masque ne suffit pas.</p>
            <ul class="db-roles">{roles}</ul>'''
            visuel = ""
        else:
            corps = '<ul class="db-points">' + "".join(f"<li>{p}</li>" for p in points) + "</ul>"
            visuel = f'<img class="db-img" src="../img/jeu/{img}.webp" width="772" height="498" alt="{alt}" loading="{"eager" if i == 1 else "lazy"}">'
        blocs.append(f'''      <section class="db-etape{" db-etape--large" if img is None else ""}" id="etape-{i}">
        <div class="db-txt">
          <p class="db-num">{i:02d}</p>
          <h2>{titre}</h2>
          {corps}
          <p class="t-small"><a class="link" href="../guides/{slug}.html">Guide {lien.lower() if lien != "Les trois rôles" else "premiers pas"}</a></p>
        </div>
        {visuel}
      </section>''')
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Débuter en 5 minutes</p>
      <h1>Débuter dans Rob Run en 5 minutes</h1>
      <p class="t-lead">Les six choses à savoir avant ta première partie. Le détail est dans les guides.</p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap db">
{chr(10).join(blocs)}
      <section class="db-fin">
        <h2>Ne joue pas seul</h2>
        <p>Un groupe, c'est 3 joueurs sur le même serveur. Sur le Discord, poste ton numéro de serveur (touche Échap, en haut du menu) et trouve ton groupe.</p>
        <div class="db-fin__btns"><a class="btn btn--primary" href="https://discord.gg/Tfgf46ymF5">Rejoindre le Discord</a>
        <a class="btn btn--ghost" href="../guides/premiers-pas.html">Lire le guide complet</a></div>
      </section>
    </div>
  </div>
</main>

{wiki.pied(liens_pied)}'''
    return wiki.tete(TETE, "Débuter dans Rob Run en 5 minutes",
                     "Rob Run pour débutant : le motel de Lenny, les trois rôles, braquer et sortir vivant, revendre, ce que tu perds en mourant et le wipe. Six étapes illustrées.") + corps


def generer(racine, TETE, nav, liens_pied, finaliser):
    d = racine / "debuter"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(TETE, nav, liens_pied), "../"), encoding="utf-8")
