/* Calculateurs : peine de prison, décodeurs, salle de culture, conflits de clan.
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
        return '<li><b class="t-mono">' + n + '</b> décodeur' + (n > 1 ? 's' : '') + ' ' + d[0].toLowerCase() + (n > 1 ? 's' : '')
          + '<span class="muted"> · ' + (s >= 60 ? Math.floor(s / 60) + ' min ' : '') + (s % 60 ? s % 60 + ' s' : '') + ' · valeur ' + prix(n * d[2]) + '</span></li>';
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

  /* ---------- conflits de clan (horaires de la config, en UTC) ---------- */
  if (D.calc === 'conflits') {
    var H = 3600000, M = 60000, JOUR = 24 * H;
    var heure = new Intl.DateTimeFormat('fr-FR', { hour: '2-digit', minute: '2-digit' });
    var jourH = new Intl.DateTimeFormat('fr-FR', { weekday: 'long', hour: '2-digit', minute: '2-digit' });
    var t = function (ms) { return heure.format(new Date(ms)); };
    // prochaine occurrence d'un horaire répété : origine (ms UTC depuis minuit) + k × période
    function prochain(origine, periode, maintenant) {
      var minuit = Date.UTC(new Date(maintenant).getUTCFullYear(), new Date(maintenant).getUTCMonth(), new Date(maintenant).getUTCDate());
      var x = minuit + origine - JOUR;
      while (x <= maintenant) x += periode;
      return x;
    }
    function compte(ms) {
      var s = Math.max(0, Math.floor(ms / 1000)), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
      return (h ? h + ' h ' : '') + String(m).padStart(2, '0') + ' min ' + String(x).padStart(2, '0') + ' s';
    }
    var table = function () {
      var dec = (+$('co-depart').value) * M, l = [['District', 7 * H, 16 * H, 18 * H + dec]];
      for (var k = 0; k < 6; k++) l.push(['Entreprise', H + k * 4 * H, 3.5 * H + k * 4 * H, 4.5 * H + k * 4 * H]);
      var base = Date.UTC(2026, 0, 1);
      $('co-table').innerHTML = l.map(function (r) {
        return '<tr><td>' + r[0] + '</td><td class="t-mono">' + t(base + r[1]) + '</td><td class="t-mono">' + t(base + r[2]) + '</td><td class="t-mono">' + t(base + r[3]) + '</td></tr>';
      }).join('');
    };
    var tic = function () {
      var now = Date.now(), dec = (+$('co-depart').value) * M;
      var d = prochain(18 * H + dec, JOUR, now - 30 * M), e = prochain(30 * M, 4 * H, now - 30 * M);
      [['district', d], ['entreprise', e]].forEach(function (c) {
        var en = c[1] <= now;
        $('co-' + c[0]).textContent = en ? 'En cours' : compte(c[1] - now);
        $('co-' + c[0] + '-d').textContent = (en ? 'Depuis ' : 'Le ') + jourH.format(new Date(c[1])) + (en ? ', fin vers ' + t(c[1] + 30 * M) : '');
      });
    };
    memoriser([$('co-depart')], function () { table(); tic(); });
    setInterval(tic, 1000);
  }
})();
