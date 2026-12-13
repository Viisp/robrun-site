/* Carte interactive de Looty Bay : Leaflet + assets/carte.json (données MetaForge). */
(function () {
  var el = document.getElementById('carte');
  if (!el || !window.L) return;
  var det = document.querySelector('.carte-filtres');
  if (det && window.matchMedia('(max-width: 959px)').matches) det.open = false;
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var norm = function (s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim(); };
  var prix = function (n) { return n.toLocaleString('fr-FR').replace(/ /g, ' ') + ' $'; };

  // même projection que la carte d'origine : 512 px au zoom 0
  var CRS = L.extend({}, L.CRS.Simple, { transformation: new L.Transformation(0.3657142857, 272.4571428, -0.3657142857, 340.1142857) });
  var map = L.map(el, { crs: CRS, minZoom: 0, maxZoom: 6, zoomSnap: 0.5, preferCanvas: true, attributionControl: false });
  var image = L.latLngBounds(map.unproject([0, 512], 0), map.unproject([512, 0], 0));
  L.tileLayer('../img/carte/t/{z}/{x}/{y}.webp', { tileSize: 512, maxNativeZoom: 4, maxZoom: 6, noWrap: true, bounds: image }).addTo(map);
  var rendu = L.canvas({ padding: 0.3 });

  fetch('../assets/carte.json').then(function (r) { return r.json(); }).then(function (D) {
    var sousInfo = {}, couches = {}, actif = {};
    D.g.forEach(function (g) { g[3].forEach(function (s) { sousInfo[s[0]] = { l: s[1], c: g[2], g: g[0] }; actif[s[0]] = s[2]; couches[s[0]] = L.layerGroup(); }); });
    var BAT = sousInfo[Object.keys(sousInfo).find(function (k) { return sousInfo[k].l === 'Bâtiments'; })];

    function lienObj(i) {
      var o = D.o[i];
      return o[3] ? '<a href="../wiki/' + o[0] + '.html">' + esc(o[1]) + '</a>' : esc(o[1]);
    }
    function popup(p) {
      var s = sousInfo[p[2]], b = p[3] >= 0 ? D.b[p[3]] : null, h = '';
      if (s.l === 'Bâtiments' && b) {
        h = '<strong>' + esc(b.n) + '</strong>';
        var l = [];
        if (b.t) l.push(b.t + ' emplacements de butin');
        if (b.h) l.push('butin estimé ' + prix(b.h));
        if (l.length) h += '<p>' + l.join(' · ') + '</p>';
        h += '<p>' + b.cam + ' caméra' + (b.cam > 1 ? 's' : '') + ' · ' + b.al + ' alarme' + (b.al > 1 ? 's' : '') + '</p>';
        if (b.k.length) h += '<p><span>Clés et outils :</span> ' + b.k.map(lienObj).join(', ') + '</p>';
        if (b.f.length) h += '<p><span>On y trouve :</span> ' + b.f.map(lienObj).join(', ') + '</p>';
        if (b.s) h += '<p><a href="../batiments/' + b.s + '.html">Fiche du bâtiment</a></p>';
      } else {
        h = '<strong>' + esc(p[4] || s.l) + '</strong>';
        if (p[4]) h += '<p>' + esc(s.l) + '</p>';
        if (b) h += '<p>' + esc(b.n) + '</p>';
        var t = D.t[p[2]];
        if (t) h += '<p>' + t.length + ' objets possibles</p>';
      }
      return h;
    }
    var marqueurs = D.p.map(function (p) {
      var s = sousInfo[p[2]], gros = s.l === 'Bâtiments';
      var m = L.circleMarker([p[0], p[1]], { renderer: rendu, radius: gros ? 7 : 4.5, weight: gros ? 2 : 1.2, color: '#17130f', fillColor: s.c, fillOpacity: 1 });
      m.bindPopup(function () { return popup(p); }, { maxWidth: 280 });
      m.addTo(couches[p[2]]);
      return m;
    });
    D.p.forEach(function (p) { sousInfo[p[2]].n = (sousInfo[p[2]].n || 0) + 1; });

    // carte intégrée à une fiche bâtiment : ses points à lui
    if (el.dataset.batiment) {
      var bi = +el.dataset.batiment;
      var pb = D.p.filter(function (p) { return p[3] === bi; });
      pb.forEach(function (p) {
        var s = sousInfo[p[2]], gros = s.l === 'Bâtiments';
        L.circleMarker([p[0], p[1]], { renderer: rendu, radius: gros ? 7 : 5, weight: gros ? 2 : 1.2, color: '#17130f', fillColor: s.c, fillOpacity: 1 })
          .bindPopup(function () { return popup(p); }, { maxWidth: 280 }).addTo(map);
      });
      map.setMaxBounds(L.latLngBounds(D.p.map(function (p) { return [p[0], p[1]]; })).pad(0.4));
      if (pb.length) map.fitBounds(L.latLngBounds(pb.map(function (p) { return [p[0], p[1]]; })).pad(0.35), { maxZoom: 3.5, animate: false });
      // carte figée sur le bâtiment : ni déplacement ni zoom, seuls les clics sur les points restent
      [map.dragging, map.touchZoom, map.doubleClickZoom, map.scrollWheelZoom, map.boxZoom, map.keyboard].forEach(function (h) { if (h) h.disable(); });
      if (map.zoomControl) map.zoomControl.remove();
      el.style.cursor = "default";
      return;
    }

    // carte intégrée à une fiche objet : seulement les emplacements de cet objet
    if (el.dataset.objet) {
      var k = D.o.findIndex(function (o) { return o[0] === el.dataset.objet; });
      var sk = Object.keys(D.t).filter(function (x) { return D.t[x].indexOf(k) >= 0; }).map(Number);
      var ps = k < 0 ? [] : D.p.filter(function (p) { return sk.indexOf(p[2]) >= 0 || p[5].indexOf(k) >= 0; });
      ps.forEach(function (p) {
        L.circleMarker([p[0], p[1]], { renderer: rendu, radius: 6, weight: 2, color: '#17130f', fillColor: '#E0A526', fillOpacity: 1 })
          .bindPopup(function () { return popup(p); }, { maxWidth: 280 }).addTo(map);
      });
      var tout = L.latLngBounds(D.p.map(function (p) { return [p[0], p[1]]; })).pad(0.08);
      map.setMaxBounds(tout.pad(0.3));
      map.fitBounds(ps.length ? L.latLngBounds(ps.map(function (p) { return [p[0], p[1]]; })).pad(0.2) : tout, { maxZoom: 2.5 });
      return;
    }

    // filtres
    var zone = document.getElementById('c-filtres');
    zone.innerHTML = D.g.map(function (g) {
      return '<fieldset class="cf"><legend><i style="background:' + g[2] + '"></i>' + esc(g[1]) + '</legend>' + g[3].map(function (s) {
        return '<label class="cf__it"><input type="checkbox" data-s="' + s[0] + '"' + (actif[s[0]] ? ' checked' : '') + '><span>' + esc(s[1]) + '</span><span class="t-mono">' + (sousInfo[s[0]].n || 0) + '</span></label>';
      }).join('') + '</fieldset>';
    }).join('');
    function appliquer() {
      Object.keys(couches).forEach(function (k) { if (actif[k]) couches[k].addTo(map); else couches[k].remove(); });
    }
    zone.addEventListener('change', function (e) { var s = e.target.getAttribute('data-s'); if (s === null) return; actif[s] = e.target.checked; if (!choisi) appliquer(); });

    // recherche d'objet
    var utiles = {};
    Object.keys(D.t).forEach(function (k) { D.t[k].forEach(function (i) { utiles[i] = 1; }); });
    D.p.forEach(function (p) { p[5].forEach(function (i) { utiles[i] = 1; }); });
    var liste = Object.keys(utiles).map(Number).filter(function (i) { return D.o[i][3]; }).sort(function (a, b) { return D.o[a][1].localeCompare(D.o[b][1], 'fr'); });
    document.getElementById('c-objets').innerHTML = liste.map(function (i) { return '<option value="' + esc(D.o[i][1]) + '">'; }).join('');
    var entree = document.getElementById('c-objet'), info = document.getElementById('c-info'), vue = L.layerGroup().addTo(map), choisi = null;

    function montrer(i) {
      choisi = i; vue.clearLayers();
      Object.keys(couches).forEach(function (k) { couches[k].remove(); });
      var subs = Object.keys(D.t).filter(function (k) { return D.t[k].indexOf(i) >= 0; }).map(Number);
      var pts = D.p.filter(function (p) { return subs.indexOf(p[2]) >= 0 || p[5].indexOf(i) >= 0; });
      pts.forEach(function (p) {
        L.circleMarker([p[0], p[1]], { renderer: rendu, radius: 6, weight: 2, color: '#17130f', fillColor: '#E0A526', fillOpacity: 1 })
          .bindPopup(function () { return popup(p); }, { maxWidth: 280 }).addTo(vue);
      });
      var o = D.o[i], ou = subs.map(function (k) { return sousInfo[k].l.toLowerCase(); });
      if (pts.some(function (p) { return p[5].indexOf(i) >= 0; })) ou.push('bâtiments');
      info.innerHTML = '<strong><a href="../wiki/' + o[0] + '.html">' + esc(o[1]) + '</a></strong> : ' + pts.length + ' emplacement' + (pts.length > 1 ? 's' : '') + (ou.length ? ' (' + esc(ou.join(', ')) + ')' : '') + '. <button type="button" class="link" id="c-effacer">Tout afficher</button>';
      info.hidden = false;
      document.getElementById('c-effacer').onclick = effacer;
      if (pts.length) map.fitBounds(L.latLngBounds(pts.map(function (p) { return [p[0], p[1]]; })).pad(0.15), { maxZoom: 3 });
      history.replaceState(null, '', '?objet=' + o[0]);
    }
    function effacer() {
      choisi = null; vue.clearLayers(); info.hidden = true; entree.value = '';
      history.replaceState(null, '', location.pathname); appliquer();
    }
    entree.addEventListener('input', function () {
      var v = norm(entree.value);
      if (!v) { if (choisi !== null) effacer(); return; }
      var i = liste.find(function (j) { return norm(D.o[j][1]) === v; });
      if (i !== undefined) { montrer(i); entree.blur(); }
    });

    var bornes = L.latLngBounds(D.p.map(function (p) { return [p[0], p[1]]; })).pad(0.08);
    map.fitBounds(bornes); map.setMaxBounds(bornes.pad(0.3));
    var q = new URLSearchParams(location.search).get('objet');
    var j = q ? D.o.findIndex(function (o) { return o[0] === q; }) : -1;
    if (j >= 0) { entree.value = D.o[j][1]; montrer(j); } else appliquer();
  });
})();
