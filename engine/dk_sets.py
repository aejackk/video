"""Five sets for the Rick Owens Dunks video: his house in Paris (raw concrete room and carved white salon, from the PIN-UP
photos), a sole-moulding workshop, the old railway station in Florence with the thirty looks in January 2006 (built from
written descriptions), a silver workshop, and the terrace of the house. No logos, and nobody real is shown."""
import math
import random

import bpy
from mathutils import Vector

import dunk_shoe as G
from ac_sets import _bulb, _root
from ar_sets import _garment, _many
from cdg_sets import _guy, _pic, _sheet
from common import box, capsule, cylinder, plane, sphere, toon, torus
from gat_sets import _kit, _point
from gb_sets import _hide, _last, cone
from look import area_light, lights
from sets import _glass_mat, _seg, _spot
from va_sets import _easel, _sway

HP = math.pi / 2
R = math.radians


def _m(name, col, **k):
    return toon(col, name="dk_" + name, **k)


def _std():
    return _m("blk", "#1B1B1E", rough=0.4), _m("steel", "#C3C8CD", metallic=0.9, rough=0.25)


def _leaves(coll, n, pts, size, cols, seed=0):
    """Thousands of small leaves as a few meshes. pts: list of (x, y, z)."""
    rnd = random.Random(seed)
    for k, col in enumerate(cols):
        vs, fs = [], []
        for x, y, z in pts[k::len(cols)]:
            a, b, s = rnd.uniform(0, 6.28), rnd.uniform(-0.9, 0.9), size * rnd.uniform(0.6, 1.3)
            u = Vector((math.cos(a), math.sin(a), -0.35)) * s
            w = Vector((-math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b))) * s * 0.45
            c, o = Vector((x, y, z)), len(vs)
            vs += [tuple(c - u), tuple(c + w), tuple(c + u), tuple(c - w)]
            fs.append((o, o + 1, o + 2, o + 3))
        me = bpy.data.meshes.new(f"{n}{k}")
        me.from_pydata(vs, [], fs)
        me.materials.append(_m("lf" + col, col, rough=0.75))
        coll.objects.link(bpy.data.objects.new(f"{n}{k}", me))


def _tiles(coll, n, img, x0, x1, y0, y1, s, z=0.0, up=False):
    """A picture tiled as a floor or ceiling."""
    nx, ny = math.ceil((x1 - x0) / s), math.ceil((y1 - y0) / s)
    for i in range(nx):
        for j in range(ny):
            _pic(coll, f"{n}{i}_{j}", img, s, s, (x0 + s * (i + 0.5), y0 + s * (j + 0.5), z), rot=(math.pi if up else 0, 0, 0))


def _panel(coll, n, cx, y, cz, w, h, m, side=0):
    """A carved wall panel: two nested mouldings with a small leaf ornament at the top. side: 0 back wall, 1/-1 side wall at x=cx."""
    P = lambda u, d, z: (cx + u, y - d, z) if not side else (cx - side * d, y + u, z)
    S = lambda a, b, c: (a, b, c) if not side else (b, a, c)
    it = []
    for k, (q, t, d) in enumerate(((0.0, 0.045, 0.02), (0.075, 0.018, 0.012))):
        a, b = w / 2 - q, h / 2 - q
        it += [(S(2 * a, 2 * d, t), P(0, d / 2, cz + s * b), 0) for s in (-1, 1)] + [(S(t, 2 * d, 2 * b + t), P(s * a, d / 2, cz), 0) for s in (-1, 1)]
    _many(coll, n, it, m)
    if h > 1.0 and w > 0.35:
        for s in (-1, 0, 1):
            o = sphere(f"{n}o{s}", 0.05, P(s * 0.075, 0.012, cz + h / 2 - 0.2 - abs(s) * 0.03), (1, 1, 1), None, mat=m, outline=0, coll=coll, segs=10)
            o.scale = (0.5, 0.35, 1.3) if not side else (0.35, 0.5, 1.3)
            o.rotation_euler = (0, s * 0.7, 0) if not side else (s * 0.7, 0, 0)
        for k in range(5):
            sphere(f"{n}d{k}", 0.018 - k * 0.002, P(0, 0.012, cz + h / 2 - 0.3 - k * 0.045), (1, 1, 1), None, mat=m, outline=0, coll=coll, segs=8)


def _tripod(coll, n, x, y, yaw, h=1.35):
    r = _root(coll, n, (x, y, 0), yaw)
    blk, st = _std()
    ps = [_seg(coll, f"{n}l{a}", (0, 0, h - 0.1), (0.36 * math.cos(a * 2.094 + 0.5), 0.36 * math.sin(a * 2.094 + 0.5), 0), 0.014, blk) for a in range(3)]
    ps += [box(n + "b", (0.17, 0.12, 0.13), (0, 0, h), None, mat=blk, bevel=0.015, outline=0.003, coll=coll), cylinder(n + "n", 0.045, 0.12, (0, -0.11, h), None, mat=blk, rot=(HP, 0, 0), outline=0.002, coll=coll), cylinder(n + "g", 0.036, 0.005, (0, -0.172, h), None, mat=_m("lens", "#3A5A78", rough=0.05), rot=(HP, 0, 0), outline=0, coll=coll)]
    return _kit(coll, r, n, ps)


def _softbox(coll, n, x, y, yaw, z=2.1):
    r = _root(coll, n, (x, y, 0), yaw)
    blk, st = _std()
    ps = [_seg(coll, n + "p", (0, 0, 0), (0, 0, z), 0.016, blk)] + [_seg(coll, f"{n}l{a}", (0, 0, 0.35), (0.38 * math.cos(a * 2.094), 0.38 * math.sin(a * 2.094), 0), 0.012, blk) for a in range(3)]
    ps += [box(n + "b", (0.75, 0.24, 0.95), (0, 0, z), None, mat=blk, bevel=0.03, outline=0.005, coll=coll, rot=(0.25, 0, 0)), box(n + "f", (0.69, 0.01, 0.89), (0, -0.125, z - 0.03), None, mat=_m("soft", "#FFF7EA", emission=3.2), bevel=0, outline=0, coll=coll, rot=(0.25, 0, 0))]
    return _kit(coll, r, n, ps)


# ================================================================ 1. the house in Paris
def dk_house(coll, opts):
    rnd = random.Random(2006)
    blk, st = _std()
    w, y0, y1, h = 6.5, -6.0, 5.4, 3.5
    X = w / 2
    con = _m("con", "#BDB9B0", pattern="concrete", rough=0.9, contrast=0.35)
    felt, feltd = _m("felt", "#77747A", pattern="canvas", rough=1.0, contrast=0.2), _m("feltd", "#57555B", pattern="canvas", rough=1.0, contrast=0.2)
    ply = _m("ply", "#242225", pattern="wood", rough=0.45, contrast=0.3)
    wht = _m("mould", "#FBF8F1", rough=0.5)
    _tiles(coll, "fl", "dkconc", -4, 4, -6, 6, 4)
    # right wall of patched plasterboard; a raw strip of old plaster along the top, like the photos
    _pic(coll, "wr", "dkfiller", y1 - y0, h - 0.35, (X, (y0 + y1) / 2, (h - 0.35) / 2), rot=(HP, 0, -HP))
    box("wrt", (0.04, y1 - y0, 0.4), (X, (y0 + y1) / 2, h - 0.2), None, mat=_m("oldpl", "#C2AE92", pattern="concrete", rough=0.95, contrast=0.4), bevel=0, outline=0, coll=coll)
    # ceiling: board-marked slab, deep beams, louvred strip lights, hanging wires with bare bulbs
    _tiles(coll, "ce", "dkceil", -4, 4, -6, 6, 4, z=h, up=True)
    for k, y in enumerate((-3.6, -1.7, 0.2, 2.1, 4.0)):
        box(f"bm{k}", (w, 0.3, 0.38), (0, y, h - 0.19), None, mat=con, bevel=0.012, outline=0.004, coll=coll)
        for s in (-1, 1):
            x = s * 1.75
            box(f"sl{k}{s}", (1.25, 0.36, 0.09), (x, y + 0.95, h - 0.3), None, mat=_m("lamp", "#D9DCDD", rough=0.35), bevel=0.008, outline=0.003, coll=coll)
            for q in (-0.09, 0.09):
                box(f"st{k}{s}{q}", (1.15, 0.035, 0.02), (x, y + 0.95 + q, h - 0.35), None, mat=_m("tube", "#F7FBFF", emission=4), bevel=0, outline=0, coll=coll).visible_shadow = False
            _many(coll, f"lv{k}{s}", [((0.012, 0.34, 0.05), (x - 0.55 + q * 0.11, y + 0.95, h - 0.365), 0) for q in range(11)], _m("lamp", "#D9DCDD", rough=0.35))
    for s, y in ((-0.35, 1.25), (0.3, 1.4), (0.05, 1.05)):
        p = [(s * 0.2, 1.3, h - 0.35)]
        for q in range(1, 9):
            p.append((s * q / 8 + 0.06 * math.sin(q * 1.9 + s * 9), 1.3 + (y - 1.3) * q / 8 + 0.05 * math.cos(q * 2.3), h - 0.35 - q * 0.055 - abs(s) * 0.3 * q / 8))
        for a, b in zip(p, p[1:]):
            _seg(coll, f"wi{s}{a[2]:.3f}", a, b, 0.008, blk)
        sphere(f"wb{s}", 0.05, (p[-1][0], p[-1][1], p[-1][2] - 0.07), (1, 1, 1.2), None, mat=_m("bulb", "#FFE7B8", emission=7), outline=0, coll=coll, segs=14).visible_shadow = False
    # left wall: concrete piers and four tall white French windows onto the ministry garden, two standing open
    _pic(coll, "gd", "dkgarden", 26, 10.8, (-X - 3.6, 0, 2.3), rot=(HP, 0, HP), emission=1.25)
    ys = (-4.6, -2.1, 0.4, 2.9)
    _many(coll, "wl", [((0.4, 0.95, h), (-X - 0.2, y + 1.25, h / 2), 0) for y in (-7.1,) + ys] + [((0.4, 13, 0.55), (-X - 0.2, 0, h - 0.27), 0), ((0.4, 13, 0.1), (-X - 0.2, 0, 0.05), 0)], _m("wlp", "#D6D1C6", pattern="concrete", rough=0.95, contrast=0.25))
    fr = _m("wfr", "#F4F2EC", rough=0.35)
    for k, y in enumerate(ys):
        for s in (-1, 1):
            r = _root(coll, f"wd{k}{s}", (-X - 0.1, y + s * 0.77, 0), s * (-72 if k in (1, 3) else 0))
            L = -s * 0.76
            ps = [_many(coll, f"wd{k}{s}f", [((0.05, 0.07, 2.85), (0, L * t, 1.5), 0) for t in (0.045, 0.955)] + [((0.05, 0.76, 0.08), (0, L / 2, z), 0) for z in (0.14, 0.85, 1.75, 2.88)], fr), box(f"wd{k}{s}g", (0.01, 0.7, 2.7), (0, L / 2, 1.5), None, mat=_glass_mat(), bevel=0, outline=0, coll=coll)]
            _kit(coll, r, f"wd{k}{s}", ps)
        _many(coll, f"rl{k}", [((0.03, 0.02, 0.85), (-X - 0.42, y - 0.75 + q * 0.125, 0.55), 0) for q in range(13)] + [((0.05, 1.6, 0.04), (-X - 0.42, y, 0.98), 0)], blk)
    # low row of dark cushions under the windows
    for k in range(9):
        box(f"cu{k}", (0.6, 0.62, 0.24), (-X + 0.42, -3.7 + k * 0.72, 0.13), None, mat=feltd if k % 3 else felt, bevel=0.07, outline=0.005, coll=coll)
        box(f"cv{k}", (0.2, 0.6, 0.42), (-X + 0.2, -3.7 + k * 0.72, 0.42), None, mat=feltd if k % 2 else felt, bevel=0.07, outline=0.005, coll=coll, rot=(0, -0.18, 0))
    # back wall: broken concrete opening into the salon
    ow = 2.15
    _many(coll, "wb", [((X - ow, 0.35, h), (s * (X + ow) / 2, y1 + 0.17, h / 2), 0) for s in (-1, 1)] + [((2 * ow, 0.35, 0.4), (0, y1 + 0.17, h - 0.2), 0)], con)
    for s in (-1, 1):
        for k in range(13):
            box(f"bk{s}{k}", (rnd.uniform(0.05, 0.14), 0.37, 0.25), (s * (ow + 0.01), y1 + 0.17, 0.12 + k * 0.245), None, mat=_m("brk", "#B79A7E", pattern="concrete", rough=0.95, contrast=0.4), bevel=0.02, outline=0.002, coll=coll)
    # the salon: herringbone oak, carved panels, marble fireplace, mirror, black table with the antler
    sy0, sy1, sh = y1 + 0.35, y1 + 5.2, 4.1
    _tiles(coll, "hb", "dkherring", -4, 4, sy0 - 0.05, sy1, 1.6, z=0.004)
    sw = _m("salon", "#DDD6C8", rough=0.7)
    box("sb", (8, 0.1, sh), (0, sy1 + 0.05, sh / 2), None, mat=sw, bevel=0, outline=0, coll=coll)
    for s in (-1, 1):
        box(f"ss{s}", (0.1, 5, sh), (s * 3.9, (sy0 + sy1) / 2, sh / 2), None, mat=sw, bevel=0, outline=0, coll=coll)
        for q in range(3):
            _panel(coll, f"ps{s}{q}", s * 3.85, sy0 + 0.9 + q * 1.5, 2.05, 1.15, 2.1, wht, side=s)
    box("sc", (8, 5.2, 0.05), (0, (sy0 + sy1) / 2, sh), None, mat=sw, bevel=0, outline=0, coll=coll)
    _many(coll, "crn", [((7.8, 0.14 + q * 0.06, 0.06), (0, sy1 - 0.07 - q * 0.03, sh - 0.28 + q * 0.07), 0) for q in range(4)] + [((7.8, 0.05, 0.16), (0, sy1 - 0.02, 0.08), 0), ((7.8, 0.05, 0.05), (0, sy1 - 0.02, 0.95), 0)], wht)
    for k, (x, pw) in enumerate(((-3.0, 1.2), (-1.62, 0.9), (1.62, 0.9), (3.0, 1.2))):
        _panel(coll, f"pb{k}", x, sy1, 2.35, pw, 2.35, wht)
        _panel(coll, f"pl{k}", x, sy1, 0.54, pw, 0.62, wht)
    mar = _m("marb", "#E6E1D8", pattern="concrete", rough=0.2, contrast=0.12)
    _many(coll, "fp", [((0.22, 0.34, 1.05), (s * 0.72, sy1 - 0.17, 0.52), 0) for s in (-1, 1)] + [((1.7, 0.42, 0.08), (0, sy1 - 0.2, 1.1), 0), ((1.5, 0.3, 0.2), (0, sy1 - 0.15, 0.97), 0)], mar)
    box("fpi", (1.24, 0.3, 0.88), (0, sy1 - 0.1, 0.44), None, mat=blk, bevel=0, outline=0, coll=coll)
    box("mir", (1.2, 0.03, 1.75), (0, sy1 - 0.03, 2.1), None, mat=_m("mirr", "#C9D3D6", metallic=1.0, rough=0.06), bevel=0, outline=0, coll=coll)
    _many(coll, "mif", [((0.08, 0.08, 1.95), (s * 0.63, sy1 - 0.04, 2.1), 0) for s in (-1, 1)] + [((1.34, 0.08, 0.08), (0, sy1 - 0.04, z), 0) for z in (1.18, 3.02)], wht)
    for s in (-1, 1):
        sphere(f"scn{s}", 0.09, (s * 0.98, sy1 - 0.12, 2.15), (1, 0.8, 1), None, mat=_m("scn", "#FFF3DA", emission=3), outline=0, coll=coll, segs=16)
    r = _root(coll, "ant", (-1.05, sy1 - 1.15, 0), 8)
    ps = [_many(coll, "antt", [((1.0, 0.5, 0.08), (0, 0, 0.72), 0), ((0.08, 0.5, 0.7), (-0.46, 0, 0.35), 0), ((0.08, 0.5, 0.7), (0.46, 0, 0.35), 0), ((0.62, 0.06, 0.34), (0.1, 0.2, 0.92), 0)], ply)]
    an = _m("antl", "#8E7F6E", pattern="wood", rough=0.7)
    pts = [(-0.3, -0.05, 0.76), (-0.34, -0.05, 0.98), (-0.42, -0.05, 1.18), (-0.44, -0.05, 1.36)]
    ps += [_seg(coll, f"an{q}", a, b, 0.028, an) for q, (a, b) in enumerate(zip(pts, pts[1:]))]
    ps.append(sphere("anp", 0.17, (-0.46, -0.05, 1.48), (0.75, 0.16, 1.25), None, mat=an, outline=0.003, coll=coll, segs=16))
    ps += [_seg(coll, f"at{q}", (-0.46 + 0.1 * math.cos(a), -0.05, 1.5 + 0.17 * math.sin(a)), (-0.46 + 0.3 * math.cos(a), -0.05, 1.52 + 0.36 * math.sin(a)), 0.014, an) for q, a in enumerate((-0.5, 0.1, 0.6, 1.1, 1.6, 2.1, 2.6, 3.1))]
    _kit(coll, r, "ant", ps)
    # worn felt rug and an open crate of shoe boxes in the walking space's edges
    box("rug", (2.3, 1.7, 0.012), (0.95, 1.55, 0.006), None, mat=_m("rug", "#4A494F", pattern="knit", rough=1.0, contrast=0.4), bevel=0.004, outline=0.004, coll=coll, rot=(0, 0, 0.06))
    # right side: low white shelf packed with books, daybeds, tall felt cone lamps, cardboard star relief
    _many(coll, "bsh", [((0.32, 4.6, 0.03), (X - 0.18, 1.6, z), 0) for z in (0.06, 0.4, 0.74)] + [((0.32, 0.03, 0.72), (X - 0.18, -0.7 + q * 0.92, 0.4), 0) for q in range(6)], fr)
    BC = ["#2A2A2E", "#E9E4D8", "#8E1D22", "#5C6A72", "#C9B48E", "#3A4A3C", "#B9B4AA", "#D9A23E"]
    for c, col in enumerate(BC):
        it = []
        for z in (0.08, 0.42):
            for q in range(c, 96, len(BC)):
                bh = 0.2 + 0.1 * ((q * 7) % 10) / 10
                it.append(((0.2, 0.036, bh), (X - 0.2, -0.62 + q * 0.046, z + bh / 2), 0))
        for q in range(c, 60, len(BC)):
            it.append(((0.2 + 0.02 * (q % 3), 0.27, 0.035), (X - 0.19, -0.45 + (q // 5) * 0.37, 0.775 + (q % 5) * 0.036), 0.12 * math.sin(q * 3.1)))
        _many(coll, f"bk_{c}", it, _m("bk" + col, col, rough=0.7))
    for k, (x, y, yw) in enumerate(((1.95, 1.3, 0), (1.95, 3.5, 4))):
        r = _root(coll, f"db{k}", (x, y, 0), yw)
        _kit(coll, r, f"db{k}", [box(f"db{k}a", (1.25, 1.85, 0.26), (0, 0, 0.13), None, mat=felt, bevel=0.03, outline=0.006, coll=coll), box(f"db{k}b", (1.2, 1.8, 0.13), (0, 0, 0.32), None, mat=feltd, bevel=0.06, outline=0.005, coll=coll), box(f"db{k}c", (0.7, 0.42, 0.15), (0.1, 0.62, 0.44), None, mat=_m("pil", "#C9C6C2", pattern="canvas", rough=1.0), bevel=0.07, outline=0.004, coll=coll, rot=(0.15, 0, 0.2)), box(f"db{k}d", (0.75, 0.5, 0.05), (-0.15, -0.45, 0.41), None, mat=felt, bevel=0.025, outline=0.003, coll=coll, rot=(0, 0, 0.4))])
    for k, (x, y, hh) in enumerate(((1.2, 4.7, 2.1), (2.6, -0.75, 1.95))):
        cone(f"fc{k}", 0.34, hh, (x, y, hh / 2), None, mat=felt, outline=0.006, coll=coll, r2=0.16)
        _seg(coll, f"fs{k}", (x - 0.24, y - 0.24, 0.02), (x - 0.11, y - 0.11, hh), 0.01, feltd)
        _point(coll, f"fl{k}", (x - 0.45, y - 0.3, 0.12), 10, (1, 0.8, 0.5), r=0.1)
    cb = [_m(f"cbs{q}", c, rough=0.95) for q, c in enumerate(("#C49A6A", "#B0875A", "#D3AE80", "#A67C50"))]
    for i in range(4):
        for j in range(2):
            cy, cz = 0.35 + i * 0.72, 1.35 + j * 0.72
            for q in range(8):
                a0, a1 = q * math.pi / 4, (q + 1) * math.pi / 4
                e = lambda a: (0.35 / max(abs(math.cos(a)), abs(math.sin(a))))
                am = (a0 + a1) / 2
                vs = [(X - 0.03, cy, cz), (X - 0.03, cy + e(a0) * math.cos(a0), cz + e(a0) * math.sin(a0)), (X - 0.03, cy + e(a1) * math.cos(a1), cz + e(a1) * math.sin(a1)), (X - 0.15 - 0.05 * (q % 2), cy + 0.2 * math.cos(am), cz + 0.2 * math.sin(am))]
                me = bpy.data.meshes.new(f"sr{i}{j}{q}")
                me.from_pydata(vs, [], [(0, 1, 3), (1, 2, 3), (2, 0, 3)])
                me.materials.append(cb[(i + j + q) % 4])
                coll.objects.link(bpy.data.objects.new(f"sr{i}{j}{q}", me))
                _seg(coll, f"tp{i}{j}{q}", vs[0], vs[3], 0.008, _m("tape", "#E9E2D2", rough=0.5))
    # the black half-round stool, and the magazine shoot set up round it
    sx, sy = -1.35, 1.35
    r = _root(coll, "stool", (sx, sy, 0), -14)
    seat = [[(0.42 * math.sin(a) * 1.05, -0.24 + 0.48 * t, 0.62 - 0.17 * math.cos(a)) for a in [(-1.25 + 2.5 * i / 14) for i in range(15)]] for t in (0, 1)]
    _kit(coll, r, "stool", [_sheet("stls", coll, seat, ply, thick=0.06), _many(coll, "stll", [((0.09, 0.42, 0.46), (s * 0.25, 0, 0.23), 0) for s in (-1, 1)] + [((0.45, 0.07, 0.3), (0, 0.1, 0.32), 0)], ply)])
    G.pair(coll, "std", "black", (sx + 0.03, sy - 0.5, 0), yaw=-10, k=0.95, gap=0.09, splay=9)
    _softbox(coll, "sbx", -2.4, 0.75, 52)
    _softbox(coll, "sby", 0.75, 2.9, 40, z=2.0)
    _tripod(coll, "tri", -1.05, -0.85, 188)
    _sway(_guy(coll, "ph", -1.12, -1.32, 186, 311, "#1C1C20", prop="busy"), 0.3, 0.03, 70)
    _sway(_guy(coll, "as1", 1.15, 3.35, 20, 322, "#8E8A84", prop="busy"), 1.7, 0.035, 54)
    _sway(_guy(coll, "as2", 0.62, 7.6, -20, 333, "#E9E2CE"), 0.9, 0.03, 60)
    for k in range(3):  # equipment cases, cables, a tray of paint and filler left by the builders
        box(f"cs{k}", (0.6 - 0.06 * k, 0.4, 0.2), (2.65, -2.4 + 0.03 * k, 0.1 + 0.2 * k), None, mat=blk, bevel=0.02, outline=0.004, coll=coll, rot=(0, 0, 0.1 * k))
    for k, (x, y, c) in enumerate(((2.75, -1.75, "#EDEAE2"), (2.5, -1.95, "#8E1D22"), (2.9, -2.0, "#B9B4AA"))):
        cylinder(f"pt{k}", 0.13, 0.26, (x, y, 0.13), c, outline=0.004, coll=coll)
    _many(coll, "lad", [((0.05, 0.05, 2.3), (X - 0.35, -3.6 + s * 0.22, 1.15), 0) for s in (-1, 1)] + [((0.04, 0.44, 0.03), (X - 0.35, -3.6, 0.3 + q * 0.3), 0) for q in range(7)], _m("aly", "#C9CDD0", metallic=0.6, rough=0.4))
    pts = [(-2.6, 0.3), (-1.9, -0.2), (-1.5, 0.35), (-0.9, 0.1), (-0.75, -0.6)]
    for a, b in zip(pts, pts[1:]):
        _seg(coll, f"cb{a[0]}", (*a, 0.01), (*b, 0.01), 0.011, blk)
    lights(sky="#E8EEF2", ambient=0.5, sun_color="#FFF1D8", sun_energy=1.6, sun_angle=(56, 0, -76), fill=False)
    area_light("win", (-X + 0.4, -0.6, 2.0), energy=260, size=4.2, color="#F1F7FF", rot=(0, R(-82), 0))
    area_light("salon", (0, sy0 + 2.0, sh - 0.3), energy=95, size=3.2, color="#FFF6E4", rot=(0, 0, 0))
    area_light("top", (0, -0.5, h - 0.6), energy=170, size=3.5, color="#F4F8FF", rot=(0, 0, 0))
    area_light("front_soft", (0.4, -5.5, 2.7), energy=200, size=3.4, color="#FFF6EA", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.15, 2.6, 0), "salon": (0.3, 6.4, 0), "stool": (-0.45, 0.55, -10), "shelf": (1.35, -0.2, -20), "easel": (-0.42, -0.3, 10), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"easel": (0, -0.2, 0.98), "stool": (sx, sy - 0.3, 0.35), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.25, -5.5, 1.75), "target": (0, 2.0, 1.55)}}


# ================================================================ 2. the sole workshop
def _sole(coll, n, loc, rot, m, k=1.0):
    """A loose two-step rubber sole."""
    r = _root(coll, n, loc)
    r.rotation_euler = rot
    ps = []
    for q, (g, z, t) in enumerate(((1.0, 0.012, 0.024), (1.06, 0.035, 0.022))):
        pts = []
        for a in range(28):
            u = a * 2 * math.pi / 28
            y = 0.15 * math.cos(u)
            pts.append((0.052 * g * k * math.sin(u) * (1 + 0.18 * (y < 0)) * (1 - 0.12 * math.exp(-((y - 0.02) / 0.05) ** 2)), y * g * k, z * k))
        me = bpy.data.meshes.new(f"{n}{q}")
        N = len(pts)
        me.from_pydata([(x, y, z - t * k / 2) for x, y, z in pts] + [(x, y, z + t * k / 2) for x, y, z in pts], [], [tuple(range(N))[::-1], tuple(range(N, 2 * N))] + [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)])
        me.materials.append(m)
        o = bpy.data.objects.new(f"{n}{q}", me)
        coll.objects.link(o)
        ps.append(o)
    return _kit(coll, r, n, ps)


def _press(coll, n, x, y, yaw, open_=0.0):
    """A hand screw press closing a two-part steel mould."""
    r = _root(coll, n, (x, y, 0), yaw)
    blk, st = _std()
    g = _m("prs", "#3E5E58", rough=0.35)
    al = _m("mold", "#AEB3B6", metallic=0.8, rough=0.35)
    ps = [_many(coll, n + "a", [((0.75, 0.6, 0.72), (0, 0, 0.36), 0), ((0.12, 0.2, 1.05), (-0.31, 0.1, 1.24), 0), ((0.12, 0.2, 1.05), (0.31, 0.1, 1.24), 0), ((0.8, 0.26, 0.2), (0, 0.1, 1.82), 0)], g), box(n + "b", (0.52, 0.5, 0.05), (0, 0, 0.75), None, mat=st, bevel=0.005, outline=0.003, coll=coll),
          box(n + "m1", (0.4, 0.42, 0.08), (0, 0, 0.815), None, mat=al, bevel=0.008, outline=0.003, coll=coll), cylinder(n + "s", 0.035, 0.75, (0, 0.05, 1.72 + open_), None, mat=st, outline=0.002, coll=coll)]
    top = [box(n + "m2", (0.4, 0.42, 0.08), (0, 0, 0.905 + open_), None, mat=al, bevel=0.008, outline=0.003, coll=coll), box(n + "p", (0.46, 0.42, 0.05), (0, 0, 0.97 + open_), None, mat=st, bevel=0.005, outline=0.003, coll=coll)]
    wh = _root(coll, n + "w", (0, 0.05, 2.12 + open_ * 0.6))
    _kit(coll, wh, n + "w", [torus(n + "wr", 0.26, 0.018, (0, 0, 0), None, mat=_m("red", "#B5382C", rough=0.35), outline=0.002, coll=coll)] + [_seg(coll, f"{n}ws{q}", (-0.26 * math.cos(q * 1.047), -0.26 * math.sin(q * 1.047), 0), (0.26 * math.cos(q * 1.047), 0.26 * math.sin(q * 1.047), 0), 0.012, st) for q in range(3)])
    for f in range(0, 301, 10):
        wh.rotation_euler.z = 1.2 * math.sin(f / 45)
        wh.keyframe_insert("rotation_euler", index=2, frame=f)
    return _kit(coll, r, n, ps + top + [wh])


def dk_soles(coll, opts):
    rnd = random.Random(1994)
    blk, st = _std()
    w, y0, y1, h = 5.9, -5.8, 6.4, 3.9
    X = w / 2
    wd = _m("wd", "#B98A58", pattern="wood", rough=0.6)
    gum, crm, blkr = _m("gum", "#D9A65A", rough=0.45), _m("rubc", "#F0E6CC", rough=0.45), _m("rubb", "#26262A", rough=0.5)
    # painted block walls with a green band, stained floor, timber roof with skylights
    cb, gr = _m("cbw", "#E9E3D3", pattern="bricks", rough=0.95, contrast=0.12, scale=0.6), _m("cbg", "#5E8478", pattern="bricks", rough=0.8, contrast=0.15, scale=0.6)
    _tiles(coll, "fl", "dkconc", -4, 4, -6, 8, 4)
    for n, m, z0, z1 in (("lo", gr, 0, 1.15), ("hi", cb, 1.15, h)):
        for s in (-1, 1):
            plane(f"w{n}{s}", y1 - y0, z1 - z0, (s * X, (y0 + y1) / 2, (z0 + z1) / 2), (HP, 0, -s * HP), mat=m, coll=coll)
        for a, b in ((-X, 0.25), (2.75, X)):
            plane(f"wb{n}{a}", b - a, z1 - z0, ((a + b) / 2, y1, (z0 + z1) / 2), (HP, 0, 0), mat=m, coll=coll)
    plane("wbt", 2.5, h - 2.85, (1.5, y1, (h + 2.85) / 2), (HP, 0, 0), mat=cb, coll=coll)
    plane("roof", w, y1 - y0, (0, (y0 + y1) / 2, h), (math.pi, 0, 0), mat=_m("rf", "#C9A878", pattern="planks", rough=0.9), coll=coll)
    _many(coll, "jst", [((w, 0.1, 0.26), (0, -4.8 + k * 1.15, h - 0.13), 0) for k in range(10)], wd)
    for k, y in enumerate((-1.9, 1.6, 4.0)):
        box(f"sk{k}", (1.7, 0.95, 0.02), (0.1, y, h - 0.02), None, mat=_m("skl", "#E4F0F6", emission=2.4), bevel=0, outline=0, coll=coll).visible_shadow = False
    # rolled-up door onto a sunny Los Angeles alley
    _pic(coll, "al", "dkalley", 5.6, 4.0, (1.7, y1 + 2.2, 1.75), emission=1.25)
    _tiles(coll, "ap", "dkconc", -0.5, 3.5, y1, y1 + 2, 2)
    _many(coll, "drf", [((0.1, 0.16, 2.85), (x, y1 - 0.02, 1.42), 0) for x in (0.27, 2.73)], st)
    cylinder("drr", 0.24, 2.5, (1.5, y1 - 0.2, 2.95), None, mat=_m("roll", "#9AA6A8", metallic=0.5, rough=0.4), rot=(0, HP, 0), outline=0.004, coll=coll)
    _many(coll, "drs", [((2.4, 0.03, 0.065), (1.5, y1 - 0.02, 2.68 - q * 0.075), 0) for q in range(4)], _m("roll", "#9AA6A8", metallic=0.5, rough=0.4))
    # presses with workers
    _press(coll, "p0", -2.1, 1.1, 78, 0.12)
    _press(coll, "p1", -2.15, 3.0, 84, 0.0)
    _sole(coll, "ps0", (-2.03, 1.1, 0.9), (0, 0, R(78)), crm, 1.1)
    _sway(_guy(coll, "w0", -1.36, 1.15, -96, 411, "#3E5E78", prop="busy"), 0.2, 0.03, 40)
    # curing oven with glowing windows and a tray of soles
    ox, oy = 2.35, 3.6
    box("ov", (1.15, 1.5, 2.0), (ox, oy, 1.05), None, mat=_m("ovn", "#A9B0AE", metallic=0.4, rough=0.4), bevel=0.02, outline=0.006, coll=coll)
    for k in range(2):
        z = 0.72 + k * 0.82
        box(f"od{k}", (0.03, 1.2, 0.66), (ox - 0.585, oy, z), None, mat=_m("ovd", "#8A9290", metallic=0.5, rough=0.35), bevel=0.01, outline=0.004, coll=coll)
        box(f"og{k}", (0.01, 0.85, 0.32), (ox - 0.605, oy, z + 0.03), None, mat=_m("glow", "#FF9A3C", emission=3.2), bevel=0, outline=0, coll=coll)
        _seg(coll, f"oh{k}", (ox - 0.65, oy - 0.45, z + 0.27), (ox - 0.65, oy + 0.45, z + 0.27), 0.016, st)
    cylinder("och", 0.13, 1.9, (ox, oy, 3.0), None, mat=st, outline=0.003, coll=coll)
    for k in range(3):
        cylinder(f"odl{k}", 0.05, 0.03, (ox - 0.59, oy - 0.4 + k * 0.28, 1.97), None, mat=blk, rot=(0, HP, 0), outline=0.001, coll=coll)
    _point(coll, "ogl", (ox - 1.0, oy, 1.2), 22, (1, 0.55, 0.22), r=0.2)
    # rubber: two-roll mill, sheets, buckets, a pour
    r = _root(coll, "mill", (2.3, 1.35, 0), 90)
    ps = [_many(coll, "mla", [((0.16, 0.6, 1.05), (s * 0.55, 0, 0.52), 0) for s in (-1, 1)] + [((1.2, 0.5, 0.1), (0, 0, 0.12), 0)], _m("prs", "#3E5E58", rough=0.35))]
    for k, yy in enumerate((-0.13, 0.13)):
        c = cylinder(f"mlr{k}", 0.12, 0.95, (0, yy, 0.92), None, mat=st, rot=(0, HP, 0), outline=0.003, coll=coll)
        ps.append(c)
    _sheet("mls", coll, [[(-0.35 + 0.7 * i / 8, -0.26 - 0.1 * math.sin(t * 1.5), 0.95 - t * 0.6) for i in range(9)] for t in [j / 8 for j in range(9)]], crm, thick=0.012, smooth=True).parent = r
    ps.append(sphere("mlb", 0.1, (0, 0, 1.08), (3.2, 0.9, 0.7), None, mat=crm, outline=0.002, coll=coll, segs=18))
    _kit(coll, r, "mill", ps)
    for k, (x, y, c) in enumerate(((1.45, 0.5, crm), (1.85, 0.3, gum), (-1.5, 0.3, crm), (-1.95, 0.15, blkr), (2.5, 0.35, crm))):
        cylinder(f"bu{k}", 0.17, 0.32, (x, y, 0.16), None, mat=_m("bkt", "#D9DDDC", rough=0.4), outline=0.004, coll=coll, r2=0.19)
        cylinder(f"bv{k}", 0.178, 0.01, (x, y, 0.312), None, mat=c, outline=0, coll=coll)
        torus(f"bh{k}", 0.185, 0.006, (x, y, 0.36), None, mat=st, rot=(1.25, 0, 0.6 * k), outline=0, coll=coll, major_seg=20, minor_seg=5)
    _sway(_guy(coll, "w1", 1.55, 1.4, -90, 422, "#B5742C", prop="busy", hat="#2B3A67"), 1.1, 0.03, 44)
    # bench: soles being stapled, staple gun, staples, a worn test pair, knives, glue
    bx, by = -2.15, -1.35
    r = _root(coll, "bn", (bx, by, 0), 90)
    ps = [box("bnt", (2.2, 0.85, 0.08), (0, 0, 0.88), None, mat=wd, bevel=0.01, outline=0.005, coll=coll), _many(coll, "bnl", [((0.1, 0.1, 0.84), (sx * 1.0, sy * 0.33, 0.42), 0) for sx in (-1, 1) for sy in (-1, 1)] + [((2.0, 0.7, 0.04), (0, 0, 0.25), 0)], wd)]
    for k in range(6):
        ps.append(_sole(coll, f"bs{k}", (-0.85 + (k % 3) * 0.17, -0.15 + (k // 3) * 0.05, 0.925 + (k // 3) * 0.055), (0, 0, 0.1 * k), (crm, gum)[k // 3], 1.0))
    ps += [box("sg", (0.05, 0.2, 0.045), (0.1, -0.2, 1.03), None, mat=_m("red", "#B5382C", rough=0.35), bevel=0.012, outline=0.002, coll=coll), box("sg2", (0.045, 0.06, 0.12), (0.1, -0.12, 0.97), None, mat=blk, bevel=0.01, outline=0.002, coll=coll)]
    ps.append(_many(coll, "stp", [((0.012, 0.003, 0.003), (0.25 + rnd.uniform(-0.12, 0.12), -0.2 + rnd.uniform(-0.12, 0.12), 0.923), rnd.uniform(0, 3)) for _ in range(46)], st))
    ps += [cylinder("glu", 0.07, 0.13, (0.55, 0.15, 0.985), None, mat=_m("glu", "#D9A23E", rough=0.4), outline=0.003, coll=coll), cylinder("glb", 0.012, 0.18, (0.56, 0.15, 1.1), "#7A5A3C", rot=(0.3, 0, 0), outline=0, coll=coll)]
    _kit(coll, r, "bn", ps)
    p = G.pair(coll, "tst", "worn", (bx + 0.1, by + 0.75, 0.92), yaw=60, k=0.9, gap=0.08, splay=6)
    # shelves of lasts and finished soles, hanging soles, drawings, tools
    for q in range(4):
        z = 1.55 + q * 0.42
        box(f"sh{q}", (0.32, 3.4, 0.035), (X - 0.17, -1.4, z), None, mat=wd, bevel=0.005, outline=0.003, coll=coll)
        for k in range(10):
            if q % 2:
                _last(coll, f"la{q}{k}", (X - 0.18, -2.95 + k * 0.34, z + 0.02), yaw=-90, col=("#D9A95E", "#C48E48", "#E2BC7C")[k % 3])
            else:
                for t in range(3):
                    _sole(coll, f"ss{q}{k}{t}", (X - 0.18, -2.95 + k * 0.34, z + 0.02 + t * 0.055), (0, 0, HP), (crm, gum, blkr)[(k + q) % 3], 0.95)
    cylinder("hr", 0.015, 3.4, (-X + 0.18, 4.6, 2.55), None, mat=st, rot=(HP, 0, 0), outline=0.001, coll=coll, verts=10)
    for k in range(15):
        y = 3.05 + k * 0.215
        _seg(coll, f"hw{k}", (-X + 0.18, y, 2.55), (-X + 0.18, y, 2.36), 0.004, st)
        _sway(_sole(coll, f"hs{k}", (-X + 0.18, y, 2.2), (HP, 0.05, HP), (crm, gum, blkr)[k % 3], 1.05), k * 0.8, 0.02, 60)
    _pic(coll, "dr0", "dksole", 1.2, 0.85, (-X + 0.02, -1.4, 2.0), rot=(HP, 0, HP))
    _pic(coll, "dr1", "dksole", 0.8, 0.57, (-X + 0.02, -2.6, 2.15), rot=(HP, 0.05, HP))
    _pic(coll, "dr2", "dkmash", 0.55, 0.71, (-X + 0.02, -0.3, 2.1), rot=(HP, -0.04, HP))
    for k in range(9):
        y = 0.4 + k * 0.15
        _seg(coll, f"tl{k}", (-X + 0.05, y, 2.45), (-X + 0.05, y, 2.05 + 0.08 * (k % 3)), 0.014, st if k % 2 else wd)
        box(f"th{k}", (0.03, 0.1 if k % 2 else 0.05, 0.05), (-X + 0.05, y, 2.47), None, mat=blk if k % 2 else st, bevel=0.006, outline=0.001, coll=coll)
    # drying rack on wheels in the middle distance, sacks, broom, bulbs, scraps
    r = _root(coll, "rack", (-0.55, 5.35, 0), 0)
    ps = [_many(coll, "rka", [((0.04, 0.04, 1.9), (sx * 0.62, sy * 0.25, 1.0), 0) for sx in (-1, 1) for sy in (-1, 1)] + [((1.26, 0.55, 0.02), (0, 0, 0.35 + q * 0.34), 0) for q in range(5)], st)]
    for q in range(5):
        for k in range(8):
            ps.append(_sole(coll, f"rs{q}{k}", (-0.52 + k * 0.148, 0, 0.365 + q * 0.34), (0, 0, 0), (crm, crm, gum)[(q + k) % 3], 0.95))
    _kit(coll, r, "rack", ps)
    _sway(_guy(coll, "w2", 0.75, 4.85, 100, 433, "#7A8A5A", prop="busy"), 2.2, 0.03, 50)
    for k, (x, y, z) in enumerate(((1.4, -0.75, 0), (1.95, -0.9, 0), (1.7, -0.8, 0.26))):
        box(f"sk_{k}", (0.6, 0.38, 0.26), (x + 0.45, y, z + 0.13), None, mat=_m("sack", "#CDB68E", pattern="canvas", rough=1.0, contrast=0.2), bevel=0.09, outline=0.005, coll=coll, rot=(0, 0, 0.15 * k))
    for k, (x, y) in enumerate(((-1.6, -0.6), (1.4, 1.2), (-1.5, 2.4))):
        _seg(coll, f"cbk{k}", (x, y, h), (x, y, 2.85), 0.008, blk)
        cone(f"shd{k}", 0.24, 0.2, (x, y, 2.8), None, mat=_m("shade", "#D9A23E", rough=0.3), outline=0.004, coll=coll, r2=0.06)
        sphere(f"blb{k}", 0.05, (x, y, 2.7), (1, 1, 1), None, mat=_m("bulb", "#FFE7B8", emission=7), outline=0, coll=coll, segs=14).visible_shadow = False
        _point(coll, f"bl{k}", (x, y, 2.55), 26, (1, 0.86, 0.62), r=0.12)
    _many(coll, "scr", [((rnd.uniform(0.03, 0.12), rnd.uniform(0.02, 0.05), 0.006), (x, y, 0.005), rnd.uniform(0, 6)) for x, y in [(rnd.uniform(-1.6, 1.6), rnd.uniform(-1.5, 5)) for _ in range(90)] if abs(x) > 0.5 or y > 0.6], crm)
    if opts.get("rack") == "board":
        _easel(coll, "esb", 0.42, 0.1, -8, "dkmash", 0.76, 0.985, 1.22)
    lights(sky="#EDEFEA", ambient=0.5, sun_color="#FFEFD0", sun_energy=0.1, sun_angle=(40, 0, 20), fill=False)
    area_light("sky", (0.1, 0.6, h - 0.5), energy=210, size=3.2, color="#EEF6FF", rot=(0, 0, 0))
    area_light("door", (1.5, y1 - 0.3, 1.7), energy=130, size=2.4, color="#FFE8BE", rot=(R(-78), 0, 0))
    area_light("front_soft", (0.3, -5.2, 2.7), energy=210, size=3.4, color="#FFF4E4", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.1, 2.4, 0), "bench": (-1.55, -1.25, 40), "press": (-1.05, 0.2, 25), "oven": (1.3, 2.3, -20), "easel": (-0.42, -0.3, 10), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"easel": (0, -0.2, 0.98), "bench": (bx, by, 0.95), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.15, -5.3, 1.75), "target": (0, 2.0, 1.65)}}


# ================================================================ 3. the old station, Florence, January 2006
def dk_station(coll, opts):
    rnd = random.Random(111)
    blk, st = _std()
    X, y0, y1, hs = 4.6, -6.5, 27.0, 5.4
    pl = _m("plast", "#D9CBAE", pattern="plaster", rough=0.95, contrast=0.25)
    stn = _m("pietra", "#8E9088", pattern="concrete", rough=0.85, contrast=0.3)
    iron = _m("iron", "#4A5450", rough=0.5)
    for i in range(3):
        for j in range(9):
            _pic(coll, f"fl{i}{j}", "dkconc", 4, 4, (-4 + i * 4, -6 + j * 4, 0), rot=(0, 0, 0))
    # two old rails still set in the floor
    _many(coll, "rail", [((0.07, y1 - y0, 0.016), (x, (y0 + y1) / 2, 0.006), 0) for x in (1.9, 3.3)], _m("rl", "#7A6A58", metallic=0.7, rough=0.4))
    _many(coll, "tie", [((1.9, 0.2, 0.008), (2.6, y0 + 0.5 + k * 0.8, 0.003), 0) for k in range(42)], _m("slp", "#6E5F50", pattern="wood", rough=0.95))
    # right side: tall arched windows between stone piers; left side: plaster above the grey wall
    plane("wl", y1 - y0, hs, (-X, (y0 + y1) / 2, hs / 2), (HP, 0, HP), mat=pl, coll=coll)
    glow = _m("pane", "#EAF2F6", emission=1.7)
    for k in range(9):
        y = -4.6 + k * 3.6
        _many(coll, f"pr{k}", [((0.5, 1.25, hs), (X, y + 1.8, hs / 2), 0), ((0.62, 1.4, 0.22), (X - 0.03, y + 1.8, 3.15), 0), ((0.62, 1.4, 0.4), (X - 0.03, y + 1.8, 0.2), 0), ((0.4, 2.4, 0.9), (X, y, 0.45), 0)], stn)
        box(f"gl{k}", (0.02, 2.4, 3.7), (X + 0.12, y, 2.7), None, mat=glow, bevel=0, outline=0, coll=coll).visible_shadow = False
        rad = 1.2
        for s in (-1, 1):  # spandrels round the arch
            for q in range(8):
                a0 = q * HP / 8
                z = 3.25 + rad * math.sin(a0)
                hh = rad * (math.sin(a0 + HP / 8) - math.sin(a0)) + 0.01
                xx = rad * math.cos(a0 + HP / 16)
                box(f"sp{k}{s}{q}", (0.4, max(0.02, rad - xx + 0.02), hh), (X, y + s * (rad + xx) / 2, z + hh / 2), None, mat=pl, bevel=0, outline=0, coll=coll)
        box(f"sq{k}", (0.4, 2.45, hs - 4.45), (X, y, (hs + 4.45) / 2), None, mat=pl, bevel=0, outline=0, coll=coll)
        _many(coll, f"mu{k}", [((0.04, 0.04, 3.6), (X + 0.06, y + q * 0.48, 2.7), 0) for q in (-2, -1, 0, 1, 2)] + [((0.04, 2.4, 0.04), (X + 0.06, y, 1.2 + q * 0.52), 0) for q in range(7)], iron)
    # roof: solid side strips, middle of alternating clear and closed panels on iron lattice trusses
    for s in (-1, 1):
        plane(f"rs{s}", 2.4, y1 - y0, (s * (X - 1.1), (y0 + y1) / 2, hs + 0.25), (math.pi, s * 0.22, 0), mat=_m("rst", "#C7C2B4", pattern="concrete", rough=0.9), coll=coll)
    for k in range(17):
        y = y0 + 1 + k * 2.0
        for s in (-1, 1):
            o = plane(f"rp{k}{s}", 2.5, 1.98, (s * 1.2, y, 6.85), (math.pi, s * 0.36, 0), mat=_m("rgl", "#E6F0F5", emission=1.9) if k % 2 else _m("rcl", "#A89A84", pattern="planks", rough=0.9), coll=coll)
            o.visible_shadow = False
    for k in range(9):
        y = y0 + 2 + k * 3.6
        lo, hi = 5.35, lambda x: 7.25 - abs(x) * 0.4
        for a, b in (((-X, y, lo), (X, y, lo)), ((-X, y, hi(X)), (0, y, hi(0))), ((0, y, hi(0)), (X, y, hi(X)))):
            _seg(coll, f"tr{k}{a[0]}{a[2]:.1f}", a, b, 0.05, iron)
        for q in range(8):
            xa, xb = -X + q * 1.15, -X + (q + 1) * 1.15
            _seg(coll, f"tv{k}{q}", (xa, y, lo), (xa, y, hi(xa)), 0.024, iron)
            _seg(coll, f"td{k}{q}", (xa, y, lo) if q < 4 else (xa, y, hi(xa)), (xb, y, hi(xb)) if q < 4 else (xb, y, lo), 0.024, iron)
        cylinder(f"lc{k}", 0.012, 1.2, (0, y, 4.8), None, mat=blk, outline=0, coll=coll, verts=6)
        cone(f"ls{k}", 0.34, 0.26, (0, y, 4.15), None, mat=iron, outline=0.004, coll=coll, r2=0.08)
        sphere(f"lb{k}", 0.09, (0, y, 4.02), (1, 1, 1), None, mat=_m("bulb", "#FFE7B8", emission=7), outline=0, coll=coll, segs=14).visible_shadow = False
    # end wall: three glazed arches, station clock (no maker's name)
    plane("eb", 2 * X, 8, (0, y1, 4), (HP, 0, 0), mat=pl, coll=coll)
    for k, x in enumerate((-2.9, 0, 2.9)):
        box(f"ea{k}", (1.9, 0.04, 3.2), (x, y1 - 0.04, 1.6), None, mat=glow, bevel=0, outline=0, coll=coll)
        cylinder(f"ec{k}", 0.95, 0.04, (x, y1 - 0.04, 3.2), None, mat=glow, rot=(HP, 0, 0), outline=0, coll=coll, verts=40)
        torus(f"et{k}", 1.03, 0.09, (x, y1 - 0.06, 3.2), None, mat=stn, rot=(HP, 0, 0), outline=0, coll=coll)
        _many(coll, f"em{k}", [((0.06, 0.05, 4.1), (x + q * 0.475, y1 - 0.08, 2.05), 0) for q in (-1, 0, 1)] + [((1.9, 0.05, 0.06), (x, y1 - 0.08, z), 0) for z in (0.8, 1.6, 2.4, 3.2)], iron)
    r = _root(coll, "clk", (1.45, 6.1, 3.75), 0)
    ps = [_seg(coll, "clr", (0, 0, 0.42), (0, 0, 1.7), 0.02, iron)]
    for s in (-1, 1):
        ps += [cylinder(f"clf{s}", 0.4, 0.03, (0, s * 0.09, 0), "#F7F3E6", rot=(HP, 0, 0), outline=0, coll=coll, verts=40), torus(f"clo{s}", 0.42, 0.035, (0, s * 0.08, 0), None, mat=iron, rot=(HP, 0, 0), outline=0.003, coll=coll)]
    ps.append(_many(coll, "clt", [((0.022, 0.01, 0.022), (0.33 * math.sin(q * math.pi / 6), -0.11, 0.33 * math.cos(q * math.pi / 6)), 0) for q in range(12)], blk))
    ps += [_seg(coll, "clh", (0, -0.112, 0), (0.17, -0.112, 0.1), 0.012, blk), _seg(coll, "clm", (0, -0.115, 0), (-0.12, -0.115, 0.27), 0.009, blk)]
    _kit(coll, r, "clk", ps)
    # the long grey wooden wall, thirty niches, thirty dusty looks
    wx, T, N, pit = -2.3, 0.46, 30, 1.0
    gw, gin = _m("gwd", "#8C8A85", pattern="planks", rough=0.85, contrast=0.22), _m("gin", "#6E6C69", pattern="planks", rough=0.9, contrast=0.2)
    L0 = -4.6
    box("gwb", (0.06, N * pit + 0.3, 3.1), (wx - T, L0 + N * pit / 2 - 0.5, 1.55), None, mat=gin, bevel=0, outline=0, coll=coll)
    _many(coll, "gwf", [((T, 0.2, 2.35), (wx - T / 2, L0 + k * pit - 0.5, 1.25), 0) for k in range(N + 1)] + [((T, N * pit + 0.2, 0.75), (wx - T / 2, L0 + N * pit / 2 - 0.5, 2.78), 0), ((T + 0.12, N * pit + 0.2, 0.16), (wx - T / 2 + 0.06, L0 + N * pit / 2 - 0.5, 0.08), 0)], gw)
    DUST = ["#5E5A58", "#8A8078", "#3E3C40", "#A39A8C", "#6E655E", "#2E2D31", "#B8AE9E", "#77706C"]
    for k in range(N):
        y, c, c2 = L0 + k * pit, DUST[(k * 3) % 8], DUST[(k * 5 + 2) % 8]
        far = k > 15
        L = (0.62, 0.95, 1.2, 0.75)[k % 4]
        _garment(coll, f"g{k}", wx - 0.13, y, 1.98, 78, c, L=L, w=0.56)
        if not far:
            m2 = _m("tr" + c2, c2, pattern="canvas", rough=0.9)
            for s in (-1, 1):
                capsule(f"gl{k}{s}", 0.075, 0.78 - (L - 0.62) * 0.8, (wx - 0.13, y + s * 0.09, 1.96 - L + 0.05), None, mat=m2, outline=0.003, coll=coll, r2=0.06)
            if k % 2 == 0:
                torus(f"gs{k}", 0.13, 0.05, (wx - 0.1, y, 1.86), None, mat=_m("tr" + c2, c2, pattern="canvas", rough=0.9), outline=0.003, coll=coll, rot=(0.2, 0.2, 0))
            G.pair(coll, f"gd{k}", ("black", "worn")[k % 2], (wx - 0.12, y, 0.16), yaw=82, k=0.84, gap=0.08, splay=5)
        box(f"gn{k}", (0.02, 0.62, 0.02), (wx - 0.05, y, 2.36), None, mat=_m("tube", "#F7FBFF", emission=4), bevel=0, outline=0, coll=coll).visible_shadow = False
    for k in range(6):
        _point(coll, f"gp{k}", (wx + 0.4, -3.6 + k * 3.0, 2.3), 24, (1, 0.94, 0.84), r=0.3)
    # the wax figure (plain, hooded, no likeness) on its rug of mirror pieces and sand, rope round it
    fx, fy = 1.35, 3.1
    cylinder("snd", 1.05, 0.03, (fx, fy, 0.015), None, mat=_m("sand", "#CDB48A", pattern="concrete", rough=1.0, contrast=0.3), outline=0.004, coll=coll, verts=44)
    mm = _m("mirp", "#DDE6EA", metallic=1.0, rough=0.05)
    for k in range(70):
        a, q = rnd.uniform(0, 6.28), 0.98 * math.sqrt(rnd.random())
        if q < 0.28:
            continue
        box(f"mp{k}", (rnd.uniform(0.07, 0.2), rnd.uniform(0.05, 0.14), 0.008), (fx + q * math.cos(a), fy + q * math.sin(a), 0.036), None, mat=mm, bevel=0, outline=0.001, coll=coll, rot=(rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), rnd.uniform(0, 3)))
    wax = _m("wax", "#CFC2AC", rough=0.3)
    g = _guy(coll, "wax", fx, fy, 12, 511, "#8A8078")
    for ch in g.children:
        if ch.type == "MESH":
            for q in range(len(ch.data.materials)):
                ch.data.materials[q] = wax
            if not ch.data.materials:
                ch.data.materials.append(wax)
    g.location.z = 0.04
    dr = _m("robe", "#8E867C", pattern="canvas", rough=0.95, contrast=0.2)
    _kit(coll, g, "wax", [cone("wrb", 0.3, 0.75, (0, 0, 0.62), None, mat=dr, outline=0.004, coll=coll, r2=0.17), sphere("whd", 0.165, (0, 0.03, 1.58), (1, 1, 1.12), None, mat=dr, outline=0.004, coll=coll, segs=22, cut_below=-0.6), torus("wsc", 0.16, 0.055, (0, 0, 1.4), None, mat=dr, outline=0.003, coll=coll)])
    for k in range(8):
        a = k * math.pi / 4 + 0.39
        px, py = fx + 1.35 * math.cos(a), fy + 1.35 * math.sin(a)
        cylinder(f"po{k}", 0.02, 0.9, (px, py, 0.45), None, mat=blk, outline=0.001, coll=coll, verts=10)
        cylinder(f"pb{k}", 0.13, 0.03, (px, py, 0.015), None, mat=blk, outline=0.002, coll=coll)
        b = a + math.pi / 4
        P = [(fx + 1.35 * (math.cos(a) * (1 - t) + math.cos(b) * t), fy + 1.35 * (math.sin(a) * (1 - t) + math.sin(b) * t), 0.86 - 0.5 * t * (1 - t)) for t in (0, 0.25, 0.5, 0.75, 1)]
        for u, v in zip(P, P[1:]):
            _seg(coll, f"rp{k}{u[0]:.2f}{u[1]:.2f}", u, v, 0.012, _m("rope", "#B9AE98", pattern="canvas", rough=1.0))
    # his heavy furniture down the hall, visitors, dust in the light
    ply = _m("ply", "#242225", pattern="wood", rough=0.45, contrast=0.3)
    for k, (x, y, yw) in enumerate(((3.55, 1.2, -80), (3.5, 6.9, -95), (0.2, 9.0, 5), (3.4, 12.0, -88))):
        r = _root(coll, f"fu{k}", (x, y, 0), yw)
        _kit(coll, r, f"fu{k}", [_many(coll, f"fu{k}a", [((1.5, 0.55, 0.12), (0, 0, 0.42), 0), ((0.14, 0.6, 0.66), (-0.72, 0, 0.33), 0), ((0.14, 0.6, 0.66), (0.72, 0, 0.33), 0), ((1.5, 0.1, 0.62), (0, 0.28, 0.72), 0)], ply if k % 2 else stn)])
    for k, (x, y, yw, c) in enumerate(((-1.55, 2.3, 95, "#1C1C20"), (-1.35, 5.2, 80, "#5E4A3C"), (2.6, 5.0, 40, "#2B2B33"), (-1.5, 9.6, 100, "#E9E2CE"), (-0.9, 12.5, 85, "#3A3A44"), (3.05, 3.4, 95, "#7B2C3A"))):
        _sway(_guy(coll, f"v{k}", x, y, yw + (180 if x < 0 else 0), 520 + k * 11, c, prop="busy" if k in (2,) else None), k * 1.1, 0.035, 58 + 5 * k)
    for k, (x, v, c) in enumerate(((0.4, -0.011, "#1C1C20"), (-0.5, 0.009, "#8A8078"))):
        g = _guy(coll, f"wk{k}", x, 14 + k, 0 if v < 0 else 180, 590 + k * 13, c)
        for f in range(0, 301, 6):
            g.location.y = (15 if v < 0 else 7.5) + v * f
            g.location.z = 0.012 * abs(math.sin(f * 0.21))
            g.keyframe_insert("location", frame=f)
    lights(sky="#E3E6E4", ambient=0.55, sun_color="#FFEBCB", sun_energy=1.0, sun_angle=(50, 0, 74), fill=False)
    area_light("roof", (0, 1.5, 5.0), energy=420, size=4.0, color="#F3F7FA", rot=(0, 0, 0))
    area_light("roof2", (0, 10, 5.0), energy=420, size=5.0, color="#F3F7FA", rot=(0, 0, 0))
    area_light("front_soft", (0.6, -6.0, 3.0), energy=230, size=3.6, color="#FFF4E4", rot=(R(72), 0, R(6)))
    return {"marks": {"center": (0, -0.7, 0), "far": (-0.2, 3.4, 0), "wall": (-1.25, 0.3, 40), "statue": (0.05, 1.15, -12), "easel": (-0.42, -0.3, 10), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"easel": (0, -0.2, 0.98), "statue": (fx, fy, 1.1), "niche": (wx, -0.6, 0.9), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.5, -5.6, 1.8), "target": (-0.35, 3.0, 1.85)}}


# ================================================================ 4. the silver workshop
def _cross(coll, n, loc, rot, s, m):
    """A flared cross, own drawing."""
    r = _root(coll, n, loc)
    r.rotation_euler = rot
    ps = []
    for q, L in enumerate((0.9, 0.9, 0.9, 1.5)):
        a = (HP, 0, math.pi, -HP)[q]
        pts = [(0, -0.12), (L * 0.6, -0.09), (L * 0.88, -0.36), (L * 0.93, -0.12), (L * 1.08, 0), (L * 0.93, 0.12), (L * 0.88, 0.36), (L * 0.6, 0.09), (0, 0.12)]
        ca, sa = math.cos(a), math.sin(a)
        me = bpy.data.meshes.new(f"{n}{q}")
        me.from_pydata([((u * ca - v * sa) * s, 0, (u * sa + v * ca) * s) for u, v in pts], [], [tuple(range(9))])
        me.materials.append(m)
        o = bpy.data.objects.new(f"{n}{q}", me)
        coll.objects.link(o)
        md = o.modifiers.new("t", "SOLIDIFY")
        md.thickness, md.offset = 0.16 * s, 0
        ps.append(o)
    ps.append(sphere(n + "c", 0.17 * s, (0, -0.06 * s, 0), (1, 1, 1), None, mat=m, outline=0, coll=coll, segs=12))
    return _kit(coll, r, n, ps)


def _dagger(coll, n, loc, rot, s, m):
    r = _root(coll, n, loc)
    r.rotation_euler = rot
    return _kit(coll, r, n, [cone(n + "b", 0.1 * s, 1.0 * s, (0, 0, -0.62 * s), None, mat=m, rot=(math.pi, 0, 0), outline=0, coll=coll, verts=4, r2=0.012 * s), box(n + "g", (0.52 * s, 0.1 * s, 0.09 * s), (0, 0, -0.08 * s), None, mat=m, bevel=0.02 * s, outline=0, coll=coll), cylinder(n + "h", 0.06 * s, 0.34 * s, (0, 0, 0.12 * s), None, mat=m, outline=0, coll=coll, verts=10), sphere(n + "p", 0.1 * s, (0, 0, 0.33 * s), (1, 1, 1), None, mat=m, outline=0, coll=coll, segs=12)])


def _jbench(coll, n, x, y, yaw, m, sil, seed):
    """A jeweller's bench: a deep half-round cut in the top, leather skin under it, tools, a lamp, a tray of silver."""
    rnd = random.Random(seed)
    r = _root(coll, n, (x, y, 0), yaw)
    blk, st = _std()
    out = [(-0.75, 0.32), (0.75, 0.32), (0.75, -0.32), (0.34, -0.32)] + [(0.34 * math.cos(a), -0.32 + 0.34 * math.sin(a)) for a in [q * math.pi / 14 for q in range(1, 14)]] + [(-0.34, -0.32), (-0.75, -0.32)]
    me = bpy.data.meshes.new(n + "t")
    me.from_pydata([(a, b, 0.92) for a, b in out], [], [tuple(range(len(out)))])
    me.materials.append(m)
    t = bpy.data.objects.new(n + "t", me)
    coll.objects.link(t)
    md = t.modifiers.new("t", "SOLIDIFY")
    md.thickness, md.offset = 0.07, 0
    lea = _m("skin", "#A8713E", pattern="leather", rough=0.6)
    ps = [t, _many(coll, n + "l", [((0.09, 0.09, 0.9), (sx * 0.68, sy * 0.26, 0.45), 0) for sx in (-1, 1) for sy in (-1, 1)] + [((0.36, 0.55, 0.62), (0.52, 0.02, 0.56), 0)], m)]
    ps += [box(f"{n}d{q}", (0.32, 0.02, 0.13), (0.52, -0.27, 0.34 + q * 0.17), None, mat=_m("dwr", "#7E5A38", pattern="wood", rough=0.5), bevel=0.006, outline=0.002, coll=coll) for q in range(4)]
    ps.append(_sheet(n + "s", coll, [[(-0.33 + 0.66 * i / 10, -0.3 + 0.3 * j / 6, 0.88 - 0.26 * math.sin(math.pi * i / 10) * math.sin(math.pi * (j + 1) / 8)) for i in range(11)] for j in range(7)], lea, smooth=True))
    ps += [box(n + "pin", (0.09, 0.16, 0.03), (0, -0.05, 0.93), None, mat=_m("dwr", "#7E5A38", pattern="wood", rough=0.5), bevel=0.004, outline=0.002, coll=coll), box(n + "tr", (0.34, 0.24, 0.02), (-0.5, 0.05, 0.965), None, mat=blk, bevel=0.004, outline=0.002, coll=coll)]
    for q in range(6):
        ps.append(_cross(coll, f"{n}x{q}", (-0.6 + (q % 3) * 0.1, 0.0 + (q // 3) * 0.11, 0.985), (-HP, 0, rnd.uniform(-0.3, 0.3)), 0.034, sil))
    for q in range(4):
        ps.append(_dagger(coll, f"{n}g{q}", (0.42 + q * 0.07, 0.12, 0.97), (HP, 0, rnd.uniform(-0.2, 0.2)), 0.11, sil))
    for q in range(7):  # files and pliers standing in a block
        ps.append(cylinder(f"{n}f{q}", 0.009, 0.18, (-0.1 + q * 0.045, 0.24, 1.06), None, mat=st, outline=0, coll=coll, verts=8))
        ps.append(cylinder(f"{n}h{q}", 0.016, 0.08, (-0.1 + q * 0.045, 0.24, 1.18), ("#B5382C", "#D9A23E", "#3E5E78")[q % 3], outline=0.001, coll=coll, verts=10))
    ps.append(box(n + "fb", (0.38, 0.08, 0.07), (0.035, 0.24, 0.985), None, mat=m, bevel=0.005, outline=0.002, coll=coll))
    a, b, c = (0.62, 0.26, 0.96), (0.55, 0.2, 1.42), (0.12, 0.02, 1.5)
    ps += [_seg(coll, n + "a1", a, b, 0.012, st), _seg(coll, n + "a2", b, c, 0.012, st), cone(n + "a3", 0.12, 0.13, (0.1, 0, 1.46), None, mat=_m("jlamp", "#2E5A4A", rough=0.3), outline=0.003, coll=coll, r2=0.05), sphere(n + "a4", 0.045, (0.1, 0, 1.41), (1, 1, 1), None, mat=_m("bulb", "#FFE7B8", emission=7), outline=0, coll=coll, segs=12)]
    ps[-1].visible_shadow = False
    lt = _point(coll, n + "lt", (0.1, -0.05, 1.32), 9, (1, 0.86, 0.6), r=0.06)
    return _kit(coll, r, n, ps + [lt])


def dk_silver(coll, opts):
    rnd = random.Random(925)
    blk, st = _std()
    w, y0, y1, h = 5.7, -5.8, 6.2, 3.8
    X = w / 2
    sil = _m("silver", "#E3E6EA", metallic=1.0, rough=0.16)
    osil = _m("osil", "#A9ADB2", metallic=1.0, rough=0.3)
    eb = _m("ebony", "#4E3626", pattern="wood", rough=0.35, contrast=0.3)
    ebl = _m("ebl", "#6E4C32", pattern="wood", rough=0.4, contrast=0.3)
    grn = _m("grnw", "#7C8A78", pattern="plaster", rough=0.9, contrast=0.12)
    plane("fl", w, y1 - y0, (0, (y0 + y1) / 2, 0), mat=_m("flr", "#7E5C3E", pattern="planks", rough=0.45, contrast=0.35, scale=1.3), coll=coll)
    plane("cl", w, y1 - y0, (0, (y0 + y1) / 2, h), (math.pi, 0, 0), mat=_m("ceil", "#CFC6B2", pattern="plaster", rough=0.9), coll=coll)
    plane("bk", w, h, (0, y1, h / 2), (HP, 0, 0), mat=grn, coll=coll)
    for s in (-1, 1):
        plane(f"sd{s}", y1 - y0, h, (s * X, (y0 + y1) / 2, h / 2), (HP, 0, -s * HP), mat=grn, coll=coll)
        _many(coll, f"dad{s}", [((0.06, 11.8, 0.1), (s * (X - 0.03), 0.2, z), 0) for z in (0.1, 1.2)] + [((0.05, 0.09, 1.1), (s * (X - 0.03), -5.4 + q * 0.75, 0.65), 0) for q in range(16)] + [((0.02, 11.8, 1.1), (s * (X - 0.01), 0.2, 0.65), 0)], eb)
    _many(coll, "clb", [((w, 0.2, 0.24), (0, -4 + k * 1.9, h - 0.12), 0) for k in range(6)], eb)
    # pointed arch windows with small leaded panes at the end, cabinet of finished silver between them
    for k, x in enumerate((-1.95, 1.95)):
        pts = [(-0.55, 1.35), (0.55, 1.35), (0.55, 2.5)] + [(-0.55 + 1.1 * math.cos(a), 2.5 + 1.1 * math.sin(a)) for a in [q * R(60) / 9 for q in range(1, 10)]] + [(0.55 - 1.1 * math.cos(a), 2.5 + 1.1 * math.sin(a)) for a in [R(60) - q * R(60) / 9 for q in range(1, 10)]]
        me = bpy.data.meshes.new(f"pw{k}")
        me.from_pydata([(x + a, y1 - 0.02, z) for a, z in pts], [], [tuple(range(len(pts)))])
        me.materials.append(_m("pwin", "#F6E9C8", emission=1.6))
        coll.objects.link(bpy.data.objects.new(f"pw{k}", me))
        cl = pts + [pts[0]]
        for q, (a, b) in enumerate(zip(cl, cl[1:])):
            _seg(coll, f"pf{k}{q}", (x + a[0], y1 - 0.05, a[1]), (x + b[0], y1 - 0.05, b[1]), 0.05, ebl)
        for q in range(-3, 9):
            for s in (-1, 1):
                x0_, z0_ = -0.55, 1.35 + q * 0.3
                P = [(t, z0_ + (t + 0.55) * 1.0 if s > 0 else z0_ + (0.55 - t) * 1.0) for t in [-0.55 + 1.1 * i / 11 for i in range(12)]]
                P = [p for p in P if 1.35 < p[1] < (2.5 + math.sqrt(max(0, 1.21 - (abs(p[0]) + 0.55) ** 2)))]
                if len(P) > 1:
                    _seg(coll, f"le{k}{q}{s}", (x + P[0][0], y1 - 0.04, P[0][1]), (x + P[-1][0], y1 - 0.04, P[-1][1]), 0.009, blk)
    _many(coll, "cab", [((2.3, 0.45, 0.85), (0, y1 - 0.24, 0.42), 0), ((2.3, 0.4, 0.08), (0, y1 - 0.22, 2.95), 0), ((0.08, 0.4, 2.1), (-1.11, y1 - 0.22, 1.9), 0), ((0.08, 0.4, 2.1), (1.11, y1 - 0.22, 1.9), 0)], ebl)
    box("cbb", (2.2, 0.02, 2.05), (0, y1 - 0.03, 1.9), None, mat=_m("velv", "#6E1D28", pattern="canvas", rough=1.0, contrast=0.2), bevel=0, outline=0, coll=coll)
    _many(coll, "cbs", [((2.15, 0.34, 0.025), (0, y1 - 0.2, 0.87 + q * 0.52), 0) for q in range(4)], ebl)
    for q in range(4):
        for k in range(9):
            x = -0.92 + k * 0.23
            z = 1.15 + q * 0.52
            if (q + k) % 3 == 0:
                _dagger(coll, f"cd{q}{k}", (x, y1 - 0.16, z + 0.12), (0, 0, 0), 0.26, sil)
            elif (q + k) % 3 == 1:
                _cross(coll, f"cx{q}{k}", (x, y1 - 0.16, z), (0, 0, 0), 0.1, sil)
            else:
                torus(f"ct{q}{k}", 0.075, 0.022, (x, y1 - 0.16, z - 0.12), None, mat=sil, rot=(HP, 0, 0), outline=0, coll=coll, major_seg=20, minor_seg=8)
    box("cbl", (2.1, 0.05, 0.03), (0, y1 - 0.35, 2.88), None, mat=_m("tube", "#FFF4DC", emission=5), bevel=0, outline=0, coll=coll).visible_shadow = False
    # benches down both sides, silversmiths at them
    for k, (x, y, yw, c, sd) in enumerate(((-2.3, -0.2, 90, "#1C1C20", 611), (-2.3, 1.9, 90, "#5E4A3C", 622), (2.3, 0.7, -90, "#3A3A44", 633), (2.3, 2.8, -90, "#7A8A5A", 644))):
        _jbench(coll, f"jb{k}", x, y, yw, ebl, sil, k)
        s = 1 if x < 0 else -1
        _sway(_guy(coll, f"jm{k}", x + s * 0.72, y, 90 if x > 0 else -90, sd, c, prop="busy", seated=True), k * 1.3, 0.03, 30 + 5 * k)
        cylinder(f"js{k}", 0.17, 0.43, (x + s * 0.76, y, 0.215), None, mat=eb, outline=0.003, coll=coll)
    # casting corner: crucible glowing, torch flame, flask, wax tree; buffing motor with two wheels
    cx, cy = -2.2, 4.3
    _many(coll, "cst", [((0.95, 1.2, 0.85), (cx, cy, 0.42), 0)], _m("fbrk", "#A56A4C", pattern="bricks", rough=0.95, contrast=0.3))
    box("cst2", (1.0, 1.25, 0.06), (cx, cy, 0.88), None, mat=_m("slate", "#5E6266", pattern="concrete", rough=0.8), bevel=0.01, outline=0.004, coll=coll)
    cylinder("cru", 0.11, 0.17, (cx + 0.1, cy - 0.15, 1.0), None, mat=_m("grph", "#3E3E42", rough=0.7), outline=0.003, coll=coll, r2=0.14)
    cylinder("crg", 0.12, 0.01, (cx + 0.1, cy - 0.15, 1.085), None, mat=_m("melt", "#FFB04A", emission=7), outline=0, coll=coll)
    fl = cone("flm", 0.035, 0.3, (cx + 0.26, cy - 0.15, 1.24), None, mat=_m("flame", "#8FC4FF", emission=6), rot=(0, 2.4, 0), outline=0, coll=coll, r2=0.004)
    fl.visible_shadow = False
    for f in range(0, 301, 3):
        fl.scale = (1, 1, 1 + 0.22 * math.sin(f * 1.7) * math.sin(f * 0.6))
        fl.keyframe_insert("scale", frame=f)
    _seg(coll, "trc", (cx + 0.38, cy - 0.15, 1.36), (cx + 0.62, cy - 0.15, 1.58), 0.016, osil)
    _point(coll, "crl", (cx + 0.35, cy - 0.3, 1.35), 26, (1, 0.6, 0.25), r=0.1)
    _sway(_guy(coll, "cas", cx + 0.98, cy - 0.12, -90, 655, "#8E1D22", prop="busy", hat="#1C1C20"), 0.5, 0.025, 48)
    for q in range(2):
        cylinder(f"gt{q}", 0.12, 1.2, (cx - 0.45 + 0.0 * q, cy + 0.85 + q * 0.28, 0.6), ("#3E6E8A", "#8A3A2E")[q], outline=0.004, coll=coll)
        cylinder(f"gu{q}", 0.03, 0.12, (cx - 0.45, cy + 0.85 + q * 0.28, 1.25), None, mat=osil, outline=0.001, coll=coll)
    mx, my = 2.35, 4.7
    box("bfb", (0.8, 1.0, 0.9), (mx, my, 0.45), None, mat=ebl, bevel=0.01, outline=0.005, coll=coll)
    box("bfm", (0.24, 0.36, 0.24), (mx, my, 1.05), None, mat=_m("mtr", "#3E5E58", rough=0.35), bevel=0.03, outline=0.004, coll=coll)
    for s in (-1, 1):
        o = cylinder(f"bfw{s}", 0.17, 0.05, (mx, my + s * 0.34, 1.05), None, mat=_m("mop", "#EFE3C4", pattern="canvas", rough=1.0, contrast=0.3), rot=(HP, 0, 0), outline=0.004, coll=coll, verts=28)
    _sway(_guy(coll, "buf", mx - 0.68, my, 90, 666, "#C9B48E", prop="busy"), 1.9, 0.03, 26)
    # walls: leather hides, drawings, hammer rack, coils of chain
    for k, c in enumerate(("#1E1C1E", "#2A2426", "#5A3A26")):
        _hide(coll, f"hd{k}", (0, 0, 0), c, k + 3, w=0.95, h=1.35)
        o = coll.objects.get(f"hd{k}")
        o.rotation_euler, o.location = (0, 0, HP), (-X + 0.12, -3.6 + k * 1.05, 3.0)
    for k, (y, z, s) in enumerate(((0.0, 2.2, 1.0), (1.25, 2.35, 0.7), (2.25, 2.15, 0.85))):
        _pic(coll, f"dw{k}", "dkcross", s, s * 0.8, (-X + 0.03, y, z), rot=(HP, 0.03 * (k - 1), HP))
    box("hmb", (0.04, 2.4, 0.12), (X - 0.03, 0.6, 2.5), None, mat=ebl, bevel=0.005, outline=0.003, coll=coll)
    for k in range(13):
        y = -0.5 + k * 0.185
        _seg(coll, f"hmh{k}", (X - 0.08, y, 2.6), (X - 0.08, y, 2.2), 0.014, _m("dwr", "#7E5A38", pattern="wood", rough=0.5))
        cylinder(f"hmt{k}", 0.028 + 0.01 * (k % 3), 0.13, (X - 0.08, y, 2.62), None, mat=osil, rot=(0, HP, 0) if k % 2 else (HP, 0, 0), outline=0.001, coll=coll, verts=12)
    for k in range(7):
        for q in range(9):
            torus(f"ch{k}{q}", 0.026, 0.007, (X - 0.07, 2.3 + k * 0.2, 2.6 - q * 0.043 + 0.0), None, mat=sil, rot=(HP if q % 2 else 0.2, HP if q % 2 else 0, HP), outline=0, coll=coll, major_seg=10, minor_seg=5)
    # shop lamps over the aisle
    for k, (x, y) in enumerate(((0, -1.4), (0, 1.6), (0, 4.4))):
        _seg(coll, f"cbk{k}", (x, y, h), (x, y, 3.05), 0.008, blk)
        cone(f"shd{k}", 0.3, 0.2, (x, y, 3.0), None, mat=_m("jlamp", "#2E5A4A", rough=0.3), outline=0.004, coll=coll, r2=0.06)
        sphere(f"blb{k}", 0.055, (x, y, 2.9), (1, 1, 1), None, mat=_m("bulb", "#FFE7B8", emission=7), outline=0, coll=coll, segs=14).visible_shadow = False
        if k:  # the first one hangs right over the talking spot
            _point(coll, f"bl{k}", (x, y, 2.75), 34, (1, 0.87, 0.64), r=0.14)
    # carved table with the pair on it; or the auction version: plinth, glass, paddles, packing crate
    if opts.get("rack") == "auction":
        ax, ay = 0.5, 0.0
        box("apl", (0.62, 0.62, 0.92), (ax, ay, 0.46), None, mat=_m("plin", "#F1EDE4", rough=0.4), bevel=0.01, outline=0.005, coll=coll)
        box("avl", (0.58, 0.58, 0.03), (ax, ay, 0.935), None, mat=_m("velv", "#6E1D28", pattern="canvas", rough=1.0, contrast=0.2), bevel=0.01, outline=0, coll=coll)
        G.pair(coll, "auc", "crosses", (ax, ay, 0.95), yaw=-14, k=1.15, gap=0.1, splay=10)
        box("agl", (0.6, 0.6, 0.62), (ax, ay, 1.265), None, mat=_glass_mat(), bevel=0, outline=0, coll=coll)
        _many(coll, "age", [((0.012, 0.012, 0.62), (ax + sx * 0.3, ay + sy * 0.3, 1.265), 0) for sx in (-1, 1) for sy in (-1, 1)] + [((0.612, 0.012, 0.012), (ax, ay + s * 0.3, 1.575), 0) for s in (-1, 1)] + [((0.012, 0.612, 0.012), (ax + s * 0.3, ay, 1.575), 0) for s in (-1, 1)], sil)
        _spot(coll, "asp", (ax - 0.3, ay - 1.6, 3.3), (ax, ay, 1.05), energy=160, color=(1, 0.95, 0.86), size_deg=26)
        for k, (x, y, yw, c) in enumerate(((1.3, 1.9, -20, "#1C1C20"), (0.1, 2.7, 5, "#8E1D22"), (0.75, 3.4, 0, "#3E5E78"))):
            g = _guy(coll, f"bd{k}", x, y, yw, 677 + k * 11, c)
            _sway(g, k * 2.0, 0.04, 44)
    else:
        tx, ty = 0.0, 3.35
        box("ctt", (1.2, 0.75, 0.08), (tx, ty, 0.86), None, mat=eb, bevel=0.02, outline=0.005, coll=coll)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for q in range(5):
                    sphere(f"ctl{sx}{sy}{q}", 0.07 - 0.012 * (q % 2), (tx + sx * 0.5, ty + sy * 0.28, 0.08 + q * 0.17), (1, 1, 1.3), None, mat=eb, outline=0.003, coll=coll, segs=14)
        box("ctc", (0.9, 0.5, 0.02), (tx, ty, 0.91), None, mat=_m("velv", "#6E1D28", pattern="canvas", rough=1.0, contrast=0.2), bevel=0.005, outline=0, coll=coll)
        G.pair(coll, "ctp", "crosses", (tx, ty, 0.92), yaw=-22, k=1.05, gap=0.09, splay=8)
    lights(sky="#EBE4D4", ambient=0.48, sun_color="#FFEBC8", sun_energy=0.05, sun_angle=(40, 0, 20), fill=False)
    area_light("top", (0, 0.8, h - 0.4), energy=170, size=3.4, color="#FFF2DC", rot=(0, 0, 0))
    area_light("win", (0, y1 - 0.7, 2.3), energy=70, size=3.0, color="#FFE4B4", rot=(R(-72), 0, 0))
    area_light("front_soft", (0.3, -5.2, 2.7), energy=220, size=3.4, color="#FFF2E0", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.0, 2.2, 0), "bench": (-1.35, -0.5, 35), "easel": (-0.42, -0.3, 10), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"easel": (0, -0.2, 0.98), "table": (0, 3.2, 0.95), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.3, 1.75), "target": (0, 2.0, 1.7)}}


# ================================================================ 5. the terrace of the house
def _prong(coll, n, x, y, yaw, m, w=1.1, d=0.75, h=0.62):
    """A concrete block like a fallen tooth: chamfered slab on two thick prongs."""
    r = _root(coll, n, (x, y, 0), yaw)
    prof = [(-w / 2, 0), (-w / 2 + 0.05, h * 0.75), (-w / 2 + 0.24, h), (w / 2 - 0.24, h), (w / 2 - 0.05, h * 0.75), (w / 2, 0), (w / 2 - 0.3, 0), (w / 2 - 0.36, h * 0.42), (-w / 2 + 0.36, h * 0.42), (-w / 2 + 0.3, 0)]
    N = len(prof)
    me = bpy.data.meshes.new(n + "m")
    me.from_pydata([(a, -d / 2, z) for a, z in prof] + [(a, d / 2, z) for a, z in prof], [], [tuple(range(N))[::-1], tuple(range(N, 2 * N))] + [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)])
    me.materials.append(m)
    o = bpy.data.objects.new(n + "m", me)
    coll.objects.link(o)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments = 0.02, 2
    return _kit(coll, r, n, [o])


def dk_terrace(coll, opts):
    rnd = random.Random(75007)
    blk, st = _std()
    con = _m("tcon", "#B4B0A6", pattern="concrete", rough=0.9, contrast=0.35)
    lime = _m("lime", "#E2D8C0", pattern="plaster", rough=0.95, contrast=0.2)
    LF = ["#3E6636", "#4F7C42", "#6A9650", "#86AE62", "#2F5230"]
    # stone paving in staggered slabs, moss in the joints
    plane("gr", 30, 26, (0, 5, -0.012), mat=_m("jnt", "#7E8468", rough=1.0), coll=coll)
    for q in range(4):
        it = []
        for j in range(18):
            for i in range(13):
                if (i * 3 + j * 5) % 4 == q:
                    it.append(((0.985, 0.735, 0.02), (-6.2 + i * 1.0 + 0.5 * (j % 2), -6.5 + j * 0.75, -0.01 + 0.002 * ((i + j) % 3)), 0))
        c = ("#CFC8B6", "#C2BBA9", "#D8D2C2", "#B9B3A3")[q]
        _many(coll, f"pv{q}", it, _m("pv" + c, c, pattern="concrete", rough=0.9, contrast=0.22))
    # low wall with planting behind the sofa, pillars, garden trees and sky beyond
    by = 4.9
    box("lw", (9.4, 0.35, 0.95), (0.2, by + 0.75, 0.47), None, mat=con, bevel=0.02, outline=0.005, coll=coll)
    for k, x in enumerate((-3.35, 3.2)):
        box(f"pl{k}", (0.62, 0.62, 2.7), (x, by + 0.75, 1.35), None, mat=lime, bevel=0.015, outline=0.006, coll=coll)
        for q, (s, z) in enumerate(((0.74, 2.62), (0.84, 2.72), (0.7, 2.82))):
            box(f"pc{k}{q}", (s, s, 0.09), (x, by + 0.75, z), None, mat=lime, bevel=0.012, outline=0.004, coll=coll)
    pts = []
    for k in range(5200):
        x = rnd.uniform(-4.6, 4.8)
        top = 2.0 + 0.35 * math.sin(x * 1.7) + 0.25 * math.sin(x * 4.1 + 1)
        pts.append((x, by + 1.05 + rnd.uniform(-0.3, 0.6) + 0.15 * math.sin(x * 3), rnd.uniform(0.85, top)))
    box("hdg", (9.4, 0.7, 1.2), (0.1, by + 1.35, 1.3), None, mat=_m("hdk", "#2C4A2C", rough=1.0), bevel=0.1, outline=0, coll=coll)
    _leaves(coll, "hl", pts, 0.085, LF, 1)
    for k in range(34):  # small red berries in the hedge like the photo
        x = rnd.uniform(-4, 4)
        sphere(f"br{k}", 0.025, (x, by + 0.72, rnd.uniform(1.05, 1.8)), (1, 1, 1), "#C2452E", outline=0, coll=coll, segs=8)
    bark = _m("bark", "#5E5040", pattern="wood", rough=0.95)
    for k, (x, y, hh) in enumerate(((-3.9, 8.6, 6.6), (-0.8, 9.6, 7.4), (2.4, 8.8, 6.9), (5.6, 9.4, 7.2), (-6.8, 9.2, 7.0))):
        _seg(coll, f"tk{k}", (x, y, 0), (x + 0.2, y, hh * 0.62), 0.15, bark)
        pts = []
        cl = [(x + rnd.uniform(-1.3, 1.3), y + rnd.uniform(-0.8, 0.8), hh * rnd.uniform(0.5, 0.95), rnd.uniform(0.7, 1.15)) for _ in range(9)]
        for a in cl[:6]:
            _seg(coll, f"tb{k}{a[0]:.2f}", (x + 0.15, y, hh * 0.45), a[:3], 0.05, bark)
        for a in cl:
            for _ in range(330):
                u, v, q = rnd.uniform(0, 6.28), rnd.uniform(-1, 1), a[3] * rnd.uniform(0.75, 1.05)
                s = math.sqrt(1 - v * v)
                pts.append((a[0] + q * s * math.cos(u), a[1] + q * s * math.sin(u), a[2] + 0.75 * q * v))
            sphere(f"tc{k}{a[0]:.2f}", a[3] * 0.72, a[:3], (1, 1, 0.75), None, mat=_m("hdk", "#2C4A2C", rough=1.0), outline=0, coll=coll, segs=12)
        _leaves(coll, f"tl{k}", pts, 0.15, LF, k + 9)
    _pic(coll, "bg", "dkgardensky", 70, 58.3, (0, 26, 21.5), emission=1.05)
    if 0:
        box("bgs", (120, 0.05, 40), (0, 26.2, 19 + 18), None, mat=_m("skyt", "#84B4D6", emission=1.0), bevel=0, outline=0, coll=coll).visible_shadow = False
    # left: ivy-covered wall with a stone planter; right: the house, white-framed sliding doors half open
    box("iv", (0.4, 10.5, 3.3), (-3.75, 0.3, 1.65), None, mat=lime, bevel=0.02, outline=0.006, coll=coll)
    pts = []
    for k in range(6200):
        y = rnd.uniform(-4.4, 5.4)
        lo = 0.55 + 0.45 * math.sin(y * 1.3) + 0.25 * math.sin(y * 3.7)
        pts.append((-3.5 + abs(rnd.gauss(0, 0.13)), y, rnd.uniform(max(0.1, lo), 3.5)))
    _leaves(coll, "il", pts, 0.085, LF[:4], 3)
    box("plt", (0.55, 3.6, 0.45), (-3.2, -1.9, 0.22), None, mat=con, bevel=0.02, outline=0.005, coll=coll)
    pts = [(-3.2 + rnd.uniform(-0.3, 0.38), rnd.uniform(-3.6, -0.2), 0.45 + abs(rnd.gauss(0, 0.22))) for _ in range(1700)]
    _leaves(coll, "pll", pts, 0.075, ["#7C9A5E", "#A9BC86", "#5E8048"], 4)
    hx = 3.45
    _many(coll, "hw", [((0.3, 10.6, 0.7), (hx + 0.15, 0.2, 3.25), 0), ((0.3, 2.0, 2.95), (hx + 0.15, 4.5, 1.47), 0), ((0.3, 1.6, 2.95), (hx + 0.15, -4.3, 1.47), 0), ((0.3, 0.35, 2.95), (hx + 0.15, 0.35, 1.47), 0)], lime)
    box("hin", (0.05, 7.6, 3.0), (hx + 1.7, 0, 1.5), None, mat=_m("hinr", "#8E8A84", rough=0.9), bevel=0, outline=0, coll=coll)
    plane("hfl", 1.7, 8, (hx + 0.95, 0, 0.012), mat=_m("trav", "#CDBFA4", pattern="wood", rough=0.3, contrast=0.2), coll=coll)
    fr = _m("wfr", "#F4F2EC", rough=0.35)
    for k, y in enumerate((-2.5, -0.75, 1.45, 2.6)):
        _many(coll, f"sd{k}", [((0.06, 0.08, 2.85), (hx + 0.02 + 0.07 * (k % 2), y + s * 0.78, 1.45), 0) for s in (-1, 1)] + [((0.06, 1.6, 0.09), (hx + 0.02 + 0.07 * (k % 2), y, z), 0) for z in (0.06, 2.85)], fr)
        box(f"sg{k}", (0.012, 1.5, 2.7), (hx + 0.02 + 0.07 * (k % 2), y, 1.45), None, mat=_m("dgl", "#7E98A0", rough=0.04), bevel=0, outline=0, coll=coll)
    ply = _m("ply", "#242225", pattern="wood", rough=0.45, contrast=0.3)
    # long white L-shaped sofa with bolsters, round heavy black table with books and ashtray
    cu = _m("cush", "#F3EEE2", pattern="canvas", rough=0.95, contrast=0.1)
    def sofa(n, x, y, L, yaw):
        r = _root(coll, n, (x, y, 0), yaw)
        ps = [box(n + "b", (L, 0.95, 0.26), (0, 0, 0.13), None, mat=con, bevel=0.015, outline=0.005, coll=coll)]
        k = max(1, round(L / 1.4))
        for q in range(k):
            cx = -L / 2 + L * (q + 0.5) / k
            ps += [box(f"{n}c{q}", (L / k - 0.02, 0.92, 0.2), (cx, -0.02, 0.35), None, mat=cu, bevel=0.075, outline=0.005, coll=coll), capsule(f"{n}r{q}", 0.17, L / k - 0.36, (cx - L / k / 2 + 0.18, 0.32, 0.6), None, mat=cu, rot=(0, -HP, 0), outline=0.005, coll=coll)]
        return _kit(coll, r, n, ps)
    sofa("s0", 0.0, by - 0.0, 5.6, 0)
    sofa("s1", -2.95, 2.35, 4.2, 90)
    r = _root(coll, "tb", (-0.75, 2.95, 0), 6)
    ps = [_many(coll, "tba", [((1.9, 0.95, 0.09), (0, 0, 0.4), 0), ((0.16, 0.85, 0.36), (-0.75, 0, 0.18), 0), ((0.16, 0.85, 0.36), (0.75, 0, 0.18), 0), ((0.16, 0.85, 0.36), (0, 0, 0.18), 0)], ply)]
    for k in range(9):
        c = ("#E9E4D8", "#8E1D22", "#2A2A2E", "#C9B48E", "#5C6A72")[k % 5]
        ps.append(box(f"tbb{k}", (0.3, 0.23, 0.03), (-0.65 + (k // 3) * 0.42, 0.08 * math.sin(k * 2), 0.462 + (k % 3) * 0.031), None, mat=_m("bk" + c, c, rough=0.7), bevel=0.003, outline=0.002, coll=coll, rot=(0, 0, 0.35 * math.sin(k * 1.7))))
    ps += [cylinder("ash", 0.09, 0.05, (0.72, -0.2, 0.47), None, mat=con, outline=0.002, coll=coll)] + [cylinder(f"cup{q}", 0.035, 0.07, (0.62 + 0.13 * q, 0.22, 0.48), "#F7F4EC", outline=0.002, coll=coll) for q in range(2)]
    _kit(coll, r, "tb", ps)
    # concrete prongs like boulders, carved portal sculpture with holes
    _prong(coll, "pg0", 1.95, 1.75, -32, con)
    _prong(coll, "pg1", 1.35, 3.0, 18, con, w=0.95, d=0.6, h=0.5)
    _prong(coll, "pg2", -2.1, -0.35, 62, con, w=1.0, d=0.7, h=0.56)
    r = _root(coll, "por", (2.6, 3.75, 0), -36)
    pm = _m("port", "#C9C0AC", pattern="concrete", rough=0.9, contrast=0.35)
    ps = [box("pra", (1.5, 0.85, 0.24), (0, 0, 0.12), None, mat=pm, bevel=0.02, outline=0.005, coll=coll), box("prb", (1.25, 0.3, 1.95), (0, 0.1, 1.2), None, mat=pm, bevel=0.03, outline=0.006, coll=coll), box("prc", (1.42, 0.38, 0.16), (0, 0.1, 2.2), None, mat=pm, bevel=0.03, outline=0.005, coll=coll), box("prd", (0.62, 0.1, 1.25), (0, -0.04, 0.95), None, mat=_m("portd", "#6E675A", pattern="concrete", rough=0.95), bevel=0.02, outline=0.003, coll=coll)]
    ps += [sphere(f"prh{q}", 0.055, ((-0.42, 0.42, -0.42, 0.42, -0.2, 0.2)[q], -0.055, (1.95, 1.85, 1.25, 0.8, 1.88, 1.8)[q]), (1, 0.25, 1), None, mat=_m("portd", "#6E675A", pattern="concrete", rough=0.95), outline=0, coll=coll, segs=12) for q in range(6)]
    _kit(coll, r, "por", ps)
    # the pairs set out on the first block, clay pots, watering can, fallen leaves, friends on the sofa
    G.pair(coll, "tp0", "white", (1.93, 1.72, 0.62), yaw=-30, k=1.0, gap=0.09, splay=8)
    G.pair(coll, "tp1", "crosses", (1.35, 3.0, 0.5), yaw=-12, k=0.95, gap=0.09, splay=8)
    G.pair(coll, "tp2", "worn", (-2.12, -0.38, 0.56), yaw=128, k=1.0, gap=0.09, splay=8)
    for k, (x, y, q) in enumerate(((2.95, -0.9, 0.26), (2.9, -1.6, 0.2), (2.95, 0.6, 0.24), (2.4, -0.7, 0.17), (2.95, -2.2, 0.23))):
        cylinder(f"pot{k}", q * 0.75, q * 1.7, (x, y, q * 0.85), None, mat=_m("clay", "#B8765A", pattern="concrete", rough=0.9, contrast=0.2), outline=0.005, coll=coll, r2=q)
        pts = [(x + rnd.gauss(0, q * 0.65), y + rnd.gauss(0, q * 0.65), q * 1.75 + abs(rnd.gauss(0, q * 1.3))) for _ in range(330)]
        _leaves(coll, f"ptl{k}", pts, 0.08, LF[k % 2:k % 2 + 3], 20 + k)
    for k, (x, y, z, yw, c, pr) in enumerate(((-2.9, 1.6, 0.02, 90, "#1C1C20", None), (0.75, by - 0.1, 0.02, 0, "#E9E2CE", "busy"), (1.65, by - 0.1, 0.02, -14, "#5E4A3C", None), (-2.9, 3.3, 0.02, 78, "#8E1D22", None))):
        g = _guy(coll, f"fr{k}", x, y, yw, 711 + 11 * k, c, prop=pr, seated=True)
        g.location.z = z
        _sway(g, k * 1.4, 0.04, 50 + 6 * k)
    g = _guy(coll, "gdn", -2.6, -3.3, -90, 777, "#5E7A8E", prop="busy", hat="#C9B48E")
    _sway(g, 0.7, 0.04, 46)
    fm = [(rnd.uniform(-3.6, 3.6), rnd.uniform(-3, 4.2), 0.006) for _ in range(150)]
    _leaves(coll, "fal", [p for p in fm if abs(p[0]) > 0.45 or p[1] > 0.5], 0.05, ["#A9BC62", "#C9A24A", "#7E8E48"], 30)
    # leaf shadow: a canopy above and behind the camera breaks up the sun
    pts = [(rnd.uniform(-5, 5.5), rnd.uniform(-6.5, 1.5), rnd.uniform(6.5, 7.2)) for _ in range(900)]
    pts = [p for p in pts if not 1.7 < p[0] < 4.6]  # keeps the leaf shadows off his face
    _leaves(coll, "can", pts, 0.2, LF[:2], 31)
    lights(sky="#CDE2F2", ambient=0.62, sun_color="#FFEBC6", sun_energy=2.7, sun_angle=(42, 0, 34), fill=False)
    area_light("front_soft", (0.3, -5.8, 2.9), energy=200, size=3.8, color="#FFF6E6", rot=(R(71), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.25, 1.7, 0), "block": (-1.05, -0.75, 25), "easel": (-0.42, -0.3, 10), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"easel": (0, -0.2, 0.98), "block": (-2.12, -0.38, 0.72), "table": (-0.75, 2.95, 0.45), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.5, 1.85), "target": (0, 2.0, 1.55)}}
