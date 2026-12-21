"""Fabrique assets/sons/*.mp3 pour la roulette et affiche l'instant de chaque choc de la bille (constante CHOCS de roulette.js).

Sources (hors du dépôt, la licence interdit de redistribuer les fichiers bruts) : Mixkit 1985 « Casino roulette » et
1987 « Casino Roulette ball » (Mixkit Sound Effects Free License), jetons : Kenney « Casino Audio » (CC0).
Usage : python outils/sons_roulette.py <dossier mixkit> <dossier chips>
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 44100
CHUTE = 3.2      # la bille quitte le bord (même valeur que CHUTE dans roulette.js)
DUREE = 8.0
SORTIE = Path(__file__).resolve().parent.parent / "assets" / "sons"


def lire(f):
    brut = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(brut, np.float32).copy()


def ecrire(nom, a, debit="80k"):
    SORTIE.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", debit, str(SORTIE / nom)],
                   input=a.astype(np.float32).tobytes(), check=True)


def rms(a):
    return np.sqrt((a ** 2).mean())


def chocs(a, ecart=.07, seuil=.13):
    n = 220
    env = np.array([np.abs(a[i:i + n]).max() for i in range(0, len(a) - n, n)])
    out = []
    for i in np.argsort(-env):
        t = i * n / SR
        if env[i] < seuil * env.max():
            break
        if all(abs(t - u) > ecart for u, _ in out):
            out.append((t, env[i] / env.max()))
    return sorted(out)


def main(mixkit, jetons):
    long, chute = lire(mixkit / "mixkit-1985.mp3"), lire(mixkit / "mixkit-1987.mp3")
    # la bille qui roule : la fin de l'enregistrement, sans choc ; lue de plus en plus lentement
    roule = long[int(10.7 * SR):int(13.6 * SR)]
    f = int(.35 * SR)
    fondu = np.linspace(0, 1, f)
    boucle = roule[:-f].copy()
    boucle[:f] = boucle[:f] * np.sqrt(fondu) + roule[-f:] * np.sqrt(1 - fondu)
    t = np.arange(int(DUREE * SR)) / SR
    vitesse = np.interp(t, [0, CHUTE, 5.8, DUREE], [1.55, 1.0, .8, .55])
    pos = np.cumsum(vitesse) % (len(boucle) - 1)
    piste = np.interp(pos, np.arange(len(boucle)), boucle)
    piste *= .055 / rms(piste) * np.interp(t, [0, .12, 2.4, CHUTE, 3.6, 6, DUREE], [0, 1, .9, .7, .3, .16, 0])
    debut = int(CHUTE * SR)
    chute = chute[:int(2.95 * SR)] * np.interp(np.arange(int(2.95 * SR)) / SR, [0, .004, 2.8, 2.95], [0, 1, 1, 0])
    piste[debut:debut + len(chute)] += chute * (.7 / np.abs(chute).max())
    piste *= .8 / np.abs(piste).max()
    ecrire("bille.mp3", piste)
    print("CHOCS =", [round(x, 3) for x, _ in chocs(chute)])
    sortes = sorted(jetons.glob("*.ogg"))
    for i, f in enumerate(sortes):
        a = lire(f)
        print(f.name, round(len(a) / SR, 2), "s")
    for nom, i in (("jeton1.mp3", 0), ("jeton2.mp3", 1), ("jeton3.mp3", 2)):
        a = lire(sortes[i])
        ecrire(nom, a * (.6 / np.abs(a).max()))
    # le gain : la pile qu'on pousse vers le joueur
    g = np.zeros(int(1.1 * SR))
    for k, i in enumerate((3, 5, 4, 0, 2)):
        a, d = lire(sortes[i]), int(k * .15 * SR)
        a = a[:len(g) - d]
        g[d:d + len(a)] += a / np.abs(a).max() * (.55 - k * .05)
    ecrire("gain.mp3", g * (.7 / np.abs(g).max()))
    for f in sorted(SORTIE.glob("*.mp3")):
        print(f.name, f.stat().st_size, "octets")


main(Path(sys.argv[1]), Path(sys.argv[2]))
