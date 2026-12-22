"""The Margiela GAT (German Army Trainer), a low gym shoe lofted from the product photos: the real side
profile, gum sole, open collar with a tan lining, a stitched tongue and six flat laces. The photo is
projected from the side, so the suede overlays, stripe and stitching are the real ones.

Variants: white, black (the photos), vintage (scuffed surplus), painted (white all over, as the men wore
them in the spring 1999 show), graffiti, graffiti2 (hand-drawn, white-painted soles).
Shoe space: origin on the ground under the ankle, toe toward -Y, the outer side is +X * outer."""
import math

import bpy

from common import toon, link, mesh_from_bm, box

W, H, GROUND = 1024.0, 480.0, 418.0
LIN = {"black": "#CDBB94"}
LACE = {"white": "#E3D6B4", "black": "#E6D9B8", "vintage": "#D9CFB2", "painted": "#E9E7DF", "graffiti": "#EDEBE4", "graffiti2": "#EDEBE4"}
TONGUE = {"black": "#26262A", "vintage": "#D8D4C6", "painted": "#E6E4DC", "graffiti": "#DAD6C9", "graffiti2": "#DAD6C9"}
BOTTOM = [(0, 296), (30, 335), (100, 366), (170, 386), (400, 410), (700, 417), (870, 418), (1000, 414), (1024, 392)]
SOLETOP = [(0, 262), (18, 268), (100, 300), (300, 350), (420, 360), (560, 345), (700, 326), (850, 318), (1024, 306)]
TOP = [(6, 266), (18, 256), (60, 236), (110, 220), (215, 215), (270, 192), (330, 160), (410, 122), (500, 77), (590, 26), (625, 12), (655, 66), (690, 118), (740, 154),
       (800, 176), (840, 178), (872, 165), (893, 135), (905, 96), (925, 60), (945, 47), (972, 58), (992, 118), (1010, 215), (1020, 300)]
WIDTH = [(0, 0.0), (6, 0.2), (20, 0.4), (55, 0.63), (110, 0.82), (200, 0.96), (310, 1.0), (450, 0.96), (600, 0.84), (750, 0.76), (880, 0.75), (950, 0.68), (995, 0.5), (1016, 0.28), (1024, 0.0)]


def _at(tab, x):
    if x <= tab[0][0]:
        return tab[0][1]
    for (a, va), (b, vb) in zip(tab, tab[1:]):
        if x <= b:
            return va + (vb - va) * (x - a) / (b - a)
    return tab[-1][1]


def _photo_mat(variant):
    key = f"gat_{variant}"
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    import props as P
    path = P._logo_img(f"gat-{variant}")
    if not path:
        return toon("#E9E7E0", pattern="leather", rough=0.5, name=key)
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    t.extension = "EXTEND"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    bw = nt.nodes.new("ShaderNodeBump")
    bw.inputs["Strength"].default_value = 0.18
    bw.inputs["Distance"].default_value = 0.004
    nt.links.new(t.outputs["Color"], bw.inputs["Height"])
    nt.links.new(bw.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (0.15, 0.15, 0.16, 1) if variant == "black" else (0.86, 0.85, 0.81, 1)
    return m


def _mesh(variant):
    """One left shoe at k=1, cached: every pair in a set shares it."""
    key = f"gatmesh_{variant}"
    if key in bpy.data.meshes:
        return bpy.data.meshes[key]
    import bmesh
    L, HW = 0.27, 0.056
    s = L / W

    def P3(px, pz, x):
        return (x, -0.19 + px * s, (GROUND - pz) * s)

    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    uvs = {}

    def vert(px, pz, x, tz=None):
        v = bm.verts.new(P3(px, pz, x))
        uvs[v] = (px / W, 1 - (pz if tz is None else tz) / H)
        return v

    def quad(vs, mi):
        if len(set(vs)) < 3:
            return
        f = bm.faces.new(vs)
        f.material_index = mi
        f.smooth = True
        for lp in f.loops:
            lp[uvl].uv = uvs[lp.vert]

    xs = sorted(set([0, 3, 6, 12, 20, 32] + list(range(48, 1000, 16)) + [995, 1005, 1013, 1019, 1024]))
    # sole: bulging side wall, a lip on top and a flat bottom
    rings = []
    for px in xs:
        hw, zt, zb = _at(WIDTH, px) * HW * 1.04, _at(SOLETOP, px), _at(BOTTOM, px)
        ring = [(hw * 0.9, zt), (hw * 1.0, zt + 2), (hw * 1.03, zt + (zb - zt) * 0.35), (hw * 1.03, zt + (zb - zt) * 0.7), (hw * 0.97, zb - 3), (hw * 0.86, zb)]
        rings.append([vert(px, z, x) for x, z in ring] + [vert(px, z, -x) for x, z in reversed(ring)])
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            quad([a[i], b[i], b[j], a[j]], 0 if i < 6 else 4)
    # upper: side walls from the sole to the edge, then over the top (vamp) or down inside (collar)
    NO, NI = 11, 6
    rows, op = [], []
    for px in [x for x in xs if 6 <= x <= 1020]:
        hw, zt = _at(WIDTH, px) * HW * 0.97, _at(TOP, px)
        z0 = _at(SOLETOP, px) + 3
        lacing = min(1.0, max(0.0, (px - 215) / 70)) if px < 640 else 1.0
        opened = min(1.0, max(0.0, (px - 612) / 40)) if px < 960 else 0.0  # the heel tab closes across the back
        back = min(1.0, max(0.0, (px - 930) / 70))
        ex = hw * (0.42 * (1 - opened) + 0.74 * opened if px < 900 else 0.74) * (1 - 0.25 * back)
        half = []
        for i in range(NO + 1):
            t = i / NO
            x = ex + (hw - ex) * (max(0.0, 1 - t ** 2.1) ** 0.62) * (1 + 0.06 * math.sin(t * math.pi))
            half.append((x, z0 + (zt - z0) * (t ** 0.92), None, 0))
        for i in range(1, NI + 1):
            t = i / NI
            crown = zt + 4 * t if px >= 960 else zt - 5 * math.sin(t * math.pi / 2) * (1 - lacing) * min(1, px / 60) + 9 * lacing * min(1, t * 2)
            inside = zt + (300 - zt) * min(1.0, t * 1.6)
            half.append((ex * (1 - t) if opened < 0.5 else ex * (0.93 if t < 0.65 else (1 - t) / 0.35 * 0.93), crown * (1 - opened) + inside * opened, min(zt + 6, 300), 1 if opened > 0.3 else (2 if lacing > 0.6 and px < 640 else 0)))
        rows.append(([vert(px, z, x, tz) for x, z, tz, _ in half], [vert(px, z, -x, tz) for x, z, tz, _ in half], [m for *_, m in half]))
    for (ra, la, ma), (rb, lb, mb) in zip(rows, rows[1:]):
        for i in range(NO + NI):
            mi = ma[i + 1] if i >= NO else 0
            quad([ra[i], rb[i], rb[i + 1], ra[i + 1]], mi)
            quad([la[i], la[i + 1], lb[i + 1], lb[i]], 4 if mi == 0 else mi)
    for r, l, _ in (rows[0], rows[-1]):  # close toe and heel
        for i in range(NO + NI):
            quad([r[i], r[i + 1], l[i + 1], l[i]], 0)
    # tongue: a curved padded tab standing up out of the lacing
    tg = []
    for px, pz, wd in ((560, 60, 0.4), (600, 32, 0.44), (640, 6, 0.48), (668, 0, 0.5), (700, 18, 0.5), (722, 48, 0.46), (734, 78, 0.36)):
        row = []
        for i in range(9):
            q = i / 8 * 2 - 1
            row.append(vert(px, pz + 26 * q * q + 2, q * HW * wd))
        tg.append(row)
    for a, b in zip(tg, tg[1:]):
        for i in range(8):
            quad([a[i], b[i], b[i + 1], a[i + 1]], 2)
    # six flat laces across the throat
    for px, pz in ((292, 184), (356, 150), (416, 121), (472, 93), (527, 62), (578, 34)):
        ex = _at(WIDTH, px) * HW * 0.5
        prev = None
        for i in range(9):
            q = i / 8 * 2 - 1
            up = 7 * (1 - q * q) ** 0.5 + 1 - 8 * abs(q) ** 6
            cur = [vert(px - 13, pz - up + 8, q * ex), vert(px - 6, pz - up - 4, q * ex), vert(px + 6, pz - up - 10, q * ex), vert(px + 14, pz - up - 6, q * ex), vert(px + 10, pz - up + 6, q * ex)]
            if prev:
                for j in range(5):
                    quad([prev[j], cur[j], cur[(j + 1) % 5], prev[(j + 1) % 5]], 3)
            prev = cur
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_from_bm(bm, key)
    me = ob.data if hasattr(ob, "data") else ob
    if hasattr(ob, "data"):
        bpy.data.objects.remove(ob)
    me.name = key
    me.materials.clear()
    for m in (_photo_mat(variant), toon(LIN.get(variant, "#B79C70"), pattern="leather", rough=0.7, name=f"gat_lin_{LIN.get(variant)}"),
              toon(TONGUE.get(variant, "#EFEEEA"), pattern="leather", rough=0.45, contrast=0.08, name=f"gat_tng_{variant}"),
              toon(LACE.get(variant, "#E3D6B4"), pattern="canvas", rough=0.9, name=f"gat_lace_{variant}"),
              _photo_mat(variant + "-in" if variant.startswith("graffiti") else variant)):  # handwriting reads the right way on both sides
        me.materials.append(m)
    me.use_fake_user = True
    return me


def build(prefix, x, coll, k=1.0, variant="white", outer=1):
    """One shoe at (x, 0, 0). Returns the list of objects, like future_shoe.build."""
    ob = bpy.data.objects.new(f"{prefix}_gat", _mesh(variant if f"{variant}" in LACE else "white"))
    link(ob, coll)
    ob.location = (x, 0, 0)
    ob.scale = (k, k, k)
    return [ob]


def pair(coll, name, variant, loc, yaw=0.0, k=1.0, gap=0.066, splay=4.0, tilt=0.0):
    """A pair standing on a surface at loc. tilt leans it back (display on a peg or block)."""
    root = bpy.data.objects.new(name, None)
    link(root, coll)
    for sd in (-1, 1):
        o = build(f"{name}{sd}", sd * gap * k, coll, k=k, variant=variant)[0]
        o.rotation_euler = (0, 0, math.radians(sd * splay))
        o.location.y = 0.05 * k
        o.parent = root
    root.location = loc
    root.rotation_euler = (math.radians(tilt), 0, math.radians(yaw))
    return root


def single(coll, name, variant, loc, rot=(0, 0, 0), k=1.0):
    o = build(name, 0, coll, k=k, variant=variant)[0]
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return o
