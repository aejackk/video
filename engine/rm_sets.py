"""Five sets for the Rick Owens Ramones video, all from photos and descriptions of the real places: the CBGB club on the
Bowery in 1974 (inside, and the street front at night), the January 2021 show at the Tempio Votivo on the Lido of
Venice, the Los Angeles store in the old ribbon factory, and the beach cabins of the Lido. No club name, band or brand
marks are drawn; flyers carry invented names."""
import math
import random

import bpy

import ram_shoe as G
from ac_sets import _root
from ar_sets import _bottles, _garment, _many
from cdg_sets import _guy, _pic, _sheet
from common import box, capsule, cylinder, plane, sphere, toon, torus
from gat_sets import _face, _kit, _point, _shell
from gb_sets import _curves, _smoke, _smoke_mat, cone
from look import area_light, lights
from sets import _glass_mat, _seg, _spot, person

HP = math.pi / 2
R = math.radians


def _m(name, col, **k):
    return toon(col, name="rm_" + name, **k)


def _std():
    return _m("blk", "#17171A", rough=0.35), _m("steel", "#B9BEC4", metallic=0.9, rough=0.28)


def _legs(coll, n, x, y, w, d, h, mat, t=0.05):
    return _many(coll, n, [((t, t, h), (x + sx * (w / 2 - t), y + sy * (d / 2 - t), h / 2), 0) for sx in (-1, 1) for sy in (-1, 1)], mat)


def _amp(coll, n, x, y, z, yaw=0.0, s=1.0, grille="#4A4640"):
    r = _root(coll, n, (x, y, z), yaw)
    blk, st = _std()
    ps = [box(n + "c", (0.62 * s, 0.32 * s, 0.7 * s), (0, 0, 0.35 * s), None, mat=_m("tolex", "#1B1B1E", pattern="leather", rough=0.6), bevel=0.015, outline=0.004, coll=coll),
          box(n + "g", (0.54 * s, 0.012, 0.52 * s), (0, -0.162 * s, 0.32 * s), None, mat=_m("gril" + grille, grille, pattern="canvas", rough=0.95), bevel=0, outline=0, coll=coll),
          box(n + "p", (0.54 * s, 0.014, 0.08 * s), (0, -0.162 * s, 0.63 * s), None, mat=st, bevel=0, outline=0, coll=coll),
          _many(coll, n + "k", [((0.022 * s, 0.02, 0.022 * s), ((q - 3) * 0.065 * s, -0.172 * s, 0.63 * s), 0) for q in range(7)], blk),
          sphere(n + "l", 0.012 * s, (0.24 * s, -0.175 * s, 0.63 * s), (1, 1, 1), None, mat=_m("jewel", "#FF3020", emission=6), outline=0, coll=coll, segs=8)]
    return _kit(coll, r, n, ps)


def _guitar(coll, n, loc, yaw, col, tilt=-0.18):
    r = _root(coll, n, loc, yaw)
    r.rotation_euler.x = tilt
    blk, st = _std()
    m = _m("gtr" + col, col, rough=0.18)
    ps = [sphere(n + "a", 0.17, (0, 0, 0.2), (1, 0.16, 0.95), None, mat=m, outline=0.004, coll=coll, segs=20), sphere(n + "b", 0.125, (0.015, 0, 0.4), (1, 0.2, 1), None, mat=m, outline=0.004, coll=coll, segs=20),
          box(n + "pg", (0.13, 0.006, 0.2), (0.035, -0.028, 0.28), "#F2EFE6", bevel=0.02, outline=0, coll=coll), box(n + "n", (0.045, 0.025, 0.62), (0, -0.012, 0.8), None, mat=_m("neck", "#C08A4E", pattern="wood", rough=0.4), bevel=0.004, outline=0.002, coll=coll),
          box(n + "h", (0.075, 0.02, 0.15), (0.01, -0.005, 1.17), None, mat=_m("neck", "#C08A4E", pattern="wood", rough=0.4), bevel=0.01, outline=0.002, coll=coll),
          _many(coll, n + "s", [((0.0018, 0.002, 0.95), ((q - 2.5) * 0.006, -0.036, 0.68), 0) for q in range(6)] + [((0.09, 0.012, 0.022), (0, -0.034, z), 0) for z in (0.2, 0.3, 0.4)], st)]
    return _kit(coll, r, n, ps)


def _mic(coll, n, x, y, z, h=1.35):
    blk, st = _std()
    cylinder(n + "b", 0.13, 0.03, (x, y, z + 0.015), None, mat=blk, outline=0.002, coll=coll)
    cylinder(n + "p", 0.011, h, (x, y, z + h / 2), None, mat=st, outline=0, coll=coll, verts=10)
    cylinder(n + "m", 0.018, 0.14, (x, y - 0.03, z + h + 0.02), None, mat=blk, rot=(1.1, 0, 0), outline=0.001, coll=coll, verts=12)
    sphere(n + "h", 0.03, (x, y - 0.1, z + h + 0.055), (1, 1, 1), None, mat=st, outline=0.001, coll=coll, segs=12)


def _drums(coll, n, x, y, z, col="#C9C2B2"):
    blk, st = _std()
    m = _m("shell" + col, col, rough=0.2)
    sk = _m("skin", "#F2EEE2", rough=0.6)
    def drum(k, r_, h, loc, rot=(0, 0, 0)):
        cylinder(f"{n}d{k}", r_, h, loc, None, mat=m, rot=rot, outline=0.004, coll=coll, verts=32)
        cylinder(f"{n}s{k}", r_ * 0.97, h + 0.012, loc, None, mat=sk, rot=rot, outline=0, coll=coll, verts=32)
        for e in (-1, 1):
            d = (0, -e * h / 2, 0) if rot[0] else (0, 0, e * h / 2)
            torus(f"{n}h{k}{e}", r_, 0.012, tuple(a + b for a, b in zip(loc, d)), None, mat=st, rot=rot, outline=0, coll=coll, major_seg=32, minor_seg=6)
    drum(0, 0.3, 0.42, (x, y, z + 0.3), (HP, 0, 0))
    drum(1, 0.16, 0.22, (x - 0.18, y + 0.08, z + 0.78), (0.3, 0, 0))
    drum(2, 0.17, 0.24, (x + 0.2, y + 0.08, z + 0.78), (0.3, 0, 0))
    drum(3, 0.21, 0.36, (x + 0.55, y + 0.25, z + 0.38))
    drum(4, 0.18, 0.14, (x - 0.5, y + 0.2, z + 0.58))
    for k, (dx, dy, dz, rr) in enumerate(((-0.62, 0.35, 1.12, 0.21), (0.62, 0.4, 1.2, 0.25), (-0.78, 0.0, 0.84, 0.17))):
        _seg(coll, f"{n}c{k}", (x + dx, y + dy, z), (x + dx, y + dy, z + dz), 0.01, st)
        cylinder(f"{n}y{k}", rr, 0.008, (x + dx, y + dy, z + dz), None, mat=_m("brass", "#D9A63E", metallic=0.95, rough=0.25), rot=(0.18, 0.1, 0), outline=0.002, coll=coll, verts=32)
    cylinder(n + "t", 0.16, 0.08, (x, y + 0.55, z + 0.5), None, mat=blk, outline=0.003, coll=coll)
    _seg(coll, n + "tl", (x, y + 0.55, z), (x, y + 0.55, z + 0.48), 0.02, st)


def _punk(coll, n, x, y, yaw, seed, hat=None, prop=None, seated=False, top="#141418", studs=True):
    """Someone in the crowd: black biker jacket with lapels and zips, blue jeans, canvas high tops."""
    r = _guy(coll, n, x, y, yaw, seed, top, prop=prop, seated=seated, hat=hat)
    hip = 0.47 if seated else 0.84
    blk, st = _std()
    if top == "#141418":
        ps = [box(n + "tee", (0.09, 0.01, 0.2), (0, -0.147, hip + 0.42), "#F2EFE6", bevel=0.004, outline=0, coll=coll), _many(coll, n + "zp", [((0.006, 0.012, 0.3), (0.055, -0.147, hip + 0.38), 0.0), ((0.07, 0.012, 0.007), (-0.09, -0.138, hip + 0.32), 0)], st)]
        for s in (-1, 1):
            ps.append(box(f"{n}lp{s}", (0.055, 0.014, 0.13), (s * 0.062, -0.143, hip + 0.49), None, mat=_m("lapel", "#26262B", pattern="leather", rough=0.3), bevel=0.006, outline=0.002, coll=coll, rot=(0, s * 0.45, 0)))
        _kit(coll, r, n + "k", ps)
    return r


def _bob(o, f0, amp, per, rot=0.0):
    """Nod or sway in time, so nobody stands frozen."""
    z, ry = o.location.z, o.rotation_euler.y
    for f in range(0, 301, 5):
        ph = f / per * 2 * math.pi + f0
        o.location.z = z + amp * abs(math.sin(ph))
        o.rotation_euler.y = ry + rot * math.sin(ph)
        o.keyframe_insert("location", index=2, frame=f)
        o.keyframe_insert("rotation_euler", index=1, frame=f)


# ================================================================ 1. inside the club, 1974
def rm_club(coll, opts):
    rnd = random.Random(816)
    w, y0, y1, h = 6.0, -6.0, 7.2, 3.3
    blk, st = _std()
    raw = _m("raw", "#A97B4C", pattern="wood", rough=0.8, contrast=0.35)
    _shell(coll, w, y0, y1, h, _m("cf", "#4A3628", pattern="planks", scale=1.4, rough=0.55, contrast=0.45), _m("cw", "#4E3F37", pattern="plaster", rough=0.95, contrast=0.35), _m("cc", "#1E1B1C", rough=0.95))
    for k in range(2):
        _pic(coll, f"wl{k}", "wallL", 6.6, 1.93, (-w / 2 + 0.015, -2.7 + 6.6 * k, 1.75), rot=(HP, 0, HP))
    _many(coll, "wsc", [((0.03, 13.2, 0.12), (-w / 2 + 0.02, 0.6, 0.78), 0), ((0.03, 13.2, 0.1), (-w / 2 + 0.02, 0.6, 0.05), 0)], raw)
    # ceiling: beams, pipes, ducts and hanging cables
    _many(coll, "bm", [((w, 0.16, 0.2), (0, -5 + q * 1.5, h - 0.1), 0) for q in range(9)], _m("cbm", "#33261E", pattern="wood", rough=0.8))
    for k, (x, r_, c) in enumerate(((-2.2, 0.05, "#6B625A"), (-2.05, 0.03, "#8A5A3C"), (1.55, 0.09, "#7C8086"), (2.5, 0.06, "#6B625A"))):
        cylinder(f"pp{k}", r_, 13, (x, 0.6, h - 0.32), c, rot=(HP, 0, 0), outline=0.003, coll=coll, verts=14)
    # stage across the back: carpet, gear, graffiti wall, red cans
    sy, sz = 4.75, 0.42
    box("stg", (4.5, 2.4, sz), (-0.7, sy + 1.2, sz / 2), None, mat=_m("stgb", "#17171A", pattern="planks", rough=0.7), bevel=0.01, outline=0.006, coll=coll)
    box("stgc", (4.3, 2.2, 0.012), (-0.7, sy + 1.22, sz + 0.006), None, mat=_m("carpet", "#6B2A2E", pattern="fleece", rough=1.0, contrast=0.4), bevel=0, outline=0, coll=coll)
    _many(coll, "stgl", [((4.5, 0.02, 0.05), (-0.7, sy - 0.005, sz - 0.03), 0)] + [((0.05, 0.02, sz), (-2.9 + q * 0.55, sy - 0.006, sz / 2), 0) for q in range(9)], raw)
    _pic(coll, "sbk", "stageback", 5.4, 2.7, (-0.4, y1 - 0.02, 1.8))
    _drums(coll, "kit", -0.75, 6.15, sz)
    for k, (x, y, yaw, s, g) in enumerate(((-2.35, 6.6, 12, 1.0, "#4A4640"), (-2.35, 6.62, 12, 1.0, "#4A4640"), (0.75, 6.62, -10, 1.0, "#6B5A3E"), (1.15, 5.75, -25, 0.75, "#8A7A5A"))):
        _amp(coll, f"am{k}", x, y, sz + (0.7 if k == 1 else 0), yaw, s, g)
    for k, x in enumerate((-1.75, -0.75, 0.35)):
        _mic(coll, f"mc{k}", x, 5.1, sz)
    _guitar(coll, "g0", (-1.75, 6.35, sz + 0.01), 14, "#EFE9DA")
    _guitar(coll, "g1", (0.28, 6.4, sz + 0.01), -12, "#7A1B20")
    _guitar(coll, "g2", (1.2, 6.25, sz + 0.01), -30, "#1B2F5A")
    for k in range(5):  # cables looping over the stage
        a, b = (-1.8 + k * 0.6, 5.1), (-2.2 + k * 0.75, 6.4)
        for q in range(8):
            f = lambda t: (a[0] + (b[0] - a[0]) * t + 0.12 * math.sin(t * 7 + k), a[1] + (b[1] - a[1]) * t, sz + 0.02)
            _seg(coll, f"cb{k}{q}", f(q / 8), f((q + 1) / 8), 0.009, blk)
    # PA stacks either side
    for s, x in ((-1, -2.62), (1, 1.75)):
        for q in range(2):
            box(f"pa{s}{q}", (0.55, 0.5, 0.75), (x, sy - 0.05, sz + 0.38 + q * 0.77 if s > 0 else 0.38 + q * 0.77), None, mat=_m("pa", "#1B1A1C", pattern="wood", rough=0.7), bevel=0.012, outline=0.005, coll=coll)
            z = (sz if s > 0 else 0) + 0.38 + q * 0.77
            cylinder(f"pc{s}{q}", 0.2, 0.02, (x, sy - 0.305, z), None, mat=_m("cone", "#3A3836", rough=0.8), rot=(HP, 0, 0), outline=0.003, coll=coll)
            sphere(f"pd{s}{q}", 0.07, (x, sy - 0.31, z), (1, 0.4, 1), None, mat=blk, outline=0, coll=coll, segs=14)
    # lighting bar with cans
    cylinder("lbar", 0.025, 4.6, (-0.6, 4.55, 2.92), None, mat=st, rot=(0, HP, 0), outline=0.001, coll=coll, verts=12)
    for k in range(7):
        x, c = -2.6 + k * 0.66, ["#FF2A1E", "#FF9A2E", "#FF2A1E", "#3A6BFF", "#FF2A1E", "#FF9A2E", "#D83AFF"][k]
        cylinder(f"cn{k}", 0.09, 0.24, (x, 4.6, 2.76), None, mat=blk, rot=(-0.7, 0, 0), outline=0.003, coll=coll)
        cylinder(f"ce{k}", 0.075, 0.012, (x, 4.7, 2.665), None, mat=_m("gel" + c, c, emission=7.0), rot=(-0.7, 0, 0), outline=0, coll=coll).visible_shadow = False
        rgb = tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
        _spot(coll, f"cs{k}", (x, 4.72, 2.62), (x * 0.75 - 0.15, 6.4, 0.9), energy=150, color=rgb, size_deg=55)
    # the bar down the right, behind raw two-by-four partitions
    bx = 2.35
    box("bar", (0.6, 6.4, 1.05), (bx, 0.5, 0.525), None, mat=_m("barp", "#4A2F20", pattern="planks", rough=0.6, contrast=0.4), bevel=0.01, outline=0.005, coll=coll)
    box("bart", (0.76, 6.5, 0.06), (bx - 0.03, 0.5, 1.08), None, mat=_m("bart", "#7A4A2A", pattern="wood", rough=0.25, contrast=0.3), bevel=0.015, outline=0.005, coll=coll)
    cylinder("brl", 0.022, 6.3, (bx - 0.42, 0.5, 0.22), None, mat=_m("brass", "#D9A63E", metallic=0.95, rough=0.25), rot=(HP, 0, 0), outline=0.001, coll=coll, verts=12)
    _many(coll, "tbf", [((0.09, 0.045, h - 0.05), (bx - 0.36, y, h / 2), 0) for y in (-2.7, -1.1, 0.5, 2.1, 3.7)] + [((0.045, 6.4, 0.09), (bx - 0.36, 0.5, z), 0) for z in (2.3, 2.95)], raw)
    for k in range(6):
        y = -2.1 + k * 1.05
        cylinder(f"bs{k}", 0.17, 0.07, (bx - 0.72, y, 0.76), "#7A1B20", outline=0.004, coll=coll, bevel=0.02)
        for a in range(4):
            _seg(coll, f"bl{k}{a}", (bx - 0.72 + 0.08 * math.cos(a * HP), y + 0.08 * math.sin(a * HP), 0.73), (bx - 0.72 + 0.2 * math.cos(a * HP), y + 0.2 * math.sin(a * HP), 0), 0.012, st)
    _many(coll, "shv", [((0.22, 5.6, 0.03), (w / 2 - 0.13, 0.5, z), 0) for z in (1.35, 1.68, 2.01)], raw)
    BC = ["#3E6B3A", "#8A4A1E", "#D9A23E", "#2C4A6E", "#C9D4CE", "#7A1B20"]
    for r_ in range(3):
        for k in range(26):
            y, z = -2.2 + k * 0.215, 1.365 + r_ * 0.33
            c = BC[rnd.randrange(6)]
            cylinder(f"bt{r_}{k}", 0.036, 0.17, (w / 2 - 0.13, y, z + 0.085), None, mat=_m("gl" + c, c, rough=0.1), outline=0.0015, coll=coll, verts=14)
            cylinder(f"bn{r_}{k}", 0.013, 0.09, (w / 2 - 0.13, y, z + 0.21), None, mat=_m("gl" + c, c, rough=0.1), outline=0, coll=coll, verts=10)
    for k in range(13):  # beers and ashtrays on the bar
        y = -2.4 + k * 0.45
        if k % 3 == 2:
            cylinder(f"ash{k}", 0.055, 0.02, (bx - 0.2, y, 1.12), "#C9A24A", outline=0.002, coll=coll)
        else:
            cylinder(f"mg{k}", 0.036, 0.12, (bx - 0.18 + 0.05 * (k % 2), y, 1.17), None, mat=_m("beer", "#E0A02E", rough=0.1), outline=0.002, coll=coll)
            cylinder(f"mf{k}", 0.037, 0.022, (bx - 0.18 + 0.05 * (k % 2), y, 1.24), "#FBF6E8", outline=0, coll=coll)
    for k, (im, x, y, z, a, b, rz) in enumerate((("pkneon0", w / 2 - 0.03, -1.6, 2.62, 1.3, 0.52, -HP), ("pkneon1", w / 2 - 0.03, 0.6, 2.62, 0.8, 0.48, -HP), ("pkneon2", w / 2 - 0.03, 2.6, 2.62, 1.3, 0.52, -HP), ("pkneon3", -w / 2 + 0.05, -3.0, 2.55, 0.9, 0.5, HP))):
        _pic(coll, f"ne{k}", im, a, b, (x, y, z), rot=(HP, 0, rz), emission=2.6)
        _point(coll, f"nl{k}", (x + (-0.35 if x > 0 else 0.35), y, z - 0.1), 14, [(1, 0.25, 0.18), (0.25, 0.7, 1), (1, 0.7, 0.2), (1, 0.3, 0.65)][k])
    # tables with candles down the left, pool table, phone, cigarette machine, chalkboard
    for k, (x, y) in enumerate(((-2.2, 0.35), (-2.2, 1.95), (-2.2, 3.35))):
        cylinder(f"tt{k}", 0.36, 0.04, (x, y, 0.74), None, mat=_m("ttop", "#3A2418", pattern="wood", rough=0.35), outline=0.004, coll=coll)
        cylinder(f"tp{k}", 0.035, 0.72, (x, y, 0.36), None, mat=blk, outline=0.001, coll=coll)
        cylinder(f"tb{k}", 0.2, 0.03, (x, y, 0.015), None, mat=blk, outline=0.002, coll=coll)
        cylinder(f"cg{k}", 0.045, 0.1, (x, y, 0.81), None, mat=_m("candle", "#E0402A", emission=2.2), outline=0.001, coll=coll)
        _point(coll, f"cl{k}", (x, y, 0.95), 5, (1, 0.6, 0.3), r=0.04)
        _bottles(coll, f"tbt{k}", x + 0.12, y - 0.15, 0.76, 2, "#7A4A1E")
        for a in (-0.6, 2.4):
            cx, cy = x + 0.55 * math.cos(a), y + 0.55 * math.sin(a)
            c = _root(coll, f"ch{k}{a}", (cx, cy, 0), math.degrees(a) - 90)
            _kit(coll, c, f"ch{k}{a}", [_many(coll, f"ch{k}{a}m", [((0.36, 0.36, 0.035), (0, 0, 0.45), 0), ((0.36, 0.03, 0.2), (0, 0.17, 0.78), 0)] + [((0.03, 0.03, 0.45), (sx * 0.15, sy2 * 0.15, 0.225), 0) for sx in (-1, 1) for sy2 in (-1, 1)] + [((0.03, 0.03, 0.44), (sx * 0.15, 0.17, 0.66), 0) for sx in (-1, 1)], raw)])
    pl = (-1.95, -2.35)
    box("pol", (1.15, 1.95, 0.16), (pl[0], pl[1], 0.76), None, mat=_m("polw", "#5A3320", pattern="wood", rough=0.3), bevel=0.02, outline=0.005, coll=coll)
    box("polf", (0.96, 1.76, 0.012), (pl[0], pl[1], 0.842), None, mat=_m("felt", "#1F6B45", pattern="fleece", rough=1.0), bevel=0, outline=0, coll=coll)
    _legs(coll, "poll", pl[0], pl[1], 1.05, 1.85, 0.7, _m("polw", "#5A3320", pattern="wood", rough=0.3), 0.11)
    for k in range(11):
        sphere(f"pb{k}", 0.028, (pl[0] + rnd.uniform(-0.4, 0.4), pl[1] + rnd.uniform(-0.75, 0.75), 0.876), (1, 1, 1), ["#F2D25C", "#2C5FA8", "#C8322B", "#5A2E7A", "#E07A2E", "#2F7A52", "#7A1B20", "#17171A", "#F4F1EA"][k % 9], outline=0.001, coll=coll, segs=14)
    _seg(coll, "cue", (pl[0] - 0.4, pl[1] - 1.0, 0.89), (pl[0] + 0.25, pl[1] + 0.4, 0.89), 0.009, raw)
    cone("pls", 0.3, 0.2, (pl[0], pl[1], 1.95), None, mat=_m("lshade", "#1F5A3C", rough=0.3), outline=0.004, coll=coll, r2=0.07)
    _seg(coll, "plc", (pl[0], pl[1], h), (pl[0], pl[1], 2.0), 0.006, blk)
    _point(coll, "pll", (pl[0], pl[1], 1.8), 26, (1, 0.85, 0.6), r=0.22)
    ph = _root(coll, "ph", (-w / 2 + 0.12, -0.65, 1.35), 90)
    _kit(coll, ph, "ph", [box("phb", (0.24, 0.14, 0.4), (0, 0, 0), None, mat=blk, bevel=0.015, outline=0.004, coll=coll), box("phk", (0.12, 0.01, 0.13), (0.03, -0.075, -0.03), None, mat=st, bevel=0.003, outline=0, coll=coll), cylinder("phh", 0.022, 0.2, (-0.09, -0.09, 0.02), None, mat=_m("phg", "#2A2A2F", rough=0.3), outline=0.002, coll=coll)])
    _pic(coll, "chb", "pkchalk", 0.75, 0.96, (2.32, y1 - 0.05, 1.9))
    box("cig", (0.75, 0.42, 1.45), (2.3, 6.85, 0.72), None, mat=_m("cigm", "#B98A3A", metallic=0.3, rough=0.35), bevel=0.02, outline=0.005, coll=coll)
    _many(coll, "cigp", [((0.05, 0.04, 0.08), (2.04 + q * 0.075, 6.62, 0.75), 0) for q in range(8)], st)
    _many(coll, "cigw", [((0.055, 0.012, 0.1), (2.04 + q * 0.075, 6.635, 1.15), 0) for q in range(8)], _m("packs", "#F4F1EA"))
    # litter: set lists, caps, butts, spilled flyers
    for q in range(22):
        x, y = rnd.uniform(-2.6, 1.7), rnd.uniform(-1.2, 4.5)
        _pic(coll, f"lt{q}", f"fly{q % 4}", 0.17, 0.24, (x, y, 0.006 + q * 0.0004), rot=(0, 0, rnd.uniform(0, 6))) if q % 3 else cylinder(f"lc{q}", 0.016, 0.008, (x, y, 0.005), "#C9A24A", outline=0, coll=coll, verts=10)
    # crowd in front of the stage and at the bar
    spots = [(-1.65, 3.9, 172, None), (-1.0, 4.1, 188, None), (0.15, 4.05, 180, "phone"), (0.75, 3.75, 160, None), (1.2, 4.2, 176, None), (-1.35, 3.3, 180, None)]
    for k, (x, y, yaw, _) in enumerate(spots):
        g_ = _punk(coll, f"cr{k}", x, y, yaw, 300 + k * 7, top=["#141418", "#141418", "#5A6B7E", "#141418", "#7B2C3A", "#141418"][k])
        _bob(g_, k * 0.9, 0.035, 22, 0.05)
    _bob(_punk(coll, "br0", 1.55, -0.05, 60, 351), 0.4, 0.0, 60, 0.03)
    _bob(_punk(coll, "br1", 1.5, 1.05, 110, 362, top="#2F4A3A"), 1.4, 0.0, 70, 0.03)
    _bob(_punk(coll, "tb0", -2.62, 0.75, 60, 373, seated=True), 2.0, 0.0, 55, 0.04)
    _guy(coll, "bk", 2.78, 1.9, -90, 384, "#F2EFE6", prop="busy")
    lights(sky="#7A5A4C", ambient=0.62, sun_color="#FFFFFF", sun_energy=0.03, sun_angle=(50, 0, 0), fill=False)
    area_light("top", (-0.2, 0.8, h - 0.45), energy=125, size=3.4, color="#FFD0A0", rot=(0, 0, 0))
    area_light("front_soft", (0.2, -5.4, 2.4), energy=200, size=3.0, color="#FFE2C2", rot=(R(72), 0, 0))
    area_light("stagewash", (-0.6, 3.6, 2.9), energy=130, size=2.6, color="#FF9A78", rot=(R(58), 0, 0))
    area_light("wallwash", (-0.6, 1.6, 2.7), energy=70, size=3.0, color="#FFD8B0", rot=(0, R(62), 0))
    area_light("barwash", (0.6, 1.0, 2.7), energy=60, size=3.0, color="#FFC48A", rot=(0, R(-62), 0))
    area_light("rim", (-0.4, 3.9, 2.7), energy=90, size=2.0, color="#FF5A3A", rot=(R(-60), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (-0.1, 2.5, 0), "stage": (0.15, 2.9, 0), "bar": (1.2, 0.2, -30), "pool": (-1.05, -1.0, 25), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"bar": (bx - 0.2, 0.2, 1.15), "stage": (-0.7, 5.2, 0.9), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.3, 1.7), "target": (0, 2.0, 1.45)}}


# ================================================================ 2. the street front at night
def _cab(coll, n, x, y, yaw):
    r = _root(coll, n, (x, y, 0), yaw)
    ye, blk, st = _m("cab", "#F0B22A", rough=0.18), *_std()
    gl = _m("cabg", "#26303A", rough=0.05)
    ps = [box(n + "b", (4.6, 1.75, 0.55), (0, 0, 0.62), None, mat=ye, bevel=0.12, outline=0.01, coll=coll), box(n + "c", (2.2, 1.5, 0.55), (0.1, 0, 1.12), None, mat=ye, bevel=0.16, outline=0.008, coll=coll),
          box(n + "g", (1.9, 1.53, 0.34), (0.1, 0, 1.13), None, mat=gl, bevel=0.06, outline=0, coll=coll), box(n + "gf", (2.23, 1.3, 0.34), (0.1, 0, 1.13), None, mat=gl, bevel=0.06, outline=0, coll=coll),
          box(n + "s", (0.32, 0.75, 0.17), (0.1, 0, 1.49), None, mat=_m("cabl", "#FFF0C4", emission=3.0), bevel=0.03, outline=0.004, coll=coll),
          _many(coll, n + "ch", [((0.13, 1.76, 0.09), (-1.9 + q * 0.26, 0, 0.72 + 0.09 * (q % 2)), 0) for q in range(15)], blk),
          _many(coll, n + "bp", [((0.14, 1.8, 0.16), (s * 2.3, 0, 0.42), 0) for s in (-1, 1)] + [((0.02, 0.02, 0.3), (0.1, s * 0.77, 1.12), 0) for s in (-1, 1)], st)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            ps += [cylinder(f"{n}w{sx}{sy}", 0.34, 0.22, (sx * 1.45, sy * 0.78, 0.34), None, mat=blk, rot=(HP, 0, 0), outline=0.004, coll=coll), cylinder(f"{n}h{sx}{sy}", 0.19, 0.235, (sx * 1.45, sy * 0.78, 0.34), None, mat=st, rot=(HP, 0, 0), outline=0, coll=coll),
                   cylinder(f"{n}l{sx}{sy}", 0.1, 0.04, (sx * 2.31, sy * 0.62, 0.68), None, mat=_m("hl", "#FFF3CE", emission=5) if sx < 0 else _m("tl", "#FF2A1E", emission=3.5), rot=(0, HP, 0), outline=0.002, coll=coll)]
    return _kit(coll, r, n, ps)


def _bike(coll, n, x, y, yaw):
    r = _root(coll, n, (x, y, 0), yaw)
    blk, st = _std()
    tk = _m("tank", "#7A1420", rough=0.12)
    ps = []
    for s in (-0.72, 0.72):
        ps += [torus(f"{n}w{s}", 0.29, 0.06, (s, 0, 0.34), None, mat=blk, rot=(HP, 0, 0), outline=0.004, coll=coll, major_seg=30), _many(coll, f"{n}sp{s}", [((0.005, 0.02, 0.52), (s, 0, 0.34), 0)], st), torus(f"{n}r{s}", 0.235, 0.014, (s, 0, 0.34), None, mat=st, rot=(HP, 0, 0), outline=0, coll=coll, major_seg=30, minor_seg=6)]
        for q in range(8):
            a = q * math.pi / 8
            ps.append(_seg(coll, f"{n}k{s}{q}", (s - 0.24 * math.cos(a), 0, 0.34 - 0.24 * math.sin(a)), (s + 0.24 * math.cos(a), 0, 0.34 + 0.24 * math.sin(a)), 0.004, st))
    ps += [sphere(n + "t", 0.19, (-0.18, 0, 0.8), (1.55, 0.75, 0.7), None, mat=tk, outline=0.004, coll=coll), box(n + "se", (0.62, 0.25, 0.1), (0.35, 0, 0.78), None, mat=_m("vinyl", "#17171A", pattern="leather", rough=0.4), bevel=0.04, outline=0.004, coll=coll),
           box(n + "e", (0.42, 0.28, 0.36), (0.0, 0, 0.45), None, mat=st, bevel=0.05, outline=0.004, coll=coll), sphere(n + "hl", 0.1, (-0.7, 0, 0.92), (1, 1, 1), None, mat=st, outline=0.003, coll=coll)]
    for a, b, rr in (((-0.72, 0.07, 0.34), (-0.52, 0.07, 1.02), 0.02), ((-0.72, -0.07, 0.34), (-0.52, -0.07, 1.02), 0.02), ((-0.52, -0.34, 1.12), (-0.52, 0.34, 1.12), 0.014), ((0.0, 0.16, 0.3), (0.95, 0.18, 0.26), 0.035), ((0.0, -0.16, 0.3), (0.95, -0.18, 0.26), 0.035), ((0.1, 0.1, 0.35), (0.25, 0.3, 0.0), 0.012)):
        ps.append(_seg(coll, f"{n}s{a}{b}", a, b, rr, st))
    return _kit(coll, r, n, [p for p in ps if p is not None])


def rm_bowery(coll, opts):
    rnd = random.Random(315)
    blk, st = _std()
    fy = 3.6
    plane("road", 24, 9, (0, -4.6, 0), mat=_m("asph", "#26282C", pattern="concrete", rough=0.22, contrast=0.4), coll=coll)
    box("walk", (24, 5.4, 0.14), (0, 2.6, -0.0), None, mat=_m("pave", "#77756F", pattern="concrete", rough=0.5, contrast=0.3), bevel=0.01, outline=0.004, coll=coll)
    plane("walk2", 24, 4.0, (0, -1.9, 0.069), mat=_m("pave", "#77756F", pattern="concrete", rough=0.5, contrast=0.3), coll=coll)
    box("curb", (24, 0.16, 0.16), (0, -3.9, -0.005), None, mat=_m("curb", "#A09C92", pattern="concrete", rough=0.7), bevel=0.02, outline=0.005, coll=coll)
    _many(coll, "pj", [((0.012, 7.6, 0.003), (-8 + q * 1.2, -0.05, 0.0715), 0) for q in range(14)] + [((24, 0.012, 0.003), (0, -3.6 + q * 1.2, 0.0715), 0) for q in range(7)], _m("pjn", "#4E4C48"))
    for q in range(40):
        cylinder(f"gum{q}", rnd.uniform(0.012, 0.03), 0.002, (rnd.uniform(-3, 3), rnd.uniform(-3.4, 3.4), 0.0725), "#4A4844", outline=0, coll=coll, verts=10)
    # brick walk-up above, stone lintels, fire escape
    _pic(coll, "bk0", "pkbrick", 9.0, 6.0, (0, fy + 0.16, 5.95))
    _pic(coll, "bk1", "pkbrick", 9.0, 6.0, (0, fy + 0.165, 11.9))
    box("bkb", (9.0, 0.5, 12), (0, fy + 0.45, 6.2), "#8C4836", bevel=0, outline=0, coll=coll)
    for r_ in range(3):
        for c in range(5):
            x, z = -3.4 + c * 1.7, 4.75 + r_ * 2.5
            lit = (c + r_ * 2) % 3 == 0
            box(f"wn{r_}{c}", (0.86, 0.06, 1.5), (x, fy + 0.14, z), None, mat=_m("winl" if lit else "wind", "#F2C06A" if lit else "#27303C", emission=1.4 if lit else 0.0, rough=0.1), bevel=0, outline=0.003, coll=coll)
            _many(coll, f"wf{r_}{c}", [((0.98, 0.1, 0.07), (x, fy + 0.11, z + q * 0.75), 0) for q in (-1, 0, 1)] + [((0.06, 0.1, 1.5), (x + q * 0.44, fy + 0.11, z), 0) for q in (-1, 0, 1)], _m("frm", "#D9D0BC", rough=0.7))
            box(f"wl{r_}{c}", (1.2, 0.16, 0.2), (x, fy + 0.1, z + 0.92), None, mat=_m("lint", "#B9AC94", pattern="concrete", rough=0.9), bevel=0.01, outline=0.004, coll=coll)
    for r_ in range(3):
        z = 3.9 + r_ * 2.5
        _many(coll, f"fe{r_}", [((3.3, 0.9, 0.05), (0.85, fy - 0.35, z), 0), ((3.3, 0.03, 0.04), (0.85, fy - 0.8, z + 0.95), 0), ((3.3, 0.03, 0.03), (0.85, fy - 0.8, z + 0.5), 0)] + [((0.022, 0.022, 0.95), (-0.78 + q * 0.18, fy - 0.8, z + 0.48), 0) for q in range(19)], blk)
        for q in range(11):
            _seg(coll, f"fs{r_}{q}", (0.0 + q * 0.17, fy - 0.62, z + q * 0.227), (0.0 + q * 0.17, fy - 0.12, z + q * 0.227), 0.018, blk)
        for e in (-0.62, -0.12):
            _seg(coll, f"ft{r_}{e}", (0, fy + e, z), (1.85, fy + e, z + 2.5), 0.018, blk)
    # the front: white stucco under two windows, dark double doors plastered with flyers
    box("stu", (4.6, 0.3, 3.0), (0, fy + 0.15, 1.5), None, mat=_m("stuc", "#E6E1D6", pattern="plaster", rough=0.95, contrast=0.3), bevel=0.004, outline=0.005, coll=coll)
    for s in (-1, 1):
        box(f"pil{s}", (0.42, 0.42, 3.2), (s * 2.5, fy + 0.1, 1.6), None, mat=_m("brk", "#8C4836", pattern="bricks", rough=0.9), bevel=0.005, outline=0.005, coll=coll)
        _many(coll, f"wfr{s}", [((1.5, 0.12, 0.09), (s * 1.42, fy - 0.03, z), 0) for z in (1.02, 2.35)] + [((0.09, 0.12, 1.4), (s * 1.42 + q * 0.71, fy - 0.03, 1.68), 0) for q in (-1, 0, 1)], _m("dkw", "#241814", pattern="wood", rough=0.5))
        box(f"wgl{s}", (1.4, 0.03, 1.28), (s * 1.42, fy + 0.0, 1.68), None, mat=_m("gldk", "#1B1416", rough=0.08), bevel=0, outline=0, coll=coll)
        for q in range(7):
            o = _pic(coll, f"wfl{s}{q}", f"fly{(q + (s > 0)) % 4}", 0.27, 0.38, (s * 1.42 - 0.5 + (q % 4) * 0.33, fy - 0.045 - 0.002 * q, 1.35 + (q // 4) * 0.46))
            o.rotation_euler = (HP, rnd.uniform(-0.15, 0.15), 0)
        for q in range(6):
            box(f"stk{s}{q}", (rnd.uniform(0.08, 0.2), 0.004, rnd.uniform(0.06, 0.14)), (s * 1.42 + rnd.uniform(-0.6, 0.6), fy - 0.004, rnd.uniform(0.25, 0.85)), ["#D8262B", "#17171A", "#F2D25C", "#2C5FA8", "#F28BB0", "#17171A"][q], bevel=0, outline=0, coll=coll)
    _pic(coll, "ne", "pkneon0", 0.95, 0.38, (-1.42, fy - 0.09, 2.12), emission=2.4)
    _pic(coll, "ne2", "pkneon3", 0.62, 0.35, (1.5, fy - 0.09, 2.14), emission=2.4)
    _point(coll, "nel", (-1.42, fy - 0.5, 2.0), 22, (1, 0.28, 0.2))
    _point(coll, "nel2", (1.5, fy - 0.5, 2.0), 18, (1, 0.35, 0.68))
    for s in (-1, 1):
        box(f"dr{s}", (0.6, 0.06, 2.25), (s * 0.31, fy + 0.02, 1.19), None, mat=_m("dkw", "#241814", pattern="wood", rough=0.5), bevel=0.006, outline=0.004, coll=coll)
        _pic(coll, f"drp{s}", "pkdoor", 0.46, 1.5, (s * 0.31, fy - 0.018, 1.35))
        cylinder(f"dh{s}", 0.014, 0.26, (s * 0.07, fy - 0.05, 1.1), None, mat=_m("brass", "#D9A63E", metallic=0.95, rough=0.25), outline=0.001, coll=coll, verts=10)
    # the round white awning on its frame, scalloped edge, blank
    aw = _m("awn", "#F3F0E8", pattern="canvas", rough=0.8, contrast=0.1)
    N = 14
    pts = [[(x, fy + 0.0 - 1.15 * math.sin(a), 2.52 + 0.95 * math.cos(a)) for a in [HP * i / N for i in range(N + 1)]] for x in [-2.3 + 4.6 * j / 22 for j in range(23)]]
    _sheet("aw", coll, pts, aw, thick=0.01, smooth=True)
    for s in (-1, 1):
        _sheet(f"aws{s}", coll, [[(s * 2.3, fy - 1.15 * math.sin(HP * i / N), 2.52), (s * 2.3, fy - 1.15 * math.sin(HP * i / N), 2.52 + 0.95 * math.cos(HP * i / N))] for i in range(N + 1)], aw, thick=0.006)
    _sheet("awv", coll, [[(-2.3 + 4.6 * j / 92, fy - 1.155, 2.53), (-2.3 + 4.6 * j / 92, fy - 1.165, 2.3 - 0.07 * abs(math.sin(j / 92 * math.pi * 12)))] for j in range(93)], aw, thick=0.006)
    _many(coll, "awt", [((4.62, 0.012, 0.03), (0, fy - 1.17, 2.5), 0)], _m("awr", "#B8322E"))
    for x in (-2.3, -1.15, 0, 1.15, 2.3):
        for i in range(N):
            a, b = HP * i / N, HP * (i + 1) / N
            _seg(coll, f"af{x}{i}", (x, fy - 1.14 * math.sin(a), 2.5 + 0.95 * math.cos(a)), (x, fy - 1.14 * math.sin(b), 2.5 + 0.95 * math.cos(b)), 0.012, blk)
    _point(coll, "awl", (0, fy - 0.7, 2.55), 45, (1, 0.82, 0.58))
    sphere("awb", 0.07, (0, fy - 0.6, 2.72), (1, 1, 1), None, mat=_m("bulb", "#FFE2A8", emission=8), outline=0, coll=coll, segs=14).visible_shadow = False
    # neighbours: green cast-iron building left, shop with a red awning right
    box("grn", (5.2, 0.6, 12), (-5.35, fy + 0.35, 6), None, mat=_m("grn", "#2F5A4A", pattern="planks", rough=0.6, contrast=0.2), bevel=0.01, outline=0.006, coll=coll)
    _many(coll, "grc", [((0.24, 0.24, 3.0), (-7.4 + q * 1.35, fy - 0.02, 1.5), 0) for q in range(4)] + [((5.3, 0.4, 0.25), (-5.35, fy - 0.05, 3.1 + q * 3), 0) for q in range(3)], _m("grn2", "#3E7360", rough=0.5))
    for q in range(3):
        box(f"shu{q}", (1.05, 0.08, 2.6), (-6.7 + q * 1.35, fy + 0.02, 1.4), None, mat=_m("shut", "#8A8E92", metallic=0.5, rough=0.4), bevel=0, outline=0.003, coll=coll)
        _many(coll, f"shl{q}", [((1.05, 0.02, 0.016), (-6.7 + q * 1.35, fy - 0.03, 0.2 + z * 0.12), 0) for z in range(21)], _m("shutd", "#55585C"))
    _pic(coll, "shg", "wcwall", 1.0, 1.0, (-4.0, fy - 0.04, 1.2))
    box("rst", (4.6, 0.5, 12), (5.05, fy + 0.35, 6), None, mat=_m("brk2", "#6E3A2E", pattern="bricks", rough=0.9), bevel=0.01, outline=0.006, coll=coll)
    box("rsw", (3.6, 0.05, 2.0), (4.8, fy + 0.08, 1.45), None, mat=_m("shopw", "#F2C98A", emission=1.0, rough=0.2), bevel=0, outline=0.005, coll=coll)
    _many(coll, "rsf", [((0.08, 0.1, 2.0), (3.05 + q * 0.88, fy + 0.04, 1.45), 0) for q in range(5)] + [((3.7, 0.12, 0.1), (4.8, fy + 0.03, z), 0) for z in (0.45, 2.45)], blk)
    for q in range(6):
        _garment(coll, f"rsg{q}", 3.4 + q * 0.55, fy + 0.01, 2.1, 0, ["#141418", "#7B2C3A", "#2E4A7A", "#141418", "#C9A24A", "#5A3626"][q], L=0.7, w=0.36)
    ra = _m("rawn", "#A3262B", pattern="canvas", rough=0.7)
    _sheet("raw", coll, [[(2.85, fy, 3.15), (2.85, fy - 1.0, 2.6), (2.85, fy - 1.02, 2.35)], [(7, fy, 3.15), (7, fy - 1.0, 2.6), (7, fy - 1.02, 2.35)]], ra, thick=0.01)
    # street furniture: hydrant, lamp, bins, meters, crates, phone box, bikes, cab
    hx, hy = -1.95, -2.9
    hm = _m("hyd", "#C8322B", rough=0.45)
    cylinder("hy", 0.12, 0.5, (hx, hy, 0.32), None, mat=hm, outline=0.004, coll=coll)
    sphere("hyt", 0.13, (hx, hy, 0.58), (1, 1, 0.8), None, mat=hm, outline=0.004, coll=coll)
    for a in (0, HP):
        cylinder(f"hyc{a}", 0.055, 0.36, (hx, hy, 0.42), None, mat=hm, rot=(HP, 0, a), outline=0.003, coll=coll)
    cylinder("hyb", 0.16, 0.05, (hx, hy, 0.095), None, mat=hm, outline=0.003, coll=coll)
    for k, x in enumerate((-3.4, 4.1)):
        _seg(coll, f"lp{k}", (x, -3.3, 0), (x, -3.3, 5.6), 0.06, _m("lpm", "#3A4A44", rough=0.5))
        _seg(coll, f"la{k}", (x, -3.3, 5.6), (x + (1.2 if k == 0 else -1.2), -3.0, 5.9), 0.035, _m("lpm", "#3A4A44", rough=0.5))
        sphere(f"lh{k}", 0.22, (x + (1.3 if k == 0 else -1.3), -3.0, 5.85), (1.6, 0.8, 0.45), None, mat=_m("lamp", "#FFC878", emission=7), outline=0.004, coll=coll).visible_shadow = False
        _spot(coll, f"ll{k}", (x + (1.3 if k == 0 else -1.3), -3.0, 5.7), (x * 0.3, 0.4, 0), energy=420, color=(1, 0.74, 0.42), size_deg=85)
    for k, (x, y) in enumerate(((2.35, 2.75), (2.75, 2.9), (-2.75, 2.95))):
        cylinder(f"bin{k}", 0.24, 0.62, (x, y, 0.38), None, mat=_m("galv", "#8A8F94", metallic=0.7, rough=0.4), outline=0.004, coll=coll, r2=0.27)
        for z in (0.2, 0.4, 0.6):
            torus(f"bir{k}{z}", 0.25 + 0.02 * z, 0.01, (x, y, z), None, mat=st, outline=0, coll=coll, major_seg=26, minor_seg=6)
        sphere(f"bil{k}", 0.29, (x + 0.04 * k, y, 0.7), (1, 1, 0.3), None, mat=_m("galv", "#8A8F94", metallic=0.7, rough=0.4), outline=0.004, coll=coll)
    for k in range(4):
        sphere(f"bagb{k}", 0.22, (3.15 + 0.3 * (k % 2), 2.6 + 0.25 * (k // 2), 0.24 + 0.05 * k), (1, 0.9, 0.95), None, mat=_m("trash", "#17181B", rough=0.2), outline=0.004, coll=coll, segs=16)
    for k, x in enumerate((-0.6, 1.9)):
        _seg(coll, f"mt{k}", (x, -3.55, 0.07), (x, -3.55, 1.05), 0.025, st)
        box(f"mth{k}", (0.13, 0.1, 0.24), (x, -3.55, 1.17), None, mat=_m("mtr", "#5F666C", metallic=0.6, rough=0.35), bevel=0.03, outline=0.003, coll=coll)
    _bike(coll, "bk1b", -2.35, 1.55, 62)
    _bike(coll, "bk2b", -3.15, 1.75, 62)
    _bike(coll, "bk3b", -3.95, 1.95, 62)
    if opts.get("rack") != "nocab":
        _cab(coll, "cab", 5.0, -1.2, 78)
    # manhole steam
    cylinder("mh", 0.36, 0.012, (1.9, 0.9, 0.075), None, mat=_m("iron", "#3A3A3C", metallic=0.6, rough=0.6), outline=0.002, coll=coll)
    _smoke(coll, "stm", 1.9, 0.95, 5, 0.42)
    # people outside
    _bob(_punk(coll, "pu0", -1.35, 3.0, 18, 411), 0.3, 0.0, 60, 0.03)
    _bob(_punk(coll, "pu1", -0.95, 2.75, -40, 422, top="#7B2C3A"), 1.3, 0.0, 70, 0.035)
    _bob(_punk(coll, "pu2", 1.45, 3.05, -10, 433), 2.3, 0.0, 65, 0.03)
    _bob(_punk(coll, "pu3", 1.95, 2.35, 100, 444, top="#5A6B7E"), 0.8, 0.0, 50, 0.04)
    _guy(coll, "pu4", 3.9, 2.4, 90, 455, "#8A6A4A", hat="#23262B")
    _pic(coll, "sky", "nyc", 60, 30, (0, 26, 11), emission=0.8)
    for o in coll.all_objects:  # the pavement was built 7 cm up; bring it down to the actors' ground
        if o.parent is None:
            o.location.z -= 0.07
            for fc in (_curves(o) if o.animation_data and o.animation_data.action else []):
                if fc.data_path == "location" and fc.array_index == 2:
                    for kp in fc.keyframe_points:
                        kp.co.y -= 0.07
                        kp.handle_left.y -= 0.07
                        kp.handle_right.y -= 0.07
    lights(sky="#2A3350", ambient=0.42, sun_color="#8FA6E0", sun_energy=0.25, sun_angle=(40, 0, -30), fill=False)
    area_light("front_soft", (0.3, -5.6, 2.9), energy=230, size=3.4, color="#FFE8CE", rot=(R(70), 0, 0))
    area_light("fac", (0, -0.6, 5.2), energy=130, size=4.0, color="#FFCB94", rot=(R(48), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.05, 2.2, 0), "door": (0.0, 2.9, 0), "hydrant": (-1.2, -1.2, 0), "steam": (1.2, 0.3, 0), "left": (-0.75, -0.8, 0), "right": (0.75, -0.8, 0), "front": (0, -2.0, 0), "entrance": (0, -3.4, 0)},
            "surfaces": {"floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.6, 1.7), "target": (0, 2.2, 2.0)}}


# ================================================================ 3. the show at the Tempio Votivo
def _march(coll, r, n, ft, x, y, v, yaw):
    for f in range(0, 301, 6):
        ph = f / 30.0 * math.pi * 1.7
        r.location = (x, y - v * f / 30.0, 0.018 * abs(math.sin(ph)))
        r.keyframe_insert("location", frame=f)
        r.rotation_euler = (0, R(1.8) * math.sin(ph), R(yaw))
        r.keyframe_insert("rotation_euler", frame=f)
        for s in (1, -1):
            lg = coll.objects.get(f"{n}_leg{s}")
            if lg:
                lg.rotation_euler.x = 0.34 * math.sin(ph) * s
                lg.keyframe_insert("rotation_euler", index=0, frame=f)
        for s, o in zip((1, -1), ft):
            o.location.y = -0.25 * math.sin(ph) * s
            o.location.z = 0.07 * max(0.0, math.cos(ph) * s)
            o.keyframe_insert("location", frame=f)
    for o in [r] + ft:
        for fc in _curves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def _look(coll, n, x, y, yaw, seed, k, v=0.0, variant="felt"):
    """A look from the show: long puffer, hooded robe, shearling or strong-shouldered coat, face mask, tall boots or sneakers."""
    col = ["#17171A", "#4B3A66", "#23262B", "#6A6E70", "#3A4A3A", "#17171A"][k % 6]
    c = _m("lk" + col, col, pattern="canvas", rough=0.35 if k % 6 in (0, 1) else 0.8, contrast=0.2)
    lea = _m("thigh", "#1B1B1E", pattern="leather", rough=0.22)
    r = person(coll, n, x, y, yaw=yaw, seed=seed, top=col, leg_mat=lea if k % 2 == 0 else _m("dnm", "#6E7F92", pattern="denim", rough=0.9))
    hip = 0.84
    ps = _face(coll, n, hip) + [sphere(n + "mk", 0.075, (0, -0.075, hip + 0.675), (1, 0.75, 0.8), None, mat=_m("mask", "#101013", rough=0.6), outline=0.002, coll=coll, segs=16)]
    kind = k % 3
    if kind == 0:  # floor-length puffer: stacked rolls, open in front of the legs
        for q in range(8):
            ps.append(torus(f"{n}q{q}", 0.175 + 0.013 * q, 0.062, (0, 0.035, hip + 0.52 - q * 0.115), None, mat=c, outline=0.003, coll=coll, major_seg=26, minor_seg=9))
        ps.append(torus(n + "cl", 0.125, 0.05, (0, 0.03, hip + 0.62), None, mat=c, outline=0.003, coll=coll, major_seg=24, minor_seg=9))
    elif kind == 1:  # hooded robe
        ps += [sphere(n + "hd", 0.165, (0, 0.035, hip + 0.76), (1, 1.05, 1.15), None, mat=c, outline=0.004, coll=coll, segs=22), cone(n + "cp", 0.31, 1.15, (0, 0.05, hip + 0.03), None, mat=c, outline=0.005, coll=coll, r2=0.17)]
        ps += [sphere(n + "fc", 0.118, (0, -0.045, hip + 0.73), (0.9, 1, 1), None, mat=_m("mask", "#101013", rough=0.6), outline=0, coll=coll, segs=16)]
    else:  # sharp shoulders
        ps += [cone(n + "co", 0.25, 0.85, (0, 0.02, hip + 0.14), None, mat=c, outline=0.005, coll=coll, r2=0.17)]
        for s in (-1, 1):
            ps.append(cone(f"{n}sh{s}", 0.11, 0.24, (s * 0.25, 0, hip + 0.6), None, mat=c, rot=(0, s * 1.0, 0), outline=0.003, coll=coll, r2=0.03))
    _kit(coll, r, n, ps)
    ft = []
    for s in (1, -1):
        o = coll.objects.get(f"{n}_shoe{s}")
        if o:
            bpy.data.objects.remove(o)
        o = G.build(f"{n}g{s}", s * 0.085, coll, k=0.8, variant=variant)[0]
        o.parent = r
        ft.append(o)
    if v:
        _march(coll, r, n, ft, x, y, v, yaw)
    return r


def _tree(coll, n, x, y, h, kind="cyp", seed=0):
    rnd = random.Random(seed)
    if kind == "cyp":
        for q in range(7):
            t = q / 6
            sphere(f"{n}{q}", (0.55 - 0.4 * t ** 1.4) * h / 6, (x + rnd.uniform(-0.05, 0.05), y, h * (0.12 + 0.82 * t)), (1, 1, 1.9), None, mat=_m("cyp", "#33483A", pattern="fur", rough=1.0, contrast=0.4), outline=0.004, coll=coll, segs=14)
    else:
        _seg(coll, n + "t", (x, y, 0), (x + 0.1, y, h * 0.5), 0.09, _m("bark", "#5A4A3C", pattern="wood", rough=0.95))
        for q in range(16):
            a, t = rnd.uniform(0, 6.3), rnd.uniform(0.3, 1.0)
            _seg(coll, f"{n}b{q}", (x + 0.05, y, h * (0.32 + 0.01 * q)), (x + math.cos(a) * h * 0.28 * t, y + math.sin(a) * h * 0.28 * t, h * (0.6 + 0.4 * rnd.random())), 0.02, _m("bark", "#5A4A3C", pattern="wood", rough=0.95))


def rm_votivo(coll, opts):
    rnd = random.Random(2021)
    blk, st = _std()
    lime, limed = _m("istr", "#D9D4C6", pattern="concrete", rough=0.8, contrast=0.2), _m("istrd", "#B4AD9C", pattern="concrete", rough=0.9, contrast=0.25)
    brk = _m("tbrk", "#B98A6C", pattern="bricks", rough=0.9, contrast=0.2)
    plane("piazza", 26, 34, (0, 6, 0), mat=_m("pstone", "#A8A69E", pattern="concrete", rough=0.28, contrast=0.3), coll=coll)
    _many(coll, "pj", [((14, 0.014, 0.002), (0, -7 + k * 0.9, 0.002), 0) for k in range(24)] + [((0.014, 0.9, 0.002), (-6.6 + q * 1.5 + 0.75 * (k % 2), -7 + k * 0.9 + 0.45, 0.002), 0) for k in range(24) for q in range(10)], _m("pjn2", "#7C7A72", rough=0.9))
    _many(coll, "strip", [((0.36, 26, 0.004), (s * 1.75, 5, 0.003), 0) for s in (-1, 1)], lime)
    # the temple: stepped base, square block with corner piers, drum with niches, green copper dome, figure on top
    ty = 17.0
    for k in range(9):
        box(f"ts{k}", (7.2 - k * 0.42, 4.2 - k * 0.36, 0.2), (0, ty - 5.6 + k * 0.18, 0.1 + k * 0.2), None, mat=lime, bevel=0.01, outline=0.005, coll=coll)
    box("tb", (9.0, 7, 3.4), (0, ty + 0.6, 1.7), None, mat=limed, bevel=0.02, outline=0.008, coll=coll)
    _many(coll, "tbj", [((9.02, 7.02, 0.025), (0, ty + 0.6, 0.45 + q * 0.45), 0) for q in range(6)], _m("tj", "#948D7C"))
    box("tbc", (9.4, 7.3, 0.28), (0, ty + 0.6, 3.5), None, mat=lime, bevel=0.03, outline=0.006, coll=coll)
    D = 3.7
    cylinder("dr0", D, 6.2, (0, ty + 0.6, 6.6), None, mat=brk, outline=0.01, coll=coll, verts=64)
    for z, rr, hh in ((3.85, 0.25, 0.4), (8.75, 0.2, 0.35), (9.6, 0.35, 0.3)):
        cylinder(f"dc{z}", D + rr, hh, (0, ty + 0.6, z), None, mat=lime, outline=0.006, coll=coll, verts=64)
    for k in range(16):
        a = R(180 + 11.25 + k * 22.5)
        x, y = (D + 0.05) * math.sin(a), ty + 0.6 + (D + 0.05) * math.cos(a)
        box(f"dp{k}", (0.55, 0.3, 4.6), (x, y, 6.3), None, mat=lime, bevel=0.02, outline=0.005, coll=coll, rot=(0, 0, -a))
    for k in range(20):
        a = R(180 + k * 18)
        box(f"dw{k}", (0.42, 0.25, 0.46), ((D + 0.02) * math.sin(a), ty + 0.6 + (D + 0.02) * math.cos(a), 9.2), None, mat=_m("niche", "#4E4A42"), bevel=0, outline=0, coll=coll, rot=(0, 0, -a))
    for s, w_ in ((0, 1.35),):  # tall middle window and the door under it
        box("tw", (w_, 0.3, 3.4), (0, ty - 3.1, 6.35), None, mat=_m("niche", "#4E4A42"), bevel=0, outline=0.005, coll=coll)
        _many(coll, "twm", [((0.09, 0.34, 3.4), (-0.5 + q * 0.25, ty - 3.12, 6.35), 0) for q in range(5)] + [((w_ + 0.3, 0.4, 0.2), (0, ty - 3.12, z), 0) for z in (4.6, 8.1)] + [((0.18, 0.4, 3.6), (q * 0.78, ty - 3.12, 6.35), 0) for q in (-1, 1)], lime)
    box("td", (1.5, 0.2, 2.4), (0, ty - 2.95, 2.75), None, mat=_m("bronze", "#2F3A36", metallic=0.4, rough=0.5), bevel=0.01, outline=0.006, coll=coll)
    box("tdl", (2.1, 0.5, 0.25), (0, ty - 3.05, 4.05), None, mat=lime, bevel=0.02, outline=0.005, coll=coll)
    cop = _m("copper", "#7FAE9C", pattern="planks", rough=0.7, contrast=0.2)
    sphere("dome", D * 0.97, (0, ty + 0.6, 9.75), (1, 1, 0.86), None, mat=cop, outline=0.01, coll=coll, segs=56, cut_below=0.0)
    for k in range(28):
        a = k * math.pi / 14
        prev = None
        for i in range(9):
            t = i / 9 * HP
            p = (D * 0.985 * math.cos(t) * math.cos(a), ty + 0.6 + D * 0.985 * math.cos(t) * math.sin(a), 9.75 + D * 0.86 * 0.985 * math.sin(t))
            if prev:
                _seg(coll, f"rb{k}{i}", prev, p, 0.035, _m("copperd", "#5E8E7E", rough=0.7))
            prev = p
    cylinder("lan", 0.45, 0.5, (0, ty + 0.6, 13.1), None, mat=cop, outline=0.005, coll=coll)
    capsule("fig", 0.17, 0.8, (0, ty + 0.6, 14.35), None, mat=_m("bronze", "#2F3A36", metallic=0.4, rough=0.5), outline=0.004, coll=coll, r2=0.24)
    sphere("figh", 0.15, (0, ty + 0.6, 14.62), (1, 1, 1.1), None, mat=_m("bronze", "#2F3A36", metallic=0.4, rough=0.5), outline=0.004, coll=coll)
    # canal rail with stone posts, lamps with three glass globes, trees, benches
    for s in (-1, 1):
        for k in range(8):
            y = 1.2 + k * 1.35
            box(f"po{s}{k}", (0.24, 0.24, 0.95), (s * 3.15, y, 0.47), None, mat=lime, bevel=0.02, outline=0.004, coll=coll)
            box(f"pt{s}{k}", (0.32, 0.32, 0.07), (s * 3.15, y, 0.98), None, mat=lime, bevel=0.015, outline=0.003, coll=coll)
            if k < 7:
                _many(coll, f"ra{s}{k}", [((0.03, 1.12, 0.045), (s * 3.15, y + 0.675, z), 0) for z in (0.2, 0.84)] + [((0.02, 0.02, 0.62), (s * 3.15, y + 0.2 + q * 0.12, 0.52), 0) for q in range(9)], blk)
        for k, y in enumerate((-0.6, 5.0, 9.6)):
            x = s * 2.75
            _seg(coll, f"lp{s}{k}", (x, y, 0), (x, y, 3.0), 0.045, blk)
            cylinder(f"lb{s}{k}", 0.14, 0.3, (x, y, 0.15), None, mat=blk, outline=0.003, coll=coll, r2=0.07)
            for q in range(3):
                a = q * 2.09 + 0.5
                _seg(coll, f"lr{s}{k}{q}", (x, y, 2.75), (x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), 2.95), 0.018, blk)
                sphere(f"lg{s}{k}{q}", 0.12, (x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), 3.1), (1, 1, 1.1), None, mat=_m("rose", "#F2C9C0", emission=1.6), outline=0.003, coll=coll, segs=16)
        for k in range(5):
            _tree(coll, f"cy{s}{k}", s * (4.4 + 0.5 * (k % 2)), 6.5 + k * 1.7, 6.2 + (k % 3) * 0.8, "cyp", k)
        for k in range(3):
            _tree(coll, f"pl{s}{k}", s * 4.2, 0.2 + k * 2.3, 4.6, "bare", k + 10 * (s + 2))
    # lagoon on both sides with mooring poles
    for s in (-1, 1):
        plane(f"lag{s}", 9, 14, (s * 7.8, 3.0, 0.004), mat=_m("lagw", "#6E8288", rough=0.06), coll=coll)
        for k in range(6):
            x, y = s * rnd.uniform(4.4, 6.4), 1 + k * 1.8
            for q in range(3):
                _seg(coll, f"br{s}{k}{q}", (x + 0.22 * math.cos(q * 2.1), y + 0.22 * math.sin(q * 2.1), 0), (x + 0.05 * math.cos(q * 2.1), y + 0.05 * math.sin(q * 2.1), 1.9), 0.075, _m("bric", "#6A5442", pattern="wood", rough=0.95))
            torus(f"bt{s}{k}", 0.13, 0.025, (x, y, 1.55), None, mat=st, outline=0, coll=coll, major_seg=18, minor_seg=6)
    _pic(coll, "sky", "lagoon", 200, 90, (0, 58, 31.4), emission=0.95)
    _pic(coll, "skyt", "skytop", 200, 140, (0, -11.5, 76), rot=(math.pi, 0, 0), emission=0.95)
    # fog machines with flight cases and cables, broadcast cameras on tripods, monitor lights
    for s in (-1, 1):
        x, y = s * 2.35, 2.6
        box(f"fm{s}", (0.4, 0.62, 0.3), (x, y, 0.17), None, mat=blk, bevel=0.02, outline=0.004, coll=coll)
        cylinder(f"fn{s}", 0.07, 0.16, (x - s * 0.26, y, 0.22), None, mat=st, rot=(0, HP, 0), outline=0.002, coll=coll)
        _smoke(coll, f"sm{s}", s * 2.0, 3.4, 11 + s, 0.62)
        _smoke(coll, f"sn{s}", s * 2.3, 8.6, 21 + s, 1.05)
        for q in range(9):
            sphere(f"lw{s}{q}", rnd.uniform(0.35, 0.65), (s * rnd.uniform(0.9, 2.6), rnd.uniform(4.0, 10.5), 0.2), (1.7, 1.4, 0.55), None, mat=_smoke_mat(), outline=0, coll=coll, segs=18).visible_shadow = False
        for a in range(3):
            _seg(coll, f"tr{s}{a}", (s * 2.55, 0.9, 1.25), (s * 2.55 + 0.4 * math.cos(a * 2.1), 0.9 + 0.4 * math.sin(a * 2.1), 0), 0.018, blk)
        box(f"cm{s}", (0.2, 0.46, 0.24), (s * 2.55, 0.9, 1.4), None, mat=blk, bevel=0.02, outline=0.004, coll=coll, rot=(0, 0, -s * 0.5))
        cylinder(f"cl{s}", 0.075, 0.24, (s * 2.42, 1.15, 1.4), None, mat=_m("lens", "#2A2A33", rough=0.1), rot=(HP, 0, -s * 0.5), outline=0.002, coll=coll)
        _guy(coll, f"op{s}", s * 2.8, 0.45, 180 - s * 28, 505 + s, "#17171A", hat="#23262B", prop="busy")
    # the cast, walking out of the smoke
    for k in range(9):
        _look(coll, f"lk{k}", [-1.05, 1.0, -0.95, 1.1][k % 4], 3.2 + k * 1.55, 0, 520 + k * 3, k, v=0.72, variant=["felt", "jumbo", "pony"][k % 3])
    lights(sky="#D5DADD", ambient=0.62, sun_color="#F2F0EA", sun_energy=1.0, sun_angle=(48, 0, 30), fill=False)
    area_light("front_soft", (0.4, -6.0, 3.2), energy=250, size=4.0, color="#FFF8F0", rot=(R(69), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.0, 2.1, 0), "fogl": (-1.3, 0.7, 25), "fogr": (1.3, 0.7, -25), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"floor": (0.3, -0.5, 0), "temple": (0, 13, 5.0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.6, 1.8), "target": (0, 3.0, 2.3)}}


# ================================================================ 4. the Los Angeles store
def _vase(coll, n, x, y, z, s=1.0):
    m = _m("urn", "#1B1B1D", rough=0.32)
    prev = [(0.1, 0.0), (0.2, 0.14), (0.225, 0.3), (0.2, 0.44), (0.14, 0.53), (0.12, 0.57), (0.15, 0.61)]
    for k, ((a, za), (b, zb)) in enumerate(zip(prev, prev[1:])):
        cylinder(f"{n}{k}", a * s, (zb - za) * s, (x, y, z + (za + zb) / 2 * s), None, mat=m, outline=0.003, coll=coll, verts=28, r2=b * s)
    for k in range(9):
        t = k / 8
        rr = 0.2 + 0.03 * math.sin(math.pi * t)
        torus(f"{n}r{k}", rr * s, 0.012 * s, (x, y, z + (0.12 + 0.33 * t) * s), None, mat=m, outline=0, coll=coll, major_seg=28, minor_seg=6)


def rm_la(coll, opts):
    rnd = random.Random(819)
    w, y0, y1, h = 6.4, -5.8, 7.0, 4.6
    blk, st = _std()
    wht, dk = _m("lw", "#EFEFEC", pattern="plaster", rough=0.9, contrast=0.08), _m("beam", "#26272A", pattern="concrete", rough=0.75, contrast=0.35)
    con = _m("lcon", "#A5A5A1", pattern="concrete", rough=0.75, contrast=0.28)
    _shell(coll, w, y0, y1, h, _m("lf", "#8F8F8B", pattern="concrete", rough=0.2, contrast=0.3), wht, _m("lc", "#F4F4F2", rough=0.95))
    _many(coll, "fj", [((w, 0.012, 0.002), (0, y0 + 2 * k, 0.002), 0) for k in range(7)] + [((0.012, 12.8, 0.002), (x, 0.6, 0.002), 0) for x in (-1.1, 1.1)], _m("fjn", "#6A6A67"))
    # giant dark slanting beams
    for k, y in enumerate((-2.4, 1.1, 4.6)):
        box(f"bmc{k}", (w, 0.55, 0.62), (0, y, h - 0.31), None, mat=dk, bevel=0.01, outline=0.006, coll=coll)
        for s in (-1, 1):
            a, b = (s * (w / 2 - 0.25), y, 0.0), (s * (w / 2 - 0.95), y, h - 0.55)
            L = math.hypot(b[0] - a[0], b[2] - a[2])
            box(f"bms{k}{s}", (0.5, 0.55, L), ((a[0] + b[0]) / 2, y, (a[2] + b[2]) / 2), None, mat=dk, bevel=0.01, outline=0.006, coll=coll, rot=(0, math.atan2(b[0] - a[0], b[2] - a[2]), 0))
    # the fog wall: a shallow glass tank floor to ceiling across the back left, billowing
    fx, fz = -1.35, 3.5
    box("fwb", (3.0, 0.05, fz), (fx, y1 - 0.05, fz / 2 + 0.1), None, mat=_m("fwback", "#3A4A52", emission=0.25), bevel=0, outline=0, coll=coll)
    _many(coll, "fwf", [((0.07, 0.4, fz + 0.1), (fx + s * 1.53, y1 - 0.22, fz / 2 + 0.05), 0) for s in (-1, 1)] + [((3.13, 0.4, 0.1), (fx, y1 - 0.22, z), 0) for z in (0.05, fz + 0.13)], blk)
    for k in range(46):
        t = rnd.random()
        o = sphere(f"fw{k}", rnd.uniform(0.2, 0.42), (fx + rnd.uniform(-1.2, 1.2), y1 - 0.22, 0.3 + (fz - 0.6) * t), (1, 0.32, 0.9), None, mat=_smoke_mat(), outline=0, coll=coll, segs=18)
        o.visible_shadow = False
        x, z = o.location.x, o.location.z
        for f in range(0, 301, 30):
            o.location.x = x + 0.22 * math.sin(f / 60 + k)
            o.location.z = min(fz - 0.2, z + 0.0022 * f)
            o.keyframe_insert("location", frame=f)
    box("fwg", (3.0, 0.02, fz), (fx, y1 - 0.42, fz / 2 + 0.1), None, mat=_glass_mat(), bevel=0, outline=0, coll=coll)
    for q in (0.15, fz):
        area_light(f"fwl{q}", (fx, y1 - 0.3, q), energy=26, size=1.6, color="#DCEFFA", rot=(0 if q > 1 else math.pi, 0, 0))
    # the "swimming pool": tall tank in the middle letting go one bubble at a time
    px, py, pr = 1.15, 3.0, 0.62
    wat = bpy.data.materials.get("rm_tank")
    if not wat:
        wat = bpy.data.materials.new("rm_tank")
        wat.use_nodes = True
        nt = wat.node_tree
        nt.nodes.clear()
        o_, mx, tr, em = (nt.nodes.new(q) for q in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission"))
        em.inputs["Color"].default_value = (0.2, 0.44, 0.5, 1)
        em.inputs["Strength"].default_value = 0.8
        mx.inputs[0].default_value = 0.42
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], o_.inputs["Surface"])
        try:
            wat.surface_render_method = "BLENDED"
        except Exception:
            wat.blend_method = "BLEND"
    box("tank", (1.15, 1.0, h - 0.3), (px, py, h / 2), None, mat=wat, bevel=0, outline=0, coll=coll).visible_shadow = False
    _many(coll, "tkf", [((0.05, 0.05, h), (px + sx * 0.58, py + sy * 0.5, h / 2), 0) for sx in (-1, 1) for sy in (-1, 1)], blk)
    box("tkb", (1.35, 1.2, 0.22), (px, py, 0.11), None, mat=dk, bevel=0.01, outline=0.005, coll=coll)
    box("tkt", (1.35, 1.2, 0.18), (px, py, h - 0.09), None, mat=dk, bevel=0.01, outline=0.005, coll=coll)
    bb = _m("bub", "#EAF8FA", rough=0.05, emission=0.7)
    for k in range(16):
        rr = rnd.uniform(0.035, 0.1)
        o = sphere(f"bu{k}", rr, (px + rnd.uniform(-0.35, 0.35), py + rnd.uniform(-0.3, 0.3), 0.4), (1.15, 1.15, 0.8), None, mat=bb, outline=0, coll=coll, segs=16)
        z0 = 0.35 + (k * 0.618 % 1) * (h - 0.9)
        x = o.location.x
        for f in range(0, 301, 10):
            o.location.z = 0.35 + (z0 - 0.35 + 0.02 * f * (0.6 + rr * 5)) % (h - 0.9)
            o.location.x = x + 0.04 * math.sin(f / 14 + k)
            o.keyframe_insert("location", frame=f)
        for fc in _curves(o):
            for a, b in zip(fc.keyframe_points, list(fc.keyframe_points)[1:]):
                a.interpolation = "CONSTANT" if fc.array_index == 2 and b.co.y < a.co.y else "LINEAR"
    _point(coll, "tkl", (px, py - 0.75, 1.6), 20, (0.6, 0.9, 1.0), r=0.3)
    # left wall: thin black shelves of Ramones, folded clothes, rail of black jackets, vases on a white plinth
    def shelf(k, y, z, L, items):
        box(f"sh{k}", (0.34, L, 0.035), (-w / 2 + 0.17, y, z), None, mat=blk, bevel=0.002, outline=0.003, coll=coll)
        for q, it in enumerate(items):
            u = y + (q - (len(items) - 1) / 2) * L / len(items)
            if it in G.VARIANTS:
                G.pair(coll, f"sh{k}i{q}", it, (-w / 2 + 0.18, u, z + 0.018), yaw=90 + (36 if q % 2 else -36), k=0.95, gap=0.066)
            else:
                for f in range(3):
                    box(f"sh{k}f{q}{f}", (0.27, 0.32, 0.045), (-w / 2 + 0.17, u, z + 0.042 + f * 0.047), None, mat=_m(f"fold{(q + f) % 3}", ["#17171A", "#8E8A80", "#2B2B30"][(q + f) % 3], pattern="fleece", rough=0.95), bevel=0.018, outline=0.002, coll=coll)
    V = ["jumbo", "low", "pony", "felt"]
    for r_, z in enumerate((0.55, 1.05, 1.55, 2.05)):
        shelf(f"a{r_}", -0.65, z, 2.5, [V[(r_ + q) % 4] if (r_ + q) % 3 else "fold" for q in range(5)])
        shelf(f"b{r_}", 2.85, z, 2.5, [V[(r_ * 2 + q) % 4] if (r_ + q) % 4 else "fold" for q in range(5)])
    cylinder("rail", 0.016, 2.4, (w / 2 - 0.7, -0.75, 1.95), None, mat=blk, rot=(HP, 0, 0), outline=0.001, coll=coll, verts=12)
    for q in (-1.9, 0.4):
        _seg(coll, f"rlh{q}", (w / 2 - 0.7, q, 1.95), (w / 2 - 0.7, q, h), 0.012, blk)
    for q in range(13):
        _garment(coll, f"jk{q}", w / 2 - 0.7, -1.8 + q * 0.175, 1.9, 82, ["#17171A", "#17171A", "#2B2B30", "#8E8A80", "#17171A"][q % 5], L=0.62 + 0.09 * (q % 4), w=0.42)
    box("vpl", (0.95, 0.6, 0.55), (-2.0, 5.35, 0.275), None, mat=wht, bevel=0.004, outline=0.005, coll=coll)
    _vase(coll, "va", -2.2, 5.3, 0.55)
    _vase(coll, "vb", -1.75, 5.42, 0.55, 0.85)
    # ribbon window and courtyard door on the right, palms and white wall outside
    box("rwb", (0.02, 6.0, 0.95), (w / 2 - 0.02, 3.7, 3.3), None, mat=_m("lasky", "#A9D0EA", emission=1.1), bevel=0, outline=0, coll=coll)
    _many(coll, "rwf", [((0.08, 6.1, 0.07), (w / 2 - 0.04, 3.7, z), 0) for z in (2.82, 3.78)] + [((0.08, 0.06, 1.0), (w / 2 - 0.04, 0.7 + q * 1.2, 3.3), 0) for q in range(6)], blk)
    for k in range(3):
        x, y = w / 2 - 0.035, 1.4 + k * 1.9
        _many(coll, f"pmt{k}", [((0.006, 0.05, 0.5), (x, y, 3.05), 0)], _m("palmt", "#5A4A3C"))
        for q in range(9):
            a = R(-20 + q * 27.5)
            _seg(coll, f"pmf{k}{q}", (x, y, 3.3), (x, y + 0.34 * math.cos(a), 3.3 + 0.26 * math.sin(a) - 0.05), 0.014, _m("palmf", "#3E5A3A"))
    # brutalist seats and tables: black prong bench, concrete slab, antler lamp
    b = _root(coll, "bn", (-0.75, 4.6, 0), 6)
    _kit(coll, b, "bn", [_many(coll, "bnm", [((1.9, 0.62, 0.36), (0, 0, 0.18), 0), ((0.16, 0.62, 0.62), (-0.95, 0, 0.31), 0), ((0.16, 0.62, 0.62), (0.95, 0, 0.31), 0), ((0.62, 0.16, 0.5), (0, 0.24, 0.55), 0)], _m("ply", "#1B1B1D", pattern="wood", rough=0.5))])
    box("slab", (1.25, 0.85, 0.3), (-1.65, -2.35, 0.15), None, mat=con, bevel=0.01, outline=0.005, coll=coll)
    G.pair(coll, "slp", "jumbo", (-1.85, -2.3, 0.3), yaw=40, k=1.0)
    G.pair(coll, "slq", "low", (-1.35, -2.4, 0.3), yaw=-20, k=1.0)
    hx, hy = 0.55, 1.15
    if opts.get("rack") != "noplinth":
        box("pli", (0.52, 0.52, 0.95), (hx, hy, 0.475), None, mat=con, bevel=0.004, outline=0.005, coll=coll)
        if opts.get("rack") == "sole":  # tipped on its side so the shark teeth face the camera, its partner standing behind
            G.single(coll, "hero", "jumbo", (hx - 0.1, hy - 0.03, 0.982), (0, 42, 84), 1.25)
            G.single(coll, "hero2", "jumbo", (hx + 0.0, hy + 0.2, 0.952), (0, 0, 84), 1.25)
        else:
            G.single(coll, "hero", "jumbo", (hx - 0.075, hy, 0.952), (0, 0, 84), 1.25)
        _spot(coll, "plis", (hx - 0.5, hy - 2.0, h - 0.3), (hx, hy, 1.1), energy=150, color=(1, 0.99, 0.96), size_deg=22)
    # daylight tubes in the ceiling, people
    for k in range(3):
        box(f"led{k}", (0.05, 2.7, 0.02), (-0.2, -0.65 + k * 3.5, h - 0.012), None, mat=_m("led", "#FFFFFF", emission=6), bevel=0, outline=0, coll=coll).visible_shadow = False
    _bob(_guy(coll, "c1", -1.9, 1.35, 75, 611, "#17171A", prop="busy"), 0.2, 0.0, 70, 0.03)
    _bob(_guy(coll, "c2", 1.75, -0.2, -80, 622, "#E9E5DA", prop="busy"), 1.2, 0.0, 65, 0.03)
    _bob(_guy(coll, "c3", 0.3, 5.7, 200, 633, "#23262B"), 2.2, 0.0, 80, 0.025)
    lights(sky="#EEF2F5", ambient=0.46, sun_color="#FFFFFF", sun_energy=0.08, sun_angle=(46, 0, 20), fill=False)
    area_light("top", (-0.2, 0.0, h - 0.7), energy=150, size=4.0, color="#FFFFFF", rot=(0, 0, 0))
    area_light("top2", (-0.4, 4.6, h - 0.7), energy=75, size=3.0, color="#F2F8FF", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -5.2, 2.7), energy=230, size=3.4, color="#FFFCF6", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (-0.3, 2.3, 0), "shelves": (-1.35, 0.4, 40), "tank": (0.3, 1.9, -20), "browse": (-1.1, 3.0, 60), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"plinth": (hx, hy, 1.12), "sole": (hx, hy, 1.0), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.3, 1.75), "target": (0, 1.9, 1.75)}}


# ================================================================ 5. the beach cabins on the Lido
def _cabin(coll, n, x, y, open_=0, seed=0):
    """White canvas cabin, red-brown trim, scalloped valance, pointed roof; the front looks to +X."""
    W_, D_, H_ = 1.75, 1.7, 2.05  # along y, along x
    cv = _m("cabcv", "#F1ECE1", pattern="canvas", rough=0.85, contrast=0.12)
    tr = _m("cabtr", "#7A2F2A", rough=0.6)
    x1 = x + D_ / 2
    _many(coll, n + "b", [((D_ + 0.2, W_ - 0.02, 0.16), (x + 0.05, y, 0.1), 0)], tr)
    _many(coll, n + "w", [((0.03, W_ - 0.04, H_), (x - D_ / 2, y, H_ / 2 + 0.15), 0)] + [((D_, 0.03, H_), (x, y + s * (W_ / 2 - 0.03), H_ / 2 + 0.15), 0) for s in (-1, 1)], cv)
    _many(coll, n + "p", [((0.09, 0.09, H_), (x1 - 0.05, y + s * (W_ / 2 - 0.06), H_ / 2 + 0.15), 0) for s in (-1, 1)], cv)
    _many(coll, n + "t", [((0.05, 0.5, 0.05), (x1, y + s * (W_ / 2 - 0.28), 0.62), 0) for s in (-1, 1)], tr)
    zt, ap = H_ + 0.15, (x, y, H_ + 0.95)
    c = [(x - D_ / 2 - 0.1, y - W_ / 2, zt), (x1 + 0.12, y - W_ / 2, zt), (x1 + 0.12, y + W_ / 2, zt), (x - D_ / 2 - 0.1, y + W_ / 2, zt)]
    for k in range(4):
        a, b = c[k], c[(k + 1) % 4]
        _sheet(f"{n}r{k}", coll, [[(a[0] + (ap[0] - a[0]) * t, a[1] + (ap[1] - a[1]) * t, a[2] + (ap[2] - a[2]) * t - 0.1 * math.sin(math.pi * t)), (b[0] + (ap[0] - b[0]) * t, b[1] + (ap[1] - b[1]) * t, b[2] + (ap[2] - b[2]) * t - 0.1 * math.sin(math.pi * t))] for t in [i / 8 for i in range(9)]], cv, thick=0.008, smooth=True)
    sphere(n + "k", 0.055, (x, y, ap[2] + 0.02), (1, 1, 1.2), None, mat=_m("knob", "#D9A63E", metallic=0.5, rough=0.4), outline=0.002, coll=coll, segs=14)
    # valance: scallops with a red-brown binding, and tied-back curtains
    m_ = 48
    _sheet(n + "v", coll, [[(x1 + 0.125, y - W_ / 2 + W_ * j / m_, zt + 0.01), (x1 + 0.14, y - W_ / 2 + W_ * j / m_, zt - 0.2 - 0.09 * abs(math.sin(j / m_ * math.pi * 5)))] for j in range(m_ + 1)], cv, thick=0.006)
    for j in range(m_):
        f = lambda q: (x1 + 0.146, y - W_ / 2 + W_ * q / m_, zt - 0.2 - 0.09 * abs(math.sin(q / m_ * math.pi * 5)))
        _seg(coll, f"{n}vb{j}", f(j), f(j + 1), 0.011, tr)
    for s in (-1, 1):
        ww = 0.32 if open_ else 0.8
        _sheet(f"{n}c{s}", coll, [[(x1 - 0.02 + 0.035 * math.sin(j * 1.9), y + s * (W_ / 2 - 0.1 - ww * j / 14), zt - 0.1), (x1 - 0.02 + 0.035 * math.sin(j * 1.9), y + s * (W_ / 2 - 0.1 - ww * j / 14 * (0.45 if open_ else 1)), 1.05), (x1 - 0.02 + 0.035 * math.sin(j * 1.9), y + s * (W_ / 2 - 0.1 - ww * j / 14 * (0.75 if open_ else 1)), 0.2)] for j in range(15)], _m("cabcu", "#5A3A30" if not open_ else "#E9DFCB", pattern="canvas", rough=0.9), thick=0.006, smooth=True)


def _lounger(coll, n, x, y, yaw, col="#EFE7D6"):
    r = _root(coll, n, (x, y, 0), yaw)
    wd, cl = _m("lwd", "#A9774A", pattern="wood", rough=0.5), _m("lcl" + col, col, pattern="canvas", rough=0.9)
    ps = [_many(coll, n + "f", [((0.05, 1.8, 0.05), (s * 0.3, 0, 0.32), 0) for s in (-1, 1)] + [((0.05, 0.05, 0.32), (s * 0.3, q, 0.16), 0) for s in (-1, 1) for q in (-0.75, 0.55)] + [((0.62, 0.05, 0.05), (0, q, 0.32), 0) for q in (-0.88, 0.0, 0.88)], wd),
          box(n + "m", (0.56, 1.25, 0.07), (0, -0.28, 0.385), None, mat=cl, bevel=0.025, outline=0.004, coll=coll), box(n + "h", (0.56, 0.72, 0.07), (0, 0.62, 0.58), None, mat=cl, bevel=0.025, outline=0.004, coll=coll, rot=(0.62, 0, 0)),
          cylinder(n + "p", 0.075, 0.46, (0, 0.85, 0.83), "#7A2F2A", rot=(0, HP, 0), outline=0.003, coll=coll)]
    return _kit(coll, r, n, ps)


def rm_lido(coll, opts):
    rnd = random.Random(30126)
    blk, st = _std()
    sand = _m("sand", "#DCC59A", pattern="concrete", rough=1.0, contrast=0.22)
    # sand with soft ripples and footprints
    n1, n2 = 60, 90
    _sheet("sand", coll, [[(-9 + 18 * i / n1, -8 + 26 * j / n2, 0.012 * math.sin(i * 0.9 + 0.5 * math.sin(j * 0.5)) + 0.01 * math.sin(j * 1.3 + i * 0.3) - 0.012) for i in range(n1 + 1)] for j in range(n2 + 1)], sand, smooth=True)
    for k in range(26):
        t = k / 26
        x, y = 0.9 + 0.5 * math.sin(t * 3) + (0.09 if k % 2 else -0.09), -1.0 + t * 11
        sphere(f"ft{k}", 0.07, (x, y, -0.005), (0.8, 1.5, 0.12), None, mat=_m("sandd", "#C2A97C", rough=1.0), outline=0, coll=coll, segs=12)
    # boardwalk down the front of the cabins
    _many(coll, "bw", [((1.15, 0.16, 0.05), (-1.95, -6 + k * 0.185, 0.03), 0) for k in range(118)], _m("bwd", "#B08D62", pattern="wood", rough=0.8, contrast=0.35))
    for k in range(9):
        _cabin(coll, f"cb{k}", -3.55, -3.2 + k * 1.95, open_=k in (1, 2, 4), seed=k)
    # inside the open cabins: rug, daybed, books, lamp, coats
    for k in (1, 2, 4):
        y = -3.2 + k * 1.95
        box(f"db{k}", (0.75, 1.45, 0.3), (-3.75, y, 0.36), None, mat=_m("dbd", "#2B2B30" if k == 2 else "#E9E2D2", pattern="canvas", rough=0.9), bevel=0.05, outline=0.004, coll=coll)
        for q in range(3):
            box(f"dc{k}{q}", (0.16, 0.4, 0.3), (-4.05, y - 0.45 + q * 0.45, 0.65), ["#17171A", "#7A2F2A", "#C9B48E"][(q + k) % 3], bevel=0.05, outline=0.003, coll=coll, rot=(0, -0.2, 0))
        for q in range(8):
            box(f"bo{k}{q}", (0.17, 0.24, 0.035), (-3.0, y + 0.4 + 0.01 * (q % 3), 0.2 + q * 0.036), ["#17171A", "#E9E5DA", "#8E1D22", "#2C3E66", "#C9A24A"][(q + k) % 5], bevel=0.002, outline=0.002, coll=coll, rot=(0, 0, 0.1 * (q % 3 - 1)))
        _garment(coll, f"cg{k}", -3.4, y - 0.68, 1.9, 0, "#17171A", L=0.8, w=0.4)
    # Ramones left on the boardwalk of the second cabin
    G.pair(coll, "bwr", "low", (-2.0, 0.55, 0.055), yaw=62, k=1.0)
    G.pair(coll, "bwq", "jumbo", (-2.0, 1.35, 0.055), yaw=48, k=1.0)
    # rows of leaning poles, loungers, folded umbrellas, open umbrellas
    pm = _m("pole", "#7A3A30", pattern="wood", rough=0.7)
    for k in range(9):
        _seg(coll, f"po{k}", (2.7 + 0.1 * (k % 3), 1.2 + k * 0.5, 0), (2.85 + 0.12 * math.sin(k * 2), 1.45 + k * 0.5, 2.5), 0.03, pm)
    for k, (x, y, yaw, c) in enumerate(((1.95, 3.1, 24, "#EFE7D6"), (0.9, 4.1, 20, "#EFE7D6"), (2.1, 5.4, 28, "#C9B48E"), (0.7, 6.6, 18, "#EFE7D6"), (2.2, 8.0, 24, "#C9B48E"))):
        _lounger(coll, f"lo{k}", x, y, yaw, c)
    for k, (x, y) in enumerate(((1.4, 3.75), (1.35, 6.2), (1.5, 8.8), (3.7, 5.0), (3.6, 8.3))):
        _seg(coll, f"up{k}", (x, y, 0), (x, y, 2.35), 0.025, _m("lwd", "#A9774A", pattern="wood", rough=0.5))
        for q in range(8):
            a, b = q * math.pi / 4, (q + 1) * math.pi / 4
            _sheet(f"us{k}{q}", coll, [[(x + 1.05 * t * math.cos(a), y + 1.05 * t * math.sin(a), 2.4 - 0.42 * t ** 1.5), (x + 1.05 * t * math.cos(b), y + 1.05 * t * math.sin(b), 2.4 - 0.42 * t ** 1.5)] for t in (0, 0.25, 0.5, 0.75, 1.0)], _m("um0", "#F3EFE4", pattern="canvas", rough=0.85) if q % 2 else _m("um1", "#7A2F2A", pattern="canvas", rough=0.85), thick=0.005)
        sphere(f"uk{k}", 0.04, (x, y, 2.43), (1, 1, 1.3), None, mat=_m("knob", "#D9A63E", metallic=0.5, rough=0.4), outline=0.001, coll=coll, segs=12)
    # catamaran and boards pulled up on the sand
    for s in (-1, 1):
        o = sphere(f"ch{s}", 0.2, (4.6 + s * 0.6, 3.2, 0.24), (0.85, 9.5, 1.1), "#F4F4F0", outline=0.006, coll=coll, segs=26)
    box("ctr", (1.3, 1.4, 0.04), (4.6, 3.2, 0.5), None, mat=blk, bevel=0.01, outline=0.004, coll=coll)
    _seg(coll, "cms", (4.6, 3.7, 0.5), (4.6, 3.9, 5.0), 0.035, st)
    _sheet("sail", coll, [[(4.62, 3.75 - 0.0 * t, 0.9 + 3.9 * t), (4.62 + 0.18 * math.sin(math.pi * t), 3.75 - 1.7 * (1 - t), 0.9 + 3.9 * t)] for t in [i / 8 for i in range(9)]], _m("sailm", "#E9E2D2", pattern="canvas", rough=0.8), thick=0.006, smooth=True)
    for k, (y, c) in enumerate(((1.35, "#2F6FA8"), (1.75, "#F0B22A"), (2.1, "#F4F4F0"))):
        sphere(f"sb{k}", 0.27, (3.45 + 0.03 * k, y, 1.15), (0.14, 1.0, 4.3), None, mat=_m("brd" + c, c, rough=0.2), outline=0.005, coll=coll, segs=24)
    # the water: foam lines, jetty with its little pier house, buoys, sailing boats
    _pic(coll, "sea", "sea", 40, 14, (4, 18.2, 0.02), rot=(0, 0, 0), emission=0.25)
    plane("sea2", 80, 60, (4, 55, 0.0), mat=_m("seaf", "#3F8298", rough=0.12), coll=coll)
    for k in range(60):
        x, y = 1.2 + rnd.uniform(-0.45, 0.45) + k * 0.02, 13 + k * 0.32
        sphere(f"jr{k}", rnd.uniform(0.2, 0.4), (x, y, 0.1), (1.2, 1, 0.7), None, mat=_m("jrock", "#8A857A", pattern="concrete", rough=0.95), outline=0.004, coll=coll, segs=10)
    _many(coll, "pier", [((2.4, 3.2, 0.12), (2.4, 33, 1.1), 0)] + [((0.12, 0.12, 1.4), (2.4 + sx * 1.05, 33 + sy * 1.4, 0.6), 0) for sx in (-1, 1) for sy in (-1, 0, 1)] + [((0.05, 0.05, 0.9), (2.4 + sx * 1.1, 31.6 + q * 0.7, 1.6), 0) for sx in (-1, 1) for q in range(5)] + [((0.05, 3.2, 0.05), (2.4 + sx * 1.1, 33, 2.0), 0) for sx in (-1, 1)], _m("pierw", "#C9A062", pattern="wood", rough=0.8))
    for k, (x, y, s) in enumerate(((-3.5, 40, 1.2), (6.5, 46, 1.6), (11, 38, 1.0))):
        sphere(f"bh{k}", 0.5 * s, (x, y, 0.15), (2.2, 0.6, 0.45), "#F4F4F0", outline=0.004, coll=coll, segs=18)
        _sheet(f"bs{k}", coll, [[(x, y, 0.5 * s), (x + 0.95 * s, y, 0.5 * s)], [(x, y, 3.0 * s), (x + 0.02, y, 3.0 * s)]], _m("sailw", "#FBFAF4", rough=0.8), thick=0.01)
        _sheet(f"bj{k}", coll, [[(x - 0.08, y, 0.5 * s), (x - 0.75 * s, y, 0.5 * s)], [(x - 0.08, y, 2.5 * s), (x - 0.1, y, 2.5 * s)]], _m("sailw", "#FBFAF4", rough=0.8), thick=0.01)
    _pic(coll, "sky", "beachsky", 200, 84, (6, 88, 40), emission=1.0)
    # behind the cabins: the grand hotel's striped walls, pointed windows and green domes, umbrella pines
    hm, hd = _m("hot", "#E3BE8E", pattern="planks", rough=0.85, contrast=0.12), _m("hotd", "#5E9A88", rough=0.6)
    box("hot", (3.5, 15, 6.4), (-9.8, 10.5, 3.2), None, mat=hm, bevel=0.02, outline=0.008, coll=coll)
    _many(coll, "hcr", [((0.3, 0.42, 0.55), (-8.1, 3.4 + k * 0.85, 6.65), 0) for k in range(17)], hm)
    for k in range(9):
        for r_ in range(3):
            box(f"hw{k}{r_}", (0.06, 0.62, 1.05), (-8.03, 4.1 + k * 1.6, 1.4 + r_ * 1.8), None, mat=_m("hwd", "#4A3A34", rough=0.2), bevel=0, outline=0.003, coll=coll)
            cylinder(f"ha{k}{r_}", 0.31, 0.06, (-8.03, 4.1 + k * 1.6, 1.92 + r_ * 1.8), None, mat=_m("hwd", "#4A3A34", rough=0.2), rot=(0, HP, 0), outline=0.002, coll=coll, verts=20)
    for k, (y, s) in enumerate(((4.0, 1.0), (10.5, 1.6), (17.0, 1.0))):
        cylinder(f"ht{k}", 0.95 * s, 1.5 * s, (-9.0, y, 6.4 + 0.75 * s), None, mat=hm, outline=0.006, coll=coll)
        sphere(f"hd{k}", 0.98 * s, (-9.0, y, 6.4 + 1.5 * s), (1, 1, 1.15), None, mat=hd, outline=0.006, coll=coll, cut_below=0.0)
        cone(f"hs{k}", 0.09 * s, 0.9 * s, (-9.0, y, 6.4 + 3.0 * s), None, mat=_m("knob", "#D9A63E", metallic=0.5, rough=0.4), outline=0.002, coll=coll)
    for k in range(5):
        x, y = -6.2 + 0.4 * (k % 2), -1 + k * 4.0
        _seg(coll, f"pt{k}", (x, y, 0), (x + 0.3, y, 4.6), 0.13, _m("bark", "#5A4A3C", pattern="wood", rough=0.95))
        for q in range(6):
            sphere(f"pn{k}{q}", 0.95, (x + 0.3 + 1.0 * math.cos(q * 1.05), y + 1.0 * math.sin(q * 1.05), 5.0), (1, 1, 0.45), None, mat=_m("pine", "#3F6A3C", pattern="fur", rough=1.0, contrast=0.4), outline=0.004, coll=coll, segs=14)
    # sandcastle, towel, bucket, ball, gulls, shells
    for k, (dx, dy, r_, h_) in enumerate(((0, 0, 0.22, 0.24), (0.27, 0.12, 0.11, 0.34), (-0.25, 0.14, 0.11, 0.32), (0.02, -0.28, 0.1, 0.24))):
        cylinder(f"sc{k}", r_, h_, (2.15 + dx, 1.4 + dy, h_ / 2), None, mat=_m("sandw", "#C9AE80", rough=1.0), outline=0.004, coll=coll, r2=r_ * 0.85)
        cone(f"sq{k}", r_ * 0.9, 0.12, (2.15 + dx, 1.4 + dy, h_ + 0.05), None, mat=_m("sandw", "#C9AE80", rough=1.0), outline=0.003, coll=coll)
    cylinder("buk", 0.1, 0.17, (1.75, 1.15, 0.09), "#C8322B", outline=0.004, coll=coll, r2=0.13)
    box("twl", (0.8, 1.6, 0.015), (1.95, -0.9, 0.018), None, mat=_m("towel", "#E9E2D2", pattern="fleece", rough=1.0), bevel=0.004, outline=0.003, coll=coll, rot=(0, 0, 0.3))
    _many(coll, "tws", [((0.8, 0.09, 0.004), (1.95 + 0.0 - 0.2955 * q, -0.9 + 0.955 * q, 0.028), 0.3) for q in (-0.68, -0.5, 0.5, 0.68)], _m("cabtr", "#7A2F2A", rough=0.6))
    for k in range(9):
        fly = k > 3
        x, y, z = (rnd.uniform(0.6, 3.0), rnd.uniform(2.0, 9.0), 0.0) if not fly else (rnd.uniform(-4, 7), rnd.uniform(12, 24), rnd.uniform(4.2, 8.0))
        g_ = _root(coll, f"gl{k}", (x, y, z), rnd.uniform(0, 360) if not fly else 90)
        ps = [sphere(f"gl{k}b", 0.08, (0, 0, 0.16), (0.8, 1.7, 0.85), "#F6F5F0", outline=0.002, coll=coll, segs=14), sphere(f"gl{k}h", 0.045, (0, -0.13, 0.25), (1, 1, 1), "#F6F5F0", outline=0.002, coll=coll, segs=12), cone(f"gl{k}k", 0.013, 0.05, (0, -0.19, 0.245), "#E3A02C", rot=(HP, 0, 0), outline=0, coll=coll)]
        for s in (-1, 1):
            ps.append(sphere(f"gl{k}w{s}", 0.09, (s * (0.27 if fly else 0.06), 0.03, 0.22 if fly else 0.17), (3.2 if fly else 0.35, 0.75 if fly else 1.7, 0.12 if fly else 0.7), "#A9B2B9", outline=0.001, coll=coll, segs=12))
        if not fly:
            ps.append(_many(coll, f"gl{k}l", [((0.008, 0.008, 0.1), (s * 0.03, 0, 0.05), 0) for s in (-1, 1)], _m("knob", "#D9A63E", metallic=0.5, rough=0.4)))
        _kit(coll, g_, f"gl{k}", ps)
        if fly:
            for f in range(0, 301, 60):
                g_.location = (x + 0.012 * f, y, z + 0.25 * math.sin(f / 40 + k))
                g_.keyframe_insert("location", frame=f)
    # people: two on loungers' edge, one walking out of a cabin, one by the water
    _bob(_guy(coll, "p0", 1.62, 5.2, 30, 711, "#F3EFE4", hat=None), 0.4, 0.0, 70, 0.03)
    _bob(_guy(coll, "p1", -2.0, 3.1, 80, 722, "#17171A"), 1.4, 0.0, 65, 0.03)
    _bob(_guy(coll, "p2", 0.35, 9.3, 170, 733, "#7FA7C4"), 2.0, 0.0, 75, 0.03)
    _guy(coll, "p3", 2.45, 7.0, 200, 744, "#E3A02C")
    lights(sky="#CFE4F2", ambient=0.62, sun_color="#FFDDB0", sun_energy=2.5, sun_angle=(56, 0, 48), fill=False)
    area_light("front_soft", (0.4, -6.0, 3.0), energy=250, size=3.8, color="#FFF0DC", rot=(R(70), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (-0.4, 2.4, 0), "cabin": (-1.35, 0.5, 40), "lounger": (1.0, 2.0, -20), "water": (0.6, 7.5, 0), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"cabin": (-3.0, 0.7, 0.9), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.6, 1.7), "target": (0, 2.4, 1.7)}}
