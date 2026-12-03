"""Nouvelle texture pour le décor découpé : un seul maillage, une seule image qui ne couvre que la partie gardée.

    blender -b --factory-startup -P outils/decor/recuire.py -- DECOR_DECOUPE.glb SORTIE.glb [TAILLE]

1. Les morceaux du décor sont réunis en un seul maillage ; les sommets confondus (à moins d'1 mm) sont fusionnés,
   ce qui referme les coutures entre morceaux.
2. Nouvelle mise à plat (UV « atlas », Smart UV Project) : seules les surfaces gardées y figurent.
3. Cuisson (Cycles, passe « couleur » seule, sans lumière) : les couleurs des textures d'origine sont recopiées
   dans une image TAILLE × TAILLE (4096 par défaut), avec 16 pixels de débord (morceaux écartés de 0,2 %) aux coutures.
4. Le décor ne garde que cette image et cette mise à plat ; export glb (JPEG qualité 92), image aussi en PNG à côté.
Le fichier d'entrée n'est pas modifié.
"""

import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1 :]
entree, sortie = args[0], Path(args[1]).resolve()
taille = int(args[2]) if len(args) > 2 else 4096
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=entree)
objets = [o for o in bpy.context.scene.objects if o.type == "MESH"]

# --- 1. Un seul maillage.
for o in bpy.context.scene.objects:
    o.select_set(o in objets)
bpy.context.view_layer.objects.active = objets[0]
bpy.ops.object.join()
decor = bpy.context.view_layer.objects.active
bm = bmesh.new()
bm.from_mesh(decor.data)
n0 = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
bmesh.ops.dissolve_degenerate(bm, dist=0.0005, edges=bm.edges)  # triangles plats (une arête < 0,5 mm)
print(f"FUSION {n0} -> {len(bm.verts)} sommets, {len(bm.faces)} triangles")
bm.to_mesh(decor.data)
bm.free()

# --- 2. Mise à plat « atlas ». Les textures d'origine lisent explicitement l'ancienne (« UVMap »).
ancienne = decor.data.uv_layers[0].name
atlas = decor.data.uv_layers.new(name="atlas")
decor.data.uv_layers.active = atlas
atlas.active_render = True
for mat in decor.data.materials:
    arbre = mat.node_tree
    for n in [n for n in arbre.nodes if n.type == "TEX_IMAGE"]:
        uv = arbre.nodes.new("ShaderNodeUVMap")
        uv.uv_map = ancienne
        arbre.links.new(uv.outputs["UV"], n.inputs["Vector"])
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.002, area_weight=0.0, scale_to_bounds=True)
bpy.ops.object.mode_set(mode="OBJECT")
print(f"UV fait ({time.time() - t0:.0f} s)")

# --- 3. Cuisson.
image = bpy.data.images.new("atlas", taille, taille, alpha=True)
image.generated_color = (0, 0, 0, 0)  # transparent : les pixels cuits deviennent opaques
for mat in decor.data.materials:
    arbre = mat.node_tree
    cible = arbre.nodes.new("ShaderNodeTexImage")
    cible.image = image
    for n in arbre.nodes:
        n.select = False
    cible.select = True
    arbre.nodes.active = cible
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 1
scene.render.bake.use_pass_direct = False
scene.render.bake.use_pass_indirect = False
scene.render.bake.use_pass_color = True
scene.render.bake.margin = 16
scene.render.bake.margin_type = "EXTEND"  # prolonge les pixels voisins (le mode par faces adjacentes laissait des triangles fins en noir)
decor.select_set(True)
bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=16, use_clear=True)


def remplir(px):
    """Remplit les pixels transparents (non cuits) avec la couleur des pixels cuits voisins, par une pyramide
    « push-pull » : on réduit l'image en moyennant les seuls pixels cuits, puis on redescend en comblant les trous.
    Aucun pixel ne reste noir, même sous un triangle trop fin pour avoir été cuit."""
    if px.shape[0] == 1:
        return px
    h = px.shape[0] // 2
    poids = px[..., 3:4]
    somme = (px[..., :3] * poids).reshape(h, 2, h, 2, 3).sum((1, 3))
    total = poids.reshape(h, 2, h, 2, 1).sum((1, 3))
    petit = np.concatenate([somme / np.maximum(total, 1e-6), (total > 0).astype(np.float32)], -1)
    petit = remplir(petit)
    grand = petit.repeat(2, 0).repeat(2, 1)
    trou = px[..., 3:4] < 0.5
    return np.where(trou, np.concatenate([grand[..., :3], np.ones_like(trou, np.float32)], -1), px)


px = np.empty(taille * taille * 4, np.float32)
image.pixels.foreach_get(px)
px = px.reshape(taille, taille, 4)
print(f"REMPLISSAGE {100 * (px[..., 3] < 0.5).mean():.1f} % de pixels non cuits")
image.pixels.foreach_set(remplir(px).ravel())
png = sortie.with_suffix(".png")
image.filepath_raw = str(png)
image.file_format = "PNG"
image.save()
print(f"CUISSON faite ({time.time() - t0:.0f} s) -> {png}")

# --- 4. Un seul matériau, une seule mise à plat.
mat = bpy.data.materials.new("decor")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = image
mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 1.0
decor.data.materials.clear()
decor.data.materials.append(mat)
decor.data.uv_layers.remove(decor.data.uv_layers[ancienne])
bpy.ops.export_scene.gltf(filepath=str(sortie), export_format="GLB", export_image_format="JPEG",
                          export_jpeg_quality=92, export_yup=True)
print(f"FINI ({time.time() - t0:.0f} s) {sortie}")
