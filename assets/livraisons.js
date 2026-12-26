// Planificateur de livraisons : une catégorie à la fois, fiche collée à la case, plan en bas
(() => {
  const D = JSON.parse(document.getElementById('pl-data').textContent);
  const vue = document.getElementById('pl-view');
  const toile = document.getElementById('pl-canvas');
  const fiche = document.getElementById('pl-detail');
  const N = Object.fromEntries(D.noeuds.map((n) => [n.id, n]));
  const PAD = 200, DEMI = 42, BUS = 90;
  const xs = D.noeuds.map((n) => n.x), ys = D.noeuds.map((n) => n.y);
  const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys);
  const W = maxX - minX + PAD * 2, H = maxY - minY + PAD * 2;
  const X = (x) => x - minX + PAD, Y = (y) => y - minY + PAD;
  const ROM = { 1: 'I', 2: 'II', 3: 'III' };
  const RAR = { 1: 'Commun', 2: 'Peu commun', 3: 'Rare', 4: 'Épique', 5: 'Légendaire', 6: 'Exotique' };
  const NBSP = String.fromCharCode(160);
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const prix = (n) => n ? n.toLocaleString('fr-FR').replace(/\s/g, NBSP) + NBSP + '$' : '—';
  const court = (n) => !n ? 'gratuit' : n >= 1e6 ? (n / 1e6).toLocaleString('fr-FR', { maximumFractionDigits: 1 }) + NBSP + 'M$' : n >= 1e3 ? Math.round(n / 1e3) + NBSP + 'k$' : n + NBSP + '$';
  const CAT = Object.fromEntries(D.cats.map((c) => [c.id, c]));
  const COCHE = '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M3 8.5l3 3 7-7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';

  // dessin : lignes, étiquettes, cases (chaque élément connaît sa catégorie)
  toile.style.width = W + 'px';
  toile.style.height = H + 'px';
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  svg.setAttribute('width', W); svg.setAttribute('height', H);
  toile.appendChild(svg);
  const traits = {};
  const parCat = {};
  const ranger = (el, cat) => { el.dataset.cat = cat; (parCat[cat] ||= []).push(el); };
  const trait = (d, cat, cle) => {
    const p = document.createElementNS(ns, 'path');
    p.setAttribute('d', d); p.setAttribute('class', 'pl-line');
    svg.appendChild(p); ranger(p, cat);
    if (cle) traits[cle] = p;
  };
  const ancre = (c) => (c.up ? -200 : 200);
  for (const c of D.cats) {
    const s = c.up ? -1 : 1;
    for (const n of D.noeuds.filter((n) => n.cat === c.id && !n.req.length)) {
      trait(`M${X(c.x)},${Y(ancre(c))} V${Y(n.y - s * BUS)} H${X(n.x)} V${Y(n.y - s * DEMI)}`, c.id, n.id + '<');
    }
    const e = document.createElement('div');
    e.className = 'pl-cat'; e.textContent = c.nom;
    e.style.left = X(c.x) + 'px'; e.style.top = Y(ancre(c)) + 'px';
    toile.appendChild(e); ranger(e, c.id);
  }
  for (const n of D.noeuds) {
    for (const r of n.req) {
      const p = N[r]; if (!p) continue;
      const s = Math.sign(n.y - p.y) || 1;
      const d = p.x === n.x ? `M${X(p.x)},${Y(p.y + s * DEMI)} V${Y(n.y - s * DEMI)}`
        : `M${X(p.x)},${Y(p.y + s * DEMI)} V${Y(n.y - s * BUS)} H${X(n.x)} V${Y(n.y - s * DEMI)}`;
      trait(d, n.cat, n.id + '<' + r);
    }
  }
  const cases = {};
  for (const n of D.noeuds) {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'pn'; b.dataset.id = n.id;
    b.style.left = X(n.x) + 'px'; b.style.top = Y(n.y) + 'px';
    b.innerHTML = `<span class="tile tile--r${n.r}"><img src="../img/objets/${esc(n.ic)}.webp" width="96" height="96" alt="" loading="lazy" decoding="async"></span>`
      + (n.niv ? `<b title="Colonie niveau ${ROM[n.niv]}">${ROM[n.niv]}</b>` : '') + (n.ans ? `<i>${n.ans} ans</i>` : '')
      + `<span class="pn__n">${esc(n.nom)}</span><span class="pn__p">${court(n.cout)}</span>`;
    toile.appendChild(b); ranger(b, n.cat);
    cases[n.id] = b;
  }

  // fiche collée à sa case
  let choisi = null;
  const placer = () => {
    if (!choisi || fiche.hidden) return;
    const n = N[choisi], r = vue.getBoundingClientRect();
    if (window.innerWidth < 640) { fiche.style.left = ''; fiche.style.top = ''; return; }
    const cx = X(n.x) * k + tx, cy = Y(n.y) * k + ty, demi = DEMI * k;
    const w = fiche.offsetWidth, h = fiche.offsetHeight, m = 12;
    let left = cx + demi + m;
    if (left + w > r.width - m) left = cx - demi - m - w;
    left = Math.max(m, Math.min(left, r.width - w - m));
    const top = Math.max(m, Math.min(cy - demi, r.height - h - m));
    fiche.style.left = left + 'px'; fiche.style.top = top + 'px';
  };

  // déplacement et zoom
  let k = 0.6, tx = 0, ty = 0, cadre = null;
  const poser = () => { toile.style.transform = `translate(${tx}px,${ty}px) scale(${k})`; placer(); };
  const borne = (v) => Math.min(1.6, Math.max(0.12, v));
  const zoomer = (f, px, py) => {
    const r = vue.getBoundingClientRect();
    px ??= r.width / 2; py ??= r.height / 2;
    const nk = borne(k * f);
    tx = px - (px - tx) * (nk / k); ty = py - (py - ty) * (nk / k); k = nk; poser();
  };
  const cadrer = (x0, y0, x1, y1, max = 1) => {
    const r = vue.getBoundingClientRect();
    const w = X(x1) - X(x0) + 200, h = Y(y1) - Y(y0) + 240;
    k = borne(Math.max(Math.min(r.width / w, r.height / h, max), max >= 1 ? 0.55 : 0));
    tx = r.width / 2 - ((X(x0) + X(x1)) / 2) * k; ty = r.height / 2 - ((Y(y0) + Y(y1)) / 2 + 20) * k; poser();
  };
  const recadrer = () => cadre && cadrer(...cadre);
  const doigts = new Map();
  let glisse = false, depart = null, ecart = 0;
  vue.addEventListener('pointerdown', (e) => {
    if (e.target.closest('.pl-detail, .planner__zoom')) return;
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
    glisse = true; vue.classList.add('is-drag'); tx = depart.tx + dx; ty = depart.ty + dy; poser();
  });
  const lacher = (e) => {
    doigts.delete(e.pointerId); vue.classList.remove('is-drag');
    if (!doigts.size) depart = null; else { const p = [...doigts.values()][0]; depart = { x: p.x, y: p.y, tx, ty }; ecart = 0; }
  };
  window.addEventListener('pointerup', lacher);
  window.addEventListener('pointercancel', lacher);
  vue.addEventListener('click', (e) => {
    if (glisse) { e.stopPropagation(); e.preventDefault(); glisse = false; return; }
    if (!e.target.closest('.pn, .pl-detail, .planner__zoom')) fermer();
  }, true);
  vue.addEventListener('wheel', (e) => {
    if (e.target.closest('.pl-detail')) return;
    e.preventDefault();
    const r = vue.getBoundingClientRect();
    zoomer(Math.exp(-e.deltaY * 0.0015), e.clientX - r.left, e.clientY - r.top);
  }, { passive: false });
  vue.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { fermer(); return; }
    const pas = 80;
    const a = { '+': () => zoomer(1.2), '=': () => zoomer(1.2), '-': () => zoomer(1 / 1.2), ArrowLeft: () => { tx += pas; }, ArrowRight: () => { tx -= pas; }, ArrowUp: () => { ty += pas; }, ArrowDown: () => { ty -= pas; } }[e.key];
    if (a && e.target === vue) { e.preventDefault(); a(); poser(); }
  });
  document.getElementById('pl-plus').onclick = () => zoomer(1.25);
  document.getElementById('pl-moins').onclick = () => zoomer(1 / 1.25);
  document.getElementById('pl-tout').onclick = recadrer;
  window.addEventListener('resize', () => { recadrer(); placer(); });

  // catégories
  const onglets = [...document.querySelectorAll('.pl-tabs [data-go]')];
  let catActive = null;
  const montrer = (cat) => {
    catActive = cat;
    onglets.forEach((o) => o.setAttribute('aria-selected', String(o.dataset.go === cat)));
    for (const c in parCat) for (const el of parCat[c]) el.classList.toggle('is-off', !!cat && c !== cat);
    vue.classList.toggle('is-all', !cat);
    const liste = cat ? D.noeuds.filter((n) => n.cat === cat) : D.noeuds;
    const c = CAT[cat];
    const lx = liste.map((n) => n.x).concat(c ? [c.x] : []), ly = liste.map((n) => n.y).concat(c ? [ancre(c)] : []);
    cadre = [Math.min(...lx), Math.min(...ly), Math.max(...lx), Math.max(...ly), cat ? 1 : 0.6];
    recadrer();
  };
  onglets.forEach((o) => o.addEventListener('click', () => { fermer(); montrer(o.dataset.go); }));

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
  const vide = document.getElementById('pl-list').innerHTML;
  // livraisons déjà débloquées dans la partie : elles ne coûtent plus rien
  const CLE_FAIT = 'robrun-faites';
  let fait = new Set();
  try { fait = new Set(JSON.parse(localStorage.getItem(CLE_FAIT) || '[]').filter((i) => N[i])); } catch (_) { /* rien */ }
  const marquer = (id) => {
    if (fait.has(id)) { for (const i of [...fait]) if (avant([i]).has(id)) fait.delete(i); }
    else for (const i of avant([id])) fait.add(i);
    localStorage.setItem(CLE_FAIT, JSON.stringify([...fait]));
    window.PARTIE?.changer();
    majPlan();
  };
  // un plan reçu par lien s'affiche sans écraser le sien
  const recu = (new URLSearchParams(location.search).get('plan') || '').split(',').filter((i) => N[i]);
  let partage = recu.length > 0;
  if (partage) plan = new Set(recu);
  const ordre = (ids) => {
    const reste = new Set(ids), sortie = [];
    while (reste.size) {
      const prets = [...reste].filter((i) => !N[i].req.some((r) => reste.has(r)));
      if (!prets.length) { sortie.push(...reste); break; }
      prets.sort((a, b) => (N[a].niv || 0) - (N[b].niv || 0) || N[a].cout - N[b].cout);
      sortie.push(prets[0]); reste.delete(prets[0]);
    }
    return sortie;
  };
  const majPlan = () => {
    if (!partage) { localStorage.setItem(CLE, JSON.stringify([...plan])); window.PARTIE?.changer(); }
    const chemin = avant(plan);
    const tout = new Set([...chemin].filter((i) => !fait.has(i)));
    const achat = [...plan].reduce((s, i) => s + (N[i].achat || 0), 0);
    let cout = 0, niv = 0, ans = 0;
    for (const i of tout) { const n = N[i]; cout += n.cout; niv = Math.max(niv, n.niv || 0); ans = Math.max(ans, n.ans || 0); }
    document.getElementById('pl-cout').textContent = cout ? prix(cout) : '0' + NBSP + '$';
    document.getElementById('pl-nb').textContent = tout.size;
    document.getElementById('pl-niv').textContent = niv ? 'niveau ' + ROM[niv] : '—';
    document.getElementById('pl-ans').textContent = ans + (ans > 1 ? ' ans' : ' an');
    document.getElementById('pl-achat').textContent = achat ? prix(achat) : '0' + NBSP + '$';
    document.getElementById('pl-actions').hidden = !plan.size;
    document.getElementById('pl-garder').hidden = !partage;
    document.querySelector('.pl-plan__t').textContent = partage ? 'Plan partagé' : 'Mon plan';
    document.getElementById('ordre').hidden = !plan.size;
    document.getElementById('pl-reste').textContent = tout.size
      ? `${tout.size} livraison${tout.size > 1 ? 's' : ''} à rechercher pour ${prix(cout) === '—' ? '0' + NBSP + '$' : prix(cout)}${achat ? `, puis ${prix(achat)} pour acheter ce que tu as choisi` : ''}.`
      : `Tout est débloqué${achat ? ` : il reste ${prix(achat)} d'achat` : ''}.`;
    document.getElementById('pl-etapes').innerHTML = ordre(tout).map((i) => { const n = N[i];
      const c = [n.niv ? 'colonie ' + ROM[n.niv] : '', n.ans ? n.ans + ' ans de peine' : ''].filter(Boolean).join(' · ');
      return `<li><span class="tile tile--r${n.r}"><img src="../img/objets/${esc(n.ic)}.webp" width="96" height="96" alt="" loading="lazy"></span><span><button type="button" class="pl-nom" data-pick="${i}">${esc(n.nom)}</button>${c ? `<small>${c}</small>` : ''}</span><b>${n.cout ? prix(n.cout) : 'gratuit'}</b><button type="button" class="btn btn--secondary btn--sm" data-fait="${i}" aria-label="${esc(n.nom)} : c'est débloqué"><span>C'est débloqué</span></button></li>`; }).join('');
    document.getElementById('pl-fait').textContent = `${fait.size} livraison${fait.size > 1 ? 's' : ''} débloquée${fait.size > 1 ? 's' : ''} sur ${D.noeuds.length}`;
    document.getElementById('pl-oublier').hidden = !fait.size;
    document.getElementById('pl-list').innerHTML = plan.size ? [...plan].map((i) =>
      `<li><button type="button" class="pl-pill" data-pick="${i}"><img src="../img/objets/${esc(N[i].ic)}.webp" width="96" height="96" alt="">${esc(N[i].nom)}</button><button type="button" class="pl-x" data-del="${i}" aria-label="Retirer ${esc(N[i].nom)}">×</button></li>`).join('')
      + ((plus) => plus ? `<li class="muted">+ ${plus} étape${plus > 1 ? 's' : ''} d'avant comptée${plus > 1 ? 's' : ''}</li>` : '')([...tout].filter((i) => !plan.has(i)).length) : vide;
    for (const i in cases) { cases[i].classList.toggle('is-plan', chemin.has(i)); cases[i].classList.toggle('is-fait', fait.has(i)); }
    if (choisi) detail(choisi, false);
  };
  document.getElementById('pl-clear').onclick = () => { plan.clear(); majPlan(); };
  document.getElementById('pl-garder').onclick = () => { partage = false; majPlan(); history.replaceState(null, '', location.pathname); };
  document.getElementById('pl-oublier').onclick = () => { fait.clear(); localStorage.removeItem(CLE_FAIT); window.PARTIE?.changer(); majPlan(); };
  document.getElementById('pl-lien').onclick = (e) => {
    const b = e.currentTarget, dit = (m) => { b.textContent = m; setTimeout(() => { b.textContent = 'Copier le lien du plan'; }, 1600); };
    navigator.clipboard.writeText(location.origin + location.pathname + '?plan=' + [...plan].join(',')).then(() => dit('Lien copié'), () => dit('Copie refusée'));
  };

  const surligner = (id) => {
    for (const i in cases) cases[i].classList.toggle('is-sel', i === id);
    for (const c in traits) traits[c].classList.remove('is-on');
    if (!id) return;
    for (const i of avant([id])) {
      if (!N[i].req.length && traits[i + '<']) traits[i + '<'].classList.add('is-on');
      for (const r of N[i].req) traits[i + '<' + r]?.classList.add('is-on');
    }
  };
  function fermer() {
    if (!choisi) return;
    choisi = null; fiche.hidden = true; surligner(null);
    history.replaceState(null, '', location.pathname);
  }
  const pastille = (i) => N[i] ? `<button type="button" class="pl-ln" data-pick="${i}"><img src="../img/objets/${esc(N[i].ic)}.webp" width="96" height="96" alt="">${esc(N[i].nom)}</button>` : '';
  const detail = (id, bouger = true) => {
    const n = N[id]; if (!n) return;
    if (bouger && catActive && n.cat !== catActive) montrer(n.cat);
    choisi = id;
    surligner(id);
    const chemin = avant([id]);
    const coutChemin = [...chemin].reduce((s, i) => s + (fait.has(i) ? 0 : N[i].cout), 0);
    const nivMax = Math.max(0, ...[...chemin].map((i) => N[i].niv || 0));
    const dans = plan.has(id);
    const conds = [n.req.length ? 'Débloquer les livraisons d\'avant' : 'Aucune livraison à débloquer avant'];
    if (n.niv) conds.push(`Habiter une colonie de niveau ${ROM[n.niv]} ou plus`);
    if (n.ans) conds.push(`Avoir ${n.ans} ans de peine au compteur`);
    fiche.className = `pl-detail rar--${n.r}`;
    fiche.innerHTML = `<div class="pl-d__head"><h2>${esc(n.nom)}</h2>
        <p><span class="rar rar--${n.r}">${RAR[n.r] || ''}</span>${n.type ? ' · ' + esc(n.type) : ''}${n.taille ? ' · ' + esc(n.taille) : ''}</p>
        <button type="button" class="pl-close" aria-label="Fermer">×</button></div>
      <div class="pl-d__body">
        ${n.desc ? `<p class="pl-desc">${n.desc}</p>` : ''}
        <div class="pl-cond"><p class="pl-cond__prix">Recherche <b>${prix(n.cout)}</b></p>
          <ul>${conds.map((c) => `<li>${COCHE}${c}</li>`).join('')}</ul></div>
        ${n.achat ? `<p class="pl-buy">Puis s'achète au marché noir pour <b>${prix(n.achat)}</b></p>` : ''}
      </div>
      <div class="pl-d__foot">
        <dl class="pl-facts"><div><dt>Total pour l'atteindre</dt><dd>${prix(coutChemin)}</dd></div><div><dt>Livraisons</dt><dd>${chemin.size}</dd></div><div><dt>Colonie</dt><dd>${nivMax ? ROM[nivMax] : '—'}</dd></div></dl>
        ${n.req.length ? `<div class="pl-req"><span>Après</span><div>${n.req.map(pastille).join('')}</div></div>` : ''}
        ${n.deb.length ? `<div class="pl-req"><span>Ouvre</span><div>${n.deb.map(pastille).join('')}</div></div>` : ''}
        <div class="pl-act"><button class="btn ${dans ? 'btn--secondary' : 'btn--primary'}" type="button" id="pl-add"><span>${dans ? 'Retirer du plan' : '+ Ajouter au plan'}</span></button>
        <button class="btn btn--secondary" type="button" id="pl-ok" aria-pressed="${fait.has(id)}"><span>${fait.has(id) ? 'Débloquée' : 'Déjà débloquée ?'}</span></button>
        ${n.slug ? `<a class="pl-ext" href="../wiki/${esc(n.slug)}.html" aria-label="Fiche de l'objet"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M9 3h4v4M13 3L7 9M11 9v4H3V5h4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></a>` : ''}</div>
      </div>`;
    fiche.hidden = false;
    fiche.querySelector('.pl-close').onclick = fermer;
    document.getElementById('pl-add').onclick = () => { dans ? plan.delete(id) : plan.add(id); majPlan(); };
    document.getElementById('pl-ok').onclick = () => marquer(id);
    if (bouger) {
      const r = vue.getBoundingClientRect(), sx = X(n.x) * k + tx, sy = Y(n.y) * k + ty;
      if (sx < 60 || sx > r.width - 60 || sy < 60 || sy > r.height - 60) { tx = r.width * 0.3 - X(n.x) * k; ty = r.height * 0.35 - Y(n.y) * k; }
      toile.style.transform = `translate(${tx}px,${ty}px) scale(${k})`;
      history.replaceState(null, '', '#' + id);
    }
    placer();
  };
  toile.addEventListener('click', (e) => { const b = e.target.closest('.pn'); if (b) detail(b.dataset.id); });
  document.addEventListener('click', (e) => {
    const a = e.target.closest('[data-pick]');
    if (a) { e.preventDefault(); detail(a.dataset.pick); if (!vue.contains(a)) vue.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); }
    const f = e.target.closest('[data-fait]');
    if (f) { marquer(f.dataset.fait); return; }
    const d = e.target.closest('[data-del]');
    if (d) { plan.delete(d.dataset.del); majPlan(); }
  });

  // recherche : choisir un nom ouvre sa fiche
  const q = document.getElementById('pl-q');
  const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  const ouvrir = (t) => {
    const n = D.noeuds.find((n) => norm(n.nom) === t) || D.noeuds.find((n) => norm(n.nom).includes(t));
    if (n) { montrer(n.cat); detail(n.id); }
  };
  q.addEventListener('input', () => {
    const t = norm(q.value.trim());
    for (const i in cases) cases[i].classList.toggle('is-dim', !!t && !norm(N[i].nom).includes(t));
    if (t && D.noeuds.some((n) => norm(n.nom) === t)) { ouvrir(t); q.blur(); }
  });
  q.addEventListener('keydown', (e) => { if (e.key === 'Enter') { const t = norm(q.value.trim()); if (t) ouvrir(t); } });

  // connecté avec Discord : le plan et les livraisons débloquées suivent le compte (partie.js)
  window.PARTIE?.ecouter((quoi) => {
    if (quoi !== 'charge' && quoi !== 'conflit') return;
    const relire = (c) => { try { return new Set(JSON.parse(localStorage.getItem(c) || '[]').filter((i) => N[i])); } catch (_) { return new Set(); } };
    if (!partage) plan = relire(CLE);
    fait = relire(CLE_FAIT);
    majPlan();
  });

  // départ
  majPlan();
  window.PARTIE?.charger();
  const h = decodeURIComponent(location.hash.slice(1));
  requestAnimationFrame(() => {
    if (N[h]) { montrer(N[h].cat); detail(h); }
    else montrer(CAT[h] ? h : 'custom_node_gadjets');
  });
})();
