// node outils/test_roulette.mjs : vérifie les règles de assets/roulette.js
import assert from 'node:assert/strict';
import '../assets/roulette.js';
const R = globalThis.ROULETTE;

// plus assez d'argent pour le jeton choisi : le plus gros qui passe encore
assert.equal(R.aPortee(5000, 100000), 5000);
assert.equal(R.aPortee(100000, 60000), 50000);
assert.equal(R.aPortee(5000, 3000), 1000);
assert.equal(R.aPortee(25000, 0), 0);
assert.equal(R.aPortee(25000, 30000, 5), 5000);

assert.equal(new Set(R.ORDRE).size, 37);
assert.equal(R.ROUGES.size, 18);
// deux cases voisines de la roue n'ont jamais la même couleur
R.ORDRE.forEach((n, i) => assert.notEqual(R.couleur(n), R.couleur(R.ORDRE[(i + 1) % 37])));

// toutes les mises que le tapis peut produire, au centre et sur chaque bord
const mises = new Set([...Object.keys(R.DEHORS), 'n0']);
for (let x = 0.05; x < 12; x += 0.05) for (let y = 0.05; y < 3; y += 0.05) mises.add(R.viser(x, y));
const nb = {};
for (const id of mises) {
  const n = R.numeros(id);
  assert.equal(new Set(n).size, n.length, id);
  assert.ok(n.every(k => k >= 0 && k <= 36), id);
  nb[n.length] = (nb[n.length] || 0) + 1;
  // avantage de la maison identique partout : 1000 $ misés sur chacun des 37 numéros rendent 36 000 $
  let rendu = 0; for (let t = 0; t < 37; t++) rendu += R.rendu(id, 1000, t);
  assert.equal(rendu, n.length === 1 ? 30000 : 36000, id);
  if (!R.DEHORS[id] && id !== 'n0') {           // le jeton se pose là où on a cliqué
    const [x, y] = R.ancre(id);
    assert.equal(R.viser(Math.min(11.99, Math.max(0.01, x)), Math.min(2.99, y)), id);
  }
}
// table européenne : 37 pleins, 60 chevaux, 12 rangées + 2 trios du zéro, 22 carrés + le 0-1-2-3, 11 doubles rangées
assert.deepEqual(nb, { 1: 37, 2: 60, 3: 14, 4: 23, 6: 11, 12: 6, 18: 6 });

assert.equal(R.viser(0.5, 2.5), 'n1'); assert.equal(R.viser(0.5, 0.5), 'n3'); assert.equal(R.viser(11.5, 0.5), 'n36');
assert.equal(R.viser(1.05, 1.5), 'n2-5'); assert.equal(R.viser(1.02, 1.03), 'n2-3-5-6'); assert.equal(R.viser(0.05, 2.95), 'n0-1-2-3');
assert.equal(R.rendu('n17', 5000, 17), 150000); assert.equal(R.rendu('n17', 5000, 17, { 17: 200 }), 1000000); assert.equal(R.rendu('n17', 5000, 17, { 18: 200 }), 150000); assert.equal(R.rendu('n17-20', 1000, 17, { 17: 500 }), 18000); assert.equal(R.rendu('rouge', 5000, 0), 0); assert.equal(R.rendu('d2', 1000, 24), 3000);

// les annonces : des mises que le tapis connaît, et les bons numéros
const couvre = k => [...new Set(R.ANNONCES[k][1].flatMap(R.numeros))].sort((a, b) => a - b);
for (const [k, [, ids]] of Object.entries(R.ANNONCES)) for (const id of ids) assert.ok(mises.has(id), k + ' ' + id);
assert.deepEqual(Object.values(R.ANNONCES).map(a => a[1].length), [9, 6, 5, 4, 4, 5, 18, 18, 18, 18, 12, 3, 2, 20, 37]);
assert.ok(R.ANNONCES.serpent[1].every(id => R.couleur(+id.slice(1)) === 'rouge')); assert.equal(couvre('tapis').length, 37); assert.equal(couvre('bond').length, 25);
assert.deepEqual(couvre('pairs'), R.DEHORS.pair[1]); assert.deepEqual(couvre('impairs'), R.DEHORS.impair[1]);
assert.equal(couvre('voisins').length, 17); assert.equal(couvre('tiers').length, 12); assert.equal(couvre('orphelins').length, 8); assert.equal(couvre('zero').length, 7);
assert.equal(new Set(['voisins', 'tiers', 'orphelins'].flatMap(couvre)).size, 37);   // à trois, elles couvrent toute la roue
assert.deepEqual(R.voisinsDe(0, 2), [3, 26, 0, 32, 15]); assert.deepEqual(R.voisinsDe(26, 1), [3, 26, 0]); assert.deepEqual(R.voisinsDe(17, 0), [17]);
for (const n of R.ORDRE) assert.equal(new Set(R.voisinsDe(n, 9)).size, 19);
{ const s = R.stats([5, 5, 0, 12]); assert.deepEqual([s.N, s.part.rouge, s.part.zero, s.part.noir, s.part.pair, s.part.impair], [4, 3, 1, 0, 1, 2]); assert.equal(s.chauds[0], 5); assert.equal(s.absents.length, 5); assert.equal(s.absents[0][1], 4); assert.equal(R.stats([]).N, 0); }
assert.ok(couvre('chevauxr').every(n => R.couleur(n) === 'rouge') && couvre('chevauxn').every(n => R.couleur(n) === 'noir'));

const vus = Array(37).fill(0); for (let i = 0; i < 370000; i++) vus[R.tirer()]++;
const khi = vus.reduce((s, v) => s + (v - 10000) ** 2 / 10000, 0);
assert.ok(khi < 80, 'tirage déséquilibré : ' + khi);
// les éclairs : 1 à 5 numéros, x50 à x500, et la table garde un petit avantage (sinon miser partout rapporterait toujours)
{
  let retour = 0; const N = 40000, vals = new Set(R.MULTIS.map(m => m[1]));
  for (let i = 0; i < N; i++) { const e = R.tirerEclairs(), k = Object.keys(e); assert.ok(k.length >= 1 && k.length <= 5 && k.every(n => n >= 0 && n <= 36 && vals.has(e[n]))); retour += (30 * (37 - k.length) + Object.values(e).reduce((a, b) => a + b)) / 1369; }
  assert.ok(Math.abs(retour / N - .933) < .006, 'éclairs : retour ' + retour / N); console.log('éclairs : un numéro seul rend ' + (retour / N * 100).toFixed(1) + ' % en moyenne');
}
console.log('roulette : ' + mises.size + ' mises vérifiées, tirage équilibré (khi² ' + khi.toFixed(1) + ' pour 36 attendus)');

// le coup de pouce : 1,1 fois les chances normales, quelle que soit la mise
{
  const J = globalThis.ROULETTE, N = 150000;
  for (const [mises, bons] of [[{ rouge: 5000 }, 18], [{ d1: 5000 }, 12], [{ n17: 5000 }, 1], [{ n17: 1000, rouge: 5000 }, 19]]) {
    let g = 0;
    for (let i = 0; i < N; i++) { const n = J.tirerChanceux(mises); if (Object.entries(mises).reduce((s, [id, m]) => s + J.rendu(id, m, n), 0) > Object.values(mises).reduce((a, b) => a + b)) g++; }
    const vu = g / N, attendu = 1.1 * bons / 37, marge = 5 * Math.sqrt(attendu * (1 - attendu) / N);
    if (Math.abs(vu - attendu) > marge) throw new Error(`coup de pouce ${JSON.stringify(mises)} : ${vu} au lieu de ${attendu}`);
    console.log(`coup de pouce ${Object.keys(mises).join(' + ')} : ${(vu * 100).toFixed(2)} % (vraie table ${(bons / 37 * 100).toFixed(2)} %)`);
  }
  const partout = { rouge: 5000, noir: 5000 }; for (let i = 0; i < 1000; i++) J.tirerChanceux(partout);   // aucun gain possible : tirage normal
}
