"""La grande carte que Discord affiche quand on colle un lien du site : titre, phrase, image et boutons.

Format « component embed » de Discord : https://docs.discord.com/developers/link-previews/component-embeds
Un seul conteneur, 3 000 octets au plus. Si Discord ne la prend pas, il retombe sur les balises de partage habituelles."""
import html
import json
import re

BASE = "https://robrun-exe.fr/"
INVITATION = "https://discord.gg/Tfgf46ymF5"
OR = 0xE0A526
LIMITE = 3000
# dossier -> (le bouton de la page, un bouton vers la suite logique)
BOUTONS = {
    "guides": ("Lire le guide", ("Tous les guides", "#guides")),
    "wiki": ("Voir l'objet", ("Chercher un objet", "wiki/")),
    "batiments": ("Voir le bâtiment", ("Voir la carte", "carte/")),
    "carte": ("Ouvrir la carte", ("Les bâtiments", "batiments/")),
    "collections": ("Voir les collections", ("Chercher un objet", "wiki/")),
    "revente": ("Calculer ma revente", ("Chercher un objet", "wiki/")),
    "livraisons": ("Préparer mes livraisons", ("Voir la carte", "carte/")),
    "planificateur": ("Préparer un braquage", ("Voir la carte", "carte/")),
    "duel": ("Comparer deux armes", ("Toutes les armes", "wiki/")),
    "viseurs": ("Créer mon viseur", ("Toutes les armes", "wiki/armes.html")),
    "decodeurs": ("Ouvrir le calculateur", ("Tous les guides", "#guides")),
    "peine": ("Calculer ma peine", ("Tous les guides", "#guides")),
    "wipe": ("Voir les dates", ("Tous les guides", "#guides")),
    "patch-notes": ("Lire les patch notes", ("Tous les guides", "#guides")),
    "debuter": ("Débuter", ("Tous les guides", "#guides")),
    "jeu-en-images": ("Voir les images", ("Débuter", "debuter/")),
    "live": ("Regarder le live", ("Tous les guides", "#guides")),
    "roulette": ("Jouer", ("Tous les guides", "#guides")),
}
ACCUEIL = ("Lire les guides", ("Voir la carte", "carte/"))
INDEX = {"wiki/index.html": "Chercher un objet", "batiments/index.html": "Voir les bâtiments"}
RIEN = {"404.html", "confidentialite/index.html"}


def propre(texte):
    """Discord lit du Markdown : les signes du texte doivent rester des signes."""
    return re.sub(r"([\\*_~`|\[\]<>])", r"\\\1", texte)


def carte(s, rel, url):
    """Le bloc à mettre dans la page, ou rien."""
    if rel in RIEN:
        return ""

    def meta(nom):
        m = re.search(r'<meta property="og:' + nom + r'" content="([^"]*)"', s)
        return html.unescape(m[1]) if m else ""
    titre, phrase, image = meta("title"), meta("description"), meta("image")
    if not titre or not image.startswith(BASE):
        return ""
    bouton, (suite, vers) = BOUTONS.get(rel.split("/")[0], ACCUEIL)
    bouton = INDEX.get(rel, bouton)
    lien = lambda nom, ou: {"type": 2, "style": 5, "label": nom, "url": ou}
    boutons = [lien(bouton, url + ("#guides" if rel == "index.html" else ""))]
    if BASE + vers != url:
        boutons.append(lien(suite, BASE + vers))
    boutons.append(lien("Rejoindre le Discord", INVITATION))
    blocs = [{"type": 10, "content": f"### [{propre(titre)}]({url})\n{propre(phrase)}"},
             {"type": 12, "items": [{"media": {"url": image}, "description": titre}]}]
    if "metaforge.app" in s[s.find("<main"):s.find("</main>")]:  # leurs données : leur nom et leur lien suivent partout
        blocs.append({"type": 10, "content": "-# Données : [MetaForge](https://metaforge.app/rob-run)"})
    blocs.append({"type": 1, "components": boutons})
    corps = json.dumps({"component": {"type": 17, "accent_color": OR, "components": blocs}}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if len(corps.encode()) > LIMITE:
        raise ValueError(f"{rel} : carte Discord trop lourde ({len(corps.encode())} octets)")
    return f'\n<script id="discord:component-embed" type="application/json">{corps}</script>'
