"""Five sets for the Balenciaga Strike boots video: backstage at a rap show, an army jungle camp in the 1940s, the London
store (built from the Dezeen photos), the round snowstorm show of March 2022 (built from the Dezeen photos) and an army
surplus store in a steel hut. No logos, and nobody real is shown."""
import math
import random

import bpy
from mathutils import Vector

import strike_boot as G
from ac_sets import _bulb, _root
from ar_sets import _case, _garment, _many
from cdg_sets import _guy, _pic, _sheet
from common import box, capsule, cylinder, plane, sphere, toon, torus
from dk_sets import _leaves, _tiles
from gat_sets import _boot, _helmet, _kit, _parka, _point
from gb_sets import cone
from look import area_light, lights
from rm_sets import _amp, _march
from sets import _glass_mat, _seg, _spot
from va_sets import _easel, _sway

HP = math.pi / 2
R = math.radians


def _m(name, col, **k):
    return toon(col, name="bs_" + name, **k)


def _std():
    return _m("blk", "#1B1B1E", rough=0.4), _m("steel", "#C3C8CD", metallic=0.9, rough=0.25)


def _imat(n, key, scale=1.0, rough=0.85):
    """A picture used as an all-over cloth print."""
    import props as P
    p = P._logo_img("bs-" + n)
    return toon("#6E6B45", pattern=f"img:{p}|{scale}" if p else "canvas", rough=rough, name="bs_" + key)


def _cable(coll, n, pts, r, m):
    for q, (a, b) in enumerate(zip(pts, pts[1:])):
        _seg(coll, f"{n}{q}", a, b, r, m)


def _marks(**k):
    d = {"center": (0, -0.7, 0), "easel": (-0.42, -0.3, 10), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)}
    d.update(k)
    return d


# ================================================================ 1. backstage at a rap show
def _mover(coll, n, x, y, z, col, ph):
    """A moving-head stage light under the truss, slowly sweeping its beam."""
    blk, st = _std()
    box(n + "b", (0.24, 0.2, 0.1), (x, y, z), None, mat=blk, bevel=0.015, outline=0.003, coll=coll)
    r = _root(coll, n, (x, y, z - 0.2))
    bm = bpy.data.materials.get("bs_beam" + col)
    if not bm:
        bm = bpy.data.materials.new("bs_beam" + col)
        bm.use_nodes = True
        b = bm.node_tree.nodes.get("Principled BSDF")
        c = tuple((int(col[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
        b.inputs["Base Color"].default_value = c
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = 1.2
        b.inputs["Alpha"].default_value = 0.07
        try:
            bm.surface_render_method = "BLENDED"
        except Exception:
            bm.blend_method = "BLEND"
    be = cone(n + "c", 0.42, 3.0, (0, 0, -1.6), None, mat=bm, outline=0, coll=coll, r2=0.07)
    be.visible_shadow = False
    ps = [cylinder(n + "h", 0.1, 0.26, (0, 0, 0), None, mat=blk, outline=0.003, coll=coll), cylinder(n + "l", 0.08, 0.01, (0, 0, -0.135), None, mat=_m("lens" + col, col, emission=9), outline=0, coll=coll), be]
    _kit(coll, r, n, ps)
    for f in range(0, 301, 10):
        r.rotation_euler = (0.35 + 0.2 * math.sin(f / 40 + ph), 0.3 * math.sin(f / 33 + ph * 2), 0)
        r.keyframe_insert("rotation_euler", frame=f)


def bs_backstage(coll, opts):
    rnd = random.Random(808)
    blk, st = _std()
    X, y0, y1, h = 3.0, -6.0, 5.6, 4.2
    fl = _m("dfl", "#4B4A52", pattern="planks", rough=0.45, contrast=0.2)
    plane("fl", 2 * X, y1 - y0, (0, (y0 + y1) / 2, 0), mat=fl, coll=coll)
    bw = _m("blockw", "#8E8A9A", pattern="bricks", rough=0.9, contrast=0.16, scale=0.6)
    bd = _m("blockd", "#4A4560", pattern="bricks", rough=0.85, contrast=0.18, scale=0.6)
    for s in (-1, 1):
        plane(f"wa{s}", y1 - y0, 1.2, (s * X, (y0 + y1) / 2, 0.6), (HP, 0, -s * HP), mat=bd, coll=coll)
        plane(f"wb{s}", y1 - y0, h - 1.2, (s * X, (y0 + y1) / 2, (h + 1.2) / 2), (HP, 0, -s * HP), mat=bw, coll=coll)
        box(f"wl{s}", (0.03, y1 - y0, 0.07), (s * (X - 0.01), (y0 + y1) / 2, 1.2), None, mat=_m("yel", "#F2C230", rough=0.5), bevel=0, outline=0, coll=coll)
    plane("ce", 2 * X, y1 - y0, (0, (y0 + y1) / 2, h), (math.pi, 0, 0), mat=_m("ceil", "#26252C", rough=0.95), coll=coll)
    # the stage in the gap of the black drapes: raised deck, wedge monitors, DJ stand, haze and the crowd
    sy = y1 + 0.2
    box("deck", (5.6, 4.4, 0.55), (0, sy + 2.2, 0.27), None, mat=_m("deck", "#232228", pattern="planks", rough=0.35), bevel=0.01, outline=0.004, coll=coll)
    _many(coll, "stp", [((1.5, 0.3, 0.18 * (q + 1)), (0.1, sy - 0.85 + q * 0.3, 0.09 * (q + 1)), 0) for q in range(3)], _m("stpm", "#3A3942", rough=0.5))
    _many(coll, "stl", [((1.5, 0.03, 0.02), (0.1, sy - 0.99 + q * 0.3, 0.18 * (q + 1) + 0.002), 0) for q in range(3)], _m("led", "#8AD8FF", emission=5))
    _pic(coll, "crowd", "bscrowd", 9.4, 6.6, (0, sy + 7.6, 2.7), emission=1.25)
    box("fly", (14, 0.1, 7), (0, sy + 7.7, 9.2), None, mat=_m("fly", "#0B0616", rough=1.0), bevel=0, outline=0, coll=coll)  # dark roof space above the crowd
    drp = _m("drape", "#2A2933", pattern="canvas", rough=1.0, contrast=0.25)
    for s in (-1, 1):
        pts = [[(s * (1.5 + 1.7 * i / 26), y1 - 0.12 + 0.09 * math.sin(i * 1.25), z) for i in range(27)] for z in (0.02, h)]
        _sheet(f"dr{s}", coll, pts, drp, thick=0.02, smooth=True)
    pts = [[(-1.7 + 3.4 * i / 40, y1 - 0.2 + 0.05 * math.sin(i * 1.2), z) for i in range(41)] for z in (3.3, h)]
    _sheet("drt", coll, pts, _m("valance", "#0C0B11", pattern="canvas", rough=1.0), thick=0.02, smooth=True)
    box("djt", (1.25, 0.6, 0.95), (0.15, sy + 1.8, 1.02), None, mat=_m("djc", "#35343E", rough=0.4), bevel=0.01, outline=0.005, coll=coll)
    for s in (-1, 1):
        cylinder(f"plt{s}", 0.17, 0.03, (0.15 + s * 0.4, sy + 1.8, 1.52), None, mat=st, outline=0.002, coll=coll)
    _sway(_guy(coll, "dj", 0.15, sy + 1.25, 180, 41, "#E9E4D8", prop="busy"), 0.4, 0.06, 26)
    coll.objects["dj"].location.z = 0.55
    for k, x in enumerate((-1.1, 1.25)):
        box(f"wdg{k}", (0.6, 0.42, 0.34), (x, sy + 0.9, 0.73), None, mat=blk, bevel=0.03, outline=0.004, coll=coll, rot=(0.5, 0, 0.2 * (1 - 2 * k)))
    # lighting truss with moving heads
    def truss(n, y, z):
        cs = [(-X + 0.1, y + a, z + b) for a, b in ((-0.15, -0.15), (0.15, -0.15), (-0.15, 0.15), (0.15, 0.15))]
        for q, c in enumerate(cs):
            _seg(coll, f"{n}{q}", c, (X - 0.1, c[1], c[2]), 0.022, st)
        for q in range(19):
            x = -X + 0.15 + q * 0.31
            for e, (a, b, c, d) in enumerate(((-0.15, -0.15, -0.15, 0.15), (0.15, 0.15, 0.15, -0.15), (-0.15, 0.15, 0.15, 0.15))):
                _seg(coll, f"{n}d{q}{e}", (x, y + a, z + b), (x + 0.31, y + c, z + d), 0.011, st)
    truss("tr0", 0.9, 3.55)
    truss("tr1", 3.6, 3.65)
    for k, (x, y, c) in enumerate(((-1.9, 0.9, "#FF5A9A"), (0.0, 3.6, "#6AA8FF"), (1.9, 0.9, "#FFB45A"), (-1.1, 3.6, "#8A6AFF"), (1.1, 3.6, "#FF5A9A"))):
        _mover(coll, f"mv{k}", x, y, 3.3, c, k * 1.3)
    # left: dressing table with a bulb mirror, bottles, towels; posters; rail of stage clothes
    r = _root(coll, "dt", (-X + 0.36, 1.35, 0), 90)
    ps = [box("dta", (2.1, 0.6, 0.06), (0, 0, 0.8), "#F0EDE6", bevel=0.01, outline=0.004, coll=coll), _many(coll, "dtl", [((0.05, 0.05, 0.78), (a, b, 0.39), 0) for a in (-1, 1) for b in (-0.25, 0.25)], st), box("dtm", (1.95, 0.03, 1.15), (0, 0.28, 1.5), None, mat=_m("mirr", "#B9C6D2", metallic=1.0, rough=0.05), bevel=0, outline=0.004, coll=coll)]
    bl = _m("bulb", "#FFE9BE", emission=7)
    ps += [sphere(f"dtb{q}", 0.045, p, (1, 1, 1), None, mat=bl, outline=0, coll=coll, segs=12) for q, p in enumerate([(-0.98 + k * 0.245, 0.24, 2.12) for k in range(9)] + [(s * 1.02, 0.24, 1.05 + k * 0.27) for s in (-1, 1) for k in range(4)])]
    for q in range(11):
        c = ("#E2552C", "#F4F1EA", "#8FC7E8", "#C2F04A", "#1B1B1E")[q % 5]
        ps.append(cylinder(f"dtc{q}", 0.03 + 0.008 * (q % 2), 0.12 + 0.05 * (q % 3), (-0.9 + q * 0.17, -0.02 + 0.1 * math.sin(q * 2), 0.89 + 0.025 * (q % 3)), c, outline=0.002, coll=coll))
    ps.append(_pic(coll, "dtp", "bsset", 0.26, 0.36, (0.62, 0.255, 1.62)))
    _kit(coll, r, "dt", ps)
    _point(coll, "dtg", (-X + 0.95, 1.35, 1.7), 46, (1, 0.86, 0.62), r=0.3)
    box("chs", (0.44, 0.44, 0.07), (-1.75, 1.55, 0.5), None, mat=_m("red", "#C2352C", rough=0.5), bevel=0.02, outline=0.004, coll=coll)
    _cable(coll, "chl", [(-1.95, 1.35, 0), (-1.75, 1.55, 0.47), (-1.55, 1.75, 0)], 0.016, st)
    _pic(coll, "ps0", "bsposters", 2.9, 1.015, (-X + 0.015, -1.6, 2.2), rot=(HP, 0, HP))
    _pic(coll, "ps1", "bsposters", 2.9, 1.015, (X - 0.015, 2.9, 2.35), rot=(HP, 0, -HP))
    _seg(coll, "rl", (-X + 0.42, 3.0, 1.95), (-X + 0.42, 5.0, 1.95), 0.02, st)
    for y in (3.0, 5.0):
        _seg(coll, f"rlp{y}", (-X + 0.42, y, 0), (-X + 0.42, y, 1.95), 0.02, st)
    for k in range(10):
        _garment(coll, f"g{k}", -X + 0.42, 3.15 + k * 0.19, 1.9, 82, ("#1B1B1E", "#C9CDD2", "#5A2A6A", "#1B1B1E", "#E2552C", "#3A4A3A", "#F0EDE6")[k % 7], L=0.8 + 0.12 * (k % 3), w=0.52)
    # right: road cases stacked with the boots on top, amps, water, a screen showing the stage
    cs = [(2.35, 0.3, 1.0, 0.75, 0.85, 90, "#1F2026"), (2.42, 1.55, 0.95, 0.7, 0.62, 88, "#5A2430"), (2.35, 2.75, 1.05, 0.75, 1.05, 92, "#1F2026"), (2.3, -1.5, 0.95, 0.7, 0.55, 86, "#24344E"), (1.75, 4.55, 0.8, 0.6, 0.75, 20, "#1F2026"), (-2.45, -0.55, 0.9, 0.62, 0.62, -84, "#24344E"), (-2.4, -2.55, 1.0, 0.7, 0.8, -92, "#1F2026")]
    for k, (x, y, w, d, hh, yw, c) in enumerate(cs):
        _case(coll, f"cs{k}", x, y, w, d, hh, yaw=-yw, col=c)
        for q in range(7):  # stickers and gaffer-tape labels
            o = box(f"csk{k}{q}", (0.006, rnd.uniform(0.07, 0.17), rnd.uniform(0.05, 0.12)), (x + (-1 if x > 0 else 1) * (d / 2 + 0.006), y + rnd.uniform(-w * 0.38, w * 0.38), 0.11 + rnd.uniform(0.12, hh - 0.1)), None, mat=_m(f"stk{q}", ("#E2552C", "#F2F0E6", "#C2F04A", "#8FC7E8", "#F2C230", "#FF7AB0", "#F2F0E6")[q], rough=0.6), bevel=0, outline=0, coll=coll, rot=(rnd.uniform(-0.3, 0.3), 0, 0)) if k != 4 else None
    G.pair(coll, "b0", "tan", (2.28, 0.25, 0.97), yaw=-62, k=1.05, splay=8, gap=0.085)
    G.pair(coll, "b1", "blue", (2.36, 1.5, 0.74), yaw=-50, k=1.05, splay=8, gap=0.085)
    G.pair(coll, "b2", "denim", (-2.36, -0.5, 0.74), yaw=48, k=1.05, splay=8, gap=0.085)
    _amp(coll, "am0", 2.35, 2.75, 1.17, -82, 0.9)
    _amp(coll, "am1", 2.45, 3.95, 0, -80, 1.35)
    _amp(coll, "am2", 2.45, 3.95, 0.96, -78, 1.0)
    box("mon", (0.05, 1.15, 0.7), (X - 0.12, 0.6, 2.35), None, mat=blk, bevel=0.01, outline=0.005, coll=coll)
    _pic(coll, "monp", "bscrowd", 1.05, 0.6, (X - 0.15, 0.6, 2.35), rot=(HP, 0, -HP), emission=1.4)
    r = _root(coll, "wt", (2.42, -2.75, 0), 0)
    ps = [box("wtt", (0.65, 1.1, 0.05), (0, 0, 0.75), "#D9DCE2", bevel=0.01, outline=0.004, coll=coll), _many(coll, "wtl", [((0.04, 0.04, 0.73), (a, b, 0.365), 0) for a in (-0.28, 0.28) for b in (-0.5, 0.5)], st)]
    for q in range(20):
        ps += [cylinder(f"wb{q}", 0.032, 0.17, (-0.2 + (q % 4) * 0.09, -0.42 + (q // 4) * 0.09, 0.86), None, mat=_m("water", "#9FD2EE", rough=0.12), outline=0.001, coll=coll, verts=12), cylinder(f"wc{q}", 0.014, 0.025, (-0.2 + (q % 4) * 0.09, -0.42 + (q // 4) * 0.09, 0.957), "#F4F2EC", outline=0, coll=coll, verts=10)]
    ps += [sphere(f"fr{q}", 0.05, (-0.12 + 0.09 * (q % 3), 0.28 + 0.09 * (q // 3), 0.83), (1, 1, 1), ("#E2552C", "#F2C230", "#7FB04A")[q % 3], outline=0.002, coll=coll, segs=12) for q in range(6)]
    _kit(coll, r, "wt", ps)
    # cables held down with coloured gaffer tape, floor arrows, mic cases, coiled cable, cones
    for k in range(4):
        pts = [(1.45 + 0.12 * k + 0.12 * math.sin(q * 0.8 + k), -4 + q * 0.75, 0.012) for q in range(13)]
        _cable(coll, f"cb{k}", pts, 0.012, blk)
    _many(coll, "gf", [((0.7, 0.07, 0.006), (1.62, -3.2 + q * 1.5, 0.026), 0.1 * (-1) ** q) for q in range(6)], _m("yel", "#F2C230", rough=0.5))
    _many(coll, "ar", [((0.07, 0.5, 0.004), (-1.05, -1.2 + q * 1.5, 0.004), 0) for q in range(4)] + [((0.06, 0.26, 0.004), (-1.05 + s * 0.075, -0.98 + q * 1.5, 0.004), s * 0.75) for q in range(4) for s in (-1, 1)], _m("pink", "#FF7AB0", emission=0.6))
    for k, (x, y) in enumerate(((-1.6, 2.6), (1.4, -0.3), (-1.75, -1.5))):
        for q in range(4):
            torus(f"co{k}{q}", 0.16 - 0.008 * q, 0.013, (x, y, 0.015 + q * 0.022), None, mat=(blk, _m("orc", "#E2552C", rough=0.6), blk)[k], outline=0.001, coll=coll, major_seg=24, minor_seg=6)
    # people: guard, stage hands with headsets, dancers warming up, friends on their phones
    for k, (x, y, yw, c, p) in enumerate(((-1.25, 4.6, -20, "#17171A", None), (1.15, 3.1, 150, "#F2C230", "busy"), (-1.35, 0.95, 78, "#C9CDD2", "busy"), (1.55, 1.35, -70, "#5A2A6A", None), (-1.6, 3.35, 60, "#E2552C", None), (1.35, 4.3, 10, "#3A4A3A", None))):
        g = _guy(coll, f"p{k}", x, y, yw, 511 + 7 * k, c, prop=p, hat=(None, "#1B1B1E", None, None, "#F0EDE6", None)[k])
        if k in (1, 4):
            _kit(coll, g, f"hs{k}", [torus(f"hs{k}a", 0.14, 0.012, (0, 0, 1.6), None, mat=blk, rot=(0, HP, HP), outline=0, coll=coll, major_seg=20, minor_seg=6), sphere(f"hs{k}b", 0.045, (0.14, 0, 1.57), (0.6, 1, 1), None, mat=blk, outline=0, coll=coll, segs=10)])
        _sway(g, k * 1.1, 0.05, 32 + 5 * k)
    lights(sky="#CFC4EC", ambient=0.6, sun_color="#FFE6D0", sun_energy=0.1, sun_angle=(40, 0, 20), fill=False)
    area_light("stage", (0, y1 + 0.6, 2.6), energy=260, size=3.0, color="#C88AFF", rot=(R(-80), 0, 0))
    area_light("top", (0, 0.4, h - 0.3), energy=330, size=3.6, color="#FFF0E2", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -5.4, 2.8), energy=250, size=3.4, color="#FFF0E0", rot=(R(72), 0, 0))
    area_light("pk", (-2.4, -1.2, 3.0), energy=70, size=1.6, color="#FF8AC0", rot=(0, R(-40), 0))
    return {"marks": _marks(far=(0.1, 2.7, 0), stage=(0.1, 4.0, 0), cases=(1.35, 0.3, -20)), "surfaces": {"easel": (0, -0.2, 0.98), "case": (2.28, 0.25, 1.1), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.15, -5.4, 1.75), "target": (0, 2.0, 1.65)}}


# ================================================================ 2. army jungle camp, 1940s
def _bigleaf(coll, n, x, y, z, seed, cnt=9, L=1.1, cols=("#4F8A3E", "#6BA34C", "#3E7436")):
    """A clump of banana-like leaves: long arching blades with a pale rib."""
    rnd = random.Random(seed)
    vs, fs = {c: [] for c in cols}, {c: [] for c in cols}
    for k in range(cnt):
        a, l, c = k * 6.28 / cnt + rnd.uniform(-0.3, 0.3), L * rnd.uniform(0.7, 1.2), cols[k % len(cols)]
        up = rnd.uniform(0.5, 1.25)
        o = len(vs[c])
        for q in range(9):
            t = q / 8
            d = l * t * math.cos(up * (1 - t * 0.75))
            zz = z + l * (math.sin(up) * t - 0.75 * t * t)
            w = 0.16 * l * math.sin(math.pi * min(1, t * 0.9 + 0.08)) ** 0.7
            cx, cy = x + d * math.cos(a), y + d * math.sin(a)
            px, py = -math.sin(a) * w, math.cos(a) * w
            vs[c] += [(cx - px, cy - py, max(0.02, zz - 0.03 - w * 0.25)), (cx, cy, max(0.03, zz)), (cx + px, cy + py, max(0.02, zz - 0.03 - w * 0.25))]
        for q in range(8):
            i = o + q * 3
            fs[c] += [(i, i + 1, i + 4, i + 3), (i + 1, i + 2, i + 5, i + 4)]
    for c in cols:
        me = bpy.data.meshes.new(f"{n}{c}")
        me.from_pydata(vs[c], [], fs[c])
        me.materials.append(_m("bl" + c, c, rough=0.45, pattern="canvas", contrast=0.12))
        coll.objects.link(bpy.data.objects.new(f"{n}{c}", me))


def _palmtree(coll, n, x, y, h, seed):
    rnd = random.Random(seed)
    m = _m("trunk", "#8A745A", pattern="wood", rough=0.95, contrast=0.3)
    p = [(x + 0.35 * math.sin(q / 7 * 1.6 + seed), y, h * q / 7) for q in range(8)]
    for q, (a, b) in enumerate(zip(p, p[1:])):
        _seg(coll, f"{n}t{q}", a, b, 0.13 - 0.008 * q, m)
        torus(f"{n}r{q}", 0.13 - 0.008 * q, 0.014, a, None, mat=m, outline=0, coll=coll, major_seg=14, minor_seg=5)
    _bigleaf(coll, n + "l", p[-1][0], y, h - 0.05, seed, cnt=13, L=2.0, cols=("#3E7436", "#5A9444", "#2F5E30"))


def _tent(coll, n, x, y, yaw, w, d, h, m):
    """A ridge tent of olive canvas with sagging roof, side walls, poles, ropes and an open front flap."""
    r = _root(coll, n, (x, y, 0), yaw)
    wall = 0.55 * h if h > 1.5 else 0.05
    ps = []
    for s in (-1, 1):
        pts = [[(s * w / 2 * t * (1.08 if t > 0.98 else 1), -d / 2 + d * j / 8, h - (h - wall) * t - 0.09 * math.sin(math.pi * t) * h / 2 - 0.03 * math.sin(math.pi * j / 8) * (1 - t)) for t in [i / 8 for i in range(9)]] for j in range(9)]
        ps.append(_sheet(f"{n}r{s}", coll, pts, m, thick=0.012, smooth=True))
        if wall > 0.2:
            ps.append(box(f"{n}w{s}", (0.02, d, wall), (s * w / 2, 0, wall / 2), None, mat=m, bevel=0, outline=0.004, coll=coll))
        fl = [[(s * (0.02 + (w / 2 - 0.02) * i / 6) * (1 - 0.42 * k_ * (1 - i / 6)) + s * 0.42 * w / 2 * k_ * (1 - i / 6), -d / 2 - 0.02 - 0.05 * math.sin(i * 1.3), (h - (h - wall) * i / 6) * (1 - k_)) for i in range(7)] for k_ in (0, 0.5, 1)]
        ps.append(_sheet(f"{n}f{s}", coll, fl, m, thick=0.01, smooth=True))
        for q, yy in enumerate((-d / 2, 0, d / 2)):
            ps.append(_seg(coll, f"{n}g{s}{q}", (s * w / 2, yy, wall), (s * (w / 2 + 0.55), yy, 0), 0.006, _m("rope", "#D9C9A0", rough=0.9)))
    ps.append(_sheet(f"{n}bk", coll, [[(-w / 2, d / 2, 0), (w / 2, d / 2, 0)], [(-w / 2, d / 2, wall), (w / 2, d / 2, wall)], [(-0.02, d / 2, h), (0.02, d / 2, h)]], m))
    for yy in (-d / 2 + 0.03, d / 2 - 0.03):
        ps.append(_seg(coll, f"{n}p{yy:.2f}", (0, yy, 0), (0, yy, h + 0.12), 0.025, _m("pole", "#A8804E", pattern="wood", rough=0.7)))
    return _kit(coll, r, n, ps)


def _crate(coll, n, x, y, z, w, d, h, yaw=0.0):
    r = _root(coll, n, (x, y, z), yaw)
    a, b = _m("crt", "#7E7A48", pattern="wood", rough=0.8), _m("crt2", "#6A6638", pattern="wood", rough=0.8)
    ps = [box(n + "b", (w, d, h), (0, 0, h / 2), None, mat=a, bevel=0.008, outline=0.005, coll=coll), _many(coll, n + "s", [((0.07, 0.02, h), (s * (w / 2 - 0.06), e * (d / 2 + 0.008), h / 2), 0) for s in (-1, 1) for e in (-1, 1)] + [((w, 0.02, 0.06), (0, e * (d / 2 + 0.006), z_), 0) for e in (-1, 1) for z_ in (0.05, h - 0.05)] + [((0.02, d, 0.06), (e * (w / 2 + 0.006), 0, z_), 0) for e in (-1, 1) for z_ in (0.05, h - 0.05)], b)]
    ps += [torus(f"{n}h{e}", 0.06, 0.01, (0, e * (d / 2 + 0.02), h * 0.6), None, mat=_m("rope", "#D9C9A0", rough=0.9), rot=(HP, 0, 0), outline=0, coll=coll, major_seg=14, minor_seg=5) for e in (-1, 1)]
    return _kit(coll, r, n, ps)


def _jerry(coll, n, x, y, z, yaw, col="#5C6638"):
    r = _root(coll, n, (x, y, z), yaw)
    m = _m("jer" + col, col, rough=0.5)
    return _kit(coll, r, n, [box(n + "b", (0.34, 0.16, 0.44), (0, 0, 0.22), None, mat=m, bevel=0.035, outline=0.004, coll=coll), _many(coll, n + "x", [((0.4, 0.17, 0.02), (0, 0, 0.22), 0)], m), _many(coll, n + "h", [((0.18, 0.02, 0.02), (0, q * 0.045, 0.5), 0) for q in (-1, 0, 1)] + [((0.02, 0.12, 0.06), (s * 0.09, 0, 0.47), 0) for s in (-1, 1)], m), cylinder(n + "c", 0.03, 0.05, (0.13, 0, 0.47), None, mat=m, outline=0.001, coll=coll)])


def _gi(coll, n, x, y, yaw, seed, seated=False, prop=None, hel=True):
    """A soldier in olive drab: shirt pockets, web belt, round helmet. No badges."""
    r = _guy(coll, n, x, y, yaw, seed, "#7A7A4A", seated=seated, prop=prop)
    hip = 0.47 if seated else 0.84
    od, wb = _m("od2", "#686A3E", pattern="canvas", rough=0.95), _m("web", "#B8A878", pattern="canvas", rough=0.95)
    ps = [box(f"{n}pk{s}", (0.075, 0.02, 0.08), (s * 0.065, -0.142, hip + 0.42), None, mat=od, bevel=0.008, outline=0.002, coll=coll) for s in (-1, 1)] + [torus(n + "bt", 0.148, 0.02, (0, 0, hip + 0.16), None, mat=wb, outline=0.001, coll=coll, major_seg=22, minor_seg=6)]
    if hel:
        ps += _helmet(coll, n + "hm", (0, 0.005, hip + 0.79), "#5C6638", net=True)
    return _kit(coll, r, n, ps)


def bs_jungle(coll, opts):
    rnd = random.Random(1942)
    blk, st = _std()
    LF = ["#3E7436", "#5A9444", "#79AE54", "#2F5E30"]
    cv, cv2 = _m("canv", "#7C7C4C", pattern="canvas", rough=0.95, contrast=0.2), _m("canv2", "#8E885A", pattern="canvas", rough=0.95, contrast=0.2)
    wd = _m("plk", "#A8804E", pattern="wood", rough=0.8, contrast=0.3)
    _tiles(coll, "gr", "bsmud", -9, 9, -7, 13, 4.5)
    _pic(coll, "bg", "bsjungle", 26, 21.7, (0, 13.5, 6.2), emission=1.05)
    # stream with a plank bridge crossing the middle distance
    wt = _m("strm", "#6E9A94", rough=0.06, metallic=0.25)
    sv = lambda x: 3.55 + 0.35 * math.sin(x * 0.7)
    _sheet("strm", coll, [[(x, sv(x) + s * (0.62 + 0.1 * math.sin(x * 2.3)), 0.012) for x in [-8 + 0.5 * i for i in range(33)]] for s in (-1, 1)], wt)
    for k in range(70):
        x = rnd.uniform(-6, 6)
        s = rnd.choice((-1, 1))
        sphere(f"rk{k}", rnd.uniform(0.06, 0.19), (x, sv(x) + s * rnd.uniform(0.6, 0.85), 0.03), (1, 0.8, 0.6), None, mat=_m(f"rck{k % 3}", ("#8E8C82", "#6E6E66", "#A39E8E")[k % 3], pattern="concrete", rough=0.9, contrast=0.3), outline=0.002, coll=coll, segs=10)
    _many(coll, "brg", [((1.15, 0.19, 0.05), (0.1, 2.65 + q * 0.21, 0.16 + 0.05 * math.sin(math.pi * q / 9)), rnd.uniform(-0.04, 0.04)) for q in range(10)], wd)
    _many(coll, "brs", [((0.1, 2.2, 0.1), (0.1 + s * 0.45, 3.6, 0.1), 0) for s in (-1, 1)], wd)
    for s in (-1, 1):
        for y in (2.65, 4.55):
            _seg(coll, f"bp{s}{y}", (0.1 + s * 0.6, y, 0), (0.1 + s * 0.62, y, 0.85), 0.03, wd)
        _cable(coll, f"brr{s}", [(0.1 + s * 0.62, 2.65 + 1.9 * t, 0.82 - 0.16 * math.sin(math.pi * t)) for t in [q / 8 for q in range(9)]], 0.014, _m("rope", "#D9C9A0", rough=0.9))
    # tents
    _tent(coll, "t0", -2.75, 2.0, 38, 2.4, 2.6, 2.1, cv)
    _tent(coll, "t1", 2.9, 6.1, -24, 2.3, 2.6, 2.0, cv2)
    _tent(coll, "t2", -1.9, 6.6, 14, 1.7, 1.9, 1.15, cv)
    _tent(coll, "t3", 0.65, 7.7, -6, 1.7, 1.9, 1.15, cv2)
    box("cot", (0.65, 1.7, 0.06), (-2.75, 2.1, 0.42), None, mat=cv2, bevel=0.02, outline=0.004, coll=coll, rot=(0, 0, 0.66))
    # the boot-drying line: soaked leather boots over a smoky fire, water dripping
    (ax, ay), (bx, by) = (0.66, 1.95), (2.45, 1.05)
    for x, y in ((ax, ay), (bx, by)):
        _seg(coll, f"lp{y}", (x, y, 0), (x, y, 1.85), 0.035, wd)
        _seg(coll, f"lq{y}", (x - 0.16, y, 1.6), (x + 0.16, y, 1.86), 0.022, wd)
    ln = [(ax + (bx - ax) * t, ay + (by - ay) * t, 1.72 - 0.1 * math.sin(math.pi * t)) for t in [q / 12 for q in range(13)]]
    _cable(coll, "lnr", ln, 0.009, _m("rope", "#D9C9A0", rough=0.9))
    for k in range(5):
        lx, y, z = ln[2 + k * 2]
        r = _root(coll, f"wb{k}", (lx, y, z), -27 + rnd.uniform(-14, 14))
        for s in (-1, 1):
            o = _boot(coll, f"wbt{k}{s}", (s * 0.085, 0.05, -0.62), rnd.uniform(-6, 6), "#5A3C24" if k % 3 else "#3E2A1C")
            coll.objects[f"wbt{k}{s}"].parent = r
            _seg(coll, f"wbl{k}{s}", (s * 0.085, 0.08, -0.3), (0, 0, 0), 0.006, wd).parent = r
        for f in range(0, 301, 10):
            r.rotation_euler.x = 0.05 * math.sin(f / 14 + k)
            r.keyframe_insert("rotation_euler", index=0, frame=f)
        for s in (-1, 1):  # falling drops
            d = sphere(f"dp{k}{s}", 0.014, (lx + s * 0.08, y - s * 0.03, z - 0.66), (1, 1, 1.7), None, mat=_m("drop", "#BFE4F2", rough=0.05), outline=0, coll=coll, segs=8)
            ph = rnd.randint(0, 17)
            for f in range(ph, 300, 18):
                d.location.z = z - 0.66
                d.keyframe_insert("location", index=2, frame=f)
                d.location.z = 0.02
                d.keyframe_insert("location", index=2, frame=f + 16)
        cylinder(f"pd{k}", 0.13, 0.006, (lx, y, 0.006), None, mat=wt, outline=0, coll=coll)
    fx, fy = 1.4, 0.95
    for k in range(9):
        a = k * 0.698
        sphere(f"fs{k}", 0.085, (fx + 0.3 * math.cos(a), fy + 0.3 * math.sin(a), 0.05), (1, 1, 0.8), None, mat=_m("rck1", "#6E6E66"), outline=0.002, coll=coll, segs=10)
    for k in range(5):
        a = k * 1.256
        _seg(coll, f"fl{k}", (fx + 0.24 * math.cos(a), fy + 0.24 * math.sin(a), 0.03), (fx, fy, 0.25), 0.03, _m("char", "#4A3626", pattern="wood", rough=1.0))
    for k, (c, s, e) in enumerate((("#F2601A", 1.0, 1.1), ("#FFB02E", 0.58, 1.8))):
        for q in range(3):
            o = cone(f"fm{k}{q}", 0.1 * s, 0.36 * s, (fx + 0.06 * math.cos(q * 2.1), fy + 0.06 * math.sin(q * 2.1), 0.2 + 0.12 * s), None, mat=_m("fire" + c, c, emission=e), outline=0, coll=coll)
            o.visible_shadow = False
            for f in range(0, 301, 4):
                o.scale = (1, 1, 1 + 0.28 * math.sin(f * 0.9 + q * 2 + k))
                o.keyframe_insert("scale", frame=f)
    _point(coll, "fire", (fx, fy, 0.45), 24, (1, 0.6, 0.25), r=0.15)
    # supplies: crates, jerrycans, ration tins, a radio, map table under a camouflage net, lantern
    for k, (x, y, z, w, d, hh, yw) in enumerate(((-2.35, -0.55, 0, 0.95, 0.55, 0.42, 82), (-2.4, -0.5, 0.42, 0.8, 0.5, 0.36, 94), (-2.5, -1.75, 0, 0.9, 0.55, 0.5, 98), (2.55, -1.5, 0, 0.95, 0.6, 0.45, -80), (2.75, -0.7, 0, 0.7, 0.5, 0.38, -97))):
        _crate(coll, f"cr{k}", x, y, z, w, d, hh, yw)
    for k, (x, y, yw) in enumerate(((-1.95, 0.42, 20), (-2.3, 0.4, 8), (2.35, -2.4, -30), (2.05, -2.55, -12))):
        _jerry(coll, f"jr{k}", x, y, 0, yw)
    for k in range(9):
        cylinder(f"tn{k}", 0.05, 0.1, (2.42 + 0.12 * (k % 3), -1.72 + 0.13 * (k // 3), 0.5 + 0.0), None, mat=(st, _m("tin", "#8A8A52", rough=0.5))[k % 2], outline=0.002, coll=coll)
    G.pair(coll, "hb", "tan", (-2.3, -0.45, 0.78), yaw=62, k=1.1, splay=8, gap=0.085)
    tx, ty = -1.95, 4.55
    box("mt", (1.3, 0.8, 0.05), (tx, ty + 0.2, 0.78), None, mat=wd, bevel=0.006, outline=0.005, coll=coll)
    _many(coll, "mtl", [((0.05, 0.05, 0.76), (tx + a, ty + 0.2 + b, 0.38), 0) for a in (-0.58, 0.58) for b in (-0.33, 0.33)], wd)
    _pic(coll, "mp", "bsmap", 0.9, 0.67, (tx, ty + 0.2, 0.812), rot=(0, 0, 0.05))
    _pic(coll, "mpw", "bsmap", 1.0, 0.75, (-3.25, 0.35, 1.45), rot=(HP, 0, R(62)))
    box("rad", (0.42, 0.24, 0.32), (tx + 0.45, ty + 0.35, 0.97), None, mat=_m("jer#5C6638", "#5C6638"), bevel=0.015, outline=0.003, coll=coll)
    _seg(coll, "ant", (tx + 0.6, ty + 0.35, 1.1), (tx + 0.75, ty + 0.35, 2.5), 0.006, blk)
    net = _imat("bscamo", "net", 1.4)
    _sheet("net", coll, [[(-4.0 + 3.2 * i / 14, 3.9 + 1.9 * j / 8, 2.55 - 0.28 * math.sin(math.pi * i / 14) * math.sin(math.pi * j / 8) + 0.05 * math.sin(i * 2.1 + j)) for i in range(15)] for j in range(9)], net, thick=0.01)
    for a, b in ((-4.0, 3.9), (-0.8, 3.9), (-0.8, 5.8)):
        _seg(coll, f"np{a}{b}", (a, b, 0), (a, b, 2.6), 0.035, wd)
    for k, (x, y, z) in enumerate(((-1.15, 4.0, 2.0), (0.66, 1.95, 1.98))):
        cylinder(f"la{k}", 0.055, 0.13, (x, y, z), None, mat=_m("lamp", "#FFD98A", emission=5), outline=0, coll=coll)
        for e in (-0.09, 0.09):
            cylinder(f"lb{k}{e}", 0.065, 0.05, (x, y, z + e), None, mat=_m("jer#5C6638", "#5C6638"), outline=0.002, coll=coll)
        torus(f"lc{k}", 0.07, 0.006, (x, y, z + 0.16), None, mat=st, rot=(HP, 0, 0), outline=0, coll=coll, major_seg=16, minor_seg=5)
    # soldiers: one pouring water from his boot, one wringing socks, two by the map, one on the bridge
    for k, (x, y, yw, s, p, hl) in enumerate(((-1.2, 0.75, 35, True, "busy", False), (1.95, 2.35, -25, True, "busy", True), (-1.55, 4.15, 170, False, "busy", True), (-2.45, 4.2, 200, False, None, True), (1.0, 5.6, -30, False, None, True), (2.6, 4.35, -60, True, None, False))):
        g = _gi(coll, f"gi{k}", x, y, yw, 611 + 13 * k, s, p, hl)
        _sway(g, k * 1.2, 0.035, 44 + 5 * k)
        if s:
            _crate(coll, f"gs{k}", x, y + 0.05, 0, 0.5, 0.4, 0.4, yw)
    # plants: banana clumps at the sides, tall palms, grass tufts, vines from above
    for k, (x, y, L) in enumerate(((-3.6, -1.2, 1.3), (3.55, 0.6, 1.4), (-3.7, 0.9, 1.5), (3.6, 2.6, 1.6), (-3.9, 3.4, 1.7), (3.4, -2.6, 1.0), (-3.2, -2.9, 1.0), (-0.6, 8.9, 1.6), (2.0, 9.0, 1.7), (-3.4, 8.2, 1.9), (4.2, 8.0, 1.9), (3.9, 4.6, 1.5))):
        _bigleaf(coll, f"bn{k}", x, y, 0.1, 70 + k, cnt=11, L=L)
    for k, (x, y, hh) in enumerate(((-3.7, 5.9, 5.0), (3.75, 4.9, 5.4), (-2.6, 9.2, 5.6), (1.9, 10.0, 6.2), (3.45, 1.3, 4.6))):
        _palmtree(coll, f"pm{k}", x, y, hh, 31 + k)
    pts = []
    for k in range(230):
        x, y = rnd.uniform(-4.2, 4.2), rnd.uniform(-3.5, 9)
        if abs(x) < 1.0 and y < 5 or 2.6 < y < 4.6:
            continue
        pts += [(x + rnd.gauss(0, 0.13), y + rnd.gauss(0, 0.13), abs(rnd.gauss(0.03, 0.07))) for _ in range(34)]
    _leaves(coll, "gs", pts, 0.055, LF, 5)
    for k in range(9):
        x, y = -3.4 + k * 0.85, 2.2 + 0.4 * math.sin(k * 2)
        z0 = 4.4
        p = [(x + 0.1 * math.sin(q * 0.9 + k), y, z0 - q * 0.2) for q in range(4 + k % 4)]
        _cable(coll, f"vn{k}", p, 0.012, _m("vine", "#5E7A3E", rough=0.9))
        _leaves(coll, f"vl{k}", [(a + rnd.gauss(0, 0.08), b + rnd.gauss(0, 0.08), c + rnd.gauss(0, 0.06)) for a, b, c in p for _ in range(12)], 0.1, LF, 40 + k)
    pts = [(rnd.uniform(-4, 4), rnd.uniform(1.8, 3.2), 4.55 + abs(rnd.gauss(0, 0.35))) for _ in range(1700)]
    _leaves(coll, "cnp", pts, 0.2, LF, 6)
    if opts.get("rack") == "board":
        _easel(coll, "esb", 0.44, 0.1, -8, "bsdrain", 0.76, 0.985, 1.22)
    lights(sky="#DDEBD8", ambient=0.62, sun_color="#FFF0C6", sun_energy=2.5, sun_angle=(44, 0, 38), fill=False)
    area_light("front_soft", (0.3, -5.8, 2.9), energy=190, size=3.8, color="#FFF6E0", rot=(R(71), 0, 0))
    return {"marks": _marks(far=(0.1, 2.0, 0), bridge=(0.1, 3.7, 0), fire=(0.35, 0.9, -40)), "surfaces": {"easel": (0, -0.2, 0.98), "crate": (-2.3, -0.45, 0.92), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.5, 1.85), "target": (0, 2.0, 1.55)}}


# ================================================================ 3. the London store
def _shelf(coll, n, x, y0, y1, zs, side, m, glow, d=0.34):
    """Long pale metal shelves on a side wall, each lit from underneath."""
    L, cy = y1 - y0, (y0 + y1) / 2
    _many(coll, n, [((d, L, 0.045), (x - side * d / 2, cy, z), 0) for z in zs] + [((0.02, L, 0.07), (x - side * d, cy, z + 0.005), 0) for z in zs], m)
    for q, z in enumerate(zs):
        box(f"{n}g{q}", (0.05, L - 0.1, 0.012), (x - side * 0.06, cy, z - 0.03), None, mat=glow, bevel=0, outline=0, coll=coll).visible_shadow = False


def _bag(coll, n, loc, yaw, col, k=1.0):
    """A plain slouchy handbag with a strap. No hardware marks."""
    r = _root(coll, n, loc, yaw)
    m = _m("bag" + col, col, pattern="leather", rough=0.35, contrast=0.3)
    return _kit(coll, r, n, [box(n + "b", (0.3 * k, 0.12 * k, 0.17 * k), (0, 0, 0.09 * k), None, mat=m, bevel=0.04 * k, outline=0.003, coll=coll), box(n + "f", (0.28 * k, 0.02, 0.1 * k), (0, -0.063 * k, 0.12 * k), None, mat=m, bevel=0.008, outline=0.002, coll=coll), torus(n + "h", 0.1 * k, 0.011 * k, (0, 0, 0.18 * k), None, mat=m, rot=(HP, 0, 0), outline=0.001, coll=coll, major_seg=20, minor_seg=6)])


def bs_store(coll, opts):
    rnd = random.Random(24)
    blk, st = _std()
    X, y0, y1, h = 3.1, -6.0, 8.4, 3.45
    al = _m("alu", "#C9CCC8", metallic=0.35, rough=0.35)
    glow = _m("strip", "#FFFDF2", emission=6)
    steel = _m("gsteel", "#5B5D60", metallic=0.6, rough=0.4)
    for s in (-1, 1):
        for k in range(3):
            _pic(coll, f"w{s}{k}", "bswall", 5.9, h, (s * X, -3.05 + k * 5.9, h / 2), rot=(HP, 0, -s * HP))
    _pic(coll, "wb", "bswall", 2 * X, h, (0, y1, h / 2))
    # concrete slabs up to the glass floor
    _tiles(coll, "fl", "bsfloor", -4, 4, -6, -2, 4)
    gx0, gx1, gy0, gy1 = -X, X, -2.0, 4.9
    _tiles(coll, "fl2", "bsfloor", -4, 4, gy1, gy1 + 4, 4)
    # rubble pit under the glass: broken concrete, bricks, sand, bent bars, light strips along the beams
    plane("pit", gx1 - gx0, gy1 - gy0, (0, (gy0 + gy1) / 2, -0.5), mat=_m("sandp", "#CDBE9C", pattern="concrete", rough=1.0, contrast=0.4), coll=coll)
    _many(coll, "pitw", [((gx1 - gx0, 0.04, 0.5), (0, y, -0.25), 0) for y in (gy0, gy1)], _m("pitw", "#8E8674", pattern="concrete", rough=1.0))
    RC = ["#D9CDB0", "#B8AD94", "#E6DEC8", "#A05A3E", "#8E8878"]
    for c, col in enumerate(RC):
        vs, fs = [], []
        for k in range(330):
            x, y, s = rnd.uniform(gx0, gx1), rnd.uniform(gy0, gy1), rnd.uniform(0.025, 0.12) * (1.25 if c == 3 else 1)
            z = -0.47 + rnd.uniform(0, 0.13)
            o = len(vs)
            M = [(rnd.uniform(0.6, 1.1) * s * a, rnd.uniform(0.5, 1) * s * b, rnd.uniform(0.35, 0.8) * s * e) for e in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            an = rnd.uniform(0, 3.1)
            vs += [(x + a * math.cos(an) - b * math.sin(an), y + a * math.sin(an) + b * math.cos(an), z + e) for a, b, e in M]
            fs += [tuple(o + i for i in f) for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
        me = bpy.data.meshes.new(f"rub{c}")
        me.from_pydata(vs, [], fs)
        me.materials.append(_m("rub" + col, col, pattern="concrete", rough=1.0, contrast=0.3))
        coll.objects.link(bpy.data.objects.new(f"rub{c}", me))
    for k in range(16):
        x, y = rnd.uniform(gx0 + 0.4, gx1 - 0.4), rnd.uniform(gy0 + 0.3, gy1 - 0.3)
        a = rnd.uniform(0, 3.1)
        _seg(coll, f"reb{k}", (x, y, -0.36), (x + 0.6 * math.cos(a), y + 0.6 * math.sin(a), -0.3 + rnd.uniform(-0.05, 0.12)), 0.012, _m("rust", "#8E5232", rough=0.9))
    xs, ys = [gx0, -1.05, 1.05, gx1], [gy0 + k * (gy1 - gy0) / 5 for k in range(6)]
    _many(coll, "gbm", [((0.075, gy1 - gy0, 0.09), (x, (gy0 + gy1) / 2, -0.052), 0) for x in xs] + [((gx1 - gx0, 0.075, 0.09), (0, y, -0.052), 0) for y in ys], steel)
    _many(coll, "gls", [((0.03, gy1 - gy0 - 0.2, 0.02), (x + s * 0.055, (gy0 + gy1) / 2, -0.11), 0) for x in xs[1:3] for s in (-1, 1)] + [((gx1 - gx0 - 0.3, 0.03, 0.02), (0, y + 0.06, -0.11), 0) for y in ys[:-1]], glow)
    plane("glass", gx1 - gx0, gy1 - gy0, (0, (gy0 + gy1) / 2, 0.0), mat=_glass_mat(), coll=coll)
    for k in range(3):
        _point(coll, f"pl{k}", (0, -0.8 + k * 2.2, -0.14), 14, (1, 0.96, 0.84), r=0.4)
    # columns, cracked and stained
    for k, (x, y) in enumerate(((-1.95, 2.35), (-1.95, 5.4), (2.55, -2.6), (-2.7, -2.9))):
        for a, (dx, dy, rz) in enumerate(((0, -0.21, 0), (0.21, 0, HP), (-0.21, 0, -HP))):
            _pic(coll, f"cl{k}{a}", "bscol", 0.42, h, (x + dx, y + dy, h / 2), rot=(HP, 0, rz))
    # lift core: breeze blocks with the turquoise ring and orange mark, steel doors
    cx, cy, cw, cd = 1.35, 5.2, 2.3, 2.0
    _pic(coll, "co0", "bsblock", cw, h, (cx, cy - cd / 2, h / 2))
    _pic(coll, "co1", "bsblock", cd, h, (cx - cw / 2, cy, h / 2), rot=(HP, 0, -HP))
    lift = _m("lift", "#8E9498", metallic=0.9, rough=0.28)
    dx = cx + 0.12
    box("lfr", (1.12, 0.07, 2.25), (dx, cy - cd / 2 - 0.02, 1.12), None, mat=steel, bevel=0.006, outline=0.004, coll=coll)
    for s in (-1, 1):
        box(f"ld{s}", (0.47, 0.05, 2.05), (dx + s * 0.24, cy - cd / 2 - 0.05, 1.04), None, mat=lift, bevel=0.003, outline=0.002, coll=coll)
    box("lnd", (0.3, 0.02, 0.09), (dx, cy - cd / 2 - 0.065, 2.17), None, mat=blk, bevel=0, outline=0, coll=coll)
    _many(coll, "lnt", [((0.03, 0.01, 0.04), (dx - 0.05 + q * 0.05, cy - cd / 2 - 0.08, 2.17), 0) for q in range(2)], _m("ledr", "#FF5A3C", emission=5))
    box("lbt", (0.09, 0.02, 0.2), (dx + 0.7, cy - cd / 2 - 0.01, 1.15), None, mat=st, bevel=0.004, outline=0.001, coll=coll)
    # dark stairwell with a blue daylight ceiling behind
    box("swb", (1.75, 0.1, h), (-1.0, y1 - 0.6, h / 2), None, mat=_m("blackc", "#33363C", pattern="concrete", rough=0.7, contrast=0.35), bevel=0, outline=0, coll=coll)
    _many(coll, "sws", [((1.3, 0.3, 0.17), (-1.0, 5.9 + q * 0.27, 0.09 + q * 0.17), 0) for q in range(8)], _m("blackc", "#33363C"))
    box("swl", (1.6, 2.3, 0.03), (-1.0, 7.0, h - 0.02), None, mat=_m("bsky", "#9FD0FF", emission=4), bevel=0, outline=0, coll=coll)
    _point(coll, "swp", (-1.0, 6.7, 2.9), 50, (0.62, 0.82, 1.0), r=0.4)
    for s in (-1, 1):
        _seg(coll, f"swr{s}", (-1.0 + s * 0.7, 5.8, 0.95), (-1.0 + s * 0.7, 8.0, 2.3), 0.02, steel)
        for q in range(8):
            _seg(coll, f"swq{s}{q}", (-1.0 + s * 0.7, 5.9 + q * 0.27, 0.17 + q * 0.17), (-1.0 + s * 0.7, 5.9 + q * 0.27, 1.0 + q * 0.165), 0.009, steel)
    # long shelves both sides, loaded with boots, bags and trainers-free plain boxes
    ZS = (0.42, 0.98, 1.54, 2.1, 2.62)
    _shelf(coll, "shl", -X, -1.6, 4.9, ZS, -1, al, glow)
    _shelf(coll, "shr", X, -1.9, 3.7, ZS, 1, al, glow)
    V = G.VARIANTS
    for s, ya, n_ in ((-1, -1.25, 11), (1, -1.55, 9)):
        for q, z in enumerate(ZS[:4]):
            for k in range(n_):
                y = ya + k * 0.58
                if (k + q * 2 + (s > 0)) % 3 == 2:
                    _bag(coll, f"bg{s}{q}{k}", (s * (X - 0.18), y, z + 0.024), -s * 90, ("#1B1B1E", "#C9CDD2", "#7E2430", "#B8A98A")[(k + q) % 4], 1.05)
                else:
                    o = G.single(coll, f"bt{s}{q}{k}", V[(k + q) % 4], (s * (X - 0.2), y, z + 0.024), (0, 0, -s * (100 + 50 * (k % 2)) if (k + q) % 2 else s * 12), 1.0)
    # vitrine table of grey steel under glass; long leather bench like a slab, a coat rail
    r = _root(coll, "vt", (1.75, 1.7, 0), 78)
    _kit(coll, r, "vt", [box("vta", (1.7, 0.7, 0.22), (0, 0, 0.84), None, mat=steel, bevel=0.006, outline=0.005, coll=coll), _many(coll, "vtl", [((0.05, 0.7, 0.75), (s * 0.82, 0, 0.37), 0) for s in (-1, 1)], steel), box("vtg", (1.6, 0.6, 0.012), (0, 0, 0.96), None, mat=_m("vglow", "#E9F2EE", emission=1.1), bevel=0, outline=0, coll=coll)])
    G.pair(coll, "vb0", "black", (1.72, 1.35, 0.97), yaw=-38, k=1.05, splay=8, gap=0.085)
    G.pair(coll, "vb1", "blue", (1.8, 2.05, 0.97), yaw=-30, k=1.05, splay=8, gap=0.085)
    lea = _m("slab", "#26262A", pattern="leather", rough=0.4, contrast=0.4)
    r = _root(coll, "bn", (-1.75, 0.75, 0), 84)
    _kit(coll, r, "bn", [box(f"bnc{q}", (0.78, 0.72, 0.4), (-0.8 + q * 0.8, 0, 0.21), None, mat=lea, bevel=0.05, outline=0.006, coll=coll) for q in range(3)])
    G.pair(coll, "vb2", "denim", (-1.72, 1.25, 0.41), yaw=40, k=1.05, splay=8, gap=0.085)
    _seg(coll, "cr", (-2.35, 6.1, 1.95), (-2.35, 7.9, 1.95), 0.018, st)
    for y in (6.1, 7.9):
        _seg(coll, f"crp{y}", (-2.35, y, 1.95), (-2.35, y, h), 0.012, st)
    for k in range(9):
        _garment(coll, f"g{k}", -2.35, 6.2 + k * 0.2, 1.9, 80, ("#1B1B1E", "#3A3D44", "#8E8A7E", "#1B1B1E", "#5A6A7A")[k % 5], L=1.05, w=0.58)
    # open ceiling: slab, mesh panels in clusters, strip lights, cable trays, pipes, vent duct
    plane("ce", 2 * X, y1 - y0, (0, (y0 + y1) / 2, h + 0.5), (math.pi, 0, 0), mat=_m("slabc", "#6E6A62", pattern="concrete", rough=1.0, contrast=0.35), coll=coll)
    for s in (-1, 1):
        box(f"cw{s}", (0.05, y1 - y0, 0.55), (s * X, (y0 + y1) / 2, h + 0.25), None, mat=_m("slabc", "#6E6A62"), bevel=0, outline=0, coll=coll)
    mesh = _m("mesh", "#A9AEB0", metallic=0.7, rough=0.4)
    for k, (x, y, z, rx) in enumerate(((-1.6, -0.6, 3.22, 0.05), (0.2, 0.4, 3.3, -0.04), (1.8, -0.2, 3.18, 0.03), (-1.0, 2.0, 3.28, 0.0), (1.3, 2.4, 3.24, 0.06), (0.2, 4.0, 3.2, -0.05), (2.1, 4.0, 3.3, 0), (-2.1, 4.1, 3.2, 0.04))):
        r = _root(coll, f"ms{k}", (x, y, z), 0)
        r.rotation_euler.x = rx
        _kit(coll, r, f"ms{k}", [_many(coll, f"ms{k}m", [((1.5, 0.006, 0.006), (0, -0.5 + q * 0.05, 0), 0) for q in range(21)] + [((0.006, 1.0, 0.006), (-0.75 + q * 0.05, 0, 0), 0) for q in range(31)] + [((1.55, 0.03, 0.03), (0, e * 0.51, 0), 0) for e in (-1, 1)] + [((0.03, 1.05, 0.03), (e * 0.76, 0, 0), 0) for e in (-1, 1)], mesh)])
    for k, (x, y) in enumerate(((-1.3, -1.4), (0.9, -0.9), (-0.4, 1.1), (1.7, 1.1), (-1.3, 3.1), (0.8, 3.2), (-0.4, 4.9))):
        box(f"lt{k}", (1.3, 0.07, 0.05), (x, y, 3.1), None, mat=al, bevel=0.005, outline=0.002, coll=coll)
        box(f"lu{k}", (1.24, 0.045, 0.012), (x, y, 3.07), None, mat=glow, bevel=0, outline=0, coll=coll).visible_shadow = False
        for e in (-0.55, 0.55):
            _seg(coll, f"lv{k}{e}", (x + e, y, 3.12), (x + e, y, h + 0.5), 0.004, blk)
    for k, (x, r_, c) in enumerate(((-2.6, 0.05, "#C2352C"), (-2.45, 0.035, "#C9CDD2"), (2.55, 0.06, "#C9CDD2"), (0.55, 0.11, "#9AA0A2"))):
        _seg(coll, f"pp{k}", (x, y0, h + 0.18), (x, y1, h + 0.18), r_, _m("pp" + c, c, metallic=0.4, rough=0.4))
    for k in range(7):
        a = -0.6 + 0.05 * k
        _cable(coll, f"cb{k}", [(a + 0.18 * math.sin(q * 0.7 + k * 0.4), -5 + q * 0.9, h + 0.05 - 0.1 * abs(math.sin(q * 1.1 + k * 0.2))) for q in range(15)], 0.013, blk)
    # shoppers and a member of staff in black
    for k, (x, y, yw, c, p) in enumerate(((-1.35, 2.95, 80, "#8E8A7E", None), (0.75, 3.35, -40, "#1B1B1E", "busy"), (1.35, 0.35, -75, "#5A6A7A", None), (-0.75, 5.0, 30, "#C9CDD2", None), (2.25, 2.85, -80, "#1B1B1E", "busy"))):
        _sway(_guy(coll, f"p{k}", x, y, yw, 811 + 9 * k, c, prop=p), k * 1.3, 0.04, 46 + 6 * k)
    lights(sky="#EDEFE8", ambient=0.42, sun_color="#FFF6E4", sun_energy=0.1, sun_angle=(40, 0, 20), fill=False)
    area_light("top", (0, 0.4, 3.0), energy=150, size=3.6, color="#FFFBEE", rot=(0, 0, 0))
    area_light("top2", (0, 3.8, 3.0), energy=110, size=3.4, color="#FFFBEE", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -5.4, 2.7), energy=190, size=3.4, color="#FFF6EA", rot=(R(72), 0, 0))
    return {"marks": _marks(far=(0, 2.6, 0), lift=(0.4, 3.4, 0), shelf=(-1.35, -0.7, 60)), "surfaces": {"easel": (0, -0.2, 0.98), "table": (1.72, 1.35, 1.1), "bench": (-1.72, 1.25, 0.55), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.15, -5.4, 1.75), "target": (0, 2.0, 1.45)}}


# ================================================================ 4. the snow globe show, March 2022
def _snow_look(coll, n, x, y, yaw, seed, k, v=0.0):
    """A look struggling through the storm: long coat, hood or shawl, dark wraparound glasses, big leather sack, tall boots."""
    col = ["#17171A", "#6E6A62", "#2B2D33", "#B8A98A", "#1F2A3A", "#17171A", "#8E8A84"][k % 7]
    c = _m("lk" + col, col, pattern="canvas", rough=0.6, contrast=0.25)
    from sets import person
    from gat_sets import _face
    lea = _m("thigh", "#1B1B1E", pattern="leather", rough=0.22)
    r = person(coll, n, x, y, yaw=yaw, seed=seed, top=col, leg_mat=lea)
    hip = 0.84
    ps = _face(coll, n, hip) + [torus(n + "gl", 0.122, 0.024, (0, -0.012, hip + 0.745), None, mat=blk_(), outline=0, coll=coll, major_seg=24, minor_seg=6)]
    if k % 3 == 0:
        ps += [cone(n + "co", 0.34, 1.12, (0, 0.03, hip + 0.02), None, mat=c, outline=0.005, coll=coll, r2=0.19)]
        ps += [sphere(n + "hd", 0.16, (0, 0.04, hip + 0.76), (1, 1, 1.1), None, mat=c, outline=0.004, coll=coll, segs=20)]
    elif k % 3 == 1:
        ps += [torus(f"{n}q{q}", 0.185 + 0.012 * q, 0.066, (0, 0.03, hip + 0.52 - q * 0.115), None, mat=c, outline=0.003, coll=coll, major_seg=24, minor_seg=8) for q in range(5)] + [torus(n + "cl", 0.13, 0.055, (0, 0.03, hip + 0.62), None, mat=c, outline=0.003, coll=coll, major_seg=22, minor_seg=8)]
    else:
        ps += [cone(n + "co", 0.3, 0.98, (0, 0.03, hip + 0.09), None, mat=c, outline=0.005, coll=coll, r2=0.17)]
        ps += [cone(f"{n}sh{s}", 0.13, 0.26, (s * 0.24, 0.01, hip + 0.55), None, mat=c, rot=(0, s * 0.9, 0), outline=0.003, coll=coll, r2=0.05) for s in (-1, 1)]
    # tails of cloth blown sideways by the wind
    tl = _sheet(n + "tl", coll, [[(-0.16 - 0.1 * i, 0.12 + 0.05 * math.sin(i * 1.2 + j), hip + 0.45 - 0.5 * j / 4 - 0.03 * i + 0.04 * math.sin(i + j)) for i in range(9)] for j in range(5)], c, thick=0.008, smooth=True)
    ps.append(tl)
    if k % 2 == 0:  # the leather sack held by its ties
        sk = _m("sack" + ("#1B1B1E", "#E9E6DE", "#3E6EA8")[k % 3], ("#1B1B1E", "#E9E6DE", "#3E6EA8")[k % 3], pattern="leather", rough=0.3, contrast=0.35)
        ps += [sphere(n + "sk", 0.21, (0.36, -0.03, 0.52), (0.85, 0.7, 1.15), None, mat=sk, outline=0.004, coll=coll, segs=18), cone(n + "sn", 0.09, 0.16, (0.32, -0.02, 0.8), None, mat=sk, outline=0.003, coll=coll, r2=0.03)]
    _kit(coll, r, n, ps)
    ft = []
    for s in (1, -1):
        o = coll.objects.get(f"{n}_shoe{s}")
        if o:
            bpy.data.objects.remove(o)
        o = G.build(f"{n}g{s}", s * 0.085, coll, k=0.85, variant="black")[0]
        o.parent = r
        ft.append(o)
    if v:
        _march(coll, r, n, ft, x, y, v, yaw)
    return r


def blk_():
    return _m("glass", "#121216", rough=0.12)


def bs_snow(coll, opts):
    rnd = random.Random(362022)
    blk, st = _std()
    C, RI = (0.0, 3.6), 9.0
    snow = _m("snow", "#E6EDF2", pattern="plaster", rough=0.95, contrast=0.1)
    # snow field with drifts and the worn circular track
    nr, na = 60, 120
    pts = []
    for i in range(nr + 1):
        q = RI * i / nr
        row = []
        for j in range(na + 1):
            a = j * math.tau / na
            x, y = C[0] + q * math.cos(a), C[1] + q * math.sin(a)
            z = 0.035 * math.sin(x * 1.3 + 0.6 * y) + 0.03 * math.sin(y * 1.9 - x * 0.7) + 0.05 * max(0, (q - 7.4)) ** 1.5
            z += 0.012 * math.sin(x * 7 + y * 3) * math.sin(y * 6)
            z -= 0.05 * math.exp(-((q - 5.6) / 0.5) ** 2)
            z *= min(1.0, max(0.15, (math.hypot(x, y + 0.7) - 0.6) / 2.2))
            row.append((x, y, z))
        pts.append(row)
    _sheet("snow", coll, pts, snow, smooth=True)
    for k in range(26):  # drifts and lumps thrown up by the wind machines
        a, q = rnd.uniform(0, 6.28), rnd.uniform(6.3, 8.6)
        x, y = C[0] + q * math.cos(a), C[1] + q * math.sin(a)
        sphere(f"df{k}", rnd.uniform(0.35, 0.9), (x, y, -0.06), (1.5, 1, 0.42), None, mat=snow, outline=0, coll=coll, segs=20)
    it = []
    for side in (-1, 1):  # footprints down the middle and round the track
        it += [((0.1, 0.27, 0.012), (0.12 * side + 0.05 * math.sin(k), -3 + k * 0.62 + 0.31 * (side > 0), 0.012), 0.05 * math.sin(k * 3)) for k in range(16)]
    for k in range(60):
        a = k * math.tau / 60
        it.append(((0.1, 0.27, 0.012), (C[0] + (5.6 + 0.12 * (-1) ** k) * math.cos(a), C[1] + (5.6 + 0.12 * (-1) ** k) * math.sin(a), 0.0), a))
    fm = _m("print", "#B4C4CF", rough=1.0)
    for k, (_, (x, y, z), a) in enumerate(it):  # boot prints: sole and heel, sunk in the snow
        ca, sa = math.cos(a), math.sin(a)
        for q, (dy, rx, ry) in enumerate(((-0.05, 0.048, 0.085), (0.085, 0.04, 0.04))):
            cylinder(f"fp{k}{q}", 1.0, 0.004, (x - dy * sa, y + dy * ca, z + 0.012), None, mat=fm, rot=(0, 0, a), outline=0, coll=coll, verts=16).scale = (rx, ry, 1)
    # glass wall: thin mullions, dark lower band and dark top rail, glowing skirt above
    def ring(n, r_, z0, z1, m, seg=120, r1=None):
        rr = r1 or r_
        return _sheet(n, coll, [[(C[0] + a_ * math.cos(j * math.tau / seg), C[1] + a_ * math.sin(j * math.tau / seg), z) for j in range(seg + 1)] for a_, z in ((r_, z0), (rr, z1))], m, smooth=True)
    band = _m("band", "#3E464E", rough=0.35)
    ring("bn0", RI, -0.1, 0.42, band)
    ring("bn1", RI, 2.62, 2.95, band)
    ring("gls", RI, 0.42, 2.62, _glass_mat())
    ring("glw", RI, 2.95, 4.9, _m("glow", "#E3EDF3", emission=0.95))
    for j in range(36):
        a = j * math.tau / 36
        _seg(coll, f"ml{j}", (C[0] + RI * math.cos(a), C[1] + RI * math.sin(a), 0.4), (C[0] + RI * math.cos(a), C[1] + RI * math.sin(a), 2.65), 0.014, st)
    # ceiling dome of white light with the thin grey ring from the photos
    ring("dom", RI, 4.9, 5.9, _m("glow2", "#DCE7ED", emission=0.85), r1=5.2)
    ring("dom2", 5.2, 5.9, 6.2, _m("glow3", "#D3E0E8", emission=0.8), r1=0.05)
    torus("rng", 1.7, 0.13, (C[0], C[1] + 1.8, 5.85), None, mat=_m("rngm", "#8E989E", rough=0.6), outline=0, coll=coll, major_seg=60, minor_seg=6)
    for j in range(12):
        a = j * math.tau / 12
        _seg(coll, f"dl{j}", (C[0] + 0.3 * math.cos(a), C[1] + 0.3 * math.sin(a), 6.13), (C[0] + 5.2 * math.cos(a), C[1] + 5.2 * math.sin(a), 5.86), 0.012, _m("rngm", "#8E989E", rough=0.6))
    # dark corridor behind the glass: carpet, two rows of folding chairs, the audience in black, phones up
    dk = _m("dark", "#17181D", rough=0.95)
    ring("crw", RI + 3.2, -0.2, 3.6, dk)
    ring("crc", RI, 2.96, 3.0, dk, r1=RI + 3.2)
    ring("crf", RI, -0.02, 0.0, _m("carp", "#2A2433", pattern="canvas", rough=1.0), r1=RI + 3.2)
    ch = []
    k = 0
    for row, rr in enumerate((RI + 0.95, RI + 1.95)):
        for j in range(74):
            a = math.pi * (0.06 + 0.88 * j / 73)
            x, y = C[0] + rr * math.cos(a), C[1] + rr * math.sin(a)
            ch += [((0.4, 0.4, 0.04), (x, y, 0.45 + 0.25 * row), a), ((0.04, 0.38, 0.42), (x + 0.2 * math.cos(a), y + 0.2 * math.sin(a), 0.72 + 0.25 * row), a)]
            if (j * 7 + row * 3) % 10 < 8 and 0.16 < a / math.pi < 0.84:
                g = _guy(coll, f"au{k}", x, y, math.degrees(a) - 90, 900 + k, ("#1B1B1E", "#2B2D33", "#3A3A44", "#5A5A62", "#1B1B1E", "#7E2430")[k % 6], seated=True, prop="phone_up" if k % 5 == 0 else None)
                g.location.z = 0.25 * row
                k += 1
    _many(coll, "chs", ch, _m("chair", "#3A4148", rough=0.6))
    for j in range(9):
        a = math.pi * (0.18 + 0.64 * j / 8)
        _point(coll, f"aul{j}", (C[0] + (RI + 0.5) * math.cos(a), C[1] + (RI + 0.5) * math.sin(a), 2.5), 26, (0.88, 0.95, 1.0), r=0.3)
    # wind machines at the edge
    for k, a in enumerate((0.62, 2.5)):
        x, y = C[0] + 8.0 * math.cos(a), C[1] + 8.0 * math.sin(a)
        r = _root(coll, f"fan{k}", (x, y, 0), math.degrees(a) - 90)
        bl = _root(coll, f"fanb{k}", (0, 0, 1.15))
        _kit(coll, bl, "bl", [box(f"fb{k}{q}", (0.95, 0.03, 0.15), (0, 0, 0), None, mat=st, bevel=0.01, outline=0, coll=coll, rot=(0.35, q * 1.047, 0)) for q in range(3)])
        for f in range(0, 301, 3):
            bl.rotation_euler.y = f * 0.9
            bl.keyframe_insert("rotation_euler", index=1, frame=f)
        _kit(coll, r, f"fan{k}", [bl, torus(f"ft{k}", 0.58, 0.05, (0, 0, 1.15), None, mat=blk, rot=(HP, 0, 0), outline=0.004, coll=coll)] + [_seg(coll, f"fl{k}{s}", (s * 0.4, 0, 0), (s * 0.3, 0, 0.68), 0.03, blk) for s in (-1, 1)] + [torus(f"fg{k}{q}", 0.15 + 0.14 * q, 0.006, (0, -0.08, 1.15), None, mat=st, rot=(HP, 0, 0), outline=0, coll=coll, major_seg=30, minor_seg=4) for q in range(3)])
    # models trudging towards the camera and across the back
    for k, (x, y, yw, v) in enumerate(((-1.75, 4.6, 8, 0.42), (1.75, 5.4, -8, 0.42), (-2.9, 8.2, 14, 0.42), (2.7, 9.0, -12, 0.42), (0.6, 10.4, 0, 0.42), (-0.9, 7.2, 3, 0.42))):
        _snow_look(coll, f"lk{k}", x, y, yw, 640 + 17 * k, k, v)
    # driving snow: sheets of flecks blown across and looping, plus low spindrift
    fl = _m("flake", "#FFFFFF", emission=0.9)
    for q in range(5):
        vs, fs = [], []
        spd = 14.0 + 4 * (q % 3)
        for _ in range(300 if q < 4 else 420):
            y = rnd.uniform(0.2, 10.5) if q else rnd.uniform(-2.6, 0.0)
            x, z = rnd.uniform(-7, 7), rnd.uniform(0.05, 4.6) if q < 4 else abs(rnd.gauss(0, 0.16)) + 0.03
            s = rnd.uniform(0.008, 0.018) * (0.55 if q == 0 else 1.0)
            for sh in (0, -14, -28):
                o = len(vs)
                vs += [(x + sh - s * 2.2, y, z + s * 0.4), (x + sh, y, z - s), (x + sh + s * 2.2, y, z - s * 0.4), (x + sh, y, z + s)]
                fs.append((o, o + 1, o + 2, o + 3))
        me = bpy.data.meshes.new(f"sn{q}")
        me.from_pydata(vs, [], fs)
        me.materials.append(fl)
        o = bpy.data.objects.new(f"sn{q}", me)
        coll.objects.link(o)
        o.visible_shadow = False
        for f in range(0, 361, 6):
            o.location = ((spd * f / 180.0) % 28.0 if spd * 360 / 180 <= 28 else spd * f / 360.0, 0, 0.12 * math.sin(f / 17 + q) - 0.1)
            o.keyframe_insert("location", frame=f)
    # clouds of blown snow near the wall
    pf = bpy.data.materials.get("bs_puff") or bpy.data.materials.new("bs_puff")
    pf.use_nodes = True
    b = pf.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.95, 0.97, 1, 1)
    b.inputs["Emission Color"].default_value = (0.9, 0.95, 1, 1)
    b.inputs["Emission Strength"].default_value = 0.5
    b.inputs["Alpha"].default_value = 0.13
    try:
        pf.surface_render_method = "BLENDED"
    except Exception:
        pf.blend_method = "BLEND"
    for k in range(20):
        a = math.pi * (0.1 + 0.8 * k / 19)
        o = sphere(f"pf{k}", rnd.uniform(0.6, 1.2), (C[0] + 8.1 * math.cos(a), C[1] + 8.1 * math.sin(a), 0.35), (1.7, 1, 0.5), None, mat=pf, outline=0, coll=coll, segs=16)
        o.visible_shadow = False
        for f in range(0, 301, 20):
            o.location.x = C[0] + 8.1 * math.cos(a) + 0.5 * math.sin(f / 60 + k)
            o.keyframe_insert("location", index=0, frame=f)
    lights(sky="#E3EDF2", ambient=0.45, sun_color="#F4F9FF", sun_energy=1.1, sun_angle=(48, 0, 38), fill=False)
    area_light("top", (0, 1.5, 4.7), energy=130, size=5.5, color="#F2F8FF", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -4.9, 2.8), energy=120, size=3.4, color="#FFF6EE", rot=(R(72), 0, 0))
    return {"marks": _marks(far=(0, 2.4, 0), track=(0.4, 4.2, 0)), "surfaces": {"easel": (0, -0.2, 0.98), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -4.9, 1.75), "target": (0, 2.0, 1.6)}}


# ================================================================ 5. army surplus store in a steel hut
def bs_surplus(coll, opts):
    rnd = random.Random(1954)
    blk, st = _std()
    y0, y1, RD, zc = -6.2, 8.0, 3.25, 0.55
    wd, wd2 = _m("shw", "#B98A58", pattern="wood", rough=0.7), _m("shw2", "#8E6840", pattern="wood", rough=0.75)
    ol, od, tn_ = _m("ol", "#6E7046", pattern="canvas", rough=0.95, contrast=0.2), _m("od3", "#565C34", pattern="canvas", rough=0.95, contrast=0.2), _m("khk", "#B8A070", pattern="canvas", rough=0.95, contrast=0.2)
    camo = _imat("bscamo", "camo", 2.4)
    nx = math.ceil((y1 - y0) / 4)
    for k in range(nx):
        for s in (0, 1):
            _pic(coll, f"fl{k}{s}", "bsplank", 4.0, 3.2, (-1.6 + 3.2 * s, y0 + 2 + k * 4, 0), rot=(0, 0, HP))
    # curved corrugated shell with steel ribs, skylight strip, end wall with an open double door onto sunshine
    N = 22
    import props as P
    tin = bpy.data.materials.get("bs_tinm") or bpy.data.materials.new("bs_tinm")
    tin.use_nodes = True
    pth = P._logo_img("bs-bstin")
    bb = tin.node_tree.nodes.get("Principled BSDF")
    bb.inputs["Roughness"].default_value = 0.55
    if pth:
        t = tin.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(pth, check_existing=True)
        tin.node_tree.links.new(t.outputs["Color"], bb.inputs["Base Color"])
    pr = [(-RD, 0.0)] + [(-RD * math.cos(math.pi * i / N), zc + RD * 0.98 * math.sin(math.pi * i / N)) for i in range(N + 1)] + [(RD, 0.0)]
    arc = [0]
    for a, b in zip(pr, pr[1:]):
        arc.append(arc[-1] + math.dist(a, b))
    sec = 7
    me = bpy.data.meshes.new("shell")
    me.from_pydata([(x, y0 + (y1 - y0) * j / sec, z) for j in range(sec + 1) for x, z in pr], [], [(j * len(pr) + i, j * len(pr) + i + 1, (j + 1) * len(pr) + i + 1, (j + 1) * len(pr) + i) for j in range(sec) for i in range(len(pr) - 1)])
    uv = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        j, i = divmod(lp.vertex_index, len(pr))
        uv.data[lp.index].uv = ((y1 - y0) * j / sec / 2.6, arc[i] / 2.0)
    me.materials.append(tin)
    for p in me.polygons:
        p.use_smooth = True
    coll.objects.link(bpy.data.objects.new("shell", me))
    for k in range(9):
        y = y0 + 0.6 + k * 1.65
        for i in range(1, len(pr) - 2):
            (a, za), (b, zb) = pr[i], pr[i + 1]
            f = 0.985
            _seg(coll, f"rb{k}{i}", (a * f, y, zc + (za - zc) * f), (b * f, y, zc + (zb - zc) * f), 0.035, _m("rib", "#7E8478", metallic=0.4, rough=0.5))
    for k, y in enumerate((-2.2, 0.9, 4.0)):
        box(f"sk{k}", (0.95, 1.4, 0.02), (0, y, zc + RD * 0.965), None, mat=_m("skl", "#EEF5F6", emission=2.6), bevel=0, outline=0, coll=coll).visible_shadow = False
    ew = _m("endw", "#9AA08E", pattern="planks", rough=0.85, contrast=0.2)
    _many(coll, "ew", [((1.9, 0.1, 4.2), (s * 2.3, y1, 2.1), 0) for s in (-1, 1)] + [((2.8, 0.1, 1.6), (0, y1, 3.1), 0)], ew)
    _pic(coll, "out", "bsjungle", 8, 6.7, (0, y1 + 3.5, 1.9), emission=1.2)
    for s in (-1, 1):
        r = _root(coll, f"dor{s}", (s * 1.32, y1 - 0.05, 0), s * 62)
        _kit(coll, r, f"dor{s}", [box(f"dr{s}", (1.25, 0.06, 2.3), (-s * 0.62, 0, 1.15), None, mat=_m("door", "#5E7A5A", pattern="planks", rough=0.7), bevel=0.006, outline=0.005, coll=coll), _many(coll, f"drz{s}", [((1.2, 0.03, 0.12), (-s * 0.62, -0.04, z), 0) for z in (0.3, 1.2, 2.05)], wd)])
    # parachute slung under the roof
    par = _m("para", "#E9E2C8", pattern="canvas", rough=0.9, contrast=0.12)
    pts = []
    for i in range(9):
        q = 1.75 * i / 8
        pts.append([(0.1 + q * math.cos(a) * (1 + 0.05 * math.cos(12 * a) * i / 8), 3.2 + q * 1.25 * math.sin(a), 2.72 + 0.62 * (i / 8) ** 1.8 + 0.05 * math.cos(12 * a) * i / 8) for a in [j * math.tau / 72 for j in range(73)]])
    _sheet("para", coll, pts, par, smooth=True)
    for j in range(12):
        a = j * math.tau / 12
        _seg(coll, f"prl{j}", (0.1 + 1.75 * math.cos(a), 3.2 + 2.18 * math.sin(a), 3.36), (0.1 + 2.0 * math.cos(a), 3.2 + 2.5 * math.sin(a), 3.75 if abs(math.cos(a)) < 0.75 else 3.1), 0.006, _m("rope", "#D9C9A0", rough=0.9))
    # side shelving packed with folded clothes, boots, helmets, tins, blankets
    FC = ["#6E7046", "#565C34", "#B8A070", "#8A8458", "#3E4A34", "#A39A80"]
    for s in (-1, 1):
        x = s * 2.75
        _many(coll, f"shf{s}", [((0.52, 6.6, 0.04), (x, 1.9, z), 0) for z in (0.12, 0.66, 1.2, 1.74)] + [((0.52, 0.05, 1.95), (x, -1.4 + q * 1.1, 0.98), 0) for q in range(7)], wd)
        for q in range(6):
            yb = -1.33 + q * 1.1
            for w_, z in enumerate((0.14, 0.68, 1.22, 1.76)):
                kind = (q * 2 + w_ + (s > 0)) % 5
                if kind in (0, 3):  # folded piles
                    it = {c: [] for c in range(3)}
                    for a in range(3):
                        for b in range(5 if w_ < 3 else 6):
                            it[(a + b + q) % 3].append(((0.38 + rnd.uniform(-0.02, 0.02), 0.29, 0.066), (x - s * 0.02, yb + 0.17 + a * 0.33, z + 0.05 + b * 0.074), rnd.uniform(-0.04, 0.04)))
                    for c in range(3):
                        col = FC[(c * 2 + q + w_) % 6]
                        o = _many(coll, f"fp{s}{q}{w_}{c}", it[c], _m("fold" + col, col, pattern="canvas", rough=0.95, contrast=0.25))
                        bv = o.modifiers.new("b", "BEVEL")
                        bv.width, bv.segments = 0.022, 2
                elif kind == 1:  # boots
                    for a in range(4):
                        if s > 0 and w_ in (1, 2):
                            G.single(coll, f"sb{s}{q}{w_}{a}", G.VARIANTS[(a + q) % 4], (x - s * 0.06, yb + 0.14 + a * 0.26, z + 0.02), (0, 0, -s * (90 + rnd.uniform(-12, 12))), 0.98)
                        else:
                            _boot(coll, f"sb{s}{q}{w_}{a}", (x - s * 0.08, yb + 0.13 + a * 0.25, z + 0.02), -s * (90 + rnd.uniform(-10, 10)), ("#2A2018", "#5A3C24", "#17150F")[a % 3])
                elif kind == 2:  # helmets and tins
                    for a in range(3):
                        _helmet(coll, f"sh{s}{q}{w_}{a}", (x - s * 0.06, yb + 0.19 + a * 0.33, z + 0.05), ("#5C6638", "#7A7A4A", "#8A8478")[a], net=a == 1)
                else:  # rolled blankets, canteens
                    for a in range(6):
                        cylinder(f"sr{s}{q}{w_}{a}", 0.1, 0.42, (x, yb + 0.13 + (a % 4) * 0.23 + (0.115 if a > 3 else 0), z + 0.12 + (0.17 if a > 3 else 0)), None, mat=_m("roll" + FC[a % 6], FC[a % 6], pattern="canvas", rough=0.95, contrast=0.25), rot=(0, HP, 0), outline=0.003, coll=coll)
        _seg(coll, f"hr{s}", (s * 2.35, -1.2, 2.28), (s * 2.35, 5.0, 2.28), 0.018, st)
        for k in range(15):  # field jackets above the shelves
            y = -1.0 + k * 0.41
            if k % 5 == 3:
                r = _root(coll, f"cn{s}{k}", (s * 2.35, y, 2.2), 0)
                _kit(coll, r, f"cn{s}{k}", [cylinder(f"cnb{s}{k}", 0.11, 0.09, (0, 0, -0.35), None, mat=od, rot=(HP, 0, 0), outline=0.003, coll=coll), cylinder(f"cnc{s}{k}", 0.025, 0.05, (0, 0, -0.22), None, mat=blk, outline=0, coll=coll), _seg(coll, f"cns{s}{k}", (0, 0, 0.07), (0, 0, -0.2), 0.008, tn_)])
            else:
                _garment(coll, f"fj{s}{k}", s * 2.35, y, 2.24, s * -78, FC[(k * 2 + (s > 0)) % 6], L=0.62, w=0.5)
    # centre: heaped army-crate tables with boots and kit, kept clear of the walking lane
    for k, (x, y, hh) in enumerate(((-1.45, 0.75, 0.62), (1.5, 0.35, 0.66), (1.45, 3.0, 0.62), (-1.5, 3.3, 0.62))):
        _crate(coll, f"ct{k}", x, y, 0, 0.75, 1.15, hh, 0)
    G.pair(coll, "tb0", "denim", (1.48, 0.12, 0.66), yaw=-40, k=1.1, splay=8, gap=0.085)
    G.pair(coll, "tb1", "black", (1.5, 0.72, 0.66), yaw=-30, k=1.1, splay=8, gap=0.085)
    G.pair(coll, "tb2", "tan", (-1.45, 0.5, 0.62), yaw=38, k=1.1, splay=8, gap=0.085)
    G.pair(coll, "tb3", "blue", (-1.45, 1.05, 0.62), yaw=30, k=1.1, splay=8, gap=0.085)
    for k in range(12):
        x, y = 1.25 + 0.2 * (k % 3), 2.6 + 0.24 * (k // 3)
        cylinder(f"cu{k}", 0.05, 0.11, (x, y, 0.68), None, mat=(st, _m("enam", "#F0EDE2", rough=0.25), _m("enag", "#5E7A5A", rough=0.3))[k % 3], outline=0.002, coll=coll)
    for k in range(5):
        capsule(f"kb{k}", 0.17, 0.55, (-1.72 + 0.14 * k, 2.95 + 0.17 * k, 0.8 + 0.05 * (k % 2)), None, mat=(ol, od, tn_)[k % 3], rot=(HP, 0, 0.35 * k), outline=0.004, coll=coll)
    # camouflage mannequins, ladder, jerrycans, duffels, sand bags, a big pinned map and pennant string
    for k, (x, y, yw, m) in enumerate(((-1.05, 5.4, 12, camo), (1.15, 5.5, -14, ol))):
        r = _root(coll, f"mn{k}", (x, y, 0), yw)
        skn = _m("mann", "#D9CDB6", rough=0.5)
        ps = [cylinder(f"mn{k}s", 0.2, 0.03, (0, 0, 0.015), None, mat=blk, outline=0.003, coll=coll), _seg(coll, f"mn{k}p", (0, 0, 0), (0, 0, 0.9), 0.02, st), box(f"mn{k}t", (0.4, 0.23, 0.72), (0, 0, 1.12), None, mat=m, bevel=0.08, outline=0.005, coll=coll), sphere(f"mn{k}h", 0.12, (0, 0, 1.68), (0.95, 1, 1.15), None, mat=skn, outline=0.003, coll=coll), cylinder(f"mn{k}n", 0.05, 0.12, (0, 0, 1.52), None, mat=skn, outline=0, coll=coll)]
        ps += [capsule(f"mn{k}a{s}", 0.065, 0.5, (s * 0.235, 0, 1.4), None, mat=m, rot=(0, -s * 0.1, 0), outline=0.003, coll=coll) for s in (-1, 1)] + [box(f"mn{k}k{s}{z}", (0.13, 0.03, 0.13), (s * 0.1, -0.12, z), None, mat=m, bevel=0.01, outline=0.002, coll=coll) for s in (-1, 1) for z in (0.92, 1.25)]
        ps += _helmet(coll, f"mn{k}hm", (0, 0, 1.75), "#5C6638", net=k == 0)
        _kit(coll, r, f"mn{k}", ps)
    for k in range(5):
        _jerry(coll, f"jr{k}", 2.05 + 0.02 * k, -2.05 - 0.23 * k, 0, 82, ("#5C6638", "#B8A070", "#5C6638", "#8A3A2C", "#5C6638")[k])
    for k in range(4):
        capsule(f"df{k}", 0.19, 0.6, (-2.35, -2.0 - 0.38 * k, 0.8), None, mat=(od, camo, tn_, ol)[k], outline=0.005, coll=coll)
        torus(f"dg{k}", 0.1, 0.018, (-2.35, -2.0 - 0.38 * k, 0.98), None, mat=_m("rope", "#D9C9A0", rough=0.9), outline=0, coll=coll, major_seg=16, minor_seg=5)
    _pic(coll, "map", "bsmap", 1.0, 0.75, (-2.05, y1 - 0.07, 1.9))
    _pic(coll, "drw", "bsdrain", 0.62, 0.8, (2.02, y1 - 0.07, 1.85))
    for a, y in ((0, -0.6), (1, 2.0)):
        P_ = [(-2.7 + 5.4 * t, y, 3.0 - 0.32 * math.sin(math.pi * t)) for t in [q / 20 for q in range(21)]]
        _cable(coll, f"pn{a}", P_, 0.005, blk)
        for q in range(2, 19):
            x, _, z = P_[q]
            c = ("#C2352C", "#F0EDE2", "#5E7A5A", "#F2C230")[q % 4]
            me = bpy.data.meshes.new(f"pf{a}{q}")
            me.from_pydata([(x - 0.09, y, z), (x + 0.09, y, z), (x, y, z - 0.2)], [], [(0, 1, 2)])
            me.materials.append(_m("pen" + c, c, rough=0.8))
            coll.objects.link(bpy.data.objects.new(f"pf{a}{q}", me))
    for k, (x, y) in enumerate(((-1.3, -1.4), (1.3, -1.0), (-1.25, 1.9), (1.3, 2.1))):
        _seg(coll, f"lw{k}", (x, y, 3.4), (x, y, 2.72), 0.007, blk)
        cone(f"ls{k}", 0.23, 0.17, (x, y, 2.66), None, mat=_m("shade", "#4E6A4C", rough=0.35), outline=0.004, coll=coll, r2=0.05)
        sphere(f"lb{k}", 0.05, (x, y, 2.57), (1, 1, 1), None, mat=_m("bulb", "#FFE9BE", emission=7), outline=0, coll=coll, segs=12).visible_shadow = False
        _point(coll, f"lp{k}", (x, y, 2.42), 24, (1, 0.86, 0.64), r=0.12)
    # shoppers and the shopkeeper at the back
    for k, (x, y, yw, c, p, ht) in enumerate(((-1.95, 1.95, 88, "#7E2430", "busy", None), (1.95, 1.75, -85, "#3A5A7A", "busy", "#C9A24A"), (0.75, 5.1, 160, "#E9E4D8", None, None), (-0.45, 6.4, 20, "#6E7046", None, "#3E4A34"), (2.0, 4.1, -60, "#C97A3A", None, None))):
        _sway(_guy(coll, f"p{k}", x, y, yw, 733 + 11 * k, c, prop=p, hat=ht), k * 1.2, 0.04, 44 + 6 * k)
    lights(sky="#EFEDE0", ambient=0.46, sun_color="#FFF0CE", sun_energy=0.1, sun_angle=(40, 0, 20), fill=False)
    area_light("top", (0, 0.2, 3.3), energy=170, size=2.8, color="#F4F8F6", rot=(0, 0, 0))
    area_light("top2", (0, 5.0, 2.6), energy=70, size=2.2, color="#F4F8F6", rot=(0, 0, 0))
    area_light("door", (0, y1 - 0.4, 1.6), energy=110, size=2.2, color="#FFEEC0", rot=(R(-80), 0, 0))
    area_light("front_soft", (0.3, -5.6, 2.6), energy=210, size=3.2, color="#FFF4E2", rot=(R(72), 0, 0))
    return {"marks": _marks(far=(0.05, 2.4, 0), table=(0.95, -0.35, -25), door=(0, 6.3, 0)), "surfaces": {"easel": (0, -0.2, 0.98), "table": (1.48, 0.12, 0.8), "crate": (-1.45, 0.5, 0.76), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.5, 1.75), "target": (0, 2.0, 1.6)}}
