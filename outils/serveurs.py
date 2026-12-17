"""Liste des serveurs Rob Run et leur heure d'ouverture, depuis l'API publique de MetaForge.

Chaque serveur wipe 7 jours après son ouverture (vérifié sur les serveurs fermés : dernière
apparition ≈ ouverture + 7 j). Écrit assets/serveurs.json, lu par la page /wipe/.
Tourne toutes les heures dans GitHub Actions (cache de notre côté, User-Agent qui nomme le projet).
"""
import json
import time
import urllib.parse

from metaforge import API, RACINE, lire

REGIONS = {"eu": "EU", "na": "US"}
TYPES = {"first-timers": 0, "veterans": 1}


def page(region, type_, n):
    q = urllib.parse.urlencode({"region": region, "type": type_, "page": n})
    return json.loads(lire(f"{API}/servers?{q}"))


def recuperer():
    serveurs, fermes, prochain, maj = [], [], {}, 0
    for region, etiquette in REGIONS.items():
        for type_, t in TYPES.items():
            n, pages = 1, 1
            while n <= pages:
                d = page(region, type_, n)
                pages, maj = d.get("pages") or 1, max(maj, d.get("updatedAt") or 0)
                for s in d.get("servers", []):
                    serveurs.append([etiquette, t, s["id"], s["name"], s["startTs"] // 1000])
                if n == 1:
                    reg = d.get("region") or {}
                    prochain[etiquette] = (reg.get("nextScheduledTs") or 0) // 1000
                    for c in reg.get("closed", []):  # wipés récemment : pour dire « déjà wipé »
                        fermes.append([etiquette, t, c["id"], c["name"], c["startTs"] // 1000, c.get("lastSeen", 0) // 1000])
                n += 1
                time.sleep(0.3)
    serveurs.sort(key=lambda s: s[4])
    return {"maj": maj // 1000, "prochain": prochain, "s": serveurs, "f": fermes}


def main():
    d = recuperer()
    (RACINE / "assets/serveurs.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(len(d["s"]), "serveurs ouverts,", len(d["f"]), "wipés récemment")


if __name__ == "__main__":
    main()
