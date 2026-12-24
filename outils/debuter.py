"""Débuter en 5 minutes : les points clés des guides, en six étapes illustrées."""
import wiki
from build import ancre

ETAPES = [
    ("Pars du motel de Lenny", "carte-globale-1", "La carte globale : le motel de Lenny, Looty Bay et ta future base",
     ["Tu commences avec <b>0 $</b>. L'ordinateur de Lenny vend l'<b>équipement de base</b>, mais seulement contre du liquide.",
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
    ("Sache ce que tu risques", "arrestation-1", "Le bouton pour se rendre",
     ["Criminel tué : tu perds <b>ton équipement et ton sac</b>.",
      "Arrêté ou rendu (touche A) : tu perds <b>le sac seulement</b>.",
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


# suite de la page : (titre, contenu). Uniquement des règles déjà vérifiées dans les guides.
SUITE = [
    ("Ta première heure, dans l'ordre", """<ol class="steps">
          <li><strong>Reste d'abord au motel de Lenny.</strong> C'est une zone sûre : personne ne peut te tirer dessus. Tu commences avec 0 $, donc tu ne peux rien acheter : regarde son ordinateur pour repérer les prix.</li>
          <li><strong>Entre à Looty Bay en citoyen.</strong> Tu n'as pas d'arme, mais les soins sont gratuits et tu ne perds rien en mourant. Profites-en pour apprendre les rues.</li>
          <li><strong>Choisis une petite cible.</strong> Une maison ou un petit commerce, proche d'une sortie. La <a class="wlink" href="../carte/">carte de Looty Bay</a> montre les coffres et les caméras.</li>
          <li><strong>Mets ton masque et ne braque qu'un seul endroit.</strong> Sans crochet, contente-toi de ce qui s'ouvre à la main. Ne casse pas les vitres et tiens le vendeur en joue au lieu de le tuer.</li>
          <li><strong>Pars dès que ton sac contient un objet de valeur.</strong> Roule jusqu'à la limite de la zone : le compteur en haut de l'écran donne la distance qui reste.</li>
          <li><strong>Vends au receleur</strong> et ramasse ton argent tout de suite.</li>
          <li><strong>Recommence.</strong> Ton premier objectif est la parcelle de niveau 1 : 150 000 $ en tout.</li></ol>"""),
    ("Les premiers prix à connaître", """<div class="table-scroll"><table class="bat-table"><thead><tr><th scope="col">Achat</th><th scope="col">Prix</th><th scope="col">À quoi ça sert</th></tr></thead><tbody>
          <tr><th scope="row"><a class="wlink" href="../wiki/lockpick.html">Crochet</a></th><td class="t-mono">5 000 $ de recherche, puis 99 $ pièce</td><td>Ouvrir portes et conteneurs sans alarme</td></tr>
          <tr><th scope="row"><a class="wlink" href="../wiki/dp-9-mk1.html">DP-9 Mk1</a></th><td class="t-mono">300 $</td><td>La première arme, chargeur de 14</td></tr>
          <tr><th scope="row"><a class="wlink" href="../wiki/police-radio-police-radio-1.html">Radio de police</a></th><td class="t-mono">1 000 $ environ</td><td>Voir les patrouilles proches sur la carte</td></tr>
          <tr><th scope="row"><a class="wlink" href="../wiki/cb45-mk1.html">CB45 Mk1</a></th><td class="t-mono">3 780 $</td><td>Un chargeur de 25</td></tr>
          <tr><th scope="row">Parcelle de niveau 1</th><td class="t-mono">50 000 $ de recherche, puis 100 000 $</td><td>Avoir ta maison et blanchir ton argent</td></tr></tbody></table></div>
          <p>Ce sont des prix de base : vérifie toujours l'écran d'achat.</p>"""),
    ("Jouer seul, à deux ou à trois ?", """<p><strong>Seul</strong>, c'est plus risqué mais mieux payé : en mode mixte, tu démarres au niveau 5 de notoriété, donc tes objets se vendent plus cher. <strong>À deux</strong>, tu démarres au niveau 2. <strong>À trois</strong>, c'est le maximum pour un groupe. Tout le groupe prend le même rôle, et un coéquipier peut te relever quand tu es K.O.</p>
          <p>Pour débuter, le groupe est plus confortable : quelqu'un surveille pendant que tu fouilles. Le guide <a class="wlink" href="../guides/groupe-clan.html">Groupe et clan</a> explique comment inviter un ami.</p>"""),
    ("Criminel ou policier pour commencer ?", """<p><strong>Policier</strong> est un rôle peu risqué pour découvrir les armes et la ville : l'équipement et la voiture sont gratuits, et tes affaires te sont rendues après le service. En échange, tu gagnes bien moins qu'un braqueur.</p>
          <p><strong>Criminel</strong> est le rôle qui fait avancer ta partie, mais n'emporte que ce que tu acceptes de perdre. Plus de détails dans <a class="wlink" href="../guides/police-prison.html">Police et prison</a>.</p>"""),
    ("Mettre ton argent et ton butin à l'abri", """<p>L'argent liquide et le sac peuvent se perdre, le compte en banque non. Ouvre un compte à la banque de Looty Bay. Sans maison, Lenny blanchit ton liquide contre une commission. Avec une maison, le <strong>bureau de blanchiment</strong> le verse petit à petit sur ton compte, même quand tu es hors ligne.</p>
          <p>Au wipe, le compte en banque est vidé comme le reste, et tes biens sont convertis en années de peine. <a class="wlink" href="../wipe/">Voir quand ton serveur est remis à zéro</a>.</p>"""),
    ("Un policier te coince : que faire ?", """<p>Rends-toi avec la <strong>touche A</strong>. Tu perds le contenu de ton sac, mais tu gardes ton équipement. Si tu te bats et que tu meurs, tu perds les deux. Une fois arrêté, tu peux aussi proposer un pot-de-vin depuis ton compte en banque pour tout garder.</p>"""),
    ("Les erreurs qui coûtent cher au début", """<ul class="db-points">
          <li><b>Quitter le jeu en ville avec le masque.</b> Ton personnage meurt et tu perds tout.</li>
          <li><b>Rester après les 40 minutes.</b> Les fédéraux arrivent et prennent ton équipement et tes objets.</li>
          <li><b>Laisser l'argent sur le comptoir du receleur.</b> Un autre joueur peut le prendre.</li>
          <li><b>Commencer par la banque ou la galerie d'art.</b> Ce sont les cibles les plus risquées : garde-les pour un groupe équipé.</li>
          <li><b>Tuer des civils.</b> Ton niveau de recherche monte, et au niveau 10 ta position est montrée à toute la ville.</li>
          <li><b>Lancer une longue recherche juste avant le wipe.</b> Elle sera perdue.</li></ul>"""),
    ("Les mots du jeu en une ligne", """<dl class="db-mots">
          <div><dt>Receleur</dt><dd>Il rachète les objets volés contre du liquide.</dd></div>
          <div><dt>Contrebandier</dt><dd>Il rachète les cargaisons à son fourgon.</dd></div>
          <div><dt>Notoriété</dt><dd>Elle monte quand tu braques. Plus elle est haute, mieux tu vends.</dd></div>
          <div><dt>Autorité</dt><dd>Ta peine de prison totale. C'est le seul niveau du jeu et tu le gardes au wipe.</dd></div>
          <div><dt>Parcelle</dt><dd>Un terrain que tu loues dans une colonie pour poser ta maison.</dd></div>
          <div><dt>Wipe</dt><dd>La remise à zéro du serveur, 7 jours après son ouverture.</dd></div></dl>"""),
]


def page(TETE, nav, liens_pied):
    blocs = []
    for i, (titre, img, alt, points, (lien, slug)) in enumerate(ETAPES, 1):
        if img is None:
            roles = "".join(f'''<li class="db-role"><img src="../img/jeu/{im}.webp" width="772" height="498" alt="{r} dans Rob Run" loading="lazy">
              <h3>{r}</h3><p>{t}</p></li>''' for r, im, t in ROLES)
            corps = f'''<p class="db-p">Le rôle se choisit <b>à chaque entrée à Looty Bay</b>. Une fois criminel, tu le restes jusqu'à ce que tu quittes la ville.</p>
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
    suite = chr(10).join(f'        <section id="{ancre(t)}"><h2>{t}</h2>{c}</section>' for t, c in SUITE)
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Débuter en 5 minutes</p>
      <h1>Débuter dans Rob Run en 5 minutes</h1>
      <p class="t-lead">Les six choses à savoir avant ta première partie, puis ta première heure pas à pas.</p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap db">
{chr(10).join(blocs)}
      <article class="guide-article db-suite">
{suite}
      </article>
      <section class="db-fin">
        <h2>Ne joue pas seul</h2>
        <p>Un groupe, c'est 3 joueurs sur le même serveur. Sur le Discord, clique sur <b>Créer mon groupe</b> et donne ton numéro de serveur (touche Échap) : ton annonce part avec un bouton Rejoindre et un vocal pour ton équipe.</p>
        <div class="db-fin__btns"><a class="btn btn--primary" href="https://discord.gg/Tfgf46ymF5">Rejoindre le Discord</a>
        <a class="btn btn--ghost" href="../guides/premiers-pas.html">Lire le guide complet</a></div>
      </section>
    </div>
  </div>
</main>

{wiki.pied(liens_pied)}'''
    return wiki.tete(TETE, "Débuter dans Rob Run en 5 minutes",
                     "Rob Run pour débutant : les rôles, ton premier braquage, les premiers prix, où mettre ton argent, seul ou en groupe et les erreurs à éviter.") + corps


def generer(racine, TETE, nav, liens_pied, finaliser):
    d = racine / "debuter"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(TETE, nav, liens_pied), "../"), encoding="utf-8")
