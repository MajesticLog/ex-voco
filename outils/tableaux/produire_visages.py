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
   joués par la page si le visiteur n'a pas cliqué sur « Parler » après 10 secondes.
5. avec --reponses : réponses enregistrées de l'œuvre (contenu/reponses_tableaux.md, ## OEUVRE_QUESTION_LANGUE), même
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

OEUVRES = {
    "charles7": {
        "voix": "cml-tts/fr/4193_3103_000004-0001_enhanced.wav",  # voix de Charles VII, choisie par Zoé le 2026-12-07
        "cadre": None,  # (x, y, côté) si MediaPipe ne trouve pas le visage
        "phrases": [
            ("french", "Je suis un portrait peint sur un panneau de chêne, au milieu du quinzième siècle. "
                       "On m'a longtemps cru l'œuvre d'un peintre grec inconnu."),
            ("french", "Mon peintre, Jean Fouquet, était allé à Rome. Il y avait fait le portrait d'un pape, "
                       "qui est aujourd'hui perdu. Voulez-vous que je vous parle de lui ?"),
            ("english", "I am a portrait, painted in oil on an oak panel. Today I hang in the Louvre, in Paris, "
                        "and people look at me all day long."),
        ],
        # Textes validés par Zoé le 2026-12-07.
        "saluts": {
            "fr": "Bonjour. Je suis le portrait du roi Charles sept, peint par Jean Fouquet. "
                  "Appuyez sur Parler si vous voulez me poser une question.",
            "en": "Hello. I am the portrait of King Charles the Seventh, painted by Jean Fouquet. "
                  "Press Talk if you would like to ask me a question.",
        },
    },
    "mostaert": {
        "voix": "cml-tts/fr/9834_9697_000150-0003_enhanced.wav",
        "voix_en": "vctk/p232_023.wav",  # anglais : accent britannique (VCTK, CC BY 4.0), demande de Zoé le 2026-12-08  # choisie par Zoé le 2026-12-07
        "cadre": None,
        "phrases": [
            ("french", "Je suis un petit portrait, peint à l'huile sur un panneau de chêne. "
                       "Mon cadre d'origine était taillé dans la même planche que moi."),
            ("french", "On ne sait pas qui m'a commandé, ni pourquoi. Un historien a proposé un nom, "
                       "mais ce n'est qu'une hypothèse. Voulez-vous que je vous en parle ?"),
            ("english", "I am a small portrait, painted in oil on an oak panel. "
                        "Today I hang in the Rijksmuseum, in Amsterdam."),
        ],
        # Brouillon de Claude, sur le modèle de Charles VII : à valider par Zoé.
        "saluts": {
            "fr": "Bonjour. Je suis le portrait d'un homme africain, peint par Jan Mostaert. "
                  "Appuyez sur Parler si vous voulez me poser une question.",
            "en": "Hello. I am the portrait of an African man, painted by Jan Mostaert. "
                  "Press Talk if you would like to ask me a question.",
        },
    },
    "fayoum_homme": {
        "voix": "cml-tts/fr/4482_3103_000063-0001_enhanced.wav",
        "voix_en": "vctk/p243_023.wav",  # anglais : accent britannique (VCTK, CC BY 4.0), demande de Zoé le 2026-12-08  # choisie par Zoé le 2026-12-07
        "cadre": None,
        "phrases": [
            ("french", "Je suis un portrait peint à l'encaustique sur un panneau de bois. "
                       "On ne connaît ni mon peintre, ni le nom de l'homme que je représente."),
            ("french", "J'ai près de mille neuf cents ans. Mon bois est abîmé sur les bords, "
                       "mais on voit encore la couronne dorée dans ses cheveux."),
            ("english", "I am a portrait painted in encaustic on a wooden panel. "
                        "Today I am kept at the Brooklyn Museum, in New York."),
        ],
        # Brouillon de Claude, sur le modèle des autres : à valider par Zoé.
        "saluts": {
            "fr": "Bonjour. Je suis le portrait d'un homme, peint en Égypte il y a près de mille neuf cents ans. "
                  "Appuyez sur Parler si vous voulez me poser une question.",
            "en": "Hello. I am the portrait of a man, painted in Egypt nearly nineteen hundred years ago. "
                  "Press Talk if you would like to ask me a question.",
        },
    },
    "fayoum_femme": {
        "voix": "cml-tts/fr/7591_6742_000149-0002_enhanced.wav",
        "voix_en": "vctk/p231_023.wav",  # anglais : accent britannique (VCTK, CC BY 4.0), demande de Zoé le 2026-12-08  # choisie par Zoé le 2026-12-07
        "cadre": None,
        "phrases": [
            ("french", "Je suis un portrait peint à l'encaustique sur un panneau de bois, "
                       "au temps de l'empereur Néron. On ne connaît pas le nom de la femme que je représente."),
            ("french", "Elle porte un manteau bleu, des boucles d'oreilles et un collier dorés. "
                       "Voulez-vous savoir où je suis conservé ?"),
            ("english", "I am a portrait painted in encaustic on a wooden panel. "
                        "Today I am kept at the Metropolitan Museum, in New York."),
        ],
        # Brouillon de Claude, sur le modèle des autres : à valider par Zoé.
        "saluts": {
            "fr": "Bonjour. Je suis le portrait d'une femme au manteau bleu, peint en Égypte au temps de Néron. "
                  "Appuyez sur Parler si vous voulez me poser une question.",
            "en": "Hello. I am the portrait of a woman in a blue mantle, painted in Egypt in the time of Nero. "
                  "Press Talk if you would like to ask me a question.",
        },
    },
    "pisanello": {
        "voix": "cml-tts/fr/12205_11650_000004-0002_enhanced.wav",
        "voix_en": "vctk/p229_023.wav",  # anglais : accent britannique (VCTK, CC BY 4.0), demande de Zoé le 2026-12-08  # choisie par Zoé le 2026-12-07
        "cadre": None,
        # Cadrage du premier essai (tableaux_tests/Pisanello_016.jpg, carré 168, 60, 672), sur lequel Zoé a placé
        # l'animation dans Krita : chaque nouvelle vidéo part de la même image, le placement reste valable.
        "manuel": {"cadre": "essais/tableaux/pisanello", "place": "tableaux_tests/Pisanello_place.png",
                   "masque": "tableaux_tests/Pisanello_mask.png"},
        "phrases": [
            ("french", "Je suis peint à l'huile sur un panneau de peuplier. On m'a longtemps cru l'œuvre "
                       "d'un autre peintre, Piero della Francesca."),
            ("french", "On ne sait pas qui est la jeune femme que je représente. Trois noms sont proposés, "
                       "mais aucun n'est certain. Voulez-vous les connaître ?"),
            ("english", "I am a portrait, painted in oil on a poplar panel. "
                        "The Louvre bought me in eighteen ninety-three."),
        ],
        # Brouillon de Claude, sur le modèle de Charles VII : à valider par Zoé.
        "saluts": {
            "fr": "Bonjour. Je suis le portrait d'une princesse de la maison d'Este, peint par Pisanello. "
                  "Appuyez sur Parler si vous voulez me poser une question.",
            "en": "Hello. I am the portrait of a princess of the House of Este, painted by Pisanello. "
                  "Press Talk if you would like to ask me a question.",
        },
    },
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
    texte = (RACINE / "contenu" / "reponses_tableaux.md").read_text(encoding="utf-8")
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
        subprocess.run(["uvx", "--system-certs", "pocket-tts", "generate", "--language", langue,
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
