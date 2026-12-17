"""Trois calculateurs : peine de prison, décodeurs, salle de culture.

Valeurs tirées de la configuration du jeu telle que publiée par ROB RUN Status (robrunstatus.com,
CC BY 4.0, config du 20/11/2026) : à créditer sur chaque page. Le calcul se fait dans assets/calculateurs.js.
"""
import json

import wiki

SOURCE = ('Valeurs de la configuration du jeu (20 novembre 2026) relevées par '
          '<a class="link" href="https://robrunstatus.com/">ROB RUN Status</a> (CC BY 4.0). '
          'Kefir peut les changer à chaque mise à jour.')

# [nom, type, défense de base, emplacements de fusibles, fiche du wiki (icône), rareté]
BATIMENTS = [
    ["Caravane", "Maison", 5, 9, "trailer", 2], ["Petite maison", "Maison", 15, 27, "small-house", 4], ["Manoir", "Maison", 30, 42, "mansion", 5],
    ["Garage automobile", "Annexe", 4, 6, "car-garage", 2], ["Grand garage automobile", "Annexe", 6, 12, "large-car-garage", 4],
    ["Ferme crypto", "Annexe", 5, 9, "", 4], ["Laboratoire de chimie", "Annexe", 3, 6, "chemical-laboratory", 4],
    ["Salle de culture", "Annexe", 5, 9, "grow-room", 4], ["Entrepôt", "Annexe", 10, 15, "warehouse", 4], ["Atelier", "Annexe", 5, 9, "workshop", 4],
    ["Clôture grillagée", "Clôture", 2, 3, "mesh-fence", 2], ["Clôture métallique", "Clôture", 5, 6, "metal-fence", 4],
    ["Clôture en béton", "Clôture", 10, 9, "concrete-fence", 5],
]
FUSIBLES = [["Peu commun", 1, 20000, "electronic-fuse-1"], ["Épique", 3, 100000, "electronic-fuse-2"], ["Légendaire", 5, 250000, "electronic-fuse-3"]]
DECODEURS = [["Peu commun", 1, 2500, "decoder-1"], ["Épique", 3, 12500, "decoder-2"], ["Légendaire", 5, 100000, "decoder-3"]]  # 12 s chacun

TATOUAGES = [1, 5, 15, 40, 60, 80, 100, 120, 140, 160, 180, 200, 240, 320, 360, 400, 440, 480, 520, 560, 600, 700, 800]
LIVRAISONS_PEINE = [  # [objet, années, prix du déblocage, fiche du wiki]
    ["AFAK", 5, 5000, "afak"], ["CB45 Mk1", 15, 15000, "cb45-mk1"], ["CB45 Mk2", 25, 30000, "cb45-mk2"],
    ["Petite armoire grillagée", 30, 40000, "small-security-cabinet"], ["CB45 Mk3", 35, 60000, "cb45-mk3"],
    ["Radio de police", 60, 25000, "police-radio-police-radio-1"], ["Disque de course", 75, 100000, "racing-rotor"],
    ["Système d'alarme", 105, 15000, "alarm-system-location-alarm-1"], ["Armoire grillagée moyenne", 140, 90000, "medium-security-cabinet"],
    ["STAR-H Mk1", 180, 100000, "star-h-mk1"], ["STAR-H Mk2", 190, 200000, "star-h-mk2"], ["STAR-H Mk3", 200, 400000, "star-h-mk3"],
    ["Plaque d'acier", 225, 100000, "steel-plate-1"], ["Radio de police (voiture)", 275, 200000, "police-radio-car-police-radio-1"],
    ["Emplacement d'établi de cargaison n° 2", 335, 15000, ""], ["Fiche de cargaison", 410, 50000, "cargo-sheet-1"],
    ["Grande armoire grillagée", 500, 130000, "large-security-cabinet"], ["DRM-14 Mk1", 950, 200000, "drm-14-mk1"],
    ["DRM-14 Mk2", 975, 400000, "drm-14-mk2"], ["DRM-14 Mk3", 1000, 800000, "drm-14-mk3"],
]

CULTURE = {
    "secondes": 3600,  # 100 points de croissance, un toutes les 36 s
    "ameliorations": [["Ventilateur", 0.12, 25000, "fan"], ["Pompe à eau", 0.14, 70000, "water-pump"], ["Lampe UV", 0.24, 250000, "uv-lamp"]],
    # [nom, prix du sachet par niveau de notoriété 1 à 5, plant mûr vendu en cargaison]
    "plants": [["Niveau 1", [4000, 4400, 4800, 5400, 6000], 30000, "harvest-package-1"],
               ["Niveau 2", [6000, 6600, 7200, 8100, 9000], 45000, "harvest-package-2"],
               ["Niveau 3", [8000, 8800, 9600, 10800, 12000], 60000, "harvest-package-3"]],
    "salle": 100000, "table": 40000,
}

def prix(n):
    return wiki.prix(n)


OBJETS = {}


def objet(slug):
    """(icône, rareté) d'une fiche du wiki, d'après les données MetaForge."""
    if not OBJETS:
        for o in json.loads((wiki.RACINE / "data/mf-objets.json").read_text(encoding="utf-8"))["items"]:
            OBJETS[o["slug"]] = (o.get("icon") or "", o.get("rarity") or 1)
    return OBJETS.get(slug, ("", 1))


def tuile(slug, taille=40):
    icone, r = objet(slug)
    img = f'<img src="../img/objets/{icone}.webp" width="{taille}" height="{taille}" alt="" loading="lazy">' if icone else ""
    return f'<span class="tile tile--r{r}">{img}</span>'


def ligne(slug, nom, sous, valeur):
    """Une ligne illustrée : icône, nom et détail, valeur à droite ; lien vers la fiche si elle existe."""
    corps = f'{tuile(slug)}<span class="ob__t"><b>{nom}</b><span>{sous}</span></span><span class="ob__v t-mono">{valeur}</span>'
    return f'<a class="ob" href="../wiki/{slug}.html">{corps}</a>' if slug else f'<div class="ob">{corps}</div>'


def pas(attrs, valeur, mini, maxi=""):
    """Champ numérique avec boutons − et + (les flèches du navigateur sont masquées)."""
    m = f' max="{maxi}"' if maxi != "" else ""
    return (f'<span class="pas"><button type="button" data-pas="-1" aria-label="Moins">−</button>'
            f'<input type="number" min="{mini}"{m} value="{valeur}" inputmode="numeric" {attrs}>'
            f'<button type="button" data-pas="1" aria-label="Plus">+</button></span>')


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
    livr = "".join(ligne(sl, n, f"Déblocage {prix(p)}", f"{a} ans") for n, a, p, sl in LIVRAISONS_PEINE)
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
        <p class="muted">Peine totale qu'il faut avant de pouvoir les débloquer au marché noir. Le prix s'ajoute.</p>
        <div class="obs">{livr}</div>
      </section>
    </div>
''' + fin_page(liens_pied, {"calc": "peine", "tatouages": TATOUAGES, "livraisons": LIVRAISONS_PEINE})
    return wiki.tete(TETE, "Calculateur de peine de prison Rob Run", "Combien d'années de prison tu prends au wipe de Rob Run : 1 an pour 500 000 $, 40 ans maximum, VIP et dette de Lenny, paliers de tatouage et livraisons débloquées.") + corps


def page_decodeurs(TETE, nav, liens_pied):
    options = "".join(f'<option value="{i}">{b[0]}</option>' for i, b in enumerate(BATIMENTS))
    choix = "".join(f'<button type="button" class="pick" data-v="{i}" aria-pressed="false">{tuile(b[4], 56)}'
                    f'<span class="pick__t"><b>{b[0]}</b><span>{b[2]} pts · {b[3]} empl.</span></span></button>' for i, b in enumerate(BATIMENTS))
    fus = "".join(f'<label class="calc__champ"><span class="calc__lib">{tuile(f[3], 28)}Fusibles {f[0].lower()}s (+{f[1]})</span>'
                  f'{pas(f"data-fus={chr(34)}{i}{chr(34)} aria-label={chr(34)}Fusibles {f[0].lower()}s{chr(34)}", 0, 0)}</label>' for i, f in enumerate(FUSIBLES))
    decs = "".join(ligne(d[3], f"Décodeur {d[0].lower()}", f"−{d[1]} défense · 12 s", prix(d[2])) for d in DECODEURS)
    fusl = "".join(ligne(f[3], f"Fusible {f[0].lower()}", f"+{f[1]} défense", prix(f[2])) for f in FUSIBLES)
    corps = tete_page(nav, "Calculateur de décodeurs", "Décodeurs",
                      "Chaque bâtiment a des points de défense, chaque fusible en ajoute, chaque décodeur en retire. Choisis le bâtiment et ses fusibles : tu vois combien de décodeurs il faut.") + f'''    <div class="wrap calc">
      <section class="calc__main">
        <select id="de-bat" class="sr-only" aria-label="Bâtiment">{options}</select>
        <div class="picks" data-pour="de-bat" role="group" aria-label="Bâtiment">{choix}</div>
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
        <div class="obs obs--res" id="de-res"></div>
      </aside>
    </div>
    <div class="wrap calc__plus">
      <section>
        <h2>Décodeurs</h2>
        <div class="obs">{decs}</div>
        <p class="t-small muted">Ils se troquent à la porte suspecte : la valeur est celle du jeu, pas un prix de boutique.</p>
      </section>
      <section>
        <h2>Fusibles</h2>
        <div class="obs">{fusl}</div>
        <p class="t-small muted">On ne voit pas les fusibles de dehors : prévois le pire. Le bâtiment s'ouvre quand sa défense tombe à zéro (lecture de ROB RUN Status, pas encore mesurée en jeu).</p>
      </section>
    </div>
''' + fin_page(liens_pied, {"calc": "decodeurs", "batiments": BATIMENTS, "fusibles": FUSIBLES,
                              "decodeurs": [d + list(objet(d[3])) for d in DECODEURS]})
    return wiki.tete(TETE, "Calculateur de décodeurs Rob Run", "Combien de décodeurs pour braquer une caravane, une petite maison ou un manoir dans Rob Run : défense de base, fusibles, temps et valeur.") + corps


def page_culture(TETE, nav, liens_pied):
    plants = "".join(f'<option value="{i}">{p[0]}</option>' for i, p in enumerate(CULTURE["plants"]))
    choixp = "".join(f'<button type="button" class="pick" data-v="{i}" aria-pressed="false">{tuile(p[3], 48)}'
                     f'<span class="pick__t"><b>{p[0]}</b><span>{prix(p[1][0])} le sachet</span></span></button>' for i, p in enumerate(CULTURE["plants"]))
    notos = "".join(f'<button type="button" class="chip" data-v="{n}" aria-pressed="false">Niveau {n}</button>' for n in range(1, 6))
    ups = "".join(f'<label class="pick pick--case"><input type="checkbox" data-up="{i}" class="sr-only">{tuile(u[3], 48)}'
                  f'<span class="pick__t"><b>{u[0]}</b><span>−{int(u[1] * 100)} % · {prix(u[2])} par table</span></span></label>'
                  for i, u in enumerate(CULTURE["ameliorations"]))
    couts = "".join(ligne(sl, n, f"Déblocage {prix(d)}", prix(pr)) for n, pr, d, sl in [
        ("Salle de culture", 100000, 150000, "grow-room"), ("Table de culture", 40000, 30000, "grow-table"),
        ("Ventilateur", 25000, 100000, "fan"), ("Pompe à eau", 70000, 200000, "water-pump"), ("Lampe UV", 250000, 500000, "uv-lamp")])
    corps = tete_page(nav, "Calculateur de salle de culture", "Salle de culture",
                      "Un plant pousse en 1 h et donne 2 à 4 sachets de récolte, puis repousse. Règle tes tables et tes améliorations : tu vois le temps et l'argent par récolte.") + f'''    <div class="wrap calc">
      <section class="calc__main">
        <label class="calc__champ calc__champ--court"><span>Tables de culture (6 plants chacune)</span>{pas('id="cu-tables"', 6, 1, 6)}</label>
        <div><p class="calc__titre">Plants</p>
          <select id="cu-plant" class="sr-only" aria-label="Plants">{plants}</select>
          <div class="picks picks--3" data-pour="cu-plant" role="group" aria-label="Plants">{choixp}</div></div>
        <div><p class="calc__titre">Améliorations sur chaque table</p>
          <div class="picks picks--3">{ups}</div></div>
        <div><p class="calc__titre">Ta notoriété</p>
          <select id="cu-noto" class="sr-only" aria-label="Notoriété"><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option></select>
          <div class="chips chips--wrap" data-pour="cu-noto" role="group" aria-label="Notoriété">{notos}</div></div>
        <div class="calc__cases">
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
        <div class="obs">{couts}</div>
      </section>
    </div>
''' + fin_page(liens_pied, {"calc": "culture", **CULTURE})
    return wiki.tete(TETE, "Calculateur de salle de culture Rob Run", "Combien rapporte une salle de culture dans Rob Run : temps de pousse, ventilateur, pompe à eau, lampe UV, sachets de récolte et prix selon ta notoriété.") + corps


PAGES = {"peine": page_peine, "decodeurs": page_decodeurs, "culture": page_culture}


def generer(racine, TETE, nav, liens_pied, finaliser):
    for dossier, fabrique in PAGES.items():
        d = racine / dossier
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(finaliser(fabrique(TETE, nav, liens_pied), "../"), encoding="utf-8")
