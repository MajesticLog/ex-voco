"""Publie le site sur le Space Hugging Face statique (ex-voco), en un seul commit.

Usage (depuis la racine du projet, compte HF déjà connecté par `hf auth login`) :
    uv run --system-certs --with huggingface_hub python outils/hebergement/publier_space.py [--essai]
--essai : prépare le dossier et liste les fichiers, sans rien envoyer.

Contenu du Space (la page charge le buste par « ../3D/ » : à la racine du Space, cela donne « /3D/ ») :
    site/*                     -> /            (index.html, direct.js, images, vidéos…)
    3D/reliquary_bust.glb      -> /3D/reliquary_bust.glb
    CREDITS.md                 -> /CREDITS.md
    outils/hebergement/space_README.md -> /README.md  (en-tête du Space : sdk static)
Les fichiers du Space absents de cette liste sont supprimés. Aucune clé ici : elle est donnée dans le lien (?cle=).
"""

import shutil
import sys
import tempfile
from pathlib import Path

SPACE = "Potiron/ex-voco"
RACINE = Path(__file__).resolve().parents[2]


def preparer(dossier: Path):
    shutil.copytree(RACINE / "site", dossier, dirs_exist_ok=True)
    (dossier / "3D").mkdir()
    shutil.copy2(RACINE / "3D" / "reliquary_bust.glb", dossier / "3D" / "reliquary_bust.glb")
    shutil.copy2(RACINE / "CREDITS.md", dossier / "CREDITS.md")
    shutil.copy2(RACINE / "outils" / "hebergement" / "space_README.md", dossier / "README.md")


with tempfile.TemporaryDirectory() as tmp:
    dossier = Path(tmp)
    preparer(dossier)
    fichiers = sorted(p for p in dossier.rglob("*") if p.is_file())
    taille = sum(p.stat().st_size for p in fichiers) / 1e6
    print(f"{len(fichiers)} fichiers, {taille:.1f} Mo")
    if "--essai" in sys.argv:
        for p in fichiers:
            print("  ", p.relative_to(dossier).as_posix())
        sys.exit(0)
    from huggingface_hub import HfApi

    api = HfApi()
    api.create_repo(SPACE, repo_type="space", space_sdk="static", exist_ok=True)
    info = api.upload_folder(folder_path=dossier, repo_id=SPACE, repo_type="space", delete_patterns="*",
                             commit_message="Publication du site (outils/hebergement/publier_space.py)")
    print(info)
    print(f"https://{SPACE.lower().replace('/', '-')}.static.hf.space")  # Space statique : pas .hf.space (404)
