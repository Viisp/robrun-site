/* Duel d'armes : temps pour mettre à terre selon la distance, la visée et le gilet. */
(function (racine) {
  var VIE = 100;
  // dégâts d'une balle : pleins jusqu'à « port », puis baisse en ligne droite jusqu'à chaque palier
  function degats(a, m) {
    var x = a.port, d = a.deg;
    if (m <= x) return d;
    for (var i = 0; i < a.pal.length; i++) {
      var l = a.pal[i][0], v = a.pal[i][1];
      if (m <= x + l) return Math.floor(d + (v - d) * (m - x) / l + 1e-9);
      x += l; d = v;
    }
    return d;
  }
  function pair(x) { var f = Math.floor(x), r = x - f; return r === 0.5 ? f + (f % 2) : Math.round(x); }
  function parBalle(a, m, tete) { var d = degats(a, m); return tete ? pair(d * a.tete) : d; }
  function duel(a, m, tete, gilet) {
    var d = parBalle(a, m, tete), arm = gilet[0], res = 1 - gilet[1], vie = VIE, n = 0;
    if (d <= 0) return { t: Infinity, n: 0, d: 0, rech: 0 };
    while (vie > 1e-9 && n < 2000) {
      n++;
      for (var p = 0; p < a.pl; p++) {
        var c = d;
        if (arm > 1e-9) { c = d * res; var pris = Math.min(arm, c); arm -= pris; c = (c - pris) / res; }
        vie -= c;
      }
    }
    var r = Math.floor((n - 1) / a.ch);
    return { t: ((n - 1) * a.cad + r * a.rech * (a.un ? a.ch : 1)) / 1000, n: n, d: d, rech: r };
  }
  if (typeof module === 'object' && module.exports) { module.exports = { duel: duel }; return; }

  var boite = document.getElementById('duel');
  if (!boite) return;
  var D = JSON.parse(document.getElementById('du-data').textContent);
  var par = {}; D.armes.forEach(function (a) { par[a.s] = a; });
  var $ = function (id) { return document.getElementById(id); };
  var tous = function (s) { return [].slice.call(boite.querySelectorAll(s)); };
  var sel = tous('[data-choix]'), regle = $('du-m');
  var etat = { m: 30, tete: 0, g: 0 };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var fr = function (x, k) { return x.toLocaleString('fr-FR', { minimumFractionDigits: k || 0, maximumFractionDigits: k || 0 }); };
  var sec = function (t) { return fr(t, 2) + '\u00a0s'; };
  var prix = function (p) { return p ? fr(p) + '\u00a0$' : 'Pas en vente'; };
  var egal = function (x, y) { return Math.abs(x - y) < 0.005; };

  // adresse partageable : ?a=…&b=…&m=…&tete=1&gilet=2
  var q = new URLSearchParams(location.search);
  if (par[q.get('a')]) sel[0].value = q.get('a');
  if (par[q.get('b')]) sel[1].value = q.get('b');
  if (/^\d+$/.test(q.get('m') || '')) etat.m = Math.min(150, +q.get('m'));
  if (q.get('tete') === '1') etat.tete = 1;
  if (D.gilets[+q.get('gilet')]) etat.g = +q.get('gilet');
  regle.value = etat.m;

  function calc(a, m) { return duel(a, m, etat.tete, D.gilets[etat.g]); }

  function bande(A) {   // qui gagne, mètre par mètre
    var morceaux = [];
    for (var m = 0; m <= 150; m++) {
      var x = calc(A[0], m).t, y = calc(A[1], m).t, g = egal(x, y) ? 2 : x < y ? 0 : 1, der = morceaux[morceaux.length - 1];
      if (der && der.g === g) der.b = m; else morceaux.push({ g: g, a: m, b: m });
    }
    $('du-bande').innerHTML = morceaux.map(function (s) { return '<i data-g="' + s.g + '" style="flex:' + (s.b - s.a + 1) + '"></i>'; }).join('');
    var tot = [0, 0, 0];
    morceaux.forEach(function (s) { tot[s.g] += s.b - s.a + 1; });
    var noms = [A[0].n, A[1].n, 'Égalité'];
    $('du-leg').innerHTML = [0, 1, 2].filter(function (g) { return tot[g]; }).map(function (g) {
      var z = morceaux.filter(function (s) { return s.g === g; });
      var ou = tot[g] === 151 ? 'à toutes les distances' : z.length > 3 ? 'sur ' + tot[g] + '\u00a0m au total'
        : z.map(function (s) { return s.a === s.b ? 'à ' + s.a + '\u00a0m' : 'de ' + s.a + ' à ' + s.b + '\u00a0m'; }).join(', ').replace(/, (?=[^,]*$)/, ' et ');
      return '<li data-g="' + g + '"><b>' + esc(noms[g]) + '</b> ' + ou + '</li>';
    }).join('');
  }

  function stats(A, R) {
    var L = [
      ['Balles pour mettre à terre', function (a, r) { return [fr(r.n), -r.n]; }],
      ['Dégâts par tir à ' + etat.m + '\u00a0m', function (a, r) { return [a.pl > 1 ? a.pl + ' × ' + r.d : fr(r.d), r.d * a.pl]; }],
      ['Cadence', function (a) { return [fr(Math.round(60000 / a.cad)) + ' /min', -a.cad]; }],
      ['Chargeur', function (a) { return [fr(a.ch), a.ch]; }],
      ['Rechargement', function (a) { var t = a.rech * (a.un ? a.ch : 1) / 1000; return [sec(t), -t]; }],
      ['Pleins dégâts jusqu\'à', function (a) { return [a.port + '\u00a0m', a.port]; }],
      ['Temps pour viser', function (a) { return [sec(a.vis / 1000), -a.vis]; }],
      ['Prix', function (a) { return [prix(a.prix), a.prix ? -a.prix : null]; }]
    ];
    $('du-stats').innerHTML = L.map(function (l) {
      var x = l[1](A[0], R[0]), y = l[1](A[1], R[1]), ok = x[1] !== null && y[1] !== null;
      var td = function (u, v) { var g = ok && u[1] > v[1]; return '<td' + (g ? ' class="est-mieux"' : '') + '>' + u[0] + (g ? '<span class="sr-only"> (mieux)</span>' : '') + '</td>'; };
      return '<tr><th scope="row">' + l[0] + '</th>' + td(x, y) + td(y, x) + '</tr>';
    }).join('');
    tous('[data-nom]').forEach(function (th) { th.textContent = A[+th.dataset.nom].n; });
  }

  function classement() {   // une ligne par arme : sa première version la plus rapide
    var max = +$('du-budget').value || Infinity, mieux = {};
    D.armes.forEach(function (a) {
      if (max < Infinity && !(a.prix && a.prix <= max)) return;
      var t = calc(a, etat.m).t;
      if (!mieux[a.f] || t < mieux[a.f].t - 0.0005) mieux[a.f] = { a: a, t: t };
    });
    var L = Object.keys(mieux).map(function (f) { return mieux[f]; }).sort(function (x, y) { return x.t - y.t || (x.a.prix || 1e9) - (y.a.prix || 1e9); }).slice(0, 6);
    $('du-top').innerHTML = L.map(function (o) {
      return '<li><button type="button" data-s="' + o.a.s + '"' + (o.a.s === sel[1].value ? ' aria-current="true"' : '') + '><img src="../img/objets/' + o.a.i + '.webp" alt="" width="64" height="30" loading="lazy">'
        + '<span class="du-top__n">' + esc(o.a.n) + '<small>' + prix(o.a.prix) + '</small></span><b>' + sec(o.t) + '</b></button></li>';
    }).join('');
  }

  function dessiner(toutRefaire) {
    var A = sel.map(function (s) { return par[s.value]; }), R = A.map(function (a) { return calc(a, etat.m); });
    var g = egal(R[0].t, R[1].t) ? 2 : R[0].t < R[1].t ? 0 : 1;
    tous('[data-coin]').forEach(function (c, i) {
      var img = c.querySelector('img'), src = '../img/objets/' + A[i].i + '.webp';
      if (img.getAttribute('src') !== src) img.setAttribute('src', src);
      c.querySelector('[data-temps]').textContent = sec(R[i].t);
      c.querySelector('[data-balles]').textContent = 'en ' + R[i].n + (A[i].pl > 1 ? ' cartouche' : ' balle') + (R[i].n > 1 ? 's' : '') + (R[i].rech ? ', ' + R[i].rech + ' rechargement' + (R[i].rech > 1 ? 's' : '') : '');
      c.classList.toggle('gagne', g === i);
    });
    $('du-verdict').textContent = A[0] === A[1] ? 'Deux fois la même arme : choisis-en une autre.' : g === 2 ? 'Égalité à ' + etat.m + '\u00a0m.'
      : A[g].n + ' gagne à ' + etat.m + '\u00a0m, avec ' + sec(Math.abs(R[0].t - R[1].t)) + ' d\'avance.';
    $('du-mo').textContent = etat.m + '\u00a0m';
    regle.setAttribute('aria-valuetext', etat.m + ' mètres');
    tous('[data-tete]').forEach(function (b) { b.setAttribute('aria-pressed', String(+b.dataset.tete === etat.tete)); });
    tous('[data-gilet]').forEach(function (b) { b.setAttribute('aria-pressed', String(+b.dataset.gilet === etat.g)); });
    if (toutRefaire) bande(A);
    stats(A, R); classement();
  }
  function retenir() {
    var u = new URLSearchParams({ a: sel[0].value, b: sel[1].value, m: etat.m });
    if (etat.tete) u.set('tete', 1);
    if (etat.g) u.set('gilet', etat.g);
    history.replaceState(null, '', '?' + u);
  }
  sel.forEach(function (s) { s.addEventListener('change', function () { dessiner(true); retenir(); }); });
  regle.addEventListener('input', function () { etat.m = +regle.value; dessiner(false); });
  regle.addEventListener('change', retenir);
  $('du-budget').addEventListener('change', classement);
  boite.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.tete) etat.tete = +b.dataset.tete;
    else if (b.dataset.gilet) etat.g = +b.dataset.gilet;
    else if (b.dataset.s) { var s = b.dataset.s; sel[1].value = s; dessiner(true); retenir(); var n = boite.querySelector('[data-s="' + s + '"]'); if (n) n.focus(); return; }
    else return;
    dessiner(true); retenir();
  });
  dessiner(true);
})(this);
