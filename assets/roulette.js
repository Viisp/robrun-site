/* La roulette de Looty Bay : argent fictif, tout se passe dans le navigateur.
   1. les règles (sans page, testées avec outils/test_roulette.mjs)  2. la roue (canvas)  3. la table. */
(() => {
  'use strict';

  // ---------- 1. les règles ----------
  const ORDRE = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26];
  const ROUGES = new Set([1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36]);
  const DEPART = 100000, MAX_CASE = 200000, ATTENTE = 24 * 3600 * 1000;
  const JETONS = [1000, 5000, 25000, 50000, 100000];
  const tous = Array.from({ length: 36 }, (_, i) => i + 1);
  const DEHORS = {
    rouge: ['Rouge', tous.filter(n => ROUGES.has(n))], noir: ['Noir', tous.filter(n => !ROUGES.has(n))],
    pair: ['Pair', tous.filter(n => n % 2 === 0)], impair: ['Impair', tous.filter(n => n % 2 === 1)],
    manque: ['1 à 18', tous.filter(n => n <= 18)], passe: ['19 à 36', tous.filter(n => n > 18)],
    d1: ['1re douzaine', tous.filter(n => n <= 12)], d2: ['2e douzaine', tous.filter(n => n > 12 && n <= 24)], d3: ['3e douzaine', tous.filter(n => n > 24)],
    c1: ['1re colonne', tous.filter(n => n % 3 === 1)], c2: ['2e colonne', tous.filter(n => n % 3 === 2)], c3: ['3e colonne', tous.filter(n => n % 3 === 0)],
  };
  const couleur = n => n === 0 ? 'vert' : ROUGES.has(n) ? 'rouge' : 'noir';
  const idDe = nums => 'n' + [...nums].sort((a, b) => a - b).join('-');
  const numeros = id => DEHORS[id] ? DEHORS[id][1] : id.slice(1).split('-').map(Number);
  const rapport = id => 36 / numeros(id).length;                       // ce qui revient pour 1 misé, mise comprise
  const rendu = (id, mise, tire) => numeros(id).includes(tire) ? mise * rapport(id) : 0;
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
  const R = { tirerChanceux, CHANCE, ORDRE, ROUGES, DEHORS, JETONS, DEPART, MAX_CASE, ATTENTE, couleur, numeros, rapport, rendu, nom, viser, ancre, tirer };
  if (typeof document === 'undefined') { globalThis.ROULETTE = R; return; }

  // ---------- 2. la roue ----------
  const TAU = Math.PI * 2, PAS = TAU / 37;
  const CHUTE = 3.2, POSE = 5.85, FIN = 8;                              // secondes : la bille quitte le bord, est posée, la roue s'arrête
  const CHOCS = [.075, .18, .279, .354, .494, .584, .733, .858, .933, 1.177, 1.262, 1.352, 1.452, 1.541, 1.626, 1.731, 1.851, 1.931, 2.06, 2.35, 2.584];  // depuis CHUTE, relevés dans l'enregistrement
  const PLAT = 0.8;                                                     // la roue est vue de biais, comme à la table du jeu
  class Roue {
    constructor(toile) {
      this.t = toile; this.c = toile.getContext('2d'); this.S = toile.width; this.R = this.S / 2; this.cy = this.R * PLAT + 4;
      this.angle = 0.35; this.bille = null;
    }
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
      c.save(); c.rotate(this.angle); c.drawImage(this.plateau, -r, -r); c.restore();
      c.drawImage(this.lumiere, -r, -r); c.restore();
      const derriere = this.bille && Math.sin(this.bille.a) < 0;
      if (derriere) this.poserBille(traine);
      this.croisillon();
      if (this.bille && !derriere) this.poserBille(traine);
    }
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
  const sons = {
    ctx: null, brut: {}, pret: {}, actif: true, bille: null,
    charger(base) { for (const n of ['bille', 'jeton1', 'jeton2', 'jeton3', 'gain']) fetch(`${base}${n}.mp3`).then(r => r.ok ? r.arrayBuffer() : null).then(b => { this.brut[n] = b; this.decoder(); }).catch(() => {}); },
    reveiller() {                                                       // le navigateur n'autorise le son qu'après un geste
      const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
      if (!this.ctx) { this.ctx = new C({ latencyHint: 'interactive' }); this.decoder(); }
      if (this.ctx.state === 'suspended') this.ctx.resume();
    },
    decoder() { if (this.ctx) for (const [n, b] of Object.entries(this.brut)) if (b) { this.brut[n] = null; this.ctx.decodeAudioData(b, a => { this.pret[n] = a; }, () => {}); } },
    jouer(n, volume = 1, vitesse = 1, depuis = 0) {
      if (!this.actif || !this.ctx || !this.pret[n]) return null;
      const s = this.ctx.createBufferSource(), g = this.ctx.createGain();
      s.buffer = this.pret[n]; s.playbackRate.value = vitesse; g.gain.value = volume; s.connect(g).connect(this.ctx.destination); s.start(0, depuis);
      return { s, g };
    },
    jeton(volume = .5) { this.jouer('jeton' + (1 + Math.floor(Math.random() * 3)), volume, .94 + Math.random() * .12); },
    taire(duree = .06) { const b = this.bille; this.bille = null; if (b) { b.g.gain.setTargetAtTime(0, this.ctx.currentTime, duree / 3); b.s.stop(this.ctx.currentTime + duree * 2); } },
    lancer() { this.taire(); this.bille = this.jouer('bille', .9); return this.bille ? (this.ctx.outputLatency || this.ctx.baseLatency || 0) : 0; },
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

  let S = { solde: DEPART, retour: 0, hist: [], lancers: 0, record: 0 };
  function lire() {
    try { const d = JSON.parse(localStorage.getItem(CLE)); if (d && Number.isFinite(d.solde) && d.solde >= 0) S = { ...S, ...d, hist: Array.isArray(d.hist) ? d.hist : [] }; } catch { /* navigation privée */ }
  }
  const sauver = () => { try { localStorage.setItem(CLE, JSON.stringify(S)); } catch { /* idem */ } };
  let mises = {}, pas = [], dernieres = null, jeton = 5000, tourne = false, resultat = false, affiche = 0;
  const total = () => Object.values(mises).reduce((a, b) => a + b, 0);
  const somme = o => Object.values(o).reduce((a, b) => a + b, 0);

  function pile(id, m, classe = '') {
    const p = document.createElement('span'); p.className = 'pile ' + classe; p.dataset.id = id;
    const L = []; let r = m;
    for (const v of [...JETONS].reverse()) while (r >= v && L.length < 5) { L.push(v); r -= v; }
    p.innerHTML = L.map((v, i) => `<img src="${jeu.dataset.img}roulette_chip_${v / 1000}.webp" width="122" height="98" alt="" style="--i:${i}">`).join('') + `<b>${court(m)}</b>`;
    if (DEHORS[id] || id === 'n0') { p.classList.add('pile--case'); cases[id].append(p); }
    else { const [x, y] = ancre(id); p.style.setProperty('--x', x / 12); p.style.setProperty('--y', y / 3); couche.append(p); }
    return p;
  }
  function dessinerMises(neuve) {
    $$('.pile').forEach(p => p.remove());
    for (const [id, m] of Object.entries(mises)) pile(id, m, id === neuve ? 'pile--neuve' : '');
  }
  function nettoyer() {                                                 // on efface le résultat précédent dès qu'on rejoue
    if (!resultat) return; resultat = false;
    badge.hidden = true; $$('.sorti').forEach(b => b.classList.remove('sorti')); jeu.classList.remove('fini'); dessinerMises();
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
    $('[data-annuler]').disabled = $('[data-effacer]').disabled = tourne || !t;
    const b = $('[data-remiser]'), double = t > 0;
    b.textContent = double ? 'Doubler' : 'Remiser';
    b.disabled = tourne || (double ? t > libre || Object.values(mises).some(m => m * 2 > MAX_CASE) : !dernieres || somme(dernieres) > libre);
    $('[data-lancer]').disabled = tourne || !t;
    $('.rl-hist').innerHTML = S.hist.slice(0, 14).map(n => `<li class="n-${couleur(n)}">${n}</li>`).join('');
    document.querySelector('[data-record]').textContent = S.record ? fmt(S.record) : 'aucun';
    document.querySelector('[data-lancers]').textContent = S.lancers.toLocaleString('fr-FR');
  }
  const dire = (texte, ton = '') => { info.textContent = texte; info.dataset.ton = ton; };
  const ACCUEIL = 'Choisis un jeton, puis clique sur le tapis.';

  function poser(id) {
    if (tourne || !pause.hidden) return;
    nettoyer();
    const libre = S.solde - total(), deja = mises[id] || 0;
    if (jeton > libre) return dire(libre ? `Il te reste ${fmt(libre)} : prends un jeton plus petit.` : 'Tout ton argent est sur la table. Lance la bille !', 'non');
    if (deja + jeton > MAX_CASE) return dire(`${fmt(MAX_CASE)} maximum au même endroit.`, 'non');
    mises[id] = deja + jeton; pas.push({ ...mises, [id]: deja });
    dessinerMises(id); maj(); sons.jeton();
    dire(`${nom(id)} : ${fmt(mises[id])} misés, ${fmt(mises[id] * rapport(id))} si ça sort.`);
  }
  const propre = o => Object.fromEntries(Object.entries(o).filter(([, m]) => m > 0));
  function annuler() { if (tourne || !pas.length) return; mises = propre(pas.pop()); dessinerMises(); maj(); dire(total() ? 'Dernier geste annulé.' : ACCUEIL); }
  function retirer(id) {
    if (tourne || resultat || !mises[id]) return;
    pas.push({ ...mises }); delete mises[id]; dessinerMises(); maj(); sons.jeton(.25); dire(`${nom(id)} : mise retirée.`);
  }

  function idSous(e) {
    const b = e.target.closest('[data-pos]'); if (!b) return null;
    if (!zone.contains(b) || (e.type === 'click' && e.detail === 0)) return b.dataset.pos;
    const u = (b.offsetLeft + e.offsetX) / zone.offsetWidth, v = (b.offsetTop + e.offsetY) / zone.offsetHeight;
    return getComputedStyle(zone).getPropertyValue('--vertical').trim() === '1' ? viser(v * 12, 3 - u * 3) : viser(u * 12, v * 3);
  }
  const table = $('.rl-table');
  let vise = null;
  function montrer(id) {
    if (id === vise) return; vise = id;
    $$('.vise').forEach(b => b.classList.remove('vise'));
    if (!id || tourne) return;
    numeros(id).forEach(n => cases['n' + n].classList.add('vise')); if (DEHORS[id]) cases[id].classList.add('vise');
    if (!resultat) dire(`${nom(id)} : rapporte ${rapport(id)} fois la mise.`);
  }
  // souris : gauche pose, droit retire (maintenu : retire tout ce qu'on survole), droit dans le vide annule le dernier geste
  table.addEventListener('click', e => { const id = idSous(e); if (id) poser(id); if (e.detail) document.activeElement?.blur(); });
  const feutre = $('.rl-feutre');
  feutre.addEventListener('contextmenu', e => { e.preventDefault(); if (e.pointerType === 'touch') { const id = idSous(e); if (id) retirer(id); } });
  feutre.addEventListener('pointerdown', e => { if (e.button !== 2 || e.pointerType !== 'mouse') return; const id = idSous(e); if (id && mises[id]) retirer(id); else if (!resultat) annuler(); });
  table.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; const id = idSous(e); montrer(id); if (e.buttons & 2 && id) retirer(id); });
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
  });
  table.addEventListener('pointerleave', () => { montrer(null); if (!tourne && !resultat && !total()) dire(ACCUEIL); });
  table.addEventListener('focusin', e => { if (e.target.matches(':focus-visible')) montrer(e.target.dataset.pos); });
  table.addEventListener('keydown', e => { if ((e.key === 'Delete' || e.key === 'Backspace') && e.target.dataset.pos) { e.preventDefault(); retirer(e.target.dataset.pos); } });
  $$('[data-jeton]').forEach(b => b.addEventListener('click', e => { jeton = +b.dataset.jeton; nettoyer(); maj(); sons.jeton(.25); if (e.detail) b.blur(); }));
  $('[data-annuler]').addEventListener('click', annuler);
  $('[data-effacer]').addEventListener('click', () => { pas.push({ ...mises }); mises = {}; dessinerMises(); maj(); dire(ACCUEIL); });
  $('[data-remiser]').addEventListener('click', () => {
    nettoyer(); pas.push({ ...mises });
    mises = total() ? Object.fromEntries(Object.entries(mises).map(([k, m]) => [k, m * 2])) : { ...dernieres };
    dessinerMises(); maj(); sons.jouer('gain', .45); dire(`${fmt(total())} sur la table.`);
  });

  const toile = $('canvas'), large = toile.offsetWidth || Math.min(innerWidth - 12, 520);   // aussi net que l'écran, jamais plus
  toile.width = Math.min(1100, Math.round(large * Math.min(2, Math.max(1.5, devicePixelRatio || 1)))); toile.height = Math.round(toile.width * .895);
  const roue = new Roue(toile);
  $('.rl-roue').addEventListener('click', () => { if (tourne && !roue.saute) { roue.saute = true; sons.abreger(); } });

  const CLE_SON = CLE + '-son', bSon = $('[data-son]');
  const majSon = () => { bSon.setAttribute('aria-pressed', sons.actif); bSon.title = sons.actif ? 'Couper le son' : 'Remettre le son'; };
  try { sons.actif = localStorage.getItem(CLE_SON) !== 'non'; } catch { /* idem */ }
  bSon.addEventListener('click', () => { sons.actif = !sons.actif; try { localStorage.setItem(CLE_SON, sons.actif ? 'oui' : 'non'); } catch { /* idem */ } if (sons.actif) sons.jeton(); else sons.taire(); majSon(); });
  majSon(); sons.charger(jeu.dataset.sons);
  jeu.addEventListener('pointerdown', () => sons.reveiller()); addEventListener('keydown', () => sons.reveiller());

  $$('.rl-actions button, [data-son]').forEach(b => b.addEventListener('click', e => { if (e.detail) b.blur(); }));
  $('[data-lancer]').addEventListener('click', async () => {
    const t = total(); if (tourne || !t || t > S.solde) return;
    tourne = true; montrer(null);
    const jouees = { ...mises }, tire = tirerChanceux(jouees), gagne = Object.entries(jouees).reduce((s, [id, m]) => s + rendu(id, m, tire), 0);
    // le résultat est enregistré tout de suite : recharger la page ne rembourse pas
    const avant = S.solde; S.solde = avant - t + gagne; S.lancers++; S.record = Math.max(S.record, gagne - t);
    S.hist = [tire, ...S.hist].slice(0, 14); if (!S.solde) S.retour = Date.now() + ATTENTE;
    sauver();
    const vu = S.hist; S.hist = vu.slice(1); mises = jouees; maj(); S.hist = vu;
    dire('Rien ne va plus.'); jeu.classList.add('tourne'); badge.hidden = true;
    await roue.lancer(tire, sons.lancer());

    const net = gagne - t, c = couleur(tire), detail = c === 'vert' ? '' : ` ${c}, ${tire % 2 ? 'impair' : 'pair'}`;
    badge.className = 'rl-badge n-' + c; badge.textContent = tire; badge.hidden = false;
    cases['n' + tire].classList.add('sorti'); jeu.classList.add('fini');
    $$('.pile').forEach(p => {
      const g = rendu(p.dataset.id, jouees[p.dataset.id], tire);
      p.classList.add(g ? 'pile--gagne' : 'pile--perdue'); if (g) p.querySelector('b').textContent = '+' + court(g - jouees[p.dataset.id]);
    });
    dire(`Le ${tire}${detail}. ` + (net > 0 ? `Tu gagnes ${fmt(net)} !` : net === 0 ? 'Tu récupères ta mise.' : gagne ? `Tu récupères ${fmt(gagne)} sur ${fmt(t)}.` : `Perdu : ${fmt(t)}.`), net > 0 ? 'oui' : net < 0 ? 'non' : '');
    if (gagne) sons.jouer('gain', .75);
    dernieres = jouees; mises = {}; pas = []; resultat = true; tourne = false; maj();
    if (!JETONS.some(v => v === jeton && v <= S.solde)) { jeton = [...JETONS].reverse().find(v => v <= S.solde) || 1000; maj(); }
    setTimeout(() => { jeu.classList.remove('tourne'); verifier(); }, 1500);
  });

  // ---------- à sec : 100 000 $ de nouveau après 24 h ----------
  function verifier() {
    if (tourne) return;
    if (S.solde > 0) { S.retour = 0; pause.hidden = true; return; }
    if (!S.retour) { S.retour = Date.now() + ATTENTE; sauver(); }
    const reste = S.retour - Date.now();
    if (reste <= 0) {
      S.solde = DEPART; S.retour = 0; sauver(); pause.hidden = true; nettoyer(); maj();
      dire(`Te revoilà avec ${fmt(DEPART)}. Bonne chance !`, 'oui'); return;
    }
    if (jeu.classList.contains('tourne')) return;
    const s = Math.ceil(reste / 1000), d = n => String(n).padStart(2, '0');
    $('[data-retour]').textContent = `${d(Math.floor(s / 3600))}:${d(Math.floor(s / 60) % 60)}:${d(s % 60)}`;
    $('[data-heure]').textContent = new Date(S.retour).toLocaleString('fr-FR', { weekday: 'long', hour: '2-digit', minute: '2-digit' });
    pause.hidden = false;
  }
  addEventListener('storage', e => { if (e.key === CLE && !tourne) { lire(); mises = {}; pas = []; dessinerMises(); maj(); verifier(); } });

  lire(); affiche = S.solde; $('[data-solde]').textContent = fmt(S.solde);
  if (S.solde && jeton > S.solde) jeton = 1000;
  dire(ACCUEIL); maj(); verifier(); setInterval(verifier, 1000);
  (document.fonts ? document.fonts.load('700 30px "Mona Sans"').catch(() => {}) : Promise.resolve()).then(() => { roue.preparer(); jeu.classList.add('pret'); });
})();
