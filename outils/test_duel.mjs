// Vérifie le calcul du duel sur des cas relevés à la main. Lancer : node outils/test_duel.mjs
import fs from 'fs'; import vm from 'vm';
const m = { exports: {} }; vm.runInNewContext(fs.readFileSync('assets/duel.js', 'utf8'), { module: m, Math });
const D = JSON.parse(fs.readFileSync('duel/index.html', 'utf8').match(/id="du-data">(.*?)<\/script>/s)[1]);
const A = Object.fromEntries(D.armes.map(a => [a.n, a]));
const cas = [['RC 5.56 Mk1',5,0,0,7,.54],['Harris 500 Mk1',5,0,0,2,.5],['RC 5.56 Mk1',30,0,5,15,1.26],['Harris 500 Mk1',30,0,5,30,23.25],['DRM-14 Mk1',75,1,4,4,.75],['Vulture 50 Mk1',75,1,4,6,1.25],
 ['MC-10 Mk1',40,0,1,16,1.35],['TAG-12K Mk1',40,0,1,16,10.65],['PDW90 Mk3',50,1,5,16,1.05],['LBR-44 Mk1',50,1,5,6,1.5],['ORDR-12 Mk1',20,0,3,6,1.75],['STAR-H Mk1',20,0,3,9,.96],['AP Scalar Mk1',150,0,2,50,5.24],['DP-9 Mk1',150,0,2,150,48.82]];
let ko = 0;
for (const [n, d, t, g, balles, temps] of cas) { const r = m.exports.duel(A[n], d, t, D.gilets[g]); const ok = r.n === balles && Math.abs(r.t - temps) < .006; if (!ok) { ko++; console.log('FAUX', n, d, t, g, 'attendu', balles, temps, 'obtenu', r.n, r.t); } }
for (const a of D.armes) for (let d = 0; d <= 150; d++) { const r = m.exports.duel(a, d, 0, [0, 0]); if (!(r.t >= 0 && isFinite(r.t))) { ko++; console.log('INFINI', a.n, d); break; } }
console.log(ko ? ko + ' erreurs' : cas.length + ' cas justes, ' + D.armes.length + ' armes de 0 à 150 m'); process.exit(ko ? 1 : 0);
