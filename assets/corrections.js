/* Corrections des joueurs : un bouton en bas des pages d'infos, un formulaire (compte Discord), et en haut de la page
   les corrections acceptées. Rien ne s'affiche sans la validation d'un administrateur sur le Discord. */
(() => {
  'use strict';
  const moi = document.currentScript, base = moi.src.replace(/assets\/corrections\.js.*$/, '');
  const h1 = document.querySelector('main h1'), main = document.querySelector('main');
  if (!main || !h1) return;
  const DISCORD = 'https://discord.gg/Tfgf46ymF5', B = 'robrun-correction', C = 'robrun-corrections';
  const page = location.href.split(/[?#]/)[0].slice(base.length).replace(/index\.html$/, '');
  const titre = h1.textContent.replace(/\s+/g, ' ').trim().slice(0, 120);
  const lire = k => { try { return JSON.parse(sessionStorage.getItem(k)); } catch { return null; } };
  const ecrire = (k, v) => { try { if (v === null) sessionStorage.removeItem(k); else sessionStorage.setItem(k, JSON.stringify(v)); } catch { /* navigation privée */ } };
  const el = (nom, classe, texte) => { const e = document.createElement(nom); if (classe) e.className = classe; if (texte) e.textContent = texte; return e; };
  let charge;
  const compte = () => charge ||= window.COMPTE ? Promise.resolve(window.COMPTE) : new Promise((oui, non) => {
    const s = document.createElement('script'); s.src = base + 'assets/compte.js'; s.onload = () => oui(window.COMPTE);
    s.onerror = () => { charge = null; non(new Error('compte')); }; document.head.append(s);
  });

  // ---------- corrections acceptées ----------
  async function publiees() {
    const garde = lire(C); if (garde && Date.now() - garde.t < 3e5) return garde.l;
    const l = await (await compte()).rpc('corrections_publiees', {}, true); ecrire(C, { t: Date.now(), l }); return l;
  }
  publiees().then(l => {
    const ici = l.filter(c => c.page === page); if (!ici.length) return;
    const bloc = el('section', 'corr-notes'); bloc.setAttribute('aria-label', 'Corrigé par les joueurs');
    ici.forEach(c => {
      const n = el('div', 'corr-note'); n.append(el('p', 'corr-note__t', c.texte));
      n.append(el('p', 'corr-note__p', `Corrigé par ${c.pseudo || 'un joueur'}` + (c.confirmations ? `, confirmé par ${c.confirmations} joueur${c.confirmations > 1 ? 's' : ''}` : '')));
      bloc.append(n);
    });
    h1.parentElement.append(bloc);
  }).catch(() => { /* la page reste complète sans elles */ });

  // ---------- le bouton et le formulaire ----------
  const pied = el('div', 'wrap corr-pied'), ouvrir = el('button', 'btn btn--secondary btn--sm', 'Signaler une erreur');
  ouvrir.type = 'button'; ouvrir.setAttribute('aria-haspopup', 'dialog');
  pied.append(el('p', '', 'Tu as vu autre chose en jeu\u00a0?'), ouvrir); (main.querySelector('.cm-side') || main).append(pied);

  let d, zone, info, envoi;
  const dire = (t, non) => { info.textContent = t; info.classList.toggle('is-non', !!non); };
  function construire() {
    d = el('dialog', 'corr'); d.setAttribute('aria-labelledby', 'corr-t');
    d.innerHTML = '<form><button class="dc-pop__x" type="button" aria-label="Fermer"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></button>'
      + '<h2 class="corr__t" id="corr-t">Signaler une erreur</h2><p class="corr__page"></p>'
      + '<label for="corr-z">Qu\'est-ce qui est faux, et qu\'as-tu vu en jeu\u00a0?</label>'
      + '<textarea id="corr-z" rows="5" minlength="10" maxlength="600" required aria-describedby="corr-a" placeholder="La page dit que la clé ouvre la pièce de gauche. En jeu, c\'est celle de droite."></textarea>'
      + '<p class="corr__aide" id="corr-a">Ton message et ton pseudo Discord seront visibles sur notre Discord, où les joueurs vérifient.</p>'
      + '<p class="corr__info" role="status"></p><button class="btn btn--primary" type="submit"></button></form>';
    document.body.append(d);
    d.querySelector('.corr__page').textContent = titre;
    zone = d.querySelector('textarea'); info = d.querySelector('.corr__info'); envoi = d.querySelector('[type=submit]');
    zone.addEventListener('input', () => { ecrire(B, zone.value ? { page, texte: zone.value } : null); dire(''); });
    d.querySelector('.dc-pop__x').addEventListener('click', () => d.close());
    d.addEventListener('mousedown', e => { if (e.target === d) d.close(); });
    d.querySelector('form').addEventListener('submit', envoyer);
  }
  const bouton = c => { envoi.textContent = c.actif ? 'Envoyer' : 'Se connecter avec Discord'; envoi.classList.toggle('rl-discord', !c.actif); };
  async function montrer(message) {
    if (!d) construire();
    const b = lire(B); if (b?.page === page && !zone.value) zone.value = b.texte;
    dire(message || '', !!message); envoi.textContent = 'Envoyer'; if (!d.open) d.showModal(); zone.focus();
    try { bouton(await compte()); } catch { dire('La connexion ne répond pas. Réessaie dans une minute.', true); }
  }
  const REFUS = { court: 'Explique un peu plus : dix caractères au moins.', long: 'C\'est trop long : 600 caractères au plus.', deja: 'Tu as déjà envoyé ce message pour cette page.',
    limite: 'Cinq signalements par jour au plus. Reviens demain.', plein: 'Beaucoup de signalements attendent déjà. Réessaie plus tard.', page: 'Cette page ne peut pas être corrigée ici.' };
  async function envoyer(e) {
    e.preventDefault(); if (envoi.disabled) return;
    const texte = zone.value.trim(); if (texte.length < 10) return dire(REFUS.court, true);
    envoi.disabled = true;
    try {
      const c = await compte();
      if (!c.actif) { ecrire(B, { page, texte, retour: true }); return await c.connecter(); }
      const r = await c.rpc('correction_envoyer', { p_page: page, p_titre: titre, p_texte: texte });
      if (r.erreur) return dire(REFUS[r.erreur] || 'L\'envoi a échoué. Réessaie.', true);
      ecrire(B, null); zone.value = '';
      const f = d.querySelector('form'), x = f.firstElementChild, a = el('a', 'btn btn--primary', 'Voir sur le Discord'); a.href = DISCORD;
      const t = el('h2', 'corr__t', 'Merci, c\'est envoyé'); t.id = 'corr-t'; t.tabIndex = -1;
      f.replaceChildren(x, t, el('p', 'corr__aide', 'Les joueurs vont vérifier sur le Discord. Si c\'est confirmé, la correction s\'affichera sur cette page avec ton pseudo.'), a);
      t.focus(); d.addEventListener('close', () => { d.remove(); d = null; }, { once: true });
    } catch (err) {
      const c = window.COMPTE; if (c) bouton(c);
      dire(err.statut === 401 ? 'Ta connexion a expiré. Reconnecte-toi, ton texte est gardé.' : 'L\'envoi a échoué. Ton texte est gardé, réessaie.', true);
    } finally { if (envoi) envoi.disabled = false; }
  }
  ouvrir.addEventListener('click', () => montrer());

  // retour de Discord : la connexion se termine et le texte est toujours là
  const b = lire(B);
  if (b?.retour && b.page === page && /[?&](code|error)=/.test(location.search)) {
    ecrire(B, { page, texte: b.texte });
    compte().then(c => c.retour()).then(m => montrer(m)).catch(() => montrer('La connexion n\'a pas abouti. Réessaie.'));
  }
})();
