"""Mesure les clignements d'yeux dans des vidéos (essai AURA sur tableaux).

    uv run --python 3.12 --with mediapipe --with opencv-python-headless python outils/tableaux/clignements.py VIDEO.mp4 [...]

Pour chaque image, avec MediaPipe Face Landmarker :
- ouverture des yeux (hauteur / largeur de l'œil, moyenne des deux yeux), calculée sur les points du visage ;
- score « eyeBlink » de MediaPipe (moyenne gauche/droite, 0 = ouvert, 1 = fermé).
Un clignement = un passage où l'ouverture tombe sous SEUIL × son médian (yeux ouverts), compté une fois.
Affiche aussi le nombre d'images sans visage trouvé : une mesure faussée par MediaPipe se verrait là.
Option --csv DOSSIER : écrit les courbes image par image (pour les regarder ou les tracer).
"""

import sys
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions

MODELE = "D:/HILDEGARDE-outils/modeles/face_landmarker.task"
SEUIL = 0.75  # 0,6 manquait les clignements à demi fermés (Modigliani, 0,67 ; 2026-12-07)
# Points MediaPipe : coins (extérieur, intérieur) et paupières (haut, bas) de chaque œil.
YEUX = [(33, 133, 159, 145), (263, 362, 386, 374)]

args = sys.argv[1:]
dossier_csv = None
if "--csv" in args:
    i = args.index("--csv")
    dossier_csv = Path(args[i + 1])
    dossier_csv.mkdir(parents=True, exist_ok=True)
    del args[i:i + 2]

options = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=MODELE), num_faces=1,
                                       output_face_blendshapes=True, running_mode=vision.RunningMode.VIDEO)
print(f"{'vidéo':32} {'images':>6} {'sans visage':>11} {'ouverture méd.':>14} {'min/méd.':>8} {'clignements':>11} {'eyeBlink max':>12}")
for chemin in args:
    cap = cv2.VideoCapture(chemin)
    fps = cap.get(cv2.CAP_PROP_FPS) or 16
    ouv, blink, sans = [], [], 0
    with vision.FaceLandmarker.create_from_options(options) as reperes:
        n = 0
        while True:
            ok, im = cap.read()
            if not ok:
                break
            res = reperes.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, cv2.COLOR_BGR2RGB)),
                                           int(n * 1000 / fps))
            n += 1
            if not res.face_landmarks:
                sans += 1
                ouv.append(np.nan); blink.append(np.nan)
                continue
            p = np.array([[q.x * im.shape[1], q.y * im.shape[0]] for q in res.face_landmarks[0]])
            ouv.append(np.mean([np.linalg.norm(p[h] - p[b]) / np.linalg.norm(p[e] - p[i]) for e, i, h, b in YEUX]))
            bs = {c.category_name: c.score for c in res.face_blendshapes[0]}
            blink.append((bs["eyeBlinkLeft"] + bs["eyeBlinkRight"]) / 2)
    ouv, blink = np.array(ouv), np.array(blink)
    med = np.nanmedian(ouv)
    ferme = ouv < SEUIL * med
    clignements = int(np.sum(ferme[1:] & ~ferme[:-1]) + (ferme[0] if len(ferme) else 0))
    nom = "/".join(Path(chemin).parts[-2:])
    print(f"{nom:32} {len(ouv):6d} {sans:11d} {med:14.3f} {np.nanmin(ouv) / med:8.2f} {clignements:11d} {np.nanmax(blink):12.2f}")
    if dossier_csv:
        lignes = ["image;temps_s;ouverture;eyeBlink"] + [f"{k};{k / fps:.3f};{o:.4f};{b:.3f}" for k, (o, b) in enumerate(zip(ouv, blink))]
        (dossier_csv / (nom.replace("/", "_").replace(".mp4", ".csv"))).write_text("\n".join(lignes), encoding="utf-8")
