"""Mesure l'agitation de la tête dans des vidéos AURA d'un tableau, par rapport au visage peint (cadre.png).

    uv run --python 3.12 --with mediapipe --with opencv-python-headless python outils/tableaux/mouvement_tete.py \
        DOSSIER_TABLEAU VIDEO.mp4 [...]

DOSSIER_TABLEAU contient cadre.png et cadre_points.json (outils/projection/points.py).
Pour chaque image (MediaPipe) :
- rotation 3D : position du bout du nez entre les bords gauche et droit du visage (0,5 = centré), comparée au tableau ;
  ce mouvement, la stabilisation 2D ne peut pas l'annuler ;
- déformation : écart de forme du contour du visage (ovale) après alignement (similitude) sur le tableau,
  en % de la largeur du visage ; c'est ce qui rend un visage « difforme » une fois remis dans le tableau ;
- mouvement à plat : rotation (degrés) et zoom (%) de cet alignement ; la stabilisation les compense.
Affiche, par vidéo, la médiane et le 95e percentile de chaque mesure : plus c'est bas, plus la vidéo se recompose bien.
"""

import json
import sys
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions

MODELE = "D:/HILDEGARDE-outils/modeles/face_landmarker.task"
OVALE = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149,
         150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
NEZ, BORD_G, BORD_D = 1, 234, 454


def lacet(p):
    """Position du bout du nez entre les bords du visage (0,5 = de face)."""
    return (p[NEZ, 0] - p[BORD_G, 0]) / (p[BORD_D, 0] - p[BORD_G, 0])


def mesurer(p, ref):
    M, _ = cv2.estimateAffinePartial2D(p[OVALE], ref[OVALE], method=cv2.LMEDS)
    alignes = cv2.transform(p[OVALE][None], M)[0]
    largeur = np.linalg.norm(ref[BORD_D] - ref[BORD_G])
    deformation = np.sqrt(np.mean(np.sum((alignes - ref[OVALE]) ** 2, axis=1))) / largeur * 100
    zoom = (np.hypot(M[0, 0], M[1, 0]) - 1) * 100
    angle = np.degrees(np.arctan2(M[1, 0], M[0, 0]))
    return abs(lacet(p) - lacet(ref)) * 100, deformation, abs(angle), abs(zoom)


dossier = Path(sys.argv[1])
ref = np.array(json.loads((dossier / "cadre_points.json").read_text()), np.float32)
options = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=MODELE), num_faces=1,
                                       running_mode=vision.RunningMode.VIDEO)
print(f"{'vidéo':28} {'rotation 3D':>14} {'déformation':>14} {'rotation plane':>15} {'zoom':>12}")
print(f"{'':28} {'méd. / p95 (%)':>14} {'méd. / p95 (%)':>14} {'méd. / p95 (°)':>15} {'méd. / p95':>12}")
for chemin in sys.argv[2:]:
    cap = cv2.VideoCapture(chemin)
    fps = cap.get(cv2.CAP_PROP_FPS) or 16
    mesures, n = [], 0
    with vision.FaceLandmarker.create_from_options(options) as reperes:
        while True:
            ok, im = cap.read()
            if not ok:
                break
            res = reperes.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, cv2.COLOR_BGR2RGB)),
                                           int(n * 1000 / fps))
            n += 1
            if res.face_landmarks:
                h, w = im.shape[:2]
                p = np.array([(q.x * w, q.y * h) for q in res.face_landmarks[0]], np.float32)
                mesures.append(mesurer(p, ref * (w / cv2.imread(str(dossier / "cadre.png")).shape[1])))
    m = np.array(mesures)
    med, p95 = np.median(m, 0), np.percentile(m, 95, 0)
    cases = "".join(f" {a:6.1f} / {b:5.1f}" for a, b in zip(med, p95))
    print(f"{Path(chemin).name:28}{cases}  ({n - len(m)} images sans visage)")
