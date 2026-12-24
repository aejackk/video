"""Five sets for the Supreme x CDG "eyes" Air Force 1 video: a New York skate shop (from store guide
photos), the Paper Surgery artists' studio, the 2017 Comme des Garcons show at the Met (from the gallery
photos), a New York bedroom on drop morning and a sneaker shop."""
import math
import random

import bpy

import af1_shoe as A
import ac_sets as AC
import props as P
from ac_sets import _kid, _root, _scissors  # noqa: F401
from common import box, capsule, cone, cylinder, plane, sphere, toon, torus
from gat_sets import _face, _kit, _point, _shell
from look import area_light, lights
from sets import _glass_mat, _seg, _spot, person

HP = math.pi / 2
R = math.radians
COLS = ["#C8322B", "#1C1C20", "#E9E5DA", "#2C5FA8", "#2F7A52", "#E3B02C", "#7A3FA0", "#E87AA4", "#8A8D92", "#D9682A", "#17305C"]


def _pic(coll, name, img, w, h, loc, rot=(HP, 0, 0), emission=0.0):
    return AC._pic(coll, name, img, w, h, loc, rot, emission)


def _m(name, col, **k):
    return toon(col, name="cdg_" + name, **k)


def _sheet(name, coll, pts, mat, thick=0.0, uv=None, smooth=False):
    """A quad grid from rows of points, optionally given thickness. uv: map 0..1 across the rows."""
    nr, nc = len(pts), len(pts[0])
    me = bpy.data.meshes.new(name)
    me.from_pydata([p for r in pts for p in r], [], [(i * nc + j, i * nc + j + 1, (i + 1) * nc + j + 1, (i + 1) * nc + j) for i in range(nr - 1) for j in range(nc - 1)])
    if uv:
        lay = me.uv_layers.new(name="UVMap")
        for lp in me.loops:
            i, j = divmod(lp.vertex_index, nc)
            lay.data[lp.index].uv = (j / (nc - 1), i / (nr - 1))
    me.materials.append(mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    if thick:
        s = o.modifiers.new("t", "SOLIDIFY")
        s.thickness, s.offset = thick, 0
    return o


def _picmat(coll, img):
    """The material _pic would use for a picture."""
    o = _pic(coll, "tmpm", img, 0.1, 0.1, (0, 0, -9))
    m = o.data.materials[0]
    bpy.data.objects.remove(o)
    return m


def _crumple(coll, n, img, w, h, loc, rot=(HP, 0, 0), seed=0, amt=0.02):
    """A print that has been balled up and smoothed out again: a creased sheet, not a flat card."""
    r = random.Random(seed)
    nx, ny = 8, 10
    pts = [[(w * (j / nx - 0.5) + r.uniform(-0.006, 0.006), h * (i / ny - 0.5) + r.uniform(-0.006, 0.006), r.uniform(0, amt)) for j in range(nx + 1)] for i in range(ny + 1)]
    o = _sheet(n, coll, pts, _picmat(coll, img), uv=True)
    o.location, o.rotation_euler = loc, rot
    return o


def _ball(coll, n, loc, r=0.06, seed=0, img=None):
    """A crumpled paper ball."""
    rnd = random.Random(seed)
    o = sphere(n, r, loc, (1, 1, 0.9), None, mat=_picmat(coll, img) if img else _m("ballw", "#EFEDE6", rough=0.95), outline=0, coll=coll, segs=9)
    for v in o.data.vertices:
        v.co *= rnd.uniform(0.72, 1.12)
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def _shoes_on(coll, root, n, k=0.86, variant="plain"):
    for sx in (1, -1):
        o = A.build(f"{n}_{sx}", sx * 0.085, coll, k=k, variant=variant)[0]
        o.location.y = 0.02
        o.rotation_euler = (0, 0, R(sx * 6))
        o.parent = root


def _guy(coll, n, x, y, yaw, seed, top, hat=None, prop=None, seated=False, shoes=False, print_=None):
    r = person(coll, n, x, y, yaw=yaw, seed=seed, top=top, prop=prop, seated=seated)
    hip = 0.47 if seated else 0.84
    ps = _face(coll, n, hip)
    if hat:
        ps += [sphere(f"{n}bn", 0.138, (0, 0.008, hip + 0.755), (1, 1, 0.95), None, mat=toon(hat, pattern="knit", rough=0.95, scale=2, name=f"cdg_bn{hat}"), outline=0.003, coll=coll, cut_below=0.15, segs=20),
               torus(f"{n}bc", 0.128, 0.018, (0, 0.008, hip + 0.785), None, mat=toon(hat, pattern="knit", rough=0.95, scale=2, name=f"cdg_bn{hat}"), outline=0, coll=coll, major_seg=20, minor_seg=6)]
    if print_:
        ps.append(box(f"{n}pr", (0.15, 0.006, 0.09), (0, -0.15, hip + 0.48), print_, bevel=0, outline=0, coll=coll))
    if shoes and not seated:
        _shoes_on(coll, r, n)
    return _kit(coll, r, n, ps)


def _board(coll, n, k, loc, rot=(0, 0, 0), L=0.8):
    """A complete skateboard: graphic underneath, grip on top, trucks and four wheels. Lies along Y."""
    r = _root(coll, n, loc)
    r.rotation_euler = rot
    w = 0.2
    def sh(z):
        pts = []
        for i in range(13):
            t = i / 12
            y = (t - 0.5) * L
            hw = w / 2 * min(1.0, (max(0.0, 1 - (abs(t - 0.5) * 2) ** 9)) ** 0.5 + 0.02)
            zz = z + 0.055 * max(0.0, (abs(t - 0.5) - 0.32) / 0.18) ** 1.5
            pts.append([(q * hw, y, zz + 0.006 * abs(q) ** 2) for q in (-1, -0.5, 0, 0.5, 1)])
        return pts
    ps = [_sheet(n + "g", coll, sh(0.085), _picmat(coll, f"deck{k % 10}"), uv=True), _sheet(n + "t", coll, sh(0.097), _m("grip", "#19191B", pattern="canvas", rough=1.0), thick=0.004)]
    al = _m("truck", "#C9CED3", metallic=0.9, rough=0.3)
    for s in (1, -1):
        ps += [box(f"{n}k{s}", (0.05, 0.06, 0.035), (0, s * L * 0.29, 0.068), None, mat=al, bevel=0.008, outline=0, coll=coll), cylinder(f"{n}a{s}", 0.008, 0.2, (0, s * L * 0.29, 0.045), None, mat=al, rot=(0, HP, 0), outline=0, coll=coll, verts=8)]
        ps += [cylinder(f"{n}w{s}{q}", 0.028, 0.032, (q * 0.09, s * L * 0.29, 0.03), ["#F2EFE6", "#E3B02C", "#C8322B"][k % 3], rot=(0, HP, 0), outline=0.001, coll=coll, verts=16) for q in (1, -1)]
    return _kit(coll, r, n, ps)


def _track(coll, n, x0, x1, y, z, k, aim, energy=0, col="#1B1B1D", light=(1, 0.95, 0.88)):
    """Ceiling light track with little cans."""
    m = _m("trk" + col, col, metallic=0.4, rough=0.4)
    box(n, (x1 - x0, 0.035, 0.03), ((x0 + x1) / 2, y, z), None, mat=m, bevel=0, outline=0.001, coll=coll)
    for i in range(k):
        x = x0 + (i + 0.5) * (x1 - x0) / k
        _seg(coll, f"{n}s{i}", (x, y, z), (x, y, z - 0.08), 0.008, m)
        s = 1 if aim[1] > y else -1
        cylinder(f"{n}c{i}", 0.05, 0.15, (x, y + s * 0.02, z - 0.13), None, mat=m, rot=(-s * 0.75, 0, 0), outline=0.002, coll=coll, verts=16)
        cylinder(f"{n}e{i}", 0.04, 0.01, (x, y + s * 0.075, z - 0.185), None, mat=_m("lampe", "#FFF1D8", emission=6.0), rot=(-s * 0.75, 0, 0), outline=0, coll=coll, verts=14).visible_shadow = False
        if energy and i % 2 == 0:
            _spot(coll, f"{n}l{i}", (x, y + s * 0.1, z - 0.2), (x, aim[1], aim[2]), energy=energy, color=light, size_deg=55)


def _sneak(coll, n, k, loc, yaw=0.0, kk=0.95):
    """A generic coloured trainer (no brand), nose toward -Y then turned."""
    s = P.build("sneaker", n, {"color": ["#F4F1EA", "#1C1C20", "#C8322B", "#2C5FA8", "#8A8D92", "#2F7A52", "#E3B02C", "#D9C7A8"][k % 8], "accent": ["#1C1C20", "#E9E5DA", "#F4F1EA", "#E3B02C", "#D9682A", "#E87AA4"][(k * 5) % 6]}, coll)
    s.location, s.rotation_euler, s.scale = loc, (0, 0, R(yaw)), (kk, kk, kk)
    return s


# ================================================================ 1. the Lafayette Street skate shop
def cdg_skate(coll, opts):
    rnd = random.Random(1994)
    w, y0, y1, h = 5.2, -6.0, 4.4, 3.5
    wh = _m("shw", "#F4F2EC", pattern="plaster", rough=0.95, contrast=0.05)
    _shell(coll, w, y0, y1, h, _m("shf", "#C98A3E", pattern="planks", scale=1.25, rough=0.2, contrast=0.22), wh, _m("shc", "#B9B8B4", pattern="concrete", rough=0.95, contrast=0.12))
    blk, al = _m("blk", "#17171A", rough=0.35), _m("alu", "#C4C8CC", metallic=0.7, rough=0.35)
    yb = y1 - 0.04
    for sx in (1, -1):  # skirting
        box(f"skt{sx}", (0.03, y1 - y0, 0.12), (sx * (w / 2 - 0.015), (y0 + y1) / 2, 0.06), "#E3E0D8", bevel=0, outline=0.001, coll=coll)
    # ceiling: joists, a silver duct, conduit and track lights
    for k in range(9):
        box(f"jo{k}", (w, 0.09, 0.2), (0, -5.4 + k * 1.2, h - 0.1), None, mat=_m("joist", "#9E9D99", rough=0.9), bevel=0, outline=0.002, coll=coll)
    cylinder("duct", 0.2, 9.8, (-1.7, -0.6, h - 0.36), None, mat=al, rot=(HP, 0, 0), outline=0.004, coll=coll)
    for k in range(9):
        torus(f"dr{k}", 0.205, 0.013, (-1.7, -5.0 + k * 1.1, h - 0.36), None, mat=al, rot=(HP, 0, 0), outline=0, coll=coll, major_seg=24, minor_seg=5)
    for k, yy in enumerate((-2.9, -0.2, 2.4)):
        _track(coll, f"tk{k}", -2.6, 2.6, yy, h - 0.5, 6, (0, yy + 2.0, 1.5), energy=42 if k == 2 else 0)
    # back wall: 5 x 5 skate decks, as in the shop photos
    for r_ in range(5):
        for c_ in range(6):
            k = (r_ * 7 + c_ * 3) % 10
            x, z = -0.02 + c_ * 0.265, 2.9 - r_ * 0.5
            o = box(f"dk{r_}{c_}", (0.19, 0.02, 0.46), (x, yb - 0.05, z), None, mat=_m("dkw", "#D9B98A", pattern="wood", rough=0.5), bevel=0.05, outline=0.002, coll=coll)
            _pic(coll, f"dkp{r_}{c_}", f"deck{k}", 0.165, 0.43, (x, yb - 0.064, z))
    # stock room doorway at right with boxes inside
    box("dr", (0.85, 0.04, 2.15), (2.05, yb - 0.01, 1.08), "#2A2826", bevel=0, outline=0, coll=coll)
    for s in (-1, 1):
        box(f"dj{s}", (0.07, 0.09, 2.2), (2.05 + s * 0.45, yb - 0.04, 1.1), None, mat=wh, bevel=0.005, outline=0.002, coll=coll)
    box("djt", (0.97, 0.09, 0.07), (2.05, yb - 0.04, 2.2), None, mat=wh, bevel=0.005, outline=0.002, coll=coll)
    for k in range(9):
        box(f"dbx{k}", (0.34, 0.03, 0.17), (1.86 + (k % 2) * 0.37, yb - 0.05, 0.1 + (k // 2) * 0.19), ["#E9E5DA", "#C8322B", "#8A6A44"][k % 3], bevel=0.004, outline=0.002, coll=coll)
    # monitor with a skate video, two speakers on brackets
    box("tv", (0.72, 0.08, 0.5), (-1.2, yb - 0.1, 2.55), None, mat=blk, bevel=0.01, outline=0.003, coll=coll)
    _pic(coll, "tvp", "st1", 0.64, 0.43, (-1.2, yb - 0.145, 2.55), emission=1.2)
    for s in (-2.2, 2.25):
        box(f"spk{s}", (0.34, 0.3, 0.52), (s, yb - 0.25, 3.05), None, mat=blk, bevel=0.015, outline=0.003, coll=coll, rot=(0.25, 0, -0.5 if s > 0 else 0.5))
        for z, rr in ((2.95, 0.11), (3.18, 0.05)):
            cylinder(f"spc{s}{z}", rr, 0.02, (s - (0.09 if s > 0 else -0.09), yb - 0.42, z - 0.05), "#3A3A3E", rot=(HP + 0.25, 0, -0.5 if s > 0 else 0.5), outline=0, coll=coll)
    # black counter with a lit glass case: wheels, trucks, bearings, wallets; till, stickers, staff behind
    cx, cy = -1.1, 2.95
    box("ct", (1.9, 0.62, 0.34), (cx, cy, 0.17), None, mat=blk, bevel=0.01, outline=0.004, coll=coll)
    box("ctg", (1.98, 0.6, 0.5), (cx, cy, 0.6), None, mat=_glass_mat(), bevel=0, outline=0, coll=coll)
    box("ctt", (2.06, 0.68, 0.06), (cx, cy, 0.9), None, mat=blk, bevel=0.01, outline=0.004, coll=coll)
    for z in (0.36, 0.62):
        box(f"cs{z}", (1.94, 0.5, 0.015), (cx, cy, z), "#DDE3E8", bevel=0, outline=0, coll=coll)
        for k in range(16):
            x = cx - 0.88 + k * 0.117
            if k % 4 == 3:
                box(f"cw{z}{k}", (0.09, 0.1, 0.03), (x, cy - 0.16, z + 0.025), COLS[(k * 3) % 11], bevel=0.005, outline=0.001, coll=coll)
            else:
                for q in range(2):
                    cylinder(f"wl{z}{k}{q}", 0.034, 0.036, (x, cy - 0.18, z + 0.028 + q * 0.038), COLS[(k + q * 4 + int(z * 10)) % 11], outline=0.001, coll=coll, verts=16)
    area_light("case", (cx, cy - 0.1, 0.84), energy=14, size=1.4, color="#DDEBFF", rot=(0, 0, 0))
    for k in range(26):  # sticker-bombed front
        box(f"sk{k}", (rnd.uniform(0.07, 0.16), 0.004, rnd.uniform(0.05, 0.1)), (cx - 0.9 + (k % 13) * 0.15 + rnd.uniform(-0.03, 0.03), cy - 0.313 - 0.0004 * k, 0.09 + 0.14 * (k // 13) + rnd.uniform(-0.02, 0.02)), COLS[(k * 7) % 11], bevel=0, outline=0, coll=coll, rot=(0, rnd.uniform(-0.4, 0.4), 0))
    till = P.build("cash_register", "till", {}, coll)
    till.location = (cx - 0.6, cy, 0.93)
    for k in range(3):
        cylinder(f"stj{k}", 0.05, 0.03, (cx + 0.2 + k * 0.16, cy - 0.12, 0.945), COLS[k * 3], outline=0.001, coll=coll)
    _guy(coll, "clerk", cx + 0.15, cy + 0.72, 6, 8, "#C8322B", hat="#1C1C20")
    # left wall: four tilted white shelves of folded tees and trainers
    lx = -w / 2
    for q in range(4):
        z = 0.42 + q * 0.5
        box(f"ls{q}", (0.42, 6.4, 0.03), (lx + 0.24, -1.0, z), None, mat=_m("shelf", "#FBFAF6", rough=0.5), bevel=0.004, outline=0.003, coll=coll, rot=(0, 0.32, 0))
        box(f"lsl{q}", (0.02, 6.4, 0.05), (lx + 0.44, -1.0, z - 0.045), None, mat=al, bevel=0, outline=0.001, coll=coll)
        for k in range(15):
            yy = -4.0 + k * 0.43
            if q in (0, 3) or k % 5 == 4:
                for d_ in (0, 1):
                    s = _sneak(coll, f"sn{q}{k}{d_}", k * 3 + q, (lx + 0.25, yy - 0.06 + d_ * 0.12, z + 0.02), 90, 0.62)
                    s.rotation_euler = (0, 0.32, HP)
            else:
                for d_ in range(3):
                    box(f"tf{q}{k}{d_}", (0.31, 0.3, 0.032), (lx + 0.24 + 0.01 * d_, yy, z + 0.035 + d_ * 0.034), None, mat=toon(COLS[(k * 3 + q + d_ * 2) % 11], pattern="canvas", rough=0.95, name=f"cdg_te{(k * 3 + q + d_ * 2) % 11}"), bevel=0.012, outline=0.002, coll=coll, rot=(0, 0.32, 0))
                box(f"tg{q}{k}", (0.12, 0.09, 0.003), (lx + 0.26, yy, z + 0.125), COLS[(k * 5 + q + 2) % 11], bevel=0, outline=0, coll=coll, rot=(0, 0.32, 0))
    # right wall: packed rail of hoodies and coach jackets, caps and beanies on the shelf over it, boards below
    rx = w / 2 - 0.36
    for yy in (-4.2, -1.0, 2.2):
        _seg(coll, f"rp{yy}", (rx + 0.3, yy, 1.62), (rx, yy, 1.62), 0.016, al)
    _seg(coll, "rl", (rx, -4.4, 1.62), (rx, 2.4, 1.62), 0.018, al)
    for k in range(66):
        yy, c = -4.3 + k * 0.1, COLS[(k // 3 * 7 + 1) % 11]
        L = 0.72 + 0.06 * (k // 3 % 3)
        m = toon(c, pattern=["fleece", "canvas", "leather"][(k // 3) % 3], contrast=0.14, rough=0.85 if k // 3 % 3 < 2 else 0.35, name=f"cdg_j{c}{k // 3 % 3}")
        box(f"jk{k}", (0.46, 0.07, L), (rx, yy, 1.5 - L / 2), None, mat=m, bevel=0.028, outline=0.002, coll=coll, rot=(0, 0, rnd.uniform(-0.05, 0.05)))
        if k // 3 % 3 == 0:
            sphere(f"jh{k}", 0.11, (rx - 0.02, yy, 1.49), (1.2, 0.35, 0.55), None, mat=m, outline=0.001, coll=coll, segs=12)
    box("rs", (0.42, 6.8, 0.035), (w / 2 - 0.22, -1.0, 1.95), None, mat=_m("shelf", "#FBFAF6", rough=0.5), bevel=0.004, outline=0.003, coll=coll)
    for k in range(22):
        c = COLS[(k * 4 + 3) % 11]
        sphere(f"cp{k}", 0.1, (w / 2 - 0.24, -4.2 + k * 0.3, 1.985), (1, 1, 0.95), None, mat=toon(c, pattern="canvas" if k % 2 else "knit", rough=0.9, name=f"cdg_cp{c}{k % 2}"), outline=0.002, coll=coll, cut_below=0.0, segs=16)
        if k % 2:
            box(f"cpb{k}", (0.12, 0.13, 0.012), (w / 2 - 0.37, -4.2 + k * 0.3, 1.99), c, bevel=0.005, outline=0.001, coll=coll)
    # black-and-white skate photos papered high on both walls
    for s in (1, -1):
        for k in range(20):
            _pic(coll, f"bw{s}{k}", f"st{(k * 5 + (s > 0)) % 6}", 0.68, 0.5, (s * (w / 2 - 0.02 - 0.001 * (k % 2)), -4.6 + (k % 10) * 0.7, 2.62 + (k // 10) * 0.52), rot=(HP, 0, -s * HP))
    # floor: boards parked and rolling, a bench, two skaters hanging out, scuffs from wheels
    for k in range(3):
        _board(coll, f"bl{k}", k * 3 + 1, (2.3, 3.6 - k * 0.3, 0.45), rot=(HP - 0.12, HP, 0), L=0.8)
    _board(coll, "bf0", 4, (-1.2, 1.35, 0), rot=(0, 0, 0.9))
    _board(coll, "bf1", 9, (1.0, 2.2, 0), rot=(0, 0, 1.35))
    for k in range(18):
        a = rnd.uniform(-1.2, 1.2)
        box(f"scf{k}", (0.012, rnd.uniform(0.25, 0.9), 0.001), (rnd.uniform(-1.9, 1.9), rnd.uniform(-3, 3), 0.002), "#9A6528", bevel=0, outline=0, coll=coll, rot=(0, 0, a))
    # low glass table by the door side with a stack of tees and the one white pair
    box("lt", (0.6, 0.9, 0.03), (-1.45, 0.45, 0.62), None, mat=_glass_mat(), bevel=0.003, outline=0.002, coll=coll)
    for sx in (-0.27, 0.27):
        for q in (-0.42, 0.42):
            _seg(coll, f"ltl{sx}{q}", (-1.45 + sx, 0.45 + q, 0), (-1.45 + sx, 0.45 + q, 0.62), 0.014, al)
    for k in range(5):
        box(f"ltt{k}", (0.32, 0.3, 0.035), (-1.45, 0.68, 0.655 + k * 0.036), None, mat=toon(COLS[(k * 3) % 11], pattern="canvas", rough=0.95, name=f"cdg_te{(k * 3) % 11}"), bevel=0.013, outline=0.002, coll=coll)
    A.pair(coll, "ltp", "eyes", (-1.45, 0.24, 0.636), yaw=70, k=0.95, gap=0.075)
    s1 = _guy(coll, "sk1", 1.35, 1.6, -38, 21, "#E9E5DA", hat="#2F7A52", shoes=True, print_="#1C1C20")
    s2 = _guy(coll, "sk2", 0.75, 3.25, 12, 34, "#17305C", shoes=True)
    box("mat", (1.5, 0.8, 0.012), (0, -4.6, 0.007), "#1C1C20", bevel=0.003, outline=0.002, coll=coll)
    lights(sky="#EEF0F2", ambient=0.42, sun_color="#FFF4E0", sun_energy=0.12, sun_angle=(50, 0, 20), fill=False)
    area_light("top", (0, 0.4, h - 0.6), energy=150, size=4.5, color="#FFF7EA", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -5.4, 2.6), energy=260, size=3.4, color="#FFF6E8", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.1, 2.2, 0), "counter": (-0.6, 2.2, -10), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "shelf": (-1.35, 0.2, 30), "hang": (1.0, 0.7, -20), "entrance": (0, -3.6, 0)},
            "surfaces": {"counter": (cx + 0.4, cy - 0.1, 0.94), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.6, 1.7), "target": (0, 1.6, 1.4)}}


# ================================================================ 2. the Paper Surgery studio
def cdg_paper(coll, opts):
    rnd = random.Random(2010)
    w, y0, y1, h = 6.2, -5.6, 4.0, 3.5
    brick = _m("brick", "#B4705A", pattern="bricks", scale=1.0, rough=0.95, contrast=0.25)
    wood, dw = _m("pw", "#C69A63", pattern="wood", scale=1.3, rough=0.5), _m("pdw", "#5E4028", pattern="wood", scale=1.3, rough=0.5)
    blk, al, paper = _m("blk", "#17171A", rough=0.35), _m("alu", "#C4C8CC", metallic=0.7, rough=0.35), _m("paper", "#F3F1EA", rough=0.95)
    _shell(coll, w, y0, y1, h, _m("pfl", "#8E8B86", pattern="concrete", rough=0.5, contrast=0.22), _m("pwl", "#EDEAE2", pattern="plaster", rough=0.95, contrast=0.12), _m("pcl", "#7A5638", pattern="planks", scale=0.9, rough=0.8, contrast=0.25))
    yb = y1 - 0.04
    plane("bw", w, h, (0, yb + 0.01, h / 2), (HP, 0, 0), mat=brick, coll=coll)
    for k in range(6):
        box(f"bm{k}", (w, 0.16, 0.24), (0, -4.8 + k * 1.7, h - 0.12), None, mat=dw, bevel=0.01, outline=0.004, coll=coll)
    # factory window at left of the back wall
    wx = -1.65
    _pic(coll, "win", "day", 2.3, 1.95, (wx, yb - 0.01, 1.85), emission=1.0)
    for k in range(6):
        box(f"wv{k}", (0.04, 0.06, 2.0), (wx - 1.15 + k * 0.46, yb - 0.04, 1.85), None, mat=blk, bevel=0, outline=0.001, coll=coll)
    for k in range(5):
        box(f"wh{k}", (2.34, 0.06, 0.04), (wx, yb - 0.04, 0.87 + k * 0.49), None, mat=blk, bevel=0, outline=0.001, coll=coll)
    box("wsl", (2.5, 0.22, 0.06), (wx, yb - 0.12, 0.82), None, mat=wood, bevel=0.008, outline=0.003, coll=coll)
    for k in range(5):
        if k % 2:
            _ball(coll, f"wsb{k}", (wx - 0.9 + k * 0.42, yb - 0.14, 0.9), 0.055, k)
        else:
            p = P.build("plant", f"wp{k}", {"size": 0.34, "seed": k}, coll)
            p.location = (wx - 0.9 + k * 0.42, yb - 0.14, 0.85)
    # white board on the brick with the crumpled portraits taped up big, the ad in the middle
    box("bd", (2.7, 0.04, 2.5), (1.35, yb - 0.02, 1.72), None, mat=_m("bd", "#FAF9F5", rough=0.9), bevel=0.004, outline=0.004, coll=coll)
    spots = [(0.42, 2.45, "pap0"), (1.05, 2.5, "pap3"), (2.3, 2.45, "pap2"), (0.42, 1.6, "pap4"), (2.3, 1.6, "pap5"), (0.45, 0.8, "face2"), (1.1, 0.78, "pap1"), (1.72, 0.8, "face4"), (2.32, 0.78, "pap3"), (1.68, 2.52, "face0")]
    for k, (x, z, im) in enumerate(spots):
        (_crumple if im.startswith("pap") else lambda c, n, i, a, b, l, r, seed: _pic(c, n, i, a, b, l, r))(coll, f"wp_{k}", im, 0.52, 0.69, (x, yb - 0.055, z), (HP, rnd.uniform(-0.06, 0.06), 0), seed=k)
        for s in (-1, 1):
            box(f"tp{k}{s}", (0.1, 0.004, 0.035), (x + s * 0.23, yb - 0.085, z + 0.33), "#E4D49A", bevel=0, outline=0, coll=coll, rot=(0, s * 0.6, 0))
    _pic(coll, "ad", "ad", 0.78, 1.04, (1.35, yb - 0.075, 1.66))
    # string line across the room with prints on clips
    for q, yy in enumerate((2.7, 1.0)):
        _seg(coll, f"ln{q}", (-w / 2, yy, 2.95), (w / 2, yy, 2.95), 0.005, blk)
        for k in range(8):
            x = -2.7 + k * 0.76 + q * 0.2
            im = f"{'pap' if (k + q) % 3 else 'face'}{(k * 2 + q) % 6}"
            box(f"cl{q}{k}", (0.03, 0.02, 0.05), (x, yy, 2.94), None, mat=al, bevel=0.003, outline=0, coll=coll)
            _crumple(coll, f"lp{q}{k}", im, 0.4, 0.53, (x, yy - 0.012, 2.65), (HP, rnd.uniform(-0.06, 0.06), rnd.uniform(-0.15, 0.15)), seed=30 + k + q * 9)
    # the long cutting table: photos in every state, green mat, scalpels, scissors, tape, glue, paper balls
    def table(n, tx, ty, W, D):
        box(n, (W, D, 0.05), (tx, ty, 0.78), None, mat=wood, bevel=0.01, outline=0.004, coll=coll)
        for sx in (-1, 1):
            for s in (-1, 1):
                _seg(coll, f"{n}l{sx}{s}", (tx + sx * (W / 2 - 0.12), ty + s * 0.06, 0.77), (tx + sx * (W / 2 - 0.12), ty + s * (D / 2 - 0.04), 0.0), 0.025, dw)
    table("t1", -1.7, 1.55, 1.7, 0.85)
    table("t2", 1.75, 1.2, 1.6, 0.85)
    for n, tx, ty in (("a", -1.7, 1.55), ("b", 1.75, 1.2)):
        box(f"{n}mat", (0.72, 0.5, 0.008), (tx - 0.1, ty - 0.08, 0.81), "#2E7A5A", bevel=0.002, outline=0.001, coll=coll)
        for k in range(8):
            box(f"{n}g{k}", (0.7, 0.002, 0.001), (tx - 0.1, ty - 0.3 + k * 0.062, 0.8145), "#8FC4A6", bevel=0, outline=0, coll=coll)
        for k in range(7):
            im = ["face1", "pap2", "face3", "pap0", "face5", "pap4", "face2"][k]
            x, y = tx - 0.62 + (k % 4) * 0.4 + rnd.uniform(-0.05, 0.05), ty - 0.2 + 0.32 * (k // 4) + rnd.uniform(-0.05, 0.05)
            _crumple(coll, f"{n}p{k}", im, 0.21, 0.28, (x, y, 0.82 + 0.004 * k), (0, 0, rnd.uniform(-0.7, 0.7)), seed=60 + k, amt=0.012 if im[0] == "f" else 0.035)
        for k in range(5):
            _ball(coll, f"{n}b{k}", (tx - 0.7 + k * 0.34 + rnd.uniform(-0.05, 0.05), ty + 0.28 + rnd.uniform(-0.05, 0.05), 0.86), rnd.uniform(0.045, 0.07), 80 + k, img=f"face{k}" if k % 2 else None)
        _scissors(coll, f"{n}s", (tx + 0.42, ty - 0.24, 0.815), 35, "#1C1C20")
        _seg(coll, f"{n}sc", (tx + 0.2, ty - 0.33, 0.825), (tx + 0.33, ty - 0.27, 0.825), 0.006, al)
        torus(f"{n}tp", 0.05, 0.018, (tx + 0.68, ty + 0.05, 0.825), "#E4D49A", outline=0.001, coll=coll, major_seg=20, minor_seg=6)
        cylinder(f"{n}gl", 0.035, 0.13, (tx + 0.66, ty + 0.28, 0.87), "#F4F2EC", outline=0.002, coll=coll)
        cone(f"{n}gc", 0.02, 0.05, (tx + 0.66, ty + 0.28, 0.955), "#D9682A", coll=coll, outline=0)
        box(f"{n}rl", (0.5, 0.04, 0.004), (tx - 0.15, ty - 0.38, 0.808), None, mat=al, bevel=0, outline=0.001, coll=coll, rot=(0, 0, 0.05))
    # one enormous torn portrait leaning on the wall, stack of prints beside it
    big = _crumple(coll, "big", "pap2", 1.15, 1.53, (-2.98, -0.7, 0.86), (HP - 0.08, 0, HP), seed=5, amt=0.07)
    for k in range(5):
        _crumple(coll, f"lw{k}", f"pap{(k + 3) % 6}", 0.6, 0.8, (-w / 2 + 0.03, -3.6 + k * 0.72 + (0.9 if k > 1 else 0), 2.2 + 0.1 * (k % 2)), (HP, rnd.uniform(-0.05, 0.05), HP), seed=100 + k)
    # copy stand on the right: camera on a column over a print, two lamps
    sx, sy = 2.45, -0.35
    box("cb", (0.8, 0.8, 0.72), (sx, sy, 0.36), None, mat=_m("flat", "#5B6168", rough=0.5), bevel=0.01, outline=0.004, coll=coll)
    for k in range(5):  # plan-chest drawers
        box(f"cbd{k}", (0.02, 0.72, 0.11), (sx - 0.405, sy, 0.1 + k * 0.135), "#6C737B", bevel=0.004, outline=0.002, coll=coll)
        box(f"cbh{k}", (0.02, 0.14, 0.015), (sx - 0.422, sy, 0.1 + k * 0.135), None, mat=al, bevel=0.002, outline=0, coll=coll)
    box("cst", (0.7, 0.62, 0.03), (sx, sy, 0.74), "#E9E7E0", bevel=0.004, outline=0.002, coll=coll)
    _seg(coll, "csc", (sx + 0.26, sy + 0.2, 0.74), (sx + 0.26, sy + 0.2, 1.75), 0.025, al)
    box("csa", (0.34, 0.05, 0.05), (sx + 0.12, sy + 0.2, 1.6), None, mat=al, bevel=0.004, outline=0.002, coll=coll)
    box("cam", (0.17, 0.12, 0.1), (sx - 0.04, sy + 0.08, 1.58), None, mat=blk, bevel=0.015, outline=0.003, coll=coll)
    cylinder("caml", 0.045, 0.12, (sx - 0.04, sy + 0.08, 1.48), None, mat=blk, outline=0.002, coll=coll)
    _crumple(coll, "csp", "pap5", 0.3, 0.4, (sx - 0.04, sy + 0.02, 0.76), (0, 0, 0.1), seed=9, amt=0.04)
    for s in (-1, 1):
        cone(f"cll{s}", 0.09, 0.15, (sx - 0.04, sy + s * 0.36, 1.18), None, mat=blk, rot=(s * 0.9, 0, 0), coll=coll, outline=0.002)
        _seg(coll, f"clr{s}", (sx + 0.26, sy + 0.2, 1.3), (sx - 0.04, sy + s * 0.4, 1.24), 0.01, al)
    _point(coll, "csl", (sx - 0.1, sy, 1.15), 14, (1.0, 0.92, 0.8), 0.1)
    # shelving with archive boxes and slide carousels, right wall
    for q in range(4):
        box(f"sh{q}", (0.36, 2.2, 0.035), (w / 2 - 0.2, -2.6, 0.9 + q * 0.52), None, mat=dw, bevel=0.004, outline=0.003, coll=coll)
        for k in range(7):
            c = ["#2B2B2E", "#A98B5E", "#C8322B", "#E9E5DA", "#3F5C7E"][(k * 3 + q) % 5]
            if (k + q) % 4 == 0:
                cylinder(f"cr{q}{k}", 0.13, 0.07, (w / 2 - 0.2, -3.55 + k * 0.31, 0.96 + q * 0.52), None, mat=blk, outline=0.002, coll=coll)
            else:
                hh = rnd.uniform(0.18, 0.36)
                box(f"ab{q}{k}", (0.28, 0.24, hh), (w / 2 - 0.2, -3.55 + k * 0.31, 0.92 + q * 0.52 + hh / 2), c, bevel=0.006, outline=0.003, coll=coll)
                box(f"abl{q}{k}", (0.003, 0.12, 0.06), (w / 2 - 0.343, -3.55 + k * 0.31, 0.92 + q * 0.52 + hh * 0.6), "#F4F2EC", bevel=0, outline=0, coll=coll)
    # floor full of offcuts, balls, torn strips, a bin overflowing
    for k in range(80):
        x, y = rnd.uniform(-2.7, 2.7), rnd.uniform(-3.2, 3.4)
        if abs(x) < 0.5 and y < 2.4 and k % 3:
            x += 0.9 if x > 0 else -0.9
        box(f"of{k}", (rnd.uniform(0.03, 0.16), rnd.uniform(0.012, 0.05), 0.003), (x, y, 0.003), ["#F3F1EA", "#1A1A1C", "#9A9A98", "#D9D4C8", "#C8A78E"][k % 5], bevel=0, outline=0, coll=coll, rot=(0, 0, rnd.uniform(0, 3)))
    for k in range(22):
        s = 1 if k % 2 else -1
        _ball(coll, f"fb{k}", (s * rnd.uniform(0.85, 2.6), rnd.uniform(-2.8, 3.2), 0.05), rnd.uniform(0.045, 0.085), 120 + k, img=f"face{k % 6}" if k % 3 == 0 else None)
    cylinder("bin", 0.18, 0.4, (0.72, 2.9, 0.2), None, mat=al, outline=0.004, coll=coll, r2=0.22)
    for k in range(9):
        _ball(coll, f"bb{k}", (0.72 + 0.11 * math.cos(k * 2.2), 2.9 + 0.11 * math.sin(k * 2.2), 0.42 + 0.03 * (k % 3)), 0.07, 150 + k)
    # the two artists at work, stools, paint-spattered lamp pendants
    a1 = _guy(coll, "ar1", -1.75, 2.35, 0, 44, "#1C1C20", prop="busy")
    a2 = _guy(coll, "ar2", 1.7, 2.02, 0, 58, "#5A6B7E", prop="busy")
    for n, x, y in (("ar1", -1.75, 2.35), ("ar2", 1.7, 2.02)):  # each tearing a print in two
        for s in (-1, 1):
            _crumple(coll, f"{n}tr{s}", "face1" if n == "ar1" else "face5", 0.17, 0.26, (x + s * 0.12, y - 0.45, 1.24), (HP - 0.3, s * 0.32, 0), seed=170 + s, amt=0.03)
    for k, (x, y) in enumerate(((-1.7, 1.55), (1.75, 1.2))):
        _seg(coll, f"pw{k}", (x, y, h), (x, y, 2.3), 0.006, blk)
        cone(f"ps{k}", 0.24, 0.2, (x, y, 2.28), None, mat=_m("pend", "#1F4D44", rough=0.35), coll=coll, outline=0.003)
        _point(coll, f"pl{k}", (x, y, 2.12), 42, (1.0, 0.88, 0.7), 0.12)
    lights(sky="#D7E2EA", ambient=0.4, sun_color="#FFEFD6", sun_energy=0.25, sun_angle=(50, 0, 30), fill=False)
    area_light("winl", (wx, yb - 0.4, 2.0), energy=70, size=2.0, color="#DCEBFA", rot=(R(-75), 0, 0))
    area_light("top", (0, 0.4, h - 0.35), energy=110, size=4.2, color="#FFF6E6", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -5.0, 2.4), energy=250, size=3.2, color="#FFF4E4", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0, 2.5, 0), "board": (0.55, 2.75, 0), "table": (-0.55, 1.1, 10), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -1.9, 0), "stand": (1.5, -0.4, -30), "entrance": (0, -3.4, 0)},
            "surfaces": {"ad": (1.35, yb - 0.1, 1.66), "table": (-1.7, 1.45, 0.82), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.1, 1.7), "target": (0, 1.5, 1.45)}}


# ================================================================ 3. the CDG show at the Met, 2017
def _drum(coll, n, x, y, r0, r1, h, mat, gap=0.0, gz=0.0, thick=0.12, yaw=0.0, slope=0.0):
    """A round white wall, r0 at the floor to r1 at the top, with an opening facing -Y (gap = half angle)."""
    N, M = 48, 14
    root = _root(coll, n, (x, y, 0), yaw)
    ps = []
    if gap:
        def ring(z0, z1, a0, a1, tag):
            pts = [[((r0 + (r1 - r0) * z / h) * math.sin(a), -(r0 + (r1 - r0) * z / h) * math.cos(a), z) for a in (a0 + (a1 - a0) * j / N for j in range(N + 1))] for z in (z0 + (z1 - z0) * i / M for i in range(M + 1))]
            return _sheet(n + tag, coll, pts, mat, thick=thick, smooth=True)
        def edge(z):
            return gap + slope * z
        pts = [[((r0 + (r1 - r0) * z / h) * math.sin(a), -(r0 + (r1 - r0) * z / h) * math.cos(a), z) for a in (edge(z) + (2 * math.pi - 2 * edge(z)) * j / N for j in range(N + 1))] for z in (gz * i / M for i in range(M + 1))]
        ps.append(_sheet(n + "w", coll, pts, mat, thick=thick, smooth=True))
        ps.append(ring(gz, h, 0, 2 * math.pi, "t"))
    else:
        ps.append(cylinder(n + "c", r0, h, (0, 0, h / 2), None, mat=mat, outline=0, coll=coll, verts=48, r2=r1))
    return _kit(coll, root, n, ps)


def _garment(coll, n, x, y, z, yaw, seed, style, col, wig="#D9B978", s=1.0):
    """One of the show's figures: white egg head, wild wig, black stand and a shape that is barely clothes."""
    rnd = random.Random(seed)
    r = _root(coll, n, (x, y, z), yaw)
    r.scale = (s, s, s)
    m = toon(col, pattern="fleece", rough=0.8, contrast=0.18, name=f"cdg_g{col}")
    m2 = toon(rnd.choice([col, "#7E1018"]) if col[1] in "BCD" else col, pattern="canvas", rough=0.7, contrast=0.25, name=f"cdg_g2{col}")
    blk = _m("stand", "#141416", rough=0.4)
    ps = [cylinder(n + "p", 0.012, 0.8, (0, 0, 0.4), None, mat=blk, outline=0, coll=coll, verts=8), box(n + "b", (0.34, 0.24, 0.012), (0, 0, 0.006), None, mat=blk, bevel=0.003, outline=0, coll=coll),
          sphere(n + "h", 0.095, (0, 0, 1.62), (0.9, 0.95, 1.25), None, mat=_m("egg", "#F5F2EA", rough=0.6), outline=0.002, coll=coll, segs=18), cylinder(n + "k", 0.04, 0.12, (0, 0, 1.5), None, mat=_m("egg", "#F5F2EA", rough=0.6), outline=0, coll=coll, verts=12)]
    if wig:
        wm = toon(wig, pattern="fleece", rough=0.95, contrast=0.4, name=f"cdg_wig{wig}")
        for k in range(20):
            a, e = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.15, 1.3)
            rr = rnd.uniform(0.1, 0.17)
            if math.cos(a) > 0.75 and e < 0.7:
                e = 1.0
            ps.append(torus(f"{n}w{k}", rnd.uniform(0.035, 0.065), 0.014, (rr * math.cos(e) * math.sin(a), 0.02 - rr * math.cos(e) * math.cos(a), 1.68 + rr * math.sin(e)), None, mat=wm, rot=(rnd.uniform(0, 3), rnd.uniform(0, 3), 0), outline=0, coll=coll, major_seg=12, minor_seg=5))
    if style == "lumps":  # Body Meets Dress: humps in the wrong places
        ps.append(capsule(n + "t", 0.17, 0.62, (0, 0, 1.12), None, mat=m, outline=0.003, coll=coll, r2=0.15))
        for k in range(5):
            a = rnd.uniform(0, 6.28)
            ps.append(sphere(f"{n}l{k}", rnd.uniform(0.11, 0.17), (0.14 * math.sin(a), -0.12 * math.cos(a), rnd.uniform(0.82, 1.38)), (1, 0.9, 1), None, mat=m, outline=0.003, coll=coll, segs=16))
        ps.append(cylinder(n + "s", 0.17, 0.35, (0, 0, 0.7), None, mat=m, outline=0.003, coll=coll, r2=0.19))
    elif style == "rose":  # coiled and quilted red
        for k in range(26):
            a, q = k * 2.4, k / 26
            ps.append(torus(f"{n}r{k}", 0.09 + 0.03 * math.sin(k), 0.035, (0.17 * math.sin(a) * (1.25 - 0.5 * abs(q - 0.4)), -0.17 * math.cos(a) * (1.25 - 0.5 * abs(q - 0.4)), 0.72 + q * 0.74), None, mat=[m, m2][k % 2], rot=(HP + rnd.uniform(-0.4, 0.4), 0, a), outline=0, coll=coll, major_seg=16, minor_seg=7))
        ps.append(capsule(n + "t", 0.17, 0.5, (0, 0, 1.08), None, mat=m2, outline=0.002, coll=coll))
    elif style == "strips":  # hanging ribbons
        ps.append(cone(n + "t", 0.27, 0.72, (0, 0, 1.16), None, mat=m, coll=coll, outline=0.003))
        for k in range(26):
            a = k * 2 * math.pi / 26
            L = rnd.uniform(0.35, 0.75)
            ps.append(box(f"{n}s{k}", (0.04, 0.012, L), (0.25 * math.sin(a), -0.25 * math.cos(a), 1.0 - L / 2 + rnd.uniform(0, 0.2)), None, mat=[m, m2][k % 2], bevel=0, outline=0, coll=coll, rot=(rnd.uniform(-0.1, 0.1), 0, a)))
    elif style == "bell":  # huge flat-shouldered black coat
        ps += [cylinder(n + "t", 0.36, 0.72, (0, 0, 0.98), None, mat=m, outline=0.003, coll=coll, r2=0.2, bevel=0.03), sphere(n + "u", 0.27, (0, 0, 1.3), (1.35, 0.9, 0.62), None, mat=m, outline=0.003, coll=coll)]
        for k in range(12):
            a = k * 2 * math.pi / 12
            ps.append(cylinder(f"{n}f{k}", 0.05, 0.62, (0.31 * math.sin(a), -0.31 * math.cos(a), 0.9), None, mat=m2, rot=(0, 0, 0), outline=0, coll=coll, verts=10, r2=0.02))
    elif style == "ruff":  # tiers of gathered cloth
        for q in range(7):
            rr = 0.17 + 0.035 * q
            for k in range(14):
                a = k * 2 * math.pi / 14 + q * 0.2
                ps.append(sphere(f"{n}q{q}{k}", 0.055, (rr * math.sin(a), -rr * math.cos(a), 1.4 - q * 0.115), (1, 0.6, 0.85), None, mat=[m, m2][q % 2], outline=0, coll=coll, segs=9))
        ps.append(cylinder(n + "t", 0.34, 0.76, (0, 0, 1.06), None, mat=m, outline=0, coll=coll, r2=0.15))
    else:  # "box": flat paper-doll dress with cut-outs
        ps += [box(n + "t", (0.62, 0.1, 0.72), (0, 0, 1.08), None, mat=m, bevel=0.04, outline=0.004, coll=coll), box(n + "u", (0.95, 0.1, 0.24), (0, 0, 1.36), None, mat=m, bevel=0.05, outline=0.004, coll=coll)]
        ps += [cylinder(f"{n}o{k}", 0.055, 0.115, (-0.18 + 0.18 * k, 0, 1.12 - 0.16 * (k % 2)), None, mat=m2, rot=(HP, 0, 0), outline=0.002, coll=coll) for k in range(3)]
    return _kit(coll, r, n, ps)


def cdg_met(coll, opts):
    rnd = random.Random(2017)
    w, y0, y1, h = 11.0, -7.0, 8.0, 4.9
    W_ = _m("mw", "#F6F6F5", pattern="plaster", rough=0.95, contrast=0.03)
    _shell(coll, w, y0, y1, h, _m("mf", "#3A3C40", pattern="concrete", rough=0.32, contrast=0.12), W_, _m("mc", "#D5D1C4", rough=0.95))
    gr = _m("grout", "#232427", rough=0.8)
    for k in range(17):  # slate floor laid in offset slabs
        box(f"gl{k}", (w, 0.008, 0.002), (0, y0 + k * 0.9, 0.0015), None, mat=gr, bevel=0, outline=0, coll=coll)
        for q in range(8):
            box(f"gs{k}{q}", (0.008, 0.9, 0.002), (-5.2 + q * 1.5 + 0.75 * (k % 2), y0 + 0.45 + k * 0.9, 0.0015), None, mat=gr, bevel=0, outline=0, coll=coll)
    # the lattice of fluorescent tubes: diagonal rows, some crossing, hung under a pale soffit grid
    tm, bar = _m("tube", "#FFFFFF", emission=3.2), _m("tbar", "#B9B7AE", rough=0.7)
    for r_ in range(15):
        for c_ in range(8):
            x, y = -5.2 + c_ * 1.45 + 0.5 * (r_ % 2), -5.6 + r_ * 0.95
            a = 0.62 if (r_ // 3) % 2 == 0 else -0.62
            box(f"tb{r_}{c_}", (1.25, 0.045, 0.045), (x, y, h - 0.42 - 0.07 * (r_ % 2)), None, mat=tm, bevel=0.01, outline=0, coll=coll, rot=(0, 0, a)).visible_shadow = False
    for k in range(9):
        for s in (1, -1):
            box(f"lt{k}{s}", (13, 0.03, 0.05), (0, -5 + k * 1.6, h - 0.3), None, mat=bar, bevel=0, outline=0, coll=coll, rot=(0, 0, s * 0.62)).visible_shadow = False
    # centre back: tall white cylinder with a doorway, two red figures inside behind a low rail
    _drum(coll, "cyl", 0.25, 4.6, 1.15, 1.15, 3.3, W_, gap=0.36, gz=2.15)
    plane("cylb", 1.9, 2.4, (0.25, 5.2, 1.2), (HP, 0, 0), mat=W_, coll=coll)
    for s in (-1, 1):
        _garment(coll, f"cr{s}", 0.25 + s * 0.24, 4.5, 0, 0, 40 + s, "rose", "#C81E28", wig="#E3C22E", s=0.92)
    _point(coll, "cyll", (0.25, 4.2, 2.3), 45, (1, 0.97, 0.92), 0.3)
    wm = _m("mrail", "#FFFFFF", rough=0.4)
    for s in (-1, 1):
        _seg(coll, f"rl{s}", (0.25 + s * 0.36, 3.42, 0), (0.25 + s * 0.36, 3.42, 0.5), 0.016, wm)
    _seg(coll, "rlt", (-0.11, 3.42, 0.5), (0.61, 3.42, 0.5), 0.016, wm)
    # left: the tilted cone, wider at the top, cut open like a stage with a curved white plinth
    _drum(coll, "cone", -3.0, 2.3, 1.35, 1.95, 2.7, W_, gap=0.72, gz=2.05, slope=0.06, yaw=34)
    cylinder("conef", 1.33, 0.24, (-3.0, 2.3, 0.12), None, mat=W_, outline=0, coll=coll, verts=48)
    cylinder("conep", 0.95, 0.238, (-2.45, 1.45, 0.119), None, mat=W_, outline=0, coll=coll, verts=48)
    for k, (dx, dy, st, c, wg) in enumerate(((-0.55, 0.35, "lumps", "#E04A5A", "#2A2426"), (-0.05, 0.55, "strips", "#D22A2E", "#C6D83A"), (0.45, 0.45, "ruff", "#F0A3B4", "#2A2426"), (-0.1, -0.15, "rose", "#D9622A", "#C6D83A"), (0.65, -0.25, "box", "#E9B7C2", "#2A2426"))):
        _garment(coll, f"cn{k}", -3.0 + dx, 2.3 + dy, 0.24, 25, 50 + k, st, c, wig=wg, s=0.88)
    _point(coll, "conel", (-2.7, 1.9, 2.1), 40, (1, 0.98, 0.95), 0.3)
    # right: the raised box on legs with two black figures up high and more in the arch under it
    bx, by = 2.75, 3.4
    for s in (-1, 1):
        box(f"lg{s}", (0.24, 1.0, 1.75), (bx + s * 0.62, by, 0.875), None, mat=W_, bevel=0, outline=0, coll=coll)
        box(f"bs{s}", (0.16, 1.0, 1.95), (bx + s * 0.74, by, 2.72), None, mat=W_, bevel=0, outline=0, coll=coll)
    for z in (1.76, 3.7):
        box(f"bh{z}", (1.64, 1.0, 0.16), (bx, by, z), None, mat=W_, bevel=0, outline=0, coll=coll)
    box("bbk", (1.5, 0.06, 1.95), (bx, by + 0.47, 2.72), None, mat=_m("mw2", "#E4E4E3", rough=0.95), bevel=0, outline=0, coll=coll)
    for s in (-1, 1):
        _garment(coll, f"up{s}", bx + s * 0.3, by, 1.84, 0, 60 + s, "bell", "#17171A", wig="#1A1718", s=0.92)
        _garment(coll, f"un{s}", bx + s * 0.24, by + 0.1, 0, 0, 64 + s, "strips", "#1B1B1F", wig=None, s=0.86)
    # far right front: quarter arch with a figure inside and beige dresses on the cloud shelf above
    ax, ay = 4.2, 0.6
    arc = [[(ax + 1.3 - 2.3 * math.sin(a), ay + q, 1.75 * math.cos(a)) for q in (-0.6, 0.6)] for a in (HP * i / 20 for i in range(21))]
    _sheet("arch", coll, arc, W_, thick=0.12, smooth=True)
    box("archb", (2.0, 0.06, 1.6), (ax + 0.35, ay + 0.58, 0.8), None, mat=W_, bevel=0, outline=0, coll=coll)
    box("archf", (2.6, 1.5, 0.16), (ax + 0.1, ay - 0.1, 0.08), None, mat=W_, bevel=0, outline=0, coll=coll)
    for k in range(2):
        _garment(coll, f"ag{k}", ax - 0.25 + k * 0.62, ay - 0.05, 0.16, -20, 70 + k, ["ruff", "bell"][k], ["#C9A878", "#B98A58"][k], wig="#E9DDC4", s=0.72)
    box("clf", (2.3, 1.1, 0.1), (ax + 0.35, ay, 1.82), None, mat=W_, bevel=0, outline=0, coll=coll)
    for k in range(3):
        _garment(coll, f"cg{k}", ax - 0.4 + k * 0.62, ay, 1.87, -10, 74 + k, ["strips", "ruff", "lumps"][k], ["#D9C29A", "#EADFC8", "#C9A878"][k], wig="#CDB890", s=0.72)
        cl = [[(ax - 0.4 + k * 0.62 + 0.36 * math.cos(a), ay + 0.3 * q, 3.1 + 0.3 * math.sin(a)) for q in (-1, 1)] for a in (math.pi * i / 14 for i in range(15))]
        _sheet(f"cloud{k}", coll, cl, W_, thick=0.08, smooth=True)
    # house shape at far left front with black figures on its plinth
    hx, hy = -4.35, -0.9
    hs = [[(hx + px, hy + q, pz) for q in (-0.7, 0.7)] for px, pz in ((-0.95, 0), (-0.95, 1.9), (0, 2.6), (0.95, 1.9), (0.95, 0))]
    _sheet("house", coll, hs, W_, thick=0.12)
    box("houseb", (1.9, 0.06, 1.95), (hx, hy + 0.68, 0.97), None, mat=W_, bevel=0, outline=0, coll=coll)
    box("housep", (1.8, 1.9, 0.2), (hx + 0.1, hy - 0.3, 0.1), None, mat=W_, bevel=0, outline=0, coll=coll)
    for k in range(3):
        _garment(coll, f"hg{k}", hx - 0.5 + k * 0.5, hy - 0.15 * k, 0.2, 25, 80 + k, ["bell", "ruff", "box"][k], "#1B1B1F", wig=["#D9B978", "#8FA9D8", "#D9B978"][k], s=0.86)
    # red line-up along the back wall, white columns, wall title, visitors
    for k in range(6):
        _garment(coll, f"rd{k}", -5.0 + k * 0.62 if k < 4 else 3.9 + (k - 4) * 0.7, 7.1, 0, 0, 90 + k, ["rose", "strips", "lumps", "ruff", "bell", "bell"][k], "#C81E28" if k < 4 else "#17171A", wig="#D9B978", s=0.95)
    for k, (x, y) in enumerate(((-1.55, 5.9), (1.95, 6.2))):
        cylinder(f"col{k}", 0.24, h, (x, y, h / 2), None, mat=W_, outline=0, coll=coll, verts=32)
    box("tw", (1.9, 0.16, 2.6), (-1.0, 6.9, 1.3), None, mat=W_, bevel=0, outline=0, coll=coll)
    for k, (x, y, yaw, c, hat) in enumerate(((-1.45, 2.7, 140, "#1C1C20", None), (1.5, 2.2, -150, "#C9B48E", None), (1.95, 2.45, -165, "#17305C", None), (-1.0, 5.3, 160, "#8A8D92", None))):
        _guy(coll, f"vis{k}", x, y, yaw, 200 + k, c, shoes=k < 2)
    lights(sky="#F3F5F7", ambient=0.62, sun_color="#FFFFFF", sun_energy=0.1, sun_angle=(35, 0, 15), fill=False)
    area_light("top", (0, 1.5, h - 0.6), energy=300, size=7.5, color="#FAFCFF", rot=(0, 0, 0))
    area_light("topf", (0, -3.0, h - 0.6), energy=130, size=5.0, color="#FAFCFF", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -6.2, 2.8), energy=190, size=4.0, color="#FFFDF8", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.1, 2.4, 0), "cone": (-1.5, 0.5, 20), "vis_l": (-1.35, 3.1, 60), "vis_r": (1.5, 3.0, -60), "box": (1.5, 1.4, -10), "left": (-0.8, -0.8, 10), "right": (0.8, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"cone": (-2.7, 1.8, 1.3), "tower": (bx, by - 0.4, 2.6), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -6.2, 1.8), "target": (0, 1.8, 1.6)}}


# ================================================================ 4. the bedroom on drop morning
def cdg_bedroom(coll, opts):
    rnd = random.Random(518)
    w, y0, y1, h = 4.7, -5.2, 3.5, 2.75
    wood, dw = _m("bw", "#D2A56C", pattern="wood", scale=1.3, rough=0.45), _m("bdw", "#4A3222", pattern="wood", scale=1.3, rough=0.5)
    blk, al = _m("blk", "#17171A", rough=0.35), _m("alu", "#C4C8CC", metallic=0.7, rough=0.35)
    _shell(coll, w, y0, y1, h, _m("bfl", "#A8703E", pattern="planks", scale=1.2, rough=0.35, contrast=0.25), _m("bwl", "#5E7C94", pattern="plaster", rough=0.95, contrast=0.08), _m("bcl", "#EFEDE6", rough=0.95))
    yb = y1 - 0.04
    for sx in (1, -1):
        box(f"sk{sx}", (0.03, y1 - y0, 0.14), (sx * (w / 2 - 0.015), (y0 + y1) / 2, 0.07), "#F1EFE8", bevel=0, outline=0.001, coll=coll)
    box("skb", (w, 0.03, 0.14), (0, yb, 0.07), "#F1EFE8", bevel=0, outline=0.001, coll=coll)
    # window over the city, radiator under it, blind half up, sill clutter
    wx = 0.95
    _pic(coll, "win", "morning", 1.5, 1.35, (wx, yb - 0.01, 1.78), emission=1.15)
    tr = _m("trim", "#F7F5EE", rough=0.6)
    for x in (-0.77, 0, 0.77):
        box(f"wf{x}", (0.06, 0.09, 1.45), (wx + x, yb - 0.05, 1.78), None, mat=tr, bevel=0.005, outline=0.002, coll=coll)
    for z in (1.08, 1.78, 2.48):
        box(f"wg{z}", (1.6, 0.09, 0.06), (wx, yb - 0.05, z), None, mat=tr, bevel=0.005, outline=0.002, coll=coll)
    for k in range(9):
        box(f"bl{k}", (1.46, 0.04, 0.008), (wx, yb - 0.1, 2.44 - k * 0.04), "#EDE6D4", bevel=0, outline=0, coll=coll, rot=(0.5, 0, 0))
    box("sill", (1.7, 0.2, 0.05), (wx, yb - 0.12, 1.04), None, mat=tr, bevel=0.006, outline=0.003, coll=coll)
    for k in range(13):
        box(f"rad{k}", (0.07, 0.12, 0.6), (wx - 0.6 + k * 0.1, yb - 0.12, 0.48), "#ECEAE3", bevel=0.025, outline=0.002, coll=coll)
    for k in range(3):
        p = P.build("plant", f"sp{k}", {"size": 0.3 + 0.05 * k, "seed": 5 + k}, coll)
        p.location = (wx - 0.55 + k * 0.3, yb - 0.13, 1.065)
    # desk at the left with the laptop open on the drop page, second screen, phone, coffee, lamp, keyboard
    dx, dy = -1.2, 2.85
    box("dk", (1.75, 0.72, 0.05), (dx, dy, 0.76), None, mat=wood, bevel=0.01, outline=0.004, coll=coll)
    for sx in (-0.8, 0.8):
        for s in (-0.3, 0.3):
            box(f"dl{sx}{s}", (0.05, 0.05, 0.74), (dx + sx, dy + s, 0.37), None, mat=blk, bevel=0.004, outline=0.002, coll=coll)
    box("lpb", (0.44, 0.3, 0.016), (dx + 0.05, dy - 0.16, 0.795), None, mat=al, bevel=0.005, outline=0.002, coll=coll)
    box("lpk", (0.38, 0.13, 0.002), (dx + 0.05, dy - 0.11, 0.804), "#222226", bevel=0, outline=0, coll=coll)
    box("lps", (0.46, 0.014, 0.3), (dx + 0.05, dy + 0.02, 0.95), None, mat=al, bevel=0.005, outline=0.002, coll=coll, rot=(-0.2, 0, 0))
    _pic(coll, "lpp", "page", 0.43, 0.27, (dx + 0.05, dy + 0.009, 0.95), rot=(HP - 0.2, 0, 0), emission=1.5)
    box("mon", (0.92, 0.04, 0.56), (dx + 0.05, yb - 0.16, 1.42), None, mat=blk, bevel=0.01, outline=0.003, coll=coll)
    _pic(coll, "monp", "page", 0.87, 0.51, (dx + 0.05, yb - 0.183, 1.42), emission=1.4)
    cylinder("mons", 0.025, 0.4, (dx + 0.05, yb - 0.13, 0.98), None, mat=blk, outline=0, coll=coll)
    cylinder("mug", 0.042, 0.1, (dx + 0.48, dy - 0.15, 0.835), "#C8322B", outline=0.002, coll=coll)
    torus("mugh", 0.03, 0.008, (dx + 0.53, dy - 0.15, 0.835), "#C8322B", rot=(HP, 0, 0), outline=0, coll=coll, major_seg=14, minor_seg=5)
    box("nb", (0.2, 0.26, 0.02), (dx - 0.45, dy - 0.14, 0.795), "#E3B02C", bevel=0.004, outline=0.002, coll=coll, rot=(0, 0, 0.3))
    _seg(coll, "la", (dx - 0.72, dy + 0.18, 0.78), (dx - 0.72, dy + 0.1, 1.2), 0.012, blk)
    _seg(coll, "lb", (dx - 0.72, dy + 0.1, 1.2), (dx - 0.5, dy - 0.02, 1.38), 0.012, blk)
    cone("lc", 0.085, 0.13, (dx - 0.47, dy - 0.05, 1.33), None, mat=_m("lamp", "#E3B02C", rough=0.4), rot=(0, -0.5, 0), coll=coll, outline=0.002)
    _point(coll, "ll", (dx - 0.46, dy - 0.06, 1.24), 12, (1.0, 0.85, 0.6), 0.05)
    ch = P.build("office_chair", "chair", {}, coll)
    ch.location = (dx + 0.05, dy - 0.95, 0)
    ch.rotation_euler = (0, 0, 2.6)
    # calendar with the 18th circled, digital clock, posters, eye print sheet, pennant string lights
    _pic(coll, "cal", "cal", 0.5, 0.6, (-0.18, yb - 0.02, 1.85))
    box("dck", (0.34, 0.1, 0.14), (dx + 0.62, dy + 0.2, 0.86), None, mat=blk, bevel=0.015, outline=0.003, coll=coll)
    seg = _m("seg", "#FF3B2E", emission=5.0)
    for i, d_ in enumerate("1059"):  # seven-segment 10:59
        on = {"1": "bc", "0": "abcdef", "5": "acdfg", "9": "abcdfg"}[d_]
        ox = dx + 0.62 - 0.115 + i * 0.066 + (0.02 if i > 1 else 0)
        for s_, (px, pz, hz) in {"a": (0, 0.036, 1), "g": (0, 0, 1), "d": (0, -0.036, 1), "f": (-0.018, 0.018, 0), "b": (0.018, 0.018, 0), "e": (-0.018, -0.018, 0), "c": (0.018, -0.018, 0)}.items():
            if s_ in on:
                box(f"sg{i}{s_}", (0.03 if hz else 0.007, 0.004, 0.007 if hz else 0.03), (ox + px, dy + 0.147, 0.86 + pz), None, mat=seg, bevel=0, outline=0, coll=coll)
    for s in (-1, 1):
        box(f"sgc{s}", (0.008, 0.004, 0.008), (dx + 0.62 - 0.007, dy + 0.147, 0.86 + s * 0.016), None, mat=seg, bevel=0, outline=0, coll=coll)
    for k, (im, yy, z, a, b) in enumerate((("eyes", -0.3, 1.75, 0.8, 1.2), ("ad", 0.75, 1.85, 0.62, 0.83), ("st3", -1.35, 2.05, 0.8, 0.59), ("st0", -1.35, 1.38, 0.8, 0.59), ("pap2", -2.3, 1.75, 0.68, 0.9), ("deck5", 1.4, 1.75, 0.24, 0.9), ("deck3", 1.72, 1.75, 0.24, 0.9))):
        _pic(coll, f"po{k}", im, a, b, (-w / 2 + 0.025, yy, z), rot=(HP, 0, HP))
    # right: bed under a shelf of boxes, plaid blanket, pillows, open delivery with the plain pair
    bx, by = 1.62, 1.2
    box("bf", (1.35, 2.3, 0.28), (bx, by, 0.2), None, mat=dw, bevel=0.015, outline=0.004, coll=coll)
    box("bm", (1.28, 2.2, 0.22), (bx, by, 0.42), "#F1EFE8", bevel=0.06, outline=0.003, coll=coll)
    box("bk", (1.38, 1.5, 0.12), (bx, by - 0.4, 0.52), None, mat=toon("#B0302C", pattern="plaid", scale=1.2, contrast=0.5, rough=0.95, name="cdg_plaid"), bevel=0.05, outline=0.003, coll=coll)
    for k in range(2):
        box(f"pi{k}", (0.55, 0.36, 0.17), (bx - 0.3 + k * 0.6, by + 0.85, 0.62), ["#F7F5EE", "#2C3E57"][k], bevel=0.08, outline=0.003, coll=coll, rot=(0.45, 0, 0))
    box("hb", (1.42, 0.08, 0.95), (bx, by + 1.17, 0.5), None, mat=dw, bevel=0.015, outline=0.004, coll=coll)
    for q in range(2):
        box(f"bsh{q}", (0.3, 2.7, 0.035), (w / 2 - 0.16, 0.6, 1.55 + q * 0.5), None, mat=wood, bevel=0.004, outline=0.003, coll=coll)
        for k in range(7):
            yy = -0.6 + k * 0.38
            if (k + q) % 2:
                for d_ in range(2):
                    _sneak(coll, f"bsn{q}{k}{d_}", k * 3 + q, (w / 2 - 0.17, yy - 0.06 + d_ * 0.13, 1.575 + q * 0.5), 90, 0.62)
            else:
                for d_ in range(2 + (k % 3 == 0)):
                    box(f"bsb{q}{k}{d_}", (0.25, 0.33, 0.12), (w / 2 - 0.16, yy, 1.63 + q * 0.5 + d_ * 0.125), COLS[(k * 3 + d_ * 4 + q) % 11], bevel=0.005, outline=0.002, coll=coll)
    if opts.get("rack") == "opened":  # the delivery, opened: brown carton, tissue, lid thrown aside
        ox, oy = 1.3, 0.0
        box("cb", (0.62, 0.44, 0.03), (ox, oy, 0.6), "#B98A55", bevel=0.003, outline=0.003, coll=coll)
        for s in (-1, 1):
            box(f"cbs{s}", (0.02, 0.44, 0.22), (ox + s * 0.3, oy, 0.7), "#B98A55", bevel=0.002, outline=0.003, coll=coll)
            box(f"cbt{s}", (0.62, 0.02, 0.22), (ox, oy + s * 0.21, 0.7), "#B98A55", bevel=0.002, outline=0.003, coll=coll)
            box(f"cbf{s}", (0.24, 0.42, 0.012), (ox + s * 0.41, oy, 0.78), "#C79A64", bevel=0.002, outline=0.002, coll=coll, rot=(0, s * 0.5, 0))
        for k in range(12):
            _ball(coll, f"ts{k}", (ox + rnd.uniform(-0.24, 0.24), oy + rnd.uniform(-0.15, 0.15), 0.74 + rnd.uniform(0, 0.05)), 0.085, 300 + k)
        A.single(coll, "pl1", "plain", (ox + 0.02, oy, 0.86), (0, 14, 70), 1.0)
    # shelf over the desk with toys, a camera and books; prints pinned round it; things left on the floor
    box("osh", (1.7, 0.22, 0.03), (dx, yb - 0.12, 2.0), None, mat=wood, bevel=0.004, outline=0.003, coll=coll)
    for k in range(9):
        hh = 0.17 + 0.05 * ((k * 3) % 4) / 3
        box(f"obk{k}", (0.035, 0.15, hh), (dx - 0.8 + k * 0.042, yb - 0.12, 2.015 + hh / 2), COLS[(k * 3 + 1) % 11], bevel=0.003, outline=0.002, coll=coll)
    for k in range(3):  # vinyl toy figures
        c = ["#E87AA4", "#59C3D0", "#E3B02C"][k]
        x = dx - 0.28 + k * 0.17
        capsule(f"ty{k}", 0.04, 0.09, (x, yb - 0.12, 2.085), c, outline=0.002, coll=coll)
        sphere(f"tyh{k}", 0.052, (x, yb - 0.12, 2.18), (1, 1, 0.95), c, outline=0.002, coll=coll, segs=14)
        for s in (-1, 1):
            sphere(f"tye{k}{s}", 0.02, (x + s * 0.035, yb - 0.12, 2.23), (1, 0.6, 1), c, outline=0, coll=coll, segs=8)
            sphere(f"tyo{k}{s}", 0.009, (x + s * 0.018, yb - 0.17, 2.185), (1, 0.5, 1), "#111113", outline=0, coll=coll, segs=6)
    box("ocm", (0.15, 0.08, 0.1), (dx + 0.32, yb - 0.12, 2.065), None, mat=blk, bevel=0.01, outline=0.002, coll=coll)
    cylinder("ocl", 0.035, 0.06, (dx + 0.32, yb - 0.18, 2.065), None, mat=al, rot=(HP, 0, 0), outline=0.001, coll=coll)
    for k in range(3):
        box(f"osb{k}", (0.33, 0.2, 0.11), (dx + 0.62, yb - 0.12, 2.07 + k * 0.115), COLS[(k * 4 + 2) % 11], bevel=0.004, outline=0.002, coll=coll)
    for k, (x, z, im, a, b) in enumerate(((dx - 0.7, 1.45, "st2", 0.4, 0.29), (dx - 0.7, 1.75, "st4", 0.4, 0.29), (dx + 0.72, 1.5, "pap4", 0.3, 0.4), (-0.18, 1.32, "st5", 0.42, 0.31))):
        _pic(coll, f"bp{k}", im, a, b, (x, yb - 0.02, z), rot=(HP, 0.04 * (-1) ** k, 0))
    for k, (x, y, c) in enumerate(((-1.35, 0.35, "#2C5FA8"), (0.35, 1.75, "#1C1C20"))):  # dropped clothes
        for q in range(4):
            sphere(f"cl{k}{q}", 0.15, (x + 0.12 * math.cos(q * 1.7), y + 0.1 * math.sin(q * 1.7), 0.03), (1.1, 0.9, 0.38), None, mat=toon(c, pattern="fleece", rough=0.95, name=f"cdg_fl{c}"), outline=0.002, coll=coll, segs=12)
    A.pair(coll, "own", "plain", (-1.35, 1.15, 0), yaw=25, k=0.95, gap=0.08)
    box("cons", (0.3, 0.22, 0.05), (0.32, 2.95, 0.03), None, mat=blk, bevel=0.01, outline=0.002, coll=coll)
    # clothes rail, stacked boxes, skateboard, hamper, rug, slippers of paper on the floor
    rx = -w / 2 + 0.36
    for yy in (-1.9, -0.2):
        _seg(coll, f"cr{yy}", (rx, yy, 0), (rx, yy, 1.05), 0.016, blk)
    _seg(coll, "crt", (rx, -1.9, 1.05), (rx, -0.2, 1.05), 0.016, blk)
    for k in range(17):
        c = COLS[(k * 4 + 1) % 11]
        L = rnd.uniform(0.5, 0.75)
        box(f"cg{k}", (0.42, 0.055, L), (rx, -1.85 + k * 0.1, 1.02 - L / 2), None, mat=toon(c, pattern=["fleece", "denim", "plaid", "canvas"][k % 4], rough=0.9, contrast=0.25, name=f"cdg_r{c}{k % 4}"), bevel=0.022, outline=0.002, coll=coll)
    for q in range(2):
        for k in range(5 - q * 2):
            box(f"sb{q}{k}", (0.36, 0.26, 0.135), (-2.1 + q * 0.4, 0.75 + 0.03 * k, 0.07 + k * 0.14), COLS[(k * 5 + q * 3 + 2) % 11], bevel=0.005, outline=0.003, coll=coll, rot=(0, 0, rnd.uniform(-0.12, 0.12)))
    _board(coll, "bd", 3, (-0.12, yb - 0.17, 0.42), rot=(HP - 0.15, 0, 0), L=0.8)
    box("rug", (2.2, 2.8, 0.014), (-0.1, -0.5, 0.008), None, mat=_m("brug", "#E7E0CF", pattern="fleece", rough=0.95), bevel=0.004, outline=0.002, coll=coll)
    for k in range(6):
        for q in range(3):
            box(f"rg{k}{q}", (0.26, 0.26, 0.003), (-0.75 + q * 0.65, -1.65 + k * 0.46, 0.0165), ["#1C1C20", "#C8322B"][(k + q) % 2], bevel=0, outline=0, coll=coll, rot=(0, 0, math.pi / 4))
    for k in range(30):  # string lights along the top of the walls
        x = -w / 2 + 0.1 + k * (w - 0.2) / 29
        sphere(f"fl{k}", 0.018, (x, yb - 0.06, 2.62 - 0.06 * abs(math.sin(k * 0.62))), (1, 1, 1.3), None, mat=_m("fairy", "#FFD98A", emission=6.0), outline=0, coll=coll, segs=8).visible_shadow = False
    lights(sky="#E3ECF4", ambient=0.42, sun_color="#FFE9C8", sun_energy=0.35, sun_angle=(55, 0, 150), fill=False)
    area_light("winl", (wx, yb - 0.4, 1.9), energy=60, size=1.6, color="#FFEBD0", rot=(R(-70), 0, 0))
    area_light("top", (0, 0.3, h - 0.25), energy=75, size=3.6, color="#FFF6E8", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -4.6, 2.2), energy=230, size=3.0, color="#FFF4E4", rot=(R(74), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.2, 2.3, 0), "desk": (-0.3, 1.75, 0), "bed": (0.45, 0.2, 10), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -1.8, 0), "entrance": (0, -3.2, 0)},
            "surfaces": {"screen": (dx + 0.05, yb - 0.2, 1.42), "bed": (1.3, 0, 0.85), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -4.6, 1.6), "target": (0, 1.4, 1.3)}}


# ================================================================ 5. the sneaker shop
def cdg_sneaker(coll, opts):
    rnd = random.Random(11)
    w, y0, y1, h = 6.0, -5.8, 4.2, 3.3
    blk, wh, al = _m("nblk", "#131315", rough=0.3), _m("nwh", "#F3F2EE", rough=0.5), _m("alu", "#C4C8CC", metallic=0.7, rough=0.35)
    _shell(coll, w, y0, y1, h, _m("nfl", "#E9E8E4", rough=0.18), _m("nwl", "#1B1B1E", pattern="plaster", rough=0.9, contrast=0.1), _m("ncl", "#0F0F11", rough=0.95))
    for i in range(10):  # black and white checkerboard floor
        for j in range(17):
            if (i + j) % 2:
                box(f"ck{i}{j}", (0.6, 0.6, 0.003), (-2.7 + i * 0.6, y0 + 0.3 + j * 0.6, 0.001), None, mat=_m("chk", "#1A1A1D", rough=0.18), bevel=0, outline=0, coll=coll)
    yb = y1 - 0.04
    glow = _m("strip", "#FFFFFF", emission=5.0)
    # ceiling: concentric light frames and tracks
    for k, (a, b) in enumerate(((2.3, 3.6), (1.4, 2.5))):
        for s in (-1, 1):
            box(f"lf{k}{s}", (0.05, b * 2, 0.03), (s * a, -0.5, h - 0.05 - 0.02 * k), None, mat=glow, bevel=0, outline=0, coll=coll)
            box(f"lg{k}{s}", (a * 2, 0.05, 0.03), (0, -0.5 + s * b, h - 0.05 - 0.02 * k), None, mat=glow, bevel=0, outline=0, coll=coll)
    _track(coll, "tk0", -2.4, 2.4, 1.6, h - 0.1, 7, (0, yb, 1.7), energy=60)
    # back wall: a big eye-print mural framed in light, sign over it, the pairs on glass ledges in front
    _pic(coll, "mu", "eyes", 1.5, 2.25, (0, yb - 0.02, 1.5))
    for s in (-1, 1):
        box(f"muf{s}", (0.05, 0.06, 2.35), (s * 0.8, yb - 0.03, 1.5), None, mat=glow, bevel=0, outline=0, coll=coll)
        box(f"mug{s}", (1.65, 0.06, 0.05), (0, yb - 0.03, 1.5 + s * 1.17), None, mat=glow, bevel=0, outline=0, coll=coll)
    _pic(coll, "sign", "sign", 1.7, 0.37, (0, yb - 0.04, 2.98), emission=2.5)
    # lit cubby grid either side of the mural and down both walls
    def cubby(n, loc, yaw, cols, rows, seed, cw=0.46, chh=0.4):
        r = _root(coll, n, loc, yaw)
        ps = [box(n + "bk", (cols * cw, 0.02, rows * chh), (0, 0, rows * chh / 2), None, mat=_m("cbk", "#F7F6F2", emission=0.8), bevel=0, outline=0, coll=coll)]
        for i in range(cols + 1):
            ps.append(box(f"{n}v{i}", (0.025, 0.3, rows * chh), ((i - cols / 2) * cw, -0.15, rows * chh / 2), None, mat=blk, bevel=0, outline=0.001, coll=coll))
        for j in range(rows + 1):
            ps.append(box(f"{n}h{j}", (cols * cw + 0.025, 0.3, 0.025), (0, -0.15, j * chh), None, mat=blk, bevel=0, outline=0.001, coll=coll))
            if j:
                ps.append(box(f"{n}l{j}", (cols * cw - 0.04, 0.012, 0.01), (0, -0.28, j * chh - 0.018), None, mat=glow, bevel=0, outline=0, coll=coll))
        for i in range(cols):
            for j in range(rows):
                x, k = (i + 0.5 - cols / 2) * cw, i * 5 + j * 3 + seed
                if k % 6 == 0:
                    q = A.pair(coll, f"{n}p{i}{j}", "plain" if k % 12 else "eyes", (x, -0.16, j * chh + 0.014), yaw=66 if k % 4 else -66, k=0.95, gap=0.075)
                    ps.append(q)
                else:
                    for d_ in range(2):
                        ps.append(_sneak(coll, f"{n}s{i}{j}{d_}", k, (x + 0.01, -0.21 + d_ * 0.12, j * chh + 0.014), 90 if j % 2 else -90, 1.0))
        return _kit(coll, r, n, ps)
    cubby("cbL", (-1.85, yb - 0.02, 0.5), 0, 4, 6, 1)
    cubby("cbR", (1.85, yb - 0.02, 0.5), 0, 4, 6, 2)
    cubby("cwL", (-w / 2 + 0.02, 0.3, 0.55), 90, 12, 5, 3)
    cubby("cwR", (w / 2 - 0.02, 0.3, 0.55), -90, 12, 5, 4)
    for s in (-1, 1):  # drawers below, stock boxes on top
        for k in range(12):
            box(f"dw{s}{k}", (0.36, 0.44, 0.42), (s * (w / 2 - 0.19), -2.23 + k * 0.46, 0.23), None, mat=blk, bevel=0.006, outline=0.002, coll=coll)
            box(f"dh{s}{k}", (0.012, 0.16, 0.015), (s * (w / 2 - 0.38), -2.23 + k * 0.46, 0.34), None, mat=al, bevel=0, outline=0, coll=coll)
            for q in range(2 + (k % 3 == 1)):
                box(f"sb{s}{k}{q}", (0.26, 0.36, 0.13), (s * (w / 2 - 0.17), -2.23 + k * 0.46, 2.64 + q * 0.135), ["#F3F2EE", "#C8322B", "#1C1C20", "#D9682A", "#8A8D92"][(k * 2 + q) % 5], bevel=0.005, outline=0.002, coll=coll)
    # centre back plinths: the eyes pair turning its heel, its side and its toe to the room, under a glass dome
    for k, (x, y, z) in enumerate(((-0.72, 2.75, 0.62), (0.0, 3.1, 0.95), (0.72, 2.75, 0.62))):
        cylinder(f"pd{k}", 0.31, z, (x, y, z / 2), None, mat=wh, outline=0.004, coll=coll, verts=40)
        torus(f"pr{k}", 0.31, 0.012, (x, y, z - 0.03), None, mat=glow, outline=0, coll=coll, major_seg=40, minor_seg=6)
        if k == 1:
            A.single(coll, "hs1", "eyes", (x - 0.02, y, z), (0, 0, 90), 1.6)
        else:
            A.pair(coll, f"hs{k}", "eyes", (x, y, z), yaw=[158, 0, -28][k], k=1.25, gap=0.08)
        _spot(coll, f"ps{k}", (x, y - 1.2, h - 0.3), (x, y, z), energy=55, color=(1, 0.98, 0.95), size_deg=26)
    _pic(coll, "one", "tag", 0.3, 0.11, (0, 2.785, 0.7), rot=(HP, 0, 0))
    # leather bench, foot measure, try-on mirror, shoehorn, open box, counter with till at right front
    bx, by = -1.55, 1.0
    box("bn", (0.62, 1.5, 0.16), (bx, by, 0.42), None, mat=_m("bnl", "#C8322B", pattern="leather", rough=0.4), bevel=0.05, outline=0.004, coll=coll)
    for k in range(3):
        for s in (-1, 1):
            sphere(f"bt{k}{s}", 0.018, (bx + s * 0.13, by - 0.48 + k * 0.48, 0.5), (1, 1, 0.5), "#7E1C18", outline=0, coll=coll, segs=8)
    for sx in (-0.24, 0.24):
        for s in (-0.62, 0.62):
            _seg(coll, f"bnl{sx}{s}", (bx + sx, by + s, 0.36), (bx + sx, by + s, 0), 0.016, al)
    box("fm", (0.14, 0.36, 0.012), (-0.95, 1.35, 0.01), None, mat=al, bevel=0.003, outline=0.002, coll=coll, rot=(0, 0, 0.3))
    for k in range(8):
        box(f"fmt{k}", (0.12, 0.004, 0.002), (-0.95 + 0.045 * (k - 3.5) * -0.3, 1.35 + (k - 3.5) * 0.04, 0.018), "#1C1C20", bevel=0, outline=0, coll=coll, rot=(0, 0, 0.3))
    box("ob", (0.24, 0.34, 0.12), (bx + 0.02, by + 0.45, 0.56), "#F3F2EE", bevel=0.004, outline=0.003, coll=coll)
    for k in range(5):
        _ball(coll, f"obt{k}", (bx - 0.05 + 0.04 * k, by + 0.36 + 0.05 * k, 0.63), 0.05, 400 + k)
    A.pair(coll, "try", "eyes", (-1.0, 0.7, 0.0), yaw=70, k=0.95, gap=0.08)
    m_ = _root(coll, "mir", (1.95, 1.9, 0), -35)
    _kit(coll, m_, "mir", [box("mrf", (0.62, 0.05, 1.6), (0, 0, 0.85), None, mat=blk, bevel=0.01, outline=0.004, coll=coll, rot=(-0.1, 0, 0)), box("mrg", (0.54, 0.01, 1.5), (0, -0.032, 0.85), None, mat=_m("mirg", "#AEB6BC", metallic=1.0, rough=0.05), bevel=0, outline=0, coll=coll, rot=(-0.1, 0, 0))])
    # people: one seated trying a pair on, one at the wall, staff carrying boxes
    c1 = _guy(coll, "cu1", bx + 0.05, by - 0.25, 80, 61, "#2C5FA8", hat="#1C1C20", seated=True)
    c1.location.z = 0.05
    _guy(coll, "cu2", 2.15, 0.6, -95, 72, "#E9E5DA", shoes=True)
    _guy(coll, "st1", 1.45, 2.55, -25, 83, "#1C1C20", prop="busy", shoes=True, print_="#F3F2EE")
    for q in range(3):
        box(f"cy{q}", (0.34, 0.26, 0.13), (1.25, 2.12, 1.14 + q * 0.135), ["#F3F2EE", "#C8322B", "#F3F2EE"][q], bevel=0.005, outline=0.003, coll=coll, rot=(0, 0, R(-25) + 0.06 * q))
    lights(sky="#D9DDE4", ambient=0.36, sun_color="#FFFFFF", sun_energy=0.06, sun_angle=(45, 0, 20), fill=False)
    area_light("top", (0, 0.0, h - 0.2), energy=170, size=4.2, color="#FBFCFF", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -5.2, 2.5), energy=250, size=3.2, color="#FFF8EE", rot=(R(72), 0, 0))
    if opts.get("rack") == "shoe_low":
        _spot(coll, "low", (0.6, -3.0, 1.3), (0, -0.6, 0.2), energy=120, color=(1, 0.97, 0.92), size_deg=36)
    return {"marks": {"center": (0, -0.7, 0), "far": (0.0, 2.1, 0), "plinth": (0.0, 2.2, 0), "bench": (-0.7, 0.2, 20), "browse": (1.8, 0.2, -80), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.5, 0)},
            "surfaces": {"plinth": (0.06, 3.0, 0.97), "heel": (-0.72, 2.75, 0.72), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.2, 1.7), "target": (0, 1.6, 1.4)}}
