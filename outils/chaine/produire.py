"""Produit les vidéos précalculées du buste à partir des réponses validées (contenu/reponses.md).

    python outils/chaine/produire.py [ID ...]

Pour chaque réponse (toutes, ou seulement les ID donnés) :
1. voix Pocket TTS (cml-tts/fr 1406 en français, vctk p227 en anglais, CC BY 4.0, sur le processeur) -> essais/parler/ID/voix.wav ;
2. vidéo AURA sur le portrait projeté (bf16, décodage VAE image par image) -> essais/parler/ID/video.mp4 ;
3. stabilisation sur le portrait, recalage des yeux, 32 images/s (outils/projection/stabiliser.py)
   -> site/projection/ID.mp4 et ID.webm.
Une étape déjà faite (fichier présent) est sautée : supprimer le fichier pour la refaire.
Bibliothèque standard seulement ; les outils sont lancés comme commandes externes.
"""

import os
import re
import subprocess
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
OUTILS = Path("D:/HILDEGARDE-outils")
VOIX = OUTILS / "hf-cache/models--kyutai--tts-voices/snapshots"
PORTRAIT = RACINE / "essais/projection/E_deux_cartes_g2_sc.png"
LANGUES = {"fr": "french", "en": "english"}

texte = (RACINE / "contenu" / "reponses.md").read_text(encoding="utf-8")
reponses = {m.group(1): m.group(2).strip() for m in re.finditer(r"^## ([a-z0-9_]+)\n\n\*\*.*?\*\*\n\n(.*?)\n(?=\n## |\Z)", texte, re.M | re.S)}
choisis = sys.argv[1:] or list(reponses)

env = dict(os.environ)
env.pop("SSLKEYLOGFILE", None)
env_aura = dict(env, NO_TORCH_COMPILE="1", HF_HUB_CACHE=str(OUTILS / "hf-cache"), HF_HUB_OFFLINE="1",
                REQUESTS_CA_BUNDLE=str(OUTILS / "ca-bundle.pem"), SSL_CERT_FILE=str(OUTILS / "ca-bundle.pem"),
                PYTHONIOENCODING="utf-8")
# Anglais : voix britannique VCTK p227 (CC BY 4.0 ; lieu de fabrication du buste inconnu ; Zoé, 2026-12-08).
VOIX_LANGUE = {"fr": next(VOIX.glob("*/cml-tts/fr/1406_1028_000009-0003_enhanced.wav")),
               "en": next(VOIX.glob("*/vctk/p227_023.wav"))}

for ident in choisis:
    rep, langue = reponses[ident], ident.rsplit("_", 1)[1]
    dossier = RACINE / "essais" / "parler" / ident
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / "reponse.txt").write_text(rep, encoding="utf-8")
    wav, mp4, sortie = dossier / "voix.wav", dossier / "video.mp4", RACINE / "site" / "projection" / f"{ident}.mp4"
    print(f"== {ident} : {rep[:60]}…", flush=True)
    if not wav.exists():
        t0 = time.time()
        subprocess.run(["uvx", "--system-certs", "--with", "tokenizers==0.23.3", "pocket-tts==4.0.1", "generate", "--language", LANGUES[langue], "--voice", str(VOIX_LANGUE[langue]),
                        "--text", rep, "--output-path", str(wav)], check=True, env=env)
        print(f"   voix {time.time() - t0:.0f} s", flush=True)
    if not mp4.exists():
        t0 = time.time()
        subprocess.run(["uv", "run", "--system-certs", "--project", "aura", "python", "essai_memoire.py",
                        str(PORTRAIT), str(wav), str(mp4), "--bf16", "--vae1"], check=True, env=env_aura, cwd=OUTILS)
        print(f"   vidéo AURA {time.time() - t0:.0f} s", flush=True)
    if not sortie.exists():
        t0 = time.time()
        subprocess.run(["uv", "run", "--system-certs", "--python", "3.12", "--with", "mediapipe", "--with", "opencv-python-headless",
                        "python", str(RACINE / "outils/projection/stabiliser.py"), str(mp4), str(PORTRAIT), str(sortie),
                        "--yeux", "--32"], check=True, env=dict(env, PYTHONIOENCODING="utf-8"), cwd=RACINE)
        print(f"   stabilisation {time.time() - t0:.0f} s", flush=True)
print("fini")
