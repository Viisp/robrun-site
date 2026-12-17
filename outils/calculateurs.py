"""Quatre calculateurs : peine de prison, décodeurs, salle de culture, conflits de clan.

Valeurs tirées de la configuration du jeu telle que publiée par ROB RUN Status (robrunstatus.com,
CC BY 4.0, config du 20/11/2026) : à créditer sur chaque page. Le calcul se fait dans assets/calculateurs.js.
"""
import json

import wiki

SOURCE = ('Valeurs de la configuration du jeu (20 novembre 2026) relevées par '
          '<a class="link" href="https://robrunstatus.com/">ROB RUN Status</a> (CC BY 4.0). '
          'Kefir peut les changer à chaque mise à jour.')

# [nom, type, défense de base, emplacements de fusibles]
BATIMENTS = [
    ["Caravane", "Maison", 5, 9], ["Petite maison", "Maison", 15, 27], ["Manoir", "Maison", 30, 42],
    ["Garage automobile", "Annexe", 4, 6], ["Grand garage automobile", "Annexe", 6, 12],
    ["Ferme crypto", "Annexe", 5, 9], ["Laboratoire de chimie", "Annexe", 3, 6], ["Salle de culture", "Annexe", 5, 9],
    ["Entrepôt", "Annexe", 10, 15], ["Atelier", "Annexe", 5, 9],
    ["Clôture grillagée", "Clôture", 2, 3], ["Clôture métallique", "Clôture", 5, 6], ["Clôture en béton", "Clôture", 10, 9],
]
FUSIBLES = [["Peu commun", 1, 20000], ["Épique", 3, 100000], ["Légendaire", 5, 250000]]  # points, prix
DECODEURS = [["Peu commun", 1, 2500], ["Épique", 3, 12500], ["Légendaire", 5, 100000]]  # points, valeur ; 12 s chacun

TATOUAGES = [1, 5, 15, 40, 60, 80, 100, 120, 140, 160, 180, 200, 240, 320, 360, 400, 440, 480, 520, 560, 600, 700, 800]
LIVRAISONS_PEINE = [  # [objet, années, prix du déblocage]
    ["AFAK", 5, 5000], ["CB45 Mk1", 15, 15000], ["CB45 Mk2", 25, 30000], ["Petite armoire de sécurité", 30, 40000],
    ["CB45 Mk3", 35, 60000], ["Radio de police", 60, 25000], ["Racing Rotor", 75, 100000], ["Système d'alarme", 105, 15000],
    ["Armoire de sécurité moyenne", 140, 90000], ["STAR-H Mk1", 180, 100000], ["STAR-H Mk2", 190, 200000],
    ["STAR-H Mk3", 200, 400000], ["Plaque d'acier", 225, 100000], ["Radio de police (niveau 2)", 275, 200000],
    ["Emplacement d'établi de cargaison n° 2", 335, 15000], ["Cargo Sheet", 410, 50000],
    ["Grande armoire de sécurité", 500, 130000], ["DRM-14 Mk1", 950, 200000], ["DRM-14 Mk2", 975, 400000],
    ["DRM-14 Mk3", 1000, 800000],
]

CULTURE = {
    "secondes": 3600,  # 100 points de croissance, un toutes les 36 s
    "ameliorations": [["Ventilateur", 0.12, 25000], ["Pompe à eau", 0.14, 70000], ["Lampe UV", 0.24, 250000]],
    # [nom, prix du sachet par niveau de notoriété 1 à 5, plant mûr vendu en cargaison]
    "plants": [["Niveau 1 (peu commun)", [4000, 4400, 4800, 5400, 6000], 30000],
               ["Niveau 2 (épique)", [6000, 6600, 7200, 8100, 9000], 45000],
               ["Niveau 3 (légendaire)", [8000, 8800, 9600, 10800, 12000], 60000]],
    "salle": 100000, "table": 40000,
}

# Entreprises : [nom, palier] ; palier -> équipes, mise minimale, récompense
ENTREPRISES = [["Ocean Breeze Café", 1], ["Rusty Burgers Café", 1], ["Pharmacie (×2)", 1], ["Supérette (×3)", 1],
               ["Gun Shop : est", 1], ["Gun Shop : ouest", 1], ["Equipment Store : est", 1], ["Equipment Store : ouest", 1],
               ["Seasons Hotel", 1], ["Reef Hotel", 1], ["Magasin d'électronique (×2)", 1],
               ["Gas Station", 2], ["Strip Club", 2], ["Jewelry Store : est", 2], ["Jewelry Store : ouest", 2],
               ["Looty Bay Bank", 3], ["Art Gallery", 3], ["Grand Hotel", 3]]
PALIERS = {1: ("3 contre 3", 50000, 250000), 2: ("6 contre 6", 100000, 500000), 3: ("12 contre 12", 200000, 900000)}


def prix(n):
    return wiki.prix(n)


def tete_page(nav, titre, fil, accroche):
    return f'''{nav("../")}

<main id="top">
  <header class="guide-head">
    <div class="wrap">
      <p class="crumb t-small"><a href="../index.html">Accueil</a> / {fil}</p>
      <h1>{titre}</h1>
      <p class="t-lead">{accroche}</p>
    </div>
  </header>
  <div class="guide-body">
'''


def fin_page(liens_pied, donnees):
    return f'''    <div class="wrap"><p class="wiki-credit">{SOURCE}</p></div>
  </div>
</main>

{wiki.pied(liens_pied)}
<script type="application/json" id="calc-data">{json.dumps(donnees, ensure_ascii=False, separators=(",", ":"))}</script>
<script src="../assets/calculateurs.js"></script>'''


def page_peine(TETE, nav, liens_pied):
    tatouages = "".join(f'<li><span class="muted">{i}</span><b class="t-mono">{a} an{"s" if a > 1 else ""}</b></li>' for i, a in enumerate(TATOUAGES, 1))
    livr = "".join(f"<tr><td>{n}</td><td class=\"t-mono\">{a} ans</td><td class=\"t-mono\">{prix(p)}</td></tr>" for n, a, p in LIVRAISONS_PEINE)
    corps = tete_page(nav, "Calculateur de peine de prison", "Peine de prison",
                      "Au wipe, tout ce que tu possèdes sur le serveur devient de la peine : 1 an pour 500 000 $, 40 ans au maximum. Tape ta fortune, tu vois tes années et ce qu'elles débloquent.") + f'''    <div class="wrap calc">
      <section class="calc__main">
        <div class="calc__champs">
          <label class="calc__champ"><span>Ce que tu possèdes sur ce serveur ($)</span>
            <input id="pe-biens" type="text" inputmode="numeric" placeholder="ex. 7 300 000" autocomplete="off"></label>
          <label class="calc__champ"><span>Ta peine totale aujourd'hui (années)</span>
            <input id="pe-total" type="text" inputmode="numeric" placeholder="ex. 15" autocomplete="off"></label>
        </div>
        <div class="calc__cases">
          <label><input type="checkbox" id="pe-vip"> VIP (+25 % de valeur)</label>
          <label><input type="checkbox" id="pe-lenny"> Je rembourse la dette de Lenny ce wipe (+10 ans)</label>
        </div>
        <p class="t-small muted">Tout compte : liquide, banque, objets, voitures, parcelles et bâtiments. Les prix de base sont dans les <a class="link" href="../wiki/">fiches objets</a>.</p>
      </section>
      <aside class="calc__res" aria-live="polite">
        <p class="t-small muted">Peine à ce wipe</p>
        <p class="calc__gros t-mono" id="pe-ans">0 an</p>
        <p id="pe-detail" class="muted"></p>
        <p id="pe-suite"></p>
      </aside>
    </div>
    <div class="wrap calc__plus">
      <div class="calc__col">
      <section>
        <h2>La règle</h2>
        <ul class="calc__liste">
          <li>1 an par tranche entière de 500 000 $ : 7 300 000 $ donnent 14 ans.</li>
          <li>40 ans au maximum par serveur, atteints à 20 000 000 $ (16 000 000 $ en VIP).</li>
          <li>40 ans au maximum en 24 heures, 1 200 ans au total.</li>
          <li>Les chefs d'accusation et une reddition volontaire changent le résultat ; le jeu ne dit pas de combien.</li>
          <li>Il faut 3 ans de peine pour écrire dans le chat. Tout personnage commence avec 1 an.</li>
        </ul>
      </section>
      <section>
        <h2>Paliers de tatouage</h2>
        <p class="muted">Peine totale qu'il faut pour chaque palier chez le tatoueur de la prison.</p>
        <ol class="calc__paliers">{tatouages}</ol>
      </section>
      </div>
      <section>
        <h2>Livraisons qui demandent de la peine</h2>
        <table class="calc__table"><thead><tr><th scope="col">Livraison</th><th scope="col">Peine</th><th scope="col">Déblocage</th></tr></thead><tbody>{livr}</tbody></table>
      </section>
    </div>
''' + fin_page(liens_pied, {"calc": "peine", "tatouages": TATOUAGES, "livraisons": LIVRAISONS_PEINE})
    return wiki.tete(TETE, "Calculateur de peine de prison Rob Run", "Combien d'années de prison tu prends au wipe de Rob Run : 1 an pour 500 000 $, 40 ans maximum, VIP et dette de Lenny, paliers de tatouage et livraisons débloquées.") + corps


def page_decodeurs(TETE, nav, liens_pied):
    options = "".join(f'<option value="{i}">{b[0]}</option>' for i, b in enumerate(BATIMENTS))
    fus = "".join(f'<label class="calc__champ"><span>Fusibles {f[0].lower()}s ({f[1]} pt{"s" if f[1] > 1 else ""})</span>'
                  f'<input type="number" min="0" value="0" inputmode="numeric" data-fus="{i}"></label>' for i, f in enumerate(FUSIBLES))
    lignes = "".join(
        f"<tr><td>{b[0]}</td><td>{b[1]}</td><td class=\"t-mono\">{b[2]}</td><td class=\"t-mono\">{b[3]}</td><td class=\"t-mono\">{b[2] + 5 * b[3]}</td>"
        f"<td class=\"t-mono\">{-(-b[2] // 1)}</td><td class=\"t-mono\">{-(-(b[2] + 5 * b[3]) // 5)}</td></tr>" for b in BATIMENTS)
    decs = "".join(f"<tr><td>Décodeur {d[0].lower()}</td><td class=\"t-mono\">−{d[1]}</td><td class=\"t-mono\">12 s</td><td class=\"t-mono\">{prix(d[2])}</td></tr>" for d in DECODEURS)
    fusl = "".join(f"<tr><td>Fusible {f[0].lower()}</td><td class=\"t-mono\">+{f[1]}</td><td class=\"t-mono\">{prix(f[2])}</td></tr>" for f in FUSIBLES)
    corps = tete_page(nav, "Calculateur de décodeurs", "Décodeurs",
                      "Chaque bâtiment a des points de défense, chaque fusible en ajoute, chaque décodeur en retire. Choisis le bâtiment et ses fusibles : tu vois combien de décodeurs il faut.") + f'''    <div class="wrap calc">
      <section class="calc__main">
        <label class="calc__champ"><span>Bâtiment</span><select id="de-bat">{options}</select></label>
        <div class="calc__champs calc__champs--3">{fus}</div>
        <div class="calc__cases">
          <label><input type="checkbox" id="de-colonie"> Bonus de défense de la colonie (+3)</label>
          <button type="button" class="chip" id="de-plein">Tout en fusibles légendaires</button>
        </div>
        <p class="t-small muted" id="de-slots"></p>
      </section>
      <aside class="calc__res" aria-live="polite">
        <p class="t-small muted">Défense à casser</p>
        <p class="calc__gros t-mono" id="de-def">0 point</p>
        <ul class="calc__decs" id="de-res"></ul>
      </aside>
    </div>
    <div class="wrap calc__plus">
      <section class="calc__large">
        <h2>Tous les bâtiments</h2>
        <p class="muted">« Plein » = un fusible légendaire (5 points) dans chaque emplacement. On ne voit pas les fusibles de dehors : prévois le pire.</p>
        <div class="calc__defile"><table class="calc__table"><thead><tr><th scope="col">Bâtiment</th><th scope="col">Type</th><th scope="col">Base</th><th scope="col">Emplacements</th><th scope="col">Plein</th><th scope="col">Décodeurs peu communs, vide</th><th scope="col">Décodeurs légendaires, plein</th></tr></thead><tbody>{lignes}</tbody></table></div>
      </section>
      <section>
        <h2>Décodeurs</h2>
        <table class="calc__table"><thead><tr><th scope="col">Décodeur</th><th scope="col">Défense</th><th scope="col">Temps</th><th scope="col">Valeur</th></tr></thead><tbody>{decs}</tbody></table>
        <p class="t-small muted">Les décodeurs se troquent à la porte suspecte : la valeur est celle du jeu, pas un prix de boutique.</p>
      </section>
      <section>
        <h2>Fusibles</h2>
        <table class="calc__table"><thead><tr><th scope="col">Fusible</th><th scope="col">Défense</th><th scope="col">Prix</th></tr></thead><tbody>{fusl}</tbody></table>
        <p class="t-small muted">Le bâtiment s'ouvre quand sa défense tombe à zéro (lecture de ROB RUN Status, pas encore mesurée en jeu). Le propriétaire peut réparer et te refermer la porte.</p>
      </section>
    </div>
''' + fin_page(liens_pied, {"calc": "decodeurs", "batiments": BATIMENTS, "fusibles": FUSIBLES, "decodeurs": DECODEURS})
    return wiki.tete(TETE, "Calculateur de décodeurs Rob Run", "Combien de décodeurs pour braquer une caravane, une petite maison ou un manoir dans Rob Run : défense de base, fusibles, temps et valeur.") + corps


def page_culture(TETE, nav, liens_pied):
    plants = "".join(f'<option value="{i}">{p[0]}</option>' for i, p in enumerate(CULTURE["plants"]))
    ups = "".join(f'<label><input type="checkbox" data-up="{i}"> {u[0]} (−{int(u[1] * 100)} %, {prix(u[2])} par table)</label>'
                  for i, u in enumerate(CULTURE["ameliorations"]))
    corps = tete_page(nav, "Calculateur de salle de culture", "Salle de culture",
                      "Un plant pousse en 1 h et donne 2 à 4 sachets de récolte, puis repousse. Règle tes tables et tes améliorations : tu vois le temps et l'argent par récolte.") + f'''    <div class="wrap calc">
      <section class="calc__main">
        <div class="calc__champs calc__champs--3">
          <label class="calc__champ"><span>Tables de culture (6 plants chacune)</span><input id="cu-tables" type="number" min="1" max="6" value="6" inputmode="numeric"></label>
          <label class="calc__champ"><span>Plants</span><select id="cu-plant">{plants}</select></label>
          <label class="calc__champ"><span>Notoriété</span><select id="cu-noto"><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option></select></label>
        </div>
        <div class="calc__cases">{ups}
          <label><input type="checkbox" id="cu-ferme"> Bonus de ferme de la colonie (50 % de chances de 1 à 2 sachets en plus)</label>
          <label><input type="checkbox" id="cu-deja"> J'ai déjà la salle et les tables</label>
        </div>
      </section>
      <aside class="calc__res" aria-live="polite">
        <p class="t-small muted">Par récolte</p>
        <p class="calc__gros t-mono" id="cu-argent">0 $</p>
        <dl class="calc__dl" id="cu-dl"></dl>
      </aside>
    </div>
    <div class="wrap calc__plus">
      <section>
        <h2>Bon à savoir</h2>
        <ul class="calc__liste">
          <li>Un plant demande 100 points de croissance, un toutes les 36 s : 1 h sans amélioration, 30 min avec les trois.</li>
          <li>Le ventilateur est la meilleure affaire : 12 % pour 25 000 $.</li>
          <li>Ramasser prend 5 s par plant. Les sachets s'empilent par 10.</li>
          <li>Un plant mûr peut aussi se vendre une fois en cargaison (30 000 $ au niveau 1), mais il disparaît.</li>
          <li>La salle de culture se braque comme les autres bâtiments et tout part au wipe.</li>
        </ul>
      </section>
      <section>
        <h2>Ce que ça coûte</h2>
        <table class="calc__table"><thead><tr><th scope="col">Élément</th><th scope="col">Prix</th><th scope="col">Déblocage</th></tr></thead><tbody>
          <tr><td>Salle de culture</td><td class="t-mono">{prix(100000)}</td><td class="t-mono">{prix(150000)}</td></tr>
          <tr><td>Table de culture</td><td class="t-mono">{prix(40000)}</td><td class="t-mono">{prix(30000)}</td></tr>
          <tr><td>Ventilateur</td><td class="t-mono">{prix(25000)}</td><td class="t-mono">{prix(100000)}</td></tr>
          <tr><td>Pompe à eau</td><td class="t-mono">{prix(70000)}</td><td class="t-mono">{prix(200000)}</td></tr>
          <tr><td>Lampe UV</td><td class="t-mono">{prix(250000)}</td><td class="t-mono">{prix(500000)}</td></tr>
        </tbody></table>
      </section>
    </div>
''' + fin_page(liens_pied, {"calc": "culture", **CULTURE})
    return wiki.tete(TETE, "Calculateur de salle de culture Rob Run", "Combien rapporte une salle de culture dans Rob Run : temps de pousse, ventilateur, pompe à eau, lampe UV, sachets de récolte et prix selon ta notoriété.") + corps


def page_conflits(TETE, nav, liens_pied):
    lignes = "".join(
        f'<article class="calc__palier"><p class="calc__palier-t">Palier {t} <span class="muted">· {PALIERS[t][0]}</span></p>'
        f'<dl class="calc__dl"><div><dt>Mise minimale</dt><dd class="t-mono">{prix(PALIERS[t][1])}</dd></div>'
        f'<div><dt>Récompense</dt><dd class="t-mono">{prix(PALIERS[t][2])}</dd></div></dl>'
        f'<p class="t-small muted">{", ".join(n for n, x in ENTREPRISES if x == t)}</p></article>' for t in (1, 2, 3))
    corps = tete_page(nav, "Conflits de clan : le minuteur", "Conflits de clan",
                      "Conflits de district chaque jour à 18 h UTC (19 h à Paris en hiver), conflits d'entreprise toutes les 4 heures. Le minuteur compte jusqu'au prochain, à ton heure.") + f'''    <div class="wrap calc calc--2">
      <section class="calc__res">
        <p class="t-small muted">Prochain conflit de district</p>
        <p class="calc__gros t-mono" id="co-district">…</p>
        <p class="muted" id="co-district-d"></p>
        <label class="calc__champ calc__champ--court"><span>Heure de début de ton district</span>
          <select id="co-depart"><option value="0">18:00 UTC</option><option value="30">18:30 UTC</option><option value="60">19:00 UTC</option><option value="90">19:30 UTC</option></select></label>
      </section>
      <section class="calc__res">
        <p class="t-small muted">Prochain conflit d'entreprise</p>
        <p class="calc__gros t-mono" id="co-entreprise">…</p>
        <p class="muted" id="co-entreprise-d"></p>
      </section>
    </div>
    <div class="wrap calc__plus">
      <section>
        <h2>Le déroulé, à ton heure</h2>
        <table class="calc__table"><thead><tr><th scope="col">Conflit</th><th scope="col">Mises</th><th scope="col">Tirage</th><th scope="col">Début</th></tr></thead><tbody id="co-table"></tbody></table>
        <ul class="calc__liste">
          <li>Les mises sont la phase d'enchères ; au tirage, les deux clans qui s'affrontent sont choisis.</li>
          <li>Un conflit dure 30 min : 7 min de préparation, 15 min de combat, 8 min de fin.</li>
          <li>Seuls les deux clans tirés y participent, et ton rang dans le clan doit être assez haut.</li>
          <li>Les districts se jouent en 12 contre 12.</li>
        </ul>
      </section>
      <section>
        <h2>Entreprises à prendre</h2>
        <p class="muted">22 entreprises de Looty Bay se prennent en conflit. Leur palier fixe la taille des équipes, la mise minimale et la récompense.</p>
        <div class="calc__paliers-e">{lignes}</div>
        <p class="t-small muted">Une entreprise contrôlée par ton clan rapporte un revenu ; la fréquence n'est pas dans les fichiers du jeu.</p>
      </section>
    </div>
''' + fin_page(liens_pied, {"calc": "conflits"})
    return wiki.tete(TETE, "Conflits de clan Rob Run : horaires et minuteur", "Quand ont lieu les conflits de clan dans Rob Run : districts chaque jour, entreprises toutes les 4 h, mises, tirage, équipes et récompenses, à ton heure.") + corps


PAGES = {"peine": page_peine, "decodeurs": page_decodeurs, "culture": page_culture, "conflits": page_conflits}


def generer(racine, TETE, nav, liens_pied, finaliser):
    for dossier, fabrique in PAGES.items():
        d = racine / dossier
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(finaliser(fabrique(TETE, nav, liens_pied), "../"), encoding="utf-8")
