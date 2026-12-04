"""Stabilise une vidéo AURA sur le portrait de départ, pour la projeter sur le buste sans qu'elle « glisse ».

    uv run --python 3.12 --with mediapipe --with opencv-python-headless python outils/projection/stabiliser.py \
        VIDEO.mp4 PORTRAIT.png SORTIE.mp4 [--yeux] [--32]

Pour chaque image :
1. MediaPipe trouve les points du visage ; ceux du haut du visage (front, tempes, coins des yeux, nez), qui ne
   bougent pas quand il parle, donnent une première estimation du mouvement de tête vers le portrait
   (PORTRAIT_points.json, voir points.py).
2. Recalage fin par alignement d'image (ECC d'OpenCV, précis à une fraction de pixel) sur le front, les tempes et
   le nez du portrait ; yeux, sourcils et bouche exclus. Les points MediaPipe seuls tremblaient d'environ un pixel :
   les yeux sautaient (bug du 2026-12-04).
3. Lissage léger et centré dans le temps (gaussien, sans retard).
4. Option --yeux : recalage local de chaque œil sur ses coins (lissés), pour que l'œil reste dans l'orbite sculptée.
5. Option --32 : passe la vidéo de 16 à 32 images/s par interpolation de mouvement (filtre minterpolate de
   ffmpeg) : mouvements et clignements plus doux.
Bouche, yeux, sourcils restent animés.
Sorties, avec le son de la vidéo d'origine, encodées par ffmpeg : SORTIE.mp4 (H.264 + AAC) et SORTIE.webm
(VP9 + Opus ; le Chromium de Playwright, utilisé pour les tests, ne lit pas le H.264).
Affiche le mouvement résiduel avant et après (en pixels).
"""

import json
import subprocess
import sys
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions

MODELE = "D:/HILDEGARDE-outils/modeles/face_landmarker.task"
# Points du haut du visage (numérotation MediaPipe Face Mesh) : contour du front et des tempes,
# coins des yeux, arête et bout du nez. Ni la bouche ni la mâchoire.
STABLES = [10, 338, 297, 332, 284, 251, 389, 356, 454, 234, 127, 162, 21, 54, 103, 67, 109,
           33, 133, 362, 263, 168, 6, 197, 195, 5, 4, 1, 98, 327]
SIGMA = 1.0  # lissage temporel du mouvement de tête, en images (16 images/s) ; 2,0 essayé : le visage glisse davantage
SIGMA_YEUX = 2.0  # lissage du recalage local des yeux
# Contours des yeux et des sourcils (exclus de l'alignement fin, et repères du recalage des yeux).
OEIL_G = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
OEIL_D = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
SOURCILS = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46, 300, 293, 334, 296, 336, 285, 295, 282, 283, 276]
BOUCHE = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]

video, portrait, sortie = map(Path, sys.argv[1:4])
YEUX = "--yeux" in sys.argv
INTERPOLER = "--32" in sys.argv
lecteur = cv2.VideoCapture(str(video))
fps = lecteur.get(cv2.CAP_PROP_FPS)
images = []
while True:
    ok, im = lecteur.read()
    if not ok:
        break
    images.append(im)
h, w = images[0].shape[:2]
ref_tous = np.array(json.loads(portrait.with_name(portrait.stem + "_points.json").read_text()), np.float32)
ref_tous *= w / cv2.imread(str(portrait)).shape[1]
ref = ref_tous[STABLES]

# 1. Points de chaque image.
options = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=MODELE), num_faces=1,
                                       running_mode=vision.RunningMode.VIDEO)
points = []
with vision.FaceLandmarker.create_from_options(options) as reperes:
    for i, im in enumerate(images):
        res = reperes.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, cv2.COLOR_BGR2RGB)),
                                       int(i * 1000 / fps))
        points.append(np.array([(p.x * w, p.y * h) for p in res.face_landmarks[0]], np.float32)
                      if res.face_landmarks else None)
manquantes = sum(p is None for p in points)
print(f"{len(images)} images, {w}x{h}, {fps:g} images/s ; visage non trouvé dans {manquantes} images")

# 2. Mouvement de chaque image vers le portrait : estimation par les points, puis alignement fin (ECC).
gris_ref = cv2.cvtColor(cv2.resize(cv2.imread(str(portrait)), (w, h)), cv2.COLOR_BGR2GRAY)
masque = np.zeros((h, w), np.uint8)
cv2.fillConvexPoly(masque, cv2.convexHull(ref.astype(np.int32)), 255)
for zone in (OEIL_G, OEIL_D, SOURCILS[:10], SOURCILS[10:], BOUCHE):
    cv2.fillConvexPoly(masque, cv2.convexHull(ref_tous[zone].astype(np.int32)), 0)
masque = cv2.erode(masque, np.ones((9, 9), np.uint8))  # marge autour des zones exclues
critere = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6)
mouvements, echecs_ecc = [], 0
for im, p in zip(images, points):
    if p is None:
        mouvements.append(mouvements[-1] if mouvements else np.float32([[1, 0, 0], [0, 1, 0]]))
        continue
    M, _ = cv2.estimateAffinePartial2D(p[STABLES], ref, method=cv2.LMEDS)  # image -> portrait
    W = cv2.invertAffineTransform(M).astype(np.float32)  # portrait -> image (convention d'ECC)
    try:
        _, W = cv2.findTransformECC(gris_ref, cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), W, cv2.MOTION_AFFINE, critere, masque, 5)
    except cv2.error:
        echecs_ecc += 1  # on garde l'estimation par les points
    mouvements.append(W)
mouvements = np.array(mouvements)
print(f"alignement fin (ECC) : {len(images) - echecs_ecc - manquantes} images, {echecs_ecc} échecs")


def lisser(valeurs, sigma):
    """Moyenne gaussienne centrée dans le temps (pas de retard), bords répétés."""
    r = int(3 * sigma)
    noyau = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    noyau /= noyau.sum()
    etendu = np.concatenate([np.repeat(valeurs[:1], r, 0), valeurs, np.repeat(valeurs[-1:], r, 0)])
    return np.array([np.tensordot(noyau, etendu[i: i + 2 * r + 1], axes=1) for i in range(len(valeurs))])


lisses = lisser(mouvements, SIGMA)

# 3. Application (et 4. recalage local des yeux, en option).
stabilisees, pts_stab = [], []
for im, p, W in zip(images, points, lisses):
    st = cv2.warpAffine(im, W, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    stabilisees.append(st)
    pts_stab.append(None if p is None else cv2.transform(p[None], cv2.invertAffineTransform(W))[0])

if YEUX:
    grille_x, grille_y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    decalages = {}
    for nom, coins in (("g", [33, 133]), ("d", [362, 263])):
        d = np.array([(ref_tous[coins].mean(0) - q[coins].mean(0)) if q is not None else (0, 0) for q in pts_stab])
        decalages[nom] = (lisser(d, SIGMA_YEUX), ref_tous[coins].mean(0), np.linalg.norm(ref_tous[coins[0]] - ref_tous[coins[1]]))
    for i, st in enumerate(stabilisees):
        dx = np.zeros((h, w), np.float32)
        dy = np.zeros((h, w), np.float32)
        for d, centre, largeur in decalages.values():
            poids = np.exp(-((grille_x - centre[0]) ** 2 + (grille_y - centre[1]) ** 2) / (2 * (0.6 * largeur) ** 2))
            dx += poids * d[i][0]
            dy += poids * d[i][1]
        stabilisees[i] = cv2.remap(st, grille_x - dx, grille_y - dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    print("recalage local des yeux : décalage lissé max", {k: round(float(np.abs(v[0]).max()), 2) for k, v in decalages.items()}, "px")

ffmpeg = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", f"{fps:g}", "-i", "-",
     "-i", str(video), "-map", "0:v", "-map", "1:a",
     *(["-vf", "minterpolate=fps=32:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"] if INTERPOLER else []),
     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
     "-preset", "slow", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "128k", str(sortie)],
    stdin=subprocess.PIPE,
)
for st in stabilisees:
    ffmpeg.stdin.write(st.tobytes())
ffmpeg.stdin.close()
ffmpeg.wait()
webm = sortie.with_suffix(".webm")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(sortie), "-c:v", "libvpx-vp9", "-crf", "30", "-b:v", "0",
                "-row-mt", "1", "-c:a", "libopus", "-b:a", "96k", str(webm)], check=True)
print(sortie, webm)
