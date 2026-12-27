"""Copie le site sur la machine de la carte graphique (/srv/ex-voco), servi par Caddy et Tailscale Funnel.

Usage (depuis PowerShell : c'est le ssh de Windows qui a la clé) :
    $env:EX_VOCO_SERVEUR = "root@ADRESSE_DU_SERVEUR"
    python outils/hebergement/deployer_serveur.py
Même contenu que le Space (voir publier_space.py) : site/ à la racine, 3D/reliquary_bust.glb, CREDITS.md.
L'archive est décompressée à côté puis échangée avec l'ancien dossier : pas de site à moitié copié.
Adresse publique : https://ex-voco.tailabaf03.ts.net (la conversation demande ?cle=…).
"""

import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

HOTE = os.environ.get("EX_VOCO_SERVEUR")
if not HOTE:
    sys.exit("Variable EX_VOCO_SERVEUR absente : donner la machine, par exemple root@ADRESSE_DU_SERVEUR")
RACINE = Path(__file__).resolve().parents[2]

with tempfile.TemporaryDirectory() as tmp:
    dossier = Path(tmp) / "site"
    shutil.copytree(RACINE / "site", dossier)
    (dossier / "3D").mkdir()
    shutil.copy2(RACINE / "3D" / "reliquary_bust.glb", dossier / "3D" / "reliquary_bust.glb")
    shutil.copy2(RACINE / "CREDITS.md", dossier / "CREDITS.md")
    archive = Path(tmp) / "site.tar.gz"
    with tarfile.open(archive, "w:gz") as t:
        t.add(dossier, arcname="ex-voco")
    print(f"archive : {archive.stat().st_size / 1e6:.1f} Mo")
    subprocess.run(["scp", "-q", str(archive), f"{HOTE}:/tmp/ex-voco.tar.gz"], check=True)
    subprocess.run(["ssh", HOTE, "set -e; rm -rf /srv/ex-voco.new && mkdir /srv/ex-voco.new && "
                    "tar -xzf /tmp/ex-voco.tar.gz -C /srv/ex-voco.new --strip-components=1 && "
                    "chmod -R a+rX /srv/ex-voco.new && rm -rf /srv/ex-voco.old && "
                    "(mv /srv/ex-voco /srv/ex-voco.old 2>/dev/null || true) && mv /srv/ex-voco.new /srv/ex-voco && "
                    "rm -rf /srv/ex-voco.old /tmp/ex-voco.tar.gz && ls /srv/ex-voco | head -20"], check=True)
print("https://ex-voco.tailabaf03.ts.net")
