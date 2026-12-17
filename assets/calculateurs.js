/* Calculateurs : peine de prison, décodeurs, salle de culture.
   Données dans <script id="calc-data"> (config du jeu relevée par ROB RUN Status, CC BY 4.0).
   Les réglages sont gardés sur l'appareil. */
(function () {
  var el = document.getElementById('calc-data');
  if (!el) return;
  var D = JSON.parse(el.textContent);
  var $ = function (id) { return document.getElementById(id); };
  var prix = function (n) { return Math.round(n).toLocaleString('fr-FR').replace(/ | /g, ' ') + ' $'; };
  var nb = function (n) { return Math.round(n).toLocaleString('fr-FR').replace(/ | /g, ' '); };
  var entier = function (s) { return parseInt(String(s).replace(/[^\d]/g, ''), 10) || 0; };
  var ans = function (n) { return nb(n) + (n > 1 ? ' ans' : ' an'); };
  var CLE = 'rr-calc-' + D.calc, etat = {};
  try { etat = JSON.parse(localStorage.getItem(CLE)) || {}; } catch (e) {}
  function sauver(o) { try { localStorage.setItem(CLE, JSON.stringify(o)); } catch (e) {} }
  // retient les valeurs des champs (id ou data-*) et les remet au chargement
  function memoriser(champs, calcul) {
    champs.forEach(function (c) {
      var k = c.id || c.getAttribute('data-fus') && 'fus' + c.getAttribute('data-fus') || c.getAttribute('data-up') && 'up' + c.getAttribute('data-up');
      if (k in etat) { if (c.type === 'checkbox') c.checked = etat[k]; else c.value = etat[k]; }
      c.addEventListener(c.tagName === 'SELECT' || c.type === 'checkbox' ? 'change' : 'input', function () {
        etat[k] = c.type === 'checkbox' ? c.checked : c.value; sauver(etat); calcul();
      });
    });
    calcul();
  }

  // cartes et puces qui pilotent un <select> caché (data-pour) ; le select reste la source de vérité
  [].forEach.call(document.querySelectorAll('[data-pour]'), function (g) {
    var sel = $(g.getAttribute('data-pour'));
    var btns = [].slice.call(g.querySelectorAll('[data-v]'));
    function marquer() { btns.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-v') === sel.value)); }); }
    btns.forEach(function (b) { b.addEventListener('click', function () {
      var i = [].findIndex.call(sel.options, function (o) { return (o.value || o.text) === b.getAttribute('data-v'); });
      if (i >= 0) sel.selectedIndex = i;
      sel.dispatchEvent(new Event('change')); marquer();
    }); });
    sel.addEventListener('change', marquer);
    setTimeout(marquer, 0);
  });
  // boutons − / + autour des champs numériques
  [].forEach.call(document.querySelectorAll('.pas'), function (p) {
    var c = p.querySelector('input');
    [].forEach.call(p.querySelectorAll('[data-pas]'), function (b) { b.addEventListener('click', function () {
      var v = (parseInt(c.value, 10) || 0) + +b.getAttribute('data-pas');
      if (c.min !== '') v = Math.max(+c.min, v);
      if (c.max !== '') v = Math.min(+c.max, v);
      c.value = v; c.dispatchEvent(new Event('input'));
    }); });
  });

  /* ---------- peine de prison ---------- */
  if (D.calc === 'peine') {
    var peine = function () {
      var biens = entier($('pe-biens').value) * ($('pe-vip').checked ? 1.25 : 1);
      var gagne = Math.min(40, Math.floor(biens / 500000));
      var avecLenny = gagne + ($('pe-lenny').checked ? 10 : 0);
      var total = Math.min(40, avecLenny);  // 40 ans au plus en 24 h (dette de Lenny comptée dedans)
      $('pe-ans').textContent = ans(total);
      var reste = 500000 - (biens % 500000);
      $('pe-detail').textContent = gagne >= 40 ? 'Maximum atteint : posséder plus ne rapporte rien de plus.'
        : biens ? 'Encore ' + prix(reste / ($('pe-vip').checked ? 1.25 : 1)) + ' pour l\'année suivante.' : '';
      if (avecLenny > 40) $('pe-detail').textContent += ' La limite de 40 ans par 24 h coupe le reste.';
      var avant = entier($('pe-total').value), apres = Math.min(1200, avant + total);
      if (!$('pe-total').value) { $('pe-suite').innerHTML = ''; return; }
      var palier = D.tatouages.filter(function (a) { return a <= apres; }).length;
      var prochain = D.tatouages[palier];
      var neuves = D.livraisons.filter(function (l) { return l[1] > avant && l[1] <= apres; });
      $('pe-suite').innerHTML = 'Après ce wipe : <b>' + ans(apres) + '</b>. Palier de tatouage ' + palier + ' sur 23'
        + (prochain ? ', le suivant à ' + ans(prochain) : '') + '.'
        + (neuves.length ? '<br>Tu débloques : ' + neuves.map(function (l) { return l[0]; }).join(', ') + '.' : '');
    };
    memoriser([$('pe-biens'), $('pe-total'), $('pe-vip'), $('pe-lenny')], peine);
    $('pe-biens').addEventListener('blur', function () { var v = entier(this.value); this.value = v ? nb(v) : ''; });
  }

  /* ---------- décodeurs ---------- */
  if (D.calc === 'decodeurs') {
    var fus = [].slice.call(document.querySelectorAll('[data-fus]'));
    var decodeurs = function () {
      if (!D.batiments[+$('de-bat').value]) $('de-bat').value = 0;
      var b = D.batiments[+$('de-bat').value], places = b[3], pris = 0, def = b[2];
      fus.forEach(function (f, i) {
        var n = Math.max(0, Math.min(places - pris, entier(f.value)));
        if (String(n) !== f.value && f.value !== '') f.value = n;
        pris += n; def += n * D.fusibles[i][1];
        f.max = places;
      });
      if ($('de-colonie').checked) def += 3;
      $('de-slots').textContent = b[0] + ' : ' + b[2] + ' points de base, ' + places + ' emplacements de fusibles (' + pris + ' utilisés).';
      $('de-def').textContent = def + (def > 1 ? ' points' : ' point');
      $('de-res').innerHTML = D.decodeurs.map(function (d) {
        var n = Math.ceil(def / d[1]), s = n * 12;
        return '<div class="ob"><span class="tile tile--r' + d[5] + '"><img src="../img/objets/' + d[4] + '.webp" width="40" height="40" alt=""></span>'
          + '<span class="ob__t"><b>Décodeur' + (n > 1 ? 's ' : ' ') + d[0].toLowerCase() + (n > 1 ? 's' : '') + '</b><span>'
          + (s >= 60 ? Math.floor(s / 60) + ' min ' : '') + (s % 60 ? s % 60 + ' s' : '') + ' · valeur ' + prix(n * d[2]) + '</span></span>'
          + '<span class="ob__v t-mono">× ' + n + '</span></div>';
      }).join('');
    };
    $('de-plein').addEventListener('click', function () {
      var b = D.batiments[+$('de-bat').value];
      fus.forEach(function (f, i) { f.value = i === 2 ? b[3] : 0; etat['fus' + i] = f.value; });
      sauver(etat); decodeurs();
    });
    memoriser([$('de-bat'), $('de-colonie')].concat(fus), decodeurs);
  }

  /* ---------- salle de culture ---------- */
  if (D.calc === 'culture') {
    var ups = [].slice.call(document.querySelectorAll('[data-up]'));
    var culture = function () {
      var tables = Math.max(1, Math.min(6, entier($('cu-tables').value) || 1));
      var p = D.plants[+$('cu-plant').value], noto = +$('cu-noto').value - 1, plants = tables * 6;
      var gain = 0, coutUp = 0;
      ups.forEach(function (u, i) { if (u.checked) { gain += D.ameliorations[i][1]; coutUp += D.ameliorations[i][2]; } });
      var sec = D.secondes * (1 - gain), bonus = $('cu-ferme').checked ? 2 : 0;
      var bas = plants * 2, haut = plants * (4 + bonus), sachet = p[1][noto];
      $('cu-argent').textContent = prix(bas * sachet) + ' à ' + prix(haut * sachet);
      var cout = coutUp * tables + ($('cu-deja').checked ? 0 : D.salle + D.table * tables);
      var parH = 3600 / sec;
      var m = Math.floor(sec / 60), s = Math.round(sec % 60);
      $('cu-dl').innerHTML = [
        ['Temps par récolte', m + ' min' + (s ? ' ' + s + ' s' : '')],
        ['Plants', plants],
        ['Sachets par récolte', bas + ' à ' + haut],
        ['Prix du sachet', prix(sachet)],
        ['Par heure', prix(bas * sachet * parH) + ' à ' + prix(haut * sachet * parH)],
        ['À acheter', prix(cout)]
      ].map(function (l) { return '<div><dt>' + l[0] + '</dt><dd class="t-mono">' + l[1] + '</dd></div>'; }).join('');
    };
    memoriser([$('cu-tables'), $('cu-plant'), $('cu-noto'), $('cu-ferme'), $('cu-deja')].concat(ups), culture);
  }

})();
