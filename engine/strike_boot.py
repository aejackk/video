"""The Balenciaga Strike lace-up boot, lofted from the user's four photos: tall canvas shaft with a padded collar, eleven
eyelets a side, cap toe, rubber bumpers on toe and heel, thick sole cut into square teeth. Each side photo is projected on
the walls of its own boot, so seams, rips, stitching and the jeans rivet sit where they do on the real pair.

Variants: black (worn canvas), denim, tan (worn canvas), blue (waxed suede). The toe points to -Y and the sole is at z = 0."""
import math

import bpy
from mathutils import Vector

from common import link, mesh_from_bm, toon

VARIANTS = ("black", "denim", "tan", "blue")
COL = {"black": ("#1D1D1E", "#343436", "#17171A", "#3A3A3D"), "denim": ("#71869A", "#27272A", "#141416", "#C9CDD2"), "tan": ("#6E5B41", "#96825F", "#8A7654", "#5C4A33"), "blue": ("#2C3C47", "#27282B", "#101418", "#26282B")}  # upper, rubber, laces, eyelets
W, H = 1120.0, 1000.0
S = 0.315 / 1000.0
HW = 0.0535
GROUND = 947
OUT = {  # measured on each photo: back edge (z, x), collar (x, z), facing edge, toe line and the eleven eyelets (x, z)
    "black": {"back": [(190, 96), (210, 96), (240, 98), (260, 104), (280, 104), (320, 99), (360, 98), (400, 100), (450, 102), (500, 100), (550, 96), (600, 83), (650, 73), (700, 69), (740, 72), (770, 75)], "top": [(120, 180), (160, 166), (200, 162), (240, 160), (280, 158), (320, 149), (360, 144), (400, 141), (440, 138)], "face": [(448, 178), (459, 229), (467, 283), (478, 334), (491, 381), (508, 426), (531, 473), (555, 513), (587, 547), (627, 572), (673, 599)], "toe": [(750, 640), (775, 645), (800, 650), (825, 651), (850, 651), (875, 652), (900, 653), (925, 654), (950, 659), (975, 666), (1000, 684), (1012, 701), (1020, 708), (1026, 712)], "eye": [(413, 185), (424, 236), (431, 290), (443, 342), (457, 392), (475, 440), (499, 491), (527, 535), (564, 574), (608, 603), (654, 630)]},
    "denim": {"back": [(190, 131), (210, 131), (240, 129), (260, 130), (280, 128), (320, 125), (360, 123), (400, 116), (450, 112), (500, 106), (550, 101), (600, 89), (650, 77), (700, 69), (740, 73), (770, 76)], "top": [(160, 172), (200, 165), (240, 160), (280, 152), (320, 157), (360, 154), (400, 145), (440, 135)], "face": [(482, 198), (485, 248), (494, 296), (503, 346), (516, 398), (530, 445), (548, 487), (575, 528), (604, 560), (642, 589), (687, 620)], "toe": [(750, 635), (775, 638), (800, 639), (825, 640), (850, 641), (875, 643), (900, 645), (925, 649), (950, 654), (975, 664), (1000, 686), (1012, 702), (1020, 707), (1026, 712)], "eye": [(446, 201), (449, 252), (459, 303), (468, 353), (481, 407), (496, 458), (516, 504), (547, 550), (580, 586), (620, 618), (667, 650)]},
    "tan": {"back": [(190, 152), (210, 152), (240, 133), (260, 120), (280, 116), (320, 128), (360, 136), (400, 133), (450, 133), (500, 133), (550, 125), (600, 111), (650, 97), (700, 85), (740, 89), (770, 89)], "top": [(200, 192), (240, 182), (280, 175), (320, 170), (360, 164), (400, 155), (440, 154)], "face": [(471, 189), (471, 243), (478, 293), (480, 347), (496, 393), (511, 438), (532, 483), (555, 519), (594, 557), (631, 581), (675, 604)], "toe": [(750, 645), (775, 653), (800, 660), (825, 661), (850, 662), (875, 662), (900, 660), (925, 659), (950, 662), (975, 667), (1000, 686), (1012, 704), (1020, 710), (1026, 712)], "eye": [(435, 189), (435, 246), (442, 296), (445, 353), (462, 405), (478, 451), (501, 501), (527, 542), (571, 585), (613, 613), (659, 636)]},
    "blue": {"back": [(190, 121), (210, 125), (240, 126), (260, 126), (280, 125), (320, 128), (360, 130), (400, 130), (450, 128), (500, 120), (550, 103), (600, 90), (650, 81), (700, 75), (740, 78), (770, 78)], "top": [(160, 176), (200, 164), (240, 157), (280, 154), (320, 150), (360, 146), (400, 143), (440, 141)], "face": [(498, 184), (501, 237), (512, 293), (522, 347), (531, 394), (545, 439), (568, 485), (595, 522), (632, 555), (669, 577), (720, 612)], "toe": [(750, 630), (775, 637), (800, 638), (825, 638), (850, 639), (875, 639), (900, 640), (925, 642), (950, 647), (975, 654), (1000, 671), (1012, 688), (1020, 699), (1026, 706)], "eye": [(462, 186), (465, 241), (476, 299), (486, 353), (496, 403), (512, 452), (537, 504), (569, 547), (610, 584), (650, 607), (699, 641)]},
}
LIP = [(60, 778), (300, 782), (400, 800), (500, 824), (600, 838), (700, 844), (780, 840), (900, 823), (1000, 806), (1060, 798)]  # where the upper meets the block of the sole
BASE = [(60, 947), (345, 947), (346, 850), (420, 862), (515, 886), (530, 940), (640, 947), (790, 945), (900, 926), (1000, 897), (1045, 878), (1060, 862)]
SLOTS = [(80, 100), (128, 146), (176, 194), (222, 240), (268, 286), (314, 330), (588, 606), (652, 670), (718, 736), (786, 804), (854, 872), (920, 936), (982, 996)]
WIDTH = [(66, 0.0), (68, 0.17), (74, 0.33), (84, 0.47), (100, 0.6), (130, 0.72), (180, 0.79), (300, 0.8), (430, 0.82), (560, 0.9), (700, 0.99), (800, 1.0), (880, 0.96), (940, 0.86), (985, 0.7), (1010, 0.55), (1022, 0.42), (1029, 0.24), (1032, 0.0)]
BUMP = [[(40, 703), (200, 705), (232, 764), (232, 900), (40, 900)], [(905, 900), (905, 800), (928, 738), (1040, 700), (1040, 900)]]


def _at(tab, x):
    if x <= tab[0][0]:
        return tab[0][1]
    for (a, va), (b, vb) in zip(tab, tab[1:]):
        if x <= b:
            return va + (vb - va) * (x - a) / max(b - a, 1e-6)
    return tab[-1][1]


def _in(poly, x, z):
    c = False
    for (a, b), (d, e) in zip(poly, poly[1:] + poly[:1]):
        if (b > z) != (e > z) and x < a + (z - b) * (d - a) / (e - b):
            c = not c
    return c


def _photo_mat(variant):
    key = f"strike_{variant}"
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    import props as P
    path = P._logo_img(f"strike-{variant}")
    if not path:
        return toon(COL[variant][0], pattern="canvas", rough=0.85, name=key)
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    t.extension = "EXTEND"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55 if variant == "blue" else 0.85
    bw = nt.nodes.new("ShaderNodeBump")
    bw.inputs["Strength"].default_value = 0.25
    bw.inputs["Distance"].default_value = 0.003
    nt.links.new(t.outputs["Color"], bw.inputs["Height"])
    nt.links.new(bw.outputs["Normal"], b.inputs["Normal"])
    c = COL[variant][0].lstrip("#")
    m.diffuse_color = tuple((int(c[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
    return m


def _mesh(variant):
    key = f"strikemesh_{variant}"
    if key in bpy.data.meshes:
        return bpy.data.meshes[key]
    import bmesh
    T = OUT[variant]
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    uvs = {}
    P3 = lambda px, pz, x: (x, 0.088 - (px - 60) * S, (GROUND - pz) * S)

    def vert(px, pz, x, uv=None):
        v = bm.verts.new(P3(px, pz, x))
        a, b = uv or (px, pz)
        uvs[v] = (a / W, 1 - b / H)
        return v

    def tri(t, lim):
        """Runs to and fro between 0 and lim: the photo is mirrored where it cannot see."""
        t = t % (2 * lim)
        return t if t < lim else 2 * lim - t

    def quad(vs, mi, smooth=True):
        if len(set(vs)) < 3:
            return
        f = bm.faces.new(vs)
        f.material_index, f.smooth = mi, smooth
        for lp in f.loops:
            lp[uvl].uv = uvs[lp.vert]

    # sole: a thick block that sticks out past the upper, square teeth cut into the sides, open arch, blunt toe
    def half(px):
        return _at(WIDTH, 66 + (px - 60) * 0.966) * HW * 1.1 + (0.004 if 66 < px < 1056 else 0)
    xs = {60, 61, 63, 66, 71, 78, 90, 110, 345, 346, 347, 515, 530, 1000, 1014, 1026, 1036, 1044, 1050, 1054, 1057, 1059, 1060} | set(range(130, 1000, 30))
    for a, b in SLOTS:
        xs |= {a, a + 1, b - 1, b}
    xs = sorted(xs)
    prev = None
    for px in xs:
        hw, zt, zb = half(px), _at(LIP, px), _at(BASE, px)
        cut = 46 if any(a < px < b for a, b in SLOTS) else 0
        deep = 0.016 if cut else 0.0  # the teeth are cut into the edge; the middle of the sole stays whole
        k = min(1.0, hw / 0.02)
        ring = [(max(0.0, hw - 0.013 * k), zt - 12), (max(0.0, hw - 0.0012 * k), zt), (hw, zt + 6), (hw + 0.0008 * k, (zt + zb) / 2), (hw + 0.0008 * k, zb - max(cut, 6)), (max(0.0, hw - deep * k), zb - max(cut, 5)), (max(0.0, hw - deep * k - 0.001 * k), zb)]
        n = len(ring) * 2
        cur = [vert(px, z, x) for x, z in ring] + [vert(px, z, -x) for x, z in reversed(ring)]
        if prev:
            for i in range(n):
                quad([prev[i], cur[i], cur[(i + 1) % n], prev[(i + 1) % n]], 1, smooth=False)
        prev = cur

    # upper: columns from the heel to the toe
    face, eye = T["face"], T["eye"]
    fx = [(face[0][0] - 14, T["top"][-1][1])] + face
    n_ = len(fx)
    toe = T["toe"]
    back_ref = _at(T["back"], 700)

    def lean(px, z):
        return px + (_at(T["back"], min(z, 720)) - back_ref) * max(0.0, 1 - (px - 66) / 330)

    def edge(px):
        if px <= fx[0][0]:
            return _at(T["top"], max(px, T["top"][0][0]))
        if px <= fx[-1][0]:
            return _at(fx, px)
        return _at([fx[-1]] + [p for p in toe if p[0] > fx[-1][0] + 8], px)

    def sil(px):
        return edge(px)

    def front(z):
        for (a, za), (b, zb) in zip(fx, fx[1:]):
            if z <= zb:
                return a + (b - a) * max(0.0, z - za) / max(zb - za, 1e-6)
        return 2000.0
    NO, NI = 46, 9
    dome = fx[-1][0] + 14
    ux = {66, 67, 68, 70, 74, 79, 86, 95, 106, 120, 136} | set(range(150, 1000, 16)) | {1004, 1010, 1015, 1019, 1022, 1025, 1027, 1029, 1030, 1031, 1032}
    ux |= {int(p[0]) for p in fx} | {int((a[0] + b[0]) / 2) for a, b in zip(fx, fx[1:])} | {int(dome) - 1, int(dome)}
    ux = sorted(ux)
    rows = []
    for px in ux:
        ze, zs = edge(px), _at(LIP, px) + 4
        wd = _at(WIDTH, px) * HW
        if px < 100:
            wd = 0.6 * HW * math.sqrt(max(0.0, 1 - ((100 - px) / 34.0) ** 2))
        open_ = px < dome
        zc = ze
        if not open_:
            ze = zc + (zs - zc) * (0.42 if px < 960 else 0.42 + 0.5 * (px - 960) / 72)
        rub_ = 800 - (px - 905) * 2.7 if px < 928 else 738 - (px - 928) * 0.34  # top line of the toe bumper
        if px >= 928:
            ze = min(rub_, zs - 6)
        nb = round((zs - rub_) / (zs - ze) * NO) if 905 < px < 928 else None
        half_ = []
        for i in range(NO + 1):
            t = i / NO
            pz = rub_ if i == nb else zs + (ze - zs) * t
            hgt = min(1.0, max(0.0, (700 - pz) / 480))
            ap = lean(px, pz)
            slim = 1 - 0.13 * math.sin(math.pi * min(1.0, hgt * 1.5)) * (1 if hgt < 0.67 else 1) + 0.05 * max(0.0, hgt - 0.6)
            w_ = wd * slim
            f = front(pz)
            b = _at(T["back"], min(pz, 720))
            if f < 1500:  # the shaft narrows towards the laces
                u = min(1.0, max(0.0, (ap - b) / max(f - b, 1)))
                q = max(0.0, (u - 0.5) / 0.5)
                w_ = w_ * (1 - (0.42 * q * q) * min(1.0, max(0.0, (690 - pz) / 160)))
            if not open_:
                w_ *= 1 - 0.2 * t ** 2.4
            d = 0.0
            if any(_in(p, ap, pz) for p in BUMP):
                d = 0.0032
            pad = 0.0026 * max(0.0, math.sin(math.pi * (pz - 165) / 95)) if 165 < pz < 260 and px < 390 else 0.0
            half_.append((max(0.0, w_ + (d + pad) * min(1.0, wd / 0.02)), pz, 0))
        ex = half_[-1][0]
        for i in range(1, NI + 1):
            t = i / NI
            if open_:  # rolled edge, then the lining down into the boot
                r = 0.0030 if px < fx[0][0] else 0.0018
                if t <= 0.45:
                    a = t / 0.45 * math.pi
                    half_.append((max(0.0, ex - r * (1 - math.cos(a))), ze - r / S * 0.8 * math.sin(a), 0))
                else:
                    q = (t - 0.45) / 0.55
                    half_.append((max(0.0, ex - 2 * r) * (1.0 - 0.4 * q if t < 0.95 else 0.0), ze + (150 if px < fx[0][0] else 26) * min(1.0, q * 1.15), 2))
            else:
                a = t * math.pi / 2
                half_.append((ex * math.cos(a) if t < 1 else 0.0, ze + (zc - ze) * math.sin(a), 0, ze + tri(t * math.hypot(ex / S, zc - ze) * 0.9, max(6.0, min(_at(LIP, px) - 16, 770 if px < 895 else 735 - (px - 928) * 0.32) - ze))))
        round_ = 72 * math.asin(min(1.0, (100 - px) / 34.0)) / 1.57 + (100 - px) if px < 100 else 0.0  # round the back of the heel
        def U(h):
            if px <= 905:
                return lean(px, h[1]) + round_, h[3] if len(h) > 3 else h[1]
            if h[1] < rub_ - 0.5:  # round the toe: cloth above, rubber bumper below
                q = px if px < 930 else 930 - (px - 930) * 0.9
                c_ = _at(toe, q)
                return q, c_ + 9 + tri(h[0] / S * 0.8, 58)
            return min(px, 968), max(h[1], rub_ + 9)
        rows.append(([vert(lean(px, h[1]), h[1], h[0], U(h)) for h in half_], [vert(lean(px, h[1]), h[1], -h[0], U(h)) for h in half_], [h[2] for h in half_]))
    for (ra, la, ma), (rb, lb, mb) in zip(rows, rows[1:]):
        for i in range(NO + NI):
            quad([ra[i], rb[i], rb[i + 1], ra[i + 1]], ma[i + 1])
            quad([la[i], la[i + 1], lb[i + 1], lb[i]], ma[i + 1])

    def wall(px, pz):
        """Half width of the upper at a photo point."""
        col = min(range(len(ux)), key=lambda q: abs(lean(ux[q], pz) - px))
        return min(rows[col][0][:NO + 1], key=lambda v: abs(v.co.z - (GROUND - pz) * S)).co.x

    def tube(pts, r, mi, seg=7, flat=1.0, closed=False):
        pv = None
        first = None
        for i, p in enumerate(pts):
            p = Vector(p)
            a, b = (pts[(i - 1) % len(pts)], pts[(i + 1) % len(pts)]) if closed else (pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)])
            d = (Vector(b) - Vector(a)).normalized()
            u = Vector((0, -0.62, 0.78))
            sd = d.cross(u)
            sd = sd.normalized() if sd.length > 1e-4 else Vector((1, 0, 0))
            nn = sd.cross(d).normalized()
            cur = []
            for q in range(seg):
                an = q * math.tau / seg
                v = bm.verts.new(p + sd * r * math.cos(an) + nn * r * flat * math.sin(an))
                uvs[v] = (0.5 + an * 0.01, i * 0.05)
                cur.append(v)
            if pv:
                for q in range(seg):
                    quad([pv[q], cur[q], cur[(q + 1) % seg], pv[(q + 1) % seg]], mi)
            first = first or cur
            pv = cur
        if closed:
            for q in range(seg):
                quad([pv[q], first[q], first[(q + 1) % seg], pv[(q + 1) % seg]], mi)
        else:
            quad(first, mi)
            quad(pv, mi)
    # tongue: a slab that fills the gap between the two lace rows and stands a little above the collar
    st = [(fx[0][0] - 26, fx[0][1] - 14)] + [(a - 4, z) for a, z in fx] + [(dome + 6, fx[-1][1] + 20)]
    prev = None
    for k, (a, z) in enumerate(st):
        hw = 0.034 if k < 2 else max(0.012, wall(min(a, fx[-1][0]), max(z, 190)) * 0.98)
        cur = []
        for side in (0, 1):
            for i in range(9):
                u = (i / 4 - 1) * (1 if side == 0 else -1)
                back = 16 * abs(u) ** 2.5 + (20 if side else 0)
                v = bm.verts.new(P3(a - back + 6, z + (6 if side else 0) + 6 * abs(u) ** 2, u * hw))
                uvs[v] = ((330 + u * 48) / W, 1 - (440 + tri(z, 130)) / H)
                cur.append(v)
        if prev:
            for i in range(18):
                quad([prev[i], cur[i], cur[(i + 1) % 18], prev[(i + 1) % 18]], 0)
        else:
            quad(cur, 0)
        prev = cur
    quad(prev, 0)
    # metal eyelets and round laces crossing over the tongue
    N0 = Vector((0, -0.62, 0.78))
    pos = []
    for k, (a, z) in enumerate(eye):
        w = wall(a, z)
        w2 = wall(a - 22, z)
        nx = Vector((22 * S, -(w - w2) if w < w2 else 0, 0)).normalized()
        pos.append((a, z, w))
        for sg in (1, -1):
            c = Vector(P3(a, z, sg * (w + 0.0006)))
            n = Vector((sg * nx.x, nx.y, 0))
            t1 = Vector((0, 0, 1))
            t2 = n.cross(t1).normalized()
            tube([c + t1 * 0.0032 * math.cos(q * math.tau / 12) + t2 * 0.0032 * math.sin(q * math.tau / 12) for q in range(12)], 0.0011, 4, seg=6, closed=True)
            f = [bm.verts.new(c + n * 0.0002 + t1 * 0.0028 * math.cos(q * math.tau / 10) + t2 * 0.0028 * math.sin(q * math.tau / 10)) for q in range(10)]
            for v in f:
                uvs[v] = (0.5, 0.5)
            quad(f, 2)

    def crown(k):
        """Point on the laces' ridge over the tongue at row k (floats allowed)."""
        i = min(int(k), len(face) - 2)
        t = k - i
        return face[i][0] + (face[i + 1][0] - face[i][0]) * t + 13, face[i][1] + (face[i + 1][1] - face[i][1]) * t - 3
    LR = 0.0027
    for k in range(len(eye)):
        for sg in (1, -1) if k < len(eye) - 1 else (1,):
            k2 = k + 1 if k < len(eye) - 1 else k
            (a, z, w), (a2, z2, w2) = pos[k], pos[k2]
            pts = []
            for i in range(19):
                t = i / 18
                c = 1 - (2 * t - 1) ** 2
                ww = w + (w2 - w) * t
                x = sg * math.copysign(1, 1 - 2 * t) * ww * min(1.0, abs(1 - 2 * t) ** 0.75 * 1.02)
                q = min(1.0, (1 - abs(1 - 2 * t)) * 2.6)
                q = q * q * (3 - 2 * q)
                cx, cz = crown(k + (k2 - k) * t)
                e = (a + (a2 - a) * t, z + (z2 - z) * t)
                p = Vector(P3(e[0] + (cx - e[0]) * q, e[1] + (cz - e[1]) * q, x))
                p += N0 * (0.0014 + (0.0016 if sg > 0 else 0.0044) * c) + Vector((math.copysign(0.0022, x) * (1 - q), 0, 0))
                pts.append(p)
            tube(pts, LR, 3, seg=8)
    # two loose ends tucked beside the tongue
    a, z, w = pos[0]
    for sg in (1, -1):
        b = [Vector(P3(a, z, sg * (w + 0.002))), Vector(P3(a + 34, z - 8, sg * w * 0.9)), Vector(P3(a + 42, z - 22, sg * w * 0.45)), Vector(P3(a + 26, z - 40, sg * w * 0.2)), Vector(P3(a - 6, z - 20, sg * w * 0.12))]
        tube(_smooth(b), LR, 3, seg=8)
    # stitches round the top of the sole
    for px in range(76, 1030, 15):
        for sg in (1, -1):
            q = [Vector(P3(px + d, _at(LIP, px + d) - 3, sg * max(0.0, half(px + d) - 0.0035))) for d in (0, 4, 8)]
            tube(q, 0.0009, 5, seg=5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_from_bm(bm, key)
    me = ob.data
    bpy.data.objects.remove(ob)
    me.name = key
    idx = [q.material_index for q in me.polygons]
    me.materials.clear()
    up, rub, lace, eyc = COL[variant]
    for m in (_photo_mat(variant), toon(rub, rough=0.6, name=f"strike_rub{variant}"), toon("#141415" if variant != "tan" else "#4E4230", pattern="canvas", rough=0.95, name=f"strike_lin{variant}"),
              toon(lace, pattern="canvas", rough=0.9, contrast=0.3, name=f"strike_lace{variant}"), toon(eyc, metallic=0.9, rough=0.3, name=f"strike_eye{variant}"), toon("#0F0F10" if variant != "tan" else "#6E5E42", rough=0.9, name=f"strike_st{variant}")):
        me.materials.append(m)
    for q, i in zip(me.polygons, idx):
        q.material_index = i
    me.use_fake_user = True
    return me


def _smooth(p, n=5):
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for q in range(n):
            t = q / n
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-1]]


def build(prefix, x, coll, k=1.0, variant="black", outer=1):
    """One boot at (x, 0, 0). Returns the list of objects, like dunk_shoe.build."""
    ob = bpy.data.objects.new(f"{prefix}_strike", _mesh(variant if variant in VARIANTS else "black"))
    link(ob, coll)
    ob.location = (x, 0, 0)
    ob.scale = (k, k, k)
    return [ob]


def pair(coll, name, variant, loc, yaw=0.0, k=1.0, gap=0.075, splay=4.0, tilt=0.0):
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
