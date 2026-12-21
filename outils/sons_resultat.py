"""Fabrique assets/sons/touche.mp3 (mise gagnante) et perte.mp3 (tout est perdu).

touche : une cloche (Mixkit « Cooking bell ding », Mixkit Sound Effects Free License, fichier brut hors du dépôt).
perte : deux jetons (Kenney « Casino Audio », CC0) ralentis et assourdis, le second plus grave.
Usage : python outils/sons_resultat.py <cloche.mp3>
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 44100
SORTIE = Path(__file__).resolve().parent.parent / "assets" / "sons"


def lire(f):
    brut = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(brut, np.float32).copy()


def ecrire(nom, a, pic):
    a = a * (pic / np.abs(a).max())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "80k", str(SORTIE / nom)],
                   input=a.astype(np.float32).tobytes(), check=True)
    print(nom, round(len(a) / SR, 2), "s")


def ralenti(a, v):
    return np.interp(np.arange(0, len(a) - 1, v), np.arange(len(a)), a)


def grave(a, coupure):
    f = np.fft.rfft(a, 2 * len(a))
    f /= np.sqrt(1 + (np.fft.rfftfreq(2 * len(a), 1 / SR) / coupure) ** 6)
    return np.fft.irfft(f)[:len(a)]


c = lire(Path(sys.argv[1]))
c = c[max(0, int(np.argmax(np.abs(c) > .05 * np.abs(c).max())) - 100):][:int(1.3 * SR)]
c = c * np.interp(np.arange(len(c)) / len(c), [0, .35, 1], [1, 1, 0]) ** 2
ecrire("touche.mp3", c, .5)

p = np.zeros(int(.62 * SR))
for nom, v, t, g in (("jeton3.mp3", .62, 0, 1), ("jeton1.mp3", .46, .17, .8)):
    a = ralenti(lire(SORTIE / nom), v)
    a, d = a / np.abs(a).max() * g, int(t * SR)
    a = a[:len(p) - d]
    p[d:d + len(a)] += a
p = grave(p, 1100) * np.interp(np.arange(len(p)) / len(p), [0, .75, 1], [1, 1, 0])
ecrire("perte.mp3", p, .6)
