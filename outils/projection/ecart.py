"""Mesure l'écart de forme entre une image de référence (rendu du scan) et des images éditées (portraits).

    uv run --with opencv-python-headless --with numpy python outils/projection/ecart.py REFERENCE.png IMAGE.png [...]

Méthode : flux optique dense (Farnebäck, OpenCV) entre les deux images en niveaux de gris, puis
statistiques du déplacement (en pixels, à 1024 px de côté) dans la zone du buste (hors fond uni).
Un déplacement faible veut dire que les formes tombent au même endroit : bon pour la projection.
Écrit aussi, à côté de chaque image, une superposition : contours du scan en rouge sur l'image.
"""

import sys
from pathlib import Path

import cv2
import numpy as np

ref = cv2.imread(sys.argv[1])
ref = cv2.resize(ref, (1024, 1024))
gris_ref = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)
# Zone du buste : ce qui s'écarte nettement du gris du fond (pris dans le coin).
fond = np.median(gris_ref[:40, :40])
masque = cv2.erode((np.abs(gris_ref.astype(int) - fond) > 12).astype(np.uint8), np.ones((15, 15)))
contours_ref = cv2.Canny(cv2.GaussianBlur(gris_ref, (5, 5), 0), 40, 110)

print(f"{'image':40} médiane  p90   p99   (pixels)")
for chemin in sys.argv[2:]:
    im = cv2.resize(cv2.imread(chemin), (1024, 1024))
    gris = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    # Égalisation : les couleurs changent beaucoup entre bois et peinture ; on compare surtout les formes.
    a, b = cv2.equalizeHist(gris_ref), cv2.equalizeHist(gris)
    flux = cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 5, 31, 5, 7, 1.5, 0)
    norme = np.linalg.norm(flux, axis=2)[masque > 0]
    print(f"{Path(chemin).name:40} {np.median(norme):6.1f} {np.percentile(norme, 90):5.1f} {np.percentile(norme, 99):5.1f}")
    sup = im.copy()
    sup[contours_ref > 0] = (0, 0, 255)
    cv2.imwrite(str(Path(chemin).with_name(Path(chemin).stem + "_superpose.jpg")), sup)
