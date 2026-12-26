/* Page « Mon wipe » : affiche et modifie la partie gardée par partie.js. */
(() => {
  'use strict';
  const racine = document.getElementById('mw'); if (!racine) return;
  const q = s => racine.querySelector(s), qq = s => [...racine.querySelectorAll(s)];
  const SEMAINE = 7 * 86400, NB = '\u00a0', TYPES = ['Classique', 'Vétéran'], ROM = ['', 'I', 'II', 'III'];
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const prix = n => n.toLocaleString('fr-FR').replace(/\s/g, NB) + NB + '$';
  const pl = (n, mot) => `${n} ${mot}${n > 1 ? 's' : ''}`;
  const maintenant = () => Math.floor(Date.now() / 1000), pad = n => String(n).padStart(2, '0');
  const quand = new Intl.DateTimeFormat('fr-FR', { weekday: 'long', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' });
  const date = s => quand.format(new Date(s * 1000));
  const N = Object.fromEntries(JSON.parse(document.getElementById('mw-data').textContent).map(([id, nom, ic, r, req, cout, niv, ans]) => [id, { id, nom, ic, r, req, cout, niv, ans }]));
  const G = () => PARTIE.g;
  const lire = k => { try { return JSON.parse(localStorage.getItem(k)) || []; } catch { return []; } };
  const msg = t => { q('[data-msg]').textContent = t || ''; };

  // ---------- serveur ----------
  let D = null, change = false;
  const serveurs = () => D ? Promise.resolve(D) : fetch('../assets/serveurs.json').then(r => r.json()).then(d => D = d);
  function serveur() {
    const s = G().s, boite = q('[data-serveur]');
    q('[data-form]').hidden = !!s && !change; q('[data-choix]').innerHTML = '';
    if (!s) { boite.innerHTML = '<h2>Mon serveur</h2><p class="col-info">En jeu, appuie sur <kbd>Échap</kbd> : le numéro est en haut à droite, sous ton pseudo.</p>'; return; }
    const fin = s[4] + SEMAINE;
    boite.innerHTML = `<article class="wp-card"><div class="mw-tete"><p class="wp-card__id t-mono">${s[0]} ${s[2]} <span class="wp-tag">${TYPES[s[1]]}</span></p><button type="button" class="link-btn" data-changer>${change ? 'Annuler' : 'Changer'}</button></div>`
      + `<h2 class="wp-card__nom">${esc(s[3])}</h2><p class="wp-card__cpt t-mono" data-cpt></p><div class="wp-bar" aria-hidden="true"><span></span></div>`
      + `<p class="t-small muted" data-quand></p><button type="button" class="btn btn--primary" data-wipe hidden><span>Repartir à zéro</span></button></article>`;
    q('[data-quand]').textContent = fin > maintenant() ? 'Wipe ' + date(fin) : 'Il a wipé ' + date(fin);
    tic();
  }
  function tic() {
    const s = G().s, c = q('[data-cpt]'); if (!s || !c) return;
    const r = s[4] + SEMAINE - maintenant(), fini = r <= 0;
    q('.wp-bar span').style.width = Math.min(100, Math.max(0, 100 - r / SEMAINE * 100)).toFixed(1) + '%';
    if (fini) { c.textContent = 'Wipé'; if (q('[data-wipe]').hidden) { q('[data-wipe]').hidden = false; q('[data-quand]').textContent = 'Il a wipé ' + date(s[4] + SEMAINE); } return; }
    const j = Math.floor(r / 86400);
    c.innerHTML = (j ? `<b>${j}</b> j ` : '') + `<b>${pad(Math.floor(r % 86400 / 3600))}</b> h <b>${pad(Math.floor(r % 3600 / 60))}</b> min <b>${pad(r % 60)}</b> s`;
  }
  function suivre(s) { G().s = s; change = false; PARTIE.changer(); serveur(); msg(''); }
  let trouves = [];
  function proposer(l) {
    trouves = l;
    q('[data-choix]').innerHTML = `<p class="col-info">${l.length} serveurs portent ce numéro. Lequel est le tien ?</p><div class="mw-choix">${l.map((s, i) => `<button type="button" class="btn btn--secondary" data-prendre="${i}"><span>${s[0]} ${s[2]} · ${TYPES[s[1]]} · ${esc(s[3])}</span></button>`).join('')}</div>`;
  }
  async function chercher(txt, type) {
    const t = txt.toUpperCase().trim(), n = +(/(\d{3,5})\s*$/.exec(t) || [])[1], reg = (/^(EU|US|NA)/.exec(t) || [])[1]?.replace('NA', 'US');
    if (!n) return msg('Tape le numéro de ton serveur, par exemple EU-0 2035.');
    msg('Je cherche…');
    try { await serveurs(); } catch { return msg('La liste des serveurs ne répond pas. Réessaie.'); }
    const ok = s => s[2] === n && (!reg || s[0] === reg) && (type == null || s[1] === type);
    const l = D.s.filter(ok); msg('');
    if (l.length === 1) return suivre(l[0].slice(0, 5));
    if (l.length) return proposer(l.map(s => s.slice(0, 5)));
    if (D.f.some(ok)) return msg('Ce serveur a déjà wipé.');
    msg('Je cherche…');
    try {
      const r = reg || 'EU', j = await fetch('https://robrunstatus.com/api/server-estimate?id=' + encodeURIComponent(`${r}-0 ${n}`)).then(x => x.json());
      if (!j?.known || !j.opened || j.raided) throw 0;
      suivre([r, 0, n, 'Serveur ' + n, j.opened]);
    } catch { msg('Serveur introuvable. Vérifie le numéro et la région (EU ou US). S\'il vient d\'ouvrir, réessaie dans une heure.'); }
  }

  // ---------- collections ----------
  const cartes = qq('[data-col]').map(el => ({ el, k: el.dataset.col, r: el.dataset.rang, cases: [...el.querySelectorAll('input')], etat: el.querySelector('[data-etat]'), b: el.querySelector('[data-vendre]') }));
  let onglet = null; const rendues = {};
  function bas(c) {
    const n = (G().col[c.k] || []).length, tout = c.cases.length, plein = n === tout;
    c.etat.textContent = rendues[c.k] ? 'Vendue' : plein ? 'Complète' : `${n} sur ${tout}`;
    c.etat.className = plein || rendues[c.k] ? 'mw-ok' : 'muted';
    c.b.hidden = !plein && !rendues[c.k]; c.b.firstChild.textContent = rendues[c.k] ? 'Annuler' : 'Caisse vendue';
  }
  function compteurs() {
    const n = cartes.filter(c => G().col[c.k]?.length).length;
    q('[data-ncours]').textContent = n ? n : ''; q('[data-vendues]').textContent = G().v ? pl(G().v, 'caisse') + (G().v > 1 ? ' vendues' : ' vendue') + ' ce wipe' : '';
  }
  function montrer(r) {
    onglet = r;
    qq('.mw-onglets button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.r === r)));
    let n = 0;
    cartes.forEach(c => { const v = r === 'cours' ? !!G().col[c.k]?.length : c.r === r; c.el.hidden = !v; if (v) n++; });
    q('[data-info]').textContent = r !== 'cours' ? 'Coche les objets que tu as déjà.' : n ? '' : 'Rien en cours : choisis Or, Épique ou Normale et coche un objet.';
  }
  function collections() {
    cartes.forEach(c => { const l = G().col[c.k] || []; c.cases.forEach((x, i) => { x.checked = l.includes(i); }); bas(c); });
    compteurs(); montrer(onglet || (cartes.some(c => G().col[c.k]?.length) ? 'cours' : 'or'));
  }
  cartes.forEach(c => {
    c.el.addEventListener('change', () => {
      const l = c.cases.flatMap((x, i) => x.checked ? [i] : []); delete rendues[c.k];
      if (l.length) G().col[c.k] = l; else delete G().col[c.k];
      bas(c); compteurs(); PARTIE.changer();
    });
    c.b.addEventListener('click', () => {
      if (rendues[c.k]) { G().col[c.k] = c.cases.map((_, i) => i); G().v = Math.max(0, G().v - 1); delete rendues[c.k]; }
      else { delete G().col[c.k]; G().v = (G().v || 0) + 1; rendues[c.k] = true; }
      c.cases.forEach(x => { x.checked = !rendues[c.k]; }); bas(c); compteurs(); PARTIE.changer();
    });
  });
  q('.mw-onglets').addEventListener('click', e => { const b = e.target.closest('button'); if (b) montrer(b.dataset.r); });

  // ---------- livraisons ----------
  const avant = ids => { const vu = new Set(), pile = [...ids]; while (pile.length) { const i = pile.pop(); if (vu.has(i) || !N[i]) continue; vu.add(i); pile.push(...N[i].req); } return vu; };
  function ordre(ids) {
    const reste = new Set(ids), sortie = [];
    while (reste.size) {
      const prets = [...reste].filter(i => !N[i].req.some(r => reste.has(r))).sort((a, b) => N[a].niv - N[b].niv || N[a].cout - N[b].cout);
      const i = prets[0] ?? [...reste][0]; sortie.push(i); reste.delete(i);
    }
    return sortie;
  }
  function resume() {
    const chemin = avant(lire('robrun-plan')), f = new Set(lire('robrun-faites')), r = [...chemin].filter(i => !f.has(i));
    q('[data-reste]').innerHTML = !chemin.size ? 'Ton plan est vide. <a class="link" href="../livraisons/">Choisis ce que tu veux débloquer</a>, ça s\'affichera ici.'
      : r.length ? `Encore <b>${pl(r.length, 'livraison')}</b> à débloquer, pour <b>${prix(r.reduce((s, i) => s + N[i].cout, 0))}</b> de recherche.` : 'Tout ton plan est débloqué.';
    qq('[data-liv] input').forEach(x => { x.checked = f.has(x.dataset.id); });
  }
  function livraisons() {
    const f = new Set(lire('robrun-faites')), chemin = avant(lire('robrun-plan'));
    const l = [...ordre([...chemin].filter(i => !f.has(i))), ...ordre([...chemin].filter(i => f.has(i)))];
    q('[data-liv]').innerHTML = l.map(i => { const n = N[i], c = [n.niv ? 'colonie ' + ROM[n.niv] : '', n.ans ? n.ans + ' ans de peine' : ''].filter(Boolean).join(' · ');
      return `<li><label class="mw-obj"><input type="checkbox" data-id="${esc(i)}"><span class="tile tile--r${n.r}"><img src="../img/objets/${esc(n.ic)}.webp" width="96" height="96" alt="" loading="lazy"></span><span class="col__nom">${esc(n.nom)}${c ? `<small>${c}</small>` : ''}</span><span class="col__prix">${n.cout ? prix(n.cout) : 'gratuit'}</span></label></li>`; }).join('');
    resume();
  }
  q('[data-liv]').addEventListener('change', e => {
    const id = e.target.dataset.id, f = new Set(lire('robrun-faites'));
    if (e.target.checked) avant([id]).forEach(i => f.add(i));             // débloquée : celles d'avant le sont forcément
    else [...f].forEach(i => { if (avant([i]).has(id)) f.delete(i); });
    localStorage.setItem('robrun-faites', JSON.stringify([...f])); resume(); PARTIE.changer();
  });

  // ---------- compte, remise à zéro ----------
  const sur = v => { q('[data-sur]').hidden = !v; q('[data-actions]').hidden = v; };
  function tout() { serveur(); collections(); livraisons(); q('[data-pseudo]').textContent = PARTIE.pseudo; }
  function dedans(v) { q('[data-dedans]').hidden = !v; q('[data-dehors]').hidden = v; }
  function raz() {
    Object.assign(G(), { s: null, col: {}, v: 0 }); localStorage.setItem('robrun-faites', '[]');
    Object.keys(rendues).forEach(k => delete rendues[k]); onglet = null; change = false; sur(false); PARTIE.changer(); tout();
    msg('C\'est reparti à zéro. Entre ton nouveau serveur.'); q('[data-num]').value = ''; q('[data-num]').focus();
  }
  racine.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
    if ('changer' in d) { change = !change; serveur(); (change ? q('[data-num]') : q('[data-changer]')).focus(); msg(''); }
    else if ('prendre' in d) suivre(trouves[+d.prendre]);
    else if ('raz' in d || 'wipe' in d) { sur(true); q('[data-sur]').scrollIntoView({ block: 'center' }); q('[data-oui]').focus({ preventScroll: true }); }
    else if ('non' in d) { sur(false); q('[data-raz]').focus(); }
    else if ('oui' in d) raz();
  });
  q('[data-form]').addEventListener('submit', e => { e.preventDefault(); chercher(q('[data-num]').value); });
  const co = q('[data-connecter]');
  co.addEventListener('click', async () => { co.disabled = true; try { const s = new URLSearchParams(location.search).get('s'); if (s) sessionStorage.setItem('mw-s', location.search); await COMPTE.connecter(); } catch { co.disabled = false; msg('Impossible d\'ouvrir Discord. Réessaie.'); } });
  addEventListener('pageshow', () => { co.disabled = false; });
  q('[data-deconnecter]').addEventListener('click', async e => {
    e.target.disabled = true; const ok = await PARTIE.finir(); e.target.disabled = false;
    if (!ok) return msg('Tes derniers changements ne sont pas encore enregistrés. Vérifie ta connexion internet, puis réessaie.');
    PARTIE.pret = false; dedans(false); msg('Tu es déconnecté. Ta partie reste sur ton compte.'); COMPTE.deconnecter();
  });

  PARTIE.ecouter(quoi => {
    const t = { attente: 'J\'enregistre…', garde: 'Enregistré.', charge: 'Enregistré.', panne: 'Pas encore enregistré, vérifie ta connexion internet.' }[quoi]; if (t) q('[data-garde]').textContent = t;
    if (quoi === 'charge' || quoi === 'conflit') { dedans(true); tout(); }
    if (quoi === 'conflit') msg('Ta partie a changé sur un autre appareil : voici la dernière version.');
    if (quoi === 'dehors') { PARTIE.pret = false; dedans(false); }
    if (quoi === 'panne') msg(PARTIE.pret ? 'Pas encore enregistré. Vérifie ta connexion internet, puis coche ou décoche une case.' : 'Ton compte ne répond pas. Recharge la page dans un instant.');
    if (quoi === 'garde' && q('[data-msg]').textContent.startsWith('Pas encore')) msg('');
  });
  setInterval(tic, 1000);
  (async () => {
    if (COMPTE.actif || new URLSearchParams(location.search).has('code')) q('[data-dehors]').hidden = true;
    let lien = new URLSearchParams(location.search).get('s') ? location.search : null;
    const m = await COMPTE.retour(); if (!COMPTE.actif) q('[data-dehors]').hidden = false;
    await PARTIE.charger(); if (m) msg(m);
    if (!PARTIE.pret) return;
    lien ||= sessionStorage.getItem('mw-s'); sessionStorage.removeItem('mw-s');
    if (lien) { const u = new URLSearchParams(lien), t = u.get('t'); history.replaceState(null, '', location.pathname); if (u.get('s')) { change = !!G().s; serveur(); q('[data-num]').value = u.get('s'); chercher(u.get('s'), t ? +t : null); } }
  })();
})();
