"""Images de partage (aperçu Discord / X) : une par objet, une par calculateur.

Fond sombre du site, tuile de rareté avec l'icône du jeu, nom et variante, prix au receleur.
Sortie : img/partage/<nom>.jpg (1200x630). Ne refait que les images absentes ou plus anciennes que les données.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FOND, ENCRE, GRIS, ACCENT = (23, 21, 19), (241, 236, 228), (163, 157, 148), (232, 174, 46)
RAR = {1: (143, 138, 130), 2: (111, 191, 74), 3: (74, 143, 214), 4: (176, 106, 217), 5: (217, 178, 53), 6: (212, 85, 63)}
POLICES = Path("C:/Windows/Fonts")
W, H = 1200, 630


def police(gras, taille):
    for nom in (("segoeuib.ttf", "arialbd.ttf") if gras else ("segoeui.ttf", "arial.ttf")):
        f = POLICES / nom
        if f.exists():
            return ImageFont.truetype(str(f), taille)
    return ImageFont.load_default(taille)


def lignes(d, texte, f, largeur):
    mots, out, cur = texte.split(), [], ""
    for m in mots:
        t = f"{cur} {m}".strip()
        if d.textlength(t, font=f) <= largeur:
            cur = t
        else:
            out.append(cur)
            cur = m
    out.append(cur)
    return out


def carte(racine, sortie, icones, rarete, titre, sous, bas):
    im = Image.new("RGB", (W, H), FOND)
    d = ImageDraw.Draw(im)
    rc = RAR.get(rarete, RAR[1])
    # tuile de rareté
    x0, y0, x1, y1 = 64, 105, 564, 525
    for i in range(y1 - y0):
        a = max(0, (i - (y1 - y0) * 0.3) / ((y1 - y0) * 0.7)) * 0.22
        c = tuple(round(29 + (rc[k] - 29) * a) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)
    d.rectangle([x0, y1 - 6, x1, y1], fill=rc)
    n = len(icones)
    for j, ic in enumerate(icones):
        src = Image.open(racine / "img/objets" / f"{ic}.webp").convert("RGBA")
        k = min((x1 - x0 - 60) / n / src.width, (y1 - y0 - 80) / src.height, 3)
        src = src.resize((round(src.width * k), round(src.height * k)), Image.LANCZOS)
        cx = x0 + (x1 - x0) * (j + 0.5) / n
        im.paste(src, (round(cx - src.width / 2), round((y0 + y1 - 6) / 2 - src.height / 2)), src)
    # textes
    tx, lw = 620, W - 620 - 64
    d.text((tx, 105), "RobRun.exe", font=police(True, 30), fill=ACCENT)
    y = 165
    ft = police(True, 64 if len(titre) < 22 else 52)
    for l in lignes(d, titre, ft, lw)[:3]:
        d.text((tx, y), l, font=ft, fill=ENCRE)
        y += ft.size + 10
    if sous:
        fs = police(False, 34)
        for l in lignes(d, sous, fs, lw)[:2]:
            d.text((tx, y + 6), l, font=fs, fill=GRIS)
            y += fs.size + 8
    if bas:
        d.text((tx, 470), bas, font=police(True, 38), fill=ENCRE)
    d.text((tx, 530), "robrun-exe.fr", font=police(False, 26), fill=GRIS)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    im.save(sortie, "JPEG", quality=84, optimize=True, progressive=True)


def tout(racine, objets, rarete_fr, prix):
    racine = Path(racine)
    dossier = racine / "img/partage"
    donnees = (racine / "data/mf-objets.json").stat().st_mtime
    faits = 0
    for o in objets:
        f = dossier / f'{o["slug"]}.jpg'
        if f.exists() and (not POLICES.exists() or f.stat().st_mtime > max(donnees, Path(__file__).stat().st_mtime)):  # le robot (Linux, sans ces polices) ne refait pas une image du PC
            continue
        rf = rarete_fr.get(o.get("rarity") or 1, "")
        sous = o["variante"] if rf in o["variante"] else " · ".join(x for x in (rf, o["variante"]) if x)
        carte(racine, f, [o["icon"]], o.get("rarity") or 1, o["name"], sous,
              f'Revente {prix(o["sell"])}' if o.get("sell") else "")
        faits += 1
    for nom, icones, r, titre, sous in CALCULS:
        f = dossier / f"{nom}.jpg"
        if not f.exists() or (POLICES.exists() and f.stat().st_mtime < Path(__file__).stat().st_mtime):
            carte(racine, f, icones, r, titre, sous, "")
            faits += 1
    return faits


CALCULS = [
    ("peine", ["cash_1"], 5, "Calculateur de peine de prison", "Tes années de prison au wipe, la dette de Lenny"),
    ("decodeurs", ["decoder_3", "decoder_1"], 5, "Calculateur de décodeurs", "Combien de décodeurs pour chaque bâtiment"),
    ("revente", ["cash_1", "watch_4"], 4, "Calculateur de revente", "Ce que le receleur te paie, selon ta notoriété"),
    ("mon-wipe", ["watch_5", "blade_5"], 5, "Mon wipe", "Ton serveur, tes collections et tes livraisons"),
    ("duel", ["jp7_m1", "kl545_m1"], 4, "Duel d'armes", "Laquelle met à terre la première, selon la distance"),
    ("live", ["action_camera_3_full"], 4, "Le live Rob Run de Viisp", "Braquages et wipes en direct, avec le chat"),
    ("livraisons", ["cargo_manifest_2_cumulative"], 4, "Planificateur de livraisons", "L'arbre complet, coûts et peine requise"),
]
