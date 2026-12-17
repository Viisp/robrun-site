"""Calculateur de revente : ce que le receleur paie pour un sac d'objets, avec le bonus de notoriété."""
import json

import wiki


def donnees(racine):
    objets = wiki.nommer(json.loads((racine / "data/mf-objets.json").read_text(encoding="utf-8"))["items"])
    L = [[o["slug"], o["titre"], o["icon"] or "", o.get("rarity") or 1, o["sell"]] for o in objets if o.get("sell")]
    L.sort(key=lambda x: x[1].lower())
    return L


def page(TETE, nav, liens_pied, n):
    niveaux = "".join(f'<button type="button" class="chip" data-n="{i}" aria-pressed="{"true" if i == 1 else "false"}">Niveau {i}<span>{b}</span></button>'
                      for i, b in [(1, "+0 %"), (2, "+10 %"), (3, "+20 %"), (4, "+35 %"), (5, "+50 %")])
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Calculateur de revente</p>
      <h1>Calculateur de revente</h1>
      <p class="t-lead">Ajoute ce que tu as dans le sac, choisis ta notoriété : tu vois ce que le receleur va te payer.</p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap rv">
      <section class="rv__main">
        <div class="rv__cherche">
          <label class="carte-search"><span class="sr-only">Ajouter un objet</span>
            <input id="rv-objet" type="search" placeholder="Ajouter un objet ({n} objets revendables)" autocomplete="off"
                   role="combobox" aria-expanded="false" aria-controls="rv-sugg" aria-autocomplete="list"></label>
          <ul class="rv__sugg" id="rv-sugg" role="listbox" hidden></ul>
        </div>
        <table class="rv__table" aria-live="polite">
          <thead><tr><th scope="col">Objet</th><th scope="col">Quantité</th><th scope="col">Prix unitaire</th><th scope="col">Total</th><th scope="col"><span class="sr-only">Retirer</span></th></tr></thead>
          <tbody id="rv-lignes"></tbody>
        </table>
        <p id="rv-vide" class="rv__vide">Ton sac est vide. Cherche un objet au-dessus pour l'ajouter.</p>
      </section>
      <aside class="rv__side">
        <h2>Ta notoriété</h2>
        <div class="chips rv__niv" role="group" aria-label="Niveau de notoriété">{niveaux}</div>
        <p class="t-small">C'est le niveau atteint <b>après</b> la vente qui compte.</p>
        <dl class="rv__tot">
          <div><dt>Prix de base</dt><dd id="rv-base">0 $</dd></div>
          <div><dt>Bonus de notoriété</dt><dd id="rv-bonus">+0 $</dd></div>
          <div class="rv__total"><dt>Le receleur te paie</dt><dd id="rv-total">0 $</dd></div>
        </dl>
        <button type="button" class="link" id="rv-vider">Vider le sac</button>
      </aside>
    </div>
    <div class="wrap"><p class="wiki-credit">Prix de revente : {wiki.CREDIT}, mis à jour chaque jour. Ton sac est gardé sur ton appareil.</p></div>
  </div>
</main>

{wiki.pied(liens_pied)}
<script src="../assets/revente.js"></script>'''
    return wiki.tete(TETE, "Calculateur de revente Rob Run", "Calcule ce que le receleur te paie pour tes objets dans Rob Run, avec le bonus de notoriété du niveau 1 au niveau 5.", img="partage/revente") + corps


def generer(racine, TETE, nav, liens_pied, finaliser):
    L = donnees(racine)
    (racine / "assets/revente.json").write_text(json.dumps(L, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    d = racine / "revente"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(TETE, nav, liens_pied, len(L)), "../"), encoding="utf-8")
    return len(L)
