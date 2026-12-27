"""Five sets for the Rick Owens Geobasket video: an iron gym in the mid 2000s, a shoe workshop, the "Hollywood" show on
the terrace of the Palais de Tokyo (June 2024, from the show photos), the New York store on Howard Street (from
photos) and the Palais Royal arcade in Paris (from photos). Gym and workshop are own designs. No real brand marks."""
import math
import random

import bpy

import geo_shoe as G
import props as P
from ac_sets import _root, _scissors
from ar_sets import _bottles, _case, _garment, _many
from cdg_sets import _guy, _pic, _sheet, _sneak
from common import box, capsule, cylinder, plane, sphere, toon, torus
from gat_sets import _face, _kit, _point, _shell
from look import area_light, lights
from sets import _glass_mat, _seg, _spot, person

HP = math.pi / 2
R = math.radians
VAR = ["black", "white", "allblack"]


def _m(name, col, **k):
    return toon(col, name="gb_" + name, **k)


def cone(name, r, depth, loc=(0, 0, 0), color="#cccccc", rot=(0, 0, 0), coll=None, outline=0.006, mat=None, verts=24, r2=0.0):
    return cylinder(name, r, depth, loc, color, rot, verts=verts, r2=r2, outline=outline, coll=coll, mat=mat)


def _std():
    return _m("blk", "#17171A", rough=0.35), _m("steel", "#B9BEC4", metallic=0.9, rough=0.28)


def _wear(coll, root, n, variant, k=0.8, sx_=0.085):
    out = []
    for sx in (1, -1):
        o = G.build(f"{n}g{sx}", sx * sx_, coll, k=k, variant=variant)[0]
        o.location.y = 0.0
        o.rotation_euler = (0, 0, R(sx * 5))
        o.parent = root
        out.append(o)
    return out


def _bar(coll, n, loc, yaw, plates, L=2.0, tilt=0.0):
    """A loaded barbell; plates = list of (radius, colour) per side, inside out."""
    r = _root(coll, n, loc, yaw)
    blk, st = _std()
    ps = [cylinder(n + "b", 0.014, L, (0, 0, 0), None, mat=st, rot=(0, HP, 0), outline=0.001, coll=coll, verts=14)]
    for s in (-1, 1):
        ps.append(cylinder(f"{n}s{s}", 0.025, 0.36, (s * (L / 2 - 0.18), 0, 0), None, mat=st, rot=(0, HP, 0), outline=0.001, coll=coll, verts=16))
        x = L / 2 - 0.35
        for k, (rr, c) in enumerate(plates):
            ps.append(cylinder(f"{n}p{s}{k}", rr, 0.045, (s * (x + 0.03), 0, 0), None, mat=_m("pl" + c, c, rough=0.55), rot=(0, HP, 0), outline=0.003, coll=coll, bevel=0.01))
            ps.append(cylinder(f"{n}h{s}{k}", rr * 0.36, 0.052, (s * (x + 0.03), 0, 0), None, mat=st, rot=(0, HP, 0), outline=0, coll=coll))
            x += 0.052
    return _kit(coll, r, n, ps)


def _bell(coll, n, loc, yaw, size, col="#1D1D20"):
    """A hex dumbbell."""
    r = _root(coll, n, loc, yaw)
    ps = [cylinder(n + "g", 0.014, 0.14, (0, 0, 0), "#B9BEC4", rot=(0, HP, 0), outline=0, coll=coll, verts=10)]
    for s in (-1, 1):
        ps.append(cylinder(f"{n}h{s}", size, size * 1.35, (s * (0.05 + size * 0.68), 0, 0), None, mat=_m("bell" + col, col, rough=0.6), rot=(0, HP, 0), outline=0.002, coll=coll, verts=6))
    return _kit(coll, r, n, ps)


# ================================================================ 1. the gym
def gb_gym(coll, opts):
    rnd = random.Random(2005)
    w, y0, y1, h = 6.0, -6.0, 5.0, 3.5
    blk, st = _std()
    _shell(coll, w, y0, y1, h, _m("gf", "#232427", pattern="concrete", rough=0.7, contrast=0.3), _m("gw", "#CFCBC0", pattern="bricks", rough=0.9, contrast=0.12), _m("gc", "#3A3B3F", pattern="concrete", rough=0.95))
    # rubber tiles with coloured flecks, platform of pale planks for the big lifts
    _many(coll, "gj", [((w, 0.008, 0.002), (0, y0 + k, 0.002), 0) for k in range(12)] + [((0.008, 11, 0.002), (-3 + k, -0.5, 0.002), 0) for k in range(7)], _m("gjn", "#0E0E10", rough=0.9))
    for c, q in (("#7A8087", 260), ("#A3262B", 70)):
        _many(coll, "fl" + c, [((0.012, 0.01, 0.001), (rnd.uniform(-2.9, 2.9), rnd.uniform(-5.8, 4.8), 0.003), rnd.uniform(0, 3)) for _ in range(q)], _m("fleck" + c, c, rough=0.9))
    # walls: painted red band, mirrors on the left, windows high on the right
    for s in (-1, 1):
        box(f"gb{s}", (0.012, 11, 0.95), (s * (w / 2 - 0.004), -0.5, 0.475), None, mat=_m("gred", "#8E1D22", rough=0.6), bevel=0, outline=0, coll=coll)
        box(f"gbk{s}", (0.016, 11, 0.05), (s * (w / 2 - 0.005), -0.5, 0.97), None, mat=blk, bevel=0, outline=0, coll=coll)
    box("gbb", (w, 0.012, 0.95), (0, y1 - 0.004, 0.475), None, mat=_m("gred", "#8E1D22", rough=0.6), bevel=0, outline=0, coll=coll)
    for k in range(4):
        y = -3.6 + k * 1.55
        box(f"mir{k}", (0.012, 1.5, 1.75), (-w / 2 + 0.025, y, 1.75), None, mat=_m("mirror", "#C9D4DA", metallic=1.0, rough=0.04), bevel=0, outline=0.004, coll=coll)
        for z in (0.9, 2.6):
            box(f"mic{k}{z}", (0.02, 0.06, 0.04), (-w / 2 + 0.035, y, z), None, mat=st, bevel=0, outline=0, coll=coll)
    for k in range(3):
        y = -2.9 + k * 2.4
        _pic(coll, f"wn{k}", "street", 1.5, 1.0, (w / 2 - 0.02, y, 2.55), rot=(HP, 0, -HP), emission=1.0)
        _many(coll, f"wf{k}", [((0.05, 0.05, 1.05), (w / 2 - 0.03, y + q * 0.375, 2.55), 0) for q in range(-2, 3)] + [((0.05, 1.55, 0.05), (w / 2 - 0.03, y, 2.55 + q * 0.5), 0) for q in (-1, 0, 1)], blk)
        area_light(f"wl{k}", (w / 2 - 0.15, y, 2.5), energy=26, size=1.1, color="#E6F0FF", rot=(0, HP * 0.8, 0))
    # ceiling: duct, pipes, caged tubes, fans
    cylinder("gd", 0.22, 10.8, (1.9, -0.5, h - 0.3), None, mat=st, rot=(HP, 0, 0), outline=0.004, coll=coll)
    for k in range(9):
        torus(f"gdr{k}", 0.226, 0.013, (1.9, -5.2 + k * 1.2, h - 0.3), None, mat=st, rot=(HP, 0, 0), outline=0, coll=coll, major_seg=22, minor_seg=5)
    for k, (x, c) in enumerate(((-2.4, "#A3262B"), (-2.25, "#3B6EA8"), (-2.12, "#D9D6CC"))):
        cylinder(f"gp{k}", 0.04, 10.8, (x, -0.5, h - 0.14), c, rot=(HP, 0, 0), outline=0.002, coll=coll, verts=12)
    tb = _m("tube", "#FFFDF4", emission=6.0)
    for k in range(5):
        for x in (-1.2, 0.6):
            y = -4.4 + k * 2.0
            box(f"lb{k}{x}", (0.2, 1.3, 0.05), (x, y, h - 0.4), "#DADAD5", bevel=0.006, outline=0.002, coll=coll)
            for q in (-0.05, 0.05):
                cylinder(f"lt{k}{x}{q}", 0.017, 1.22, (x + q, y, h - 0.44), None, mat=tb, rot=(HP, 0, 0), outline=0, coll=coll, verts=10).visible_shadow = False
            for q in (-0.5, 0.5):
                _seg(coll, f"lc{k}{x}{q}", (x, y + q, h), (x, y + q, h - 0.38), 0.006, blk)
    # power rack at the back with a loaded bar, chalk, pull-up bar, platform
    rx, ry = 0.75, 3.7
    box("plt", (2.5, 1.9, 0.045), (rx, ry - 0.35, 0.022), None, mat=_m("plk", "#C49A63", pattern="planks", rough=0.4), bevel=0.004, outline=0.004, coll=coll)
    fr = [((0.075, 0.075, 2.5), (rx + sx * 0.58, ry + sy * 0.55, 1.25), 0) for sx in (-1, 1) for sy in (-1, 1)] + [((0.075, 1.1, 0.075), (rx + sx * 0.58, ry, z), 0) for sx in (-1, 1) for z in (0.06, 0.75, 2.46)] + [((1.16, 0.075, 0.075), (rx, ry + sy * 0.55, 2.46), 0) for sy in (-1, 1)]
    _many(coll, "rk", fr, _m("rack", "#A3262B", rough=0.4))
    _many(coll, "rkh", [((0.018, 0.004, 0.018), (rx + sx * 0.58, ry - 0.589, 0.2 + q * 0.09), 0) for sx in (-1, 1) for q in range(25)], blk)
    for sx in (-1, 1):
        box(f"jh{sx}", (0.05, 0.14, 0.07), (rx + sx * 0.58, ry - 0.64, 1.4), None, mat=blk, bevel=0.006, outline=0.002, coll=coll)
    cylinder("pu", 0.018, 1.16, (rx, ry - 0.55, 2.36), None, mat=st, rot=(0, HP, 0), outline=0.001, coll=coll, verts=12)
    _bar(coll, "bar1", (rx, ry - 0.67, 1.46), 0, [(0.225, "#A3262B"), (0.225, "#1D1D20"), (0.17, "#E3A02C"), (0.12, "#E9E5DA")], L=2.2)
    _bar(coll, "bar2", (rx - 0.05, ry - 1.12, 0.27), 0, [(0.225, "#2C5FA8"), (0.225, "#1D1D20")], L=2.1)
    for q in range(5):  # plate tree
        for s in (-1, 1):
            cylinder(f"pt{q}{s}", 0.225 - 0.025 * q, 0.05, (2.45 + s * 0.1, 3.2, 0.3 + q * 0.32), ["#A3262B", "#2C5FA8", "#E3A02C", "#2F7A52", "#1D1D20"][q], rot=(0, HP, 0), outline=0.003, coll=coll, bevel=0.01)
    cylinder("ptp", 0.03, 1.8, (2.45, 3.2, 0.9), None, mat=blk, outline=0.001, coll=coll)
    # dumbbell rack along the mirrors, three tiers
    dx = -2.45
    _many(coll, "dr", [((0.4, 3.7, 0.03), (dx - 0.03 + 0.05 * q, -1.4, 0.28 + (2 - q) * 0.32), 0) for q in range(3)] + [((0.06, 0.06, 1.0), (dx + 0.05, -3.2 + q * 1.8, 0.5), 0) for q in range(3)] + [((0.5, 0.06, 0.05), (dx, -3.2 + q * 1.8, 0.025), 0) for q in range(3)], blk)
    for q in range(3):
        for k in range(11):
            _bell(coll, f"db{q}{k}", (dx - 0.03 + 0.05 * q, -3.05 + k * 0.33, 0.3 + (2 - q) * 0.32 + 0.045 + 0.012 * q), 0, 0.045 + 0.012 * q + 0.001 * k)
    # benches, kettlebells, cable tower, heavy bag, wall ball, ropes, tyre
    for k, (x, y, yaw) in enumerate(((-1.25, 0.95, 8), (2.05, -1.6, -20))):
        b = _root(coll, f"bn{k}", (x, y, 0), yaw)
        _kit(coll, b, f"bn{k}", [box(f"bn{k}p", (0.3, 1.2, 0.09), (0, 0, 0.45), None, mat=_m("vinyl", "#17171A", pattern="leather", rough=0.4), bevel=0.03, outline=0.004, coll=coll), _many(coll, f"bn{k}l", [((0.06, 0.06, 0.4), (0, s * 0.45, 0.2), 0) for s in (-1, 1)] + [((0.5, 0.06, 0.05), (0, s * 0.45, 0.025), 0) for s in (-1, 1)] + [((0.06, 0.95, 0.06), (0, 0, 0.36), 0)], _m("rack", "#A3262B", rough=0.4))])
    for k in range(6):
        x, y, s = -1.95 + (k % 3) * 0.3, 1.95 + (k // 3) * 0.32, 0.085 + 0.012 * k
        sphere(f"kb{k}", s, (x, y, s * 0.92), (1, 1, 0.95), ["#1D1D20", "#A3262B", "#2C5FA8", "#E3A02C", "#2F7A52", "#1D1D20"][k], outline=0.003, coll=coll, segs=20)
        torus(f"kh{k}", s * 0.62, 0.014, (x, y, s * 2.0), "#1D1D20", rot=(HP, 0, 0.3 * k), outline=0.001, coll=coll, major_seg=20, minor_seg=8)
    cx, cy = -2.35, 3.6
    _many(coll, "cb", [((0.08, 0.08, 2.4), (cx + sx * 0.3, cy, 1.2), 0) for sx in (-1, 1)] + [((0.68, 0.3, 0.08), (cx, cy, 2.4), 0), ((0.68, 0.6, 0.06), (cx, cy, 0.03), 0)] + [((0.36, 0.16, 0.055), (cx, cy, 0.14 + q * 0.062), 0) for q in range(16)], blk)
    _many(coll, "cbw", [((0.06, 0.004, 0.02), (cx, cy - 0.083, 0.14 + q * 0.062), 0) for q in range(16)], _m("wtag", "#F4F2EC"))
    _seg(coll, "cbc", (cx, cy - 0.12, 2.36), (cx, cy - 0.2, 1.55), 0.005, st)
    cylinder("cbh", 0.015, 0.5, (cx, cy - 0.2, 1.53), None, mat=st, rot=(0, HP, 0), outline=0.001, coll=coll, verts=10)
    for k in range(4):
        _seg(coll, f"bgc{k}", (2.1 + 0.12 * math.cos(k * HP), 0.65 + 0.12 * math.sin(k * HP), 1.98), (2.1, 0.65, 2.35), 0.006, st)
    _seg(coll, "bgc", (2.1, 0.65, 2.35), (2.1, 0.65, h), 0.012, st)
    cylinder("bag", 0.19, 1.15, (2.1, 0.65, 1.4), None, mat=_m("bagl", "#7A1B20", pattern="leather", rough=0.45), outline=0.005, coll=coll, bevel=0.03)
    for z in (1.0, 1.4, 1.8):
        torus(f"bgt{z}", 0.191, 0.012, (2.1, 0.65, z), "#17171A", outline=0, coll=coll, major_seg=28, minor_seg=6)
    for k in range(3):
        sphere(f"mb{k}", 0.15, (2.6, 1.6 + k * 0.33, 0.15), (1, 1, 1), ["#2C5FA8", "#E3A02C", "#1D1D20"][k], outline=0.003, coll=coll, segs=20)
    for s in (-1, 1):  # battle ropes in waves
        for q in range(16):
            f = lambda t: (0.25 * s + 1.45 + 0.1 * math.sin(t * 9 + s), -3.4 + t * 2.3 - 0.4, 0.03 + 0.05 * max(0, math.sin(t * 12 + s)))
            _seg(coll, f"rp{s}{q}", f(q / 16), f((q + 1) / 16), 0.022, _m("rope", "#B99A66", pattern="canvas", rough=0.95))
    # the boring sneakers: a shelf of the same plain white shoe, over and over
    sx, sy = 2.72, -0.2
    for r_ in range(4):
    bx, by = -0.95, y1 - 0.22
    _many(coll, "cub", [((1.55, 0.36, 0.03), (bx, by, 0.25 + q * 0.34), 0) for q in range(6)] + [((0.03, 0.36, 1.73), (bx + q * 0.76, by, 1.1), 0) for q in (-1, 0, 1)], _m("lkr", "#6B7178", metallic=0.4, rough=0.45))
    for q in range(5):
        for k in range(4):
            s_ = P.build("sneaker", f"wsn{q}{k}", {"color": "#F1F0EC", "accent": "#DEDCD5"}, coll)
            s_.location, s_.rotation_euler, s_.scale = (bx - 0.57 + k * 0.38, by - 0.03, 0.27 + q * 0.34), (0, 0, R(62)), (0.88, 0.88, 0.88)
    # posters, timetable, clock, water, towels, chalk, radio
    for k, y in enumerate((-4.6, 3.05)):
        _pic(coll, f"gps{k}", f"gym{k}", 0.7, 1.0, (-w / 2 + 0.02, y, 1.85), rot=(HP, 0, HP))
    _pic(coll, "gps2", "gym2", 0.62, 0.88, (2.55, y1 - 0.02, 2.15))
    _pic(coll, "tt", "gymtimes", 0.6, 0.77, (-2.5, y1 - 0.02, 2.2) if False else (-0.95, y1 - 0.02, 2.5))
    cylinder("clk", 0.2, 0.04, (2.0, y1 - 0.03, 2.95), "#F7F5EE", rot=(HP, 0, 0), outline=0.005, coll=coll)
    for a, L in ((1.2, 0.09), (-0.6, 0.14)):
        _seg(coll, f"clh{a}", (2.0, y1 - 0.056, 2.95), (2.0 + L * math.sin(a), y1 - 0.056, 2.95 + L * math.cos(a)), 0.006, blk)
    _bottles(coll, "gwt", 1.7, -2.3, 0.0, 3)
    for k in range(5):
        box(f"twg{k}", (0.32, 0.24, 0.045), (-1.22, 1.35, 0.52 + k * 0.045), None, mat=_m(f"tw{k % 2}", ["#F7F5EE", "#A3262B"][k % 2], pattern="fleece", rough=0.95), bevel=0.02, outline=0.001, coll=coll, rot=(0, 0, 0.1 * k)) if k < 3 else None
    cylinder("chk", 0.2, 0.5, (1.98, 4.4, 0.25), None, mat=blk, outline=0.003, coll=coll)
    sphere("chw", 0.18, (1.98, 4.4, 0.5), (1, 1, 0.35), "#F4F4F2", outline=0, coll=coll)
    # people training: one pressing at the rack, one at the bag, one on the bench with a dumbbell
    a = _guy(coll, "g1", rx, ry - 0.98, 180, 401, "#23262B", prop="busy", shoes=False)
    _guy(coll, "g2", 1.62, 0.95, 60, 412, "#5A6B7E", prop="busy", hat="#17171A")
    b = _guy(coll, "g3", -1.27, 0.85, 20, 423, "#A3262B", seated=True)
    _bell(coll, "g3b", (-0.98, 0.5, 0.75), 20, 0.07)
    lights(sky="#DDE6F0", ambient=0.36, sun_color="#FFFFFF", sun_energy=0.05, sun_angle=(50, 0, 0), fill=False)
    area_light("top", (0, 0.4, h - 0.55), energy=165, size=4.2, color="#FBFBFF", rot=(0, 0, 0))
    area_light("top2", (0, 3.6, h - 0.55), energy=85, size=2.6, color="#FBFBFF", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -5.4, 2.5), energy=240, size=3.2, color="#FFF6EA", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (-0.35, 2.7, 0), "shelf": (-0.65, 3.5, 20), "bag": (0.95, 0.5, -30), "bells": (-1.35, -0.6, 30), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"shelf": (bx, by, 1.2), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.3, 1.7), "target": (0, 1.6, 1.45)}}


# ================================================================ 2. the shoe workshop
def _last(coll, n, loc, yaw=0.0, col="#D9A95E", hang=False):
    """A shoemaker's wooden last."""
    r = _root(coll, n, loc, yaw)
    if hang:
        r.rotation_euler = (R(-78), 0, R(yaw))
    m = _m("last" + col, col, pattern="wood", rough=0.35, contrast=0.2)
    return _kit(coll, r, n, [sphere(n + "t", 0.05, (0, -0.075, 0.03), (0.85, 1.75, 0.55), None, mat=m, outline=0.002, coll=coll, segs=18), sphere(n + "h", 0.045, (0, 0.06, 0.04), (0.75, 1.15, 0.8), None, mat=m, outline=0.002, coll=coll, segs=18),
                             capsule(n + "a", 0.034, 0.1, (0, 0.05, 0.14), None, mat=m, outline=0.002, coll=coll), cylinder(n + "p", 0.012, 0.02, (0, 0.05, 0.15), "#B9BEC4", outline=0, coll=coll, verts=10)])


def _hide(coll, n, loc, col, seed, w=0.9, h=1.3):
    """A whole hide hanging from a pole, wavy edges."""
    rnd = random.Random(seed)
    pts = []
    for j in range(15):
        t = j / 14
        a = w / 2 * (0.62 + 0.38 * math.sin(math.pi * min(1, t * 1.15)) + 0.12 * math.sin(t * 13 + seed))
        pts.append([(loc[0] + a * (i / 8 - 1), loc[1] + 0.045 * math.sin(i * 1.1 + seed) * t, loc[2] - h * t + 0.02 * math.sin(i * 0.9 + seed) * t) for i in range(17)])
    return _sheet(n, coll, pts, _m("hide" + col, col, pattern="leather", rough=0.42, contrast=0.3), thick=0.004, smooth=True)


def gb_workshop(coll, opts):
    rnd = random.Random(1961)
    w, y0, y1, h = 5.8, -5.6, 4.6, 3.3
    blk, st = _std()
    wood, woodd = _m("wd", "#A9774A", pattern="wood", rough=0.5, contrast=0.3), _m("wdd", "#6A4629", pattern="wood", rough=0.55, contrast=0.3)
    _shell(coll, w, y0, y1, h, _m("wf", "#8A6844", pattern="planks", scale=1.2, rough=0.5, contrast=0.25), _m("ww", "#D8CFBD", pattern="plaster", rough=0.9, contrast=0.16), _m("wc", "#EDE8DC", rough=0.95))
    _many(coll, "bms", [((w, 0.2, 0.22), (0, -4.8 + q * 1.5, h - 0.11), 0) for q in range(7)], woodd)
    # back wall: big paper sketches of the shoe, colour photos, pattern sheet, red string
    yb = y1 - 0.02
    box("cork", (3.4, 0.03, 1.75), (0.25, yb, 1.95), None, mat=_m("cork", "#B98A56", pattern="concrete", rough=0.95, contrast=0.3), bevel=0.004, outline=0.005, coll=coll)
    for k, (im, x, z, a, b, rt) in enumerate((("notes", -0.8, 2.12, 1.15, 1.1, -2), ("sketch", 0.32, 2.3, 0.86, 0.83, 3), ("pattern", 1.42, 2.36, 0.9, 0.68, -3), ("det_tri", 1.5, 1.62, 0.66, 0.53, 4), ("full", 0.42, 1.5, 0.62, 0.6, -4), ("sketch", -0.35, 1.36, 0.42, 0.4, 6), ("bumper", 0.98, 1.36, 0.36, 0.37, 2), ("pattern", -1.1, 1.36, 0.5, 0.37, -5))):
        o = _pic(coll, f"sk{k}", im, a, b, (x, yb - 0.024 - 0.001 * k, z))
        o.rotation_euler = (HP, R(rt), 0)
        for s in (-1, 1):
            sphere(f"pn{k}{s}", 0.013, (x + s * a * 0.4, yb - 0.035 - 0.001 * k, z + b * 0.42), (1, 1, 1), ["#D8262B", "#E3A02C", "#2C5FA8"][k % 3], outline=0.001, coll=coll, segs=10)
    for k, (a, b) in enumerate((((-0.3, 2.3), (0.05, 2.45)), ((0.7, 2.4), (1.0, 2.45)), ((0.7, 1.6), (1.2, 1.7)))):
        _seg(coll, f"str{k}", (a[0], yb - 0.045, a[1]), (b[0], yb - 0.045, b[1]), 0.0025, _m("strn", "#C8322B"))
    # long bench under it with the prototypes, lasts, tools
    bz = 0.92
    box("ben", (3.5, 0.72, 0.07), (0.25, 4.14, bz - 0.035), None, mat=wood, bevel=0.008, outline=0.005, coll=coll)
    _many(coll, "benl", [((0.1, 0.1, bz - 0.07), (0.25 + sx * 1.65, 4.14 + sy * 0.28, (bz - 0.07) / 2), 0) for sx in (-1, 0, 1) for sy in (-1, 1)] + [((3.4, 0.6, 0.03), (0.25, 4.14, 0.28), 0)], woodd)
    for k, (v, x, yaw) in enumerate((("allblack", -1.05, 60), ("black", -0.35, 35), ("white", 0.95, -40))):
        G.pair(coll, f"wp{k}", v, (x, 4.05, bz), yaw=yaw, k=0.95)
    for k in range(4):
        _last(coll, f"bl{k}", (0.33 + (k % 2) * 0.13, 4.0 + (k // 2) * 0.2, bz + 0.005), 20 + 30 * k)
    for k in range(9):  # soles stacked
        box(f"so{k}", (0.13, 0.32, 0.035), (1.6 + 0.01 * (k % 2), 4.12, bz + 0.02 + k * 0.036), None, mat=_m("sole", "#E9E2D0", rough=0.6), bevel=0.015, outline=0.002, coll=coll, rot=(0, 0, 0.04 * (k % 3 - 1)))
    for q in range(12):  # rolls and boxes under the bench
        cylinder(f"rl{q}", 0.055, 0.5, (-1.2 + q * 0.26, 4.12, 0.36), ["#17171A", "#E9DFCF", "#5A3626", "#8E1D22"][q % 4], rot=(HP, 0, 0), outline=0.002, coll=coll, verts=14)
    # hero table in the middle left: shoe being built, triangle pieces, staples and stapler, scissors, letter
    tx, ty, tz = -1.45, 1.35, 0.86
    box("ht", (1.1, 1.5, 0.06), (tx, ty, tz - 0.03), None, mat=wood, bevel=0.008, outline=0.005, coll=coll)
    _many(coll, "htl", [((0.08, 0.08, tz - 0.06), (tx + sx * 0.48, ty + sy * 0.68, (tz - 0.06) / 2), 0) for sx in (-1, 1) for sy in (-1, 1)], woodd)
    box("mat", (0.8, 0.6, 0.006), (tx + 0.05, ty - 0.35, tz + 0.003), "#2F6B4F", bevel=0.002, outline=0.001, coll=coll)
    _many(coll, "matl", [((0.78, 0.002, 0.001), (tx + 0.05, ty - 0.63 + q * 0.07, tz + 0.0068), 0) for q in range(9)] + [((0.002, 0.58, 0.001), (tx - 0.32 + q * 0.07, ty - 0.35, tz + 0.0068), 0) for q in range(12)], _m("matl", "#BFE0CC"))
    G.single(coll, "hs", "black", (tx + 0.2, ty + 0.25, tz), (0, 0, 58), 1.1)
    for k, (x, y, c, a) in enumerate(((-0.2, -0.3, "#E9DFCF", 0.4), (0.12, -0.42, "#17171A", 1.4), (0.3, -0.2, "#E9DFCF", 2.2))):  # cut leather triangles
        ca, sa = math.cos(a), math.sin(a)
        T = lambda u, v, z: (tx + x + u * ca - v * sa, ty + y + u * sa + v * ca, tz + z)
        _sheet(f"tri{k}", coll, [[T(-0.13, -0.08, 0.01), T(0.13, -0.08, 0.01)], [T(-0.004, 0.13, 0.012), T(0.004, 0.13, 0.012)]], _m("hide" + c, c, pattern="leather", rough=0.42, contrast=0.3), thick=0.003)
    _scissors(coll, "sc", (tx + 0.4, ty - 0.5, tz + 0.012), 40)
    st_ = _root(coll, "stp", (tx - 0.32, ty + 0.1, tz), 30)
    _kit(coll, st_, "stp", [box("stpb", (0.05, 0.2, 0.015), (0, 0, 0.01), None, mat=blk, bevel=0.004, outline=0.001, coll=coll), box("stpt", (0.045, 0.19, 0.03), (0, 0.005, 0.05), "#A3262B", bevel=0.01, outline=0.002, coll=coll, rot=(0.14, 0, 0))])
    _many(coll, "stpl", [((0.012, 0.002, 0.004), (tx + rnd.uniform(-0.45, 0.45), ty + rnd.uniform(-0.05, 0.6), tz + 0.003), rnd.uniform(0, 3)) for _ in range(40)], st)
    # sewing machine on its table, right, with the worker; the letter desk in front of it
    mx, my = 1.75, 2.35
    box("smt", (0.7, 1.15, 0.05), (mx, my, 0.76), None, mat=_m("lam", "#D8D2C2", rough=0.4), bevel=0.006, outline=0.004, coll=coll)
    _many(coll, "sml", [((0.05, 0.05, 0.74), (mx + sx * 0.28, my + sy * 0.5, 0.37), 0) for sx in (-1, 1) for sy in (-1, 1)] + [((0.35, 0.5, 0.03), (mx, my, 0.1), 0)], blk)
    gm = _m("smg", "#5E7F78", rough=0.3)
    for n_, s_, l_ in (("a", (0.2, 0.5, 0.05), (mx, my, 0.81)), ("b", (0.11, 0.12, 0.34), (mx, my + 0.2, 0.98)), ("c", (0.1, 0.5, 0.11), (mx, my + 0.01, 1.14)), ("d", (0.08, 0.09, 0.2), (mx, my - 0.2, 1.03))):
        box("sm" + n_, s_, l_, None, mat=gm, bevel=0.02, outline=0.004, coll=coll)
    cylinder("smw", 0.08, 0.03, (mx, my + 0.29, 1.12), None, mat=st, rot=(HP, 0, 0), outline=0.002, coll=coll)
    cylinder("smn", 0.004, 0.12, (mx, my - 0.2, 0.89), None, mat=st, outline=0, coll=coll, verts=8)
    for k in range(3):
        cone(f"thc{k}", 0.035, 0.11, (mx + 0.25, my + 0.1 + k * 0.13, 0.84), ["#E9DFCF", "#17171A", "#A3262B"][k], outline=0.001, coll=coll, r2=0.015)
    # shelves of lasts on the right wall, thread, glue tins, boxes
    for r_ in range(5):
        z = 0.5 + r_ * 0.48
        box(f"ls{r_}", (0.32, 3.1, 0.03), (w / 2 - 0.17, -0.6, z), None, mat=wood, bevel=0.003, outline=0.003, coll=coll)
        for k in range(17):
            y = -2.02 + k * 0.178
            if r_ < 3:
                _last(coll, f"ll{r_}{k}", (w / 2 - 0.2, y, z + 0.02), -90, ["#D9A95E", "#C98F4A", "#E0BC7E", "#7FA7C4"][(k * 3 + r_) % 4])
            elif r_ == 3:
                cone(f"lt{k}", 0.05, 0.17, (w / 2 - 0.2, y, z + 0.1), ["#17171A", "#E9DFCF", "#8E1D22", "#5A3626", "#2C3E66", "#D9A95E"][k % 6], outline=0.002, coll=coll, r2=0.02)
            elif k % 3 == 0:
                box(f"lb{k}", (0.26, 0.45, 0.26), (w / 2 - 0.18, y + 0.15, z + 0.145), ["#C9A877", "#17171A", "#E9E5DA"][(k // 3) % 3], bevel=0.004, outline=0.003, coll=coll)
    _many(coll, "lsu", [((0.32, 0.04, 2.6), (w / 2 - 0.17, -0.6 + s * 1.56, 1.3), 0) for s in (-1, 1)], woodd)
    # left wall: window onto the street, hides on a pole, pegboard of tools
    _pic(coll, "wwn", "street", 1.6, 1.35, (-w / 2 + 0.02, -1.6, 1.95), rot=(HP, 0, HP), emission=1.0)
    _many(coll, "wwf", [((0.06, 0.06, 1.45), (-w / 2 + 0.03, -1.6 + q * 0.41, 1.95), 0) for q in range(-2, 3)] + [((0.06, 1.7, 0.06), (-w / 2 + 0.03, -1.6, 1.95 + q * 0.7), 0) for q in (-1, 0, 1)], _m("wfr", "#F1ECE0", rough=0.6))
    area_light("wwl", (-w / 2 + 0.2, -1.6, 2.0), energy=60, size=1.5, color="#EAF2FF", rot=(0, -HP * 0.85, 0))
    _seg(coll, "hp", (-2.75, 3.55, 2.45), (-1.35, 3.55, 2.45), 0.018, st)
    for k, c in enumerate(("#17171A", "#E9DFCF", "#5A3626")):
        _hide(coll, f"hd{k}", (-2.35 + k * 0.42, 3.5 - k * 0.09, 2.46), c, k + 2, w=0.75, h=1.45)
    box("peg", (0.02, 1.7, 1.1), (-w / 2 + 0.02, 1.3, 1.95), None, mat=_m("pegb", "#C6B38F", rough=0.8), bevel=0.003, outline=0.004, coll=coll)
    for k in range(10):
        y, z = 0.6 + (k % 5) * 0.34, 2.2 - (k // 5) * 0.52
        if k % 3 == 0:
            cylinder(f"tlh{k}", 0.013, 0.28, (-w / 2 + 0.05, y, z), None, mat=woodd, outline=0.001, coll=coll, verts=10)
            box(f"tlb{k}", (0.03, 0.13, 0.035), (-w / 2 + 0.05, y, z + 0.14), None, mat=st, bevel=0.005, outline=0.001, coll=coll)
        elif k % 3 == 1:
            _many(coll, f"tlp{k}", [((0.014, 0.014, 0.26), (-w / 2 + 0.05, y + s * 0.03, z), 0) for s in (-1, 1)] + [((0.02, 0.05, 0.05), (-w / 2 + 0.05, y, z + 0.13), 0)], _m("tred", "#A3262B", rough=0.4))
        else:
            cone(f"tla{k}", 0.02, 0.22, (-w / 2 + 0.05, y, z), None, mat=st, outline=0.001, coll=coll, r2=0.002)
            sphere(f"tlk{k}", 0.028, (-w / 2 + 0.05, y, z - 0.1), (1, 1, 1.4), None, mat=woodd, outline=0.001, coll=coll, segs=12)
    # the letter, standing on an easel desk to the right, envelope torn open
    lx, ly = 1.5, 0.75
    box("ld", (0.8, 0.55, 0.05), (lx, ly, 0.82), None, mat=woodd, bevel=0.006, outline=0.004, coll=coll)
    _many(coll, "ldl", [((0.05, 0.05, 0.8), (lx + sx * 0.36, ly + sy * 0.22, 0.4), 0) for sx in (-1, 1) for sy in (-1, 1)], woodd)
    o = _pic(coll, "ltr", "letter", 0.42, 0.54, (lx, ly + 0.05, 1.12))
    o.rotation_euler = (HP - 0.22, 0, R(-14))
    box("ltb", (0.44, 0.02, 0.56), (lx, ly + 0.066, 1.12), None, mat=wood, bevel=0.003, outline=0.003, coll=coll, rot=(-0.22, 0, R(-14)))
    box("env", (0.3, 0.17, 0.006), (lx - 0.18, ly - 0.16, 0.85), "#EFE8D6", bevel=0.001, outline=0.002, coll=coll, rot=(0, 0, 0.4))
    # lamps, floor scraps, stools, bin
    for k, (x, y) in enumerate(((-1.45, 1.35), (0.25, 3.7), (1.7, 2.1))):
        _seg(coll, f"pc{k}", (x, y, h), (x, y, 2.35), 0.006, blk)
        cone(f"ps{k}", 0.2, 0.17, (x, y, 2.3), None, mat=_m("shade", "#2F4F45", rough=0.35), outline=0.003, coll=coll, r2=0.05)
        sphere(f"pb{k}", 0.055, (x, y, 2.21), (1, 1, 1), None, mat=_m("bulb", "#FFE2A8", emission=8), outline=0, coll=coll, segs=14).visible_shadow = False
        _point(coll, f"pl{k}", (x, y, 2.08), 32, (1, 0.83, 0.6))
    for q in range(34):
        x, y = rnd.uniform(-2.6, 2.4), rnd.uniform(-0.4, 3.5)
        c = ["#17171A", "#E9DFCF", "#C9A877", "#5A3626"][q % 4]
        _sheet(f"scr{q}", coll, [[(x, y, 0.004), (x + rnd.uniform(0.04, 0.12), y + 0.02, 0.006)], [(x + 0.01, y + rnd.uniform(0.04, 0.1), 0.01), (x + rnd.uniform(0.03, 0.09), y + 0.08, 0.005)]], _m("hide" + c, c, pattern="leather", rough=0.42, contrast=0.3), thick=0.002)
    for k, (x, y) in enumerate(((-0.55, 1.85), (1.2, 2.35))):
        cylinder(f"wst{k}", 0.17, 0.05, (x, y, 0.6), None, mat=wood, outline=0.003, coll=coll)
        for a in range(3):
            _seg(coll, f"wsl{k}{a}", (x, y, 0.58), (x + 0.2 * math.cos(a * 2.1), y + 0.2 * math.sin(a * 2.1), 0), 0.014, blk)
    _guy(coll, "wk1", 1.2, 2.35, 90, 501, "#5A6B7E", prop="busy", seated=True).location.z = 0.14
    _guy(coll, "wk2", -2.3, 1.5, 90, 512, "#C9A877", prop="busy", hat="#17171A")
    _guy(coll, "wk3", 0.75, 3.5, 180, 523, "#23262B", prop="busy")
    lights(sky="#EDE6D8", ambient=0.38, sun_color="#FFFFFF", sun_energy=0.05, sun_angle=(50, 0, 0), fill=False)
    area_light("top", (0, 0.4, h - 0.3), energy=125, size=3.6, color="#FFF1DA", rot=(0, 0, 0))
    area_light("bw", (0.2, 2.9, h - 0.3), energy=55, size=2.4, color="#FFEED2", rot=(R(30), 0, 0))
    area_light("front_soft", (0.3, -5.0, 2.5), energy=230, size=3.2, color="#FFF4E4", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (-0.2, 2.6, 0), "table": (-0.6, 1.0, 30), "letter": (0.75, 0.35, -25), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.6, 0)},
            "surfaces": {"table": (tx + 0.2, ty + 0.2, tz + 0.15), "letter": (lx, ly, 1.12), "board": (0.2, yb, 1.95), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.0, 1.7), "target": (0, 1.6, 1.45)}}


# ================================================================ 3. the "Hollywood" show
def _smoke_mat():
    m = bpy.data.materials.get("gb_smoke")
    if m:
        return m
    m = bpy.data.materials.new("gb_smoke")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, mix, tr, em, lw, mr = (nt.nodes.new(t) for t in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeLayerWeight", "ShaderNodeMapRange"))
    em.inputs["Color"].default_value = (0.93, 0.93, 0.95, 1)
    em.inputs["Strength"].default_value = 0.8
    lw.inputs["Blend"].default_value = 0.5
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.15, 0.85
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.5, 0.0
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], o.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        m.blend_method = "BLEND"
    return m


def _smoke(coll, n, x, y, seed, s=1.0):
    rnd = random.Random(seed)
    for k in range(22):
        t = k / 21
        r = (0.28 + 0.6 * t) * s * rnd.uniform(0.75, 1.15)
        o = sphere(f"{n}{k}", r, (x + rnd.uniform(-0.5, 0.5) * (0.3 + t) * s + 0.5 * t * s, y + rnd.uniform(-0.3, 0.3), 0.3 * s + 2.5 * t * s), (1, 1, 0.85), None, mat=_smoke_mat(), outline=0, coll=coll, segs=20)
        o.visible_shadow = False
        z = o.location.z
        for f, d in ((0, 0.0), (240, 1.0)):
            o.location.z = z + d * 0.7 * t
            o.scale = tuple(v * (1 + 0.18 * d) for v in (1, 1, 0.85))
            o.keyframe_insert("location", index=2, frame=f)
            o.keyframe_insert("scale", frame=f)


def _white(coll, n, x, y, yaw, seed, look, z=0.0, march=None, shoes=True):
    """One of the two hundred: ivory hooded cape, robe or jacket and shorts, in white Geobaskets.
    march = (y at the start, metres a second): walks toward the camera, legs and shoes in step."""
    rnd = random.Random(seed)
    iv = ["#EFE9DC", "#E9E1D0", "#F4F0E6", "#D9D5CC"][seed % 4]
    c = _m("iv" + iv, iv, pattern="canvas", rough=0.6, contrast=0.08)
    lm = _m("ivl", "#E9E1D0", pattern="canvas", rough=0.7)
    r = person(coll, n, x, y, yaw=yaw, seed=seed, top=iv, leg_mat=lm)
    hip = 0.84
    ps = _face(coll, n, hip)
    if look == "hood":  # hood, wide shoulders, cape to the shin
        ps += [sphere(n + "hd", 0.16, (0, 0.03, hip + 0.76), (1, 1.05, 1.15), None, mat=c, outline=0.004, coll=coll, segs=22, cut_below=-0.2), cone(n + "cp", 0.36, 0.86, (0, 0.05, hip + 0.18), None, mat=c, outline=0.005, coll=coll, r2=0.2)]
        for s in (-1, 1):
            ps.append(sphere(f"{n}sh{s}", 0.13, (s * 0.24, 0.02, hip + 0.56), (1.2, 0.9, 0.7), None, mat=c, outline=0.004, coll=coll, segs=16))
    elif look == "halo":  # silver disc headdress and cape
        ps += [torus(n + "ha", 0.17, 0.045, (0, 0.03, hip + 0.86), None, mat=_m("halo", "#D9CFA8", metallic=0.9, rough=0.25), rot=(0.35, 0, 0), outline=0.002, coll=coll), cone(n + "cp", 0.34, 0.8, (0, 0.03, hip + 0.22), None, mat=c, outline=0.005, coll=coll, r2=0.19)]
    else:  # biker jacket with peaked shoulders, side-split shorts
        ps += [box(n + "jk", (0.36, 0.28, 0.42), (0, 0, hip + 0.4), None, mat=_m("silv", "#D9D8D3", pattern="leather", rough=0.3), bevel=0.07, outline=0.005, coll=coll), cone(n + "sr", 0.24, 0.4, (0, 0, hip + 0.02), None, mat=c, outline=0.005, coll=coll, r2=0.17)]
        for s in (-1, 1):
            ps.append(cone(f"{n}sh{s}", 0.1, 0.2, (s * 0.23, 0, hip + 0.62), None, mat=_m("silv", "#D9D8D3", pattern="leather", rough=0.3), rot=(0, s * 0.9, 0), outline=0.003, coll=coll, r2=0.02))
    _kit(coll, r, n, ps)
    ft = _wear(coll, r, n, "white", k=0.78) if shoes else []
    for s in (1, -1):
        for q in ("shoe",):
            o = coll.objects.get(f"{n}_{q}{s}")
            if o and shoes:
                bpy.data.objects.remove(o)
    r.location.z = z
    if march:
        v = march
        for f in range(0, 301, 6):
            ph = f / 30.0 * math.pi * 1.75
            r.location = (x, y - v * f / 30.0, z + 0.018 * abs(math.sin(ph)))
            r.keyframe_insert("location", frame=f)
            r.rotation_euler = (0, R(1.6) * math.sin(ph), R(yaw))
            r.keyframe_insert("rotation_euler", frame=f)
            for s in (1, -1):
                sw = math.sin(ph) * s
                lg = coll.objects.get(f"{n}_leg{s}")
                if lg:
                    lg.rotation_euler.x = 0.32 * sw
                    lg.keyframe_insert("rotation_euler", index=0, frame=f)
            for s, o in zip((1, -1), ft):
                sw = math.sin(ph) * s
                o.location.y = -0.24 * sw * -1 * -1
                o.location.z = 0.07 * max(0.0, math.cos(ph) * s)
                o.keyframe_insert("location", frame=f)
        for o in [r] + ft:
            if o.animation_data and o.animation_data.action:
                for fc in _curves(o):
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"
    return r


def _curves(o):
    a = o.animation_data.action
    try:
        return list(a.fcurves)
    except AttributeError:
        return [fc for ly in a.layers for sp in ly.strips for bag in sp.channelbags for fc in bag.fcurves]


def gb_show(coll, opts):
    rnd = random.Random(200)
    lime, limed = _m("lime", "#DDD2BC", pattern="concrete", rough=0.85, contrast=0.14), _m("limed", "#C9BDA6", pattern="concrete", rough=0.9, contrast=0.2)
    blk, st = _std()
    plane("floor", 30, 34, (0, 5, 0), mat=_m("tfl", "#DAD0BB", pattern="concrete", rough=0.6, contrast=0.12), coll=coll)
    _many(coll, "slabs", [((14, 0.012, 0.002), (0, -7 + k * 1.1, 0.002), 0) for k in range(20)] + [((0.012, 1.1, 0.002), (-6.5 + q * 1.6 + 0.8 * (k % 2), -7 + k * 1.1 + 0.55, 0.002), 0) for k in range(20) for q in range(9)], _m("slj", "#A89C86", rough=0.9))
    # the carved wall at the back with the terrace above it, columns and gold panels of the building behind
    wy = 13.0
    box("bw", (16, 0.5, 4.4), (0, wy + 0.25, 2.2), None, mat=lime, bevel=0.01, outline=0.005, coll=coll)
    for s in (-1, 1):
        _pic(coll, f"rel{s}", "relief", 7.6, 3.17, (s * 3.85, wy - 0.02, 2.2))
    box("bwc", (16.2, 0.75, 0.16), (0, wy + 0.2, 4.46), None, mat=lime, bevel=0.02, outline=0.005, coll=coll)
    _many(coll, "bal", [((0.2, 0.2, 0.62), (-7.8 + k * 0.45, wy + 0.15, 4.82), 0) for k in range(35)], lime)
    box("balt", (16.2, 0.36, 0.13), (0, wy + 0.15, 5.18), None, mat=lime, bevel=0.02, outline=0.004, coll=coll)
    box("bld", (22, 0.4, 7), (0, wy + 5.5, 8.4), None, mat=limed, bevel=0, outline=0, coll=coll)
    _many(coll, "gold", [((0.95, 0.06, 1.5), (-8.5 + k * 1.15, wy + 5.25, 6.6), 0) for k in range(16)], _m("goldp", "#D9A63E", metallic=0.3, rough=0.4))
    for k in range(10):
        cylinder(f"col{k}", 0.3, 7.5, (-8.1 + k * 1.8, wy + 3.8, 8.0), None, mat=lime, outline=0.006, coll=coll, verts=24)
    box("arch", (22, 1.6, 0.8), (0, wy + 3.8, 11.9), None, mat=lime, bevel=0.02, outline=0.006, coll=coll)
    for k in range(11):  # people looking down from the terrace
        _white(coll, f"up{k}", -3.4 + k * 0.62, wy + 0.75, 0, 700 + k, ["hood", "halo", "jacket"][k % 3], z=4.5 - 0.35, shoes=False)
    # the monumental stairs at the right with a block of people coming down
    sx0, sw, n = 3.6, 2.9, 15
    for k in range(n):
        box(f"st{k}", (sw, 0.36, 0.17 * (k + 1)), (sx0, 8.0 + k * 0.34, 0.085 * (k + 1)), None, mat=lime, bevel=0.008, outline=0.003, coll=coll)
    for s in (-1, 1):
        o = box(f"sb{s}", (0.32, n * 0.34 * 1.12, 0.6), (sx0 + s * (sw / 2 + 0.16), 8.0 + n * 0.17, 0.17 * n / 2 + 0.42), None, mat=lime, bevel=0.02, outline=0.005, coll=coll, rot=(math.atan2(0.17, 0.34), 0, 0))
        box(f"sn{s}", (0.46, 0.46, 1.15), (sx0 + s * (sw / 2 + 0.16), 7.7, 0.57), None, mat=lime, bevel=0.02, outline=0.005, coll=coll)
    for r_ in range(4):
        for c_ in range(4):
            k = 2 + r_ * 3
            _white(coll, f"sd{r_}{c_}", sx0 - 0.98 + c_ * 0.65, 8.0 + k * 0.34, 4, 740 + r_ * 4 + c_, "jacket" if r_ % 2 else "hood", z=0.17 * (k + 1))
    # pool on the left, low wall, the guests behind it in rows
    box("plr", (3.2, 9.5, 0.36), (-5.0, 4.6, 0.18), None, mat=lime, bevel=0.02, outline=0.005, coll=coll)
    plane("plw", 2.7, 9.0, (-5.0, 4.6, 0.372), mat=_m("water", "#7FA59B", rough=0.05), coll=coll)
    _many(coll, "plg", [((2.7, 0.02, 0.004), (-5.0, 0.4 + k * 0.7, 0.376), 0) for k in range(13)] + [((0.02, 9.0, 0.004), (-6.2 + k * 0.6, 4.6, 0.376), 0) for k in range(5)], _m("plt", "#5E8278"))
    box("lw", (0.34, 13, 0.62), (-2.75, 4.0, 0.31), None, mat=lime, bevel=0.02, outline=0.005, coll=coll)
    for k in range(13):
        s_ = _guy(coll, f"gu{k}", -3.35 - 0.62 * (k % 2), -1.4 + k * 0.62, 72, 800 + k, ["#17171A", "#23262B", "#E9E5DA", "#17171A", "#4A4E55"][k % 5], prop="phone_up" if k % 4 == 1 else ("camera" if k % 5 == 0 else None), seated=k % 4 != 1)
    _pic(coll, "gsts", "guests", 8.5, 2.45, (-6.75, 5.2, 1.6), rot=(HP, 0, HP))
    for k in range(9):  # the same on the right in front of the stairs, thinner
        _guy(coll, f"gr{k}", 3.3 + 0.6 * (k % 2), -1.6 + k * 0.72, -78, 830 + k, ["#17171A", "#4A4E55", "#17171A", "#E9E5DA"][k % 4], prop="phone_up" if k % 3 == 1 else None, seated=k % 3 != 1)
    _many(coll, "bnch", [((0.42, 7.2, 0.4), (3.6, 1.2, 0.2), 0), ((0.42, 8.6, 0.4), (-3.68, 2.3, 0.2), 0)], limed)
    # row of black floor lamps down the right of the route
    for k in range(10):
        y = -1.8 + k * 1.05
        box(f"fb{k}", (0.32, 0.3, 0.05), (2.35, y, 0.03), None, mat=blk, bevel=0.01, outline=0.002, coll=coll)
        cylinder(f"fl{k}", 0.17, 0.26, (2.35, y, 0.24), None, mat=blk, rot=(0, R(-62), 0), outline=0.004, coll=coll)
        cylinder(f"fle{k}", 0.145, 0.012, (2.35 - 0.12, y, 0.305), None, mat=_m("fle", "#FFF6E0", emission=3.0), rot=(0, R(-62), 0), outline=0, coll=coll)
    # the block of twenty, marching out in step
    near = opts.get("rack") == "tower"
    for r_ in range(4 if near else 5):
        for c_ in range(4):
            _white(coll, f"mb{r_}{c_}", -0.98 + c_ * 0.66, (8.8 if near else 5.9) + r_ * 0.95, 0, 900 + r_ * 4 + c_, ["hood", "jacket", "halo", "hood", "jacket"][r_], march=0.2 if near else 0.62)
    # the metal tower on the shoulders of eight, gymnasts on it, one with the flag
    twx, twy = -1.55, 9.6
    if opts.get("rack") == "tower":
        twx, twy = 0.45, 5.6
    pipe = _m("pipe", "#C9CCCF", metallic=1.0, rough=0.25)
    J = {}
    for z, a in ((1.36, 0.62), (2.1, 0.45), (2.75, 0.28)):
        for i, (qx, qy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            J[z, i] = (twx + qx * a, twy + qy * a, z)
        for i in range(4):
            _seg(coll, f"tw{z}{i}", J[z, i], J[z, (i + 1) % 4], 0.028, pipe)
    for a, b in ((1.36, 2.1), (2.1, 2.75)):
        for i in range(4):
            _seg(coll, f"tv{a}{i}", J[a, i], J[b, i], 0.028, pipe)
            _seg(coll, f"tx{a}{i}", J[a, i], J[b, (i + 1) % 4], 0.018, pipe)
    for s in (-1, 1):
        _seg(coll, f"tc{s}", (twx + s * 0.62, twy - 1.1, 1.36), (twx + s * 0.62, twy + 1.1, 1.36), 0.032, pipe)
        for q in (-0.95, -0.3, 0.35, 1.0):
            _white(coll, f"cr{s}{q}", twx + s * 0.62, twy + q, 0, 940 + int(q * 10) + (s + 1) * 20, "jacket", shoes=True)
    for i, (z, k) in enumerate(((2.1, 0), (2.1, 1), (2.1, 2))):
        p = J[z, k]
        g_ = _white(coll, f"gy{i}", p[0], p[1], [-20, 20, 160][i], 970 + i, "jacket", z=z, shoes=False)
        g_.rotation_euler.y = R([-24, 24, 0][i])
    top = _white(coll, "gyt", twx, twy, 0, 980, "jacket", z=2.75, shoes=False)
    _seg(coll, "fpole", (twx + 0.22, twy - 0.05, 3.5), (twx + 0.5, twy - 0.05, 5.5), 0.016, pipe)
    fo = _pic(coll, "flag", "flag", 1.05, 1.05, (twx + 0.98, twy - 0.06, 4.75))
    fo.rotation_euler = (HP, R(8), 0)
    _smoke(coll, "sm1", 1.9, 10.6, 3, 1.25)
    _smoke(coll, "sm2", -2.3, 11.4, 9, 1.05)
    lights(sky="#DCE8F2", ambient=0.62, sun_color="#FFF3DF", sun_energy=1.9, sun_angle=(46, 0, 28), fill=False)
    area_light("front_soft", (0.4, -6.0, 3.4), energy=260, size=4.0, color="#FFF6EA", rot=(R(68), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.1, 2.0, 0), "wall": (-1.5, 0.6, 25), "lamps": (1.35, 0.8, -20), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"floor": (0.3, -0.5, 0), "tower": (twx, twy, 2.4)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.6, 1.9), "target": (0, 3.0, 2.0)}}


# ================================================================ 4. the New York store
def _block(coll, n, x, y, yaw, L, W_, H_, mat, feet=3):
    """Lamy's furniture: a swollen rounded slab on chunky legs with square notches between them."""
    r = _root(coll, n, (x, y, 0), yaw)
    ps = [box(n + "t", (L, W_, H_ * 0.62), (0, 0, H_ * 0.68), None, mat=mat, bevel=min(W_, H_) * 0.29, outline=0.005, coll=coll)]
    for k in range(feet):
        ps.append(box(f"{n}f{k}", (L * 0.78 / feet * 0.72, W_ * 0.82, H_ * 0.5), (-L * 0.39 + L * 0.78 * (k + 0.5) / feet, 0, H_ * 0.25), None, mat=mat, bevel=0.015, outline=0.004, coll=coll))
    ps.append(_many(coll, n + "s", [((L * 0.94, 0.004, 0.006), (0, -W_ / 2 - 0.001, H_ * 0.68), 0)], _m("seam", "#B9B3A6")))
    return _kit(coll, r, n, ps)


def gb_store(coll, opts):
    rnd = random.Random(30)
    w, y0, y1, h = 6.4, -5.8, 6.6, 4.3
    blk, st = _std()
    wht = _m("swht", "#F1F1EF", rough=0.85)
    _shell(coll, w, y0, y1, h, _m("sf", "#C4C4C1", pattern="concrete", rough=0.22, contrast=0.16), wht, _m("sc", "#F7F7F6", rough=0.9))
    led = _m("sled", "#FFFFFF", emission=6.0)
    for k in range(5):  # thin light lines running away down the ceiling
        x = -2.5 + k * 1.25
        box(f"led{k}", (0.035, 11.8, 0.012), (x, 0.3, h - 0.006), None, mat=led, bevel=0, outline=0, coll=coll).visible_shadow = False
        _many(coll, f"ledf{k}", [((0.012, 11.8, 0.02), (x + s * 0.026, 0.3, h - 0.01), 0) for s in (-1, 1)], _m("ledf", "#C9CACB"))
    # the concrete mass on the right with the stair climbing along it
    cx0 = 1.45
    ns, ry, rz, ys = 18, 0.29, 0.172, 0.55
    for k in range(ns):
        box(f"stp{k}", (1.25, ry + 0.01, rz * (k + 1)), (cx0 + 0.63, ys + k * ry, rz * (k + 1) / 2), None, mat=_m("sconc", "#B4B4B0", pattern="concrete", rough=0.7, contrast=0.22), bevel=0.004, outline=0.003, coll=coll)
    cm = "concrete"
    bx = w / 2 - 0.4
    box("mass", (0.82, 6.6, h), (w / 2 - 0.41, 2.9, h / 2), None, mat=_m("sconc", "#B4B4B0", pattern="concrete", rough=0.7, contrast=0.22), bevel=0.003, outline=0.004, coll=coll)
    _pic(coll, "massp", cm, 6.6, h, (w / 2 - 0.825, 2.9, h / 2), rot=(HP, 0, -HP))
    _pic(coll, "massf", "concrete2", 0.82, h, (w / 2 - 0.41, -0.405, h / 2))
    # black folded handrail
    sl = rz / ry
    P0 = [(ys - 0.65, 0.78), (ys - 0.25, 1.05), (ys + 0.15, 0.95), (ys + 4.6, 0.95 + 4.45 * sl)]
    for a, b in zip(P0, P0[1:]):
        for dz in (0.0,):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            box(f"hr{a[0]:.2f}", (0.05, L + 0.03, 0.1), (cx0 + 1.2, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.15), None, mat=blk, bevel=0.006, outline=0.003, coll=coll, rot=(math.atan2(b[1] - a[1], b[0] - a[0]), 0, 0))
    # upper floor edge at the back: concrete beam, thin rail, black garments on racks, lit room above
    box("ub", (w, 0.35, 0.85), (0, y1 - 1.3, 2.95), None, mat=_m("sconc", "#B4B4B0", pattern="concrete", rough=0.7, contrast=0.22), bevel=0.004, outline=0.004, coll=coll)
    _pic(coll, "ubp", "concrete2", w, 0.85, (0, y1 - 1.48, 2.95))
    _many(coll, "url", [((4.6, 0.03, 0.03), (-0.9, y1 - 1.0, 4.05), 0)] + [((0.03, 0.03, 0.7), (-3.0 + q * 1.4, y1 - 1.0, 3.7), 0) for q in range(4)], blk)
    for k in range(17):
        _garment(coll, f"ug{k}", -2.95 + k * 0.25, y1 - 0.95, 4.02, 82, ["#17171A", "#17171A", "#23262B", "#8A857A"][k % 4], L=0.5 + 0.05 * (k % 3), w=0.4)
    # left wall and back wall: floating shelves at stepped heights with boots, bags and the Geobaskets
    def shelf(n, y, z, L, items, back=False):
        if back:
            box(n, (L, 0.32, 0.075), (y, y1 - 0.16, z), None, mat=wht, bevel=0.003, outline=0.004, coll=coll)
        else:
            box(n, (0.32, L, 0.075), (-w / 2 + 0.16, y, z), None, mat=wht, bevel=0.003, outline=0.004, coll=coll)
        for k, it in enumerate(items):
            u = y + (k - (len(items) - 1) / 2) * L / max(1, len(items))
            p = (u, y1 - 0.16, z + 0.038) if back else (-w / 2 + 0.17, u, z + 0.038)
            yaw = 0 if back else 90
            if it in VAR:
                G.pair(coll, f"{n}i{k}", it, p, yaw=yaw + (-38 if k % 2 else 38), k=0.95, gap=0.066)
            elif it == "boot":
                r = _root(coll, f"{n}i{k}", p, yaw)
                bm = _m("bootl", "#141416", pattern="leather", rough=0.35)
                _kit(coll, r, f"{n}i{k}", [q for s in (-1, 1) for q in (capsule(f"{n}b{k}{s}", 0.045, 0.3, (s * 0.07, 0.03, 0.37), None, mat=bm, outline=0.003, coll=coll, r2=0.04), sphere(f"{n}bt{k}{s}", 0.055, (s * 0.07, -0.06, 0.045), (0.85, 1.7, 0.8), None, mat=bm, outline=0.003, coll=coll, segs=16), box(f"{n}bh{k}{s}", (0.075, 0.2, 0.03), (s * 0.07, -0.02, 0.015), "#0E0E10", bevel=0.006, outline=0.001, coll=coll))])
            else:
                r = _root(coll, f"{n}i{k}", p, yaw)
                bm = _m("bootl", "#141416", pattern="leather", rough=0.35)
                _kit(coll, r, f"{n}i{k}", [box(f"{n}g{k}", (0.32, 0.14, 0.22), (0, 0, 0.12), None, mat=bm, bevel=0.03, outline=0.004, coll=coll), torus(f"{n}gh{k}", 0.08, 0.01, (0, 0, 0.24), None, mat=bm, rot=(HP, 0, 0), outline=0, coll=coll, major_seg=20, minor_seg=6)])
    shelf("s1", -1.9, 1.15, 1.3, ["black", "allblack", "white"])
    shelf("s2", -0.35, 1.72, 1.2, ["boot", "white", "boot"])
    shelf("s3", 1.05, 1.1, 1.3, ["white", "black", "allblack"])
    shelf("s4", 2.45, 1.75, 1.2, ["black", "bag", "black"])
    shelf("s5", 3.9, 1.2, 1.3, ["allblack", "white", "black"])
    shelf("s6", -1.6, 2.35, 0.8, ["bag", "boot"])
    shelf("s7", 1.2, 2.45, 0.9, ["boot", "boot"])
    shelf("b1", -2.0, 1.15, 1.35, ["black", "white", "black"], True)
    shelf("b2", -0.75, 1.75, 0.95, ["boot", "allblack"], True)
    shelf("b3", 0.5, 1.2, 1.1, ["white", "black"], True)
    # block furniture: white, cream, one covered in brown hide; the crystal; camel-fur stool
    _block(coll, "f1", -1.95, 0.35, 78, 1.55, 0.72, 0.5, _m("fw", "#F4F3EF", rough=0.55))
    _block(coll, "f2", -0.95, 3.35, 12, 1.5, 0.75, 0.5, _m("fc", "#E9DDB9", rough=0.6))
    _block(coll, "f3", -2.05, -2.9, 84, 1.5, 0.62, 0.48, _m("fh", "#5A3A24", pattern="fur", rough=0.95, contrast=0.4))
    G.pair(coll, "f1a", "black", (-1.93, 0.0, 0.505), yaw=62, k=1.0)
    G.pair(coll, "f1b", "white", (-1.98, 0.68, 0.505), yaw=48, k=1.0)
    for k, x in enumerate((-1.3, -0.62)):
        G.pair(coll, f"f2{k}", ["allblack", "black"][k], (x, 3.28 + 0.12 * k, 0.505), yaw=[-22, 28][k], k=1.0)
    for k in range(13):
        a, t = k * 2.4, 0.12 + 0.024 * k
        hgt = 0.75 - 0.03 * k
        c = cone(f"cry{k}", 0.13 - 0.004 * k, hgt, (0.55 + t * math.cos(a), 5.1 + t * math.sin(a), hgt / 2), None, mat=_m("cry", "#DCE6EA", rough=0.05, metallic=0.1), outline=0.003, coll=coll, verts=6, r2=0.035)
        c.rotation_euler = (0.35 * math.sin(a) * -1, 0.35 * math.cos(a), k)
    # plinth of raw concrete near the middle: one pair for the close-up
    px, py = 0.62, 1.3
    if opts.get("rack") != "noplinth":
        box("pli", (0.5, 0.5, 0.95), (px, py, 0.475), None, mat=_m("sconc2", "#A9A9A5", pattern="concrete", rough=0.75, contrast=0.25), bevel=0.004, outline=0.005, coll=coll)
        G.single(coll, "hero", "black", (px - 0.075, py, 0.952), (0, 0, 84), 1.25)
        _spot(coll, "plis", (px - 0.5, py - 2.0, h - 0.3), (px, py, 1.1), energy=150, color=(1, 0.99, 0.96), size_deg=22)
    # mirrors leaning, customers, staff
    box("mr", (1.0, 0.04, 2.3), (-0.1, y1 - 0.1, 1.2) if False else (1.02, y1 - 0.12, 1.25), None, mat=_m("mirror", "#C9D4DA", metallic=1.0, rough=0.04), bevel=0.003, outline=0.005, coll=coll, rot=(-0.05, 0, 0))
    c1 = _guy(coll, "c1", -0.35, 4.25, -20, 601, "#17171A")
    c2 = _guy(coll, "c2", cx0 + 0.6, ys + 6 * ry, 10, 612, "#23262B")
    c2.location.z = rz * 7
    c3 = _guy(coll, "c3", -2.2, 2.0, 90, 623, "#E9E5DA", prop="busy")
    lights(sky="#F2F5F8", ambient=0.5, sun_color="#FFFFFF", sun_energy=0.08, sun_angle=(46, 0, 20), fill=False)
    area_light("top", (-0.4, 0.6, h - 0.15), energy=175, size=4.4, color="#FFFFFF", rot=(0, 0, 0))
    area_light("top2", (-0.4, 4.2, h - 0.15), energy=80, size=3.0, color="#FFFFFF", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -5.2, 2.7), energy=230, size=3.4, color="#FFFCF6", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (-0.35, 2.5, 0), "stairs": (0.95, 0.1, -25), "shelves": (-1.25, 0.9, 40), "browse": (0.3, 3.4, 20), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"plinth": (px + 0.0, py, 1.12), "sole": (px, py, 1.0), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.3, 1.75), "target": (0, 1.8, 1.6)}}


# ================================================================ 5. the Palais Royal arcade
def _archwall(coll, n, x, y, W_, H_, aw, spring, mat, s, d=0.3):
    """One bay of wall in the YZ plane with an arched opening aw wide springing at a height; s = side the face looks to."""
    pts_o, pts_i = [], []
    N = 14
    for i in range(N + 1):
        a = math.pi * i / N
        pts_i.append((y - aw / 2 * math.cos(a), spring + aw / 2 * math.sin(a)))
    top = H_
    for i, (yy, zz) in enumerate(pts_i):
        pts_o.append((y - W_ / 2 + W_ * i / N, top))
    vs, fs = [], []
    for xx in (x, x + d * -s):
        vs += [(xx, a, b) for a, b in pts_i] + [(xx, a, b) for a, b in pts_o]
    M = 2 * (N + 1)
    for q in (0, M):
        for i in range(N):
            f = (q + i, q + i + 1, q + N + 1 + i + 1, q + N + 1 + i)
            fs.append(f if q == 0 else f[::-1])
    for i in range(N):
        fs.append((i, i + M, i + 1 + M, i + 1))
    me = bpy.data.meshes.new(n)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    o = bpy.data.objects.new(n, me)
    coll.objects.link(o)
    pw = (W_ - aw) / 2
    _many(coll, n + "p", [((d, pw, spring), (x - s * d / 2, y + q * (aw / 2 + pw / 2), spring / 2), 0) for q in (-1, 1)] + [((d, 0.001 + pw * 0.0, 0.001), (x, y, 0.001), 0)], mat)
    # the two side fillets between pier and the arch wall edge
    _many(coll, n + "q", [((d * 0.98, pw * 0.98, H_ - spring), (x - s * d / 2, y + q * (aw / 2 + pw / 2), spring + (H_ - spring) / 2), 0) for q in (-1, 1)], mat)
    return o


def gb_palais(coll, opts):
    rnd = random.Random(1784)
    blk, st = _std()
    stone, stoned = _m("pst", "#D8C6A2", pattern="concrete", rough=0.85, contrast=0.2), _m("pstd", "#C2AE88", pattern="concrete", rough=0.9, contrast=0.25)
    XL, XR, H_, W_ = -2.35, 2.05, 4.5, 2.35
    y0, nb = -7.0, 13
    y1 = y0 + nb * W_
    plane("floor", 9, y1 - y0 + 2, (0.6, (y0 + y1) / 2, 0), mat=_m("pfl", "#A9ABAD", pattern="concrete", rough=0.45, contrast=0.2), coll=coll)
    _many(coll, "pj", [((4.6, 0.01, 0.002), (-0.15, y0 + k * 0.6, 0.002), 0) for k in range(int((y1 - y0) / 0.6))] + [((0.01, 0.6, 0.002), (-2.2 + q * 0.9 + 0.45 * (k % 2), y0 + k * 0.6 + 0.3, 0.002), 0) for k in range(int((y1 - y0) / 0.6)) for q in range(5)], _m("pjn", "#77797C", rough=0.9))
    # garden side seen through the arches
    _pic(coll, "gdn", "garden", 34, 9.5, (XR + 7.0, 9.0, 3.7), rot=(HP, 0, -HP), emission=0.85)
    plane("grv", 7, 34, (XR + 3.7, 9, 0.004), mat=_m("gravel", "#D3C6A8", pattern="concrete", rough=0.95, contrast=0.25), coll=coll)
    for k in range(nb):
        y = y0 + (k + 0.5) * W_
        far = k > 8
        # right: open arches, piers with a moulded capital, iron railing with gilt spears
        _archwall(coll, f"ar{k}", XR, y, W_, H_, 1.55, 2.75, stone, -1, d=0.5)
        for q in (-1, 1):
            yy = y + q * (0.775 + 0.2)
            box(f"cp{k}{q}", (0.6, 0.46, 0.1), (XR + 0.25, yy, 2.72), None, mat=stone, bevel=0.02, outline=0.004, coll=coll)
            box(f"cq{k}{q}", (0.56, 0.43, 0.06), (XR + 0.25, yy, 2.62), None, mat=stoned, bevel=0.01, outline=0.002, coll=coll)
            box(f"bs{k}{q}", (0.6, 0.46, 0.42), (XR + 0.25, yy, 0.21), None, mat=_m("pbase", "#6E6B66", pattern="concrete", rough=0.8, contrast=0.3), bevel=0.012, outline=0.004, coll=coll)
        # pilaster up to the beam, both sides
        for x, s in ((XR, -1), (XL, 1)):
            box(f"pi{k}{x}", (0.12, 0.34, H_ - 0.35), (x + s * 0.05, y - W_ / 2, (H_ - 0.35) / 2), None, mat=stone, bevel=0.01, outline=0.004, coll=coll)
            box(f"pc{k}{x}", (0.24, 0.5, 0.12), (x + s * 0.08, y - W_ / 2, H_ - 0.5), None, mat=stone, bevel=0.03, outline=0.004, coll=coll)
            box(f"pd{k}{x}", (0.18, 0.42, 0.08), (x + s * 0.06, y - W_ / 2, H_ - 0.62), None, mat=stoned, bevel=0.02, outline=0.003, coll=coll)
            box(f"pb{k}{x}", (0.2, 0.42, 0.45), (x + s * 0.06, y - W_ / 2, 0.225), None, mat=_m("pbase", "#6E6B66", pattern="concrete", rough=0.8, contrast=0.3), bevel=0.012, outline=0.004, coll=coll)
        if not far and k % 3 != 1:
            _many(coll, f"rl{k}", [((0.022, 0.022, 1.12), (XR + 0.3, y - 0.72 + q * 0.12, 0.58), 0) for q in range(13)] + [((0.035, 1.55, 0.035), (XR + 0.3, y, z), 0) for z in (0.12, 1.02)], blk)
            for q in range(13):
                cone(f"sp{k}{q}", 0.022, 0.1, (XR + 0.3, y - 0.72 + q * 0.12, 1.2), None, mat=_m("gilt", "#D9A63E", metallic=0.8, rough=0.3), outline=0, coll=coll, verts=8, r2=0.0)
        # ceiling bay: beam, moulded coffer
        box(f"bm{k}", (XR - XL + 0.2, 0.36, 0.3), ((XL + XR) / 2, y - W_ / 2, H_ - 0.15), None, mat=stoned, bevel=0.015, outline=0.004, coll=coll)
        box(f"bn{k}", (XR - XL + 0.2, 0.46, 0.07), ((XL + XR) / 2, y - W_ / 2, H_ - 0.05), None, mat=stone, bevel=0.01, outline=0.003, coll=coll)
        plane(f"cf{k}", XR - XL, W_, ((XL + XR) / 2, y, H_), (math.pi, 0, 0), mat=_m("pcf", "#DDCDAE", pattern="plaster", rough=0.9, contrast=0.12), coll=coll)
        for a, b, t in ((3.1, 1.35, 0.07), (2.7, 1.0, 0.035)):
            _many(coll, f"mo{k}{a}", [((a, t, 0.05), ((XL + XR) / 2, y + q * b / 2, H_ - 0.025), 0) for q in (-1, 1)] + [((t, b, 0.05), ((XL + XR) / 2 + q * a / 2, y, H_ - 0.025), 0) for q in (-1, 1)], stone)
        # hanging lanterns in every other bay
        if k % 2 == 0:
            lx, lz = (XL + XR) / 2, 3.35
            _seg(coll, f"lc{k}", (lx, y, H_), (lx, y, lz + 0.42), 0.01, blk)
            for q in range(6):
                a = q * math.pi / 3
                _seg(coll, f"lf{k}{q}", (lx + 0.17 * math.cos(a), y + 0.17 * math.sin(a), lz + 0.2), (lx + 0.11 * math.cos(a), y + 0.11 * math.sin(a), lz - 0.2), 0.008, blk)
            cone(f"lt{k}", 0.2, 0.18, (lx, y, lz + 0.3), None, mat=blk, outline=0.003, coll=coll, verts=6, r2=0.03)
            cylinder(f"lb{k}", 0.12, 0.04, (lx, y, lz - 0.21), None, mat=blk, outline=0.002, coll=coll, verts=6)
            sphere(f"ll{k}", 0.085, (lx, y, lz), (1, 1, 1.4), None, mat=_m("lglow", "#FFE3AE", emission=5), outline=0, coll=coll, segs=16).visible_shadow = False
            if k < 8:
                _point(coll, f"lp{k}", (lx, y, lz - 0.3), 26, (1, 0.86, 0.64))
        # left: shop bay: stone arch, fanlight window over a black fascia, shopfront
        _archwall(coll, f"al{k}", XL, y, W_, H_, 1.6, 2.95, stone, 1, d=0.3)
        fan = [((0.05, 0.05, 0.78), (XL - 0.2, y + q * 0.4, 3.32), 0) for q in (-1, 0, 1)] + [((0.05, 1.6, 0.06), (XL - 0.2, y, z), 0) for z in (2.97, 3.32)]
        _many(coll, f"fn{k}", fan, _m("pfan", "#F1ECE0", rough=0.6))
        box(f"fg{k}", (0.02, 1.62, 0.9), (XL - 0.27, y, 3.35), None, mat=_m("pglow2" if k % 3 else "pglow1", "#FFDFA6" if k % 3 else "#8FA3AE", emission=1.1 if k % 3 else 0.2), bevel=0, outline=0, coll=coll)
        box(f"fa{k}", (0.16, 1.66, 0.36), (XL - 0.02, y, 2.72), None, mat=blk, bevel=0.01, outline=0.004, coll=coll)
        box(f"fal{k}", (0.17, 1.5, 0.02), (XL - 0.02, y, 2.55), None, mat=_m("lglow", "#FFE3AE", emission=5), bevel=0, outline=0, coll=coll)
        _many(coll, f"sf{k}", [((0.09, 0.08, 2.5), (XL - 0.04, y + q * 0.78, 1.25), 0) for q in (-1, 1)] + [((0.09, 1.6, 0.42), (XL - 0.04, y, 0.21), 0), ((0.07, 0.05, 2.1), (XL - 0.04, y + 0.18, 1.5), 0)], blk)
        box(f"sr{k}", (0.03, 1.6, 2.2), (XL - 1.05, y, 1.5), None, mat=_m(f"pin{k % 3}", ["#E9E2D2", "#C9CBCB", "#8E6B4A"][k % 3], emission=0.35), bevel=0, outline=0, coll=coll)
        for q in (-1, 1):
            box(f"sw{k}{q}", (1.0, 0.03, 2.2), (XL - 0.55, y + q * 0.8, 1.5), None, mat=_m("pinw", "#D9D3C4"), bevel=0, outline=0, coll=coll)
        box(f"sb{k}", (1.0, 1.55, 0.06), (XL - 0.55, y, 0.42), None, mat=_m("pinw", "#D9D3C4"), bevel=0, outline=0, coll=coll)
        if not far:
            box(f"gls{k}", (0.012, 1.5, 2.05), (XL - 0.02, y, 1.5), None, mat=_glass_mat(), bevel=0, outline=0, coll=coll)
            _point(coll, f"sl{k}", (XL - 0.4, y, 2.35), 16, (1, 0.93, 0.8), r=0.2)
        # the display: Geobaskets on concrete steps in three windows, coats, vases and books in the others
        if k in (2, 3, 4, 5):
            for q, (dy, dz, v) in enumerate(((-0.45, 0.35, "black"), (0.05, 0.75, "white"), (0.5, 0.5, "allblack"))):
                v = VAR[(q + k) % 3]
                box(f"db{k}{q}", (0.42, 0.42, dz), (XL - 0.4, y + dy, 0.45 + dz / 2), None, mat=_m("sconc2", "#A9A9A5", pattern="concrete", rough=0.75, contrast=0.25), bevel=0.004, outline=0.004, coll=coll)
                G.pair(coll, f"dg{k}{q}", v, (XL - 0.38, y + dy, 0.45 + dz), yaw=62 + 14 * q, k=1.05, gap=0.066)
            _garment(coll, f"dc{k}", XL - 0.85, y + 0.3, 2.45, 75, "#17171A", L=0.95)
        elif not far:
            for q in range(5):
                cylinder(f"vs{k}{q}", 0.07 + 0.02 * (q % 2), 0.2 + 0.09 * (q % 3), (XL - 0.35 - 0.12 * (q % 2), y - 0.6 + q * 0.3, 0.55 + 0.045 * (q % 3)), ["#8E1D22", "#C9A24A", "#2F5F6E", "#E9E5DA", "#17171A"][(q + k) % 5], outline=0.003, coll=coll, r2=0.05)
        box(f"stepb{k}", (0.3, 1.7, 0.1), (XL + 0.1, y, 0.05), None, mat=_m("pstep", "#D9D4C8", pattern="concrete", rough=0.7), bevel=0.01, outline=0.003, coll=coll)
    # far end of the arcade: a last stone arch with the garden and a lantern of daylight behind it
    _pic(coll, "gend", "garden", 9, 5.0, (-0.15, y1 + 1.5, 2.4), emission=1.0)
    for q in (-1, 1):
        box(f"end{q}", (1.1, 0.4, H_), ((XL + XR) / 2 + q * 1.75, y1, H_ / 2), None, mat=stone, bevel=0.01, outline=0.004, coll=coll)
    box("endt", (4.6, 0.4, 1.1), ((XL + XR) / 2, y1, H_ - 0.55), None, mat=stone, bevel=0.01, outline=0.004, coll=coll)
    # hanging shop signs without names, garden chairs, planters, pigeons, passers-by
    for k, yy in enumerate((0.05, 4.75)):
        _seg(coll, f"hs{k}", (XL, yy, 2.35), (XL + 0.55, yy, 2.35), 0.012, blk)
        cylinder(f"hd{k}", 0.17, 0.03, (XL + 0.38, yy, 2.12), None, mat=[_m("gilt", "#D9A63E", metallic=0.8, rough=0.3), blk][k], rot=(HP, 0, 0), outline=0.004, coll=coll)
    grn = _m("pgrn", "#5E8272", rough=0.45)
    for k, (x, y, yaw) in enumerate(((1.55, 1.0, -70), (1.6, 1.85, -110), (1.5, 4.4, -80))):
        c = _root(coll, f"gc{k}", (x, y, 0), yaw)
        _kit(coll, c, f"gc{k}", [_many(coll, f"gc{k}m", [((0.035, 0.42, 0.014), (-0.2 + q * 0.066, 0, 0.44), 0) for q in range(7)] + [((0.44, 0.014, 0.035), (0, 0.24, 0.62 + q * 0.075), 0) for q in range(4)] + [((0.022, 0.022, 0.44), (sx * 0.2, -0.2, 0.22), 0) for sx in (-1, 1)] + [((0.022, 0.022, 0.88), (sx * 0.2, 0.23, 0.44), 0) for sx in (-1, 1)], grn)])
    for k, yy in enumerate((-0.35, 3.1, 6.6)):
        box(f"plb{k}", (0.42, 0.42, 0.42), (XL + 0.38, yy, 0.21), None, mat=blk, bevel=0.01, outline=0.004, coll=coll)
        sphere(f"plt{k}", 0.3, (XL + 0.38, yy, 0.72), (1, 1, 1), None, mat=_m("bush", "#4C7539", pattern="fur", rough=0.95, contrast=0.4), outline=0.004, coll=coll, segs=20)
    for k in range(6):
        x, y, a = rnd.uniform(0.6, 1.6), rnd.uniform(2.2, 5.5), rnd.uniform(0, 6)
        g_ = _root(coll, f"pg{k}", (x, y, 0), math.degrees(a))
        _kit(coll, g_, f"pg{k}", [sphere(f"pg{k}b", 0.06, (0, 0, 0.1), (0.8, 1.5, 0.85), "#7C828A", outline=0.002, coll=coll, segs=14), sphere(f"pg{k}h", 0.03, (0, -0.08, 0.17), (1, 1, 1), "#56606B", outline=0.001, coll=coll, segs=12), cone(f"pg{k}k", 0.008, 0.025, (0, -0.115, 0.168), "#D9A63E", rot=(HP, 0, 0), outline=0, coll=coll, r2=0.0)] + [_many(coll, f"pg{k}l", [((0.006, 0.006, 0.06), (s * 0.02, 0, 0.03), 0) for s in (-1, 1)], _m("pgl", "#C8605A"))])
    for k, (x, y, yaw, c, hat) in enumerate(((-1.35, 5.2, 90, "#17171A", None), (0.75, 7.4, 180, "#7B2C3A", "#17171A"), (0.35, 7.7, 175, "#5A6B7E", None), (-0.8, 10.5, 10, "#23262B", None), (1.0, 13.0, 0, "#C9B48E", "#A3262B"))):
        _guy(coll, f"ps{k}", x, y, yaw, 860 + k, c, hat=hat)
    lights(sky="#E3EBF2", ambient=0.45, sun_color="#FFEBC8", sun_energy=2.1, sun_angle=(52, 0, 118), fill=False)
    area_light("front_soft", (0.3, -6.0, 2.7), energy=250, size=3.2, color="#FFF4E2", rot=(R(72), 0, 0))
    area_light("in1", (0.4, 0.6, 3.1), energy=55, size=2.4, color="#FFF0D6", rot=(0, 0, 0))
    area_light("in2", (0.4, 5.4, 3.1), energy=55, size=2.4, color="#FFF0D6", rot=(0, 0, 0))
    if opts.get("rack") == "shoe_low":
        _spot(coll, "low", (0.6, -3.0, 1.3), (0, -0.6, 0.2), energy=130, color=(1, 0.97, 0.92), size_deg=36)
    return {"marks": {"center": (0, -0.7, 0), "far": (-0.15, 2.8, 0), "window": (-1.1, 0.7, 40), "arch": (1.05, 0.4, -30), "pass_a": (0.9, 4.2, 0), "pass_b": (-0.5, 9.0, 0), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"window": (XL - 0.4, y0 + 3.5 * W_, 1.4), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.4, 1.7), "target": (0, 2.2, 1.7)}}
