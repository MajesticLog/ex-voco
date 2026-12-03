"""Envoie une édition d'image Qwen-Image-Edit 2511 à un serveur ComfyUI local (API), attend le résultat
et le copie dans le projet.

    python outils/comfyui/editer.py IMAGE CONSIGNE.txt SORTIE.png [graine] [IMAGE2 [IMAGE3]]

IMAGE2, IMAGE3 : images supplémentaires (carte de profondeur, de contours, référence de couleurs),
vues par Qwen comme image2 et image3 dans la consigne.

Le workflow `qwen_edit_api.json` (à côté) reprend le workflow API de Zoé
`SHORT_harmonisation_qwen_photo_reelle_api.json` : GGUF Q4_K_M + LoRA Lightning 4 étapes, 1024×1024, 6 pas.
"""

import json
import shutil
import sys
import time
import urllib.request
import uuid
from pathlib import Path

SERVEUR = "http://127.0.0.1:8188"
COMFY = Path("D:/COMFYUI")
ICI = Path(__file__).resolve().parent


def api(chemin, donnees=None):
    req = urllib.request.Request(
        SERVEUR + chemin,
        data=json.dumps(donnees).encode() if donnees is not None else None,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        return json.load(r)


image, consigne, sortie = Path(sys.argv[1]), Path(sys.argv[2]).read_text(encoding="utf-8").strip(), Path(sys.argv[3])
graine = int(sys.argv[4]) if len(sys.argv) > 4 else 1
autres = [Path(a) for a in sys.argv[5:7]]

# L'image d'entrée doit être dans le dossier input de ComfyUI.
(COMFY / "input" / "hildegarde").mkdir(parents=True, exist_ok=True)
for im in [image, *autres]:
    shutil.copy(im, COMFY / "input" / "hildegarde" / im.name)

wf = json.loads((ICI / "qwen_edit_api.json").read_text(encoding="utf-8"))
wf["8"]["inputs"]["image"] = f"hildegarde/{image.name}"
wf["10"]["inputs"]["prompt"] = consigne
wf["14"]["inputs"]["seed"] = graine
wf["16"]["inputs"]["filename_prefix"] = f"hildegarde/{sortie.stem}"
# Images supplémentaires : un chargeur et une mise à l'échelle par image, branchés sur image2, image3
# des deux encodeurs de texte (positif 10 et négatif 11).
for i, im in enumerate(autres, start=2):
    charge, echelle = f"{100 + i}", f"{200 + i}"
    wf[charge] = {"class_type": "LoadImage", "inputs": {"image": f"hildegarde/{im.name}"}}
    wf[echelle] = {"class_type": "ImageScaleToTotalPixels", "inputs": {
        "image": [charge, 0], "upscale_method": "lanczos", "megapixels": 1.0, "resolution_steps": 1}}
    for enc in ("10", "11"):
        wf[enc]["inputs"][f"image{i}"] = [echelle, 0]

t0 = time.time()
id_ = api("/prompt", {"prompt": wf, "client_id": str(uuid.uuid4())})["prompt_id"]
while True:
    h = api(f"/history/{id_}")
    if id_ in h:
        break
    time.sleep(2)
statut = h[id_].get("status", {})
if statut.get("status_str") != "success":
    sys.exit(f"Échec : {json.dumps(statut, ensure_ascii=False)[:2000]}")
img = h[id_]["outputs"]["16"]["images"][0]
source = COMFY / "output" / img["subfolder"] / img["filename"]
sortie.parent.mkdir(parents=True, exist_ok=True)
shutil.copy(source, sortie)
print(f"{sortie} ({time.time() - t0:.0f} s, graine {graine})")
