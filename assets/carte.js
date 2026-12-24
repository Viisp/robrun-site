/* Carte interactive de Looty Bay : Leaflet + assets/carte.json (données MetaForge). */
(function () {
  var el = document.getElementById('carte');
  if (!el || !window.L) return;
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var norm = function (s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim(); };
  var NB = String.fromCharCode(160);
  var prix = function (n) { return n.toLocaleString('fr-FR').replace(/\s/g, NB) + NB + '$'; };
  var pl = function (n, mot) { return n + ' ' + mot + (n > 1 ? 's' : ''); };
  var RAR = { 1: 'Commun', 2: 'Peu commun', 3: 'Rare', 4: 'Épique', 5: 'Légendaire', 6: 'Exotique' };

  // même projection que la carte d'origine : 512 px au zoom 0
  var CRS = L.extend({}, L.CRS.Simple, { transformation: new L.Transformation(0.3657142857, 272.4571428, -0.3657142857, 340.1142857) });
  var map = L.map(el, { crs: CRS, minZoom: 0, maxZoom: 6, zoomSnap: 0.25, zoomDelta: 0.5, preferCanvas: true, attributionControl: false, zoomControl: false, maxBoundsViscosity: 0.8 });
  var coin = function (a, b, c, d) { return L.latLngBounds(map.unproject([a, d], 0), map.unproject([c, b], 0)); };
  var image = coin(0, 0, 512, 512);
  L.tileLayer('../img/carte/t/{z}/{x}/{y}.webp', { tileSize: 512, maxNativeZoom: 4, maxZoom: 6, noWrap: true, bounds: image }).addTo(map);
  var texteZoom = { zoomInTitle: 'Zoomer', zoomOutTitle: 'Dézoomer' };

  fetch('../assets/carte.json').then(function (r) { return r.json(); }).then(function (D) {
    function lienObj(i) {
      var o = D.o[i];
      return o[3] ? '<a href="../wiki/' + o[0] + '.html">' + esc(o[1]) + '</a>' : esc(o[1]);
    }
    var logo = function (k) { return '<svg viewBox="0 0 24 24" aria-hidden="true">' + (D.i[k] || D.i.house) + '</svg>'; };
    var tuile = function (o) { return '<span class="tile tile--r' + o[4] + '">' + (o[2] ? '<img src="../img/objets/' + esc(o[2]) + '.webp" width="96" height="96" alt="" decoding="async">' : '') + '</span>'; };
    function pastille(b, classe) {
      return L.marker(b.c, { riseOnHover: true, alt: b.n, icon: L.divIcon({ className: 'cm-m' + (classe || ''), iconSize: [36, 36], html: '<i>' + logo(b.i) + '</i><b>' + esc(b.n) + '</b>' }) });
    }
    var cadre = function (l) { return L.latLngBounds(l.map(function (b) { return b.c; })); };

    // carte intégrée à une fiche bâtiment : son logo, au centre, et ses voisins
    if (el.dataset.batiment) {
      var ici = D.b[+el.dataset.batiment];
      D.b.forEach(function (b) { pastille(b, b === ici ? ' is-on' : '').addTo(map).on('click', function () { if (b !== ici) location.href = b.s + '.html'; }); });
      map.setView(ici.c, 2.5, { animate: false });
      // carte figée sur le bâtiment : ni déplacement ni zoom
      [map.dragging, map.touchZoom, map.doubleClickZoom, map.scrollWheelZoom, map.boxZoom, map.keyboard].forEach(function (h) { if (h) h.disable(); });
      return;
    }
    L.control.zoom(Object.assign({ position: 'bottomleft' }, texteZoom)).addTo(map);

    // carte intégrée à une fiche objet : les lieux où il se trouve sont allumés
    if (el.dataset.objet) {
      var k = D.o.findIndex(function (o) { return o[0] === el.dataset.objet; }), u = D.u[k] || [[], 0];
      var eux = u[0].map(function (i) { return D.b[i]; });
      el.classList.add('is-objet');
      D.b.forEach(function (b) { pastille(b, eux.indexOf(b) >= 0 ? ' is-vise' : '').addTo(map).on('click', function () { location.href = '../batiments/' + b.s + '.html'; }); });
      map.fitBounds(cadre(eux.length ? eux : D.b).pad(0.12), { maxZoom: 2.5 });
      map.setMaxBounds(cadre(D.b).pad(0.5));
      return;
    }

    /* ---------- grande carte ---------- */
    var fiche = document.getElementById('c-fiche'), lieux = document.getElementById('c-lieux');
    var large = window.matchMedia('(min-width: 960px)');
    // le bord de l'image d'origine est hachuré : on le recouvre avec la couleur de l'eau
    [[-900, -900, 1400, 14], [-900, 498, 1400, 1400], [-900, -900, 19, 1400], [494, -900, 1400, 1400]].forEach(function (r) {
      L.rectangle(coin(r[0], r[1], r[2], r[3]), { stroke: false, fillColor: '#61adb4', fillOpacity: 1, interactive: false }).addTo(map);
    });
    D.q.forEach(function (q) { L.marker([q[1], q[2]], { interactive: false, keyboard: false, icon: L.divIcon({ className: 'cm-q', iconSize: [160, 20], html: esc(q[0]) }) }).addTo(map); });

    var M = {}, choisi = null, ouvert = null;
    D.b.forEach(function (b) { M[b.s] = pastille(b).addTo(map).on('click', function () { ouvrir(b.s); }); M[b.s].b = b; });
    var bornes = cadre(D.b);
    var depart = function (anime) { map.fitBounds(bornes, { padding: large.matches ? [48, 48] : [20, 24], animate: !!anime }); };
    map.on('zoomend', function () { var z = map.getZoom(); el.classList.toggle('is-pres', z >= 2); el.classList.toggle('is-noms', z >= 3.25); });

    function fermer(garder) {
      if (!ouvert) return;
      var m = M[ouvert].getElement(); if (m) m.classList.remove('is-on');
      var a = lieux.querySelector('[aria-current]'); if (a) a.removeAttribute('aria-current');
      fiche.hidden = true; ouvert = null;
      if (!garder) { history.replaceState(null, '', location.pathname); depart(true); }
    }
    function ouvrir(s, sans) {
      if (choisi !== null) effacer();
      fermer(true);
      ouvert = s;
      var b = M[s].b;
      M[s].getElement().classList.add('is-on');
      var a = lieux.querySelector('[data-bat="' + s + '"]');
      if (a) { a.setAttribute('aria-current', 'true'); if (large.matches) { var c = document.querySelector('.cm-side'), y = a.getBoundingClientRect().top - c.getBoundingClientRect().top; if (y < 0 || y > c.clientHeight - 60) c.scrollTop += y - c.clientHeight / 2; } }
      var loots = b.f.map(function (j) {
        var o = D.o[j], c = tuile(o) + '<b>' + esc(o[1]) + '</b><small class="rar rar--' + o[4] + '">' + RAR[o[4]] + '</small>' + (o[5] ? '<em>' + prix(o[5]) + '</em>' : '');
        return '<li>' + (o[3] ? '<a href="../wiki/' + o[0] + '.html">' + c + '</a>' : '<span>' + c + '</span>') + '</li>';
      }).join('');
      var outils = b.k.map(function (g) { var o = D.o[g[0]]; return '<li>' + tuile(o) + '<span>' + lienObj(g[0]) + '<small><span class="rar rar--' + o[4] + '">' + RAR[o[4]] + '</span> · ' + esc(g[1]) + '</small></span></li>'; }).join('');
      fiche.innerHTML = '<header><i>' + logo(b.i) + '</i><div><h2 tabindex="-1">' + esc(b.n) + '</h2><p>' + esc(b.q) + '</p></div><button type="button" class="cm-x" aria-label="Fermer la fiche"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="m3 3 10 10M13 3 3 13"/></svg></button></header>'
        + '<div class="cm-corps">'
        + (loots ? '<h3>Loots à trouver</h3><ul class="cm-loots">' + loots + '</ul>' : '')
        + '<h3>À prévoir</h3>' + (outils ? '<ul class="cm-outils">' + outils + '</ul>' : '<p class="cm-note">Aucune clé ni outil : tout s\'ouvre à la main.</p>')
        + '<dl><div><dt>Emplacements de butin</dt><dd>' + b.p + '</dd></div><div><dt>Temps pour tout ouvrir</dt><dd>' + b.d + (b.u ? ' au moins' : '') + '</dd></div><div><dt>Caméras</dt><dd>' + b.cam + '</dd></div><div><dt>Alarmes</dt><dd>' + b.al + '</dd></div></dl>'
        + '</div><footer><a class="btn btn--primary" href="../batiments/' + b.s + '.html"><span>Fiche du lieu</span></a><button type="button" class="btn btn--secondary" id="c-lien"><span>Copier le lien</span></button></footer>';
      fiche.hidden = false; fiche.querySelector('.cm-corps').scrollTop = 0;
      fiche.querySelector('.cm-x').onclick = function () { fermer(); M[s].getElement().focus({ preventScroll: true }); };
      document.getElementById('c-lien').onclick = function () {
        var t = this.firstChild, dit = function (m) { t.textContent = m; setTimeout(function () { t.textContent = 'Copier le lien'; }, 1600); };
        navigator.clipboard.writeText(location.origin + location.pathname + '#' + s).then(function () { dit('Lien copié'); }, function () { dit('Copie refusée'); });
      };
      fiche.querySelector('h2').focus({ preventScroll: true });
      history.replaceState(null, '', '#' + s);
      map.fitBounds(L.latLngBounds([b.c, b.c]), { paddingBottomRight: large.matches ? [fiche.offsetWidth + 24, 0] : [0, fiche.offsetHeight], maxZoom: 2.5, animate: !sans });
    }
    lieux.addEventListener('click', function (e) {
      var a = e.target.closest('[data-bat]'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
      e.preventDefault(); ouvrir(a.dataset.bat);
      if (!large.matches) el.scrollIntoView({ block: 'center', behavior: 'smooth' });
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') fermer(); });
    // survoler un lieu dans la liste le montre sur la carte
    ['mouseover', 'mouseout'].forEach(function (t) {
      lieux.addEventListener(t, function (e) { var a = e.target.closest('[data-bat]'), m = a && M[a.dataset.bat]; if (m) m.getElement().classList.toggle('is-vise', t === 'mouseover'); });
    });

    // recherche : un lieu ou un objet
    var liste = Object.keys(D.u).map(Number).filter(function (i) { return D.o[i][3]; }).sort(function (a, b) { return D.o[a][1].localeCompare(D.o[b][1], 'fr'); });
    var entree = document.getElementById('c-objet'), info = document.getElementById('c-info'), res = document.getElementById('c-res');

    function montrer(i) {
      fermer(true); choisi = i;
      var u = D.u[i], eux = u[0].map(function (j) { return D.b[j]; }), o = D.o[i];
      Object.keys(M).forEach(function (s) { M[s].getElement().classList.toggle('is-vise', eux.indexOf(M[s].b) >= 0); });
      el.classList.add('is-objet');
      var ou = eux.length ? pl(eux.length, 'lieu').replace('lieus', 'lieux') + ' en jaune sur la carte' : 'Dans aucun lieu à braquer';
      if (u[1]) ou += (eux.length ? ', et ' : ', mais ') + pl(u[1], 'emplacement') + ' ailleurs en ville';
      info.innerHTML = tuile(o) + '<p><strong><a href="../wiki/' + o[0] + '.html">' + esc(o[1]) + '</a></strong><span>' + esc(ou) + '</span></p><button type="button" class="cm-x" aria-label="Effacer la recherche"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="m3 3 10 10M13 3 3 13"/></svg></button>';
      info.hidden = false; res.hidden = true; lieux.hidden = false; entree.value = '';
      info.querySelector('button').onclick = effacer;
      if (eux.length) map.fitBounds(cadre(eux).pad(0.15), { maxZoom: 2.5 });
      history.replaceState(null, '', '?objet=' + o[0]);
    }
    function effacer() {
      choisi = null; info.hidden = true; el.classList.remove('is-objet');
      Object.keys(M).forEach(function (s) { M[s].getElement().classList.remove('is-vise'); });
      history.replaceState(null, '', location.pathname);
    }
    entree.addEventListener('input', function () {
      var v = norm(entree.value), h = '';
      res.hidden = !v; lieux.hidden = !!v;
      if (!v) return;
      D.b.filter(function (b) { return norm(b.n + ' ' + b.q).indexOf(v) >= 0; }).slice(0, 8).forEach(function (b) { h += '<li><button type="button" data-l="' + b.s + '"><i>' + logo(b.i) + '</i>' + esc(b.n) + '</button></li>'; });
      liste.filter(function (i) { return norm(D.o[i][1]).indexOf(v) >= 0; }).slice(0, 12).forEach(function (i) { h += '<li><button type="button" data-o="' + i + '">' + tuile(D.o[i]) + esc(D.o[i][1]) + '</button></li>'; });
      res.innerHTML = h || '<li class="cm-note">Rien trouvé avec ce nom.</li>';
    });
    entree.addEventListener('keydown', function (e) { if (e.key === 'Enter') { var b = res.querySelector('button'); if (b) b.click(); } });
    res.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      if (b.dataset.l) { entree.value = ''; res.hidden = true; lieux.hidden = false; ouvrir(b.dataset.l); } else montrer(+b.dataset.o);
      if (!large.matches) el.scrollIntoView({ block: 'center', behavior: 'smooth' });
    });

    depart(); map.setMinZoom(Math.max(0, map.getZoom() - 0.5)); map.setMaxBounds(bornes.pad(0.45));
    var q = new URLSearchParams(location.search).get('objet'), h = decodeURIComponent(location.hash.slice(1));
    var j = q ? D.o.findIndex(function (o) { return o[0] === q; }) : -1;
    if (j >= 0) montrer(j); else if (M[h]) ouvrir(h, true);
    window.addEventListener('hashchange', function () { var h = decodeURIComponent(location.hash.slice(1)); if (M[h] && h !== ouvert) ouvrir(h); });
  });
})();
