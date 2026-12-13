"""Récupère objets, armes et livraisons de Rob Run depuis l'API publique de MetaForge.

Règles de MetaForge : lien visible vers metaforge.app partout où les données
apparaissent, cache de notre côté (ce script tourne une fois par jour, pas à
chaque visite), un User-Agent qui nomme le projet.
"""
import json
import time
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
UA = "RobRunExeFanSite/1.0 (https://robrun-exe.fr)"
API = "https://metaforge.app/api/rob-run"
STATIQUE = "https://static.metaforge.app/rob-run"
ICONES = RACINE / "img/objets"


def lire(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def ecrire_si_change(chemin, donnees):
    texte = json.dumps(donnees, ensure_ascii=False, indent=1)
    if chemin.exists() and chemin.read_text(encoding="utf-8") == texte:
        return False
    chemin.write_text(texte, encoding="utf-8")
    return True


def icone(nom, dossier="items"):
    cible = ICONES / f"{nom}.webp"
    if cible.exists() or not nom:
        return 0
    try:
        cible.write_bytes(lire(f"{STATIQUE}/{dossier}/{nom}.webp"))
        time.sleep(0.05)
        return 1
    except Exception as e:  # une icône manquante ne bloque pas le reste
        print("icône absente :", nom, e)
        return 0


def main():
    ICONES.mkdir(parents=True, exist_ok=True)
    objets = json.loads(lire(f"{API}/items?locale=fr"))
    armes = json.loads(lire(f"{API}/weapons"))
    livraisons = json.loads(lire(f"{API}/shipments?locale=fr"))
    changes = [
        ecrire_si_change(RACINE / "data/mf-objets.json", objets),
        ecrire_si_change(RACINE / "data/mf-armes.json", armes),
        ecrire_si_change(RACINE / "data/mf-livraisons.json", livraisons),
    ]
    noms = {o["icon"] for o in objets["items"]} | {i["icon"] for i in livraisons["items"].values()}
    neuves = sum(icone(n) for n in sorted(noms))
    print(f"{len(objets['items'])} objets, {len(armes['weapons'])} armes, {len(livraisons['nodes'])} livraisons ;"
          f" {sum(changes)} fichiers changés, {neuves} icônes ajoutées")


if __name__ == "__main__":
    main()
