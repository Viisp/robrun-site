/* La roulette de Looty Bay : argent fictif. Sans compte, tout se passe dans le navigateur ; avec un compte Discord
   (assets/compte.js), c'est la base qui tire le numéro et garde l'argent.
   1. les règles (sans page, testées avec outils/test_roulette.mjs)  2. la roue (canvas)  3. la table. */
(() => {
  'use strict';

  // ---------- 1. les règles ----------
  const ORDRE = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26];
  const ROUGES = new Set([1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36]);
  const DEPART = 100000, PAR_JOUR = 30000, MAX_CASE = 200000, MAX_FAVORIS = 6;
  const JETONS = [1000, 5000, 25000, 50000, 100000];
  // plus assez d'argent pour le jeton choisi (posé nb fois) : le plus gros jeton qui passe encore, 0 si aucun
  const aPortee = (jeton, libre, nb = 1) => [...JETONS].reverse().find(v => v <= jeton && v * nb <= libre) || 0;
  const tous = Array.from({ length: 36 }, (_, i) => i + 1);
  const DEHORS = {
    rouge: ['Rouge', tous.filter(n => ROUGES.has(n))], noir: ['Noir', tous.filter(n => !ROUGES.has(n))],
    pair: ['Pair', tous.filter(n => n % 2 === 0)], impair: ['Impair', tous.filter(n => n % 2 === 1)],
    manque: ['1 à 18', tous.filter(n => n <= 18)], passe: ['19 à 36', tous.filter(n => n > 18)],
    d1: ['1re douzaine', tous.filter(n => n <= 12)], d2: ['2e douzaine', tous.filter(n => n > 12 && n <= 24)], d3: ['3e douzaine', tous.filter(n => n > 24)],
    c1: ['1re colonne', tous.filter(n => n % 3 === 1)], c2: ['2e colonne', tous.filter(n => n % 3 === 2)], c3: ['3e colonne', tous.filter(n => n % 3 === 0)],
  };
  // Les annonces : une mise toute faite, un jeton par endroit (écrit deux fois = deux jetons)
  const ANNONCES = {
    voisins: ['Voisins du 0', ['n0-2-3', 'n0-2-3', 'n4-7', 'n12-15', 'n18-21', 'n19-22', 'n25-26-28-29', 'n25-26-28-29', 'n32-35']],
    tiers: ['Tiers', ['n5-8', 'n10-11', 'n13-16', 'n23-24', 'n27-30', 'n33-36']],
    orphelins: ['Orphelins', ['n1', 'n6-9', 'n14-17', 'n17-20', 'n31-34']],
    zero: ['Jeu 0', ['n0-3', 'n12-15', 'n26', 'n32-35']],
    chevauxr: ['Chevaux rouges', ['n9-12', 'n16-19', 'n18-21', 'n27-30']],
    chevauxn: ['Chevaux noirs', ['n8-11', 'n10-13', 'n17-20', 'n26-29', 'n28-31']],
    pairs: ['Pairs', DEHORS.pair[1].map(n => 'n' + n)], impairs: ['Impairs', DEHORS.impair[1].map(n => 'n' + n)],
    rouges: ['Rouges', DEHORS.rouge[1].map(n => 'n' + n)], noirs: ['Noirs', DEHORS.noir[1].map(n => 'n' + n)],
    serpent: ['Serpent', [1, 5, 9, 12, 14, 16, 19, 23, 27, 30, 32, 34].map(n => 'n' + n)],
    finale7: ['Finale 7', ['n7', 'n17', 'n27']], douzaines: ['1re et 2e douzaine', ['d1', 'd2']],
    bond: ['James Bond', [...Array(14).fill('passe'), ...Array(5).fill('n13-14-15-16-17-18'), 'n0']],
    tapis: ['Tous les numéros', Array.from({ length: 37 }, (_, n) => 'n' + n)],
  };
  const couleur = n => n === 0 ? 'vert' : ROUGES.has(n) ? 'rouge' : 'noir';
  const idDe = nums => 'n' + [...nums].sort((a, b) => a - b).join('-');
  const numeros = id => DEHORS[id] ? DEHORS[id][1] : id.slice(1).split('-').map(Number);
  const rapport = id => numeros(id).length === 1 ? 30 : 36 / numeros(id).length;   // ce qui revient pour 1 misé, mise comprise ; un numéro seul paie 30, ou le multiplicateur de l'éclair
  const rendu = (id, mise, tire, eclairs = {}) => { const n = numeros(id); return n.includes(tire) ? mise * (n.length === 1 && eclairs[tire] || rapport(id)) : 0; };
  // Les éclairs : 1 à 5 numéros frappés à chaque tour. Mêmes chances que prive.eclairs() sur le serveur : [jusqu'à, valeur]
  const NB_ECLAIRS = [[.3, 1], [.6, 2], [.8, 3], [.93, 4], [1, 5]], MULTIS = [[.55, 50], [.82, 100], [.93, 200], [.975, 300], [.992, 400], [1, 500]];
  function tirerEclairs() {
    const au = L => { const h = crypto.getRandomValues(new Uint32Array(1))[0] / 2 ** 32; return L.find(([p]) => h < p)[1]; }, e = {}, k = au(NB_ECLAIRS);
    while (Object.keys(e).length < k) { const n = tirer(); if (!(n in e)) e[n] = au(MULTIS); }
    return e;
  }
  function nom(id) {
    if (DEHORS[id]) return DEHORS[id][0];
    const n = numeros(id);
    if (n.length === 1) return 'Le ' + n[0];
    return ({ 2: 'À cheval ', 3: 'Rangée ', 4: 'Carré ', 6: 'Deux rangées ' })[n.length] + (n.length === 6 ? n[0] + ' à ' + n[5] : n.join('-'));
  }
  // Où tombe le jeton : x de 0 à 12 (colonnes), y de 0 à 3 (0 = ligne du 3, 3 = bord des douzaines)
  function viser(x, y, bord = 0.2) {
    const c = Math.min(11, Math.max(0, Math.floor(x))), r = Math.min(2, Math.max(0, Math.floor(y)));
    const num = (c, r) => 3 * c + 3 - r, dx = x - c, dy = y - r, n = num(c, r);
    const gauche = dx < bord, droite = dx > 1 - bord && c < 11, haut = dy < bord && r > 0, bas = dy > 1 - bord;
    if (bas && r === 2) {                                               // bord extérieur : rangée ou deux rangées
      const t = c => [3 * c + 1, 3 * c + 2, 3 * c + 3];
      if (gauche) return idDe(c ? [...t(c - 1), ...t(c)] : [0, 1, 2, 3]);
      return idDe(droite ? [...t(c), ...t(c + 1)] : t(c));
    }
    const v = haut ? num(c, r - 1) : bas ? num(c, r + 1) : null;
    if (gauche && c === 0) return idDe(v === null ? [0, n] : [0, n, v]);
    const h = gauche ? -3 : droite ? 3 : 0;
    if (h && v !== null) return idDe([n, v, n + h, v + h]);
    if (h) return idDe([n, n + h]);
    return idDe(v !== null ? [n, v] : [n]);
  }
  function ancre(id) {                                                  // position du jeton pour une mise sur les numéros
    const n = numeros(id), p = n.filter(k => k).map(k => [Math.floor((k - 1) / 3) + 0.5, 2 - (k - 1) % 3 + 0.5]);
    const moy = i => p.reduce((s, q) => s + q[i], 0) / p.length;
    if (n.includes(0)) return [0, n.length === 4 ? 3 : moy(1)];
    return [moy(0), n.length === 6 || (n.length === 3) ? 3 : moy(1)];
  }
  const voisinsDe = (n, k) => { const i = ORDRE.indexOf(n); return Array.from({ length: 2 * k + 1 }, (_, j) => ORDRE[(i - k + j + 37) % 37]); };
  function stats(hist) {                                                // sur les derniers tirages : combien de fois chaque sorte est sortie
    const N = hist.length, fois = Object.fromEntries(ORDRE.map(n => [n, 0])), vu = {};
    hist.forEach((n, i) => { fois[n]++; vu[n] ??= i; });
    const part = Object.fromEntries(Object.entries(DEHORS).map(([k, [, L]]) => [k, hist.filter(n => L.includes(n)).length])); part.zero = fois[0];
    const parNb = [...ORDRE].sort((a, b) => fois[b] - fois[a] || (vu[a] ?? N) - (vu[b] ?? N)), absents = [...ORDRE].sort((a, b) => (vu[b] ?? N) - (vu[a] ?? N) || a - b);
    return { N, fois, part, chauds: parNb.slice(0, 5).filter(n => fois[n]), absents: absents.slice(0, 5).map(n => [n, vu[n] ?? N]) };
  }
  function tirer() {
    const b = new Uint8Array(1);
    do crypto.getRandomValues(b); while (b[0] >= 222);                  // 222 = 6 × 37 : chaque numéro a la même chance
    return b[0] % 37;
  }
  // La maison est gentille (argent fictif) : 10 % de chances de gagner en plus. Un tirage perdant est parfois
  // remplacé par un numéro gagnant, juste assez pour passer de P à 1,1 × P.
  const CHANCE = 0.1;
  function tirerChanceux(mises) {
    const n = tirer(), t = Object.values(mises).reduce((a, b) => a + b, 0);
    const bons = [0, ...tous].filter(k => Object.entries(mises).reduce((s, [id, m]) => s + rendu(id, m, k), 0) > t), P = bons.length / 37;
    if (!P || bons.includes(n)) return n;
    const hasard = () => crypto.getRandomValues(new Uint32Array(1))[0] / 2 ** 32;
    return hasard() < CHANCE * P / (1 - P) ? bons[Math.floor(hasard() * bons.length)] : n;
  }
  const R = { aPortee, voisinsDe, stats, ANNONCES, tirerChanceux, CHANCE, ORDRE, ROUGES, DEHORS, JETONS, DEPART, PAR_JOUR, MAX_CASE, couleur, numeros, rapport, rendu, tirerEclairs, NB_ECLAIRS, MULTIS, nom, viser, ancre, tirer };
  if (typeof document === 'undefined') { globalThis.ROULETTE = R; return; }

  // ---------- 2. la roue ----------
  const TAU = Math.PI * 2, PAS = TAU / 37;
  const CHUTE = 3.2, POSE = 5.85, FIN = 8;                              // secondes : la bille quitte le bord, est posée, la roue s'arrête
  const CHOCS = [.075, .18, .279, .354, .494, .584, .733, .858, .933, 1.177, 1.262, 1.352, 1.452, 1.541, 1.626, 1.731, 1.851, 1.931, 2.06, 2.35, 2.584];  // depuis CHUTE, relevés dans l'enregistrement
  const PLAT = 0.8;                                                     // la roue est vue de biais, comme à la table du jeu
  class Roue {
    constructor(toile) {
      this.t = toile; this.c = toile.getContext('2d'); this.mesurer();
      this.angle = 0.35; this.bille = null; this.foudre = [];
    }
    mesurer() { this.S = this.t.width; this.R = this.S / 2; this.cy = this.R * PLAT + 4; }
    calque(f) {
      const k = document.createElement('canvas'); k.width = k.height = this.S;
      const c = k.getContext('2d'); c.translate(this.R, this.R); c.scale(this.R, this.R); f(c); return k;
    }
    preparer() {
      const rond = (c, r, style) => { c.beginPath(); c.arc(0, 0, r, 0, TAU); c.fillStyle = style; c.fill(); };
      const anneau = (c, r, l, style) => { c.beginPath(); c.arc(0, 0, r, 0, TAU); c.lineWidth = l; c.strokeStyle = style; c.stroke(); };
      const radial = (c, r0, r1, ...arrets) => { const g = c.createRadialGradient(0, 0, r0, 0, 0, r1); arrets.forEach(([p, s]) => g.addColorStop(p, s)); return g; };
      const conique = (c, ...arrets) => { const g = c.createConicGradient(-Math.PI / 2, 0, 0); arrets.forEach(([p, s]) => g.addColorStop(p, s)); return g; };
      let graine = 7; const alea = () => (graine = (graine * 16807) % 2147483647) / 2147483647;
      const veines = (c, r0, r1, nb, a, clair = '226,160,96', fonce = '26,10,4') => { for (let i = 0; i < nb; i++) { const r = r0 + alea() * (r1 - r0), d = alea() * TAU; c.beginPath(); c.arc(0, 0, r, d, d + .15 + alea() * 1.3); c.lineWidth = .001 + alea() * .005; c.strokeStyle = `rgba(${alea() > .5 ? fonce : clair},${a * alea()})`; c.stroke(); } };

      this.cuve = this.calque(c => {                                    // la cuve : ne tourne pas
        rond(c, .998, radial(c, .88, 1, [0, '#3a1d10'], [.12, '#7d4a2a'], [.4, '#94603a'], [.72, '#6b3d23'], [1, '#2b140a']));
        veines(c, .895, .99, 230, .5);
        for (let i = 0; i < 46; i++) { const d = alea() * TAU; c.beginPath(); c.arc(0, 0, .984 + alea() * .008, d, d + .03 + alea() * .14); c.lineWidth = .004 + alea() * .006; c.strokeStyle = `rgba(222,166,98,${.2 + alea() * .45})`; c.stroke(); }  // arête usée
        rond(c, .888, '#1a0a06'); rond(c, .884, radial(c, .84, .885, [0, '#2a100a'], [1, '#4a2015']));
        rond(c, .846, conique(c, [0, '#8a6a49'], [.16, '#6d4f35'], [.36, '#a07646'], [.45, '#e0b978'], [.56, '#a87f50'], [.78, '#735338'], [1, '#8a6a49']));   // la pente en bronze patiné
        rond(c, .84, radial(c, .70, .84, [0, 'rgba(30,14,6,.62)'], [.3, 'rgba(30,14,6,.12)'], [.8, 'rgba(255,220,160,.08)'], [1, 'rgba(255,226,170,.3)']));
        veines(c, .72, .84, 260, .34, '255,224,170', '50,26,12');
        for (let i = 0; i < 8; i++) {                                   // les butées de laiton que la bille vient taper
          c.save(); c.rotate(i * TAU / 8); c.translate(.785, 0); if (i % 2) c.rotate(.35);
          c.shadowColor = 'rgba(0,0,0,.7)'; c.shadowBlur = 7; c.shadowOffsetY = 5;
          const g = c.createLinearGradient(-.014, 0, .014, 0); g.addColorStop(0, '#7a5520'); g.addColorStop(.45, '#fff0bd'); g.addColorStop(1, '#a9782e');
          c.fillStyle = g; c.beginPath(); c.roundRect(-.013, -.034, .026, .068, .006); c.fill(); c.restore();
        }
        c.shadowColor = 'rgba(0,0,0,.9)'; c.shadowBlur = 22; rond(c, .712, '#140804');
      });
      this.plateau = this.calque(c => {                                 // le plateau : numéros, cases, cône rouge
        rond(c, .712, '#c9974a'); rond(c, .698, '#6b4517');
        const TEINTES = { rouge: ['#c4271f', '#a51b16'], noir: ['#2a2521', '#1c1815'], vert: ['#1f9a3c', '#19b13f'] };
        ORDRE.forEach((n, i) => {
          const a = i * PAS - Math.PI / 2, [clair, case_] = TEINTES[couleur(n)];
          const part = (r0, r1, s) => { c.beginPath(); c.arc(0, 0, r1, a - PAS / 2, a + PAS / 2); c.arc(0, 0, r0, a + PAS / 2, a - PAS / 2, true); c.closePath(); c.fillStyle = s; c.fill(); };
          part(.555, .69, clair); part(.42, .555, case_);
        });
        const creux = c.createRadialGradient(0, 0, .42, 0, 0, .56);     // les cases où tombe la bille sont creuses
        creux.addColorStop(0, 'rgba(0,0,0,.62)'); creux.addColorStop(.55, 'rgba(0,0,0,.16)'); creux.addColorStop(1, 'rgba(0,0,0,.5)');
        c.beginPath(); c.arc(0, 0, .555, 0, TAU); c.arc(0, 0, .42, 0, TAU, true); c.fillStyle = creux; c.fill();
        veines(c, .56, .69, 120, .2, '255,240,220', '0,0,0');
        for (let i = 0; i < 37; i++) {
          c.save(); c.rotate(i * PAS - Math.PI / 2 + PAS / 2);
          c.fillStyle = 'rgba(0,0,0,.5)'; c.fillRect(.42, .003, .27, .006);
          c.fillStyle = '#d9b06a'; c.fillRect(.42, -.0035, .27, .007); c.fillStyle = '#fff0c4'; c.fillRect(.42, -.0035, .27, .002); c.restore();
        }
        anneau(c, .555, .009, '#d9b06a'); anneau(c, .692, .009, '#e8c27c');
        c.fillStyle = '#fff8ea'; c.textAlign = 'center'; c.textBaseline = 'middle';
        ORDRE.forEach((n, i) => {
          c.save(); c.rotate(i * PAS); c.translate(0, -.622); c.scale(1 / this.R, 1 / this.R);
          c.font = `700 ${Math.round(this.R * .098)}px "Mona Sans", "Arial Narrow", sans-serif`; c.scale(.72, 1);
          c.fillText(n, 0, 3); c.restore();
        });
        c.shadowColor = 'rgba(0,0,0,.75)'; c.shadowBlur = 18; rond(c, .425, '#a97a34'); c.shadowBlur = 0;
        rond(c, .345, '#3a0705');
        rond(c, .335, radial(c, 0, .335, [0, '#f0453a'], [.35, '#cf231c'], [.8, '#9c1310'], [1, '#6e0a09']));
        for (let i = 0; i < 8; i++) {                                   // le cône est fait de huit panneaux
          const a = i * TAU / 8;
          if (i % 2) { c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, .335, a, a + TAU / 8); c.fillStyle = 'rgba(60,0,0,.16)'; c.fill(); }
          c.save(); c.rotate(a); c.fillStyle = 'rgba(50,0,0,.7)'; c.fillRect(.05, -.003, .285, .005); c.fillStyle = 'rgba(255,170,150,.4)'; c.fillRect(.05, .002, .285, .002); c.restore();
        }
      });
      this.lumiere = this.calque(c => {                                 // la lumière du bar : fixe, par-dessus
        c.beginPath(); c.arc(0, 0, .424, 0, TAU); c.arc(0, 0, .345, 0, TAU, true);
        c.fillStyle = conique(c, [0, 'rgba(120,80,30,.35)'], [.2, 'rgba(255,220,140,.1)'], [.36, 'rgba(255,238,170,.85)'], [.46, 'rgba(255,250,214,1)'], [.54, 'rgba(255,226,140,.75)'], [.7, 'rgba(120,78,28,.3)'], [.9, 'rgba(70,40,12,.45)'], [1, 'rgba(120,80,30,.35)']); c.fill();
        const tache = (x, y, r, s) => { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, s); g.addColorStop(1, s.replace(/[\d.]+\)$/, '0)')); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
        tache(.07, .2, .17, 'rgba(255,190,170,.42)'); tache(-.16, -.12, .16, 'rgba(255,120,110,.16)');
        tache(.1, .42, .24, 'rgba(255,226,140,.38)');
        const g = c.createRadialGradient(.15, .35, .2, 0, 0, 1.05);
        g.addColorStop(0, 'rgba(255,214,140,.1)'); g.addColorStop(.6, 'rgba(0,0,0,.04)'); g.addColorStop(1, 'rgba(10,3,0,.42)'); rond(c, .998, g);
      });
      this.dessiner();
    }
    croisillon() {                                                      // l'axe et ses quatre bras, debout au centre
      const { c, R: r, cy } = this, haut = cy - r * .225;
      const metal = (x0, y0, x1, y1) => { const g = c.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, '#7d5a27'); g.addColorStop(.4, '#fbe3a4'); g.addColorStop(.62, '#c79a4e'); g.addColorStop(1, '#5c3e15'); return g; };
      const boule = (x, y, b) => { const g = c.createRadialGradient(x - b * .35, y - b * .4, b * .08, x, y, b); g.addColorStop(0, '#fff3cc'); g.addColorStop(.45, '#d8ab5b'); g.addColorStop(1, '#5e4017'); c.beginPath(); c.arc(x, y, b, 0, TAU); c.fillStyle = g; c.fill(); };
      const ovale = (y, rx, s) => { c.beginPath(); c.ellipse(r, y, rx * r, rx * r * PLAT, 0, 0, TAU); c.fillStyle = s; c.fill(); };
      c.save(); c.globalAlpha = .13; c.strokeStyle = '#200'; c.lineCap = 'round'; const ox = r * .033, oy = r * .04;  // ombre portée sur le cône
      for (let i = 0; i < 2; i++) { const a = this.angle + i * Math.PI / 2 + .6, dx = Math.cos(a) * .17 * r, dy = Math.sin(a) * .17 * r * PLAT; for (const l of [.03, .05, .07]) { c.lineWidth = r * l; c.beginPath(); c.moveTo(r + ox - dx, cy + oy - dy); c.lineTo(r + ox + dx, cy + oy + dy); c.stroke(); } }
      c.restore();
      ovale(cy + 4, .088, '#4b2f0d'); ovale(cy, .085, metal(r - .085 * r, 0, r + .085 * r, 0)); ovale(cy - 3, .058, '#a87a35'); ovale(cy - 5, .045, metal(r - .045 * r, 0, r + .045 * r, 0));
      c.fillStyle = metal(r - .022 * r, 0, r + .022 * r, 0); c.beginPath(); c.moveTo(r - .026 * r, cy - 4); c.lineTo(r - .017 * r, haut); c.lineTo(r + .017 * r, haut); c.lineTo(r + .026 * r, cy - 4); c.fill();
      const bras = [0, 1, 2, 3].map(i => this.angle + .6 + i * Math.PI / 2).sort((a, b) => Math.sin(a) - Math.sin(b));
      const un = a => {
        const x = r + Math.cos(a) * .185 * r, y = haut + Math.sin(a) * .185 * r * PLAT, nx = -Math.sin(a), ny = Math.cos(a) * PLAT, l = Math.hypot(nx, ny) || 1;
        c.lineCap = 'round'; c.lineWidth = r * .036; c.strokeStyle = metal(r + nx / l * -.02 * r, haut + ny / l * -.02 * r, r + nx / l * .02 * r, haut + ny / l * .02 * r);
        c.beginPath(); c.moveTo(r, haut); c.lineTo(x, y); c.stroke();
        boule(r + (x - r) * .72, haut + (y - haut) * .72, r * .023); boule(x, y, r * .032);
      };
      bras.slice(0, 2).forEach(un); boule(r, haut - r * .008, r * .05); bras.slice(2).forEach(un); boule(r, haut - r * .035, r * .034);
    }
    dessiner(traine = 0) {
      const { c, S, R: r, cy } = this; c.clearRect(0, 0, S, this.t.height);
      c.beginPath(); c.ellipse(r, cy + r * .1, r * .985, r * PLAT * .985, 0, 0, TAU); c.fillStyle = '#1c0c06'; c.fill();       // l'épaisseur du bois
      c.beginPath(); c.ellipse(r, cy + r * .055, r * .996, r * PLAT * .996, 0, 0, TAU);
      const e = c.createLinearGradient(0, 0, S, 0); e.addColorStop(0, '#2a130a'); e.addColorStop(.42, '#6d4025'); e.addColorStop(.6, '#8d5a35'); e.addColorStop(1, '#2a130a'); c.fillStyle = e; c.fill();
      c.save(); c.translate(r, cy); c.scale(1, PLAT);
      c.drawImage(this.cuve, -r, -r);
      c.save(); c.rotate(this.angle); c.drawImage(this.plateau, -r, -r);
      for (const n of this.foudre) {                                    // les cases frappées par un éclair restent allumées
        const a = ORDRE.indexOf(n) * PAS - Math.PI / 2; c.beginPath(); c.arc(0, 0, r * .69, a - PAS / 2, a + PAS / 2); c.arc(0, 0, r * .42, a + PAS / 2, a - PAS / 2, true); c.closePath();
        c.globalCompositeOperation = 'lighter'; c.fillStyle = 'rgba(90,170,255,.45)'; c.fill(); c.globalCompositeOperation = 'source-over'; c.lineWidth = r * .012; c.strokeStyle = '#d9f1ff'; c.stroke();
      }
      c.restore();
      c.drawImage(this.lumiere, -r, -r); c.restore();
      const derriere = this.bille && Math.sin(this.bille.a) < 0;
      if (derriere) this.poserBille(traine);
      this.croisillon();
      if (this.bille && !derriere) this.poserBille(traine);
    }
    ou(n) { const a = this.angle + ORDRE.indexOf(n) * PAS - Math.PI / 2; return [(this.R + Math.cos(a) * .62 * this.R) / this.S, (this.cy + Math.sin(a) * .62 * this.R * PLAT) / this.t.height]; }   // où est la case, en part de l'image
    poserBille(traine) {
      const { c, R: r, cy } = this, { a, d, h } = this.bille, b = .034 * r, saut = h * r;
      const pos = a => [r + Math.cos(a) * d * r, cy + Math.sin(a) * d * r * PLAT];
      for (let i = 8; i > 0 && traine > .01; i--) { const [x, y] = pos(a + i * traine); c.beginPath(); c.arc(x, y - saut, b * (1 - i * .05), 0, TAU); c.fillStyle = `rgba(232,234,238,${.16 - i * .017})`; c.fill(); }
      const [x, y] = pos(a);
      c.beginPath(); c.ellipse(x + 3 + saut * .3, y + b * .55, b * 1.1, b * .8, 0, 0, TAU); c.fillStyle = `rgba(0,0,0,${.6 - Math.min(.35, h * 5)})`; c.fill();
      const Y = y - saut, g = c.createRadialGradient(x - b * .35, Y - b * .42, b * .06, x, Y, b);
      g.addColorStop(0, '#fff'); g.addColorStop(.22, '#e3e5e8'); g.addColorStop(.6, '#8d9094'); g.addColorStop(.88, '#3b3d41'); g.addColorStop(1, '#77797d');
      c.beginPath(); c.arc(x, Y, b, 0, TAU); c.fillStyle = g; c.fill();
    }
    /* La bille roule sur le bord, ralentit, tape une butée, rebondit dans les cases et se pose dans la case tirée.
       Chaque rebond tombe sur un choc entendu dans bille.mp3. */
    lancer(numero, retard = 0) {
      const cible = ORDRE.indexOf(numero) * PAS - Math.PI / 2, dep = this.angle % TAU;
      const tours = TAU * (10 + Math.random()), elan = TAU * (2 + Math.random() * .5);
      const RAYONS = [.785, .66, .58, .53, .505];
      const etat = t => {
        const f = Math.min(1, t / FIN), s = Math.min(1, t / POSE);
        this.angle = dep + elan * (1 - (1 - f) ** 2);
        const reste = tours * (1 - s) ** 2.35, u = t - CHUTE, n = CHOCS.length;
        let d = .83, h = 0;
        if (u >= CHOCS[0]) {
          let i = 0; while (i < n - 1 && u >= CHOCS[i + 1]) i++;
          const r0 = RAYONS[i] || .49, r1 = RAYONS[i + 1] || .49;
          if (i < n - 1) { const saut = CHOCS[i + 1] - CHOCS[i], q = (u - CHOCS[i]) / saut; h = 4 * q * (1 - q) * Math.min(.1, 1.15 * saut * saut + .004); d = r0 + (r1 - r0) * q + h * .5; } else d = .49;
        } else if (u > -.7) { const q = (u + .7) / (.7 + CHOCS[0]); d = .83 - .045 * q * q; }
        this.bille = { a: this.angle + cible - reste, d, h };
        return tours * 2.35 * (1 - s) ** 1.35 / POSE * .0045;
      };
      this.saute = false;
      return new Promise(ok => {
        let t0 = performance.now() + retard * 1000, dit = false;
        const image = now => {
          let t = (now - t0) / 1000;
          if (this.saute && t < POSE) { t0 = now - POSE * 1000; t = POSE; }
          const v = etat(Math.max(0, Math.min(t, FIN))); this.dessiner(v);
          if (!dit && t >= POSE + .1) { dit = true; ok(); }
          if (t < FIN) requestAnimationFrame(image);
        };
        requestAnimationFrame(image);
        setTimeout(() => { if (!dit) { dit = true; etat(FIN); this.dessiner(); ok(); } }, FIN * 1000 + 1000);  // onglet caché : on n'attend pas l'image
      });
    }
  }

  // ---------- 2 bis. les sons (vrais enregistrements, préparés par outils/sons_roulette.py) ----------
  const FOND = .35;                                                     // le piano reste derrière les bruits de la table
  const sons = {
    ctx: null, brut: {}, pret: {}, niveau: 1, sortie: null, bille: null, voies: {}, niveaux: { musique: 1, bille: 1, eclairs: 1, jetons: 1, tic: 1 },
    voie(n) { return { bille: 'bille', tonnerre: 'eclairs', tic: 'tic' }[n] || 'jetons'; },
    doser(k, v) { this.niveaux[k] = v * v; if (this.voies[k]) this.voies[k].gain.setTargetAtTime(v * v, this.ctx.currentTime, .015); },   // chaque sorte de son a sa jauge
    charger(base) { this.base = base; for (const n of ['bille', 'jeton1', 'jeton2', 'jeton3', 'gain', 'touche', 'perte', 'tic', 'tonnerre']) fetch(`${base}${n}.mp3`).then(r => r.ok ? r.arrayBuffer() : null).then(b => { this.brut[n] = b; this.decoder(); }).catch(() => {}); },
    reveiller() {                                                       // le navigateur n'autorise le son qu'après un geste
      const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
      if (!this.ctx) { this.ctx = new C({ latencyHint: 'interactive' }); this.sortie = this.ctx.createGain(); this.sortie.gain.value = this.niveau; this.sortie.connect(this.ctx.destination);
        for (const k in this.niveaux) { const g = this.voies[k] = this.ctx.createGain(); g.gain.value = this.niveaux[k]; g.connect(this.sortie); } this.decoder(); }
      if (this.ctx.state === 'suspended') this.ctx.resume();
      if (this.veutPiano && (!this.piano || this.piano.paused)) this.musique();
    },
    regler(v) { this.niveau = v * v; if (this.sortie) this.sortie.gain.setTargetAtTime(this.niveau, this.ctx.currentTime, .015); },   // au carré : la jauge suit l'oreille
    decoder() { if (this.ctx) for (const [n, b] of Object.entries(this.brut)) if (b) { this.brut[n] = null; this.ctx.decodeAudioData(b, a => { this.pret[n] = a; }, () => {}); } },
    jouer(n, volume = 1, vitesse = 1, depuis = 0, dans = 0) {
      if (!this.ctx || !this.pret[n]) return null;
      const s = this.ctx.createBufferSource(), g = this.ctx.createGain();
      s.buffer = this.pret[n]; s.playbackRate.value = vitesse; g.gain.value = volume; s.connect(g).connect(this.voies[this.voie(n)]); s.start(dans && this.ctx.currentTime + dans, depuis);
      return { s, g };
    },
    piano: null, fond: null, veutPiano: false, base: '',               // l'ambiance : lue au fil de l'eau, téléchargée seulement si on l'écoute
    musique(oui = this.veutPiano) {
      this.veutPiano = oui; if (!this.ctx) return;
      if (oui && !document.hidden) {
        if (!this.piano) {
          this.piano = new Audio(`${this.base}ambiance.mp3`); this.piano.loop = true;
          this.fond = this.ctx.createGain(); this.fond.gain.value = 0; this.ctx.createMediaElementSource(this.piano).connect(this.fond).connect(this.voies.musique);
        }
        clearTimeout(this.arret); this.piano.play().catch(() => {}); this.fond.gain.setTargetAtTime(FOND, this.ctx.currentTime, .5);
      } else if (this.piano) {
        this.fond.gain.setTargetAtTime(0, this.ctx.currentTime, .12); clearTimeout(this.arret); this.arret = setTimeout(() => this.piano.pause(), 500);
      }
    },
    jeton(volume = .5) { this.jouer('jeton' + (1 + Math.floor(Math.random() * 3)), volume, .94 + Math.random() * .12); },
    taire(duree = .06) { const b = this.bille; this.bille = null; if (b) { b.g.gain.setTargetAtTime(0, this.ctx.currentTime, duree / 3); b.s.stop(this.ctx.currentTime + duree * 2); } },
    lancer(volume = .9) { this.taire(); this.bille = this.jouer('bille', volume); return this.bille ? (this.ctx.outputLatency || this.ctx.baseLatency || 0) : 0; },
    abreger() { if (this.bille) { this.taire(); this.bille = this.jouer('bille', .9, 1, CHUTE + CHOCS[CHOCS.length - 1] - .01); } },
  };

  // ---------- 3. la table ----------
  const jeu = document.querySelector('[data-roulette]');
  if (!jeu) return;
  const $ = s => jeu.querySelector(s), $$ = s => [...jeu.querySelectorAll(s)];
  const CLE = 'robrun-roulette', calme = matchMedia('(prefers-reduced-motion: reduce)');
  const fmt = n => n.toLocaleString('fr-FR').replace(/\s/g, '\u202f') + '\u00a0$';
  const court = n => n >= 1e6 ? (n / 1e6).toLocaleString('fr-FR', { maximumFractionDigits: 1 }) + 'M' : n / 1000 + 'k';
  const zone = $('.rl-nums'), couche = $('.rl-couche'), info = $('.rl-info'), badge = $('.rl-badge'), pause = $('.rl-pause');
  const cases = Object.fromEntries($$('[data-pos]').map(b => [b.dataset.pos, b]));

  // l'argent du jour : 30 000 $ à la première visite de chaque jour, 100 000 $ pour tous le 1er du mois
  const jourDe = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const minuit = () => { const d = new Date(); return new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1).getTime(); };
  const neuf = () => ({ solde: DEPART, retour: 0, hist: [], mults: [], lancers: 0, record: 0, jour: jourDe(new Date()) });
  let S = neuf(), cadeau = '';
  function donner() {                                                   // sans compte ; avec un compte, c'est la base qui donne
    const j = jourDe(new Date()); if (connecte || tourne || S.jour === j) return false;
    const mois = !!S.jour && S.jour.slice(0, 7) !== j.slice(0, 7);
    S = mois ? { ...neuf(), solde: DEPART + (j.endsWith('-01') ? 0 : PAR_JOUR) } : { ...S, solde: S.solde + PAR_JOUR, retour: 0, jour: j };
    cadeau = mois ? `Nouveau mois : tu repars avec ${fmt(S.solde)}.` : `${fmt(PAR_JOUR)} offerts pour aujourd'hui.`; sauver(); return true;
  }
  function lire() {
    try { const d = JSON.parse(localStorage.getItem(CLE)); if (d && Number.isFinite(d.solde) && d.solde >= 0) S = { ...S, jour: '', ...d, hist: Array.isArray(d.hist) ? d.hist : [] }; } catch { /* navigation privée */ }
  }
  let connecte = false, moi = null;                                     // connecté : S vient de la base, le navigateur n'enregistre rien
  const sauver = () => { if (!connecte) try { localStorage.setItem(CLE, JSON.stringify(S)); } catch { /* idem */ } };
  let mises = {}, pas = [], dernieres = null, jeton = 5000, tourne = false, resultat = false, affiche = 0;
  const total = () => Object.values(mises).reduce((a, b) => a + b, 0);
  const somme = o => Object.values(o).reduce((a, b) => a + b, 0);

  function jetons(m) {
    const L = []; let r = m;
    for (const v of [...JETONS].reverse()) while (r >= v && L.length < 5) { L.push(v); r -= v; }
    return L.map((v, i) => `<img src="${jeu.dataset.img}roulette_chip_${v / 1000}.webp" width="122" height="98" alt="" style="--i:${i}">`).join('');
  }
  function pile(id, m, classe = '') {
    const p = document.createElement('span'); p.className = 'pile ' + classe; p.dataset.id = id;
    p.innerHTML = jetons(m) + `<b>${court(m)}</b>`;
    if (DEHORS[id] || id === 'n0') { p.classList.add('pile--case'); cases[id].append(p); }
    else { const [x, y] = ancre(id); p.style.setProperty('--x', x / 12); p.style.setProperty('--y', y / 3); couche.append(p); }
    return p;
  }
  function ecarter() {                                                  // seul sur une case, le jeton d'un autre est au centre ; sinon il se décale pour laisser voir le tien
    $$('.autre').forEach(a => { a.dataset.n = +a.dataset.k + (mises[a.dataset.id] ? 1 : 0); });
  }
  function dessinerMises(neuve) {
    $$('.pile').forEach(p => p.remove());
    for (const [id, m] of Object.entries(mises)) pile(id, m, id === neuve ? 'pile--neuve' : '');
    ecarter();
  }
  function nettoyer() {                                                 // on efface le résultat précédent dès qu'on rejoue
    if (!resultat) return; resultat = false;
    badge.hidden = true; eteindre(); $$('.sorti').forEach(b => b.classList.remove('sorti')); jeu.classList.remove('fini'); dessinerMises();
  }
  function compter(vers) {
    const de = affiche, t0 = performance.now(), el = $('[data-solde]'); affiche = vers;
    if (calme.matches || de === vers) { el.textContent = fmt(vers); return; }
    const f = now => { if (affiche !== vers) return; const k = Math.min(1, (now - t0) / 450), e = 1 - (1 - k) ** 3; el.textContent = fmt(k < 1 ? Math.round((de + (vers - de) * e) / 1000) * 1000 : vers); if (k < 1) requestAnimationFrame(f); };
    requestAnimationFrame(f);
  }
  function maj() {
    const t = total(), libre = S.solde - t;
    if (!tourne) compter(libre);
    $('[data-mise]').textContent = fmt(t);
    $$('[data-jeton]').forEach(b => { b.setAttribute('aria-pressed', +b.dataset.jeton === jeton); b.disabled = tourne || +b.dataset.jeton > libre && +b.dataset.jeton !== jeton; });
    $('[data-annuler]').disabled = tourne || !pas.length; $('[data-effacer]').disabled = tourne || !t; if (gomme && (tourne || !t)) prendreGomme(false);
    const b = $('[data-remiser]'), double = t > 0;
    b.textContent = double ? 'x2' : 'Remiser'; b.title = double ? 'Doubler toutes les mises (R)' : 'Reposer la dernière mise jouée (R)'; b.setAttribute('aria-label', `${b.textContent} : ${b.title}`);
    b.disabled = tourne || (double ? t > libre || Object.values(mises).some(m => m * 2 > MAX_CASE) : !dernieres || somme(dernieres) > libre);
    $('[data-lancer]').disabled = tourne || !t || commun() || connecte || !T.pret;
    if (commun() && connecte && !tourne && !resultat && cle(mises) !== envoye) { clearTimeout(minuterie); minuterie = setTimeout(sonder, 250); }
    $$('[data-annonce]').forEach(b => {
      const nb = ANNONCES[b.dataset.annonce][1].length, cout = nb * (aPortee(jeton, libre, nb) || jeton); b.disabled = tourne; b.classList.toggle('cher', cout > libre); b.lastElementChild.textContent = court(cout);
    });
    dessinerStats();
    $('[data-garder]').disabled = tourne || !t && !dernieres; $$('.rl-fav').forEach(b => { b.disabled = tourne; });
    majCompte();
    $('.rl-hist').innerHTML = S.hist.slice(0, 15).map((n, i) => `<li class="n-${couleur(n)}${S.mults?.[i] ? ' foudre' : ''}">${n}${S.mults?.[i] ? `<i>x${S.mults[i]}</i>` : ''}</li>`).join('');
    document.querySelector('[data-record]').textContent = S.record ? fmt(S.record) : 'aucun';
    document.querySelector('[data-lancers]').textContent = S.lancers.toLocaleString('fr-FR');
  }
  const dire = (texte, ton = '') => { info.textContent = texte; info.dataset.ton = ton;
    const m = texte.match(/^(.*Tu touches )([\d\s]+\$)(.*)$/s); if (!m) return;                    // le montant touché ressort sur une pastille
    const b = document.createElement('b'); b.className = 'rl-touche'; b.textContent = m[2]; info.replaceChildren(m[1], b, m[3]);
  };
  const muet = texte => dire(texte, 'muet');                            // déjà visible sur le tapis : gardé seulement pour les lecteurs d'écran
  const ACCUEIL = 'Choisis un jeton, puis clique sur le tapis.';

  // la gomme : tant qu'elle est prise, un clic sur une mise enlève le jeton du dessus
  let gomme = false, prisA = 0;
  function prendreGomme(oui) {
    gomme = oui; jeu.classList.toggle('gomme', oui); $('[data-effacer]').setAttribute('aria-pressed', oui);
  }
  function gommer(id) {
    if (tourne || resultat || !pause.hidden) return;
    if (!mises[id]) return muet('Gomme : clique sur un jeton posé pour l\'enlever.');
    let r = mises[id], v = 0; for (const j of [...JETONS].reverse()) while (r >= j) { r -= j; v = j; }   // le plus petit jeton de la pile est au-dessus
    pas.push({ ...mises }); mises[id] -= v; mises = propre(mises); dessinerMises(); sons.jeton(.25);
    if (!total()) prendreGomme(false);
    maj(); muet(`${nom(id)} : ${fmt(v)} enlevés, ${mises[id] ? `il reste ${fmt(mises[id])}` : 'plus rien dessus'}.`);
  }
  function poser(id) {
    if (gomme) return gommer(id);
    if (tourne || !pause.hidden) return;
    nettoyer();
    const v = aPortee(jeton, S.solde - total()), deja = mises[id] || 0;
    if (!v) return dire('Tout est misé.', 'non');
    if (deja + v > MAX_CASE) return dire(`${fmt(MAX_CASE)} maximum par case.`, 'non');
    mises[id] = deja + v; pas.push({ ...mises, [id]: deja });
    dessinerMises(id); maj(); sons.jeton();
    muet(`${nom(id)} : ${fmt(mises[id])} misés, ${fmt(mises[id] * rapport(id))} si ça sort.`);
  }
  const propre = o => Object.fromEntries(Object.entries(o).filter(([, m]) => m > 0));
  function annuler() { if (tourne || !pas.length) return; mises = propre(pas.pop()); dessinerMises(); maj(); muet(total() ? 'Dernier geste annulé.' : ACCUEIL); }
  function retirer(id) {
    if (tourne || resultat || !mises[id]) return;
    pas.push({ ...mises }); delete mises[id]; dessinerMises(); maj(); sons.jeton(.25); muet(`${nom(id)} : mise retirée.`);
  }

  function idSous(e) {
    const p = e.target.closest('.rl-couche .pile');                     // sur un jeton posé : on vise le tapis en dessous
    if (p) return viserZone((p.offsetLeft + e.offsetX) / zone.offsetWidth, (p.offsetTop + e.offsetY) / zone.offsetHeight);
    const b = e.target.closest('[data-pos]'); if (!b) return null;
    if (!zone.contains(b) || (e.type === 'click' && e.detail === 0)) return b.dataset.pos;
    return viserZone((b.offsetLeft + e.offsetX) / zone.offsetWidth, (b.offsetTop + e.offsetY) / zone.offsetHeight);
  }
  function viserZone(u, v) {
    return getComputedStyle(zone).getPropertyValue('--vertical').trim() === '1' ? viser(v * 12, 3 - u * 3) : viser(u * 12, v * 3);
  }
  const table = $('.rl-table');
  let vise = null;
  const surPiste = {};                                                  // les cases de la piste, par numéro
  const eclairer = L => L.forEach(n => { cases['n' + n].classList.add('vise'); surPiste[n].classList.add('vise'); });
  function montrer(id) {
    if (id === vise) return; vise = id;
    $$('.vise').forEach(b => b.classList.remove('vise'));
    if (!id || tourne) return;
    eclairer(numeros(id)); if (DEHORS[id]) cases[id].classList.add('vise');
  }
  // souris : gauche pose, droit retire (maintenu : retire tout ce qu'on survole), droit dans le vide annule le dernier geste
  table.addEventListener('click', e => { if (glisse || lache) return; const id = idSous(e); if (id) poser(id); if (e.detail) document.activeElement?.blur(); });
  const feutre = $('.rl-feutre');
  feutre.addEventListener('contextmenu', e => { e.preventDefault(); if (e.pointerType === 'touch') { const id = idSous(e); if (id) retirer(id); } });
  feutre.addEventListener('pointerdown', e => { if (e.button !== 2 || e.pointerType !== 'mouse') return; const id = idSous(e); if (id && mises[id]) retirer(id); else if (!resultat) annuler(); });
  table.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; const id = idSous(e); montrer(id); if (e.buttons & 2 && id && !glisse) retirer(id); });
  // prendre un jeton posé et le poser ailleurs (souris ou doigt)
  let prise = null, glisse = false, lache = false;
  function finir() { prise?.fantome?.remove(); $$('.pile--prise').forEach(p => p.classList.remove('pile--prise')); jeu.classList.remove('glisse'); prise = null; glisse = false; semis = null; }
  // souris : glisser depuis une case vide pose un jeton sur chaque case traversée (une fois par case, et un seul geste à annuler)
  let semis = null;
  function semer(id) {
    if (semis.faits.has(id)) return true;
    const avant = total(); semis.faits.add(id); poser(id); if (total() <= avant) return false; semis.somme += total() - avant;   // plus d'argent, ou maximum atteint : on s'arrête là
    semis.base ??= pas.length - 1; semis.nb++; return true;
  }
  function tracer(x, y) {
    const t = semis, n = Math.max(1, Math.ceil(Math.hypot(x - t.x, y - t.y) / 10)), x0 = t.x, y0 = t.y; t.x = x; t.y = y;
    for (let i = 1; i <= n; i++) {                                      // souris rapide : on repasse par les points intermédiaires
      const px = x0 + (x - x0) * i / n, py = y0 + (y - y0) * i / n, b = document.elementsFromPoint(px, py).map(o => o.closest('.rl-table [data-pos]')).find(Boolean); if (!b) continue;
      const r = b.getBoundingClientRect(); if (Math.min(px - r.left, r.right - px) < r.width * .15 || Math.min(py - r.top, r.bottom - py) < r.height * .15) continue;   // un bord frôlé ne compte pas
      if (!semer(b.dataset.pos)) { t.fini = true; return; }
    }
  }
  table.addEventListener('pointerdown', e => {
    if (e.button || e.pointerType !== 'mouse' || gomme || tourne || !pause.hidden) return;
    const id = idSous(e), dessus = e.target.closest('.pile') || !zone.contains(e.target) && mises[id]; if (!id || dessus && !resultat) return;
    semis = { id, x: e.clientX, y: e.clientY, faits: new Set(), nb: 0, somme: 0, base: null, parti: false, fini: false };
  });
  addEventListener('pointermove', e => {
    if (!semis || e.pointerType !== 'mouse') return;
    if (tourne || !(e.buttons & 1)) { semis = null; return; }
    if (!semis.parti) { if (Math.hypot(e.clientX - semis.x, e.clientY - semis.y) < 7) return; semis.parti = true; semis.fini = !semer(semis.id); }
    if (!semis.fini) tracer(e.clientX, e.clientY);
  });
  addEventListener('pointerup', e => {
    if (!semis || e.pointerType !== 'mouse' || e.button) return; const t = semis; semis = null; if (!t.parti) return;
    lache = true; setTimeout(() => { lache = false; });
    if (t.nb > 1) { pas.length = Math.min(pas.length, t.base + 1); if (!t.fini) muet(`${plur(t.nb)} posés, ${fmt(t.somme)} en tout.`); }
  });
  table.addEventListener('pointerdown', e => {
    if (e.button || !e.isPrimary || gomme || tourne || resultat || !pause.hidden) return;
    const p = e.target.closest('.pile'), b = e.target.closest('[data-pos]'), id = p?.dataset.id ?? (e.pointerType === 'mouse' && b && !zone.contains(b) ? b.dataset.pos : null);
    if (!id || !mises[id]) return;
    if (e.target.hasPointerCapture?.(e.pointerId)) e.target.releasePointerCapture(e.pointerId);
    prise = { id, x: e.clientX, y: e.clientY, doigt: e.pointerId };
  });
  addEventListener('pointermove', e => {
    if (!prise || e.pointerId !== prise.doigt) return;
    if (!glisse) {
      if (Math.hypot(e.clientX - prise.x, e.clientY - prise.y) < 7) return;
      const p = $(`.pile[data-id="${prise.id}"]`); if (!p || tourne) return finir();
      glisse = true; jeu.classList.add('glisse'); p.classList.add('pile--prise');
      prise.fantome = p.cloneNode(true); prise.fantome.className = 'pile pile--fantome'; jeu.append(prise.fantome); sons.jeton(.25);
    }
    prise.fantome.style.translate = `${e.clientX}px ${e.clientY}px`;
    const id = table.contains(e.target) ? idSous(e) : null; montrer(id);
    if (id) muet(id === prise.id ? 'Repose le jeton ou choisis une autre case.' : `Vers ${nom(id)} : rapporte ${rapport(id)} fois la mise.`);
  });
  addEventListener('pointerup', e => {
    if (!prise || e.pointerId !== prise.doigt) return;
    const de = prise.id, vers = glisse && table.contains(e.target) ? idSous(e) : null, bouge = glisse; finir(); if (!bouge) return;
    lache = true; setTimeout(() => { lache = false; }); if (e.pointerType !== 'mouse') montrer(null);
    if (!vers || vers === de || tourne || !mises[de]) return muet(`${nom(de)} : la mise n'a pas bougé.`);
    const m = (mises[vers] || 0) + mises[de]; if (m > MAX_CASE) return dire(`${fmt(MAX_CASE)} maximum par case.`, 'non');
    pas.push({ ...mises }); mises[vers] = m; delete mises[de]; dessinerMises(vers); maj(); sons.jeton();
    muet(`${nom(vers)} : ${fmt(m)} misés, ${fmt(m * rapport(vers))} si ça sort.`);
  });
  addEventListener('pointercancel', e => { if (prise && e.pointerId === prise.doigt) finir(); });

  // les annonces : un jeton de la valeur choisie à chaque endroit, en plus de ce qui est déjà posé
  function annoncer(titre, ids) {
    if (tourne || !pause.hidden) return;
    const v = aPortee(jeton, S.solde - total(), ids.length), cout = ids.length * v;
    if (!v) return dire('Mise trop chère.', 'non');
    const o = resultat ? {} : { ...mises }; for (const id of ids) o[id] = (o[id] || 0) + v;
    if (Object.values(o).some(m => m > MAX_CASE)) return dire(`${fmt(MAX_CASE)} maximum par case.`, 'non');
    prendreGomme(false); nettoyer(); pas.push({ ...mises }); mises = o; dessinerMises(); maj(); sons.jouer('gain', .45);
    muet(`${titre} : ${plur(ids.length)} de ${court(v)} posé${ids.length > 1 ? 's' : ''}, ${fmt(cout)} en tout.`); return true;
  }
  const plur = n => `${n} jeton${n > 1 ? 's' : ''}`;
  function montrerAnnonce(titre, ids) {                                          // au survol : les numéros couverts s'éclairent
    montrer(null); if (tourne || resultat) return;
    const n = new Set(ids.flatMap(numeros)); eclairer([...n]); vise = 'annonce';
  }
  $('[data-annonces]').replaceChildren(...Object.entries(ANNONCES).filter(([k]) => !['voisins', 'tiers', 'orphelins', 'zero'].includes(k)).map(([k, [titre, ids]]) => {
    const li = document.createElement('li'), b = document.createElement('button'); b.type = 'button'; b.dataset.annonce = k; b.append(titre + ' ', document.createElement('b'));
    b.addEventListener('click', e => { if (annoncer(titre, ids)) refermer(e); else if (e.detail) b.blur(); });
    b.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') montrerAnnonce(titre, ids); }); b.addEventListener('pointerleave', () => { if (vise === 'annonce') montrer(null); });
    b.addEventListener('focus', () => { if (b.matches(':focus-visible')) montrerAnnonce(titre, ids); }); b.addEventListener('blur', () => { if (vise === 'annonce') montrer(null); });
    li.append(b); return li;
  }));

  // la piste : la roue mise à plat, un jeton sur le numéro cliqué et sur ses voisins des deux côtés
  const CLE_VOISINS = CLE + '-voisins', piste = $('[data-piste]'); let nbv = 2;
  try { const v = localStorage.getItem(CLE_VOISINS); if (/^[0-9]$/.test(v ?? '')) nbv = +v; } catch { /* navigation privée */ }
  const autour = n => [nbv ? `Le ${n} et ses voisins (${nbv} de chaque côté)` : `Le ${n}`, voisinsDe(n, nbv).map(x => 'n' + x)];
  (() => {
    const P = 44, B = 40, H = 158, X = H / 2, r2 = X - 1, r1 = r2 - B, D = X + 15 * P, NS = 'http://www.w3.org/2000/svg', c = X;
    const el = (t, a, dans) => { const e = document.createElementNS(NS, t); for (const [k, v] of Object.entries(a)) e.setAttribute(k, v); dans?.append(e); return e; };
    const svg = el('svg', { viewBox: `0 0 ${D + X} ${H}` }), pt = (cx, r, a) => `${(cx + r * Math.cos(a)).toFixed(1)} ${(c + r * Math.sin(a)).toFixed(1)}`;
    const agir = (g, quoi) => {
      g.addEventListener('click', e => { annoncer(...quoi()); if (e.detail) document.activeElement?.blur(); });
      g.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') montrerAnnonce(...quoi()); }); g.addEventListener('pointerleave', () => { if (vise === 'annonce') montrer(null); });
      g.addEventListener('focus', () => { if (g.matches(':focus-visible')) montrerAnnonce(...quoi()); }); g.addEventListener('blur', () => { if (vise === 'annonce') montrer(null); });
    };
    const x = k => X + k * P, h = c - r1, b = c + r1;
    // les zones du milieu : chacune pose la mise du même nom
    const zones = { tiers: [`M${X} ${h}H${x(3)}L${x(5)} ${b}H${X}A${r1} ${r1} 0 0 1 ${X} ${h}Z`, x(1.7)], orphelins: [`M${x(3)} ${h}H${x(8)}V${b}H${x(5)}Z`, x(6.1)],
      voisins: [`M${x(8)} ${h}H${x(13)}Q${x(12)} ${c} ${x(13)} ${b}H${x(8)}Z`, x(10.3)], zero: [`M${x(13)} ${h}H${D}A${r1} ${r1} 0 0 1 ${D} ${b}H${x(13)}Q${x(12)} ${c} ${x(13)} ${h}Z`, x(14.1)] };
    for (const [k, [d, tx]] of Object.entries(zones)) {
      const g = el('g', { class: 'rl-zone', role: 'button', tabindex: 0, 'aria-label': ANNONCES[k][0] }, svg); el('path', { d }, g);
      el('text', { x: tx, y: c }, g).textContent = k === 'voisins' ? 'Voisins' : ANNONCES[k][0]; agir(g, () => ANNONCES[k]);
      g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); e.stopPropagation(); annoncer(...ANNONCES[k]); } });
    }
    const depart = ORDRE.indexOf(24), tour = [...ORDRE.slice(depart), ...ORDRE.slice(0, depart)];   // en haut du 24 au 35, puis 3 26 0, en bas du 32 au 30, puis 8 23 10 5
    tour.forEach((n, i) => {
      let d, tx, ty;
      const arc = (cx, a0, a1) => { const m = (a0 + a1) / 2; d = `M${pt(cx, r2, a0)}A${r2} ${r2} 0 0 1 ${pt(cx, r2, a1)}L${pt(cx, r1, a1)}A${r1} ${r1} 0 0 0 ${pt(cx, r1, a0)}Z`; [tx, ty] = pt(cx, (r1 + r2) / 2, m).split(' '); };
      if (i < 15) { d = `M${x(i)} ${c - r2}h${P}v${B}h${-P}Z`; tx = x(i + .5); ty = c - r2 + B / 2; }
      else if (i < 18) arc(D, -Math.PI / 2 + (i - 15) * Math.PI / 3, -Math.PI / 2 + (i - 14) * Math.PI / 3);
      else if (i < 33) { const j = 32 - i; d = `M${x(j)} ${c + r1}h${P}v${B}h${-P}Z`; tx = x(j + .5); ty = c + r1 + B / 2; }
      else arc(X, Math.PI / 2 + (i - 33) * Math.PI / 4, Math.PI / 2 + (i - 32) * Math.PI / 4);
      const g = surPiste[n] = el('g', { class: 'rl-n n-' + couleur(n), role: 'button', tabindex: n ? -1 : 0, 'aria-label': `Le ${n} et ses voisins` }, svg);
      el('path', { d }, g); el('text', { x: tx, y: ty }, g).textContent = n; agir(g, () => autour(n));
      g.addEventListener('keydown', e => {                              // flèches : on suit la roue
        const s = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
        if (s) { e.preventDefault(); surPiste[tour[(i + s + 37) % 37]].focus(); } else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); e.stopPropagation(); annoncer(...autour(n)); }
      });
    });
    piste.firstElementChild.append(svg);
  })();
  function reglerVoisins(k) {
    nbv = Math.min(9, Math.max(0, k)); $('[data-nbv]').textContent = nbv; const [moins, plus] = [-1, 1].map(v => $(`[data-voisins="${v}"]`)); moins.disabled = nbv === 0; plus.disabled = nbv === 9;
    try { localStorage.setItem(CLE_VOISINS, nbv); } catch { /* idem */ }
  }
  reglerVoisins(nbv);
  $$('[data-voisins]').forEach(b => b.addEventListener('click', e => {
    reglerVoisins(nbv + +b.dataset.voisins); if (e.detail) b.blur();
  }));

  // les panneaux : mises favorites et statistiques, un seul ouvert à la fois
  const panneaux = $$('[data-panneau]');
  function ouvrir(quel) { panneaux.forEach(b => { const oui = b.dataset.panneau === quel; b.setAttribute('aria-expanded', oui); $('#rl-' + b.dataset.panneau).hidden = !oui; }); dessinerStats(); if (quel && innerWidth < 1100) $('#rl-' + quel).scrollIntoView({ block: 'center', behavior: calme.matches ? 'auto' : 'smooth' }); }
  panneaux.forEach(b => b.addEventListener('click', e => { ouvrir(b.getAttribute('aria-expanded') === 'true' ? null : b.dataset.panneau); if (e.detail) b.blur(); }));
  $$('[data-fermer]').forEach(b => b.addEventListener('click', () => { const q = b.closest('.rl-panneau').id.slice(3); ouvrir(null); $(`[data-panneau="${q}"]`).focus(); }));
  $('.rl-outils').addEventListener('keydown', e => { if (e.key === 'Escape' && !e.defaultPrevented && $('.rl-panneau:not([hidden])')) { e.stopPropagation(); ouvrir(null); } });
  function refermer(e) { ouvrir(null); if (!e.detail) $('[data-panneau="favoris"]').focus(); }   // mise posée : le menu a fait son travail
  let statsDe = '';
  function dessinerStats() {
    const boite = $('[data-stats]'); if ($('#rl-stats').hidden) return;
    const c = S.hist.join(); if (c === statsDe && boite.children.length) return; statsDe = c;
    const s = stats(S.hist); if (!s.N) { boite.innerHTML = '<p>Aucun tirage pour l\'instant.</p>'; return; }
    const pc = n => Math.round(n / s.N * 100) + '\u00a0%', rond = (n, t) => `<li><span class="n-${couleur(n)}">${n}</span>${t}</li>`;
    const barre = L => `<div class="rl-part">${L.map(([k, t, ton]) => `<div style="flex:${Math.max(s.part[k], s.N * .1)}" class="${ton}"><b>${pc(s.part[k])}</b><span>${t}</span></div>`).join('')}</div>`;
    boite.innerHTML = barre([['rouge', 'Rouge', 'n-rouge'], ['zero', 'Zéro', 'n-vert'], ['noir', 'Noir', 'n-noir']]) + barre([['pair', 'Pair', ''], ['impair', 'Impair', '']]) + barre([['manque', '1 à 18', ''], ['passe', '19 à 36', '']])
      + barre([['d1', '1re 12', ''], ['d2', '2e 12', ''], ['d3', '3e 12', '']])
      + `<h3>Les plus sortis</h3><ul>${s.chauds.map(n => rond(n, `${s.fois[n]} fois`)).join('')}</ul><h3>Absents depuis</h3><ul>${s.absents.map(([n, k]) => rond(n, `${k} tours`)).join('')}</ul>`
      + `<h3>Derniers numéros</h3><ol>${S.hist.slice(0, 40).map(n => `<li class="n-${couleur(n)}">${n}</li>`).join('')}</ol><p>Sur les ${s.N} derniers tirages. La bille n'a pas de mémoire : ça ne prédit pas le prochain.</p>`;
  }

  // mises enregistrées : on garde un tapis entier et on le repose d'un clic (dans ce navigateur)
  const CLE_FAV = CLE + '-favoris', liste = $('[data-favoris]'), bGarder = $('[data-garder]');
  const cle = o => Object.keys(o).sort().map(k => k + ':' + o[k]).join(' ');
  const valable = o => o && typeof o === 'object' && Object.keys(o).length > 0 && Object.entries(o).every(([id, m]) =>
    (Object.hasOwn(DEHORS, id) || /^n\d+(-\d+)*$/.test(id) && (id === 'n0' || viser(...ancre(id).map((v, i) => Math.min(i ? 2.99 : 11.99, Math.max(.01, v)))) === id)) && Number.isInteger(m) && m >= 1000 && m <= MAX_CASE && m % 1000 === 0);
  function favoris() { try { const l = JSON.parse(localStorage.getItem(CLE_FAV)); return Array.isArray(l) ? l.map(f => valable(f?.mises) ? { nom: String(f.nom || '').slice(0, 20), mises: f.mises } : valable(f) ? { nom: '', mises: f } : null).filter(Boolean).slice(0, MAX_FAVORIS) : []; } catch { return []; } }
  function garder(l) { try { localStorage.setItem(CLE_FAV, JSON.stringify(l)); return true; } catch { return false; } }
  function titre(o) { const n = Object.keys(o).map(nom); return n.length < 3 ? n.join(' + ') : `${n[0]} + ${n.length - 1} autres`; }
  const nomDe = f => f.nom || titre(f.mises);
  const CRAYON = '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M4 16l.8-3.4L13.4 4a1.4 1.4 0 0 1 2 0l.6.6a1.4 1.4 0 0 1 0 2L7.4 15.2z"/></svg>';
  function dessinerFavoris() {
    liste.replaceChildren(...favoris().map(f => {
      const o = f.mises, li = document.createElement('li'), b = document.createElement('button'), n = document.createElement('button'), x = document.createElement('button'), t = document.createElement('b');
      b.type = n.type = x.type = 'button'; b.className = 'rl-fav'; n.className = 'rl-fav-n'; x.className = 'rl-fav-x'; b.title = Object.entries(o).map(([id, m]) => `${nom(id)} : ${fmt(m)}`).join('\n');
      t.textContent = court(somme(o)); b.append(nomDe(f) + ' ', t); n.innerHTML = CRAYON; n.title = 'Renommer'; n.setAttribute('aria-label', `Renommer la mise ${nomDe(f)}`); x.textContent = '×'; x.setAttribute('aria-label', `Oublier la mise ${nomDe(f)}`);
      b.addEventListener('click', e => { if (rejouer(f)) refermer(e); else if (e.detail) b.blur(); });
      n.addEventListener('click', () => renommer(li, f));
      x.addEventListener('click', () => { garder(favoris().filter(g => cle(g.mises) !== cle(o))); dessinerFavoris(); maj(); muet('Mise oubliée.'); });
      li.append(b, n, x); return li;
    }));
  }
  function renommer(li, f) {                                            // Entrée ou clic ailleurs garde le nom, Échap annule, vide = nom automatique
    const i = document.createElement('input'); let fini = false; i.type = 'text'; i.maxLength = 20; i.value = f.nom; i.placeholder = titre(f.mises); i.setAttribute('aria-label', 'Nom de la mise');
    const fin = oui => {
      if (fini) return; fini = true; const v = i.value.trim();
      if (oui && v !== f.nom) { garder(favoris().map(g => cle(g.mises) === cle(f.mises) ? { ...g, nom: v } : g)); muet(v ? `Mise renommée : ${v}.` : 'La mise reprend son nom automatique.'); }
      dessinerFavoris(); maj();
    };
    i.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Enter') fin(true); else if (e.key === 'Escape') { e.preventDefault(); fin(false); } });
    i.addEventListener('blur', () => fin(true)); li.replaceChildren(i); i.focus(); i.select();
  }
  function rejouer(f) {
    const o = f.mises;
    if (tourne || !pause.hidden) return;
    if (somme(o) > S.solde) return dire('Mise trop chère.', 'non');
    nettoyer(); pas.push({ ...mises }); mises = { ...o }; dessinerMises(); maj(); sons.jouer('gain', .45); muet(`${nomDe(f)} : ${fmt(total())} sur la table.`); return true;
  }
  const aGarder = () => total() ? mises : dernieres;                    // la mise posée, sinon la dernière jouée
  bGarder.addEventListener('click', () => {
    const o = aGarder(), l = favoris(); if (tourne || !o) return;
    if (l.some(f => cle(f.mises) === cle(o))) return dire('Cette mise est déjà enregistrée.');
    if (l.length >= MAX_FAVORIS) return dire(`${MAX_FAVORIS} mises enregistrées maximum : oublies-en une d'abord.`, 'non');
    if (!garder([...l, { nom: '', mises: { ...o } }])) return dire('Ton navigateur bloque l\'enregistrement.', 'non');
    dessinerFavoris(); muet('Mise enregistrée.');
  });
  dessinerFavoris();
  addEventListener('storage', e => { if (e.key === CLE_FAV) dessinerFavoris(); });

  addEventListener('keydown', e => {
    if (e.altKey || e.metaKey || !pause.hidden || e.target.closest?.('input, textarea, select, [role="dialog"]')) return;
    const q = jeu.getBoundingClientRect(); if (q.bottom < 80 || q.top > innerHeight - 80) return;                      // table hors de l'écran
    const k = e.key.toLowerCase(), libre = document.activeElement === document.body || !document.activeElement;
    if (e.ctrlKey) { if (k === 'z') { e.preventDefault(); annuler(); } return; }
    if (e.repeat) { if (k === ' ' && libre) e.preventDefault(); return; }
    const chiffre = /^(Digit|Numpad)([1-5])$/.exec(e.code);
    if (chiffre) $$('[data-jeton]')[chiffre[2] - 1].click();
    else if (k === ' ' && libre) { e.preventDefault(); if (tourne) $('.rl-roue').click(); else $('[data-lancer]').click(); }
    else if (k === 'z') annuler();
    else if (k === 'r') $('[data-remiser]').click();
    else if (k === 'x') $('[data-effacer]').click();
    else if (k === 'm') bMusique.click();
    else if (k === 'f' && bPlein.offsetParent) plein();
  });
  table.addEventListener('pointerleave', () => montrer(null));
  table.addEventListener('focusin', e => { if (e.target.matches(':focus-visible')) montrer(e.target.dataset.pos); });
  table.addEventListener('keydown', e => { if ((e.key === 'Delete' || e.key === 'Backspace') && e.target.dataset.pos) { e.preventDefault(); retirer(e.target.dataset.pos); } });
  $$('[data-jeton]').forEach(b => b.addEventListener('click', e => { jeton = +b.dataset.jeton; prendreGomme(false); nettoyer(); maj(); sons.jeton(.25); if (e.detail) b.blur(); }));
  $('[data-annuler]').addEventListener('click', annuler);
  $('[data-effacer]').addEventListener('click', e => {
    const double = performance.now() - prisA < 350; prisA = double ? 0 : performance.now(); if (e.detail) e.currentTarget.blur();
    if (double) { pas.push({ ...mises }); mises = {}; prendreGomme(false); dessinerMises(); maj(); return muet('Tout est effacé.'); }
    prendreGomme(!gomme); muet(gomme ? 'Gomme : clique sur un jeton posé pour l\'enlever.' : 'Gomme rangée.');
  });
  $('[data-remiser]').addEventListener('click', () => {
    nettoyer(); pas.push({ ...mises });
    mises = total() ? Object.fromEntries(Object.entries(mises).map(([k, m]) => [k, m * 2])) : { ...dernieres };
    dessinerMises(); maj(); sons.jouer('gain', .45); muet(`${fmt(total())} sur la table.`);
  });

  const toile = $('canvas');
  function tailler() {                                                  // aussi net que l'écran, jamais plus
    const large = toile.offsetWidth || Math.min(innerWidth - 12, 520), w = Math.min(1400, Math.round(large * Math.min(2, Math.max(1.5, devicePixelRatio || 1))));
    if (Math.abs(w - toile.width) < 40) return false;
    toile.width = w; toile.height = Math.round(w * .895); return true;
  }
  tailler();
  const roue = new Roue(toile);

  // plein écran (ordinateur) : bouton ou touche F, Échap pour sortir
  const bPlein = $('[data-plein]');
  const enPlein = () => jeu.classList.contains('plein');
  function mettre(oui) {                                                // si le navigateur refuse, la table remplit quand même la fenêtre
    if (oui === enPlein()) return;
    jeu.classList.toggle('plein', oui); document.documentElement.style.overflow = oui ? 'hidden' : '';
    bPlein.setAttribute('aria-pressed', oui); bPlein.title = oui ? 'Quitter le plein écran (Échap)' : 'Plein écran (F)';
    requestAnimationFrame(() => requestAnimationFrame(retailler));
  }
  function plein() {
    if (enPlein()) { mettre(false); if (document.fullscreenElement) document.exitFullscreen(); return; }
    mettre(true); try { jeu.requestFullscreen?.({ navigationUI: 'hide' })?.catch(() => {}); } catch { /* la fenêtre suffit */ }
  }
  let aRetailler = false;
  const retailler = () => { if (tourne) { aRetailler = true; return; } aRetailler = false; if (tailler()) { roue.mesurer(); roue.preparer(); } };
  bPlein.addEventListener('click', plein);
  document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement) mettre(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && enPlein()) mettre(false); });
  $('.rl-roue').addEventListener('click', () => { if (tourne && !roue.saute) { roue.saute = true; sons.abreger(); } });

  const CLE_SON = CLE + '-son', bSon = $('[data-son]');
  const gVol = $('[data-volume]'); let avant = 100;                      // la jauge ; l'icône coupe puis remet au même niveau
  function volume(v, garder = true) {
    v = Math.min(100, Math.max(0, Math.round(v))); if (v) avant = v;
    gVol.value = v; gVol.style.setProperty('--v', v + '%'); gVol.setAttribute('aria-valuetext', v ? v + ' %' : 'coupé'); sons.regler(v / 100);
    bSon.setAttribute('aria-pressed', v > 0); bSon.title = v ? 'Couper le son' : 'Remettre le son';
    if (garder) try { localStorage.setItem(CLE_SON, v); } catch { /* idem */ }
  }
  gVol.addEventListener('input', () => volume(+gVol.value));
  gVol.addEventListener('change', () => { if (!tourne) sons.jeton(); });   // un jeton pour juger du niveau
  gVol.addEventListener('pointerup', () => gVol.blur());                 // rend la main aux raccourcis clavier
  bSon.addEventListener('click', () => { volume(+gVol.value ? 0 : avant); if (!tourne) sons.jeton(); });
  let vu0 = null; try { vu0 = localStorage.getItem(CLE_SON); } catch { /* idem */ }
  volume(vu0 === 'non' ? 0 : /^\d+$/.test(vu0 || '') ? +vu0 : 100, false);
  const CLE_MELANGE = CLE + '-melange', jauges = $$('[data-voie]'); let melange = {}, essai = null;   // une jauge par sorte de son
  try { melange = JSON.parse(localStorage.getItem(CLE_MELANGE)) || {}; } catch { /* idem */ }
  for (const j of jauges) {
    const k = j.dataset.voie, poser = v => { j.value = v; j.style.setProperty('--v', v + '%'); j.setAttribute('aria-valuetext', v ? v + ' %' : 'coupé'); j.nextElementSibling.textContent = v ? v + ' %' : 'coupé'; sons.doser(k, v / 100); };
    poser(Number.isFinite(melange[k]) ? Math.min(100, Math.max(0, melange[k])) : 100);
    j.addEventListener('input', () => { poser(+j.value); melange[k] = +j.value; try { localStorage.setItem(CLE_MELANGE, JSON.stringify(melange)); } catch { /* idem */ } });
    j.addEventListener('change', () => {                                // un extrait pour juger du niveau ; la musique, elle, joue déjà
      if (essai) { essai.g.gain.setTargetAtTime(0, sons.ctx.currentTime, .03); essai = null; }
      if (tourne || k === 'musique') return;
      if (k === 'jetons') { sons.jeton(); return; }
      essai = sons.jouer({ bille: 'bille', eclairs: 'tonnerre', tic: 'tic' }[k], .8, 1, k === 'bille' ? 2.6 : 0);
      if (essai && k === 'bille') essai.s.stop(sons.ctx.currentTime + 2);
    });
  }
  const CLE_MUSIQUE = CLE + '-musique', bMusique = $('[data-musique]');
  function musique(oui, garder = true) {
    bMusique.setAttribute('aria-pressed', oui); bMusique.title = (oui ? 'Couper la musique' : 'Remettre la musique') + ' (M)'; sons.musique(oui);
    if (garder) try { localStorage.setItem(CLE_MUSIQUE, oui ? 'oui' : 'non'); } catch { /* idem */ }
  }
  bMusique.addEventListener('click', e => { sons.reveiller(); musique(bMusique.getAttribute('aria-pressed') !== 'true'); if (e.detail) bMusique.blur(); });
  let vuM = null; try { vuM = localStorage.getItem(CLE_MUSIQUE); } catch { /* idem */ }
  musique(vuM !== 'non', false); addEventListener('visibilitychange', () => sons.musique());
  sons.charger(jeu.dataset.sons);
  jeu.addEventListener('pointerdown', () => sons.reveiller()); addEventListener('keydown', () => sons.reveiller());

  $$('.rl-actions button, [data-son], [data-plein]').forEach(b => b.addEventListener('click', e => { if (e.detail) b.blur(); }));
  $('[data-lancer]').addEventListener('click', async () => {
    const t = total(); if (tourne || !t || t > S.solde || commun() || connecte) return;   // secours sans compte, si la table ne répond pas
    tourne = true; montrer(null);
    const jouees = { ...mises }, vu = { hist: S.hist, mults: S.mults, record: S.record, lancers: S.lancers }, tire = tirerChanceux(jouees), eclairs = tirerEclairs(), gagne = encaisser(jouees, tire, eclairs);
    S.hist = [tire, ...S.hist].slice(0, 100); S.mults = [eclairs[tire] || 0, ...(S.mults || [])].slice(0, 100); sauver();
    await jouer(jouees, tire, gagne, vu, eclairs);
  });
  function encaisser(jouees, tire, eclairs) {                                    // sans compte ; enregistré tout de suite : recharger la page ne rembourse pas
    const gagne = Object.entries(jouees).reduce((s, [id, m]) => s + rendu(id, m, tire, eclairs), 0);
    S.solde += gagne - somme(jouees); S.lancers++; S.record = Math.max(S.record, gagne); if (!S.solde) S.retour = minuit(); return gagne;
  }
  function ranger() {                                                   // ordinateur : la roue surgit au milieu, le tapis se range en petit dans le coin
    const W = feutre.clientWidth, H = feutre.clientHeight, p = $('.rl-plan'), k = Math.min(.44, ((W - $('.rl-roue').offsetWidth) / 2 - 30) / p.offsetWidth);
    feutre.style.setProperty('--plan', `translate(${18 + p.offsetWidth * k / 2 - p.offsetLeft - p.offsetWidth / 2}px, ${H - 18 - p.offsetHeight * k / 2 - p.offsetTop - p.offsetHeight / 2}px) scale(${k})`);
  }
  // ---------- l'orage : 1 à 5 numéros frappés pendant que la bille tourne sur le bord ----------
  const toileFoudre = document.createElement('canvas'), cartes = document.createElement('ol'); toileFoudre.className = 'rl-foudre'; toileFoudre.setAttribute('aria-hidden', 'true');
  cartes.className = 'rl-eclairs'; cartes.setAttribute('aria-label', 'Numéros frappés par un éclair'); feutre.append(toileFoudre, cartes);
  function eteindre() { cartes.replaceChildren(); roue.foudre = []; $$('.rl-x').forEach(b => b.remove()); $$('.rl-table .foudre').forEach(b => b.classList.remove('foudre')); Object.values(surPiste).forEach(g => g.classList.remove('foudre')); }
  function allumer(n, x) {
    roue.foudre.push(+n); cases['n' + n].classList.add('foudre');
    const e = document.createElement('em'); e.className = 'rl-x'; e.textContent = 'x' + x; if (+n) { const [h, v] = ancre('n' + n); e.style.setProperty('--x', h / 12); e.style.setProperty('--y', v / 3); couche.append(e); } else cases.n0.append(e); surPiste[n].classList.add('foudre');
    const li = document.createElement('li'), a = document.createElement('span'), b = document.createElement('b'); a.className = 'n-' + couleur(+n); a.textContent = n; b.textContent = 'x' + x; li.dataset.n = n; li.append(a, b); cartes.append(li); return li;
  }
  function trait(x0, y0, x1, y1, ecart) {                               // une ligne brisée : on casse chaque segment en deux, de moins en moins fort
    let L = [[x0, y0], [x1, y1]];
    for (let e = ecart; e > 2.5; e /= 1.9) L = L.flatMap((p, i) => { if (!i) return [p]; const q = L[i - 1], dx = p[0] - q[0], dy = p[1] - q[1], l = Math.hypot(dx, dy) || 1, d = (Math.random() - .5) * 2 * e; return [[(p[0] + q[0]) / 2 - dy / l * d, (p[1] + q[1]) / 2 + dx / l * d], p]; });
    return L;
  }
  function frapper(n, carte) {
    const o = toileFoudre.getBoundingClientRect(), r = roue.t.getBoundingClientRect(), d = Math.min(1.5, devicePixelRatio || 1), c = toileFoudre.getContext('2d'); if (!o.width) return;
    toileFoudre.width = o.width * d; toileFoudre.height = o.height * d;
    const [px, py] = roue.ou(+n), x = r.left - o.left + px * r.width, y = r.top - o.top + py * r.height, x0 = x + (Math.random() - .5) * o.width * .35;
    const tronc = trait(x0, -10, x, y, Math.max(40, y * .16)), branches = [.3, .5, .7].map(p => { const [a, b] = tronc[Math.floor(tronc.length * p)], s = Math.random() < .5 ? -1 : 1; return trait(a, b, a + s * (50 + Math.random() * 110), b + 40 + Math.random() * 90, 22); });
    const k = carte.getBoundingClientRect(), bord = k.width * .95 + 6, cx = Math.max(bord, Math.min(o.width - bord, x)), ici = (e, dy) => `translate(${o.left + (dy ? cx : x) - k.left - k.width / 2}px, ${o.top + y - k.top - k.height / 2 + (dy || 0)}px) scale(${e})`;   // la carte jaillit de la case frappée, puis file à sa place
    carte.animate([{ transform: ici(.2), opacity: 0, easing: 'cubic-bezier(.2, 1.3, .4, 1)' }, { transform: ici(1.9, -46), opacity: 1, offset: .26 }, { transform: ici(1.8, -52), opacity: 1, offset: .62, easing: 'cubic-bezier(.5, 0, .2, 1)' }, { transform: 'none', opacity: 1 }], { duration: 950 });
    const t0 = performance.now(), jeton = frapper.jeton = {};
    const image = now => {
      if (frapper.jeton !== jeton) return; const q = (now - t0) / 420; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, o.width, o.height); if (q >= 1) return;
      const f = q < .12 ? 1 : (1 - q) ** 1.6; c.fillStyle = `rgba(150,200,255,${.16 * f})`; c.fillRect(0, 0, o.width, o.height);
      const g = c.createRadialGradient(x, y, 0, x, y, 130); g.addColorStop(0, `rgba(235,247,255,${.95 * f})`); g.addColorStop(.25, `rgba(120,190,255,${.5 * f})`); g.addColorStop(1, 'rgba(80,140,255,0)'); c.fillStyle = g; c.fillRect(x - 130, y - 130, 260, 260);
      c.lineJoin = 'round'; const tracer = (L, l, s) => { c.beginPath(); L.forEach(([a, b], i) => i ? c.lineTo(a, b) : c.moveTo(a, b)); c.lineWidth = l; c.strokeStyle = s; c.stroke(); };
      for (const [L, k] of [[tronc, 1], ...branches.map(b => [b, .45])]) { tracer(L, 16 * k, `rgba(70,130,255,${.2 * f})`); tracer(L, 8 * k, `rgba(130,195,255,${.45 * f})`); tracer(L, 3 * k, `rgba(255,255,255,${f})`); }
      requestAnimationFrame(image);
    };
    requestAnimationFrame(image);
  }
  async function orage(eclairs) {
    if (!Object.keys(eclairs).length) return; jeu.classList.add('orage'); await dormir(800); let i = 0;
    await Promise.race([Promise.allSettled($('.rl-roue').getAnimations().map(a => a.finished)), dormir(700)]);   // la foudre attend que la roue soit en place
    for (const [n, x] of Object.entries(eclairs)) {
      if (!tourne) break; const vite = roue.saute, carte = allumer(n, x);
      if (!vite) { if (!calme.matches) frapper(n, carte); sons.jouer('tonnerre', .75 - .07 * i, .92 + Math.random() * .2); i++; await dormir(460); }
    }
  }
  async function jouer(jouees, tire, gagne, vu, eclairs = {}) {                        // la bille tombe sur un résultat déjà décidé
    const t = somme(jouees); tourne = true;
    eteindre(); const apres = S; S = { ...S, ...vu }; mises = jouees; maj(); S = apres;                                          // rien ne trahit le résultat avant la bille
    dire('Rien ne va plus.'); ranger(); jeu.classList.add('tourne'); badge.hidden = true;
    const ciel = orage(eclairs); await roue.lancer(tire, sons.lancer(t ? .9 : .4)); await ciel;   // plus discret quand on n'a rien misé
    const x = eclairs[tire]; if (x) $(`.rl-eclairs [data-n="${tire}"]`)?.classList.add('touche');

    const net = gagne - t, c = couleur(tire), detail = c === 'vert' ? '' : ` ${c}, ${tire % 2 ? 'impair' : 'pair'}`;
    badge.className = 'rl-badge n-' + c; badge.textContent = tire; badge.hidden = false;
    cases['n' + tire].classList.add('sorti'); jeu.classList.add('fini');
    $$('.pile').forEach(p => {
      const g = rendu(p.dataset.id, jouees[p.dataset.id], tire, eclairs);
      p.classList.add(g ? 'pile--gagne' : 'pile--perdue'); if (g) p.querySelector('b').textContent = court(g);
    });
    dire(`Le ${tire}${detail}${x ? `, frappé par l'éclair x${x} !` : '.'} ` + (!t ? '' : net > 0 ? `Tu touches ${fmt(gagne)} !` : net === 0 ? 'Tu récupères ta mise.' : gagne ? `Tu touches ${fmt(gagne)} pour ${fmt(t)} misés.` : `Perdu : ${fmt(t)}.`), net > 0 ? 'oui' : net < 0 ? 'non' : '');
    if (gagne) sons.jouer('gain', net > 0 ? .5 : .75); if (net > 0) sons.jouer('touche', .5); if (x && jouees['n' + tire]) sons.jouer('tonnerre', .9, .8); if (t && !gagne) sons.jouer('perte', .7);
    if (t) dernieres = jouees; mises = {}; pas = []; resultat = true; tourne = false; maj(); if (aRetailler) retailler(); if (connecte && t) classement();
    if (!JETONS.some(v => v === jeton && v <= S.solde)) { jeton = [...JETONS].reverse().find(v => v <= S.solde) || 1000; maj(); }
    setTimeout(() => jeu.classList.remove('orage'), 2600);                 // le ciel s'éclaircit avant que la roue reprenne sa place
    setTimeout(() => { eteindre(); jeu.classList.remove('tourne'); verifier(); }, 3250);   // les éclairs ne valent que pour ce tour : le tapis revient propre
    setTimeout(() => { if (!tourne && resultat) { nettoyer(); maj(); } }, 7500);          // puis le numéro sorti et les jetons gagnants s'effacent
  }

  // ---------- la roulette commune : elle tourne en continu, la même bille pour tout le monde, avec ou sans compte ----------
  const T = { fin: 0, manche: null, vue: null, joueurs: [], pret: false }, bande = $('[data-commune]'), bLancer = $('[data-lancer]');
  let envoye = null, file = Promise.resolve(), minuterie = 0, tour = 0, cloture = false, dessin = '';
  const commun = () => T.fin > 0, dormir = ms => new Promise(ok => setTimeout(ok, ms));
  function envoyer(m) {                                                 // un appel à la fois ; null = je suis là, sans toucher à mes mises
    file = file.catch(() => {}).then(() => { if (!connecte) return COMPTE.rpc('roulette_fil', {}, true); if (m) envoye = cle(m); return COMPTE.rpc('roulette_table', { p_mises: m, p_manche: T.manche }); }); return file;
  }
  function quitter() { T.fin = 0; T.joueurs = []; presents = null; dessinerCommune(); }
  function oublierTable() { T.manche = T.vue = envoye = null; T.pret = false; journal.replaceChildren(); journal.hidden = true; gagnants.replaceChildren(); fete(); quitter(); }
  // le journal : qui arrive, qui part (les 4 dernières lignes)
  const journal = $('[data-journal]'); let presents = null;
  function noter(joueurs) {
    const la = new Map(joueurs.filter(j => !j.moi).map(j => [j.pseudo + '|' + j.avatar, j.pseudo])), avant = presents; presents = la; if (!avant) return;
    const lignes = [...[...la].filter(([k]) => !avant.has(k)).map(([, p]) => [p, 'a rejoint la table']), ...[...avant].filter(([k]) => !la.has(k)).map(([, p]) => [p, 'a quitté la table'])];
    for (const [p, quoi] of lignes) {
      const li = document.createElement('li'), h = document.createElement('time'), b = document.createElement('b');
      h.textContent = new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }); b.textContent = p; li.append(h, b, ' ' + quoi); journal.append(li);
      while (journal.children.length > 4) journal.firstElementChild.remove();
    }
    journal.hidden = !journal.children.length; journal.scrollTop = journal.scrollHeight;
  }
  // les gagnants de chaque tour (montant total touché, mise comprise)
  const gagnants = $('[data-gagnants]');
  const vainqueurs = (joueurs, moi) => moi ? [[null, moi]] : (joueurs || []).filter(j => j.gagne > j.mise).map(j => [j.pseudo, j.gagne]).sort((a, b) => b[1] - a[1]);
  // chacun descend le long du tapis et s'efface au bout de 5 secondes ; à plusieurs, ils partent l'un après l'autre, le plus gros d'abord
  const DESCENTE = 5000, fete = () => jeu.classList.toggle('fete', gagnants.children.length > 0);
  function feter(L) { gagnants.replaceChildren();                          // chaque tour repart d'une liste vide
    const chemin = gagnants.clientHeight - 22, ecart = Math.max(500, 26 / chemin * DESCENTE), attente = jeu.classList.contains('tourne') ? 3400 : 0;   // la roue s'en va d'abord
    L.slice(0, Math.min(12, 1 + Math.floor(10000 / ecart))).forEach(([p, n], i) => {
      const li = document.createElement('li'), b = document.createElement('b'), s = document.createElement('span');
      b.textContent = p ?? 'Tu'; s.textContent = `${p === null ? 'as' : 'a'} gagné ${court(n)}`; li.append(b, ' ', s); gagnants.append(li);
      li.animate([{ transform: 'none', opacity: 0 }, { opacity: 1, offset: .06 }, { opacity: 1, offset: .85 }, { transform: `translateY(${chemin}px)`, opacity: 0 }], { duration: DESCENTE, delay: attente + i * ecart, fill: 'both' }).onfinish = () => { li.remove(); fete(); };
    });
    fete();
  }
  async function sonder() {
    clearTimeout(minuterie); const n = ++tour, qui = connecte;
    if (pause.hidden && !cloture && (!document.hidden || commun() && total())) {
      try { const e = await envoyer(tourne || resultat ? {} : mises); if (qui !== connecte) return; T.pret = true; recevoir(e); }
      catch { T.pret = true; if (T.fin < performance.now() - 5000) quitter(); if (!tourne) maj(); }
    } else if (!cloture && T.fin) { quitter(); maj(); }
    if (n === tour) minuterie = setTimeout(sonder, !commun() ? 4000 : !connecte ? 15000 : T.joueurs.length < 2 ? 5000 : Math.min(6000, 1700 + 150 * T.joueurs.length));   // plus il y a de monde, moins on demande
  }
  function recevoir(e) {
    const d = e.dernier, clos = cloture;
    if (e.manche !== T.manche) { T.manche = e.manche; envoye = null; }
    T.fin = performance.now() + e.fin; T.joueurs = e.joueurs || []; if (connecte) noter(T.joueurs); T.vue ??= d ? d.manche : 0;
    if (tourne && !cloture) return;
    if (d && d.manche !== T.vue) { T.vue = d.manche; cloture = tourne = false; resultatCommun(e, clos); return; }
    if (cloture) return;
    if (connecte && (e.solde !== S.solde || e.lancers !== S.lancers)) { appliquer(e); if (total() > S.solde) { mises = {}; pas = []; dessinerMises(); } }
    S.hist = e.hist; S.mults = e.mults || []; maj(); dessinerCommune();
  }
  async function cloturer() {                                           // dernière seconde : on envoie les mises et on attend le numéro
    cloture = true; finir(); tourne = true; maj(); dire('Rien ne va plus.');
    let e = null;
    try {
      e = await envoyer({ ...mises }); recevoir(e);
      for (let i = 0; cloture && i < 14 && e.fin < 5000; i++) { await dormir(i ? 500 : Math.max(150, T.fin - performance.now() + 200)); e = await envoyer(null); recevoir(e); }
    } catch { e = null; }
    if (!cloture) return;
    cloture = tourne = false; if (!e) quitter(); maj(); dessinerCommune();
    dire(e ? 'Tour passé : la bille repart bientôt.' : 'La table ne répond pas. Vérifie ta connexion internet.', 'non');
  }
  async function resultatCommun(e, clos) {
    const d = e.dernier, eclairs = d.eclairs || {}, vu = { hist: S.hist, mults: S.mults, record: S.record, lancers: S.lancers };
    let jouees = d.mises || {}, gagne = d.gagne || 0;
    if (connecte) appliquer(e);
    else if (clos) { jouees = { ...mises }; if (somme(jouees)) gagne = encaisser(jouees, d.tire, eclairs); }
    S.hist = e.hist; S.mults = e.mults || []; sauver();
    if (!connecte && !clos && total()) { maj(); dessinerCommune(); return; }   // de retour sur l'onglet : la mise posée attend le prochain tour
    const t = somme(jouees), visible = aLecran(), L = vainqueurs(e.joueurs, !connecte && gagne > t ? gagne : 0);
    nettoyer(); pas = [];
    if (d.age > 6000 || !t && !visible) {                               // on revient trop tard, ou on lit le bas de la page : pas d'animation
      if (t) { mises = {}; dernieres = jouees; } if (total() > S.solde) mises = {}; dessinerMises(); maj(); dessinerCommune();
      if (t) dire(`Pendant ton absence, le ${d.tire} est sorti : ${gagne ? 'tu touches ' + fmt(gagne) : 'perdu, ' + fmt(t)}.`); feter(L); return;
    }
    mises = jouees; dessinerMises(); await jouer(jouees, d.tire, gagne, vu, eclairs); feter(L); dessinerCommune();
  }
  const aLecran = () => { const r = jeu.getBoundingClientRect(); return !document.hidden && r.bottom > 80 && r.top < innerHeight - 80; };
  const minuteurs = $$('[data-minuteur]'); let ticDe = null;
  function dessinerCommune() {
    bande.hidden = !commun(); if (tourne) return;
    const s = JSON.stringify([commun(), connecte, T.joueurs]); if (s === dessin) return; dessin = s;
    $$('.autre').forEach(a => a.remove()); if (!commun()) return;
    const deja = {};
    for (const j of T.joueurs) if (!j.moi) for (const id of Object.keys(j.mises).slice(0, 25)) {   // leurs jetons, avec leur portrait et le montant au-dessus
      const k = deja[id] = (deja[id] ?? -1) + 1; if (k > 2) continue;
      const a = document.createElement('em'); a.className = 'autre'; a.dataset.id = id; a.dataset.k = k; a.innerHTML = jetons(j.mises[id]); a.style.setProperty('--h', a.children.length - 1);
      const e = document.createElement('i'), m = document.createElement('b'); m.textContent = court(j.mises[id]); e.append(portrait(j.avatar, j.pseudo), m); a.append(e);
      if (DEHORS[id] || id === 'n0') cases[id].append(a); else { const [x, y] = ancre(id); a.style.setProperty('--x', x / 12); a.style.setProperty('--y', y / 3); couche.append(a); }
    }
    ecarter();
  }
  setInterval(() => {
    const c = commun(), r = T.fin - performance.now(), s = Math.min(30, Math.max(0, Math.ceil(r / 1000)));
    const mot = c ? (tourne ? 'La bille roule' : `Bille dans ${s} s`) : connecte || !T.pret ? 'Connexion…' : 'Lancer la bille'; if (bLancer.textContent !== mot) bLancer.textContent = mot;
    if (!c) { minuteurs.forEach(m => { m.hidden = true; }); bLancer.classList.remove('presse'); return; }
    const fin = !tourne && s <= 3 && s > 0; bLancer.classList.toggle('presse', fin);
    minuteurs.forEach(m => {
      m.hidden = tourne || s <= 0; m.classList.toggle('presse', s <= 5); m.querySelector('circle + circle').style.strokeDashoffset = 1 - Math.min(1, Math.max(0, r / 30000));
      const n = m.lastElementChild; if (n.textContent === String(s)) return; n.textContent = s;
      if (fin) { n.style.animation = 'none'; n.offsetWidth; n.style.animation = ''; }
    }); jeu.classList.toggle('fin', fin);
    if (!tourne && r > 0 && r < 3300 && ticDe !== T.manche && aLecran()) { ticDe = T.manche; for (const k of [3, 2, 1]) if (r > k * 1000 - 100) sons.jouer('tic', .8, 1, 0, Math.max(0, r / 1000 - k)); }   // programmés d'avance : réguliers à l'oreille
    if (r < 1000 && !tourne && !cloture) cloturer();
  }, 200);
  addEventListener('visibilitychange', () => { if (!document.hidden) sonder(); });

  // ---------- à sec : 30 000 $ de nouveau à minuit ----------
  function verifier() {
    if (tourne) return;
    if (!total() && donner()) { nettoyer(); maj(); dire(cadeau, 'oui'); }
    if (S.solde > 0) { S.retour = 0; pause.hidden = true; return; }
    if (!S.retour || !connecte && S.retour > minuit()) { S.retour = minuit(); sauver(); }
    const reste = S.retour - Date.now();
    if (reste <= 0 && connecte) { if (Date.now() - relu > 5000) { relu = Date.now(); charger(true); } return; }
    if (jeu.classList.contains('tourne')) return;
    const s = Math.max(0, Math.ceil(reste / 1000)), d = n => String(n).padStart(2, '0');
    $('[data-retour]').textContent = `${d(Math.floor(s / 3600))}:${d(Math.floor(s / 60) % 60)}:${d(s % 60)}`;
    $('[data-heure]').textContent = new Date(S.retour).toLocaleString('fr-FR', { weekday: 'long', hour: '2-digit', minute: '2-digit' });
    pause.hidden = false;
  }
  addEventListener('storage', e => { if (e.key === CLE && !tourne && !connecte) { lire(); mises = {}; pas = []; dessinerMises(); maj(); verifier(); } });

  // ---------- le compte Discord et le classement ----------
  const COMPTE = window.COMPTE, barre = document.querySelector('[data-compte]'), tableau = document.querySelector('[data-classement]');
  const q = s => barre.querySelector(s);
  let relu = 0, message = '';
  function appliquer(e) { moi = { pseudo: e.pseudo, avatar: e.avatar }; S = { solde: e.solde, retour: e.reste ? Date.now() + e.reste * 1000 : 0, hist: S.hist, mults: S.mults, lancers: e.lancers, record: e.record }; }
  const portrait = (url, nom) => {
    const s = document.createElement('span'); s.className = 'rl-tete'; s.textContent = [...nom][0].toUpperCase();
    if (url) { const i = new Image(32, 32); i.alt = ''; i.loading = 'lazy'; i.referrerPolicy = 'no-referrer'; i.onerror = () => i.remove(); i.src = url + (url.includes('?') ? '' : '?size=64'); s.append(i); }
    return s;
  };
  function majCompte() {
    if (barre.dataset.etat === (connecte ? 'oui' : 'non') && (!connecte || q('[data-pseudo]').textContent === moi.pseudo)) return;
    barre.dataset.etat = connecte ? 'oui' : 'non'; q('[data-dehors]').hidden = connecte; q('[data-dedans]').hidden = !connecte;
    if (connecte) { q('[data-pseudo]').textContent = moi.pseudo; q('[data-tete]').replaceChildren(portrait(moi.avatar, moi.pseudo)); }
    document.querySelector('[data-supprimer]').hidden = !connecte;
  }
  function changer(oui) {                                               // on passe du jeu sans compte au compte, ou l'inverse
    connecte = oui; if (!oui) { moi = null; S = neuf(); lire(); }
    mises = {}; pas = []; dernieres = null; nettoyer(); dessinerMises(); if (S.solde && jeton > S.solde) jeton = 1000; oublierTable(); maj(); verifier(); sonder();
  }
  async function charger(saluer) {
    if (!COMPTE.actif) { if (connecte) changer(false); else sonder(); return; }
    tourne = true; maj(); muet('On retrouve ton compte…');
    try { const e = await COMPTE.rpc('roulette_moi'); tourne = false; appliquer(e); changer(true); if (e.cadeau) dire(`${fmt(PAR_JOUR)} offerts pour aujourd'hui.`, 'oui'); else if (saluer) S.solde ? muet(`Content de te revoir, ${moi.pseudo}.`) : dire('Plus un jeton.'); }
    catch (e) { tourne = false; if (connecte && COMPTE.actif) { maj(); return dire('Ton compte ne répond pas. Vérifie ta connexion internet.', 'non'); } changer(false); dire(COMPTE.actif ? 'Ton compte ne répond pas : tu joues sans compte pour l\'instant. Recharge la page pour réessayer.' : 'Connecte-toi de nouveau pour retrouver ton compte.', 'non'); }
  }
  // on revient sur l'onglet : le staff a pu donner de l'argent, ou on a joué sur un autre appareil
  addEventListener('focus', async () => {
    if (!connecte || tourne || total() || Date.now() - relu < 5000) return; relu = Date.now();
    try { const e = await COMPTE.rpc('roulette_moi'); if (tourne || total() || !connecte || e.solde === S.solde && e.lancers === S.lancers) return; nettoyer(); appliquer(e); maj(); verifier(); classement(); if (e.cadeau) dire(`${fmt(PAR_JOUR)} offerts pour aujourd'hui.`, 'oui'); } catch { /* au prochain retour */ }
  });
  async function classement() {
    let d; try { d = await COMPTE.rpc('roulette_classement', {}, true); } catch { if (!tableau.querySelector('li')) tableau.querySelector('[data-vide]').textContent = 'Le classement ne répond pas pour l\'instant.'; return; }
    const ol = tableau.querySelector('ol'), mien = d.liste.find(j => j.moi);
    tableau.querySelector('[data-vide]').hidden = d.liste.length > 0; ol.hidden = !d.liste.length;
    tableau.querySelector('[data-vide]').textContent = 'Personne pour l\'instant : la première place est libre.';
    const n = d.participants, manque = d.minimum - n, fin = new Date(+d.mois.slice(0, 4), +d.mois.slice(5), 0).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long' });
    tableau.querySelector('[data-fin]').textContent = `Fin le ${fin} à minuit, puis tout le monde repart à 100 000 $.`;
    tableau.querySelector('[data-prix]').textContent = manque > 0 ? `${n} participant${n > 1 ? 's' : ''} sur ${d.minimum}. Il en manque ${manque} pour que le prix soit en jeu.` : `${n} participants : le prix est en jeu.`;
    const jauge = tableau.querySelector('[data-jauge]'); jauge.max = d.minimum; jauge.value = Math.min(n, d.minimum);
    const p = d.precedent, pr = tableau.querySelector('[data-precedent]'); pr.hidden = !p;
    if (p) pr.textContent = `Premier en ${new Date(+p.mois.slice(0, 4), +p.mois.slice(5) - 1, 1).toLocaleDateString('fr-FR', { month: 'long', year: 'numeric' })} : ${p.pseudo}, avec ${fmt(p.solde)}.`;
    ol.replaceChildren(...d.liste.map(j => {
      const li = document.createElement('li'); if (j.moi) li.className = 'moi'; if (j.rang > 10) li.classList.add('loin');
      const mot = (c, t) => { const s = document.createElement('span'); s.className = c; s.textContent = t; return s; };
      li.append(mot('rl-rang', j.rang), portrait(j.avatar, j.pseudo), mot('rl-pseudo', j.pseudo + (j.hors ? ' (hors concours)' : '')), mot('rl-gain', fmt(j.record)), mot('rl-solde', fmt(j.solde))); return li;
    }));
    q('[data-rang]').textContent = mien ? `${mien.rang}${mien.rang === 1 ? 'er' : 'e'} sur ${d.joueurs}` : 'Mise une fois pour entrer au classement.';
  }
  q('[data-connecter]').addEventListener('click', async e => { const b = e.currentTarget; b.disabled = true; try { await COMPTE.connecter(); } catch { b.disabled = false; dire('Impossible d\'ouvrir Discord. Réessaie.', 'non'); } });
  addEventListener('pageshow', () => { q('[data-connecter]').disabled = false; });
  q('[data-deconnecter]').addEventListener('click', async () => { if (tourne) return; const f = COMPTE.deconnecter(); changer(false); dire('Tu es déconnecté. Ton compte garde ton argent.'); await f; classement(); });
  const bSup = document.querySelector('[data-supprimer]'); let sur = 0;
  bSup.addEventListener('click', async () => {
    if (tourne) return;
    if (!sur) { bSup.textContent = 'Clique encore pour tout supprimer'; sur = setTimeout(() => { sur = 0; bSup.textContent = 'Supprimer mon compte'; }, 5000); return; }
    clearTimeout(sur); sur = 0; bSup.disabled = true;
    try { await COMPTE.rpc('roulette_supprimer'); COMPTE.oublier(); changer(false); dire('Ton compte et ton classement sont supprimés.'); classement(); }
    catch { dire('La suppression n\'est pas passée. Réessaie.', 'non'); }
    bSup.disabled = false; bSup.textContent = 'Supprimer mon compte';
  });

  lire(); affiche = S.solde; $('[data-solde]').textContent = fmt(S.solde);
  if (S.solde && jeton > S.solde) jeton = 1000;
  if (!S.lancers) dire(ACCUEIL); maj(); verifier(); setInterval(verifier, 1000);
  (async () => { message = await COMPTE.retour(); await charger(true); if (message) dire(message, 'non'); classement(); })();
  (document.fonts ? document.fonts.load('700 30px "Mona Sans"').catch(() => {}) : Promise.resolve()).then(() => { roue.preparer(); jeu.classList.add('pret'); });
})();
