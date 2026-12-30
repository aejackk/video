"""Five sets for the Rick Owens "Vans" (Vintage Sneaker) video: an empty backyard pool in California in 1977, the first
Vans building in Anaheim (from the company's own photo), a pattern studio in downtown Los Angeles in the 1980s, and two
rooms of the LN-CC shop in London (orange octagon tunnel, terracotta shoe room), from Dezeen's photos. No logos are drawn."""
import math
import random

import bpy
from mathutils import Matrix, Vector

import ram_shoe as G
from ac_sets import _root
from ar_sets import _garment, _many
from cdg_sets import _guy, _pic, _sheet
from common import box, capsule, cylinder, plane, sphere, toon, torus
from gat_sets import _kit, _point, _shell
from gb_sets import _curves, cone
from look import area_light, lights
from sets import _glass_mat, _seg, _spot

HP = math.pi / 2
R = math.radians


def _m(name, col, **k):
    return toon(col, name="va_" + name, **k)


def _std():
    return _m("blk", "#1A1A1D", rough=0.4), _m("steel", "#BFC4C9", metallic=0.9, rough=0.25)


def _sway(o, ph, rot=0.03, per=66):
    ry = o.rotation_euler.y
    for f in range(0, 301, 6):
        o.rotation_euler.y = ry + rot * math.sin(f / per * 2 * math.pi + ph)
        o.keyframe_insert("rotation_euler", index=1, frame=f)


def _palm(coll, n, x, y, h, seed):
    rnd = random.Random(seed)
    tr, lf = _m("ptr", "#8A7358", pattern="wood", rough=0.95), _m("plf", "#4C7040", rough=0.8)
    lean = rnd.uniform(-0.5, 0.5)
    p = [(x + lean * (k / 8) ** 2, y, h * k / 8) for k in range(9)]
    for k in range(8):
        _seg(coll, f"{n}t{k}", p[k], p[k + 1], 0.13 - 0.006 * k, tr)
    for k in range(15):
        a, L = k * 2 * math.pi / 15 + rnd.uniform(-0.1, 0.1), rnd.uniform(1.5, 2.1)
        up = rnd.uniform(0.2, 0.75)
        rows = []
        for i in range(8):
            t = i / 7
            c = (p[-1][0] + L * t * math.cos(a), y + L * t * math.sin(a), h + up * L * t - 1.15 * L * t * t)
            w = 0.2 * math.sin(math.pi * min(1, t * 0.9 + 0.12))
            rows.append([(c[0] - w * math.sin(a), c[1] + w * math.cos(a), c[2] - 0.09), c, (c[0] + w * math.sin(a), c[1] - w * math.cos(a), c[2] - 0.09)])
        _sheet(f"{n}f{k}", coll, rows, lf, thick=0.012)


def _skytop(coll, y, z, col):
    """Plain sky above the drawn backdrop, same blue as its top edge."""
    m = _m("stp" + col, col, emission=1.0)
    box("sktb", (160, 0.05, 40), (0, y + 0.1, z + 19.9), None, mat=m, bevel=0, outline=0, coll=coll).visible_shadow = False


# ================================================================ 1. empty backyard pool, 1977
def _bowl(th, t):
    """Point and wall normal on the pool shell. th round the kidney, t 0..1 from the flat bottom up to the coping."""
    kid = 1 + 0.07 * math.sin(2 * th + 0.6)
    a, b = 2.35 * kid, 3.4 * kid
    r_, top = 1.45, 1.95
    L1, L2 = r_ * R(82), top - r_ * (1 - math.cos(R(82)))
    s = t * (L1 + L2)
    if s <= L1:
        phi = s / r_
        out, z = r_ * math.sin(phi), r_ * (1 - math.cos(phi))
    else:
        phi = R(82)
        out, z = r_ * math.sin(phi) + 0.1 * (s - L1), r_ * (1 - math.cos(phi)) + (s - L1)
    d = Vector((math.cos(th) / a, math.sin(th) / b, 0)).normalized()
    p = Vector((a * math.cos(th), 1.3 + b * math.sin(th), 0)) + d * out + Vector((0, 0, z))
    return p, (-d * math.sin(phi) + Vector((0, 0, math.cos(phi)))).normalized(), d


def _board(coll, n, col="#C8322B"):
    r = _root(coll, n)
    ps = [box(n + "d", (0.78, 0.2, 0.022), (0, 0, 0.105), None, mat=_m("deck" + col, col, rough=0.35), bevel=0.01, outline=0.003, coll=coll), box(n + "g", (0.74, 0.19, 0.006), (0, 0, 0.119), "#1A1A1D", bevel=0, outline=0, coll=coll),
          box(n + "t", (0.13, 0.19, 0.025), (0.43, 0, 0.122), None, mat=_m("deck" + col, col, rough=0.35), bevel=0.008, outline=0.002, coll=coll, rot=(0, -0.35, 0))]
    for sx in (-1, 1):
        ps.append(box(f"{n}k{sx}", (0.05, 0.15, 0.035), (sx * 0.24, 0, 0.075), None, mat=_std()[1], bevel=0.004, outline=0.001, coll=coll))
        for sy in (-1, 1):
            ps.append(cylinder(f"{n}w{sx}{sy}", 0.035, 0.05, (sx * 0.24, sy * 0.085, 0.037), "#E8A02C", rot=(HP, 0, 0), outline=0.002, coll=coll, verts=18))
    return _kit(coll, r, n, ps)


def _skater(coll, n, seed, top, ph0, spd, col, hat=None):
    """A kid carving round the bowl: the body leans square to the wall, arms out."""
    r = _guy(coll, n, 0, 0, 0, seed, top, hat=hat)
    b = _board(coll, n + "bd", col)
    for ch in list(r.children):
        ch.location.z += 0.12
    b.parent = r
    for s in (1, -1):
        am = coll.objects.get(f"{n}_arm{s}")
        if am:
            am.rotation_euler = (0, -s * 1.15, 0)
        lg = coll.objects.get(f"{n}_leg{s}")
        if lg:
            lg.rotation_euler = (0, -s * 0.2, 0)
    r.rotation_mode = "QUATERNION"
    q0 = None
    pos = lambda f: (R(90) + R(66) * math.sin(f * spd + ph0), 0.52 + 0.34 * math.cos(2 * (f * spd + ph0)) * -1)
    for f in range(0, 301, 3):
        th, t = pos(f)
        p, nn, _ = _bowl(th, t)
        p2, _, _ = _bowl(*pos(f + 1))
        h = (p2 - p) - nn * (p2 - p).dot(nn)
        h = h.normalized() if h.length > 1e-5 else Vector((1, 0, 0))
        if h.x < 0:
            h = -h
        side = nn.cross(h).normalized()
        q = Matrix((h, side, nn)).transposed().to_quaternion()
        if q0 and q.dot(q0) < 0:
            q.negate()
        q0 = q.copy()
        r.location, r.rotation_quaternion = p + nn * 0.005, q
        r.keyframe_insert("location", frame=f)
        r.keyframe_insert("rotation_quaternion", frame=f)
    return r


def va_pool(coll, opts):
    rnd = random.Random(1977)
    blk, st = _std()
    t0, t1, NT = R(-42), R(222), 96
    ths = [t0 + (t1 - t0) * i / NT for i in range(NT + 1)]
    img = lambda n, key: _imgmat(n, key)
    plane("pf", 13, 16, (0, 0.5, -0.002), mat=img("poolf", "vapoolfloor"), coll=coll)
    _sheet("bowl", coll, [[tuple(_bowl(th, t)[0]) for th in ths] for t in [1 - j / 22 for j in range(23)]], img("plaster", "vaplaster"), uv=True, smooth=True)
    # blue tile band under the coping, grout lines, rounded concrete coping, deck
    tb, tw = _m("tileb", "#2F6FA8", rough=0.12), _m("tilew", "#DCE8EC", rough=0.12)
    for row, (ta, tz) in enumerate(((0.905, 0.942), (0.944, 0.981))):
        vs = {0: [], 1: []}
        for i in range(NT * 2):
            a, b = t0 + (t1 - t0) * i / (NT * 2), t0 + (t1 - t0) * (i + 0.93) / (NT * 2)
            q = [_bowl(a, ta)[0], _bowl(b, ta)[0], _bowl(b, tz)[0], _bowl(a, tz)[0]]
            n_ = _bowl(a, ta)[1]
            vs[(i + row) % 3 == 0].append([tuple(p + n_ * 0.006) for p in q])
        for k, m in ((0, tb), (1, tw)):
            me = bpy.data.meshes.new(f"tl{row}{k}")
            me.from_pydata([p for q in vs[k] for p in q], [], [tuple(range(4 * j, 4 * j + 4)) for j in range(len(vs[k]))])
            me.materials.append(m)
            coll.objects.link(bpy.data.objects.new(f"tl{row}{k}", me))
    cop = _m("cop", "#D8D2C4", pattern="concrete", rough=0.8, contrast=0.2)
    prof = [(-0.07, 1.93), (-0.1, 1.97), (-0.09, 2.02), (-0.04, 2.05), (0.3, 2.05), (0.3, 1.9)]
    _sheet("cop", coll, [[tuple(_bowl(th, 1.0)[0].xy.to_3d() + _bowl(th, 1.0)[2] * o + Vector((0, 0, z))) for th in ths] for o, z in prof], cop, smooth=True)
    for i in range(0, NT, 3):
        p, _, d = _bowl(ths[i], 1.0)
        _seg(coll, f"cj{i}", (p.x - d.x * 0.09, p.y - d.y * 0.09, 2.052), (p.x + d.x * 0.3, p.y + d.y * 0.3, 2.052), 0.006, _m("cjn", "#8F897C"))
    _sheet("deck", coll, [[tuple(_bowl(th, 1.0)[0].xy.to_3d() + _bowl(th, 1.0)[2] * o + Vector((0, 0, 2.0))) for th in ths] for o in (0.28, 2.4, 6.5)], _m("dck", "#C9BFAA", pattern="concrete", rough=0.9, contrast=0.25))
    # drain, pool light, depth tile, steps, ladder rails, diving board, leaves, puddle
    cylinder("drn", 0.2, 0.012, (0.5, 2.2, 0.004), None, mat=_m("iron", "#5A5E60", metallic=0.5, rough=0.6), outline=0.003, coll=coll)
    for k in range(6):
        box(f"drl{k}", (0.3, 0.014, 0.006), (0.5, 2.09 + k * 0.045, 0.013), "#26282A", bevel=0, outline=0, coll=coll)
    p, n_, d = _bowl(R(112), 0.72)
    o = cylinder("lt", 0.2, 0.05, tuple(p + n_ * 0.01), None, mat=st, outline=0.003, coll=coll)
    o.rotation_euler = n_.to_track_quat("Z", "Y").to_euler()
    o = sphere("ltg", 0.16, tuple(p + n_ * 0.02), (1, 1, 0.35), None, mat=_m("ltg", "#CFE3EA", rough=0.05), outline=0.002, coll=coll, segs=20)
    o.rotation_euler = n_.to_track_quat("Z", "Y").to_euler()
    p, n_, d = _bowl(R(70), 0.84)
    _pic(coll, "d3", "va3ft", 0.36, 0.24, tuple(p + n_ * 0.03), rot=(HP - R(6), 0, math.atan2(d.y, d.x) - HP))
    for s in (-1, 1):
        pth = R(52) + s * R(4.5)
        p, n_, d = _bowl(pth, 1.0)
        pts = [_bowl(pth, 0.55)[0] - d * 0.1, _bowl(pth, 0.95)[0] - d * 0.16, p - d * 0.14 + Vector((0, 0, 0.62)), p + d * 0.05 + Vector((0, 0, 0.82)), p + d * 0.36 + Vector((0, 0, 0.78)), p + d * 0.46 + Vector((0, 0, 0.05))]
        for a, b in zip(pts, pts[1:]):
            _seg(coll, f"ld{s}{a.z:.2f}", a, b, 0.024, st)
    for k in range(3):
        a, b = _bowl(R(47.5), 0.6 + k * 0.14)[0], _bowl(R(56.5), 0.6 + k * 0.14)[0]
        _seg(coll, f"lr{k}", a * 0.965 + Vector((0, 0.05, 0)), b * 0.965 + Vector((0, 0.05, 0)), 0.03, st)
    dbx, dby = -0.75, 6.9
    box("dbs", (0.5, 0.6, 0.5), (dbx, dby + 0.9, 2.25), None, mat=cop, bevel=0.03, outline=0.005, coll=coll)
    box("dbb", (0.46, 2.6, 0.06), (dbx, dby, 2.55), None, mat=_m("dvb", "#EDEBE2", rough=0.4), bevel=0.02, outline=0.005, coll=coll)
    box("dbt", (0.4, 2.2, 0.01), (dbx, dby - 0.1, 2.585), None, mat=_m("dvt", "#7FB6C4", rough=0.9), bevel=0, outline=0, coll=coll)
    lm = [_m(f"leaf{c}", c, rough=0.9) for c in ("#8A6A34", "#B0803A", "#6B7A3C", "#7A4A2A")]
    for k in range(70):
        x, y = rnd.uniform(-2.4, 2.4), rnd.uniform(-1.6, 3.9)
        if abs(x) < 0.5 and y < 0.2:
            continue
        o = box(f"lf{k}", (0.09, 0.045, 0.004), (x, y, 0.008), None, mat=lm[k % 4], bevel=0, outline=0, coll=coll, rot=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 6)))
    # the yard: leaning redwood fence, stucco house with sliding doors, chairs, umbrella, cactus, palms, wires
    fm = _m("fnc", "#8A5A3C", pattern="wood", rough=0.95, contrast=0.4)
    _many(coll, "fn", [((0.19, 0.03, 1.7 + 0.08 * math.sin(k * 2.3)), (-9 + k * 0.205, 10.2, 2.85), 0.03 * math.sin(k * 1.7)) for k in range(90)], fm)
    _many(coll, "fnr", [((18.4, 0.06, 0.1), (0, 10.25, z), 0) for z in (2.35, 3.3)], _m("fncd", "#6A4430", pattern="wood", rough=0.95))
    for s in (-1, 1):
        _many(coll, f"fs{s}", [((0.03, 0.19, 1.7 + 0.08 * math.sin(k * 1.9)), (s * 7.4, 0 + k * 0.205, 2.85), 0) for k in range(50)], fm)
    hx = 3.6
    box("hs", (5.4, 2.4, 2.7), (hx, 9.0, 3.35), None, mat=_m("stu", "#E9CFA6", pattern="plaster", rough=0.95, contrast=0.2), bevel=0.02, outline=0.008, coll=coll)
    box("hr", (6.2, 3.4, 0.16), (hx, 8.7, 4.78), None, mat=_m("hrf", "#7A5540", pattern="wood", rough=0.9), bevel=0.02, outline=0.008, coll=coll)
    box("hg", (2.4, 0.05, 1.9), (hx - 1.0, 7.78, 2.98), None, mat=_m("hgl", "#5E8298", rough=0.05), bevel=0, outline=0.004, coll=coll)
    _many(coll, "hgf", [((0.06, 0.09, 1.95), (hx - 1.0 + q * 1.2, 7.76, 2.98), 0) for q in (-1, 0, 1)] + [((2.5, 0.09, 0.06), (hx - 1.0, 7.76, z), 0) for z in (2.02, 3.94)], st)
    _pic(coll, "cls", "vaclosed", 1.05, 0.45, (-2.3, 10.17, 2.95))
    for k, (x, y, yw) in enumerate(((-4.3, 5.2, 40), (4.9, 4.2, -50), (5.1, 5.4, -70))):  # webbed lawn chairs
        r = _root(coll, f"lc{k}", (x, y, 2.0), yw)
        web = [_m("wb0", "#3E8A6A", rough=0.8), _m("wb1", "#F2EFE4", rough=0.8)]
        ps = [box(f"lc{k}a{q}", (0.5, 0.07, 0.01), (0, -0.2 + q * 0.085, 0.4), None, mat=web[q % 2], bevel=0, outline=0.001, coll=coll) for q in range(6)] + [box(f"lc{k}b{q}", (0.5, 0.01, 0.07), (0, 0.27 + q * 0.02, 0.48 + q * 0.085), None, mat=web[q % 2], bevel=0, outline=0.001, coll=coll) for q in range(6)]
        for sx in (-1, 1):
            for a, b in (((sx * 0.27, -0.25, 0), (sx * 0.27, 0.25, 0.42)), ((sx * 0.27, 0.25, 0), (sx * 0.27, -0.25, 0.42)), ((sx * 0.27, -0.25, 0.4), (sx * 0.27, 0.27, 0.4)), ((sx * 0.27, 0.27, 0.4), (sx * 0.27, 0.42, 1.0)), ((sx * 0.29, -0.25, 0.62), (sx * 0.29, 0.32, 0.62))):
                ps.append(_seg(coll, f"lc{k}s{sx}{a[1]}{b[1]}{b[2]}", a, b, 0.013, st))
        _kit(coll, r, f"lc{k}", ps)
    for k, (x, y, h) in enumerate(((-5.6, 8.4, 6.6), (-3.4, 12.0, 8.2), (0.9, 13.5, 9.2), (6.6, 11.5, 7.4), (-7.0, 13.0, 7.6))):
        _palm(coll, f"pm{k}", x, y, h, k + 5)
    for k in range(14):
        sphere(f"hd{k}", rnd.uniform(0.35, 0.6), (-7 + k * 0.62 if k < 9 else -7 + k * 1.05, 9.6, 2.35), (1, 0.8, 0.9), None, mat=_m("hdg", "#4E6B3C", pattern="fur", rough=1.0, contrast=0.4), outline=0.004, coll=coll, segs=14)
    # skaters in the bowl, friends sitting on the coping with boards and a radio
    _skater(coll, "sk0", 810, "#C8322B", 0.2, 0.021, "#2C6FA8")
    _skater(coll, "sk1", 823, "#F0C23A", 3.4, 0.018, "#C8322B", hat="#2B3A67")
    for k, (th, c, sd) in enumerate(((128, "#7FA7C4", 831), (117, "#F4F1EA", 842), (66, "#5A7A4A", 853), (142, "#B5482A", 864))):
        p, _, d = _bowl(R(th), 1.0)
        q = p + d * 0.05
        g = _guy(coll, f"ft{k}", q.x, q.y, math.degrees(math.atan2(d.y, d.x)) - 90, sd, c, seated=True)
        g.location.z = 1.62
        _sway(g, k * 1.3, 0.04)
    for k, (th, c) in enumerate(((122, "#2F8A6A"), (60, "#E8A02C"))):
        p, _, d = _bowl(R(th), 1.0)
        b = _board(coll, f"rb{k}", c)
        b.location, b.rotation_euler = p + d * 0.75 + Vector((0, 0, 0.1)), (0, 0, k * 0.9)
    p, _, d = _bowl(R(135), 1.0)
    rx, ry = p.x + d.x * 0.35, p.y + d.y * 0.35
    box("rad", (0.5, 0.14, 0.28), (rx, ry, 2.2), None, mat=_m("rad", "#B9BDC0", metallic=0.4, rough=0.35), bevel=0.02, outline=0.004, coll=coll)
    for s in (-1, 1):
        cylinder(f"rs{s}", 0.085, 0.02, (rx + s * 0.15, ry - 0.075, 2.18), "#1A1A1D", rot=(HP, 0, 0), outline=0.002, coll=coll)
    _pic(coll, "sky", "vabackyard", 150, 62.5, (0, 46, 21.0), emission=1.0)
    _skytop(coll, 46, 52.0, "#5FA3D8")
    lights(sky="#CFE4F4", ambient=0.62, sun_color="#FFE9C4", sun_energy=2.7, sun_angle=(44, 0, 38), fill=False)
    area_light("front_soft", (0.4, -5.8, 3.0), energy=220, size=3.8, color="#FFF4E2", rot=(R(70), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (-0.15, 1.9, 0), "drain": (0.9, 1.2, -20), "wall": (-1.4, 0.6, 35), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.6, 0)},
            "surfaces": {"floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.4, 1.7), "target": (0, 2.2, 1.7)}}


def _imgmat(n, key, rough=0.85):
    """A drawn picture as a surface, by UV."""
    mn = "va_i" + n
    if mn in bpy.data.materials:
        return bpy.data.materials[mn]
    import props as P
    path = P._logo_img("va-" + key)
    if not path:
        return toon("#CFD4CE", name=mn, rough=rough)
    m = bpy.data.materials.new(mn)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    t.extension = "MIRROR"
    if key == "vapoolfloor":
        c, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (0.105, 0.105, 1)
        mp.inputs["Location"].default_value = (0.5, 0.56, 0)
        nt.links.new(c.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m


# ================================================================ 2. the first building, Anaheim
def _car(coll, n, x, y, yaw, col, truck=False):
    r = _root(coll, n, (x, y, 0), yaw)
    blk, st = _std()
    m, gl = _m("car" + col, col, rough=0.15), _m("cgl", "#4A6272", rough=0.05)
    ps = [box(n + "b", (4.7, 1.8, 0.55), (0, 0, 0.66), None, mat=m, bevel=0.13, outline=0.01, coll=coll)]
    if truck:
        ps += [box(n + "c", (1.5, 1.6, 0.7), (-0.45, 0, 1.25), None, mat=m, bevel=0.15, outline=0.008, coll=coll), box(n + "g", (1.53, 1.35, 0.4), (-0.45, 0, 1.3), None, mat=gl, bevel=0.08, outline=0, coll=coll), box(n + "g2", (1.2, 1.63, 0.38), (-0.45, 0, 1.3), None, mat=gl, bevel=0.06, outline=0, coll=coll),
               _many(coll, n + "bd", [((2.0, 0.07, 0.34), (1.3, s * 0.86, 1.05), 0) for s in (-1, 1)] + [((0.07, 1.75, 0.34), (2.3, 0, 1.05), 0)], m), box(n + "f", (1.5, 1.5, 0.3), (-1.55, 0, 0.95), None, mat=m, bevel=0.12, outline=0.006, coll=coll)]
    else:
        ps += [box(n + "c", (2.3, 1.5, 0.5), (0.1, 0, 1.14), None, mat=_m("croof", "#F4F1E8", rough=0.2), bevel=0.17, outline=0.008, coll=coll), box(n + "g", (2.0, 1.53, 0.32), (0.1, 0, 1.13), None, mat=gl, bevel=0.06, outline=0, coll=coll), box(n + "g2", (2.33, 1.3, 0.3), (0.1, 0, 1.13), None, mat=gl, bevel=0.06, outline=0, coll=coll),
               _many(coll, n + "fin", [((1.4, 0.07, 0.16), (1.6, s * 0.83, 0.98), 0) for s in (-1, 1)], m)]
    ps.append(_many(coll, n + "ch", [((0.14, 1.86, 0.16), (s * 2.36, 0, 0.46), 0) for s in (-1, 1)] + [((4.4, 0.02, 0.035), (0, s * 0.905, 0.72), 0) for s in (-1, 1)], st))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ps += [cylinder(f"{n}w{sx}{sy}", 0.35, 0.22, (sx * 1.5, sy * 0.8, 0.35), None, mat=blk, rot=(HP, 0, 0), outline=0.004, coll=coll), cylinder(f"{n}h{sx}{sy}", 0.24, 0.23, (sx * 1.5, sy * 0.8, 0.35), "#F2EFE6", rot=(HP, 0, 0), outline=0, coll=coll), cylinder(f"{n}q{sx}{sy}", 0.17, 0.24, (sx * 1.5, sy * 0.8, 0.35), None, mat=st, rot=(HP, 0, 0), outline=0, coll=coll),
                   cylinder(f"{n}l{sx}{sy}", 0.1, 0.04, (sx * 2.36, sy * 0.62, 0.74), "#F8F0D8" if sx < 0 else "#C8322B", rot=(0, HP, 0), outline=0.003, coll=coll)]
    return _kit(coll, r, n, ps)


def _canvas_shoe(coll, n, loc, yaw, col, k=1.0):
    """A plain 1960s canvas deck shoe: no stripe, no label."""
    r = _root(coll, n, loc, yaw)
    ps = []
    for s in (-1, 1):
        x = s * 0.06 * k
        ps += [box(f"{n}s{s}", (0.095 * k, 0.27 * k, 0.028 * k), (x, 0, 0.014 * k), None, mat=_m("dsole", "#F4F1E6", rough=0.5), bevel=0.013 * k, outline=0.002, coll=coll), sphere(f"{n}t{s}", 0.047 * k, (x, -0.075 * k, 0.03 * k), (0.95, 1.3, 0.85), None, mat=_m("dcv" + col, col, pattern="canvas", rough=0.95), outline=0.002, coll=coll, segs=16),
               box(f"{n}h{s}", (0.078 * k, 0.13 * k, 0.062 * k), (x, 0.06 * k, 0.055 * k), None, mat=_m("dcv" + col, col, pattern="canvas", rough=0.95), bevel=0.024 * k, outline=0.002, coll=coll), box(f"{n}i{s}", (0.05 * k, 0.09 * k, 0.004 * k), (x, 0.06 * k, 0.087 * k), "#3A3430", bevel=0.001, outline=0, coll=coll)]
        ps.append(_many(coll, f"{n}l{s}", [((0.05 * k, 0.009 * k, 0.005 * k), (x, -0.025 * k - q * 0.017 * k, (0.078 - q * 0.007) * k), 0) for q in range(4)], _m("dlace", "#FBFAF4", rough=0.9)))
    return _kit(coll, r, n, ps)


def _sew(coll, n, x, y, yaw, col="#2E4A3C", cloth="#2C4A78"):
    r = _root(coll, n, (x, y, 0), yaw)
    blk, st = _std()
    m = _m("sew" + col, col, rough=0.3)
    ps = [box(n + "t", (1.1, 0.55, 0.045), (0, 0, 0.75), None, mat=_m("swt", "#C9A677", pattern="wood", rough=0.5), bevel=0.01, outline=0.004, coll=coll), _many(coll, n + "l", [((0.05, 0.05, 0.74), (sx * 0.5, sy * 0.22, 0.37), 0) for sx in (-1, 1) for sy in (-1, 1)] + [((1.0, 0.05, 0.04), (0, 0, 0.18), 0), ((0.42, 0.3, 0.03), (0, -0.05, 0.1), 0)], blk),
          box(n + "a", (0.5, 0.17, 0.06), (0.05, 0, 0.8), None, mat=m, bevel=0.015, outline=0.003, coll=coll), box(n + "c", (0.12, 0.13, 0.3), (0.24, 0, 0.94), None, mat=m, bevel=0.03, outline=0.003, coll=coll), box(n + "h", (0.48, 0.12, 0.12), (0.05, 0, 1.1), None, mat=m, bevel=0.04, outline=0.003, coll=coll),
          box(n + "e", (0.1, 0.12, 0.2), (-0.17, 0, 1.02), None, mat=m, bevel=0.03, outline=0.003, coll=coll), cylinder(n + "n", 0.008, 0.12, (-0.17, 0, 0.88), None, mat=st, outline=0, coll=coll, verts=8), cylinder(n + "w", 0.075, 0.035, (0.33, 0, 1.08), None, mat=st, rot=(0, HP, 0), outline=0.002, coll=coll),
          cylinder(n + "sp", 0.03, 0.08, (0.12, 0, 1.2), "#C8322B", outline=0.002, coll=coll), box(n + "cl", (0.46, 0.4, 0.012), (-0.22, -0.05, 0.782), None, mat=_m("clo" + cloth, cloth, pattern="canvas", rough=0.95), bevel=0.003, outline=0.002, coll=coll, rot=(0, 0, 0.2))]
    return _kit(coll, r, n, ps)


def va_anaheim(coll, opts):
    rnd = random.Random(704)
    blk, st = _std()
    fy, H = 3.3, 3.7
    plane("st", 40, 30, (0, 6, 0), mat=_m("lot", "#A9A398", pattern="concrete", rough=0.85, contrast=0.3), coll=coll)
    box("wk", (24, 2.4, 0.02), (0, fy - 1.2, 0.002), None, mat=_m("swk", "#CFC8B8", pattern="concrete", rough=0.85, contrast=0.2), bevel=0, outline=0, coll=coll)
    _many(coll, "wkj", [((0.014, 2.4, 0.003), (-9 + k * 1.2, fy - 1.2, 0.0135), 0) for k in range(16)] + [((24, 0.05, 0.004), (0, fy - 2.42, 0.013), 0)], _m("swj", "#8E887B"))
    _many(coll, "pkl", [((0.09, 3.4, 0.003), (x, -1.8, 0.004), 0.3) for x in (-4.2, -2.0, 2.6, 4.8)], _m("pline", "#EDE7D6", rough=0.9))
    # dark red corner block with flat white canopy, stone pier, shop window, door; cream warehouse behind with roll door
    red = _m("bred", "#8E4438", pattern="plaster", rough=0.95, contrast=0.2)
    crm = _m("bcrm", "#EADFC4", pattern="planks", rough=0.9, contrast=0.12)
    _many(coll, "bl", [((0.4, 0.3, H), (-4.9, fy + 0.15, H / 2), 0), ((6.4, 0.3, H - 2.5), (-1.9, fy + 0.15, 2.5 + (H - 2.5) / 2), 0), ((3.4, 0.3, 0.55), (-3.2, fy + 0.15, 0.275), 0), ((0.35, 0.3, H), (-1.35, fy + 0.15, H / 2), 0), ((0.42, 0.3, H), (0.12, fy + 0.15, H / 2), 0)], red)
    box("bcp", (6.6, 0.5, 0.12), (-1.9, fy + 0.12, H + 0.05), None, mat=_m("bcap", "#C9BFA8", rough=0.8), bevel=0.01, outline=0.005, coll=coll)
    box("cw", (7.0, 0.3, H + 0.5), (6.45, fy + 0.35, (H + 0.5) / 2), None, mat=crm, bevel=0.01, outline=0.006, coll=coll)
    box("cwt", (2.65, 0.3, H + 0.5 - 2.75), (1.65, fy + 0.35, 2.75 + (H + 0.5 - 2.75) / 2), None, mat=crm, bevel=0.01, outline=0.006, coll=coll)
    can = _m("canp", "#F1ECDF", rough=0.6)
    box("can", (5.3, 1.25, 0.16), (-2.45, fy - 0.5, 2.5), None, mat=can, bevel=0.015, outline=0.006, coll=coll)
    box("canl", (5.34, 0.03, 0.07), (-2.45, fy - 1.13, 2.5), None, mat=st, bevel=0, outline=0, coll=coll)
    for k in range(3):
        cylinder(f"cp{k}", 0.035, 2.42, (-4.9 + k * 2.45, fy - 1.05, 1.21), None, mat=st, outline=0.002, coll=coll, verts=14)
    for k in range(34):  # stone pier
        sphere(f"sn{k}", rnd.uniform(0.13, 0.2), (-4.75 + rnd.uniform(-0.3, 0.3), fy - 0.03, 0.12 + (k // 3) * 0.21), (1.25, 0.45, 0.75), None, mat=_m(f"stn{k % 3}", ["#C9B596", "#A9967C", "#D8C9AE"][k % 3], pattern="concrete", rough=0.95), outline=0.003, coll=coll, segs=10)
    # inside the window: wall of plain boxes and sample shoes
    box("wbk", (3.3, 0.05, 2.0), (-3.05, fy + 1.5, 1.5), "#D9CDB2", bevel=0, outline=0, coll=coll)
    bxs = {c: [] for c in ("#F4F1E6", "#3C6A8E", "#C9A15A")}
    for z in range(6):
        for k in range(14):
            bxs[list(bxs)[(k * 5 + z * 3) % 3]].append(((0.2, 0.3, 0.12), (-4.5 + k * 0.215, fy + 1.25, 0.72 + z * 0.29 + 0.07), 0))
            bxs[list(bxs)[(k * 3 + z) % 3]].append(((0.2, 0.3, 0.12), (-4.5 + k * 0.215, fy + 1.25, 0.72 + z * 0.29 + 0.195), 0))
    for c, it in bxs.items():
        _many(coll, "bx" + c, it, _m("bx" + c, c, rough=0.8))
    _many(coll, "wsh", [((3.2, 0.34, 0.02), (-3.05, fy + 1.25, 0.715 + z * 0.29), 0) for z in range(7)] + [((3.1, 0.5, 0.03), (-3.05, fy + 0.45, 0.62), 0), ((2.6, 0.3, 0.03), (-3.05, fy + 0.55, 1.15), 0)], _m("shw", "#B98F5E", pattern="wood", rough=0.6))
    SC = ["#2C4A78", "#C8322B", "#F0EDE2", "#5E7A4A", "#1C1C20", "#D9A23E", "#7A3A5A"]
    for k in range(9):
        _canvas_shoe(coll, f"ws{k}", (-4.35 + k * 0.33, fy + 0.4, 0.636), 20 * (-1) ** k, SC[k % 7], 1.05)
    for k in range(7):
        _canvas_shoe(coll, f"wt{k}", (-4.1 + k * 0.35, fy + 0.55, 1.166), -15 * (-1) ** k, SC[(k + 3) % 7], 1.05)
    _many(coll, "wfr", [((3.45, 0.09, 0.08), (-3.05, fy, z), 0) for z in (0.57, 2.42)] + [((0.07, 0.09, 1.9), (-4.7 + q * 1.1, fy, 1.5), 0) for q in range(4)], st)
    _point(coll, "wlt", (-3.0, fy + 0.8, 2.2), 45, (1, 0.9, 0.72), r=0.3)
    # glass door and the hand-lettered card
    box("dbk", (1.1, 0.05, 2.45), (-0.63, fy + 0.6, 1.22), "#5B4A3A", bevel=0, outline=0, coll=coll)
    _many(coll, "drf", [((0.09, 0.07, 2.4), (-0.63 + s * 0.45, fy + 0.02, 1.2), 0) for s in (-1, 1)] + [((0.98, 0.07, 0.1), (-0.63, fy + 0.02, z), 0) for z in (0.06, 1.0, 2.4)], _m("drw", "#F1ECDF", rough=0.5))
    _pic(coll, "made", "vamade", 0.6, 0.77, (-0.63, fy - 0.03, 1.62))
    # open garage door: the factory behind
    _many(coll, "gdr", [((2.6, 0.05, 0.26), (1.65, fy + 0.5 + q * 0.3, 2.72 + 0.02 * q), 0) for q in range(3)] + [((0.08, 0.1, 2.75), (0.38, fy + 0.2, 1.37), 0), ((0.08, 0.1, 2.75), (2.93, fy + 0.2, 1.37), 0)], _m("gdr", "#D9D3C2", rough=0.6))
    plane("ff", 5, 6, (1.65, fy + 3.2, 0.012), mat=_m("ffl", "#8C857A", pattern="concrete", rough=0.5), coll=coll)
    for nm, sz, lc, c in (("fbk", (5.2, 0.1, 4), (1.65, fy + 6.0, 2), "#C9BD9E"), ("fl", (0.1, 6, 4), (-0.6, fy + 3.2, 2), "#BDB093"), ("fr", (0.1, 6, 4), (4.1, fy + 3.2, 2), "#BDB093"), ("fc", (5.2, 6, 0.1), (1.65, fy + 3.2, 3.6), "#8E8570")):
        box(nm, sz, lc, c, bevel=0, outline=0, coll=coll)
    for k in range(3):
        _sew(coll, f"sw{k}", 2.95 - 0.1 * k, fy + 1.4 + k * 1.35, -90, "#2E4A3C", SC[k])
        _guy(coll, f"swg{k}", 2.35 - 0.1 * k, fy + 1.4 + k * 1.35, 90, 900 + k * 7, ["#E9E2CE", "#5E7A8E", "#B5482A"][k], seated=True)
        _sway(coll.objects[f"swg{k}"], k, 0.03, 40)
        cylinder(f"sws{k}", 0.16, 0.45, (2.3 - 0.1 * k, fy + 1.4 + k * 1.35, 0.225), "#7A5A3C", outline=0.003, coll=coll)
    # rubber oven, rack of finished pairs, canvas rolls
    box("ov", (1.7, 1.1, 2.0), (0.45, fy + 5.2, 1.0), None, mat=_m("oven", "#5F7F86", rough=0.4), bevel=0.04, outline=0.006, coll=coll)
    cylinder("ovd", 0.55, 0.12, (0.45, fy + 4.6, 1.05), None, mat=st, rot=(HP, 0, 0), outline=0.005, coll=coll, verts=36)
    torus("ovw", 0.24, 0.02, (0.45, fy + 4.48, 1.05), "#C8322B", rot=(HP, 0, 0), outline=0.002, coll=coll)
    cylinder("ovp", 0.12, 1.7, (0.9, fy + 5.2, 2.8), None, mat=st, outline=0.003, coll=coll)
    for z in range(4):
        box(f"rk{z}", (0.42, 1.5, 0.025), (0.2, fy + 2.1, 0.35 + z * 0.42), None, mat=_m("shw", "#B98F5E", pattern="wood", rough=0.6), bevel=0, outline=0.002, coll=coll)
        for k in range(4):
            _canvas_shoe(coll, f"rs{z}{k}", (0.2, fy + 1.55 + k * 0.36, 0.363 + z * 0.42), 90, SC[(z * 2 + k) % 7])
    _many(coll, "rkp", [((0.04, 0.04, 1.8), (0.2 + sx * 0.2, fy + 2.1 + sy * 0.74, 0.9), 0) for sx in (-1, 1) for sy in (-1, 1)], st)
    for k in range(3):
        _spot(coll, f"fl{k}", (1.6, fy + 1.2 + k * 1.7, 3.4), (1.6, fy + 1.4 + k * 1.7, 0), energy=170, color=(1, 0.93, 0.78), size_deg=95)
    # order table outside: notepad with doodles, swatches, boxes, sample pair
    tx, tyy = 0.95, 1.95
    box("tb", (1.5, 0.65, 0.05), (tx, tyy, 0.78), None, mat=_m("tbt", "#C79B64", pattern="wood", rough=0.5), bevel=0.01, outline=0.005, coll=coll)
    _many(coll, "tbl", [((0.05, 0.05, 0.78), (tx + sx * 0.68, tyy + sy * 0.27, 0.39), 0) for sx in (-1, 1) for sy in (-1, 1)], blk)
    for k in range(3):
        _pic(coll, f"pd{k}", f"vapad{k}", 0.27, 0.35, (tx - 0.5 + k * 0.31, tyy - 0.08 + 0.05 * (k % 2), 0.808 + 0.002 * k), rot=(0, 0, 0.2 * (k - 1)))
    _seg(coll, "pen", (tx - 0.32, tyy - 0.2, 0.82), (tx - 0.2, tyy - 0.06, 0.825), 0.006, _m("pen", "#C8322B"))
    _canvas_shoe(coll, "tbs", (tx + 0.52, tyy - 0.02, 0.806), 40, "#2C4A78", 1.15)
    for k in range(6):
        box(f"sw_{k}", (0.13, 0.13, 0.008), (tx - 0.02 + k * 0.05, tyy + 0.22, 0.81 + k * 0.006), None, mat=_m("clo" + SC[k], SC[k], pattern="canvas", rough=0.95), bevel=0, outline=0.001, coll=coll, rot=(0, 0, k * 0.17))
    for k in range(7):
        box(f"obx{k}", (0.34, 0.22, 0.13), (-1.7 + 0.03 * (k % 2) + (0.42 if k > 3 else 0), 2.35, 0.075 + (k if k < 4 else k - 4) * 0.135), None, mat=_m("bx" + list(bxs)[k % 3], list(bxs)[k % 3], rough=0.8), bevel=0.004, outline=0.003, coll=coll, rot=(0, 0, 0.06 * (k % 3 - 1)))
    if opts.get("rack") == "pad":  # his doodles blown up on an easel
        _easel(coll, "esd", 0.42, 0.1, -8, "vapad0", 0.7, 0.91, 1.25)
    # telephone poles with cross-arms and sagging wires, street tree over the top, cars
    pw = _m("tpole", "#5A4232", pattern="wood", rough=0.95)
    tops = []
    for k, (x, y) in enumerate(((-6.4, 1.6), (0.75, 9.5), (5.4, 2.2))):
        _seg(coll, f"tp{k}", (x, y, 0), (x + 0.05, y, 8.4), 0.12, pw)
        for z in (7.3, 7.9):
            box(f"ta{k}{z}", (1.7, 0.1, 0.12), (x, y, z), None, mat=pw, bevel=0.01, outline=0.004, coll=coll)
            for q in (-0.7, -0.25, 0.25, 0.7):
                cylinder(f"ti{k}{z}{q}", 0.035, 0.12, (x + q, y, z + 0.12), "#7FB0A8", outline=0.001, coll=coll, verts=10)
        tops.append((x, y))
    for a, b in zip(tops, tops[1:]):
        for q in (-0.7, -0.25, 0.25, 0.7):
            f = lambda t: (a[0] + (b[0] - a[0]) * t + q, a[1] + (b[1] - a[1]) * t, 8.08 - 0.9 * math.sin(math.pi * t))
            for i in range(10):
                _seg(coll, f"wr{a[0]}{q}{i}", f(i / 10), f((i + 1) / 10), 0.009, blk)
    lv = [_m(f"fol{k}", c, pattern="fur", rough=1.0, contrast=0.4) for k, c in enumerate(("#4C6B3A", "#5E7F45", "#3E5A32"))]
    for k in range(22):
        sphere(f"fo{k}", rnd.uniform(0.4, 0.75), (2.4 + rnd.uniform(-0.6, 4.4), rnd.uniform(0.6, 2.4), rnd.uniform(5.6, 7.2)), (1.2, 1, 0.75), None, mat=lv[k % 3], outline=0.004, coll=coll, segs=12)
    _seg(coll, "tk", (6.1, 1.4, 0), (5.2, 1.5, 6.2), 0.16, pw)
    _car(coll, "cr0", -5.3, 0.4, 78, "#F2EEE2")
    if opts.get("rack") != "notruck":
        _car(coll, "cr1", 4.3, -0.3, 105, "#3F6E9A", truck=True)
    # customers waiting to order, one at the table
    for k, (x, y, yw, c, pr) in enumerate(((-0.2, 2.35, 200, "#C9A24A", None), (-1.05, 2.0, 215, "#5E7A8E", None), (-2.4, 1.9, 120, "#B5482A", "busy"), (-3.1, 2.1, -40, "#F2EEE2", None), (1.55, 2.6, 5, "#7A8E5E", "busy"))):
        _sway(_guy(coll, f"cu{k}", x, y, yw, 930 + k * 11, c, prop=pr), k * 1.1, 0.03, 70)
    _pic(coll, "sky", "vastreet", 176, 73.3, (0, 56, 25.0), emission=1.0)
    _skytop(coll, 56, 61.4, "#7FB2D6")
    lights(sky="#D6E6F0", ambient=0.62, sun_color="#FFEBC8", sun_energy=2.6, sun_angle=(46, 0, 34), fill=False)
    area_light("front_soft", (0.4, -6.0, 3.0), energy=230, size=3.8, color="#FFF3E0", rot=(R(70), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.1, 1.2, 0), "table": (0.35, 0.95, -25), "window": (-1.9, 0.9, 25), "easel": (-0.42, -0.3, 10), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"easel": (0, -0.2, 0.98), "table": (tx - 0.2, tyy - 0.05, 0.85), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.6, 1.7), "target": (0, 2.2, 1.9)}}


def _easel(coll, n, x, y, yaw, img, w, h, z):
    """A picture on a wooden easel, facing the camera."""
    r = _root(coll, n, (x, y, 0), yaw)
    wd = _m("esl", "#B98F5E", pattern="wood", rough=0.6)
    ps = [box(n + "b", (w + 0.08, 0.03, h + 0.08), (0, 0.02, z), None, mat=wd, bevel=0.005, outline=0.004, coll=coll), box(n + "t", (w + 0.16, 0.09, 0.035), (0, -0.02, z - h / 2 - 0.05), None, mat=wd, bevel=0.004, outline=0.003, coll=coll), _pic(coll, n + "p", img, w, h, (0, -0.004, z))]
    for a, b in (((-w * 0.42, 0.02, 0), (-w * 0.2, 0.06, z + h / 2 + 0.2)), ((w * 0.42, 0.02, 0), (w * 0.2, 0.06, z + h / 2 + 0.2)), ((0, 0.75, 0), (0, 0.08, z + h / 2 + 0.1))):
        ps.append(_seg(coll, f"{n}{a[0]:.2f}", a, b, 0.018, wd))
    return _kit(coll, r, n, ps)


# ================================================================ 3. pattern studio, Los Angeles, 1980s
def _dform(coll, n, x, y, yaw, col, sleeves=True):
    r = _root(coll, n, (x, y, 0), yaw)
    blk, st = _std()
    ln = _m("lin", "#D8C7A4", pattern="canvas", rough=0.9)
    c = _m("frm" + col, col, pattern="canvas", rough=0.8, contrast=0.15)
    ps = [cylinder(n + "p", 0.018, 0.95, (0, 0, 0.47), None, mat=blk, outline=0.001, coll=coll), cylinder(n + "n", 0.05, 0.12, (0, 0, 1.52), None, mat=ln, outline=0.002, coll=coll), sphere(n + "k", 0.03, (0, 0, 1.6), (1, 1, 1), None, mat=_m("knb", "#7A4A2A", rough=0.3), outline=0.001, coll=coll, segs=12),
          capsule(n + "t", 0.16, 0.36, (0, 0, 1.36), None, mat=c, outline=0.004, coll=coll, r2=0.145), cone(n + "s", 0.23, 0.36, (0, 0, 0.92), None, mat=c, outline=0.004, coll=coll, r2=0.14)]
    for a in range(4):
        ps.append(_seg(coll, f"{n}f{a}", (0, 0, 0.1), (0.24 * math.cos(a * HP + 0.7), 0.24 * math.sin(a * HP + 0.7), 0.02), 0.014, blk))
    for s in (-1, 1):
        if sleeves:
            ps.append(capsule(f"{n}a{s}", 0.052, 0.42, (s * 0.2, 0, 1.36), None, mat=c, rot=(0, -s * 0.16, 0), outline=0.003, coll=coll))
        ps.append(box(f"{n}l{s}", (0.055, 0.014, 0.2), (s * 0.05, -0.155, 1.3), None, mat=c, bevel=0.004, outline=0.002, coll=coll, rot=(0, s * 0.4, 0)))
    ps += [sphere(f"{n}b{q}", 0.012, (0, -0.165, 1.16 - q * 0.09), (1, 0.5, 1), None, mat=st, outline=0, coll=coll, segs=8) for q in range(3)]
    return _kit(coll, r, n, ps)


def _pattern_piece(k, s=1.0):
    """Outlines of cardboard pattern pieces: front, back, sleeve, collar, pocket."""
    P = [[(-0.2, 0), (0.17, 0), (0.17, 0.4), (0.1, 0.46), (0.09, 0.62), (0.0, 0.68), (-0.08, 0.6), (-0.13, 0.52), (-0.2, 0.5)], [(-0.19, 0), (0.19, 0), (0.19, 0.42), (0.13, 0.5), (0.13, 0.62), (0.05, 0.68), (-0.05, 0.68), (-0.13, 0.62), (-0.13, 0.5), (-0.19, 0.42)],
         [(-0.1, 0), (0.1, 0), (0.17, 0.46), (0.08, 0.58), (0, 0.62), (-0.08, 0.58), (-0.17, 0.46)], [(-0.22, 0), (0.22, 0), (0.25, 0.12), (0, 0.09), (-0.25, 0.12)], [(-0.1, 0.03), (0, 0), (0.1, 0.03), (0.1, 0.22), (-0.1, 0.22)]]
    return [(x * s, y * s) for x, y in P[k % 5]]


def _flat(coll, n, pts, mat, M):
    me = bpy.data.meshes.new(n)
    me.from_pydata([(x, 0, z) for x, z in pts], [], [tuple(range(len(pts)))])
    me.materials.append(mat)
    o = bpy.data.objects.new(n, me)
    coll.objects.link(o)
    o.matrix_world = M
    s = o.modifiers.new("t", "SOLIDIFY")
    s.thickness, s.offset = 0.004, 0
    return o


def va_studio(coll, opts):
    rnd = random.Random(1986)
    blk, st = _std()
    w, y0, y1, h = 6.4, -5.8, 6.8, 4.2
    brk = _m("brk", "#A66A50", pattern="bricks", rough=0.95, contrast=0.3)
    wd = _m("tblw", "#C39A66", pattern="wood", rough=0.5)
    _shell(coll, w, y0, y1, h, _m("flr", "#8A6A4A", pattern="planks", scale=1.3, rough=0.5, contrast=0.35), brk, _m("cei", "#D8D0C0", pattern="planks", rough=0.9))
    # skylight and steel trusses
    box("sky1", (2.2, 7.5, 0.02), (0.2, 1.2, h - 0.02), None, mat=_m("skl", "#DDEBF2", emission=2.2), bevel=0, outline=0, coll=coll).visible_shadow = False
    _many(coll, "skm", [((2.3, 0.06, 0.09), (0.2, -2.5 + q * 0.94, h - 0.05), 0) for q in range(9)] + [((0.06, 7.5, 0.09), (0.2 + q * 0.73, 1.2, h - 0.05), 0) for q in (-1.5, -0.5, 0.5, 1.5)], blk)
    for k, y in enumerate((-1.9, 1.3, 4.5)):
        _many(coll, f"tr{k}", [((w, 0.09, 0.1), (0, y, h - 0.75), 0), ((w, 0.09, 0.1), (0, y, h - 0.2), 0)], blk)
        for q in range(8):
            x = -w / 2 + q * 0.8
            _seg(coll, f"td{k}{q}", (x, y, h - 0.75), (x + 0.4, y, h - 0.2), 0.022, blk)
            _seg(coll, f"te{k}{q}", (x + 0.4, y, h - 0.2), (x + 0.8, y, h - 0.75), 0.022, blk)
    # big factory window onto downtown
    _pic(coll, "dt", "vadowntown", 4.6, 2.07, (0.75, y1 - 0.02, 2.25), emission=1.15)
    _many(coll, "wm", [((0.05, 0.07, 2.12), (-1.55 + q * 0.575, y1 - 0.05, 2.25), 0) for q in range(9)] + [((4.7, 0.07, 0.05), (0.75, y1 - 0.05, 1.2 + q * 0.42), 0) for q in range(6)], blk)
    box("ws", (4.9, 0.25, 0.1), (0.75, y1 - 0.12, 1.13), "#C9BFA8", bevel=0.01, outline=0.004, coll=coll)
    # left wall: pin board with originals next to copies, hooks of cardboard patterns
    _pic(coll, "pb", "vaboard", 3.3, 1.82, (-w / 2 + 0.03, 1.2, 1.95), rot=(HP, 0, HP))
    _many(coll, "pbf", [((0.04, 3.4, 0.06), (-w / 2 + 0.03, 1.2, z), 0) for z in (1.02, 2.88)] + [((0.04, 0.06, 1.9), (-w / 2 + 0.03, y, 1.95), 0) for y in (-0.48, 2.88)], wd)
    cb = [_m("cbd0", "#C9A274", rough=0.95), _m("cbd1", "#BE9464", rough=0.95), _m("cbd2", "#D6B48A", rough=0.95)]
    cylinder("prl", 0.018, 4.4, (w / 2 - 0.35, 1.0, 2.35), None, mat=st, rot=(HP, 0, 0), outline=0.001, coll=coll, verts=12)
    for q in (-1.1, 1.0, 3.1):
        _seg(coll, f"prh{q}", (w / 2 - 0.35, q, 2.35), (w / 2, q, 2.6), 0.014, st)
    for k in range(30):  # patterns hung by a hole on hooks along the rail
        y = -1.05 + k * 0.14
        s = 1.35
        pts = _pattern_piece(k, s)
        top = max(z for _, z in pts)
        M = Matrix.Translation((w / 2 - 0.35, y, 2.3 - top)) @ Matrix.Rotation(R(8 * math.sin(k * 2.1)), 4, "Z")
        o = _flat(coll, f"pt{k}", pts, cb[k % 3], M)
        _seg(coll, f"ph{k}", (w / 2 - 0.35, y, 2.28), (w / 2 - 0.35, y, 2.38), 0.004, st)
    if opts.get("rack") == "board":
        _easel(coll, "esb", 0.42, 0.1, -8, "vacompare", 0.72, 0.96, 1.25)
    # big cutting tables: layers of cloth, traced pieces, shears, chalk, rulers, weights
    LC = ["#1C1C20", "#2C4A78", "#8E1D22", "#C9B48E", "#3A4436"]
    def table(n, x, y, L, W_, turn, cols):
        r = _root(coll, n, (x, y, 0), turn)
        ps = [box(n + "t", (W_, L, 0.07), (0, 0, 0.87), None, mat=wd, bevel=0.01, outline=0.005, coll=coll), _many(coll, n + "l", [((0.08, 0.08, 0.86), (sx * (W_ / 2 - 0.09), sy * (L / 2 - 0.1), 0.43), 0) for sx in (-1, 1) for sy in (-1, 1)] + [((W_ - 0.1, L - 0.1, 0.03), (0, 0, 0.25), 0)], wd)]
        for q in range(9):
            ps.append(box(f"{n}c{q}", (W_ * 0.8 + 0.012 * math.sin(q * 2.0), L * 0.72 + 0.02 * math.sin(q), 0.008), (0.02 * math.sin(q * 3), -L * 0.08, 0.912 + q * 0.009), None, mat=_m("lay" + cols[q % len(cols)], cols[q % len(cols)], pattern="canvas", rough=0.95), bevel=0.002, outline=0.001, coll=coll))
        for q in range(4):
            o = _flat(coll, f"{n}p{q}", _pattern_piece(q + len(n), 0.72), cb[q % 3], Matrix.Identity(4))
            o.rotation_euler = (-HP, 0, R(20 * (q % 2) - 10))
            o.location = ((q % 2 - 0.5) * W_ * 0.4, -L * 0.36 + (q // 2) * L * 0.33 + 0.44, 0.996 + 0.004 * q)
            ps.append(o)
        for q in range(3):
            ps.append(cylinder(f"{n}w{q}", 0.045, 0.05, (-W_ * 0.2 + q * W_ * 0.2, -L * 0.2 + q * 0.12, 1.03), None, mat=blk, outline=0.002, coll=coll))
        ps.append(box(n + "r", (0.05, 0.9, 0.006), (W_ * 0.36, 0, 1.0), None, mat=_m("rul", "#E8C24A", rough=0.4), bevel=0, outline=0.002, coll=coll, rot=(0, 0, 0.1)))
        for s in (-1, 1):  # shears
            ps += [torus(f"{n}sh{s}", 0.032, 0.008, (W_ * 0.05 + s * 0.03, -L * 0.42, 1.005), None, mat=blk, outline=0.001, coll=coll, major_seg=18, minor_seg=6), box(f"{n}sb{s}", (0.018, 0.2, 0.006), (W_ * 0.05 - s * 0.008, -L * 0.42 + 0.13, 1.004), None, mat=st, bevel=0.001, outline=0.001, coll=coll, rot=(0, 0, s * 0.12))]
        for q in range(4):
            ps.append(box(f"{n}k{q}", (0.045, 0.03, 0.01), (-W_ * 0.35 + q * 0.03, L * 0.36 + 0.03 * (q % 2), 0.915), ["#F4F1EA", "#6FA8D0", "#D98AA0", "#F2E08A"][q], bevel=0.004, outline=0.001, coll=coll, rot=(0, 0, q)))
        return _kit(coll, r, n, ps)
    table("ta", -1.75, 2.0, 2.7, 1.25, 4, ["#1C1C20", "#1C1C20", "#C9B48E"])
    table("tbb", 1.45, 3.4, 2.4, 1.2, -5, ["#8E1D22", "#2C4A78"])
    # sewing machines with sample makers, forms wearing the original and its twin copies
    _sew(coll, "s0", 2.35, 0.35, -78, "#1C1C20", "#1C1C20")
    _sway(_guy(coll, "sg0", 1.78, 0.25, 96, 1001, "#E9E2CE", seated=True), 0.4, 0.025, 36)
    cylinder("st0", 0.17, 0.45, (1.72, 0.25, 0.225), "#7A5A3C", outline=0.003, coll=coll)
    _sew(coll, "s1", -2.55, 4.85, 90, "#5E6E66", "#2C4A78")
    _sway(_guy(coll, "sg1", -2.0, 4.85, -90, 1012, "#5E7A8E", seated=True), 1.4, 0.025, 40)
    cylinder("st1", 0.17, 0.45, (-1.95, 4.85, 0.225), "#7A5A3C", outline=0.003, coll=coll)
    for k, (x, y, yw) in enumerate(((-2.55, -0.55, 40), (-0.35, 5.3, 5), (0.35, 5.5, -5))):
        _dform(coll, f"df{k}", x, y, yw, "#8E1D22" if k == 0 else "#1C1C20")
    _sway(_guy(coll, "cut", -0.75, 2.3, 85, 1023, "#1C1C20", prop="busy"), 0.9, 0.03, 50)
    _sway(_guy(coll, "cut2", 0.55, 3.7, -88, 1034, "#C9A24A", prop="busy"), 2.0, 0.03, 58)
    # rail with one jacket repeated: the original with a red tag, then its copies
    cylinder("rl", 0.018, 2.3, (2.55, 5.3, 1.75), None, mat=st, rot=(HP, 0, 0), outline=0.001, coll=coll, verts=12)
    for sy in (-1.1, 1.1):
        _seg(coll, f"rlp{sy}", (2.55, 5.3 + sy, 0.05), (2.55, 5.3 + sy, 1.75), 0.018, st)
        _seg(coll, f"rlb{sy}", (2.25, 5.3 + sy, 0.05), (2.85, 5.3 + sy, 0.05), 0.018, st)
    for k in range(9):
        _garment(coll, f"jk{k}", 2.55, 4.35 + k * 0.22, 1.72, 84, "#2C4A78", L=0.72, w=0.44)
        if k == 0:
            box("tag", (0.09, 0.004, 0.13), (2.36, 4.27, 1.35), "#E23A2E", bevel=0, outline=0.001, coll=coll)
    # rolls of fabric leaning in the corner and on racks, iron, coffee, boom box, fan, bulbs over tables, thread wall
    RC = ["#1C1C20", "#8E1D22", "#2C4A78", "#C9B48E", "#5E7A4A", "#7A5A8A", "#D9A23E", "#E9E2CE"]
    for k in range(11):
        x, y = -2.98 + 0.11 * (k % 3), 3.05 + k * 0.13
        o = cylinder(f"rf{k}", 0.075, 1.55, (x + 0.05, y, 0.8), None, mat=_m("rol" + RC[k % 8], RC[k % 8], pattern="canvas", rough=0.95), rot=(0, -0.09, 0), outline=0.003, coll=coll)
        cylinder(f"rg{k}", 0.028, 1.6, (x + 0.05, y, 0.8), "#B98F5E", rot=(0, -0.09, 0), outline=0, coll=coll, verts=12)
    for r_ in range(5):
        for k in range(12):
            cylinder(f"th{r_}{k}", 0.028, 0.07, (w / 2 - 0.06, -2.6 + k * 0.09, 1.35 + r_ * 0.13), RC[(k * 3 + r_) % 8], outline=0.001, coll=coll, verts=12)
    _many(coll, "thb", [((0.1, 1.15, 0.015), (w / 2 - 0.05, -2.1, 1.305 + r_ * 0.13), 0) for r_ in range(6)], wd)
    box("bb", (0.56, 0.16, 0.3), (1.6, y1 - 0.18, 1.34), None, mat=_m("bbx", "#B9BDC0", metallic=0.4, rough=0.35), bevel=0.02, outline=0.004, coll=coll)
    for s in (-1, 1):
        cylinder(f"bbs{s}", 0.09, 0.02, (1.6 + s * 0.17, y1 - 0.27, 1.32), None, mat=blk, rot=(HP, 0, 0), outline=0.002, coll=coll)
    for k, (x, y) in enumerate(((-1.75, 1.3), (-1.75, 2.8), (1.45, 3.4))):
        _seg(coll, f"cbk{k}", (x, y, h), (x, y, 2.75), 0.008, blk)
        cone(f"shd{k}", 0.24, 0.2, (x, y, 2.7), None, mat=_m("shade", "#2E5A4A", rough=0.3), outline=0.004, coll=coll, r2=0.06)
        sphere(f"blb{k}", 0.05, (x, y, 2.6), (1, 1, 1), None, mat=_m("bulb", "#FFE9BC", emission=8), outline=0, coll=coll, segs=14).visible_shadow = False
        _point(coll, f"bl{k}", (x, y, 2.45), 28, (1, 0.86, 0.62), r=0.12)
    for k in range(46):  # scraps and pins on the floor
        x, y = rnd.uniform(-2.8, 2.6), rnd.uniform(-1.4, 5.2)
        if abs(x) < 0.55 and y < 0.4:
            continue
        box(f"sc{k}", (rnd.uniform(0.05, 0.16), rnd.uniform(0.03, 0.09), 0.004), (x, y, 0.004 + k * 0.0001), None, mat=_m("lay" + LC[k % 5], LC[k % 5], pattern="canvas", rough=0.95), bevel=0, outline=0, coll=coll, rot=(0, 0, rnd.uniform(0, 6)))
    lights(sky="#E6E2D8", ambient=0.5, sun_color="#FFF0D0", sun_energy=0.06, sun_angle=(40, 0, 20), fill=False)
    area_light("skylight", (0.2, 0.8, h - 0.5), energy=210, size=3.4, color="#EAF4FF", rot=(0, 0, 0))
    area_light("win", (0.8, y1 - 0.6, 2.4), energy=90, size=2.6, color="#FFDDA8", rot=(R(-70), 0, 0))
    area_light("front_soft", (0.3, -5.2, 2.7), energy=220, size=3.4, color="#FFF2E0", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.05, 1.7, 0), "board": (-1.7, -0.1, 45), "form": (-1.6, -1.0, 30), "machine": (1.15, -0.5, -30), "easel": (-0.42, -0.3, 10), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"easel": (0, -0.2, 0.98), "board": (-w / 2 + 0.1, 1.2, 1.95), "table": (-1.75, 1.6, 1.0), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -5.3, 1.75), "target": (0, 2.0, 1.75)}}


# ================================================================ 4. the orange tunnel, London
def va_tunnel(coll, opts):
    blk, st = _std()
    org, orl = _m("org", "#E8432A", rough=0.3), _m("orl", "#F0573A", rough=0.45)
    wht = _m("twh", "#FBF8F4", rough=0.9, emission=0.95)
    W_, H_, y0, y1 = 2.75, 3.5, -5.8, 9.4
    plane("fl", 7, 17, (0, 2, 0), mat=_m("tfl", "#E4502E", rough=0.12), coll=coll)
    _many(coll, "flj", [((0.01, 16, 0.002), (x, 2, 0.002), 0) for x in (-1.2, 0, 1.2)] + [((7, 0.01, 0.002), (0, -5 + k * 1.6, 0.002), 0) for k in range(9)], _m("tfj", "#B8341E"))
    # white shell behind the ribs, orange dado
    oct_ = [(-W_, 0), (-W_, 2.05), (-W_ + 1.35, H_), (W_ - 1.35, H_), (W_, 2.05), (W_, 0)]
    _sheet("shl", coll, [[(x * 1.03, y, z * 1.02) for x, z in oct_] for y in (y0 - 0.6, y1)], wht)
    _many(coll, "dado", [((0.06, 15.4, 1.0), (s * W_ * 1.02, 1.8, 0.5), 0) for s in (-1, 1)], orl)
    # ribs: thick octagon frames marching back
    for k in range(8):
        y = -3.0 + k * 1.72
        o, i_ = 1.02, 0.945
        ring = lambda q, yy: [(x * q, yy, z * (q if z > 0 else 1) + (0 if z > 0 else 0)) for x, z in oct_]
        a, b, c, d = ring(o, y - 0.17), ring(o, y + 0.17), ring(i_, y + 0.17), ring(i_, y - 0.17)
        _sheet(f"rb{k}", coll, [a, b, c, d, a], org)
    # light lines hidden behind each rib
    for k in range(7):
        for s in (-1, 1):
            _seg(coll, f"ll{k}{s}", (s * (W_ - 0.02), -2.76 + k * 1.72, 2.08), (s * (W_ - 1.33), -2.76 + k * 1.72, H_ - 0.03), 0.018, _m("led", "#FFF6EC", emission=9)).visible_shadow = False
    # right: long low magazine ledge, two tilted rows of covers
    mx = 1.72
    box("mg", (0.42, 9.6, 0.95), (mx + 0.28, 3.4, 0.475), None, mat=org, bevel=0.006, outline=0.005, coll=coll)
    for r_, z in enumerate((0.28, 0.66)):
        for k in range(24):
            o = _pic(coll, f"mz{r_}{k}", f"vamag{(k * 3 + r_ * 5) % 8}", 0.25, 0.33, (mx + 0.045 - 0.0, -1.1 + k * 0.385, z + 0.09), rot=(HP - 0.22, 0, -HP))
        box(f"ml{r_}", (0.09, 9.6, 0.025), (mx + 0.03, 3.4, z - 0.09), None, mat=orl, bevel=0.003, outline=0.002, coll=coll)
        box(f"mk{r_}", (0.014, 9.6, 0.05), (mx - 0.01, 3.4, z - 0.07), None, mat=orl, bevel=0.002, outline=0.002, coll=coll)
    V = ["vleather", "vsuede", "vnylon", "vbumper"]
    for k in range(8):
        G.pair(coll, f"tp{k}", V[k % 4], (mx + 0.28, -0.85 + k * 1.15, 0.952), yaw=-60 + 14 * (k % 3), k=1.05)
    # left: sloping counter shelf with objects over a rail of red garments
    lx = -2.0
    box("ls", (0.6, 9.4, 0.07), (lx - 0.1, 3.3, 1.78), None, mat=org, bevel=0.006, outline=0.005, coll=coll)
    cylinder("lr", 0.018, 9.0, (lx, 3.3, 1.62), None, mat=st, rot=(HP, 0, 0), outline=0.001, coll=coll, verts=12)
    for k in range(4):
        _seg(coll, f"lrh{k}", (lx, -0.8 + k * 2.7, 1.62), (lx, -0.8 + k * 2.7, 1.76), 0.012, st)
    for k in range(46):
        _garment(coll, f"gm{k}", lx, -0.95 + k * 0.17 + 0.25 * (k // 12), 1.58, 86, ["#B5202A", "#17171A", "#8E1D22", "#E8E2D6", "#17171A", "#5A2A3A"][k // 8 % 6], L=0.62 + 0.1 * (k % 3), w=0.42)
    for k in range(9):
        y = -0.8 + k * 1.02
        if k % 3 == 0:
            G.pair(coll, f"lp{k}", V[(k // 3 + 1) % 4], (lx - 0.05, y, 1.817), yaw=62, k=1.0)
        elif k % 3 == 1:
            for q in range(4):
                box(f"bk{k}{q}", (0.2, 0.27, 0.035), (lx - 0.05, y, 1.835 + q * 0.036), ["#17171A", "#F4F1EA", "#2C6FB8", "#F0C23A"][q], bevel=0.003, outline=0.002, coll=coll, rot=(0, 0, 0.12 * q))
        else:
            sphere(f"ob{k}", 0.11, (lx - 0.05, y, 1.92), (1, 1, 1.05), None, mat=[_m("ob0", "#5FB0C8", rough=0.05), _m("ob1", "#17171A", rough=0.15), st][k // 3], outline=0.003, coll=coll)
    _many(coll, "lbs", [((0.75, 9.4, 0.22), (lx - 0.1, 3.3, 0.11), 0)], org)
    for k in range(5):
        G.pair(coll, f"lb{k}", V[(k + 2) % 4], (lx, 0.0 + k * 1.6, 0.222), yaw=70, k=1.0)
    # black grid doors with amber glass at the far end, exit light, stair rail glow
    box("dgl", (3.3, 0.04, 2.7), (0, y1 - 0.3, 1.35), None, mat=_m("amb", "#F59A2A", emission=1.5), bevel=0, outline=0, coll=coll)
    _many(coll, "dgr", [((0.08, 0.09, 2.8), (-1.65 + q * 0.55, y1 - 0.36, 1.4), 0) for q in range(7)] + [((3.4, 0.09, 0.08), (0, y1 - 0.36, 0.05 + q * 0.54), 0) for q in range(6)], blk)
    box("dtop", (5.4, 0.06, 1.1), (0, y1 - 0.25, 3.25), None, mat=org, bevel=0, outline=0.004, coll=coll)
    # low black block with the exclusive pair
    if opts.get("rack") != "noblock":
        box("blk", (0.55, 0.55, 0.62), (-0.95, 1.75, 0.31), None, mat=_m("bkb", "#17171A", rough=0.25), bevel=0.006, outline=0.005, coll=coll)
        G.pair(coll, "exc", "vleather", (-0.95, 1.72, 0.622), yaw=58, k=1.25)
        _spot(coll, "exs", (-0.4, 0.2, 3.1), (-0.95, 1.75, 0.7), energy=120, color=(1, 0.97, 0.92), size_deg=26)
    _sway(_guy(coll, "p0", 1.1, 3.4, -80, 1101, "#17171A", prop="busy"), 0.2, 0.03, 70)
    _sway(_guy(coll, "p1", -1.15, 4.7, 88, 1112, "#E9E5DA", prop="busy", hat="#23262B"), 1.4, 0.03, 64)
    _sway(_guy(coll, "p2", 0.55, 7.0, 185, 1123, "#2B3A67"), 2.4, 0.025, 80)
    lights(sky="#FFF1EA", ambient=0.52, sun_color="#FFFFFF", sun_energy=0.05, sun_angle=(50, 0, 0), fill=False)
    for k, y in enumerate((-1.2, 2.4, 6.0)):
        area_light(f"top{k}", (0, y, H_ - 0.35), energy=95, size=2.4, color="#FFF4EC", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -5.3, 2.6), energy=200, size=3.2, color="#FFF8F2", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.1, 2.6, 0), "mags": (0.8, 0.9, -40), "rail": (-0.95, 0.6, 45), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"block": (-0.95, 1.75, 0.75), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.05, -5.3, 1.7), "target": (0, 2.6, 1.7)}}


# ================================================================ 5. the shoe room
def _tier(coll, n, f, inner, outer, z0, z1, mat, s, ys, lip=None, glow=False):
    """One wavy step along a side wall. f(y) is the wave, inner/outer the distance from the middle, s the side."""
    fr = [(s * (inner + f(y)), y) for y in ys]
    bk = [(s * outer, y) for y in ys]
    _sheet(n, coll, [[(x, y, z0) for x, y in fr], [(x, y, z1 - 0.012) for x, y in fr], [(x + s * 0.012, y, z1) for x, y in fr], [(x, y, z1) for x, y in bk]], mat, smooth=False)
    if glow:
        for a, b in zip(fr, fr[1:]):
            _seg(coll, f"{n}g{a[1]:.2f}", (a[0] + s * 0.03, a[1], z0 + 0.012), (b[0] + s * 0.03, b[1], z0 + 0.012), 0.012, _m("led2", "#FFF2E4", emission=7)).visible_shadow = False


def va_shoes(coll, opts):
    blk, st = _std()
    y0, y1, h = -5.8, 6.6, 3.9
    ter = _m("ter", "#D98560", pattern="plaster", rough=0.55, contrast=0.07)
    ter2 = _m("ter2", "#C97350", pattern="plaster", rough=0.55, contrast=0.07)
    plane("fl", 9, 14, (0, 0.5, 0), mat=_m("sfl", "#A9ABAA", rough=0.16), coll=coll)
    plane("ce", 9, 14, (0, 0.5, h), (math.pi, 0, 0), mat=_m("mir", "#E8C4B0", metallic=0.95, rough=0.06), coll=coll)
    ys = [y0 + (y1 + 1.0 - y0) * i / 90 for i in range(91)]
    wl = lambda y: 0.34 * math.sin(y * 0.95 + 0.4) + 0.1 * math.sin(y * 2.1)
    wr = lambda y: 0.34 * math.sin(y * 0.9 + 2.6) + 0.1 * math.sin(y * 1.9 + 1)
    V = ["vsuede", "vleather", "vnylon", "vbumper"]
    STEP = [(1.85, 0.0, 0.46), (2.2, 0.46, 0.98), (2.55, 0.98, 1.52), (2.85, 1.52, 2.1)]
    for s, f in ((-1, wl), (1, wr)):
        for k, (inn, za, zb) in enumerate(STEP):
            _tier(coll, f"t{s}{k}", (lambda y, k=k: f(y + 0.35 * k)), inn, 4.3, za, zb, ter if k % 2 == 0 else ter2, s, ys, glow=k == 0)
        _tier(coll, f"u{s}", lambda y: f(y + 1.2), 3.05, 4.3, 2.1, 2.72, ter, s, ys)
        # upper overhanging clouds with small downlights
        for q, (inn, za, zb) in enumerate(((2.35, 2.72, 3.12), (1.8, 3.12, 3.5), (1.35, 3.5, h))):
            fr = [(s * (inn + 1.5 * f(y * 0.9 + 2.0 + q)), y) for y in ys]
            _sheet(f"c{s}{q}", coll, [[(s * 4.3, y, za) for _, y in fr], [(x, y, za) for x, y in fr], [(x, y, zb) for x, y in fr]], ter2 if q % 2 else ter)
        for k in range(7):
            y = -2.2 + k * 1.25
            x = s * (2.35 + 1.5 * f(y * 0.9 + 2.0) + 0.16)
            cylinder(f"dl{s}{k}", 0.045, 0.01, (x, y, 2.715), None, mat=_m("dl", "#FFF4E4", emission=9), outline=0, coll=coll).visible_shadow = False
            _spot(coll, f"ds{s}{k}", (x, y, 2.68), (x + s * 0.12, y, 0.9), energy=46, color=(1, 0.93, 0.84), size_deg=62)
        for k, (inn, za, zb) in enumerate(STEP):  # shoes along the steps
            for j in range(9 if k < 3 else 7):
                y = -2.1 + j * 1.0 + 0.32 * (k % 2)
                x = s * (inn + f(y + 0.35 * k) + 0.18)
                if (j + k) % 5 == 4:  # a black boot or a bag among them
                    r = _root(coll, f"bt{s}{k}{j}", (x, y, zb), s * -70)
                    m = _m("boot", "#17171A", pattern="leather", rough=0.3)
                    _kit(coll, r, "bt", [q for sx in (-0.06, 0.06) for q in (box(f"bt{s}{k}{j}s{sx}", (0.1, 0.28, 0.045), (sx, -0.03, 0.022), None, mat=blk, bevel=0.015, outline=0.002, coll=coll), sphere(f"bt{s}{k}{j}f{sx}", 0.052, (sx, -0.1, 0.07), (0.9, 1.35, 0.9), None, mat=m, outline=0.002, coll=coll, segs=14), cylinder(f"bt{s}{k}{j}l{sx}", 0.05, 0.24, (sx, 0.045, 0.17), None, mat=m, outline=0.002, coll=coll, verts=18))])
                else:
                    G.pair(coll, f"sh{s}{k}{j}", V[(j + k * 2 + (s > 0)) % 4], (x, y, zb), yaw=s * -90 + (38 if j % 2 else -32), k=1.0)
    for q, (x, y, rr, z) in enumerate(((-0.35, 0.2, 0.75, h - 0.1), (0.15, -0.15, 0.55, h - 0.24), (-0.55, 3.6, 0.85, h - 0.1), (-0.2, 4.1, 0.6, h - 0.24), (-0.75, 1.9, 0.5, h - 0.17))):
        cylinder(f"cc{q}", rr, 0.16, (x, y, z), None, mat=ter if q % 2 else ter2, outline=0.003, coll=coll, verts=48)
        for a in range(4):
            cylinder(f"cd{q}{a}", 0.04, 0.01, (x + rr * 0.6 * math.cos(a * HP + q), y + rr * 0.6 * math.sin(a * HP + q), z - 0.084), None, mat=_m("dl", "#FFF4E4", emission=9), outline=0, coll=coll, verts=16).visible_shadow = False
    # back wall: curved steps round to a red-curtained doorway; green room seen through a gap
    arc = lambda r_: [(r_ * math.cos(R(180 - q * 6)) , y1 - 0.4 + 0.0 + 0.55 * math.sin(R(q * 6)) - 0.9) for q in range(31)]
    for k, (za, zb) in enumerate(((0, 0.46), (0.46, 0.98), (0.98, 1.52))):
        pts = [(x, y + 0.34 * k) for x, y in [(-2.6 + 5.2 * q / 40, y1 - 1.35 + 0.22 * math.sin(q / 40 * 9)) for q in range(41)] if x < 0.55]
        _sheet(f"bw{k}", coll, [[(x, y, za) for x, y in pts], [(x, y, zb) for x, y in pts], [(x, y1 + 0.5, zb) for x, y in pts]], ter if k % 2 == 0 else ter2)
        for j in range(4):
            G.pair(coll, f"bs{k}{j}", V[(j + k) % 4], (-1.6 + j * 0.55, y1 - 1.12 + 0.34 * k + 0.1, zb), yaw=(-1) ** j * 34, k=1.0)
    box("bwl", (3.4, 0.1, h), (-1.1, y1 + 0.35, h / 2), None, mat=ter2, bevel=0, outline=0, coll=coll)
    box("bwt", (3.0, 0.5, h - 2.5), (1.6, y1 - 0.4, 2.5 + (h - 2.5) / 2), None, mat=ter, bevel=0.02, outline=0.004, coll=coll)
    _sheet("cur", coll, [[(0.62 + q * 0.018, y1 - 0.45 + 0.04 * math.sin(q * 1.15), z) for q in range(32)] for z in (0.02, 2.5)], _m("cur", "#B5202A", pattern="fleece", rough=0.95, contrast=0.3), smooth=True)
    box("grm", (1.6, 0.05, 2.6), (1.75, y1 + 1.6, 1.3), None, mat=_m("grn", "#8CC63A", pattern="plaster", rough=0.95, emission=0.25), bevel=0, outline=0, coll=coll)
    for q in range(3):
        cylinder(f"grp{q}", 0.2 + 0.05 * q, 2.6, (1.35 + q * 0.36, y1 + 1.0 + 0.2 * q, 1.3), None, mat=_m("grn2", "#7AB52E", pattern="plaster", rough=0.95), outline=0.004, coll=coll)
    _point(coll, "grl", (1.7, y1 + 0.5, 2.1), 40, (0.85, 1, 0.6), r=0.3)
    # middle island: round tiers, column, lobed cloud above
    cx, cy = (0.95, 2.35)
    if opts.get("rack") != "noisland":
        cylinder("is0", 0.78, 0.62, (cx, cy, 0.31), None, mat=ter, outline=0.005, coll=coll, verts=56)
        cylinder("is1", 0.42, 0.4, (cx, cy, 0.82), None, mat=ter2, outline=0.005, coll=coll, verts=44)
        cylinder("is2", 0.2, 1.5, (cx, cy, 1.75), None, mat=ter, outline=0.004, coll=coll, verts=32)
        cylinder("is3", 0.27, 0.5, (cx, cy, 2.65), None, mat=ter2, outline=0.004, coll=coll, verts=32)
        torus("isg", 0.79, 0.012, (cx, cy, 0.012), None, mat=_m("led2", "#FFF2E4", emission=7), outline=0, coll=coll, major_seg=56, minor_seg=6)
        for k, (rr, z) in enumerate(((1.0, 2.95), (0.72, 3.25), (0.9, 3.6))):
            for q in range(3):
                a = q * 2.09 + k
                cylinder(f"cl{k}{q}", rr * 0.62, 0.24, (cx + rr * 0.4 * math.cos(a), cy + rr * 0.4 * math.sin(a), z + 0.003 * q), None, mat=ter if k % 2 == 0 else ter2, outline=0.003, coll=coll, verts=40)
        for q in range(7):
            a = R(-160 + q * 23)
            G.pair(coll, f"ip{q}", V[q % 4], (cx + 0.59 * math.cos(a), cy + 0.59 * math.sin(a), 0.622), yaw=math.degrees(a) + 90 + 28 * (-1) ** q, k=1.0)
    # hero block in front for the close look at the sole
    hx, hy = 0.5, 1.15
    if opts.get("rack") == "sole":
        cylinder("hb", 0.34, 0.95, (hx, hy, 0.475), None, mat=ter, outline=0.004, coll=coll, verts=44)
        G.single(coll, "hero", "vleather", (hx - 0.1, hy - 0.03, 0.982), (0, 42, 84), 1.25)
        G.single(coll, "hero2", "vleather", (hx + 0.0, hy + 0.2, 0.952), (0, 0, 84), 1.25)
        _spot(coll, "hbs", (hx - 0.5, hy - 1.8, 3.0), (hx, hy, 1.05), energy=110, color=(1, 0.98, 0.94), size_deg=24)
    _sway(_guy(coll, "p0", -1.15, 2.0, 82, 1201, "#17171A", prop="busy"), 0.3, 0.03, 70)
    _sway(_guy(coll, "p1", -0.2, 4.4, 150, 1212, "#E9E5DA"), 1.7, 0.025, 76)
    lights(sky="#FFE6D8", ambient=0.5, sun_color="#FFFFFF", sun_energy=0.04, sun_angle=(50, 0, 0), fill=False)
    area_light("top", (-0.1, 0.0, h - 0.6), energy=120, size=2.2, color="#FFF3EA", rot=(0, 0, 0))
    area_light("top2", (-0.4, 4.0, h - 0.6), energy=80, size=2.0, color="#FFEFE4", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -5.2, 2.6), energy=150, size=3.2, color="#FFF6F0", rot=(R(72), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (-0.25, 2.6, 0), "steps": (-0.95, 0.6, 50), "island": (-0.1, 1.2, -25), "show": (0, -1.9, 48), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
            "surfaces": {"sole": (hx, hy, 1.0), "island": (cx, cy, 0.75), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.05, -5.3, 1.7), "target": (0, 2.0, 1.6)}}
