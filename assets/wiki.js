// Filtre du wiki et tri du tableau des armes
(() => {
  const liste = document.getElementById('wiki-items');
  if (liste) {
    const q = document.getElementById('wiki-q');
    const puces = [...document.querySelectorAll('.chip[data-cat]')];
    const items = [...liste.children];
    const compte = document.getElementById('wiki-count');
    const vide = document.getElementById('wiki-empty');
    const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
    items.forEach((li) => { li.dataset.n = norm(li.dataset.q); });
    let cat = '';
    const appliquer = () => {
      const t = norm(q.value.trim());
      let n = 0;
      for (const li of items) {
        const ok = (!cat || li.dataset.cat === cat) && (!t || li.dataset.n.includes(t));
        li.hidden = !ok;
        if (ok) n++;
      }
      compte.textContent = n + (n > 1 ? ' objets' : ' objet');
      vide.hidden = n > 0;
    };
    puces.forEach((b) => b.addEventListener('click', () => {
      cat = b.dataset.cat;
      puces.forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
      appliquer();
    }));
    q.addEventListener('input', appliquer);
    const h = decodeURIComponent(location.hash.slice(1));
    const p = puces.find((b) => b.dataset.cat && b.dataset.cat === h);
    if (p) p.click();
  }

  const table = document.getElementById('wtable');
  if (table) {
    const corps = table.tBodies[0];
    table.querySelectorAll('thead button').forEach((b) => b.addEventListener('click', () => {
      const col = +b.dataset.col;
      const dir = b.dataset.dir === 'desc' ? 'asc' : 'desc';
      table.querySelectorAll('thead button').forEach((x) => x.removeAttribute('data-dir'));
      b.dataset.dir = dir;
      const lignes = [...corps.rows];
      lignes.sort((a, c) => {
        const x = a.cells[col].dataset.v, y = c.cells[col].dataset.v;
        const nx = parseFloat(x), ny = parseFloat(y);
        const r = !isNaN(nx) && !isNaN(ny) ? nx - ny : x.localeCompare(y, 'fr', { numeric: true });
        return dir === 'asc' ? r : -r;
      });
      lignes.forEach((l) => corps.appendChild(l));
    }));
  }
})();

// cartes d'armes : versions, filtre par type, tri
(() => {
  const boite = document.getElementById('wcards');
  if (!boite) return;
  boite.addEventListener('click', (e) => {
    const b = e.target.closest('.wcard__tabs button');
    if (!b) return;
    const c = b.closest('.wcard');
    c.querySelectorAll('.wcard__tabs button').forEach((x) => x.setAttribute('aria-selected', String(x === b)));
    c.querySelectorAll('.wcard__p').forEach((p) => { p.hidden = p.dataset.p !== b.dataset.v; });
  });
  const cartes = [...boite.children];
  const puces = [...document.querySelectorAll('.chip[data-t]')];
  puces.forEach((p) => p.addEventListener('click', () => {
    puces.forEach((x) => x.setAttribute('aria-pressed', String(x === p)));
    cartes.forEach((c) => { c.hidden = !!p.dataset.t && c.dataset.type !== p.dataset.t; });
  }));
  document.getElementById('w-tri').addEventListener('change', (e) => {
    const k = e.target.value;
    const l = k ? [...cartes].sort((a, b) => b.dataset[k] - a.dataset[k]) : cartes;
    l.forEach((c) => boite.appendChild(c));
  });
})();
