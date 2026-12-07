"""Masque de la projection du buste : seulement le centre du visage (sourcils, yeux, nez, bouche).

    uv run --system-certs --python 3.12 --with opencv-python-headless python outils/projection/masque_centre.py

Demande de Zoé (2026-12-07) : les oreilles et le menton se déforment, le cou rend mal ; le reste du buste garde
sa polychromie d'origine. Enveloppe convexe de points MediaPipe du portrait projeté, élargie de 6 px, bord adouci
(flou 9 px), à 512 px. Écrit essais/bug_debord/masque_centre.png (à copier dans site/projection/masque_centre.png)
et une comparaison avec l'ancien masque (ovale, site/projection/masque_ovale.png) dans le dossier temporaire.
"""
import json, cv2, numpy as np
P = np.array(json.load(open("essais/projection/E_deux_cartes_g2_sc_points.json")))  # 478 points MediaPipe, portrait 1024
portrait = cv2.imread("site/projection/portrait.jpg")
actuel = cv2.imread("site/projection/masque_ovale.png", 0)
# Zone centrale : sourcils, yeux, nez, bouche ; ni oreilles, ni bas du menton, ni cou.
IDX = [70, 63, 105, 66, 107, 336, 296, 334, 293, 300,   # sourcils
       33, 263, 130, 359,                                # coins extérieurs des yeux
       116, 345, 50, 280,                                # pommettes sous les yeux
       205, 425, 187, 411,                               # joues près du nez
       61, 291, 57, 287,                                 # coins de la bouche
       17, 18, 200]                                      # sous la lèvre (au-dessus du menton)
pts = (P[IDX] * 0.5).astype(np.int32)
m = np.zeros((512, 512), np.uint8)
cv2.fillConvexPoly(m, cv2.convexHull(pts), 255)
m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
m = cv2.GaussianBlur(m, (0, 0), 9)
cv2.imwrite("essais/bug_debord/masque_centre.png", m)
p = cv2.resize(portrait, (512, 512))
def voir(mm):
    o = (p * 0.35).astype(np.uint8); w = mm[..., None] / 255.0
    return (p * w + o * (1 - w)).astype(np.uint8)
cv2.imwrite("essais/bug_debord/masques.jpg", np.hstack([voir(actuel), voir(m)]))
print("couverture actuel", round((actuel > 128).mean(), 3), "centre", round((m > 128).mean(), 3))
