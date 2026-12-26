/* La partie en cours (serveur, collections, livraisons), enregistrée sur le compte Discord.
   Une copie reste sur l'appareil. Deux appareils ne s'écrasent pas : la base refuse une version dépassée. */
(() => {
  'use strict';
  const K = 'robrun-partie', PLAN = 'robrun-plan', FAITES = 'robrun-faites';
  const lire = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
  const ecrire = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* navigation privée */ } };
  const liste = v => Array.isArray(v) ? v.filter(x => typeof x === 'string') : [];
  const vide = () => ({ s: null, col: {}, v: 0, plan: [], faites: [] });
  // on ne garde que ce qu'on connaît, dans le bon format
  function propre(d) {
    const p = vide(); if (!d || typeof d !== 'object') return p;
    if (Array.isArray(d.s) && d.s.length === 5 && /^(EU|US)$/.test(d.s[0]) && [1, 2, 4].every(i => Number.isFinite(d.s[i]))) p.s = [d.s[0], d.s[1] ? 1 : 0, d.s[2], String(d.s[3]).slice(0, 60), d.s[4]];
    if (d.col && typeof d.col === 'object') for (const c in d.col) { const l = Array.isArray(d.col[c]) ? d.col[c].filter(Number.isInteger) : []; if (l.length) p.col[c] = l; }
    p.v = Number.isInteger(d.v) && d.v > 0 ? d.v : 0; p.plan = liste(d.plan); p.faites = liste(d.faites);
    return p;
  }
  // même texte pour la même partie, quel que soit l'ordre des clés rendu par la base
  const texte = p => JSON.stringify([p.s, Object.keys(p.col).sort().map(c => [c, [...p.col[c]].sort()]), p.v, [...p.plan].sort(), [...p.faites].sort()]);
  const union = (a, b) => [...new Set([...a, ...b])];

  let G = lire(K, {}), minuteur = 0, envoi = null; const oreilles = [];
  const locale = () => propre({ ...G, plan: lire(PLAN, []), faites: lire(FAITES, []) });
  const dire = quoi => oreilles.forEach(f => f(quoi));
  function poser(p) { Object.assign(G, { s: p.s, col: p.col, v: p.v }); ecrire(K, G); ecrire(PLAN, p.plan); ecrire(FAITES, p.faites); }
  const sale = () => texte(locale()) !== G.vu;

  function recevoir(d) {
    const ici = locale(), la = d.donnees ? propre(d.donnees) : null;
    let p;
    if (G.de && G.de !== d.moi) p = la || vide();                       // l'appareil servait à un autre compte
    else if (!la) p = ici;                                               // première connexion : on envoie ce qu'il y a ici
    else if (!G.de) p = { ...la, plan: union(la.plan, ici.plan), faites: union(la.faites, ici.faites) };
    else if (!sale()) p = la;
    else if (d.maj === G.maj) p = ici;                                   // pas encore envoyé la dernière fois
    else p = { ...la, plan: union(la.plan, ici.plan), faites: union(la.faites, ici.faites) };
    G.de = d.moi; G.maj = d.maj || null; G.vu = la ? texte(la) : null;
    poser(p);
  }
  async function envoyer() {
    if (envoi) await envoi.catch(() => {});
    if (!P.pret || !sale()) return;
    envoi = (async () => {
      const p = locale();
      const r = await COMPTE.rpc('partie_sauver', { p_donnees: p, p_base: G.maj || null });
      if (r.conflit) { const la = propre(r.donnees); G.maj = r.maj; G.vu = texte(la); poser(la); dire('conflit'); return; }
      if (r.erreur) throw new Error(r.erreur);
      G.maj = r.maj; G.vu = texte(p); ecrire(K, G); dire('garde');
    })();
    try { await envoi; } catch { dire(COMPTE.actif ? 'panne' : 'dehors'); } finally { envoi = null; }
    if (sale() && COMPTE.actif && !minuteur && P.ok) changer();
  }
  function changer() {
    if (!P.pret) return;                                                 // sans compte, rien de plus que les clés des livraisons
    ecrire(K, G); if (!sale()) return;
    dire('attente'); clearTimeout(minuteur); minuteur = setTimeout(() => { minuteur = 0; envoyer(); }, 700);
  }
  const P = {
    pret: false, pseudo: '', ok: true, get g() { return G; },
    ecouter(f) { oreilles.push(f); },
    changer,
    async charger() {
      if (!window.COMPTE?.actif) { P.pret = false; dire('dehors'); return; }
      try { const d = await COMPTE.rpc('partie_lire'); P.pseudo = d.pseudo; G = { ...lire(K, {}) }; recevoir(d); P.pret = true; dire('charge'); if (sale()) await envoyer(); }
      catch { dire(COMPTE.actif ? 'panne' : 'dehors'); }
    },
    async finir() { clearTimeout(minuteur); minuteur = 0; await envoyer(); return !sale(); },
  };
  oreilles.push(q => { if (q === 'panne') P.ok = false; if (q === 'garde' || q === 'charge') P.ok = true; });
  // on revient sur l'onglet : on prend ce qui a changé sur l'autre appareil ; on le quitte : on envoie tout de suite
  document.addEventListener('visibilitychange', () => {
    if (!P.pret) return;
    if (document.hidden) { if (minuteur) P.finir(); } else if (!minuteur && !envoi) P.charger();
  });
  addEventListener('storage', e => { if (P.pret && [K, PLAN, FAITES].includes(e.key)) { G = lire(K, {}); dire('charge'); } });
  addEventListener('online', () => { if (P.pret) envoyer(); });
  window.PARTIE = P;
})();
