"""Planificateur de braquage : coche des bâtiments, vois le temps, la sécurité et quoi emporter."""
import json
import re

import batiments
import wiki


def donnees(racine):
    B, objets = batiments.charger(racine)
    G = {}
    L = []
    for b in sorted(B, key=lambda b: b["rank"]):
        g = []
        for x in b.get("gear", []):
            o = objets.get(x["slug"])
            nom = o["name"] if o else x["name"]
            r = (o or {}).get("rarity") or x.get("rarity") or 1
            if x["role"] == "key":  # deux clés du même nom se distinguent par leur rareté (épique, légendaire)
                nom += " " + wiki.RARETES.get(r, "").lower().replace("commun", "commune")
            d = (o or {}).get("description")
            d = "".join(t["t"] for t in d) if isinstance(d, list) else (d or "")
            G[x["slug"]] = [nom, (o or {}).get("icon") or "", r, bool(o), d.rstrip(".") if x["role"] == "key" else ""]
            ouvre = (x.get("opens") or {})
            g.append([x["slug"], x["role"] == "key", "door" if "door" in ouvre else "safe" if "safe" in ouvre else "", 1 if (b["s"], x["slug"]) == ("banque-de-looty-bay", "drill") else x.get("spots") or 0])  # banque : un seul foret, pour la porte
        L.append({"s": b["s"], "n": b["fr"], "t": b.get("openSeconds") or 0,
                  "c": b["security"].get("cameras", 0), "a": b["security"].get("alarms", 0),
                  "p": sum(s["count"] for s in b.get("spots", [])), "g": g})
    return {"b": L, "g": G}


def page(TETE, nav, liens_pied, n):
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / Planificateur de braquage</p>
      <h1>Planificateur de braquage</h1>
      <p class="t-lead">Coche les bâtiments que tu veux faire dans ta session : tu vois le temps, la sécurité et tout ce qu'il faut emporter.</p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap rv">
      <section class="rv__main">
        <div class="pb-tri" role="group" aria-label="Trier">
          <span class="t-small muted">Trier par</span>
          <button type="button" class="chip" data-tri="t" aria-pressed="true">Temps</button>
          <button type="button" class="chip" data-tri="c" aria-pressed="false">Sécurité</button>
        </div>
        <ul class="pb-liste" id="pb-liste" aria-label="Les {n} bâtiments"></ul>
      </section>
      <aside class="rv__side pb-side" aria-live="polite">
        <h2>Ton plan</h2>
        <p id="pb-vide" class="rv__vide">Coche au moins un bâtiment.</p>
        <div id="pb-plan" hidden>
          <dl class="rv__tot">
            <div><dt>Temps pour tout ouvrir</dt><dd id="pb-t"></dd></div>
            <div><dt>Caméras / alarmes</dt><dd id="pb-s"></dd></div>
          </dl>
          <h3>À emporter</h3>
          <ul class="pb-sac" id="pb-sac"></ul>
          <p class="t-small muted">Les clés se trouvent au hasard en fouillant. Les outils s'achètent au marché noir une fois débloqués en livraison.</p>
          <button type="button" class="pb-raz" id="pb-raz">Tout décocher</button>
        </div>
      </aside>
    </div>
    <div class="wrap">{wiki.credit()}</div>
  </div>
</main>

{wiki.pied(liens_pied)}
<script src="../assets/planificateur.js" defer></script>'''
    return wiki.tete(TETE, "Planificateur de braquage Rob Run",
                     "Prépare ta session de braquages dans Rob Run : temps, caméras, alarmes, clés et outils à emporter pour chaque bâtiment de Looty Bay.") + corps


def generer(racine, TETE, nav, liens_pied, finaliser):
    D = donnees(racine)
    (racine / "assets/planificateur.json").write_text(json.dumps(D, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    d = racine / "planificateur"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(TETE, nav, liens_pied, len(D["b"])), "../"), encoding="utf-8")
    return len(D["b"])
