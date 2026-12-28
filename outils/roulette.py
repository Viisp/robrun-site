"""Page /roulette/ : la roulette de Looty Bay, avec de l'argent fictif gardé dans le navigateur.

100 000 $ au début du mois, puis 30 000 $ offerts par jour. Règles et animation dans assets/roulette.js
(tests : node outils/test_roulette.mjs), habillage dans assets/roulette.css. Jetons : icônes du jeu (img/objets/roulette_chip_*).
"""
import wiki

# Retirée du site et de Discord le 28/12/2026 (demande de Tom), sans rien supprimer. Pour la remettre : True ici,
# les morceaux de data/roulette-en-reserve.json à leur place, et ROULETTE = True dans le bot (discord-serveur/bot.py).
ACTIVE = False
# les anciens liens ramènent à l'accueil, et Google oublie la page
FERMEE = '''<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>RobRun.exe</title><meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url=../"></head><body><p><a href="../">Retour à l'accueil</a></p></body></html>
'''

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
    cols = "".join(f'<button type="button" class="rl-col" data-pos="c{k}" style="--r:{3 - k}" aria-label="{nom} colonne, 2 : 1"><span>2 : 1</span></button>'
                   for k, nom in ((3, "3e"), (2, "2e"), (1, "1re")))
    douz = "".join(f'<button type="button" data-pos="d{k}"><span>{nom} 12</span></button>' for k, nom in ((1, "1re"), (2, "2e"), (3, "3e")))
    chances = "".join(f'<button type="button" data-pos="{p}"{a}>{c}</button>' for p, a, c in (
        ("manque", "", "<span>1 - 18</span>"), ("pair", "", "<span>Pair</span>"), ("noir", ' aria-label="Noir"', '<span class="rl-losange n"></span>'),
        ("rouge", ' aria-label="Rouge"', '<span class="rl-losange r"></span>'), ("impair", "", "<span>Impair</span>"), ("passe", "", "<span>19 - 36</span>")))
    return (f'<div class="rl-table" role="group" aria-label="Tapis de roulette"><button type="button" class="rl-zero" data-pos="n0" aria-label="0"><span>0</span></button>'
            f'<div class="rl-nums">{nums}<div class="rl-couche" aria-hidden="true"></div></div><div class="rl-cols">{cols}</div>'
            f'<div class="rl-douz">{douz}</div><div class="rl-chances">{chances}</div></div>')


def page(TETE, nav, liens_pied, discord):
    jetons = "".join(f'<button type="button" data-jeton="{k * 1000}" aria-pressed="false" aria-label="Jeton {k}k, {k} 000 $"><img src="../img/objets/roulette_chip_{k}.webp" width="122" height="98" alt=""><span>{k}k</span></button>' for k in JETONS)
    gains = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{f"{36 // n} fois" if n > 1 else "30 à 500 fois"}</td><td>{n / 37 * 100:.1f}'.replace(".", ",") + " %</td></tr>" for a, b, n in GAINS)
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head rl-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Roulette</p>
      <h1>La roulette de Looty Bay</h1>
      <p class="t-lead">La table du jeu, avec de l'argent fictif. Tu commences le mois avec 100 000 $, et la maison t'en offre 30 000 chaque jour où tu reviens.</p>
    </div>
  </header>
  <div class="rl-corps">
    <div class="wrap">
      <div class="rl-compte" data-compte data-etat="">
        <div data-dehors><p><b>Le premier du classement à la fin du mois gagne 10 €, dès 30 participants.</b> L'argent du jeu est fictif, seuls les 10 € sont réels. Connecte-toi pour entrer au classement. Ton compte démarre à 100&nbsp;000&nbsp;$, puis reçoit 30&nbsp;000&nbsp;$ par jour.</p><button type="button" class="btn rl-discord" data-connecter><svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><path d="M20.317 4.3698a19.7913 19.7913 0 00-4.8851-1.5152.0741.0741 0 00-.0785.0371c-.211.3753-.4447.8648-.6083 1.2495-1.8447-.2762-3.68-.2762-5.4868 0-.1636-.3933-.4058-.8742-.6177-1.2495a.077.077 0 00-.0785-.037 19.7363 19.7363 0 00-4.8852 1.515.0699.0699 0 00-.0321.0277C.5334 9.0458-.319 13.5799.0992 18.0578a.0824.0824 0 00.0312.0561c2.0528 1.5076 4.0413 2.4228 5.9929 3.0294a.0777.0777 0 00.0842-.0276c.4616-.6304.8731-1.2952 1.226-1.9942a.076.076 0 00-.0416-.1057c-.6528-.2476-1.2743-.5495-1.8722-.8923a.077.077 0 01-.0076-.1277c.1258-.0943.2517-.1923.3718-.2914a.0743.0743 0 01.0776-.0105c3.9278 1.7933 8.18 1.7933 12.0614 0a.0739.0739 0 01.0785.0095c.1202.099.246.1981.3728.2924a.077.077 0 01-.0066.1276 12.2986 12.2986 0 01-1.873.8914.0766.0766 0 00-.0407.1067c.3604.698.7719 1.3628 1.225 1.9932a.076.076 0 00.0842.0286c1.961-.6067 3.9495-1.5219 6.0023-3.0294a.077.077 0 00.0313-.0552c.5004-5.177-.8382-9.6739-3.5485-13.6604a.061.061 0 00-.0312-.0286zM8.02 15.3312c-1.1825 0-2.1569-1.0857-2.1569-2.419 0-1.3332.9555-2.4189 2.157-2.4189 1.2108 0 2.1757 1.0952 2.1568 2.419 0 1.3332-.9555 2.4189-2.1569 2.4189zm7.9748 0c-1.1825 0-2.1569-1.0857-2.1569-2.419 0-1.3332.9554-2.4189 2.1569-2.4189 1.2108 0 2.1757 1.0952 2.1568 2.419 0 1.3332-.946 2.4189-2.1568 2.4189Z"/></svg><span>Se connecter avec Discord</span></button></div>
        <div data-dedans hidden><span data-tete></span><p><b data-pseudo></b><span data-rang></span></p><button type="button" class="rl-lien" data-deconnecter>Se déconnecter</button></div>
      </div>
      <div class="rl" data-roulette data-img="../img/objets/" data-sons="../assets/sons/">
        <div class="rl-feutre">
          <button type="button" class="rl-roue" aria-label="Roue : clique pendant qu'elle tourne pour passer l'animation" tabindex="-1"><canvas width="1100" height="984" aria-hidden="true"></canvas><span class="rl-badge" hidden></span><span class="rl-minuteur" data-minuteur aria-hidden="true" hidden><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="43"/><circle cx="50" cy="50" r="43" pathLength="1"/></svg><b></b></span></button>
          <div class="rl-plan">{tapis()}</div>
          <div class="rl-bas"><p class="rl-info" role="status">Choisis un jeton, puis clique sur le tapis.</p><ol class="rl-hist" aria-label="Derniers numéros sortis"></ol><div class="rl-volume"><button type="button" class="rl-son" data-son aria-label="Son" aria-pressed="true"><svg viewBox="0 0 20 20" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8v4h3l4 3.5v-11L6 8z"/><path class="on" d="M13 7.5a3.5 3.5 0 0 1 0 5M15.3 5a7 7 0 0 1 0 10"/><path class="off" d="M13.2 8l4 4M17.2 8l-4 4"/></svg></button><input type="range" min="0" max="100" step="5" value="100" data-volume aria-label="Volume du son"><button type="button" class="rl-son" data-musique aria-label="Musique d'ambiance" aria-pressed="true"><svg viewBox="0 0 20 20" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7.5 15V5l8-1.8V13"/><circle cx="5.5" cy="15" r="2"/><circle cx="13.5" cy="13" r="2"/><path class="off" d="M3 3l14 14"/></svg></button><button type="button" class="rl-son" data-panneau="sons" aria-expanded="false" aria-controls="rl-sons" aria-label="Régler chaque son" title="Régler chaque son"><svg viewBox="0 0 20 20" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M5 3v6M5 13v4M10 3v2M10 9v8M15 3v8M15 15v2"/><circle cx="5" cy="11" r="2"/><circle cx="10" cy="7" r="2"/><circle cx="15" cy="13" r="2"/></svg></button></div><button type="button" class="rl-son rl-plein" data-plein aria-label="Plein écran" aria-pressed="false" title="Plein écran (F)"><svg viewBox="0 0 20 20" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path class="off" d="M3 7V3h4M13 3h4v4M17 13v4h-4M7 17H3v-4"/><path class="on" d="M7 3v4H3M17 7h-4V3M13 17v-4h4M3 13h4v4"/></svg></button></div>
          <div class="rl-commune" data-commune hidden><span class="rl-minuteur rl-minuteur--petit" data-minuteur aria-hidden="true" hidden><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="43"/><circle cx="50" cy="50" r="43" pathLength="1"/></svg><b></b></span></div>
          <ol class="rl-journal" data-journal role="log" aria-label="Arrivées et départs" hidden></ol>
          <ol class="rl-gagnants" data-gagnants aria-live="polite" aria-label="Derniers gagnants"></ol>
          <div class="rl-outils">
            <button type="button" class="rl-rond" data-panneau="favoris" aria-expanded="false" aria-controls="rl-favoris" aria-label="Mises favorites" title="Mises favorites"><svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor" aria-hidden="true"><path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.5 1.2 6.4L12 17.2l-5.7 3.2 1.2-6.4L2.8 9.5l6.4-.8z"/></svg></button>
            <button type="button" class="rl-rond" data-panneau="stats" aria-expanded="false" aria-controls="rl-stats" aria-label="Statistiques des tirages" title="Statistiques des tirages"><svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor" aria-hidden="true"><path d="M4 13h3v7H4zM9 8h3v12H9zM14 11h3v9h-3zM19 4h3v16h-3z"/></svg></button>
            <div class="rl-panneau rl-favoris" id="rl-favoris" hidden>
              <div class="rl-panneau-t"><h2>Mises favorites</h2><button type="button" class="rl-fermer" data-fermer aria-label="Fermer">×</button></div>
              <button type="button" data-garder disabled>Enregistrer la mise</button>
              <ul data-favoris aria-label="Mises enregistrées"></ul>
              <h3>Toutes prêtes, avec le jeton choisi</h3>
              <ul data-annonces></ul>
            </div>
            <div class="rl-panneau rl-sons" id="rl-sons" hidden>
              <div class="rl-panneau-t"><h2>Réglage du son</h2><button type="button" class="rl-fermer" data-fermer aria-label="Fermer">×</button></div>
              <ul><li><label for="rl-v-musique">Musique</label><input type="range" id="rl-v-musique" min="0" max="100" step="5" value="100" data-voie="musique"><output for="rl-v-musique">100 %</output></li><li><label for="rl-v-bille">Bille</label><input type="range" id="rl-v-bille" min="0" max="100" step="5" value="100" data-voie="bille"><output for="rl-v-bille">100 %</output></li><li><label for="rl-v-eclairs">Éclairs</label><input type="range" id="rl-v-eclairs" min="0" max="100" step="5" value="100" data-voie="eclairs"><output for="rl-v-eclairs">100 %</output></li><li><label for="rl-v-jetons">Jetons et gains</label><input type="range" id="rl-v-jetons" min="0" max="100" step="5" value="100" data-voie="jetons"><output for="rl-v-jetons">100 %</output></li><li><label for="rl-v-tic">Compte à rebours</label><input type="range" id="rl-v-tic" min="0" max="100" step="5" value="100" data-voie="tic"><output for="rl-v-tic">100 %</output></li></ul>
            </div>
            <div class="rl-panneau rl-stats" id="rl-stats" hidden>
              <div class="rl-panneau-t"><h2>Statistiques</h2><button type="button" class="rl-fermer" data-fermer aria-label="Fermer">×</button></div>
              <div data-stats></div>
            </div>
          </div>
          <div class="rl-piste" data-piste role="group" aria-label="Piste : la roue à plat, pour miser sur un numéro et ses voisins">
            <div class="rl-piste-d"></div>
            <div class="rl-voisins"><button type="button" data-voisins="1" aria-label="Un voisin de plus">+</button><output data-nbv aria-label="Voisins de chaque côté">2</output><button type="button" data-voisins="-1" aria-label="Un voisin de moins">−</button></div>
          </div>
          <div class="rl-pause" hidden>
            <h2>Plus un jeton</h2>
            <p>La maison t'offre 30 000 $ dans</p>
            <p class="rl-chrono" data-retour>24:00:00</p>
            <p>Reviens <span data-heure>demain</span>.</p>
            <a class="btn btn--primary" href="{discord}"><span>Passer sur le Discord en attendant</span></a>
          </div>
        </div>
        <div class="rl-bord">
          <dl class="rl-argent"><div><dt>Ton argent</dt><dd data-solde>100 000 $</dd></div><div><dt>Mise totale</dt><dd data-mise>0 $</dd></div></dl>
          <div class="rl-jetons" role="group" aria-label="Valeur du jeton">{jetons}</div>
          <div class="rl-actions"><button type="button" class="rl-ico" data-annuler disabled aria-label="Annuler le dernier geste" title="Annuler le dernier geste (Z)"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8.5 5 4 9.5 8.5 14"/><path d="M4 9.5h10a5.5 5.5 0 0 1 0 11h-3"/></svg></button><button type="button" class="rl-ico" data-effacer disabled aria-pressed="false" aria-label="Gomme : enlever un jeton" title="Gomme : enlève un jeton à chaque clic (X). Double-clic : tout effacer"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8.5 20 3.6 15.1a1.8 1.8 0 0 1 0-2.6l8.9-8.9a1.8 1.8 0 0 1 2.6 0l5.3 5.3a1.8 1.8 0 0 1 0 2.6L11.9 20z"/><path d="M8.2 7.9 16.1 15.8M8.5 20H21"/></svg></button><button type="button" data-remiser disabled>Remiser</button><button type="button" class="rl-go" data-lancer disabled>Lancer la bille</button></div>
        </div>
      </div>
      <p class="rl-stats">Lancers joués : <b data-lancers>0</b> · Plus gros gain : <b data-record>aucun</b></p>
      <section class="rl-classement" data-classement aria-labelledby="t-classement">
        <div class="rl-classement__tete"><h2 id="t-classement">Classement du mois</h2><p data-fin>Tout le monde repart à 100 000 $ le 1er de chaque mois, puis reçoit 30 000 $ par jour.</p></div>
        <div class="rl-prix"><p><b>10 € réels pour le premier du classement final</b><span data-prix>Il faut au moins 30 participants.</span></p><progress data-jauge max="30" value="0" aria-label="Participants ce mois-ci, sur 30"></progress></div>
        <div class="rl-colonnes" aria-hidden="true"><span>Joueur</span><span class="rl-gain">Plus gros gain</span><span class="rl-solde">Argent</span></div>
        <ol hidden></ol>
        <p data-vide>Chargement du classement…</p>
        <p class="rl-petit" data-precedent hidden></p>
        <details class="rl-regles"><summary>Règles du concours</summary>
          <ul>
            <li>C'est gratuit. Pour participer, connecte-toi ici avec Discord, lance la bille au moins une fois dans le mois et clique sur « Je participe au concours » dans le salon 🎰┃roulette du <a class="link" href="{discord}">Discord</a>. Une seule inscription suffit, elle reste valable les mois suivants.</li>
            <li>Tout l'argent du jeu est fictif, seul le gain final de 10 € est réel. Le gagnant est le participant le mieux classé le dernier jour du mois à minuit, heure de Paris. En cas d'égalité, le plus gros gain départage.</li>
            <li>Chaque mois commence à 100 000 $ fictifs. À partir du lendemain, tu reçois 30 000 $ à ta première visite de la journée. Un jour sans visite est perdu.</li>
            <li>Les 10 € sont versés seulement si au moins 30 participants inscrits ont lancé la bille dans le mois. Sinon, il n'y a pas de prix ce mois-là.</li>
            <li>Le prix est réservé aux plus de 18 ans. Un seul compte par personne, et ton compte Discord doit avoir au moins 30 jours : les doublons et les robots sont exclus. Viisp et le staff ne peuvent pas gagner.</li>
            <li>Le staff peut offrir de l'argent fictif pendant un événement. Le joueur reste au classement, mais il est hors concours pour les 10 € de ce mois-là : le prix va au premier participant qui n'a rien reçu.</li>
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
          <p>Le gain comprend ta mise : 5 000 $ sur un numéro gagnant rendent 150 000 $. Le 0 fait perdre toutes les mises qui ne le couvrent pas.</p>
          <p>La roulette tourne en continu, et la même bille tombe pour tout le monde. Tu as 30 secondes pour miser, puis elle part toute seule. Les 15 derniers numéros sortis sont affichés, même ceux tombés avant ton arrivée. Connecté avec Discord, tu vois les autres joueurs et leurs mises.</p>
          <p>À chaque tour, l'orage frappe 1 à 5 numéros pendant que la bille roule, les mêmes pour tout le monde. Si l'un d'eux sort, un jeton posé seul dessus rapporte 50, 100, 200, 300, 400 ou 500 fois la mise. Le x500 est très rare.</p>
          <p>Tu peux miser jusqu'à 200 000 $ au même endroit. Pendant que la bille tourne, clique sur la roue pour aller directement au résultat.</p>
          <dl class="rl-touches">
            <div><dt>Clic gauche</dt><dd>Poser le jeton choisi. Maintenu depuis une case vide, il en pose un sur chaque case que tu traverses</dd></div>
            <div><dt>Piste ovale</dt><dd>La roue mise à plat : un clic sur un numéro mise aussi sur ses voisins, + et − règlent combien</dd></div>
            <div><dt>Étoile</dt><dd>Tes mises enregistrées et des mises toutes prêtes (rouges, pairs, chevaux, serpent…) en un clic</dd></div>
            <div><dt>Glisser un jeton posé</dt><dd>Le déplacer sur une autre case, à la souris ou au doigt</dd></div>
            <div><dt>Gomme</dt><dd>Chaque clic sur une mise enlève un jeton. Double-clic sur la gomme : tout effacer</dd></div>
            <div><dt>Clic droit</dt><dd>Retirer la mise. Maintenu, il retire tout ce que tu survoles</dd></div>
            <div><dt>Clic droit dans le vide</dt><dd>Annuler le dernier geste</dd></div>
            <div><dt><kbd>1</kbd> à <kbd>5</kbd></dt><dd>Choisir le jeton</dd></div>
            <div><dt><kbd>Espace</kbd></dt><dd>Passer l'animation de la bille</dd></div>
            <div><dt><kbd>M</kbd> <kbd>F</kbd></dt><dd>Couper ou remettre la musique, passer en plein écran</dd></div>
            <div><dt><kbd>Z</kbd> <kbd>X</kbd> <kbd>R</kbd></dt><dd>Annuler, prendre la gomme, remiser ou doubler</dd></div>
          </dl>
          <p>Sans compte, ton argent reste dans ce navigateur. Pour la roulette dans le jeu, regarde <a class="link" href="../jeu-en-images/#roulette">la fiche en images</a>.</p>
          <p class="rl-note">Cet argent est fictif : il ne s'achète pas et ne se retire pas. Dans la vraie vie, jouer comporte des risques : endettement, isolement, dépendance. Pour être aidé, appelle le 09 74 75 13 13 (Joueurs Info Service, appel non surtaxé).</p>
        </section>
      </div>
      <p class="wiki-credit">Icônes des jetons : {wiki.CREDIT}. Roue et tapis dessinés pour le site. Sons : Mixkit, Kenney et <a class="link" href="https://commons.wikimedia.org/wiki/File:Clock_ticking.ogg" rel="noopener">natalie</a> (l'horloge, domaine public). Piano : <a class="link" href="https://freesound.org/people/szegvari/sounds/570347/" rel="noopener">Late Jazz Piano</a> de szegvari (CC0) et <a class="link" href="https://freesound.org/people/Tri-Tachyon/sounds/541689/" rel="noopener">Jazz Piano Medley</a> de Tri-Tachyon (<a class="link" href="https://creativecommons.org/licenses/by/4.0/deed.fr" rel="noopener">CC BY 4.0</a>, raccourci et baissé).</p>
    </div>
  </div>
</main>

{wiki.pied(liens_pied, '<script src="../assets/compte.js" defer></script>\n<script src="../assets/roulette.js" defer></script>' + chr(10))}'''
    tete = wiki.tete(TETE, "Roulette Rob Run gratuite : joue avec de l'argent fictif",
                     "La roulette de Rob Run dans ton navigateur : les vrais jetons du jeu, 100 000 $ fictifs au début du mois, puis 30 000 $ offerts chaque jour.", img="s-casino")
    return tete.replace("</head>", '<link rel="stylesheet" href="../assets/roulette.css">\n</head>', 1) + corps


def generer(racine, TETE, nav, liens_pied, finaliser, discord):
    d = racine / "roulette"
    d.mkdir(exist_ok=True)
    if not ACTIVE:
        (d / "index.html").write_text(FERMEE, encoding="utf-8")
        return
    (d / "index.html").write_text(finaliser(page(TETE, nav, liens_pied, discord), "../"), encoding="utf-8")
