/* Joueurs connectés sur Steam et état des serveurs, en direct depuis l'API publique de ROB RUN Status
   (robrunstatus.com, CC BY 4.0, une requête par minute au plus). Remplit chaque [data-live]. */
(function () {
  if (window.rrJoueurs) return; window.rrJoueurs = 1;  // chargé une seule fois par page
  var blocs = document.querySelectorAll('[data-live]'), mini = document.querySelectorAll('[data-live-mini]');
  if (!blocs.length && !mini.length) return;
  var API = 'https://robrunstatus.com/api/';
  var nb = function (n) { return Number(n).toLocaleString('fr-FR').replace(/ | /g, ' '); };
  var ETAT = { ok: 'Serveurs en ligne', warn: 'Serveurs perturbés', down: 'Serveurs hors ligne', maint: 'Maintenance en cours' };

  function courbe(points) {
    points = (points || []).filter(function (p) { return p[1] > 0; }); // trous de mesure à 0
    if (points.length < 2) return '';
    var W = 300, H = 56, v = points.map(function (p) { return p[1]; });
    var min = Math.min.apply(null, v), max = Math.max.apply(null, v), e = max - min || 1;
    var d = points.map(function (p, i) {
      return (i ? 'L' : 'M') + (i / (points.length - 1) * W).toFixed(1) + ' ' + (H - 4 - (p[1] - min) / e * (H - 8)).toFixed(1);
    }).join(' ');
    return '<svg class="live__courbe" viewBox="0 0 ' + W + ' ' + H + '" preserveAspectRatio="none" aria-hidden="true">'
      + '<path d="' + d + ' L' + W + ' ' + H + ' L0 ' + H + 'Z" class="live__aire"/><path d="' + d + '" class="live__ligne"/></svg>';
  }

  function petit(s) {
    var cls = s.status && s.status.cls || 'ok';
    mini.forEach(function (m) {
      m.hidden = false; m.className = 'nav__live nav__live--' + cls;
      m.querySelector('b').textContent = nb(s.players);
    });
  }

  function remplir(s, c) {
    var cls = s.status && s.status.cls || 'ok';
    var etat = s.status && s.status.state === 'maintenance' ? ETAT.maint : (ETAT[cls] || s.status.label);
    var heure = new Date(s.ts).toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
    blocs.forEach(function (b) {
      b.hidden = false;
      b.innerHTML = '<p class="live__etat live__etat--' + cls + '"><span class="live__point" aria-hidden="true"></span>' + etat + '</p>'
        + '<p class="live__nb t-mono">' + nb(s.players) + '</p>'
        + '<p class="muted">joueurs sur Steam en ce moment <span class="t-small">(' + heure + ')</span></p>'
        + courbe(c && c.points)
        + '<dl class="live__dl"><div><dt>Pic sur 24 h</dt><dd class="t-mono">' + nb(s.peak24h) + '</dd></div>'
        + '<div><dt>Record</dt><dd class="t-mono">' + nb(s.peakAll) + '</dd></div></dl>'
        + '<p class="live__src t-small muted">Source : <a class="link" href="https://robrunstatus.com/">ROB RUN Status</a> (CC BY 4.0)</p>';
    });
  }

  // l'état est gardé 60 s entre les pages : ROB RUN Status demande une requête par minute au plus
  function statut() {
    try { var c = JSON.parse(sessionStorage.getItem('rr-statut')); if (c && Date.now() - c.t < 60000) return Promise.resolve(c.s); } catch (e) {}
    return fetch(API + 'status.json').then(function (r) { return r.json(); }).then(function (s) {
      try { sessionStorage.setItem('rr-statut', JSON.stringify({ t: Date.now(), s: s })); } catch (e) {}
      return s;
    });
  }
  function charger() {
    Promise.all([
      statut(),
      blocs.length ? fetch(API + 'ccu.json?range=24h').then(function (r) { return r.json(); }).catch(function () { return null; }) : null
    ]).then(function (x) {
      if (!x[0] || !x[0].players) return;
      petit(x[0]); if (blocs.length) remplir(x[0], x[1]);
    }).catch(function () {});
  }
  charger();
  setInterval(charger, 5 * 60 * 1000); // leurs chiffres changent toutes les 5 minutes
})();
