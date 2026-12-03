"""Aperçu : le buste-reliquaire sur son socle dans l'abside de Montfred, vu depuis la nef (Blender sans fenêtre).

    blender -b --factory-startup -P outils/decor/apercu.py -- EGLISE.glb BUSTE.glb DOSSIER_SORTIE

1. Échelle et place : voir montfred.py (porte supposée de 2 m ; buste dans l'axe de l'abside, à 1 m du fond).
2. Le buste (30,5 cm) est posé sur un socle de 1,10 m, tourné vers la nef (+x).
3. Rendus depuis la nef, à 1,55 m de haut, à 1,6 m du buste : de face, à ±30°, à ±45°, plus une vue large.
Axes de l'église dans Blender : Y vers le haut, nef selon X, abside côté -X (voir CARNET.md).
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

eglise, buste_glb, sortie = sys.argv[sys.argv.index("--") + 1 :][:3]
sortie = Path(sortie).resolve()
sortie.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=eglise)
scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()
HAUT = Vector((0, 1, 0))

sys.path.insert(0, str(Path(__file__).resolve().parent))
from montfred import HAUT, reperes  # noqa: E402

U, pied = reperes(scene, deps)

# Socle : 40 x 110 x 40 cm, brun sombre comme dans la page.
bpy.ops.mesh.primitive_cube_add(size=1)
socle = bpy.context.object
socle.scale = (0.4 * U, 1.1 * U, 0.4 * U)
socle.location = pied + HAUT * 0.55 * U
mat = bpy.data.materials.new("socle")
mat.diffuse_color = (0.2, 0.16, 0.12, 1)
socle.data.materials.append(mat)

# Buste : importé (Blender : Z haut, face vers -Y) puis tourné (Y haut, face vers +X), mis à 30,5 cm.
avant = set(bpy.context.scene.objects)
bpy.ops.import_scene.gltf(filepath=buste_glb)
nouveaux = [o for o in bpy.context.scene.objects if o not in avant]
racine = bpy.data.objects.new("buste", None)
scene.collection.objects.link(racine)
for o in nouveaux:
    if o.parent is None:
        o.parent = racine
R = Matrix(((0, -1, 0), (0, 0, 1), (-1, 0, 0))).to_4x4()  # colonnes : X->-Z, Y->-X, Z->Y
racine.matrix_world = R
bpy.context.view_layer.update()
coins = [o.matrix_world @ Vector(c) for o in nouveaux if o.type == "MESH" for c in o.bound_box]
h = max(c.y for c in coins) - min(c.y for c in coins)
racine.matrix_world = Matrix.Scale(0.305 * U / h, 4) @ R
bpy.context.view_layer.update()
coins = [o.matrix_world @ Vector(c) for o in nouveaux if o.type == "MESH" for c in o.bound_box]
mini = Vector((min(c.x for c in coins), min(c.y for c in coins), min(c.z for c in coins)))
maxi = Vector((max(c.x for c in coins), max(c.y for c in coins), max(c.z for c in coins)))
centre = (mini + maxi) / 2
dessus_socle = pied.y + 1.1 * U
racine.location += Vector((pied.x - centre.x, dessus_socle - mini.y, pied.z - centre.z))
for o in nouveaux:  # cristal exporté en noir : gris clair pour l'aperçu
    if o.type == "MESH":
        for s in o.material_slots:
            if s.material and s.material.name.startswith("lambert2SG"):
                s.material.diffuse_color = (0.8, 0.85, 0.9, 1)
visage = Vector((pied.x, dessus_socle + 0.305 * 0.55 * U, pied.z))

# --- 3. Rendus.
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "FLAT"
scene.display.shading.color_type = "TEXTURE"
scene.render.resolution_x, scene.render.resolution_y = 1280, 800
scene.world = bpy.data.worlds.new("fond")
scene.world.color = (1, 0, 1)
cam_data = bpy.data.cameras.new("cam")
cam_data.angle = math.radians(50)  # champ horizontal ~ 35° vertical en 16:10, comme la page
cam_data.clip_start = 0.05 * U
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam


def regarder(position, cible):
    a = (cible - position).normalized()
    d = a.cross(HAUT).normalized()
    cam.location = position
    cam.rotation_euler = Matrix((d, d.cross(a), -a)).transposed().to_euler()


for nom, angle, dist in (("face", 0, 1.6), ("gauche_30", 30, 1.6), ("droite_30", -30, 1.6),
                         ("gauche_45", 45, 1.6), ("droite_45", -45, 1.6), ("large", 0, 4.0)):
    t = math.radians(angle)
    pos = Vector((pied.x + math.cos(t) * dist * U, pied.y + 1.55 * U, pied.z + math.sin(t) * dist * U))
    regarder(pos, visage)
    scene.render.filepath = str(sortie / f"{nom}.png")
    bpy.ops.render.render(write_still=True)
print("FINI")
