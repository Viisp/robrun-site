/* Le compte RobRun.exe : connexion avec Discord (OAuth + PKCE, chez Supabase) et appels à la base.
   La clé ci-dessous est publique par nature : tout ce qui compte est vérifié par la base. */
(() => {
  'use strict';
  const BASE = 'https://pxmmyictebxgkrzjowre.supabase.co', CLE = 'sb_publishable_6zqftFMzk5teRtvg-mh8Hw_fevkfoNA';
  const K = 'robrun-compte', V = 'robrun-compte-code';
  const lire = k => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } };
  const ecrire = (k, v) => { try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, JSON.stringify(v)); } catch { /* navigation privée */ } };
  const url64 = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  class Refus extends Error { constructor(message, statut) { super(message); this.statut = statut; } }

  async function appel(chemin, corps, jeton) {
    const r = await fetch(BASE + chemin, { method: 'POST', signal: AbortSignal.timeout(15000), body: JSON.stringify(corps || {}),
      headers: { apikey: CLE, 'content-type': 'application/json', ...(jeton ? { authorization: 'Bearer ' + jeton } : {}) } });
    const t = await r.text(); let d = null; try { d = t ? JSON.parse(t) : null; } catch { /* réponse vide */ }
    if (!r.ok) throw new Refus(d?.message || d?.msg || 'erreur ' + r.status, r.status);
    return d;
  }
  const garder = d => { const s = { acces: d.access_token, suite: d.refresh_token, fin: Date.now() + d.expires_in * 1000 }; ecrire(K, s); return s; };
  const verrou = f => navigator.locks ? navigator.locks.request(K, f) : f();
  async function jeton() {
    let s = lire(K); if (!s) return null;
    if (s.fin - 60000 > Date.now()) return s.acces;
    return verrou(async () => {                                         // un seul onglet renouvelle la connexion à la fois
      s = lire(K); if (!s) return null;
      if (s.fin - 60000 > Date.now()) return s.acces;
      try { return garder(await appel('/auth/v1/token?grant_type=refresh_token', { refresh_token: s.suite })).acces; }
      catch (e) { if (e.statut >= 400 && e.statut < 500 && e.statut !== 429) { ecrire(K, null); return null; } throw e; }
    });
  }
  const compte = {
    get actif() { return !!lire(K); },
    async connecter() {
      const code = url64(crypto.getRandomValues(new Uint8Array(48))); ecrire(V, code);
      const defi = url64(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(code)));
      location.href = BASE + '/auth/v1/authorize?' + new URLSearchParams({ provider: 'discord', redirect_to: location.origin + location.pathname, code_challenge: defi, code_challenge_method: 's256' });
    },
    // au retour de Discord : renvoie '' si tout va bien, sinon le message à afficher
    async retour() {
      const q = new URLSearchParams(location.search), code = q.get('code'), refus = q.get('error');
      if (!code && !refus) return '';
      history.replaceState(null, '', location.pathname);
      const v = lire(V); ecrire(V, null);
      if (refus) return refus === 'access_denied' ? 'Connexion annulée.' : 'Discord n\'a pas pu te connecter. Réessaie.';
      if (!v) return compte.actif ? '' : 'La connexion a expiré. Réessaie.';
      try { garder(await appel('/auth/v1/token?grant_type=pkce', { auth_code: code, code_verifier: v })); return ''; }
      catch { return 'La connexion n\'a pas abouti. Réessaie.'; }
    },
    async deconnecter() { const s = lire(K); ecrire(K, null); if (s) try { await appel('/auth/v1/logout?scope=local', {}, s.acces); } catch { /* déjà déconnecté */ } },
    oublier() { ecrire(K, null); },
    async rpc(nom, corps, public_ = false) {
      const j = await jeton().catch(e => { if (public_) return null; throw e; });
      if (!j && !public_) throw new Refus('connexion requise', 401);
      try { return await appel('/rest/v1/rpc/' + nom, corps, j); }
      catch (e) { if (e.statut === 401 && j) { ecrire(K, null); if (public_) return appel('/rest/v1/rpc/' + nom, corps); } throw e; }
    },
  };
  window.COMPTE = compte;
})();
