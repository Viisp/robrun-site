"""Page /duel/ : deux armes face à face, laquelle met à terre la première selon la distance, la visée et le gilet.

Les règles du calcul (100 points de vie, baisse des dégâts, gilets) sont dans assets/duel.js.
"""
import html
import json

import wiki

ORDRE = [("Assault Rifle", "Fusils d'assaut"), ("Submachine Gun", "Pistolets-mitrailleurs"), ("Shotgun", "Fusils à pompe"), ("Pistol", "Pistolets")]
GILETS = ["Léger", "Moyen", "Assaut", "Lourd", "Bastion"]
DEPART = ("jp-7-mk1", "kl-545-mk1")


def donnees(racine):
    d = json.loads((racine / "data/mf-armes.json").read_text(encoding="utf-8"))
    objets = {o["slug"]: o for o in json.loads((racine / "data/mf-objets.json").read_text(encoding="utf-8"))["items"]}
    rang = [t for t, _ in ORDRE]
    armes = sorted(d["weapons"], key=lambda a: (rang.index(a["type"]), objets.get(a["slug"], {}).get("buy") or 10**9, a["name"]))
    return {
        "armes": [{"s": a["slug"], "n": a["name"], "f": a["family"], "t": a["type"], "i": a["icon"], "r": a["rarity"], "deg": a["damage"], "pl": a.get("pellets") or 1,
                   "port": a["fullRange"], "pal": a["intervals"], "tete": a["head"], "cad": a["cooldownMs"], "ch": a["magazine"], "rech": a["reloadMs"],
                   "un": a["perShell"], "vis": a["aimMs"], "prix": objets.get(a["slug"], {}).get("buy")} for a in armes],
        "gilets": [[0, 0]] + [[g["capacity"], g["resist"]] for g in d["armor"]],
    }


def page(D, TETE, nav, liens_pied):
    def choix(defaut):
        return "".join(f'<optgroup label="{html.escape(nom)}">' + "".join(
            f'<option value="{a["s"]}"{" selected" if a["s"] == defaut else ""}>{html.escape(a["n"])}</option>' for a in D["armes"] if a["t"] == t) + "</optgroup>"
            for t, nom in ORDRE)
    par = {a["s"]: a for a in D["armes"]}
    def coin(i):
        a = par[DEPART[i]]
        return f'''<div class="du-arme" data-coin="{i}">
          <div class="du-arme__img"><img src="../img/objets/{a["i"]}.webp" alt="" width="256" height="120"></div>
          <label class="calc__champ"><span class="du-arme__nom">Arme {i + 1}</span><select data-choix>{choix(DEPART[i])}</select></label>
          <p class="du-arme__t"><b data-temps></b> <span data-balles></span></p>
        </div>'''
    gilets = '<button type="button" class="chip" data-gilet="0" aria-pressed="true">Aucun</button>' + "".join(
        f'<button type="button" class="chip" data-gilet="{i + 1}" aria-pressed="false">{n}</button>' for i, n in enumerate(GILETS))
    corps = f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / <a href="../wiki/armes.html">Armes</a> / Duel</p>
      <h1>Duel d'armes</h1>
      <p class="t-lead">Choisis deux armes et bouge la distance&nbsp;: tu vois laquelle met l'autre joueur à terre en premier.</p>
    </div>
  </header>
  <div class="guide-body">
    <div class="wrap du" id="duel">
      <section class="du-face" aria-label="Les deux armes">{coin(0)}{coin(1)}</section>
      <section class="du-dist">
        <h2 id="du-verdict" aria-live="polite"></h2>
        <label class="du-regle__l" for="du-m">Distance <output id="du-mo" for="du-m"></output></label>
        <div class="du-regle"><div class="du-bande" id="du-bande" aria-hidden="true"></div><input id="du-m" type="range" min="0" max="150" step="1" value="30"></div>
        <div class="du-ech" aria-hidden="true"><span>0 m</span><span>50 m</span><span>100 m</span><span>150 m</span></div>
        <ul class="du-leg" id="du-leg"></ul>
      </section>
      <section class="du-sit" aria-label="Situation">
        <div><p class="du-sit__t" id="du-lv">Tu vises</p><div class="chips chips--wrap" role="group" aria-labelledby="du-lv"><button type="button" class="chip" data-tete="0" aria-pressed="true">Le corps</button><button type="button" class="chip" data-tete="1" aria-pressed="false">La tête</button></div></div>
        <div><p class="du-sit__t" id="du-lg">Son gilet</p><div class="chips chips--wrap" role="group" aria-labelledby="du-lg">{gilets}</div></div>
      </section>
      <div class="du-bas">
        <section><h2>Côte à côte</h2>
          <table class="calc__table du-table"><thead><tr><th scope="col"><span class="sr-only">Statistique</span></th><th scope="col" data-nom="0"></th><th scope="col" data-nom="1"></th></tr></thead><tbody id="du-stats"></tbody></table>
        </section>
        <section><div class="du-top__h"><h2>Les plus rapides ici</h2><label class="sort">Prix <select id="du-budget"><option value="">Tous</option><option value="6000">6 000 $ max</option><option value="35000">35 000 $ max</option><option value="60000">60 000 $ max</option></select></label></div>
          <p class="t-small muted">Même distance, même visée, même gilet. Touche une arme pour la mettre face à l'arme 1.</p>
          <ol class="du-top" id="du-top"></ol>
        </section>
      </div>
      <section class="du-note"><h2>Comment c'est calculé</h2>
        <p>Le joueur d'en face a 100 points de vie, ne se soigne pas et ne remet pas de plaque. L'arme est déjà sortie et toutes les balles touchent. En vrai, plus tu es loin, plus tu rates.</p>
        <p>Le gilet prend les dégâts avant la vie : 25 points pour le léger, 50 pour le moyen, 75 pour l'assaut, 100 pour le lourd et le Bastion. Le Bastion enlève en plus 25 % des dégâts. Un tir à la tête fait 1,5 fois plus mal.</p>
      </section>
    </div>
    <div class="wrap"><p class="wiki-credit">Chiffres des armes et règles de calcul : {wiki.CREDIT}. Les prix sont ceux d'achat.</p></div>
  </div>
</main>
<script type="application/json" id="du-data">{json.dumps(D, ensure_ascii=False, separators=(",", ":"))}</script>

{wiki.pied(liens_pied)}
<script src="../assets/duel.js"></script>'''
    return wiki.tete(TETE, "Duel d'armes Rob Run : quelle arme tue le plus vite ?",
                     "Compare deux armes de Rob Run : temps pour mettre à terre selon la distance, la visée et le gilet, dégâts, cadence, chargeur et prix.", img="partage/duel") + corps


def generer(racine, TETE, nav, liens_pied, finaliser):
    D = donnees(racine)
    d = racine / "duel"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(finaliser(page(D, TETE, nav, liens_pied), "../"), encoding="utf-8")
    return len(D["armes"])
