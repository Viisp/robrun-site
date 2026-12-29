// Codes relevés en jeu par Tom : la page doit les relire et les refaire à l'identique. Lancer : node outils/test_viseurs.mjs
import fs from 'fs'; import vm from 'vm';
const m = { exports: {} }; vm.runInNewContext(fs.readFileSync('assets/viseurs.js', 'utf8'), { module: m, Math, atob, btoa, Array, String });
const V = m.exports; let ko = 0; const vrai = (ok, quoi) => { if (!ok) { ko++; console.log('FAUX', quoi); } };
const jeu = [['TPC1-HlqMFBEeAgAKKGQHAAABAQNkAAPV', 2, 14, 2, 17, 3, 0, 0], ['TPC1-BmQHCgUXAgAFZGQHBgABAQNkAAOy', 2, .7, 1, 5, 2.3, 0, 6], ['TPC1-HloACgU3AwgIZGQECAAAAAlkAAn2', 3, 0, 1, 5, 5.5, 8, 8],
  ['TPC1-BmQeFAgoBAAKZGQHAQABAQNkAAMx', 4, 3, 2, 8, 4, 0, 1], ['TPC1-BmQeFAgoBQAKZGQHAQABAQNkAAPQ', 5, 3, 2, 8, 4, 0, 1], ['TPC1-BmQeFAgoAAAKZGQHAQABAQNkAAO1', 0, 3, 2, 8, 4, 0, 1], ['TPC1-BmQeFAgoAQAKZGQHAQABAQNkAANU', 1, 3, 2, 8, 4, 0, 1],
  ['TPC1-BmQeFAgoAgMKZGQHAQABAQNkAAN2', 2, 3, 2, 8, 4, 3, 1], ['TPC1-BmQeFAgoAgkKZGQHAQABAQNkAAN8', 2, 3, 2, 8, 4, 9, 1]];
for (const [c, ...a] of jeu) { const o = V.octets(c); vrai(o && V.coder(o) === c, 'aller-retour ' + c); const r = V.reglages(o); vrai([r.forme, r.long, r.ep, r.ecart, r.taille, r.cTrait, r.cPoint].join() === a.join(), c); }
vrai(V.reglages(V.octets('TPC1-FmQ8FAUUAgAKZGQHBQABAQNkAANQ')).dyn && !V.reglages(V.octets('TPC1-BmQ8FAUUAgAKZGQHBQABAQNkAANg')).dyn, 'dynamique ou fixe');
const cases = c => { const r = V.reglages(V.octets(c)); return [r.point, r.contour, r.cible, r.dyn].map(Number).join(''); };
vrai(cases('TPC1-BGQ8FAUUAgAKZGQHBQABAQNkAAOi') === '0100', 'sans point'); vrai(cases('TPC1-DmQ8FAUUAgAKZGQHBQABAQNkAANY') === '1110', 'change de couleur'); vrai(cases('TPC1-HlqMFBEeAgAKKGQHAAABAQNkAAPV') === '1111', 'base');
vrai(V.reglages(V.octets('TPC1-DmQ8FAUUAgAKZGQHBQABAQlkAAOS')).ennemi === 9, 'ennemi');
{ const o = V.octets('TPC1-DmQ8FAUUAgAKZGQHBQABAQNkAANY'); V.PLACES.ennemi.forEach(i => { o[i] = 9; }); vrai(V.coder(o) === 'TPC1-DmQ8FAUUAgAKZGQHBQABAQlkAAOS', 'ennemi : code du jeu refait'); }
vrai(V.octets('TPC1-BmQHCgUXAgAFZGQHBgABAQNkAAOz') === null && V.octets('TPC1-abc') === null && V.octets('') === null, 'code faux refusé');
const page = fs.readFileSync('viseurs/index.html', 'utf8'), codes = [...page.matchAll(/data-code="([^"]+)"/g)].map(x => x[1]);
vrai(codes.length > 20 && new Set(codes).size === codes.length, 'galerie'); codes.forEach(c => { const o = V.octets(c); vrai(o, c); vrai(!/NaN|undefined/.test(V.svg(V.reglages(o), 20)), 'dessin ' + c); });
console.log(ko ? ko + ' erreurs' : jeu.length + ' codes du jeu relus, ' + codes.length + ' viseurs dans la galerie'); process.exit(ko ? 1 : 0);
