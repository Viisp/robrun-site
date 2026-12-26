"""Page « Confidentialité » : ce que le site garde quand on se connecte avec Discord."""
import pubs
import wiki


def page(TETE, nav, liens_pied, discord, reglages):
    phrase, section = pubs.confidentialite(reglages)
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Confidentialité</p>
      <h1>Ce que le site garde sur toi</h1>
      <p class="t-lead">Très peu de choses si tu joues sans compte. Un peu plus si tu te connectes avec Discord : voici quoi.</p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap">
      <div class="cf">
        <h2>Si tu joues sans compte</h2>
        <p>Ton argent fictif, ton plan de livraisons et tes réglages restent dans ton navigateur. Ils ne sont pas envoyés au site. Pour les effacer, vide les données du site dans ton navigateur.</p>
        <h2>Si tu te connectes avec Discord</h2>
        <p>Discord te demande ton accord, puis transmet ton identifiant, ton pseudo, ton avatar et ton adresse e-mail. Le site ne reçoit jamais ton mot de passe et ne peut pas écrire à ta place.</p>
        <ul>
          <li><b>Visible par tous :</b> ton pseudo, ton avatar, ton argent fictif, ton plus gros gain et ton nombre de lancers, dans le classement de la roulette. Quand tu joues, ton pseudo, ton avatar et tes mises sont aussi visibles des autres joueurs connectés à la table. Le bot du serveur Discord peut aussi afficher ce classement.</li>
          <li><b>Jamais montré aux autres joueurs :</b> ta page « Mon wipe », si tu l'utilises : ton serveur, les objets cochés, les caisses vendues, ton plan de livraisons et celles que tu as débloquées.</li>
          <li><b>Utilisé par le bot :</b> ton identifiant Discord, un simple numéro, pour te donner le rôle du premier sur le serveur et noter ton inscription au concours si tu cliques sur « Je participe ». Il figure aussi dans l'adresse de ton avatar.</li>
          <li><b>Jamais affiché :</b> ton adresse e-mail, et l'adresse IP et le navigateur de ta connexion. Ils servent seulement à faire marcher ton compte.</li>
        </ul>
        <h2>Si tu signales une erreur</h2>
        <p>Ton message, ton pseudo et ton identifiant Discord sont enregistrés, et ton message est publié avec ton pseudo sur notre serveur Discord pour que les joueurs vérifient. Si la correction est acceptée, elle s'affiche sur la page avec ton pseudo. Les réponses « Je confirme » et « Non » sont gardées par le bot avec l'identifiant de ceux qui votent.</p>
        <p>Si tu supprimes ton compte, ton pseudo et ton identifiant sont retirés de tes corrections sur le site. Le message déjà publié sur Discord reste : demande au staff de l'effacer.</p>
        <p>{phrase}</p>
        <h2>Où c'est rangé, et combien de temps</h2>
        <p>Les comptes sont hébergés par Supabase, sur des serveurs à Paris. Ils sont gardés tant que tu ne supprimes pas ton compte. L'argent est remis à zéro chaque mois ; les 10 premiers du mois fini restent notés, pour le concours.</p>
        <h2>Supprimer ton compte</h2>
        <p>Connecte-toi sur <a class="link" href="../roulette/">la page de la roulette</a>, puis clique sur « Supprimer mon compte » sous le classement. Ton compte, ta place au classement et ta page « Mon wipe » disparaissent tout de suite. Tu peux aussi retirer l'accès du site dans Discord : Paramètres, puis Applications autorisées.</p>
        <h2>Les autres services</h2>
        <p>Le site est hébergé par GitHub Pages. Les avatars du classement viennent de Discord, et la page Live affiche le lecteur de Twitch : ces services voient ton adresse IP quand ces éléments se chargent.</p>
        <p>Les visites sont comptées avec GoatCounter, sans cookie : page vue, provenance, type de navigateur, taille d'écran et pays. Ces chiffres ne sont pas reliés à ton compte.</p>
        {section}<h2>Une question ?</h2>
        <p>RobRun.exe est un site de fans tenu par Viisp. Pour consulter, corriger ou effacer tes données, ouvre un ticket sur <a class="link" href="{discord}">le Discord</a>. Tu peux aussi t'adresser à la <a class="link" href="https://www.cnil.fr/">CNIL</a>.</p>
      </div>
    </div>
  </div>
</main>

{wiki.pied(liens_pied)}'''
    return wiki.tete(TETE, "Confidentialité : ce que garde RobRun.exe",
                     "Ce que RobRun.exe enregistre quand tu te connectes avec Discord, où c'est rangé et comment supprimer ton compte.") + corps


def generer(racine, TETE, nav, liens_pied, finaliser, discord):
    d = racine / "confidentialite"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(TETE, nav, liens_pied, discord, pubs.reglages(racine)), "../"), encoding="utf-8")
