"""Données lues par le bot Discord RobRun.exe (hébergé à part) : il les télécharge sur robrun-exe.fr.

data/bot-objets.json      : la liste des objets du jour, dans l'ordre (le bot prend jour % longueur),
                            avec le message Discord et le texte du tweet de chacun.
data/bot-quiz.json        : le butin qui se revend bien, avec son prix, pour le juste prix du receleur (quiz du soir).
data/bot-patchnotes.json  : les patch notes, de la plus ancienne à la plus récente, avec leur message Discord.
Appelé par build.py à chaque construction du site.
"""
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).parent))


def ecrire(nom, donnees):
    chemin = RACINE / "data" / nom
    texte = json.dumps(donnees, ensure_ascii=False, indent=1) + "\n"
    if not chemin.exists() or chemin.read_text(encoding="utf-8") != texte:
        chemin.write_text(texte, encoding="utf-8")
        return True
    return False


def objets():
    import discord_objet
    import wiki
    import x_kit
    wiki.RACINE = RACINE
    _, _, livr = wiki.charger()
    liste = []
    for o in discord_objet.candidats():
        n = next((n for n in livr["nodes"] if livr["items"].get(n["item"], {}).get("icon") == o["icon"]), None)
        liste.append({"slug": o["slug"], "nom": o["name"], "message": discord_objet.message(o)["embeds"][0],
                      "tweet": x_kit.tweet_objet(o, n), "reponse": x_kit.lien_objet(o)})
    return liste


PRIX_MIN = 10000  # le quiz ne montre que du butin repris au moins à ce prix


def quiz():
    """Le butin (trouvé ou volé, donc sans livraison) qui se revend bien, dans un ordre mélangé fixe."""
    import random
    import wiki
    tous = wiki.nommer(json.loads((RACINE / "data/mf-objets.json").read_text(encoding="utf-8"))["items"])
    L = [{"nom": o["titre"], "prix": o["sell"], "image": f"https://robrun-exe.fr/img/objets/{o['icon']}.webp",
          "lien": f"https://robrun-exe.fr/wiki/{o['slug']}.html"}
         for o in sorted(tous, key=lambda o: o["slug"]) if (o.get("sell") or 0) >= PRIX_MIN and o.get("icon") and not o.get("shipment")]
    random.Random(2026).shuffle(L)
    return L


def notes():
    import build
    import discord_notes
    return [{"gid": n["gid"], "titre": n["titre"], "message": discord_notes.corps_note(n)["embeds"][0]}
            for n in reversed(build.notes())]


def generer():
    a = ecrire("bot-objets.json", {"objets": objets()})
    b = ecrire("bot-patchnotes.json", {"notes": notes()})
    c = ecrire("bot-quiz.json", {"objets": quiz()})
    return a or b or c


if __name__ == "__main__":
    print("données du bot mises à jour" if generer() else "données du bot inchangées")
