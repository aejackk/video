"""The Balenciaga Arena high top (2010), lofted from the product photos: high padded collar with its stitched ankle
panel, creased lambskin, plain toe cap, flat cup sole with cross-hatched toe, a fat padded tongue filling the throat,
seven leather tabs with steel rings a side, criss-cross leather laces and the heel pull tab.
The side photo is projected on the walls, so creases, stitching and tread are the real ones. The photos show one side
only: far side mirrored, heel and top are drawn from what the side view implies.

Variants: black, grey (the photos), red, blue, white (the grey photo recoloured).
Shoe space: origin on the ground under the ankle, toe toward -Y. Same calls as af1_shoe.py."""
import math

import bpy

from common import toon, link, mesh_from_bm

VARIANTS = ("black", "grey", "red", "blue", "white")
SOLID = {"black": ("#101012", "#0D0D0F"), "grey": ("#A9A69C", "#D9D9D6"), "red": ("#7E1014", "#7C1014"), "blue": ("#15306F", "#122A62"), "white": ("#E6E4DE", "#F2F2F0")}
L, HW = 0.292, 0.056
S = L / 1390.0
# side outline in photo pixels (x from heel 5 to toe 1395, y down)
BOTTOM = [(5, 815), (18, 828), (40, 836), (500, 850), (980, 855), (1200, 841), (1320, 815), (1380, 782), (1395, 745)]
SOLETOP = [(5, 700), (22, 682), (400, 697), (800, 712), (1100, 712), (1250, 697), (1360, 676), (1395, 690)]
EDGE = [(34, 672), (45, 570), (62, 470), (78, 400), (88, 300), (100, 236), (175, 229), (280, 213), (345, 204), (400, 238), (440, 268), (560, 352), (700, 432), (850, 524), (1000, 596), (1120, 645), (1158, 645), (1172, 606), (1250, 620), (1340, 655), (1366, 676)]
SIL = [(345, 204), (400, 150), (465, 142), (540, 176), (620, 240), (700, 300), (800, 365), (900, 424), (1000, 492), (1080, 545), (1158, 586), (1250, 601), (1330, 634), (1366, 672)]
WIDTH = [(5, 0.0), (10, 0.26), (24, 0.5), (60, 0.7), (150, 0.8), (350, 0.8), (600, 0.84), (850, 0.94), (1040, 1.0), (1180, 0.96), (1280, 0.82), (1340, 0.62), (1380, 0.34), (1395, 0.0)]
RINGS = [(458, 222), (557, 290), (660, 360), (772, 427), (887, 494), (993, 550), (1100, 604)]


def _at(tab, x):
    if x <= tab[0][0]:
        return tab[0][1]
    for (a, va), (b, vb) in zip(tab, tab[1:]):
        if x <= b:
            return va + (vb - va) * (x - a) / (b - a)
    return tab[-1][1]


def _mat(key, img, rough, fallback, scale=None):
    key = f"arena_{key}"
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    import props as P
    path = P._logo_img(f"arena-{img}")
    if not path:
        return toon(fallback, pattern="leather", rough=rough, name=key)
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    if not scale:
        t.extension = "EXTEND"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bw = nt.nodes.new("ShaderNodeBump")
    bw.inputs["Strength"].default_value = 0.22
    bw.inputs["Distance"].default_value = 0.004
    nt.links.new(t.outputs["Color"], bw.inputs["Height"])
    nt.links.new(bw.outputs["Normal"], b.inputs["Normal"])
    c = fallback.lstrip("#")
    m.diffuse_color = tuple((int(c[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
    return m


def _mesh(variant):
    key = f"arenamesh_{variant}"
    if key in bpy.data.meshes:
        return bpy.data.meshes[key]
    import bmesh
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    uvs = {}

    def P3(px, pz, x):
        return (x, 0.082 - (px - 5) * S, (855 - pz) * S)

    def vert(px, pz, x, uv=None):
        v = bm.verts.new(P3(px, pz, x))
        uvs[v] = uv or (1 - px / 1400, 1 - pz / 1000)
        return v

    def quad(vs, mi, smooth=True):
        if len(set(vs)) < 3:
            return
        f = bm.faces.new(vs)
        f.material_index, f.smooth = mi, smooth
        for lp in f.loops:
            lp[uvl].uv = uvs[lp.vert]

    hide = lambda px, x: (px / 520.0, x / (520.0 * S) + 0.5)
    # cup sole: slim lip, near-vertical wall, flat bottom
    xs = sorted(set([5, 7, 10, 16, 24, 36, 50] + list(range(70, 1340, 22)) + [1340, 1358, 1372, 1382, 1390, 1395]))
    prev = None
    for px in xs:
        hw, zt, zb = _at(WIDTH, px) * HW * 1.06, _at(SOLETOP, px), _at(BOTTOM, px)
        ring = [(hw * 0.86, zt + 2), (hw * 0.985, zt), (hw * 1.0, zt + 8), (hw * 1.015, zt + (zb - zt) * 0.45), (hw * 1.0, zb - 6), (hw * 0.95, zb)]
        cur = [vert(px, z, x) for x, z in ring] + [vert(px, z, -x) for x, z in reversed(ring)]
        if prev:
            for i in range(12):
                quad([prev[i], cur[i], cur[(i + 1) % 12], prev[(i + 1) % 12]], 0)
        prev = cur
    # upper: creased side walls up to the edge, then the padded tongue across the throat, or the rolled collar
    NO, NI = 12, 8
    rows = []
    ux = [36, 40, 46, 54, 66, 80, 92, 104, 120, 145] + list(range(170, 1350, 20)) + [1166, 1172, 1352, 1360, 1366]
    for px in sorted(set(ux)):
        hw, ze, zs = _at(WIDTH, px) * HW * 0.97, _at(EDGE, px), _at(SOLETOP, px) + 4
        heel = max(0.0, 1 - (px - 36) / 90)
        throat = min(1.0, max(0.0, (px - 350) / 60))
        cap = min(1.0, max(0.0, (px - 1158) / 14))
        ex = hw * ((0.8 - 0.22 * min(1.0, max(0.0, (px - 300) / 220))) * (1 - cap) + 0.62 * cap)
        half = []
        for i in range(NO + 1):
            t = i / NO
            x = ex + (hw - ex) * max(0.0, 1 - t ** 2.0) ** 0.7 + 0.0022 * math.sin(t * math.pi) * (1 - heel)
            half.append((x, zs + (ze - zs) * t ** 0.95, None, 0))
        zc = _at(SIL, px) if px >= 345 else ze
        for i in range(1, NI + 1):
            t = i / NI
            if px <= 104:  # the back of the heel closes right across, up to the collar
                half.append((ex * (1 - t), ze, (ex * (1 - t) / (520.0 * S) + 0.3, ze / 520.0), 1))
            elif throat > 0.02 or cap:
                dome = ze + (zc - ze) * math.sin(t * math.pi / 2) ** (0.75 if cap < 0.5 else 1.0)
                half.append((ex * math.cos(t * math.pi / 2) if t < 1 else 0.0, dome, (1 - px / 1400, 1 - 0.655) if cap else hide(px, ex * (1 - t)), 0 if cap else 1))
            else:  # rolled padded collar, then down the lining
                if t <= 0.5:
                    a = t * 2 * math.pi
                    half.append((ex - 0.005 * (1 - math.cos(a)) * (1 - 0.5 * heel), ze - 9 * math.sin(a), hide(px, a * 0.01), 1))
                else:
                    q = (t - 0.5) * 2
                    half.append(((ex - 0.01 * (1 - 0.5 * heel)) * (1 if t < 0.95 else 0.0), ze + (560 - ze) * min(1.0, q * 1.2), hide(px, 0.01 + q * 0.05), 2))
        rows.append(([vert(px, z, x, u) for x, z, u, _ in half], [vert(px, z, -x, u) for x, z, u, _ in half], [m for *_, m in half]))
    for (ra, la, ma), (rb, lb, mb) in zip(rows, rows[1:]):
        for i in range(NO + NI):
            mi = ma[i + 1] if i >= NO else 0
            quad([ra[i], rb[i], rb[i + 1], ra[i + 1]], mi)
            quad([la[i], la[i + 1], lb[i + 1], lb[i]], mi)
    for r, l, _ in (rows[0], rows[-1]):
        for i in range(NO + NI):
            quad([r[i], r[i + 1], l[i + 1], l[i]], 0)
    # tongue top: a thick rounded flap standing above the first rings
    prev = None
    for px, pz, wd, th in ((560, 196, 0.5, 9), (500, 158, 0.56, 14), (450, 128, 0.56, 16), (418, 118, 0.52, 14), (398, 126, 0.46, 9)):
        top = [vert(px, pz + 26 * q * q, q * HW * wd, hide(px, q * HW * wd)) for q in (i / 5 - 1 for i in range(11))]
        bot = [vert(px - 10, pz + 26 * q * q + th * 1.6, q * HW * wd, hide(px, q * HW * wd)) for q in (1 - i / 5 for i in range(11))]
        cur = top + bot
        if prev:
            for i in range(22):
                quad([prev[i], cur[i], cur[(i + 1) % 22], prev[(i + 1) % 22]], 1)
        prev = cur
    quad(prev[:], 1)
    # a flat strap between 3D points, used for tabs, laces and the pull tab
    from mathutils import Vector

    def strap(pts, w, th, mi, up):
        pv = None
        for i, p in enumerate(pts):
            p = Vector(p)
            d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
            u = Vector(up(p) if callable(up) else up)
            sd = d.cross(u).normalized()
            n = sd.cross(d).normalized()
            cur = []
            for a, b in ((-1, -1), (-1, 1), (-0.5, 1.25), (0.5, 1.25), (1, 1), (1, -1)):
                v = bm.verts.new(p + sd * a * w / 2 + n * b * th / 2)
                uvs[v] = (0.5 + a * 0.02 + i * 0.03, 0.5 + b * 0.01)
                cur.append(v)
            if pv:
                for j in range(6):
                    quad([pv[j], cur[j], cur[(j + 1) % 6], pv[(j + 1) % 6]], mi)
            else:
                quad(cur, mi)
            pv = cur
        quad(pv, mi)

    ang = math.atan2(604 - 222, 1100 - 458)
    N0 = Vector((0, -math.sin(ang), math.cos(ang)))  # up off the sloping throat
    AL = Vector((0, -math.cos(ang), -math.sin(ang)))
    rp = []
    for px, pz in RINGS:
        ex = _at(WIDTH, px) * HW * 0.97 * (0.8 - 0.22 * min(1.0, max(0.0, (px - 300) / 220)))
        pt = {}
        for sd in (1, -1):
            n = (N0 + Vector((sd * 0.9, 0, 0))).normalized()
            c = Vector(P3(px, pz, sd * ex * 0.93)) + n * 0.0015
            pt[sd] = c
            out = n.cross(AL).normalized() * sd  # runs down the side of the throat
            if out.z > 0:
                out = -out
            R, r = 0.0068, 0.00115
            ringv = []
            for a in range(20):
                q = a * math.pi / 10
                dr = AL * math.cos(q) + out * math.sin(q)
                row = []
                for b in range(8):
                    w = b * math.pi / 4
                    v = bm.verts.new(c + dr * (R + r * math.cos(w)) + n * r * math.sin(w))
                    uvs[v] = (0.5, 0.5)
                    row.append(v)
                ringv.append(row)
            for a in range(20):
                for b in range(8):
                    quad([ringv[a][b], ringv[(a + 1) % 20][b], ringv[(a + 1) % 20][(b + 1) % 8], ringv[a][(b + 1) % 8]], 4)
            strap([c + out * 0.0045 + n * 0.0012, c + out * 0.0075 + n * 0.0024, c + out * 0.0125 + n * 0.0014, c + out * 0.0165 - n * 0.0002], 0.0105, 0.0018, 1, n)
        rp.append(pt)
    # leather laces, criss-cross over the tongue from ring to ring, plus the bar across the toe end
    def over(a, b, lift):
        pts = []
        for i in range(9):
            t = i / 8
            p = a.lerp(b, t)
            y = p.y
            px = 5 + (0.082 - y) / S
            zt = (855 - _at(SIL, px)) * S
            q = min(1.0, abs(p.x) / (HW * 0.5))
            p.z = max(p.z, p.z + (zt - p.z) * (1 - q * q) + lift + 0.0012)
            pts.append(p)
        return pts
    for i in range(6):
        for k_, sd in enumerate((1, -1)):
            strap(over(rp[i][sd].copy(), rp[i + 1][-sd].copy(), 0.0012 + 0.0022 * k_), 0.0062, 0.002, 3, N0)
    strap(over(rp[6][1].copy(), rp[6][-1].copy(), 0.001), 0.0062, 0.002, 3, N0)
    strap(over(rp[0][1].copy(), rp[0][-1].copy(), 0.004), 0.0062, 0.002, 3, N0)
    # heel pull tab: a loop standing off the collar
    strap([P3(74, 330, 0), P3(82, 262, 0), P3(88, 222, 0), P3(104, 200, 0), P3(138, 194, 0), P3(150, 202, 0), P3(134, 208, 0), P3(112, 216, 0), P3(104, 250, 0)], 0.0125, 0.0022, 1, lambda p: (0, 0.6, 0.6))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_from_bm(bm, key)
    me = ob.data if hasattr(ob, "data") else ob
    if hasattr(ob, "data"):
        bpy.data.objects.remove(ob)
    me.name = key
    idx = [q.material_index for q in me.polygons]
    me.materials.clear()
    col, _ = SOLID[variant]
    rough = 0.28 if variant == "black" else 0.4
    for m in (_mat(variant, variant, rough, col), _mat(variant + "_hide", variant + "-hide", rough, col, 1), toon("#2A2A2C" if variant != "white" else "#CFCDC6", pattern="canvas", rough=0.9, name=f"arena_lin{variant == 'white'}"),
              toon(col, pattern="leather", rough=0.5, contrast=0.12, name=f"arena_lace{variant}"), toon("#C9CDD2", metallic=1.0, rough=0.2, name="arena_ring")):
        me.materials.append(m)
    for q, i in zip(me.polygons, idx):
        q.material_index = i
    me.use_fake_user = True
    return me


def build(prefix, x, coll, k=1.0, variant="black", outer=1):
    """One shoe at (x, 0, 0). Returns the list of objects, like af1_shoe.build."""
    ob = bpy.data.objects.new(f"{prefix}_arena", _mesh(variant if variant in VARIANTS else "black"))
    link(ob, coll)
    ob.location = (x, 0, 0)
    ob.scale = (k, k, k)
    return [ob]


def pair(coll, name, variant, loc, yaw=0.0, k=1.0, gap=0.066, splay=4.0, tilt=0.0):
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
