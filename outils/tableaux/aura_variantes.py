"""Essais contrôlés sur les clignements : une variante d'image ou une graine à la fois, AURA chargé une seule fois.

Lancé depuis D:/HILDEGARDE-outils (projet uv « aura »), comme essai_memoire.py :
    uv run --system-certs --project aura python D:/HILDEGARDE/outils/tableaux/aura_variantes.py

Question (2026-12-07, Zoé) : le portrait du Fayoum ne cligne pas des yeux, les autres si. Biais lié à la couleur de peau
(sous-représentation dans les données d'entraînement), style des yeux peints (grands, très ouverts), ou hasard ?
Variantes, à partir des cadrages de essais/tableaux/NOM/cadre.png :
- fayoum, petrus_christus : image d'origine, graines 1, 2, 3 (la graine 42 est déjà faite) -> hasard ;
- fayoum éclairci (gamma 0,55 sur R, V, B : même dessin, peau et fond plus clairs) et petrus_christus assombri
  (gamma 1,9) : graines 42, 1, 2, 3 -> effet de la clarté de la peau, toutes choses égales par ailleurs.
Sorties : essais/tableaux/variantes/NOM_VARIANTE_gGRAINE.mp4 (+ image de la variante en .png). Fichier présent : sauté.
Mêmes réglages que produire.py et tester_aura.py (bf16, décodage VAE image par image, même audio).
"""

import sys
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image

sys.path.insert(0, "aura")
from aura.pipeline import Aura  # noqa: E402
from generate import save_video  # noqa: E402

TABLEAUX = Path("D:/HILDEGARDE/essais/tableaux")
SORTIES = TABLEAUX / "variantes"
SORTIES.mkdir(exist_ok=True)


def gamma(chemin, g, sortie):
    if not sortie.exists():
        a = np.asarray(Image.open(chemin).convert("RGB"), dtype=np.float32) / 255
        Image.fromarray((np.clip(a ** g, 0, 1) * 255 + 0.5).astype(np.uint8)).save(sortie)
    return sortie


essais = []
if len(sys.argv) > 1:
    # Option (2026-12-07) : autres graines pour un tableau, pour garder la vidéo où la tête bouge le moins.
    #   ... aura_variantes.py NOM VOIX GRAINE [GRAINE ...]   (ex. joconde f 1 2 3)
    nom, voix, *graines = sys.argv[1:]
    essais = [(nom, "origine", TABLEAUX / nom / "cadre.png", voix, int(s)) for s in graines]
else:
    for nom, voix, variante, g in (("fayoum", "h", "eclairci", 0.55), ("petrus_christus", "f", "assombri", 1.9)):
        origine = TABLEAUX / nom / "cadre.png"
        autre = gamma(origine, g, SORTIES / f"{nom}_{variante}.png")
        essais += [(nom, "origine", origine, voix, s) for s in (1, 2, 3)]
        essais += [(nom, variante, autre, voix, s) for s in (42, 1, 2, 3)]

aura = Aura("aura-1.3b", text_encoder_device="cpu", dit_dtype=torch.bfloat16, vae_decode_group=1)
for nom, variante, image, voix, graine in essais:
    mp4 = SORTIES / f"{nom}_{variante}_g{graine}.mp4"
    if mp4.exists():
        continue
    t0 = time.perf_counter()
    audio = str(TABLEAUX / f"voix_{voix}.wav")
    save_video(str(mp4), aura.generate(str(image), audio, seed=graine), aura.fps, audio)
    print(f"{mp4.name} : {time.perf_counter() - t0:.0f} s", flush=True)
print("fini")
