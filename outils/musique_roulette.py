"""Musique d'ambiance de la roulette : deux pianos jazz enchaînés, même niveau, en boucle.

Sources (Freesound) : « Late Jazz Piano » de szegvari (570347, CC0) et « Jazzy Vibes #81 - Jazz Piano Medley » de
Tri-Tachyon (541689, CC BY 4.0 : crédit affiché en bas de la page, avec la mention du raccourcissement).
Usage : python outils/musique_roulette.py <dossier avec late.mp3 et medley.mp3>
"""
import subprocess
import sys
from pathlib import Path

SORTIE = Path(__file__).parent.parent / "assets" / "sons" / "ambiance.mp3"
# (fichier, durée gardée, gain en dB pour arriver à -20 LUFS)
MORCEAUX = [("late.mp3", 48.0, -2.4), ("medley.mp3", 61.4, -4.0)]


def main(dossier):
    filtres = [f"[{i}:a]atrim=0:{d},volume={g}dB,afade=t=in:d=0.6,afade=t=out:st={d - 2.5}:d=2.5,apad=pad_dur=0.8[m{i}]"
               for i, (_, d, g) in enumerate(MORCEAUX)]
    graphe = ";".join(filtres) + ";" + "".join(f"[m{i}]" for i in range(len(MORCEAUX))) + f"concat=n={len(MORCEAUX)}:v=0:a=1[s]"
    entrees = [x for f, _, _ in MORCEAUX for x in ("-i", str(Path(dossier) / f))]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *entrees, "-filter_complex", graphe, "-map", "[s]", "-ar", "44100", "-b:a", "96k",
                    "-map_metadata", "-1", str(SORTIE)], check=True)


if __name__ == "__main__":
    main(sys.argv[1])
