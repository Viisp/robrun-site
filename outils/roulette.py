"""Page /roulette/ : la roulette de Looty Bay, avec de l'argent fictif gardé dans le navigateur.

100 000 $ au départ ; à sec, 100 000 $ de nouveau 24 h plus tard. Règles et animation dans assets/roulette.js
(tests : node outils/test_roulette.mjs), habillage dans assets/roulette.css. Jetons : icônes du jeu (img/objets/roulette_chip_*).
"""
import wiki

ROUGES = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
JETONS = (1, 5, 25, 50, 100)
GAINS = [  # mise, cases, nombre de numéros couverts
    ("Rouge, noir, pair, impair, 1 à 18, 19 à 36", "Les six cases du bas", 18), ("Douzaine ou colonne", "1 à 12, ou une ligne entière", 12),
    ("Deux rangées", "Bord du tapis, entre deux rangées", 6), ("Carré", "Croisement de quatre numéros", 4),
    ("Rangée", "Bord du tapis, sous trois numéros", 3), ("À cheval", "Ligne entre deux numéros", 2), ("Un numéro", "Le milieu d'une case", 1),
]


def tapis():
    nums = "".join(
        f'<button type="button" class="{"r" if n in ROUGES else "n"}" data-pos="n{n}" style="--c:{(n - 1) // 3};--r:{2 - (n - 1) % 3}" aria-label="{n} {"rouge" if n in ROUGES else "noir"}"><span>{n}</span></button>'
        for n in range(1, 37))
    cols = "".join(f'<button type="button" class="rl-col" data-pos="c{k}" style="--r:{3 - k}" aria-label="{nom} colonne"><span>2 : 1</span></button>'
                   for k, nom in ((3, "3e"), (2, "2e"), (1, "1re")))
    douz = "".join(f'<button type="button" data-pos="d{k}"><span>{nom} 12</span></button>' for k, nom in ((1, "1re"), (2, "2e"), (3, "3e")))
    chances = "".join(f'<button type="button" data-pos="{p}"{a}>{c}</button>' for p, a, c in (
        ("manque", "", "<span>1 - 18</span>"), ("pair", "", "<span>Pair</span>"), ("noir", ' aria-label="Noir"', '<span class="rl-losange n"></span>'),
        ("rouge", ' aria-label="Rouge"', '<span class="rl-losange r"></span>'), ("impair", "", "<span>Impair</span>"), ("passe", "", "<span>19 - 36</span>")))
    return (f'<div class="rl-table" role="group" aria-label="Tapis de roulette"><button type="button" class="rl-zero" data-pos="n0" aria-label="0"><span>0</span></button>'
            f'<div class="rl-nums">{nums}<div class="rl-couche" aria-hidden="true"></div></div><div class="rl-cols">{cols}</div>'
            f'<div class="rl-douz">{douz}</div><div class="rl-chances">{chances}</div></div>')


def page(TETE, nav, liens_pied, discord):
    jetons = "".join(f'<button type="button" data-jeton="{k * 1000}" aria-pressed="false" aria-label="Jeton de {k} 000 $"><img src="../img/objets/roulette_chip_{k}.webp" width="122" height="98" alt=""><span>{k}k</span></button>' for k in JETONS)
    gains = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{36 // n} fois</td><td>{n / 37 * 100:.1f}'.replace(".", ",") + " %</td></tr>" for a, b, n in GAINS)
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head rl-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Roulette</p>
      <h1>La roulette de Looty Bay</h1>
      <p class="t-lead">La table du jeu, avec de l'argent fictif. Tu commences avec 100 000 $. Si tu perds tout, reviens 24 h plus tard : la maison te les redonne.</p>
    </div>
  </header>
  <div class="rl-corps">
    <div class="wrap">
      <div class="rl-compte" data-compte data-etat="">
        <div data-dehors><p><b>Le premier du mois gagne 10 €, dès 30 joueurs.</b> Connecte-toi pour entrer au classement. Ton compte démarre à 100 000 $.</p><button type="button" class="btn btn--primary" data-connecter><span>Se connecter avec Discord</span></button></div>
        <div data-dedans hidden><span data-tete></span><p><b data-pseudo></b><span data-rang></span></p><button type="button" class="rl-lien" data-deconnecter>Se déconnecter</button></div>
      </div>
      <div class="rl" data-roulette data-img="../img/objets/" data-sons="../assets/sons/">
        <div class="rl-feutre">
          <button type="button" class="rl-roue" aria-label="Roue : clique pendant qu'elle tourne pour passer l'animation" tabindex="-1"><canvas width="1100" height="984" aria-hidden="true"></canvas><span class="rl-badge" hidden></span></button>
          <div class="rl-plan">{tapis()}</div>
          <div class="rl-bas"><p class="rl-info" role="status">Choisis un jeton, puis clique sur le tapis.</p><ol class="rl-hist" aria-label="Derniers numéros sortis"></ol><button type="button" class="rl-son" data-son aria-label="Son" aria-pressed="true"><svg viewBox="0 0 20 20" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8v4h3l4 3.5v-11L6 8z"/><path class="on" d="M13 7.5a3.5 3.5 0 0 1 0 5M15.3 5a7 7 0 0 1 0 10"/><path class="off" d="M13.2 8l4 4M17.2 8l-4 4"/></svg></button><button type="button" class="rl-son rl-plein" data-plein aria-label="Plein écran" aria-pressed="false" title="Plein écran (F)"><svg viewBox="0 0 20 20" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path class="off" d="M3 7V3h4M13 3h4v4M17 13v4h-4M7 17H3v-4"/><path class="on" d="M7 3v4H3M17 7h-4V3M13 17v-4h4M3 13h4v4"/></svg></button></div>
          <div class="rl-pause" hidden>
            <h2>Plus un jeton</h2>
            <p>La maison te redonne 100 000 $ dans</p>
            <p class="rl-chrono" data-retour>24:00:00</p>
            <p>Reviens <span data-heure>demain</span>.</p>
            <a class="btn btn--primary" href="{discord}"><span>Passer sur le Discord en attendant</span></a>
          </div>
        </div>
        <div class="rl-bord">
          <dl class="rl-argent"><div><dt>Ton argent</dt><dd data-solde>100 000 $</dd></div><div><dt>Mise totale</dt><dd data-mise>0 $</dd></div></dl>
          <div class="rl-jetons" role="group" aria-label="Valeur du jeton">{jetons}</div>
          <div class="rl-actions"><button type="button" data-annuler disabled>Annuler</button><button type="button" data-effacer disabled>Effacer</button><button type="button" data-remiser disabled>Remiser</button><button type="button" class="rl-go" data-lancer disabled>Lancer la bille</button></div>
        </div>
      </div>
      <p class="rl-stats">Lancers joués : <b data-lancers>0</b> · Plus gros gain : <b data-record>aucun</b></p>
      <section class="rl-classement" data-classement aria-labelledby="t-classement">
        <div class="rl-classement__tete"><h2 id="t-classement">Classement du mois</h2><p data-fin>Tout le monde repart à 100 000 $ le 1er de chaque mois.</p></div>
        <div class="rl-prix"><p><b>10 € pour le premier à la fin du mois</b><span data-prix>Il faut au moins 30 joueurs.</span></p><progress data-jauge max="30" value="0" aria-label="Joueurs ce mois-ci, sur 30"></progress></div>
        <div class="rl-colonnes" aria-hidden="true"><span>Joueur</span><span class="rl-gain">Plus gros gain</span><span class="rl-solde">Argent</span></div>
        <ol hidden></ol>
        <p data-vide>Chargement du classement…</p>
        <p class="rl-petit" data-precedent hidden></p>
        <details class="rl-regles"><summary>Règles du concours</summary>
          <ul>
            <li>C'est gratuit : il suffit de se connecter avec Discord et de lancer la bille au moins une fois dans le mois.</li>
            <li>Le premier est celui qui a le plus d'argent fictif le dernier jour du mois à minuit, heure de Paris. En cas d'égalité, le plus gros gain départage.</li>
            <li>Les 10 € sont versés seulement si au moins 30 joueurs ont lancé la bille dans le mois. Sinon, il n'y a pas de prix ce mois-là.</li>
            <li>Le prix est réservé aux plus de 18 ans. Un seul compte par personne : les doublons et les robots sont exclus. Viisp et le staff ne peuvent pas gagner.</li>
            <li>Le staff peut offrir de l'argent fictif pendant un événement. Le joueur reste au classement, mais il est hors concours pour les 10 € de ce mois-là : le prix va au premier qui n'a rien reçu.</li>
            <li>Viisp vérifie le résultat, puis contacte le gagnant sur <a class="link" href="{discord}">le Discord</a> et paie les 10 €. Sans réponse sous 14 jours, le prix est perdu.</li>
            <li>Tous les comptes ont exactement les mêmes chances au tirage. L'argent du jeu ne s'achète pas et ne s'échange pas.</li>
            <li>Concours organisé par Viisp. Ni Discord ni Kefir n'y participent.</li>
          </ul>
        </details>
        <p class="rl-petit">En te connectant, ton pseudo et ton avatar Discord deviennent visibles ici. <a class="link" href="../confidentialite/">Ce que le site garde</a> <button type="button" class="rl-lien" data-supprimer hidden>Supprimer mon compte</button></p>
      </section>
      <div class="rl-suite">
        <section aria-labelledby="t-gains">
          <h2 id="t-gains">Ce que rapporte chaque mise</h2>
          <table class="rl-gains"><thead><tr><th scope="col">Mise</th><th scope="col">Où poser le jeton</th><th scope="col">Rapporte</th><th scope="col">Chances à une vraie table</th></tr></thead><tbody>{gains}</tbody></table>
        </section>
        <section aria-labelledby="t-regles">
          <h2 id="t-regles">Bon à savoir</h2>
          <p>Le gain comprend ta mise : 5 000 $ sur un numéro gagnant rendent 180 000 $. Le 0 fait perdre toutes les mises qui ne le couvrent pas.</p>
          <p>Tu peux miser jusqu'à 200 000 $ au même endroit. Pendant que la bille tourne, clique sur la roue pour aller directement au résultat.</p>
          <dl class="rl-touches">
            <div><dt>Clic gauche</dt><dd>Poser le jeton choisi</dd></div>
            <div><dt>Clic droit</dt><dd>Retirer la mise. Maintenu, il retire tout ce que tu survoles</dd></div>
            <div><dt>Clic droit dans le vide</dt><dd>Annuler le dernier geste</dd></div>
            <div><dt><kbd>1</kbd> à <kbd>5</kbd></dt><dd>Choisir le jeton</dd></div>
            <div><dt><kbd>Espace</kbd></dt><dd>Lancer la bille, puis passer l'animation</dd></div>
            <div><dt><kbd>F</kbd></dt><dd>Passer en plein écran</dd></div>
            <div><dt><kbd>Z</kbd> <kbd>X</kbd> <kbd>R</kbd></dt><dd>Annuler, tout effacer, remiser ou doubler</dd></div>
          </dl>
          <p>Sans compte, ton argent reste dans ce navigateur. Pour la roulette dans le jeu, regarde <a class="link" href="../jeu-en-images/#roulette">la fiche en images</a>.</p>
          <p class="rl-note">Cet argent est fictif : il ne s'achète pas et ne se retire pas. Dans la vraie vie, jouer comporte des risques : endettement, isolement, dépendance. Pour être aidé, appelle le 09 74 75 13 13 (Joueurs Info Service, appel non surtaxé).</p>
        </section>
      </div>
      <p class="wiki-credit">Icônes des jetons : {wiki.CREDIT}. Roue et tapis dessinés pour le site. Sons : Mixkit et Kenney.</p>
    </div>
  </div>
</main>

{wiki.pied(liens_pied, '<script src="../assets/compte.js" defer></script>\n<script src="../assets/roulette.js" defer></script>' + chr(10))}'''
    tete = wiki.tete(TETE, "Roulette Rob Run gratuite : joue avec de l'argent fictif",
                     "La roulette de Rob Run dans ton navigateur : les vrais jetons du jeu, 100 000 $ fictifs au départ, et 100 000 $ de nouveau après 24 h si tu perds tout.", img="s-casino")
    return tete.replace("</head>", '<link rel="stylesheet" href="../assets/roulette.css">\n</head>', 1) + corps


def generer(racine, TETE, nav, liens_pied, finaliser, discord):
    d = racine / "roulette"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(TETE, nav, liens_pied, discord), "../"), encoding="utf-8")
