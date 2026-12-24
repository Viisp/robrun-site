"""Publicités Google AdSense, éteintes tant que data/pubs.json est vide.

data/pubs.json :
  client : l'identifiant de l'éditeur (« ca-pub-… », public). Seul, il suffit pour la validation du site par Google :
           le script est chargé, ads.txt est créé, aucun emplacement n'est affiché.
  milieu : numéro du bloc d'annonces placé au milieu des guides.
  fin    : numéro du bloc d'annonces placé en bas des guides et des fiches.

Jamais de pub ni de script sur la roulette (jeu de casino avec un prix), le direct et la page 404.
Les emplacements sont signalés « Publicité » et leur hauteur est réservée pour que la page ne saute pas.
"""
import json
import re

SANS_SCRIPT = {"roulette", "live", "404.html"}
SANS_EMPLACEMENT = {"index.html", "carte", "confidentialite", "patch-notes"}


def reglages(racine):
    f = racine / "data/pubs.json"
    r = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    client = r.get("client", "").strip()
    if client and not re.fullmatch(r"ca-pub-\d{16}", client):
        raise SystemExit(f"pubs : « {client} » n'est pas un identifiant ca-pub-… à 16 chiffres")
    for k in ("milieu", "fin"):
        if r.get(k) and not re.fullmatch(r"\d{6,14}", r[k]):
            raise SystemExit(f"pubs : le bloc « {k} » doit être un numéro")
    return {"client": client, "milieu": r.get("milieu", ""), "fin": r.get("fin", "")}


def _emplacement(r, ou):
    if not r[ou]:
        return ""
    return (f'<!--PUB--><aside class="encart encart--{ou}" aria-label="Publicité"><p class="encart__t">Publicité</p>'
            f'<ins class="adsbygoogle" data-ad-client="{r["client"]}" data-ad-slot="{r[ou]}" data-ad-format="auto" data-full-width-responsive="true"></ins></aside><!--/PUB-->')


def poser(s, rel, r, version):
    """Retire les anciennes pubs de la page puis pose celles du réglage."""
    s = re.sub(r"\n?<!--PUB-->.*?<!--/PUB-->", "", s, flags=re.S)
    dossier = rel.split("/")[0]
    if not r["client"] or dossier in SANS_SCRIPT:
        return s
    p = "../" if "/" in rel else ""
    s = s.replace("</head>", f'''
<!--PUB--><meta name="google-adsense-account" content="{r["client"]}">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={r["client"]}" crossorigin="anonymous" onerror="window.rrBloque=1"></script>
<script src="{p}assets/soutien.js?v={version}" defer{" data-message" if r["milieu"] or r["fin"] else ""}></script><!--/PUB--></head>''', 1)
    if dossier in SANS_EMPLACEMENT:
        return s
    if dossier == "guides":
        fins = [m.end() for m in re.finditer(r"</section>", s[: s.find('<p class="guide-source">')])]
        if len(fins) >= 5:  # au milieu, jamais dans un guide trop court
            i = fins[len(fins) // 2 - 1]
            s = s[:i] + _emplacement(r, "milieu") + s[i:]
        return s.replace('<nav class="pager"', _emplacement(r, "fin") + '<nav class="pager"', 1)
    return s.replace('<p class="wiki-credit"', _emplacement(r, "fin") + '<p class="wiki-credit"', 1)


def ads_txt(racine, r):
    f = racine / "ads.txt"
    if r["client"]:
        f.write_text(f'google.com, {r["client"][3:]}, DIRECT, f08c47fec0942fa0\n', encoding="utf-8")
    elif f.exists():
        f.unlink()


def confidentialite(r):
    """(phrase sur la pub, section de la page Confidentialité) selon que les pubs sont allumées ou non."""
    if not r["client"]:
        return "Rien n'est vendu et tu ne recevras pas de publicité.", ""
    return ("Rien n'est vendu, ton compte ne sert pas à la publicité et tu ne recevras pas de publicité par e-mail.",
            '''<h2>Les publicités</h2>
        <p>Le site utilise Google AdSense pour afficher quelques publicités, sauf sur la roulette. Google et ses partenaires peuvent utiliser des cookies et ton adresse IP pour les afficher, les mesurer et, si tu l'acceptes, les adapter à tes centres d'intérêt. En Europe, une fenêtre te demande ton choix avant. <a class="link" href="https://policies.google.com/technologies/partner-sites?hl=fr">Comment Google utilise ces données</a>.</p>
        <p><button type="button" class="btn btn--secondary" data-choix-pub>Changer mon choix</button></p>
        <p>Si tu bloques les publicités, le site marche pareil. Un petit message s'affiche, tu peux le fermer et il ne revient pas avant un mois. Ce choix reste dans ton navigateur.</p>
        ''')
