"""Remet le visage animé par AURA dans le tableau entier : stabilisation, harmonisation, recomposition.

    uv run --python 3.12 --with mediapipe --with opencv-python-headless python outils/tableaux/recomposer.py TABLEAU DOSSIER

DOSSIER contient cadre.png et cadre.json (outils/tableaux/cadrer.py) et cadre.mp4 (AURA sur cadre.png).
1. Points du visage sur cadre.png (outils/projection/points.py) -> cadre_points.json.
2. Stabilisation de cadre.mp4 sur cadre.png, recalage des yeux, 32 images/s (outils/projection/stabiliser.py,
   comme pour le buste) -> stable.mp4.
3. Harmonisation :
   - détail : la vidéo donne les formes et les ombres (basses fréquences) ; la texture fine (craquelures, touche)
     est reprise du tableau, sauf là où ça bouge beaucoup (bouche ouverte, paupières) ;
   - couleurs : écart en basse fréquence (flou large) entre le cadrage d'origine et l'image moyenne de la vidéo,
     le même pour toutes les images (pas de scintillement) ;
   - texture : là où le visage ne bouge pas (écart-type dans le temps faible), on garde les pixels du tableau
     d'origine (craquelures, touche) ; la vidéo n'est prise que là où ça bouge (bouche, yeux, menton) ;
   - masque : ovale du visage, élargi, bords adoucis ; hors du masque, le tableau d'origine.
4. Recomposition dans le tableau entier -> recompose.mp4 et recompose.webm (hauteur limitée à HAUTEUR_MAX),
   plus masque.png (poids de la vidéo dans le cadrage, pour contrôle).
5. Pour le site : visage.mp4 et visage.webm (le seul carré du visage, sans son) et visage.json (position du carré
   et taille du tableau, en pixels de TABLEAU) : la page pose cette petite vidéo sur l'image fixe.
Étapes 1 et 2 sautées si leur fichier existe.
"""

import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

RACINE = Path(__file__).resolve().parents[2]
HAUTEUR_MAX = 1280
# Contour du visage (MediaPipe Face Mesh, FACEMESH_FACE_OVAL), dans l'ordre.
OVALE = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149,
         150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
ELARGIR = 1.12  # ovale agrandi autour de son centre (le menton descend quand la bouche s'ouvre)
DETAIL = 5.0  # 2,0 essayé : seules les fissures les plus fines revenaient ; rayon du flou qui sépare détail et formes, en pixels, pour un cadrage de 500 px
# Le détail du tableau (craquelures du vernis, touche) reste fixe, comme sur un vrai tableau ; il n'est retiré que là où
# le trait peint s'est vraiment déplacé (double contour sinon) : entre les percentiles FORT_BAS et FORT_HAUT de
# l'écart-type dans l'ovale. Seuils fixes (8 et 20) essayés d'abord : la Joconde, qui bouge partout, perdait tout le détail.
FORT_BAS, FORT_HAUT = 90, 99
MOUV_BAS, MOUV_HAUT = 1.5, 6.0  # écart-type dans le temps (niveaux de gris 0-255) : sous BAS, tableau ; au-dessus de HAUT, vidéo
# Zones « vidéo seule » (bug du 2026-12-07 : la Joconde montrait la bouche de Léonard au-dessus de la bouche animée) :
# autour des lèvres (élargi, surtout vers le menton) et des yeux, ni pixels ni texture du tableau d'origine.
LEVRES = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]  # comme stabiliser.py
YEUX_CONTOURS = [[33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246],
                 [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]]
MARGE_BOUCHE = 0.35  # marge autour des lèvres, en largeur de bouche ; vers le bas : le double
MARGE_OEIL = 0.35  # marge autour de chaque œil, en largeur d'œil

tableau, dossier = Path(sys.argv[1]), Path(sys.argv[2])
cadre, video, stable = dossier / "cadre.png", dossier / "cadre.mp4", dossier / "stable.mp4"
boite = json.loads((dossier / "cadre.json").read_text())
x0, y0, c = boite["x"], boite["y"], boite["cote"]

# 1-2. Points et stabilisation (outils du buste).
if not (dossier / "cadre_points.json").exists():
    subprocess.run([sys.executable, str(RACINE / "outils/projection/points.py"), str(cadre)], check=True)
if not stable.exists():
    subprocess.run([sys.executable, str(RACINE / "outils/projection/stabiliser.py"), str(video), str(cadre), str(stable),
                    "--yeux", "--32"], check=True)

# Images stabilisées, ramenées à la taille du cadrage.
lecteur = cv2.VideoCapture(str(stable))
fps = lecteur.get(cv2.CAP_PROP_FPS)
images = []
while True:
    ok, im = lecteur.read()
    if not ok:
        break
    images.append(cv2.resize(im, (c, c), interpolation=cv2.INTER_AREA))
original = cv2.imdecode(np.fromfile(str(tableau), dtype=np.uint8), cv2.IMREAD_COLOR)
morceau = original[y0:y0 + c, x0:x0 + c].astype(np.float32)

# 3a. Couleurs : correction basse fréquence, constante dans le temps.
moyenne = np.mean([im.astype(np.float32) for im in images], axis=0)
sigma = c / 30
correction = cv2.GaussianBlur(morceau, (0, 0), sigma) - cv2.GaussianBlur(moyenne, (0, 0), sigma)
print(f"{len(images)} images à {fps:g} images/s ; cadrage {c} px ; correction de couleur moyenne "
      f"(B, V, R) {np.round(correction.reshape(-1, 3).mean(0), 1)}, max {np.abs(correction).max():.1f}")

# 3b. Où ça bouge : écart-type dans le temps (niveaux de gris), lissé.
gris = np.array([cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) for im in images])
ecart = cv2.GaussianBlur(gris.std(axis=0), (0, 0), c / 120)
del gris
mouvement = np.clip((ecart - MOUV_BAS) / (MOUV_HAUT - MOUV_BAS), 0, 1)
s_detail = DETAIL * c / 500
detail_tableau = morceau - cv2.GaussianBlur(morceau, (0, 0), s_detail)
print("écart-type dans le temps (cadrage) : percentiles 50, 90, 99 =", np.round(np.percentile(ecart, [50, 90, 99]), 1))

# 3c. Masque du visage : ovale élargi, bords adoucis.
pts = np.array(json.loads((dossier / "cadre_points.json").read_text()), np.float32)
pts *= c / cv2.imread(str(cadre)).shape[1]
ovale = pts[OVALE]
centre = ovale.mean(0)
ovale = centre + (ovale - centre) * ELARGIR
masque = np.zeros((c, c), np.float32)
cv2.fillPoly(masque, [ovale.astype(np.int32)], 1.0)
masque = cv2.GaussianBlur(masque, (0, 0), c / 50)
fort_bas, fort_haut = np.percentile(ecart[masque > 0.5], [FORT_BAS, FORT_HAUT])
garder_detail = (1 - np.clip((ecart - fort_bas) / (fort_haut - fort_bas), 0, 1))[..., None]
print(f"détail du tableau retiré au-dessus d'un écart-type de {fort_bas:.1f} (entièrement à {fort_haut:.1f})")
poids = cv2.GaussianBlur(masque * mouvement, (0, 0), c / 200)[..., None]

# 3d. Zones vidéo seule : bouche (marge doublée vers le menton) et yeux.
zones = np.zeros((c, c), np.float32)
levres = pts[LEVRES]
lb = levres[:, 0].max() - levres[:, 0].min()
m = MARGE_BOUCHE * lb
x_min, y_min = levres.min(0)
x_max, y_max = levres.max(0)
cv2.ellipse(zones, (int((x_min + x_max) / 2), int((y_min + y_max) / 2 + m / 2)),
            (int((x_max - x_min) / 2 + m), int((y_max - y_min) / 2 + 1.5 * m)), 0, 0, 360, 1.0, -1)
for contour in YEUX_CONTOURS:
    oeil = pts[contour]
    lo = oeil[:, 0].max() - oeil[:, 0].min()
    (cx, cy), (ex, ey) = oeil.mean(0), (oeil.max(0) - oeil.min(0)) / 2
    cv2.ellipse(zones, (int(cx), int(cy)), (int(ex + MARGE_OEIL * lo), int(ey + MARGE_OEIL * lo)), 0, 0, 360, 1.0, -1)
zones = cv2.GaussianBlur(zones, (0, 0), c / 80)[..., None]
poids = np.maximum(poids, zones)
garder_detail = garder_detail * (1 - zones)
cv2.imwrite(str(dossier / "masque.png"), (poids[..., 0] * 255).astype(np.uint8))
cv2.imwrite(str(dossier / "detail.png"), (garder_detail[..., 0] * 255).astype(np.uint8))  # où la texture du tableau est gardée (blanc)
print(f"part du cadrage prise dans la vidéo : {poids.mean() * 100:.1f} % (dans l'ovale : "
      f"{(poids[..., 0] * (masque > 0.5)).sum() / max((masque > 0.5).sum(), 1) * 100:.1f} %)")

# 4. Recomposition et encodage.
h, w = original.shape[:2]
echelle = min(1.0, HAUTEUR_MAX / h)
ws, hs = int(w * echelle) // 2 * 2, int(h * echelle) // 2 * 2
sortie = dossier / "recompose.mp4"
ffmpeg = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{ws}x{hs}", "-r", f"{fps:g}", "-i", "-",
     "-i", str(stable), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
     "-preset", "slow", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "128k", str(sortie)],
    stdin=subprocess.PIPE,
)
# Pour le site : le seul carré du visage, sans le son (posé par la page sur l'image fixe, à la position de visage.json).
c2 = c // 2 * 2  # dimensions paires pour le H.264
visage = dossier / "visage.mp4"
ffmpeg_visage = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{c2}x{c2}", "-r", f"{fps:g}", "-i", "-",
     "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow", "-movflags", "+faststart", str(visage)],
    stdin=subprocess.PIPE,
)
toile = original.copy()
for im in images:
    corrigee = im.astype(np.float32) + correction
    flou = cv2.GaussianBlur(corrigee, (0, 0), s_detail)
    corrigee = flou + garder_detail * detail_tableau + (1 - garder_detail) * (corrigee - flou)
    toile[y0:y0 + c, x0:x0 + c] = np.clip(poids * corrigee + (1 - poids) * morceau, 0, 255).astype(np.uint8)
    ffmpeg.stdin.write(cv2.resize(toile, (ws, hs), interpolation=cv2.INTER_AREA).tobytes())
    ffmpeg_visage.stdin.write(np.ascontiguousarray(toile[y0:y0 + c2, x0:x0 + c2]).tobytes())
for f in (ffmpeg, ffmpeg_visage):
    f.stdin.close()
    f.wait()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(sortie), "-c:v", "libvpx-vp9", "-crf", "30", "-b:v", "0",
                "-row-mt", "1", "-c:a", "libopus", "-b:a", "96k", str(sortie.with_suffix(".webm"))], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(visage), "-an", "-c:v", "libvpx-vp9", "-crf", "30", "-b:v", "0",
                "-row-mt", "1", str(visage.with_suffix(".webm"))], check=True)
(dossier / "visage.json").write_text(json.dumps({"x": x0, "y": y0, "cote": c2, "largeur": w, "hauteur": h}))
print(sortie, f"{ws}x{hs} ;", visage, f"{c2}x{c2}")
