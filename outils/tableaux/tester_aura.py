"""Essai « parler à une œuvre » : AURA sur des portraits peints (dossier tableaux_tests/).

    python outils/tableaux/tester_aura.py [NOM ...]

Pour chaque tableau (tous, ou seulement les NOM donnés) :
1. voix Pocket TTS, féminine ou masculine selon le modèle du tableau, même phrase neutre pour tous
   -> essais/tableaux/voix_f.wav, voix_h.wav ;
2. cadrage sur le visage (outils/tableaux/cadrer.py) -> essais/tableaux/NOM/cadre.png ;
3. vidéo AURA (bf16, décodage VAE image par image, comme produire.py) sur l'image brute et sur l'image cadrée
   -> essais/tableaux/NOM/brut.mp4, cadre.mp4.
Une étape déjà faite (fichier présent) est sautée : supprimer le fichier pour la refaire.
Les images et les vidéos restent hors de git (essais d'apparence, droits des fichiers images non vérifiés un par un).
"""

import os
import subprocess
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
OUTILS = Path("D:/HILDEGARDE-outils")
VOIX = OUTILS / "hf-cache/models--kyutai--tts-voices/snapshots"
SOURCE = RACINE / "tableaux_tests"
SORTIES = RACINE / "essais" / "tableaux"
PHRASE = ("Bonjour. Je suis un tableau ancien. Aujourd'hui, un modèle d'animation me prête un visage qui parle, "
          "pour un essai.")
# Voix cml-tts/fr (CC BY 4.0) : 12080 = féminine (225 Hz médian), 1406 = masculine (voix du buste).
VOIX_FICHIERS = {"f": "12080_11650_000047-0001_enhanced.wav", "h": "1406_1028_000009-0003_enhanced.wav"}

# nom court -> (fichier, voix). Identifications à l'œil, à confirmer.
TABLEAUX = {
    "joconde": ("03271.jpg", "f"),
    "fayoum": ("104641206_o.jpg", "h"),
    "charles7": ("110378290_o.jpg", "h"),
    "philippe_le_bon": ("1687876823.jpg", "h"),
    "artemisia": ("2132-1.jpg!Portrait.jpg", "f"),
    "bronzino": ("Agnolo_Bronzino_-_Maria_(di_Cosimo_I)_de'_Medici.jpg", "f"),
    "petrus_christus": ("Petrus_Christus_-_Portrait_of_a_Young_Woman_-_Google_Art_Project.jpg", "f"),
    "pisanello": ("Pisanello_016.jpg", "f"),
    "modigliani": ("main-image-9-e1646070483638.jpg", "f"),
    # Ajoutés par Zoé (2026-12-07) pour l'enquête sur les clignements : personnes à peau foncée.
    "mostaert": ("African_man_portrait_Mostaert.jpg", "h"),
    "theoderich": ("Meister_Theoderich_von_Prag_024.jpg", "h"),
    # Cadrage large (2026-12-07) : visages déformés avec le cadrage serré ; la version brute n'est pas refaite.
    "joconde_large": ("03271.jpg", "f"),
    "bronzino_large": ("Agnolo_Bronzino_-_Maria_(di_Cosimo_I)_de'_Medici.jpg", "f"),
    "petrus_christus_large": ("Petrus_Christus_-_Portrait_of_a_Young_Woman_-_Google_Art_Project.jpg", "f"),
    # Même portrait que « fayoum », en haute définition : photo de Sailko au Brooklyn Museum, Wikimedia Commons,
    # CC BY-SA 3.0 (choisie par Zoé le 2026-12-07). Clignera-t-il avec plus de détail sur les yeux ?
    "fayoum_hd": ("Fayoum_homme_Commons_Sailko.jpg", "h"),
    # Femme au manteau bleu, Met 2013.438, image du Met (Open Access, CC0) via Commons (demandée par Zoé, 2026-12-07).
    "fayoum_femme": ("Fayoum_femme_MET_DP310140.jpg", "f"),
}
# Cadrages à la main (x, y, côté) quand MediaPipe ne trouve pas le visage.
CADRES_MANUELS = {"pisanello": (168, 60, 672), "theoderich": (95, 30, 600)}  # theoderich : MediaPipe ne trouve pas ce visage très sombre
# Facteur de cadrage (côté du carré / hauteur du visage) quand il diffère de celui de cadrer.py (2,2).
FACTEURS = {"joconde_large": 3.5, "bronzino_large": 3.5, "petrus_christus_large": 3.5}
choisis = sys.argv[1:] or list(TABLEAUX)

env = dict(os.environ)
env.pop("SSLKEYLOGFILE", None)
env_aura = dict(env, NO_TORCH_COMPILE="1", HF_HUB_CACHE=str(OUTILS / "hf-cache"), HF_HUB_OFFLINE="1",
                REQUESTS_CA_BUNDLE=str(OUTILS / "ca-bundle.pem"), SSL_CERT_FILE=str(OUTILS / "ca-bundle.pem"),
                PYTHONIOENCODING="utf-8")
SORTIES.mkdir(parents=True, exist_ok=True)

for cle, nom in VOIX_FICHIERS.items():
    wav = SORTIES / f"voix_{cle}.wav"
    if not wav.exists():
        voix = next(VOIX.glob(f"*/cml-tts/fr/{nom}"))
        subprocess.run(["uvx", "--system-certs", "--with", "tokenizers==0.23.3", "pocket-tts==4.0.1", "generate", "--language", "french", "--voice", str(voix),
                        "--text", PHRASE, "--output-path", str(wav)], check=True, env=env)

for nom in choisis:
    fichier, cle = TABLEAUX[nom]
    dossier = SORTIES / nom
    dossier.mkdir(exist_ok=True)
    image, cadre, wav = SOURCE / fichier, dossier / "cadre.png", SORTIES / f"voix_{cle}.wav"
    print(f"== {nom} ({fichier}, voix {cle})", flush=True)
    if not cadre.exists():
        r = subprocess.run(["uv", "run", "--system-certs", "--python", "3.12", "--with", "mediapipe",
                            "--with", "opencv-python-headless", "python", str(RACINE / "outils/tableaux/cadrer.py"),
                            str(image), str(cadre), *map(str, CADRES_MANUELS.get(nom, ())),
                            *(["--facteur", str(FACTEURS[nom])] if nom in FACTEURS else [])], env=dict(env, PYTHONIOENCODING="utf-8"), cwd=RACINE)
        if r.returncode != 0:
            print("   pas de cadrage : seule la version brute sera faite", flush=True)
    for version, source in (("brut", image), ("cadre", cadre)):
        mp4 = dossier / f"{version}.mp4"
        if mp4.exists() or not source.exists() or (version == "brut" and nom in FACTEURS):
            continue
        t0 = time.time()
        subprocess.run(["uv", "run", "--system-certs", "--project", "aura", "python", "essai_memoire.py",
                        str(source), str(wav), str(mp4), "--bf16", "--vae1"], check=True, env=env_aura, cwd=OUTILS)
        print(f"   {version} : {time.time() - t0:.0f} s", flush=True)
    for mp4 in dossier.glob("*.mp4"):  # WebM pour Firefox, comme pour le site
        webm = mp4.with_suffix(".webm")
        if not webm.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-c:v", "libvpx-vp9", "-crf", "30", "-b:v", "0",
                            "-row-mt", "1", "-c:a", "libopus", "-b:a", "96k", str(webm)], check=True)

# Page de comparaison : le tableau d'origine, puis les vidéos brute et cadrée de chaque tableau.
lignes = []
for nom, (fichier, cle) in TABLEAUX.items():
    cases = [f'<figure><img src="../../tableaux_tests/{fichier.replace("\'", "%27")}" alt=""><figcaption>{nom} : original</figcaption></figure>']
    for version in ("brut", "cadre", "recompose"):  # recompose : outils/tableaux/recomposer.py
        if (SORTIES / nom / f"{version}.mp4").exists():
            cases.append(f'<figure><video controls preload="metadata" data-v="{nom}/{version}">'
                         f'<source src="{nom}/{version}.webm" type="video/webm"><source src="{nom}/{version}.mp4" type="video/mp4">'
                         f'</video><figcaption>{version} (voix {cle})</figcaption></figure>')
        elif version != "recompose":
            cases.append(f"<figure><p>pas de vidéo {version}</p></figure>")
    lignes.append(f'<section>{"".join(cases)}</section>')
(SORTIES / "comparer.html").write_text(f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>AURA sur des tableaux</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body {{ font-family: sans-serif; margin: 1rem; background: #222; color: #eee; }}
section {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .5rem; margin-bottom: 1.5rem; }}
figure {{ margin: 0; }} img, video {{ width: 100%; max-height: 60vh; object-fit: contain; background: #000; }}
figcaption {{ font-size: .9rem; }}
</style></head><body>
<h1>AURA sur des portraits peints (essai local)</h1>
<p>Phrase : « {PHRASE} » Voix Pocket TTS cml-tts/fr 12080 (f) et 1406 (h). Vidéos AURA-1.3B, 576 px, 16 images/s ; brut et cadré sans retouche ; recomposé : visage cadré stabilisé, harmonisé (couleurs, texture du tableau) et remis dans le tableau entier, 32 images/s.</p>
{chr(10).join(lignes)}
</body></html>
""", encoding="utf-8")
print("fini")
