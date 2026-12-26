"""Five sets for the Balenciaga Arena video: the players' tunnel of an arena on Finals night, Balenciaga's first Paris
men's store (rue de Varenne, 2010, from the press photo), the Chelsea store in New York (from two photos: folded
blue wall, boulders, timber joists), the empty court at night, and a locker room full of Arenas.
No team, league or brand marks anywhere."""
import math
import random

import bpy

import arena_shoe as A
import props as P
from cdg_sets import COLS, _guy, _pic, _sheet, _track
from ac_sets import _root
from common import box, capsule, cone, cylinder, plane, sphere, toon, torus
from gat_sets import _kit, _point, _shell
from look import area_light, lights
from sets import _glass_mat, _seg, _spot

HP = math.pi / 2
R = math.radians
NAVY, RED, GOLD, CREAM = "#14233F", "#A3262B", "#E3A02C", "#F0ECE2"


def _m(name, col, **k):
    return toon(col, name="ar_" + name, **k)


def _many(coll, n, items, mat):
    """Lots of boxes as one mesh: items = (size, loc, turn about Z)."""
    vs, fs = [], []
    for (a, b, c), (x, y, z), yaw in items:
        o, ca, sa = len(vs), math.cos(yaw), math.sin(yaw)
        for dx, dy, dz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
            p, q = dx * a / 2, dy * b / 2
            vs.append((x + p * ca - q * sa, y + p * sa + q * ca, z + dz * c / 2))
        fs += [tuple(o + i for i in f) for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    me = bpy.data.meshes.new(n)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    ob = bpy.data.objects.new(n, me)
    coll.objects.link(ob)
    return ob


def _ball(coll, n, loc, r=0.12, rot=(0.4, 0.3, 0)):
    root = _root(coll, n, loc)
    root.rotation_euler = rot
    blk = _m("seam", "#1B1210", rough=0.9)
    ps = [sphere(n + "b", r, (0, 0, 0), (1, 1, 1), None, mat=_m("bball", "#CC6A26", pattern="leather", rough=0.75, contrast=0.2), outline=0.002, coll=coll, segs=24)]
    for k, rt in enumerate(((0, 0, 0), (HP, 0, 0), (HP, 0, HP))):
        ps.append(torus(f"{n}s{k}", r * 1.001, 0.0022, (0, 0, 0), None, mat=blk, rot=rt, outline=0, coll=coll, major_seg=36, minor_seg=5))
    for s in (-1, 1):
        ps.append(torus(f"{n}t{s}", r * 0.8, 0.0022, (0, s * r * 0.6, 0), None, mat=blk, rot=(HP, 0, 0), outline=0, coll=coll, major_seg=30, minor_seg=5))
    return _kit(coll, root, n, ps)


def _man(coll, n, x, y, yaw, seed, top, shoes=None, **k):
    r = _guy(coll, n, x, y, yaw, seed, top, **k)
    if shoes:
        for sx in (1, -1):
            o = A.build(f"{n}_{sx}", sx * 0.085, coll, k=0.86, variant=shoes)[0]
            o.location.y = 0.02
            o.rotation_euler = (0, 0, R(sx * 6))
            o.parent = r
    return r


def _camera(coll, n, x, y, z, yaw, flash=False):
    """A press camera with a long lens and flash gun, held at eye height."""
    r = _root(coll, n, (x, y, z), yaw)
    blk = _m("cam", "#131315", rough=0.4)
    ps = [box(n + "b", (0.15, 0.08, 0.1), (0, 0, 0), None, mat=blk, bevel=0.012, outline=0.002, coll=coll), cylinder(n + "l", 0.04, 0.16, (0, -0.11, 0), None, mat=blk, rot=(HP, 0, 0), outline=0.002, coll=coll),
          cylinder(n + "r", 0.044, 0.02, (0, -0.17, 0), "#D9D9D6", rot=(HP, 0, 0), outline=0, coll=coll), box(n + "f", (0.075, 0.06, 0.05), (0, -0.01, 0.09), None, mat=blk, bevel=0.006, outline=0.001, coll=coll),
          box(n + "g", (0.066, 0.004, 0.038), (0, -0.042, 0.092), None, mat=_m("flash" if flash else "flashoff", "#FFFFFF" if flash else "#C9CDD2", emission=14.0 if flash else 0.0), bevel=0, outline=0, coll=coll)]
    return _kit(coll, r, n, ps)


def _case(coll, n, x, y, w, d, h, yaw=0.0, col="#1B1C20", tag=None):
    """A flight case on castors: aluminium edges, ball corners, butterfly latches, label."""
    r = _root(coll, n, (x, y, 0), yaw)
    al = _m("alu", "#C4C8CC", metallic=0.8, rough=0.35)
    z0 = 0.11
    ps = [box(n + "b", (w, d, h), (0, 0, z0 + h / 2), None, mat=_m("case" + col, col, pattern="canvas", rough=0.7), bevel=0.004, outline=0.003, coll=coll)]
    e = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            e.append(((0.03, 0.03, h + 0.01), (sx * w / 2, sy * d / 2, z0 + h / 2), 0))
            ps.append(sphere(f"{n}w{sx}{sy}", 0.045, (sx * (w / 2 - 0.09), sy * (d / 2 - 0.09), 0.05), (0.6, 1, 1), "#1A1A1C", outline=0.001, coll=coll, segs=12))
    for z in (z0, z0 + h * 0.68, z0 + h):
        for sy in (-1, 1):
            e.append(((w, 0.022, 0.024), (0, sy * d / 2, z), 0))
        for sx in (-1, 1):
            e.append(((0.022, d, 0.024), (sx * w / 2, 0, z), 0))
    for sx in (-0.3, 0.3):
        e.append(((0.09, 0.014, 0.1), (sx * w, -d / 2 - 0.004, z0 + h * 0.68), 0))
    ps.append(_many(coll, n + "e", e, al))
    ps.append(box(n + "h", (0.16, 0.012, 0.07), (0, -d / 2 - 0.004, z0 + h * 0.4), "#0E0E10", bevel=0.004, outline=0.001, coll=coll))
    if tag:
        ps.append(_pic(coll, n + "t", tag, 0.3, 0.075, (0, -d / 2 - 0.006, z0 + h * 0.84)))
    return _kit(coll, r, n, ps)


def _bottles(coll, n, x, y, z, k, col="#8FC7E8"):
    for i in range(k):
        xx, yy = x + (i % 4) * 0.075, y + (i // 4) * 0.075
        cylinder(f"{n}{i}", 0.03, 0.16, (xx, yy, z + 0.08), None, mat=_m("water" + col, col, rough=0.15), outline=0.001, coll=coll, verts=12)
        cylinder(f"{n}c{i}", 0.014, 0.03, (xx, yy, z + 0.175), "#F4F2EC", outline=0, coll=coll, verts=10)


def _garment(coll, n, x, y, ztop, yaw, col, L=0.75, w=0.44, sleeves=True, img=None):
    """A top on a hanger: body, shoulders, sleeves, neck, hook."""
    r = _root(coll, n, (x, y, ztop), yaw)
    m = toon(col, pattern="canvas", rough=0.85, contrast=0.12, name=f"ar_g{col}")
    ps = [torus(n + "h", 0.022, 0.003, (0, 0, 0.03), "#9AA0A6", rot=(HP, 0, 0), outline=0, coll=coll, major_seg=12, minor_seg=5), box(n + "b", (w * 0.8, 0.07, L), (0, 0, -0.07 - L / 2), None, mat=m, bevel=0.03, outline=0.002, coll=coll)]
    for s in (-1, 1):
        ps.append(box(f"{n}s{s}", (w * 0.36, 0.068, 0.06), (s * w * 0.27, 0, -0.075), None, mat=m, bevel=0.025, outline=0.001, coll=coll, rot=(0, s * 0.38, 0)))
        if sleeves:
            ps.append(capsule(f"{n}a{s}", 0.045, L * 0.66, (s * w * 0.47, 0, -0.13 - L * 0.36), None, mat=m, outline=0.002, coll=coll, rot=(0, -s * 0.09, 0)))
    if img:
        ps.append(_pic(coll, n + "p", img, w * 0.52, w * 0.52, (0, -0.039, -0.34)))
    return _kit(coll, r, n, ps)


# ================================================================ 1. the players' tunnel, Finals night
def ar_tunnel(coll, opts):
    rnd = random.Random(2013)
    w, y0, y1, h = 5.0, -6.0, 6.0, 3.4
    blk, al = _m("blk", "#17171A", rough=0.35), _m("alu", "#C4C8CC", metallic=0.8, rough=0.35)
    _shell(coll, w, y0, y1, h, _m("tf", "#8F9296", pattern="concrete", rough=0.16, contrast=0.16), _m("tw", "#ECEAE3", pattern="plaster", rough=0.8, contrast=0.05), _m("tc", "#2A2C31", pattern="concrete", rough=0.95, contrast=0.12))
    # painted cinderblock: mortar joints, navy dado with a gold stripe
    gr = []
    for s in (-1, 1):
        X = s * (w / 2 - 0.003)
        for j in range(17):
            gr.append(((0.004, y1 - y0, 0.008), (X, 0, j * 0.2), 0))
            for q in range(30):
                gr.append(((0.004, 0.008, 0.2), (X, y0 + q * 0.4 + 0.2 * (j % 2), j * 0.2 + 0.1), 0))
        box(f"dd{s}", (0.012, y1 - y0, 1.1), (s * (w / 2 - 0.004), 0, 0.55), None, mat=_m("dado", NAVY, rough=0.4), bevel=0, outline=0, coll=coll)
        box(f"ds{s}", (0.016, y1 - y0, 0.09), (s * (w / 2 - 0.005), 0, 1.15), None, mat=_m("gold", GOLD, rough=0.4), bevel=0, outline=0, coll=coll)
        box(f"sk{s}", (0.03, y1 - y0, 0.12), (s * (w / 2 - 0.015), 0, 0.06), None, mat=blk, bevel=0, outline=0, coll=coll)
        for q in range(4):  # rubber bumpers
            box(f"bu{s}{q}", (0.05, 1.6, 0.12), (s * (w / 2 - 0.03), -4.6 + q * 2.3, 0.62), None, mat=blk, bevel=0.02, outline=0.002, coll=coll)
    _many(coll, "mortar", gr, _m("mort", "#CFCDC5", rough=0.95))
    # floor: gold line, arrows, rubber cable ramps, reflections of the tubes
    for x in (-1.15, 1.15):
        box(f"fl{x}", (0.09, y1 - y0, 0.002), (x, 0, 0.002), None, mat=_m("gold", GOLD, rough=0.4), bevel=0, outline=0, coll=coll)
    for k in range(3):
        cone(f"ar{k}", 0.24, 0.003, (0, -2.9 + k * 2.4, 0.003), GOLD, coll=coll, outline=0, verts=3, rot=(0, 0, HP)) if False else _sheet(f"arw{k}", coll, [[(-0.2, -2.9 + k * 2.4, 0.003), (0.2, -2.9 + k * 2.4, 0.003)], [(-0.001, -2.55 + k * 2.4, 0.003), (0.001, -2.55 + k * 2.4, 0.003)]], _m("gold", GOLD, rough=0.4))
    for k in range(2):
        yy = 1.5 + k * 2.0
        box(f"cr{k}", (2.7, 0.28, 0.045), (0, yy, 0.022), None, mat=blk, bevel=0.018, outline=0.002, coll=coll)
        for q in (-1, 1):
            box(f"crl{k}{q}", (2.7, 0.035, 0.05), (0, yy + q * 0.07, 0.024), None, mat=_m("gold", GOLD, rough=0.4), bevel=0.01, outline=0, coll=coll)
    # end of the tunnel: raised drapes and the bright court with its crowd beyond
    ow = 2.9
    _pic(coll, "crowd", "crowd", 5.4, 2.4, (0, y1 + 1.9, 1.5), emission=0.75)
    _pic(coll, "crowd2", "crowd", 5.4, 2.4, (0, y1 + 1.9, 3.9), emission=0.75)
    plane("cf", 5.4, 2.2, (0, y1 + 0.95, 0.01), mat=_m("cw", "#D9A05E", pattern="planks", scale=1.2, rough=0.2), coll=coll)
    bpy.data.objects.remove(bpy.data.objects["wall_back"])
    for s in (-1, 1):
        box(f"ew{s}", ((w - ow) / 2, 0.2, h), (s * (ow / 2 + (w - ow) / 4), y1, h / 2), None, mat=_m("dado", NAVY, rough=0.4), bevel=0, outline=0, coll=coll)
        for q in range(5):
            cylinder(f"dr{s}{q}", 0.065, 2.62, (s * (ow / 2 - 0.05 - q * 0.075), y1 - 0.17, 1.31), None, mat=_m("drape", "#7E1C22", pattern="fleece", rough=0.95), outline=0.001, coll=coll, verts=14)
    box("eh", (ow + 0.1, 0.22, h - 2.6), (0, y1, 2.6 + (h - 2.6) / 2), None, mat=_m("dado", NAVY, rough=0.4), bevel=0, outline=0, coll=coll)
    _pic(coll, "sg", "game", 1.35, 0.6, (0, y1 - 0.13, 2.86), emission=0.7)
    _pic(coll, "sc", "court", 0.9, 0.22, (-1.75, y1 - 0.12, 2.35), emission=0.5)
    area_light("beyond", (0, y1 + 0.9, 3.0), energy=190, size=2.6, color="#FFF3DC", rot=(0, 0, 0))
    # ceiling: ducts, pipes, cable tray, twin tubes in cages
    cylinder("duct", 0.24, 11.6, (-1.55, 0, h - 0.32), None, mat=al, rot=(HP, 0, 0), outline=0.004, coll=coll)
    for k in range(11):
        torus(f"dr_{k}", 0.245, 0.014, (-1.55, -5.4 + k * 1.05, h - 0.32), None, mat=al, rot=(HP, 0, 0), outline=0, coll=coll, major_seg=24, minor_seg=5)
    for k, (x, c, rr) in enumerate(((1.2, RED, 0.05), (1.36, "#3B6EA8", 0.04), (1.5, "#E9E5DA", 0.035), (1.62, "#3F7A4E", 0.03))):
        cylinder(f"pp{k}", rr, 11.8, (x, 0, h - 0.2), c, rot=(HP, 0, 0), outline=0.002, coll=coll, verts=14)
        for q in range(6):
            cylinder(f"ppc{k}{q}", rr * 1.35, 0.06, (x, -5 + q * 2 + 0.15 * k, h - 0.2), None, mat=al, rot=(HP, 0, 0), outline=0, coll=coll, verts=14)
    tray = [((0.03, 11.8, 0.09), (x, 0, h - 0.36), 0) for x in (1.95, 2.3)] + [((0.35, 0.03, 0.012), (2.125, -5.8 + q * 0.3, h - 0.4), 0) for q in range(40)]
    _many(coll, "tray", tray, al)
    for k in range(6):
        cylinder(f"cb{k}", 0.014, 11.6, (2.0 + k * 0.05, 0, h - 0.37), ["#17171A", "#D9682A", "#17171A", "#2C5FA8", "#17171A", "#E9E5DA"][k], rot=(HP, 0, 0), outline=0, coll=coll, verts=8)
    tb = _m("tube", "#FFFDF4", emission=6.0)
    for k in range(6):
        y = -4.6 + k * 1.95
        box(f"lb{k}", (1.35, 0.2, 0.05), (0, y, h - 0.42), "#E9E7E0", bevel=0.008, outline=0.002, coll=coll)
        for q in (-1, 1):
            cylinder(f"lt{k}{q}", 0.018, 1.25, (0, y + q * 0.05, h - 0.465), None, mat=tb, rot=(0, HP, 0), outline=0, coll=coll, verts=10).visible_shadow = False
        for sx in (-0.55, 0.55):
            _seg(coll, f"lh{k}{sx}", (sx, y, h), (sx, y, h - 0.4), 0.006, blk)
    # murals and doors along the walls
    for k, (s, y, im) in enumerate(((-1, -3.4, "mur1"), (-1, 0.1, "mur0"), (-1, 4.7, "mur3"), (1, -2.4, "mur2"), (1, 1.6, "mur3"), (1, 4.9, "mur1"))):
        _pic(coll, f"mu{k}", im, 0.92, 1.31, (s * (w / 2 - 0.03), y, 2.02), rot=(HP, 0, -s * HP))
        _many(coll, f"muf{k}", [((0.03, 0.03, 1.37), (s * (w / 2 - 0.02), y + q * 0.475, 2.02), 0) for q in (-1, 1)] + [((0.03, 0.98, 0.03), (s * (w / 2 - 0.02), y, 2.02 + q * 0.67), 0) for q in (-1, 1)], al)
    for s, y, im in ((-1, 2.4, "visitors"), (1, 3.25, "quiet"), (1, -0.55, "media")):
        X = s * (w / 2 - 0.03)
        _many(coll, f"dof{y}", [((0.08, 0.08, 2.2), (X, y + q * 0.86, 1.1), 0) for q in (-1, 1)] + [((0.08, 1.8, 0.08), (X, y, 2.2), 0)], _m("frame", "#4A4E55", rough=0.4))
        for q in (-1, 1):
            box(f"do{y}{q}", (0.05, 0.8, 2.14), (X, y + q * 0.41, 1.07), "#5B616A" if im != "quiet" else "#7E1C22", bevel=0.006, outline=0.003, coll=coll)
            box(f"dw{y}{q}", (0.012, 0.2, 0.55), (X - s * 0.03, y + q * 0.3, 1.5), None, mat=_m("dwin", "#FFE9B8", emission=1.2), bevel=0.004, outline=0.002, coll=coll)
            cylinder(f"dh{y}{q}", 0.014, 0.36, (X - s * 0.06, y + q * 0.1, 1.08), None, mat=al, outline=0, coll=coll, verts=10)
            box(f"dk{y}{q}", (0.012, 0.7, 0.28), (X - s * 0.028, y + q * 0.41, 0.18), None, mat=al, bevel=0.002, outline=0, coll=coll)
        _pic(coll, f"dos{y}", im, 1.3, 0.31, (X - s * 0.02, y, 2.45), rot=(HP, 0, -s * HP), emission=0.35)
    box("exb", (0.5, 0.1, 0.24), (1.85, 4.2, 2.72), None, mat=blk, bevel=0.01, outline=0.002, coll=coll)
    _pic(coll, "ex", "exit", 0.46, 0.21, (1.85, 4.14, 2.72), emission=2.5)
    # rope line with the press pack: photographers kneeling and standing, TV camera, light stand
    for s in (-1, 1):
        ys = [0.35, 1.55, 2.75, 3.95] if s < 0 else [0.75, 2.05, 3.35]
        for k, y in enumerate(ys):
            x = s * 1.32
            cylinder(f"st{s}{k}", 0.025, 0.95, (x, y, 0.475), None, mat=_m("brass", "#C9A24A", metallic=0.9, rough=0.25), outline=0.002, coll=coll, verts=14)
            cylinder(f"sb{s}{k}", 0.15, 0.03, (x, y, 0.015), None, mat=_m("brass", "#C9A24A", metallic=0.9, rough=0.25), outline=0.002, coll=coll)
            sphere(f"sk{s}{k}_", 0.04, (x, y, 0.97), (1, 1, 1), None, mat=_m("brass", "#C9A24A", metallic=0.9, rough=0.25), outline=0.001, coll=coll, segs=12)
            if k:
                y_ = ys[k - 1]
                for q in range(8):
                    a, b = q / 8, (q + 1) / 8
                    f = lambda t: (x, y_ + (y - y_) * t, 0.88 - 0.22 * math.sin(t * math.pi))
                    _seg(coll, f"rp{s}{k}{q}", f(a), f(b), 0.018, _m("rope", RED, pattern="fleece", rough=0.95))
    for k, (x, y, yaw, sd, c, fl) in enumerate(((-1.75, 0.95, 52, 3, "#23262B", True), (-1.72, 2.05, 48, 14, "#5A6B7E", False), (-1.78, 3.3, 40, 25, "#17305C", True), (1.78, 1.3, -52, 36, "#3A3A44", True), (1.72, 2.65, -46, 47, "#7B2C3A", False))):
        _guy(coll, f"ph{k}", x, y, yaw, sd, c, prop="busy", hat=["#17171A", None, "#A3262B", None, "#E3A02C"][k])
        a = R(yaw)
        _camera(coll, f"pc{k}", x + 0.3 * math.sin(a), y - 0.3 * math.cos(a), 1.55, yaw, fl)
        box(f"cd{k}", (0.09, 0.008, 0.13), (x + 0.17 * math.sin(a), y - 0.17 * math.cos(a), 1.08), GOLD, bevel=0.003, outline=0.001, coll=coll, rot=(0, 0, a))
    # security check by the players' door: arch detector, table with trays, guard
    ax, ay = -1.75, -1.35
    guard = _guy(coll, "guard", -1.95, -0.65, 60, 58, "#F4F2EC", hat=NAVY)
    box("tb", (0.62, 1.25, 0.05), (ax - 0.25, ay - 0.35, 0.78), None, mat=al, bevel=0.006, outline=0.003, coll=coll)
    _many(coll, "tbl", [((0.03, 0.03, 0.76), (ax - 0.25 + sx * 0.27, ay - 0.35 + sy * 0.58, 0.38), 0) for sx in (-1, 1) for sy in (-1, 1)], al)
    for k in range(3):
        box(f"tr{k}", (0.4, 0.3, 0.09), (ax - 0.25, ay - 0.75 + k * 0.38, 0.85), "#6B7178", bevel=0.02, outline=0.002, coll=coll)
    box("phn", (0.08, 0.15, 0.012), (ax - 0.2, ay - 0.37, 0.905), None, mat=blk, bevel=0.004, outline=0.001, coll=coll, rot=(0, 0, 0.4))
    # laundry cart of towels, ball rack, flight cases, water, chairs, extinguisher
    lx, ly = 1.85, -1.95
    box("lc", (0.62, 0.9, 0.55), (lx, ly, 0.45), None, mat=_m("lcart", "#2E5E9A", pattern="canvas", rough=0.9), bevel=0.03, outline=0.004, coll=coll)
    for k in range(4):
        sphere(f"lcw{k}", 0.055, (lx + (0.24 if k % 2 else -0.24), ly + (0.36 if k // 2 else -0.36), 0.055), (0.5, 1, 1), None, mat=blk, outline=0.001, coll=coll, segs=12)
    for k in range(12):
        box(f"tw{k}", (0.24, 0.3, 0.1), (lx + rnd.uniform(-0.16, 0.16), ly + rnd.uniform(-0.28, 0.28), 0.74 + 0.05 * (k // 4)), None, mat=_m(f"twl{k % 3}", ["#F7F5EE", "#E9E5DA", "#A3262B"][k % 3], pattern="fleece", rough=0.95), bevel=0.04, outline=0.002, coll=coll, rot=(rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), rnd.uniform(0, 3)))
    _case(coll, "fc0", 2.0, 0.25, 0.62, 0.9, 0.75, -4, tag="game")
    _case(coll, "fc1", 1.98, 0.3, 0.5, 0.6, 0.32, 6, "#7E1C22") if False else None
    _case(coll, "fc2", -2.05, 4.35, 0.7, 0.8, 0.95, 8, "#22314E", tag="visitors")
    for k in range(6):  # folded chairs against the wall
        box(f"fch{k}", (0.05, 0.44, 0.88), (2.42 - k * 0.055, -3.4, 0.46), None, mat=_m("fold", "#2B2D33", metallic=0.4, rough=0.4), bevel=0.02, outline=0.002, coll=coll, rot=(0, 0.1, 0))
    rk = [((0.03, 0.03, 1.1), (-2.05 + sx * 0.2, -3.1 + sy * 0.55, 0.62), 0) for sx in (-1, 1) for sy in (-1, 1)] + [((0.03, 1.1, 0.025), (-2.05 + sx * 0.13, -3.1, z), 0) for sx in (-1, 1) for z in (0.3, 0.68, 1.06)]
    _many(coll, "rack", rk, al)
    for q in range(3):
        for k in range(4):
            _ball(coll, f"bl{q}{k}", (-2.05, -3.5 + k * 0.265, 0.43 + q * 0.38), 0.12, (rnd.uniform(0, 3), rnd.uniform(0, 3), 0))
    cylinder("cool", 0.2, 0.5, (2.05, 0.2, 1.15), "#E3702A", outline=0.004, coll=coll)
    cylinder("cooll", 0.21, 0.05, (2.05, 0.2, 1.41), "#F4F2EC", outline=0.002, coll=coll)
    for k in range(4):
        cone(f"cup{k}", 0.035, 0.08, (1.86, -0.02 + k * 0.08, 0.91), "#F4F2EC", rot=(math.pi, 0, 0), coll=coll, outline=0.001)
    box("fe", (0.14, 0.36, 0.7), (-2.45, 1.2, 1.55), RED, bevel=0.008, outline=0.003, coll=coll)
    cylinder("fex", 0.075, 0.42, (-2.36, 1.2, 1.52), "#D8262B", outline=0.002, coll=coll)
    cylinder("clk", 0.19, 0.04, (0.0, y1 - 0.2, 2.47), "#F7F5EE", rot=(HP, 0, 0), outline=0.004, coll=coll) if False else None
    for k, (x, y) in enumerate(((-2.1, -4.3), (2.1, -4.4))):
        _guy(coll, f"stf{k}", x, y, 90 if x < 0 else -90, 70 + k, ["#A3262B", "#17171A"][k])
    # pairs of Arenas waiting on top of the case and by the door
    A.pair(coll, "ap0", "red", (-1.98, 4.3, 1.075), yaw=35, k=1.0)
    A.pair(coll, "ap1", "blue", (-2.0, ay - 0.0, 0.905) if False else (1.98, -0.55 + 0.45, 0.875), yaw=-48, k=1.0)
    lights(sky="#E9EEF4", ambient=0.4, sun_color="#FFFFFF", sun_energy=0.06, sun_angle=(50, 0, 0), fill=False)
    area_light("top", (0, 0.5, h - 0.55), energy=130, size=3.4, color="#F6FAFF", rot=(0, 0, 0))
    area_light("top2", (0, 3.6, h - 0.55), energy=90, size=2.6, color="#F6FAFF", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -5.4, 2.4), energy=240, size=3.2, color="#FFF6EA", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0, 4.6, 0), "mid": (0, 2.2, 0), "press": (-0.6, 0.9, 0), "press_r": (0.7, 1.6, -10), "door": (-0.75, 2.4, 60), "left": (-0.7, -0.8, 10), "right": (0.7, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0, -5.4, 1.7), "target": (0, 2.0, 1.4)}}


# ================================================================ 2. the first Paris men's store, rue de Varenne, 2010
def ar_paris(coll, opts):
    rnd = random.Random(2010)
    w, y0, y1, h = 5.4, -5.4, 5.0, 3.3
    ivory = _m("piv", "#EFEEEA", rough=0.8)
    _shell(coll, w, y0, y1, h, _m("pf", "#4B4C52", pattern="concrete", scale=1.4, rough=0.28, contrast=0.3), ivory, _m("pc", "#F4F4F2", rough=0.9))
    gold = _m("pgold", "#B98F45", rough=0.5, pattern="plaster", contrast=0.08)
    blkw = _m("pblk", "#2B2926", pattern="wood", scale=1.6, rough=0.45, contrast=0.3)
    navy, yel = _m("pnavy", "#141B4D", metallic=0.3, rough=0.35), _m("pyel", "#E8D21C", rough=0.35)
    al, blk = _m("alu", "#C4C8CC", metallic=0.8, rough=0.3), _m("blk", "#17171A", rough=0.35)
    glow = _m("pglow", "#F4F9FF", emission=4.5)
    # slate floor: long slabs, thin joints
    j = [((w, 0.008, 0.002), (0, y0 + k * 0.42, 0.002), 0) for k in range(25)] + [((0.008, 0.42, 0.002), (-2.6 + q * 0.95 + 0.47 * (k % 2), y0 + k * 0.42 + 0.21, 0.002), 0) for k in range(25) for q in range(7)]
    _many(coll, "joints", j, _m("pj", "#2B2C31", rough=0.8))
    # gold tile wall down the left and half the back: panels standing off with shadow gaps
    tiles, gx = [], -w / 2
    for r_ in range(6):
        for c_ in range(16):
            tiles.append(((0.03, 0.59, 0.535), (gx + 0.03, -4.6 + c_ * 0.6, 0.275 + r_ * 0.545), 0))
    for r_ in range(6):
        for c_ in range(5):
            tiles.append(((0.52, 0.03, 0.535), (gx + 0.3 + c_ * 0.53, y1 - 0.03, 0.275 + r_ * 0.545), 0))
    _many(coll, "tiles", tiles, gold)
    # stepped blocks in black ash and gold, tops lit, a glass case on the high one
    blocks = [(-2.2, 0.35, 0.8, 0.95, 0.42, blkw, False), (-2.15, 1.3, 0.8, 0.9, 0.62, blkw, False), (-1.75, 1.75, 0.7, 0.75, 0.38, gold, True), (-2.1, 2.45, 0.85, 1.05, 0.86, blkw, False), (-1.55, 3.0, 0.75, 0.85, 0.42, gold, True), (-2.1, 3.75, 0.85, 1.1, 0.62, blkw, False), (-2.25, -0.75, 0.7, 0.9, 0.62, gold, True), (-2.25, -2.0, 0.7, 1.1, 0.42, blkw, False)]
    for k, (x, y, a, b, z, m, lit) in enumerate(blocks):
        box(f"bk{k}", (a, b, z), (x, y, z / 2), None, mat=m, bevel=0.004, outline=0.004, coll=coll)
        if lit:
            box(f"bkl{k}", (a - 0.07, b - 0.07, 0.012), (x, y, z + 0.004), None, mat=_m("plit", "#FFF1C9", emission=2.2), bevel=0, outline=0, coll=coll)
    cs = (-2.1, 2.45, 0.86)
    box("vit", (0.6, 0.7, 0.34), (cs[0], cs[1], cs[2] + 0.175), None, mat=_glass_mat(), bevel=0, outline=0.002, coll=coll)
    for k in range(5):  # watches, rings, glasses in the case
        torus(f"jw{k}", 0.032, 0.006, (cs[0] - 0.18 + 0.09 * k, cs[1] - 0.18, cs[2] + 0.02), None, mat=_m("brass", "#C9A24A", metallic=0.9, rough=0.25) if k % 2 else al, outline=0, coll=coll, major_seg=18, minor_seg=6)
        for s in (-1, 1):
            torus(f"gl{k}{s}", 0.026, 0.005, (cs[0] - 0.2 + 0.11 * k + s * 0.028, cs[1] + 0.1, cs[2] + 0.045), None, mat=blk, rot=(HP, 0, 0), outline=0, coll=coll, major_seg=16, minor_seg=5)
    # the shoes the store is about
    for k, (v, x, y, z, yaw) in enumerate((("black", -1.75, 1.75, 0.39, 55), ("grey", -1.55, 3.0, 0.43, 40), ("black", -2.2, 0.35, 0.42, 70), ("red", -2.15, 1.3, 0.62, 60), ("white", -2.25, -0.75, 0.63, 80), ("blue", -2.1, 3.75, 0.62, 30), ("grey", -2.25, -2.0, 0.42, 85))):
        A.pair(coll, f"sh{k}", v, (x, y, z), yaw=yaw, k=1.05)
    # the stair: glowing white treads, navy risers, yellow rail one side and navy the other, zigzag bars
    sx0, sw, n, ry, rz = 1.62, 1.05, 14, 0.27, 0.205
    ys = 0.95
    for k in range(n):
        y, z = ys + k * ry, (k + 1) * rz
        box(f"tr{k}", (sw, ry + 0.03, 0.045), (sx0, y, z), None, mat=glow, bevel=0.004, outline=0.002, coll=coll)
        box(f"trn{k}", (sw + 0.02, 0.03, 0.09), (sx0, y - ry / 2 - 0.005, z - 0.03), None, mat=navy, bevel=0.002, outline=0.002, coll=coll)
        box(f"trk{k}", (0.05, 0.004, 0.018), (sx0, y - ry / 2 - 0.022, z - 0.03), None, mat=_m("pdiode", "#BFE0FF", emission=6), bevel=0, outline=0, coll=coll)
    sl = math.atan2(rz, ry)
    Ln = n * math.hypot(ry, rz)
    ym, zm = ys + (n - 1) * ry / 2, (n + 1) * rz / 2
    for s, m in ((-1, yel), (1, navy)):
        X = sx0 + s * (sw / 2 + 0.03)
        for dz, t in ((-0.06, 0.16), (0.92, 0.055)):
            box(f"rl{s}{dz}", (0.045, Ln, t), (X, ym, zm + dz), None, mat=m, bevel=0.006, outline=0.003, coll=coll, rot=(sl, 0, 0))
        for k in range(n * 2):  # leaning flat bars, alternating, like the photo
            y = ys - 0.12 + k * ry / 2
            z = (y - ys) / ry * rz + rz
            ln = 0.2 if k % 2 else -0.12
            _seg(coll, f"rb{s}{k}", (X, y, z), (X, y + ln, z + 0.92 + ln * rz / ry), 0.011, m)
        box(f"rn{s}", (0.05, 0.05, 1.05), (X, ys - 0.16, 0.56), None, mat=m, bevel=0.006, outline=0.003, coll=coll)
    # well in the ceiling round the stair, upper floor glowing above
    box("well", (sw + 0.35, 3.4, 0.03), (sx0, 3.3, h - 0.012), None, mat=_m("pwell", "#DDEBFF", emission=1.4), bevel=0, outline=0, coll=coll)
    _many(coll, "wellf", [((0.05, 3.5, 0.16), (sx0 + s * (sw / 2 + 0.18), 3.3, h - 0.08), 0) for s in (-1, 1)] + [((sw + 0.4, 0.05, 0.16), (sx0, 1.58, h - 0.08), 0)], navy)
    # ceiling: clusters of short black diode bars, a navy beam carrying more
    for r_ in range(9):
        for c_ in range(4):
            x, y = -2.05 + c_ * 0.62 + 0.3 * (r_ % 2), -4.3 + r_ * 0.95
            box(f"db{r_}{c_}", (0.5, 0.075, 0.05), (x, y, h - 0.035), None, mat=blk, bevel=0.004, outline=0.001, coll=coll, rot=(0, 0, 0.18))
            _many(coll, f"dd{r_}{c_}", [((0.05, 0.03, 0.006), (x + (q - 2.5) * 0.075 * math.cos(0.18), y + (q - 2.5) * 0.075 * math.sin(0.18), h - 0.063), 0.18) for q in range(6)], _m("pdi2", "#FFF6E2", emission=9)).visible_shadow = False
    box("nb", (1.5, 0.14, 0.2), (-0.2, 3.1, 2.72), None, mat=navy, bevel=0.006, outline=0.003, coll=coll, rot=(0, 0, -0.12))
    _many(coll, "nbd", [((0.05, 0.01, 0.05), (-0.8 + q * 0.13, 3.02 - q * 0.0155 + 0.09, 2.7), -0.12) for q in range(10)], _m("pdi2", "#FFF6E2", emission=9))
    # passage at the back to the fitting room: sliding metal door on a rail, mirror, yellow cards on white
    box("psg", (1.15, 0.02, 2.35), (0.42, y1 - 0.02, 1.18), None, mat=_m("psgw", "#F7F9FB", emission=0.5), bevel=0, outline=0, coll=coll)
    _many(coll, "psgf", [((0.06, 0.12, 2.4), (0.42 + s * 0.6, y1 - 0.06, 1.2), 0) for s in (-1, 1)] + [((1.26, 0.12, 0.06), (0.42, y1 - 0.06, 2.4), 0)], ivory)
    for k in range(12):
        box(f"yc{k}", (0.1, 0.01, 0.07), (0.6 + (k % 3) * 0.13, y1 - 0.035, 0.9 + (k // 3) * 0.32), None, mat=yel, bevel=0.002, outline=0.001, coll=coll)
    box("sd", (0.62, 0.04, 2.25), (0.02, y1 - 0.15, 1.14), None, mat=_m("psteel", "#A9B0B8", metallic=1.0, rough=0.22), bevel=0.004, outline=0.003, coll=coll)
    _many(coll, "sdh", [((0.012, 0.006, 0.012), (-0.2 + (q % 8) * 0.057, y1 - 0.172, 0.2 + (q // 8) * 0.1), 0) for q in range(160)], blk)
    _seg(coll, "sdr", (-0.5, y1 - 0.15, 2.36), (1.0, y1 - 0.15, 2.36), 0.018, al)
    # rail of the men's line, between the blocks and the stair, and a cube shelf wall on the right in front
    rx, ry0, ry1 = 2.3, -3.9, -0.4
    _many(coll, "crl", [((0.03, ry1 - ry0, 0.03), (rx, (ry0 + ry1) / 2, 1.72), 0)] + [((0.03, 0.03, 1.72), (rx, y, 0.86), 0) for y in (ry0, (ry0 + ry1) / 2, ry1)], navy)
    for k in range(19):
        _garment(coll, f"gm{k}", rx, ry0 + 0.14 + k * 0.18, 1.69, 90, ["#17171A", "#23262B", "#1B2452", "#8A8D92", "#E9E5DA", "#17171A", "#3A3F48", "#C8B24A"][k * 5 % 8], L=0.62 + 0.12 * (k % 3))
    cx, cy = 2.42, 0.15
    for r_ in range(4):
        for c_ in range(2):
            x, y, z = 2.46, -0.05 + c_ * 0.44, 0.24 + r_ * 0.44
            _many(coll, f"cu{r_}{c_}", [((0.4, 0.42, 0.02), (x, y, z + q * 0.2), 0) for q in (-1, 1)] + [((0.4, 0.02, 0.42), (x, y + q * 0.2, z), 0) for q in (-1, 1)], [navy, yel, ivory][(r_ + c_) % 3])
            if (r_ + c_) % 2:
                A.single(coll, f"cus{r_}{c_}", ["black", "grey", "red", "white"][r_], (x - 0.02, y, z - 0.19), (0, 0, -80), 0.95)
            else:
                box(f"cub{r_}{c_}", (0.24, 0.28, 0.2), (x, y, z - 0.09), None, mat=_m(f"bag{r_}", ["#17171A", "#5A4632", "#7E1C22", "#22314E"][r_], pattern="leather", rough=0.4, contrast=0.25), bevel=0.03, outline=0.002, coll=coll)
                torus(f"cuh{r_}{c_}", 0.07, 0.009, (x, y, z + 0.02), None, mat=blk, rot=(0, HP, 0), outline=0, coll=coll, major_seg=18, minor_seg=6)
    # mannequins in the men's line, by the wall and the window side
    for k, (x, y, yaw, c, c2) in enumerate(((-1.35, 4.35, 25, "#17171A", "#1B2452"), (-2.2, -3.2, 70, "#E9E5DA", "#17171A"))):
        r = _guy(coll, f"mq{k}", x, y, yaw, 90 + k, c, print_=c2)
        for sx in (1, -1):
            o = A.build(f"mqs{k}{sx}", sx * 0.085, coll, k=0.86, variant=["black", "grey"][k])[0]
            o.location.y = 0.02
            o.parent = r
    # low bench, tray with water glasses, orchid-free: a stack of the lookbooks and boxes on the way to the stair
    box("bnc", (0.42, 1.2, 0.36), (0.72, 3.55, 0.18), None, mat=blkw, bevel=0.004, outline=0.004, coll=coll)
    for k in range(4):
        box(f"lk{k}", (0.22, 0.3, 0.018), (0.72, 3.35, 0.37 + k * 0.019), ["#F4F2EC", "#141B4D", "#E8D21C", "#17171A"][k], bevel=0.002, outline=0.001, coll=coll, rot=(0, 0, 0.12 * k))
    for k in range(3):
        box(f"bx{k}", (0.24, 0.34, 0.13), (0.72, 3.88, 0.43 + k * 0.132), ["#F4F2EC", "#17171A", "#F4F2EC"][k], bevel=0.004, outline=0.003, coll=coll, rot=(0, 0, 0.06 * k))
    _guy(coll, "cst", 0.55, 4.15, 35, 41, "#5A6B7E", shoes=False)
    _guy(coll, "stf", -0.55, 3.3, -35, 52, "#17171A", prop="busy")
    A.single(coll, "sths", "black", (-0.37, 2.92, 1.2), (0, 0, 50), 1.0)
    # perforated metal curtain and the street at the window side wall
    _pic(coll, "str", "street", 1.7, 1.42, (w / 2 - 0.02, -2.3, 2.3), rot=(HP, 0, -HP), emission=0.8)
    _many(coll, "pcv", [((0.012, 0.03, 1.45), (w / 2 - 0.05, -3.15 + q * 0.085, 2.3), 0) for q in range(21)], _m("psteel", "#A9B0B8", metallic=1.0, rough=0.22))
    lights(sky="#EDF2F8", ambient=0.4, sun_color="#FFFFFF", sun_energy=0.05, sun_angle=(50, 0, 0), fill=False)
    area_light("wallw", (-1.3, 1.6, h - 0.15), energy=75, size=2.6, color="#FFE6BA", rot=(0, R(-38), 0))
    area_light("stl", (sx0, 2.4, h - 0.2), energy=55, size=1.6, color="#DCEBFF", rot=(0, 0, 0))
    area_light("top", (0, -0.6, h - 0.15), energy=95, size=3.4, color="#FFFAF0", rot=(0, 0, 0))
    area_light("front_soft", (0.2, -4.9, 2.4), energy=230, size=3.2, color="#FFF6EA", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (-0.25, 3.0, 0), "stairs": (0.72, 0.6, -20), "blocks": (-0.95, 1.35, 35), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -1.9, 0), "entrance": (0, -3.6, 0)},
            "surfaces": {"block": (-1.75, 1.75, 0.45), "stair": (sx0, 2.2, 1.2), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -4.9, 1.7), "target": (0, 1.6, 1.4)}}


# ================================================================ 3. the Chelsea store, New York
def _rock(coll, n, loc, size, seed, col="#6E6F6D", smooth=False, yaw=0.0):
    rnd = random.Random(seed)
    o = sphere(n, 1.0, loc, size, None, mat=_m(f"rock{col}", col, pattern="concrete", rough=0.95, contrast=0.42, scale=2.0), outline=0.004, coll=coll, segs=26 if smooth else 15)
    cuts = []
    for _ in range(0 if smooth else 15):  # split faces: flatten along random planes
        a, e = rnd.uniform(0, 6.28), rnd.uniform(-0.35, 1.3)
        cuts.append(((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)), rnd.uniform(0.62, 0.9)))
    k = max(1e-6, max(v.co.length for v in o.data.vertices))
    for v in o.data.vertices:
        c = v.co / k
        for nn, d in cuts:
            q = c.x * nn[0] + c.y * nn[1] + c.z * nn[2]
            if q > d:
                c.x -= nn[0] * (q - d)
                c.y -= nn[1] * (q - d)
                c.z -= nn[2] * (q - d)
        v.co = c * k
    for p in o.data.polygons:
        p.use_smooth = smooth
    o.rotation_euler = (0, 0, yaw)
    return o


def _folded(coll, n, x, y0, y1, h, s, seed, mat, depth=0.5):
    """The big blue wall: tall sheets folded along slanting creases, flat facets, leaning into the room."""
    r = random.Random(seed)
    ny, nz = 5, 3
    P_ = [[(x + s * r.uniform(0.0, depth) * (0.5 + 0.5 * math.sin(math.pi * (i + 0.4) / (ny + 0.4))), y0 + (y1 - y0) * (i / ny) + (r.uniform(-0.3, 0.3) if 0 < i < ny else 0), h * j / nz + (r.uniform(-0.28, 0.28) if 0 < j < nz else 0)) for i in range(ny + 1)] for j in range(nz + 1)]
    vs, fs = [], []
    for j in range(nz):
        for i in range(ny):
            a, b, c, d = P_[j][i], P_[j][i + 1], P_[j + 1][i + 1], P_[j + 1][i]
            for t in (((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))):
                fs.append(tuple(range(len(vs), len(vs) + 3)))
                vs += t
    me = bpy.data.meshes.new(n)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    ob = bpy.data.objects.new(n, me)
    coll.objects.link(ob)
    return ob


def ar_newyork(coll, opts):
    rnd = random.Random(2009)
    w, y0, y1, h = 6.4, -6.0, 9.0, 3.7
    _shell(coll, w, y0, y1, h, _m("nf", "#A9A59B", pattern="concrete", rough=0.3, contrast=0.2), _m("nb", "#EFEDE8", pattern="bricks", scale=1.0, rough=0.95, contrast=0.12), _m("nc", "#1F1B18", rough=0.95))
    blue = _m("nblue", "#1766C4", rough=0.45)
    wht, al = _m("nwht", "#E9E8E4", pattern="plaster", rough=0.8, contrast=0.12), _m("alu", "#C4C8CC", metallic=0.8, rough=0.3)
    # worn brick: patches where the white paint has gone, right wall and back
    for k in range(150):
        z, y = 0.08 + rnd.randint(0, 43) * 0.082, rnd.uniform(-5.5, 8.8)
        box(f"br{k}", (0.006, 0.2, 0.066), (w / 2 - 0.004, y, z), ["#A5523B", "#8E4632", "#C7765A", "#D9CFC4", "#7E8F7A"][k % 5], bevel=0, outline=0, coll=coll)
    # timber joists, main beams, twin rows of fluorescent battens, sprinkler pipe
    _many(coll, "joist", [((w, 0.07, 0.26), (0, y0 + 0.2 + k * 0.36, h - 0.13), 0) for k in range(42)], _m("njo", "#4A3E34", pattern="wood", scale=1.2, rough=0.95, contrast=0.3))
    _many(coll, "cross", [((0.05, 0.36, 0.1), (rnd.uniform(-2.8, 2.8), y0 + 0.4 + k * 0.36, h - 0.16), rnd.choice((0.6, -0.6))) for k in range(40)], _m("njo2", "#3A3029", rough=0.95))
    for x in (1.35,):
        box(f"bm{x}", (0.3, y1 - y0, 0.34), (x, (y0 + y1) / 2, h - 0.42), None, mat=wht, bevel=0.008, outline=0.004, coll=coll)
    tb = _m("ntube", "#F2F8FF", emission=6.5)
    for k in range(13):
        for q, x in enumerate((-1.55, -0.2, 2.25)):
            y = -5.2 + k * 1.1 + 0.3 * q
            box(f"fh{k}{q}", (1.1, 0.16, 0.05), (x, y, h - 0.4), "#D9DAD7", bevel=0.005, outline=0.002, coll=coll)
            cylinder(f"ft{k}{q}", 0.022, 1.04, (x, y, h - 0.44), None, mat=tb, rot=(0, HP, 0), outline=0, coll=coll, verts=10).visible_shadow = False
    cylinder("spr", 0.05, 14, (0.75, 1.5, h - 0.36), "#33302C", rot=(HP, 0, 0), outline=0.002, coll=coll)
    for k in range(6):
        cylinder(f"sph{k}", 0.02, 0.12, (0.75, -4 + k * 2.2, h - 0.45), None, mat=al, outline=0, coll=coll, verts=8)
        cylinder(f"spc{k}", 0.066, 0.1, (0.75, -3.2 + k * 2.2, h - 0.36), "#5B544C", rot=(HP, 0, 0), outline=0.001, coll=coll)
    # square-to-round white columns with the blue band
    for k, y in enumerate((0.9, 4.1, 7.2)):
        cylinder(f"co{k}", 0.145, h - 0.5, (1.35, y, (h - 0.5) / 2), None, mat=wht, outline=0.004, coll=coll, verts=8)
        box(f"cap{k}", (0.36, 0.36, 0.42), (1.35, y, h - 0.78), None, mat=wht, bevel=0.03, outline=0.004, coll=coll)
        cylinder(f"bnd{k}", 0.151, 0.1, (1.35, y, 1.15), None, mat=_m("nband", "#17308C", rough=0.5), outline=0.001, coll=coll, verts=8)
        box(f"bas{k}", (0.36, 0.36, 0.1), (1.35, y, 0.05), None, mat=wht, bevel=0.01, outline=0.003, coll=coll)
    # folded blue walls: the long one on the left, a second volume deep in the room
    _folded(coll, "fw1", -w / 2 + 0.45, -6, 4.2, h - 0.35, 1, 5, blue, 1.5)
    _folded(coll, "fw2", -w / 2 + 0.6, 4.3, 9.0, 3.2, 1, 12, blue, 1.8)
    _seg(coll, "bp1", (-2.7, 1.5, 2.95), (-1.9, 1.5, 2.95), 0.07, _m("npipe", "#33302C", rough=0.6))
    _seg(coll, "bp2", (-1.9, 1.5, 2.95), (-1.65, 0.8, 2.6), 0.07, _m("npipe", "#33302C", rough=0.6))
    # poured steps and the boulders, split slabs and beach pebbles
    for k in range(4):
        box(f"stp{k}", (1.0, 0.34, 0.14 * (4 - k)), (-1.95, 0.1 + 0.34 * k + 0.4, 0.07 * (4 - k)), None, mat=_m("nf2", "#B5B0A4", pattern="concrete", rough=0.6, contrast=0.2), bevel=0.02, outline=0.003, coll=coll) if False else None
    for k, (x, y, z, a, b, c, col, sm) in enumerate(((2.35, 0.1, 0.55, 0.62, 0.6, 0.78, "#6B665B", 0), (2.55, 1.35, 0.35, 0.5, 0.45, 0.45, "#5F6664", 0), (1.95, 2.2, 0.4, 0.55, 0.5, 0.5, "#57605C", 0), (2.75, 2.9, 0.4, 0.45, 0.45, 0.52, "#5B5E60", 0), (1.7, 0.75, 0.2, 0.42, 0.36, 0.26, "#7E7A6E", 0), (2.0, -1.05, 0.2, 0.42, 0.34, 0.26, "#6E7276", 1), (2.6, -1.35, 0.3, 0.34, 0.34, 0.4, "#D9D2BF", 1), (1.75, -1.7, 0.12, 0.24, 0.2, 0.15, "#DDD6C4", 1), (2.15, -2.3, 0.16, 0.3, 0.24, 0.2, "#8A8D8C", 1),
                                                                   (-1.55, 1.75, 0.42, 0.8, 0.62, 0.52, "#857E70", 0), (-0.95, 2.45, 0.3, 0.42, 0.42, 0.36, "#7A766B", 0), (-1.55, 2.75, 0.25, 0.45, 0.4, 0.3, "#8E8879", 0), (2.75, 4.6, 0.45, 0.5, 0.6, 0.6, "#5F6664", 0), (2.6, 6.1, 0.3, 0.45, 0.5, 0.4, "#7E7A6E", 0), (-1.9, 3.9, 0.35, 0.5, 0.45, 0.45, "#6B665B", 0))):
        _rock(coll, f"rk{k}", (x, y, z), (a, b, c), 30 + k, col, bool(sm), rnd.uniform(0, 3))
    for k in range(17):  # split slabs tumbled round the middle boulder
        a = k * 0.62
        q = _rock(coll, f"sl{k}", (-1.5 + 1.0 * math.cos(a) * rnd.uniform(0.8, 1.15), 1.95 + 0.95 * math.sin(a) * rnd.uniform(0.8, 1.1), 0.09), (rnd.uniform(0.16, 0.28), rnd.uniform(0.12, 0.2), rnd.uniform(0.07, 0.13)), 60 + k, ["#857E70", "#7A766B", "#6B665B"][k % 3], yaw=rnd.uniform(0, 3))
    for k in range(26):  # pebbles, some blue-grey
        x = rnd.uniform(1.6, 3.0)
        _rock(coll, f"pb{k}", (x, rnd.uniform(-3.2, 5.4), 0.05), (rnd.uniform(0.05, 0.12), rnd.uniform(0.05, 0.1), rnd.uniform(0.04, 0.07)), 90 + k, ["#9DB2BE", "#D9D2BF", "#8A8D8C", "#6E8794"][k % 4], True)
    # hexagonal steel plinths with glass caps, Arenas on and in them
    for k, (x, y, z, v) in enumerate(((0.62, 4.6, 0.62, "black"), (0.18, 4.85, 0.86, "grey"), (0.36, 4.3, 0.46, "red"), (0.8, 5.15, 0.74, "white"), (-0.35, 5.25, 0.55, "blue"))):
        cylinder(f"hx{k}", 0.235, z, (x, y, z / 2), None, mat=al, outline=0.003, coll=coll, verts=6)
        cylinder(f"hg{k}", 0.225, 0.26, (x, y, z + 0.13), None, mat=_glass_mat(), outline=0.001, coll=coll, verts=6)
        A.single(coll, f"hs{k}", v, (x, y - 0.03, z + 0.002), (0, 0, 60 - k * 25), 1.05)
    for k, (v, x, y, z, yaw) in enumerate((("black", -1.4, 1.62, 0.83, 40), ("grey", 1.98, 0.7, 0.0, -55), ("white", 1.72, 0.72, 0.4, -60), ("red", 1.95, 2.05, 0.8, -40))):
        if z:
            A.pair(coll, f"rs{k}", v, (x, y, z), yaw=yaw, k=1.05)
    # white tube rails with the clothes: black, magenta, red, bone
    wt = _m("nrail", "#F7F7F5", rough=0.35)
    for k, (x, y, L) in enumerate(((-0.55, 7.4, 2.1), (2.15, 7.9, 1.4))):
        _many(coll, f"wr{k}", [((L, 0.035, 0.035), (x, y, 1.85), 0)] + [((0.035, 0.035, 1.85), (x + s * L / 2, y, 0.92), 0) for s in (-1, 1)] + [((0.035, 0.6, 0.035), (x + s * L / 2, y, 0.02), 0) for s in (-1, 1)], wt)
        for q in range(int(L / 0.13)):
            _garment(coll, f"ng{k}{q}", x - L / 2 + 0.1 + q * 0.13, y, 1.82, 78, ["#17171A", "#A01C6E", "#17171A", "#C8324A", "#E9E5DA", "#17171A", "#5A2A6E", "#8E1D22"][(q * 3 + k) % 8], L=0.6 + 0.14 * (q % 3))
    for k, (x, y, c) in enumerate(((-1.75, 6.2, "#17171A"), (-1.15, 6.5, "#A01C6E"))):  # dress forms
        cylinder(f"df{k}", 0.015, 0.85, (x, y, 0.42), None, mat=wt, outline=0, coll=coll, verts=8)
        cylinder(f"dfb{k}", 0.13, 0.02, (x, y, 0.01), None, mat=wt, outline=0.001, coll=coll)
        capsule(f"dft{k}", 0.155, 0.75, (x, y, 1.15), c, outline=0.003, coll=coll, r2=0.13)
        sphere(f"dfn{k}", 0.055, (x, y, 1.6), (1, 1, 1.3), "#F1EEE4", outline=0.002, coll=coll, segs=14)
    # black whale-tail sculpture by the far column, bench, cash desk, visitors
    for k in range(9):
        t = k / 8
        sphere(f"wh{k}", 0.17 * (1 - 0.7 * t) + 0.03, (2.15 + 0.35 * t ** 2, 5.35, 0.2 + 1.25 * t), (1, 0.7, 1.3), "#1D1E20", outline=0.002, coll=coll, segs=16)
    for s in (-1, 1):
        sphere(f"wf{s}", 0.2, (2.5 + s * 0.17, 5.35, 1.52), (1.3, 0.35, 0.4), "#1D1E20", outline=0.002, coll=coll, segs=16).rotation_euler = (0, -s * 0.5, 0)
    box("dsk", (1.3, 0.5, 0.95), (-2.0, 8.4, 0.475), None, mat=al, bevel=0.01, outline=0.004, coll=coll)
    _guy(coll, "v1", 0.9, 3.55, 25, 131, "#23262B", shoes=False)
    _guy(coll, "v2", -0.55, 3.9, -30, 142, "#C9B48E")
    _guy(coll, "v3", -1.9, 7.9, 0, 153, "#17171A", prop="busy")
    lights(sky="#EAF1F8", ambient=0.42, sun_color="#FFFFFF", sun_energy=0.12, sun_angle=(48, 0, 30), fill=False)
    area_light("top", (0, 1.0, h - 0.55), energy=190, size=4.2, color="#F4F9FF", rot=(0, 0, 0))
    area_light("top2", (0, 5.8, h - 0.55), energy=170, size=4.2, color="#F4F9FF", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -5.4, 2.6), energy=250, size=3.4, color="#FFF8EE", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.1, 3.0, 0), "rocks": (-0.5, 1.0, 20), "rocks_r": (0.85, 0.3, -25), "browse": (0.35, 3.6, 0), "browse2": (-0.5, 4.6, 0), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"rock": (-1.4, 1.62, 0.95), "wall": (-2.3, 0.5, 1.7), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.6, 1.75), "target": (0, 2.2, 1.45)}}


# ================================================================ 4. the court, empty arena at night
def _hoop(coll, n, y, s):
    """Backboard, rim, net, padded post and arm; s = which way it faces (-1 toward the camera)."""
    al, blk = _m("alu", "#C4C8CC", metallic=0.8, rough=0.35), _m("blk", "#17171A", rough=0.35)
    by = y
    box(n + "bb", (1.83, 0.035, 1.07), (0, by, 3.42), None, mat=_m("bbg", "#DDE9F2", rough=0.1), bevel=0.004, outline=0.004, coll=coll)
    wh, od = _m("bbl", "#FFFFFF", emission=0.4), _m("rim", "#E0561E", rough=0.3)
    f = by + s * 0.022
    _many(coll, n + "ln", [((1.8, 0.006, 0.05), (0, f, 3.42 + q * 0.51), 0) for q in (-1, 1)] + [((0.05, 0.006, 1.04), (q * 0.89, f, 3.42), 0) for q in (-1, 1)] + [((0.61, 0.006, 0.05), (0, f, 3.05 + q), 0) for q in (0.0, 0.45)] + [((0.05, 0.006, 0.45), (q * 0.28, f, 3.27), 0) for q in (-1, 1)], wh)
    box(n + "pd", (1.86, 0.06, 0.08), (0, by, 2.88), None, mat=_m("padn", NAVY, rough=0.5), bevel=0.02, outline=0.002, coll=coll)
    rc = by + s * 0.38
    torus(n + "rm", 0.23, 0.011, (0, rc, 3.05), None, mat=od, outline=0.002, coll=coll, major_seg=36, minor_seg=8)
    box(n + "rb", (0.2, 0.17, 0.06), (0, by + s * 0.09, 3.04), None, mat=od, bevel=0.006, outline=0.002, coll=coll)
    net = _m("net", "#F7F5EE", rough=0.9)
    for k in range(12):
        for r_ in range(3):
            a0, a1 = (k + 0.5 * r_) * math.pi / 6, (k + 0.5 * r_ + 0.5) * math.pi / 6
            ra, rb = (0.225, 0.18, 0.145, 0.125)[r_], (0.225, 0.18, 0.145, 0.125)[r_ + 1]
            for a1_ in (a1, 2 * a0 - a1):
                _seg(coll, f"{n}n{k}{r_}{a1_:.2f}", (ra * math.cos(a0), rc + ra * math.sin(a0), 3.04 - r_ * 0.14), (rb * math.cos(a1_), rc + rb * math.sin(a1_), 2.9 - r_ * 0.14), 0.004, net)
    _seg(coll, n + "a1", (0, by - s * 0.05, 3.4), (0, by - s * 1.5, 2.2), 0.09, blk)
    _seg(coll, n + "a2", (0, by - s * 0.05, 3.1), (0, by - s * 1.5, 1.6), 0.05, blk)
    box(n + "bs", (1.1, 1.7, 1.0), (0, by - s * 2.1, 0.55), None, mat=_m("padn", NAVY, rough=0.5), bevel=0.08, outline=0.005, coll=coll)
    box(n + "bp", (0.5, 0.35, 1.75), (0, by - s * 1.42, 0.92), None, mat=_m("padr", RED, rough=0.5), bevel=0.08, outline=0.005, coll=coll)
    _pic(coll, n + "bt", "game", 0.9, 0.4, (0, by - s * 1.24, 0.6) if False else (0, by - s * 1.24, 1.2), rot=(HP, 0, 0 if s < 0 else math.pi)) if False else None
    box(n + "sc", (0.55, 0.12, 0.3), (0, by, 4.12), None, mat=blk, bevel=0.01, outline=0.002, coll=coll)
    for q, (d_, px) in enumerate((("2", -0.1), ("4", 0.1))):  # shot clock, 24
        on = {"2": "abged", "4": "fgbc"}[d_]
        for s_, (qx, qz, hz) in {"a": (0, 0.1, 1), "g": (0, 0, 1), "d": (0, -0.1, 1), "f": (-0.05, 0.05, 0), "b": (0.05, 0.05, 0), "e": (-0.05, -0.05, 0), "c": (0.05, -0.05, 0)}.items():
            if s_ in on:
                box(f"{n}sg{q}{s_}", (0.085 if hz else 0.02, 0.006, 0.02 if hz else 0.085), (px + qx, by + s * 0.065, 4.12 + qz), None, mat=_m("led", "#FF3B2E", emission=6), bevel=0, outline=0, coll=coll)


def ar_court(coll, opts):
    rnd = random.Random(24)
    X, y0, y1, H = 9.5, -9.0, 9.0, 9.5
    plane("floor", 30, 34, (0, 0, -0.004), mat=_m("cbase", "#24262C", pattern="concrete", rough=0.5), coll=coll)
    hoop_y = 4.4
    f = _pic(coll, "court", "floor", 9.6, 18.05, (0, hoop_y - 7.4, 0.002), rot=(0, 0, 0))
    b = f.data.materials[0].node_tree.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = 0.16
    blk, al = _m("blk", "#17171A", rough=0.35), _m("alu", "#C4C8CC", metallic=0.8, rough=0.35)
    _hoop(coll, "hp", hoop_y, -1)
    # lower bowl on three sides: concrete tiers, folded seats, aisle steps with lights, a few people packing up
    tiers, seats, seats2, rails = [], [], [], []
    def bank(cx, cy, L, yaw, rows, z0=0.35):
        c, s = math.cos(yaw), math.sin(yaw)
        def T(u, v, z):
            return (cx + u * c - v * s, cy + u * s + v * c, z)
        for r_ in range(rows):
            v, z = r_ * 0.62, z0 + r_ * 0.3
            tiers.append(((L, 0.64, z), T(0, v + 0.3, z / 2), yaw))
            n = int(L / 0.52)
            for k in range(n):
                u = (k - (n - 1) / 2) * 0.52
                if abs((u + 100) % 4.16 - 2.08) < 0.4:
                    continue
                lst = seats2 if (r_ * 3 + k) % 17 == 0 else seats
                lst.append(((0.44, 0.07, 0.4), T(u, v + 0.38, z + 0.42), yaw))
                lst.append(((0.42, 0.1, 0.34), T(u, v + 0.27, z + 0.38), yaw))
                rails.append(((0.04, 0.3, 0.05), T(u + 0.25, v + 0.25, z + 0.5), yaw))
    bank(0, 7.9, 17, 0, 12)
    bank(-6.0, 0.0, 17, HP, 11)
    bank(6.0, 0.0, 17, -HP, 11)
    _many(coll, "tiers", tiers, _m("tier", "#3B3E45", pattern="concrete", rough=0.9))
    _many(coll, "seats", seats, _m("seatn", "#1E3E7E", rough=0.5))
    _many(coll, "seats2", seats2, _m("seatr", "#B02A30", rough=0.5))
    _many(coll, "arms", rails, _m("blk", "#17171A", rough=0.35))
    for k in range(4):  # aisle lights
        for r_ in range(11):
            box(f"al{k}{r_}", (0.3, 0.02, 0.02), (-6.24 + k * 4.16, 7.9 + r_ * 0.62, 0.37 + r_ * 0.3), None, mat=_m("aisle", "#FFD98A", emission=5), bevel=0, outline=0, coll=coll)
    # ribbon boards, upper deck in the dark, suites with lit windows
    for (x, y, L, rot) in ((0, 15.2, 18, 0), (-12.7, 1, 18, HP), (12.7, 1, 18, -HP)):
        for q in range(2):
            u = (q - 0.5) * L / 2
            _pic(coll, f"rib{x}{q}", "ribbon", L / 2, 0.45, (x + u * math.cos(rot), y + u * math.sin(rot), 4.35), rot=(HP, 0, rot), emission=2.6)
        _many(coll, f"sui{x}", [((0.9, 0.05, 0.6), (x + (k - 8) * 1.05 * math.cos(rot) + 0.4 * math.sin(rot), y + (k - 8) * 1.05 * math.sin(rot) + 0.4 * math.cos(rot), 5.25), rot) for k in range(17) if k % 4 != 1], _m("suite", "#FFCF87", emission=1.5))
    _pic(coll, "ub", "crowd", 0.1, 0.1, (0, 0, -9))
    for (x, y, r_) in ((0, 16.5, 0), (-14, 0, HP), (14, 0, -HP)):
        plane(f"dk{x}", 32, 7, (x, y, 8.5), (HP - 0.45, 0, r_), mat=_m("deck", "#15171D", rough=0.95), coll=coll)
    # scoreboard cube over centre, banners, roof trusses with lamps
    cy = 0.8
    box("cube", (3.1, 3.1, 1.95), (0, cy, 6.35), None, mat=blk, bevel=0.03, outline=0.008, coll=coll)
    for k in range(4):
        a = k * HP
        _pic(coll, f"cb{k}", "board", 2.85, 1.75, (1.56 * math.sin(a), cy - 1.56 * math.cos(a), 6.35), rot=(HP, 0, a), emission=2.0)
    torus("cbr", 1.75, 0.1, (0, cy, 5.2), None, mat=_m("ringl", "#7FB6FF", emission=3), outline=0, coll=coll, major_seg=48, minor_seg=8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _seg(coll, f"cbs{sx}{sy}", (sx * 1.2, cy + sy * 1.2, 7.3), (sx * 1.2, cy + sy * 1.2, H), 0.02, al)
    tr = []
    for k in range(6):
        y = -5 + k * 3.6
        tr += [((26, 0.1, 0.1), (0, y, H - 0.2), 0), ((26, 0.1, 0.1), (0, y, H - 0.8), 0)] + [((0.06, 0.06, 0.62), (-12 + q * 1.0, y, H - 0.5), 0) for q in range(25)]
    _many(coll, "truss", tr, _m("truss", "#3A3E46", metallic=0.5, rough=0.5))
    lm = _m("hlamp", "#FFFFFF", emission=22.0)
    for k in range(6):
        for q in range(7):
            x, y = -6 + q * 2.0, -5 + k * 3.6
            cylinder(f"lh{k}{q}", 0.2, 0.26, (x, y, H - 1.0), None, mat=blk, outline=0, coll=coll, verts=14)
            cylinder(f"ll{k}{q}", 0.16, 0.02, (x, y, H - 1.14), None, mat=lm, outline=0, coll=coll, verts=14).visible_shadow = False
    for k in range(7):
        x = -4.8 + k * 1.6
        box(f"bn{k}", (0.95, 0.02, 1.5), (x, 10.5, 7.2), [NAVY, RED, CREAM][k % 3], bevel=0.004, outline=0.004, coll=coll)
        _pic(coll, f"bnn{k}", f"num{[1, 0, 2, 4, 3, 5, 7][k]}", 0.7, 0.7, (x, 10.48, 7.3))
    # courtside: baseline LED boards, scorer's table, padded chairs, coolers, towels, ball racks, mops
    for s in (-1, 1):
        x = s * 2.75
        box(f"led{s}", (3.0, 0.16, 0.75), (x, hoop_y + 0.95, 0.38), None, mat=blk, bevel=0.02, outline=0.004, coll=coll)
        _pic(coll, f"ledp{s}", "ribbon", 2.9, 0.62, (x, hoop_y + 0.865, 0.4), emission=2.2)
    for k in range(9):  # bench chairs down the left sideline
        y = -3.0 + k * 0.72
        c = _m("chr", "#7E1C22", pattern="leather", rough=0.45)
        box(f"ch{k}", (0.46, 0.5, 0.09), (-3.55, y, 0.46), None, mat=c, bevel=0.03, outline=0.003, coll=coll)
        box(f"chb{k}", (0.09, 0.5, 0.52), (-3.78, y, 0.78), None, mat=c, bevel=0.03, outline=0.003, coll=coll, rot=(0, -0.12, 0))
        _many(coll, f"chl{k}", [((0.03, 0.03, 0.44), (-3.55 + sx * 0.19, y + sy * 0.2, 0.22), 0) for sx in (-1, 1) for sy in (-1, 1)], al)
        if k % 2:
            box(f"tw{k}", (0.12, 0.3, 0.4), (-3.76, y, 0.93), None, mat=_m("twl0", "#F7F5EE", pattern="fleece", rough=0.95), bevel=0.04, outline=0.002, coll=coll)
        else:
            cylinder(f"wb{k}", 0.035, 0.2, (-3.3, y + 0.2, 0.1), "#3B8ED0", outline=0.001, coll=coll, verts=12)
    box("sct", (0.75, 4.6, 0.8), (3.75, 0.2, 0.4), None, mat=blk, bevel=0.02, outline=0.004, coll=coll)
    for k in range(2):
        _pic(coll, f"sctp{k}", "ribbon", 2.3, 0.6, (3.37, -0.95 + k * 2.3, 0.42), rot=(HP, 0, -HP), emission=2.0)
    for k in range(4):
        box(f"mon{k}", (0.03, 0.42, 0.28), (3.7, -1.5 + k * 1.1, 1.02), None, mat=blk, bevel=0.006, outline=0.002, coll=coll)
        _pic(coll, f"monp{k}", "tv", 0.4, 0.26, (3.72, -1.5 + k * 1.1, 1.02), rot=(HP, 0, HP), emission=1.3)
        box(f"pap{k}", (0.21, 0.3, 0.006), (3.6, -1.0 + k * 1.1, 0.805), "#F7F5EE", bevel=0, outline=0, coll=coll, rot=(0, 0, 0.2 * k))
    for s, y in ((-1, 2.7), (1, 3.0)):
        rx = s * 2.5
        _many(coll, f"brk{s}", [((0.03, 0.03, 1.05), (rx + sx * 0.6, y + sy * 0.16, 0.6), 0) for sx in (-1, 1) for sy in (-1, 1)] + [((1.2, 0.025, 0.025), (rx, y + sy * 0.12, z), 0) for sy in (-1, 1) for z in (0.3, 0.68, 1.06)], al)
        for q in range(3):
            for k in range(4):
                _ball(coll, f"bb{s}{q}{k}", (rx - 0.4 + k * 0.265, y, 0.43 + q * 0.38), 0.12, (rnd.uniform(0, 3), rnd.uniform(0, 3), 0))
    for k, (x, y) in enumerate(((1.35, 1.7), (-1.5, 2.1), (0.5, 3.0), (-0.85, 0.65), (1.9, 0.4), (-2.3, -0.4))):
        _ball(coll, f"lb{k}", (x, y, 0.121), 0.12, (rnd.uniform(0, 3), rnd.uniform(0, 3), 0))
    # the pair on a clear stand at the elbow of the key, under its own light
    px, py = -1.25, 0.95
    if opts.get("rack") != "nostand":
        cylinder("ped", 0.27, 0.92, (px, py, 0.46), None, mat=_m("pedw", "#F4F2EC", rough=0.25), outline=0.004, coll=coll, verts=40)
        torus("pedr", 0.27, 0.012, (px, py, 0.9), None, mat=_m("ringl", "#7FB6FF", emission=3), outline=0, coll=coll, major_seg=40, minor_seg=6)
        A.single(coll, "hero", "grey", (px, py + 0.02, 0.92), (0, 0, 78), 1.6)
        _spot(coll, "peds", (px - 0.4, py - 2.2, 4.2), (px, py, 1.0), energy=260, color=(1, 0.98, 0.94), size_deg=16)
    # night crew: one with a wide mop, one stacking chairs, two up in the seats
    m1 = _guy(coll, "mop", 2.0, 1.75, -110, 201, "#17171A", prop="busy", hat=NAVY)
    _seg(coll, "mps", (1.72, 1.65, 1.15), (1.1, 1.55, 0.06), 0.014, _m("mopw", "#C69A63", rough=0.6))
    box("mph", (0.14, 1.1, 0.07), (1.05, 1.54, 0.045), None, mat=_m("mopb", "#E9E5DA", pattern="fleece", rough=0.95), bevel=0.02, outline=0.002, coll=coll)
    _guy(coll, "crew", -3.0, 2.3, 60, 212, RED)
    for k, (x, r_) in enumerate(((-3.6, 3), (2.9, 5), (4.4, 2))):
        s = _guy(coll, f"up{k}", x, 7.9 + r_ * 0.62 + 0.2, 0, 220 + k, COLS[k * 3], seated=True)
        s.location.z = 0.35 + r_ * 0.3
    lights(sky="#BFD0EA", ambient=0.22, sun_color="#FFFFFF", sun_energy=0.05, sun_angle=(45, 0, 0), fill=False)
    area_light("key", (0, 0.5, H - 1.3), energy=1500, size=7.0, color="#FFF8EC", rot=(0, 0, 0))
    area_light("bowl", (0, 9.5, H - 1.0), energy=420, size=8.0, color="#BFD4FF", rot=(0, 0, 0))
    area_light("front_soft", (0.4, -6.0, 3.0), energy=360, size=3.6, color="#FFF6EA", rot=(R(70), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0, 2.6, 0), "stand": (-0.45, 0.7, 25), "shooter": (1.1, 0.9, 160), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "run_l": (-2.6, 1.2, 90), "run_r": (2.4, 0.9, -90), "entrance": (0, -4.0, 0)},
            "surfaces": {"rings": (px + 0.1, py - 0.05, 1.05), "hoop": (0, hoop_y - 0.3, 3.0), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.2, -6.4, 1.7), "target": (0, 2.0, 2.0)}}


# ================================================================ 5. the locker room
def ar_locker(coll, opts):
    rnd = random.Random(30)
    w, y0, y1, h = 6.0, -5.8, 4.4, 3.2
    wal, wald = _m("lwal", "#7A5232", pattern="wood", scale=1.3, rough=0.4, contrast=0.3), _m("lwald", "#4A3020", pattern="wood", scale=1.3, rough=0.45, contrast=0.3)
    blk, al = _m("blk", "#17171A", rough=0.35), _m("alu", "#C4C8CC", metallic=0.8, rough=0.35)
    _shell(coll, w, y0, y1, h, _m("lcar", "#2C3038", pattern="fleece", rough=0.98, contrast=0.2), _m("lw", "#20242C", pattern="plaster", rough=0.9, contrast=0.06), _m("lc", "#15171B", rough=0.95))
    yb = y1 - 0.04
    # carpet: gold border and the ball in the middle
    _many(coll, "cbd", [((w - 1.9, 0.07, 0.004), (0, y, 0.003), 0) for y in (-4.6, 3.1)] + [((0.07, 7.7, 0.004), (s * (w / 2 - 0.95), -0.75, 0.003), 0) for s in (-1, 1)], _m("gold", GOLD, rough=0.4))
    _pic(coll, "rug", "rug", 2.3, 2.3, (0, 0.55, 0.005), rot=(0, 0, 0))
    # oval light in a stepped ceiling, downlights
    for k, (a, b, z) in enumerate(((2.35, 3.7, h - 0.03), (1.75, 3.0, h - 0.08))):
        o = torus(f"ov{k}", 1.0, 0.022, (0, -0.6, z), None, mat=_m("lglow", "#FFF3DA", emission=6), outline=0, coll=coll, major_seg=72, minor_seg=6)
        o.scale = (a * 0.95, b * 0.95, 1.4)
        c = cylinder(f"ovc{k}", 1.0, 0.03, (0, -0.6, z + 0.012), ["#23272F", "#2E333D"][k], outline=0, coll=coll, verts=72)
        c.scale = (a * 0.93, b * 0.93, 1)
    _pic(coll, "cball", "rug", 1.5, 1.5, (0, -0.2, h - 0.105), rot=(math.pi, 0, 0), emission=0.5)
    # lockers: open walnut bays with a lit shelf, jersey, shorts, towel, shoes, bag, name plate, stool in front
    JC = [RED, NAVY, CREAM]
    VAR = ["black", "grey", "red", "blue", "white"]
    def bay(n, x, y, yaw, k):
        r = _root(coll, n, (x, y, 0), yaw)
        W, D, HH = 0.92, 0.62, 2.35
        ps = [_many(coll, n + "c", [((0.05, D, HH), (s * W / 2, -D / 2, HH / 2), 0) for s in (-1, 1)] + [((W, 0.03, HH), (0, -0.02, HH / 2), 0), ((W + 0.05, D, 0.06), (0, -D / 2, HH), 0), ((W, D, 0.05), (0, -D / 2, 1.88), 0), ((W, D + 0.04, 0.4), (0, -D / 2 - 0.02, 0.22), 0)], wal),
              _many(coll, n + "d", [((W * 0.94, 0.02, 0.32), (0, -D - 0.045, 0.22), 0), ((W, 0.05, 0.03), (0, -D - 0.02, 0.44), 0)], wald),
              box(n + "l", (W - 0.1, 0.02, 0.015), (0, -D + 0.06, 1.848), None, mat=_m("lglow", "#FFF3DA", emission=6), bevel=0, outline=0, coll=coll), box(n + "l2", (W - 0.1, 0.02, 0.015), (0, -D + 0.06, 2.312), None, mat=_m("lglow", "#FFF3DA", emission=6), bevel=0, outline=0, coll=coll),
              cylinder(n + "k", 0.02, 0.05, (0, -D - 0.07, 0.24), None, mat=al, rot=(HP, 0, 0), outline=0, coll=coll, verts=12), _pic(coll, n + "n", f"num{k % 9}", 0.24, 0.24, (0, -D - 0.035, 2.2) if False else (0.29, -0.04, 1.6)),
              cylinder(n + "r", 0.012, W - 0.06, (0, -D * 0.5, 1.8), None, mat=al, rot=(0, HP, 0), outline=0, coll=coll, verts=10)]
        ps.append(_garment(coll, n + "j", -0.2, -D * 0.5, 1.76, 0, JC[k % 3], L=0.68, w=0.42, sleeves=False, img=f"num{k % 9}"))
        ps.append(_garment(coll, n + "w", 0.16, -D * 0.42, 1.76, 62, ["#23262B", "#5A6B7E", NAVY][k % 3], L=0.72, w=0.42))
        ps.append(A.pair(coll, n + "s1", VAR[k % 5], (-0.2, -D * 0.55, 0.45), yaw=[24, -20, 65][k % 3], k=1.05))
        ps.append(A.pair(coll, n + "s2", VAR[(k * 2 + 1) % 5], (0.16, -D * 0.5, 1.905), yaw=[-62, 58, 20][k % 3], k=1.0, gap=0.075))
        if k % 2:
            ps.append(box(n + "b", (0.34, 0.26, 0.24), (0.24, -D * 0.5, 0.56), None, mat=_m(f"lbag{k % 3}", ["#17171A", "#7E1C22", "#22314E"][k % 3], pattern="leather", rough=0.45), bevel=0.06, outline=0.003, coll=coll))
        else:
            ps.append(_ball(coll, n + "o", (0.26, -D * 0.5, 0.565), 0.12, (k, 0.4, 0)))
        ps += [box(f"{n}x{q}", (0.23, 0.3, 0.1), (-0.27, -D * 0.5, 1.96 + q * 0.102), ["#F3F2EE", "#17171A", "#E3A02C"][(k + q) % 3], bevel=0.004, outline=0.002, coll=coll) for q in range(2 + k % 2)]
        ps.append(box(n + "t", (0.05, 0.26, 0.55), (W / 2 - 0.07, -D + 0.16, 1.2), None, mat=_m("twl0", "#F7F5EE", pattern="fleece", rough=0.95), bevel=0.02, outline=0.002, coll=coll))
        ps += [cylinder(f"{n}p{q}", 0.02, 0.13, (0.02 + q * 0.055, -0.12, 0.51), ["#3B8ED0", "#F4F2EC", "#C8322B"][q], outline=0.001, coll=coll, verts=10) for q in range(3)]
        return _kit(coll, r, n, ps)
    k = 0
    for x in (-2.0, 2.0):
        bay(f"bk{x}", x, yb, 0, k)
        k += 1
    for s in (-1, 1):
        for q in range(7):
            bay(f"sd{s}{q}", s * (w / 2 - 0.02), 3.15 - q * 0.97, 90 if s < 0 else -90, k)
            k += 1
    # the wall in the middle: lit shelves with every colour, sign over it
    box("fw", (2.95, 0.1, 2.75), (0, yb - 0.02, 1.38), None, mat=wald, bevel=0.006, outline=0.004, coll=coll)
    for r_ in range(4):
        z = 0.32 + r_ * 0.5
        box(f"fs{r_}", (2.7, 0.34, 0.035), (0, yb - 0.22, z), None, mat=wal, bevel=0.004, outline=0.003, coll=coll)
        box(f"fg{r_}", (2.66, 0.012, 0.014), (0, yb - 0.385, z - 0.012), None, mat=_m("lglow", "#FFF3DA", emission=6), bevel=0, outline=0, coll=coll)
        for c_ in range(5):
            v = VAR[(c_ + r_ * 2) % 5]
            A.pair(coll, f"fp{r_}{c_}", v, (-1.08 + c_ * 0.54, yb - 0.2, z + 0.02), yaw=[62, -60, 24, 62, -24][(c_ + r_) % 5], k=1.08, gap=0.075)
    _pic(coll, "sgn", "home", 1.8, 0.36, (0, yb - 0.08, 2.55), emission=2.0)
    # island with two pairs, box and tissue, tape, laces; stools; whiteboard; TV; ice cooler; towel bin
    ix, iy = -1.35, 1.55
    box("isl", (0.75, 1.15, 0.62), (ix, iy, 0.31), None, mat=wal, bevel=0.012, outline=0.004, coll=coll)
    box("islt", (0.82, 1.22, 0.05), (ix, iy, 0.645), None, mat=_m("lmar", "#ECEAE4", pattern="marble" if False else "plaster", rough=0.15), bevel=0.008, outline=0.003, coll=coll)
    A.single(coll, "it1", "black", (ix + 0.05, iy - 0.28, 0.672), (0, 0, 78), 1.5)
    A.single(coll, "it2", "grey", (ix - 0.02, iy + 0.22, 0.672), (0, 0, 60), 1.5)
    _spot(coll, "its", (ix + 0.6, iy - 1.8, h - 0.25), (ix, iy, 0.75), energy=110, color=(1, 0.97, 0.92), size_deg=30)
    for q, (x, y, c) in enumerate(((1.55, 1.5, RED), (1.7, 0.35, NAVY), (-1.8, -0.1, RED), (1.7, -1.9, NAVY), (-1.8, -1.6, NAVY), (1.35, 2.5, RED))):
        cylinder(f"stl{q}", 0.2, 0.09, (x, y, 0.47), None, mat=_m(f"st{c}", c, pattern="leather", rough=0.4), outline=0.003, coll=coll, bevel=0.02)
        cylinder(f"stp{q}", 0.022, 0.42, (x, y, 0.22), None, mat=al, outline=0, coll=coll, verts=12)
        cylinder(f"stb{q}", 0.17, 0.02, (x, y, 0.012), None, mat=al, outline=0.001, coll=coll)
    wb = _root(coll, "wbr", (1.35, 3.1, 0), -14)
    _kit(coll, wb, "wbr", [box("wbb", (1.0, 0.03, 0.7), (0, 0, 1.45), "#D9DADB", bevel=0.006, outline=0.003, coll=coll), _pic(coll, "wbp", "plays", 0.94, 0.63, (0, -0.02, 1.45)), box("wbt", (0.9, 0.07, 0.02), (0, -0.04, 1.09), None, mat=al, bevel=0, outline=0.001, coll=coll)] + [_many(coll, "wbl", [((0.03, 0.03, 1.1), (s * 0.42, 0.01, 0.55), 0) for s in (-1, 1)] + [((0.04, 0.5, 0.03), (s * 0.42, 0.01, 0.02), 0) for s in (-1, 1)], al)] + [box(f"wbm{q}", (0.1, 0.018, 0.018), (-0.25 + q * 0.16, -0.04, 1.11), ["#A3262B", "#1B2F57", "#17171A"][q], bevel=0.003, outline=0, coll=coll) for q in range(3)])
    for s in (-1, 1):
        box(f"tv{s}", (0.06, 0.95, 0.58), (s * (w / 2 - 0.1), -4.6, 2.2), None, mat=blk, bevel=0.01, outline=0.003, coll=coll)
        _pic(coll, f"tvp{s}", "tv", 0.88, 0.52, (s * (w / 2 - 0.135), -4.6, 2.2), rot=(HP, 0, -s * HP), emission=1.3)
    box("ice", (0.75, 0.45, 0.42), (1.7, 1.0, 0.21) if False else (0.98, 3.35, 0.21), "#C8322B", bevel=0.03, outline=0.004, coll=coll)
    box("icel", (0.79, 0.49, 0.08), (0.98, 3.35, 0.45), "#F4F2EC", bevel=0.02, outline=0.003, coll=coll)
    _bottles(coll, "wt", 0.8, 3.27, 0.49, 6)
    cylinder("bin", 0.24, 0.62, (-1.05, 3.05, 0.31), None, mat=_m("mesh", "#6B7178", metallic=0.6, rough=0.4), outline=0.004, coll=coll, r2=0.27)
    for q in range(9):
        sphere(f"bt{q}", 0.12, (-1.05 + 0.13 * math.cos(q * 2.3), 3.05 + 0.13 * math.sin(q * 2.3), 0.63 + 0.03 * (q % 3)), (1.2, 1, 0.6), None, mat=_m("twl0", "#F7F5EE", pattern="fleece", rough=0.95), outline=0.002, coll=coll, segs=12)
    for q, (x, y) in enumerate(((-0.9, 2.25), (1.05, 1.25), (0.75, 2.75))):
        _ball(coll, f"fb{q}", (x, y, 0.121), 0.12, (q, 0.7, 0))
    for q, (x, y) in enumerate(((-1.1, 0.35), (1.3, -0.2), (1.25, 2.05))):  # towels, folded in stacks of two
        for z in range(2):
            box(f"dt{q}{z}", (0.42, 0.3, 0.05), (x, y, 0.03 + z * 0.05), None, mat=_m(f"twl{[0, 2][(q + z) % 2]}", ["#F7F5EE", "#A3262B"][(q + z) % 2], pattern="fleece", rough=0.95), bevel=0.022, outline=0.002, coll=coll, rot=(0, 0, q + z * 0.15))
    # players and staff getting ready
    p1 = _man(coll, "pl1", 1.7, 1.45 - 1.1, -70, 301, RED, seated=True)
    _guy(coll, "pl2", 1.75, 2.35, -60, 312, NAVY, shoes=False)
    _guy(coll, "eq", -1.95, 2.75, 40, 323, "#17171A", prop="busy", hat="#E3A02C")
    lights(sky="#E3E7EE", ambient=0.34, sun_color="#FFFFFF", sun_energy=0.05, sun_angle=(45, 0, 0), fill=False)
    area_light("top", (0, 0.4, h - 0.2), energy=165, size=4.0, color="#FFF6E6", rot=(0, 0, 0))
    area_light("wal", (0, 2.7, h - 0.25), energy=55, size=2.4, color="#FFEED2", rot=(R(28), 0, 0))
    area_light("front_soft", (0.3, -5.2, 2.5), energy=250, size=3.2, color="#FFF6EA", rot=(R(72), 0, 0))
    if opts.get("rack") == "shoe_low":
        _spot(coll, "low", (0.6, -3.0, 1.3), (0, -0.6, 0.2), energy=130, color=(1, 0.97, 0.92), size_deg=36)
    return {"marks": {"center": (0, -0.7, 0), "far": (0.0, 2.5, 0), "island": (-0.6, 1.3, 30), "locker": (0.8, 1.9, 120), "browse": (0.85, 2.6, 160), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"island": (ix, iy - 0.28, 0.8), "wall": (0, yb - 0.25, 1.4), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.2, 1.7), "target": (0, 1.6, 1.4)}}
