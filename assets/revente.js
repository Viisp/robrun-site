/* Calculateur de revente : objets du sac × prix du receleur × bonus de notoriété. Sac gardé en localStorage. */
(function () {
  var entree = document.getElementById('rv-objet');
  if (!entree) return;
  var BONUS = { 1: 0, 2: 0.10, 3: 0.20, 4: 0.35, 5: 0.50 };
  var CLE = 'rr-revente';
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var norm = function (s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim(); };
  var prix = function (n) { return Math.round(n).toLocaleString('fr-FR').replace(/ /g, ' ') + ' $'; };
  var etat = { sac: {}, niv: 1 };
  try { etat = Object.assign(etat, JSON.parse(localStorage.getItem(CLE)) || {}); } catch (e) {}

  fetch('../assets/revente.json').then(function (r) { return r.json(); }).then(function (L) {
    var par = {};
    L.forEach(function (o) { par[o[0]] = o; });
    document.getElementById('rv-liste').innerHTML = L.map(function (o) { return '<option value="' + esc(o[1]) + '">'; }).join('');
    var lignes = document.getElementById('rv-lignes'), vide = document.getElementById('rv-vide');

    function sauver() { try { localStorage.setItem(CLE, JSON.stringify(etat)); } catch (e) {} }
    function calculer() {
      var base = 0;
      Object.keys(etat.sac).forEach(function (s) { if (par[s]) base += par[s][4] * etat.sac[s]; });
      var b = base * BONUS[etat.niv];
      document.getElementById('rv-base').textContent = prix(base);
      document.getElementById('rv-bonus').textContent = '+' + prix(b);
      document.getElementById('rv-total').textContent = prix(base + b);
      Object.keys(etat.sac).forEach(function (s) {
        var td = lignes.querySelector('[data-t="' + s + '"]');
        if (td && par[s]) td.textContent = prix(par[s][4] * etat.sac[s] * (1 + BONUS[etat.niv]));
      });
      lignes.querySelectorAll('[data-u]').forEach(function (td) { td.textContent = prix(par[td.getAttribute('data-u')][4] * (1 + BONUS[etat.niv])); });
    }
    function dessiner() {
      var ks = Object.keys(etat.sac).filter(function (s) { return par[s]; });
      vide.hidden = ks.length > 0;
      lignes.innerHTML = ks.map(function (s) {
        var o = par[s];
        return '<tr><td><a class="rv__obj" href="../wiki/' + s + '.html"><span class="tile tile--r' + o[3] + '"><img src="../img/objets/' + o[2] + '.webp" width="40" height="40" alt="" loading="lazy"></span>' + esc(o[1]) + '</a></td>'
          + '<td><input class="rv__q" type="number" min="1" max="999" inputmode="numeric" value="' + etat.sac[s] + '" data-s="' + s + '" aria-label="Quantité de ' + esc(o[1]) + '"></td>'
          + '<td class="t-mono" data-u="' + s + '"></td><td class="t-mono" data-t="' + s + '"></td>'
          + '<td><button type="button" class="rv__x" data-x="' + s + '" aria-label="Retirer ' + esc(o[1]) + '">×</button></td></tr>';
      }).join('');
      calculer();
    }
    entree.addEventListener('input', function () {
      var v = norm(entree.value);
      var o = L.find(function (x) { return norm(x[1]) === v; });
      if (!o) return;
      etat.sac[o[0]] = (etat.sac[o[0]] || 0) + 1;
      entree.value = ''; sauver(); dessiner();
    });
    lignes.addEventListener('input', function (e) {
      var s = e.target.getAttribute('data-s');
      if (!s) return;
      var q = Math.max(1, Math.min(999, parseInt(e.target.value, 10) || 1));
      etat.sac[s] = q; sauver(); calculer();
    });
    lignes.addEventListener('click', function (e) {
      var s = e.target.getAttribute('data-x');
      if (!s) return;
      delete etat.sac[s]; sauver(); dessiner();
    });
    var niv = document.querySelectorAll('.rv__niv [data-n]');
    function choisir(n) {
      etat.niv = n;
      niv.forEach(function (b) { b.setAttribute('aria-pressed', String(+b.getAttribute('data-n') === n)); });
      sauver(); calculer();
    }
    niv.forEach(function (b) { b.addEventListener('click', function () { choisir(+b.getAttribute('data-n')); }); });
    document.getElementById('rv-vider').addEventListener('click', function () { etat.sac = {}; sauver(); dessiner(); });
    var ajout = new URLSearchParams(location.search).get('objet');
    if (ajout && par[ajout] && !etat.sac[ajout]) { etat.sac[ajout] = 1; sauver(); }
    choisir(etat.niv || 1); dessiner();
  });
})();
