// Page Live : lecteur Twitch officiel, état en ligne / hors ligne.
(function () {
  var boite = document.getElementById("lv-player");
  var etat = document.getElementById("lv-etat");
  var texte = document.getElementById("lv-etat-t");
  var off = document.getElementById("lv-off");
  if (!boite) return;

  function poser(enLigne) {
    etat.dataset.etat = enLigne ? "on" : "off";
    texte.textContent = enLigne ? "En live maintenant" : "Hors ligne";
    off.hidden = enLigne;
  }

  if (!window.Twitch || !Twitch.Player) {
    etat.dataset.etat = "off";
    texte.textContent = "Lecteur indisponible";
    off.hidden = false;
    return;
  }

  var joueur = new Twitch.Player("lv-player", {
    channel: boite.dataset.chaine,
    width: "100%",
    height: "100%",
    muted: true,
    parent: [location.hostname]
  });
  joueur.addEventListener(Twitch.Player.ONLINE, function () { poser(true); });
  joueur.addEventListener(Twitch.Player.OFFLINE, function () { poser(false); });
  // si aucun événement n'arrive (chaîne hors ligne au chargement), on tranche après 6 s
  setTimeout(function () { if (etat.dataset.etat === "attente") poser(false); }, 6000);
})();
