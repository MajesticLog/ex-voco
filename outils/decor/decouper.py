"""Découpe la chapelle de Montfred : ne garde que ce que le visiteur peut voir autour du buste, puis exporte
un glb dans le repère de la page (mètres, pied du socle à l'origine, visiteur côté +Z).

    blender -b --factory-startup -P outils/decor/decouper.py -- EGLISE.glb SORTIE.glb

Méthode :
1. Caméras de visite : autour du visage du buste, de -45° à +45° (pas de 7,5°), à 0,8 / 1,2 / 1,6 / 2 / 2,5 m,
   œil à 1,3 / 1,55 / 1,8 m, chacune tournée vers le visage (comme la navigation prévue dans la page).
2. Pour chaque caméra, une grille de rayons couvrant 100° × 70° (plus large que l'écran le plus large prévu) :
   chaque face touchée est vue.
3. Marge : on garde toute face dont le centre tombe dans un cube de 20 cm contenant une face vue,
   ou dans un des 26 cubes voisins (évite les trous au bord de la vue).
4. Le reste est supprimé ; le modèle est mis en mètres et réorienté ; export glb (textures d'origine).
Le fichier d'origine n'est pas modifié.
"""

import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from montfred import HAUT, reperes, vers_page  # noqa: E402

eglise, sortie = sys.argv[sys.argv.index("--") + 1 :][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=eglise)
scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()
objets = [o for o in scene.objects if o.type == "MESH"]
U, pied = reperes(scene, deps)
visage = pied + HAUT * (1.1 + 0.305 * 0.55) * U

# --- 1 et 2 : faces vues.
t0 = time.time()
vues = {o.name: set() for o in objets}
nb_cam = nb_ray = 0
for angle in np.arange(-45, 45.1, 7.5):
    for dist in (0.8, 1.2, 1.6, 2.0, 2.5):
        for oeil in (1.3, 1.55, 1.8):
            t = math.radians(angle)
            cam = Vector((pied.x + math.cos(t) * dist * U, pied.y + oeil * U, pied.z + math.sin(t) * dist * U))
            avant = (visage - cam).normalized()
            droite = avant.cross(HAUT).normalized()
            dessus = droite.cross(avant)
            nb_cam += 1
            for ax in np.linspace(-50, 50, 121):
                for ay in np.linspace(-35, 35, 85):
                    d = (avant + droite * math.tan(math.radians(ax)) + dessus * math.tan(math.radians(ay))).normalized()
                    ok, _, _, idx, obj, _ = scene.ray_cast(deps, cam, d)
                    nb_ray += 1
                    if ok:
                        vues[obj.name].add(idx)
print(f"VISIBILITE {nb_cam} caméras, {nb_ray} rayons, {sum(len(v) for v in vues.values())} faces vues, {time.time() - t0:.0f} s")

# --- 3 : marge par cubes de 20 cm.
cote = 0.2 * U
cubes = set()
centres = {}
for o in objets:
    c = np.empty(len(o.data.polygons) * 3)
    o.data.polygons.foreach_get("center", c)
    c = c.reshape(-1, 3)
    centres[o.name] = np.floor(c / cote).astype(np.int64)
    for i in vues[o.name]:
        cubes.add(tuple(centres[o.name][i]))
voisins = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)]
gardes = {(x + a, y + b, z + c) for (x, y, z) in cubes for (a, b, c) in voisins}

# --- 4 : suppression, réorientation, export.
avant_tri = apres_tri = 0
M = vers_page(U, pied)
for o in objets:
    garder = np.array([tuple(k) in gardes for k in centres[o.name]])
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    avant_tri += len(bm.faces)
    bmesh.ops.delete(bm, geom=[f for f, g in zip(bm.faces, garder) if not g], context="FACES")
    apres_tri += len(bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    o.data.transform(M @ o.matrix_world)
    o.matrix_world.identity()
print(f"DECOUPE {avant_tri} -> {apres_tri} triangles ({100 * apres_tri / avant_tri:.1f} %)")
for o in objets:  # maillages devenus vides
    if len(o.data.polygons) == 0:
        bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=str(Path(sortie).resolve()), export_format="GLB", export_image_format="AUTO",
                          export_yup=True, export_apply=False)
print("FINI", Path(sortie).resolve())
