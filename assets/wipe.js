/* « Quand wipe mon serveur ? » : cherche le serveur dans serveurs.json (MetaForge, toutes les heures),
   sinon demande à ROB RUN Status (serveurs classiques tout neufs). Wipe = ouverture + 7 jours.
   Le dernier serveur cherché est gardé sur l'appareil. */
(function () {
  var form = document.getElementById('wp-form');
  if (!form) return;
  var SEMAINE = 7 * 86400, CLE = 'rr-wipe';
  var entree = document.getElementById('wp-id'), res = document.getElementById('wp-res');
  var liste = document.getElementById('wp-liste'), neuf = document.getElementById('wp-neuf');
  var etat = { id: '', t: '', r: 'EU' };
  try { etat = Object.assign(etat, JSON.parse(localStorage.getItem(CLE)) || {}); } catch (e) {}
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var pad = function (n) { return (n < 10 ? '0' : '') + n; };
  var TYPES = ['Classique', 'Vétéran'];
  var quand = new Intl.DateTimeFormat('fr-FR', { weekday: 'long', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' });
  var date = function (s) { return quand.format(new Date(s * 1000)); };
  function reste(s, court) {
    var d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
    if (court) return (d ? d + ' j ' : '') + pad(h) + ' h ' + pad(m);
    return (d ? '<b>' + d + '</b> j ' : '') + '<b>' + pad(h) + '</b> h <b>' + pad(m) + '</b> min <b>' + pad(x) + '</b> s';
  }
  function sauver() { try { localStorage.setItem(CLE, JSON.stringify(etat)); } catch (e) {} }

  // « EU-0 2035 », « eu 2035 », « US-0 4703 », « 2035 » -> { r: 'EU' | 'US' | '', n: 2035 }
  function lire(txt) {
    var t = txt.toUpperCase().replace(/\s+/g, ' ').trim();
    var r = /^(EU|US|NA)/.exec(t);
    var n = /(\d{3,5})\s*$/.exec(t);
    return n ? { r: r ? (r[1] === 'NA' ? 'US' : r[1]) : '', n: +n[1] } : null;
  }

  var D = null, maintenant = function () { return Math.floor(Date.now() / 1000); };

  function carte(s, src) {
    var fin = s[4] + SEMAINE, ouvert = s[4], id = s[0] + (s[1] ? ' ' : '-0 ') + s[2];
    var p = Math.min(1, Math.max(0, (maintenant() - ouvert) / SEMAINE));
    return '<article class="wp-card" data-fin="' + fin + '">'
      + '<p class="wp-card__id t-mono">' + esc(s[0]) + ' ' + s[2] + ' <span class="wp-tag">' + TYPES[s[1]] + '</span></p>'
      + '<h2 class="wp-card__nom">' + esc(s[3]) + '</h2>'
      + '<p class="t-small muted">Wipe dans</p><p class="wp-card__cpt t-mono" data-cpt></p>'
      + '<div class="wp-bar" aria-hidden="true"><span style="width:' + (p * 100).toFixed(1) + '%"></span></div>'
      + '<dl class="wp-card__dl"><div><dt>Ouvert</dt><dd>' + date(ouvert) + '</dd></div><div><dt>Wipe</dt><dd>' + date(fin) + '</dd></div></dl>'
      + (src ? '<p class="t-small muted">' + src + '</p>' : '') + '<p><a class="link" href="../mon-wipe/?s=' + s[0] + '%20' + s[2] + '&t=' + s[1] + '">Suivre ce serveur dans Mon wipe</a></p></article>';
  }
  function tic() {
    res.querySelectorAll('[data-fin]').forEach(function (c) {
      var s = +c.getAttribute('data-fin') - maintenant();
      c.querySelector('[data-cpt]').innerHTML = s > 0 ? reste(s) : 'Wipé, change de serveur';
    });
  }

  function chercher() {
    var q = lire(entree.value);
    if (!q) { res.innerHTML = '<p class="wp-msg">Tape le numéro de ton serveur, par exemple <b>EU-0 2035</b>.</p>'; return; }
    etat.id = entree.value.trim(); sauver();
    var ok = function (s) { return s[2] === q.n && (!q.r || s[0] === q.r) && (etat.t === '' || s[1] === +etat.t); };
    var trouves = D.s.filter(ok);
    if (trouves.length) {
      res.innerHTML = (trouves.length > 1 ? '<p class="wp-msg">' + trouves.length + ' serveurs portent ce numéro. Choisis la région ou le type pour n\'en garder qu\'un.</p>' : '') + trouves.map(function (s) { return carte(s); }).join('');
      tic(); return;
    }
    var fini = D.f.filter(ok);
    if (fini.length) {
      res.innerHTML = '<p class="wp-msg">Ce serveur a déjà wipé (' + esc(fini[0][3]) + ', fermé ' + date(fini[0][5]) + '). Passe par la prison pour changer de serveur.</p>';
      return;
    }
    res.innerHTML = '<p class="wp-msg">Je cherche…</p>';
    fetch('https://robrunstatus.com/api/server-estimate?id=' + encodeURIComponent((q.r || 'EU') + '-0 ' + q.n))
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (j && j.known && j.opened && !j.raided) {
          res.innerHTML = carte([q.r || 'EU', 0, q.n, 'Serveur ' + q.n, j.opened], 'Serveur tout neuf : heure d\'ouverture donnée par ROB RUN Status.');
          tic();
        } else throw 0;
      })
      .catch(function () {
        res.innerHTML = '<p class="wp-msg">Serveur introuvable. Vérifie le numéro et la région (EU ou US). Un serveur ouvert il y a moins d\'une heure n\'est pas encore dans la liste : il wipe 7 jours après son ouverture, à la même heure.</p>';
      });
  }

  function prochains() {
    var t = maintenant();
    var L = D.s.filter(function (s) { return s[0] === etat.r && s[4] + SEMAINE > t; }).slice(0, 10);
    liste.innerHTML = L.map(function (s) {
      return '<li><button type="button" class="wp-li" data-id="' + s[0] + (s[1] ? ' ' : '-0 ') + s[2] + '" data-t="' + s[1] + '"><span class="t-mono">' + s[0] + ' ' + s[2] + (s[1] ? ' <span class="wp-tag">Vétéran</span>' : '') + '</span><span class="muted">' + esc(s[3]) + '</span><span class="t-mono wp-li__t">' + reste(s[4] + SEMAINE - t, true) + '</span></button></li>';
    }).join('');
    var p = D.prochain[etat.r];
    neuf.textContent = p && p > t ? 'Prochain serveur neuf en ' + (etat.r === 'EU' ? 'Europe' : 'Amérique') + ' : ' + date(p) + '.' : '';
  }

  function presser(groupe, attr, val) {
    document.querySelectorAll(groupe + ' .chip').forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute(attr) === val ? 'true' : 'false'); });
  }

  fetch('../assets/serveurs.json').then(function (r) { return r.json(); }).then(function (d) {
    D = d;
    presser('.wp__type', 'data-t', etat.t); presser('.wp__reg', 'data-r', etat.r);
    prochains();
    var u = new URLSearchParams(location.search).get('s');
    if (u) entree.value = u; else if (etat.id) entree.value = etat.id;
    if (entree.value) chercher();
    setInterval(function () { tic(); prochains(); }, 1000);
  });

  form.addEventListener('submit', function (e) { e.preventDefault(); if (D) chercher(); });
  document.querySelector('.wp__type').addEventListener('click', function (e) {
    var b = e.target.closest('.chip'); if (!b) return;
    etat.t = b.getAttribute('data-t'); presser('.wp__type', 'data-t', etat.t); sauver();
    if (D && entree.value) chercher();
  });
  document.querySelector('.wp__reg').addEventListener('click', function (e) {
    var b = e.target.closest('.chip'); if (!b) return;
    etat.r = b.getAttribute('data-r'); presser('.wp__reg', 'data-r', etat.r); sauver(); if (D) prochains();
  });
  liste.addEventListener('click', function (e) {
    var b = e.target.closest('.wp-li'); if (!b) return;
    entree.value = b.getAttribute('data-id'); etat.t = b.getAttribute('data-t'); presser('.wp__type', 'data-t', etat.t);
    chercher(); res.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  });
})();
