/* Page /viseurs/ : lire, dessiner et fabriquer les codes de viseur du jeu, et partager les siens (compte Discord).
   Un code = « TPC1- » + 21 octets en base64. Le dernier octet contrôle les 20 autres. Places relevées sur des codes faits en jeu. */
const VISEUR = (() => {
  'use strict';
  const COULEURS = [['Blanc', '#eeebe5'], ['Vert-jaune', '#c6fb33'], ['Jaune', '#ffcb3d'], ['Rouge clair', '#ff4848'], ['Orange', '#ff9635'], ['Turquoise', '#75ffda'], ['Violet', '#e376ff'], ['Bleu', '#00a7ea'], ['Vert', '#69f836'], ['Rouge', '#e83330']];
  const FORMES = ['Cercle', 'Deux traits', 'Croix', 'Cadre', 'Triangle', 'T'];
  const DEPART = [6, 100, 60, 20, 5, 20, 2, 0, 10, 100, 100, 7, 5, 0, 1, 1, 3, 100, 0, 3];
  const controle = o => { let v = 1; for (let i = 0; i < 20; i++) v = (v * 31 + o[i]) & 255; return v; };
  function octets(code) {
    if (!/^TPC1-[A-Za-z0-9+/]{28}$/.test(code)) return null;
    const o = Array.from(atob(code.slice(5)), c => c.charCodeAt(0));
    return controle(o) === o[20] ? o.slice(0, 20) : null;
  }
  const coder = o => 'TPC1-' + btoa(String.fromCharCode(...o.slice(0, 20), controle(o)));

  // premier octet : 2 = point, 4 = contour, 8 = change de couleur sur une cible, 16 = dynamique
  const CASES = { point: 2, contour: 4, cible: 8, dyn: 16 };
  const PLACES = { trait: [7], point: [12], ennemi: [16] };
  function reglages(o) {
    return { forme: o[6], long: o[2] / 10, ep: o[3] / 10, ecart: o[4], taille: o[5] / 10, cEp: o[8] / 10,
      cOp: o[9] / 100, opT: o[1] / 100, opP: o[10] / 100, cTrait: o[7], cPoint: o[12], ennemi: o[16], point: !!(o[0] & 2), contour: !!(o[0] & 4), cible: !!(o[0] & 8), dyn: !!(o[0] & 16) };
  }

  // les traits : [angle, en travers], angle 0 = à droite, dans le sens des aiguilles
  const BRAS = { 1: [0, 180], 2: [0, 90, 180, 270], 3: [0, 90, 180, 270], 4: [90, 210, 330], 5: [0, 90, 180] };
  const n = x => +x.toFixed(2);
  function dessin(r) {
    const cT = COULEURS[r.cTrait]?.[1] || COULEURS[0][1], cP = COULEURS[r.cPoint]?.[1] || COULEURS[0][1], c = r.contour ? r.cEp * .57 : 0;   // mesuré sur les captures : le contour est plus fin que les traits
    let traits = '', fonds = '';
    if (r.forme === 0) {
      fonds = c ? `<circle r="${n(r.ecart)}" fill="none" stroke="#000" stroke-width="${n(r.ep + 2 * c)}"/>` : '';
      traits = `<circle r="${n(r.ecart)}" fill="none" stroke="${cT}" stroke-width="${n(r.ep)}"/>`;
    } else if (r.long > 0 && r.ep > 0) for (const a of BRAS[r.forme] || []) {
      const [w, h] = r.forme === 3 ? [r.ep, r.long] : [r.long, r.ep], x = r.ecart;
      if (c) fonds += `<rect x="${n(x - c)}" y="${n(-h / 2 - c)}" width="${n(w + 2 * c)}" height="${n(h + 2 * c)}" transform="rotate(${a})"/>`;
      traits += `<rect x="${n(x)}" y="${n(-h / 2)}" width="${n(w)}" height="${n(h)}" fill="${cT}" transform="rotate(${a})"/>`;
    }
    const pt = r.point && r.taille > 0 ? (c ? `<circle r="${n(r.taille / 2 + c)}" fill="#000" fill-opacity="${r.cOp}"/>` : '') + `<circle r="${n(r.taille / 2)}" fill="${cP}"/>` : '';
    return `<g opacity="${r.opT}"><g fill-opacity="${r.cOp}" stroke-opacity="${r.cOp}">${fonds}</g>${traits}</g><g opacity="${r.opP}">${pt}</g>`;
  }
  const portee = r => Math.max(8, r.point ? r.taille / 2 + 2 : 0, (r.forme === 0 ? r.ecart + r.ep / 2 : r.long ? r.ecart + (r.forme === 3 ? Math.hypot(r.ep, r.long / 2) : r.long) : 0) + r.cEp);
  const svg = (r, demi) => `<svg viewBox="${-demi * 2} ${-demi} ${demi * 4} ${demi * 2}" aria-hidden="true">${dessin(r)}</svg>`;
  return { COULEURS, FORMES, DEPART, CASES, PLACES, octets, coder, reglages, dessin, portee, svg };
})();
if (typeof module !== 'undefined') module.exports = VISEUR;

if (typeof document !== 'undefined') (() => {
  'use strict';
  const V = VISEUR, $ = (s, p = document) => p.querySelector(s), page = $('#viseurs'); if (!page) return;
  const el = (nom, classe, texte) => { const e = document.createElement(nom); if (classe) e.className = classe; if (texte) e.textContent = texte; return e; };
  const pose = (zone, r, demi) => { zone.innerHTML = V.svg(r, demi); };   // que des nombres et des couleurs à nous
  const copier = async (code, b) => {
    const avant = b.dataset.t ||= b.textContent;
    try { await navigator.clipboard.writeText(code); b.textContent = 'Copié'; } catch { b.textContent = 'Copie refusée'; }
    clearTimeout(b._t); b._t = setTimeout(() => { b.textContent = avant; }, 1800);
  };

  // ---------- le générateur ----------
  const gen = $('#vi-gen'), apercu = $('#vi-apercu'), champ = $('#vi-code'), info = $('#vi-info');
  let o = V.DEPART.slice();
  const REGLES = { long: [2, 10], ep: [3, 10], ecart: [4, 1], taille: [5, 10], cEp: [8, 10] };
  const dire = (z, t, non) => { z.textContent = t; z.classList.toggle('is-non', !!non); };
  function maj(garderChamp) {
    const r = V.reglages(o);
    pose(apercu, r, Math.max(22, V.portee(r) * 1.25));
    if (!garderChamp) champ.value = V.coder(o);
    gen.querySelectorAll('[data-forme]').forEach(b => b.setAttribute('aria-pressed', +b.dataset.forme === r.forme));
    for (const [k, [i, m]] of Object.entries(REGLES)) { const e = $(`[data-r="${k}"]`, gen); e.value = o[i] / m; $('output', e.parentElement).textContent = (o[i] / m).toLocaleString('fr-FR', { minimumFractionDigits: m > 1 ? 1 : 0 }); }
    gen.querySelectorAll('[data-couleur]').forEach(b => b.setAttribute('aria-checked', +b.value === o[V.PLACES[b.dataset.couleur][0]]));
    gen.querySelectorAll('[data-c]').forEach(e => { e.checked = r[e.dataset.c]; });
    const vide = (k, non) => { const l = $(`[data-r="${k}"]`, gen); l.disabled = non; l.parentElement.classList.toggle('is-off', non); };
    vide('long', r.forme === 0); vide('taille', !r.point); vide('cEp', !r.contour);
    $('#vi-cp', gen).hidden = !r.point; $('#vi-cc', gen).hidden = !r.cible;
  }
  gen.querySelectorAll('[data-forme]').forEach(b => b.addEventListener('click', () => { o[6] = +b.dataset.forme; maj(); }));
  for (const [k, [i, m]] of Object.entries(REGLES)) $(`[data-r="${k}"]`, gen).addEventListener('input', e => { o[i] = Math.round(e.target.value * m); maj(); });
  gen.querySelectorAll('[data-couleur]').forEach(b => b.addEventListener('click', () => { V.PLACES[b.dataset.couleur].forEach(i => { o[i] = +b.value; }); maj(); }));
  gen.querySelectorAll('[role=radiogroup]').forEach(g => g.addEventListener('keydown', e => {
    const s = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (!s) return;
    const l = [...g.children], b = l[(l.indexOf(document.activeElement) + s + l.length) % l.length]; e.preventDefault(); b.focus(); b.click();
  }));
  gen.querySelectorAll('[data-c]').forEach(c => c.addEventListener('change', () => { const b = V.CASES[c.dataset.c]; o[0] = c.checked ? o[0] | b : o[0] & ~b; maj(); }));
  champ.addEventListener('input', () => {
    const n = V.octets(champ.value.trim());
    if (n) { o = n; dire(info, ''); maj(true); } else dire(info, champ.value.trim() ? 'Ce code n\'est pas complet ou contient une erreur.' : '', true);
  });
  $('#vi-copier').addEventListener('click', e => { const n = V.octets(champ.value.trim()); if (!n) { champ.value = V.coder(o); dire(info, ''); } copier(champ.value.trim(), e.currentTarget); });
  page.querySelectorAll('[data-fond]').forEach(b => b.addEventListener('click', () => { apercu.parentElement.dataset.clair = b.dataset.fond; page.querySelectorAll('[data-fond]').forEach(x => x.setAttribute('aria-pressed', x === b)); }));
  const charger = code => { const n = V.octets(code); if (!n) return; o = n; dire(info, ''); maj(); gen.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' }); $('#vi-copier').focus({ preventScroll: true }); };

  // ---------- la galerie ----------
  const grille = $('#vi-grille'), vide = $('#vi-vide'); let filtre = 'tous';
  function brancher(c) {
    const r = V.reglages(V.octets(c.dataset.code)); pose($('.vi-carte__vue', c), r, Math.max(14, V.portee(r) * 1.35));
    c.dataset.genre = r.forme !== 0 && !r.long ? 'point' : String(r.forme);
    $('[data-copie]', c).addEventListener('click', e => copier(c.dataset.code, e.currentTarget));
    $('[data-modif]', c).addEventListener('click', () => charger(c.dataset.code));
  }
  function filtrer() {
    let nb = 0;
    grille.querySelectorAll('.vi-carte').forEach(c => { const ok = filtre === 'tous' || (filtre === 'joueurs' ? c.dataset.id : c.dataset.genre === filtre); c.hidden = !ok; nb += !!ok; });
    vide.hidden = nb > 0;
    vide.textContent = filtre === 'joueurs' ? 'Aucun joueur n\'a encore partagé son viseur. Règle le tien plus haut et sois le premier.' : 'Aucun viseur de cette forme pour l\'instant.';
  }
  const chips = page.querySelectorAll('[data-filtre]');
  const choisir = f => { filtre = f; chips.forEach(x => x.setAttribute('aria-pressed', x.dataset.filtre === f)); filtrer(); };
  chips.forEach(b => b.addEventListener('click', () => choisir(b.dataset.filtre)));
  grille.querySelectorAll('.vi-carte').forEach(brancher);

  const connus = new Set([...grille.querySelectorAll('.vi-carte')].map(c => c.dataset.code));
  function carte(v) {
    const c = el('li', 'vi-carte'); c.dataset.code = v.code; c.dataset.id = v.id;
    c.append(el('div', 'vi-carte__vue'));
    const t = el('div', 'vi-carte__t'); t.append(el('b', '', v.nom || 'Viseur de ' + v.pseudo)); if (v.nom) t.append(el('span', '', 'par ' + v.pseudo)); c.append(t);
    const a = el('div', 'vi-carte__a'), copie = el('button', 'btn btn--secondary btn--sm', 'Copier'), modif = el('button', 'vi-lien', 'Modifier');
    copie.type = modif.type = 'button'; copie.setAttribute('aria-label', 'Copier le code de ' + (v.nom || 'ce viseur')); copie.dataset.copie = modif.dataset.modif = ''; a.append(copie, modif);
    if (v.moi) {
      const x = el('button', 'vi-lien', 'Supprimer'); x.type = 'button'; let sur = 0;
      x.addEventListener('click', async () => {
        if (!sur) { sur = 1; x.textContent = 'Vraiment ?'; setTimeout(() => { sur = 0; x.textContent = 'Supprimer'; }, 4000); return; }
        try { await COMPTE.rpc('viseur_supprimer', { p_id: v.id }); c.remove(); filtrer(); } catch { x.textContent = 'Réessaie'; }
      });
      a.append(x);
    }
    c.append(a); return c;
  }
  async function joueurs() {
    let l; try { l = await COMPTE.rpc('viseurs_publies', {}, true); } catch { return; }   // la galerie reste complète sans eux
    grille.querySelectorAll('[data-id]').forEach(c => c.remove());
    const f = document.createDocumentFragment();
    l.filter(v => V.octets(v.code) && !connus.has(v.code)).forEach(v => { const c = carte(v); brancher(c); f.append(c); });
    grille.prepend(f); filtrer();
  }

  // ---------- partager ----------
  const B = 'robrun-viseur', form = $('#vi-partage'), nom = $('#vi-nom'), envoi = $('#vi-envoi'), etat = $('#vi-etat');
  const bouton = () => { envoi.textContent = COMPTE.actif ? 'Partager ce viseur' : 'Se connecter avec Discord'; envoi.classList.toggle('rl-discord', !COMPTE.actif); };
  const REFUS = { nom: 'Le nom doit faire 2 à 24 caractères, avec seulement des lettres et des chiffres.', code: 'Le code n\'est pas bon.', deja: 'Ce viseur est déjà dans la galerie.', limite: 'Cinq viseurs par jour au plus. Reviens demain.' };
  form.addEventListener('submit', async e => {
    e.preventDefault(); if (envoi.disabled) return;
    const code = V.coder(o), t = nom.value.trim().replace(/\s+/g, ' ');
    if (!COMPTE.actif) { try { sessionStorage.setItem(B, JSON.stringify({ code, nom: t })); } catch { /* navigation privée */ } envoi.disabled = true; try { await COMPTE.connecter(); } catch { envoi.disabled = false; dire(etat, 'La connexion ne répond pas. Réessaie.', true); } return; }
    if (!/^[A-Za-z0-9À-ÖØ-öø-ÿ' -]{2,24}$/.test(t)) { nom.focus(); return dire(etat, REFUS.nom, true); }
    if (connus.has(code)) return dire(etat, REFUS.deja, true);
    envoi.disabled = true;
    try {
      const r = await COMPTE.rpc('viseur_envoyer', { p_nom: t, p_code: code });
      if (r.erreur) return dire(etat, REFUS[r.erreur] || 'L\'envoi a échoué. Réessaie.', true);
      nom.value = ''; dire(etat, 'C\'est en ligne. Ton viseur est dans la galerie.'); choisir('joueurs'); await joueurs();
    } catch (err) { bouton(); dire(etat, err.statut === 401 ? 'Ta connexion a expiré. Reconnecte-toi.' : 'L\'envoi a échoué. Réessaie.', true); }
    finally { envoi.disabled = false; }
  });

  maj(); filtrer(); bouton();
  (async () => {
    if (/[?&](code|error)=/.test(location.search)) {
      const m = await COMPTE.retour(); bouton();
      try { const b = JSON.parse(sessionStorage.getItem(B)); sessionStorage.removeItem(B); if (b) { const n = V.octets(b.code); if (n) { o = n; maj(); } nom.value = b.nom || ''; } } catch { /* rien à remettre */ }
      dire(etat, m || 'Tu es connecté. Donne un nom à ton viseur, puis partage-le.', !!m); form.scrollIntoView({ block: 'center' }); if (!m) nom.focus({ preventScroll: true });
    }
    joueurs();
  })();
})();
