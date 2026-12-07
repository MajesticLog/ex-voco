"""Cadre un tableau sur le visage, pour AURA : carré centré sur le visage, côté = FACTEUR × hauteur du visage.

    uv run --python 3.12 --with mediapipe --with opencv-python-headless python outils/tableaux/cadrer.py IMAGE SORTIE.png [X Y COTE] [--facteur F]

Le visage est trouvé par MediaPipe Face Landmarker (même modèle que outils/projection/stabiliser.py).
Le carré est un peu décalé vers le bas (on garde le cou, moins le haut de la coiffe) et réduit s'il sort de l'image.
--facteur F : côté du carré = F × hauteur du visage (2,2 par défaut ; 3,5 essayé le 2026-12-07 : cadrage serré
soupçonné de déformer les visages dans AURA).
Avec X Y COTE (pixels de l'image d'origine), le carré est donné à la main (profils que MediaPipe ne trouve pas).
Écrit aussi SORTIE.json : position du carré dans le tableau ({"x", "y", "cote"}), pour recomposer.py.
Si aucun visage n'est trouvé, le script le dit et s'arrête avec le code 2 (pas de cadrage au hasard).
"""

import json
import sys

import cv2
import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions

MODELE = "D:/HILDEGARDE-outils/modeles/face_landmarker.task"
FACTEUR = 2.2  # côté du carré / hauteur du visage (front-menton)
DECALAGE = 0.15  # centre du carré descendu de 15 % de la hauteur du visage

args = sys.argv[1:]
if "--facteur" in args:
    i = args.index("--facteur")
    FACTEUR = float(args[i + 1])
    del args[i:i + 2]
sys.argv[1:] = args
entree, sortie = sys.argv[1:3]
im = cv2.imdecode(__import__("numpy").fromfile(entree, dtype="uint8"), cv2.IMREAD_COLOR)  # chemins avec accents
h, w = im.shape[:2]
if len(sys.argv) == 6:
    x0, y0, cote = map(int, sys.argv[3:6])
    ok, data = cv2.imencode(".png", im[y0:y0 + cote, x0:x0 + cote])
    data.tofile(sortie)
    open(sortie.rsplit(".", 1)[0] + ".json", "w").write(json.dumps({"x": x0, "y": y0, "cote": cote}))
    print(f"cadrage à la main : carré {cote} px en ({x0}, {y0})")
    sys.exit(0)
options = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=MODELE), num_faces=1)
with vision.FaceLandmarker.create_from_options(options) as reperes:
    res = reperes.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, cv2.COLOR_BGR2RGB)))
if not res.face_landmarks:
    print(f"aucun visage trouvé : {entree}")
    sys.exit(2)
xs = [p.x * w for p in res.face_landmarks[0]]
ys = [p.y * h for p in res.face_landmarks[0]]
hv = max(ys) - min(ys)
cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2 + DECALAGE * hv
cote = min(FACTEUR * hv, w, h)
x0 = int(round(min(max(cx - cote / 2, 0), w - cote)))
y0 = int(round(min(max(cy - cote / 2, 0), h - cote)))
cote = int(cote)
decoupe = im[y0:y0 + cote, x0:x0 + cote]
ok, data = cv2.imencode(".png", decoupe)
data.tofile(sortie)
open(sortie.rsplit(".", 1)[0] + ".json", "w").write(json.dumps({"x": x0, "y": y0, "cote": cote}))
print(f"visage {max(xs) - min(xs):.0f}×{hv:.0f} px dans {w}×{h} ; carré {cote} px en ({x0}, {y0})")
