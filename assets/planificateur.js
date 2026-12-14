/* Planificateur de braquage : additionne les bâtiments cochés. Sélection gardée en localStorage. */
(function () {
  var liste = document.getElementById('pb-liste'); if (!liste) return;
  var CLE = 'rr-plan', choix = {}, tri = 'h', D;
  try { (JSON.parse(localStorage.getItem(CLE)) || []).forEach(function (s) { choix[s] = 1; }); } catch (e) {}
  var prix = function (n) { return Math.round(n).toLocaleString('fr-FR').replace(/\s/g, ' ') + ' $'; };
  var duree = function (s) { var m = Math.floor(s / 60), r = s % 60; return m ? m + ' min ' + (r < 10 ? '0' : '') + r + ' s' : r + ' s'; };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  function sauver() { try { localStorage.setItem(CLE, JSON.stringify(Object.keys(choix))); } catch (e) {} }

  function rendreListe() {
    var B = D.b.slice().sort(function (a, b) {
      if (tri === 'h') return b.h - a.h;
      if (tri === 't') return a.t - b.t;
      return (a.c + a.a) - (b.c + b.a) || b.h - a.h;
    });
    liste.innerHTML = B.map(function (b) {
      var cle = b.g.some(function (g) { return g[1]; });
      return '<li><label class="pb-item"><input type="checkbox" value="' + b.s + '"' + (choix[b.s] ? ' checked' : '') + '>' +
        '<span class="pb-item__n">' + esc(b.n) + '</span>' +
        '<span class="pb-item__m">' + duree(b.t) + ' · ' + b.c + ' cam. · ' + b.a + ' alarme' + (b.a > 1 ? 's' : '') + (cle ? ' · clé' : '') + '</span>' +
        '<span class="pb-item__h">' + prix(b.h) + '</span></label>' +
        '<a class="pb-item__f" href="../batiments/' + b.s + '.html" aria-label="Fiche ' + esc(b.n) + '">Fiche</a></li>';
    }).join('');
  }

  function rendrePlan() {
    var sel = D.b.filter(function (b) { return choix[b.s]; });
    document.getElementById('pb-vide').hidden = !!sel.length;
    document.getElementById('pb-plan').hidden = !sel.length;
    if (!sel.length) return;
    var h = 0, t = 0, c = 0, a = 0, sac = {};
    sel.forEach(function (b) {
      h += b.h; t += b.t; c += b.c; a += b.a;
      b.g.forEach(function (g) {
        var e = sac[g[0]] || (sac[g[0]] = { cle: g[1], ou: [], coffres: 0 });
        if (g[1]) e.ou.push(b.n); else e.coffres += g[3];
      });
    });
    document.getElementById('pb-h').textContent = prix(h);
    document.getElementById('pb-t').textContent = duree(t);
    document.getElementById('pb-s').textContent = c + ' / ' + a;
    var cles = Object.keys(sac).sort(function (x, y) { return sac[x].cle - sac[y].cle; });
    document.getElementById('pb-sac').innerHTML = cles.length ? cles.map(function (s) {
      var g = D.g[s], e = sac[s];
      var info = e.cle ? 'Clé · ' + e.ou.join(', ') : (e.coffres ? e.coffres + ' coffre' + (e.coffres > 1 ? 's' : '') + ' à percer' : 'Outil');
      var ic = g[1] ? '<span class="bat-ic tile--r' + g[2] + '"><img src="../img/objets/' + g[1] + '.webp" width="28" height="28" alt="" loading="lazy"></span>' : '';
      var nom = ic + '<span><b>' + esc(g[0]) + '</b><span class="t-small muted">' + esc(info) + '</span></span>';
      return '<li>' + (g[3] ? '<a class="pb-obj" href="../wiki/' + s + '.html">' + nom + '</a>' : '<span class="pb-obj">' + nom + '</span>') + '</li>';
    }).join('') : '<li class="t-small muted">Rien de spécial : tout s\'ouvre à la main.</li>';
  }

  liste.addEventListener('change', function (e) {
    if (!e.target.value) return;
    if (e.target.checked) choix[e.target.value] = 1; else delete choix[e.target.value];
    sauver(); rendrePlan();
  });
  document.querySelectorAll('.pb-tri .chip').forEach(function (b) {
    b.addEventListener('click', function () {
      tri = b.dataset.tri;
      document.querySelectorAll('.pb-tri .chip').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
      rendreListe();
    });
  });
  document.getElementById('pb-raz').addEventListener('click', function () { choix = {}; sauver(); rendreListe(); rendrePlan(); });

  fetch('../assets/planificateur.json').then(function (r) { return r.json(); }).then(function (d) {
    D = d;
    var q = new URLSearchParams(location.search).get('batiment');
    if (q && D.b.some(function (b) { return b.s === q; })) { choix[q] = 1; sauver(); }
    rendreListe(); rendrePlan();
  });
})();
