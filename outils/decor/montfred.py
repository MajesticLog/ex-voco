"""Repères de la chapelle de Montfred (modèle brut, dans Blender), partagés par apercu.py et decouper.py.

Axes du modèle brut dans Blender : Y vers le haut, nef selon X, abside côté -X.
Échelle : la porte latérale est supposée faire 2 m (hypothèse, voir CARNET.md).
"""

import bpy
from mathutils import Matrix, Vector

HAUT = Vector((0, 1, 0))
CX, CZ, SOL_NEF, MUR_Z = 0.5, -18.0, -4.75, 5.81  # mesurés à l'étape 1 (unités du modèle)
HAUTEUR_PORTE = 2.0  # mètres, hypothèse


def rayon(scene, deps, o, d):
    ok, p, *_ = scene.ray_cast(deps, o, d)
    return p if ok else None


def reperes(scene, deps):
    """Renvoie (U, pied) : unités du modèle par mètre, et le point au sol où se pose le socle."""
    # Porte : rayons vers +z depuis l'axe de la nef ; ouverture = pas de mur à MUR_Z.
    ouvert = []
    for i in range(0, 300):
        x = CX + i * 0.05
        for j in range(0, 200):
            y = SOL_NEF + 0.05 + j * 0.05
            p = rayon(scene, deps, Vector((x, y, CZ)), Vector((0, 0, 1)))
            if p is None or p.z - CZ > MUR_Z + 2.5:
                ouvert.append((x, y))
    bas = sorted({round(o[0], 2) for o in ouvert if o[1] < SOL_NEF + 0.3})
    x0 = bas[len(bas) // 2]
    haut_porte = max(o[1] for o in ouvert if abs(o[0] - x0) < 0.03) - SOL_NEF
    U = haut_porte / HAUTEUR_PORTE
    print(f"ECHELLE porte {haut_porte:.2f} u -> {U:.3f} u/m")

    # Axe de l'abside : milieu entre ses deux murs latéraux, mesuré à 1,5 m du fond, à 1,6 m de haut.
    fond = rayon(scene, deps, Vector((CX, SOL_NEF + 1.6 * U, CZ)), Vector((-1, 0, 0)))
    x = fond.x + 1.5 * U
    g = rayon(scene, deps, Vector((x, SOL_NEF + 1.6 * U, CZ)), Vector((0, 0, 1)))
    d = rayon(scene, deps, Vector((x, SOL_NEF + 1.6 * U, CZ)), Vector((0, 0, -1)))
    z_axe = (g.z + d.z) / 2
    fond = rayon(scene, deps, Vector((CX, SOL_NEF + 1.6 * U, z_axe)), Vector((-1, 0, 0)))
    x_buste = fond.x + 1.0 * U  # à un mètre du fond
    sol = rayon(scene, deps, Vector((x_buste, SOL_NEF + 3 * U, z_axe)), -HAUT).y
    print(f"ABSIDE largeur {(g.z - d.z) / U:.2f} m, axe z {z_axe:.2f} (avant {CZ}), fond x {fond.x:.2f}, sol {sol:.2f}")
    return U, Vector((x_buste, sol, z_axe))


def vers_page(U, pied):
    """Matrice qui met le modèle brut dans le repère de la page web (après export glTF) :
    en mètres, le pied du socle à l'origine, le haut vers le haut, le visiteur côté +Z de three.js.
    Dans Blender cela veut dire : Z vers le haut, nef (x brut) vers -Y de Blender (= +Z du glTF)."""
    R = Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0))).to_4x4()  # x brut -> -Y, y brut -> Z, z brut -> -X
    return Matrix.Scale(1 / U, 4) @ R @ Matrix.Translation(-pied)
