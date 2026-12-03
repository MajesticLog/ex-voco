"""Vues de l'intérieur d'un modèle d'édifice, à hauteur d'œil, rendues par Blender sans fenêtre.

    blender -b --factory-startup -P outils/decor/interieur.py -- MODELE.glb DOSSIER_SORTIE

Dans ce modèle (Montfred, sorti de Metashape), l'axe vertical est Y de Blender (vu sur les vues
d'ensemble), et la nef est allongée selon X. Le script lance des rayons verticaux au centre pour
trouver le sol et la voûte, les affiche (cela donne l'échelle), puis rend quatre vues en perspective
depuis le centre de la nef, à 1,6 m au-dessus du sol si l'unité est le mètre.
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

modele, sortie = sys.argv[sys.argv.index("--") + 1 :][:2]
sortie = Path(sortie).resolve()
sortie.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=modele)
scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()


def touches(origine, direction, n=8):
    """Toutes les surfaces traversées par un rayon (positions le long du rayon)."""
    res, o = [], origine.copy()
    for _ in range(n):
        ok, p, *_ = scene.ray_cast(deps, o, direction)
        if not ok:
            break
        res.append(p.copy())
        o = p + direction * 1e-3
    return res


# Emprise de l'édifice : les rayons verticaux qui touchent au moins 3 surfaces (toit, voûte, sol)
# passent dans l'édifice ; sur le terrain nu, un seul.
haut = 30.0
dedans = []
for x in range(-22, 33):
    for z in range(-45, 10):
        t = touches(Vector((x, haut, z)), Vector((0, -1, 0)))
        if len(t) >= 3:
            dedans.append((x, z, [round(p.y, 2) for p in t]))
xs = [d[0] for d in dedans]
zs = [d[1] for d in dedans]
print("EMPRISE x", min(xs), max(xs), "z", min(zs), max(zs), "points", len(dedans))
cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
t = touches(Vector((cx, haut, cz)), Vector((0, -1, 0)))
print("CENTRE", cx, cz, "surfaces traversées (y)", [round(p.y, 2) for p in t])
sol, voute = t[-1].y, t[1].y
print("SOL", round(sol, 2), "VOUTE", round(voute, 2), "hauteur intérieure", round(voute - sol, 2))
# Largeur intérieure : rayons horizontaux depuis le centre, à 1,5 au-dessus du sol.
oeil = Vector((cx, sol + 1.6, cz))
for nom, d in {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}.items():
    ok, p, *_ = scene.ray_cast(deps, oeil, Vector(d))
    print("MUR", nom, round((p - oeil).length, 2) if ok else None)

scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "FLAT"
scene.display.shading.color_type = "TEXTURE"
scene.render.resolution_x, scene.render.resolution_y = 1280, 800
scene.world = bpy.data.worlds.new("fond")
scene.world.color = (1, 0, 1)  # magenta : les trous du modèle se voient tout de suite
cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 18
cam_data.clip_start = 0.05
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = oeil


def regard(direction):
    """Rotation d'une caméra qui regarde dans « direction », avec Y du monde vers le haut de l'image."""
    avant = direction.normalized()
    droite = avant.cross(Vector((0, 1, 0))).normalized()
    dessus = droite.cross(avant)
    from mathutils import Matrix
    return Matrix((droite, dessus, -avant)).transposed().to_quaternion()


# Échelle : on cherche la porte dans la façade (+x) par des rayons horizontaux tirés de l'extérieur ;
# un rayon qui passe la façade sans la toucher (plus d'un mètre au-delà) traverse une ouverture.
facade_ext = cx + max(xs) - cx + 3
ouverture = []
for i in range(0, 80):
    h = sol - 1 + i * 0.1
    for j in range(-40, 41):
        z = cz + j * 0.1
        ok, p, *_ = scene.ray_cast(deps, Vector((facade_ext, h, z)), Vector((-1, 0, 0)))
        if ok and p.x < cx + 13:
            ouverture.append((h, z))
if ouverture:
    hs = [o[0] for o in ouverture]
    zz = [o[1] for o in ouverture]
    print("PORTE hauteur", round(max(hs) - min(hs), 2), "largeur", round(max(zz) - min(zz), 2), "bas", round(min(hs), 2), "points", len(ouverture))
else:
    print("PORTE non trouvée")
for nom, d in {"vers_x_moins": (-1, 0, 0), "vers_x_plus": (1, 0, 0), "vers_z_plus": (0, 0, 1), "vers_z_moins": (0, 0, -1)}.items():
    cam.rotation_euler = regard(Vector(d)).to_euler()
    scene.render.filepath = str(sortie / f"{nom}.png")
    bpy.ops.render.render(write_still=True)
print("FINI")
