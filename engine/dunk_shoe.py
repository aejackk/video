"""The Rick Owens Dunk (2005 to 2010), the shoe the Geobasket came from, lofted from the user's photos: thick flat sole with
a stitched rand, curved stripes round the ankle, the parody logo on the side, lace facings, tall padded tongue with a ribbed
band, laces tied in a hanging bow, zip on the inner ankle. The side photos are projected on the walls.

Variants: black (black and milk), worn (cracked leather, yellowed sole), white (black stripes), crosses (all black with
silver crosses, studs, eyelets and daggers). Shoe space and calls as geo_shoe.py."""
import math

import bpy

from common import link, mesh_from_bm, toon

VARIANTS = ("black", "worn", "white", "crosses")
COL = {"black": ("#1A1A1C", "#17171A", "#F6F6F4", "#141416"), "worn": ("#1F1F22", "#17171A", "#EFEBE2", "#E4DCCB"), "white": ("#E9EAE8", "#E9EAE8", "#F8F8F6", "#1B1B20"), "crosses": ("#1A1A1C", "#17171A", "#D8CDB4", "#141416")}  # leather, tongue, laces, lining and edge tape
W, H = 1920.0, 1848.0
S = 0.305 / 1892.0
HW = 0.057
GROUND = 1800
# side outline in photo pixels (x from heel 18 to toe 1910, y down)
BOTTOM = [(18, 1705), (40, 1757), (90, 1785), (150, 1795), (500, 1800), (1300, 1800), (1500, 1780), (1700, 1722), (1820, 1652), (1890, 1575), (1910, 1530)]
SOLETOP = [(18, 1578), (40, 1574), (1150, 1572), (1300, 1562), (1450, 1536), (1600, 1488), (1750, 1424), (1830, 1388), (1870, 1384), (1890, 1400), (1910, 1440)]
LEDGE = [(x, (z + dict(BOTTOM).get(x, z)) / 2) for x, z in ((18, 1578), (40, 1574))] + [(300, 1685), (1300, 1681), (1500, 1652), (1700, 1584), (1820, 1522), (1910, 1484)]
LEAN = [(500, 52), (700, 52), (850, 62), (1000, 54), (1100, 26), (1200, 4), (1300, 0), (1600, 0)]
EDGE = [(26, 1230), (34, 760), (44, 610), (62, 570), (300, 574), (560, 566), (615, 552), (690, 540), (755, 534), (782, 566), (800, 680), (815, 800), (836, 900), (878, 1000), (940, 1085), (1020, 1155), (1100, 1217), (1180, 1264), (1250, 1296), (1400, 1326), (1520, 1318), (1620, 1306), (1710, 1308), (1765, 1326), (1810, 1356), (1840, 1384)]
SIL = [(700, 480), (785, 560), (825, 680), (880, 795), (950, 905), (1050, 1035), (1150, 1138), (1250, 1212), (1400, 1294), (1520, 1300), (1620, 1290), (1710, 1294), (1765, 1314), (1810, 1348), (1840, 1380)]
WIDTH = [(18, 0.0), (22, 0.2), (34, 0.4), (60, 0.58), (110, 0.72), (220, 0.8), (500, 0.82), (850, 0.86), (1150, 0.96), (1400, 1.0), (1580, 0.97), (1700, 0.87), (1770, 0.76), (1820, 0.65), (1860, 0.52), (1885, 0.39), (1900, 0.25), (1907, 0.12), (1910, 0.0)]
EYE = [(735, 670), (752, 795), (786, 915), (840, 1015), (916, 1096), (1008, 1170), (1108, 1238)]


def _at(tab, x):
    if x <= tab[0][0]:
        return tab[0][1]
    for (a, va), (b, vb) in zip(tab, tab[1:]):
        if x <= b:
            return va + (vb - va) * (x - a) / (b - a)
    return tab[-1][1]


def _mat(key, img, rough, fallback, clamp=False):
    key = f"dunk_{key}"
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    import props as P
    path = P._logo_img(f"dunk-{img}")
    if not path:
        return toon(fallback, pattern="leather", rough=rough, name=key)
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    if clamp:
        t.extension = "EXTEND"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bw = nt.nodes.new("ShaderNodeBump")
    bw.inputs["Strength"].default_value = 0.2
    bw.inputs["Distance"].default_value = 0.003
    nt.links.new(t.outputs["Color"], bw.inputs["Height"])
    nt.links.new(bw.outputs["Normal"], b.inputs["Normal"])
    c = fallback.lstrip("#")
    m.diffuse_color = tuple((int(c[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
    return m


def _mesh(variant, inner=1):
    key = f"dunkmesh_{variant}{inner}"
    if key in bpy.data.meshes:
        return bpy.data.meshes[key]
    import bmesh
    from mathutils import Vector
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    uvs = {}
    lift = 0.0

    def P3(px, pz, x):
        z = (GROUND - pz) * S
        st = (GROUND - _at(SOLETOP, px)) * S
        return (x, 0.088 - (px - 18) * S, z + lift * min(1.0, max(0.0, z / max(st, 1e-4))))

    def vert(px, pz, x, uv=None):
        v = bm.verts.new(P3(px, pz, x))
        uvs[v] = uv or (px / W, 1 - pz / H)
        return v

    def quad(vs, mi, smooth=True):
        if len(set(vs)) < 3:
            return
        f = bm.faces.new(vs)
        f.material_index, f.smooth = mi, smooth
        for lp in f.loops:
            lp[uvl].uv = uvs[lp.vert]

    hide = lambda px, x: (px / 700.0, x / (700.0 * S) + 0.5)
    # sole: stitched rand, the ledge that sticks out half way down, lower half with saw teeth cut in the bottom edge
    xs = set([18, 20, 23, 28, 34, 44, 60, 84, 1850, 1860, 1870, 1878, 1885, 1892, 1897, 1901, 1905, 1908, 1910] + list(range(110, 1870, 30)))
    for k in range(3, 29):
        xs |= {k * 63, k * 63 + 6}
    prev = None
    for px in sorted(xs):
        hw, zt, zb, zl = _at(WIDTH, px) * HW * 1.03, _at(SOLETOP, px), _at(BOTTOM, px), _at(LEDGE, px)
        q = ((px - 189) % 63) / 63.0 if 189 <= px <= 1800 else 0.0
        zc = zb
        out = lambda d: hw + d * min(1.0, hw / 0.02)
        ring = [(out(-0.008), zt + 3), (out(-0.0012), zt), (out(0.0), zt + 10), (out(-0.0012), zl - 22), (out(0.0034), zl - 4), (out(0.0036), zl + 5), (out(-0.0002), zl + 26), (out(-0.0004), zb - 34), (out(-0.003), zc)]
        n = len(ring) * 2
        cur = [vert(px, z, max(0.0, x)) for x, z in ring] + [vert(px, z, -max(0.0, x)) for x, z in reversed(ring)]
        if prev:
            for i in range(n):
                quad([prev[i], cur[i], cur[(i + 1) % n], prev[(i + 1) % n]], 0, smooth=i not in (8, 7, 9))
        prev = cur

    # upper
    def rib(px, pz):
        """The three fat padded rolls round the collar."""
        if pz > 1110 or px > 640:
            return 0.0
        lim = 640
        k = min(1.0, max(0.0, (lim - px) / 40))
        for a, b in ((560, 735), (735, 930), (930, 1110)):
            if a <= pz < b:
                return 0.0026 * k * math.sin(math.pi * (pz - a) / (b - a)) ** 0.6
        return 0.0
    NO, NI = 34, 8
    rows = []
    ux = [26, 28, 31, 35, 40, 47, 56, 68, 84, 104, 130, 160] + list(range(190, 1820, 24)) + [590, 610, 755, 765, 775, 785, 792, 800, 808, 816, 824, 832, 840, 850, 1780, 1800, 1812, 1822]
    for px in sorted(set(ux)):
        w_, ze, zs = _at(WIDTH, px) * HW * 0.965, _at(EDGE, px), _at(SOLETOP, px) + 6
        if px < 60:
            w_ = HW * 0.965 * 0.58 * math.sqrt(max(0.0, 1 - ((60 - px) / 34.0) ** 2))
        ankle = min(1.0, max(0.0, (1250 - px) / 500))
        cap = min(1.0, max(0.0, (px - 1300) / 200))
        heel = max(0.0, 1 - (px - 26) / 80)
        half = []
        for i in range(NO + 1):
            t = i / NO
            pz = zs + (ze - zs) * t
            hgt = min(1.0, max(0.0, (1530 - pz) / 1000))
            slim = 1 - (0.27 * math.sin(min(1.0, hgt * 1.25) * math.pi / 2) - 0.03 * max(0, hgt - 0.6)) * ankle
            low = 1 - (1 - ankle) * (0.42 - 0.06 * cap) * t ** 2.6
            bulge = 0.0016 * math.sin(math.pi * min(1.0, (1530 - pz) / 330)) * (1 - ankle) if pz > 1200 else 0
            half.append((max(0.0, w_ * slim * low + (rib(px, pz) + bulge) * min(1.0, w_ / 0.015)), pz, None, 0))
        ex = half[-1][0]
        zc = _at(SIL, px)
        for i in range(1, NI + 1):
            t = i / NI
            if px < 90:
                half.append((ex * (1 - t), ze + 14 * math.sin(math.pi * t / 2) * 0, hide(px, ex * (1 - t)), 3))
            elif px >= 800:
                k = min(1.0, max(0.0, (px - 1240) / 240))
                s_ = math.sin(t * math.pi / 2)
                x = ex * ((1 - t) * (1 - k) + (math.cos(t * math.pi / 2) if t < 1 else 0.0) * k)
                half.append((x, ze + 10 * (1 - t) * (1 - k) + (zc - ze) * (s_ ** 0.8 * (1 - k) + s_ * k), hide(px, x), 1))
            else:  # rolled edge, then down the lining into the shoe
                r = 0.0052 if px < 580 else 0.0022
                if t <= 0.5:
                    a = t * 2 * math.pi
                    half.append((max(0.0, ex - r * (1 - math.cos(a))), ze - r / S * 0.7 * math.sin(a), hide(px, a * 0.004), 3 if px < 575 else 1))
                else:
                    q = (t - 0.5) * 2
                    half.append((max(0.0, ex - r * 2.1) * (1 if t < 0.95 else 0.0), ze + (1180 - ze) * min(1.0, q * 1.2), hide(px, 0.01 + q * 0.05), 2))
        lx = lambda z: px + _at(LEAN, z) * max(0.0, 1 - (px - 26) / 560)
        rows.append(([vert(lx(z), z, x, u) for x, z, u, _ in half], [vert(lx(z), z, -x, u) for x, z, u, _ in half], [m for *_, m in half]))
    for (ra, la, ma), (rb, lb, mb) in zip(rows, rows[1:]):
        for i in range(NO + NI):
            mi = ma[i + 1] if i >= NO else 0
            quad([ra[i], rb[i], rb[i + 1], ra[i + 1]], mi)
            quad([la[i], la[i + 1], lb[i + 1], lb[i]], mi)
    r, l, _ = rows[-1]
    for i in range(NO + NI):
        quad([r[i], r[i + 1], l[i + 1], l[i]], 1 if variant != 'white' else 0)
    # tongue: a curved padded slab, front point, edge point, half width, puff
    st = [(960, 900, 800, 880, 0.030, 0), (840, 690, 640, 720, 0.031, 1), (775, 545, 520, 600, 0.032, 1), (726, 445, 440, 520, 0.033, 0), (690, 385, 436, 440, 0.0335, 1), (640, 316, 442, 350, 0.0335, 1), (610, 286, 446, 312, 0.0325, -1), (608, 262, 444, 290, 0.034, 1), (600, 205, 420, 240, 0.0345, 1), (592, 172, 402, 200, 0.0335, -1), (584, 146, 396, 172, 0.0335, 1), (560, 104, 394, 130, 0.032, 1), (520, 74, 404, 98, 0.029, 0), (486, 64, 420, 84, 0.024, -1)]
    fine = []
    for a, b in zip(st, st[1:]):
        for q in range(4):
            t = q / 4
            fine.append(tuple(u + (v - u) * t for u, v in zip(a, b)))
    fine.append(st[-1])
    prev = None
    for fx, fz, bx, bz, hw, pf in fine:
        fx += 12 * pf
        hw += 0.0008 * pf
        cur = []
        for side in (0, 1):
            for i in range(13):
                a = (i / 6 - 1) * (1 if side == 0 else -1)
                c = abs(a) ** 2.4
                in_ = 52 * (1 - abs(a) ** 6) + 14
                px, pz = fx + (bx - fx) * c - (in_ if side else 0), fz + (bz - fz) * c + (8 if side else 0)
                pad = 10 * (1 - min(1.0, abs(a) / 0.62) ** 4) if not side and 330 < fz < 470 else 0  # the square pad on the front
                v = bm.verts.new(P3(px + pad, pz, a * hw))
                uvs[v] = hide(fz * 1.0, a * hw)
                cur.append(v)
        if prev:
            for i in range(26):
                quad([prev[i], cur[i], cur[(i + 1) % 26], prev[(i + 1) % 26]], 5 if i in (0, 11, 12, 13, 24, 25) else 1 if i < 12 else 2)
        else:
            quad(cur, 1)
        prev = cur
    quad(prev, 1)

    def strap(pts, w, th, mi, up):
        pv = None
        for i, p in enumerate(pts):
            p = Vector(p)
            d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
            u = Vector(up(p, i) if callable(up) else up)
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
    # ribbed band over the top of the tongue
    strap([P3(628, 262, 0), P3(624, 205, 0), P3(613, 150, 0), P3(586, 96, 0), P3(540, 62, 0), P3(486, 52, 0), P3(436, 76, 0), P3(400, 130, 0)], 0.034, 0.002, 5, lambda p, i: (0, -1 if i < 3 else -0.4 if i < 6 else 0.7, 0.2 if i < 3 else 1 if i < 6 else 0.4))
    for q in range(9):
        x = -0.0145 + q * 0.0036
        strap([P3(634, 258, x), P3(630, 205, x), P3(619, 148, x), P3(590, 91, x), P3(541, 56, x)], 0.0012, 0.0012, 5, lambda p, i: (0, -1, 0.2 if i < 3 else 1))

    def wall(px, pz):
        """Half width of the upper at a height, to seat the laces on it."""
        for (ra, _, _), a in zip(rows, sorted(set(ux))):
            if a >= px:
                best = min(ra[:NO + 1], key=lambda v: abs(v.co.z - P3(px, pz, 0)[2]))
                return best.co.x
        return 0.03
    # flat laces over the tongue, from eyelet to eyelet, with little crossing diagonals
    LW, LT = 0.0088, 0.0019
    N0 = Vector((0, -0.62, 0.78))
    for k, (px, pz) in enumerate(EYE[1:], 1):
        ex = wall(px, pz)
        nx = EYE[min(k + 1, len(EYE) - 1)]
        for q_, (tx, tz) in enumerate(((px, pz),) if k == len(EYE) - 1 else ((px, pz), nx)):
            for sg in ((1,) if q_ == 0 else (1,)):
                pts = []
                for i in range(13):
                    t = i / 12
                    x = ex * (1 - 2 * t) * 1.02
                    u = 1 - (abs(x) / ex) ** 4
                    cx, cz = px + (tx - px) * t, pz + (tz - pz) * t
                    front = Vector(P3(cx + 92 * u, cz - 58 * u, x))
                    pts.append(front + N0 * (0.005 + 0.0022 * q_))
                strap(pts, LW, LT, 4, lambda p, i: (0.9 * p.x / ex, -0.62, 0.6))
    if variant == "crosses":  # silver eyelets
        for px, pz in EYE:
            for sg in (1, -1):
                c = Vector(P3(px, pz, sg * (wall(px, pz) + 0.0012)))
                strap([c + Vector((0, 0.0062 * math.cos(q * math.pi / 6), 0.0062 * math.sin(q * math.pi / 6))) for q in range(13)], 0.0032, 0.0022, 6, (sg, 0, 0))
    # knot and hanging bow
    kn = Vector(P3(915, 760, 0)) + Vector((0, -0.004, 0.004))
    for a in range(3):
        strap([kn + Vector((0.009 * math.cos(q) * 1.1, -0.006 * math.sin(q), 0.004 * math.sin(q * 2 + a) + (a - 1) * 0.003)) for q in (i * math.pi / 5 for i in range(11))], LW * 0.8, LT * 1.3, 4, lambda p, i: (p - kn) + Vector((0, -0.001, 0.0001)))
    for sg in (1, -1):
        lp = [(0, 0, 0), (0.016, -0.012, 0.004), (0.03, -0.018, -0.012), (0.036, -0.02, -0.04), (0.031, -0.02, -0.062), (0.024, -0.021, -0.066), (0.021, -0.02, -0.05), (0.014, -0.014, -0.02), (0.003, -0.006, -0.002)]
        strap(_smooth([kn + Vector((sg * x, y, z)) for x, y, z in lp]), LW, LT, 4, lambda p, i: (0.35 * sg, -1, 0.15))
        tl = [(0, -0.002, 0.002), (0.012, -0.018, 0.0), (0.02, -0.032, -0.022), (0.025, -0.042, -0.052), (0.028 + 0.004 * sg, -0.05, -0.076)]
        pts = _smooth([kn + Vector((sg * x, y, z)) for x, y, z in tl])
        strap(pts, LW, LT, 4, lambda p, i: (0.35 * sg, -1, 0.2))
        e, d = pts[-1], (pts[-1] - pts[-2]).normalized()
        strap([e, e + d * 0.006, e + d * 0.013], 0.0034, 0.0032, 5, (0, -1, 0.2))
    # zip on the inner ankle: tape, steel teeth, slider and puller
    zp = []
    for i in range(27):
        t = i / 26
        px, pz = 400 + 60 * t, 556 + 640 * t
        zp.append(Vector(P3(px, pz, inner * (wall(px, pz) + 0.0006))))
    xs_ = [abs(v.x) for v in zp]
    for i, v in enumerate(zp):
        v.x = inner * max(sum(xs_[max(0, i - 4):i + 5]) / len(xs_[max(0, i - 4):i + 5]), xs_[i])
    strap(zp, 0.013, 0.0018, 5, (inner, 0, 0))
    for a, b in zip(zp, zp[1:]):
        for q in range(4):
            c = a.lerp(b, q / 4) + Vector((inner * 0.0018, 0, 0))
            for s_ in (-1, 1):
                strap([c + Vector((0, s_ * 0.0002, s_ * 0.0004)), c + Vector((0, s_ * 0.0028, s_ * 0.0004))], 0.0009, 0.0014, 6, (inner, 0, 0))
    c = zp[1] + Vector((inner * 0.003, 0, 0))
    strap([c, c + Vector((0, 0, -0.011))], 0.008, 0.003, 6, (inner, 0, 0))
    strap([c + Vector((inner * 0.002, 0, -0.006)), c + Vector((inner * 0.0035, 0, -0.02)), c + Vector((inner * 0.0025, 0, -0.036))], 0.005, 0.0016, 6, (inner, 0, 0))
    if variant in ("worn", "crosses"):  # steel staples pressed into the back of the sole
        for px in (30, 62, 110, 165, 225, 290):
            for sg in (1, -1):
                a = [Vector(P3(px + d, 1628, sg * (_at(WIDTH, px + d) * HW * 1.03 + 0.0012))) for d in (-9, 9)]
                strap([a[0], a[1]], 0.0026, 0.002, 6, (sg, 0.3 if px < 80 else 0, 0))
    if variant == "white":  # punched holes on the toe
        for a_ in range(5):
            for b_ in (-2, -1, 0, 1, 2):
                px, x = 1470 + a_ * 44 + 12 * (b_ % 2), b_ * 0.0085 * (1 - 0.06 * a_)
                row = rows[min(range(len(rows)), key=lambda q: abs(sorted(set(ux))[q] - px))][0]
                n = min(row[NO:], key=lambda v: abs(v.co.x - abs(x)))
                c = Vector((x, P3(px, 0, 0)[1], n.co.z + 0.0004))
                f = [bm.verts.new(c + Vector((0.0013 * math.cos(q * math.pi / 4), 0.0013 * math.sin(q * math.pi / 4), 0.0002))) for q in range(8)]
                for v in f:
                    uvs[v] = (0.5, 0.5)
                quad(f, 5)
    if variant == "crosses":  # silver: flared cross on the tongue pad, studs beside the band, daggers on zip and heel
        o, up_, ot = Vector(P3(722, 400, 0)), Vector((0, 0.33, 0.94)).normalized(), Vector((0, -0.94, 0.33)).normalized()
        o = o + ot * 0.004
        rt = Vector((1, 0, 0))
        for d, L in ((up_, 0.018), (-up_, 0.03), (rt, 0.015), (-rt, 0.015)):
            sd = rt if abs(d.x) < 0.5 else up_
            for k_ in (-1, 0, 1):
                strap([o, o + d * L * 0.55 + sd * k_ * 0.0008, o + d * L * 0.85 + sd * k_ * 0.0034, o + d * L * (1.0 if k_ == 0 else 0.93) + sd * k_ * 0.0062], 0.0036, 0.0026, 6, tuple(ot))
        for sg in (1, -1):
            c = Vector(P3(598, 180, sg * 0.0262)) + Vector((0, -0.003, 0))
            for q in range(4):
                e = Vector((math.cos(q * math.pi / 4), 0, math.sin(q * math.pi / 4)))
                strap([c - e * 0.0048, c + e * 0.0048], 0.0026, 0.0022, 6, (0, -1, 0.2))
        c = zp[1] + Vector((inner * 0.0045, 0, -0.034))
        strap([c, c + Vector((0, 0, -0.01)), c + Vector((0, 0, -0.026))], 0.0058, 0.0024, 6, (inner, 0, 0))
        strap([c + Vector((0, 0.006, -0.004)), c + Vector((0, -0.006, -0.004))], 0.0026, 0.0026, 6, (inner, 0, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_from_bm(bm, key)
    me = ob.data if hasattr(ob, "data") else ob
    if hasattr(ob, "data"):
        bpy.data.objects.remove(ob)
    me.name = key
    idx = [q.material_index for q in me.polygons]
    me.materials.clear()
    lea, pale, lace, lin = COL[variant]
    for m in (_mat(variant, variant, 0.4, lea, True), _mat(variant + "_hide", variant + "-hide", 0.4, lea), toon(lin, pattern="canvas", rough=0.9, name=f"dunk_lin{variant}"),
              _mat(variant + "_hide", variant + "-hide", 0.4, lea), toon(lace, pattern="canvas", rough=0.92, contrast=0.2, name=f"dunk_lace{variant}"), toon("#121214", pattern="canvas", rough=0.9, name="dunk_web"), toon("#C9CDD2", metallic=1.0, rough=0.22, name="dunk_zip")):
        me.materials.append(m)
    for q, i in zip(me.polygons, idx):
        q.material_index = i
    me.use_fake_user = True
    return me


def _smooth(p, n=4):
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for q in range(n):
            t = q / n
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-1]]


def build(prefix, x, coll, k=1.0, variant="black", outer=1):
    """One shoe at (x, 0, 0). Returns the list of objects, like arena_shoe.build."""
    ob = bpy.data.objects.new(f"{prefix}_dunk", _mesh(variant if variant in VARIANTS else "black", 1 if x <= 0 else -1))
    link(ob, coll)
    ob.location = (x, 0, 0)
    ob.scale = (k, k, k)
    return [ob]


def pair(coll, name, variant, loc, yaw=0.0, k=1.0, gap=0.07, splay=4.0, tilt=0.0):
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
