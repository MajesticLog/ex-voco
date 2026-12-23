"""Vignette d'accueil d'un tableau : carré de 300 px centré sur le visage (version tour, 2026-12-22).

    python outils/tableaux/vignette.py OEUVRE [MARGE]

Lit la place du carré du visage : site/tableaux/OEUVRE/visage.json (écrit par recomposer.py), sinon le cadrage d'AURA
essais/tableaux/site_OEUVRE/cadre.json (écrit par cadrer.py, avant toute vidéo). Découpe dans tableau.jpg un carré
MARGE fois plus grand (1 par défaut : le cadrage d'AURA, visage et cou), centré sur lui et gardé dans l'image, et l'écrit
en 300 x 300 dans site/images/vignette_OEUVRE.jpg (ffmpeg). Bibliothèque standard seulement.
"""

import json
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
oeuvre = sys.argv[1]
marge = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
dossier = RACINE / "site" / "tableaux" / oeuvre
place = dossier / "visage.json"
if not place.exists():
    place = RACINE / "essais" / "tableaux" / f"site_{oeuvre}" / "cadre.json"
v = json.loads(place.read_text(encoding="utf-8"))
if "largeur" not in v:  # cadre.json : taille de l'image lue par ffprobe
    taille = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                             "-of", "csv=p=0", str(dossier / "tableau.jpg")], capture_output=True, text=True, check=True)
    v["largeur"], v["hauteur"] = map(int, taille.stdout.strip().split(","))
cote = min(round(v["cote"] * marge), v["largeur"], v["hauteur"])
cx, cy = v["x"] + v["cote"] / 2, v["y"] + v["cote"] / 2
x = round(min(max(cx - cote / 2, 0), v["largeur"] - cote))
y = round(min(max(cy - cote / 2, 0), v["hauteur"] - cote))
sortie = RACINE / "site" / "images" / f"vignette_{oeuvre}.jpg"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dossier / "tableau.jpg"), "-vf",
                f"crop={cote}:{cote}:{x}:{y},scale=300:300:flags=lanczos", "-q:v", "3", str(sortie)], check=True)
print(f"{sortie.relative_to(RACINE)} : carré {cote} px en ({x}, {y})")
