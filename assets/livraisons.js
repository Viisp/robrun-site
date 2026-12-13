// Planificateur de livraisons : arbre déplaçable, fiche de la case choisie, plan avec étapes d'avant
(() => {
  const D = JSON.parse(document.getElementById('pl-data').textContent);
  const vue = document.getElementById('pl-view');
  const toile = document.getElementById('pl-canvas');
  const N = Object.fromEntries(D.noeuds.map((n) => [n.id, n]));
  const PAD = 160, DEMI = 42, BUS = 90;
  const xs = D.noeuds.map((n) => n.x).concat(D.cats.map((c) => c.x)), ys = D.noeuds.map((n) => n.y);
  const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys);
  const W = maxX - minX + PAD * 2, H = maxY - minY + PAD * 2;
  const X = (x) => x - minX + PAD, Y = (y) => y - minY + PAD;
  const ROM = { 1: 'I', 2: 'II', 3: 'III' };
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const prix = (n) => n ? n.toLocaleString('fr-FR').replace(/\s/g, ' ') + ' $' : '—';

  // dessin
  toile.style.width = W + 'px';
  toile.style.height = H + 'px';
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  svg.setAttribute('width', W); svg.setAttribute('height', H);
  toile.appendChild(svg);
  const traits = {};
  const trait = (d, cle) => {
    const p = document.createElementNS(ns, 'path');
    p.setAttribute('d', d); p.setAttribute('class', 'pl-line');
    svg.appendChild(p);
    if (cle) traits[cle] = p;
  };
  const cx = D.cats.map((c) => c.x).concat([D.larry]);
  trait(`M${X(Math.min(...cx))},${Y(0)} H${X(Math.max(...cx))}`);
  const etiquette = (cls, txt, x, y) => {
    const e = document.createElement('div');
    e.className = cls; e.textContent = txt;
    e.style.left = X(x) + 'px'; e.style.top = Y(y) + 'px';
    toile.appendChild(e);
  };
  for (const c of D.cats) {
    const s = c.up ? -1 : 1;
    trait(`M${X(c.x)},${Y(0)} V${Y(s * 200)}`);
    for (const n of D.noeuds.filter((n) => n.cat === c.id && !n.req.length)) {
      trait(`M${X(c.x)},${Y(s * 200)} V${Y(n.y - s * BUS)} H${X(n.x)} V${Y(n.y - s * DEMI)}`, n.id + '<');
    }
    etiquette('pl-cat', c.nom, c.x, s * 200);
  }
  etiquette('pl-larry', 'Larry', D.larry, 0);
  for (const n of D.noeuds) {
    for (const r of n.req) {
      const p = N[r]; if (!p) continue;
      const s = Math.sign(n.y - p.y) || 1;
      const d = p.x === n.x ? `M${X(p.x)},${Y(p.y + s * DEMI)} V${Y(n.y - s * DEMI)}`
        : `M${X(p.x)},${Y(p.y + s * DEMI)} V${Y(n.y - s * BUS)} H${X(n.x)} V${Y(n.y - s * DEMI)}`;
      trait(d, n.id + '<' + r);
    }
  }
  const cases = {};
  for (const n of D.noeuds) {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'pn'; b.dataset.id = n.id;
    b.style.left = X(n.x) + 'px'; b.style.top = Y(n.y) + 'px';
    b.setAttribute('aria-label', `${n.nom}, recherche ${prix(n.cout)}`);
    b.innerHTML = `<span class="tile tile--r${n.r}"><img src="../img/objets/${esc(n.ic)}.webp" width="96" height="96" alt="" loading="lazy" decoding="async"></span>`
      + (n.niv ? `<b>${ROM[n.niv]}</b>` : '') + (n.ans ? `<i>${n.ans} ans</i>` : '');
    toile.appendChild(b);
    cases[n.id] = b;
  }

  // déplacement et zoom
  let k = 0.55, tx = 0, ty = 0;
  const poser = () => { toile.style.transform = `translate(${tx}px,${ty}px) scale(${k})`; };
  const borne = (v) => Math.min(1.6, Math.max(0.15, v));
  const zoomer = (f, px, py) => {
    const r = vue.getBoundingClientRect();
    px ??= r.width / 2; py ??= r.height / 2;
    const nk = borne(k * f);
    tx = px - (px - tx) * (nk / k); ty = py - (py - ty) * (nk / k); k = nk; poser();
  };
  const centrer = (x, y, nk = k) => {
    const r = vue.getBoundingClientRect();
    k = borne(nk); tx = r.width / 2 - X(x) * k; ty = r.height / 2 - Y(y) * k; poser();
  };
  const toutVoir = () => {
    const r = vue.getBoundingClientRect();
    k = borne(Math.min(r.width / W, r.height / H) * 0.96);
    tx = (r.width - W * k) / 2; ty = (r.height - H * k) / 2; poser();
  };
  const doigts = new Map();
  let glisse = false, depart = null, ecart = 0;
  vue.addEventListener('pointerdown', (e) => {
    doigts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    glisse = false; depart = { x: e.clientX, y: e.clientY, tx, ty };
    if (doigts.size === 2) { const [a, b] = [...doigts.values()]; ecart = Math.hypot(a.x - b.x, a.y - b.y); }
  });
  window.addEventListener('pointermove', (e) => {
    if (!doigts.has(e.pointerId) || !depart) return;
    doigts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (doigts.size === 2) {
      const [a, b] = [...doigts.values()], d = Math.hypot(a.x - b.x, a.y - b.y), r = vue.getBoundingClientRect();
      if (ecart) zoomer(d / ecart, (a.x + b.x) / 2 - r.left, (a.y + b.y) / 2 - r.top);
      ecart = d; glisse = true; return;
    }
    const dx = e.clientX - depart.x, dy = e.clientY - depart.y;
    if (!glisse && Math.hypot(dx, dy) < 5) return;
    glisse = true; tx = depart.tx + dx; ty = depart.ty + dy; poser();
  });
  const lacher = (e) => { doigts.delete(e.pointerId); if (!doigts.size) depart = null; else { const p = [...doigts.values()][0]; depart = { x: p.x, y: p.y, tx, ty }; ecart = 0; } };
  window.addEventListener('pointerup', lacher);
  window.addEventListener('pointercancel', lacher);
  vue.addEventListener('click', (e) => { if (glisse) { e.stopPropagation(); e.preventDefault(); glisse = false; } }, true);
  vue.addEventListener('wheel', (e) => {
    e.preventDefault();
    const r = vue.getBoundingClientRect();
    zoomer(Math.exp(-e.deltaY * 0.0015), e.clientX - r.left, e.clientY - r.top);
  }, { passive: false });
  vue.addEventListener('keydown', (e) => {
    const pas = 80;
    const a = { '+': () => zoomer(1.2), '=': () => zoomer(1.2), '-': () => zoomer(1 / 1.2), ArrowLeft: () => { tx += pas; }, ArrowRight: () => { tx -= pas; }, ArrowUp: () => { ty += pas; }, ArrowDown: () => { ty -= pas; } }[e.key];
    if (a && e.target === vue) { e.preventDefault(); a(); poser(); }
  });
  document.getElementById('pl-plus').onclick = () => zoomer(1.25);
  document.getElementById('pl-moins').onclick = () => zoomer(1 / 1.25);
  document.getElementById('pl-tout').onclick = toutVoir;

  // plan
  const CLE = 'robrun-plan';
  let plan = new Set();
  try { plan = new Set(JSON.parse(localStorage.getItem(CLE) || '[]').filter((i) => N[i])); } catch (_) { /* rien */ }
  const avant = (ids) => {
    const vu = new Set();
    const pile = [...ids];
    while (pile.length) { const i = pile.pop(); if (vu.has(i) || !N[i]) continue; vu.add(i); pile.push(...N[i].req); }
    return vu;
  };
  const majPlan = () => {
    localStorage.setItem(CLE, JSON.stringify([...plan]));
    const tout = avant(plan);
    let cout = 0, niv = 0, ans = 0;
    for (const i of tout) { const n = N[i]; cout += n.cout; niv = Math.max(niv, n.niv || 0); ans = Math.max(ans, n.ans || 0); }
    document.getElementById('pl-cout').textContent = prix(cout) === '—' ? '0 $' : prix(cout);
    document.getElementById('pl-nb').textContent = tout.size;
    document.getElementById('pl-niv').textContent = niv ? 'niveau ' + ROM[niv] : '—';
    document.getElementById('pl-ans').textContent = ans + (ans > 1 ? ' ans' : ' an');
    document.getElementById('pl-clear').hidden = !plan.size;
    document.getElementById('pl-list').innerHTML = [...plan].map((i) =>
      `<li><a href="#${i}" data-pick="${i}">${esc(N[i].nom)}</a><button type="button" data-del="${i}" aria-label="Retirer ${esc(N[i].nom)}">×</button></li>`).join('')
      + (tout.size > plan.size ? `<li class="muted">+ ${tout.size - plan.size} étape${tout.size - plan.size > 1 ? 's' : ''} à débloquer avant</li>` : '');
    for (const i in cases) cases[i].classList.toggle('is-plan', tout.has(i));
    if (choisi) detail(choisi, false);
  };
  document.getElementById('pl-clear').onclick = () => { plan.clear(); majPlan(); };

  // fiche
  let choisi = null;
  const zone = document.getElementById('pl-detail');
  const detail = (id, bouger = true) => {
    const n = N[id]; if (!n) return;
    choisi = id;
    const chemin = avant([id]);
    for (const i in cases) cases[i].classList.toggle('is-sel', i === id);
    for (const c in traits) traits[c].classList.remove('is-on');
    for (const i of chemin) {
      if (!N[i].req.length && traits[i + '<']) traits[i + '<'].classList.add('is-on');
      for (const r of N[i].req) traits[i + '<' + r]?.classList.add('is-on');
    }
    const lien = (i) => N[i] ? `<a href="#${i}" data-pick="${i}">${esc(N[i].nom)}</a>` : esc(i);
    const autre = [...chemin].filter((i) => i !== id);
    const coutChemin = [...chemin].reduce((s, i) => s + N[i].cout, 0);
    const dans = plan.has(id);
    zone.innerHTML = `<div class="pl-top"><span class="tile tile--r${n.r}"><img src="../img/objets/${esc(n.ic)}.webp" width="96" height="96" alt=""></span>
      <div><h2>${esc(n.nom)}</h2><p>${esc(n.type)}${n.neuf ? ' · nouveau' : ''}</p></div></div>
      ${n.desc ? `<p class="pl-desc">${n.desc}</p>` : ''}
      <dl class="facts"><div><dt>Recherche</dt><dd>${prix(n.cout)}</dd></div><div><dt>Achat</dt><dd>${prix(n.achat)}</dd></div>
      <div><dt>Colonie</dt><dd>${n.niv ? 'niveau ' + ROM[n.niv] : 'aucune'}</dd></div><div><dt>Peine</dt><dd>${n.ans ? n.ans + ' ans' : 'aucune'}</dd></div></dl>
      <p class="pl-req">Débloquer avant : ${n.req.length ? n.req.map(lien).join(', ') : 'rien'}${autre.length > n.req.length ? ` (${autre.length} étapes en tout, ${prix(coutChemin)} avec celle-ci)` : ''}</p>
      ${n.deb.length ? `<p class="pl-req">Débloque ensuite : ${n.deb.map(lien).join(', ')}</p>` : ''}
      <button class="btn ${dans ? 'btn--secondary' : 'btn--primary'}" type="button" id="pl-add"><span>${dans ? 'Retirer du plan' : 'Ajouter au plan'}</span></button>
      ${n.slug ? `<a class="link t-small" href="../wiki/${esc(n.slug)}.html">Fiche de l'objet</a>` : ''}`;
    document.getElementById('pl-add').onclick = () => { dans ? plan.delete(id) : plan.add(id); majPlan(); };
    if (bouger) { centrer(n.x, n.y, Math.max(k, 0.8)); history.replaceState(null, '', '#' + id); }
  };
  toile.addEventListener('click', (e) => { const b = e.target.closest('.pn'); if (b) detail(b.dataset.id); });
  document.addEventListener('click', (e) => {
    const a = e.target.closest('[data-pick]');
    if (a) { e.preventDefault(); detail(a.dataset.pick); if (window.innerWidth < 1024) vue.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
    const d = e.target.closest('[data-del]');
    if (d) { plan.delete(d.dataset.del); majPlan(); }
  });
  document.querySelectorAll('[data-go]').forEach((b) => b.addEventListener('click', () => {
    const c = D.cats.find((c) => c.id === b.dataset.go);
    const s = D.noeuds.filter((n) => n.cat === c.id), ys2 = s.map((n) => n.y);
    centrer(c.x, (Math.min(...ys2) + Math.max(...ys2)) / 2, 0.5);
  }));

  // recherche
  const q = document.getElementById('pl-q');
  const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  q.addEventListener('input', () => {
    const t = norm(q.value.trim());
    for (const i in cases) cases[i].classList.toggle('is-dim', !!t && !norm(N[i].nom).includes(t));
  });
  q.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter') return;
    const t = norm(q.value.trim());
    const n = t && D.noeuds.find((n) => norm(n.nom).includes(t));
    if (n) detail(n.id);
  });

  // départ
  majPlan();
  const h = decodeURIComponent(location.hash.slice(1));
  requestAnimationFrame(() => { if (N[h]) detail(h); else centrer(D.larry + 600, 0, 0.5); });
})();
