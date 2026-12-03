"""Vues d'ensemble d'un modèle 3D (glb), rendues par Blender sans fenêtre.

    blender -b --factory-startup -P outils/decor/vues.py -- MODELE.glb DOSSIER_SORTIE

Six vues orthographiques texturées (dessus, dessous, quatre côtés), plus une vue en coupe horizontale
à mi-hauteur vue de dessus, qui montre s'il y a un intérieur.
Moteur Workbench (couleur = texture, sans éclairage calculé) : rapide, et suffisant pour s'orienter.
Le fichier d'origine n'est jamais modifié.
"""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

modele, sortie = sys.argv[sys.argv.index("--") + 1 :][:2]
sortie = Path(sortie)
sortie.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=modele)
objets = [o for o in bpy.context.scene.objects if o.type == "MESH"]

# Boîte englobante de l'ensemble (coordonnées Blender : Z vers le haut après l'import glTF).
coins = [o.matrix_world @ Vector(c) for o in objets for c in o.bound_box]
mini = Vector((min(c.x for c in coins), min(c.y for c in coins), min(c.z for c in coins)))
maxi = Vector((max(c.x for c in coins), max(c.y for c in coins), max(c.z for c in coins)))
centre, taille = (mini + maxi) / 2, maxi - mini
print("BOITE min", tuple(round(v, 2) for v in mini), "max", tuple(round(v, 2) for v in maxi))

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "FLAT"
scene.display.shading.color_type = "TEXTURE"
scene.render.resolution_x = scene.render.resolution_y = 1024
scene.render.film_transparent = False
scene.world = bpy.data.worlds.new("fond")
scene.world.color = (0.2, 0.2, 0.2)

cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

loin = taille.length * 2
VUES = {  # nom : direction depuis le centre vers la caméra
    "dessus": Vector((0, 0, 1)), "dessous": Vector((0, 0, -1)),
    "x_plus": Vector((1, 0, 0)), "x_moins": Vector((-1, 0, 0)),
    "y_plus": Vector((0, 1, 0)), "y_moins": Vector((0, -1, 0)),
}
for nom, d in VUES.items():
    cam.location = centre + d * loin
    haut = Vector((0, 1, 0)) if abs(d.z) > 0.5 else Vector((0, 0, 1))
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y" if haut.y else "Y").to_euler()
    if abs(d.z) < 0.5:
        cam.rotation_euler = (-d).to_track_quat("-Z", "Z").to_euler()
    cam_data.ortho_scale = max(taille) * 1.05
    cam_data.clip_start, cam_data.clip_end = 0.1, loin * 2
    scene.render.filepath = str(sortie / f"{nom}.png")
    bpy.ops.render.render(write_still=True)

# Coupe horizontale : caméra de dessus, plan de coupe proche à mi-hauteur (on enlève le toit).
cam.location = Vector((centre.x, centre.y, centre.z + loin))
cam.rotation_euler = (0, 0, 0)
cam_data.clip_start = loin
cam_data.clip_end = loin * 3
scene.render.filepath = str(sortie / "coupe_mi_hauteur.png")
bpy.ops.render.render(write_still=True)
print("FINI")
