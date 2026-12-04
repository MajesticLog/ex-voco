"""Recale un portrait sur le rendu du scan : chaque point du visage (MediaPipe, voir points.py) du portrait est
amené sur le point correspondant du scan, par une déformation en petits triangles (affine par morceaux).

    uv run --with opencv-python-headless --with numpy python outils/projection/recaler.py SCAN.png PORTRAIT.png SORTIE.png

Il faut SCAN_points.json et PORTRAIT_points.json (points.py). Hors du visage, la déformation s'atténue jusqu'aux
bords de l'image, qui ne bougent pas (points d'ancrage sur le cadre).
"""

import json
import sys
from pathlib import Path

import cv2
import numpy as np

scan, portrait, sortie = map(Path, sys.argv[1:4])
im = cv2.imread(str(portrait))
h, w = im.shape[:2]
cible = np.array(json.loads(scan.with_name(scan.stem + "_points.json").read_text()), np.float32)
source = np.array(json.loads(portrait.with_name(portrait.stem + "_points.json").read_text()), np.float32)
cible *= w / cv2.imread(str(scan)).shape[1]  # au cas où les deux images n'ont pas la même taille

# Ancrages fixes sur le cadre (16 par côté) : le fond et les bords ne bougent pas.
t = np.linspace(0, 1, 16, endpoint=False)
cadre = np.concatenate([np.stack([t * (w - 1), np.zeros_like(t)], 1), np.stack([np.full_like(t, w - 1), t * (h - 1)], 1),
                        np.stack([(1 - t) * (w - 1), np.full_like(t, h - 1)], 1), np.stack([np.zeros_like(t), (1 - t) * (h - 1)], 1)]).astype(np.float32)
cible = np.concatenate([cible, cadre])
source = np.concatenate([source, cadre])

# Triangulation de Delaunay sur les points cibles (ceux du scan). Chaque sommet rendu par OpenCV est
# rattaché au point le plus proche (à moins d'un demi-pixel) ; les triangles touchant les sommets virtuels sont ignorés.
cible[:, 0] = np.clip(cible[:, 0], 0, w - 1)
cible[:, 1] = np.clip(cible[:, 1], 0, h - 1)
sub = cv2.Subdiv2D((0, 0, w, h))
for x, y in cible:
    sub.insert((float(x), float(y)))
triangles = []
for t6 in sub.getTriangleList():
    ids = []
    for x, y in t6.reshape(3, 2):
        d = np.hypot(cible[:, 0] - x, cible[:, 1] - y)
        i = int(d.argmin())
        ids.append(i if d[i] < 0.5 else None)
    if None not in ids:
        triangles.append(ids)

# Pour chaque triangle : transformation affine du portrait vers le scan, appliquée dans le triangle seulement.
resultat = np.zeros_like(im)
for ids in triangles:
    src, dst = source[ids], cible[ids]
    x, y, bw, bh = cv2.boundingRect(dst)
    if bw == 0 or bh == 0:
        continue
    M = cv2.getAffineTransform(src, (dst - [x, y]).astype(np.float32))
    morceau = cv2.warpAffine(im, M, (bw, bh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    masque = np.zeros((bh, bw), np.uint8)
    cv2.fillConvexPoly(masque, np.round(dst - [x, y]).astype(np.int32), 255, cv2.LINE_AA)
    zone = resultat[y:y + bh, x:x + bw]
    a = (masque[..., None] / 255.0)
    zone[:] = (zone * (1 - a) + morceau[: zone.shape[0], : zone.shape[1]] * a[: zone.shape[0], : zone.shape[1]]).astype(np.uint8)
cv2.imwrite(str(sortie), resultat)
print(f"{len(triangles)} triangles -> {sortie}")
