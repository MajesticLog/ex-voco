"""Repère les 478 points du visage (MediaPipe Face Landmarker) sur une ou plusieurs images.

    uv run --python 3.12 --with mediapipe --with opencv-python-headless python outils/projection/points.py IMAGE.png [...]

Écrit IMAGE_points.json (coordonnées en pixels) et IMAGE_points.jpg (points dessinés), à côté de chaque image.
Modèle : face_landmarker.task (Google, Apache 2.0), dans D:/HILDEGARDE-outils/modeles/ (hors du dépôt).
"""

import json
import sys
from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions

MODELE = "D:/HILDEGARDE-outils/modeles/face_landmarker.task"
options = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=MODELE), num_faces=1,
                                       min_face_detection_confidence=0.2, min_face_presence_confidence=0.2)
with vision.FaceLandmarker.create_from_options(options) as reperes:
    for chemin in map(Path, sys.argv[1:]):
        im = cv2.imread(str(chemin))
        h, w = im.shape[:2]
        res = reperes.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, cv2.COLOR_BGR2RGB)))
        if not res.face_landmarks:
            print(f"{chemin.name} : aucun visage trouvé")
            continue
        pts = [(p.x * w, p.y * h) for p in res.face_landmarks[0]]
        chemin.with_name(chemin.stem + "_points.json").write_text(json.dumps(pts))
        for x, y in pts:
            cv2.circle(im, (round(x), round(y)), 2, (0, 255, 0), -1)
        cv2.imwrite(str(chemin.with_name(chemin.stem + "_points.jpg")), im)
        print(f"{chemin.name} : {len(pts)} points")
