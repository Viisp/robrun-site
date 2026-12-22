"""Fabrique assets/sons/tic.mp3, le tic des 3 dernières secondes : un seul battement d'une vraie horloge
(« Clock ticking » de natalie, domaine public, https://commons.wikimedia.org/wiki/File:Clock_ticking.ogg).
Usage : python outils/son_tic.py <horloge.ogg>"""
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 44100
SORTIE = Path(__file__).resolve().parent.parent / "assets" / "sons" / "tic.mp3"
brut = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(brut, np.float32)[:int(.6 * SR)]
debut = max(0, int(np.argmax(np.abs(a) > .08 * np.abs(a).max())) - 60)
a = a[debut:debut + int(.22 * SR)]
a = a * np.interp(np.arange(len(a)) / SR, [0, .001, .15, .22], [0, 1, 1, 0])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "80k", str(SORTIE)],
               input=(a * (.7 / np.abs(a).max())).astype(np.float32).tobytes(), check=True)
