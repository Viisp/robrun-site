// Encarts Google et petit message quand un bloqueur les coupe. Chargé seulement si data/pubs.json est rempli.
(function () {
  var CLE = 'rr-soutien', MOIS = 30 * 864e5;
  var actif = document.currentScript.hasAttribute('data-message');   // des pubs sont vraiment en place

  // page Confidentialité : rouvrir la fenêtre de choix de Google
  var choix = document.querySelector('[data-choix-pub]');
  if (choix) choix.addEventListener('click', function () {
    var fc = window.googlefc = window.googlefc || {};
    fc.callbackQueue = fc.callbackQueue || [];
    fc.callbackQueue.push(fc.showRevocationMessage || function () { window.googlefc.showRevocationMessage(); });
  });

  var encarts = document.querySelectorAll('.encart');
  encarts.forEach(function () { try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {} });

  function bloque() {
    if (window.rrBloque) return true;
    var a = document.createElement('div');   // leurre : les bloqueurs cachent ces classes
    a.className = 'adsbox ad-banner adsbygoogle'; a.style.cssText = 'position:absolute;left:-999px;width:10px;height:10px';
    document.body.appendChild(a);
    var non = a.offsetHeight === 0 || getComputedStyle(a).display === 'none';
    a.remove();
    return non;
  }

  function message() {
    try { if (Date.now() - Number(localStorage.getItem(CLE) || 0) < MOIS) return; } catch (e) {}
    var m = document.createElement('aside');
    m.className = 'mot'; m.setAttribute('aria-label', 'Bloqueur de publicité');
    m.innerHTML = '<div><p class="mot__t">Tu utilises un bloqueur de pub</p>' +
      '<p class="mot__p">Le site est gratuit, et quelques pubs aident à le garder en ligne. Si tu veux nous soutenir, désactive ton bloqueur ici.</p></div>' +
      '<button type="button" class="mot__x" aria-label="Fermer"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></button>';
    document.body.appendChild(m);
    m.querySelector('button').addEventListener('click', function () {
      try { localStorage.setItem(CLE, String(Date.now())); } catch (e) {}
      m.remove();
    });
  }

  function controler() {
    if (!actif || navigator.onLine === false || !bloque()) return;
    encarts.forEach(function (e) { e.hidden = true; });   // pas de cadre vide
    // jamais en même temps que la fenêtre Discord
    (function attendre() { if (document.querySelector('.dc-pop-bg')) setTimeout(attendre, 1500); else message(); })();
  }
  if (document.readyState === 'complete') setTimeout(controler, 1500);
  else window.addEventListener('load', function () { setTimeout(controler, 1500); });
})();
