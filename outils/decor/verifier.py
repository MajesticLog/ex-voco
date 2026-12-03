"""Vérifie un décor découpé (repère de la page : mètres, pied du socle à l'origine, visiteur côté +Z glTF).

    blender -b --factory-startup -P outils/decor/verifier.py -- DECOR.glb DOSSIER_SORTIE

Rendus aux limites de la zone de visite (±45°, 0,8 et 2,5 m, œil 1,3 et 1,8 m) et un peu au-delà (±55°, 3 m).
Fond magenta : tout trou dans le décor se voit. Champ vertical 55° (le plus large prévu : téléphone).
Dans Blender après import : Z vers le haut, visiteur côté -Y.
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

decor, sortie = sys.argv[sys.argv.index("--") + 1 :][:2]
sortie = Path(sortie).resolve()
sortie.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=decor)
scene = bpy.context.scene
HAUT = Vector((0, 0, 1))
visage = Vector((0, 0, 1.1 + 0.305 * 0.55))

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.55), scale=(0.4, 0.4, 1.1))
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "FLAT"
scene.display.shading.color_type = "TEXTURE"
scene.render.resolution_x, scene.render.resolution_y = 1280, 800
scene.world = bpy.data.worlds.new("fond")
scene.world.color = (1, 0, 1)
cam_data = bpy.data.cameras.new("cam")
cam_data.sensor_fit = "VERTICAL"
cam_data.angle = math.radians(55)
cam_data.clip_start = 0.05
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

for nom, angle, dist, oeil in (("g45_proche_bas", 45, 0.8, 1.3), ("d45_proche_haut", -45, 0.8, 1.8),
                               ("g45_loin", 45, 2.5, 1.55), ("d45_loin", -45, 2.5, 1.55),
                               ("face_loin_haut", 0, 2.5, 1.8), ("hors_zone_g55_3m", 55, 3.0, 1.55)):
    t = math.radians(angle)
    pos = Vector((math.sin(t) * dist, -math.cos(t) * dist, oeil))
    a = (visage - pos).normalized()
    d = a.cross(HAUT).normalized()
    cam.location = pos
    cam.rotation_euler = Matrix((d, d.cross(a), -a)).transposed().to_euler()
    scene.render.filepath = str(sortie / f"{nom}.png")
    bpy.ops.render.render(write_still=True)
print("FINI")
