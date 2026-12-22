"""Kit pour X (@RobRun_exe) : textes et images prêts à publier à la main.

python outils/x_kit.py notes      -> un tweet + une image par patch note (les plus récentes d'abord)
python outils/x_kit.py objets [n] -> n cartes « Objet du jour » (10 par défaut), avec leur texte
Sortie : x-kit/ (non versionné).
"""
import html
import json
import re
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).parent))
import build  # noqa: E402
import wiki  # noqa: E402

SORTIE = RACINE / "x-kit"
W, H = 1600, 900
FOND, SURFACE, ENCRE, GRIS, ACCENT = (23, 21, 19), (34, 31, 27), (243, 239, 232), (154, 147, 137), (224, 165, 38)
RARE = {1: (143, 138, 130), 2: (111, 191, 74), 3: (74, 143, 214), 4: (176, 106, 217), 5: (217, 178, 53), 6: (212, 85, 63)}
SITE = "https://robrun-exe.fr/"


POLICE = Path("C:/Windows/Fonts/bahnschrift.ttf")


def police(taille, gras=False):
    f = ImageFont.truetype(str(POLICE), taille)
    try:
        f.set_variation_by_name("SemiBold" if gras else "Regular")
    except Exception:
        pass
    return f


def corps(taille):
    return ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", taille)


def lignes(d, txt, f, largeur):
    sortie = []
    for para in txt.split("\n"):
        mots, cour = para.split(), ""
        for m in mots:
            essai = (cour + " " + m).strip()
            if d.textlength(essai, font=f) <= largeur:
                cour = essai
            else:
                sortie.append(cour)
                cour = m
        sortie.append(cour)
    return sortie


def pied(im, d):
    logo = Image.open(RACINE / "img/masque.png").convert("RGBA")
    logo = logo.resize((96, int(96 * logo.height / logo.width)))
    im.paste(logo, (96, H - 96 - logo.height // 2), logo)
    d.text((208, H - 96), "robrun-exe.fr", font=police(30, True), fill=ENCRE, anchor="lm")
    d.text((W - 96, H - 96), "Le guide Rob Run en français", font=police(26), fill=GRIS, anchor="rm")


def texte_html(h):
    h = re.sub(r"<li>", "\n• ", h)
    h = re.sub(r"</(p|h2|h3|ul)>", "\n", h)
    t = html.unescape(re.sub(r"<[^>]+>", "", h))
    return [l.strip() for l in t.split("\n") if l.strip()]


# ---------- patch notes ----------

def carte_note(n, chemin):
    fond = Image.open(RACINE / "img/s-carte.jpg").convert("RGB").resize((W, int(W * 9 / 16))).crop((0, 0, W, H))
    fond = fond.filter(ImageFilter.GaussianBlur(6))
    voile = Image.new("RGB", (W, H), FOND)
    im = Image.blend(fond, voile, 0.86)
    d = ImageDraw.Draw(im)
    d.text((96, 96), f"Mise à jour · {build.date_fr(n['date'])}", font=police(30), fill=ACCENT)
    y = 150
    for l in lignes(d, n["titre"], police(84, True), W - 192)[:2]:
        d.text((96, y), l, font=police(84, True), fill=ENCRE)
        y += 96
    y += 24
    puces = [l for l in texte_html(n["html"]) if l.startswith("•")][:4] or texte_html(n["html"])[:3]
    f = corps(34)
    for p in puces:
        ls = lignes(d, p.lstrip("• "), f, W - 260)
        if len(ls) > 2:
            ls = ls[:2]
            while d.textlength(ls[1] + " …", font=f) > W - 260:
                ls[1] = ls[1].rsplit(" ", 1)[0]
            ls[1] = ls[1].rstrip(",;:") + " …"
        for i, l in enumerate(ls):
            if i == 0:
                d.ellipse((100, y + 18, 112, y + 30), fill=ACCENT)
            d.text((136, y), l, font=f, fill=ENCRE)
            y += 46
        y += 14
        if y > H - 220:
            break
    pied(im, d)
    im.save(chemin, quality=92)


def tweet_note(n):
    lien = f"{SITE}patch-notes/#maj-{n['gid']}"
    def court(p, m=90):
        p = re.split(r"(?<=[.!?])\s", p)[0]
        return p if len(p) <= m else p[:m].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    puces = [court(l.lstrip("• ")) for l in texte_html(n["html"]) if l.startswith("•")]
    tete = f"Rob Run, mise à jour du {build.date_fr(n['date'])} : {n['titre']}\n\n"
    garde = []
    for p in puces:
        essai = tete + "".join(f"• {x}\n" for x in garde + [p]) + "\nEn français : " + "x" * 23
        if len(essai) > 280:
            break
        garde.append(p)
    return tete + "".join(f"• {x}\n" for x in garde) + f"\nEn français : {lien}"


def notes(nb=3):
    d = SORTIE / "patch-notes"
    d.mkdir(parents=True, exist_ok=True)
    for n in build.notes()[:nb]:
        carte_note(n, d / f"{n['gid']}.jpg")
        (d / f"{n['gid']}.txt").write_text(tweet_note(n), encoding="utf-8")
        print("patch note :", n["titre"])


# ---------- objet du jour ----------

CHOIX = ["mini-drill", "master-key", "lockpick", "drill", "glass-cutter", "code-tablet-1", "usb-hacking-tool-1",
         "action-camera-1", "evidence", "decoder-1", "romanov-r8", "police-radio-police-radio-1", "electronic-fuse-1", "deposit-box-keys-1"]


def carte_objet(o, livr, chemin):
    r = o.get("rarity") or 1
    im = Image.new("RGB", (W, H), FOND)
    d = ImageDraw.Draw(im)
    # tuile de l'objet, comme dans l'inventaire du jeu
    x0, y0, cote = 96, 120, 560
    tuile = Image.new("RGB", (cote, cote), (29, 26, 23))
    grad = Image.new("RGB", (cote, cote), RARE[r])
    masque = Image.linear_gradient("L").resize((cote, cote)).point(lambda v: int(v * 0.22))
    tuile = Image.composite(grad, tuile, masque)
    im.paste(tuile, (x0, y0))
    d.rounded_rectangle((x0, y0, x0 + cote, y0 + cote), 24, outline=(60, 56, 51), width=2)
    d.rectangle((x0 + 2, y0 + cote - 10, x0 + cote - 2, y0 + cote - 2), fill=RARE[r])
    icone = Image.open(RACINE / f"img/objets/{o['icon']}.webp").convert("RGBA")
    k = 420 / max(icone.size)
    icone = icone.resize((round(icone.width * k), round(icone.height * k)), Image.LANCZOS)
    im.paste(icone, (x0 + (cote - icone.width) // 2, y0 + (cote - icone.height) // 2 - 6), icone)
    # texte
    x = 760
    d.text((x, 124), "Objet du jour", font=police(30), fill=ACCENT)
    y = 172
    for l in lignes(d, o["name"], police(80, True), W - x - 96)[:2]:
        d.text((x, y), l, font=police(80, True), fill=ENCRE)
        y += 90
    sous = f"{wiki.RARETES.get(r, '')} · {wiki.TYPES.get(o['type'], o['type'] or '')}"
    d.text((x, y + 4), sous, font=police(32), fill=RARE[r])
    y += 72
    desc = re.sub(r"<[^>]+>", "", wiki.description(o))
    for l in lignes(d, html.unescape(desc), corps(32), W - x - 96)[:4]:
        d.text((x, y), l, font=corps(32), fill=ENCRE)
        y += 44
    n = next((n for n in livr["nodes"] if livr["items"].get(n["item"], {}).get("icon") == o["icon"]), None)
    faits = [("Revente", wiki.prix(o["sell"]))]
    if n:
        faits += [("Déblocage", wiki.prix(n["cost"])), ("Marché noir", wiki.prix(n["buy"]))]
    elif o["buy"]:
        faits.append(("Achat", wiki.prix(o["buy"])))
    y = 560
    bx = x
    for lbl, val in faits:
        w = 230
        d.rounded_rectangle((bx, y, bx + w, y + 110), 16, fill=SURFACE)
        d.text((bx + 22, y + 22), lbl, font=police(24), fill=GRIS)
        d.text((bx + 22, y + 56), val.replace("\u00a0", " "), font=police(36, True), fill=ENCRE)
        bx += w + 16
    pied(im, d)
    im.save(chemin, quality=92)
    return n


def tweet_objet(o, n):
    import discord_objet
    desc = html.unescape(re.sub(r"<[^>]+>", "", wiki.description(o)))
    type_ = wiki.TYPES.get(o["type"], o["type"] or "")
    nom = o["name"]
    t = f"Objet du jour : {nom}" + (f" ({type_.lower()})" if type_ and type_.lower() not in nom.lower() else "")
    s = discord_objet.sert(o)
    t += f"\n\nÀ quoi il sert : {s}" if s else f"\n\n{desc}"  # la phrase simple remplace la description du jeu
    u = discord_objet.utilite(o)
    fin = f"\n\nDéblocage : {wiki.prix(n['cost'])} (livraisons), puis marché noir" if n else ""

    def assembler(u):
        return (t + ("\n\n" + "\n".join(u) if u else "") + fin).replace("\u00a0", " ")
    while u and len(assembler(u)) > 280:  # trop long : on retire des stats avant de couper la phrase
        u = u[:-1]
    t = assembler(u)
    # pas de lien dans le tweet (X le montre beaucoup moins) : il va en r\u00e9ponse, voir lien_objet
    trop = len(t) - 280
    if trop > 0:  # description raccourcie \u00e0 la derni\u00e8re phrase (ou au dernier mot) qui tient
        d = desc.replace("\u00a0", " ")
        garde = d[:max(0, len(d) - trop - 1)]
        fins = [m.end(1) for m in re.finditer(r"([.!?])(\s|$)", garde)]
        coupe = garde[:fins[-1]] if fins else garde.rsplit(" ", 1)[0] + "\u2026"
        t = t.replace(d, coupe, 1)
    return t


def lien_objet(o):
    """À poster en réponse au tweet de l'objet du jour."""
    return f"La fiche complète : {SITE}wiki/{o['slug']}.html"


def objets(nb=10):
    objets_, _, livr = wiki.charger()
    par = {o["slug"]: o for o in objets_}
    d = SORTIE / "objet-du-jour"
    d.mkdir(parents=True, exist_ok=True)
    for i, slug in enumerate([s for s in CHOIX if s in par][:nb], 1):
        o = par[slug]
        n = carte_objet(o, livr, d / f"{i:02d}-{slug}.jpg")
        (d / f"{i:02d}-{slug}.txt").write_text(tweet_objet(o, n) + "\n\n--- en réponse ---\n" + lien_objet(o), encoding="utf-8")
        print("objet :", o["name"])


def cartes_du_jour(nb=45):
    """Cartes « Objet du jour » des nb prochains jours dans x/ (publié), pour le tweet que poste le bot.
    Même objet que le bot et Discord : bot_flux / discord_objet.candidats()[jour % n]. À relancer avant la fin."""
    import datetime
    import discord_objet
    _, _, livr = wiki.charger()
    L = discord_objet.candidats()
    d = RACINE / "x"
    d.mkdir(exist_ok=True)
    auj = datetime.date.today()
    index = d / "objets.json"  # date -> objet dessiné : une carte est refaite dès que l'objet du jour change
    deja = json.loads(index.read_text(encoding="utf-8")) if index.exists() else {}
    for vieux in d.glob("objet-*.jpg"):
        if vieux.stem[6:] < auj.isoformat():
            vieux.unlink()
    neuf, faites = {}, 0
    dessine, retirees = POLICE.exists(), 0  # le robot de GitHub (Linux) n'a pas la police : il garde les bonnes cartes, retire les fausses
    for k in range(nb):
        jour = auj + datetime.timedelta(days=k)
        chemin = d / f"objet-{jour.isoformat()}.jpg"
        o = L[jour.toordinal() % len(L)]
        if not chemin.exists() or deja.get(jour.isoformat()) != o["slug"]:
            if not dessine:  # mieux vaut pas de carte qu'une carte d'un autre objet : le PC la refera
                if chemin.exists():
                    chemin.unlink()
                    retirees += 1
                continue
            carte_objet(o, livr, chemin)
            Image.open(chemin).save(chemin, quality=82, optimize=True)
            faites += 1
        neuf[jour.isoformat()] = o["slug"]
    if neuf != deja:
        index.write_text(json.dumps(neuf, indent=1) + "\n", encoding="utf-8")
    print(nb, "cartes jusqu'au", (auj + datetime.timedelta(days=nb - 1)).isoformat(), f"({faites} refaites, {retirees} retirées)")


if __name__ == "__main__":
    wiki.RACINE = RACINE
    quoi = sys.argv[1] if len(sys.argv) > 1 else "notes"
    if quoi == "objets":
        objets(int(sys.argv[2]) if len(sys.argv) > 2 else 10)
    elif quoi == "jours":
        cartes_du_jour(int(sys.argv[2]) if len(sys.argv) > 2 else 45)
    else:
        notes()
