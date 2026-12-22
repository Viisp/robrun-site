"""Fabrique assets/sons/tonnerre.mp3, le claquement des éclairs : la fin d'un vrai orage
(« Rain and thunder (1) » de ezwa, domaine public, https://commons.wikimedia.org/wiki/File:Rain_and_thunder_(1).ogg).
Usage : python outils/son_tonnerre.py <orage.ogg>"""
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 44100
SORTIE = Path(__file__).resolve().parent.parent / "assets" / "sons" / "tonnerre.mp3"
brut = subprocess.run(["ffmpeg", "-v", "error", "-ss", "3.84", "-t", "2.1", "-i", sys.argv[1], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(brut, np.float32)
a = a * np.interp(np.arange(len(a)) / SR, [0, .03, .5, 1.2, 2.05], [0, 1, .9, .4, 0])     # la pluie derrière s'efface avec le grondement
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "96k", str(SORTIE)],
               input=(a * (.85 / np.abs(a).max())).astype(np.float32).tobytes(), check=True)
