"""Page « Quand wipe mon serveur ? » : compte à rebours du wipe de n'importe quel serveur (ouverture + 7 jours)."""
import wiki


def page(TETE, nav, liens_pied):
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Quand wipe mon serveur ?</p>
      <h1>Quand wipe mon serveur ?</h1>
      <p class="t-lead">Chaque serveur wipe 7 jours après son ouverture, à la même heure. Tape son numéro : tu vois le compte à rebours exact.</p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap wp">
      <section class="wp__main">
        <form class="wp__form" id="wp-form" autocomplete="off">
          <label class="carte-search"><span class="sr-only">Numéro du serveur</span>
            <input id="wp-id" type="search" inputmode="text" placeholder="Ton serveur, ex. EU-0 2035" maxlength="24"></label>
          <button class="btn btn--primary" type="submit"><span>Voir le wipe</span></button>
        </form>
        <div class="chips wp__type" role="group" aria-label="Type de serveur">
          <button type="button" class="chip" data-t="" aria-pressed="true">Tous</button>
          <button type="button" class="chip" data-t="0" aria-pressed="false">Classique</button>
          <button type="button" class="chip" data-t="1" aria-pressed="false">Vétéran</button>
        </div>
        <div id="wp-res" aria-live="polite"></div>
        <div class="wp-info">
          <section>
            <h2>Trouver ton numéro</h2>
            <ol class="wp-steps">
              <li>En jeu, appuie sur <kbd>Échap</kbd>.</li>
              <li>En haut à droite, sous ton pseudo : « SERVER: EU-0 2035 ». Le numéro, c'est 2035.</li>
              <li>Il affiche « MASQUÉ » (mode streamer) ? Clique sur l'icône de copie à côté de SERVER : le numéro est copié quand même, colle-le ici.</li>
            </ol>
          </section>
          <section>
            <h2>Au wipe, tu gardes</h2>
            <p>Tatouages, autorité, skins, B-coins et premium.</p>
          </section>
          <section>
            <h2>Tout le reste disparaît</h2>
            <p>Argent, objets, voitures et maison. Ta base et ton liquide deviennent de la peine : vends ce que tu peux avant.</p>
          </section>
          <section>
            <h2>Le compteur du jeu</h2>
            <p>Le compte à rebours « descente des fédéraux » du menu peut être faux. La règle ne change pas : 7 jours après l'ouverture, à la même heure.</p>
          </section>
        </div>
      </section>
      <aside class="wp__side">
        <div class="live" data-live hidden></div>
        <h2>Prochains wipes</h2>
        <div class="chips wp__reg" role="group" aria-label="Région">
          <button type="button" class="chip" data-r="EU" aria-pressed="true">Europe</button>
          <button type="button" class="chip" data-r="US" aria-pressed="false">États-Unis</button>
        </div>
        <ol class="wp__liste" id="wp-liste"></ol>
        <p class="t-small muted" id="wp-neuf"></p>
      </aside>
    </div>
    <div class="wrap"><p class="wiki-credit">Heures d'ouverture : {wiki.CREDIT}, mises à jour toutes les heures, et <a class="link" href="https://robrunstatus.com/">ROB RUN Status</a> (CC BY 4.0) pour les serveurs tout neufs. Wipe = ouverture + 7 jours. Sur Discord, la commande <code>/wipe</code> donne la même réponse.</p></div>
  </div>
</main>

{wiki.pied(liens_pied)}
<script src="../assets/wipe.js"></script>
<script src="../assets/joueurs.js" defer></script>'''
    return wiki.tete(TETE, "Quand wipe mon serveur ? Compte à rebours Rob Run",
                     "Tape le numéro de ton serveur Rob Run (classique ou vétéran) et vois quand il wipe : compte à rebours, date et heure exactes, prochains wipes en Europe et aux États-Unis.") + corps


def generer(racine, TETE, nav, liens_pied, finaliser):
    d = racine / "wipe"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(TETE, nav, liens_pied), "../"), encoding="utf-8")
