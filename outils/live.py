"""Page « Live » : le stream Twitch de Viisp intégré, avec son chat."""
import wiki

CHAINE = "viisp"
PARENTS = "parent=robrun-exe.fr&parent=www.robrun-exe.fr&parent=localhost&parent=127.0.0.1"


def page(TETE, nav, liens_pied, discord, tiktok):
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Live</p>
      <h1>Le live Rob Run de Viisp</h1>
      <p class="t-lead">Braquages, wipes et routes qui rapportent, en solo et en français. Le stream et le chat sont ici, sans quitter le site.</p>
      <p class="lv__etat" id="lv-etat" data-etat="attente"><span class="lv__point" aria-hidden="true"></span><span id="lv-etat-t">Vérification du live…</span></p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap lv">
      <section class="lv__main">
        <div class="lv__player" id="lv-player" data-chaine="{CHAINE}"></div>
        <div class="lv__off" id="lv-off" hidden>
          <p><b>Viisp n'est pas en live.</b> Prends le rôle Alerte vidéos sur le Discord : le bot te prévient dès que le stream démarre.</p>
          <div class="lv__actions">
            <a class="btn btn--primary" href="{discord}"><span>Rejoindre le Discord</span></a>
            <a class="btn" href="https://www.twitch.tv/{CHAINE}"><span>Suivre sur Twitch</span></a>
            <a class="link" href="{tiktok}">Les clips sur TikTok</a>
          </div>
        </div>
      </section>
      <aside class="lv__chat">
        <iframe title="Chat du live" src="https://www.twitch.tv/embed/{CHAINE}/chat?darkpopout&amp;{PARENTS.replace("&", "&amp;")}" loading="lazy"></iframe>
      </aside>
    </div>
  </div>
</main>

{wiki.pied(liens_pied)}
<script src="https://player.twitch.tv/js/embed/v1.js"></script>
<script src="../assets/live.js"></script>
'''
    return wiki.tete(TETE, "Live Rob Run de Viisp : le stream en direct",
                     "Regarde le live Rob Run de Viisp en direct sur RobRun.exe : braquages, wipes et routes rentables en solo, en français, avec le chat Twitch.",
                     img="partage/live") + corps


def generer(racine, TETE, nav, liens_pied, finaliser, discord, tiktok):
    d = racine / "live"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(TETE, nav, liens_pied, discord, tiktok), "../"), encoding="utf-8")
