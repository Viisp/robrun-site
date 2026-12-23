// Discord community count, shown only once the server is big enough to say something
(function () {
  var els = document.querySelectorAll('[data-discord-live]'); if (!els.length) return;
  fetch('https://discord.com/api/v10/invites/Tfgf46ymF5?with_counts=true')
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (d) {
      if (!d || !(d.approximate_member_count >= 50)) return;
      var f = new Intl.NumberFormat('fr-FR');
      els.forEach(function (el) {
        el.textContent = f.format(d.approximate_member_count) + ' membres · ' + f.format(d.approximate_presence_count) + ' en ligne';
        el.hidden = false;
      });
    })
    .catch(function () {});
})();

// Discord invitation: a small card that shows once, after a few seconds of reading, never over the first look
(function () {
  if (document.querySelector('[data-roulette]')) return;   // jamais par-dessus une partie
  var KEY = 'robrun-dc-pop', WEEK = 864e5;
  try { if (Date.now() - Number(localStorage.getItem(KEY) || 0) < WEEK) return; } catch (e) {}
  var shown = false, card, bg;
  function remember() { try { localStorage.setItem(KEY, String(Date.now())); } catch (e) {} }
  function close() { if (!card) return; card.classList.remove('is-on'); bg.classList.remove('is-on'); remember(); setTimeout(function () { bg.remove(); }, 250); document.removeEventListener('keydown', onKey); }
  function onKey(e) { if (e.key === 'Escape') close(); }
  function show() {
    if (shown) return; shown = true;
    card = document.createElement('aside');
    card.className = 'dc-pop'; card.setAttribute('role', 'dialog'); card.setAttribute('aria-labelledby', 'dc-pop-t');
    card.innerHTML =
      '<button class="dc-pop__x" type="button" aria-label="Fermer"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></button>' +
      '<p class="dc-pop__t" id="dc-pop-t">Tu joues seul&nbsp;?</p>' +
      '<p class="dc-pop__p">Sur le Discord, poste ton numéro de serveur et trouve un groupe de 3 en quelques minutes.</p>' +
      '<a class="btn btn--primary" href="https://discord.gg/Tfgf46ymF5">Rejoindre le Discord</a>';
    bg = document.createElement('div'); bg.className = 'dc-pop-bg';
    bg.addEventListener('click', function (e) { if (e.target === bg) close(); });
    card.setAttribute('aria-modal', 'true');
    bg.appendChild(card); document.body.appendChild(bg);
    card.querySelector('.dc-pop__x').addEventListener('click', close);
    card.querySelector('.btn').addEventListener('click', remember);
    document.addEventListener('keydown', onKey);
    requestAnimationFrame(function () { requestAnimationFrame(function () { bg.classList.add('is-on'); card.classList.add('is-on'); card.querySelector('.btn').focus({ preventScroll: true }); }); });
  }
  var timer = setTimeout(show, 12000);
  window.addEventListener('scroll', function onScroll() {
    if (window.scrollY > window.innerHeight * 1.5) { clearTimeout(timer); window.removeEventListener('scroll', onScroll); setTimeout(show, 800); }
  }, { passive: true });
})();

// Site search: one box for guides, items, shipments and the illustrated cards. Opens with the nav button, "/" or Ctrl+K.
(function () {
  var me = document.currentScript || document.querySelector('script[src*="assets/site.js"]');
  var base = me ? me.src.replace(/assets\/site\.js.*$/, '') : '/';
  var data = null, box, input, list, items = [], sel = 0, lastFocus;
  var KIND = { p: 'Pages', g: 'Guides', f: 'Le jeu en images', o: 'Objets', l: 'Livraisons' };
  var ORDER = ['p', 'g', 'f', 'o', 'l'];
  var DOC = '<svg viewBox="0 0 20 20" width="18" height="18"><path d="M5 2.5h7l3 3v12H5z M12 2.5v3h3 M7.5 9.5h5 M7.5 12.5h5" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/></svg>';
  var ARROW = '<svg viewBox="0 0 20 20" width="18" height="18"><path d="M5 10h10 M11 6l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  function norm(s) { return (s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, ' ').trim(); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function load() {
    if (data) return Promise.resolve(data);
    return fetch(base + 'assets/recherche.json').then(function (r) { return r.json(); }).then(function (d) {
      d.forEach(function (e) { e.n = norm(e.t); e.m = norm(e.t + ' ' + e.s + ' ' + (e.x || '')); });
      return (data = d);
    });
  }
  function score(e, q, words) {
    if (e.n === q) return 100;
    if (e.n.indexOf(q) === 0) return 80;
    if ((' ' + e.n).indexOf(' ' + q) >= 0) return 60;
    for (var i = 0; i < words.length; i++) if (e.m.indexOf(words[i]) < 0) return 0;
    return e.n.indexOf(words[0]) >= 0 ? 40 : 20;
  }
  function render() {
    var q = norm(input.value);
    if (!q) { list.innerHTML = '<p class="srch__empty">Un objet, une règle, une question : mini-foret, peine, blanchiment…</p>'; items = []; return; }
    var words = q.split(' '), groups = {};
    data.forEach(function (e) { var s = score(e, q, words); if (s) (groups[e.k] = groups[e.k] || []).push([s, e]); });
    var html = '', n = 0; items = [];
    var keys = ORDER.filter(function (k) { return groups[k]; });
    keys.forEach(function (k) { groups[k].sort(function (a, b) { return b[0] - a[0] || a[1].t.length - b[1].t.length; }); });
    keys.sort(function (a, b) { return groups[b][0][0] - groups[a][0][0] || ORDER.indexOf(a) - ORDER.indexOf(b); });
    keys.forEach(function (k) {
      var g = groups[k];
      html += '<p class="srch__h">' + KIND[k] + '</p>';
      g.slice(0, k === 'o' || k === 'l' ? 6 : 5).forEach(function (p) {
        var e = p[1];
        var ic = e.i ? '<span class="srch__ic srch__ic--o"><img src="' + base + e.i + '" alt="" width="40" height="40" loading="lazy"></span>'
          : e.j ? '<span class="srch__ic srch__ic--j"><img src="' + base + e.j + '" alt="" width="40" height="40" loading="lazy"></span>'
          : '<span class="srch__ic srch__ic--k" aria-hidden="true">' + (k === 'g' ? DOC : ARROW) + '</span>';
        html += '<a class="srch__it" role="option" id="srch-' + n + '" href="' + base + e.u + '">' + ic + '<span><b>' + esc(e.t) + '</b><small>' + esc(e.s) + '</small></span></a>';
        items.push(n++);
      });
    });
    list.innerHTML = html || '<p class="srch__empty">Rien trouvé pour « ' + esc(input.value) + ' ».</p>';
    sel = 0; mark();
  }
  function mark() {
    var as = list.querySelectorAll('.srch__it');
    as.forEach(function (a, i) { a.setAttribute('aria-selected', i === sel ? 'true' : 'false'); });
    if (as[sel]) { input.setAttribute('aria-activedescendant', as[sel].id); as[sel].scrollIntoView({ block: 'nearest' }); }
  }
  function build() {
    box = document.createElement('div');
    box.className = 'srch'; box.hidden = true;
    box.innerHTML = '<div class="srch__bg" data-close></div><div class="srch__panel" role="dialog" aria-modal="true" aria-label="Rechercher sur le site">' +
      '<div class="srch__bar"><svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M13 13l4 4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>' +
      '<input type="search" placeholder="Rechercher" aria-label="Rechercher" role="combobox" aria-expanded="true" aria-controls="srch-list" autocomplete="off" spellcheck="false">' +
      '<button type="button" class="srch__x" data-close>Échap</button></div><div class="srch__list" id="srch-list" role="listbox"></div></div>';
    document.body.appendChild(box);
    input = box.querySelector('input'); list = box.querySelector('.srch__list');
    box.addEventListener('click', function (e) { if (e.target.closest('[data-close]')) close(); });
    input.addEventListener('input', render);
    input.addEventListener('keydown', function (e) {
      var as = list.querySelectorAll('.srch__it');
      if (e.key === 'ArrowDown') { e.preventDefault(); sel = Math.min(sel + 1, as.length - 1); mark(); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); sel = Math.max(sel - 1, 0); mark(); }
      else if (e.key === 'Enter' && as[sel]) { e.preventDefault(); location.href = as[sel].href; close(); }
    });
  }
  function open() {
    if (!box) build();
    lastFocus = document.activeElement;
    box.hidden = false; document.documentElement.classList.add('srch-on');
    requestAnimationFrame(function () { box.classList.add('is-on'); input.focus(); input.select(); });
    load().then(render);
  }
  function close() {
    if (!box || box.hidden) return;
    box.classList.remove('is-on'); document.documentElement.classList.remove('srch-on');
    setTimeout(function () { box.hidden = true; }, 160);
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  document.addEventListener('click', function (e) { if (e.target.closest('[data-search]')) { e.preventDefault(); open(); } });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') return close();
    var t = e.target, typing = t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable);
    if ((e.key === '/' && !typing) || (e.key.toLowerCase() === 'k' && (e.ctrlKey || e.metaKey))) { e.preventDefault(); open(); }
  });
})();

// Point rouge « En live » dans le menu quand Viisp streame (decapi.me, sans clé ; résultat gardé 2 min)
(function () {
  var els = document.querySelectorAll('[data-stream]'); if (!els.length) return;
  var CLE = 'rr-stream', DUREE = 120000;
  function poser(on) { els.forEach(function (el) { el.hidden = !on; }); }
  try {
    var c = JSON.parse(sessionStorage.getItem(CLE) || 'null');
    if (c && Date.now() - c.t < DUREE) return poser(c.on);
  } catch (e) {}
  fetch('https://decapi.me/twitch/uptime/viisp', { cache: 'no-store' })
    .then(function (r) { return r.ok ? r.text() : ''; })
    .then(function (t) {
      t = (t || '').toLowerCase();
      var on = !!t && t.indexOf('offline') < 0 && t.indexOf('error') < 0 && t.indexOf('not found') < 0;
      try { sessionStorage.setItem(CLE, JSON.stringify({ on: on, t: Date.now() })); } catch (e) {}
      poser(on);
    })
    .catch(function () {});
})();

// Corrections des joueurs, seulement sur les pages d'infos (assets/corrections.js)
(function () {
  if (!/\/(guides|wiki|batiments|carte|armes|collections|livraisons|revente|decodeurs|peine|planificateur|jeu-en-images|debuter)\//.test(location.pathname)) return;
  var me = document.querySelector('script[src*="assets/site.js"]'); if (!me) return;
  var s = document.createElement('script'); s.src = me.src.replace(/site\.js.*$/, 'corrections.js'); s.async = true;
  document.body.appendChild(s);
})();
