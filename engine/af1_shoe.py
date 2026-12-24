"""The Supreme x Comme des Garcons SHIRT Air Force 1 (2017), a chunky low basketball shoe lofted from the
product photo: real side profile, thick cup sole, round perforated toe box, padded collar and seven fat laces.
The photo is projected from the side, so the eye print, stitching and tread are the real ones; the text is
turned round on the far side so it reads both ways. The heel print is placed from the maker's description.

Variants: eyes (the photo), plain (the same shoe with no print).
Shoe space: origin on the ground under the ankle, toe toward -Y. Same mesh recipe as gat_shoe.py."""
import math

import bpy

from common import toon, link, mesh_from_bm

VARIANTS = ("eyes", "plain")
W, H, GROUND = 1024.0, 480.0, 470.0
BOTTOM = [(0, 372), (12, 400), (45, 436), (95, 458), (160, 468), (400, 470), (960, 470), (1000, 462), (1024, 438)]
SOLETOP = [(0, 338), (20, 346), (120, 366), (250, 377), (400, 380), (560, 372), (700, 350), (860, 336), (1024, 328)]
TOP = [(6, 336), (14, 316), (28, 297), (55, 276), (105, 262), (185, 255), (262, 256), (320, 230), (384, 197), (440, 160), (500, 122), (560, 86), (620, 54), (662, 34),
       (690, 56), (720, 88), (760, 117), (810, 131), (850, 131), (890, 119), (925, 90), (955, 60), (975, 50), (992, 66), (1006, 130), (1020, 300)]
WIDTH = [(0, 0.0), (6, 0.24), (20, 0.46), (50, 0.7), (100, 0.88), (180, 0.99), (300, 1.0), (450, 0.95), (600, 0.87), (750, 0.83), (880, 0.82), (950, 0.74), (995, 0.54), (1016, 0.3), (1024, 0.0)]


def _at(tab, x):
    if x <= tab[0][0]:
        return tab[0][1]
    for (a, va), (b, vb) in zip(tab, tab[1:]):
        if x <= b:
            return va + (vb - va) * (x - a) / (b - a)
    return tab[-1][1]


def _photo_mat(variant):
    key = f"af1_{variant}"
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    import props as P
    path = P._logo_img(f"af1-{variant}")
    if not path:
        return toon("#F1F1F0", pattern="leather", rough=0.5, name=key)
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    t.extension = "EXTEND"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.42
    bw = nt.nodes.new("ShaderNodeBump")
    bw.inputs["Strength"].default_value = 0.1
    bw.inputs["Distance"].default_value = 0.004
    nt.links.new(t.outputs["Color"], bw.inputs["Height"])
    nt.links.new(bw.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (0.93, 0.93, 0.93, 1)
    return m


def _mesh(variant):
    """One left shoe at k=1, cached: every pair in a set shares it."""
    key = f"af1mesh_{variant}"
    if key in bpy.data.meshes:
        return bpy.data.meshes[key]
    import bmesh
    L, HW = 0.285, 0.058
    s = L / W

    def P3(px, pz, x):
        return (x, -0.2 + px * s, (GROUND - pz) * s)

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
        hw, zt, zb = _at(WIDTH, px) * HW * 1.08, _at(SOLETOP, px), _at(BOTTOM, px)
        ring = [(hw * 0.9, zt), (hw * 1.0, zt + 2), (hw * 1.03, zt + (zb - zt) * 0.35), (hw * 1.03, zt + (zb - zt) * 0.7), (hw * 0.97, zb - 3), (hw * 0.9, zb)]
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
        lacing = min(1.0, max(0.0, (px - 262) / 60)) if px < 660 else 1.0
        opened = min(1.0, max(0.0, (px - 655) / 40)) if px < 960 else 0.0  # the heel tab closes across the back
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
            half.append((ex * (1 - t) if opened < 0.5 else ex * (0.93 if t < 0.65 else (1 - t) / 0.35 * 0.93), crown * (1 - opened) + inside * opened, min(zt + 6, 300), 1 if opened > 0.3 else (2 if lacing > 0.6 and px < 660 else 0)))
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
    for px, pz, wd in ((590, 66, 0.42), (625, 34, 0.46), (655, 4, 0.5), (680, -12, 0.52), (712, -4, 0.52), (735, 26, 0.48), (748, 70, 0.4)):
        row = []
        for i in range(9):
            q = i / 8 * 2 - 1
            row.append(vert(px, pz + 26 * q * q + 2, q * HW * wd))
        tg.append(row)
    for a, b in zip(tg, tg[1:]):
        for i in range(8):
            quad([a[i], b[i], b[i + 1], a[i + 1]], 2)
    # seven flat laces across the throat
    for px, pz in ((322, 222), (374, 196), (426, 165), (478, 131), (528, 100), (578, 70), (624, 44)):
        ex = _at(WIDTH, px) * HW * 0.5
        prev = None
        for i in range(9):
            q = i / 8 * 2 - 1
            up = 7 * (1 - q * q) ** 0.5 + 1 - 8 * abs(q) ** 6
            cur = [vert(px - 17, pz - up + 8, q * ex), vert(px - 6, pz - up - 4, q * ex), vert(px + 6, pz - up - 10, q * ex), vert(px + 17, pz - up - 6, q * ex), vert(px + 10, pz - up + 6, q * ex)]
            if prev:
                for j in range(5):
                    quad([prev[j], cur[j], cur[(j + 1) % 5], prev[(j + 1) % 5]], 3)
            prev = cur
    # perforations on the toe box
    for r_, (px, n) in enumerate(((112, 3), (138, 4), (164, 5), (190, 4), (216, 5))):
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.0105
            c = P3(px, _at(TOP, px) - 5.2, x)
            vs = [bm.verts.new((c[0] + 0.0019 * math.cos(q * math.pi / 4), c[1] + 0.0019 * math.sin(q * math.pi / 4), c[2])) for q in range(8)]
            for v in vs:
                uvs[v] = (0.5, 0.5)
            bm.faces.new(vs).material_index = 5
    if variant == "eyes":  # printed heel: a curved patch over the back
        prev = None
        for j in range(13):
            pz, cur = 78 + 250 * j / 12, []
            for i in range(15):
                q = i / 14 * 2 - 1
                hx_ = abs(q) * HW * 0.52
                pb = next((p for p in range(1024, 900, -1) if _at(WIDTH, p) * HW * 0.97 >= hx_), 960)
                lean = 1012 - 1020 + 8 * min(1.0, j / 6)  # the back leans in toward the heel tab
                v = bm.verts.new(P3(min(pb, 1021) + 2.5 + lean, pz, q * HW * 0.52))
                uvs[v] = (i / 14, 1 - j / 12)
                cur.append(v)
            if prev:
                for i in range(14):
                    quad([prev[i], cur[i], cur[i + 1], prev[i + 1]], 6)
            prev = cur
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_from_bm(bm, key)
    me = ob.data if hasattr(ob, "data") else ob
    if hasattr(ob, "data"):
        bpy.data.objects.remove(ob)
    me.name = key
    idx = [q.material_index for q in me.polygons]
    me.materials.clear()
    white = lambda n, c, p, q: toon(c, pattern=p, rough=q, contrast=0.06, name=f"af1_{n}")
    for m in (_photo_mat(variant), white("lin", "#E9E9E8", "canvas", 0.9), white("tng", "#F0F0EF", "canvas", 0.85), white("lace", "#F6F6F5", "canvas", 0.9),
              _photo_mat(variant + "-in" if variant == "eyes" else variant), toon("#4A4A4C", name="af1_hole"), _photo_mat("eye") if variant == "eyes" else toon("#F1F1F0", name="af1_heel")):
        me.materials.append(m)
    for q, i in zip(me.polygons, idx):  # clearing the slots resets them
        q.material_index = i
    me.use_fake_user = True
    return me


def build(prefix, x, coll, k=1.0, variant="eyes", outer=1):
    """One shoe at (x, 0, 0). Returns the list of objects, like future_shoe.build."""
    variant = variant if variant in VARIANTS else "eyes"
    ob = bpy.data.objects.new(f"{prefix}_af1", _mesh(variant))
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
