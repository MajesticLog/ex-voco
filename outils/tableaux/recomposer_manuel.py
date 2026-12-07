"""Recompose une vidéo AURA dans le tableau entier, avec un placement et un masque faits à la main (Krita).

Pour les visages que MediaPipe ne trouve pas (profil de Pisanello) : recomposer.py a besoin des points du visage,
ici c'est la personne qui place l'animation et peint le masque.

    uv run --system-certs --python 3.12 --with opencv-python-headless python outils/tableaux/recomposer_manuel.py \
        TABLEAU VIDEO PLACE.png MASQUE.png DOSSIER

- TABLEAU : l'image du tableau (n'importe quelle taille ; celle du site, par exemple).
- VIDEO : la vidéo AURA (son compris) dont la première image a servi au placement.
- PLACE.png : export Krita, à la taille d'une version du tableau, du seul calque de l'animation (première image de la
  vidéo, posée et ajustée sur l'original), transparent ailleurs. La transformation (position, échelle, rotation) est
  retrouvée en appariant des points de la première image de la vidéo et de ce calque (SIFT, RANSAC).
- MASQUE.png : même taille que PLACE.png ; blanc sur la zone à animer, noir ailleurs (bords flous permis).
Écrit dans DOSSIER : recompose.mp4 / .webm (tableau entier, avec le son, hauteur 1280 au plus), visage.mp4 / .webm
(le seul carré qui bouge, sans son, pour la page) et visage.json (position du carré dans TABLEAU), masque.png.

Pas de stabilisation (elle demande les points du visage) : si la tête bouge pendant l'animation, de petits décalages
peuvent se voir au bord du masque. Couleurs : correction des basses fréquences, constante dans le temps, mesurée sur
la première image (comme recomposer.py), pour que la vidéo prenne les tons du tableau.
"""

import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

FLOU_MASQUE = 0.012  # rayon du flou du masque, en part de la largeur du tableau
FLOU_COULEUR = 0.04  # rayon du flou qui sépare les couleurs générales (corrigées) du détail (gardé)
MARGE = 0.03  # marge autour du masque pour le carré du visage, en part de la largeur

tableau_f, video_f, place_f, masque_f, dossier = sys.argv[1:6]
dossier = Path(dossier)
dossier.mkdir(parents=True, exist_ok=True)
tableau = cv2.imread(tableau_f)
H, W = tableau.shape[:2]
place = cv2.imread(place_f, cv2.IMREAD_UNCHANGED)
masque = cv2.imread(masque_f, cv2.IMREAD_UNCHANGED)
assert place.shape[:2] == masque.shape[:2], "PLACE et MASQUE doivent avoir la même taille"
k = W / place.shape[1]  # PLACE et MASQUE peuvent être faits sur une version plus petite du tableau
assert abs(H / place.shape[0] - k) < 0.01, "PLACE n'a pas les proportions du tableau"

# 1. Transformation vidéo -> tableau, d'après la première image de la vidéo et le calque placé.
cap = cv2.VideoCapture(video_f)
fps = cap.get(cv2.CAP_PROP_FPS)
ok, image0 = cap.read()
sift = cv2.SIFT_create(4000)
k1, d1 = sift.detectAndCompute(cv2.cvtColor(image0, cv2.COLOR_BGR2GRAY), None)
k2, d2 = sift.detectAndCompute(cv2.cvtColor(place[..., :3], cv2.COLOR_BGR2GRAY), (place[..., 3] > 128).astype(np.uint8))
paires = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < 0.7 * b.distance]
src = np.float32([k1[p.queryIdx].pt for p in paires])
dst = np.float32([k2[p.trainIdx].pt for p in paires])
A, gardes = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=2)
A = A * k  # vers la taille de TABLEAU
print(f"placement : {int(gardes.sum())} points sur {len(paires)}, échelle {np.hypot(A[0, 0], A[1, 0]):.3f}, "
      f"rotation {np.degrees(np.arctan2(A[1, 0], A[0, 0])):.2f}°, décalage {A[0, 2]:.0f}, {A[1, 2]:.0f}", flush=True)

# 2. Masque : niveau de gris (alpha ignoré), à la taille du tableau, bord adouci, limité à la zone couverte par la vidéo.
gris = cv2.cvtColor(masque[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
gris = cv2.resize(gris, (W, H), interpolation=cv2.INTER_LINEAR)
couvert = cv2.warpAffine(np.ones(image0.shape[:2], np.float32), A, (W, H))
couvert = cv2.erode(couvert, np.ones((5, 5), np.uint8))
poids = cv2.GaussianBlur(gris, (0, 0), FLOU_MASQUE * W) * couvert
cv2.imwrite(str(dossier / "masque.png"), (poids * 255).astype(np.uint8))

# 3. Couleurs : rapport des couleurs générales du tableau et de la première image placée, dans la zone du masque.
s = FLOU_COULEUR * W
zone = cv2.GaussianBlur((poids > 0.02).astype(np.float32), (0, 0), s) + 1e-3
def general(img):  # moyenne locale pondérée par la zone
    return cv2.GaussianBlur(img * (poids > 0.02)[..., None], (0, 0), s) / zone[..., None]
place0 = cv2.warpAffine(image0, A, (W, H), flags=cv2.INTER_CUBIC).astype(np.float32)
gain = np.clip((general(tableau.astype(np.float32)) + 1) / (general(place0) + 1), 0.6, 1.6)

# 4. Carré du visage (pour la page) : autour du masque, avec une marge.
ys, xs = np.nonzero(poids > 0.01)
m = int(MARGE * W)
x0, y0 = max(0, xs.min() - m), max(0, ys.min() - m)
cote = max(xs.max() + m - x0, ys.max() + m - y0)
cote = min(cote, W - x0, H - y0) // 2 * 2
json.dump({"x": int(x0), "y": int(y0), "cote": int(cote), "largeur": W, "hauteur": H}, open(dossier / "visage.json", "w"))

# 5. Images : tableau + vidéo placée et corrigée, dans le masque.
r = min(1, 1280 / H)
ws, hs = round(W * r) // 2 * 2, round(H * r) // 2 * 2
def ecrivain(chemin, l, h):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{l}x{h}",
                             "-r", f"{fps:g}", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(chemin)],
                            stdin=subprocess.PIPE)
sans_son = dossier / "recompose_sans_son.mp4"
f_tout, f_visage = ecrivain(sans_son, ws, hs), ecrivain(dossier / "visage.mp4", cote, cote)
fond = tableau.astype(np.float32)
image, n = image0, 0
while ok:
    placee = cv2.warpAffine(image, A, (W, H), flags=cv2.INTER_CUBIC).astype(np.float32) * gain
    toile = np.clip(fond * (1 - poids[..., None]) + placee * poids[..., None], 0, 255).astype(np.uint8)
    f_tout.stdin.write(cv2.resize(toile, (ws, hs), interpolation=cv2.INTER_AREA).tobytes())
    f_visage.stdin.write(np.ascontiguousarray(toile[y0:y0 + cote, x0:x0 + cote]).tobytes())
    ok, image = cap.read()
    n += 1
for f in (f_tout, f_visage):
    f.stdin.close()
    f.wait()
# Le son de la vidéo AURA, remis sur la recomposition ; puis les versions WebM (Firefox).
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(sans_son), "-i", video_f, "-map", "0:v", "-map", "1:a?", "-c:v", "copy",
                "-c:a", "aac", "-shortest", str(dossier / "recompose.mp4")], check=True)
sans_son.unlink()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dossier / "recompose.mp4"), "-c:v", "libvpx-vp9", "-crf", "30",
                "-b:v", "0", "-c:a", "libopus", str(dossier / "recompose.webm")], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dossier / "visage.mp4"), "-an", "-c:v", "libvpx-vp9", "-crf", "30",
                "-b:v", "0", str(dossier / "visage.webm")], check=True)
print(f"{n} images -> {dossier}", flush=True)
