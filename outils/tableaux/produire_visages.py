"""Produit les visages parlants d'un tableau pour le site (conversation en direct) : vidéos muettes du seul visage.

    PYTHONIOENCODING=utf-8 python outils/tableaux/produire_visages.py OEUVRE [--reponses]

Pendant le direct, la page pose une de ces vidéos sur l'image fixe tant que la voix du tableau a du volume
(comme le buste avec ses vidéos AURA muettes). Les vidéos sont muettes : la voix qui sert à les produire ne compte
que pour le mouvement des lèvres ; des phrases variées donnent des mouvements variés.
Étapes, pour OEUVRE décrite dans OEUVRES ci-dessous :
1. cadrage du visage sur site/tableaux/OEUVRE/tableau.jpg (outils/tableaux/cadrer.py) -> essais/tableaux/site_OEUVRE/ ;
2. pour chaque phrase : voix Pocket TTS, vidéo AURA sur le cadrage (mêmes réglages que produire.py) ;
3. recomposition (outils/tableaux/recomposer.py) -> site/tableaux/OEUVRE/parle_N.mp4 / .webm et visage.json ;
4. saluts (« saluts » ci-dessous) : même chaîne, avec le son remis sur le carré du visage -> salut_LANGUE.mp4 / .webm,
   « Bonjour ! » / « Hello! », joués par la page dès l'arrivée sur le tableau (2026-12-08).
5. avec --reponses : réponses enregistrées de l'œuvre (contenu/reponses_tour.md sur la branche tour-jean-sans-peur, ## OEUVRE_QUESTION_LANGUE), même
   chaîne avec le son -> reponse_QUESTION_LANGUE.mp4 / .webm, jouées en secours (pas de conversation en direct).
   Option à part : les textes doivent être validés par Zoé avant production.
Œuvre avec « manuel » (profil que MediaPipe ne trouve pas : Pisanello) : le cadrage est une image donnée, et la
recomposition se fait avec le placement et le masque faits à la main dans Krita (outils/tableaux/recomposer_manuel.py).
Une étape déjà faite (fichier présent) est sautée. Bibliothèque standard seulement.
"""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
OUTILS = Path("D:/HILDEGARDE-outils")
VOIX = OUTILS / "hf-cache/models--kyutai--tts-voices/snapshots"
MP = ["uv", "run", "--system-certs", "--python", "3.12", "--with", "mediapipe", "--with", "opencv-python-headless", "python"]

# Version tour Jean-sans-Peur (branche tour-jean-sans-peur, 2026-12-22) : réponses enregistrées seulement, pas de
# vidéos « parle » (conversation en direct) ni de bonjour. Voix reprises des œuvres de la version Kyutai (choix de Zoé,
# 2026-12-22 : démonstration pour la tour, voix à revoir plus tard) ; les œuvres d'origine sont sur la branche main.
VOIX_CHARLES7 = {"voix": "cml-tts/fr/4193_3103_000004-0001_enhanced.wav"}  # anglais avec la même voix française
VOIX_MOSTAERT = {"voix": "cml-tts/fr/9834_9697_000150-0003_enhanced.wav", "voix_en": "vctk/p232_023.wav"}
VOIX_FAYOUM_HOMME = {"voix": "cml-tts/fr/4482_3103_000063-0001_enhanced.wav", "voix_en": "vctk/p243_023.wav"}
VOIX_PISANELLO = {"voix": "cml-tts/fr/12205_11650_000004-0002_enhanced.wav", "voix_en": "vctk/p229_023.wav"}
VOIX_FAYOUM_FEMME = {"voix": "cml-tts/fr/7591_6742_000149-0002_enhanced.wav", "voix_en": "vctk/p231_023.wav"}
OEUVRES = {
    "jean_sans_peur": {**VOIX_CHARLES7, "cadre": None, "phrases": []},
    "philippe_le_hardi": {**VOIX_MOSTAERT, "cadre": None, "phrases": []},
    "philippe_le_bon": {**VOIX_FAYOUM_HOMME, "cadre": None, "phrases": []},
    "marguerite_de_baviere": {**VOIX_PISANELLO, "cadre": None, "phrases": []},
    "isabelle_de_portugal": {**VOIX_FAYOUM_FEMME, "cadre": None, "phrases": []},
}

oeuvre = sys.argv[1]
conf = OEUVRES[oeuvre]
site = RACINE / "site" / "tableaux" / oeuvre
travail = RACINE / "essais" / "tableaux" / f"site_{oeuvre}"
travail.mkdir(parents=True, exist_ok=True)
tableau = site / "tableau.jpg"
env = dict(os.environ)
env.pop("SSLKEYLOGFILE", None)
env["PYTHONIOENCODING"] = "utf-8"
env_aura = dict(env, NO_TORCH_COMPILE="1", HF_HUB_CACHE=str(OUTILS / "hf-cache"), HF_HUB_OFFLINE="1",
                REQUESTS_CA_BUNDLE=str(OUTILS / "ca-bundle.pem"), SSL_CERT_FILE=str(OUTILS / "ca-bundle.pem"))

cadre = travail / "cadre.png"
manuel = conf.get("manuel")
if manuel and not cadre.exists():
    for f in ("cadre.png", "cadre.json"):
        shutil.copy(RACINE / manuel["cadre"] / f, travail / f)
if not cadre.exists():
    subprocess.run([*MP, str(RACINE / "outils/tableaux/cadrer.py"), str(tableau), str(cadre),
                    *map(str, conf["cadre"] or ())], check=True, env=env, cwd=RACINE)
voix = next(VOIX.glob(f"*/{conf['voix']}"))
# Anglais : voix britannique pour les œuvres non françaises (Zoé, 2026-12-08) ; Charles VII garde sa voix française.
voix_en = next(VOIX.glob(f"*/{conf['voix_en']}")) if conf.get("voix_en") else voix

LANGUES = {"fr": "french", "en": "english"}
travaux = [(f"parle_{n}", langue, phrase) for n, (langue, phrase) in enumerate(conf["phrases"], 1)]
travaux += [(f"salut_{l}", LANGUES[l], phrase) for l, phrase in conf.get("saluts", {}).items()]
if "--reponses" in sys.argv:
    texte = (RACINE / "contenu" / "reponses_tour.md").read_text(encoding="utf-8")  # version tour
    for m in re.finditer(r"^## ([a-z0-9_]+)\n\n\*\*.*?\*\*\n\n(.*?)\n(?=\n## |\Z)", texte, re.M | re.S):
        ident, rep = m.group(1), m.group(2).strip()
        if ident.startswith(oeuvre + "_") and ident.count("_") == oeuvre.count("_") + 2:
            question_langue = ident[len(oeuvre) + 1:]
            travaux.append((f"reponse_{question_langue}", LANGUES[question_langue.rsplit("_", 1)[1]], rep))
for nom, langue, phrase in travaux:
    sortie = site / f"{nom}.webm"
    if sortie.exists():
        continue
    dossier = travail / nom
    dossier.mkdir(exist_ok=True)
    for f in ("cadre.png", "cadre.json"):
        shutil.copy(travail / f, dossier / f)
    wav, mp4 = dossier / "voix.wav", dossier / "cadre.mp4"
    if not wav.exists():
        # Versions épinglées (2026-12-22) : tokenizers 1.0.0 a retiré get_vocab_size, dont pocket-tts 4.0.1 a besoin
        # (« AttributeError: 'tokenizers.Tokenizer' object has no attribute 'get_vocab_size' »).
        subprocess.run(["uvx", "--system-certs", "--with", "tokenizers==0.23.3", "pocket-tts==4.0.1", "generate", "--language", langue,
                        "--voice", str(voix_en if langue == "english" else voix),
                        "--text", phrase, "--output-path", str(wav)], check=True, env=env)
    if not mp4.exists():
        subprocess.run(["uv", "run", "--system-certs", "--project", "aura", "python", "essai_memoire.py",
                        str(cadre), str(wav), str(mp4), "--bf16", "--vae1"], check=True, env=env_aura, cwd=OUTILS)
    if manuel:
        subprocess.run([*MP, str(RACINE / "outils/tableaux/recomposer_manuel.py"), str(tableau), str(mp4),
                        str(RACINE / manuel["place"]), str(RACINE / manuel["masque"]), str(dossier)],
                       check=True, env=env, cwd=RACINE)
    else:
        subprocess.run([*MP, str(RACINE / "outils/tableaux/recomposer.py"), str(tableau), str(dossier)],
                       check=True, env=env, cwd=RACINE)
    if nom.startswith(("salut", "reponse")):  # saluts et réponses gardent leur voix : on la remet sur le carré du visage
        for ext, audio in (("mp4", "aac"), ("webm", "libopus")):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dossier / f"visage.{ext}"), "-i", str(wav), "-map", "0:v",
                            "-map", "1:a", "-c:v", "copy", "-c:a", audio, "-shortest", str(site / f"{nom}.{ext}")], check=True)
    else:
        for ext in ("mp4", "webm"):
            shutil.copy(dossier / f"visage.{ext}", site / f"{nom}.{ext}")
    shutil.copy(dossier / "visage.json", site / "visage.json")
    print(f"{oeuvre} : {nom} prêt", flush=True)
print("fini")
