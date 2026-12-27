"""Vérifie que toutes les pages annoncent les mêmes nombres (objets, livraisons, lieux, guides, réponses) et les bonnes dates.

Lancer : python outils/verifier.py   (code 1 si une page se trompe : la mise en ligne automatique s'arrête)
"""
import html
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent


def lire(nom):
    return json.loads((RACINE / "data" / nom).read_text(encoding="utf-8"))


def vrais():
    lieux = json.loads((RACINE / "assets/carte.json").read_text(encoding="utf-8"))["b"]
    return {"objets": len(lire("mf-objets.json")["items"]), "livraisons": len(lire("mf-livraisons.json")["nodes"]),
            "lieux": len(lieux), "guides": len(lire("guides.json")),
            "réponses": sum(len(g["questions"]) for g in lire("guides.json"))}


# Ce qui parle du total du site (et pas de « 3 objets » dans un sac)
PHRASES = {
    "objets": [r"<b>(\d+) objets</b>", r"les (\d+) objets", r"(\d+) objets avec leur prix"],
    "livraisons": [r"arbre complet des (\d+) livraisons"],
    "lieux": [r"les (\d+) lieux"],
    "guides": [r"\b(\d+) guides(?= pour jouer|, le calendrier|</a>)"],
    "réponses": [r"les (\d+) réponses complètes"],
}


def nombres(s):
    """Remplace dans la page les nombres du site par les vrais."""
    v = vrais()
    for quoi, motifs in PHRASES.items():
        for m in motifs:
            s = re.sub(m, lambda x, n=str(v[quoi]): x.group(0).replace(x.group(1), n, 1), s, flags=re.I)
    return s


def erreurs():
    v, faux, vus = vrais(), [], dict.fromkeys(PHRASES, 0)
    maj = (RACINE / "data/maj.txt").read_text(encoding="utf-8").strip()
    pages = [f for f in RACINE.rglob("*.html") if not {".git", ".claude", "node_modules"} & set(f.relative_to(RACINE).parts)]
    for f in pages:
        s = html.unescape(f.read_text(encoding="utf-8"))
        nom = f.relative_to(RACINE).as_posix()
        for quoi, motifs in PHRASES.items():
            for m in motifs:
                for x in re.finditer(m, s, re.I):
                    vus[quoi] += 1
                    if int(x.group(1)) != v[quoi]:
                        faux.append(f"{nom} : « {x.group(0)} » au lieu de {v[quoi]}")
        for d in re.findall(r"Données vérifiées chaque jour, dernier changement le ([^.<]+)\.", s):
            if d != maj:
                faux.append(f"{nom} : date « {d} » au lieu de {maj}")
    faux += [f"aucune page n'annonce le nombre de {q} : la phrase a changé, à revoir ici" for q, n in vus.items() if not n]
    return faux, v, len(pages)


if __name__ == "__main__":
    faux, v, n = erreurs()
    print(f"{n} pages vérifiées :", ", ".join(f"{x} {q}" for q, x in v.items()))
    if faux:
        print("\n".join(faux[:30]))
        sys.exit(1)
    print("Tous les nombres et toutes les dates concordent")
