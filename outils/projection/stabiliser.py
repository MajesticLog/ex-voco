"""Stabilise une vidéo AURA sur le portrait de départ, pour la projeter sur le buste sans qu'elle « glisse ».

    uv run --python 3.12 --with mediapipe --with opencv-python-headless python outils/projection/stabiliser.py \
        VIDEO.mp4 PORTRAIT.png SORTIE.mp4

Pour chaque image : MediaPipe trouve les points du visage ; on ne garde que ceux du haut du visage (front, tempes,
coins des yeux, nez), qui ne bougent pas quand il parle. On calcule le petit mouvement de tête (déplacement,
rotation, échelle) qui les ramène sur les mêmes points du portrait (PORTRAIT_points.json, voir points.py), on le
lisse dans le temps pour éviter les tremblements, et on l'applique à l'image. Bouche, yeux, sourcils restent animés.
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
LISSAGE = 2  # demi-largeur de la moyenne glissante, en images (16 images/s)

video, portrait, sortie = map(Path, sys.argv[1:4])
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
        points.append(np.array([(p.x * w, p.y * h) for p in res.face_landmarks[0]], np.float32)[STABLES]
                      if res.face_landmarks else None)
manquantes = sum(p is None for p in points)
print(f"{len(images)} images, {w}x{h}, {fps:g} images/s ; visage non trouvé dans {manquantes} images")

# 2. Mouvement de chaque image vers le portrait (similitude : déplacement, rotation, échelle), puis lissage.
params = []
for p in points:
    if p is None:
        params.append(params[-1] if params else np.array([1, 0, 0, 0], np.float64))
        continue
    M, _ = cv2.estimateAffinePartial2D(p, ref, method=cv2.LMEDS)
    params.append(np.array([M[0, 0], M[1, 0], M[0, 2], M[1, 2]]))  # a, b, tx, ty  (a = s·cos, b = s·sin)
params = np.array(params)
lisse = np.array([params[max(0, i - LISSAGE): i + LISSAGE + 1].mean(0) for i in range(len(params))])


def matrice(a, b, tx, ty):
    return np.array([[a, -b, tx], [b, a, ty]], np.float32)


# 3. Application, et mesure du mouvement résiduel des points stables (écart moyen au portrait).
avant, apres = [], []
ffmpeg = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", f"{fps:g}", "-i", "-",
     "-i", str(video), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
     "-preset", "slow", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "128k", str(sortie)],
    stdin=subprocess.PIPE,
)
for im, p, (a, b, tx, ty) in zip(images, points, lisse):
    M = matrice(a, b, tx, ty)
    ffmpeg.stdin.write(cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).tobytes())
    if p is not None:
        avant.append(np.linalg.norm(p - ref, axis=1).mean())
        apres.append(np.linalg.norm(cv2.transform(p[None], M)[0] - ref, axis=1).mean())
ffmpeg.stdin.close()
ffmpeg.wait()
print(f"écart moyen des points stables au portrait : avant {np.mean(avant):.2f} px (max {np.max(avant):.2f}), "
      f"après {np.mean(apres):.2f} px (max {np.max(apres):.2f})")
echelle = np.hypot(params[:, 0], params[:, 1])
angle = np.degrees(np.arctan2(params[:, 1], params[:, 0]))
print(f"mouvement de tête corrigé : échelle {echelle.min():.3f}–{echelle.max():.3f}, rotation {angle.min():.2f}° à {angle.max():.2f}°")
webm = sortie.with_suffix(".webm")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(sortie), "-c:v", "libvpx-vp9", "-crf", "30", "-b:v", "0",
                "-row-mt", "1", "-c:a", "libopus", "-b:a", "96k", str(webm)], check=True)
print(sortie, webm)
